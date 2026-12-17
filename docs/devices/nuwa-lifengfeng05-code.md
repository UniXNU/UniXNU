# Xiaomi 13 Pro \(lifengfeng05-code\)

[lifengfeng05-code/UniXNU-nuwa](https://github.com/lifengfeng05-code/UniXNU-nuwa)

<div v-pre>

Xiaomi 13 Pro \(nuwa, SM8550\) Format 2 port maintained on a-track-ios18 for iOS 18.6.2 \(22G100, iPhone14,3 D64AP\), with iOS 27.0.1 \(24A446, iPhone17,2 D94AP\) retained through OS overrides and its historical source tag. Historical per-area hardware evidence remains scoped to its recorded OS and revision; it does not verify the current 22G100 zero-stub candidate.

Source record: [porting.toml](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/porting.toml), `343f118b7fed3ff3ad25d51b2009c71e3d7289d3`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`implemented`

### Hardware and dependencies {#configuration-inputs}

- SM8550; default iOS 18.6.2 \(22G100, iPhone14,3 D64AP\), retained iOS 27.0.1 \(24A446, iPhone17,2 D94AP\), and pinned UniXNU-sm8550-common feed.

### Configuration {#configuration-configuration}

- board.soc\_source = sm8550; board.os\_profile = ios-18.6.2-22G100; schema\_version = 2; explicit ios-27.0.1-24A446 overrides retain the xnu-12377 baseline.

### Procedure {#configuration-procedure}

- From the CI-version UniXNU checkout with unixnu-patches applied, run ./unixnu defconfig nuwa\_ios27\_defconfig -D ../UniXNU-nuwa --os ios-27.0.1-24A446, then ./unixnu status --json -D ../UniXNU-nuwa --os ios-27.0.1-24A446.
- Run ./unixnu defconfig nuwa\_ios18\_defconfig -D ../UniXNU-nuwa --os ios-18.6.2-22G100, then ./unixnu status --json -D ../UniXNU-nuwa --os ios-18.6.2-22G100.
- Run python3 scripts/porting-record.py check --device ../UniXNU-nuwa; on Windows invoke the available Python interpreter explicitly.

### Development findings {#configuration-findings}

- 2026-12-13 a5bf52e SHLOG follow-up \(audio silence, Wi-Fi 5 GHz/11ax/Open, third-party app launch\): added three \#if DEVELOPMENT \|\| DEBUG guarded xnu-11417 patches \(nuwa-virtual-timebase-24m.patch for 5/4 24 MHz kernel+userspace timebase with verified 22G100 \_mach\_absolute\_time and \_mach\_continuous\_time in-place fixups plus RT quantum clamp; nuwa-vmm-present-proc-filter.patch hiding kern.hv\_vmm\_present from media/audio/AppStore/AuthKit daemons; nuwa-adhoc-appbundles.patch rescuing /var/containers/Bundle/Application signatures with XML csops entitlements fallback and adding ShengAudioUserClient to native\_adreno\_connect\_granted\), added patches/ath12kwifi/0004-open-wifi-control-port.patch gating PAE control\_port on WPA/RSN/SAE and omitting 0-byte password TLV on Open joins, and updated BootWatchdogPolicy.c to enable appsync=1 via PE\_builtin\_boot\_args \(0 extra cmdline bytes\) and disable crash-looping com.apple.lskdd/com.apple.airplayd. FairPlay-encrypted App Store binaries \(cryptid=1\) remain limited by absent SEP/FairPlay hardware; all fixes await on-device verification.
- 2026-12-13 package.yml runs check-audio-mix.py as part of the audio tests. This adds synthetic PCM and routing coverage on the selected runner without changing any board, boot, cache or seed parameters.
- 2026-12-12 enables log-wifi=1 for the audio/Wi-Fi candidate; normal/debug arguments remain 941/967 bytes. No OS switch, seed reset or cache-policy change; manual runner macos-15 ARM64 requested by user.
- 2026-12-09 hardware follow-up: 61f86bc reached the iOS desktop and Windows 05AC:12A8 enumeration, but host communication and audio still failed. SHLOG 0x1358d559 has USB on=1/irq&gt;0 alongside cable PM ret=8; props=c means configuration-string/cable resource only, and evcount=0 is a pending count. Retained USB resets cluster at 120-151 s and 943 s, not continuously. Slot relative time starts at the log writer; align its absolute timebase before correlating msgbuf. No USB implementation change follows from these observations. See docs/geni-i2c-error-completion.md.
- 2026-12-08 follow-up: rejected 239bc84 gated-cable ABI guesses; restored all 22G100 XDCI names/signatures to db3f08d and retained original compiler diversity checks. New 0005 changes only configuration-string standardMuxOnly to standardBringup \(16 bytes including NUL\); PM calls/retries and all 0001-0004 patches stay unchanged for a single-variable USB comparison. Early host gate now checks all 105 private XDCI slot diversities using the builder discriminator. No 0005 device result or keyboard fix exists. See docs/usb-audio-0005-minimal.md.
- 2026-12-08 USB+audio follow-up: 0003 fixed to use functional-bitfield masked readback \(SCTLR.M, CBAR.TYPE, TCR2.PASize, TCR fields, S2CR TYPE/CBNDX\) instead of whole-word equality that falsely fails on Qualcomm firmware IMPLDEF/VMID/EAE bits; added configureDwc3Smmu failStep telemetry into native\_usb\_stats\[7\] \(0xeXYY...\) so failures survive msgbuf wrap. AudioProbe.setupSmmu now uses smmu\_plan\_bypass\_scan \(share existing valid bypass bank, else allocate highest unused SCTLR.M=0 bank\) with per-stream diag in native\_audio\_smmu\[16\] and new \[audio-smmu\] BootLog row. board.toml adds log-audio=1 alongside log-sys=1, drops aks-sls=3 \(995 B; default lock state becomes 0, not 3\). Host tests: QcomDwc3 smmu\_host \(masked readback cases\) and TouchBoardTests \(bypass scan cases\) both PASS with -Werror; CI runs both.
- 2026-12-08 USB preparation \(host only\): 0001+0002 adopt the exclusive USB SID 0x40 firmware bank; 0003 checks all persistent context registers, rejects invalid table PA and TLB sync timeout, and routes the selected stream to FAULT while reprogramming. The host suite covers fresh/adopted paths and injected write failures; package CI now runs SMMU and UCSI tests with -Werror. No nuwa/iOS 18 USB enumeration is yet verified; upstream iPadOS 27 README claims do not establish it. board.toml keeps log-sys=1 and usb=2 at 993 bytes. Run 47846428949 did not start compilation: GitHub reported unavailable hosted macOS ARM64 capacity.
- Separated Route A Format 2 work onto a-track-format2 while keeping working B-track iOS 16.7.16 intact on main.
- 2026-12-05 host check: the legacy no-OS defconfig command selected nuwa\_ios27\_defconfig under the default 22G100 profile, and porting-record check rejected the stale device.os\_profile. Align the record with board.toml and validate each profile explicitly; no board configuration or feed pin was changed.
- 2026-12-05 initial host inventory: local and GitHub refs showed eight remote branches, nine local branches and two tags. ios27-24A446-stable resolves to 7fc961c426ecf94d935e12bd2ebaa290f9fe9f4a; 5dee1c99a5f31e1469edce615141c9e341faed7b changed the default to iOS 18 while preserving iOS 27 overrides. The inventory-only ed7a6ad checkpoint did not yet create the requested maintenance branch.
- 2026-12-05 maintenance split: a-track-ios18 starts from ed7a6adc2172f10a172ea3fa51b7c0fb94305616, preserving the complete zero-stub history. Package and ABI-extraction push triggers now select this branch. All previous branch tips and tags, including a-track-format2 and main/B-track, are retained; shared scripts, both OS overrides, fixtures, patch series, feed pins and firmware selection are unchanged.
- Package concurrency now includes OS as well as branch and runner. Missing installation seeds fail closed on push; the first iOS 18 branch build restores the original pinned CI seed artifact with a checked SHA-256 instead of initializing a new identity.
- The initial branch documentation run 47533884494 compared all Format 2 history against unrelated B-track main because a branch-creation push has no before commit, reporting a historical backup path without ownership. The branch-local checker now uses the pinned package core, validates the full record structure, and compares changed-area ownership/findings against the actual push/PR base or ed7a6adc2172f10a172ea3fa51b7c0fb94305616 for branch creation. Missing or non-ancestor bases fail rather than skipping checks.
- Host checks of the split passed Actionlint 1.7.12, all workflow shell syntax, 15 seed-validation cases and six init-data argument combinations, plus explicit iOS 18/27 configuration checks resolving 106/102 ordered patches and the 13-area record check. These checks do not compile XNU or validate hardware.
- Retained iOS 27 USB fixtures usb-xdci-24A446.json and usb-xhci-24A446.json declare kernelcache 38e6d9fa5f789b8228f4617ef4c6d2a3fd8ab564abdc9b62920f1db53fc1780a, unlike the D94AP profile fa07057bf34f33af1ec26681ad0c87c13e5aaa548a300740eddb0e92876e5f95. This pre-existing donor mismatch needs separate review; configuration resolution alone does not qualify a current iOS 27 build.
- 2026-12-05 hardware observation: Fastboot/ADB were initially empty; later read-only Fastboot checks reported product nuwa, current slot a and 0xC000000 bytes for each boot partition. No 5ac4cc8 image has been flashed in this session. Flashing is paused for repository organization; the 44s display/IOReport regression remains unverified.
- Added unixnu-patches/ for ios-27.0.1-24A446 \(iPhone17,2 D94AP\) and fileset-24A446-d94ap-symbols.json.
- SoC feed pins UniXNU/UniXNU-sm8550-common at 2dc650ca76ae38715cd0712e60a44b14fe251745.
- Added \!scripts/policies/\*\*/\*.bin to .gitignore so root policy binary headers and trusted keys stay tracked in git.
- Updated sheng-startup-failure-log.patch context and hunk count \(5,7\) for iOS 27 so git apply accepts all 100 patches cleanly.
- Routed ShengUfs via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446 to avoid ambiguous \*24A446 lookup against UniXNU upstream policies.
- Added patches/xnu-12377/aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) and prelink-inputs failure upload in package.yml for iPhone17,2 24A446 layout fit.
- Applied patches/shengufs/\*.patch to device/drivers/ShengUfs in .github/workflows/package.yml while keeping upstream ShengUfs submodule pin intact \(feeds.py skips clean update on locally patched submodules\).
- Phase 1: added touch=4, touch-hid=1, cpufreq=4, thermal=1, thermal-ms=100, lite=1, log-display/sys/input/power=1, and \[payload.install\] menu entry to board.toml.
- Phase 2: enabled CONFIG\_XNU\_NATIVE\_ADRENO=y, Adreno740/AdrenoMetal components, gpu\_addon=true, and GPU kernel args \(gpu-power=9, gpu-metal=1, fb-gpu=1, fb-bgra=1, gpu-dcvs=1, gpu-addon=1, log-gpu=1\); added Rust 1.98.0 \(including /opt/homebrew/opt/rustup/bin PATH export\), shader/bison toolchain dependencies, and patches/adrenometal/ios-barrier-scope-render-targets.patch in package.yml.
- Phase 2 Run 2 fix: switched offline-legacy-unit-scale=3 \(matching ios-27.0.1-24A446 3x profile\), added gpu-owned-coherent=1, vsync=120, vsync-fixed=1, and no-lc=1 to kernel\_args, set wallpapers = \[\] in \[payload.runtime\], and added AdrenoMetal QuartzCore UUID + GPU scanout scaling patches plus GopFramebuffer scaled full-frame swap patch in package.yml.

