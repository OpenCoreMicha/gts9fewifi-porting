# LineageOS 24.0 port — Samsung Galaxy Tab S9 FE Wi-Fi (SM-X510, gts9fewifi)

## Current milestone
**Phase 4: LineageOS recovery built from source, flashed and booted on the tablet 2026-12-28 (touch works; adb unauthorized). ROM not built yet.** Phase 3 (device trees and blobs) static work done 2026-12-26. Common and device trees forked with history and adapted (see Phase 3 section); blob lists not done yet. **Phase 2 (kernel) done, 2026-12-26** (unmodified build matches stock ABI and DTs; config split proven; Samsung security features disabled; kernel + 282 modules from one build with consistent vermagic/CRCs; toolchain = r450784d). Wiring into the LineageOS build (TARGET_KERNEL_*, dtb/dtbo cfg, module lists) happens in the Phase 3 device trees. Step 6 (newer 5.15.x) waits until the tablet boots reliably. Phase 1 (inventory) done 2026-12-26. Stock firmware fully inventoried (below). `lineage-24.0` synced in `~/android/lineage` (shallow `--depth=1`, 133 GB, manifest HEAD `8f999e214b91`; one project, `prebuilts/maven_repo/bumptech`, hit a Google 429 rate limit and succeeded on retry). Local manifest `.repo/local_manifests/gts9fewifi.xml` (copy in `manifests/`) pins the 11 SLSI dependencies of s5e8825-common. Nothing has been written to the tablet. Baseline logs still pending: they need adb authorisation and must be saved before the first flash.

## Next step
1. **Blocked on RAM** (user buying a 16 GB DDR4 ECC REG stick to go with a second one; current 16 GB non-ECC stick must come out, RDIMM and UDIMM cannot mix; board X99-MR9A supports ECC REG per user). After that: rerun `~/android/build-kernel.sh` (analysis), then image builds. Old note: regenerate `proprietary-files.txt` (common + device) from the X510XXSGEZI3 vendor (64-bit only, 8.5 `/vendor/tee` directly), fix `extract-files.py` blob fixups, review fstab/init/ueventd/usb rc, VINTF manifest, power hints, sepolicy, overlays (gta4xls tablet parts), then the first `breakfast gts9fewifi` and image builds.
2. Save the stock baseline logs to `baseline/` as soon as adb is authorised (tablet showed `unauthorized`, then disconnected).
3. Phase 2: import the UCEZE4 kernel tree + SGEZI3 delta.

## Device state (as reported by user, 2026-12-25)
| Item | Value | Source |
|---|---|---|
| Firmware | stock One UI 8.5 `X510XXSGEZI3`, Magisk-patched | user |
| Flash method | sboot swap: 8.5 BL with One UI 7 `X510XXS8CYG1` `sboot.bin` | user |
| Bootloader binary | 8 (per Download Mode) | user |
| OEM LOCK | OFF(U) | user |
| RP SWREV | `B:8 K:16(16,16,8,16,8) S:8` (user confirmed unchanged on 2026-12-25 after the 8.5 sboot-swap flash, so S stayed 8) | user |
| KG STATE | Completed (earlier the same day) | user |
| HW REV / DDR / CSC | 4 / 6 GB / EUX | user |
| S Pen | none, so all S Pen work is untested | user |
| Screen | cracked, LCD damage: compare any display or touch fault against stock first | user |

**Hard rules:** never flash a BL with its own 8.5+ `sboot.bin`; check `lz4 -dc sboot.bin.lz4 | strings | grep X510` shows `X510XXS8CYG1` before any BL flash. No OTA, no relock. Full One UI 7 stock is NOT a way back. Tars must have images at the top level.

## Firmware (2026-12-26)
- Stock: `firmware/X510XXSGEZI3/` from `SM-X510_5_20260909213711_q4fmquzqnt_fac.zip` (a second identical 13 GB copy is in ~/Downloads). Files: `BL_X510XXSGEZI3`, `AP_X510XXSGEZI3…meta_OS16`, `CSC_OXM_X510OXMGEZI3`, `HOME_CSC_OXM_X510OXMGEZI3`. All four embedded MD5 trailers verified OK. The CSC package is OXM (multi-CSC); the tablet's sales code is EUX.
- Stock BL contents: fld, sboot, up_param, ldfw, dtp, tzsw, tzar, harx, keystorage, vbmeta, uh (all `.lz4`). `sboot.bin` strings show `X510XXSGEZI3`, so **never flash this BL as-is.**
- **Way-back BL (built 2026-12-26):** `firmware/sboot-swap/BL_X510XXSGEZI3_sboot-X510XXS8CYG1.tar.md5`, sha256 `b7a7f182c962d1003a578eccc0b1bc9046ccb77e814e5264c479af18d7e2ccf4`. It is the stock 8.5 BL with `sboot.bin.lz4` taken from the MD5-verified One UI 7 `BL_X510XXS8CYG1` (`~/Downloads/SM-X510_2_20250704103941_dyu99o348o_fac/`). The other 10 files are byte-identical to stock 8.5. Images are at the top level of the tar, in the stock order, ustar format, MD5 trailer verified. `sboot` strings show `X510XXS8CYG1`.
- **Way-back set:** that BL + stock 8.5 `AP` + 8.5 `HOME_CSC` (keeps data) or `CSC` (wipes). The user decided the Magisk-patched AP is not needed. This set has not been flashed by us yet; its BL content matches what the user said they flashed (8.5 BL + CYG1 sboot), but the user's original repack is lost, so equality with it is UNVERIFIED.
- The BL includes `harx` and `keystorage`. Flash this BL only when the user asks to restore (rule 2).

## Phase 1: stock X510XXSGEZI3 inventory (2026-12-26)
Paths: images in `firmware/X510XXSGEZI3/images/` (lz4 decompressed; `super.raw.img` raw, logical images in `images/lp/`), unpacked boot images in `firmware/X510XXSGEZI3/unpacked/`, extracted EROFS in `firmware/X510XXSGEZI3/fs/{vendor,odm,vendor_dlkm,system_dlkm}`. Tools: `tools/fwinfo.py` (PIT / DTBO / LP parser, our own), AOSP `mkbootimg/unpack_bootimg.py` and `avb/avbtool.py` (`~/android/tools`), erofs-utils 1.8.10 built from kernel.org (`~/android/tools/erofs/bin`).

### Partitions (PIT `GTS9FEWIFI_EUR_OPEN.pit`, 46 entries, block = 4096 B, UFS)
| Partition | Size | | Partition | Size |
|---|---|---|---|---|
| BOOT | 64 MiB (16384 blk) | | DTBO | 8 MiB |
| INIT_BOOT | 16 MiB | | VBMETA / VBMETA_SYSTEM | 64 KiB each |
| VENDOR_BOOT | 32 MiB | | METADATA | 32 MiB |
| RECOVERY | 96 MiB | | SUPER | 3129344 blk = **12817793024 B** |
| RADIO (modem.bin) | 80 MiB | | CACHE | 400 MiB |
| PRISM / OPTICS / OMR | 1200 / 30 / 50 MiB | | USERDATA | rest |
Protected, never written by the port: BOOTLOADER, EFS, SEC_EFS, CPEFS, PERSISTENT, KEYSTORAGE, HARX, PARAM/UP_PARAM, UH/UHCFG, LDFW/TZSW/TZAR, PIT.

### Super / LP (`tools/fwinfo.py lp`)
LP metadata v10.0, metadata_max_size 65536, **2 metadata slots**, block device `super` 12817793024, group **`group_basic`** max **12813598720**. Partitions: system 8479666176, product 2080251904, vendor 1089703936, odm 1388544, system_dlkm 348160, vendor_dlkm 348160 (sum 11651706880). **No `system_ext` partition** in stock (repo A omitting it matches stock; whether our build adds one is a Phase 3 decision). All logical partitions are **EROFS**. Repo A's `BOARD_SUPER_PARTITION_SIZE 9126805504` is wrong; repo B's `12817793024` is right.

### Boot images (`unpack_bootimg.py`)
- `boot`: header **v4**, kernel only (39356928 B), no ramdisk, os 13.0.0, patch 2026-09.
- `init_boot`: header **v4**, generic ramdisk only (snapuserd, `system/etc/ramdisk/build.prop`).
- `vendor_boot`: header **v4**, page 4096, kernel/ramdisk/tags load 0x10008000/0x10000000/0x10000000, dtb addr 0x11f00000, cmdline `bootconfig loop.max_part=7`, vendor bootconfig `buildtime_bootconfig=enable`. Two ramdisk fragments: `vendor_ramdisk00` (type platform: fstab, e2fsck, touch/pen firmware `nt36523_gts9fe_csot*.bin`, `tsp_himax`, `w9021_gts9fe.bin`, `keyboard_stm`) and `vendor_ramdisk01` name **`dlkm`** (type 3, 280 modules).
- `recovery`: header **v2**, page 4096, same kernel as boot (byte-identical), cmdline `bootconfig buildtime_bootconfig=enable loop.max_part=7`, recovery_dtbo 542112 B, dtb 239652 B.
- Product name field `SRPWD26C016`.
- Kernel: **`Linux version 5.15.189-android13-3-33478785 (dpi@SWDM8607) (Android (8490178, based on r450784d) clang version 14.0.6 … LLD 14.0.6) #1 SMP PREEMPT Tue Sep 8 15:53:25 KST 2026`**. Module vermagic `5.15.189-android13-3-33478785 SMP preempt mod_unload modversions aarch64`. **Open question:** source `build.config.common` says `KMI_GENERATION=8` but the stock uname has `android13-3`; resolve when our build reproduces the string.
- vendor_boot `modules.load`: 280 modules (full list in `unpacked/vendor_boot/vendor_ramdisk01_x/lib/modules/modules.load`). Includes both panels (`mcd-panel-nt36523n_gts9fe_csot`, `mcd-panel-hx83102j_gts9fe_boe`), touch `novatek_ts_nt36523`, `himax_ts_83xxx_spi`, pen `wez01`, `fingerprint`, `shub`/`nanohub`, `cs35l45`, `scsc_wlan`/`scsc_bt`, cameras `is-cis-hi1337`, `is-cis-imx355`, `is-actuator-dw9808`, `sec_nfc`, `stm32_pogo_v3` (keyboard cover), and **CP/GNSS: `cpif`, `shm_ipc`, `mcu_ipc`, `gnss_mbox`, `gnssif`, `dev_ril_bridge`**.
- vendor_dlkm: only `input_booster_lkm.ko` and `a96t396.ko` (grip sensor). system_dlkm: no modules.
- **CP note:** a Wi-Fi tablet that still ships `modem.bin` (RADIO), CP_DEBUG and CPEFS and loads cpif/gnssif. GNSS very likely runs through the CP. Do not drop CP pieces without testing GNSS (Phase 3, item 4).

