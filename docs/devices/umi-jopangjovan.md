# Xiaomi Mi 10 standalone UniXNU bring-up \(JopangJovan\)

[JopangJovan/UniXNU-umi](https://github.com/JopangJovan/UniXNU-umi)

<div v-pre>

Standalone UniXNU migration. Early source-built XNU checkpoints are observed on UMI; full kernel boot remains incomplete. HakiOS results are reference evidence only.

Source record: [porting.toml](https://github.com/JopangJovan/UniXNU-umi/blob/cc1cdff2ef87ff4d1c346f9f6eea2f4ef9b26442/porting.toml), `cc1cdff2ef87ff4d1c346f9f6eea2f4ef9b26442`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU arm64 profile, stock UMI DTB and pinned SM8250 platform source.

### Configuration {#configuration-configuration}

- Format 2 board; iPadOS 17.7.11 / Darwin 23.6; umi\_defconfig; cpus=1.

### Procedure {#configuration-procedure}

- Run ./unixnu defconfig umi\_defconfig -D ../UniXNU-umi and ./unixnu status --json.

### Development findings {#configuration-findings}

- The layered arch/SoC/OS/device configuration resolves successfully with a local development SoC override. Remote feed pins the published SoC commit.

### Completion criteria {#configuration-completion}

- configuration is complete only after its hardware checkpoints are recorded with source/image identities.

### Current limits {#configuration-limits}

- configuration: no standalone UniXNU hardware result yet.

### Next action {#configuration-next_action}

- Resolve the pinned feed without local overrides and build the kernel after toolchain installation.

### Evidence {#configuration-evidence}

- `source`: [Standalone board and firmware interfaces implemented; host checks documented separately.](https://github.com/JopangJovan/UniXNU-umi/blob/cc1cdff2ef87ff4d1c346f9f6eea2f4ef9b26442/BRINGUP.md)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- UMI firmware source 72279e8ff783bd108255097185415902d5c1f77e; 309 locally extracted UMI XBL files recorded by hash in the firmware repository.

### Configuration {#firmware-configuration}

- FD 0x9fc00000 + 0x300000; 1080x2340 GOP; board-local SEC entry-argument HOB; UniXNU/DarwinBoot/ramdisk/FAT modules.

### Procedure {#firmware-procedure}

- ./unixnu firmware; ./unixnu package; ./unixnu bootimg --ramdisk &lt;smoke FAT payload&gt;.

### Development findings {#firmware-findings}

- DEBUG firmware builds. The reduced module set reaches the UniXNU menu and launches HelloPayload on UMI. RESULT PASS 0 passed 0 failed confirms basic EFI launch only.

### Completion criteria {#firmware-completion}

- firmware is complete only after its hardware checkpoints are recorded with source/image identities.

### Current limits {#firmware-limits}

- Local vendor files are not distributed. Device menu, FAT initrd discovery, basic EFI launch, XNU entry and several early initialization checkpoints are observed; full kernel boot remains unverified.

### Next action {#firmware-next_action}

- Temporarily boot the standalone XNU diagnostic image and capture its last progress stage.

### Evidence {#firmware-evidence}

- `source`: [Standalone board and firmware interfaces implemented; host checks documented separately.](https://github.com/JopangJovan/UniXNU-umi/blob/cc1cdff2ef87ff4d1c346f9f6eea2f4ef9b26442/BRINGUP.md)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Stock affinities 0x000 through 0x700; GICD 0x17a00000; GICR 0x17a60000; stride 0x20000; 19.2 MHz timer; PSCI SMC.

### Configuration {#cpu-configuration}

- Enable only cpu0; retain disabled secondary topology and E/P tags for later qualification.

### Procedure {#cpu-procedure}

- scripts/check-hardware.py --stock-dtb /path/to/umi.dtb

### Development findings {#cpu-findings}

- The host check confirms CPU affinities, GIC resources, timer rate and PSCI match stock; ADT conversion succeeds.

### Completion criteria {#cpu-completion}

- cpu is complete only after its hardware checkpoints are recorded with source/image identities.

### Current limits {#cpu-limits}

- Timer delivery, PSCI startup and IPIs have not been tested in UniXNU on this device.

### Next action {#cpu-next_action}

- Boot a source-built kernel and confirm timer ticks before enabling secondaries.

### Evidence {#cpu-evidence}

- `source`: [Standalone board and firmware interfaces implemented; host checks documented separately.](https://github.com/JopangJovan/UniXNU-umi/blob/cc1cdff2ef87ff4d1c346f9f6eea2f4ef9b26442/BRINGUP.md)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Stock bank 0xc0000000+0xc0000000 and UMI XBL low-memory reservations.

### Configuration {#memory-configuration}

- Contiguous 3 GiB ADT handoff bank; DarwinBoot owned-memory request 512 MiB. Firmware reserves DDR hole and boot initrd/FDT arena.

### Procedure {#memory-procedure}

- Compile hardware DTS; convert ADT; inspect firmware memory map before kernel handoff.

### Development findings {#memory-findings}

- The stock tree has discontiguous RAM and must not be passed wholesale to the common one-bank ADT generator.

### Completion criteria {#memory-completion}

- memory is complete only after its hardware checkpoints are recorded with source/image identities.

### Current limits {#memory-limits}

- Actual DarwinBoot window allocation and DMA mappings have not been observed on hardware.

### Next action {#memory-next_action}

- Capture firmware memory map and DarwinBoot owned-window address.

### Evidence {#memory-evidence}

- `source`: [Standalone board and firmware interfaces implemented; host checks documented separately.](https://github.com/JopangJovan/UniXNU-umi/blob/cc1cdff2ef87ff4d1c346f9f6eea2f4ef9b26442/BRINGUP.md)

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- Stock UMI DTB and local Xiaomi SM8250 4.19 source at ../../workspace/xiaomi\_sm8250, revision 4ae1f1e4c89ce26c09846655da746e2e7cd38901; see reports/hardware-inputs.json.

### Configuration {#storage-configuration}

- UFSHCI 0x1d84000/0x3000, ICE 0x1d90000/0x8000, QMP-v4 PHY 0x1d87000/0xe00, two lanes and 19.2 MHz reference clock. No XNU UFS driver is selected yet.

### Procedure {#storage-procedure}

- Complete storage adaptation after CPU, timer and firmware handoff are device-qualified.

### Development findings {#storage-findings}

- The vendor 4.19 board source confirms the UMI Kona UFS register, clock, reset and rail wiring. Its UFS node does not declare SMMU stream IDs; qcom,disable-lpm is commented out. Do not reuse another board's stream IDs or SM8550 clock values.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- No UMI runtime SMMU stream/context capture, native XNU UFS implementation, block read or root mount has been verified.

### Next action {#storage-next_action}

- Continue XNU entry diagnosis; then implement UmiUfs in the device-owned source tree using the recorded 4.19 hardware facts.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- UMI display hardware information from the stock DTB and extracted firmware; UniXNU OS ABI adaptation remains required.

### Configuration {#display-configuration}

- display: no peripheral driver enabled in the initial single-core bring-up.

### Procedure {#display-procedure}

- Complete display adaptation after CPU, timer and firmware handoff are device-qualified.

### Development findings {#display-findings}

- display: HakiOS hardware behavior is reference evidence only; no binary ABI compatibility assumed.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- display: no standalone UniXNU hardware result yet.

### Next action {#display-next_action}

- Inspect the UniXNU display interface and build a UMI-specific implementation without editing shared templates.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- UMI input hardware information from the stock DTB and extracted firmware; UniXNU OS ABI adaptation remains required.

### Configuration {#input-configuration}

- input: no peripheral driver enabled in the initial single-core bring-up.

### Procedure {#input-procedure}

- Complete input adaptation after CPU, timer and firmware handoff are device-qualified.

### Development findings {#input-findings}

- input: HakiOS hardware behavior is reference evidence only; no binary ABI compatibility assumed.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- input: no standalone UniXNU hardware result yet.

### Next action {#input-next_action}

- Inspect the UniXNU input interface and build a UMI-specific implementation without editing shared templates.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- UMI gpu hardware information from the stock DTB and extracted firmware; UniXNU OS ABI adaptation remains required.

### Configuration {#gpu-configuration}

- gpu: no peripheral driver enabled in the initial single-core bring-up.

### Procedure {#gpu-procedure}

- Complete gpu adaptation after CPU, timer and firmware handoff are device-qualified.

### Development findings {#gpu-findings}

- gpu: HakiOS hardware behavior is reference evidence only; no binary ABI compatibility assumed.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- gpu: no standalone UniXNU hardware result yet.

### Next action {#gpu-next_action}

- Inspect the UniXNU gpu interface and build a UMI-specific implementation without editing shared templates.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- UMI network hardware information from the stock DTB and extracted firmware; UniXNU OS ABI adaptation remains required.

### Configuration {#network-configuration}

- network: no peripheral driver enabled in the initial single-core bring-up.

### Procedure {#network-procedure}

- Complete network adaptation after CPU, timer and firmware handoff are device-qualified.

### Development findings {#network-findings}

- network: HakiOS hardware behavior is reference evidence only; no binary ABI compatibility assumed.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- network: no standalone UniXNU hardware result yet.

### Next action {#network-next_action}

- Inspect the UniXNU network interface and build a UMI-specific implementation without editing shared templates.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- UMI audio hardware information from the stock DTB and extracted firmware; UniXNU OS ABI adaptation remains required.

### Configuration {#audio-configuration}

- audio: no peripheral driver enabled in the initial single-core bring-up.

### Procedure {#audio-procedure}

- Complete audio adaptation after CPU, timer and firmware handoff are device-qualified.

### Development findings {#audio-findings}

- audio: HakiOS hardware behavior is reference evidence only; no binary ABI compatibility assumed.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- audio: no standalone UniXNU hardware result yet.

### Next action {#audio-next_action}

- Inspect the UniXNU audio interface and build a UMI-specific implementation without editing shared templates.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- UMI power hardware information from the stock DTB and extracted firmware; UniXNU OS ABI adaptation remains required.

### Configuration {#power-configuration}

- power: no peripheral driver enabled in the initial single-core bring-up.

### Procedure {#power-procedure}

- Complete power adaptation after CPU, timer and firmware handoff are device-qualified.

### Development findings {#power-findings}

- power: HakiOS hardware behavior is reference evidence only; no binary ABI compatibility assumed.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- power: no standalone UniXNU hardware result yet.

### Next action {#power-next_action}

- Inspect the UniXNU power interface and build a UMI-specific implementation without editing shared templates.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`implemented`

### Hardware and dependencies {#packaging-inputs}

- UniXNU package, UMI FD, stock DTB and a 32 MiB FAT smoke payload.

### Configuration {#packaging-configuration}

- Android boot header v1; gzip firmware with appended UMI DTB; no HakiOS XNUP payload.

### Procedure {#packaging-procedure}

- ./unixnu package; ./unixnu bootimg --ramdisk &lt;smoke FAT payload&gt;.

### Development findings {#packaging-findings}

- The package and Android boot image build; the boot packer checks firmware, shim, DTB and ramdisk bytes.

### Completion criteria {#packaging-completion}

- packaging is complete only after its hardware checkpoints are recorded with source/image identities.

### Current limits {#packaging-limits}

- Smoke payload tests EFI execution only; OS root and persistent Data are not implemented.

### Next action {#packaging-next_action}

- Test the smoke image, then package a source-built XNU when its ABI inputs are available.

### Evidence {#packaging-evidence}

- `source`: [Standalone board and firmware interfaces implemented; host checks documented separately.](https://github.com/JopangJovan/UniXNU-umi/blob/cc1cdff2ef87ff4d1c346f9f6eea2f4ef9b26442/BRINGUP.md)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Stock fastboot and user-observed UEFI screen output.

### Configuration {#diagnostics-configuration}

- -v serial=3 debug=0x14e cpus=1 for initial XNU test.

### Procedure {#diagnostics-procedure}

- Use adb reboot bootloader; use fastboot boot for temporary images.

### Development findings {#diagnostics-findings}

- Firmware menu and basic EFI payload launch were observed on UMI. Timed source-built XNU probes reached MMU enable, initial platform setup, kernel startup, VM setup, serial initialization and KPRINTF startup. No device partitions were flashed.

### Completion criteria {#diagnostics-completion}

- diagnostics is complete only after its hardware checkpoints are recorded with source/image identities.

### Current limits {#diagnostics-limits}

- A later early-platform checkpoint did not return; the full kernel and userspace remain unverified. See reports/kernel-bringup.json.

### Next action {#diagnostics-next_action}

- Verify the physical GOP framebuffer handoff and continue early XNU startup.

### Evidence {#diagnostics-evidence}

- `source`: [Standalone board and firmware interfaces implemented; host checks documented separately.](https://github.com/JopangJovan/UniXNU-umi/blob/cc1cdff2ef87ff4d1c346f9f6eea2f4ef9b26442/BRINGUP.md)

</div>
