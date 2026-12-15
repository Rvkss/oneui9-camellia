# RULES.md — Modular One UI 9 OS (camellia)

## 1. Philosophy ("Liquid + Color Injection")
- **Liquid (Untouched Core):** Base ROM, `boot.img`, `vendor.img`, calls/network, camera, and display drivers stay clean and undisturbed during UI updates.
- **Color (Replaceable Layer):** One UI 9 look, apps, Quick Settings, and Settings live in clean modular packs (no Samsung proprietary/copyrighted binaries, no Knox).

## 2. Non-Negotiable Hardware & Workflow Limits
- **Device:** Redmi Note 10T 5G (`camellia`, MediaTek Dimensity 700, 4GB RAM, A/B dual slots, aftermarket display).
- **No Magisk, No PC, No Paid Server:** 100% free GitHub Actions builds; phone-side flashing via FastbootD / Custom Recovery only.
- **FastbootD-Only Rule:** Host phone (USB 3.0) cannot connect to `camellia` Bootloader Fastboot (USB 2.0). Never rely on `fastboot boot`. Always flash to the **inactive/experiment slot** and keep **Default-ON Insecure ADB** in recovery as a zero-brick rescue line.
- **A/B Dual-Slot Safety:** Keep one slot as the untouched working safe phone; run all experiments strictly on the opposite slot.

## 3. Anti-Drift & Non-Coder Rules
- Execute **1 small scoped task at a time** — never jump ahead to future steps without explicit approval (`OK / Shuru karo`).
- Never break previously working components or add unrequested changes.
- After every build/step, report in simple Hinglish: what changed, and exact visual checks to run on the phone.
