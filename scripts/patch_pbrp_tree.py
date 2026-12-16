#!/usr/bin/env python3
"""Patch dm700-devs/twrp_device_xiaomi_camellia for Android 17 PBRP + NVT TouchWake + Insecure ADB."""
import re
import shutil
import sys
from pathlib import Path

DEVICE_DIR = Path(sys.argv[1])
UNPACK_DIR = Path(sys.argv[2])

if not DEVICE_DIR.is_dir():
    raise SystemExit(f"Device tree not found: {DEVICE_DIR}")

prebuilt_dir = DEVICE_DIR / "prebuilt"
prebuilt_dir.mkdir(parents=True, exist_ok=True)

# 1. Replace kernel & dtb with verified Android 17 (4.14.357 BPF) prebuilts
new_kernel = UNPACK_DIR / "kernel"
new_dtb = UNPACK_DIR / "dtb"

if not new_kernel.is_file():
    raise SystemExit(f"Extracted Android 17 kernel missing in {UNPACK_DIR}")

existing_prebuilts = [p.name for p in prebuilt_dir.iterdir()]
print(f"[Kaam 1] Existing prebuilt files before patch: {existing_prebuilts}")

shutil.copy2(new_kernel, prebuilt_dir / "kernel")
print(f"[Kaam 1] Installed Android 17 kernel ({new_kernel.stat().st_size} bytes)")

if new_dtb.is_file() and new_dtb.stat().st_size > 0:
    dtb_targets = [p for p in prebuilt_dir.iterdir() if "dtb" in p.name.lower() and "dtbo" not in p.name.lower()]
    if dtb_targets:
        for t in dtb_targets:
            shutil.copy2(new_dtb, t)
            print(f"[Kaam 1] Replaced DTB target: {t.name} ({new_dtb.stat().st_size} bytes)")
    else:
        shutil.copy2(new_dtb, prebuilt_dir / "dtb.img")
        print(f"[Kaam 1] Installed DTB as dtb.img ({new_dtb.stat().st_size} bytes)")
else:
    print("[Kaam 1] WARNING: No separate DTB found in unpacked boot.img; keeping existing DTB.")

# 2. Create pb_camellia.mk and register in AndroidProducts.mk for PitchBlack lunch target
twrp_mk = DEVICE_DIR / "twrp_camellia.mk"
pb_mk = DEVICE_DIR / "pb_camellia.mk"

if twrp_mk.is_file():
    content = twrp_mk.read_text(encoding="utf-8", errors="ignore")
    pb_content = content.replace("twrp_camellia", "pb_camellia")
    if "vendor/pb/config/common.mk" not in pb_content:
        pb_content += "\n# PitchBlack Recovery common config\n$(call inherit-product-if-exists, vendor/pb/config/common.mk)\n"
    pb_mk.write_text(pb_content, encoding="utf-8")
    print("[Kaam 1] Generated pb_camellia.mk from twrp_camellia.mk")

ap_mk = DEVICE_DIR / "AndroidProducts.mk"
if ap_mk.is_file():
    ap_text = ap_mk.read_text(encoding="utf-8", errors="ignore")
    if "pb_camellia.mk" not in ap_text:
        ap_text += (
            "\nPRODUCT_MAKEFILES += $(LOCAL_DIR)/pb_camellia.mk\n"
            "COMMON_LUNCH_CHOICES += pb_camellia-eng pb_camellia-userdebug\n"
        )
        ap_mk.write_text(ap_text, encoding="utf-8")
        print("[Kaam 1] Registered pb_camellia in AndroidProducts.mk")

# 3. Inject Default-ON Insecure ADB (FastbootD-only zero-brick safety net) into system.prop
sys_prop = DEVICE_DIR / "system.prop"
adb_props = """
# Kaam 1 Safety Net: Default-ON Insecure ADB (Zero-Brick OTG Rescue)
ro.adb.secure=0
ro.secure=0
ro.debuggable=1
service.adb.root=1
persist.sys.usb.config=adb
persist.service.adb.enable=1
"""
existing_prop = sys_prop.read_text(encoding="utf-8", errors="ignore") if sys_prop.is_file() else ""
if "Kaam 1 Safety Net" not in existing_prop:
    sys_prop.write_text(existing_prop + adb_props, encoding="utf-8")
    print("[Kaam 1] Injected Insecure ADB rescue props into system.prop")

