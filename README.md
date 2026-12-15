# Kaam 1: Android 17 PitchBlack Recovery (`camellia`)

Yeh repository **Redmi Note 10T 5G (`camellia`)** ke liye free GitHub Actions par **Android 17 compatible PitchBlack Recovery (PBRP)** build karti hai.

## Is Build Mein Kya Hai?
- **Kernel:** Verified `4.14.357` Android 17 kernel (Linux 5.10 BPF backport, dono touch controllers + 5 display panels compiled).
- **Recovery UI:** Lightweight dark PitchBlack Recovery (4GB RAM friendly, dynamic `/product` mount, A/B slot switch, FastbootD mode).
- **Zero-Brick Safety:** Default-ON Insecure ADB (agar touch na bhi chale, toh OTG se `adb reboot fastboot` karke turant safe slot par wapas aa sakte ho).

## GitHub Par Build Kaise Chalayein (Bina PC, Phone Se)
1. GitHub par ek naya public repo banayein (e.g. `oneui9-camellia`) aur is ZIP ki sabhi files (`RULES.md`, `PLAN.md`, `README.md`, `scripts/patch_pbrp_tree.py`, `.github/workflows/build_kaam1_pbrp_a17.yml`) upload kar dein.
2. Repo ke **Actions** tab mein jayein -> **"Kaam 1: Build Android 17 PitchBlack Recovery (camellia)"** chunein -> **Run workflow** dabayein.
3. ~20-30 minute mein build complete hote hi **Releases** (aur Artifacts) mein `boot.img` + `SHA256SUMS.txt` download ke liye mil jayega.

## Phone Par Safe Test Kaise Karein (FastbootD Se — Safe Slot Ko Bina Chhue)
1. Phone ko **FastbootD** mein boot karein aur OTG se connect karein.
2. Pehle check karein abhi working HyperOS kis slot par hai:
   ```bash
   fastboot getvar current-slot
   ```
   - Agar output `a` aaye -> **Experiment slot = `b`** (`a` ko mat chhuna!).
   - Agar output `b` aaye -> **Experiment slot = `a`** (`b` ko mat chhuna!).
3. Sirf **experiment slot** par naya `boot.img` flash karein (maan lo experiment slot `a` hai):
   ```bash
   fastboot flash boot_a boot.img
   fastboot set_active a
   fastboot reboot recovery
   ```
4. Recovery mein 4 cheezein check karein:
   - PitchBlack screen aayi ya nahi?
   - Aftermarket display par **touch** chala ya nahi?
   - **Volume/Power buttons** aur OTG se **`adb devices`** chala ya nahi?
   - Recovery ke Reboot menu se safe slot (`b` ya `a`) par wapas switch karke HyperOS boot hua ya nahi?
