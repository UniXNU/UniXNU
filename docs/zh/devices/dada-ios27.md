# Xiaomi 15 \(dada, SM8750\) iOS 27.0.1 arm64e bring-up

[AizawaHikaru233/UniXNU-dada-ios27](https://github.com/AizawaHikaru233/UniXNU-dada-ios27)

<div v-pre>

Xiaomi 15 \(dada, Qualcomm SM8750\) iOS 27.0.1 \(24A446, V57AP\) arm64e port with 4 KiB kernel pages and 16 KiB userland VM, UFS verified root, Oryon DVFS and memory tuning, DPU 12.0 display, Adreno 830 TurnipMetal, Iris VPU 3.5 VideoToolbox, OVX9100 rear camera, WCN7860 Wi-Fi, X80 baseband, ADSP charger, and working-tree audio bring-up.

源记录: [porting.toml](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/porting.toml), `f0525237fdbde5cc443128dba768214281fc3fff`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `implemented` |
| [显示](#display) | `implemented` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [video](#video) | `implemented` |
| [camera](#camera) | `implemented` |
| [cellular](#cellular) | `implemented` |
| [网络](#network) | `implemented` |
| [音频](#audio) | `implemented` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `SoftwareAES`, `AppleKeyStoreState`.

### 硬件与依赖 {#configuration-inputs}

- Qualcomm SM8750 SoC profile in soc/sm8750.
- iOS 27.0.1 \(24A446\) V57AP \(iPhone18,3\) donor OS profile in os-profiles/ios-27.0.1-24A446-v57ap.
- Upstream UniXNU components SoftwareAES, AppleKeyStoreState, and NativeIOA2Audio.

### 配置 {#configuration-configuration}

- board.toml uses schema\_version = 2 with board.name = "dada-ios27", soc = "SM8750", os\_profile = "ios-27.0.1-24A446-v57ap".
- 4 KiB CPU pages \(page\_size = 4096, CONFIG\_XNU\_ARM64\_16K\_PAGES=n, CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE=y\) with 16 KiB userland VM patches in the XNU series.
- SoftwareAES is embedded through scripts/build-dada-legacy-display-27.py; NativeIOA2Audio is built through build-native-ioa2-audio.py --abi ios27-24A446-v57ap and scripts/build-dada-audio-27.py.

### 操作步骤 {#configuration-procedure}

- Copy local.toml.example to local.toml and configure the local sm8750 SoC path.
- Run ./unixnu defconfig dada\_ios27\_defconfig -D ../UniXNU-dada-ios27 and ./unixnu status --json -D ../UniXNU-dada-ios27 from UniXNU.

### 开发经验 {#configuration-findings}

- All 12 direct components in board.toml resolve against UniXNU/components.toml, pulling VirtioMmioBlock transitively from RamBlock.
- feeds.toml pins sm8750 to AizawaHikaru233/UniXNU-sm8750-common at da9bf12b690f1a360900b02fea7f18893c7a7137. The checked-in soc/sm8750 tree is selected through the ignored local.toml override.

### 完成条件 {#configuration-completion}

- All source pins resolve cleanly without local-only overrides.
- os-profiles/ios-27.0.1-24A446-v57ap and soc/sm8750 are either upstreamed or pinned to reviewed Git commits.

### 当前范围 {#configuration-limits}

- Standard scripts/package.sh and .github/workflows/package.yml are not present yet.
- Status is marked implemented pending commit-pinned public host and device verification logs.

### 下一步 {#configuration-next_action}

- Adopt the standard packaging script and workflow and attach reproducible host and device check logs.

### 证据 {#configuration-evidence}

- `source`: [Format 2 board configuration declares dada-ios27, SM8750, ios-27.0.1-24A446-v57ap, and 12 catalog components.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/board.toml)
- `source`: [4 KiB arm64e kernel defconfig with SourceStorage, board archives, and persistent Data configuration.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/configs/dada_ios27_defconfig)

## 固件与启动 {#firmware}

`implemented`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- UEFI firmware checkout \(uefi-dada\) providing Platforms/Xiaomi/dadaPkg/dada.dsc.
- Stock Xiaomi 15 \(dada\) Adreno 830 firmware files \(gen80000\_gmu.bin, gen80000\_sqe.fw, gen80000\_aqe.fw, gen80000\_zap.mbn\) placed in .cache/firmware \(or UNIXNU\_FIRMWARE\_DIR\).

### 配置 {#firmware-configuration}

- board.toml \[firmware\] sets config = "dada", dsc = "Platforms/Xiaomi/dadaPkg/dada.dsc", fd = "Build/dadaPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd".
- board.toml \[payload\] sets loader = "firmware", volume = "DADA27ESP", size\_mib = 224.

### 操作步骤 {#firmware-procedure}

- Build firmware with uefi-dada and DarwinBoot.
- Record proprietary vendor firmware SHA-256 hashes in proprietary-files.txt and stage binaries under .cache/firmware.

### 开发经验 {#firmware-findings}

- Proprietary Adreno 830 firmware files have been removed from the repository and Git history; builders read them from .cache/firmware \(or UNIXNU\_FIRMWARE\_DIR\).
- proprietary-files.txt documents the four firmware hashes from vendor\_a/firmware\_mnt.

### 完成条件 {#firmware-completion}

- Proprietary binaries are removed from the repository and Git history; builders read them from .cache/firmware.
- Firmware volume boots into UniXNU via DarwinBoot and hands off memory and GOP framebuffer cleanly.

### 当前范围 {#firmware-limits}

- uefi-dada repository URL/commit is not yet pinned in this repository.

### 下一步 {#firmware-next_action}

- Pin uefi-dada once its repository is published and attach commit-pinned firmware build logs.

### 证据 {#firmware-evidence}

- `source`: [Lists the four stock Adreno 830 firmware files, byte sizes, and SHA-256 pins.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/proprietary-files.txt)

## CPU 与中断 {#cpu}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- Qualcomm SM8750 Oryon 6E+2P topology, MPIDR affinities, GICv3, architectural timer, and PSCI method in dts/dada.dts and soc/sm8750.
- RPMh clock, voltage, and BCM interface for CPU frequency scaling.
- XNU scheduler and PMAP interfaces used by the board CPU patches.

### 配置 {#cpu-configuration}

- CONFIG\_XNU\_ARM\_DT\_PLATFORM=y, CONFIG\_XNU\_ARMCPU=y, CONFIG\_XNU\_NATIVE\_ARCH\_TIMER=y, CONFIG\_XNU\_NATIVE\_PAN=y.
- Kernel boot-args include dadacpu=2 and dadacpumax=4400.
- The board XNU series includes Prime-first idle scheduling, CPU family aliases, DEVELOPMENT hotpath strip, and 16-bit ASID patches.

### 操作步骤 {#cpu-procedure}

- Assemble the device tree from dts/dada.dts with soc/sm8750/dts includes.
- Build ArmDTPlatform and ArmCpu archives and link DadaCpuFreq and QcomRpmh objects into the kernel.
- Apply the board XNU patch series in patches/xnu/series.

### 开发经验 {#cpu-findings}

- DadaCpuFreq.cpp implements a 15 ms five-tier Oryon 6E+2P governor with touch boost, a 160 ms Race-to-Idle launch boost, dynamic DDR and LLCC BCM scaling, and asymmetric MC hold hysteresis.
- Prime-first scheduling routes foreground and background work across cpu0..5 and cpu6..7 and removes the medium-to-Prime promotion timeslice block; SM8750 PSCI C4 retention is enabled.
- The 16-bit ASID patch enables hardware 16-bit ASIDs, and the thermal-aware CPU floor raises CPU minimum frequency when GPU saturation reaches 85 percent.
- 4 KiB page tables are used \(CONFIG\_XNU\_ARM64\_16K\_PAGES=n\).

### 完成条件 {#cpu-completion}

- All enabled CPUs boot reliably, handle timers and IPIs, and apply documented DVFS and thermal limits.

### 当前范围 {#cpu-limits}

- No public commit-pinned device log attached for host-verified or device-verified promotion.

### 下一步 {#cpu-next_action}

- Capture and attach a reproducible CPU, timer, scheduler, and DVFS verification log pinned to a full commit.

### 证据 {#cpu-evidence}

- `source`: [Implements SM8750 CPU frequency control, launch boost, thermal aware CPU floor, and dynamic DDR BCM votes.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/DadaCpuFreq.cpp)

## 内存与 DMA {#memory}

`implemented`

### 硬件与依赖 {#memory-inputs}

- SM8750 DRAM map, reserved-memory carveouts, and apps\_smmu geometry \(0x100000\) in dts/dada.dts.
- Bundled ArmSmmu4K kit sources under kits/ArmSmmu4K.
- XNU VM and pmap interfaces for mTHP, Range TLBI, ARM PFZ, and 16 KiB userland pages.

### 配置 {#memory-configuration}

- board.toml \[payload\] sets dram\_size = "0x180000000" and owned\_memory\_size = "0x180000000".
- Boot-args include vm\_compression\_limit=524288 and use\_contiguous\_hint=0; the mTHP boot argument defaults to dada-vm-mthp64k=3.
- 4 KiB CPU and SMMU translation with 64 KiB mTHP and ARMv8.4 Range TLBI.

### 操作步骤 {#memory-procedure}

- Compile dts/dada.dts with soc/sm8750/dts.
- Build ArmSmmu4K and verify UFS, Wi-Fi, GPU, and display SMMU stream ownership.
- Boot with the VM patch series and inspect vm\_stat or the benchmark probe for user page size coverage.

### 开发经验 {#memory-findings}

- The mTHP and Range TLBI patches add 64 KiB private anonymous zero-fill fault batching with contiguous PTE hints, free-block occupancy tracking, break-before-make splitting, and runtime ID\_AA64ISAR0.TLB detection.
- The 16 KiB userland VM series lets 64-bit user processes use native 16 KiB pages while the kernel keeps 4 KiB pages, mTHP, and Range TLBI.
- DarwinBoot window-auto with vm\_compression\_limit=524288 expands usable managed RAM to about 13.83 GiB; ARM PFZ, Inner Shareable normal memory, and SM8750 LLCC v6 slices are enabled.
- DadaVideoGlue activates LLCC slices for CPUSS, GPU, GPUHTW, MMUHWT, and WRCACHE during the synchronous late probe; the GPU SMMU copy adds 64 KiB contiguous PTEs.
- kits/ArmSmmu4K is vendored inside this repository to match the Adreno 830 LiveArena ABI.

### 完成条件 {#memory-completion}

- All DRAM carveouts and SMMU stream mappings are verified without faults under UFS, GPU, Wi-Fi, and display DMA.
- User processes can use 16 KiB pages while kernel memory management stays stable.

### 当前范围 {#memory-limits}

- ArmSmmu4K is vendored locally instead of fetched from a pinned upstream catalog revision.
- No public commit-pinned memory or GPU cache verification log is linked in porting.toml yet.

### 下一步 {#memory-next_action}

- Attach commit-pinned memory, SMMU, and LLCC verification logs and reconcile the vendored kit with the catalog revision.

### 证据 {#memory-evidence}

- `source`: [Board device tree describing SM8750 memory map and peripheral reservations.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/dts/dada.dts)
- `source`: [Bundled 4 KiB ARM SMMU driver implementation.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/kits/ArmSmmu4K/ArmSmmu4K.c)
- `source`: [GPU SMMU copy with the 64 KiB contiguous PTE hint and split-unmap handling.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/TurnipAdreno830/kernel/ArmSmmu4K/ArmSmmu4KPaged.c)
- `source`: [Activates SM8750 LLCC cache slices and starts the video driver late probe.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/DadaVideo/DadaVideoGlue.cpp)

## 存储与根卷 {#storage}

`implemented`

组件: `ShengUfs`, `VerifiedRoot`, `RamBlock`, `VirtioMmioBlock`.

### 硬件与依赖 {#storage-inputs}

- SM8750 UFS LUN 0 dedicated 128 GiB unixnu GPT partition \(4096-byte LBA\).
- iOS 27.0.1 \(24A446\) OS and SystemOS DMGs for SHNGROOT v2 .vroot verification and persistent APFS Data seed.

### 配置 {#storage-configuration}

- CONFIG\_XNU\_SOURCE\_STORAGE=y, CONFIG\_XNU\_SOURCE\_STORAGE\_TABLES="userdata", CONFIG\_XNU\_NATIVE\_RAM\_BLOCK=y.
- CONFIG\_XNU\_OWNER\_DATA\_VOLUME\_UUID="78B41A7C-461F-4260-AFCD-8D9AECE609DF".

### 操作步骤 {#storage-procedure}

- Build verified .vroot tables with scripts/prepare-fuxi-root-policies.py.
- Create persistent Data seed with scripts/prepare-fuxi-data-seed.py and assemble userdata-root-sparse.img with scripts/make-sparse-root-image.py.

### 开发经验 {#storage-findings}

- drivers/ShengUfs includes SM8750 UIC priming and DME\_HIBERNATE\_EXIT handling before initial NOP OUT.
- RamBlock pulls VirtioMmioBlock as a transitive catalog dependency in UniXNU/components.toml.

### 完成条件 {#storage-completion}

- UFS enumerates the unixnu GPT partition, mounts verified OS/SystemOS, launches launchd, and persists writes to APFS Data across reboots.

### 当前范围 {#storage-limits}

- No public commit-pinned device log linked in porting.toml yet.

### 下一步 {#storage-next_action}

- Attach commit-pinned storage, root, and persistence verification logs.

### 证据 {#storage-evidence}

- `source`: [SM8750 UFS driver source integrated into the board build.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/ShengUfs/NativeUfs.cpp)
- `source`: [SourceStorage root binding for SHNGROOT v2 userdata layout.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/SourceStorage.cpp)

## 显示 {#display}

`implemented`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- UEFI GOP framebuffer handoff and SM8750 DPU 12.0 \(MDP at 0x0ae01000, MDSS\_HW\_VERSION = 0xc0000000\).
- MIPI DSI0 panel DCS backlight and power commands \(0x51, 0x28, 0x29\).

### 配置 {#display-configuration}

- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y.
- Boot-args include dpu=2 dpu-scanout=2 vsync=120 ca-triple-buffer=1 fb-gpu=0 fb-bgra=1 fb-half=2.

### 操作步骤 {#display-procedure}

- Build libNativeLegacyDisplay via scripts/build-dada-legacy-display-27.py.
- Boot with DPU 12.0 command-mode sync and verify presentation and backlight control.

### 开发经验 {#display-findings}

- DadaDpu12Backend.cpp implements SM8750 DPU 12.0 scanout, MDSS SPI 83 hardware VBlank IRQ \(TEAR\_RD\_PTR\), TE-aligned pipelined latch, per-surface GPU fence sync, and MIPI DSI0 DCS backlight and panel power control.
- LegacyDisplayProbe.cpp supports write-combining GOP fallback and V57AP legacy display registration and late-probes the GPU, camera, video, and audio services.

### 完成条件 {#display-completion}

- 120 Hz presentation runs cleanly without tearing or flicker and DSI backlight and lock transitions succeed.

### 当前范围 {#display-limits}

- No public commit-pinned display verification log attached yet.

### 下一步 {#display-next_action}

- Attach commit-pinned DPU 12.0 scanout, VBlank interrupt, and backlight logs.

### 证据 {#display-evidence}

- `source`: [Implements SM8750 DPU 12.0 direct scanout, hardware VBlank interrupt, pipelined latch, fence sync, and DSI backlight control.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/DadaDpu12Backend.cpp)

## 输入 {#input}

`implemented`

### 硬件与依赖 {#input-inputs}

- Synaptics S3910P TouchComm \(TCM\) SPI digitizer \(native 1200x2670\).
- SM8750 PMIC hardware buttons \(hold, voldown, volup\) and V57AP IOHIDFamily ABI.

### 配置 {#input-configuration}

- board.toml \[adt.buttons\] defines button-names = \["hold", "voldown", "volup"\] and home-button-type = 2.
- Boot-args include offline-hid-input=1 offline-hid-home=1 touch-hid=1 dadatouch=1 buttons=1.

### 操作步骤 {#input-procedure}

- Build libDadaTouchHid via scripts/build-dada-touch-hid-27.py.
- Boot and confirm touch coordinate scaling and button HID events.

### 开发经验 {#input-findings}

- DadaSynapticsTouch.cpp scales native 1200x2670 contacts into NativeHidInput logical space and applies CPU touch boost.
- Adaptive idle polling backs off from 4 ms while active to 12 ms after 1 second idle and 25 ms after 10 seconds idle, reducing background touch polling.
- Working-tree changes suspend polling while the display is off and reset the S3910P after repeated SPI failures or a stuck interrupt line.
- scripts/hid-device-24A446-v57ap.json and scripts/hid-event-service-24A446-v57ap.json pin the V57AP IOHIDFamily ABI.

### 完成条件 {#input-completion}

- Multi-touch coordinates map accurately, release events arrive, and hardware buttons report expected HID events.

### 当前范围 {#input-limits}

- No public commit-pinned input verification log attached yet.

### 下一步 {#input-next_action}

- Attach commit-pinned touch and button HID verification logs and validate the working-tree wake and reset paths.

### 证据 {#input-evidence}

- `source`: [Pure-kernel Synaptics S3910P TouchComm SPI touch driver with polling backoff and boost integration.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/DadaSynapticsTouch.cpp)

## GPU {#gpu}

`implemented`

组件: `AdrenoPM4`.

### 硬件与依赖 {#gpu-inputs}

- Qualcomm Adreno 830 \(chip ID 0x44050001\) on SM8750.
- Stock gen80000 GMU, SQE, AQE, and ZAP firmware listed in proprietary-files.txt.
- External NativeMetal-Adreno830 overlay for building NativeAdrenoMetal.bundle and gpu.addon.

### 配置 {#gpu-configuration}

- board.toml archives build scripts/build-dada-turnip830.py producing build/adreno830/libAdreno830.a.
- Boot-args include pagani-gpu=1 pagani-gpu-irq=1 pagani-gpu-status=2 pagani-gpu-dcvs=1 pagani-gpu-dcvs-min=222 pagani-gpu-dcvs-max=734 gpu-addon=1.

### 操作步骤 {#gpu-procedure}

- Build libAdreno830.a with scripts/build-dada-turnip830.py during the kernel build.
- Build NativeAdrenoMetal.bundle, gpu.addon, and owner-trust.bundle via scripts/build-dada-a830-metal.py or .github/workflows/build-a830-metal.yml.

### 开发经验 {#gpu-findings}

- TurnipAdreno830 publishes AGXAccelerator with MetalPluginName=NativeAdrenoMetal and class=TurnipMetalDevice.
- The current GPU path grants the Adreno 830 Metal sandbox access, provides 3 GiB VRAM, enables LLCC GPU slices SCID 9 and 11, and tunes the A830 governor and thermal policy.
- The GPU SMMU adds 64 KiB contiguous PTE hints, the CPU thermal-aware floor reacts when GPU saturation reaches 85 percent, and Mesa ir3 MR\!47224 plus preamble load\_global and poster patches are archived under patches/turnip-metal.
- scripts/build-dada-a830-metal.py uses chashaochang/NativeMetal-Adreno830 in CI to produce the arm64e 4 KiB Metal bundle.

### 完成条件 {#gpu-completion}

- Adreno 830 GMU and SMMU initialize cleanly, TurnipMetal renders SpringBoard and apps without flicker, and proprietary firmware is loaded outside Git.

### 当前范围 {#gpu-limits}

- GPU and Metal sources are vendored in this device repository rather than separated into cataloged component repositories.
- No public commit-pinned GPU benchmark or render log is attached yet.

### 下一步 {#gpu-next_action}

- Attach commit-pinned GPU benchmark and render logs and decide whether reusable driver code should move to component repositories.

### 证据 {#gpu-evidence}

- `source`: [Publishes AGXAccelerator backed by TurnipMetalDevice and NativeAdrenoMetal.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/TurnipAdreno830/DadaTurnipPublish.cpp)
- `source`: [Builds libAdreno830.a for arm64e iOS 27 \(24A446\).](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/scripts/build-dada-turnip830.py)
- `source`: [Archives the verified Mesa ir3 MR\!47224 compiler patch for the Adreno 830 path.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/patches/turnip-metal/0061-ir3-mad32-u16-addh-cat-u32-mr47224.patch)

## video {#video}

`implemented`

### 硬件与依赖 {#video-inputs}

- Qualcomm SM8750 Iris VPU 3.5 hardware and firmware interface.
- iOS 27.0.1 \(24A446\) IOSurface and VideoToolbox paravirtualization interfaces.

### 配置 {#video-configuration}

- board.toml archives include scripts/build-dada-video-27.py; configs/dada\_ios27\_defconfig links build/dada-video/libDadaVideo.a.
- DadaVideoGlue.cpp starts the driver when boot argument sm8750-video is nonzero; VideoToolbox service publication uses sm8750-video-vt=1.

### 操作步骤 {#video-procedure}

- Build libDadaVideo.a with scripts/build-dada-video-27.py during the kernel build.
- Boot with the sm8750-video and sm8750-video-vt arguments and check DadaVideoStartOk and the VideoToolbox clients.

### 开发经验 {#video-findings}

- drivers/DadaVideo ports Sm8750Video \(Iris VPU 3.5\) and AppleVideoToolboxParavirtualizationDriver and UserClient to the iOS 27 24A446 IOSurface ABI.
- DadaVideoGlue activates SM8750 LLCC slices and loads the Sm8750Video and VideoToolbox classes through preModLoad and postModLoad during the late probe.
- The board build script produces libDadaVideo.a from Sm8750Video, VideoToolbox host, encoder host, paravirtualization, and glue sources.

### 完成条件 {#video-completion}

- Iris VPU 3.5 hardware paths and VideoToolbox clients decode and encode media on the target OS profile.

### 当前范围 {#video-limits}

- No public commit-pinned video or VideoToolbox verification log is linked in porting.toml yet.

### 下一步 {#video-next_action}

- Attach commit-pinned VideoToolbox decode and encode logs and record supported codec limits.

### 证据 {#video-evidence}

- `source`: [Starts Sm8750Video and VideoToolbox paravirtualization and activates LLCC cache slices.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/DadaVideo/DadaVideoGlue.cpp)
- `source`: [Implements the Sm8750Video Iris VPU 3.5 driver.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/DadaVideo/Sm8750Video.cpp)
- `source`: [Builds libDadaVideo.a for iOS 27.0.1 arm64e.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/scripts/build-dada-video-27.py)

## camera {#camera}

`implemented`

### 硬件与依赖 {#camera-inputs}

- OmniVision OVX9100 rear wide sensor on CCI0 master 1 with GPIO115 SDA, GPIO116 SCL, MCLK1 GPIO90, reset GPIO6, and chip ID 0x5650.
- AK7316 voice coil actuator at address 0x0c with LDOB8 3.1 V supply.
- iOS 27.0.1 \(24A446\) AppleH16CamIn RAW10 capture and ISP interfaces.

### 配置 {#camera-configuration}

- Boot argument dadacam=1 enables camera bring-up; dadacam\_keep=1 keeps the sensor powered for the next probe.
- DadaCameraIsp.c and package/h16/ provide the BGGR ISP pipeline and AppleH16CamIn bridge.
- patches/xnu/dada-cmcapture-v57-overlay.patch is included in patches/xnu/series.

### 操作步骤 {#camera-procedure}

- Build the board archive with scripts/build-dada-legacy-display-27.py and boot the target with dadacam=1.
- Exercise the rear wide sensor stream and inspect the dcam and cam2k log checkpoints.

### 开发经验 {#camera-findings}

- DadaCamera.c powers, probes, and streams the OVX9100 rear wide sensor and drives the AK7316 VAF.
- DadaCameraH16Backend.cpp, DadaCameraStream.c, and package/h16/ bridge RAW10 DMA to AppleH16CamIn with a BGGR ISP pipeline; the bring-up reached 2560x1920 at 30 fps with 5 of 5 frames in the cam2k check.
- Only the rear wide OVX9100 sensor path is implemented.

### 完成条件 {#camera-completion}

- The rear wide camera streams stable RAW10 frames through AppleH16CamIn and userspace captures images.

### 当前范围 {#camera-limits}

- Other camera sensors and complete capture validation are not implemented.
- No public commit-pinned camera log is linked in porting.toml yet.

### 下一步 {#camera-next_action}

- Attach commit-pinned camera logs and extend support to the remaining camera sensors.

### 证据 {#camera-evidence}

- `source`: [Implements OVX9100 rear wide probe, initialization, streaming, and AK7316 VAF control.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/DadaCamera.c)
- `source`: [Bridges OVX9100 RAW10 capture and the integer ISP to AppleH16CamIn.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/DadaCameraH16Backend.cpp)
- `source`: [Implements the iOS 27 AppleH16CamIn compatibility path.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/h16/FuxiAppleH16CamIn.cpp)

## cellular {#cellular}

`implemented`

### 硬件与依赖 {#cellular-inputs}

- SM8750 X80 MPSS, IPA v5.5/GSI 3.0, IPCC, GLINK, SMEM, and DSM map recorded in docs/BASEBAND-SM8750.md.
- Xiaomi 15 modem firmware partitions and iOS 27.0.1 Mav25 CommCenter interfaces.

### 配置 {#cellular-configuration}

- Kernel boot argument dada-baseband=1 enables the MPSS, dual-SIM, and CommCenter path.
- Board patch series includes dada-xpc-launchd-mount.patch to overlay /System/Library/xpc for launchd qcom-cellular.

### 操作步骤 {#cellular-procedure}

- Build libDadaBaseband via scripts/build-dada-baseband-27.py as part of the board kernel build.
- Boot with dada-baseband=1 and verify dual-SIM registration, qteels\_v01 service, and pdp\_ip0 IPv4.

### 开发经验 {#cellular-findings}

- DadaBasebandBoard.cpp, DadaQtee.cpp, DadaQteels.cpp, and DadaBasebandStorage.cpp implement SM8750 MPSS bring-up, RAM-shadowed RMTFS, QTEE Smart Transmit license bridge, and dual-SIM registration.
- The qteels worker starts after MPSS GLINK is ready, avoiding the PAS\_INIT\_IMAGE EBUSY race; qcom-cellular stages Mav25-2.10.04.Release.bbfw and publishes PDP IPv4 and DNS through SCDynamicStore.
- The shared ADSP transport boots adsp\_dtb and adsp, opens PMIC\_RTR\_ADSP\_APPS, IPCRTR, and adsp\_apps GLINK channels, and is shared with the charger and working-tree audio driver.

### 完成条件 {#cellular-completion}

- Both SIM slots register LTE, cellular data passes traffic through pdp\_ip0, and the baseband recovers across boot.

### 当前范围 {#cellular-limits}

- No public commit-pinned baseband host or device log is linked in porting.toml yet.

### 下一步 {#cellular-next_action}

- Attach commit-pinned baseband logs and record carrier and data-session coverage.

### 证据 {#cellular-evidence}

- `source`: [Documents the hardware map, firmware partition layout, and baseband integration.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/docs/BASEBAND-SM8750.md)
- `source`: [Implements SM8750 MPSS and dual-SIM board integration.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/DadaBaseband/DadaBasebandBoard.cpp)
- `source`: [Implements the QTEE Smart Transmit license bridge and QRTR qteels service.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/DadaBaseband/DadaQteels.cpp)
- `source`: [Boots ADSP firmware, hosts the shared GLINK transport, and implements the MCA charger path.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/DadaBaseband/DadaAdspCharger.cpp)

## 网络 {#network}

`implemented`

### 硬件与依赖 {#network-inputs}

- WCN7860 Wi-Fi 6 \(PCIe 17cb:110e\) with MHI/QMI/WMI and SMMU window.
- SM8750 DWC3 USB Device Mode controller \(AppleUSBXDCI and AppleUSBDeviceMux\).

### 配置 {#network-configuration}

- Boot-args include sm8750-wifi=8, usb=1, and optionally usb-hotplug=1.
- board.toml \[adt.chosen.bytes\] supplies mac-address-wifi0.

### 操作步骤 {#network-procedure}

- Build libDadaUsb.a via scripts/build-dada-usb-27.py and the Wi-Fi driver via board build scripts.
- Verify en0 scanning, WPA/WPA2-Personal association, IPv4 DHCP, and USB usbmuxd enumeration.

### 开发经验 {#network-findings}

- drivers/DadaWifi implements pure BSD en0 \(IO80211Interface\), WPA/WPA2-Personal association, IPv4 DHCP, RSSI clamping, and default MTU 1460 with SIOCSIFMTU support.
- package/DadaUsbDwc3.cpp exports dada\_usb\_is\_plugged\(\) for battery charging state reporting and gates the hot-replug watchdog behind usb-hotplug=1.

### 完成条件 {#network-completion}

- Wi-Fi associates reliably with DHCP IPv4 and sustained traffic; USB device mode enumerates usbmuxd cleanly.

### 当前范围 {#network-limits}

- Bluetooth bring-up is incomplete beyond BluetoothFirmware.c and BluetoothFirmware.h helpers; cellular is tracked in the cellular area.

### 下一步 {#network-next_action}

- Attach commit-pinned Wi-Fi and USB verification logs and complete Bluetooth bring-up if it is in scope.

### 证据 {#network-evidence}

- `source`: [WCN7860 IO80211Interface network driver with WPA/WPA2-Personal association and MTU handling.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/DadaWifi/DadaWifiNet.cpp)
- `source`: [SM8750 DWC3 USB device mode implementation.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/DadaUsbDwc3.cpp)

## 音频 {#audio}

`implemented`

组件: `NativeIOA2Audio`.

### 硬件与依赖 {#audio-inputs}

- ADSP AudioReach firmware loaded by DadaAdspCharger.cpp from modem\_a/image and the adsp\_apps GLINK channel.
- Dual Cirrus Logic CS35L43 speaker amplifiers at I2C addresses 0x40 and 0x42, I2S1 GPIO 121..124, reset GPIO107 and GPIO108, and receive switch GPIO67.
- NativeIOA2Audio component and iOS 27.0.1 IOAudio2Family ABI.

### 配置 {#audio-configuration}

- board.toml includes NativeIOA2Audio, embeds build-native-ioa2-audio.py --abi ios27-24A446-v57ap, and archives scripts/build-dada-audio-27.py.
- configs/dada\_ios27\_defconfig appends NativeIOA2Audio.late.o, libNativeIOA2Audio.a, and libDadaAudio.a to CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES.
- The driver probes when dada-audio is nonzero \(default 1\); dada-audio=0 disables it.

### 操作步骤 {#audio-procedure}

- Build the board kernel with scripts/build-dada-audio-27.py and boot the target.
- Check the dada-audio log for CS35L43 probe and AudioReach graph start, then verify stereo playback.

### 开发经验 {#audio-findings}

- DadaAudio.cpp implements the NativeIOA2Audio backend over ADSP AudioReach GPR and secondary MI2S \(48 kHz 16-bit stereo\), using a 64 KiB SMMU-mapped buffer and dual CS35L43 amplifiers.
- DadaAdspCharger.cpp exposes the shared adsp\_apps GLINK callbacks and serializes GLINK access for audio and charger traffic.
- The integration is present in the current working tree and is not yet committed or hardware-validated.

### 完成条件 {#audio-completion}

- Stereo speaker playback runs through NativeIOA2Audio with stable ADSP graphs and amplifier control.

### 当前范围 {#audio-limits}

- Working-tree implementation only; no commit or public hardware playback log yet.

### 下一步 {#audio-next_action}

- Commit the audio driver integration, validate speaker playback on hardware, and attach the log.

### 证据 {#audio-evidence}

- `source`: [Implements NativeIOA2Audio speaker backend, AudioReach GPR graphs, DMA buffer setup, and CS35L43 control.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/DadaAudio/DadaAudio.cpp)
- `source`: [Builds libDadaAudio.a for iOS 27 arm64e.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/scripts/build-dada-audio-27.py)

## 电源 {#power}

`implemented`

### 硬件与依赖 {#power-inputs}

- TI BQ27Z561 fuel gauge at I2C 0x55 on qupv3\_se5\_i2c \(TLMM GPIO 52 SDA, GPIO 53 SCL\).
- Qualcomm TSENS0..3 v2 thermal sensor controllers.
- ADSP firmware from modem\_a/image and Xiaomi MCA at address 0x800a.

### 配置 {#power-configuration}

- DadaBatteryThermal.o is linked into libNativeLegacyDisplay.late.a.
- dada\_adsp\_charger\_probe\(\) runs from dada\_baseband\_probe\(\); dada-baseband=1 gates the MPSS and CommCenter path.

### 操作步骤 {#power-procedure}

- Verify fuel gauge state-of-charge, voltage, current, and charging status on hardware alongside TSENS v2 thermal readings.
- Inspect the dada-adsp-chg log for ADSP boot, charger type negotiation, SC8585 probe, and applied current limits.

### 开发经验 {#power-findings}

- DadaBatteryThermal.cpp publishes native AppleSmartBattery \(IOPMPowerSource\) using hardware BQ27Z561 charging state and USB plug state, with TSENS0..3 v2 thermal monitoring.
- DadaAdspCharger.cpp boots adsp\_dtb \(PAS 36\) and adsp \(PAS 1\), negotiates PD, PPS, and QC through Xiaomi MCA 0x800a, probes SC8585, and updates ChargerData and BatteryData.
- System sleep and resume transitions are not yet fully supported \(sleep-disabled = 1 in board.toml ADT defaults\).

### 完成条件 {#power-completion}

- Battery telemetry, thermal sensors, and charger state report accurate values and supported power transitions recover peripherals cleanly.

### 当前范围 {#power-limits}

- Sleep and resume are disabled in board.toml \(sleep-disabled = 1\).
- No public commit-pinned battery, charger, or thermal verification log is linked yet.

### 下一步 {#power-next_action}

- Attach commit-pinned battery, charger, and thermal logs and evaluate sleep and resume support.

### 证据 {#power-evidence}

- `source`: [Implements TI BQ27Z561 AppleSmartBattery fuel gauge and TSENS0..3 v2 thermal monitor.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/DadaBatteryThermal.cpp)
- `source`: [Implements ADSP boot, GLINK transport, Xiaomi MCA charging control, and SC8585 probing.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/drivers/DadaBaseband/DadaAdspCharger.cpp)

## 镜像组装 {#packaging}

`implemented`

组件: `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- XNU 12377.121.6 \(ac9718fb1af618d5ce8678d0dc6e8a58f252216f\) and iOS 27.0.1 \(24A446\) IPSW components.
- Ordered board patch series in patches/xnu/series.

### 配置 {#packaging-configuration}

- board.toml \[kernel\] defines patch\_series, archives, and prelink settings.
- board.toml \[payload\] defines text\_fixups, root\_policies, and kernel\_args; \[bootimg.image\] enables embed\_ramdisk\_in\_kernel = true.

### 操作步骤 {#packaging-procedure}

- Run ./unixnu fetch -D ../UniXNU-dada-ios27 and ./unixnu build kernel -D ../UniXNU-dada-ios27 from UniXNU.
- Assemble payload and boot image via ./unixnu build payload and ./unixnu bootimg.

### 开发经验 {#packaging-findings}

- patches/xnu/series applies 31 ordered patches covering iOS 27 bring-up, SourceStorage, staged apps union mount, AppleAuthStore injection, appsync trust, launchd xpc overlay, LLCC and Inner Shareable tuning, Prime-first scheduling, hotpath strip, ARM PFZ, mTHP64K and Range TLBI, 16-bit ASID, camera capture overlay, and 16 KiB userland VM support.
- Standard UniXNU scripts/package.sh and .github/workflows/package.yml are not yet added.

### 完成条件 {#packaging-completion}

- Kernel prelink, payload, and boot image build reproducibly from a clean checkout using standard packaging scripts.

### 当前范围 {#packaging-limits}

- Uses custom .github/workflows/build-ios27-kernel.yml rather than the template scripts/package.sh and package.yml.

### 下一步 {#packaging-next_action}

- Adopt scripts/package.sh and .github/workflows/package.yml once uefi-dada checkout coordinates and firmware extraction are finalized.

### 证据 {#packaging-evidence}

- `source`: [Defines the ordered 31-patch board XNU series for iOS 27.0.1 \(24A446\).](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/patches/xnu/series)
- `source`: [Pins upstream git commits resolved by unixnu fetch.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/unixnu.lock)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- Persistent UFS oops log region and boot-time diagnostic probes.
- Local UniXNU log readers \(read-unixnu-log.py and read-unixnu-log.ps1\).

### 配置 {#diagnostics-configuration}

- Boot-args include -v debug=0x14e armcpu-diagnostics=1 native-ufs-diagnostics=1 log=1 -no\_slto\_panic panic\_on\_crash\_disabled=1.

### 操作步骤 {#diagnostics-procedure}

- Build with diagnostic probes enabled and collect logs from the persistent oops and boot-log region after boot or panic.

### 开发经验 {#diagnostics-findings}

- BootLog.c provides synchronous oops panic-flush with BSS buffers.
- BootWatchdogPolicy.c and disable-watchdogd=1 keep bring-up sessions from resetting prematurely.

### 完成条件 {#diagnostics-completion}

- Every claimed milestone reproduces cleanly and preserves accessible boot and panic diagnostics.

### 当前范围 {#diagnostics-limits}

- No CI-archived device log artifact URLs are linked in this record yet.

### 下一步 {#diagnostics-next_action}

- Publish sanitized verification logs and upgrade verified areas with full 40-character commit references.

### 证据 {#diagnostics-evidence}

- `source`: [Implements boot log capture and synchronous oops panic-flush.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/f0525237fdbde5cc443128dba768214281fc3fff/package/BootLog.c)

</div>