# 4. Fix TW_OVERRIDE_SYSTEM_PROPS across tree & tune BoardConfigTWRP.mk
clean_props = (
    'TW_OVERRIDE_SYSTEM_PROPS := "'
    'ro.bootimage.build.fingerprint;ro.build.fingerprint;ro.build.description;'
    'ro.vendor.build.fingerprint;ro.system.build.date;ro.system.build.date.utc;'
    'ro.system.build.version.incremental;ro.system.build.fingerprint;'
    'ro.build.ab_update;ro.build.version.sdk;ro.build.date;ro.build.date.utc"'
)

pbrp_root = DEVICE_DIR.resolve().parents[2]
for search_dir in [pbrp_root / "device", pbrp_root / "vendor", pbrp_root / "bootable" / "recovery"]:
    if not search_dir.is_dir():
        continue
    for mk_file in search_dir.rglob("*.mk"):
        mk_text = mk_file.read_text(encoding="utf-8", errors="ignore")
        if "TW_OVERRIDE_SYSTEM_PROPS" not in mk_text:
            continue
        new_text = re.sub(
            r"^[ \t]*TW_OVERRIDE_SYSTEM_PROPS[ \t]*[:+?]?=[ \t]*(?:.*\\\r?\n)*.*",
            clean_props,
            mk_text,
            flags=re.MULTILINE,
        )
        if mk_file.name == "Android.mk":
            new_text = new_text.replace(
                "-DTW_OVERRIDE_SYSTEM_PROPS=$(TW_OVERRIDE_SYSTEM_PROPS)",
                "-DTW_OVERRIDE_SYSTEM_PROPS=$(strip $(TW_OVERRIDE_SYSTEM_PROPS))",
            )
        if new_text != mk_text:
            mk_file.write_text(new_text, encoding="utf-8")
            print(f"[Kaam 1] Fixed TW_OVERRIDE_SYSTEM_PROPS in {mk_file.relative_to(pbrp_root)}")

twrp_cfg = DEVICE_DIR / "BoardConfigTWRP.mk"
if not twrp_cfg.is_file():
    twrp_cfg = DEVICE_DIR / "BoardConfig.mk"

cfg_text = twrp_cfg.read_text(encoding="utf-8", errors="ignore")
cfg_text = cfg_text.replace("TW_INCLUDE_CRYPTO := true", "TW_INCLUDE_CRYPTO := false")

kaam1_flags = """
# Kaam 1: Lightweight 4GB RAM PBRP + FastbootD + NVT TouchWake Flags
TW_INCLUDE_FASTBOOTD := true
TW_SCREEN_BLANK_ON_BOOT := true
TW_FRAMERATE := 90
TW_INPUT_BLACKLIST := "hbtp_vm"
TW_EXCLUDE_APEX := true
TW_USE_TOOLBOX := true
PB_DISABLE_DEFAULT_TREBLE_COMP := true
TARGET_RECOVERY_QCOM_RTC_FIX := false
TW_INCLUDE_CRYPTO := false
TW_INCLUDE_CRYPTO_FBE := false
TW_INCLUDE_FBE_METADATA_DECRYPT := false
"""
if "Kaam 1: Lightweight 4GB RAM" not in cfg_text:
    twrp_cfg.write_text(cfg_text + kaam1_flags, encoding="utf-8")
    print(f"[Kaam 1] Appended lightweight PBRP + NVT TouchWake flags to {twrp_cfg.name}")

# 5. Inject NVT Touchscreen Wake Fix (fb0/blank toggle triggers nvt_ts_resume)
init_mt6833 = DEVICE_DIR / "recovery" / "root" / "init.recovery.mt6833.rc"
touchwake_rc = """
# Kaam 1: NVT touchscreen wake fix (triggers nvt_ts_resume on recovery boot & GUI start)
service nvt_touch_wake /system/bin/sh -c "echo 4 > /sys/class/graphics/fb0/blank; sleep 1; echo 0 > /sys/class/graphics/fb0/blank"
    class core
    user root
    group root
    oneshot
    seclabel u:r:recovery:s0

on boot
    start nvt_touch_wake

on property:twrp.gui_started=1
    start nvt_touch_wake
"""
if init_mt6833.is_file():
    rc_text = init_mt6833.read_text(encoding="utf-8", errors="ignore")
    if "nvt_touch_wake" not in rc_text:
        init_mt6833.write_text(rc_text + touchwake_rc, encoding="utf-8")
        print("[Kaam 1] Injected nvt_touch_wake into init.recovery.mt6833.rc")