### DTB / DTBO
- `dtbo.img`: DT table, page 2048, 3 entries: custom0/custom1 = `0x0/0x0`, `0x1/0x3`, `0x4/0x20` (matches DTS `dtbo-hw_rev`). Entries extracted to `unpacked/dtbo/entry{0,1,2}.dtb`.
- vendor_boot `dtb`: DT table with 1 entry, custom0/custom1 = `0x0/0xff`. Confirmed.

### AVB
`vbmeta`: SHA256_RSA4096, **rollback index 0**, flags 0. Chains `dtbo` (loc 1), `prism` (loc 2), `optics` (loc 3). Hash descriptors: boot, **bootloader, fld, harx, init_boot, keystorage, ldfw**, recovery, tzsw, vendor_boot. Hashtree: odm, product, system, system_dlkm, vendor, vendor_dlkm. Props: boot/vendor os_version 13, system os_version 16, security_patch **2026-09-05** for all. `vbmeta_system`: same key, rollback 0, hashtrees for the same 6 logical partitions. **Phase 4 issue:** stock vbmeta also covers bootloader/harx/keystorage, so our vbmeta strategy (disabled flags vs our own key with chained descriptors) must keep the bootloader happy. Check how other unlocked Exynos devices handle this before flashing.

### Stock fstab (`vendor_ramdisk00/first_stage_ramdisk/fstab.s5e8835`)
Logical: system/vendor `avb=vbmeta_system` + `avb_keys=` (GSI keys); system_dlkm/vendor_dlkm/product/odm `avb`. Data: f2fs, `inlinecrypt`, `checkpoint=fs,,fscompress` (**the typo is in Samsung's own fstab**), `fileencryption=aes-256-xts:aes-256-cts:v2+inlinecrypt_optimized+wrappedkey_v0`, `metadata_encryption=aes-256-xts:wrappedkey_v0`. Also mounts efs, cpefs (nofail), cache, prism/optics (ro, nofail), keystorage/harx (emmc). Vold: USB `13200000.usb*`, microSD `100e0000.dwmmc2/mmc_host*`.

### Vendor props / VINTF
- `ro.vendor.build.fingerprint=samsung/gts9fewifixx/gts9fewifi:13/TP1A.220624.014/X510XXSGEZI3:user/release-keys`, `ro.vendor.build.security_patch=2026-09-05` (**use for `VENDOR_SECURITY_PATCH`**), `ro.board.platform=erd8835`, `ro.soc.model=s5e8835`, `ro.board.first_api_level=33`, `ro.vndk.version=33`, vendor manifest **target-level 7**. The vendor stayed on Android 13 (API 33) in One UI 8.5.
- Stock HALs (from `vendor/etc/vintf/manifest*.xml`): audio HIDL 7.1, effect 7.0, Samsung audio AIDL; BT HIDL 1.1 (+ Samsung BT 2.0, BT audio AIDL); camera provider AIDL 1 (`internal/0`); **composer HIDL 2.4**; allocator/mapper **4.0**; c2 HIDL 1.2 (`default`, `default0`); OMX 1.0 (32-bit); gatekeeper HIDL 1.0; keymint AIDL 2 (+ secureclock, sharedsecret, RKP); fingerprint AIDL 2; face AIDL 2; gnss AIDL 2 (+ Samsung gnss 3); health AIDL 1; lights AIDL; memtrack AIDL; NN AIDL 4 (`enn`); power AIDL 2; sensors HIDL 2.0 multihal; soundtrigger 2.3; thermal HIDL 2.0; usb HIDL 1.3; wifi HIDL 1.6, supplicant/hostapd AIDL; drm clearkey + widevine AIDL; radio entries present (wifi-only manifest `radio_manifest_wifionly.xml`); many Samsung extras (tlc.kg, hdm, iccc, ucm, vaultkeeper, drk, engmode, authfw, skpm, fkeymaster, hyper, snap, sysinput, epic, ExynosHWCServiceTW, SbwcDecomp).
- 32-bit: stock vendor has 278 libs in `vendor/lib` (446 in lib64). Only 3 32-bit executables: `boringssl_self_test32`, `android.hardware.cas@1.2-service-lazy`, `android.hardware.media.omx@1.0-service`. **Decision (user, 2026-12-26): 64-bit-only**, like s5e8825-common. Drop OMX and the 32-bit CAS service and do not extract `vendor/lib/*`. 32-bit-only apps will not run.

### Repo A blob list vs 8.5 (repo A = `X510XXU5BXGE`, Android 14)
1148 entries (1119 vendor, 3 odm, 26 under bare `etc/`/`lib/`/`lib64/` = system). Of 1122 vendor/odm entries: **985 still present, 137 gone** in 8.5 (e.g. `lib_SoundAlive_SRC384_ver320.so`, many `wifi/mx140/debug` moredump files). **634 files in 8.5 vendor/odm are not in repo A's list.** 212 of repo A's entries are 32-bit `vendor/lib`. Conclusion: regenerate the list from 8.5 against the s5e8825-common layout, not from repo A. Diff lists: scratchpad `blobdiff_missing.txt`, `blobdiff_new.txt` (regenerate with the script in the session if lost).

### s5e8825-common HALs vs s5e8835 stock (first pass; Phase 3 verifies each)
| s5e8825-common | Stock s5e8835 | Plan |
|---|---|---|
| audio@7.1-impl, effect@7.0 (source) + Samsung blobs | HIDL 7.1 / 7.0 + Samsung audio AIDL | reuse with changes (CS35L45 amp, mixer paths from stock) |
| bluetooth-service.samsung, bluetooth.audio-impl | BT HIDL 1.1 (SCSC) | reuse from source (hardware/samsung_slsi/libbt) |
| camera.provider-service.samsung | camera provider AIDL 1 | reuse with changes (HI1337/IMX355 stock camera blobs) |
| composer.hwc3-service.slsi (source, slsi-linaro graphics) | composer HIDL 2.4 blob | reuse with changes; needs `BoardConfig8835.mk` (s5e8835-dev has one to reference) |
| allocator@4.0 / mapper@4.0 | 4.0 | reuse |
| samsung.hardware.media.c2-service | c2 HIDL 1.2 | reuse with changes (codec2 for 8835 MFC) |
| gatekeeper-service.teegris | HIDL 1.0 (TEEGRIS) | reuse (verify TA names in stock) |
| keymint-service.samsung | keymint AIDL 2 | stock blob / reuse (Phase 3 check) |
| gnss@2.1-service.samsung | gnss AIDL 2 + Samsung gnss 3 | **stock blob likely needed** (CP-based GNSS) |
| health-service.samsung(+recovery) | health AIDL 1 | reuse |
| memtrack-service.samsung-mali | memtrack AIDL | reuse |
| neuralnetworks@1.3-service.eden-drv | NN AIDL 4 `enn` | stock blob or drop (decide later) |
| power-service.pixel-libperfmgr | power AIDL 2 | reuse with new powerhint for 8835 |
| sensors-service.samsung-multihal | sensors HIDL 2.0 multihal | reuse with stock sensor sub-HAL |
| usb-service.samsung, usb.gadget-service.samsung | usb HIDL 1.3 | reuse |
| vibrator-service.samsung | (none in stock manifest) | check whether the tablet has a vibrator (Phase 3) |
| wifi-service (source) + scsc wifi_hal | wifi HIDL 1.6 | reuse from source |
| lineage.touch-service.samsung | — | reuse (touch suspend/resume issue seen on GSI) |
| fingerprint (stock AIDL 2) | AIDL 2 | stock blob, side sensor, no UDFPS |
| drm clearkey + widevine | same | reuse clearkey, stock widevine |
| products/ril, udfps, aod | — | **remove** for gts9fewifi |
| products/sec_nfc | `sec_nfc.ko` loaded, `SEC_NFC_PRODUCT_N5` | check on the tablet whether NFC hardware exists |
| products/tablet | — | use |

### lineage-24.0 vs this vendor (checked after sync)
`hardware/interfaces/compatibility_matrices/compatibility_matrix.7.xml` is still present (allows `graphics.composer` HIDL 2.1-4 and composer3 1); `prebuilts/vndk/v33` and `system/sepolicy/prebuilts/api/33.0` are present. A target-level-7 / API-33 vendor is supported. (s5e8825 devices ship API 31 on this branch.) Upstream `hardware/samsung_slsi-linaro/config` (`5120508`) has **no `BoardConfig8835.mk`**, as expected.

## Build machine (checked 2026-12-25)
| Check | Result | Required | Status |
|---|---|---|---|
| OS | Ubuntu 26.04.1, kernel 7.0.0-48 | — | ok |
| CPU | Xeon E5-2660 v4, 14C/28T | — | ok |
| RAM | 14 GiB usable | 16 GB | tight (expected) |
| Disk | 1 TB NVMe SSD (CT1000P3), ext4 `/`, 576 GB free (rechecked 2026-12-25 after user freed space; was 309 GB) | ~400 GB + 64 GB swap | ok (~110 GB margin) |
| Swap | `/swap.img` **64 GB** (resized 2026-12-25, still one fstab line) | ~64 GB on SSD | ok |
| ccache | installed (to be configured before the first build) | on | ok |
| repo | installed (Ubuntu `repo` 2.58) | — | ok |
| Host tools | adb, fastboot, heimdall, git 2.53, lz4, JDK 17, Python 3.14 present; `dtc` and `simg2img` installed; lpdump/lpunpack/avbtool/unpack_bootimg/mkdtimg come from the LineageOS build (no Ubuntu packages) | — | ok |
| AppArmor userns | `kernel.apparmor_restrict_unprivileged_userns = 1` | — | may break nsjail; **unchanged, ask first** |
| systemd-oomd | active | — | watch it during builds |
| Tablet on USB | `04e8:6860` in MTP mode; **not listed by `adb devices`** | adb | **blocked** |

## Existing work found (one search, 2026-12-25)
- **`s5e8835-dev` GitHub org: active, may change the plan.** It has an `android_device_samsung_a54x` tree (branch `17.0`, last push 2026-12-22, a crDroid/LineageOS-style tree with sepolicy, shims, fingerprint, vibrator and `extract-files.py`), `proprietary_vendor_samsung_a54x`, `android_kernel_samsung_s5e8835` (GKI/CFI work, 2026-12-03), and forks of `hardware/samsung_slsi-linaro/{config,graphics}` with `lineage-24.0` branches. **The config fork already contains `BoardConfig8835.mk`.** Whether it boots: UNVERIFIED. No common tree, A54 phone only.
  - **Decision (user, 2026-12-25): reference only.** Take individual commits (e.g. `BoardConfig8835.mk`, graphics fixes) with `git cherry-pick -x` and credit them under Sources. Not a base, and not synced wholesale.
- `ExynosEnclave/android_device_samsung_{a54x,a35x}`: "LineageOS-compatible", last push Nov 2024, so stale.
- `underdog54/android_kernel_samsung_gts9fewifi` (stock / android-14 / NinjaSU, 2024): old reference only.
- No LineageOS tree for gts9fewifi or gts9fe was found. Only TWRP (repo B) and GSIs.

## Kernel source status (checked 2026-12-25)
- `X510XXSGEZI3_kernel.tar.gz` (in this folder, same as the zip in ~/Downloads) is a **delta only**: 15 files. They are `s5e8835-gts9fewifixx_defconfig` plus security fixes in `drivers/hid/*`, `wacom_sys.c`, `f_accessory.c`, `sm5714-muic.c`, `security/ddar/dd_core.c`, `fs/crypto/fscrypt_ddar.c`, `net/tipc/msg.c` and `include/linux/hid.h`. No DTS, no drivers tree.
- Samsung's `X510XXSGEZI3_kernel.txt` says: "Download and unzip the kernel source of **X510XXUCEZE4**", then overlay the SGEZI3 delta. Build notes: `PLATFORM_VERSION=13`, `TARGET_SOC=s5e8835`, `LLVM=1`, `DTC_FLAGS="-@"`, clang **r450784d**, `make s5e8835-gts9fewifixx_defconfig`.
- **Full base downloaded (2026-12-25):** `SM-X510_16_Opensource.zip` (286 MB, in this folder) contains `Kernel.tar.gz`, `Platform.tar.gz` and the READMEs. The zip has no build code in its name or comment. It is **UCEZE4 by inference**: file dates are 2026-05-15 (delta 2026-09-17), and its gts9fewifi defconfig differs from the SGEZI3 one by exactly one line (`CONFIG_HID_PRIMAX=m` becomes not set). All 14 delta `.c/.h` files differ from the tree (small security fixes, 2–121 changed lines each). Exact build code: UNVERIFIED (ask what the Samsung site listed).
- Base tree facts: Linux **5.15.189**; `build.config.constants`: `BRANCH=android13-5.15`, `CLANG_VERSION=r450784e` (README and `build_kernel.sh` say r450784d); `build.config.common`: **`KMI_GENERATION=8`** (the brief expected 3 from One UI 7; 8.5 is generation 8).
- gts9fewifi files present: `arch/arm64/configs/s5e8835-gts9fewifixx_defconfig`, `arch/arm64/boot/dts/samsung/gts9fewifi/gts9fewifi_eur_open_w00_r0{0,1,4}.dts`, base `arch/arm64/boot/dts/exynos/s5e8835.dts`, `vendor_module_list_s5e8835_gts9fewifi.cfg` (14 lines), `vendor_boot_module_order_s5e8835.cfg` (27 lines). There is no dtbo.cfg in the tree.
- dtbo hw_rev ranges from the DTS: r00 `0x00–0x00`, r01 `0x01–0x03`, r04 `0x04–0x20`. This matches the brief's custom0/custom1 values. Tablet HW REV 4 uses the r04 overlay. Base dtb custom values (`0x0/0xff`): UNVERIFIED until the stock dtb is unpacked.
- Phase 2 import plan: UCEZE4 tree as one commit, then the SGEZI3 delta as a second commit. Extracted copy for inspection: scratchpad `osrc/kernel` (temporary, not the import).
- Correction to the task brief: `s5e8835-gts9fewifixx_defconfig` **does exist** in Samsung's official SM-X510 source. Repo A's name was right; only its prebuilt-kernel usage is wrong.
- Stock defconfig security features (from the SGEZI3 defconfig): `UH=y RKP=y KDP=y KDP_CRED=y`, `LTO_CLANG_THIN=y`, `CFI_CLANG=y` + `CFI_CLANG_SHADOW`, `MODULE_SIG=y MODULE_SIG_PROTECT=y MODULE_SIG_ALL=y` (sha1), `TRIM_UNUSED_KSYMS=y`. 2308 `=y`, 311 `=m`. Drivers seen: `DRM_SAMSUNG_DPU=m`, `SCSC_WLAN=m` (MAC from `/efs/wifi/.mac.info`), `SND_SOC_CS35L45=m`, `SEC_NFC=m` with `SEC_NFC_PRODUCT_N5` (NFC is in the defconfig of a Wi-Fi tablet; whether NFC hardware exists is UNVERIFIED, check on stock).

## Phase 2: kernel (2026-12-26)
Tree: `~/android/lineage/kernel/samsung/s5e8835`, branch `sep-16.0/stock` (local git, no remote yet):
- `f675bc7` Import SM-X510 kernel source X510XXUCEZE4 (unmodified, file modes normalised)
- `b4f8f82` Update to SM-X510 kernel source X510XXSGEZI3 (15-file delta)
- `7d51e6bfe` arm64: dts: s5e8835: fix strings mangled by decompilation
- `3c8b109e8` arm64: configs: split s5e8835-gts9fewifixx_defconfig
- `d9ceb2966` disable UH, RKP and KDP; `85393d80d` disable DEFEX; `0485c95ed` disable FIVE and PROCA; `e160c50a6` disable module signing; `91b461300` disable KNOX_NCM
- `c80dbb309` Add .gitignore for files generated in the source tree

Toolchain: AOSP **clang r450784d** (`~/android/toolchains/clang-r450784d`, from `platform/prebuilts/clang/host/linux-x86` branch `android13-release`). Its version string is identical to the one in the stock kernel. The LineageOS tree has no r450784d (only r416183b for kernels, and newer host clangs).

**Unmodified build (step 1), verified 2026-12-26:** out-of-tree `O=~/android/kbuild/stock-repro`, Samsung `build_kernel.sh` env (`LLVM=1 ARCH=arm64 TARGET_SOC=s5e8835 PLATFORM_VERSION=13 ANDROID_MAJOR_VERSION=t DTC_FLAGS=-@ DEPMOD=depmod`) plus `BRANCH=android13-5.15 KMI_GENERATION=3 LOCALVERSION=-33478785`. 9m38s at `-j16`, no errors (only Python 3.14 `SyntaxWarning`s from `scripts/crypto/ELF.py`).
- `kernel.release` = `5.15.189-android13-3-33478785`, same as stock.
- **Where the "3" comes from:** `scripts/setlocalversion` prints `-$(BRANCH)-$(KMI_GENERATION)$(LOCALVERSION)`. Samsung's build server passes `KMI_GENERATION=3` and `LOCALVERSION=-33478785`; `build.config.common`'s `KMI_GENERATION=8` is not used by plain `make`. Open question closed.
- `Image` 39356928 B, the same size as stock (bytes differ: build host/time/path strings).
- Modules: **282 built, the same 282 names** as stock vendor_boot (280) + vendor_dlkm (2). vermagic identical.
- **Symbol CRCs: all 15249 symbol imports of the 282 stock modules match our `Module.symvers`, 0 mismatches, 0 missing.** The ABI is identical to stock, so stock modules would load on our kernel (useful for one-part-at-a-time fault isolation).
- Device trees: Samsung's DTS files are decompiled output (flattened, no `#include`). There is no Makefile for `samsung/gts9fewifi`, so the overlays are compiled by hand with `dtc -@`. Three strings in `s5e8835.dts` were mangled by the decompile ambiguity (`"\0"` + digit read as an octal escape) and are fixed in `7d51e6bfe`. After the fix, decompiled `s5e8835.dtb` = stock vendor_boot dtb (0 diff lines) and `gts9fewifi_eur_open_w00_r00/r01/r04.dtbo` = stock dtbo entries 0/1/2 (0 diff lines, including `__symbols__`/`__fixups__`).

**Config split (step 3), verified:** `tools/split_defconfig.py` splits the savedefconfig form into `s5e8835_defconfig` (1082 lines) and `gts9fewifi.config` (71 lines: battery, camera sensors, charger, fingerprint, fuel gauge, hall, pogo keyboard, SM5714 MFD/MUIC/PDIC, NFC, panels, grip sensor, sound, touch/pen). `merge_config.sh -m` of both + `olddefconfig` gives a `.config` identical to Samsung's (2773 set options and all "is not set" lines).

**Security-disabled build (step 4), verified 2026-12-26:** `O=~/android/kbuild/lineage-cfg`, merged config, no BRANCH/KMI/LOCALVERSION. 9m34s, no errors. `kernel.release` `5.15.189-gc80dbb309339`; 282 modules (same names as stock); one vermagic for all; all 15249 module imports resolve against our `Module.symvers` with matching CRCs. **All 15249 imports of the stock modules also match this kernel's CRCs**, so stock modules stay ABI-compatible with the security features off (only the vermagic string differs; set `LOCALVERSION`/`BRANCH`/`KMI_GENERATION` to match if stock modules are needed for fault isolation).

**Toolchain question (step 5), tested 2026-12-26:** LineageOS's default kernel clang is `clang-r584948` (clang 22.0.0, `build/soong/cc/config/global.go` `ClangDefaultVersion`). A `make -k` build of the same tree/config with it (`O=~/android/kbuild/clang-default`) **fails with 124 errors before vmlinux**: 81 `-Wstrict-prototypes` (mostly the Samsung Mali wrapper `drivers/gpu/arm/exynos/*`), 14 implicit int, uninitialised variables (`exynos_usb_tpmon.c`, `sap_ma.c`, camera mcscaler, nt36xxx touch), enum mismatches (`sm5714_typec.c`), and 21 `ld.lld` errors that are all inline asm in `drivers/samsung/debug/sec_debug_test.c` (`fp-armv8` q-register stores). About 25 files, more may appear after vmlinux. LineageOS hosts only `clang-r416183b` (clang 12) for kernels, not r450784d. AOSP `platform/prebuilts/clang/host/linux-x86` branch `android13-release` (`f3480869e8ae`) contains `clang-r450784d`, but adding it to the tree clashes with LineageOS's own copy of that project (Android.bp/Soong files). Hosting r450784d as its own repo (LineageOS style, no Android.bp) needs **Git LFS**: 1.8 GB, 4 files over 100 MB (`libclang-cpp.so.14git` 180 MB, `liblldb.so.14.0.6git` 140 MB, `bin/clang-14` 130 MB, `libclang.so.13` 102 MB). **Decision (user, 2026-12-26): use r450784d, host it later.** Temporary manual step, also listed under Temporary workarounds: `TARGET_KERNEL_CLANG_PATH` points at `~/android/toolchains/clang-r450784d` (download command: `curl -L https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+archive/refs/heads/android13-release/clang-r450784d.tar.gz | tar -xz -C ~/android/toolchains/clang-r450784d`). To remove: the user creates a GitHub repo with Git LFS holding this toolchain, then add it to the local manifest at `prebuilts/clang/kernel/linux-x86/clang-r450784d` and point `TARGET_KERNEL_CLANG_PATH` there.

Security features, stock vs LineageOS s5e8825 (`LineageOS/android_kernel_samsung_s5e8825` `3d3bcf4`, `s5e8825_defconfig`):
| Option | Stock gts9fewifi | LineageOS s5e8825 | Plan |
|---|---|---|---|
| UH / RKP / KDP / KDP_CRED | y | UH not set (RKP/KDP gone) | disable |
| SECURITY_DEFEX | y | not set | disable |
| PROCA | y | absent | disable |
| FIVE | y | not set | disable |
| MODULE_SIG / MODULE_SIG_PROTECT | y | not set | disable |
| KNOX_NCM | y | not set | disable |
| TRIM_UNUSED_KSYMS | y | **y (kept)** | keep (all modules built together) |
| CFI_CLANG / LTO_CLANG_THIN | y | y | keep |

## Stock baseline (2026-12-26, tablet on stock 8.5 Magisk)
Saved read-only to `baseline/stock-X510XXSGEZI3/` (git-ignored; serials, em.did, ap_serial and MACs scrubbed): getprop, lshal, dumpsys -l, logcat -b all, dmesg, uname, /proc/modules, cmdline, bootconfig, mounts, by-name, vendor/odm VINTF manifests (vendor fragments were taken from the identical firmware build instead).
- uname `5.15.189-android13-3-33478785` (same as the firmware). Bootconfig has `lcdtype=5042752`, `mcd-panel.boot_panel_id=5042752`, `mcd-panel.board_rev=4`.
- **Panel on this tablet: CSOT** (`/sys/class/lcd/panel/lcd_type` = `CSO_4CF240`, id `4c f2 40`), so the NT36523 touch. BOE/HX83102J: no unit, untested.
- Display modes 30 / 60 / 90 Hz (SurfaceFlinger).
- **NFC: no hardware.** No `android.hardware.nfc` feature, no `/dev/sec-nfc`. `sec_nfc.ko` is loaded but unused (refcount 0). Drop `products/sec_nfc` and the NFC packages.
- **Vibrator: no hardware.** No vibrator feature, no `/sys/class/sec/motor` or `timed_output`. Drop the vibrator HAL.
- **Fingerprint:** `/sys/class/fingerprint/fingerprint` vendor `GOODIX`, name `GW39B`, type_check 6. Side sensor (features: fingerprint, face).
- **GNSS / CP:** `cpboot-daemon` (`cbd`) runs on stock although `ro.radio.noril=yes`; `/dev/umts_*` exist; GNSS runs through `gpsd` + `vendor.samsung.hardware.gnss-service` on `/dev/gnss_ipc`. Keep cbd, the RADIO firmware, gpsd and the GNSS HAL until GNSS is proven working in the port; only then test without CP.
- Input devices: `sec_touchscreen`, `sec_e-pen` (digitiser present without a pen), `hall`, `hall_logical`, `hall_wacom`, `grip_sensor_wifi`, `grip_notifier`, `gpio_keys`, `s2mpu15-power-keys`.
- Sensors (sensorservice): LSM6DSOTR accel/gyro, AK09918C magnetometer, VEML3235O light (+ CCT, auto brightness), Samsung hall IC, A96T3X6 Wi-Fi grip, plus Samsung virtual sensors.
- Cameras: 3 camera devices reported (back HI1337, front IMX355 per modules; third is likely a logical/aux device, UNVERIFIED).
- Wi-Fi enabled and BT on at capture time; audio flinger has output threads. Battery present, 100 %, USB charging seen in logcat.
- microSD: none inserted at capture time (`sm list-volumes` shows only private/emulated), slot UNVERIFIED on stock.
- Keyboard cover: none attached (`/sys/class/sec/sec_keyboard` absent at capture time).

## Hardware status table
Status values: WORKS (user-confirmed or log evidence), BROKEN, PARTIAL, UNTESTED, N/A.
| Item | Stock 8.5 | Port | Evidence / notes |
|---|---|---|---|
| Display 60/90 Hz, brightness | WORKS (modes 30/60/90) | UNTESTED | baseline dumpsys; screen cracked, compare faults with stock |
| Touch CSOT NT36523 | WORKS (user uses it) | UNTESTED | this tablet is CSOT |
| Touch BOE HX83102J | no unit | UNTESTED | cannot test |
| GPU | WORKS | UNTESTED | |
| USB / adb / MTP | WORKS (adb used for baseline) | UNTESTED | |
| Encryption / lock screen | WORKS | UNTESTED | FBE wrappedkey_v0 |
| Wi-Fi | WORKS (enabled at capture) | UNTESTED | |
| Bluetooth | ON at capture | UNTESTED | |
| Audio (CS35L45, mics, BT, USB) | output threads up | UNTESTED | per-path not checked yet |
| Charging / battery | WORKS (USB charging in logcat) | UNTESTED | |
| Sensors / rotation | sensors present | UNTESTED | |
| S Pen | digitiser present | UNTESTED | user has no S Pen |
| Fingerprint (Goodix GW39B, side) | to test on stock | UNTESTED | old ROM never set it up |
| Cameras (HI1337, IMX355) | 3 devices reported | UNTESTED | |
| Video decode/encode | | UNTESTED | |
| DRM (Widevine) | | UNTESTED | |
| GNSS | gpsd + HAL running | UNTESTED | via cbd/CP |
| microSD | slot UNVERIFIED | UNTESTED | no card at capture |
| Keyboard cover | | UNTESTED | none attached |
| Suspend / battery drain | | UNTESTED | |
| NFC | N/A (no hardware) | N/A | |
| Vibrator | N/A (no hardware) | N/A | |

## Phase 3: device trees (2026-12-26)
Repos (local branches, no remotes yet; cloned **with full LineageOS history** so original authorship is kept):
- `device/samsung/s5e8835-common` from `LineageOS/android_device_samsung_s5e8825-common` lineage-24.0 `e48357d`, branch `lineage-24.0-s5e8835`: `9fb8d23` rename; `1b0ca7b` split fingerprint out of phone (adds `/dev/goodix_fp` perms from stock); `b4670aa` drop phone/ril/udfps/aod/sec_nfc/st_nfc; `98e64c4` drop vibrator HAL; `fb9ee01` kernel env (`TARGET_SOC`, `PLATFORM_VERSION=13`, `ANDROID_MAJOR_VERSION=t`), clang r450784d path, vendor_dlkm load list; `c39477f` partitions (super 12817793024, group 12813598720, cache 419430400, init_boot 16777216 header v4); `2a9678c` shipping API 33.
- `device/samsung/gts9fewifi` from `LineageOS/android_device_samsung_a53x` lineage-24.0 `a450966`, branch `lineage-24.0-gts9fewifi`: `52023d3` rename; `c3dd7a1` device.mk for a Wi-Fi tablet (tablet + fingerprint products, density 280, no unify); `945cd27` identity + `VENDOR_SECURITY_PATCH := 2026-09-05`; `e7b0e66` dtbo.cfg + modules.load (280) + modules.load.vendor_dlkm (2).
- `hardware/samsung_slsi-linaro/config` branch `lineage-24.0-s5e8835`: `87153a7` add `BoardConfig8835.mk` (kernel 5.15; MFC decodes 10-bit so no `BOARD_UNSUPPORT_10BIT`; AFBC from `ro.vendor.ddk.set.afbc=1`; gralloc 4; HDR plugins `libhdr10p_meta_plugin_default`/`libhdr_plugin` as shipped in stock; scaler `mscl_votf` and a few display flags marked UNVERIFIED in the file).
- Kernel `7200d4ba4`: gts9fewifi overlays moved from `dtbo-y` (ignored by this kernel's Makefile.lib) to `dtb-y`, `DTC_FLAGS := -@` in the dts Makefile. `make dtbs` output = stock vendor_boot dtb + dtbo entries 0/1/2 (full decompile, 0 diff lines).

Stock facts used: CPU 4x Cortex-A78 (0xd41) + 4x Cortex-A55 (0xd05), dotprod; `ro.product.board`/`ro.hardware` = s5e8835; stock odm holds only build.prop and precompiled sepolicy (no odm partition built); stock blob names `camera.s5e8835.so`, `audio.primary.s5e8835.so`, `hwcomposer.s5e8835.so`, `libhdr_plugin.so` (no `libdpuhdr10p_*`).

**Blob list review (first pass, 2026-12-26):**
- s5e8825-common list (from A256BXXSEEZH9 + pins from a54x/a55x): 80 of 118 entries exist in the 8.5 vendor; s5e8825 `proprietary-files.device.txt`: 25 of 36; a53x device list: 17 of 103 (phone-specific: other cameras, NFC, per-model firmware). All lists are being rewritten for X510XXSGEZI3; no pins needed since everything comes from one firmware.
- `tools/blobdeps.py` computes DT_NEEDED closures over the stock vendor against LLNDK + VNDK v33 (`prebuilts/vndk/v33/arm64/configs`, 187 libs). camera.s5e8835.so needs 43 vendor blobs, gnss-service 1, Mali 2; **0 missing libraries** (vendor is self-contained). Symbol-level gaps are only visible after a build.
- 8.5 differences from s5e8825: camera is one `camera.s5e8835.so` (no libexynoscamera3/plugins); NN is the ENN stack (`libenn_*`), not eden, so the eden NN service and its blobs are dropped for now; GNSS is `gps.sh` -> `gpsd` + AIDL `vendor.samsung.hardware.gnss-service` (gnss-V2 + Samsung gnss-V3), no `gnss.bin`, no `gnss@2.1-impl`; Wi-Fi firmware `mx140.bin` + `mx140_*.hcf` (no `mx140_t.bin`); TEEGRIS rc is `teegris.rc` (not `teegris_v4.rc`); `/vendor/tee` has 26 files (`driver/`, `tui/`); SoundBooster `lib_SoundBooster_ver1130.so`; DQE has panel files for `nt36523n_gts9fe` and `hx83102j_gts9fe`. **8.5 ships fingerprint, face and camera unihal as signed vendor APEXes** (`com.samsung.android.biometrics.fingerprint.signed.apex`, `...face.signed.apex`, `...camera.unihal.signed.apex`, plus authfw TA and swcodec); how the LineageOS fingerprint/camera HALs use them is open.
- **s5e8825 blob fixups do not carry over:** the gpsd patch (`scripts/blob-patches/gpsd.py`) targets a gpsd with an appended `gnss.bin` at file offset 0x2daa30, which the 8.5 gpsd is not; 8.5 keymint libs already link `keymint-V2-ndk`/`secureclock-V1-ndk` (no `ndk_platform` renames); 8.5 sensor libs do not import `android::Thread::run` (no `libutils-v32` rewrite) but still need `libhidltransport.so` removed. Remaining fixups (libcrypto-v33, shims) to be decided from a symbol check after the first build.

**Blob lists and extraction (2026-12-26):**
- `s5e8835-common` `59d65a3` GNSS: stock AIDL service (android.hardware.gnss V2 + vendor.samsung.hardware.gnss V3 in the device manifest; gpsd blob patch deleted); `e10b740` drop the eden NN service; `40cd2fd` regenerate proprietary files (common list 109 entries, common device list 68, all verified present in X510XXSGEZI3); `8cd7d29` drop kernel from lineage.dependencies.
- `gts9fewifi` `c3bee59` regenerate proprietary files (25 entries: CS35L45, DBMD8, SoundBooster ver1130, HI1337/IMX355 setfiles, NT36523/HX83102J touch, STM32 keyboard, W9021 pen, A96T396 grip; touch/pen/keyboard firmware also to vendor_ramdisk as on stock, touch/pen to recovery), modem.bin as firmware; `121a7e1` drop NFC dependency.
- Extraction: `extract-files.py` (run with `PYTHONPATH=tools/extract-utils`) from `firmware/X510XXSGEZI3/dump` (symlinks to the extracted vendor/odm/vendor_dlkm/system_dlkm + modem.bin). Output committed as local repos `vendor/samsung/s5e8835-common` (`2cfd7c2`, 113 files) and `vendor/samsung/gts9fewifi` (`f46c310`, 98 files).
- **Correction:** Phase 1 marked `hardware/samsung` as present, but only the nested `hardware/samsung/nfc` project from the default manifest was there. `LineageOS/android_hardware_samsung` (`2a94607df4a5`) is now pinned in the local manifest and synced (Samsung AIDL HALs incl. fingerprint, camera, keymint, health, usb, touch, spen, and `vintf/samsung_framework_compatibility_matrix.xml`, which lists `vendor.samsung.hardware.gnss`).

**Low-RAM measure (user decision, 2026-12-26):** after the HWC fix, Soong analysis thrashed (46 min, 32 GB swap, soong_build at <1 core, ~5 GB/40 s swap traffic) and was stopped. `.repo/local_manifests/remove-unused.xml` (copy in `manifests/`) removes 110 projects no gts9fewifi build uses: hardware/qcom-caf (67), vendor/qcom (23), device/qcom (8), hardware/qcom (5), device/google (6; cuttlefish kept for platform_testing/tools/automotive/proxy, sdv_display_safety kept with the SDV stack); device/sample kept (TelephonyProviderTests needs sample_apns_conf), hardware/broadcom (2), hardware/ti. system/software_defined_vehicle and packages/services/display_safety were removed at first but are kept (platform_testing's SDV tests reference them). hardware/nxp and hardware/st were also removed at first but are kept: system/sepolicy's service_fuzzer_bindings.go requires their fuzzers (e.g. `nfc_service_fuzzer`, Soong panic otherwise); all 47 fuzzers it lists are defined in the trimmed tree. None is referenced by our trees; `device/generic` and `cts` kept. Effect: this checkout builds Exynos/gts9fewifi only. Undo: delete the file, `repo sync`. Build jobs switched from `-j4` to `-j$(nproc)` (28) at the user's request; if a build is killed, check OOM first and lower jobs.

**First LineageOS build rounds (target `kernel`, `breakfast gts9fewifi` = lineage_gts9fewifi-userdebug), 2026-12-26:**
- Memory: early rounds failed within 2 min (soong_build peak 10.5 GB). Once the blob/module errors were gone, full Soong analysis took **16m27s with ~26 GB in swap** (14 GiB RAM; "memory stall ~600 ms/s"), no OOM kill (`journalctl -k`, `systemd-oomd` clean). Workable but slow; analysis is cached afterwards.
- Round fixes (each its own commit): `f62d61d` add `vendor.samsung.libcolor.custom` (needed by libhdr_plugin) and `vendor.samsung.hardware.keymint-V2-ndk` (found by a closure over all 53 listed ELFs; everything else is source-built or listed); `98ad4cb` ENN GPU lib `replace_needed libOpenCL -> libGLES_mali` (libOpenCL is only a symlink); `a57f35f` + config `2c47dfe` stock `libhdr_plugin.so` extracted as module `libhdr_plugin_s5e8835` (source module `exynos/libhdr:libhdr_plugin` has the same name); `b9963b4` **stock KeyMint V2 service** instead of the s5e8825 V1 source service (which re-declares Samsung's SKeyMint10Device for V1): installed as `android.hardware.security.keymint-service.samsung`, rc path fixed up, keymint/secureclock/sharedsecret in the manifest, `hardware_keystore_V2.xml` (stock feature version 200), keymint ELFs -> `libcrypto-v33`; AOSP keymaster libs (libkeymaster_portable, libpuresoftkeymasterdevice, ...) come from source: **ABI vs the Android 13 blobs UNVERIFIED, check keystore/lock screen on device**.
- HWC: `hardware/samsung_slsi-linaro/graphics` branch `lineage-24.0-s5e8835`: `adde0a5` add `libhwc2.1/platform/s5e8835` (copy of current s5e8825 at `9238b4f`; s5e8835 DPP layout decoded from DTS `drmdpp` attr masks is identical: G, VGRFS, GF, VGS, GF, VG, G, VGFS); `2107126` 8 DECON windows (DTS `max_win = <0x08>`, `cal_qt` `MAX_WIN_PER_DECON 8`). s5e8835-dev `8874d659f2da` (older s5e8825 copy) used only as a reference; its UDFPS commits do not apply.

**Config review without full builds (2026-12-26, values read read-only from the tablet on stock 8.5):**
- fstab (`configs/init/fstab.s5e8835.in`): matches stock for data encryption (f2fs, inlinecrypt, wrappedkey_v0, metadata encryption), efs/cpefs/metadata/cache, microSD `100e0000.dwmmc2`, USB `13200000.usb`. No change.
- CPU: the device has **two** cpufreq policies: policy0 = CPU0-3 (533-2002 MHz), policy4 = CPU4-7 (533-2400 MHz). Stock init writes policy7/cluster2, which do not exist. `/dev/cluster0_*`, `/dev/cluster1_*` exist. `b915751`-amended init commit: governor on policy0/4, stock cpusets (foreground 0-2,4-7; background/system-background/abnormal 0-2), surfaceflinger 4-7 (derived).
- Power (`c6bada0`): GPU table 221000..949000, MIF 421000..3172000 (default max now 3172000 instead of capping at 2093000), big step 2304000 instead of 2288000; all powerhint nodes exist on the device. Boost tuning UNVERIFIED.
- Health (`7c50e96`): `battery/charging_enabled` does not exist; charging control via `batt_slate_mode` (0 = charge, 1 = buck off, not bypass). Needs sepolicy.
- USB gadget `13200000.dwc3` confirmed (`/sys/class/udc`). Touch cmd_list has `glove_mode`, `aot_enable`, `dead_zone_enable`, `spay_enable`, `set_grip_data`.
- gts9fewifi: `2f57a46` stock `mixer_paths.xml`; `80407f4` drop a53x AMOLED displayconfig; `5730a39` drop A53 init rc (UDFPS mask, eSE), BT name "Galaxy Tab S9 FE" (stock), drop UDFPS sensor location.
- Overlays (gts9fewifi): `4a837c9` stock power profile (from vendor `framework-res__auto_generated_rro_vendor.apk`, decompiled with aapt2; 4+4 clusters, battery 7760 mAh; CPU tables identical to the device's cpufreq tables); `7492a87` Wi-Fi tablet values: no cutout/rounded corners (stock reports none), refresh 60 default / 90 peak, `config_voice_capable=false` (stock DisableVoiceCapableOverlay) + no SMS/mobile data/SIM slots/EAP-SIM (as gta4xlswifi), stock vendor RRO flags (Wi-Fi display, hotswap, 4 users, ...), Settings hides call volume/emergency gesture/SIM info, names "Galaxy Tab S9 FE"; UDFPS/cutout SystemUI overlay removed. Not taken: stock `config_availableColorModes [0,1,2,3]` (depends on HWC color mode support, check at runtime). Common overlays (s5e8825) are generic and kept.
- sepolicy/GNSS pass: `dcf0234` start `gpsd -c /vendor/etc/gnss/gps.cfg` directly (stock `gps.sh` only picks debug configs), `gps.sh` dropped, extraction output checked; `af5f7da` label stock AIDL `vendor.samsung.hardware.gnss-service` (`hal_gnss_default_exec`) and `vendor.samsung.hardware.gnss.ISehGnss/default` (`hal_gnss_service`), the SLSI policy only matches HIDL `gnss@X.Y-service`; `ce8f5d5` `batt_slate_mode` writable under the real path `/devices/platform/samsung_mobile_device/samsung_mobile_device:battery/power_supply/battery` (SLSI only labels it under `/devices/platform/battery`); `e051c21` drop rild/nfc/hal_nfc_default (dontaudit-only). Already covered by `device/samsung_slsi/sepolicy`: cbd, gpsd, keymint `.samsung` service, `/dev/goodix_fp`, tzdaemon/tzts_daemon, sensor hub paths (same `/sys/devices/platform/shub/iio:deviceN` on the device). `/vendor/tee` has the default `vendor_file` label. Open: fingerprint (8.5 ships it as a signed vendor APEX) and real denials, which need a booted permissive build.
- Small configs: `3afd8ac` ueventd gets 48 nodes from the stock ueventd.rc that the s5e8825 list lacked (38 camera pipeline video nodes, Wi-Fi DPD `slsi_wlan_dpd_mmap_0`, tsmux, repeater, ion, dsp, ssp, camellia_iwc, umts_ramdump0; modem data/FRP/PROCA nodes left out); `6a90e40` props: `use_color_management=0` as on stock, eden props dropped (BT class `90,2,12`, BT profiles, HDR/wide-colour, GLES 3.2 already match stock). Recovery init (USB controller `13200000.dwc3`) and task_profiles (cpuset groups only; CPU ranges come from the init rc) need no change.
- **Static Phase 3 review complete.** Remaining Phase 3 work needs builds (blocked on RAM upgrade): finish Soong analysis, symbol check of the 8.5 blobs (libcrypto-v33 / shims / keymaster ABI), fingerprint APEX handling, then image builds and the stock comparison (Phase 4).

**Static symbol check (2026-12-27, `tools/symcheck.py`, no build needed):** checks the extracted blobs (fixups applied) against LLNDK ABI dumps (`prebuilts/abi-dumps/platform/current`, 48 libs), former-VNDK dumps (newest `vndk/<N>` per library: 202604/34/33, 172 libs; approximation of today's source-built vendor variants, since VNDK is retired and `BOARD_VNDK_VERSION` is cleared on lineage-24.0) and `hardware/lineage/compat` prebuilts (23). Result: **37 of 56 blobs fully checkable, no real unresolved symbols.** Only hits: `lib_SamsungRec_07010`, `lib_SoundAlive_SRC384_ver330`, `lib_SoundBooster_ver1130` (NEEDED only libc/libm/libdl/liblog or just liblog; their C++/libc symbols come from the audio HAL process that dlopens them; same pattern as on s5e8825). `libsensorlistener.so` imports `_ZN7android6Thread3runEPKcim`, which current libutils exports (`Threads.cpp`: `run(const char*, int32_t, size_t)`), so no `libutils-v32` shim. 19 blobs depend on libraries built from source here (Exynos libion_exynos/libexynos*/libcsc/libhwjpeg, libuniapi/libepicoperator/thermal shims, keymaster support libs, HIDL sensors/keymaster interfaces) and can only be checked after a build.

**Fingerprint (static analysis, 2026-12-27):** the 8.5 `com.samsung.android.biometrics.fingerprint.signed.apex` payload is a 270 KB ext4 image containing only `apex_manifest.pb` (no binaries/libs/TAs), so it is not needed. Stock service `vendor.samsung.hardware.biometrics.fingerprint-service` links `libsfp_sensor.so`. The LineageOS HAL (`hardware/samsung/aidl/fingerprint/LegacyHAL.cpp`) dlopens `libbauthserver.so` or `libsfp_sensor.so`; `libsfp_sensor.so` exports 12 of the 13 `ss_*` functions it looks up, all except `ss_fingerprint_enumerate`, which the HAL treats as optional (`Session::enumerateEnrollments` falls back to reading `User_%d_%dtmpl.dat` files). `s5e8835-common` `c80513e` adds `libsfp_sensor.so`, `libsfp_teegw.so` (TEE gateway via libteecl), the linked sensor-vendor libraries (`libgf_in_system_lib` Goodix, `libegis_fp_normal_sensor_test`, `libqfp_sensortest`, `libsynaFpSensorTestNwd`) and `vendor.samsung.hardware.biometrics.fingerprint-V1-ndk.so`; vendor `0c1cdb5`. Symbol check: all checkable, no unresolved symbols (libsfp_sensor only waits on the frozen AOSP biometrics AIDL libs built from source). Sepolicy already covered by `device/samsung_slsi/sepolicy` (fp_sensor_device rw, teegris_use, biometrics data, sysfs_fingerprint). Fingerprint TA in `/vendor/tee` is shipped. Runtime: UNTESTED.

**Bootloader-version dependency (flagged):** `ro.boot.bootloader` = `X510XXS8CYG1` (the swapped One UI 7 sboot) while TrustZone (tzsw/tzar) is X510XXSGEZI3. a53x's `products/unify` bind-mounts TEE trusted apps from `/vendor/firmware/tee/${ro.boot.bootloader}`; doing that here would pair One UI 7 TAs with 8.5 TrustZone. We ship the stock 8.5 `/vendor/tee` (23 TAs on the tablet) directly and do not use unify. Anything else keyed on `ro.boot.bootloader` must be checked the same way.

## Phase 5 flash plan (prepared 2026-12-26, nothing flashed yet)
Evidence:
- Official LineageOS a53x (same Samsung Exynos bootloader family) install flow, from the wiki source `LineageOS/lineage_wiki` (`_includes/templates/recovery_install_samloader_rs.md`, `_data/devices/a53x.yml`; wiki.lineageos.org itself returns 403 to automated fetches): unlocked bootloader, device on a pinned firmware (`required_bootloader` per model, `before_install: needs_specific_android_fw`), flash **only `recovery.img` to `RECOVERY`** in Download Mode with samloader-rs (`samloader flash --partition RECOVERY recovery.img --no-reboot`), then reboot straight into recovery (Vol Down + Power ~8-10 s until black, then Vol Up + Power with USB connected), otherwise stock restores its recovery. No separate vbmeta flash.
- **The tablet's current vbmeta (read-only dump) already has `Flags: 3`** (verification + hashtree disabled), Samsung key `b6924fd4…`, rollback 0; stock X510XXSGEZI3 vbmeta has `Flags: 0`. `vbmeta_system` on the device: flags 0. So the bootloader already boots modified images (as with the Magisk boot image), and a custom recovery can be flashed alone.
- Our build: `BOARD_AVB_MAKE_VBMETA_IMAGE_ARGS := --flags 3`, `BOARD_AVB_RECOVERY_ALGORITHM := NONE`, rollback 0 (as s5e8825-common). The ROM package brings its own vbmeta.

Plan (each write step needs the user's OK with the exact command, per rule 1):
1. Before flashing: run `tools/compare_images.py firmware/X510XXSGEZI3/images out/target/product/gts9fewifi` and explain every difference; check our `recovery.img` <= 100663296 bytes, header v2, rollback 0.
2. Recovery only: heimdall (installed) or samloader-rs, `RECOVERY` partition. Undo: flash stock `recovery.img` from the X510XXSGEZI3 AP (same command), or the full way-back set.
3. Boot recovery immediately; confirm display, touch (CSOT/NT36523), adb, and that Download Mode still works.
4. Then the ROM via recovery (format data, `adb sideload`).
Way back: `firmware/sboot-swap/BL_X510XXSGEZI3_sboot-X510XXS8CYG1.tar.md5` + stock 8.5 AP + HOME_CSC (keeps data) / CSC (wipes). Never the plain 8.5 BL.

## Recovery build attempt on 16 GB (started 2026-12-27)
- Machine: 14 GiB usable RAM (old 16 GB stick; new 32 GB ECC REG not installed yet), 64 GB `/swap.img` on ext4 NVMe, 28 threads, 293 GB free, bash. All repos clean and pushed; vendor repos, kernel, device trees, slsi-linaro/config + graphics on `lineage-24.0-s5e8835`, clang r450784d in `prebuilts/clang/kernel/linux-x86/` all present.
- **Step 4, standalone kernel (no Soong), verified:** `~/android/build-kernel-standalone.sh` (merged `s5e8835_defconfig` + `gts9fewifi.config`, in-tree clang r450784d, `TARGET_SOC`/`PLATFORM_VERSION`/`ANDROID_MAJOR_VERSION` as in BoardConfigCommon): 9m24s at `-j16`, peak RSS 6.9 GB, no errors; `kernel.release` `5.15.189-g6c0b9ace1cea`; 282 modules; `make dtbs` output = stock dtb and dtbo entries 0/1/2 (0 diff lines).
- **Run 1 of `~/android/build-recovery.sh` (user's terminal, 2026-12-27):** first attempt stopped immediately because `$(BUILD_TOP)` is not yet defined when BoardConfigCommon is read (path became `/prebuilts/...`); fixed in `s5e8835-common` `eca5bd4` (`$(abspath ...)`, as `vendor/lineage/config/BoardConfigKernel.mk` defines BUILD_TOP), verified with `breakfast` (`lineage_gts9fewifi-cp2a-userdebug`). Second attempt: **Soong analysis completed in 40m18s** on 14 GiB + swap (memory stalls ~0.5-0.8 s/s, never killed), then kati failed: `assemble_cvd` (device/google/cuttlefish) requires `bootloader_{crosvm,qemu}_{aarch64,x86_64}`, `cvd_avb_pubkey_rsa{2048,4096}`, `extract-ikconfig`, all defined in `device/google/cuttlefish_prebuilts`, which the low-RAM manifest had removed. Restored `cuttlefish_prebuilts` (and its companion `cuttlefish_vmm`); `remove-unused.xml` now removes 110 projects. Not bypassed with BUILD_BROKEN_MISSING_REQUIRED_MODULES. "Build sandboxing disabled due to nsjail error" is AppArmor's unprivileged-userns restriction; the build continues without the sandbox, setting unchanged.
- **Run 2 (user's terminal):** Soong analysis 52m06s, kati passed the cuttlefish check and stopped at `overriding commands for target out/target/product/gts9fewifi/vendor/lib64/libhdr_plugin.so`: the source `hardware/samsung_slsi-linaro/exynos/libhdr:libhdr_plugin` and our stock prebuilt (stem `libhdr_plugin`) both install to the same path, even though nothing links the source one (no stock blob NEEDs libhdr_plugin.so; the HWC links `BOARD_LIBHDR_PLUGIN`). Fixed in `s5e8835-common` (install as `libhdr_plugin_s5e8835.so` with `FIX_SONAME`, as s5e8825 does with `libhdr_plugin_exynos8825.so`); vendor regenerated, SONAME checked.
- **Run 3:** reached ninja after all analysis/kati (4h40m incl. analysis) and was killed at 20:33:40 by **systemd-oomd** (`Killed .../kitty-125127-0.scope due to memory pressure ... 67.46% > 50.00%`; scope peak 13.6 GB RAM, 32.7 GB swap), not by the kernel OOM killer and not a build error.
- **Run 4 (user stopped systemd-oomd service+socket with the user's OK, `-j1`): `recoveryimage` BUILT** (`build completed successfully (02:10:06)`, 12149 ninja steps). `out/target/product/gts9fewifi/recovery.img` = 100663296 bytes. **It builds; it has not been booted.** systemd-oomd must be restarted afterwards (`sudo systemctl start systemd-oomd.socket systemd-oomd.service`).
- **Comparison with stock X510XXSGEZI3 recovery.img** (`tools/compare_images.py` + manual checks): header v2 = stock; size fits the 96 MiB partition; kernel load 0x10008000 = stock; DTB table (1 entry 0x0/0xff) and recovery DTBO table (0/0, 1/3, 4/0x20) and their decompiled contents identical (0 diff lines; reported size difference is only page padding); same 280 module names and identical load order (ours lists names without `.ko`); vermagic `5.15.189-g6c0b9ace1cea` (our kernel); touch (CSOT/BOE) and pen firmware present; recovery.fstab paths correct; AVB footer unsigned (`NONE`), rollback 0 (stock: Samsung RSA4096, rollback 0; device vbmeta flags=3). Expected differences: OS version/patch 17.0.0/2026-12 vs 13.0.0/2026-09, kernel size (our config), LineageOS recovery ramdisk (609 vs 493 files). **Differences fixed before any flash:** page size 2048 vs 4096, ramdisk/tags/dtb at 0x11000000/0x10000100/0x11f00000 vs 0x10000000 (mkbootimg defaults), cmdline `bootconfig` vs `bootconfig buildtime_bootconfig=enable loop.max_part=7` -> `s5e8835-common` `d84f226` (verified with get_build_var); keyboard cover STM32 firmware missing from recovery -> `gts9fewifi` `9bf5bc5`, vendor `1236f38`. Needs a rebuild and a new comparison.
- **Run 5 (rebuild with the layout fixes, oomd stopped, `-j1`, 2026-12-28): built** (`build completed successfully (01:12:54)`, final ninja 29 steps). New comparison with stock X510XXSGEZI3 recovery: **all header fields now match** (v2, page 4096, kernel 0x10008000, ramdisk/tags/dtb 0x10000000, cmdline `bootconfig buildtime_bootconfig=enable loop.max_part=7`); size 100663296 = partition; dtb (1 entry) and recovery_dtbo (3 entries) decompiled with `dtc -s`: 0 diff lines (header size difference 239652/241664 and 542112/542720 is table padding only); 280 `.ko`, load order identical to stock `modules.load.recovery`; vermagic `5.15.189-g6c0b9ace1cea`; recovery firmware (keyboard_stm x2, NT36523 CSOT x2, HX83102J, W9021) **byte-identical** to stock; AVB footer: algorithm NONE, rollback 0, flags 0 (stock RSA4096, rollback 0; device vbmeta flags=3, so not verified). Remaining differences are expected: OS 17.0.0/2026-12 vs 13.0.0/2026-09, kernel size 39221760 vs 39356928 (our config), ramdisk 838 vs 706 files (LineageOS recovery), recovery.fstab is LineageOS's. **It builds and matches stock layout; it has not been flashed or booted.** Flash waits for the user's OK (heimdall `--RECOVERY`, undo = stock GEZI3 recovery.img).
- **2026-12-28, with the user's OK: flashed** `heimdall flash --RECOVERY recovery.img --no-reboot` (image sha256 `4982ec6c11d6517b...`, only RECOVERY written, "RECOVERY upload successful"), then Vol Down+Power -> Vol Up+Power straight into recovery. **LineageOS recovery boots on the tablet; touch works (user-confirmed).** adb in recovery: device listed but `unauthorized` (no key prompt possible in recovery); to investigate. Undo: same command with stock `firmware/X510XXSGEZI3/images/recovery.img`.
- **Recovery adb fix (`gts9fewifi` `c592994`, opt-in):** recovery adbd has `ro.adb.secure=1` (vendor/lineage/config/common.mk for userdebug), cannot show the prompt, and `bootable/recovery/recovery_main.cpp` only copies `/data/misc/adb/adb_keys` to `/adb_keys`, which fails while stock FBE userdata is present. `PRODUCT_ADB_KEYS` does not help (Soong `adb_keys` installs only to `/product/etc/security/adb_keys`). New: `GTS9FEWIFI_RECOVERY_ADB_KEY=<adbkey.pub>` copies the key to `recovery/root/adb_keys`; unset = no change (verified with `get_build_var PRODUCT_COPY_FILES` both ways). First try with the absolute path `~/.android/adbkey.pub` failed in Soong bootstrap after 12 s (`soong_filesystem_creator`: "is outside of the source root", `build/soong/android/paths.go` ToRelativeSourcePath); fixed in `ec8c6f5`: the path must be source-relative (absolute paths now stop with a clear error). `~/android/build-recovery.sh` copies the key to `local/adbkey.pub` at the tree top (no git project there) and sets `GTS9FEWIFI_RECOVERY_ADB_KEY=local/adbkey.pub`; key never committed. **Run 7 (2026-12-28, 01:06:02): built, but the key was not in the image**: the copy ran (`Copy: .../recovery/root/adb_keys`, step 52), then the recovery ramdisk step `rsync -a $(TARGET_ROOT_OUT) $(TARGET_RECOVERY_OUT)` (`build/make/core/Makefile:2760`) replaced it with root's symlink `adb_keys -> /product/etc/security/adb_keys` (from `build/make/target/product/generic/Android.bp`). Fix `43cad98`: install the key at `recovery/root/product/etc/security/adb_keys` (`/product` is an empty dir in the recovery ramdisk, rsync has no `--delete`), so the symlink resolves to it; verified with `get_build_var`. Not built yet (another ~1 h Soong re-analysis); attempt 2 of 3 on this problem. The run-7 image was not flashed. Needs a recovery rebuild + reflash. Note for running envsetup from Claude Code: the shell profile maps `grep` to `ugrep`, which breaks `lunch`; use `env -i ... bash --noprofile --norc`.

## Sboot swap: how to tell it from full One UI 7 (2026-12-27)
Read-only on the tablet (`dd` of by-name partitions, `strings`): `epbl` = **X510XXS8CYG1**; `keystorage`, `harx`, `uh` = **X510XXSGEZI3**. In the PIT, `EPBL` shares the `BOOTLOADER` (sboot) area (block 10240, 2048 blocks), so `epbl` shows the sboot version. `LDFW`, `TZSW`, `TZAR` are in the PIT (blocks 0/2048/2560 of another storage unit) but have **no `/dev/block/by-name` link**, so TrustZone's version cannot be read the same way; it is expected to be X510XXSGEZI3 (flashed from the 8.5 BL), not read directly. Keep the X510XXSGEZI3 blobs/TAs.
- To distinguish the sboot-swap setup from full One UI 7 at runtime, use **`keystorage`** (GEZI3 here; the One UI 7 value, X510XXS8CYG1, is expected but UNTESTED), not `ro.boot.bootloader`: both setups report `X510XXS8CYG1` there.
- Therefore `products/unify` (TAs chosen by `ro.boot.bootloader`) must not be used for a ROM meant to support both setups without changing that logic. This port targets the sboot-swap X510XXSGEZI3 setup only and ships the 8.5 `/vendor/tee` directly.

## Possible future variant: full One UI 7 setup (noted 2026-12-27, not planned yet)
A second build for tablets on full One UI 7 (`X510XXS8CYG1`, no sboot swap) would need its own matching vendor blobs and trusted apps (Android 15 vendor and TrustZone), probably the One UI 7 kernel source (`SM-X510_15_Opensource_X510XXS8CYG1`, 5.15.153), and separate blob lists, fixups and stock comparisons. The developer's tablet cannot return to full One UI 7, so such a build could not be tested here. Cheaper alternative: one build for both setups, sharing kernel and most blobs and choosing the trusted apps at boot by the `keystorage` version (see "Sboot swap" above); still needs the One UI 7 blobs and a tester with a full One UI 7 tablet. Decision: finish the X510XXSGEZI3 sboot-swap version first.

## Findings from the user's old GSI project (`~/Desktop/Color OS 17 on gts9fewifi`)
- Base: ColorOS 17 GSI (MediaTek `mssi_64_cn_armv82`, CP2A.260605.016), released as "BabaOS"; also an Infinity-X 3.5 GSI image in `originals/`. It ran on **One UI 7 `X510XXS8CYG1` vendor** (TWRP and vbmeta in that project are CYG1).
- Fingerprint: that project's COMPATIBILITY.md says **"NOT TESTED (not needed, user decision)"**. **Resolved (user, 2026-12-25):** fingerprint was never set up in that ROM. It was not a bug, so no known fingerprint defect carries over. In the port it is a normal bring-up item: side-mounted sensor, verify on stock 8.5 first.
- Live wallpaper bug (DIAGNOSTICS.md, A8): SurfaceFlinger aborted with `Failed to create a valid texture` when importing `c2.exynos.hevc.decoder` frames for the video wallpaper layer while it was GPU-composited during ColorOS VFX animations. It happened with both P010 (10-bit) and NV12 (8-bit) frames, so 10-bit is not the cause. Root cause unproven. Workaround was a static wallpaper. **Port test:** video live wallpaper + screen-off/on cycles, with and without "Disable HW overlays", to separate GPU client-composition import (gralloc/Mali) from HWC.
- Touch after screen off/on was broken on the GSI until a custom `tsp-sync` service was added. **Expect a touch suspend/resume issue in the port** (Samsung sec_input / LineageOS touch HAL).
- Also from that project: auto-brightness sensor VEML3235O; GPU Mali-G68 MP5 r1p1, max 949 MHz, driver `r38p1` (all on One UI 7 vendor).

## Sources used
(none imported yet)

## Temporary workarounds (BUILD_BROKEN_*, ALLOW_MISSING_DEPENDENCIES, etc.)
None at the moment. (Resolved 2026-12-26: kernel clang outside the tree, see "Repositories"; local-only repos, now on GitHub.)

## Repositories (published 2026-12-26)
All on github.com/OpenCoreMicha, commits authored with the GitHub noreply address (no personal email):
| Repo | Branch | Visibility |
|---|---|---|
| android_kernel_samsung_s5e8835 | lineage-24.0 | public |
| android_device_samsung_s5e8835-common | lineage-24.0 | public |
| android_device_samsung_gts9fewifi | lineage-24.0 | public |
| android_hardware_samsung_slsi-linaro_config (fork of LineageOS) | lineage-24.0-s5e8835 | public |
| android_hardware_samsung_slsi-linaro_graphics (fork of LineageOS) | lineage-24.0-s5e8835 | public |
| proprietary_vendor_samsung_s5e8835-common | lineage-24.0 | **private** (SSH, owner only; others run extract-files.py on X510XXSGEZI3) |
| proprietary_vendor_samsung_gts9fewifi | lineage-24.0 | **private** |
| gts9fewifi-porting (README.md install guide, this log, tools, manifests) | main | public |
`.repo/local_manifests/gts9fewifi.xml` (copy in `manifests/`) fetches them pinned to exact commits. Verified 2026-12-26 by moving the local copies to `~/android/local-backup/` and re-fetching all 7 with `repo sync`: every HEAD matched.
Kernel compiler: run `device/samsung/s5e8835-common/scripts/fetch-kernel-clang.sh` once from the source top. It downloads AOSP clang r450784d from `platform/prebuilts/clang/host/linux-x86` at android13-release commit `f3480869e8ae`, checks the version string and installs to `prebuilts/clang/kernel/linux-x86/clang-r450784d` (no Android.bp/.mk inside). Verified byte-identical to the toolchain used for all kernel builds. BoardConfigCommon stops with a clear error if it is missing.
Working in the fresh clones: repo checks them out detached; named branches were recreated and `user.email` set to the noreply address per repo; repo's `github` remote fetches over HTTPS, so each clone has an SSH push URL.

## Open bugs
(none yet: port not started)

### Full ROM build (32 GB ECC REG RAM, 2026-12-30)
- RAM upgrade done: 30 GiB usable, 28 threads (Xeon E5-2660 v4). Script `~/android/build-rom.sh [jobs]` (`breakfast gts9fewifi`, `NINJA_HIGHMEM_NUM_JOBS=2`, `m -j$JOBS bacon | tee rom.log`, recovery adb key as for recovery builds).
- **Run 1 (`-j16`, oomd stopped): failed after 1h58m at 79309/172601 steps (45%)**, 2 failures in `hardware/samsung_slsi-linaro/exynos/libexynosutils`, both from our kernel's exported headers (`generated_kernel_includes`): (1) `ExynosMutex.cpp`: `bionic/libc/include/sched.h: redefinition of 'sched_param'`, because Samsung's `include/uapi/linux/sched/types.h` still declares it (bionic's sanitized copy does not); (2) `exynos_format_v4l2.c`: `linux/videodev2_exynos_media.h` not found (Samsung keeps it in `include/linux/`, not exported). Fix: cherry-picked with `-x` from LineageOS/android_kernel_samsung_s5e8825 (lineage-24.0): `42fe1b2686f1` (Kir Kolyshkin, upstream "sched/headers: Move 'struct sched_param' out of uapi…") and `b6d9c9ddb0b9` (Tim Zimmermann, "include: Move videodev2_exynos_media.h to uapi/linux") -> kernel `fd0e9d006`, `3f2f07270`. Verified with `~/android/build-kernel-standalone.sh`: builds, 282 modules, Module.symvers identical to the previous standalone build (0 diff lines; ABI unchanged), exported headers fixed.
- Other kernel headers included by HAL sources but not exported (`linux/compiler.h`, `linux/ion.h`, `linux/ion_4.19.h`) are only in old-kernel header copies, ION and unused TEE variants; probably not built for us (UNVERIFIED until the build gets there).
- **Run 2 (2026-12-31, `-j16`): failed after 2h06m** (Soong 18m) in `hardware/samsung_slsi-linaro/codec2/videocodec/libExynosVideoApi` (ExynosVideoEncoder/Decoder/OSAL): `-Werror,-Wmacro-redefined` for the SBWC/SBWCL size macros, defined both in our now-exported `linux/videodev2_exynos_media.h` and in codec2's fallback `include/mfc_macros.h`. codec2's `ExynosDef.h` prefers `<video/mfc_macros.h>` from the kernel headers when it exists; Samsung's reference `exynos/kernel-5.15-headers/kernel-headers/video/mfc_macros.h` is exactly this kernel's `drivers/media/platform/exynos/mfc/base/mfc_macros.h` (same macro names and bodies, compared programmatically). Fix: kernel `472f3c614` moves it to `include/uapi/video/mfc_macros.h` (driver include updated; preprocessor-only). Verified: standalone kernel builds, 282 modules, Module.symvers 0 diff lines; `usr/include/video/mfc_macros.h` exported; the 3 failed compile commands from `out/siso_failed_commands.sh` rerun against the new headers after `vendor/lineage/tools/clean_headers.sh`: all OK.
- **Run 3 (2026-12-31): failed after 20m** (Soong 16m, then 215 steps): `libexynosdisplay.so` link error `undefined symbol: hdrInterface::createInstance(char const*)` (`ExynosDisplay.cpp:5834`). `hwc.mk` selects the exynos9630 libhdr header unless `BOARD_USES_DEFAULT_LIBHDR_HEADER` is true. The stock X510XXSGEZI3 `libhdr_plugin` (installed as `libhdr_plugin_s5e8835`) exports `hdrInterface::createInstance()` and `hdrImplementation::setLayerInfo(int, HdrLayerInfo*)`/`needHdrProcessing(HdrLayerInfo*)`, which match `libhdr-common-headers/include/hardware/exynos/hdrInterface.h` (HDR_IF_VER 1.1, as BoardConfig8845/9945 use), not the exynos9630 one. Fix: config fork `1e1170f` sets `BOARD_USES_DEFAULT_LIBHDR_HEADER := true` (verified with get_build_var). vtable order cannot be checked statically: UNVERIFIED until HWC runs on the device. `libhdr10p_meta_plugin_default` exports `hdr10pMetaInterface::createInstance()` as the HWC expects.
- **Run 4 (2026-12-31): failed after 1h03m** at 53% (19975/37541): `assemble_vintf` on `s5e8835-common/configs/vintf/manifest.xml`: "HAL manifest entries must only contain interfaces from the same aidl_interface" (IKeyMintDevice in `android.hardware.security.keymint`, IRemotelyProvisionedComponent in `android.hardware.security.rkp`). Stock X510XXSGEZI3 `vendor/etc/vintf/manifest.xml` lists both in one entry. Fix: s5e8835-common `5ca8b98` splits it into two `android.hardware.security.keymint` v2 entries; RPC version 2 from the AIDL hash `207c9f218b9b9e4e74ff5232eb16511eca9d7d2e` in stock `libskeymint10device.so` (= keymint v2 = rkp v2). Checked by running `out/host/linux-x86/bin/assemble_vintf` on the file: OK.
- **Run 5 (2027-01-01): failed after 8m25s**: `product/etc/build-manifest.xml` (`repo manifest -o - -r`) died with FileNotFoundError for `device/lineage/handheld`, then `system/tools/dtbtool`. Both are in the LineageOS manifest (`.repo/manifests` at `ab90dc8`, synced 2026-12-27) and in `.repo/project.list`, but were never checked out. Nothing in the build uses them (`vendor/lineage` `4c5fba1` predates handheld; no module-name clashes; `lineage_handheld.mk` is included by nothing; dtbtool has only Bazel files). Fix: `repo sync -c --no-tags device/lineage/handheld system/tools/dtbtool` (no source change). All manifest projects now exist on disk, and the `repo manifest -o - -r` command runs OK. The private vendor repos are dropped from build-manifest.xml by its `grep -Ev proprietary_` filter.
