# Xiaomi 15 \(dada, SM8750\) iOS 27.0.1 arm64e bring-up

[AizawaHikaru233/UniXNU-dada-ios27](https://github.com/AizawaHikaru233/UniXNU-dada-ios27)

<div v-pre>

Xiaomi 15 \(dada, Qualcomm SM8750\) iOS 27.0.1 \(24A446, V57AP\) arm64e 4 KiB page bring-up port with TurnipMetal Adreno 830, DPU 12.0 scanout, SM8750 UFS verified root, Synaptics S3910P touch, DWC3 USB device mode, WCN7860 Wi-Fi, and BQ27Z561/TSENS v2 power/thermal drivers.

源记录: [porting.toml](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/porting.toml), `4f15b4628ce0d04c0910233cab036a02c464489f`.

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
| [网络](#network) | `implemented` |
| [音频](#audio) | `planned` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `SoftwareAES`, `AppleKeyStoreState`.

### 硬件与依赖 {#configuration-inputs}

- Qualcomm SM8750 SoC profile in soc/sm8750.
- iOS 27.0.1 \(24A446\) V57AP \(iPhone18,3\) donor OS profile in os-profiles/ios-27.0.1-24A446-v57ap.
- Upstream UniXNU components SoftwareAES and AppleKeyStoreState.

### 配置 {#configuration-configuration}

- board.toml uses schema\_version = 2 with board.name = "dada-ios27", soc = "SM8750", os\_profile = "ios-27.0.1-24A446-v57ap".
- 4 KiB CPU pages \(page\_size = 4096, CONFIG\_XNU\_ARM64\_16K\_PAGES=n, CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE=y\).
- SoftwareAES is embedded through scripts/build-dada-legacy-display-27.py.

### 操作步骤 {#configuration-procedure}

- Copy local.toml.example to local.toml and configure the local sm8750 SoC path.
- Run ./unixnu defconfig dada\_ios27\_defconfig -D ../UniXNU-dada-ios27 and ./unixnu status --json -D ../UniXNU-dada-ios27 from UniXNU.

### 开发经验 {#configuration-findings}

- All 11 direct components in board.toml resolve against UniXNU/components.toml, pulling VirtioMmioBlock transitively from RamBlock.
- feeds.toml currently points sm8750 to local = "soc/sm8750" rather than a pinned external UniXNU-sm8750-common repository.

### 完成条件 {#configuration-completion}

- All source pins resolve cleanly without local-only overrides.
- os-profiles/ios-27.0.1-24A446-v57ap and soc/sm8750 are either upstreamed or pinned to reviewed Git commits.

### 当前范围 {#configuration-limits}

- No CI packaging workflow \(scripts/package.sh / .github/workflows/package.yml\) or external SoC pin yet.
- Status is marked implemented pending commit-pinned public host/device verification logs.

### 下一步 {#configuration-next_action}

- Pin shared SM8750 SoC support in feeds.toml and attach reproducible host/device check logs.

### 证据 {#configuration-evidence}

- `source`: [Format 2 board configuration declares dada-ios27, SM8750, ios-27.0.1-24A446-v57ap, and 11 catalog components.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/board.toml)
- `source`: [4 KiB arm64e kernel defconfig with source crypto, SourceStorage, and persistent Data UUID.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/configs/dada_ios27_defconfig)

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

- Pin uefi-dada and shared sm8750-common repositories once published.

### 证据 {#firmware-evidence}

- `source`: [Lists the four stock Adreno 830 firmware files, byte sizes, and SHA-256 pins.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/proprietary-files.txt)

## CPU 与中断 {#cpu}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- Qualcomm SM8750 Oryon CPU topology, MPIDR affinities, GICv3, architectural timer, and PSCI method in dts/dada.dts and soc/sm8750.
- RPMh clock/voltage interface for CPU frequency scaling.

### 配置 {#cpu-configuration}

- CONFIG\_XNU\_ARM\_DT\_PLATFORM=y, CONFIG\_XNU\_ARMCPU=y, CONFIG\_XNU\_NATIVE\_ARCH\_TIMER=y, CONFIG\_XNU\_NATIVE\_PAN=y.
- Kernel boot-args set dadacpu=2 dadacpumax=2800.

### 操作步骤 {#cpu-procedure}

- Assemble the device tree from dts/dada.dts with soc/sm8750/dts includes.
- Build ArmDTPlatform and ArmCpu archives and link DadaCpuFreq and QcomRpmh objects into the kernel.

### 开发经验 {#cpu-findings}

- DadaCpuFreq.cpp and QcomRpmh.&\#123;c,h&\#125; provide board CPU frequency control alongside ArmCpu and ArmDTPlatform.
- 4 KiB page tables are used \(CONFIG\_XNU\_ARM64\_16K\_PAGES=n\).

### 完成条件 {#cpu-completion}

- All enabled CPUs boot reliably, handle timers/IPIs, and apply documented DVFS limits.

### 当前范围 {#cpu-limits}

- No public commit-pinned device log attached for host-verified/device-verified promotion.

### 下一步 {#cpu-next_action}

- Capture and attach a reproducible CPU/timer/DVFS verification log pinned to a commit.

### 证据 {#cpu-evidence}

- `source`: [Implements SM8750 CPU frequency control driver wired into the board package.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaCpuFreq.cpp)

## 内存与 DMA {#memory}

`implemented`

### 硬件与依赖 {#memory-inputs}

- SM8750 DRAM map, reserved-memory carveouts, and apps\_smmu geometry \(0x100000\) in dts/dada.dts.
- Bundled ArmSmmu4K kit sources under kits/ArmSmmu4K.

### 配置 {#memory-configuration}

- board.toml \[payload\] sets dram\_size = "0x180000000" \(6 GiB owned memory\).
- 4 KiB CPU and SMMU translation configuration.

### 操作步骤 {#memory-procedure}

- Compile dts/dada.dts with soc/sm8750/dts.
- Build ArmSmmu4K translation library and verify UFS/Wi-Fi/GPU SMMU stream ownership.

### 开发经验 {#memory-findings}

- kits/ArmSmmu4K is vendored inside this repository to match the Adreno 830 LiveArena ABI.
- UFS firmware stream 0x60 migration and apps\_smmu 1 MiB geometry support are recorded in git history.

### 完成条件 {#memory-completion}

- All DRAM carveouts and SMMU stream mappings are verified without faults under UFS, GPU, and Wi-Fi DMA.

### 当前范围 {#memory-limits}

- ArmSmmu4K is vendored locally instead of fetched from a pinned upstream catalog revision.

### 下一步 {#memory-next_action}

- Verify alignment with upstream ArmSmmu4K and attach SMMU/memory verification logs.

### 证据 {#memory-evidence}

- `source`: [Board device tree describing SM8750 memory map and peripheral reservations.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/dts/dada.dts)
- `source`: [Bundled 4 KiB ARM SMMU driver implementation.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/kits/ArmSmmu4K/ArmSmmu4K.c)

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

- Attach commit-pinned storage/root/persistence verification logs.

### 证据 {#storage-evidence}

- `source`: [SM8750 UFS driver source integrated into the board build.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/drivers/ShengUfs/NativeUfs.cpp)
- `source`: [SourceStorage root binding for SHNGROOT v2 userdata layout.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/SourceStorage.cpp)

## 显示 {#display}

`implemented`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- UEFI GOP framebuffer handoff and SM8750 DPU 12.0 \(MDP @ 0x0ae01000, MDSS\_HW\_VERSION = 0xc0000000\).
- MIPI DSI0 panel DCS backlight/power commands \(0x51/0x28/0x29\).

### 配置 {#display-configuration}

- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y.
- Boot-args include dpu=2 dpu-scanout=2 vsync=120 ca-triple-buffer=1 fb-gpu=0 fb-bgra=1 fb-half=2.

### 操作步骤 {#display-procedure}

- Build libNativeLegacyDisplay via scripts/build-dada-legacy-display-27.py.
- Boot with DPU 12.0 on-demand command-mode sync and verify presentation and backlight control.

### 开发经验 {#display-findings}

- DadaDpu12Backend.cpp implements SM8750 DPU 12.0 command-mode on-demand frame sync and live scanout synchronization with Adreno 830.
- LegacyDisplayProbe.cpp supports write-combining GOP fallback and V57AP legacy display registration.

### 完成条件 {#display-completion}

- 120 Hz presentation runs cleanly without tearing/flicker and DSI backlight/lock/unlock transitions succeed.

### 当前范围 {#display-limits}

- No public commit-pinned display verification log attached yet.

### 下一步 {#display-next_action}

- Attach commit-pinned DPU 12.0 scanout and backlight logs.

### 证据 {#display-evidence}

- `source`: [Implements SM8750 DPU 12.0 direct scanout, command-mode sync, and MIPI DSI0 DCS backlight/power.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaDpu12Backend.cpp)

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

- DadaSynapticsTouch.cpp scales native 1200x2670 contacts into NativeHidInput's 30480x20320 logical space.
- scripts/hid-device-24A446-v57ap.json and scripts/hid-event-service-24A446-v57ap.json pin the V57AP IOHIDFamily ABI.

### 完成条件 {#input-completion}

- Multi-touch coordinates map accurately, release events arrive, and hardware buttons report expected HID events.

### 当前范围 {#input-limits}

- No public commit-pinned input verification log attached yet.

### 下一步 {#input-next_action}

- Attach commit-pinned touch and button HID verification logs.

### 证据 {#input-evidence}

- `source`: [Pure-kernel Synaptics S3910P TouchComm SPI touch driver.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaSynapticsTouch.cpp)

## GPU {#gpu}

`implemented`

组件: `AdrenoPM4`.

### 硬件与依赖 {#gpu-inputs}

- Qualcomm Adreno 830 \(chip ID 0x44050001\) on SM8750.
- Stock gen80000 GMU/SQE/AQE/ZAP firmware listed in proprietary-files.txt.
- External NativeMetal-Adreno830 overlay for building NativeAdrenoMetal.bundle / gpu.addon.

### 配置 {#gpu-configuration}

- board.toml archives build scripts/build-dada-turnip830.py producing build/adreno830/libAdreno830.a.
- Boot-args include pagani-gpu=1 pagani-gpu-irq=1 pagani-gpu-status=2 pagani-gpu-dcvs=1 pagani-gpu-dcvs-max=734 gpu-addon=1.

### 操作步骤 {#gpu-procedure}

- Build libAdreno830.a with scripts/build-dada-turnip830.py during kernel build.
- Build NativeAdrenoMetal.bundle, gpu.addon, and owner-trust.bundle via scripts/build-dada-a830-metal.py or .github/workflows/build-a830-metal.yml.

### 开发经验 {#gpu-findings}

- TurnipAdreno830 publishes AGXAccelerator with MetalPluginName=NativeAdrenoMetal and class=TurnipMetalDevice.
- scripts/build-dada-a830-metal.py checks out chashaochang/NativeMetal-Adreno830 in CI to produce the arm64e 4 KiB Metal bundle.

### 完成条件 {#gpu-completion}

- Adreno 830 GMU/SMMU initialize cleanly, TurnipMetal renders SpringBoard and apps without flicker, and proprietary firmware is loaded outside Git.

### 当前范围 {#gpu-limits}

- GPU/Metal sources are vendored in this device repo rather than separated into a cataloged component repo.
- No public commit-pinned GPU benchmark/render log attached yet.

### 下一步 {#gpu-next_action}

- Separate firmware loading to .cache/firmware and attach commit-pinned TurnipMetal verification logs.

### 证据 {#gpu-evidence}

- `source`: [Publishes AGXAccelerator backed by TurnipMetalDevice and NativeAdrenoMetal.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/drivers/TurnipAdreno830/DadaTurnipPublish.cpp)
- `source`: [Builds libAdreno830.a for arm64e iOS 27 \(24A446\).](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/scripts/build-dada-turnip830.py)

## 网络 {#network}

`implemented`

### 硬件与依赖 {#network-inputs}

- WCN7860 Wi-Fi 6 \(PCIe 17cb:110e\) with MHI/QMI/WMI and SMMU window.
- SM8750 DWC3 USB Device Mode controller \(AppleUSBXDCI / AppleUSBDeviceMux\).

### 配置 {#network-configuration}

- Boot-args include sm8750-wifi=8 and usb=1.
- board.toml \[adt.chosen.bytes\] supplies mac-address-wifi0.

### 操作步骤 {#network-procedure}

- Build libDadaUsb.a via scripts/build-dada-usb-27.py and Wi-Fi driver via board build scripts.
- Verify en0 scanning, WPA/WPA2-Personal association, IPv4 DHCP, and USB usbmuxd enumeration.

### 开发经验 {#network-findings}

- drivers/DadaWifi implements pure BSD en0 \(IO80211Interface\), WPA/WPA2-Personal 4-way handshake \(CCMP/TKIP GTK\), and RSSI clamping.
- package/DadaUsbDwc3.cpp exports dada\_usb\_is\_plugged\(\) for battery charging state reporting.

### 完成条件 {#network-completion}

- Wi-Fi associates reliably with DHCP IPv4 and sustained traffic; USB device mode enumerates usbmuxd cleanly.

### 当前范围 {#network-limits}

- Bluetooth bring-up is incomplete \(only BluetoothFirmware.&\#123;c,h&\#125; helpers exist\); cellular modem is not implemented.

### 下一步 {#network-next_action}

- Attach commit-pinned Wi-Fi/USB verification logs and confirm whether Bluetooth/cellular belong in separate areas.

### 证据 {#network-evidence}

- `source`: [WCN7860 IO80211Interface network driver with WPA/WPA2-Personal association handling.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/drivers/DadaWifi/DadaWifiNet.cpp)
- `source`: [SM8750 DWC3 USB device mode implementation.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaUsbDwc3.cpp)

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- SM8750 ADSP/AudioReach backend, speaker amplifier, and microphone routes.
- iOS 27.0.1 \(24A446\) IOAudio2Family / VirtualAudio acoustic-id configuration \(8023 set in os-profiles/ios-27.0.1-24A446-v57ap/profile.toml\).

### 配置 {#audio-configuration}

- os-profiles/ios-27.0.1-24A446-v57ap/profile.toml sets /product/audio acoustic-id = 8023 to avoid VirtualAudio init stall.

### 操作步骤 {#audio-procedure}

- Inventory SM8750 ADSP/codec hardware and evaluate reuse of UniXNU NativeIOA2Audio.

### 开发经验 {#audio-findings}

- No audio hardware playback/capture driver is implemented in this repository yet.

### 完成条件 {#audio-completion}

- Speaker playback and microphone capture operate cleanly via IOAudio2Family.

### 当前范围 {#audio-limits}

- Audio DSP and codec bring-up are not yet started.

### 下一步 {#audio-next_action}

- Document SM8750 audio codec/DSP routes and prototype NativeIOA2Audio integration.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`implemented`

### 硬件与依赖 {#power-inputs}

- TI BQ27Z561 fuel gauge at I2C 0x55 on qupv3\_se5\_i2c \(TLMM GPIO 52 SDA, GPIO 53 SCL\).
- Qualcomm TSENS0..3 v2 thermal sensor controllers.

### 配置 {#power-configuration}

- DadaBatteryThermal.o is linked into libNativeLegacyDisplay.late.a.

### 操作步骤 {#power-procedure}

- Verify fuel gauge state-of-charge, voltage, current, and charging status on hardware alongside TSENS v2 thermal readings.

### 开发经验 {#power-findings}

- DadaBatteryThermal.cpp publishes native AppleSmartBattery \(IOPMPowerSource\) using hardware BQ27Z561 charging state and USB plug state.
- System sleep/resume transitions are not yet fully supported \(sleep-disabled = 1 in board.toml ADT defaults\).

### 完成条件 {#power-completion}

- Battery telemetry and thermal sensors report accurate values and supported power transitions recover peripherals cleanly.

### 当前范围 {#power-limits}

- Sleep/resume is disabled in board.toml \(sleep-disabled = 1\).

### 下一步 {#power-next_action}

- Attach commit-pinned battery/thermal telemetry logs and evaluate sleep/resume support.

### 证据 {#power-evidence}

- `source`: [Implements TI BQ27Z561 AppleSmartBattery fuel gauge and TSENS0..3 v2 thermal monitor.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaBatteryThermal.cpp)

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

- patches/xnu/series applies 13 ordered patches covering iOS 27 bring-up, SourceStorage, staged apps union mount, Adreno MIG map grant, and AppleAuthStore daemon injection.
- Standard UniXNU scripts/package.sh and .github/workflows/package.yml are not yet added.

### 完成条件 {#packaging-completion}

- Kernel prelink, payload, and boot image build reproducibly from a clean checkout using standard packaging scripts.

### 当前范围 {#packaging-limits}

- Uses custom .github/workflows/build-ios27-kernel.yml rather than the template scripts/package.sh + package.yml.

### 下一步 {#packaging-next_action}

- Adopt scripts/package.sh and .github/workflows/package.yml once uefi-dada checkout coordinates and firmware extraction are finalized.

### 证据 {#packaging-evidence}

- `source`: [Defines the ordered 13-patch board XNU series for iOS 27.0.1 \(24A446\).](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/patches/xnu/series)
- `source`: [Pins upstream git commits resolved by unixnu fetch.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/unixnu.lock)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- Persistent UFS oops log region and boot-time diagnostic probes.
- Local UniXNU log readers \(read-unixnu-log.py / read-unixnu-log.ps1\).

### 配置 {#diagnostics-configuration}

- Boot-args include -v debug=0x14e armcpu-diagnostics=1 native-ufs-diagnostics=1 log=1 -no\_slto\_panic panic\_on\_crash\_disabled=1.

### 操作步骤 {#diagnostics-procedure}

- Build with diagnostic probes enabled and collect logs from the persistent oops/boot-log region after boot or panic.

### 开发经验 {#diagnostics-findings}

- BootLog.c provides synchronous oops panic-flush with BSS buffers.
- BootWatchdogPolicy.c and disable-watchdogd=1 keep bring-up sessions from resetting prematurely.

### 完成条件 {#diagnostics-completion}

- Every claimed milestone reproduces cleanly and preserves accessible boot/panic diagnostics.

### 当前范围 {#diagnostics-limits}

- No CI-archived device log artifact URLs are linked in this record yet.

### 下一步 {#diagnostics-next_action}

- Publish sanitized verification logs and upgrade verified areas with full 40-character commit references.

### 证据 {#diagnostics-evidence}

- `source`: [Implements boot log capture and synchronous oops panic-flush.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/BootLog.c)

</div>
