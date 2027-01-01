# Xiaomi 17 Ultra

[ht94911/UniXNU-nezha](https://github.com/ht94911/UniXNU-nezha)

<div v-pre>

Xiaomi 17 Ultra \(nezha, Snapdragon 8 Elite Gen 5 / SM8850, Adreno 840\) runs iOS 27.0.1 \(24A446, arm64e, 4 KiB pages\) and iPadOS 17.7.11 \(21H461\) via UniXNU Format 2 without modifying Android partitions, using pinned-file UFS storage, Pure-Native Metal V2, DPU direct scanout, Wi-Fi 7, Iris VPU 4.0, triple rear + front cameras, dual-SIM cellular baseband, audio, Bluetooth, GNSS, sensors, haptics, and SC8585 fast charge.

Source record: [porting.toml](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/porting.toml), `4e5890212921a0dfe1f1871aa07381d0a7a54f75`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `device-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `device-verified` |
| [cellular](#cellular) | `device-verified` |
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [bluetooth](#bluetooth) | `device-verified` |
| [video](#video) | `device-verified` |
| [camera](#camera) | `device-verified` |
| [sensors](#sensors) | `device-verified` |
| [haptics](#haptics) | `device-verified` |
| [gnss](#gnss) | `device-verified` |
| [dynamic-island](#dynamic-island) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `XnuPrelink`, `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Qualcomm SM8850 \(Kaanapali\) SoC common layer in soc/ and Xiaomi 17 Ultra board configuration.
- iOS 27.0.1 build 24A446 donor OS/SystemOS/KernelCache \(local user input; not distributed\) and optional iPadOS 17.7.11 build 21H461 override.

### Configuration {#configuration-configuration}

- schema\_version = 2 in board.toml; board.soc\_source = sm8850; board.os\_profile = ipados-27.0.1-24A446; 4 KiB CPU page size.
- SoftwareAES handles AppleImage4 nonce entangle selector 0x8a4 alongside ADT /chosen/boot-command = 1 to eliminate post-boot panics.
- AppleKeyStoreState \(sheng-aks-sls=3\) and NezhaMiniAcm provide lightweight security and LocalAuthentication support for VPN profiles.

### Procedure {#configuration-procedure}

- Copy local.toml.example to local.toml and stage local vendor firmware listed in proprietary-files.txt under .cache/firmware/.
- Run ./unixnu defconfig nezha\_ios27\_defconfig -D ../UniXNU-nezha, ./unixnu fetch, and ./unixnu status --json.
- Validate the porting record with python3 scripts/porting-record.py check --device ../UniXNU-nezha.

### Development findings {#configuration-findings}

- Handling AppleImage4 selector 0x8a4 in SoftwareAES and setting /chosen/boot-command = 1 permanently eliminates the 3-4 minute post-boot panic.
- NezhaMiniAcm resolves LocalAuthentication ACMContextCreate -5 so nehelper can save and start third-party VPN profiles.
- BootWatchdogPolicy disables idle background churn from com.apple.lskdd and com.apple.prngseedd by default \(overridable via nezha-idle-job-trim=0\).
- Apple ID / App Store / FairPlay account-login source code is intentionally omitted from this public repository.
- patches/framework/EXACT\_BASE\_REVISIONS.txt pins the exact UniXNU@88604d01 base commit, submodule gitlinks, and Apple OSS reference tags for patches/framework/.

### Completion criteria {#configuration-completion}

- Format 2 configuration resolves cleanly and passes porting-record validation.
- Security services \(SoftwareAES, AppleKeyStoreState, NezhaMiniAcm\) run stably across extended device boots without post-boot panics.

### Current limits {#configuration-limits}

- Upstream UniXNU profiles target ipados-27.0.1-24A446; nezha additionally supports real iPhone 24A446 presentation via configs/phone-ui.adt.toml and board patches.
- Third-party VPN app UI toggle state may take several minutes to refresh even though the tunnel connects immediately.

### Next action {#configuration-next_action}

- Keep feeds.toml and porting.toml aligned with upstream UniXNU Format 2 schema updates.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board configuration for Xiaomi 17 Ultra \(SM8850\).](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/board.toml)
- `device`: [Verified stable boot to iOS 27 desktop with SoftwareAES 0x8a4, AppleKeyStoreState, and NezhaMiniAcm active.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Stock Qualcomm SM8850 ABL chain-loading an Android boot v4 image with embedded payload or inactive-slot UEFI loader.
- Source-only Mu-Silicium platform package under uefi/nezhaPkg/ \(zero proprietary DXE blobs\).

### Configuration {#firmware-configuration}

- uefi/nezhaPkg/nezha.dsc builds BootShim, SEC, NezhaGopDxe, NezhaKeysDxe, NezhaBdsDxe, and NezhaPinnedBootDxe.
- PinnedUsbBringup.h implements 168-item SM8850 USB3 QMP Combo PHY + M31 eUSB2 PHY bring-up for cold inactive-slot boot\_b startup.

### Procedure {#firmware-procedure}

- Build SILICIUM\_UEFI.fd from uefi/nezhaPkg/ with Mu-Silicium and package the Android boot v4 image via scripts/nezha\_bootimg.py.
- Boot non-destructively via fastboot boot boot.img without flashing Android boot\_a or modifying partitions.

### Development findings {#firmware-findings}

- Stock ABL hands off an active framebuffer and 1.96 MiB DTB; NezhaBootShim keeps the head label local without relocations.
- Cold boot from inactive boot\_b requires initializing GCC\_USB3\_PRIM\_PHY\_PIPE\_CLK, TCSR\_USB2\_REF, USB3 QMP Combo PHY, and M31 eUSB2 PHY while preserving pmux=0.

### Completion criteria {#firmware-completion}

- UEFI boots reliably via temporary fastboot boot and verified inactive-slot loader, handing off cleanly to DarwinBoot and XNU.

### Current limits {#firmware-limits}

- PinnedConfig.h is device-specific and excluded from Git; users generate it from PinnedConfig.h.example.
- Cold slot-switch boot was verified on loader016; loader022 was verified via temporary fastboot boot and full boot\_b readback.

### Next action {#firmware-next_action}

- Verify cold SukiSU slot-switch reboot on loader022 in a dedicated device run.

### Evidence {#firmware-evidence}

- `source`: [Authenticated pinned-file UEFI payload loader with cold-boot USB PHY bring-up.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/uefi/nezhaPkg/Drivers/NezhaPinnedBootDxe/NezhaPinnedBootDxe.c)
- `device`: [12.59 MiB loader022 verified 1344/1344 payload chunks from UFS and booted straight to iOS 27 desktop.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-small-main.img (loader022)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- Qualcomm SM8850 Oryon 8-core cluster \(6 performance + 2 Prime cores\) with Aff2 MPIDR layout, GICv3, PSCI smc, and 19.2 MHz generic timer.

### Configuration {#cpu-configuration}

- cpus=8, nezha-cpufreq-frame-ms=160, native arm64e PAC enabled, fast\_pri Prime-core scheduling \(fast\_kern=0\), PSCI 1.1 core \(0x4\) + OS-Initiated cluster retention \(0x01000054\), Canoe 6+2 WALT governor, and full 18-level firmware frequency tables.

### Procedure {#cpu-procedure}

- Assemble ArmCpu and ArmDTPlatform with nezha-armcpu-asm-fix.py and qualify-armcpu-instructions.py.
- Boot with cpus=8 and verify all 8 cores online, Prime-core frequency scaling, and thermal governor stability.

### Development findings {#cpu-findings}

- Native arm64e PAC executes directly in hardware \(PACDA/PACIA1716/RETAB\) without software instruction translation.
- fast\_pri scheduling \(with fast\_kern=0 so idle kernel threads stay off Prime cores\) raises Prime-core busy utilization 10x during UI interaction while keeping idle power low.
- PSCI 1.1 OSI cluster retention \(0x01000054, rc=0\) achieves 34.2% steady idle residency on Prime cluster cl1 \(23,694 entries, cl\_err=0\) in 10-minute idle soak testing.

### Completion criteria {#cpu-completion}

- All 8 cores boot, handle timers/IPIs, scale frequencies dynamically, and stay thermally stable under load.

### Current limits {#cpu-limits}

- High-CPU UI pre-create pauses still contribute to &gt;8.333 ms frame intervals in dense Liquid Glass scenes.

### Next action {#cpu-next_action}

- Profile remaining UI pre-create CPU/XPC/page-fault hotspots on dense Liquid Glass home screens.

### Evidence {#cpu-evidence}

- `source`: [SM8850 CPU frequency scaling and thermal governor implementation.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/cpu/NezhaCpu.c)
- `device`: [All 8 cores online with PSCI 1.1 OSI cluster retention \(0x01000054 rc=0\), Canoe 6+2 WALT DVFS, fast\_kern=0, and zero panics.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-thermal-opt-003 / ios27-main-net-unblock-002)</code>. Revision: `fef61822eb6f192e4f0552d16d024ea9c2ed1308`.

## Memory and DMA {#memory}

`device-verified`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- Xiaomi 17 Ultra live DTB memory banks and reserved-memory exclusions, plus Qualcomm APPS SMMU 4 KiB page tables.

### Configuration {#memory-configuration}

- dts/nezha.dts maps clean System RAM banks outside all firmware/hypervisor reserved regions; vm\_compression\_limit=1048576.
- Dedicated SMMU context banks isolate GPU, UFS, Wi-Fi 7, ADSP/Audio, Sensors/ALS, Camera, and Iris VPU 4.0 DMA.

### Procedure {#memory-procedure}

- Compile dts/nezha.dts with soc/dts/sm8850.dtsi and verify reserved-memory non-overlap against live hardware memory map.
- Confirm zero SMMU page faults \(CB\_FAR=0\) across concurrent GPU, Wi-Fi, Camera, VPU, and UFS workloads.

### Development findings {#memory-findings}

- 13 GiB usable RAM map boots cleanly without colliding with TZ/hyp/modem/ADSP/splash reserved regions.
- Strict SMMU context-bank partitioning eliminates cross-subsystem DMA faults across all active peripherals.

### Completion criteria {#memory-completion}

- Full 13 GiB memory window and isolated SMMU mappings run stably with zero VM or SMMU faults.

### Current limits {#memory-limits}

- 4 KiB CPU page mode is currently used on nezha; 16 KiB hybrid page mode has not been evaluated on SM8850.

### Next action {#memory-next_action}

- Maintain strict SMMU bank reservation ledger when adding or modifying DMA-capable drivers.

### Evidence {#memory-evidence}

- `source`: [Board memory banks and reserved-memory map for Xiaomi 17 Ultra.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/dts/nezha.dts)
- `device`: [Verified 13 GiB RAM map with zero VMFAIL and zero SMMU faults.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `VirtioMmioBlock`, `VerifiedRoot`, `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8850 UFS host controller at 0x01d84000 \(LUN 0, 4 KiB logical blocks\) and preallocated pinned files in Android /data/unixnu/ios27/.

### Configuration {#storage-configuration}

- native-source-storage=1, native-ufs-root=1, sheng-data-persist=2; read-only owner-verified OS/SystemOS root and 128 GiB persistent APFS Data pinned file.

### Procedure {#storage-procedure}

- Preallocate and pin root and Data images in Android with tools/pinfile/pinfile.c \(chattr +i\) and verify FIEMAP extents.
- Mount read-only root and persistent APFS Data under XNU and confirm clean unmount via single normal XNU shutdown.

### Development findings {#storage-findings}

- Strict pinned-extent bounds checking allows dual-booting iOS 27 and iPadOS 17 alongside Android HyperOS with zero GPT or partition changes.
- Persistent 128 GiB APFS Data survives reboots cleanly when paired with normal XNU USB shutdown.

### Completion criteria {#storage-completion}

- Read-only verified root and persistent APFS Data mount cleanly and pass post-boot Android extent/GPT protection checks.

### Current limits {#storage-limits}

- Direct PSCI hard reset without normal XNU unmount must be avoided when persistent Data is mounted.

### Next action {#storage-next_action}

- Keep pinned-file extent checks mandatory in all packaging and boot workflows.

### Evidence {#storage-evidence}

- `source`: [Extent-verified pinned-file reader/writer for non-destructive dual-boot storage.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/tools/pinfile/pinfile.c)
- `source`: [Linux standalone RSA-3072 VROOT01/VROOTB01 root policy generator for iOS 27 \(iPhone14,4 / 24A446\).](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/tools/vroot/make_ios27_vroot_bundle.py)
- `source`: [Standalone Mach-O CDHash scanner and DarwinBoot-validated TrustCache v2 module merger.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/tools/trustcache/build_trustcache.py)
- `device`: [Read-only UFS root and 128 GiB persistent APFS Data mounted and cleanly unmounted back to Android.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Xiaomi 17 Ultra 1200x2608 120 Hz AMOLED panel, SM8850 DPU, DSI command-mode backlight, and ADSP ambient light sensor \(ALS\).

### Configuration {#display-configuration}

- offline-mobile-graphics-load=1, offline-legacy-gop=1, offline-legacy-unit-scale=3, nezha-backlight=1; SM8850 DPU direct scanout with 120.2 Hz hardware scanline VSYNC PLL.

### Procedure {#display-procedure}

- Boot with GopFramebuffer + DPU direct scanout and verify 120.2 Hz scanline timing, rotation, Control Center Liquid Glass orientation, and brightness control.

### Development findings {#display-findings}

- SM8850 DPU zero-copy direct scanout eliminates GOP GPU copy overhead and sustains 8000+ frames with zero timeouts and zero flicker at 120.2 Hz scanline period \(8319-8322 us\).
- Handling unrotated scanout buffer 0x6E44 fixes landscape game Control Center Liquid Glass orientation.
- Manual brightness and ADSP ALS share a unified sensor SMMU owner without resource conflicts.

### Completion criteria {#display-completion}

- Desktop, rotation, landscape Liquid Glass, brightness, and ALS operate cleanly with zero flicker or DPU timeouts.

### Current limits {#display-limits}

- Physical display refresh reaches \~90-92 fps sustained \(peaks 110.5 fps\); strict 120.0 fps lock across all four target UI scenes is not yet achieved.

### Next action {#display-next_action}

- Investigate CARenderServer swapchain retirement pacing \(dpuw bubble\) to reach full 120 Hz lock.

### Evidence {#display-evidence}

- `source`: [SM8850 IOMFB and DPU direct scanout integration.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/LegacyDisplayProbe.cpp)
- `device`: [Verified DPU DIRECT 120.2 Hz PLL zero-copy scanout, landscape rotation, backlight, and ALS.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## Input {#input}

`device-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Xiaomi 17 Ultra touch controller over Qualcomm GENI SPI and physical volume/power buttons via SPMI/TLMM.

### Configuration {#input-configuration}

- offline-hid-input=1, offline-hid-home=1, sheng-touch-hid=1, nezha-input=1, nezha-touch=15, nezha-volup-home=0 \(default on iOS 27\).
- Dedicated NativeNezhaButtons \(Consumer Control 0x0c/0x01, 31-byte descriptor, 1-byte reportID=0\) attached directly to in-kernel IOHIDEventDriver.

### Procedure {#input-procedure}

- Build nezha27-input and verify multi-touch tracking, gesture navigation, physical volume up/down HUD &amp; audio volume control, and power key events in iOS 27.

### Development findings {#input-findings}

- Coalescing same-contact motion while preserving down/up transitions keeps touch latency low and stable.
- Splitting physical buttons into a dedicated NativeNezhaButtons : NativeHidInput service with matchPropertyTable\(\) returning false prevents DriverKit AppleUserHIDEventDriver::Close\(\) from clearing the interrupt callback.
- Using pure 1-byte reportID=0 Consumer Control reports, boot stuck-key release gating, and FIFO key-edge draining makes physical volume up/down and system volume control work reliably with zero touch regression.

### Completion criteria {#input-completion}

- Multi-touch gestures, typing, scrolling, physical volume up/down audio adjustment, and power button input work reliably on hardware.

### Current limits {#input-limits}

- Hardware mute/action switch is not present on Xiaomi 17 Ultra; volup\_home=1 remains opt-in for legacy iPadOS 17 Hello screen navigation.

### Next action {#input-next_action}

- Keep Consumer Control HID descriptor and touch digitizer separation validated across future iOS builds.

### Evidence {#input-evidence}

- `source`: [Dedicated NativeNezhaButtons Consumer Control \(0x0c/0x01\) in-kernel IOHIDEventDriver + touch HID driver.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/nezha27-input/NativeHidInput.cpp)
- `device`: [Verified physical volume up/down, system volume HUD, audio volume adjustment, and zero touch regression on hardware.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-volkeys27-002 / loader023)</code>. Revision: `65eb4b415b9f6503178b63f71970783a7eb8eca9`.

## GPU {#gpu}

`device-verified`

Components: `AdrenoFirmware`, `AdrenoPM4`.

### Hardware and dependencies {#gpu-inputs}

- Qualcomm Adreno 840 \(Gen8, SM8850\), local gen80200 SQE/GMU/ZAP firmware \(proprietary-files.txt\), and Pure-Native Metal V2 frontend.

### Configuration {#gpu-configuration}

- nezha-gpu-metal=1, sheng-gpu-addon=1; Pure-Native Metal V2 \(AIR -&gt; NIR -&gt; IR3 -&gt; Gen8 PM4, zero Turnip/Vulkan/MoltenVK\); GPU IRQ INTID 332; Adreno 840 HWCG + 160 MHz idle DCVS floor.

### Procedure {#gpu-procedure}

- Build Adreno840 KMD \(scripts/build-adreno840.py\) and NativeMetalA840 UMD \(drivers/NativeMetalA840/\).
- Verify Metal selftest, Photos/Camera YCbCr rendering, Safari WebGL 2.0, Weather app shaders, and extended GPU soak stability.

### Development findings {#gpu-findings}

- Pure-Native Metal V2 runs natively on arm64e with true PAC, zero Turnip, zero glass flicker, and ARM64 NEON YCbCr-&gt;RGBA8 true colors.
- TILE6\_3 depth/stencil mipmap pyramids, XR10 fallback, air.amplification\_id, indirect argument buffer encoding, and PredicatedOff Cmp fixes eliminate Weather app crashes and render interactive Air Quality maps.
- Removing the fixed 578 MHz ceiling and balancing battery thermal hysteresis eliminates gpu\_tcap95 throttle collapses.
- Enabling Adreno 840 HWCG \(p2s=0x3, rbbm=0x1, gbif\_cx=0x20023000\) and 160 MHz idle DCVS lowers idle GPU frequency to 162-167 MHz with zero GPU resets.
- Adding unlimited NmAirFunctionDesc.full\_name string pool + iOS super-XPC DAG fallback fixes CoreImage 469-913 char AutoLoop stitched kernel truncation and eliminates Photos Live Photo Loop green screen.

### Completion criteria {#gpu-completion}

- Hardware-accelerated Metal desktop, Safari WebGL 2.0, Camera Metal ISP, games, and Weather run stably with zero GPU hangs.

### Current limits {#gpu-limits}

- Four-scene 120 Hz physical frame-lock acceptance is not yet met; Weather inline Air Quality map preview card remains deferred.

### Next action {#gpu-next_action}

- Continue optimizing Metal command encoding and presentation scheduling toward 120 Hz four-scene acceptance.

### Evidence {#gpu-evidence}

- `source`: [Pure-Native Metal V2 userspace driver for Adreno 840.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/drivers/NativeMetalA840/objc/NativeAdrenoMetalV2/NativeAdrenoMetalV2.mm)
- `device`: [Verified Adreno 840 Pure-Native Metal V2, zero Turnip, 2706/2706 jobs retired, Weather/AQI map, normal true-color Photos, and Photos Live Photo AutoLoop with zero green screen.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-heic-enc-005)</code>. Revision: `0f6a0400b76c518aece3ad88c1800bc97ca36feb`.

## Network {#network}

`device-verified`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7860 \(Peach HW2.0\) Wi-Fi 7 over PCIe and local vendor firmware \(tmel\_peach\_20.elf, amss.bin, m3.bin, board-2.bin\).

### Configuration {#network-configuration}

- Linux v7.0.14 ath12k + mac80211 + cfg80211 + mhi + qrtr + qmi integrated in package/NezhaAth12k/ with wpa\_supplicant 2.12, adaptive idle poll \(1 -&gt; 8 ms\), and 802.11 dynamic STA PS \(100 ms\).
- Non-China SKU ADT region-info \(ZP/A, green-tea=0\) plus drivers/NezhaNetHeal/NezhaNetHeal.h resolve CommCenter per-app Wi-Fi/Cellular auto-deny deadlocks on newly installed apps.

### Procedure {#network-procedure}

- Build nezha27-wifi via scripts/build-nezha27-wifi.py and stage WCN7860 firmware locally.
- Connect to 2.4/5 GHz 160 MHz Wi-Fi 7 AP and measure sustained TCP throughput and error counters.

### Development findings {#network-findings}

- Fixing 5 GHz regulatory freq\_range clobber and 5785 MHz STA TWT/preamble/txpower parameters resolved first-beacon TX stalls.
- Achieved 2882.3 Mbps 802.11be MCS 13 PHY with 827.5 Mbps sustained upload and 439.3 Mbps download, zero FW/TQM errors, and zero stalls.
- Adaptive idle polling \(8 ms\) and firmware 802.11 STA PS \(ps=1/100ms\) cut idle Wi-Fi worker CPU time in half with zero link regression.
- Switching ADT region-info from CH/A to ZP/A and running NezhaNetHeal kCUPolicySet\(0,0\) cleared all stale CommCenter WiFiBehavior=1 denies \(62/62 apps allowed\) while keeping Dynamic Island CacheExtra intact.

### Completion criteria {#network-completion}

- Dual-band 2.4/5 GHz 160 MHz Wi-Fi 7 connects reliably and sustains high throughput across long sessions.

### Current limits {#network-limits}

- 6 GHz operation depends on local regulatory rules in board-2.bin.

### Next action {#network-next_action}

- Track upstream Ath12kWifi improvements and keep WCN7860 SMMU bank reservations isolated.

### Evidence {#network-evidence}

- `source`: [WCN7860 Peach HW2.0 Wi-Fi 7 XNU network interface driver.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/NezhaAth12k/WifiNet.cpp)
- `device`: [Verified WIFI7\_OK at 2882.3 Mbps PHY \(827.5 up / 439.3 down Mbps\), STA PS 100 ms, and NezhaNetHeal 62/62 app network access restored.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-net-unblock-002)</code>. Revision: `fef61822eb6f192e4f0552d16d024ea9c2ed1308`.

## cellular {#cellular}

`device-verified`

Components: `QcomBaseband`.

### Hardware and dependencies {#cellular-inputs}

- SM8850 internal modem \(SDX80/MSS\), stock modem firmware, GLINK/QRTR/QMI transport, and IPA data path.

### Configuration {#cellular-configuration}

- package/baseband27/ bridges CommCenter/AppleBaseband to Qualcomm QRTR/QMI and IPA raw-IP interfaces.

### Procedure {#cellular-procedure}

- Build nezha27-baseband and verify dual-SIM detection, network registration, bidirectional VoLTE calls, SMS, and cellular data.

### Development findings {#cellular-findings}

- Dual-SIM registration, bidirectional VoLTE voice, SMS, and cellular web data operate natively on hardware.

### Completion criteria {#cellular-completion}

- Dual-SIM voice, SMS, and cellular data operate reliably alongside Wi-Fi 7 and AudioReach.

### Current limits {#cellular-limits}

- Modem firmware and EFS/NV remain strictly on-device and are never stored in Git.

### Next action {#cellular-next_action}

- Maintain baseband stability across OS updates and modem reset scenarios.

### Evidence {#cellular-evidence}

- `source`: [SM8850 dual-SIM baseband bridge.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/baseband27/bridge/NbSim.h)
- `device`: [Verified dual-SIM cellular data, SMS, and bidirectional VoLTE voice.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## Audio {#audio}

`device-verified`

Components: `NativeIOA2Audio`.

### Hardware and dependencies {#audio-inputs}

- SM8850 ADSP AudioReach DSP, TAS smart amplifiers, speaker/earpiece/microphone paths, and local ACDB calibrations.

### Configuration {#audio-configuration}

- na=3, na-mic-ready=1; IOAudio2Family prelinked root with AudioReach/SPF playback and microphone PCM routing.

### Procedure {#audio-procedure}

- Build nezha27-audio and verify speaker playback, earpiece voice routing, and real PCM microphone capture.

### Development findings {#audio-findings}

- Unified ADSP ownership cleanly arbitrates audio playback, voice calls, microphone capture, and ALS/sensor clients.
- AudioEngine silent fast-path \(slot\_zero\_clean\) and 8 ms idle backoff cut nezha-audio27 idle CPU time by 31% at \~550 MHz \(66% cumulative\) with zero audio glitches.

### Completion criteria {#audio-completion}

- Speaker, earpiece, and microphone PCM audio paths operate reliably in media and VoLTE calls.

### Current limits {#audio-limits}

- Proprietary vendor ACDB calibration files remain local inputs and are not committed.

### Next action {#audio-next_action}

- Continue tuning speaker/earpiece gain curves and headset transitions.

### Evidence {#audio-evidence}

- `source`: [AudioDSPGraph playback configuration for nezha.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/audio27/tunings/nezha_playback.dspg)
- `device`: [Verified speaker, earpiece, microphone PCM capture, and VoLTE audio.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- SM8850 PMIC/ADC over SPMI arbiter v8 \(soc/kits/Sm8850SpmiV8/\) and SC8585 4:1 fast-charge IC.

### Configuration {#power-configuration}

- nezha-power=12, nezha-power-adc=4; battery telemetry, SC8585 fast charge, and IOMFB screen-state power notifications.

### Procedure {#power-procedure}

- Build nezha27-power and verify real-time battery SOC/voltage/current/temperature reporting and SC8585 fast charging.

### Development findings {#power-findings}

- Battery centi-degree telemetry directly drives the thermal ladder, preventing premature GPU soft-cap throttling.
- NezhaBatteryPublishPolicy deduplicates unchanged IOPMPowerSource publishes on a 10 s cadence, cutting idle notification churn.
- Combined thermal-opt-003 CPU/GPU/Wi-Fi/Sensor/Audio/Power idle optimizations reduced tail-minute median idle draw to -90 mA \(0.36 W, min -64 mA; -82.3% vs -509 mA baseline\).
- Private symbol prefixes isolate power helpers from other Qualcomm platform drivers.

### Completion criteria {#power-completion}

- Accurate battery telemetry, thermal protection, and SC8585 fast charging operate safely on hardware.

### Current limits {#power-limits}

- Deep system suspend-to-RAM is not yet implemented.

### Next action {#power-next_action}

- Evaluate lower-power idle states when screen-off standby is enabled.

### Evidence {#power-evidence}

- `source`: [SM8850 PMIC/ADC/SPMIv8 and SC8585 fast-charge runtime.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/power27/platform/NezhaPowerRuntime.cpp)
- `device`: [Verified battery telemetry, 10 s IOPMPowerSource dedup, SC8585 fast charge, and -90 mA \(0.36 W\) idle power.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-thermal-opt-003)</code>. Revision: `fef61822eb6f192e4f0552d16d024ea9c2ed1308`.

## bluetooth {#bluetooth}

`device-verified`

Components: `QcaBluetooth`.

### Hardware and dependencies {#bluetooth-inputs}

- Qualcomm WCN7860 Bluetooth controller over GENI UART \(3.2 Mbps\) and local vendor rampatch/NVM firmware.

### Configuration {#bluetooth-configuration}

- dts/nezha.dts bluetooth node with transport-speed = 3200000; package/bluetooth27/ and components/QcaBluetooth/.

### Procedure {#bluetooth-procedure}

- Build nezha27-bluetooth, stage local WCN7860 BT firmware, and verify controller init and scanning in iOS 27.

### Development findings {#bluetooth-findings}

- GENI UART transport initializes cleanly alongside WCN7860 Wi-Fi 7.

### Completion criteria {#bluetooth-completion}

- Bluetooth controller initializes and integrates with the native iOS Bluetooth stack.

### Current limits {#bluetooth-limits}

- Vendor rampatch/NVM binaries must be extracted from the owner's device.

### Next action {#bluetooth-next_action}

- Expand Bluetooth audio and peripheral compatibility testing.

### Evidence {#bluetooth-evidence}

- `source`: [Qualcomm GENI UART Bluetooth core driver.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/components/QcaBluetooth/src/qbt_core.c)
- `device`: [Verified WCN7860 Bluetooth bring-up on hardware.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## video {#video}

`device-verified`

Components: `QcomIris`.

### Hardware and dependencies {#video-inputs}

- Qualcomm SM8850 Iris VPU 4.0 hardware video codec and local vpu40\_p4.mbn firmware.

### Configuration {#video-configuration}

- nv=1; kernel driver in package/iris\_vpu4/ \(mounting /System/Library/VideoDecoders and /System/Library/VideoEncoders\) and VideoToolbox userspace plugins in drivers/IrisVideoDecoders/ \(AVD/HEVCH8 + H264H7.videoencoder\).

### Procedure {#video-procedure}

- Build nezha27-iris-vpu and IrisVideoDecoders; run 7/7 boot silicon selftest, hardware video playback, and HEVC screen recording.

### Development findings {#video-findings}

- Iris VPU 4.0 passes 7/7 hardware decode/encode selftests on boot with VTPV GPU-&gt;VPU fence synchronization and true-color NEON NV12-&gt;BGRA output.
- Keeping PORT\_RAW outSlots replenished during HFI drain until FW\_LAST fixes Live Photo Loop \#2 decode stalls \(verified 435/435 and 1320+ continuous frames\); unconditional enc\_in dcache flush + H264H7.videoencoder fixes WeChat HEIC saving and real-pixel AutoLoop HEVC encoding \(44-116 KB IDR frames\).

### Completion criteria {#video-completion}

- Hardware H.264/HEVC decoding and hardware HEVC screen-recording encoding work on hardware.

### Current limits {#video-limits}

- vpu40\_p4.mbn firmware is proprietary and must be extracted locally.

### Next action {#video-next_action}

- Continue optimizing high-bitrate HEVC encode and decode latency.

### Evidence {#video-evidence}

- `source`: [SM8850 Iris VPU 4.0 native kernel driver.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/iris_vpu4/NezhaIrisVpu4NativeCore.cpp)
- `device`: [Verified Iris VPU 4.0 7/7 selftest, multi-round Live Photo Loop decode \(435/435, zero stall\), real-pixel HEVC encode \(nzY=256/nzUV=128, 44-116 KB\), and WeChat HEIC image saving via H264H7.videoencoder.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-heic-enc-005)</code>. Revision: `2fdf11c388ea89277cb8199115b3f518ce663d81`.

## camera {#camera}

`device-verified`

### Hardware and dependencies {#camera-inputs}

- SM8850 CSID/IFE/CCI camera subsystem, OVX10500U \(1x\), JN5 \(0.6x\), HPE \(3.2x\), OV50M \(front\), AK7316 &amp; SEM1218S VCM, PMH0101 LED flash.

### Configuration {#camera-configuration}

- nezha-camera=6; V64 triple-rear + front camera profile with Metal Compute ISP \(drivers/NezhaCamera27/userland/NezhaIsp.metal\).

### Procedure {#camera-procedure}

- Build nezha27-camera-core and NezhaCamera27 userspace plugin; test 0.6x/1x/3.2x rear switching, front camera, autofocus, photo capture, flash, torch dimming, and QR scanning.

### Development findings {#camera-findings}

- Metal Compute ISP compiles 4/4 shaders cleanly through NativeMetalA840 with zero CPU fallback.
- Warm standby sensor retention cuts rear lens drain-to-first-frame medians to 108 ms \(0.6x\), 145 ms \(1x\), and 118 ms \(3.2x\).
- PMH0101 supports synchronized photo flash and 10-step torch dimming from Control Center and Lock Screen.

### Completion criteria {#camera-completion}

- All four cameras, autofocus, optical zoom stops, photo capture, QR scanning, flash, and torch work on hardware.

### Current limits {#camera-limits}

- Continuous seamless dual-stream lens transition without brief handoff pause is not yet enabled.

### Next action {#camera-next_action}

- Improve seamless optical transition latency and video recording pipelines.

### Evidence {#camera-evidence}

- `source`: [Metal Compute ISP shaders for Xiaomi 17 Ultra cameras.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/drivers/NezhaCamera27/userland/NezhaIsp.metal)
- `device`: [Verified Camera 186 rear triple lenses, front preview, autofocus, flash, 10-step torch, and zero CPU ISP fallback.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `05f9b9caa3497c901e01982ea77b83d70d5f3e24`.

## sensors {#sensors}

`device-verified`

### Hardware and dependencies {#sensors-inputs}

- LSM6DSV IMU \(accelerometer/gyroscope\) and TCS3760 proximity sensor over Qualcomm SSC/ADSP.

### Configuration {#sensors-configuration}

- ns=1; CoreMotion accelerometer/gyroscope/gravity + proximity + orientation HID enabled; diagnostic sensor app launches manually only.

### Procedure {#sensors-procedure}

- Build nezha27-sensors and verify auto-rotation, CoreMotion samples, and proximity events on hardware.

### Development findings {#sensors-findings}

- Automatic screen rotation, CoreMotion data, and proximity sensing work without conflicting with audio or ALS ADSP clients.
- Idle 5 Hz cadence scaling and 50 ms Gyro FIFO batching in QcomSscMotion/NezhaSensorHid reduce ADSP wakeups while keeping active CoreMotion responsive.

### Completion criteria {#sensors-completion}

- Accel, gyro, gravity, orientation HID, and proximity work reliably on hardware.

### Current limits {#sensors-limits}

- Diagnostic sensor UI stays manual-launch only on mainline packages.

### Next action {#sensors-next_action}

- Keep SSC sensor stream budgets balanced with audio and ALS.

### Evidence {#sensors-evidence}

- `source`: [SM8850 LSM6DSV and TCS3760 kernel build recipe.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/scripts/build-nezha27-sensors.py)
- `device`: [Verified LSM6DSV CoreMotion, orientation auto-rotation, and TCS3760 proximity.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## haptics {#haptics}

`device-verified`

### Hardware and dependencies {#haptics-inputs}

- Qualcomm HAP530 haptic actuator controller over SPMI arbiter v8.

### Configuration {#haptics-configuration}

- nezha-haptics=3, nezha-haptics-ios=2; CoreHaptics bridge and NezhaHapticsApp.m companion test app.

### Procedure {#haptics-procedure}

- Build nezha27-haptics and verify system tactile feedback and CoreHaptics waveforms on hardware.

### Development findings {#haptics-findings}

- Shared SM8850 SPMI v8 bus ownership enables safe concurrent HAP530 haptics and PMIC power transactions.

### Completion criteria {#haptics-completion}

- System and CoreHaptics tactile feedback operate reliably on hardware.

### Current limits {#haptics-limits}

- Waveform calibration stays tuned for Xiaomi 17 Ultra's linear resonant actuator.

### Next action {#haptics-next_action}

- Refine transient waveform tuning across system UI events.

### Evidence {#haptics-evidence}

- `source`: [CoreHaptics test app and HAP530 integration.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/haptics27/userland/NezhaHapticsApp.m)
- `device`: [Verified HAP530 system and CoreHaptics feedback on hardware.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## gnss {#gnss}

`device-verified`

### Hardware and dependencies {#gnss-inputs}

- SM8850 QMI LOC GNSS engine and NezhaLocation companion integration.

### Configuration {#gnss-configuration}

- Kernel QMI LOC transport in package/gnss27/ paired with drivers/NezhaLocation/.

### Procedure {#gnss-procedure}

- Verify GNSS fix acquisition and CoreLocation updates on hardware.

### Development findings {#gnss-findings}

- QMI LOC shares QRTR cleanly with baseband and modem subsystems.

### Completion criteria {#gnss-completion}

- GNSS satellite fixes are delivered to iOS location services.

### Current limits {#gnss-limits}

- Indoor reception depends on signal environment and AGPS assistance availability.

### Next action {#gnss-next_action}

- Verify continuous background navigation stability.

### Evidence {#gnss-evidence}

- `source`: [GNSS / CoreLocation companion source.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/drivers/NezhaLocation/NezhaLocation.m)
- `device`: [Verified GNSS052 QMI LOC fixes on hardware.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

## dynamic-island {#dynamic-island}

`device-verified`

### Hardware and dependencies {#dynamic-island-inputs}

- iPhone 18 Pro Max ADT identity \(iPhone19,3 / 2868 / 3x / 62 pt corners\), Dynamic Island userspace shim, and LaunchServices .csstore persistence guard.

### Configuration {#dynamic-island-configuration}

- drivers/NezhaIsland27/NezhaIsland27.m enables DeviceSupportsDynamicIsland, dynamic SBSystemApertureWindow sizing, landscape/fullscreen auto-hide, and capture exclusion \(0x12\).
- drivers/NezhaCameraLS27/NezhaCameraLSRegistration.m preserves .csstore and IconsCache across reboots and fixes bindfs union-mount volID for built-in .app/ widget plugins.

### Procedure {#dynamic-island-procedure}

- Build NezhaIsland27 and NezhaCameraLS27 and verify Dynamic Island expansion, landscape hide, capture exclusion, Home Screen widgets, and Settings icon loading.

### Development findings {#dynamic-island-findings}

- SBSystemApertureWindow expands dynamically for Music/Timer/Live Activities and hides automatically in landscape games/videos and screen captures.
- Normalizing bindfs union-mount volID in LaunchServices reduces broken built-in .app/ plugins from 301 to 0, restoring Home Screen widgets and achieving 0 Store Unit not found / 0 Metal icon re-renders.
- NezhaNetHeal preserves Dynamic Island MobileGestalt CacheExtra keys \(DeviceSupportsDynamicIsland, ArtworkDeviceSubType=2868\) automatically when refreshing CH/A -&gt; ZP/A region identity.

### Completion criteria {#dynamic-island-completion}

- Dynamic Island, Home Screen widgets, and persistent icon cache all pass live hardware verification.

### Current limits {#dynamic-island-limits}

- NezhaIsland27 MobileGestalt cache write requires a privileged root helper with MobileGestaltCache entitlement.

### Next action {#dynamic-island-next_action}

- Keep LaunchServices and Dynamic Island offsets verified across future iOS builds.

### Evidence {#dynamic-island-evidence}

- `source`: [Zero-UIKit-dependency Dynamic Island userspace implementation.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/drivers/NezhaIsland27/NezhaIsland27.m)
- `device`: [Verified Dynamic Island dynamic expansion, landscape auto-hide, capture exclusion, and 0-miss LaunchServices/widgets.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `5756e80802e4ef1ab1934540150e4cbead38a102`.

## Image assembly {#packaging}

`device-verified`

### Hardware and dependencies {#packaging-inputs}

- UniXNU Format 2 build framework, local Apple 24A446/21H461 IPSW inputs, and local Xiaomi 17 Ultra vendor firmware.

### Configuration {#packaging-configuration}

- scripts/package.sh and .github/workflows/package.yml provide standard Format 2 packaging entrypoints; payload size 176 MiB \(iOS 27\) / 152 MiB \(iPadOS 17\).

### Procedure {#packaging-procedure}

- Run scripts/package.sh --os 27 --unixnu ../UniXNU --check-only to verify resolution and porting-record compliance.
- Run scripts/package.sh --os 27 --unixnu ../UniXNU with local IPSW and firmware staged to produce kernel.macho, payload.img, and boot.img.

### Development findings {#packaging-findings}

- Unified single payload format supports both temporary fastboot boot \(embedded payload\) and optional inactive boot\_b verified pinned loading.

### Completion criteria {#packaging-completion}

- Clean Format 2 packaging produces verified bootable images without committing Apple or vendor binaries.

### Current limits {#packaging-limits}

- GitHub Actions package.yml requires self-supplied local/private IPSW and device firmware inputs.

### Next action {#packaging-next_action}

- Maintain scripts/package.sh compatibility with upstream UniXNU CLI updates.

### Evidence {#packaging-evidence}

- `source`: [Standard Format 2 board packaging script.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/scripts/package.sh)
- `device`: [Verified unified 176 MiB payload and 12.59 MiB loader022 pair on hardware.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `2534dc622bd032237c6300d10372a2f091915a8b`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Qualcomm DWC3 USB debug transport \(QcomXnuUsbDebug\), framebuffer boot-progress console, and panic\_screen.

### Configuration {#diagnostics-configuration}

- qcom-usb-debug=1, qcom-usb-ctl=1, nezha-usb-reboot=1, boot-progress=2, nezha-reboot-after=0, nezha-panic-reset=0.

### Procedure {#diagnostics-procedure}

- Capture USB serial diagnostics over QcomXnuUsbDebug during boot and issue a single normal XNU USB shutdown to return cleanly to Android.

### Development findings {#diagnostics-findings}

- QcomXnuUsbDebug delivers gap-free multi-megabyte serial logs and reliable session-validated single normal XNU shutdown \(\~24-46 s back to Android\).

### Completion criteria {#diagnostics-completion}

- Gap-free USB logging and clean normal return to Android work consistently on hardware.

### Current limits {#diagnostics-limits}

- USB debug transport uses board-adapted QcomXnuUsbDebug included under drivers/QcomXnuUsbDebug/.

### Next action {#diagnostics-next_action}

- Evaluate migrating USB debug/control onto upstream QcomDwc3 where appropriate.

### Evidence {#diagnostics-evidence}

- `source`: [Session-validated normal XNU USB shutdown and control bridge.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/package/Nezha27UsbControl.c)
- `device`: [Verified gap-free 3.58 MiB USB serial capture and 26.3 s clean normal return to Android.](https://github.com/ht94911/UniXNU-nezha/blob/4e5890212921a0dfe1f1871aa07381d0a7a54f75/docs/HARDWARE-VERIFICATION.md)
  Command: <code>fastboot boot boot-final.img (ios27-main-widgets27-005)</code>. Revision: `f46b890c4d3e1d8d62fa38606030d900b834d6b2`.

</div>
