# Xiaomi Pad 6 Pro \(liuqin, SM8475\): native macOS 27.3 port \(TunJinshou050608\)

[TunJinshou050608/UniXNU-liuqin](https://github.com/TunJinshou050608/UniXNU-liuqin)

<div v-pre>

Xiaomi Pad 6 Pro \(liuqin, SM8475, 8 GB / 256 GB, HyperOS 3.0.7 stock baseline\) Format 2 port targeting native macOS 27.3 \(26C5035r\).

Source record: [porting.toml](https://github.com/TunJinshou050608/UniXNU-liuqin/blob/6915c3b6d6a84fa9611a6ee4758695428ef14663/porting.toml), `6915c3b6d6a84fa9611a6ee4758695428ef14663`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `planned` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`planned`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU upstream Format 2 specification and profiles/os/macos-27.3-26C5035r.
- Pinned shared SM8475 SoC repository TunJinshou050608/UniXNU-sm8475-common.
- Reference baselines: QPRS-6/iPadOS18-liuqin, UniXNU-sheng, UniXNU-xiaomipad8pro, and yzddmr6/linux-sm8450-liuqin.

### Configuration {#configuration-configuration}

- board.toml selects soc = SM8475, soc\_source = sm8475, os\_profile = macos-27.3-26C5035r, and Slice 1 minimal components.
- configs/liuqin\_macos\_defconfig merges arch, sm8475, and macos fragments.

### Procedure {#configuration-procedure}

- Run unixnu status --json -D . with UniXNU-sm8475-common resolved.
- Run scripts/porting-record.py check --device . in CI or Linux VM on every change.

### Development findings {#configuration-findings}

- Target unit is 8 GB RAM / 256 GB UFS currently running stock HyperOS 3.0.7; panel vendor \(CSOT vs TM\) will be confirmed via /proc/cmdline once hardware is in hand.
- All OS-independent verification \(Format 2 resolution, dtc compilation, porting-record check\) runs in CI/Linux VM to avoid metered host traffic.

### Completion criteria {#configuration-completion}

- unixnu status --json and porting-record.py check pass cleanly.
- All Phase 1-5 component selections and dependencies are declared and mapped to areas.

### Current limits {#configuration-limits}

- Slice 1 minimal configuration only; storage, GPU, input, wireless, audio, and power components are staged for Phases 3-5.

### Next action {#configuration-next_action}

- Keep configuration and porting.toml validated automatically as Phase 2 patches land.

### Evidence {#configuration-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`planned`

### Hardware and dependencies {#firmware-inputs}

- Project-Silicium/Mu-Silicium UEFI framework.
- 1696108518/UniXNU-liuqin docs/vendor-inputs.md \(154 stock UEFI inputs and uefiplat.cfg\) and UniXNU-xiaomipad8pro pianoPkg reference.

### Configuration {#firmware-configuration}

- board.toml \[firmware\] declares Mu-Silicium target Platforms/Xiaomi/liuqinPkg/liuqin.dsc with UNIXNU=1.

### Procedure {#firmware-procedure}

- Author liuqinPkg for Mu-Silicium using stock HyperOS 3.0.7 UEFI inputs and DarwinBoot modules.
- Build SILICIUM\_UEFI.fd and verify EL1 handoff via fastboot boot.

### Development findings {#firmware-findings}

- Target device is on stock HyperOS 3.0.7 with no pre-existing UniXNU UEFI image, so a repeatable Mu-Silicium liuqinPkg build path is required.

### Completion criteria {#firmware-completion}

- Mu-Silicium builds SILICIUM\_UEFI.fd for liuqin with DarwinBoot and hands off to xnu-12377.

### Current limits {#firmware-limits}

- liuqinPkg DSC/FDF/memory map has not yet been authored or built.

### Next action {#firmware-next_action}

- Start Phase 2A: draft Mu-Silicium liuqinPkg configuration from 1696108518/UniXNU-liuqin uefiplat.cfg and UniXNU-xiaomipad8pro pianoPkg.

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8475 1x Cortex-X2 + 3x Cortex-A710 + 4x Cortex-A510 topology, GICv3 \(0x17100000/0x17180000\), 19.2 MHz arch timer, PSCI 1.0 SMC.

### Configuration {#cpu-configuration}

- Shared CPU/GIC/timer nodes live in UniXNU-sm8475-common dts/sm8475.dtsi.
- board.toml \[payload\] sets cpus=1 for initial Slice 1 bring-up.

### Procedure {#cpu-procedure}

- Port minimal SM8475 CPU/SMP patches for xnu-12377 into UniXNU-sm8475-common patches/xnu-12377/series.
- Boot with cpus=1 first, then enable full 8-core PSCI CPU\_ON.

### Development findings {#cpu-findings}

- QPRS-6/iPadOS18-liuqin verified 8-core SM8475 and PSCI SYSTEM\_OFF on Darwin 24; xnu-12377 alignment is required for macOS 27.3.

### Completion criteria {#cpu-completion}

- All 8 CPU cores online under xnu-12377 macos-27.3-26C5035r with stable timer and interrupts.

### Current limits {#cpu-limits}

- No xnu-12377 boot test performed on hardware yet.

### Next action {#cpu-next_action}

- Compare UniXNU-sm8550-common patches/xnu-12377/native-smp-secondary.patch with SM8475 requirements.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

Components: `RamBlock`, `AppleKeyStoreState`, `SoftwareAES`.

### Hardware and dependencies {#memory-inputs}

- 8 GB Xiaomi Pad 6 Pro stock ABL /memory layout and 62 reserved-memory regions from QPRS-6/iPadOS18-liuqin and mainline sm8475-xiaomi-liuqin.dts.

### Configuration {#memory-configuration}

- dts/liuqin.dts exposes single contiguous 5 GiB DRAM Bank 4 \(memory@840000000, size 0x140000000\) and marks all other banks and firmware regions no-map.
- board.toml \[payload\] sets dram\_size = 0x140000000.

### Procedure {#memory-procedure}

- Compile dts/liuqin.dts with dtc including UniXNU-sm8475-common/dts.
- Verify XNU VM initialization and pmap bootstrap on 5 GiB window under xnu-12377.

### Development findings {#memory-findings}

- dtc compiles dts/liuqin.dts into an 8.7 KiB DTB; 8 duplicate unit-address warnings in reserved-memory inherited from QPRS-6/iPadOS18-liuqin should be deduplicated cleanly.

### Completion criteria {#memory-completion}

- xnu-12377 completes arm\_vm\_init and pmap\_bootstrap without memory corruption or reserved-region overlap.

### Current limits {#memory-limits}

- Only 5 GiB contiguous Bank 4 is exposed on the 8 GB unit.

### Next action {#memory-next_action}

- Clean up duplicate reserved-memory unit-address warnings in dts/liuqin.dts and verify ADT generation.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- SM8475 UFS host controller at 0x1d84000 \(stream-id 0xe0, SPI 265\) and 256 GB UFS GPT layout.

### Configuration {#storage-configuration}

- dts/liuqin.dts enables &amp;ufs with SM8475 GCC/SMMU/IRQ properties.

### Procedure {#storage-procedure}

- Integrate SM8475 UFS storage driver for xnu-12377 in Phase 3.
- Verify APFS macOS 27.3 OS/SystemOS/Data volume mount without corrupting stock Android partitions.

### Development findings {#storage-findings}

- QPRS-6/iPadOS18-liuqin verified APFS boot on liuqin UFS under Darwin 24.

### Completion criteria {#storage-completion}

- macOS 27.3 boots from internal UFS APFS volumes and survives reboot.

### Current limits {#storage-limits}

- Not yet enabled in Slice 1 kernel defconfig.

### Next action {#storage-next_action}

- Defer until Phase 2 Slice 1 GOP console boot succeeds.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- Novatek NT36532 2880x1800@120Hz dual-DSI + DSC panel and Kinetic KTZ8866 backlight on i2c1 \(yzddmr6/linux-sm8450-liuqin\).

### Configuration {#display-configuration}

- Phase 2 uses UEFI GOP framebuffer console \(0xb8000000, 1800x2880\) with -v serial=0.

### Procedure {#display-procedure}

- Verify GOP verbose console output in Phase 2.
- Wire native display timing and KTZ8866 brightness slider into macOS Display services in Phases 4-5.

### Development findings {#display-findings}

- QPRS-6/iPadOS18-liuqin confirmed KTZ8866 responds on i2c1, while system brightness slider integration remains open.

### Completion criteria {#display-completion}

- 120 Hz desktop scanout and working macOS brightness control.

### Current limits {#display-limits}

- GOP framebuffer only in Slice 1; native DSI/DSC and brightness slider pending.

### Next action {#display-next_action}

- Validate GOP handoff in Phase 2.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Novatek NT36532 SPI touch \(QUP0 SE4 0x990000, IRQ gpio21, CSOT/TM firmware variants\), PM8350 keys, and Nanosic WN8030 magnetic keyboard/trackpad \(yzddmr6/linux-sm8450-liuqin\).

### Configuration {#input-configuration}

- dts/liuqin.dts carries liuqin-touch \(disabled for Slice 1\) and pong-buttons nodes.

### Procedure {#input-procedure}

- Confirm panel vendor \(CSOT vs TM\) from /proc/cmdline when hardware is available.
- Port NT36532 touch and Nanosic WN8030 keyboard/trackpad HID drivers in Phases 3 and 5.

### Development findings {#input-findings}

- persist.img screenColorCal\_panelInfo.txt contains calibration ID 89907d rather than explicit CSOT/TM label; panel vendor check is deferred to /proc/cmdline on device.

### Completion criteria {#input-completion}

- Touchscreen, Nanosic WN8030 magnetic keyboard/trackpad, and hardware buttons work in macOS.

### Current limits {#input-limits}

- All input drivers disabled in Slice 1.

### Next action {#input-next_action}

- Bring up USB Host input and NT36532 touch in Phase 3, then Nanosic WN8030 in Phase 5.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 730 GPU, QPRS-6/iPadOS18-liuqin Turnip Darwin backend and Mesa 26.2.6 delta, and upstream UniXNU/AdrenoMetal.

### Configuration {#gpu-configuration}

- GPU acceleration is omitted from Slice 1 archives and scheduled for Phase 4.

### Procedure {#gpu-procedure}

- Port Adreno 730 kernel user client and Turnip Darwin backend to xnu-12377 and UniXNU/AdrenoMetal.
- Verify macOS WindowServer Metal compositing and WebGL rendering.

### Development findings {#gpu-findings}

- Adreno 730 Metal rendering is proven on liuqin under Darwin 24 \(QPRS-6/iPadOS18-liuqin\); ABI alignment with xnu-12377 and macOS Metal is the main Phase 4 task.

### Completion criteria {#gpu-completion}

- Hardware-accelerated Metal desktop compositing on macOS 27.3 without GPU hang.

### Current limits {#gpu-limits}

- Not yet integrated in Slice 1.

### Next action {#gpu-next_action}

- Begin Phase 4 once Phase 3 boots macOS desktop over GOP.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- QCA6490 Wi-Fi \(PCIe0, gpio80/204, perst/clkreq/wake 94/95/96, ath11k\) and QCA Bluetooth.

### Configuration {#network-configuration}

- dts/liuqin.dts enables &amp;pcie0 with verified SM8475 PHY initialization sequence and QCA6490 GPIOs.

### Procedure {#network-procedure}

- Port QCA6490 ath11k PCIe/SMMU driver and QCA Bluetooth transport in Phase 5.

### Development findings {#network-findings}

- QPRS-6/iPadOS18-liuqin and UniXNU-pong share the same QCA6490 PCIe0/SMMU bring-up path.

### Completion criteria {#network-completion}

- Wi-Fi associates and transfers data reliably under macOS 27.3; Bluetooth HID connects.

### Current limits {#network-limits}

- Disabled in Slice 1.

### Next action {#network-next_action}

- Defer to Phase 5 after desktop and GPU bring-up.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- SM8475 ADSP / AudioReach, CS35L41/CS35L63 quad speakers, single microphone, and mainline Xiaomi-Pad-6-Pro-tplg.bin.

### Configuration {#audio-configuration}

- Not yet configured in Slice 1.

### Procedure {#audio-procedure}

- Adapt ADSP/AudioReach and speaker amp initialization to macOS CoreAudio in Phase 5.

### Development findings {#audio-findings}

- yzddmr6/xiaomipad-6pro-mainline confirms quad speakers and single mic firmware/topology.

### Completion criteria {#audio-completion}

- Audible PCM output on speakers and working microphone capture in macOS.

### Current limits {#audio-limits}

- Not yet implemented.

### Next action {#audio-next_action}

- Defer to Phase 5.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PSCI SYSTEM\_OFF, PMIC/ADSP-GLINK battery reporting, and USB-PD charging.

### Configuration {#power-configuration}

- Not yet enabled in Slice 1 defconfig.

### Procedure {#power-procedure}

- Port PSCI SYSTEM\_OFF clean shutdown in Phase 3, then battery and charging telemetry in Phase 5.

### Development findings {#power-findings}

- QPRS-6/iPadOS18-liuqin verified clean PSCI SYSTEM\_OFF shutdown on liuqin.

### Completion criteria {#power-completion}

- Clean macOS shutdown, accurate battery percentage, and USB-PD charging status.

### Current limits {#power-limits}

- Pending Phases 3 and 5.

### Next action {#power-next_action}

- Port PSCI shutdown patch alongside Phase 3 storage bring-up.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

### Hardware and dependencies {#packaging-inputs}

- UniXNU payload/bootimg packaging pipeline and macos-27.3-26C5035r IPSW components.

### Configuration {#packaging-configuration}

- board.toml \[payload\] configures 160 MiB LIUQINESP volume for RAM boot testing.

### Procedure {#packaging-procedure}

- Assemble Slice 1 RAM boot image once Phase 2 kernel and Mu-Silicium UEFI build succeed.

### Development findings {#packaging-findings}

- Using fastboot boot RAM images in Phase 2 avoids repartitioning stock HyperOS 3.0.7 during early bring-up.

### Completion criteria {#packaging-completion}

- Repeatable boot image assembly producing a fastboot-bootable image.

### Current limits {#packaging-limits}

- No boot image built yet.

### Next action {#packaging-next_action}

- Complete Phase 2 kernel and UEFI firmware build definitions.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- GOP verbose console \(-v serial=0 debug=0x14e\) and 1696108518/UniXNU-liuqin USB CDC-ACM debug port reference.

### Configuration {#diagnostics-configuration}

- board.toml \[payload\].kernel\_args enables verbose GOP console diagnostics.

### Procedure {#diagnostics-procedure}

- Capture GOP boot logs first; port USB CDC-ACM debug patch to xnu-12377 if early-boot hangs occur before console output.

### Development findings {#diagnostics-findings}

- 1696108518/UniXNU-liuqin provides a verified host-side USB CDC-ACM capture design if GOP output is unavailable.

### Completion criteria {#diagnostics-completion}

- Repeatable kernel boot log capture on liuqin.

### Current limits {#diagnostics-limits}

- USB CDC-ACM debug patch not yet ported to xnu-12377.

### Next action {#diagnostics-next_action}

- Use GOP verbose console for Phase 2 initial boot test.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