### Completion criteria {#configuration-completion}

- defconfig, status, and porting-record checks pass locally and CI package workflow succeeds.

### Current limits {#configuration-limits}

- Host configuration checks are not hardware validation. This record retains historical iOS 27 evidence; the current 22G100 candidate requires separate device evidence. macOS and iPadOS overrides are omitted.

### Next action {#configuration-next_action}

- Continue iOS 18 development on a-track-ios18; keep a-track-format2, main, B-track, historical probes and tags unchanged. Validate the new branch CI and its preserved installation seed. Resume the 5ac4cc8 boot-only test only after fixing the build-versus-payload kernel SHA validation and completing independent delta/HMAC verification. Do not access userdata.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board defaults to ios-18.6.2-22G100 and retains explicit ios-27.0.1-24A446 overrides](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/board.toml)
- `source`: [Pinned SM8550 SoC feed](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/feeds.toml)
- `source`: [iOS 27.0.1 \(24A446, iPhone17,2 D94AP\) OS profile definition](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/unixnu-patches/0001-ios-27.0.1-24A446-iphone17-2.patch)
- `host`: [2026-12-05: all commands passed with Python 3.14.8 on Windows against isolated UniXNU 137740473de6ce9026484f69eb3c5d1703cf77ee plus all five unixnu-patches, after correcting this record header. Explicit profiles resolve to arm64e, nuwa\_ios27/102 ordered patches and nuwa\_ios18/106 ordered patches; 13 structured areas checked. Host-only configuration validation, not a kernel build or device test; logs retained in workspace work/UniXNU-validate-5ac4cc8/validation-logs.](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/board.toml)
  Command: <code>python -B unixnu defconfig nuwa_ios27_defconfig -D ../UniXNU-nuwa --os ios-27.0.1-24A446; python -B unixnu status --json -D ../UniXNU-nuwa --os ios-27.0.1-24A446; python -B unixnu defconfig nuwa_ios18_defconfig -D ../UniXNU-nuwa --os ios-18.6.2-22G100; python -B unixnu status --json -D ../UniXNU-nuwa --os ios-18.6.2-22G100; python -B scripts/porting-record.py check --device ../UniXNU-nuwa</code>. Revision: `5ac4cc89a8346bc958163b8292cbc8df729f4c76`.

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- pubglite55/uefi-nuwa NuwaPkg DSC/FDF and stock ABL DTB sm8550-xiaomi-nuwa.dtb \(131353 bytes\).

### Configuration {#firmware-configuration}

- firmware.config = nuwa; firmware.dsc = Platforms/Xiaomi/nuwaPkg/nuwa.dsc.
- bootimg.image.header\_version = 3 with splash\_region dtb\_node injection.

### Procedure {#firmware-procedure}

- Run scripts/prepare-nuwa-firmware-dtb.py during firmware preflight to stage build/nuwa/nuwa.dtb.

### Development findings {#firmware-findings}

- Verified sm8550-xiaomi-nuwa.dtb starts with FDT magic 0xd00dfeed and omits splash\_region, so bootimg.dtb\_node adds /reserved-memory/splash\_region.
- nuwa ABL rejects v0/v1 boot images; header\_version = 3 is required.
- Moved board.toml path ownership solely to configuration area while routing ShengUfs via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446.

### Completion criteria {#firmware-completion}

- SILICIUM\_UEFI.fd and v3 boot.img build cleanly in CI and reach DarwinBoot on nuwa.

### Current limits {#firmware-limits}

- A-track Stage 1 firmware/boot.img not yet built on macOS CI.

### Next action {#firmware-next_action}

- Build firmware and boot.img via package.yml on macos-26.

### Evidence {#firmware-evidence}

- `source`: [Stages and validates uefi-nuwa stock ABL DTB for bootimg](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/scripts/prepare-nuwa-firmware-dtb.py)

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8550 GICv3, architectural timers, and cpu0..cpu7 topology \(3 E-cores + 5 P-cores in mainline DT\).

