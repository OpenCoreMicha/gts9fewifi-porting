# LineageOS 24.0 (unofficial) for the Galaxy Tab S9 FE Wi-Fi (SM-X510, gts9fewifi)

> **Status (2026-12-26): not released, not booted yet.** This guide describes how the port is
> meant to be installed and how to get back to stock. Nothing below has been tested on a device
> with a LineageOS build yet. Until the port boots and the hardware table in `PORTING.md` says
> otherwise, treat every step after "Back up / way back" as a plan, not a recipe.

## 1. Read this first

- **Only for SM-X510 (gts9fewifi).** Not for the 5G model SM-X516B, the Plus models (SM-X610/X616B)
  or any other device. The panel, modem and partition layout differ.
- You lose all data on the tablet (the bootloader unlock and the first install both wipe it).
- An unlocked bootloader trips Knox permanently (Samsung Pay, Secure Folder and some banking
  apps stop working, also on stock).
- You need a PC (Linux, Windows or macOS) and a USB cable that carries data.

### Bootloader warnings (important)

These come from testing on the developer's own SM-X510 and apply to the setup this port is built for:

1. **Never relock the bootloader**, and never let the tablet install a Samsung OTA update.
2. **Never flash a stock One UI 8.5 (or newer) `BL` file with its own `sboot.bin`.** On the
   development tablet this risks losing the bootloader unlock permanently. Use the "sboot-swap" BL
   described in section 3 instead.
3. **Full One UI 7 stock is not a way back.** Stock One UI 7 kernel images are refused or do not
   boot once the 8.5 firmware is installed.
4. Before flashing **any** `BL`, check its bootloader version:
   ```
   lz4 -dc sboot.bin.lz4 | strings | grep X510
   ```
   It must show `X510XXS8CYG1`. If it shows `X510XXSGEZI3` or anything newer, **stop**.
5. Odin/Heimdall tar files must have the images at the **top level**. A folder inside the tar gives
   `no matching PIT entry`.

## 2. Requirements

| What | Value |
|---|---|
| Device | SM-X510 (gts9fewifi), Exynos 1380, Wi-Fi only |
| Bootloader | unlocked (`OEM LOCK: OFF (U)` in Download Mode) |
| Firmware base | One UI 8.5 **X510XXSGEZI3**, flashed as an sboot swap (8.5 BL with the One UI 7 `X510XXS8CYG1` `sboot.bin`) |
| Download Mode bootloader line | binary 8 (`RP SWREV B:8 …`) |
| Tools | [Heimdall](https://github.com/Benjamin-Dobell/Heimdall) or [samloader-rs](https://github.com/topjohnwu/samloader-rs) (Linux/macOS/Windows), or Odin (Windows); `adb` and `fastboot` (Android platform-tools) |

Why the firmware matters: the TrustZone firmware (in the `BL` package) and the trusted
applications in `/vendor/tee` must match. This port ships the X510XXSGEZI3 vendor and trusted
applications, so the tablet must run X510XXSGEZI3 TrustZone. (The tablet reports its bootloader as
`X510XXS8CYG1` because of the sboot swap; that is expected.) Official LineageOS Samsung devices
pin a firmware version for the same reason.

## 3. Back up / way back (prepare this before anything else)

Keep these files safe on your PC. They are your way back to working stock 8.5:

1. The full stock **X510XXSGEZI3** firmware (`BL`, `AP`, `CSC`, `HOME_CSC`), e.g. from a firmware
   download tool, with the MD5 check passing.
2. The **sboot-swap BL**: the 8.5 `BL` with `sboot.bin.lz4` replaced by the one from the One UI 7
   `X510XXS8CYG1` `BL`. To build it on Linux:
   ```
   mkdir bl85 bl7
   tar -xf BL_X510XXSGEZI3_*.tar.md5 -C bl85
   tar -xf BL_X510XXS8CYG1_*.tar.md5 -C bl7
   cp bl7/sboot.bin.lz4 bl85/sboot.bin.lz4
   cd bl85
   tar -H ustar --owner=0 --group=0 --numeric-owner -cf ../BL_sboot-swap.tar $(tar -tf ../BL_X510XXSGEZI3_*.tar.md5)
   cd .. && md5sum -t BL_sboot-swap.tar >> BL_sboot-swap.tar && mv BL_sboot-swap.tar BL_sboot-swap.tar.md5
   lz4 -dc bl85/sboot.bin.lz4 | strings | grep X510   # must print X510XXS8CYG1
   ```
   All other files in this BL stay byte-identical to stock 8.5.

**Returning to stock:** in Odin, put the sboot-swap BL in `BL`, the stock 8.5 `AP` in `AP`, and
`HOME_CSC` (keeps data) or `CSC` (wipes) in `CSC`, then flash. Never put the plain 8.5 BL there.

## 4. Boot modes

| Mode | How |
|---|---|
| Download Mode | Power off, hold **Volume Up + Volume Down** and connect the USB cable, then confirm on screen |
| Leave Download Mode / force reboot | Hold **Volume Down + Power** for about 8-10 s until the screen turns black |
| Recovery | Right after the screen turns black, hold **Volume Up + Power** while connected to a PC by USB |

The recovery combination follows Samsung's current devices and the official LineageOS guides for
them; it is UNVERIFIED on this tablet with a LineageOS recovery.

## 5. Install LineageOS Recovery (planned)

The tablet's vbmeta must have verification disabled (flags 3). On the development tablet this is
already the case after the Magisk / sboot-swap flash; check yours before continuing (the
developer can tell you how to read it with adb). The LineageOS package installs its own vbmeta.

1. Boot into Download Mode (section 4).
2. Flash **only** the recovery, with one of:
   ```
   heimdall flash --RECOVERY recovery.img --no-reboot
   ```
   ```
   samloader flash --partition RECOVERY recovery.img --no-reboot
   ```
   (Odin: pack `recovery.img` into a tar at the top level and put it in `AP`.)
3. Force a reboot (Volume Down + Power) and **immediately** boot into recovery (section 4).
   Otherwise stock One UI replaces the custom recovery with its own.
4. Check that the recovery shows correctly, that touch works and that `adb devices` sees it.

To undo: flash the stock `recovery.img` from the X510XXSGEZI3 `AP` the same way.

## 6. Install LineageOS (planned)

1. In LineageOS Recovery: **Factory reset → Format data / factory reset** (removes encryption;
   wipes everything).
2. **Apply update → Apply from ADB**, then on the PC:
   ```
   adb sideload lineage-24.0-*-UNOFFICIAL-gts9fewifi.zip
   ```
3. (Optional) Google apps: reboot to recovery after step 2 and sideload them the same way.
4. **Reboot system now.** The first boot takes several minutes.

## 7. Known limitations

- Not booted yet; see the hardware table in `PORTING.md` for what has actually been verified.
- S Pen: the driver and configuration are included but untested (the developer has no S Pen).
- Only the CSOT panel version (Novatek touch) can be tested; the BOE/Himax version is untested.
- 32-bit-only apps do not run (64-bit-only build).
- Neural network acceleration (ENN) is not set up yet.

## 8. Getting help / reporting bugs

Include: model (SM-X510), the firmware you installed from, the LineageOS build date, what you did,
and `adb logcat -b all -d` plus `adb shell dmesg` (remove serial numbers and personal data before
sharing logs).
