# Xiaomi 13 \(fuxi, SM8550\) - personal dual-boot port \(Dogharness\)

[Dogharness/UniXNU-fuxi](https://github.com/Dogharness/UniXNU-fuxi)

<div v-pre>

Xiaomi 13 \(fuxi, SM8550\) personal dual-boot port, iPadOS 27 + macOS 27.3

Source record: [porting.toml](https://github.com/Dogharness/UniXNU-fuxi/blob/0411711688f320061e226c5736278fb5c36461d0/porting.toml), `0411711688f320061e226c5736278fb5c36461d0`.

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

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Identify the SoC, target OS profiles \(ipados-27.0.1-24A446 default, optional macos-27.3-26C5035r override\), security state \(SoftwareAES, AppleKeyStoreState\), and optional Apple ID compatibility \(apple\_auth\_compat\).

### Configuration {#configuration-configuration}

- Record board.toml fields, \[arch\] page\_size = 16384, OS profile overrides, DTS properties, and defconfig selections \(example\_defconfig and optional example\_4k\_defconfig\).

### Procedure {#configuration-procedure}

- Follow the configuration stage in the porting guide and record the actual commands.

### Development findings {#configuration-findings}

- Collect the first configuration observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component and dependency has a record; status shows the intended overrides, security/Apple ID settings, and patch order.

### Current limits {#configuration-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#configuration-next_action}

- Inventory the required configuration, OS profile, and security inputs before implementation.

### Evidence {#configuration-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Identify the UEFI firmware checkout, DarwinBoot handoff, stock firmware archive, and proprietary firmware inputs for this board.

### Configuration {#firmware-configuration}

- Record board.toml \[firmware\] fields, \[firmware.image\] pins, and proprietary-files.txt hashes.

### Procedure {#firmware-procedure}

- Follow the firmware and boot stage in the porting guide and record the actual commands.

### Development findings {#firmware-findings}

- Collect the first firmware and boot observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU via DarwinBoot, publishes the framebuffer, and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#firmware-next_action}

- Inventory the required firmware and boot inputs before implementation.

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Identify the CPU topology, MPIDR affinities, GICv3 ranges, generic timer frequency, and PSCI method for this board.

### Configuration {#cpu-configuration}

- Record the board DTS CPU nodes, ArmDTPlatform/ArmCpu wiring, and defconfig values.

### Procedure {#cpu-procedure}

- Follow the CPU and interrupts stage in the porting guide and record the actual commands.

### Development findings {#cpu-findings}

- Collect the first CPU and interrupts observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#cpu-next_action}

- Inventory the required CPU and interrupts inputs before implementation.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- Identify the DRAM memory map, reserved regions, and SMMU stream IDs for hybrid 16 KiB CPU + 4 KiB GPU SMMU page tables \(with optional 4 KiB CPU mode via \*\_4k\_defconfig\).

### Configuration {#memory-configuration}

- Record \[arch\] page\_size = 16384, CONFIG\_XNU\_ARM64\_16K\_PAGES=y, ArmSmmu4K stream ownership, and reserved memory nodes in board.dts.

### Procedure {#memory-procedure}

- Follow the memory and DMA stage in the porting guide and record the actual commands.

### Development findings {#memory-findings}

- Collect the first memory, hybrid page-table, and SMMU observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for, 16 KiB CPU + 4 KiB GPU SMMU hybrid translation operates cleanly, and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#memory-next_action}

- Inventory the memory map, reserved carveouts, and SMMU contexts before implementation.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- Identify the storage controller, userdata partition geometry, and root verification inputs \(such as RamBlock and VerifiedRoot\) for this board.

### Configuration {#storage-configuration}

- Record the board.toml \[userdata\] geometry, UFS DTS properties, and storage defconfig values.

### Procedure {#storage-procedure}

- Follow the storage and root stage in the porting guide and record the actual commands.

### Development findings {#storage-findings}

- Collect the first storage and root observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#storage-next_action}

- Inventory the required storage and root inputs before implementation.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Identify the UEFI GOP framebuffer handoff, DPU scanout geometry, backlight control, and optional QcomIris hardware video codec inputs for this board.

### Configuration {#display-configuration}

- Record the GopFramebuffer wiring, panel resolution/format properties, and optional QcomIris firmware staging.

### Procedure {#display-procedure}

- Follow the display stage in the porting guide and record the actual commands.

### Development findings {#display-findings}

- Collect the first display observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#display-next_action}

- Inventory the required display inputs before implementation.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Identify the touch controller, bus wiring \(SPI/I2C\), GPIO interrupts, and physical button mappings for this board.

### Configuration {#input-configuration}

- Record the board.toml ADT button properties, touch firmware pin, and HID driver configuration.

### Procedure {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### Development findings {#input-findings}

- Collect the first input observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#input-next_action}

- Inventory the required input hardware and firmware inputs before implementation.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

Components: `Adreno740`, `NativeMetal`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Identify the Adreno GPU, GMU firmware, ZAP shader, power policy, and NativeMetal mainline userspace driver inputs \(noting AdrenoMetal / m2v only as deprecated fallback\).

### Configuration {#gpu-configuration}

- Record \[payload.runtime\] gpu\_backend = native, NativeMetal/Adreno740 component selection, and GPU SMMU 4 KiB page-table configuration.

### Procedure {#gpu-procedure}

- Follow the GPU stage in the porting guide and record the actual commands.

### Development findings {#gpu-findings}

- Collect the first GPU and NativeMetal observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#gpu-completion}

- GPU submissions complete over 4 KiB SMMU mappings, fence/shared-event handling is correct, a known image renders, and NativeMetal presents it cleanly.

### Current limits {#gpu-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#gpu-next_action}

- Inventory the required GPU, GMU, and firmware inputs before implementation.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Identify the Wi-Fi \(for example Ath12kWifi\), Bluetooth \(QcaBluetooth\), USB \(QcomDwc3\), and optional cellular baseband \(QcomSdx70Baseband\) hardware and firmware for this board.

### Configuration {#network-configuration}

- Record board.toml network component selections, PCIe/UART/modem DTS properties, and firmware manifests.

### Procedure {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### Development findings {#network-findings}

- Collect the first network observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#network-next_action}

- Inventory the required network and optional cellular modem inputs before implementation.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

Components: `NativeIOA2Audio`.

### Hardware and dependencies {#audio-inputs}

- Identify the ADSP/AudioReach backend, speaker/headphone codecs, microphone routes, NativeIOA2Audio \(IOAudio2Device\) integration on iPadOS 27, and optional CoreAudio HAL plug-in for macOS.

### Configuration {#audio-configuration}

- Record NativeIOA2Audio component selection, IOAudio2Family prelink root, and board PCM/DSP routing.

### Procedure {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### Development findings {#audio-findings}

- Collect the first audio observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop cleanly.

### Current limits {#audio-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#audio-next_action}

- Inventory the required audio DSP, codec, and routing inputs before implementation.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Identify the PMIC, RPMh rails, battery manager, thermal sensors, and sleep/reset controls for this board.

### Configuration {#power-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for power.

### Procedure {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.

### Development findings {#power-findings}

- Collect the first power observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#power-next_action}

- Inventory the required power inputs before implementation.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Identify the kernel prelink closure \(XnuPrelink\), runtime Data seed workflow, payload volume budget, and boot image limits for this board.

### Configuration {#packaging-configuration}

- Record \[package\], \[payload\], \[payload.runtime\], and \[bootimg\] settings in board.toml and verify scripts/package.sh --dry-run.

### Procedure {#packaging-procedure}

- Follow the image assembly stage in the porting guide and record the actual commands.

### Development findings {#packaging-findings}

- Collect the first image assembly observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#packaging-next_action}

- Inventory the required image assembly inputs before implementation.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- Identify the diagnostics hardware, serial/log export path, and host/device verification scripts for this board.

### Configuration {#diagnostics-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for diagnostics.

### Procedure {#diagnostics-procedure}

- Follow the diagnostics stage in the porting guide and record the actual commands.

### Development findings {#diagnostics-findings}

- Collect the first diagnostics observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#diagnostics-next_action}

- Inventory the required diagnostics inputs before implementation.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