### Configuration {#cpu-configuration}

- dts/nuwa.dts includes sm8550.dtsi and sets smp=1, armcpu-spi-ipi=1, armcpu-self-ipi=1.

### Procedure {#cpu-procedure}

- Include ArmDTPlatform and ArmCpu from components.toml and verify SMP bring-up in Stage 1 logs.

### Development findings {#cpu-findings}

- Inherited SM8550 CPU/GICv3 configuration from UniXNU-sm8550-common.
- Moved board.toml path ownership solely to configuration area; ShengUfs is now bound via \[kernel.embedded\_components\] in board.toml.
- 2026-11-28 hardware boot of cea9aa7 ran 8-core SMP cleanly for 284s \(ios27-log-2\) to iOS 27.0.1 Lock Screen with zero panics or stalls.

### Completion criteria {#cpu-completion}

- All CPU cores initialize cleanly without early PANIC or IPI stalls on nuwa hardware.

### Current limits {#cpu-limits}

- CPUFreq/Thermal enabled next in Phase 1.

### Next action {#cpu-next_action}

- Verify cpufreq=4 and thermal=1 telemetry in Phase 1 hardware boot.

### Evidence {#cpu-evidence}

- `device`: [284s uptime \(rounds=143, 8 cores idle/scheduling active, write\_errors=0\) reaching iOS 27.0.1 Lock Screen](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>fastboot flash boot_a boot.img &amp;&amp; fastboot flash boot_b payload.img &amp;&amp; fastboot reboot (serial 3705933)</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.

## Memory and DMA {#memory}

`device-verified`

Components: `RamBlock`.

### Hardware and dependencies {#memory-inputs}

- 12 GiB physical DRAM, MMU-safe framebuffer region 0xb8000000+0x2b00000, and packed Data RAM disk.

### Configuration {#memory-configuration}

- memory@80000000 size 0x80000000; owned\_memory\_size = 0x130000000; data\_gib = 180.

### Procedure {#memory-procedure}

- Build RamBlock and boot with panic\_screen=true and packed Data RAM disk.

### Development findings {#memory-findings}

- nuwa UEFI window leaves physical addresses above 0xBEE00000 unmapped during early boot; UEFI GOP splash sits at 0xb8000000.
- Moved board.toml path ownership solely to configuration area; ShengUfs is bound via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446.
- 2026-11-28 hardware run with data-reset=1 initialized 180 GiB SHNGDATA persistent overlay \(D st=3 hdr=1 pres=275268 wr=508251 cm=71315 er=0\).
- Phase 2: retained owned\_memory\_size=0x130000000, RamBlock, and data\_gib=180 configuration in configs/nuwa\_ios27\_defconfig across Adreno 740 integration.

### Completion criteria {#memory-completion}

- arm\_vm\_init completes and RamBlock exposes packed Data disk cleanly.

### Current limits {#memory-limits}

- First-boot data-reset=1 migration validated; subsequent normal boots rely on matching data.dbr cache.

### Next action {#memory-next_action}

- Confirm PersistentOverlay Resumed \(st=2\) on Phase 1 normal boot.

### Evidence {#memory-evidence}

- `device`: [RamBlock SHNGDATA write-back initialized cleanly \(st=3 er=0, 275268 persistent pages\)](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>Boot cea9aa7 on 3705933 with data-reset=1 and inspect SHLOG001 slot 142 via TWRP</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8550 UFS LUN 0 userdata partition: first\_lba=3110976, last\_lba=61850618, lba\_bytes=4096 \(\~224 GiB\).

### Configuration {#storage-configuration}

- CONFIG\_XNU\_SOURCE\_STORAGE=y, CONFIG\_XNU\_SOURCE\_STORAGE\_TABLES="userdata", CONFIG\_XNU\_OWNER\_ROOT\_AUDIT=y, CONFIG\_XNU\_OWNER\_ROOT\_TRUST=y.

### Procedure {#storage-procedure}

- Compile ShengUfs + SourceStorage with ios-27.0.1-24A446 policy bundle and mount verified OS/SystemOS windows.

### Development findings {#storage-findings}

- userdata size \(240,597,577,728 bytes\) bounds data\_gib=180 safely below partition capacity.
- Committed iPhone17,2 OS/SystemOS manifest.header.bin and trusted-key.bin under scripts/policies/ios-27.0.1-24A446.
- Removed leftover ipados/macos policy directories under scripts/policies/ so build-sheng-source-storage.py uniquely resolves \*24A446 to ios-27.0.1-24A446.
- Bound ShengUfs via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446 so UniXNU upstream ipados-27.0.1-24A446 policy fixtures cannot cause ambiguous \*24A446 lookup.
- 2026-11-28 hardware test of 2f264fb on nuwa \(boot\_a + boot\_b FAT32\) booted full iOS 27.0.1 arm64e kernel through VM/IOKit \(pages=0x1256ff free=0x1242b5\) and panicked at NativeUfs.cpp:413: conflicting UFS stream mapping slot=2 smr=80000060 s2cr=2 \(XBL hands over stream 0x60 mapped exclusively to TYPE=TRANS CBNDX=2\).
- Added patches/shengufs/nuwa-smmu-adopt-firmware-bank.patch so SmmuTakeover.h adopts firmware-assigned exclusive TYPE=TRANS context bank 2 and reprograms it to VA64 pass-through.
- 2026-11-28 hardware test of cea9aa7 passed SMMU takeover, mounted SHNGROOT v2 + .vroot roots \(direct=752877 poison=0/0/0\), and booted iOS 27.0.1 userspace.
- Phase 2: retained unchanged SourceStorage UFS/SHNGROOT/SHNGDATA config in configs/nuwa\_ios27\_defconfig while enabling CONFIG\_XNU\_NATIVE\_ADRENO=y.

### Completion criteria {#storage-completion}

- SourceStorage mounts OS, SystemOS, and persistent Data volumes cleanly on nuwa.

### Current limits {#storage-limits}

- userdata must be initialized once with data-reset=1 via \[payload.install\] on a fresh disk.

### Next action {#storage-next_action}

- Retain SHNGDATA across Phase 1+ updates using matching GitHub Actions data.dbr cache.

### Evidence {#storage-evidence}

- `device`: [SMMU takeover + OS/SystemOS .vroot verification + UFS I/O \(direct=752877 poison=0/0/0, write\_errors=0\) succeeded](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>Flash cea9aa7 + SHNGROOT v2 userdata and dump 32 MiB SHLOG001 from UFS tail</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP 1440x3200x32 continuous splash framebuffer at 0xb8000000 \(size 0x2b00000\).

### Configuration {#display-configuration}

- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y with scripts/build-nuwa-legacy-display-27.py \(D94AP ABI fixture\) and offline-legacy-\* args \(scale=3\); Phase 2 adds fb-gpu=1, fb-bgra=1, vsync=120, vsync-fixed=1, and scaled scanout patches.

### Procedure {#display-procedure}

- Build libNativeLegacyDisplay.late.a against iPhone17,2 IOMobileFramebufferLegacy ABI without unported GPU/sensor firmware blobs and test GOP scanout.

### Development findings {#display-findings}

- 2026-12-13 build integration: track package/WifiProtocol.h in build-nuwa-legacy-display-27.py source\_sha256 manifest; no display programming or ABI tables changed.
- 2026-12-08 0004 build integration: add AudioI2cDiag.h and QcomDwc3Pm.h to build-report source hashes; no display programming or ABI tables changed.
- UEFI SimpleFb/DisplayDxe on nuwa runs at 1440x3200 BGRA with splash\_region injected via bootimg.dtb\_node.
- Aligned NativeHidInput.cpp include order in build-nuwa-legacy-display-27.py \(-I hid-headers/include -idirafter SDK Kernel headers before XNU flags\) with build-sheng-source-drivers.py.
- Emitted build/native-legacy-display/build-report.json \(archive\_sha256 and Stage 1 source\_sha256\) in build-nuwa-legacy-display-27.py to satisfy build-xnu-4k-baseline.sh link verification.
- Added all 41 arm64e weak\_import link fallbacks in NuwaStage1Stubs.cpp \(including D94AP native\_legacy\_request\_layout, ml\_static\_mfree\_prepare returning false, BootLog.c multi-line counters, and deferred probe/GPU/touch hooks\).
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o in libShengSourceStorage.a\).
- Dropped \_\_attribute\_\_\(\(weak\)\) from NuwaStage1Stubs.cpp so Apple ld -fixup\_chains does not emit DYLD\_CHAINED\_IMPORT entries rejected by XnuPrelink/kc\_image.py.
- Added aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) and 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) to fit iPhone17,2 24A446 retained segment bounds.
- 2026-11-28 hardware test of cea9aa7 with data-reset=1 completed 7621 GOP CPU swaps \(0 failures, 11 ms copy\) and rendered iOS 27.0.1 Apple boot progress bar + Lock Screen.
- Phase 2: removed GPU stubs, added 4 non-conflicting guarded 1-element BootLog weak-ring overrides \(-13.8 KiB \_\_DATA; removed duplicate vfs\_lookup/sleh overrides\), and added iokit\_physical\_descriptor\_close\_notify fallback in NuwaStage1Stubs.cpp so Adreno740 + GpuPowerProbe link cleanly within iPhone17,2 headroom; enabled fb-gpu=1 and fb-bgra=1.
- Phase 2 Run 2 \(boot\_id=319158897, uptime=328s\): Metal/Turnip rendered 35661 GPU jobs, but NativeLegacyDisplay::validateSwap rejected 34249 frames with r=3 \(rect0=0,0,1125,2436 vs rect1=0,0,1440,3200\) and QuartzCore writes hit iPad17,3 offsets \(6e2b\); added patches/gopframebuffer/0001-scaled-fullframe-swap.patch, patches/adrenometal/0002-gpu-scanout-scale.patch, patches/adrenometal/0001-quartzcore-sites-per-dyld-shared-cache.patch, offline-legacy-unit-scale=3, and vsync=120/vsync-fixed=1.

