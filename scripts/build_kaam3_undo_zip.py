#!/usr/bin/env python3
"""Build Kaam 3 Undo_Last_Pack.zip (10-second /product rollback for One UI 9 packs)."""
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
ui_print " Kaam 3: OneUI 9 Safety Guard Rollback"
ui_print " (Undo_Last_Pack.zip)"
ui_print "========================================="

SLOT=$(getprop ro.boot.slot_suffix)
ui_print "- Active slot suffix: ${SLOT:-none}"

umount /product 2>/dev/null
PROD_BLK="/dev/block/mapper/product${SLOT}"
if [ -b "$PROD_BLK" ]; then
  blockdev --setrw "$PROD_BLK" 2>/dev/null
  mount -o rw "$PROD_BLK" /product 2>/dev/null || mount -t ext4 -o rw "$PROD_BLK" /product 2>/dev/null
else
  mount -o rw /product 2>/dev/null
fi

if ! touch /product/.kaam3_rw_test 2>/dev/null; then
  ui_print "! ERROR: /product could not be mounted read-write!"
  exit 1
fi
rm -f /product/.kaam3_rw_test

BACKUP_ROOT="/product/oneui9_backups"
HISTORY_FILE="$BACKUP_ROOT/history.log"

if [ ! -s "$HISTORY_FILE" ]; then
  ui_print "- No installed One UI 9 packs found to undo."
  umount /product 2>/dev/null
  exit 0
fi

LAST_PACK=$(tail -n 1 "$HISTORY_FILE" | tr -d '\\r\\n')
if [ -z "$LAST_PACK" ]; then
  ui_print "- History log is empty; nothing to undo."
  umount /product 2>/dev/null
  exit 0
fi

PACK_DIR="$BACKUP_ROOT/$LAST_PACK"
ui_print "- Rolling back last pack: $LAST_PACK"

# 1. Remove files newly added by this pack
if [ -f "$PACK_DIR/added_files.list" ]; then
  while IFS= read -r rel_path; do
    [ -z "$rel_path" ] && continue
    target="/product/${rel_path#/}"
    if [ -e "$target" ]; then
      rm -rf "$target"
      ui_print "  Removed: $target"
    fi
  done < "$PACK_DIR/added_files.list"
fi

# 2. Restore any original files that were replaced by this pack
if [ -d "$PACK_DIR/replaced" ]; then
  cp -af "$PACK_DIR/replaced/." /product/
  ui_print "  Restored original replaced files"
fi

# 3. Clean up pack record and pop last line from history.log
rm -rf "$PACK_DIR" "/product/oneui9_packs/${LAST_PACK}.installed"
sed '$d' "$HISTORY_FILE" > "${HISTORY_FILE}.tmp" && mv "${HISTORY_FILE}.tmp" "$HISTORY_FILE"

sync
umount /product 2>/dev/null
ui_print "✓ Rollback complete for: $LAST_PACK"
exit 0
"""

UPDATER_SCRIPT = "# Dummy updater-script (handled by update-binary)\n"

with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    zf.writestr("META-INF/com/google/android/update-binary", UPDATE_BINARY)
    zf.writestr("META-INF/com/google/android/updater-script", UPDATER_SCRIPT)

print(f"[Kaam 3] Built {OUT_ZIP} ({OUT_ZIP.stat().st_size} bytes)")
