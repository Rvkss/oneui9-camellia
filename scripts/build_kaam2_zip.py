#!/usr/bin/env python3
"""Build Kaam 2 Liquid Core Setup flashable ZIP (writable /product + 3GB lz4 ZRAM + ViLTE props)."""
import sys
import zipfile
from pathlib import Path

OUT_ZIP = Path(sys.argv[1])
OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)

UPDATE_BINARY = """#!/sbin/sh
OUTFD=$2
ZIPFILE=$3

ui_print() {
  echo "ui_print $1" > /proc/self/fd/$OUTFD
  echo "ui_print" > /proc/self/fd/$OUTFD
}

ui_print "========================================="
ui_print " Kaam 2: OneUI 9 Liquid Core Setup"
ui_print " (Writable /product + ZRAM + ViLTE)"
ui_print "========================================="

SLOT=$(getprop ro.boot.slot_suffix)
ui_print "- Active slot suffix: ${SLOT:-none}"

# Mount /product read-write
umount /product 2>/dev/null
PROD_BLK="/dev/block/mapper/product${SLOT}"
if [ -b "$PROD_BLK" ]; then
  blockdev --setrw "$PROD_BLK" 2>/dev/null
  mount -o rw "$PROD_BLK" /product 2>/dev/null || mount -t ext4 -o rw "$PROD_BLK" /product 2>/dev/null
else
  mount -o rw /product 2>/dev/null
fi

if ! touch /product/.kaam2_rw_test 2>/dev/null; then
  ui_print "! ERROR: /product could not be mounted read-write!"
  ui_print "! Check dynamic partition resize or slot."
  exit 1
fi
rm -f /product/.kaam2_rw_test
ui_print "- /product mounted READ-WRITE successfully"

# Create OneUI 9 modular directories
mkdir -p /product/oneui9_backups /product/oneui9_packs /product/etc/init
chmod 0755 /product/oneui9_backups /product/oneui9_packs /product/etc/init

# Install 4GB RAM 3GB lz4 ZRAM init script (no Magisk required)
cat << 'EOF' > /product/etc/init/init.oneui9_zram.rc
on property:sys.boot_completed=1
    write /sys/block/zram0/reset 1
    write /sys/block/zram0/comp_algorithm lz4
    write /sys/block/zram0/disksize 3221225472
    exec /system/bin/mkswap /dev/block/zram0
    exec /system/bin/swapon /dev/block/zram0 -p 32758
    write /proc/sys/vm/swappiness 100
    write /proc/sys/vm/page-cluster 0
EOF
chmod 0644 /product/etc/init/init.oneui9_zram.rc
ui_print "- Installed 3GB lz4 ZRAM config for 4GB RAM"

# Append ViLTE / VoLTE / IMS props idempotently
PROD_PROP="/product/etc/build.prop"
touch "$PROD_PROP"
if ! grep -q "Kaam 2 ViLTE" "$PROD_PROP"; then
  cat << 'EOF' >> "$PROD_PROP"

# Kaam 2 ViLTE & IMS Guard (camellia India)
persist.dbg.ims_volte_enable=1
persist.dbg.volte_avail_ovr=1
persist.dbg.vt_avail_ovr=1
persist.dbg.wfc_avail_ovr=1
EOF
  ui_print "- Added ViLTE / VoLTE IMS flags to /product/etc/build.prop"
else
  ui_print "- ViLTE / VoLTE IMS flags already present"
fi

df -h /product | tail -n 1 | while read line; do ui_print "- /product space: $line"; done

umount /product 2>/dev/null
ui_print "✓ Kaam 2 Liquid Core Setup complete!"
exit 0
"""

UPDATER_SCRIPT = "# Dummy updater-script (handled by update-binary)\n"

with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    zf.writestr("META-INF/com/google/android/update-binary", UPDATE_BINARY)
    zf.writestr("META-INF/com/google/android/updater-script", UPDATER_SCRIPT)

print(f"[Kaam 2] Built {OUT_ZIP} ({OUT_ZIP.stat().st_size} bytes)")
