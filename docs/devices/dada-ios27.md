# Xiaomi 15 \(dada, SM8750\) iOS 27.0.1 arm64e bring-up

[AizawaHikaru233/UniXNU-dada-ios27](https://github.com/AizawaHikaru233/UniXNU-dada-ios27)

<div v-pre>

Xiaomi 15 \(dada, Qualcomm SM8750\) iOS 27.0.1 \(24A446, V57AP\) arm64e 4 KiB page bring-up port with TurnipMetal Adreno 830, DPU 12.0 scanout, SM8750 UFS verified root, Synaptics S3910P touch, DWC3 USB device mode, WCN7860 Wi-Fi, and BQ27Z561/TSENS v2 power/thermal drivers.

Source record: [porting.toml](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/porting.toml), `4f15b4628ce0d04c0910233cab036a02c464489f`.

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
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Qualcomm SM8750 SoC profile in soc/sm8750.
- iOS 27.0.1 \(24A446\) V57AP \(iPhone18,3\) donor OS profile in os-profiles/ios-27.0.1-24A446-v57ap.
- Upstream UniXNU components SoftwareAES and AppleKeyStoreState.

### Configuration {#configuration-configuration}

- board.toml uses schema\_version = 2 with board.name = "dada-ios27", soc = "SM8750", os\_profile = "ios-27.0.1-24A446-v57ap".
- 4 KiB CPU pages \(page\_size = 4096, CONFIG\_XNU\_ARM64\_16K\_PAGES=n, CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE=y\).
- SoftwareAES is embedded through scripts/build-dada-legacy-display-27.py.

### Procedure {#configuration-procedure}

- Copy local.toml.example to local.toml and configure the local sm8750 SoC path.
- Run ./unixnu defconfig dada\_ios27\_defconfig -D ../UniXNU-dada-ios27 and ./unixnu status --json -D ../UniXNU-dada-ios27 from UniXNU.

### Development findings {#configuration-findings}

- All 11 direct components in board.toml resolve against UniXNU/components.toml, pulling VirtioMmioBlock transitively from RamBlock.
- feeds.toml currently points sm8750 to local = "soc/sm8750" rather than a pinned external UniXNU-sm8750-common repository.

### Completion criteria {#configuration-completion}

- All source pins resolve cleanly without local-only overrides.
- os-profiles/ios-27.0.1-24A446-v57ap and soc/sm8750 are either upstreamed or pinned to reviewed Git commits.

### Current limits {#configuration-limits}

- No CI packaging workflow \(scripts/package.sh / .github/workflows/package.yml\) or external SoC pin yet.
- Status is marked implemented pending commit-pinned public host/device verification logs.

### Next action {#configuration-next_action}

- Pin shared SM8750 SoC support in feeds.toml and attach reproducible host/device check logs.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board configuration declares dada-ios27, SM8750, ios-27.0.1-24A446-v57ap, and 11 catalog components.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/board.toml)
- `source`: [4 KiB arm64e kernel defconfig with source crypto, SourceStorage, and persistent Data UUID.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/configs/dada_ios27_defconfig)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- UEFI firmware checkout \(uefi-dada\) providing Platforms/Xiaomi/dadaPkg/dada.dsc.
- Stock Xiaomi 15 \(dada\) Adreno 830 firmware files \(gen80000\_gmu.bin, gen80000\_sqe.fw, gen80000\_aqe.fw, gen80000\_zap.mbn\) placed in .cache/firmware \(or UNIXNU\_FIRMWARE\_DIR\).

### Configuration {#firmware-configuration}

- board.toml \[firmware\] sets config = "dada", dsc = "Platforms/Xiaomi/dadaPkg/dada.dsc", fd = "Build/dadaPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd".
- board.toml \[payload\] sets loader = "firmware", volume = "DADA27ESP", size\_mib = 224.

### Procedure {#firmware-procedure}