### Completion criteria {#display-completion}

- SpringBoard Lock Screen renders via CPU GOP swap path on nuwa.

### Current limits {#display-limits}

- Panel brightness and DSI CMD-mode TE/VSync await Phase 3.

### Next action {#display-next_action}

- Verify scaled fb-gpu=1 / fb-bgra=1 Metal-accelerated GOP presentation on 3705933 after CI build completes.

### Evidence {#display-evidence}

- `device`: [Rendered iOS 27.0.1 Lock Screen at 1440x3200 via CPU GOP path \(7621 validated/retired swaps, 0 failures\)](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>Boot cea9aa7 with data-reset=1 and inspect SHLOG001 slot 142 on 3705933</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.
- `device`: [Confirmed black screen caused by validateSwap r=3 \(REJ2 rect0=0,0,1125,2436 rect1=0,0,1440,3200, rej=34249\) and iPad17,3 QuartzCore offsets \(6e2b\)](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/board.toml)
  Command: <code>Boot 953aaf6 + payload-coherent.img on 3705933 and decode SHLOG001 slot 164</code>. Revision: `953aaf685d63509feea2b0283c71a7763ae7c2bd`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- PMK8550 PON \(PPID 0x013: Power bit 7, Vol- bit 6\), PM8550 GPIO6 \(PPID 0x18d: active-low Vol+ bit 0\), ST FTM5 SPI touch on TLMM 24/25/44-47.

### Configuration {#input-configuration}

- Compiles ButtonProbe.cpp for SPMI physical buttons, NuwaFtm5Touch.cpp for ST FTM5 SPI4 multitouch \(touch=4, touch-hid=1\), and D94AP NativeHidInput bindings.

### Procedure {#input-procedure}

- Enable buttons=1, touch=4, touch-hid=1, and offline-hid-input=1, and verify lock screen swipe/tap on nuwa.

### Development findings {#input-findings}

- Prior B-track bring-up on nuwa verified SPMI Arbiter v7 PON+GPIO6 button mapping and ST FTM5 SPI4 initialization \(ldob12/ldom6 + 0xc0 0x21 0x01 THP-off sequence\).
- Moved board.toml path ownership solely to configuration area; ShengUfs is now bound via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446.
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o\).
- Made all stubs in NuwaStage1Stubs.cpp strong non-weak definitions so ld -fixup\_chains emits zero chained fixup imports.
- Added 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) alongside aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) to fit iPhone17,2 prelink layout.
- 2026-11-28 hardware run of cea9aa7 verified ButtonProbe end-to-end: B st=3 irq=11 rep=11 mask=2 apid=560/583 pdc=30000 err=0 spur=0.
- Phase 1: replaced touch stubs with NuwaFtm5Core.h and NuwaFtm5Touch.cpp using narrow TLMM GPIO 24..25 / 44..47 windows and RPMh ldob12/ldom6 voting, normalized to NativeHidInput 30480x20320 space.
- 2026-11-28 hardware run of ff754ba \(CI run 46116260120\) verified ST FTM5 multitouch Lock Screen unlock and desktop navigation on 3705933.
- Phase 2: removed deferred GPU stubs and duplicate vfs\_lookup/sleh symbol overrides while keeping iokit\_physical\_descriptor\_close\_notify fallback and ST FTM5 touch and physical button drivers in NuwaStage1Stubs.cpp.

### Completion criteria {#input-completion}

- Physical buttons and ST FTM5 multitouch respond in iOS 27.

### Current limits {#input-limits}

- Keyboard cover not present on smartphone form factor.

### Next action {#input-next_action}

- Maintain ST FTM5 touch and physical buttons across Phase 2+ GPU builds.

### Evidence {#input-evidence}

- `device`: [ButtonProbe verified: st=3 irq=11 rep=11 apid=560/583 err=0 spur=0](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46107285654)
  Command: <code>Press hardware keys during cea9aa7 Lock Screen boot and inspect SHLOG001 [ext] B row</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.
