# Xiaomi 13 \(fuxi\) SM8550 \(UniXNU\)

[UniXNU/UniXNU-fuxi](https://github.com/UniXNU/UniXNU-fuxi)

<div v-pre>

Xiaomi 13 \(fuxi, SM8550\) running iOS 27.0.1 \(24A446, V57AP\) arm64e with 16 KiB CPU / 4 KiB GPU hybrid paging, NativeMetal, locked 120 Hz DPU 9.0 UBWC 4.0 scanout, pure-kernel audio/haptics/camera/sensors/baseband, QcomIris decode+encode, and AppleAuthStore.

Source record: [porting.toml](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/porting.toml), `45c5f227510e708edb5a7e0ec32e43eca538c06b`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [camera](#camera) | `implemented` |
| [sensors](#sensors) | `implemented` |
| [baseband](#baseband) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- SM8550 SoC feed pinned to UniXNU/UniXNU-sm8550-common, V57AP iOS 27.0.1 \(24A446\) OS profile, and 16 pinned UniXNU/\* driver submodules.

### Configuration {#configuration-configuration}

- schema\_version = 2; \[arch\] page\_size = 16384; CONFIG\_XNU\_ARM64\_16K\_PAGES=y; CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE=n; \[payload.runtime\] gpu\_backend = 'native', data\_gib = 195, skip\_setup = true.

### Procedure {#configuration-procedure}

- Run python3 scripts/pre-push-check.py to validate configs, boot-args length \(&lt;1000 B\), manifests, scripts, DTS, and host tests.
- Run .github/workflows/package.yml on macos-26 to build kernel, UEFI, payload, and boot.img.

### Development findings {#configuration-findings}

- Migrated board.toml, configs/fuxi\_defconfig, os-profiles/ios-27.0.1-24A446-v57ap/profile.toml, feeds.toml, .gitmodules, and .github/workflows/&\#123;package,symbolicate&\#125;.yml to 100% UniXNU/\* repositories, 16 KiB CPU + 4 KiB GPU hybrid paging, NativeMetal, locked 120 Hz display, pure-kernel drivers, and OOBE-skipping persistent Data.
- Moved always-on SM8550 parity switches \(board-clock=7, sheng-video=1, thermal=1, cpufreq-boost=1, platform-sleep=1, gpu-owned-coherent=1, vmm-hide, disable-jobs\) into package/BootWatchdogPolicy.c PE\_builtin\_boot\_args\[\] while keeping board.toml kernel\_args under 1000 bytes.
- Restored the missing pexpert/gen/bootargs.c PE\_builtin\_boot\_args fallback hunk in fuxi-ios27-bringup.patch and added fuxi-owner-skip-launch-constraints.patch \(no-lc=1\) to patches/xnu/series; verified full iOS 27.0.1 SpringBoard Home Screen, Liquid Glass, TSENS thermal \(47-80 C\), GPU DCVS \(680 MHz, 6192 jobs\), touch, and OLED dimming on Xiaomi 13 hardware.
- Configured V57AP ADT properties for /chosen, /product/audio \(acoustic-id=8023\), /product/haptics \(closed-loop=1\), /product/camera, and /baseband \(mav25\).
- Updated .github/workflows/package.yml to pin uefi-fuxi@979056a2c273549ba3bb467cf479e942b99b6055 and run on the self-hosted unixnu-32g runner with 128-thread resilient IPSW prefetch, persistent local caches \(/Users/unixnu/unixnu-cache/&\#123;out,ipsw,firmware,apple-auth-deps,nativemetal-target,uefi-build,ath12k-deps,iris-deps&\#125;\), one-time firmware/data-seed bootstrap, and CA bundle export.
- Removed -no\_slto\_panic from board.toml \(\#37\) so single-CPU spinlock timeouts / bus hangs trigger a real XNU panic with frame-pointer trace instead of waiting silently for the 30 s Gunyah watchdog.
- Added \[adt.defaults.u32\] kern.vm\_compressor = 32 \(VM\_PAGER\_FREEZER\_WITH\_SWAP, matching stock V57AP DeviceTree /defaults\) in board.toml \(\#43\) while preserving boot-arg vm\_compressor= override precedence.
- Pinned UniXNU/NativeMetal@349bfcfeed21fd55cd4c430c852b0ff76539a725 in .github/workflows/package.yml \(with optional nativemetal\_ref override\) and .gitmodules \(drivers/NativeMetal\) \(\#46\).
- Added stock V57AP /product/audio actuator-cpms-bgd\_inst and actuator-cpms-bgd\_100ms properties to os-profiles/ios-27.0.1-24A446-v57ap/profile.toml \(\#47\).
- Aligned /product/camera in os-profiles/ios-27.0.1-24A446-v57ap/profile.toml with stock DeviceTree.v57ap.im4p capabilities \(20x photo zoom, 12x video zoom, front 1080p@60 / 720p@120, rear 1080p@240 slow-mo, HDR/burst/panorama; fixed-focus front/ultrawide remain 0\) \(\#48\).
- Removed vsync-fixed=1 from board.toml \(869/1000 B, autoreset=0\) and added built-in vsync-fixed=0, wifi-aspm=1, native-ufs-ah8=15, armcpu-psci-idle=2, and armcpu-edge=1 to BootWatchdogPolicy.c PE\_builtin\_boot\_args\[\] \(\#50\).
- Added scripts/stage-camera-firmware.py to board.toml \[payload.runtime\].firmware\_tools and updated .github/workflows/package.yml firmware cache readiness checks to require both a740\_zap.mbn and CAMERA\_ICP.mbn \(\#51\).
- Added persistent self-hosted device/.cache/dropbear symlink in .github/workflows/package.yml to cache the Dropbear 2025.88 release tarball across CI builds \(\#57\).
- Updated pinned UniXNU/NativeMetal SHA in .github/workflows/package.yml and .gitmodules to 0389d5fdb4c1875636ea702c91396a204ecc29da \(\#60\).
- Updated pinned UniXNU/NativeMetal SHA in .github/workflows/package.yml and .gitmodules to b41ac015eab73e55add97c8e700c7af4b1508d2f.
- Restored pinned UniXNU/NativeMetal SHA in .github/workflows/package.yml and drivers/NativeMetal to 13fdbead63070f54d7f0a95dfbbac80874fc1c81 \(NativeMetal\#131 revert restoring main byte-for-byte to 349bfcf to isolate fuxi changes from UniXNU-sheng; fuxi pure-GPU YCbCr CSC + fmad fix tested via nativemetal\_ref=fuxi/ycbcr-csc-turnip\).
- Added 3 live-verified V57AP \(24A446\) text\_fixups in board.toml \(14/32\): dasd+0xb7748 nil-model clean epilogue branch \(restoring functional dasd under lite=0 and eliminating Preferences 5 s sync-XPC hangs\) and dyld\_shared\_cache\_arm64e.28+0x39663e8/0x39663f0 WeatherUI MetalDeviceInfo supportXR10/supportXR10ForDevice: returning NO so WeatherUI selects native BGRA8Unorm\_sRGB on Adreno 740.
- Added eight V57AP \(24A446\) CMCapture text\_fixups in board.toml \(22/32, dyld\_shared\_cache\_arm64e.13\) that make BWPreviewStitcherNode and BWPreviewStitcherRenderer run with \_multiCameraStitchingEnabled = 0. On hardware, clearing the same two fields at run time replaced the green viewfinder \(VideoToolbox rotation -12914 on a zero-height rectangle\) with a normal picture; the fixup form is not yet verified on hardware and the cause of the zero height is unknown.

### Completion criteria {#configuration-completion}

- All UniXNU/\* source pins resolve, kernel\_args &lt; 1000 B, pre-push checks pass, and macos-26 CI run 51335587900 passed.

### Current limits {#configuration-limits}

- Device-specific unique\_chip\_id defaults to 00000001 with aks-data-identity=2; override via UNIXNU\_UNIQUE\_CHIP\_ID for custom MAC addresses.

### Next action {#configuration-next_action}

- Run full macos-26 CI build and verify on Xiaomi 13 12+256GB hardware.

### Evidence {#configuration-evidence}

- `source`: [16K/4K hybrid, NativeMetal, locked 120 Hz, LUN 0 userdata, and zero-config HyperOS firmware extraction configured in board.toml.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `Sm8550Platform`.

### Hardware and dependencies {#firmware-inputs}

- Official Xiaomi 13 HyperOS fastboot archive OS3.0.310.0.WMCCNXM \(8,392,539,293 B\) and UniXNU/uefi-fuxi \(FUXI\_RAM\_GB=12, Android boot header v4\).

### Configuration {#firmware-configuration}

- \[firmware.image\] declares official ROM URL and byte size; \[firmware\] preflight runs download-fuxi-firmware.py, extract-fuxi-firmware.py --delete-archive, and build-fuxi-dtb.py.

### Procedure {#firmware-procedure}

- Run scripts/download-fuxi-firmware.py and scripts/extract-fuxi-firmware.py --delete-archive to extract a740\_zap.mbn, a740\_sqe.fw, gmu\_gen70200.bin, vpu30\_4v.mbn, WCN7850 Wi-Fi/BT firmware, and sensors-pack.bin.
- Run scripts/build-fuxi-dtb.py to compile dts/fuxi.dts with sm8550.dtsi.

### Development findings {#firmware-findings}

- Implemented zero-config HyperOS OS3.0.310.0.WMCCNXM streaming extraction \(scripts/download-fuxi-firmware.py and scripts/extract-fuxi-firmware.py\) with SHA-256 verification and automatic cleanup of the .tgz and super.img after extracting &lt;25 MiB of required blobs.
- Pinned UniXNU/uefi-fuxi@979056a2c273549ba3bb467cf479e942b99b6055 with BootShim/InPlace.S \(text\_off=0, flags=0xa, FD\_CHECKSUM, append\_dtb=false\) and embedded UEFI-chunked ramdisk within the 192 MiB boot.img budget \(max\_image\_bytes = 201326592\).
- Updated scripts/download-fuxi-firmware.py to use progress-based stall timeouts \(45 s stall / 300 s range cap, 8 retries\) for reliable slow-link range downloads.
- Pinned and extracted official Xiaomi 13 OS3.0.310.0.WMCCNXM Titan 780 ICP firmware CAMERA\_ICP.mbn \(520,856 B, SHA-256 30da931f0c4371c34e144e072774708537218c999c51de472e02b1d88f1c72f1, PAS\_ID 0x21\) from odm/firmware/CAMERA\_ICP.mbn, added scripts/stage-camera-firmware.py wired into board.toml \[payload.runtime\].firmware\_tools and build-fuxi-runtime.py fingerprint, and hardened already\_extracted\(\) in both extract-fuxi-firmware.py and download-fuxi-firmware.py \(plus package.yml firmware cache probes\) to require every PINNED\_FILES digest so stale runner caches automatically re-download and extract newly pinned blobs \(\#51\).

### Completion criteria {#firmware-completion}

- All firmware manifests validate, dts/fuxi.dts compiles cleanly with dtc, and UEFI boot.img fits within 192 MiB.

### Current limits {#firmware-limits}

- First CI run downloads the official HyperOS ROM once before caching the small extracted firmware directory.

### Next action {#firmware-next_action}

- Verify firmware extraction and cache reuse in macos-26 CI.

### Evidence {#firmware-evidence}

- `source`: [Zero-config HyperOS OS3.0.310.0.WMCCNXM firmware and sensor-pack extractor implemented.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/scripts/extract-fuxi-firmware.py)

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- SM8550 8-core EPSS three-domain DVFS, L3/LPDDR5X BCM scaling, Edge scheduler, and 24 MHz virtual timebase.

### Configuration {#cpu-configuration}

- smp=1, armcpu-spi-ipi=1, armcpu-self-ipi=1, armcpu-edge=1, cpufreq=4, cpufreq-boost=1, timebase-hz=24000000, timebase-user=1.

### Procedure {#cpu-procedure}

- Compile CpuFreqProbe.cpp + CpuFreqSnapshot.h with MiCode kalama-thermal.dtsi / SM8550 ThermalPolicy.h \(95 C boost ceiling\) and validate CPU/GPU/DDR/xo-therm curves with thermal\_policy\_host and thermallevel\_host.

### Development findings {#cpu-findings}

- Aligned CPU frequency scaling, Edge cluster scheduling, CCIDX cache geometry, and PSCI idle hooks \(fuxi-cpu-sched-ccidx.patch, fuxi-psci-idle.patch\) with SM8550 16 KiB kernel parity.
- Added a 200 ms bounded timeout in reclaimMemBcmInFlight\(\) \(CpuFreqProbe.cpp\) so a stalled memBcm TCS transaction releases sm8550\_apps\_smmu\_lock instead of deadlocking AudioProbe, ModemProbe, BluetoothProbe, and VideoProbe; logged memT timeouts/in-flight state.
- Synced CpuFreqProbe.cpp and CpuFreqSnapshot.h with UniXNU-sheng \(gMemBcmLock, ACV=8 only at tier&gt;=2, dynamic L3, sheng\_sched\_low\_power, render/game-knee/anti-LMh, quiesceForSleep\), pinned drivers/ArmCpu@cec5600, preserved fuxi 200 ms TCS timeout reclaim and fuxi\_cpufreq\_display\_power/wake, defaulted cpufreq-panel-off-park=0 on iOS, and aligned ThermalPolicy/ThermalLevel/ThermalProbe strictly to MiCode kalama-thermal.dtsi \(DDR 90/5 C unconditional BCM cap, stateful xo-therm 78/8 &amp; 80/10 C folded into ThermalLevel, removed modem CPU/GPU clamp, restored SM8550 silicon trips, GpuDcvsPolicy.h 95/5 C single source of truth; PR \#10\).
- Cleared APPS RSC DRV 2 IRQ\_ENABLE bit 2 in CpuFreqProbe.cpp initMemBcm\(\) and under AppsSmmuLock before programming shared TCS 2 in sendMemBcmTier\(\) \(\#38\).
- Wired ThermalPolicy.h sheng\_cpufreq\_heavy\_framing\(\) and sheng\_cpufreq\_mem\_tier\(\) into CpuFreqProbe.cpp \(\#50, keeping CpuFreqSnapshot.h 0-diff vs sheng\) to gate brightQuiet, P/Prime framing lifts, l3IdleQuiet, L3/DDR targets, and 32 ms idle poll while gating activeGpuLoad on real GPU demand \(&gt;= 80 pm\), and exported fuxi\_cpufreq\_snap\_line\(\).

### Completion criteria {#cpu-completion}

- All 8 cores boot under SMP with dynamic EPSS DVFS, 24 MHz virtual timebase, and MiCode-aligned CPU/GPU/DDR thermal policy.

### Current limits {#cpu-limits}

- Panel-off PSCI core parking defaults off \(cpufreq-panel-off-park=0\) on iOS until on-device standby wake is qualified.

### Next action {#cpu-next_action}

- Benchmark sustained 120 Hz UI and multi-core thermal behavior on device.

### Evidence {#cpu-evidence}

- `source`: [SM8550 3-domain EPSS DVFS and L3/LPDDR5X BCM scaling wired with fuxi handheld thermal policy.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/package/CpuFreqProbe.cpp)

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- 12 GiB LPDDR5X DRAM window \(8 GiB owned\_memory\_size = 0x200000000\), 16 KiB CPU page tables, 4 KiB Adreno GPU SMMU stage-1 tables, and Apps SMMU bypass/contexts.

### Configuration {#memory-configuration}

- \[arch\] page\_size = 16384, owned\_memory\_excluded\_ranges = 64, owned\_memory\_outside\_ranges = 64, owned\_memory\_outside\_reserved = \['0xd0000000:0x70000'\], loader\_inputs = true, vm\_compression\_limit = 163840, kern.vm\_compressor = 32 \(VM\_PAGER\_FREEZER\_WITH\_SWAP\), kernel\_stack\_pages = 2.

### Procedure {#memory-procedure}

- Compile dts/fuxi.dts against UniXNU-sm8550-common/dts/sm8550.dtsi and verify ArmSmmu4K + GPU SMMU tables in prelink.

### Development findings {#memory-findings}

- Migrated fuxi to 16 KiB CPU + 4 KiB GPU hybrid paging with 64 excluded/outside memory slots and loader\_inputs=true matching SM8550 parity, removing obsolete 4K-only bootstrap-table hacks.
- Preserved 8 GiB arm64 shared region sizing \(fuxi-shared-region-size.patch\) for V57AP 24A446 dyld\_shared\_cache\_arm64e.
- Synced AppsSmmuLock.h to UniXNU-sheng weak\_import null-guarded parity.
- Enabled iOS 27 Memory Freezer parity \(CONFIG\_FREEZE, VM\_PAGER\_FREEZER\_WITH\_SWAP = 32\) in PR \#43 by removing legacy RAM-seed-era vm\_compressor=2 from BootWatchdogPolicy.c, setting \[adt.defaults.u32\] kern.vm\_compressor = 32, preserving vm\_compression\_limit=163840 \(2560 MiB in-core + 640 MiB freezer\_incore\_cseg\_acct = 3200 MiB VA\), and adding fuxi-swapin-io-priority.patch for transient THROTTLE\_LEVEL\_TIER0 Freezer thaw reads on native UFS.

### Completion criteria {#memory-completion}

- 16K CPU kernel and 4K GPU SMMU page tables coexist cleanly with full 8+ GiB memory adoption.

### Current limits {#memory-limits}

- GPU SMMU continues to use 4 KiB stage-1 mappings for Adreno 740 hardware compatibility.

### Next action {#memory-next_action}

- Verify live 16K/4K hybrid boot and memory pressure metrics on 12 GB Xiaomi 13.

### Evidence {#memory-evidence}

- `source`: [Xiaomi 13 SM8550 board device tree with memory map, SMMU streams, and peripheral bindings.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/dts/fuxi.dts)

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8550 UFSHC \(0x1d84000\) LUN 0 userdata partition on 12+256GB Xiaomi 13 \(LBA 3110976..62165000, 4096 B/LBA\).

### Configuration {#storage-configuration}

- drivers/ShengUfs pinned to UniXNU/ShengUfs@d9cdb02c; native-source-storage=1, native-ufs-root=1, data-persist=2, owner-staged-apps=1, owner-dataprotect=1; 195 GiB persistent APFS Data with skip\_setup=true.

### Procedure {#storage-procedure}

- Generate userdata-root-sparse.img for LUN 0 userdata and packed 195 GiB --skip-setup data.dbr seed.

### Development findings {#storage-findings}

- Switched storage to upstream UniXNU/ShengUfs targeting 12+256GB LUN 0 userdata directly \(removed custom partition-name fork\) and enabled OOBE-skipping 195 GiB persistent APFS Data.
- Seeded /private/var/vm \(mode 0755\) in scripts/prepare-fuxi-data-seed.py \(\#43\) and added idempotent boot-time mkdir in BootWatchdogPolicy.c so both fresh and existing persistent data-persist=2 volumes support /private/var/vm/swapfileN for iOS 27 Memory Freezer.
- Pre-created standard iOS mobile/system container root directories \(containers/Data/InternalDaemon, mobile/Containers/&\#123;Data/Application,Data/InternalDaemon,Data/PluginKitPlugin,Shared/AppGroup,Temp&\#125;\) in scripts/prepare-fuxi-data-seed.py \(\#51\).

### Completion criteria {#storage-completion}

- Verified OS/SystemOS root mount and persistent 195 GiB Data volume resume cleanly across reboots with OOBE skipped.

### Current limits {#storage-limits}

- Flashing userdata-root-sparse.img replaces Android userdata on LUN 0 unless dual-boot partitioned.

### Next action {#storage-next_action}

- Confirm first-boot OOBE skip and persistent Data resume on 12+256GB hardware.

### Evidence {#storage-evidence}

- `source`: [LUN 0 userdata geometry \(3110976..62165000\) and upstream ShengUfs wired.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/board.toml)

## Display {#display}

`implemented`

Components: `GopFramebuffer`, `AppleKeyStoreState`.

### Hardware and dependencies {#display-inputs}

- Samsung E6 1080x2400 single-DSI DSC command-mode OLED panel, SM8550 DPU 9.0 \(4-layer SmartDMA v2.5 + VIG0 QSEED4 + UBWC 4.0 + HW TE VBlank\), V57AP IOMobileFramebufferLegacy ABI, and AppleKeyStoreState.

### Configuration {#display-configuration}

- vsync=120, vsync-fixed=1 \(locked 120 Hz, BootWatchdogPolicy.c; gop-timed-present=1 macOS-only\), dpu-scanout=2, dpu-ubwc=2, dpu-vblank=1, dpu-layers=4 \(driver default\), ca-triple-buffer=1, fb-gpu=1, fb-bgra=1, fb-half=2, backlight=1, aks=1, aks-sls=3, aks-data-identity=2, aks-keybag=1.

### Procedure {#display-procedure}

- Build NativeLegacyDisplay via drivers/GopFramebuffer and register QcomDsiDcsDisplay locked-120Hz 4-layer DPU 9.0 backend in build-fuxi-touch-hid-27.py.

### Development findings {#display-findings}

- Integrated pure-kernel UniXNU/QcomDsiDcsDisplay for locked 120 Hz Samsung E6 OLED scanout \(ProMotion disabled, zero 60 Hz fallback\), DPU 9.0 UBWC 4.0 + QSEED4 scaling, hardware TE VBlank, and OLED brightness control.
- Removed legacy 550-line GopFramebuffer source patching in build-fuxi-legacy-display-27.py, synced KeyStoreProbe.cpp + AksDiagExport.h to full AKS SLS/data-identity/keybag parity, and switched LegacyDisplayProbe.cpp to extern native\_legacy\_panel\_off matching NativeLegacyDisplay.late.o.
- Deferred INTF\_1 TEAR\_CHECK reprogramming until vblank arm and preserved UEFI cont\_splash TEAR\_CHECK registers when already enabled \(UniXNU/QcomDsiDcsDisplay\#1, fe579183\), eliminating CTL\_0 flush latch stalls \(2013/2013 latches, avg 5.18 ms, late=0\).
- Added backboardd to PE\_builtin\_boot\_args vmm-hide so QuartzCore emits 8-bit BGRA instead of half-float RGhA for zero-copy DPU 9.0 direct scanout, and exported read-only hw.unixnu\_dpu\_ubwc\_scanout in BootDiagExport.c \(+ kern\_newsysctl.c allowlist\) for NativeMetal UBWC 4.0.
- Updated fuxiDisplayDiagThread and native\_hid\_input\_requested to count native\_legacy\_direct\[0\] alongside native\_legacy\_transfer\_calls so DPU9 zero-copy direct scanout does not trigger the t=45s text-console takeover or stall HID auto-home gating; hardware fx\_t3 verified UBWC 4.0 zero-copy \(4465/4492 frames, 0 errors, avg latch 5.34 ms, late=0\).
- Added startAudioPd sub-stage/status and modem/GNSS/xigua/sdx70 boot telemetry to fuxiStallDiagThread in LegacyDisplayProbe.cpp and bumped drivers/QcomDsiDcsDisplay to 117e1ed \(UniXNU/QcomDsiDcsDisplay\#2 default-enabled dpu-vblank/scanout/ubwc/backlight\).
- Synced GeniI2c.c/.h to full UniXNU-sheng buffered FIFO watermark transfer parity.
- Pinned drivers/GopFramebuffer@37ef1e2f \(GopFramebuffer\#23: 4-layer DPU frontend with MaxNumLayers=4, IOMFBDisableFlip=true, 64 MiB directPages, ValidatedPlan\[32\], hard -2 UBWC reject, 8-bpp RGhA bounds fix, cursor fast-path, NativeSandboxGrantProcess, v1 zero-regression\) and bumped drivers/QcomDsiDcsDisplay@fa7025fb \(QcomDsiDcsDisplay\#3: SM8550 DPU 9.0 SmartDMA v2.5 REC1, CTL\_LAYER\_EXT4 0x00b8, LM\_0 stages 3..10, VIG0 QoS, CSC10, QSEED4/SW\_PIX\_EXT, removed-pipe cleanup, UBWC 0x12c+0x138 W1C, 3-stage scanout-busy handoff, MiCode m3\_panel\_common.dtsi 8-cmd off &amp; smooth dimming, default 4-layer fuxi\) in PR \#13.
- Guarded native\_adreno\_preempt\_stats in LegacyDisplayProbe.cpp when GX is IFPC-collapsed \(\#35; verified fw\_fails=0 in fx\_t9\), bumped drivers/QcomDsiDcsDisplay to 45f46e5 \(\#38 / QcomDsiDcsDisplay\#6\) so standby sleep uses reversible HS DCS 0x28/0x29 without Samsung E6 LDO shutdown \(98 01 09 80 / F6 02\) and serializes standby sleep after backlight fade reaches 0, and expanded LegacyDisplayProbe.cpp haptics telemetry to hap=%d\(%d+%d/%d\) \(\#47\).
- Stopped issuing live GX MMIO reads via native\_adreno\_preempt\_stats\(\) from LegacyDisplayProbe.cpp fuxiStallDiagThread whenever IFPC is wanted or armed, decoupled GPU/Wi-Fi display power transitions off the synchronous IOKit PM workloop via thread\_call\_enter, and added \[fuxi-snap-cpu\], \[fuxi-snap-therm\], \[fuxi-snap-pwr\], backlight stats, and SDX70 power telemetry \(\#50\).
- Bumped drivers/QcomDsiDcsDisplay to 2ee278cd \(\#51 / QcomDsiDcsDisplay\#7: serialize DSI0 CMD-DMA backlight against DPU9 CTL\_0 kickoffs, clear sticky QCOM\_DSI\_INT\_ERROR BIT 24 and 6 DSI0 W1C status registers, mask polled-only DSI0\_INTR\_CTRL IRQ bits, and pace backlight fadeStep at 16 ms\).
- Added \[fuxi-cam-hw\] Titan 780 zero-copy &amp; ICP PIL telemetry to LegacyDisplayProbe.cpp \(\#52\).
- Bumped drivers/QcomDsiDcsDisplay to 7a9160b \(\#54 / QcomDsiDcsDisplay\#8: 3-tier 10/25/1000 us STATUS0.MDP\_BUSY polling up to 20 ms eliminating \~73% -8 failures against UEFI 120 Hz TE autorefresh valleys, serialized non-dropping IOWorkLoop wake/120Hz/sleep DCS retry preventing black screen on wake, preserved visible gLastLit across pre-sleep CoreBrightness dim ramps, and added max\_mdp\_wait\_us/last\_status0 telemetry in LegacyDisplayProbe.cpp \[fuxi-snap-io\]\).
- Bumped drivers/QcomDsiDcsDisplay to 8e6c3ca \(\#56 / QcomDsiDcsDisplay\#9: prevent ensurePanelAwake\(\) from clearing gNeedDisplayOn when qcom\_e6\_standby\_wake fails on an already-awake panel, and log raw DSI\_CTRL register in wake recovery retry diagnostics\).
- Bound the 6 real V57AP \(24A446\) com.apple.iokit.IOSurface planar getters \(\_native\_legacy\_surface\_plane\_&\#123;offset,size,width,height,stride,element&\#125;\) in scripts/legacy-display-24A446-v57ap.json \(matching \_fuxi\_surface\_plane\_\* addresses\) and removed the 6 zero-stubs from scripts/build-fuxi-legacy-display-27.py so DPU 9.0 VIG0 + CSC10 can scan out 420v/420f/x420/xf20 video surfaces directly in hardware while keeping native\_legacy\_surface\_copy\_value returning nullptr \(\#59\).
- Bumped drivers/QcomDsiDcsDisplay to c6133dd \(\#60 / QcomDsiDcsDisplay\#10: enable DPU 9.0 kCapYuvNv12P010 hardware VIG0+CSC10 YUV direct scanout + UBWC guard + fast-flip zeroing matching UniXNU-sheng\).
- Bumped drivers/QcomDsiDcsDisplay to 00a2ace \(QcomDsiDcsDisplay\#11: assert CTL\_FLUSH\_MASK\_CTL BIT 17 and align programPipeAddresses/initPipeFromVig0Qos 1:1 with UniXNU-sheng so multi-layer BGRA UI overlays latch alongside VIG0+CSC10 video\).
- Bumped drivers/QcomDsiDcsDisplay to ba763a4 \(QcomDsiDcsDisplay\#12: Q16.16 product nits, 404 B backlight-marketing-table, full Samsung E6 m3 0x004..0xfff SDR+HBM curve, CBAurora sunlight HBM 6001..24000 lux -&gt; 500..1200 nits, exact BrightnessMilliNits + brightness-nits-cap\) and drivers/GopFramebuffer to 3d84569 \(GopFramebuffer\#26: serialize cursorOnly CTL\_FLUSH latch, frameCounter-before-pollLatched, UBWC pixelOffset/totalBytes &amp; YUV yBase/uvBase sync, speculative background isolation, blank single-flush\); updated LegacyDisplayProbe.cpp to derive dot-pitch from active canvas width \(video.v\_width 1080 -&gt; 414 ppi\) and log boot/ubwc/layers in \[fuxi-snap-io\] plus weak-imported armcpu\_stats\_row\(1u\) PSCI residency in \[fuxi-snap-pwr\].
- Bumped drivers/QcomDsiDcsDisplay to 6f1ea78 \(QcomDsiDcsDisplay\#13-\#14: publish CBAurora CLTM/UPO 500-nit / 1.18x HBM entry thresholds and extract rd\_ptr\_frame\_count from INTF\_TEAR\_INT\_COUNT\_VAL\[31:16\] \| 0x10000\) and drivers/GopFramebuffer to 3ff6eb4 \(GopFramebuffer\#28: validate iOS 27 per-layer rotation/uiEdgeMode/uiSoftEdgeCoverage/EDRCompensation, UBWC dry-run parity, and valLayerState failure resync\).
- Bumped drivers/GopFramebuffer to 379eaa8 \(GopFramebuffer\#29: 120 Hz zero-prepare\(\) companion-UBWC anchor PA cache and mlSyncValidatedStateLocked\(\)\).
- Bumped drivers/QcomDsiDcsDisplay to b70e696 \(QcomDsiDcsDisplay\#15: drive fuxiDpu9FrameCounter from real 120 Hz hardware RD\_PTR TE IRQ counter vb-&gt;irq\_count with disarm/blank/suspend/staleness gating, fixing live 50 ms latch stall / 10 FPS under UEFI external TE mode\).
- Bumped drivers/QcomDsiDcsDisplay to 90c3f9b \(QcomDsiDcsDisplay\#16: export native\_adreno\_clear\_ubwc\_by\_anchor to unpair stale UBWC4 companions\) and drivers/GopFramebuffer to 94af491 \(GopFramebuffer\#30: prevent HW VBlank CoarseOvershoot and arm VBlank before frameCounter\); defaulted BootWatchdogPolicy.c to vsync-fixed=1 \(moving gop-timed-present=1 to XNU\_TARGET\_OS\_OSX\).
- Traced the 1080x2400 @3x status bar through 24A446: SBHScreenTypeForBounds has no 360x800 pt entry and returns D22Zoomed, whose notch-shaped exclusionArea matches no 1080-pixel-wide SystemStatusUI provider, so STUIStatusBarVisualProvider\_Fallback \(signal, Wi-Fi, battery only\) is used. text\_fixups select D93Zoomed and a sensor area centered on the punch hole; the canvas, scanout and layer assignment keep the panel-native 1080x2400 path.

### Completion criteria {#display-completion}

- Locked 120 Hz DPU 9.0 UBWC 4.0 scanout, HW VBlank, OLED dimming, and AKS keybag initialize cleanly.

### Current limits {#display-limits}

- Panel runs strictly at locked 120 Hz without dynamic VRR/ProMotion switching.

### Next action {#display-next_action}

- Measure locked 120 Hz VBlank cadence and zero-tearing frame pacing on hardware.

### Evidence {#display-evidence}

- `source`: [16K-aligned V57AP LegacyDisplay, SoftwareAES, and AKS builder aligned with upstream GopFramebuffer.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/scripts/build-fuxi-legacy-display-27.py)

## Input {#input}

`implemented`

Components: `QcomGeniSpi`, `ShengHidInput`, `ShengNovatekTouch`.

### Hardware and dependencies {#input-inputs}

- ST FingerTip FTM5 SPI touchscreen \(QUP1 SE4\), PM8550/PM8550B power/volume buttons, and PM8550B HAP525\_HV LRA haptics wired to NativeIOA2ActuatorOps.

### Configuration {#input-configuration}

- offline-hid-input=1, offline-hid-home=1, fuxi-touch=4, touch-hid=1, buttons=1, haptics=1.

### Procedure {#input-procedure}

- Build ShengHidInput, FuxiFtsTouch, FuxiHidButtons, and QcomPmicHaptics inside build-fuxi-touch-hid-27.py with V57AP PAC vtable verification.

### Development findings {#input-findings}

- Migrated touch and haptics to dedicated UniXNU/FuxiFtsTouch and UniXNU/QcomPmicHaptics submodules, wiring PM8550B LRA directly to NativeIOA2Audio actuator callbacks and deleting legacy in-tree touch/haptics copies.
- Verified V57AP IOHIDDevice and IOHIDEventService PAC bindings including ambientLightSensorEvent \(0xfffffe000a0e53d8\).
- Updated native\_hid\_input\_requested in HidInputProbe.cpp to count native\_legacy\_direct\[0\] alongside native\_legacy\_transfer\_calls so DPU9 zero-copy direct scanout satisfies the &gt;= 2 frame HID readiness gate.
- Bumped drivers/FuxiFtsTouch to f79e121 \(UniXNU/FuxiFtsTouch\#1 default-enabled fuxi-touch=4 with boot-arg opt-out\).
- Bumped drivers/FuxiFtsTouch to 1d7563e \(\#38\) to use SM8550 active TCS 2 instead of sleep TCS 3, keep TCS 2 IRQ bit 2 cleared, and poll CONTROLLER\_IDLE + CMD\_STATUS\_COMPL.
- Bumped drivers/QcomPmicHaptics to f215329 \(\#47 / QcomPmicHaptics\#1\) reducing SPMI startup delay from 18 s to 500 ms and calling native\_ioa2\_audio\_publish\_actuator\_ops\(\) immediately upon PM8550B HAP525\_HV ready so Actuator + AHSFirmwareReadyNotifier exist well inside VirtualAudio's 8 s boot window.
- Wired package/FuxiMmRails.cpp into scripts/build-fuxi-touch-hid-27.py alongside VideoProbe.cpp so shared SM8550 MMCX/MXC/MM1 rails compile into libFuxiTouchHid.a \(\#50\).
- Bumped drivers/FuxiFtsTouch to 7f1a075 \(shared SMMU group and GCC vote locks, official retry counts, bring-up retries, reset at display on, FuxiFtsTouch registry node\).
- Bumped drivers/FuxiFtsTouch to 4b712833 \(\#51 / FuxiFtsTouch\#3: interrupt-safe IOSimpleLock for TTW state to prevent priority-inversion livelock\).
- Added read-only V57AP-ABI-verified FuxiHidThermal \(package/FuxiHidThermal.&\#123;h,cpp&\#125;, registered via HidInputProbe.cpp and compiled/PAC-checked in build-fuxi-touch-hid-27.py with \_\_ZN10IOHIDEvent16temperatureEventEyij=0xfffffe000a0e57c8 in scripts/hid-event-service-24A446-v57ap.json\) exposing V57AP-Info.plist Tarc \(0x54617263, native\_fuxi\_xo\_mc\) and NAND CH0 temp \(0x544e306e, native\_thermal\_mc\[1\]\[9\]/THERMAL\_GROUP\_OTHER\) on \(0xff00, 5\) to satisfy thermalmonitord HID temperature matching.
- Haptics follow Xiaomi's qcom-hv-haptics.c: iOS's 48 kHz Actuator waveform is streamed through the PM8550B FIFO at 24 kHz with VMAX 7200 mV, auto resonance off and the RC clock calibrated by count; the LRA period comes from the status words the bootloader leaves \(160..185 Hz, default 175 Hz\); effects, primitives and the constant vibration use the device tree's values; FuxiSleep.cpp turns the module off for sleep. kern.unixnu\_haptics reports the FIFO levels, kern.unixnu\_haptics\_play plays effects. Simulated on the host; hardware result pending.

### Completion criteria {#input-completion}

- 10-finger touch, tap-to-wake, hardware buttons, and LRA haptics operate cleanly in kernel space.

### Current limits {#input-limits}

- ShengNovatekTouch is carried only as a catalog dependency of ShengHidInput; fuxi runs FuxiFtsTouch.

### Next action {#input-next_action}

- Verify FTM5 touch wake recovery on device.
- Read kern.unixnu\_haptics after a haptic: underruns=0, lowest above 0, protected=0.

### Evidence {#input-evidence}

- `source`: [Pure-kernel touch, HID buttons, and PM8550B LRA haptics integrated with V57AP PAC verification.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/scripts/build-fuxi-touch-hid-27.py)

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoFirmware`, `AdrenoPM4`, `NativeMetal`, `QcomIris`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 740 GPU + GMU + Xiaomi production SecureBoot-signed a740\_zap.mbn, UniXNU/NativeMetal, and SM8550 VPU30 \(UniXNU/QcomIris\).

### Configuration {#gpu-configuration}

- gpu-power=9, gpu-metal=1, gpu-dcvs=1, gpu-addon=1, sheng-video=1 \(gpu-owned-coherent, gpu-ifpc, gpu-acd default ON in driver/probe\); QcomIris built with -DQCOM\_IRIS\_ENABLE\_ENCODER=1 -DQCOM\_IRIS\_HEAP\_TABLES=1.

### Procedure {#gpu-procedure}

- Build Adreno740 kits and V57AP AGXAccelerator; build NativeAdrenoMetal.bundle via UniXNU/NativeMetal \(--target ios27 --pagesize 16384\); build QcomIris with encoder and heap-table flags.

### Development findings {#gpu-findings}

- Deprecated and deleted legacy Vulkan-translation GPU scripts/patches, migrating 100% to UniXNU/NativeMetal with 16 KiB signing and opt-in --ios-air-cache.
- Upgraded GpuPowerProbe.cpp to full SM8550 DCVS, IFPC, and LLCC v4.1 parity \(GpuDcvsPolicy.h, GpuIfpc.h, GpuLlcc.h\).
- Pinned UniXNU/QcomIris@b42b99fd with hardware AV1/VP9/H.264/HEVC decode, H.264/HEVC encode, and heap tables enabled \(-DQCOM\_IRIS\_ENABLE\_ENCODER=1 -DQCOM\_IRIS\_HEAP\_TABLES=1\).
- Added sheng\_scm\_lock/unlock serialization around TrustZone SCM calls in VideoProbe.cpp and synced QcomScm.h with UniXNU-sheng \(QCOM\_SCM\_OWNER\_SIP, QCOM\_SCM\_OWNER\_TRUSTED\_OS, qcom\_scm\_fn\_call, qcom\_scm\_args4\).
- Restored non-coherent VPU3 cleanToPoc\(\) calls in VideoProbe.cpp \(\#6\), added AppsSmmuLock::ready\(\) + bounded RSC TCS IRQ polling in vote\(\), and added boot/periodic \[fuxi-video\] telemetry across VideoProbe, VideoToolboxProbe, and LegacyDisplayProbe.
- Pinned UniXNU/Adreno740@f7bcadd \(Adreno740\#41 default native\_adreno\_owned\_coherent=1\), fixed sticky 0x23b13 IFPC checks in GpuIfpc.h \(+ gpu\_ifpc\_host ASan+UBSan test\), wired early-boot serialized AOSS QMP &\#123;class: gpu, res: acd, val: 1&\#125; in AdspProbe.cpp/GpuPowerProbe.cpp with fail-closed ACD gate, defaulted gpu-ifpc/gpu-acd/gpu-owned-coherent ON, and enabled single-file packed NativeAdrenoMetal.bundle/air-cache.nmpack by default in build-fuxi-runtime.py and package.yml \(\#9\).
- Bumped drivers/Adreno740 to 7bc4d61 \(\#37 / Adreno740\#43: CP\_SET\_MARKER\(0x101\) IFPC disable emitted at start of NativeAdrenoRing::emitPrologue\(\) before context reset, CP\_SMMU\_TABLE\_UPDATE, cache flush, and WFI\) and added dsb sy before releasing SHENG\_GMU\_REG\_KEEPALIVE in GpuIfpc.h and after RBBM\_INT\_CLEAR\_CMD / RBBM\_INT\_0\_MASK writes in GpuPowerProbe.cpp.
- Fixed GPU DCVS 100 ms x span=3 idle-floor dilution and iOS display\_wake suppression \(\#45\): extracted ShengGpuDcvsSpan / sheng\_gpu\_dcvs\_span\_record\(\) in GpuDcvsPolicy.h \(upstream msm\_gpu\_devfreq.c .polling\_ms = 50 parity, clearing stale prior span slots on &gt;= 50 ms windows and slow-&gt;fast transitions\) and defaulted gpu-dcvs-display-wake to SHENG\_GPU\_DISPLAY\_WAKE\_ALWAYS \(2\) on \!XNU\_TARGET\_OS\_OSX while preserving DESKTOP \(1\) on macOS and all existing floor/idle/boost defaults; verified via gpu\_dcvs\_policy\_host.
- Pinned UniXNU/NativeMetal@349bfcf \(main &gt;= 6001811: PR \#114 Seatbelt /var stat-before-mkdir fix, PR \#115 skipping blocking iOS F\_FULLFSYNC on runtime shader compiles, and PR \#112 unused helper removal\) in both drivers/NativeMetal and .github/workflows/package.yml \(\#46\).
- Unstuck Adreno 740 IFPC via sheng\_gpu\_ifpc\_should\_pause\_ex\(\) light-compositor resume \(cur &lt;= L2 &amp;&amp; busy &lt; 80 pm for &gt;= 500 ms\), gated GpuDcvsPolicy.h display\_bound/wake\_active on real demand \(touch \|\| busy &gt;= 80 pm \|\| job &gt;= 4 ms\), mandated ACKed GMU\_OOB\_GPU\_SET under gIfpc.lock before any thread-context GX read/non-WPTR write in sheng\_gpu\_ifpc\_fenced\_mmio\(\)/ringMmioIfpc\(\), latched native\_gpu\_ifpc\_last\_fail\[2\] unconditionally, decoupled fuxi\_gpu\_display\_power\(false\) via thread\_call\_enter, and updated VideoProbe.cpp to acquire/release shared MMCX/MXC/MM1 rails via fuxi\_mm\_rail\_get/put\(FUXI\_MM\_CLIENT\_VIDEO\) \(\#50\).
- Fixed fx\_t19 Adreno 740 IFPC CP\_RB\_WPTR fenced-write stall in GpuIfpc.h/GpuPowerProbe.cpp \(\#53\): added bounded &lt;= 2 ms fast GMU auto-wake loop with edge-trigger re-kick \(clearing drop\_mask in 0x23b14 + re-issuing fenced write on missed 0-&gt;1 wake edge\) and mandatory ACKed GMU\_OOB\_GPU\_SET fallback in sheng\_gpu\_ifpc\_fenced\_write\_safe\(\) so stale WRITEDROPPED0 or 300 us IFPC hysteresis races never drop CP\_RB\_WPTR/preempt writes; gated oob\_acquire/oob\_release on ifpcCanSleep\(\) in both ringMmioIfpc\(\) and preemptWrite\(\), routed preemptWrite\(\) failures through logIfpcMmioFail\(\), cleared stale 0x23b14 drop bits in gpuRestart\(\) fail-closed path while keeping OOB\_GPU\_SET held, and expanded package/tests/gpu\_ifpc\_host.c ASan+UBSan regression coverage.
- Bumped drivers/NativeMetal to 0389d5f \(\#60 / NativeMetal\#123: fix \#116 pink/teal Safari inline video by rejecting bi-planar YCbCr without CSC\) and drivers/QcomIris to 3944d59 \(\#60 / QcomIris\#4: align AV1 hardware decode linear stride &amp; payload enums with UniXNU-sheng\).
- Bumped drivers/NativeMetal to b41ac01 \(NativeMetal\#126 deterministic zero-change hoist/global-ir3 skip without heuristics, NativeMetal\#128 Apple Seatbelt com.apple.&lt;progname&gt;/com.apple.metalfe + per-euid /var/tmp iOS cache resolution, and NativeMetal\#129 pure-GPU Mesa Turnip-standard 2-plane YCbCr-&gt;BGRA8 compute CSC with fd6\_view.cc &\#123;Z,X,Y,W&\#125; swizzle and util/u\_ycbcr.h matrices, zero CPU pixel conversion\).
- Restored drivers/NativeMetal to 13fdbea \(NativeMetal\#131: byte-for-byte revert of main to 349bfcf to keep UniXNU-sheng completely isolated; fuxi pure-GPU YCbCr CSC with nir\_fmad/fmul+frcp is tested via nativemetal\_ref=fuxi/ycbcr-csc-turnip\).
- Bumped drivers/Adreno740 to e28e82b \(Adreno740\#44: UBW0 anchor unpair + SM8550 IFPC preemption/SMMU OOB hooks\); added refcounted GMU\_OOB\_GPU\_SET state machine \(sheng\_gpu\_ifpc\_state\_t in GpuIfpc.h + ASan/UBSan tests in gpu\_ifpc\_host.c\), converted ifpcPauseForLoad/ifpcResumeFromLoad and logFaultIrq to refcounted OOB, deferred IFPC-armed gpuIrq\(\) to high-priority thread\_call gpuIrqWorker\(\) with zero hard-IRQ GX MMIO, wired NativeAdrenoPreemptIo and NativeAdrenoGpuContextSetOobHooks, and fixed Ring 1 CP\_RB\_RPTR shadow aliasing.
- Removed unused ifpcKeepaliveAcquire/ifpcKeepaliveRelease helpers in package/GpuPowerProbe.cpp after PR \#79 refcounted OOB cutover and added an early lockless oob\_refcount == 0 guard in fuxiGpuOobRelease\(\) \(\#80\).
- Bumped drivers/Adreno740 to PR \#45 \(restore upstream Linux a6xx\_gpu.c:630-635 order emitting CP\_SET\_MARKER\(0x100\) strictly before CP\_CONTEXT\_SWITCH\_YIELD after live hardware captured A7XX\_INT\_HANG 0x800000 at r=8d4/8d6\), bypassed Ring 0 DDR rptr shadow in GpuPowerProbe.cpp ringRead\(\) when oob\_refcount &gt; 0 so restorePreemptState\(\) reads exact hardware CP\_RB\_RPTR, and added paired sheng\_gpu\_ifpc\_oob\_acquire\_paired\_locked\(\) in GpuIfpc.h + gpu\_ifpc\_host.c.

### Completion criteria {#gpu-completion}

- NativeMetal renders SpringBoard and apps on Adreno 740 with DCVS/IFPC/LLCC and QcomIris hardware decode+encode.

### Current limits {#gpu-limits}

- Offline iOS AIR shader precompilation \(air-cache.nmpack\) is cached across CI runs via native-metal-air-seed-ios27.

### Next action {#gpu-next_action}

- Validate NativeMetal rendering and QcomIris decode+encode pipelines on hardware.

### Evidence {#gpu-evidence}

- `source`: [QcomIris compiled with -DQCOM\_IRIS\_ENABLE\_ENCODER=1 -DQCOM\_IRIS\_HEAP\_TABLES=1 and verified with host ASan+UBSan tests.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/scripts/build-qcom-iris.py)

## Network {#network}

`implemented`

Components: `Ath12kWifi`, `QcaBluetooth`.

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7850 Wi-Fi 7 \(PCIe0 / MHI\) and QCA Bluetooth HCI \(QUP2 SE6 UART14\).

### Configuration {#network-configuration}

- wifi=5, awdl=1, bluetooth=1; 16 KiB signed Wi-Fi/BT userspace helpers and merged launchd cache.

### Procedure {#network-procedure}

- Compile Ath12kWifi \(-Oz\) and QcaBluetooth via build-fuxi-touch-hid-27.py and stage firmware/userspace via build-fuxi-runtime.py.

### Development findings {#network-findings}

- Pinned UniXNU/Ath12kWifi@aa9a1b02 and UniXNU/QcaBluetooth@2e10ce0c as git submodules and updated userspace builders to 16 KiB page signing.
- Synced WifiProbe.cpp with UniXNU-sheng MSI-wait pSleep\(\) and PCIe ASPM L1 control \(ShengPowerBus.h, wifi-aspm, native\_wifi\_aspm\), and implemented BluetoothProbe.cpp sleepQuiesceOnWorker/sleepResumeOnWorker/sheng\_bt\_sleep\_quiesce UART14 DMA quiesce.
- Verified wifi\_protocol\_host \(213 checks\), wifi\_state\_machine\_host \(205 checks\), and wifi\_awdl\_host \(42 checks\) under ASan+UBSan.
- Updated WifiProbe.cpp powerRails\(\) \(\#38\) to enable only TCS 0 IRQ bit \(\(r\[kRscTcs/4\] &amp; \~0x4u\) \| 1u\) without setting shared TCS 2 IRQ bit 2.
- Enabled wifi-aspm=1 in BootWatchdogPolicy.c and decoupled fuxi\_wifi\_display\_power\(\) off the synchronous IOKit display PM workloop via thread\_call\_enter in WifiNet.cpp while keeping sheng\_wifi\_sleep\_radio\(\) synchronous for platform sleep \(\#50\).

### Completion criteria {#network-completion}

- WCN7850 Wi-Fi, AWDL/AirDrop, and Bluetooth audio/HID pass host tests and stage into runtime addon.

### Current limits {#network-limits}

- Requires WCN7850 firmware blobs extracted from the official HyperOS ROM.

### Next action {#network-next_action}

- Verify Wi-Fi 5/6 GHz, AWDL, and Bluetooth audio stability on 16K kernel.

### Evidence {#network-evidence}

- `source`: [Ath12kWifi kernel compilation and Wi-Fi/AWDL host test suites pass.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/scripts/build-ath12k-wifi.py)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- SM8550 ADSP AudioReach, dual Cirrus Logic CS35L41 stereo amplifiers, WCD9385 codec/microphones, and V57AP IOAudio2Family ABI.

### Configuration {#audio-configuration}

- adsp=2, audio=12; NativeIOA2Audio compiled with --abi ios27-24A446-v57ap; QcomCs35l41Audio wired to ADSP/I2C/TDM and voice-call callbacks.

### Procedure {#audio-procedure}

- Compile NativeIOA2Audio, QcomCs35l41Audio, AdspProbe, and AudioProbe in build-fuxi-touch-hid-27.py with zero userspace CoreAudio HAL.

### Development findings {#audio-findings}

- Replaced legacy userspace CoreAudio HAL \(deleted hal/, build-audio-hal.py, fuxi-audio-hal-mount.patch, ShengAudioService.cpp\) with 100% pure-kernel UniXNU/NativeIOA2Audio + UniXNU/QcomCs35l41Audio.
- Wired QcomPmicHaptics into NativeIOA2ActuatorOps and synced QcomGlink with reconnect support shared by ADSP and MPSS.
- Pinned UniXNU/NativeIOA2Audio@5660b0ac with COLLECTION\_SLIDE \(0xfff0\) applied to V57AP IOAudio2Bindings thunks and vtable VA; hardware-verified Speaker startIO and LRA Actuator startIO on iOS 27.0.1.
- Added startAudioPd\(\) sub-stage tracking \(native\_audio\_stats\[10\]\), 30s bounded gRpcUp wait, and IOLog breadcrumbs after fx\_t3 showed AudioProbe stalled at stage=50 while fastrpcglink-apps-dsp was already up.
- Pinned UniXNU/QcomCs35l41Audio@8af0d9e \(QcomCs35l41Audio\#1\) verified against live Xiaomi 13 Tutu\_acdb\_cal.acdb / resourcemanager\_kalama\_mtp.xml / DTBO \(GPIO 68 earpiece switch, TDM-LPAIF-RX-SECONDARY 0x0700100E handset 0xB000016A/0x4120 &amp; speakerphone 0xB0000002/0x4433, CODEC\_DMA TX3 0x07001024, I2S&lt;-&gt;TDM 4x32 24b DAI switching, lock-protected cross-thread voice queue\) and wired thin AudioProbe.cpp glue \(PR \#8\).
- Bumped drivers/NativeIOA2Audio to 7811db0 \(\#47 / NativeIOA2Audio\#3: real AHSFirmwareReadyNotifier : public IOService subclass matching V57AP AudioToolbox IOServiceMatching\("AHSFirmwareReadyNotifier"\) + thread-safe early native\_ioa2\_audio\_publish\_actuator\_ops\(\) preserving running Actuator across later audio endpoint publish\).
- Raised idle nextAnswer timeout in AudioProbe.cpp serve\(\) from 50 ms to 1000 ms \(wakeLoop\(\) wakes immediately on ring/route changes\) \(\#50\).
- Fixed fx\_t21 severe microphone stuttering in package/AudioProbe.cpp + package/FuxiAudioCapture.h: set cfg.in\_latency\_frames=960 \(20 ms\) and cfg.in\_safety\_frames=1920 \(40 ms, 60 ms total matching UniXNU-sheng/hal/ShengAudioMic.h\), tracked input\_epoch/mic\_anchor\_host with mic\_ring zeroing on startInput\(\) and epoch changes, anchored capPos to framesSinceAnchor\(inAnchorHost, now\) with bounded +-40 ms \(1920-frame\) drift resync and gap zeroing, added monotonic nextToken\(\) + generation-retired FuxiCapStream validation rejecting stale tokens, non-zero status, wrong handle/port, and out-of-bounds/odd address/offset/data\_bytes, and populated native\_mic\_capture\[4\] \(last data\_bytes\) and native\_mic\_capture\[5\] \(per-period peak abs int16 pk=\).
- Fixed fx\_t22 silent microphone regression \(cap=7/0 pk=0\) by aligning ShengAudioReach.c AR\_OP\_READ\_DONE parsing 1:1 with UniXNU-sheng \(d+20/d+24 are timestamp\_lsw/msw, not byte offset, so a-&gt;offset must be 0 instead of rejecting every capture packet in fuxi\_cap\_complete\) and recording capStream.rejected in native\_mic\_capture\[6\] \(\#63\).
- Ran the CS35L41 speaker route through the stock Protection DSP: build-time extraction of odm/firmware/cs35l41-dsp1-spk-prot.wmfw and the T/B tuning \(scripts/extract-fuxi-firmware.py, scripts/stage-audio-firmware.py\), load from /private/var/ngpu once mounted, CAL\_R from persist/audio/crus\_calr.bin \(package/Ext4File.c\), OTP trims and VP brownout from the MiCode fuxi-t-oss driver, release cycle on GPIO 98/99, and amps enabled only while the I2S bus is clocked. Simulated on the host with the official files; hardware result pending.
- Speaker playback runs the stock graph of OS3.0.310.0.WMCCNXM: drivers/QcomCs35l41Audio/tools/build\_speaker\_graph.py turns Tutu\_acdb\_cal.acdb, dax-default.xml and audio\_policy\_engine\_stream\_volumes.xml into speaker.graph \(4 subgraphs, 25 modules with the Dolby effect and the SAL limiter, TDM sink 4x32 24-bit, volume curve\); AudioProbe.cpp opens it out of band, renders 24-bit samples with the stock curve and reports the pre-gain. The receiver and a refused stock graph use the basic I2S graph. Hands-free calls hand &\#123;T,B&\#125;-handfree.txt to the Protection firmware. com.apple.audio.virtualaudio DisableOutputProcessing keeps the iPhone speaker tuning out of the signal. Graph payloads match the AudioReach ACDB library; hardware result pending.

### Completion criteria {#audio-completion}

- Pure-kernel IOAudio2Device playback, capture, voice routing, and closed-loop haptics operate without any userspace HAL.

### Current limits {#audio-limits}

- ADSP firmware is loaded from device UFS modem partition at runtime.

### Next action {#audio-next_action}

- Verify pure-kernel IOAudio2 speaker playback, mic capture, and voice call audio on Xiaomi 13.

### Evidence {#audio-evidence}

- `source`: [Pure-kernel NativeIOA2Audio + QcomCs35l41Audio + QcomPmicHaptics wiring complete.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/package/AudioProbe.cpp)

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- SM8550 TSENS v2, PMK8550 hardware RTC, PMK8550/PM8550/PM8550B ADC5 Gen3 10-channel board thermistors, ADSP PMIC GLINK single-cell battery telemetry, 67W MiPPS / 50W Qi wireless charging, and PSCI sleep/idle.

### Configuration {#power-configuration}

- thermal=1, thermal-ms=100, thermal-level=1, board-clock=7, platform-sleep=1; mi-pps=1 enables the vendor adapter session and thermal levels \(default 0\), battery-thermal-bypass=1 the automatic charge hold \(default 0\).

### Procedure {#power-procedure}

- Compile BoardClock, ShengPowerPolicy, ShengScm, ShengBattery, ShengBattmgr, ThermalProbe, and FuxiSleep; run thermal\_policy\_host, thermallevel\_host, and battery\_snapshot\_host under ASan+UBSan.

### Development findings {#power-findings}

- Added full SM8550 parity: PMK8550 hardware RTC \(BoardClock\), unified PowerPolicy + ChargeThermal with all 10 Xiaomi 13 OS3.0.310.0 ADC5 Gen3 thermistors \(FuxiAdc5Therm.h\) and MiCode thermal limits \(3150 mV shutdown, 95 C SM8550 boost/GPU ceiling, 78/80 C xo-therm with 8/10 C hyst, 90/85 C DDR, 102/105 C modem-only, 108/110 C Gold, 110/112 C Silver\), and PSCI sleep/wake display standby restore \(FuxiSleep.cpp\).
- Paired sheng\_bt\_sleep\_resume\(\) on wake/cancel-sleep in FuxiSleep.cpp with sheng\_bt\_sleep\_quiesce\(\).
- Synced QcomScm.h with UniXNU-sheng QCOM\_SCM\_OWNER\_SIP/TRUSTED\_OS, qcom\_scm\_fn\_call, and qcom\_scm\_args4 helpers.
- Aligned ThermalPolicy.h, ThermalLevel.h/.cpp, and ThermalProbe.cpp strictly to MiCode kalama-thermal.dtsi / sm8550.dtsi \(PR \#10\): removed invented handheld CPU/GPU curves and duplicate GPU policy helpers, folded stateful pmk8550\_xo\_therm tier into ThermalLevel for both CPU and GPU, and verified thermal\_policy\_host and thermallevel\_host under ASan+UBSan.
- Aligned single-cell BP4G battery, 67W MiPPS, 50W Qi wireless, USB host guard, and ADC5 xo-therm strictly to live Xiaomi 13 OS3.0.310.0 qti\_battery\_charger.ko and MiCode \(PR \#12\): bumped QcomDwc3@7a21e1b4 \(USB host latch guard on SET\_UOR\) and QcomQshSensors@88f29fdc, fixed 50% SoC halving \(removed BmGauge2\* 0xa6/0xa7, BmSlaveAuthentic 0xa5, and 0xe4 dock collision\), fixed BmCharge mAh unit and prop 11 thermal\_fcc\_ua ceiling, removed sdp\_net\_discharge suppression on Mac USB SDP charging, added BC\_WLS\_STATUS\_GET \(0x34\) + XM\_PROP\_WLSCHARGE\_CONTROL\_LIMIT \(0x47\), fixed XM\_PROP\_PPS\_PTF \(0xde\) and PPS-gated ChargeHostRole, split 0x044 xo-therm from 0x146 cpu-therm with continuous awake polling + sleep/fault clear, and added charge\_auth\_host + fuxi\_adc5\_host ASan+UBSan suites.
- Decoupled BATT\_CHG\_CTRL\_LIM \(native\_charger\_stats\[10\], 0..15\) from OSThermalPressureLevel in ThermalLevel.h/.cpp \(\#44\) for Xiaomi 13 MiCode parity: \[MONITOR-BAT\] throttles charging current only via ShengChargeThermal.h and no longer latches cool silicon into THERMAL\_LEVEL\_TRAPPING \(3\) while USB-plugged, preserving physical TSENS \(CPU/GPU/CPUSS/OTHER\), pmk8550\_xo\_therm, and battery pack temperature trips \(verified via thermallevel\_host\).
- Added shared refcounted SM8550 MMCX/MXC/MM1 RPMh helper package/FuxiMmRails.&\#123;h,cpp&\#125; \(serialized under AppsSmmuLock on TCS 2, tested by fuxi\_mm\_rails\_host\) so mmcx.lvl/mxc.lvl/MM1 drop cleanly to 0 whenever QcomIris and FuxiCamera are both idle \(\#50\).
- Guarded shared MM1 in package/FuxiMmRails.cpp when FuxiCamera releases while VideoProbe remains active, and bracketed CameraProbe.cpp boot probe with fuxi\_mm\_rail\_get/put\(FUXI\_MM\_CLIENT\_CAMERA\) \(\#52\).
- Fixed fx\_t20 SM8550 live display collapse in package/FuxiMmRails.&\#123;h,cpp&\#125;: disp\_cc\_mdss\_core\_gdsc \(DPU9 + DSI0\) is supplied by pm\_v6e\_s1\_level \(mmcx.lvl / mxc.lvl\), so fuxi\_mm\_rail\_put\(\) on 1 -&gt; 0 now only gates off MM1=0 \(never lowering mmcx.lvl/mxc.lvl, matching UniXNU-sheng/package/VideoProbe.cpp\) and commits active\_mask = FUXI\_MM\_RAIL\_DISPLAY\_RETAINED \(0x3\) for mm=3/0 telemetry; updated fuxi\_mm\_rails\_host ASan+UBSan suite \(\#55\).
- Exported BoardClock non-blocking PMK8550 RTC monotonic sampling hooks \(fuxi\_board\_clock\_monotonic\_active/usecs\) to back kern.monotonicclock\_usecs/rate\_usecs/monotoniclock\_offset\_usecs \(eliminating PerfPowerServices EISDIR and locationd monotonic-clock errors\) and published AdapterPowerTier \(0/1/2 via sheng\_battmgr\_adapter\_power\_tier\) in ShengBattery.cpp AdapterDetails.
- Fixed live-proven 2.07 s poweradapter broadcast storm in ShengBattmgr.&\#123;h,c&\#125; + ShengBattery.cpp \(snap AdapterDetails.AdapterVoltage to USB PD 3.0 fixed rails / 500 mV via sheng\_battmgr\_adapter\_nominal\_mv while keeping raw adapter\_mv diagnostics, skip FCC PID stepChargeThermal at 100% FullyCharged&amp;&amp;\!IsCharging idle and back off to kXoBattPollMs, and gate updateStatus\(\) via sheng\_battmgr\_should\_notify\_status with 30 s heartbeat + battery\_snapshot\_host regression coverage\) and fixed BoardClock.cpp openArbiter\(\) release-acquire gOpened publish ordering.
- Updated GpuPowerProbe.cpp IFPC power-collapse guard to share refcounted ACKed GMU\_OOB\_GPU\_SET across ifpcPauseForLoad/ifpcResumeFromLoad, display sleep quiesce, threaded gpuIrqWorker, Adreno740 preemption, and SMMU/VM hooks.
- Removed unused ifpcKeepaliveAcquire/ifpcKeepaliveRelease helpers in package/GpuPowerProbe.cpp after PR \#79 refcounted OOB cutover and added an early lockless oob\_refcount == 0 guard in fuxiGpuOobRelease\(\) \(\#80\).
- Added paired sheng\_gpu\_ifpc\_oob\_acquire\_paired\_locked\(\) in GpuIfpc.h + GpuPowerProbe.cpp \(allocating gIfpc.lock before OOB hook install and preserving oob\_hw\_held on IFPC arm\) and bypassed Ring 0 rptr shadow in ringRead\(\) while OOB is held.
- The charger DSP owns the PD/PPS contract, the charge pump, current limits and battery protection. With mi-pps=1 the board writes what the vendor daemons write: ShengChargeAuth.c runs the session of batterysecret \(sm8550-common OS2.0.212.VMKCNXM\), ShengChargeThermal.h the levels of mi\_thermald from odm/etc/thermal-normal.conf \(fuxi OS2.0.213.0.VMCCNXM\). Property numbers follow the OS3.0.310.0 qti\_battery\_charger.ko. kern.unixnu\_charger\_diag reads the state.
- Platform sleep \(package/FuxiSleep.cpp\) is opt-in: platform-sleep=1 installs it and holds the phone awake, platform-sleep-auto=1 or kern.unixnu\_sleep\_auto=1 lets iOS sleep by itself. Wake sources are the SPMI line \(power key and PMK8550 RTC alarm\), touch, and the core timer; system alarms \(WakeByCalendarDate\) program the RTC alarm. kern.unixnu\_sleep\_test runs bounded stages 1 to 6, kern.unixnu\_soc\_sleep reads the AOSS, CX, DDR and subsystem sleep counters.

### Completion criteria {#power-completion}

- RTC sync, ADC5 thermal telemetry, battery/charging policy, and PSCI sleep/wake pass host tests and build cleanly.

### Current limits {#power-limits}

- mi-pps=1 has not run on hardware with a PPS charger. The thermal levels are those of the default scene; the camera, video, game and call scenes of the vendor configuration are not selected.
- 67W wired and 50W Qi wireless charging envelopes throttle conservatively to preserve compact handheld thermals.

### Next action {#power-next_action}

- Validate sleep/wake power draw and ADC5 thermistor readings under charging load on device.
- Charge from a Xiaomi 67 W charger with mi-pps=1, the user present, and record kern.unixnu\_charger\_diag.
- Run kern.unixnu\_sleep\_test stages 1 to 4 on device, then measure sleep power draw.
- Validate ADC5 thermistor readings under charging load on device.

### Evidence {#power-evidence}

- `source`: [Xiaomi 13 10-channel ADC5 Gen3 thermistor table and MiCode thermal ceilings verified by host tests.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/package/FuxiAdc5Therm.h)

## Image assembly {#packaging}

`implemented`

### Hardware and dependencies {#packaging-inputs}

- Unified NGPUADD2 runtime addon \(NativeMetal, AppleAuthStore, QcomCellularAgent, Wi-Fi/BT userspace, AppSync, video/sensor firmware\), 16 KiB owner trust cache, 29 device XNU patches, and 195 GiB --skip-setup APFS Data seed.

### Configuration {#packaging-configuration}

- appsync=1, ios-auth-compat=1, ios-store-compat=1, unixnu-fp-pager=1; 16 KiB page signing throughout.

### Procedure {#packaging-procedure}

- Run scripts/package.sh --os ios-27.0.1-24A446-v57ap --uefi ../uefi-fuxi --edk2 ../uefi-fuxi/Mu\_Basecore.

### Development findings {#packaging-findings}

- Replaced ad-hoc Apple ID/HAL packaging scripts with unified scripts/build-fuxi-runtime.py powered by UniXNU/NativeMetal, UniXNU/AppleAuthStore \(including kernel FairPlayPager\), and UniXNU/QcomSdx70Baseband QcomCellularAgent.
- Verified all 126 XNU patches across arch \(90\), soc \(2\), os \(5\), and device \(29\) layers apply cleanly via git apply onto xnu-12377.121.6 with zero conflicts or duplicates.
- Added input-fingerprint runtime bundle caching \(runtime-cache.json\) to scripts/build-fuxi-runtime.py and verified first real Xiaomi 13 hardware boot reaches XNU 16 KiB hand-off \(TGran16=1, usable 0x272CFC000, pages=0x9c174\) using BootShim/InPlace.S \(scripts/repack-fuxi-inplace-boot.py, append\_dtb=false\).
- Excluded \!com.apple.iokit.IOAccessoryManager and \!com.apple.iokit.IOSerialFamily in profile.toml \(matching sheng exclusion pattern\) and removed their 6 baseline entries from prelink-regression.json after hardware boot hit IOSerialBSDClient unmapped stub 0xfffffff00a2b6c48.
- Wired PE\_builtin\_boot\_args fallback in pexpert/gen/bootargs.c and read-only hw.unixnu\_dpu\_ubwc\_scanout allowlist in kern\_newsysctl.c \(fuxi-ios27-bringup.patch\), removed duplicate fuxi-owner-skip-launch-constraints.patch \(already provided by UniXNU zzyc-owner-skip-launch-constraints.patch\), and gated AppSync SpringBoard overlay behind appsync-sb=1 \(default 0\) in fuxi-appsync-runtime.patch while keeping installd/helper/dylib active.
- Removed the one-shot /private/var/ngpu/ls-store-v3 marker skip in fuxi-staged-apps-union.patch \(\#5\) so com.apple.LaunchServices-\* is cleanly rebuilt on every boot \(matching UniXNU-sheng 506711b; ls-keep=1 opt-out\), permanently fixing Boot \#2+ staged app loss without recreating Data.
- Pinned UniXNU/AppleAuthStore@63e655a \(\#1: RW\_FPDEC\_BACKEND\_AUTO, disabled.plist-aware fairplayd XPC interpose, Music/MobileStore/Podcasts/atc/videosubscriptionsd/askpermissiond/Passwords roles\) and UniXNU/AppleKeyStoreState@2051df3 \(\#12: iOS 27 selectors 105 &amp; 57\), consolidated the 768 B vmm-hide default directly in fuxi-vmm-present-proc-filter.patch, re-enabled nearbyd/backupd/searchpartyd/maild/financed, and set /product/udid-version=2 \(\#7\).
- Added board XNU patch patches/xnu/fuxi-rootvnode-union-refcount.patch \(\#42\) to take a balanced vnode\_ref\(original\_os\_root\) under vnode\_getwithref\(\)/vnode\_put\(\) immediately before union-mounting V57SystemCryptex over '/', fixing the reboot\_kernel\(\) -&gt; vfs\_unmountall\(\) -&gt; apfs\_vfsop\_unmount\(\) vnode\_rele\_ext negative-usecount panic captured in fx\_t10/fx\_t11.
- Added board XNU patch patches/xnu/fuxi-swapin-io-priority.patch \(\#43, verified zero-fuzz/zero-offset on xnu-12377.121.6\) granting transient THROTTLE\_LEVEL\_TIER0 I/O priority to demand c\_seg\_swapin\(\) Freezer thaw reads on native UFS and exporting vm.swapin\_iotier\_boost / vm.swapin\_iotier\_grants unconditionally on iOS.
- Bumped drivers/AppleAuthStore to b3d40055 \(\#51 / AppleAuthStore\#5: AppStore 0x8BADF00D main-thread fix, genuine JWT media token validation, AMSMescalFairPlay stub/8099 guard, deferred dyld4 swizzling, Seatbelt EPERM Anisette URL fallback, os\_log, and Fake-IP DNS\), added patches/xnu/fuxi-jetpack-cache-sandbox.patch granting Apple-signed JetEngine/Store platform binaries strictly read-only VFS/mmap access to jetpackassetd's InternalDaemon Library/Caches/JetPackCache subtree under stock iOS 27 Sandbox.kext \(fixing AppStore/Music reopen blank white screen across both fresh and persistent Data volumes\), expanded fuxi-vmm-present-proc-filter.patch with jetpackassetd/amsengagementd/accountsd/promotedcontentd/adprivacyd/appstorecomponentsd/clipserviced, and added managedappdistributiond/CategoriesService/SeymourMetricsService/clipserviced/appstorecomponentsd/AppStoreWidgetsExtension/ProductPageExtension + verified AMFI CSIDs to fuxi-apple-auth-store-inject.patch.
- Wired scripts/build-debug-ssh.py Step 4b into scripts/build-fuxi-runtime.py to stage 16 KiB-signed /usr/libexec/dropbear, /usr/libexec/fuxi-sh, optional UNIXNU\_SSH\_PUBKEY authorized\_keys, and org.unixnu.fuxi.dropbear LaunchDaemon into the unified NGPUADD2 addon and owner-trust.bundle with runtime fingerprint tracking \(\#57\).
- Bumped drivers/AppleAuthStore to 6173cf9 \(\#60 / AppleAuthStore\#6: fix AppStore main-thread self-IPC deadlock in hook\_fp\_xpc\_create\_mach via dedicated background queue\).
- Passed --device-dir to build-debug-ssh.py from build-fuxi-runtime.py so staged tree builds locate device/package/fuxi-sh.m \(\#61\).
- Added board XNU patch patches/xnu/fuxi-kqueue-wl-discover-only.patch supporting Darwin 26 \(iOS 27.0.1\) EVFILT\_WORKLOOP NOTE\_WL\_DISCOVER\_ONLY \(fflags bit 9, 0x200 / 0x388\) discover-only workloop owner probes in bsd/kern/kern\_event.c, fixing premature NOTE\_WL\_SYNC\_WAIT wakeups and leaked NOTE\_WL\_SYNC\_WAKE knotes that caused locationd EXC\_ARM\_PAC\_FAIL, EOWNERDEAD, ENOENT, and trap=-61 livelocks cascading into AppStore and cameracaptured hangs.
- Bumped drivers/AppleAuthStore to 0331a48 \(AppleAuthStore\#7: tear down anonymous NSXPCListener cleanly on a private dead queue\).
- Upstreamed 8 generic zero-conflict XNU 12377.121.6 patches \(kqueue-wl-discover-only, jetsam-thread-wake-guard, prelinked-corecrypto-start, rootvnode-union-refcount, host-vm-stats-count-ratelimit, memwired-booter-size-accounting, swapin-io-priority, shared-region-size\) into UniXNU/UniXNU\#435 \(4a9aab78\) under profiles/arch/arm64e/patches/xnu/series and removed duplicates from patches/xnu/ \(28 device patches remain\), with duplicate guards added in scripts/pre-push-check.py.
- Added build-time V57AP CMCapture hardware-capability overlay staging \(scripts/stage-cmcapture-v57.py wired into scripts/build-fuxi-runtime.py Step 7b + fingerprint\) and read-only bindfs union mount patches/xnu/fuxi-cmcapture-v57-overlay.patch \(29 device patches\) over /System/Library/PrivateFrameworks/CMCapture.framework/V57 when cam &gt;= 1.
- Refactored scripts/build-fuxi-runtime.py to attach request\[os\_image\] once via a shared os\_mount across steps 1..7b with 5x retry/backoff on transient hdiutil attach busy errors.

### Completion criteria {#packaging-completion}

- Single NGPUADD2 addon, 16K owner trust cache, 195 GiB OOBE-skipped Data seed, payload.img, kernel.macho, and flashable 51.98 MiB boot-12gb.img built and verified green in CI run 51335587900.

### Current limits {#packaging-limits}

- Full arm64e kernel/prelink/APFS packaging requires a macOS host with Xcode and iPhoneOS SDK; on-device boot verification awaits hardware.

### Next action {#packaging-next_action}

- Flash boot-12gb.img and userdata-fuxi-256gb-ios27.0.1-sparse.img to Xiaomi 13 12+256GB hardware.

### Evidence {#packaging-evidence}

- `source`: [Unified 16K runtime addon builder with input-fingerprint cache for NativeMetal, AppleAuthStore, QcomCellularAgent, Wi-Fi/BT, AppSync, and firmware.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/scripts/build-fuxi-runtime.py)
- `host`: [Green macos-26 package CI \(b03fd85\): artifact images-ios-27.0.1-24A446-v57ap-16k-12gb \(183,328,409 B\), boot-12gb.img 54,501,376 B \(&lt;= 201,326,592 B\).](https://github.com/UniXNU/UniXNU-fuxi/actions/runs/51335587900)
  Command: <code>gh workflow run package.yml -R UniXNU/UniXNU-fuxi -f use_github_hosted=true -f ram=12gb -f init_data=true</code>. Revision: `b03fd856135d3cf05f6d5005af87ba1e35a71169`.

## Diagnostics {#diagnostics}

`implemented`

Components: `QcomDwc3`.

### Hardware and dependencies {#diagnostics-inputs}

- Qualcomm DWC3 USB Device + Host \(UniXNU/QcomDwc3\), BootWatchdogPolicy, fuxi-logdump, and host ASan+UBSan test suite.

### Configuration {#diagnostics-configuration}

- usb=1; pre-push-check.py enforces config, patch, script, DTS, host test, hygiene, and porting-record gates.

### Procedure {#diagnostics-procedure}

- Run python3 scripts/pre-push-check.py and inspect build-fuxi-usb-27.py --stage-only output.

### Development findings {#diagnostics-findings}

- Pinned UniXNU/QcomDwc3@61dec8a7 as a submodule, updated build-fuxi-usb-27.py staging anchors \(verified pass with --stage-only\), and removed legacy COM3 USB debug glue.
- Updated BootWatchdogPolicy.c with full SM8550 built-in switches including log=1, acm\_fastsim=1, exec-env=iconservicesagent:CI\_ENABLE\_MPS=0, ci-mps=0, and vmm-hide=...,backboardd while keeping cameracaptured, CommCenter, locationd, apsd, passd, and identityservicesd active; gated sheng macOS-only switches \(armcpu-edge, platform-sleep, thermal-level, board-clock\) under XNU\_TARGET\_OS\_OSX after overriding them to 0 resolved the \~27s Apple logo hang on fuxi iOS 27.
- Replaced stub package/BootLog.c with a persistent 1 MiB FXUFSLOG v2 UFS boot logger \(native\_ufs\_log\_open/write/sync, IOMallocAligned 64 KiB streaming chunks, IOLock serialization, IOSleep 2s loop, BASEPRI\_KERNEL priority, DPU/UBWC/format/AppSync/Wi-Fi telemetry header; verified rounds=49, errs=0 on hardware\) and added an immutable early-boot msgbuf snapshot at rel=256 plus direct\_flips, transfer\_calls, and diag\_heartbeat\[4\] header fields.
- Added startAudioPd\(\) sub-stage diagnostics \(native\_audio\_stats\[10\]\), CpuFreqProbe memBcm TCS 200 ms timeout telemetry, and fuxi-modem/GNSS/xigua periodic status output in LegacyDisplayProbe.cpp.
- Updated AdspProbe.cpp fuxiAdspLog\(\) to print gGlink.unknown\_names and per-client GLINK states unconditionally so sensor\_process crash text does not mask PMIC\_RTR\_ADSP\_APPS bring-up diagnostics.
- Added pre-push regression guards for PE\_builtin\_boot\_args, no duplicate fuxi-owner-skip-launch-constraints.patch, log=1/acm\_fastsim=1/CI\_ENABLE\_MPS=0/ci-mps=0/no-lc=1/gpu-owned-coherent=1, BootLog.c FXUFSLOG, vmm-hide backboardd, and hw.unixnu\_dpu\_ubwc\_scanout.
- Exported boot\_progress\_panic\_text\[2048\] in BootLog.c \(\#37\) so xnu-panic-screen.c \(-DPANIC\_TEXT\) captures full panic messages + 24 LR return-address frames into FXUFSLOG v2 along with gpu\_dcvs\[3\] and armcpu\_spi\_storm\[2\] \(with 200 ms panic-text wakeup poll\), added abm-helper + baseband urgent keywords to fuxi-logdump.m \(\#39\), and added root-only hw.unixnu\_console\_log sysctl in BootDiagExport.c \(\#41\) routing fuxi-logdump.m FXLOG lines into kernel msgbuf \(FXUFSLOG\) while hashing fuxi-logdump.m in \_runtime\_fingerprint\(\).
- Removed legacy vm\_compressor=2 from BootWatchdogPolicy.c \(\#43\), ensured idempotent /private/var/vm \(0755\) creation before launchd exec, added weak-imported vm\_compressor\_mode / memorystatus\_freeze\_enabled / vm\_num\_swap\_files / memorystatus\_frozen\_count / memorystatus\_thaw\_count\_since\_boot telemetry to BootWatchdogPolicy.c and BootProcessProbe.c \[fuxi-mem\], and added Memory Freezer regression guards to scripts/pre-push-check.py.
- Verified all 14 package/tests/ ASan+UBSan suites \(\#50: added fuxi\_mm\_rails\_host plus regression tests in gpu\_ifpc\_host and gpu\_dcvs\_policy\_host\), persisted gpu\_ifpc\_last\_fail\[2\] and backlight\_diag\[5\] in BootLog.c FXUFSLOG, raised BootProcessProbe.c FUXI\_PREV\_SLOTS to 2048 with AppStore/amsaccountsd watched, moved absent-hardware com.apple.aonsensed to always\_disabled\_jobs\[\], and added vsync-fixed=0/wifi-aspm=1/native-ufs-ah8=15/armcpu-psci-idle=2/armcpu-edge=1 guards to scripts/pre-push-check.py.
- Added pre-push-check.py guards for patches/xnu/fuxi-jetpack-cache-sandbox.patch, jetpackassetd in native\_vmm\_hide\_default, and scripts/stage-camera-firmware.py in board.toml firmware\_tools \(\#51\).
- Wired CAMERA\_ICP.mbn TZ PIL PAS\_ID=0x21 \(native\_cam\_pil\_stats\[8\]\) in CameraProbe.cpp and \[fuxi-cam-hw\] Titan 780 zero-copy telemetry in LegacyDisplayProbe.cpp \(\#52\).
- Added DSI0 max\_mdp\_wait\_us and last\_status0 \(native\_backlight\_stats\[14..15\]\) fields to \[fuxi-snap-io\] in LegacyDisplayProbe.cpp \(\#54\).
- Updated package/tests/fuxi\_mm\_rails\_host.c ASan+UBSan suite to verify display-retained MMCX/MXC \(0x3\) on 1 -&gt; 0 put, re-plan ON \(0x7\) on subsequent 0 -&gt; 1 get, and failed-put error/mask preservation \(\#55\).
- Added standalone Dropbear 2025.88 SSH server builder \(scripts/build-debug-ssh.py\) and built-in interactive/non-interactive diagnostic shell package/fuxi-sh.m \(dmesg, logstream via LoggingSupport os\_activity\_stream, ps, sysctl, ioreg, kill/killall, filesystem builtins, pipes/redirection/chaining, external exec\) wired into scripts/build-fuxi-runtime.py \(with fingerprint inputs and 16 KiB signing into /usr/libexec/&\#123;dropbear,fuxi-sh&\#125; + org.unixnu.fuxi.dropbear LaunchDaemon\) and cached under device/.cache/dropbear in .github/workflows/package.yml.
- Added package/tests/fuxi\_audio\_capture\_host.c ASan+UBSan suite \(wired into scripts/pre-push-check.py\) covering 60 ms input latency/safety constants, monotonic token/generation capture slot retirement, AR\_OP\_READ\_DONE bounds/handle/port/status validation, wrap-around drift resync ring zeroing, and INT16\_MIN-safe peak calculation.
- Fixed build-debug-ssh.py for iPhoneOS26.5 SDK: added --device-dir so fuxi-sh.m resolves from the device repo rather than UniXNU/out/tree, switched fuxi-sh.m IOKit lookup to runtime dlopen/dlsym \(dropping -framework IOKit\), and passed -D\_\_IOS\_PROHIBITED= for iOS SDK availability headers \(\#61\).
- Fixed fx\_t22 Dropbear 5s respawn loop: removed -E from org.unixnu.fuxi.dropbear.plist \(compiled out by --disable-syslog, causing 'Invalid option -E' exit\(1\)\), moved auto-generated hostkeys to writable /private/var/db/dropbear/ \(dropping -r on read-only /private/var/ngpu\), added /private/var/tmp/dropbear.log, and verified live local hostkey generation + SSH handshake \(\#62\).
- Linked ShengAudioReach.c and ShengGpr.c into fuxi\_audio\_capture\_host in scripts/pre-push-check.py with an end-to-end AR\_OP\_READ\_DONE timestamp\_lsw regression test \(\#63\).
- Fixed fuxi-sh logstream orphaned 100% CPU7 spin on SSH disconnect \(\#66\): added SIGHUP handling with atomic stop/signal flags, poll\(STDOUT\_FILENO, POLLHUP\|POLLERR\) closure detection gated to FIFO/socket/TTY, orphan reparent detection \(ppid==1 for non-regular stdout\), stream-level error stop, ARC-owned NSData filter copies, optional -t/--timeout seconds flag, mach\_timebase\_info CPU\_MS conversion in ps \(fixing \~41.7x under-reporting at 24 MHz\), and ferror\(stdout\) checks across looping builtins.
- Updated scripts/pre-push-check.py to replace the local fuxi-swapin-io-priority.patch presence assertion with duplicate guards for all 8 generic XNU 12377.121.6 patches upstreamed in UniXNU/UniXNU\#435 \(4a9aab78\).
- Added com.apple.centaurid \(hardware-absent MagSafe/Centauri NFC\) to always\_disabled\_jobs\[\] and gpu-dcvs-boost-ms=100 gpu-dcvs-hid-boost=1 to PE\_builtin\_boot\_args\[\] in BootWatchdogPolicy.c \(preserving lite=0 and keeping vmm-hide= unset so native\_vmm\_hide\_default\[\] retains all 47 iOS 27 processes\), exported Apple-ABI kern.monotonicclock\_usecs \(8B/16B\), kern.monotonicclock\_rate\_usecs, and kern.monotoniclock\_offset\_usecs in BootDiagExport.c, added AdapterPowerTier host tests in battery\_snapshot\_host.c and fuxi\_hid\_thermal\_host.c ASan+UBSan suite, and added regression guards in scripts/pre-push-check.py.
- Fixed all 3 second-pass-audited kern.monotonic\* sysctl bugs in BootDiagExport.c \(verified 1:1 against stock AppleDialogSPMIPMURTC OIDs 0x4914140..0x4914238 and XNU sysctl\_root/clock\_initialize\_calendar\): added CTLFLAG\_KERN \(0x01000000\) to all 4 kern.monotonic\* OIDs so \_kernel\_sysctlbyname sets \_has\_monotonic\_clock=1, added 4-byte IU kern.monotonicclock for locationd, and made kern.monotoniclock\_offset\_usecs CTLFLAG\_RW \| CTLFLAG\_ANYBODY \| CTLFLAG\_KERN with atomic int64\_t read-then-write semantics for timed; tightened scripts/pre-push-check.py OID flag guards.
- Added sheng\_battmgr\_adapter\_nominal\_mv and sheng\_battmgr\_should\_notify\_status ASan+UBSan regression tests in package/tests/battery\_snapshot\_host.c and storm-guard symbol checks in scripts/pre-push-check.py \(\#76\).
- Defaulted BootWatchdogPolicy.c PE\_builtin\_boot\_args\[\] to vsync-fixed=1 \(moving gop-timed-present=1 to XNU\_TARGET\_OS\_OSX\), updated scripts/pre-push-check.py to enforce vsync-fixed=1 and forbid vsync-fixed=0, and added refcounted GMU\_OOB\_GPU\_SET ASan+UBSan tests to package/tests/gpu\_ifpc\_host.c.
- Cleaned up unused ifpcKeepaliveAcquire/ifpcKeepaliveRelease helpers in package/GpuPowerProbe.cpp and added a lockless oob\_refcount == 0 guard in fuxiGpuOobRelease\(\) \(\#80\).
- Added paired OOB refcount active 0-&gt;1 regression test in package/tests/gpu\_ifpc\_host.c and updated GpuPowerProbe.cpp ringRead\(\)/fuxiGpuOobAcquire\(\).
- Added fuxi-cmcapture-v57-overlay.patch series guard and scripts/stage-cmcapture-v57.py --self-test unit gate to scripts/pre-push-check.py.
- Added root-only hw.unixnu\_reboot\_bootloader sysctl in package/BootDiagExport.c \(1=boot\_reset\_bootloader SDAM48=0x02 + PSCI SYSTEM\_RESET into fastboot, 2=boot\_reset\_mark\_bootloader mark only\) plus sysctl -w, reboot-fastboot, openapp &lt;bundleID&gt; \(FrontBoardServices / LSApplicationWorkspace\), and sleep builtins in package/fuxi-sh.m with FrontBoard/SpringBoard/BackBoard/CoreServices launch entitlements in scripts/build-debug-ssh.py.
- Upgraded package/fuxi-sh.m openapp with FBSOpenApplicationOptionKeyUnlockDevice \(dlsym with \_\_UnlockDevice fallback, --no-unlock opt-out\) and error domain/code reporting, and added a linear BGRA IOSurface CARenderServerRenderDisplay screenshot \[path\|-\] builtin \(PPM P6\) after SpringBoard trusted fuxi-sh on first live test.
- Updated package/fuxi-sh.m screenshot builtin to resolve real kIOSurface\* CFStringRef keys via dlsym with kIOSurfaceIsGlobal/minimal-dict creation fallbacks and symbol diagnostics after IOSurfaceCreate\(1080x2400\) returned NULL on live hardware.
- Added com.apple.private.security.no-sandbox, com.apple.QuartzCore.global-capture, and com.apple.QuartzCore.displayable-context entitlements to fuxi-sh in scripts/build-debug-ssh.py after live logstream captured System Policy deny\(1\) iokit-open-user-client IOSurfaceRootUserClient.
- Added com.apple.security.iokit-user-client-class=\['IOSurfaceRootUserClient'\] and com.apple.private.allow-iosurface=True entitlements to fuxi-sh in scripts/build-debug-ssh.py to satisfy iOS 27 System Policy IOSurfaceRootUserClient checks for CARenderServerRenderDisplay screenshots.

### Completion criteria {#diagnostics-completion}

- Pre-push checks, USB stage-only validation, and all host tests pass with zero warnings.

### Current limits {#diagnostics-limits}

- USB device/host runtime interoperability requires live hardware validation.

### Next action {#diagnostics-next_action}

- Confirm Finder/lockdownd USB pairing and OTG host enumeration on Xiaomi 13.

### Evidence {#diagnostics-evidence}

- `source`: [Automated 7-stage local pre-push verification gate passing cleanly.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/scripts/pre-push-check.py)

## camera {#camera}

`implemented`

### Hardware and dependencies {#camera-inputs}

- SM8550 Titan 780 CAMSS \(IMX800 rear wide, OV13B10 rear ultrawide, S5K3K1 rear 3.2x tele, OV32C front\), AK7314 VCM AF/MF, BU24721/BU24618 OIS, factory EEPROM AF/AWB/LSC, Chromatix 5-CCT CCM + 257-knot gamma ISP, IOUSBHostFamily pure-kernel Virtual UVC 1.1 \(V57AP PAC-verified\), and PM8550 4-channel MVFLASH/Torch.

### Configuration {#camera-configuration}

- cam=1, flash=1 \(optional cam-uvc-ports=4\); pure-kernel FuxiCamera + FuxiVirtualUvc + QcomPmicFlash \(IOService/UserClient + sysctl\).

### Procedure {#camera-procedure}

- Build FuxiCamera via build-fuxi-camera.py, PAC-verified FuxiVirtualUvc via build-fuxi-uvc.py with scripts/usb-uvc-24A446-v57ap.json, and QcomPmicFlashService/Sysctl in build-fuxi-touch-hid-27.py; verify with fuxi\_uvc\_proto\_host.

### Development findings {#camera-findings}

- Deleted legacy userspace camera HAL and 795 KB static fake image \(camera/, build-camera-hal.py, fuxi-camera-hal-mount.patch\), replacing them with pure-kernel UniXNU/FuxiCamera + FuxiVirtualUvc + UniXNU/QcomPmicFlash.
- Passed all 6 FuxiCamera host ASan+UBSan suites and arm64e section-placement verification.
- Called port-&gt;IOService::registerService\(0\) directly in FuxiVirtualUvcController::HC\_CREATE\_PORTS\(\) to avoid the AppleUSBHostPort::registerService\(\) IOUSBHostFamily \_\_DATA\_CONST fault at 0xfffffff009f6e004 \(far=0x0010000000ec1218\) captured on hardware in IMG\_6888.
- Pinned drivers/FuxiCamera@777bfe81 \(FuxiCamera\#1: all 4 Xiaomi 13 sensors IMX800/OV13B10/S5K3K1/OV32C aligned 1:1 to MiCode &amp; OS3.0.310.0.WMCCNXM sensormodule/Chromatix/EEPROM binaries, AK7314 VCM AF/MF + CDAF, BU24721/BU24618 safe OIS centering, 5-CCT CCM + 257-knot gamma + BT.601/BT.709 ISP, 30/60 fps AE + 50/60Hz anti-banding, QcomPmicFlash sync hooks\) and drivers/QcomPmicFlash@a192e58e \(QcomPmicFlash\#1: PM8550 MVFLASH 2000 mA combined cap, LMH 0x65 mitigation, OTST1/OTST2 derating &amp; restore, dual-LED CCT split, 4-step iOS Torch, QcomPmicFlash IOService/UserClient + sysctl\), upgraded FuxiUvcProto.h &amp; FuxiVirtualUvc.cpp to full UVC 1.1 CT/PU/Method-2 still/60fps/rear optical zoom switching \(+ fuxi\_uvc\_proto\_host ASan+UBSan\), published IODeviceTree:/arm-io/isp camera-rear/camera-front and /product/camera flash=1 + 60 fps in V57AP profile.toml, and wired sleep/display-power hooks and telemetry in PR \#14.
- Integrated UniXNU/FuxiCamera@5a85de6 \(PRs \#5-\#9\) in PRs \#48-\#49: full 4-variant OS3.0.310.0 OIS/EIS \(BU24721/BU24618 + 509.89 Hz Hall FIFO\) &amp; 27-mode sensor matrix \(\#5\); 1:1 4-camera Titan 780 concurrency \(VFE0/VFE1/VFE\_LITE0/VFE\_LITE1, CCI0/CCI1 isolation, L14B/BOB1 never-off, lock-free 3-slot per-stream DMA rings\) &amp; Hybrid PDAF \(\#6\); 4-core SWAR Chromatix V3.5.1 ISP + unified single-master N+2 AE + 64x48 multi-zone AWB \(\#7\); full V57AP AppleH16CamIn protocol \(authentic sensor\_ids 0x0904/0x0914/0x0972, seamless 1x/2x ISZ/3.2x S5K3K1 physical Telephoto zoom, 212 B SensorConfig, 16-field 0x010d/SEL 14, 7x int64 Q7.56 SEL 102 LSC poly, 79-slot META/STILL\_META, all CISP 3A/OIS/Flash/Still opcodes, cached SEL 81 IOMemoryMap zero-copy up to 8192x6144 with exact dcache flush\) \(\#8\); QCOM\_CAM\_RO\_DATA placed in \(\_\_DATA,\_\_firmware\) on iOS KERNEL builds \(0 B in \_\_DATA\_CONST,\_\_const across all 13 objects\) \(\#9\); plus LegacyDisplayProbe.cpp diag-ring logging.
- Bumped drivers/FuxiCamera to c72cd68 \(PRs \#10-\#14: V57AP 114/114 format unblock + 0x7005/0x7002/0x0814/0x0d02, 4-CB Stage-1 4 KiB SMMU + 13-NIU CAMNOC SmartQoS + 5x RT-CDM 2.1 + safe idle collapse, Full/Dual IFE 780 67-block IPP + HW 3A/AFD RS16/FD, ICP v2 HFI + IPE 680 ICA411 cooperative OIS+EIS/ANR14/TF22/LTM20/ASF35 + BPS 680 + SFE 780, 100% pure-hardware zero-copy SEL 81/82 cutover with zero CPU pixel math\), implemented CAMERA\_ICP.mbn TZ PIL PAS\_ID=0x21 loader \(camera\_region@9b300000 8 MiB, low metadata 0x81495000\) and balanced FuxiMmRails camera probe bracket in CameraProbe.cpp, guarded shared MM1 in FuxiMmRails.cpp, and added \[fuxi-cam-hw\] Titan 780/PIL telemetry in LegacyDisplayProbe.cpp.
- Bumped drivers/FuxiCamera to e6afb41 \(\#54 / FuxiCamera\#15: fixed fx\_t17 qcom\_camera\_probe SoC hang via bottom-up SMMU SMR/CB allocation checking CBAR/CBA2R/FSR to avoid TZ/HYP banks 67-68 and USB bank 66, 8-bit ASID TTBR0\_HI+TTBR1\_HI scan, CFIE=0, kalama-camera.dtsi CAMCC\_DRV\_XO/DRV\_AHB clocks, cold-block idle\_collapse zero-write guard, MM1 preservation for FuxiMmRails, edge=true polarity on all 14 camera SPIs, deferred ICP PIL + SPI attach until first 0-&gt;1 stream wake, atomic hwPowered ISR guard, and probe step breadcrumbs\).
- Bumped drivers/FuxiCamera to c52c767 \(\#56 / FuxiCamera\#16: preserve shared DPU9 MDSS 120 Hz MNOC\_HF MM0 display floor 0x0400 on camera idle collapse instead of zeroing MM0\).
- Bumped drivers/FuxiCamera to 9200757 \(\#60 / FuxiCamera\#17: preserve active torch across CISP 0x0612 -&gt; SEL 96\(true\) and add bounded unhandled CISP opcode / non-zero selector diagnostic logging\).
- Bumped drivers/FuxiCamera to 08f1bdb \(FuxiCamera\#18: ARM64e acquire/release atomic inflight\_ipe\_valid handoff, Path A submit error ring push, and deterministic mock ICP wait\).
- Bumped drivers/FuxiCamera to 6b2eead \(FuxiCamera\#19: raised kMaxCmdBytes to 65536U for V57AP &gt;8 KiB ispCmdSend payloads, added STILL/STILL\_RAW pools to 0x0116 CH\_BUFFER\_POOL\_IDS\_GET, implemented V57AP CISP opcodes 0x820b/0x0a4e/0x0607/0x0612\(4x u8\)/0x07b3/0x000c, and published H16DiagSummary opcode/error diagnostics on AppleH16CamIn\).
- Bumped drivers/FuxiCamera to 03063d3 \(FuxiCamera\#21-\#25: ANST v2.1 0x010d, H16Ops2/3 + 0x0808/0x831b color cal &amp; CCM, 0x051d/0x0807/0x0817/0x07a6 start-path GET opcodes, P0 live zero-copy/AF/BPS &amp; P1 HFI/strobe/AWB fixes, PrimaryScaler +0x138/+0x100/+0x110/+0x114, 0x0106+0x40 NDS mask, 0x0784/0x0785 APSMode, 0x010d+0x11b OpticalCenter + Tele 0x7002, +0x1b IntegratorID, and real opcode in H16CmdErrs\).
- Bumped drivers/FuxiCamera to fc962d3 \(FuxiCamera\#26: fix all 6 P0 first-frame blockers and P1 \#1/\#2 — authentic V57AP 0x0116 poolType enum, META FIFO pairing, 24 MHz mach\_absolute/continuous GetClockInfo, 4:3 FPS, multi-cam budget, and dual-scaler\).
- Bumped drivers/FuxiCamera to 5dcced4 \(FuxiCamera\#27: fix all 8 P0 SEL 54 ICP/IPE/IFE/CSID first-frame blockers and P1-1/P1-2/P1-4 race/rollback bugs\).
- Bumped drivers/FuxiCamera to 7459de1 \(FuxiCamera\#28: handle newly reached V57AP opcodes 0x0b15 ISP\_GetGDCBesOutputValidRect, 0x0a46 ISP\_GetMaxGDCStrength, and 0x07ae AF minimum object distance Q24.8 cm from Xiaomi 13 sensor modules\).
- Root-caused persistent Camera black screen \(54/54 FigCaptureCameraSourcePipeline err=-12786 graph teardowns before AppleH16CamIn SEL 54 StartCamera\): V57AP CMCaptureGestalt \(0x1b077b204\) hardcoded Apple Neural Engine and Pearl IR capabilities on \(CMGQHasAppleNeuralEngine=1, smartStylesSupported=1, isSmudgeDetectionSupported=1, DeferredProcessing=1\), driving BWSmartStyleLearningNode -&gt; BWInferenceTypeVMRefiner \(0x76\) -&gt; BWEspressoInferenceAdapter -31701 because MGGetBoolAnswer\(HasAppleNeuralEngine\)==0 on SM8550. Added build-time IPSW-derived V57 capability staging \(scripts/stage-cmcapture-v57.py\) authoring BringupDefaultOverrides.plist \(AVFCaptureBringupDefaultOverrides read natively by 0x1b08c70a0\) and disabling strictly ANE/Pearl-absent flags in AVCaptureSession.plist, Front\*-DeviceInfoBase.plist, and CameraSetup.plist \(while preserving non-ANE SWFR v2, SoftISP, NRFParameters v4, and MattingParameters v2\), mounted via patches/xnu/fuxi-cmcapture-v57-overlay.patch.
- Bumped drivers/FuxiCamera to ca03e0c \(FuxiCamera\#29: 150 ms SYS\_INIT\_DONE poll timeout + H16CamHw2 live Titan 780/IRQ IORegistry telemetry\), added full passthrough of untouched V57 files in scripts/stage-cmcapture-v57.py for bindfs MNT\_UNION readdir\(\), and refactored scripts/build-fuxi-runtime.py to share one os\_mount with retry/backoff for hdiutil attach.
- Bumped drivers/FuxiCamera to bd33252 \(FuxiCamera\#30: wire real dma\_wmb/dsb oshst barrier into qcom\_cam\_cdm\_init\(\), map RT-CDM command buffers and 16 KiB DMI LUT slab as Normal NC/WC + NC-OS to prevent stale D-cache reads, and publish read-only H16CamHw3/H16CamHw4 ICP/RT-CDM0/VFE0/SMMU fault-register telemetry + IOLog snapshots\).
- Bumped drivers/FuxiCamera to ef1ab51 \(FuxiCamera\#31: after H16CamHw3/4 proved all 4 SMMU CBs fault-free \(FSR=0x400 FORMAT=2\), CAMERA\_ICP.mbn alive consuming HOST2ICP doorbell and writing 126 dwords to Q2, and RT-CDM0 popping BL 0x100000/0x100ae3 with zero AHB writes, dump Q2 firmware log text/raw words, RT-CDM0 ICL/AHB/cfg registers, VFE0 CORE\_CFG\_0/TOP\_IRQ\_STATUS\_0/vfe\_rst\_rc, w.cdm\[0\] header words, and CB\_CDM software page-table walk via IOLog and H16CamHw5\).
- Bumped drivers/FuxiCamera to b416f1b \(FuxiCamera\#32: after H16CamHw5 captured vrst=-2 vc0=0x0 ab=0x0 icl=0x0/0x0 and CAMERA\_ICP.mbn CICP.FW.1.0-00137 CACHE-ENABLED:T480 banner in Q2, persist Q2 tail in H16CamHw6 and IFE0 HW\_VERSION/TOP\_IRQ\_STATUS\_0/CAMCC\_IFE\_0/PLL3/cdm0\_w/walk/PA in H16CamHw7\).
- Bumped drivers/FuxiCamera to 32c2d2a \(FuxiCamera\#33: publish H16CamHw8/9 SMMU GR0/CB\_CDM, PAR\_EL1, CDM cfg, h2i0, ICP CIRQ, and Q0 header/words after H16CamHw6/7 proved IFE0 alive, CB\_CDM walk exact, and Q2 clean\); added root-only hw.unixnu\_reboot\_bootloader sysctl in BootDiagExport.c and sysctl -w / openapp / reboot-fastboot / sleep builtins in fuxi-sh.m with FrontBoard/SpringBoard launch entitlements.
- Bumped drivers/FuxiCamera to 346c8c7 \(FuxiCamera\#34: publish H16CamHw10/11 SMMU SCR0, CB10 CBAR/CBA2R/TCR2/MAIR0/L3 PTE, CAMCC CPAS/CAMNOC/CORE clocks and RCGRs, RT-CDM0 titan\_ver/core\_dbug/comp\_wait/fifo\_rb, and ICP CIRQ +0x50/+0x54/+0x80/+0x124 + GP\_0..3 after H16CamHw8/9 confirmed PAR\_EL1=0x44 and zero SMMU GR0 faults\); added FBSOpenApplicationOptionKeyUnlockDevice to fuxi-sh openapp and CARenderServerRenderDisplay linear BGRA IOSurface screenshot builtin \(PPM P6\).
- Bumped drivers/FuxiCamera to f6b6eb3 \(FuxiCamera\#35: stop client-owned streams and release power refs in AppleH16CamInUserClient::clientClose\(\) to prevent CSID IRQ storm/power leak after cameracaptured exits, and publish read-only H16CamHw12/13 telemetry for ICP\_CSR\[0..7\], ICP\_CIRQ +0x70/+0x74/+0x84..0x90, ICP\_WD0\[0..3\], GCC\_CAM\_\*, CAMCC\_ICP/DRV/SLOW/CORE\_AHB readback, and last CSID non-SOF IRQ status bits after H16CamHw10/11 revealed CAMCC\_CORE\_AHB=0x0, ICP\_CIRQ+0x54=0x80000000 unserviced, and CSID isr 1737-&gt;24852 with sof frozen at 1460\).
- Bumped drivers/FuxiCamera to bdc750a \(FuxiCamera\#36: align Titan 780 CPAS\_TOP +0x5C/+0x60 Q-channel handshake, CAMNOC SBM/ERR IRQ reset, RT-CDM 2.1 core init without spurious CDM\_FE\_CFG/CDM\_CGC\_CFG writes, VFE780 top HW\_VERSION init/reset without non-existent GLOBAL\_RESET\_CMD bit 31 poll, post-GP3 ICP OB\_IRQ\_MASK enable, and inTask=nullptr Normal-NC WC DMA allocation strictly to Xiaomi 13 OS3.0.310.0 camera.ko\).
- Bumped drivers/FuxiCamera to 6ee8f28 \(FuxiCamera\#37: remove spurious normal-boot qcom\_cam\_cdm\_reset\_embedded\(IPE0/BPS\) that triggered PS\_HOLD HARD\_RESET after ICP SYS\_INIT\_DONE, check UBWC/IPE0/BPS/handover errors with rollback and -43/-51/-52/-53 diagnostics, hw\_lock-protect IPE0/BPS/ICP/SFE clocks and new qcom\_cam\_hw\_set\_gdsc\_hw\_mode wired into QcomCameraDarwin.cpp, and align Titan 780 32-bit DMI opcode to verified 0x01\).
- Bumped drivers/FuxiCamera to 19353a9 \(FuxiCamera\#38: fix SEL 8 LoadSetfile arg order and retain per-channel setfile bytes, implement SEL 56 CopySetfile so CopyLSCGainGrid reads authentic 0xc01c LSCGainGrid sections under stock AVCaptureSession.plist, and fix FuxiH16CalNvmLsc header to u8 num\_x / u8 num\_y matching H16ISP.mediacapture 0x24eb8ce18\).
- Bumped drivers/FuxiCamera to 0508be9 \(FuxiCamera\#39: add one-shot synchronous boot\_log\_flush\_now\(\) SEL 54 bringup step trace s=10..38\) and disabled AppleM2ScalerCSC-dependent SoftISP/SWFR/SushiRaw flags in scripts/stage-cmcapture-v57.py so iOS Camera consumes pure-hardware Titan 780 ISP YUV output cleanly without BWGraph.m:1397 \(-666\).
- Bumped drivers/FuxiCamera to c1d896a54226f62f24bc90687355f8e3ab7f5677 \(FuxiCamera\#40: enable BPS0/IPE0 GDSCs + clocks BEFORE CAMERA\_ICP.mbn PIL boot and GP\_2=1 matching camera.ko cam\_icp\_mgr\_hw\_open and CAMERA\_ICP.elf InitBpsModule/InitIpeModule -&gt; HardwareDriver\_Init -&gt; ResetHw; align IFE780 WM +0x04..+0x18/+0x1C/+0x20 emissions to vfe780\_bus\_hw\_info; emit LSC421/GAMMA151 +0x58..+0x60 headers before DMI matching camera.qcom.so; add 331/332 sync CDM trace and icp\_c50/c54/c80 diag\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#41-\#44: CB\_CDM T0SZ=28 + SPI intid, IFE780 AHB hole audit, RT-CDM0 PS\_HOLD hard-reset fix, CSID780 TOP\_IRQ bit 13 Full-IFE comp\_grp 0..11 BUF\_DONE routing via 0x008C, IFE780 TOP\_IRQ\_CMD 0x0030 / BUS\_IRQ0 0xD0000000 / 0x0C58=0x1036 / 0x0C64/0x0C68/0x0C70 violation diag, WM +0x28/+0x84, 1D stats WM IMAGE\_CFG\_0=0/stride=1 fixing IMAGE\_SIZE\_VIOLATION 0x40000000, and libcamximageformatutils UBWC\_MODE\_CFG/UBWC\_CTRL\_2 parity\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#45: align CSID780 IPP/PPP register map +0x318/+0x334/+0x35C/+0x360/+0x374..+0x390 without touching CAMIF\_FRM\_CFG +0x330, CFG0 TS\_STB\_SOF 2&lt;&lt;8 without bogus bit 1 V\_CROP\_EN, CFG1 bit 14 0x4000 + FMT\_MEAS\_EN bit 8 + crop bits 12/13, and exact CSID780\_PATH\_IRQ\_\* bitmasks verbatim to Xiaomi 13 camera.ko\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#46: return FUXI\_H16\_META\_BUF\_SIZE 0x16000 in CISP 0x0126 SetMetadataSectionEnabled +0x10 eliminating cameracaptured 6.5 GiB STILLMETA IOSurface Jetsam OOM, and align CSID780 IPP start sequence + RX\_CFG1 MISR\_EN\|ECC\_EN + RX\_IRQ\_MASK + RX\_TOTAL\_PKTS\_RCVD 0x0240 verbatim to SM8550 camera.ko with IFE780 RT-CDM programmed before CSID780 start\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#47: switch H16AsyncHelper::setRef to 5-arg IOUserClient::setAsyncReference64\(..., task\) setting kIOUCAsync64Flag so XNU \_sendAsyncResult64 emits 64-bit OSNotificationHeader64 preserving arm64e PACIZA callbacks and fixing cameracaptured EXC\_ARM\_PAC\_FAIL in IODispatchCalloutFromCFMessage + 276, plus read-only H16CamHw14 CSID0/VFE0 register readback\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#48: align IFE780 IFEMNDS23, IFERoundClamp12/IFECrop12 Y+C, BUS\_WR PACKER\_CFG/WM26 2D LTM, stop writing LLCC SCID +0x68 on WMs, and emit IFE\_TOP PERIOD/IRQ\_SUB\_PATTERN/EPOCH/DIAG/TOP\_IRQ\_MASK\_0/1 strictly matching Xiaomi 13 SM8550 camera.qcom.so and camera.ko\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#49: align IFE780 CORE\_CFG\_0 0x0024 bit0=0 live CSID + 0x1E000 non-R2PD, IFELSC421 0x4368..0x4398 13-reg layout, Bayer-quad dims for AEC\_BE/AWB\_BG/RS16 eliminating CLC\_STATS\_RS 0x3d IPP violation, BG +0x04/+0x08 swap, bypass unpopulated inline BLTM121/CAF10, and latch TOP\_IRQ\_STATUS\_0/1 in H16CamHw14\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#50: align IFEBayerRSStats16Titan780 shift\_bits/luma\_weights/PWL to Xiaomi 13 camera.qcom.so &amp; libisphwsetting.so, defer initial CSID780 RUP\_AUP\_CMD until IPP\_CFG0 is enabled, enable BUS\_DEBUG\_STATUS\_TOP\_CFG, and publish VFE0 TOP\_DEBUG + BUS\_IRQ\_STATUS\_0 telemetry in H16CamHw15\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#51: align IFELSC421Titan780 21-reg subgrid solver 0x4360..0x43B8, zero DMI table 3 when bit 1 == 0, and 8-bit IFEDemosaic361 0x5668/0x566C verbatim to Xiaomi 13 camera.qcom.so &amp; libisphwsetting.so, plus expose VFE0 TOP\_DEBUG\[11..12\] in H16CamHw15\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#52: align UBWC 4.0 SetupUBWCPlanes meta\_stride = sb\_cols \* 1024, UBWC\_META\_CFG = meta\_stride only, GetUBWCPartialTileInfo UBWC\_CTRL\_2 = 40&lt;&lt;23 for 4096x3072 TP10, WM0/1 FRAME\_INCR + meta\_size, and post-WM\_CFG DEBUG\_STATUS\_CFG verbatim to Xiaomi 13 libcamximageformatutils.so, camera.qcom.so, and cam\_vfe\_bus\_ver3.c, plus 27-WM constraint scan &amp; TOP\_DEBUG\[13..14\]\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#53: align 1D stats WMs WM11/14/16/18/BHIST/IHIST to PACKER\_FMT\_VER3\_PLAIN\_128 0x00 eliminating WM18 DEBUG\_STATUS\_1=0x80 and BUS\_IRQ0=0x10000000, fix IFEAWBBGStats17/IFEAECBEStats17 MODULE\_CFG\[31:16\]=0xFFFF/+0x04=0/even rgn dims verbatim to Xiaomi 13 camera.qcom.so, fix BUS\_IRQ0 bit labels, and add TOP\_DEBUG\[3..4\] + WM0/8 ADDR\_STATUS\_0 + WM0 UBWC\_MODE\_CFG telemetry\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#54: align 1D stats WMs WM11/14/16/18/BHIST/IHIST to PACKER\_FMT\_VER3\_PLAIN\_8 0x01 verbatim to Xiaomi 13 camera.qcom.so TranslateToCSLFormat 0x795548 ChiFormatBlob-&gt;CAM\_FORMAT\_PLAIN8=0x14 eliminating WM11/14/18 DEBUG\_STATUS\_1=0x1000 and BUS\_IRQ0=0x10000000, add 0x7660 GTM\_FD\_OUT safe bypass, and snapshot TOP\_DEBUG\[7,9,10\] + WM0 DEBUG\_STATUS\_0\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#55: fix swapped IFECrop12Titan680 first/last bitfields in ife780\_emit\_output\_path verbatim to Xiaomi 13 camera.qcom.so 0xef0070/0x9c4964 unblocking 100% of VIDEO\_FULL WM0/1, DISPLAY\_FULL WM4/5, and FD\_Y WM8 pixels, and align 1D stats packer WM11/14=PLAIN\_64 0x0A and WM18/CAF/Hist=PLAIN\_32 0x09\).
- Bumped drivers/FuxiCamera to afb6c532f236969a2696e81e9d5a0bb70e184efa \(FuxiCamera\#56: align IFEMNDS23 +0x08 to IN\_SIZE \(\(in\_w-1\)&lt;&lt;16\|\(in\_h-1\)\), fix IFECrop12 +0x08=CROP\_V/+0x0C=CROP\_H order, enable IFERoundClamp12 CROP\_EN bit 9 \(0xE01/0x3E01\) verbatim to Xiaomi 13 camera.qcom.so, keep Path-A CSID\_IPP RUP alive on SOF, and expose WM0\_IMAGE\_ADDR + WM0\_ADDR\_STATUS\_3 in H16CamHw15\).
- Bumped drivers/FuxiCamera to 165dc3eada970b8483154f5abe01447c68f4c370: META Slot 0 +0x1BC/+0x1BE zoom factors are UQ6.10 \(H16ISP.mediacapture ucvtf \#0xa\), verified on hardware by live poke; IMX800 exposure lines, analog gain, group hold \(0x0104\) and temperature \(0x013A\) follow the Sony IMX800 Software Reference Manual v1.0.1 and com.qti.sensor.fuxi\_semco\_imx800\_wide.so, checked against the official gain formula for all 14 modes on the host, not yet on hardware.
- Bumped drivers/FuxiCamera to a2e15ef833997f4daba5b2f094ea4269193ec2dd: group hold bytes for all four sensors and analog gain limits from com.qti.sensormodule.fuxi\_\*.bin, lens rest position at the EEPROM infinity point \(module hyperfocal distance 10 m\), actuator range 0..1023 without EEPROM AF data, META sensorTemperature 0xFFFF when unread \(H16ISP.mediacapture 0x24ebd9684\), and return to rest when a contrast sweep has no signal. Host tests only, not yet on hardware.
- Bumped drivers/FuxiCamera to 10219caa6c2d1bec06a52a5189052b13ed7ac4de: every in-flight IPE frame owns a 0x80000 firmware command buffer, as in the Xiaomi 13 captures \(golden\_icp\_dump R31: frame descriptor 7 uses buffer 7\). With one shared buffer the preview hung about 10 frames in, when the second camera started. Not yet verified on hardware.

### Completion criteria {#camera-completion}

- 100% pure-hardware zero-copy Titan 780 CAMSS + ICP/IPE680/BPS680/IFE780 pipeline, CAMERA\_ICP.mbn TZ PIL loader, V57AP AppleH16CamIn, Virtual UVC 1.1, and PM8550 MVFLASH/Torch compile cleanly and pass all 13 FuxiCamera host ASan+UBSan suites and arm64e kernel section audits.

### Current limits {#camera-limits}

- On-device viewfinder FPS, AF/MF sweep, lens switching, Chromatix color accuracy, and MVFLASH/Torch hardware verification await live boot testing.

### Next action {#camera-next_action}

- Verify all 4 sensors probe, Virtual UVC enumeration, viewfinder FPS/color, AF/MF, flash strobe, and torch on Xiaomi 13 hardware.

### Evidence {#camera-evidence}

- `source`: [Pure-kernel Virtual UVC 1.1 builder with PAC-verified V57AP IOUSBHostFamily bindings.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/scripts/build-fuxi-uvc.py)

## sensors {#sensors}

`implemented`

### Hardware and dependencies {#sensors-inputs}

- SM8550 ADSP/SSC QSH sensors \(accelerometer, gyroscope, magnetometer, proximity, ambient light\) with SSCPACK1 sensor config auto-built from HyperOS odm/etc/sensors/config/\*.json.

### Configuration {#sensors-configuration}

- sensors=1; pure-kernel QcomQshSensorDevice \(IOHIDDevice\) and QcomQshAlsHidService \(IOHIDEventService\) with Placement=1 and NeedsHostState=false.

### Procedure {#sensors-procedure}

- Compile UniXNU/QcomQshSensors in build-fuxi-touch-hid-27.py and stage sensors-pack.bin via build-fuxi-runtime.py.

### Development findings {#sensors-findings}

- Replaced legacy userspace sensor daemon and duplicated package sensor files with 100% pure-kernel UniXNU/QcomQshSensors.
- Verified multi-vtable V57AP PAC bindings for QcomQshSensorDevice and QcomQshAlsHidService including IOHIDEvent::ambientLightSensorEvent.
- Root-caused intermittent battery loss in fx\_t4.bin: when audio recovered and QcomQshSensors RPC activated, missing /sys/devices/soc0/hw\_platform caused sensor\_process \(sns\_registry\_sensor\) to crash and drop PMIC\_RTR\_ADSP\_APPS\(2/0/0/0\). Fixed in UniXNU/QcomQshSensors\#1 \(12b0308\) by seeding read-only SM8550 /sys/devices/soc0 defaults when absent from pack.bin.
- Bumped drivers/QcomQshSensors to 88f29fdc \(\#2: persist registry dir seeding + forget\_session re-seed, 2 MiB overlay, 24 MHz orient\_stamp, FUXI\_SENSOR\_DEVMOTION, and NativeSandboxGrantProcess='\*' on FUXI\_SENSOR\_ORIENT\) in PR \#12.
- Bumped drivers/QcomQshSensors to 95e23587 \(\#50 / QcomQshSensors\#4: 400 Hz QTimer camera gyro ring while capping HID dispatch &lt;= 100 Hz\).
- Bumped drivers/QcomQshSensors to 6fd6328 \(QcomQshSensors\#5: ALSSensorType=8, SensorLocation=257, CurrentLuxValue+CurrentLux, real raw\_adc in ch0, un-clamped HBM lux, V57AP slot 211 copyMatchingEvent, paired-only kUSBContainerID, and wake replay\).
- Added read-only sysctl hw.fuxi\_gyro \(gyro stream, requests, camera window reads, IPC router flow control\) and drivers/QcomQshSensors night/gyro-stream: a camera gyro stream silent for 3 s is stopped and configured again as NCSHeartbeatMgr does, and a stream request without an answer is sent again. The sensor PD gets the phone's factory calibration from /private/var/db/fuxi-sensors/persist.bin \(its own persist registry, packed by make-sensor-pack.py\) when that file exists. Not yet verified on hardware.

### Completion criteria {#sensors-completion}

- Pure-kernel 6-axis IMU, compass, proximity, raise-to-wake, and ALS auto-brightness run without userspace sensor daemons.

### Current limits {#sensors-limits}

- Sensor calibration registry requires sensors-pack.bin generated from official HyperOS config JSONs.

### Next action {#sensors-next_action}

- Validate orientation, compass, proximity screen-blanking, and ALS auto-brightness on hardware.

### Evidence {#sensors-evidence}

- `source`: [V57AP IOHIDEventService PAC fixture extended with verified ambientLightSensorEvent binding.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/scripts/hid-event-service-24A446-v57ap.json)

## baseband {#baseband}

`implemented`

### Hardware and dependencies {#baseband-inputs}

- SM8550 SDX70 MPSS, IPA v5.5, UFS modemst1/2/fsc/fsg RMTFS \(0x9c900000, up to 8 MiB/partition\), modem\_a/b FAT TFTP + 8x1 MiB RAM overlay, Mav25 \(0x001F30E1\) CommCenter transport, and QMI LOC GNSS.

### Configuration {#baseband-configuration}

- modem=1; /baseband ADT node \(mav25, chip-id 0x001F30E1, class 3, pcie, num-sim-slots=2\); /chosen/boot-manifest-hash; QcomCellularAgent \(fuxi-cellular\) with streaming Mav25.Release.bbfw + live IM4M DER preboot stager; com.apple.CommCenter kept enabled in BootWatchdogPolicy.c.

### Procedure {#baseband-procedure}

- Compile UniXNU/QcomSdx70Baseband \(-DCBS\_CHIP\_ID=0x001F30E1u, stripped late OSMetaClass init\) + ModemProbe.cpp in build-fuxi-touch-hid-27.py and stage QcomCellularAgent \(-lz\) + bbfw fallback manifest/apticket in build-fuxi-runtime.py.

### Development findings {#baseband-findings}

- Replaced legacy package/gnss/\* duplicates with unified pure-kernel UniXNU/QcomSdx70Baseband wired through thin package/ModemProbe.cpp adapter covering UFS RMTFS/TFTP, AppsSmmuLock, QcomCs35l41Audio voice callbacks, and GNSS LOC \(0x10\).
- Root-caused fx\_t4.bin gnss=0/0/0/0, xigua=0/0/0, and Settings -&gt; Cellular trap=-36 hang: QcomSdx70Mpss.cpp mpssWorkerMain\(\) had skipped the SM8550 MPSS cold-boot sequence and QRTR initial HELLO/announce. Fixed in UniXNU/QcomSdx70Baseband\#1 \(3293fe7\) with full DSM/2-owner RMTFS MP\_ASSIGN, RPMh/BCM votes, SMP2P/IPCC, split MDT loading \(modem\_dtb PAS 0x26, modem PAS 4, ipa\_fws PAS 0x0f\), AOSS QMP load\_state, GSI\_STATUS gate, initial QRTR HELLO + hello\_reply\_owed guard + host service announce + lookup, and native\_sdx70\_boot\_stats\[16\]. Updated package/ModemProbe.cpp with modem\_a/modem\_b image/modem.mdt probing and streaming fw stat\_file/read\_range hooks.
- Pinned UniXNU/QcomSdx70Baseband@e0799e84 \(\#2-\#4: SM8550 IPA v5.5/GSI 3.0 registers/tables &amp; SMEM 497 alloc, 3-service synchronized bootstage 0&lt;-&gt;3, QRTR 128 servers + radioPeers + MarbleSimSlots/MarbleCellularService, No-SIM CARD\_STATE\_ABSENT -&gt; No Service &amp; non-blocking Cellular settings, Mav25 ChipId 0x001F30E1 + unfused 48-byte OEMPkHash + Sahara image 21, atomic streaming Mav25.Release.bbfw + live-ECID IM4M DER preboot stager with first-boot CommCenter sync\) and integrated Mav25 ADT, 8 MiB RMTFS preload, Qualcomm TFTP prefix normalization + 8x1 MiB RAM /readwrite/ overlay, and IPA/radio diagnostics in PR \#11.
- Bumped drivers/QcomSdx70Baseband to 44c105b \(\#36 / QcomSdx70Baseband\#7: RO-parent mkdir\_p EROFS fix, pre-MPSS IPA v5.5 bring-up, SMP2P ipa-clock-query, SM8550 QSB\_MAX\_READS=0x8c/COMP\_CFG/ROUTE/ep24+22/cold-boot 189 B INIT\_DRIVER; hardware-verified in fx\_t9 with bbfw rc=0 extracted=24 and IPA INIT\_DRIVER+0x35+0x22+0x27+0x23+publishWanRules\(9\)+0x24 acked in 210 ms\), to 4a9a8fe \(\#39 / QcomSdx70Baseband\#8: serialized RSC TCS 2 without IRQ bit 2, WDA dl\_bytes=63 rx limit parity, single V57AP AppleBasebandPCIMAVControl + BHI/MHI services + V57AP IORegistry properties\), and to 8d9ce4c \(\#40 / QcomSdx70Baseband\#9: removed stripped 24-entry slim Mav25.Release.bbfw staging in build-fuxi-runtime.py and prioritized stock OS /usr/standalone/update/Mav25.Release.bbfw containing all 27 entries including qdsp6sw.mbn/bbcfg.mbn/uefi.elf required by BBUEUR25UpdateSource::checkImagesForBootup, plus msgbuf log mirroring\), to 6ffd918 \(\#46 / QcomSdx70Baseband\#10: respawn abm-helper alongside CommCenter after first-boot .bbfw extraction\), and to 2a7c589 \(\#50 / QcomSdx70Baseband\#11: cx.lvl/mss.lvl proxy unvote on SMP2P handover + IRQ-driven worker\).
- Bumped drivers/QcomSdx70Baseband to e3d64a1 \(QcomSdx70Baseband\#12: slot-2-only SIM online transition, ABP reset mode=1/3 firmware-ready recovery eliminating 15s timeout, and bounded zero-PII UIM/DMS/TFTP wire diagnostics\).
- Bumped drivers/QcomSdx70Baseband to 2095d16 \(QcomSdx70Baseband\#13: zero-PII Sdx70Diag IORegistry property on AppleBaseband exposing UIM cards/gw/slots/app\_state, radio\_skip\_reason, dms\_mode, and unique TFTP miss paths for live SSH inspection\).
- Bumped drivers/QcomSdx70Baseband to 2fd8e10 \(QcomSdx70Baseband\#15-\#19: RFS unlink/options compliance, SMEM 421 crash reason + link/SMP2P diagnostics + TX drop drain, APPS\_WAN\_CONS DL resource group, SM8550 kalama IMEM base 0x146a8000 AP SMMU CB mapping, and IPA v5.5 TX\_SEL=DL, ENDP\_STATUS=0x22d, QSB limits, and GSI\_EE\_0\_ERROR\_LOG clear\).
- Bumped drivers/QcomSdx70Baseband to 5714fdc \(QcomSdx70Baseband\#20: compile-time WAN register write counts 23/19 matching mwProducer/mwConsumer/mwHolb and live repeated QMI 0x23 filter rule updates\).
- Bumped drivers/QcomSdx70Baseband to 3da790f \(QcomSdx70Baseband\#21: SMP2P\_FATAL 200 Hz TX drain and QMI 0x23/0x24 is\_mux\_id\_valid, TLV 0x16, 0-rule clear, and explicit FAILURE reply\).
- Bumped drivers/QcomSdx70Baseband to bd8c7e3 \(QcomSdx70Baseband\#22: accept ITU-T E.118 / China Mobile hex ICCIDs in shared cbd\_iccid\_valid + mcRecoverSlot unlocking BSP provisioning &amp; carrier bundle, and unblock query-only NAS clients + explicit\_bind in mnResumeEvents\).
- Bumped drivers/QcomSdx70Baseband to 1d49a69 \(QcomSdx70Baseband\#23: DEL\_CLIENT wire format, non-HoL flow-aware TX queue, poll starvation, and WDS 0x00c8 attach profile\).
- Bumped drivers/QcomSdx70Baseband to 2aeb17b \(QcomSdx70Baseband\#24: raise QRTR\_MAX\_FLOWS 48-&gt;256, Linux af\_qrtr.c flow cleanup on DEL\_CLIENT/DEL\_SERVER/BYE, and evict permanent QRTR\_SEND\_ERR flows in flushTxQueue to eliminate 5G drop -&gt; permanent No Service deadlock\).

### Completion criteria {#baseband-completion}

- SDX70 MPSS, IPA v5.5 PDP data plane, Mav25 CommCenter, No-SIM clean No Service, voice callbacks, and GNSS LOC build and stage cleanly.

### Current limits {#baseband-limits}

- Carrier IMS/VoLTE provisioning and SIM lock state depend on device modem EFS partitions.

### Next action {#baseband-next_action}

- Test MPSS boot, SIM registration, cellular data, voice call routing, and GNSS lock on hardware.

### Evidence {#baseband-evidence}

- `source`: [Thin fuxi board adapter wiring UniXNU/QcomSdx70Baseband to UFS GPT/FAT, AppsSmmuLock, CS35L41 voice, and GNSS.](https://github.com/UniXNU/UniXNU-fuxi/blob/45c5f227510e708edb5a7e0ec32e43eca538c06b/package/ModemProbe.cpp)

</div>