- Build firmware with uefi-dada and DarwinBoot.
- Record proprietary vendor firmware SHA-256 hashes in proprietary-files.txt and stage binaries under .cache/firmware.

### Development findings {#firmware-findings}

- Proprietary Adreno 830 firmware files have been removed from the repository and Git history; builders read them from .cache/firmware \(or UNIXNU\_FIRMWARE\_DIR\).
- proprietary-files.txt documents the four firmware hashes from vendor\_a/firmware\_mnt.

### Completion criteria {#firmware-completion}

- Proprietary binaries are removed from the repository and Git history; builders read them from .cache/firmware.
- Firmware volume boots into UniXNU via DarwinBoot and hands off memory and GOP framebuffer cleanly.

### Current limits {#firmware-limits}

- uefi-dada repository URL/commit is not yet pinned in this repository.

### Next action {#firmware-next_action}

- Pin uefi-dada and shared sm8750-common repositories once published.

### Evidence {#firmware-evidence}

- `source`: [Lists the four stock Adreno 830 firmware files, byte sizes, and SHA-256 pins.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/proprietary-files.txt)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Qualcomm SM8750 Oryon CPU topology, MPIDR affinities, GICv3, architectural timer, and PSCI method in dts/dada.dts and soc/sm8750.
- RPMh clock/voltage interface for CPU frequency scaling.

### Configuration {#cpu-configuration}

- CONFIG\_XNU\_ARM\_DT\_PLATFORM=y, CONFIG\_XNU\_ARMCPU=y, CONFIG\_XNU\_NATIVE\_ARCH\_TIMER=y, CONFIG\_XNU\_NATIVE\_PAN=y.
- Kernel boot-args set dadacpu=2 dadacpumax=2800.

### Procedure {#cpu-procedure}

- Assemble the device tree from dts/dada.dts with soc/sm8750/dts includes.
- Build ArmDTPlatform and ArmCpu archives and link DadaCpuFreq and QcomRpmh objects into the kernel.

### Development findings {#cpu-findings}

- DadaCpuFreq.cpp and QcomRpmh.&\#123;c,h&\#125; provide board CPU frequency control alongside ArmCpu and ArmDTPlatform.
- 4 KiB page tables are used \(CONFIG\_XNU\_ARM64\_16K\_PAGES=n\).

### Completion criteria {#cpu-completion}

- All enabled CPUs boot reliably, handle timers/IPIs, and apply documented DVFS limits.

### Current limits {#cpu-limits}

- No public commit-pinned device log attached for host-verified/device-verified promotion.

### Next action {#cpu-next_action}

- Capture and attach a reproducible CPU/timer/DVFS verification log pinned to a commit.

### Evidence {#cpu-evidence}

- `source`: [Implements SM8750 CPU frequency control driver wired into the board package.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaCpuFreq.cpp)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- SM8750 DRAM map, reserved-memory carveouts, and apps\_smmu geometry \(0x100000\) in dts/dada.dts.
- Bundled ArmSmmu4K kit sources under kits/ArmSmmu4K.

### Configuration {#memory-configuration}

- board.toml \[payload\] sets dram\_size = "0x180000000" \(6 GiB owned memory\).
- 4 KiB CPU and SMMU translation configuration.

### Procedure {#memory-procedure}

- Compile dts/dada.dts with soc/sm8750/dts.
- Build ArmSmmu4K translation library and verify UFS/Wi-Fi/GPU SMMU stream ownership.

### Development findings {#memory-findings}

- kits/ArmSmmu4K is vendored inside this repository to match the Adreno 830 LiveArena ABI.
- UFS firmware stream 0x60 migration and apps\_smmu 1 MiB geometry support are recorded in git history.

### Completion criteria {#memory-completion}

- All DRAM carveouts and SMMU stream mappings are verified without faults under UFS, GPU, and Wi-Fi DMA.

### Current limits {#memory-limits}