- `source`: [Implemented ST FTM5 SPI4 touch driver for Format 2 NativeHidInput](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/package/NuwaFtm5Touch.cpp)
- `device`: [ST FTM5 touch unlocked iOS 27.0.1 Lock Screen and interacted with desktop icons](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46116260120)
  Command: <code>Boot ff754ba on 3705933 and swipe up from iOS 27.0.1 Lock Screen to Home Screen</code>. Revision: `ff754baa5e7c63b9a7d8e472438248c29230e5b5`.

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoMetal`, `AdrenoFirmware`, `AdrenoPM4`, `ArmSmmu4K`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- SM8550 Adreno 740 \(0x43050a01\), GMU \(gmu\_gen70200.bin\), SQE \(a740\_sqe.fw\), ZAP \(a740\_zap.mbn @ 0x9b09a000\), aop-cmd-db@81c60000, and D94AP IOAcceleratorES ABI.

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO=y; Adreno740 + AdrenoMetal selected; gpu\_addon=true; kernel args gpu-power=9 gpu-metal=1 fb-gpu=1 fb-bgra=1 gpu-dcvs=1 gpu-addon=1 log-gpu=1 gpu-owned-coherent=1 vsync=120 vsync-fixed=1 no-lc=1.

### Procedure {#gpu-procedure}

- Build Adreno740 + GpuPowerProbe against D94AP ioaccelerator-base-abi-24A446.json, build NativeAdrenoMetal.bundle + Turnip via build-boot-runtime.py, and verify Metal acceleration on nuwa.

### Development findings {#gpu-findings}

- Derived exact D94AP \(iPhone17,2 / 24A446, kernelcache\_sha256 fa07057bf34f33af1ec26681ad0c87c13e5aaa548a300740eddb0e92876e5f95, slide 0x0\) IOAcceleratorES ABI from IOGPUFamily: gMetaClass=0xfffffff00b952818, vtable=0xfffffff008298490 \(+0x10\), C2=0xfffffff00a04e610/0xfffffff00a04e648, D2=0xfffffff00a04e680, getMetaClass=0xfffffff00a04e6f0.
- Placed embedded Adreno GMU/SQE/ZAP firmware images into \_\_TEXT,\_\_const \(.p2align 4\) in build-adreno740-kits.py because D94AP \_\_DATA\_CONST has 141 KiB headroom while \_\_TEXT has 383 KiB headroom.
- Linked GpuPowerProbe.cpp in build-nuwa-legacy-display-27.py and removed conflicting GPU stubs \(sheng\_gpu\_power\_probe, native\_adreno\_\*, native\_gpu\_\*\) from NuwaStage1Stubs.cpp.
- Added patches/adrenometal/ios-barrier-scope-render-targets.patch to guard MTLBarrierScopeRenderTargets under TARGET\_OS\_OSX for Xcode 26.6 iPhoneOS26.5 SDK compatibility.
- Added strong non-weak iokit\_physical\_descriptor\_close\_notify stub \(returning KERN\_FAILURE=5\) and dropped duplicate vfs\_lookup/sleh symbol overrides in NuwaStage1Stubs.cpp for clean arm64e Adreno740 + XNU kernel link.
- Phase 2 Run 1 \(953aaf68\) failed Turnip Vulkan device selection \(W1 PUB no device\) without gpu-owned-coherent=1.
- Phase 2 Run 2 \(953aaf68 + payload-coherent.img, boot\_id=319158897, uptime=328s\) proved Adreno 740 GMU/SMMU/SQE + IO-coherence + Turnip + metal2vulkan + NativeAdrenoMetal.bundle work end-to-end \(W0 R P4 e0, X7 K21 6711..6720, 35661 timed GPU jobs at 475 MHz, 36% busy\); remaining black screen came from NativeLegacyDisplay validateSwap r=3 \(1125x2436 vs 1440x3200\) and iPad17,3 QuartzCore write offsets \(6e2b\).
- Added patches/adrenometal/0001-quartzcore-sites-per-dyld-shared-cache.patch \(iPhone17,2 UUID 1892D244 QuartzCore offsets +0x4000\) and patches/adrenometal/0002-gpu-scanout-scale.patch \(scanout\_convert\_scale + scanout\_opaque\_scale AIR kernels\) alongside board.toml coherent/vsync/scale=3 args.

### Completion criteria {#gpu-completion}

- Adreno 740 GMU/SMMU/Metal addon initialize and accelerate UI rendering.

### Current limits {#gpu-limits}

- Phase 2 initially embeds sheng a740\_zap.mbn; if TZ PAS 13 rejects it on nuwa, nuwa stock a740\_zap.mbn will be extracted.

### Next action {#gpu-next_action}

- Build Phase 2 Run 3 in CI with QuartzCore iPhone17,2 sites + GPU/CPU scanout scaling patches and verify lit Metal UI on 3705933.

### Evidence {#gpu-evidence}

- `source`: [Verified 168-slot D94AP IOAcceleratorES base class ABI \(instance\_bytes=136, metadata overrides \[0, 1, 7\] only\)](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/scripts/data/ioaccelerator-base-abi-24A446.json)
- `device`: [Adreno 740 + Turnip + metal2vulkan executed 35661 GPU jobs at 475 MHz \(36% busy, IO-coherence on, W0 R P4 e0\)](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/board.toml)
  Command: <code>Boot 953aaf6 + payload-coherent.img with gpu-owned-coherent=1 vsync=120 vsync-fixed=1 no-lc=1 on 3705933 and inspect SHLOG001 slot 164</code>. Revision: `953aaf685d63509feea2b0283c71a7763ae7c2bd`.

## Network {#network}

`implemented`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7850. Ath12kWifi pinned at 61c3fac. Apple80211 association requests of 592, 656 \(24A446\) and 900 \(22G100\) bytes.

### Configuration {#network-configuration}

- iOS18 uses wifi=5, preserved wpa\_supplicant and firmware, log-wifi=1; Bluetooth is not yet wired.

### Procedure {#network-procedure}

- Run check-wifi-association.py and check-wifi-request-dispatch.py under C++17 and gnu++2b. macOS CI enables ASan/UBSan. Keep station authentication and NW\_STA\_UP checks intact.

### Development findings {#network-findings}

- 2026-12-13 a5bf52e SHLOG follow-up: 2.4 GHz WPA2/WPA3 works \(192.168.1.15, 151k RX / 93k TX, 0 refused\), but WCN7850 emitted 'received scan start failure event' on back-to-back scans \(dropping 5 GHz results\), kPhyMode hardcoded 0x8 \(11g\) despite live 11ax HE link, and Ath12kWifi unconditionally enabled PAE control\_port on Open joins. Added WifiProtocol.h and updated WifiNet.cpp with 80 ms post-hw-scan cooldown, 20 ms kEvScanDone scheduling for kScanTypeCached \(type 3\), no gAir poisoning on failed scans, HE/VHT/HT IE PHY detection reporting 11ax \(0x40\) + ifnet\_set\_baudrate sync, non-zero RSSI on link-down/kCurrentNetwork fallback synthesis, kCountryCode SET persistence, and SIOCDIFADDR; added patches/ath12kwifi/0004-open-wifi-control-port.patch. Hardware verification of 5 GHz scan, Wi-Fi 6 reporting, and Open join remains pending.
- 2026-12-13 900-byte joins validate printable ASCII, NUL and well-formed UTF-8 over the declared SSID byte length. Forward the original bytes including Chinese names and ignore unused padding. Host tests cover the 32-byte limit and malformed sequences.
- 2026-12-13 fa830d1 SHLOG boot 13745eb8 captured both attempts to join 902. At 277788 and 281389 ms, type 20 SET with length 900 returned EINVAL in the layout check before any station request. No locale GET appeared in the retained boot.
- 22G100 IO80211 e21ab28d9d7c315d94b1c1ee68119e76 builds a 900-byte request at 0x210387ad8. SSID length/data at 0x10/0x14, BSSID at 0x34 and key length/cipher/data at 0x40/0x44/0x4c match the 656-byte prefix. Decode only the verified prefix. Log a masked header on the first valid 900-byte decode and on invalid fields.
- 22G100 event 9 handling at 0x21037448c and 0x210394780 reads the first AP address at payload +0x10. For a non-scalar event 0x210394afc requests the result via type 21. Keep the 540-byte modern envelope, including the 24A446 result fields. Confirm this combination on hardware.
- 2026-12-13 revalidation: c4cb514 SHLOG retains slots 273..781 only, not the entire boot. No join line is retained; this does not prove no join occurred. SSID 902 uses 2437 MHz and 902-5G uses 5220 MHz, both already present in the original 20-channel table. Locale GET and the 26-channel table remain unqualified candidates, not an established root cause. Added full production Apple80211 dispatcher/reply host tests with station and OS substitutes, including negative missing-locale/reversed-reply regressions. Existing simulated association output no longer calls itself real joins.
- 2026-12-12 95e9c9d scans networks but user reports joining SSID 902 fails; generic congestion UI is not a root-cause code. Candidate fixes duplicate power-ON resetting lower join state, retains requested authentication metadata, completes interrupted joins once, suppresses nonpending failure duplicates and preserves real authorized automatic reconnect metadata. Raw NW\_STA\_UP remains required for success. Channel tables and credentials are unchanged; hardware verification pending.
- Exporting minimal wlan/bluetooth ADT placeholders avoids early launchd evaluation failures.
- Moved board.toml path ownership solely to configuration area; ShengUfs is bound via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446.

### Completion criteria {#network-completion}

- WCN7850 Wi-Fi and Bluetooth initialize cleanly.

### Current limits {#network-limits}

- The 900-byte name guard still excludes non-UTF-8 binary SSIDs and control characters other than NUL. On-device association, completion delivery, DHCP and traffic on 22G100 remain unverified. Bluetooth remains pending.

### Next action {#network-next_action}

- On a fresh 22G100 boot join 902. Check a900, type 20 return, join auth and station result, event 9 and type 21. Verify DHCP, traffic and reconnect on the device.

### Evidence {#network-evidence}

- `source`: [Duplicate power-ON guard, auth metadata retention, interrupted-join completion, and nonpending failure suppression; hardware verification pending](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/package/WifiNet.cpp)
- `source`: [Fixed-offset fixtures exercise 592/656/900, WPA2 key formats, optional BSSID, invalid fields and masked logging.](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/scripts/check-wifi-association.py)
- `source`: [52 dispatcher cases passed in C++17 and gnu++2b on Windows with GCC 16.2 without sanitizers. Covers both buffer paths, 32-bit auth, event 9 and type 21 success and bad-key results with a substituted station.](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/scripts/check-wifi-request-dispatch.py)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- nuwa SM8550 ADSP/AudioReach, QUP2 SE0 at 0x00880000, CS35L41 at 0x40/0x42, reset GPIO183/182.

### Configuration {#audio-configuration}

- Current iOS 18 uses NUWA\_AUDIO\_CS35L41=1, audio=1 and log-audio=1; earlier Stage 1 stub observations below are historical.

### Procedure {#audio-procedure}

- Compile AudioI2cDiagTests.c with GeniI2c.c and -std=c11 -Wall -Wextra -Werror; retain TouchBoardTests. Build through package.yml with init\_data=false; qualify playback separately on hardware.

### Development findings {#audio-findings}

- 2026-12-13 fa830d1 SHLOG 13745eb8 reached serving, refused 0 of 16 requests and reported 6257 writes, 6408192 frames \(133.5 s\), mix=0 and peak=0/0. The write cursor is an absolute frame position. The integer mix peak cannot distinguish exact silence from samples smaller than one S16 step. All eight VirtualAudio source locations matched the original 22G100 plugin \(SHA-256 abcf3dd64ddb47cfd24f36665a9913c911b7b516d7bb1a482d2ffd7c59aa8999\).
- Each kernel connection now releases only its own directions. An idle or overlapping client close used to stop both paths globally. Host tests cover overlapping ownership, duplicate stops, failed starts, exact zero, subnormal and nonfinite samples, gain, wrap and haptic isolation. The source of silent media playback remains open.
- 2026-12-13 c4cb514 SHLOG shows audio stage -49 and audiopd stage -11/result 0x80000484 with all 5 service requests refused. A non-null sheng\_adsp\_channel is only local registration; remote UP is separate. Keep the nonfatal PD candidate but preserve the original stage/result instead of overwriting all failures with -12. Execute the production audioThread and waitUp in 25 host cases per C++ standard: PD error recovery, remote-not-ready timeout, DSP/graph failures and InitGuard. Old diagnostic overwrite and missing readiness checks are rejected by negative tests; audible speaker output remains unverified.
- 2026-12-12 95e9c9d user test: volume slider and buttons work but speakers remain silent. Added nuwa-only FastRPC static audiopd creation after amplifier setup; retain the existing 64KiB audio buffer and use its checked unused 0x6000 page, not an extra hardcoded PA. Validate all stream mappings, response context and real result, bound channel/reply waits; publish \[audio-pd\] failure stages. Publish shared service early, queue Start/Stop only after shared ABI initialization, reject after init failure, interrupt idle DSP waits with a request sequence. Correct CS35L41 error/PLL masks without changing GPIO/I2C or amplifier power programs. Wire, extracted production transport/service/receive-wait tests pass C++17 and gnu++2b; real DSP/PCM/speaker success is not yet verified.
- 2026-12-10 CI 48478203129 acquired runner; initial QcomDwc3, SMMU bypass, audio-I2C diagnostic host steps passed. archive-07-build-sheng-source-storage then reported 64 warnings and 5 errors generated in BootLog.c but archived no error-line details. The actual source had conflicting declarations: native\_audio\_clock was simultaneously uint32\_t\[16\] I2C telemetry and the existing AudioService uint64\_t\[4\] ABI. Renamed only the new I2C array to native\_audio\_i2c\_clock and log tag to \[audio-i2c-clock\], preserving the existing AudioService native\_audio\_clock\[4\] and \[audio-clock\] row. Added positive coexistence and negative duplicate-ABI compiler checks. No warning suppression; rerun production CI before claiming complete compile.
- 2026-12-09 nuwa clock candidate: read-only TWRP evidence confirms bus 880000.i2c uses 400 kHz but its CS35L41 nodes are unbound, not a successful hardware reference. AudioProbe previously accepted any nonzero enabled clock without validating CLK\_SEL/DFS. NuwaAudioI2cClock now validates 19.2 MHz from existing DFS/current RCG settings, rejects active/wrong-protocol/FIFO-disabled engines before writing, applies Linux v6.12 400 kHz counts 5/12/24 and divider2, checks readback before prepare, and publishes \[audio-i2c-clock\] diagnostics. Legacy sheng path and GPIO/reset/rails/USB/args unchanged. Actual setupBus regression covers both board paths and C++17/gnu++2b; old production code fails, new code passes. Not yet device-qualified and not proof that the first NACK is resolved.
- 2026-12-09 SHLOG 0x1358d559: amp0 status=0x40000409 has NACK+CMD\_DONE, amp1 status=0x40000400 has NACK+TX\_WATERMARK but NO CMD\_DONE; both original phases are GeniWriteDone. Fix shared GENI software returning Idle on nonterminal errors: wait for terminal event or existing timeout ladder, preserve the first failure, do not feed FIFO or issue the read half. Baseline-negative/patched-positive host regression and diagnostic poison tests pass. This does not fix the cause of the first amplifier NACK, prove address ACK, or validate sound. Clock/reset/mux/rail/USB changes are not bundled; ASan/UBSan CI runner added but not yet executed.
- 2026-12-08 correction: db3f08d boot\_id 0x1366ba31 has st=-40 amps=0 i2cfail=2, status 0x40000409. Linux v6.12 maps bit10 to generic NACK, NOT data-only NACK; absence of bit9 does not prove address ACK. GPIO0/1 function2 and reset182/183 16mA are observed and unchanged. Added first-failure GP\_LENGTH/IOS/original phase before poll IRQ clear and timeout cancellation; native\_audio\_i2c\_amp\[6\]\[24\] retains each amp separately while the legacy 16-word last-failure view remains. Raw GP\_LENGTH needs firmware-specific interpretation. Local DTS amplifier nodes have no supply phandle or rail-enable GPIO, so no undocumented power vote is added; supply voltage is unmeasured. Sound/volume remain unverified.
- Stage 1 omits audio HAL and ADSP boot arguments cleanly.
- Expanded NuwaStage1Stubs.cpp with weak fallbacks for all 41 remaining optional/deferred arm64e symbols reported by kernel link.
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o\).
- Made all stubs in NuwaStage1Stubs.cpp strong non-weak definitions so ld -fixup\_chains emits zero chained fixup imports.
- Added 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) alongside aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) to fit iPhone17,2 prelink layout.
- Phase 2: removed GPU stubs now owned by Adreno740/GpuPowerProbe, retained 4 non-conflicting guarded 1-element BootLog weak-ring overrides \(-13.8 KiB \_\_DATA\) without duplicate vfs\_lookup/sleh symbols, and stubbed iokit\_physical\_descriptor\_close\_notify in NuwaStage1Stubs.cpp.

### Completion criteria {#audio-completion}

- Audio output works through native AudioHAL.

### Current limits {#audio-limits}

- fa830d1 had no audible media output with the service running. It is unknown whether overlapping connections contributed. HAL client IDs do not identify individual media apps.

### Next action {#audio-next_action}

- During device playback compare \[audio-route\], \[audio-mix\], \[audio-props\], \[audio-service\] and \[audio-io\] deltas. Confirm actual audible output and volume changes.

### Evidence {#audio-evidence}

- `source`: [Runs HAL output and routing helpers with synthetic PCM and substitutes for OS callbacks. Exercises both new SHLOG row formats.](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/scripts/check-audio-mix.py)
- `source`: [Exercises production playback and input ownership under overlapping opens, stops and closes in both C++ standards.](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/scripts/check-nuwa-audio-pd.py)
- `source`: [nuwa 16 mA reset candidate and failure-only GENI/TLMM snapshots; no device verification](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/package/AudioProbe.cpp)
- `source`: [Read-only snapshot regression cases using the real GENI failure state machine](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/package/AudioI2cDiagTests.c)

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- SM8550 EPSS CPUFreq domains, TSENS thermal controllers, RPMh, SPMI SDAM reboot cell, and fuel gauge.

### Configuration {#power-configuration}

- vmm-present = 1 and sleep-disabled = 1 in ADT; Phase 1 compiles CpuFreqProbe.cpp \(cpufreq=4\) and ThermalProbe.cpp \(thermal=1, thermal-ms=100\).

### Procedure {#power-procedure}

- Enable cpufreq=4 and thermal=1 thermal-ms=100 in Phase 1; add DSI DCS backlight and ADSP battery probes in later phases.

### Development findings {#power-findings}

- B-track verified nuwa AOP cmd-db + APPS RPMh v3 regulator control for display/touch rails.
- Added weak cpufreq, thermal, sleep, and probe fallbacks in NuwaStage1Stubs.cpp for clean Stage 1 arm64e static linking.
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o\).
- Made all stubs in NuwaStage1Stubs.cpp strong non-weak definitions so ld -fixup\_chains emits zero chained fixup imports.
- Added 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) alongside aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) to fit iPhone17,2 prelink layout.
- 2026-11-28 hardware test verified BootReset SPMI SDAM48 cell update \(ok=1\) and inherited UEFI watchdog feeding \(armed=1 inherited=1\).
- Phase 1: linked CpuFreqProbe.cpp and ThermalProbe.cpp into libNativeLegacyDisplay.late.a and verified cpufreq=4, thermal=1, thermal-ms=100 on 3705933 \(CI run 46116260120\).
- Phase 2: updated NuwaStage1Stubs.cpp to hand GPU power/DCVS over to GpuPowerProbe, stub iokit\_physical\_descriptor\_close\_notify, and drop duplicate vfs\_lookup/sleh symbols while retaining cpufreq/thermal and 4 compact BootLog weak-ring overrides.

### Completion criteria {#power-completion}

- CPUFreq/thermal telemetry, battery status, display backlight, and clean fastboot reset work under A-track.

### Current limits {#power-limits}

- Backlight \(MIPI-DSI DCS\) and ADSP fuel-gauge deferred to Phase 3/4.

### Next action {#power-next_action}

- Verify CPUFreq/Thermal rows in Phase 1 logs, then implement MIPI-DSI DCS backlight.

### Evidence {#power-evidence}

- `device`: [SPMI SDAM48 reboot cell ok=1 and watchdog armed=1 inherited=1 verified](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/package/BootResetCore.h)
  Command: <code>Inspect SHLOG001 [reset] row on 3705933 after cea9aa7 boot</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.
- `device`: [Phase 1 CPUFreq + TSENS thermal + ST FTM5 touch booted cleanly to iOS 27.0.1 desktop](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46116260120)
  Command: <code>Flash and boot ff754ba with cpufreq=4 thermal=1 thermal-ms=100 on 3705933</code>. Revision: `ff754baa5e7c63b9a7d8e472438248c29230e5b5`.

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`, `AppleKeyStoreState`.