- ArmSmmu4K is vendored locally instead of fetched from a pinned upstream catalog revision.

### Next action {#memory-next_action}

- Verify alignment with upstream ArmSmmu4K and attach SMMU/memory verification logs.

### Evidence {#memory-evidence}

- `source`: [Board device tree describing SM8750 memory map and peripheral reservations.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/dts/dada.dts)
- `source`: [Bundled 4 KiB ARM SMMU driver implementation.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/kits/ArmSmmu4K/ArmSmmu4K.c)

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `VerifiedRoot`, `RamBlock`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8750 UFS LUN 0 dedicated 128 GiB unixnu GPT partition \(4096-byte LBA\).
- iOS 27.0.1 \(24A446\) OS and SystemOS DMGs for SHNGROOT v2 .vroot verification and persistent APFS Data seed.

### Configuration {#storage-configuration}

- CONFIG\_XNU\_SOURCE\_STORAGE=y, CONFIG\_XNU\_SOURCE\_STORAGE\_TABLES="userdata", CONFIG\_XNU\_NATIVE\_RAM\_BLOCK=y.
- CONFIG\_XNU\_OWNER\_DATA\_VOLUME\_UUID="78B41A7C-461F-4260-AFCD-8D9AECE609DF".

### Procedure {#storage-procedure}

- Build verified .vroot tables with scripts/prepare-fuxi-root-policies.py.
- Create persistent Data seed with scripts/prepare-fuxi-data-seed.py and assemble userdata-root-sparse.img with scripts/make-sparse-root-image.py.

### Development findings {#storage-findings}

- drivers/ShengUfs includes SM8750 UIC priming and DME\_HIBERNATE\_EXIT handling before initial NOP OUT.
- RamBlock pulls VirtioMmioBlock as a transitive catalog dependency in UniXNU/components.toml.

### Completion criteria {#storage-completion}

- UFS enumerates the unixnu GPT partition, mounts verified OS/SystemOS, launches launchd, and persists writes to APFS Data across reboots.

### Current limits {#storage-limits}

- No public commit-pinned device log linked in porting.toml yet.

### Next action {#storage-next_action}

- Attach commit-pinned storage/root/persistence verification logs.

### Evidence {#storage-evidence}

- `source`: [SM8750 UFS driver source integrated into the board build.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/drivers/ShengUfs/NativeUfs.cpp)
- `source`: [SourceStorage root binding for SHNGROOT v2 userdata layout.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/SourceStorage.cpp)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer handoff and SM8750 DPU 12.0 \(MDP @ 0x0ae01000, MDSS\_HW\_VERSION = 0xc0000000\).
- MIPI DSI0 panel DCS backlight/power commands \(0x51/0x28/0x29\).

### Configuration {#display-configuration}

- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y.
- Boot-args include dpu=2 dpu-scanout=2 vsync=120 ca-triple-buffer=1 fb-gpu=0 fb-bgra=1 fb-half=2.

### Procedure {#display-procedure}

- Build libNativeLegacyDisplay via scripts/build-dada-legacy-display-27.py.
- Boot with DPU 12.0 on-demand command-mode sync and verify presentation and backlight control.

### Development findings {#display-findings}

- DadaDpu12Backend.cpp implements SM8750 DPU 12.0 command-mode on-demand frame sync and live scanout synchronization with Adreno 830.
- LegacyDisplayProbe.cpp supports write-combining GOP fallback and V57AP legacy display registration.

### Completion criteria {#display-completion}

- 120 Hz presentation runs cleanly without tearing/flicker and DSI backlight/lock/unlock transitions succeed.

### Current limits {#display-limits}

- No public commit-pinned display verification log attached yet.

### Next action {#display-next_action}

- Attach commit-pinned DPU 12.0 scanout and backlight logs.

### Evidence {#display-evidence}

- `source`: [Implements SM8750 DPU 12.0 direct scanout, command-mode sync, and MIPI DSI0 DCS backlight/power.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaDpu12Backend.cpp)

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- Synaptics S3910P TouchComm \(TCM\) SPI digitizer \(native 1200x2670\).
- SM8750 PMIC hardware buttons \(hold, voldown, volup\) and V57AP IOHIDFamily ABI.

### Configuration {#input-configuration}

- board.toml \[adt.buttons\] defines button-names = \["hold", "voldown", "volup"\] and home-button-type = 2.
- Boot-args include offline-hid-input=1 offline-hid-home=1 touch-hid=1 dadatouch=1 buttons=1.

### Procedure {#input-procedure}

- Build libDadaTouchHid via scripts/build-dada-touch-hid-27.py.
- Boot and confirm touch coordinate scaling and button HID events.

### Development findings {#input-findings}

- DadaSynapticsTouch.cpp scales native 1200x2670 contacts into NativeHidInput's 30480x20320 logical space.
- scripts/hid-device-24A446-v57ap.json and scripts/hid-event-service-24A446-v57ap.json pin the V57AP IOHIDFamily ABI.

### Completion criteria {#input-completion}

- Multi-touch coordinates map accurately, release events arrive, and hardware buttons report expected HID events.

### Current limits {#input-limits}

- No public commit-pinned input verification log attached yet.

### Next action {#input-next_action}

- Attach commit-pinned touch and button HID verification logs.

### Evidence {#input-evidence}

- `source`: [Pure-kernel Synaptics S3910P TouchComm SPI touch driver.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaSynapticsTouch.cpp)

## GPU {#gpu}

`implemented`

Components: `AdrenoPM4`.

### Hardware and dependencies {#gpu-inputs}

- Qualcomm Adreno 830 \(chip ID 0x44050001\) on SM8750.
- Stock gen80000 GMU/SQE/AQE/ZAP firmware listed in proprietary-files.txt.
- External NativeMetal-Adreno830 overlay for building NativeAdrenoMetal.bundle / gpu.addon.

### Configuration {#gpu-configuration}

- board.toml archives build scripts/build-dada-turnip830.py producing build/adreno830/libAdreno830.a.
- Boot-args include pagani-gpu=1 pagani-gpu-irq=1 pagani-gpu-status=2 pagani-gpu-dcvs=1 pagani-gpu-dcvs-max=734 gpu-addon=1.

### Procedure {#gpu-procedure}

- Build libAdreno830.a with scripts/build-dada-turnip830.py during kernel build.
- Build NativeAdrenoMetal.bundle, gpu.addon, and owner-trust.bundle via scripts/build-dada-a830-metal.py or .github/workflows/build-a830-metal.yml.

### Development findings {#gpu-findings}

- TurnipAdreno830 publishes AGXAccelerator with MetalPluginName=NativeAdrenoMetal and class=TurnipMetalDevice.
- scripts/build-dada-a830-metal.py checks out chashaochang/NativeMetal-Adreno830 in CI to produce the arm64e 4 KiB Metal bundle.

### Completion criteria {#gpu-completion}

- Adreno 830 GMU/SMMU initialize cleanly, TurnipMetal renders SpringBoard and apps without flicker, and proprietary firmware is loaded outside Git.

### Current limits {#gpu-limits}

- GPU/Metal sources are vendored in this device repo rather than separated into a cataloged component repo.
- No public commit-pinned GPU benchmark/render log attached yet.

### Next action {#gpu-next_action}

- Separate firmware loading to .cache/firmware and attach commit-pinned TurnipMetal verification logs.

### Evidence {#gpu-evidence}

- `source`: [Publishes AGXAccelerator backed by TurnipMetalDevice and NativeAdrenoMetal.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/drivers/TurnipAdreno830/DadaTurnipPublish.cpp)
- `source`: [Builds libAdreno830.a for arm64e iOS 27 \(24A446\).](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/scripts/build-dada-turnip830.py)