### Hardware and dependencies {#packaging-inputs}

- Pinned UniXNU 137740473de6ce9026484f69eb3c5d1703cf77ee release pipeline, XnuPrelink, AppleKeyStoreState, OS-specific D64AP/D94AP fixtures, and matching installation seed.

### Configuration {#packaging-configuration}

- a-track-ios18 push builds out/nuwa/ios-18.6.2-22G100/nuwa\_ios18 on macos-15; manual dispatch retains ios-27.0.1-24A446/nuwa\_ios27. Both use pubglite55/uefi-nuwa and all unixnu-patches.
- Concurrency separates branch, OS and runner; installation seed cache keys and artifacts remain OS-specific.
- boot\_partition\_bytes = 201326592 matches 192 MiB boot\_a and boot\_b.

### Procedure {#packaging-procedure}

- With the original installation seed present, run scripts/package.sh --os ios-18.6.2-22G100 --uefi ../uefi-nuwa. Use --os ios-27.0.1-24A446 only with its matching installation assets. --init-data is only for an explicitly requested first installation, never routine branch migration or boot refresh.

### Development findings {#packaging-findings}

- 2026-12-13 added package/WifiProtocol.h to build-nuwa-legacy-display-27.py build-report source hashes; no seed, cache key, or deployment profile changes.
- 2026-12-13 added the C11 production HAL output and log-row host test to the audio step with ASan/UBSan on macOS. The Wi-Fi tests now include 900-byte requests. No changes to deployment profile, cache keys or seed inputs.
- 2026-12-12 added actual audiopd transport/service C++17/gnu++2b gates and Wi-Fi association ASan/UBSan gate. Manual CI uses macos-15 ARM64 per user; architecture-keyed rustup and minimal fileset caches unchanged. New normal/debug args 941/967 bytes include log-wifi=1; no source patch series, seed identity or userdata changes.
- 2026-12-08 0004 adds pm\_host to the existing QcomDwc3 host gate and a separate audio I2C diagnostic gate; new headers enter build-report source hashes. Dispatch one package run with runner=macos-15, os=ios-18.6.2-22G100, init\_data=false; commit skip-ci prevents a duplicate push run. No image/device action is implied by host checks.
- build-nuwa-legacy-display-27.py builds libNativeLegacyDisplay.late.a for D94AP without sheng-only firmware files \(nanosic/MCU\_Upgrade.bin or novatek\_nt36532\).
- Aligned NativeHidInput.cpp include precedence in build-nuwa-legacy-display-27.py with build-sheng-source-drivers.py \(-I hid-headers/include -idirafter SDK Kernel headers first\).
- payload.runtime disables gpu\_addon for Stage 1 while keeping Data seed \(180 GiB\) and trust cache bundling active.
- Routed ShengUfs via \[kernel.embedded\_components\] to build-sheng-source-storage.py --policy-dir scripts/policies/ios-27.0.1-24A446 so component-ShengUfs does not invoke ambiguous \*24A446 lookup.
- Emitted build/native-legacy-display/build-report.json in build-nuwa-legacy-display-27.py so XNU final link verification accepts libNativeLegacyDisplay.late.a.
- Added all 41 arm64e weak\_import link fallbacks in NuwaStage1Stubs.cpp \(BootLog.c multi-line counters, ml\_static\_mfree\_prepare, D94AP native\_legacy\_request\_layout, and deferred probes\).
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o in libShengSourceStorage.a\).
- Dropped \_\_attribute\_\_\(\(weak\)\) from NuwaStage1Stubs.cpp so Apple ld -fixup\_chains does not emit DYLD\_CHAINED\_IMPORT entries rejected by XnuPrelink/kc\_image.py.
- Added aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) and 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) to fit iPhone17,2 24A446 retained segment bounds.
- Updated .github/workflows/package.yml to apply patches/shengufs/\*.patch to device/drivers/ShengUfs and verified hardware-bootable artifacts in CI run 46107285654.
- Phase 1: build-nuwa-legacy-display-27.py now links NuwaFtm5Touch.o, CpuFreqProbe.o, and ThermalProbe.o into libNativeLegacyDisplay.late.a.
- Phase 2: added glslang, shaderc, spirv-tools, bison, pkgconf, and rustup toolchain 1.98.0 \(rust-src\) to package.yml for AdrenoMetal/Turnip; linked GpuPowerProbe.o in build-nuwa-legacy-display-27.py; exported Homebrew rustup/bin alongside cargo/bison PATH and applied patches/adrenometal/\*.patch in package.yml; cleaned NuwaStage1Stubs.cpp \(iokit\_physical\_descriptor\_close\_notify stub, 4 BootLog weak-ring overrides, no duplicate vfs\_lookup/sleh symbols\) for final XNU link.
- Phase 2 Run 2 fix: added patches/gopframebuffer/\*.patch application loop in package.yml and set wallpapers = \[\] in board.toml \[payload.runtime\].
- 2026-12-05: original zero-stub package run 47524691834 succeeded at 5ac4cc89a8346bc958163b8292cbc8df729f4c76; its prelink log reports 97 reviewed anchors, zero unresolved closure references and zero stubbed functions, with runtime qualification pending. Documentation-only ed7a6ad package run 47529708078 also succeeded; artifacts from the two runs remain separate.
- 2026-12-05: sibling-branch Actions caches are not shared. The first a-track-ios18 push can import installation-seed artifact 15935826913 from run 47524691834, verifying data.dbr SHA-256 f4ce1659726082b5b4a3efa6bfaa99cf3f9dddf32cb031ffaca4b2ebd39bc523 and copying its inputs.json. If neither an original backup nor a cache is available, push stops rather than creating a new seed. Explicit init\_data only applies when no seed already exists.