## Network {#network}

`implemented`

### Hardware and dependencies {#network-inputs}

- WCN7860 Wi-Fi 6 \(PCIe 17cb:110e\) with MHI/QMI/WMI and SMMU window.
- SM8750 DWC3 USB Device Mode controller \(AppleUSBXDCI / AppleUSBDeviceMux\).

### Configuration {#network-configuration}

- Boot-args include sm8750-wifi=8 and usb=1.
- board.toml \[adt.chosen.bytes\] supplies mac-address-wifi0.

### Procedure {#network-procedure}

- Build libDadaUsb.a via scripts/build-dada-usb-27.py and Wi-Fi driver via board build scripts.
- Verify en0 scanning, WPA/WPA2-Personal association, IPv4 DHCP, and USB usbmuxd enumeration.

### Development findings {#network-findings}

- drivers/DadaWifi implements pure BSD en0 \(IO80211Interface\), WPA/WPA2-Personal 4-way handshake \(CCMP/TKIP GTK\), and RSSI clamping.
- package/DadaUsbDwc3.cpp exports dada\_usb\_is\_plugged\(\) for battery charging state reporting.

### Completion criteria {#network-completion}

- Wi-Fi associates reliably with DHCP IPv4 and sustained traffic; USB device mode enumerates usbmuxd cleanly.

### Current limits {#network-limits}

- Bluetooth bring-up is incomplete \(only BluetoothFirmware.&\#123;c,h&\#125; helpers exist\); cellular modem is not implemented.

### Next action {#network-next_action}

- Attach commit-pinned Wi-Fi/USB verification logs and confirm whether Bluetooth/cellular belong in separate areas.

### Evidence {#network-evidence}

- `source`: [WCN7860 IO80211Interface network driver with WPA/WPA2-Personal association handling.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/drivers/DadaWifi/DadaWifiNet.cpp)
- `source`: [SM8750 DWC3 USB device mode implementation.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaUsbDwc3.cpp)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- SM8750 ADSP/AudioReach backend, speaker amplifier, and microphone routes.
- iOS 27.0.1 \(24A446\) IOAudio2Family / VirtualAudio acoustic-id configuration \(8023 set in os-profiles/ios-27.0.1-24A446-v57ap/profile.toml\).

### Configuration {#audio-configuration}

- os-profiles/ios-27.0.1-24A446-v57ap/profile.toml sets /product/audio acoustic-id = 8023 to avoid VirtualAudio init stall.

### Procedure {#audio-procedure}

- Inventory SM8750 ADSP/codec hardware and evaluate reuse of UniXNU NativeIOA2Audio.

### Development findings {#audio-findings}

- No audio hardware playback/capture driver is implemented in this repository yet.

### Completion criteria {#audio-completion}

- Speaker playback and microphone capture operate cleanly via IOAudio2Family.

### Current limits {#audio-limits}

- Audio DSP and codec bring-up are not yet started.

### Next action {#audio-next_action}

- Document SM8750 audio codec/DSP routes and prototype NativeIOA2Audio integration.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- TI BQ27Z561 fuel gauge at I2C 0x55 on qupv3\_se5\_i2c \(TLMM GPIO 52 SDA, GPIO 53 SCL\).
- Qualcomm TSENS0..3 v2 thermal sensor controllers.

### Configuration {#power-configuration}

- DadaBatteryThermal.o is linked into libNativeLegacyDisplay.late.a.

### Procedure {#power-procedure}

- Verify fuel gauge state-of-charge, voltage, current, and charging status on hardware alongside TSENS v2 thermal readings.

### Development findings {#power-findings}

- DadaBatteryThermal.cpp publishes native AppleSmartBattery \(IOPMPowerSource\) using hardware BQ27Z561 charging state and USB plug state.
- System sleep/resume transitions are not yet fully supported \(sleep-disabled = 1 in board.toml ADT defaults\).

### Completion criteria {#power-completion}

- Battery telemetry and thermal sensors report accurate values and supported power transitions recover peripherals cleanly.

### Current limits {#power-limits}

- Sleep/resume is disabled in board.toml \(sleep-disabled = 1\).

### Next action {#power-next_action}

- Attach commit-pinned battery/thermal telemetry logs and evaluate sleep/resume support.

### Evidence {#power-evidence}

- `source`: [Implements TI BQ27Z561 AppleSmartBattery fuel gauge and TSENS0..3 v2 thermal monitor.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/DadaBatteryThermal.cpp)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- XNU 12377.121.6 \(ac9718fb1af618d5ce8678d0dc6e8a58f252216f\) and iOS 27.0.1 \(24A446\) IPSW components.
- Ordered board patch series in patches/xnu/series.

### Configuration {#packaging-configuration}

- board.toml \[kernel\] defines patch\_series, archives, and prelink settings.
- board.toml \[payload\] defines text\_fixups, root\_policies, and kernel\_args; \[bootimg.image\] enables embed\_ramdisk\_in\_kernel = true.

### Procedure {#packaging-procedure}

- Run ./unixnu fetch -D ../UniXNU-dada-ios27 and ./unixnu build kernel -D ../UniXNU-dada-ios27 from UniXNU.
- Assemble payload and boot image via ./unixnu build payload and ./unixnu bootimg.

### Development findings {#packaging-findings}

- patches/xnu/series applies 13 ordered patches covering iOS 27 bring-up, SourceStorage, staged apps union mount, Adreno MIG map grant, and AppleAuthStore daemon injection.
- Standard UniXNU scripts/package.sh and .github/workflows/package.yml are not yet added.

### Completion criteria {#packaging-completion}

- Kernel prelink, payload, and boot image build reproducibly from a clean checkout using standard packaging scripts.

### Current limits {#packaging-limits}

- Uses custom .github/workflows/build-ios27-kernel.yml rather than the template scripts/package.sh + package.yml.

### Next action {#packaging-next_action}

- Adopt scripts/package.sh and .github/workflows/package.yml once uefi-dada checkout coordinates and firmware extraction are finalized.

### Evidence {#packaging-evidence}

- `source`: [Defines the ordered 13-patch board XNU series for iOS 27.0.1 \(24A446\).](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/patches/xnu/series)
- `source`: [Pins upstream git commits resolved by unixnu fetch.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/unixnu.lock)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Persistent UFS oops log region and boot-time diagnostic probes.
- Local UniXNU log readers \(read-unixnu-log.py / read-unixnu-log.ps1\).

### Configuration {#diagnostics-configuration}

- Boot-args include -v debug=0x14e armcpu-diagnostics=1 native-ufs-diagnostics=1 log=1 -no\_slto\_panic panic\_on\_crash\_disabled=1.

### Procedure {#diagnostics-procedure}

- Build with diagnostic probes enabled and collect logs from the persistent oops/boot-log region after boot or panic.

### Development findings {#diagnostics-findings}

- BootLog.c provides synchronous oops panic-flush with BSS buffers.
- BootWatchdogPolicy.c and disable-watchdogd=1 keep bring-up sessions from resetting prematurely.

### Completion criteria {#diagnostics-completion}

- Every claimed milestone reproduces cleanly and preserves accessible boot/panic diagnostics.

### Current limits {#diagnostics-limits}

- No CI-archived device log artifact URLs are linked in this record yet.

### Next action {#diagnostics-next_action}

- Publish sanitized verification logs and upgrade verified areas with full 40-character commit references.

### Evidence {#diagnostics-evidence}

- `source`: [Implements boot log capture and synchronous oops panic-flush.](https://github.com/AizawaHikaru233/UniXNU-dada-ios27/blob/4f15b4628ce0d04c0910233cab036a02c464489f/package/BootLog.c)

</div>