### Completion criteria {#packaging-completion}

- GitHub Actions package workflow produces boot.img, payload.img, kernel.macho, and package.manifest.json.

### Current limits {#packaging-limits}

- Requires UNIXNU\_UNIQUE\_CHIP\_ID and the matching saved installation seed. Historical iOS 27 device evidence does not qualify the iOS 18 package; current display and IOReport behavior are still pending hardware tests. The pinned seed artifact expires; if both it and the branch cache are unavailable, provide the original seed URL and SHA-256 rather than selecting init\_data.

### Next action {#packaging-next_action}

- Validate a-track-ios18 package CI, preserving seed identity and per-run artifacts. Independently verify the existing successful 5ac4cc8 package before resuming boot\_a/boot\_b-only tests; do not access userdata or use an install/reset entry.

### Evidence {#packaging-evidence}

- `source`: [Legacy display + KeyStore + HID + button + FTM5 touch + CPUFreq + Thermal + GpuPowerProbe archive recipe for D94AP](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/scripts/build-nuwa-legacy-display-27.py)
- `device`: [Phase 1 boot.img + payload.img resumed SHNGDATA and unlocked iOS 27.0.1 via touch](https://github.com/pubglite55/UniXNU-nuwa/actions/runs/46116260120)
  Command: <code>Flash package.yml run 46116260120 boot.img + payload.img to 3705933 and boot iOS 27.0.1</code>. Revision: `ff754baa5e7c63b9a7d8e472438248c29230e5b5`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- panic\_screen=true framebuffer text and kernel boot-args \(debug=0x14e, log=1\).

### Configuration {#diagnostics-configuration}

- panic\_screen = true, serial=3 omitted because nuwa exposes no wired UART.

### Procedure {#diagnostics-procedure}

- Inspect on-screen panic output or persistent logs during Stage 1 bring-up.

### Development findings {#diagnostics-findings}

- 2026-12-13 extended \[timebase\] row in BootLog.c with weak\_import ml\_timebase\_user\_fixups and native\_vmm\_hide\_hits counters \(user=%u vmm-hide=%u\) to confirm 24 MHz user timebase fixups and vmm-present process filtering on device without adding extra SHLOG rows.
- 2026-12-13 added \[audio-route\] per-device HAL starts/stops and bounded distinct speaker client count, plus \[audio-mix\] silent, sub-LSB, nonfinite and actuator write counts. Preserve all existing control-page offsets and assert disjoint ranges. The first eight output previews use unified logging. No microphone samples are logged.
- 2026-12-12 added \[audio-pd\] under existing log-audio prefix: stage, channel up, RX, send result, actual reply status, ignored replies, mapping mask, physical page and elapsed time. log-wifi=1 enables association failure evidence. Diagnostics are host-checked, not yet device-qualified.
- 2026-12-08 0004 adds \[usb pm\] under log-sys and two \[audio-i2c\] rows under log-audio. PM props bits report property presence only, never assert PMinit; return 8 remains not-initialized evidence. Audio live IRQ status can be zero after poll clears it; latched error\_status is retained. New rows are not yet device-verified; historical evidence below does not qualify them. Full check-boot-log-host.py remains unrun on Windows \(termios\).
- Leaving out serial=3 avoids probing an unwired UART console during early boot.
- Moved board.toml path ownership solely to configuration area; ShengUfs is now bound via \[kernel.embedded\_components\] in board.toml.
- Added BootLog.c multi-line weak\_import counters \(vt\_paravirt\_\*, vt\_host\_\*, cs\_native4k\_\*\) and BootDiagExport weak fallbacks to NuwaStage1Stubs.cpp.
- Removed duplicate boot\_kthread\_report\_nth stub from NuwaStage1Stubs.cpp \(already provided by BootUiTraceProbe.o\).
- Made all stubs in NuwaStage1Stubs.cpp strong non-weak definitions so ld -fixup\_chains emits zero chained fixup imports.
- Added 1-element strong native\_wifi\_\* overrides in NuwaStage1Stubs.cpp \(-72 KiB \_\_DATA\) alongside aston-iouserserver-compact-dispatch.patch \(-160 KiB \_\_DATA\_CONST\) to fit iPhone17,2 prelink layout.
- 2026-11-28 hardware test extracted 32 MiB SHLOG001 v5 ring from userdata tail \(ios27-log-2: uptime=284s, rounds=143, slots=143, msgbuf=131072 B\) with log-display/sys/input active.
- Phase 2: added log-gpu=1, retained 4 non-conflicting guarded 1-element overrides for unused BootLogDefaults.o weak rings \(-13.8 KiB \_\_DATA; removed duplicate vfs\_lookup/sleh overrides\), and stubbed iokit\_physical\_descriptor\_close\_notify in NuwaStage1Stubs.cpp while preserving all active GPU/display/input telemetry.

### Completion criteria {#diagnostics-completion}

- Boot stages and any failure diagnostics are readable on nuwa.

### Current limits {#diagnostics-limits}

- No wired UART; live logs require TWRP tail extraction or future USB CDC shell.

### Next action {#diagnostics-next_action}

- Inspect Phase 1 touch/cpufreq/thermal slots in SHLOG001 after booting.

### Evidence {#diagnostics-evidence}

- `device`: [SHLOG001 v5 captured 143 slots + 128 KiB msgbuf with zero write errors](https://github.com/lifengfeng05-code/UniXNU-nuwa/blob/343f118b7fed3ff3ad25d51b2009c71e3d7289d3/configs/nuwa_ios27_defconfig)
  Command: <code>Dump final 8192 blocks of userdata in TWRP after booting cea9aa7 with log-display=1 log-sys=1 log-input=1</code>. Revision: `cea9aa76d2b45778899328924c2f83a5857910c8`.

</div>
