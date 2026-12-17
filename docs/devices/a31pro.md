# ZTE A31 Pro \(A2022H / P875A02\), Qualcomm SM8350 / Lahaina

[guojunc3/UniXNU-zte-a31pro](https://github.com/guojunc3/UniXNU-zte-a31pro)

<div v-pre>

ZTE A31 Pro \(A2022H / P875A02\) SM8350 single-core XNU bring-up. S119 native-only no-AES image written and read back; its boot outcome awaits a matching screen/UART record. Subsystem completion is not claimed.

Source record: [porting.toml](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/44173536a754eef69a065e996a1bcc908c19e771/porting.toml), `44173536a754eef69a065e996a1bcc908c19e771`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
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

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- SM8350 board inputs and the pinned ipados-17.7.11-21H461 native-only build; see root project hardware and bring-up records.

### Configuration {#configuration-configuration}

- board.toml replaces components and archive tasks to omit SoftwareAES; a31pro\_defconfig unsets XNU\_NATIVE\_AES, XNU\_NATIVE\_UFS and XNU\_NATIVE\_ADRENO.
- Unset directives occupy complete lines because unixnu.config.parse\_config uses re.fullmatch; explanation comments must be separate lines.

### Procedure {#configuration-procedure}

- Parse the device defconfig and actual built .config with the pinned upstream unixnu.config.parse\_config; assert all three settings are false.
- Extract live FAT kernel/ADT/config from the exact vendor\_boot image and hash them; do not infer the kernel from a filename or deleted FAT strings.

### Development findings {#configuration-findings}

- The old SoftwareAES fallback contained 22 external absolute IOAESAccelerator bindings to unmapped original-image addresses; the S119 no-AES kernel has zero external absolute symbols and no NativeAES/IOAESAccelerator symbols.
- S119 kernel SHA256 1245820b531bceeb2019f6f8c3405921525492687e87cedb8911250283172498 matches its build output exactly. The device configuration comment-format correction does not change the three effective values in the already built kernel.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- This area records the minimal bring-up configuration, not complete component coverage or a successful OS boot. The actual UEFI source-to-FD chain is still incomplete.

### Next action {#configuration-next_action}

- Capture the current clean S119 boot screen/UART and bind the first actual failure or next independent return checkpoint to the exact image SHA.

### Evidence {#configuration-evidence}

- `source`: [Canonical full-line disabled settings; explanations separated from directives.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/44173536a754eef69a065e996a1bcc908c19e771/configs/a31pro_defconfig)
- `source`: [Component and archive replacements omit SoftwareAES; root project reports/bringup-20261118-repair/ holds per-image/device logs, without a boot-success claim.](https://github.com/guojunc3/UniXNU-zte-a31pro/blob/44173536a754eef69a065e996a1bcc908c19e771/board.toml)

## Firmware and boot {#firmware}

`planned`

### Hardware and dependencies {#firmware-inputs}

- Identify the firmware and boot hardware, resources and existing component interfaces for this board.

### Configuration {#firmware-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for firmware and boot.

### Procedure {#firmware-procedure}

- Follow the firmware and boot stage in the porting guide and record the actual commands.

### Development findings {#firmware-findings}

- Collect the first firmware and boot observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#firmware-next_action}

- Inventory the required firmware and boot inputs before implementation.

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

### Hardware and dependencies {#cpu-inputs}

- Identify the cpu and interrupts hardware, resources and existing component interfaces for this board.

### Configuration {#cpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for cpu and interrupts.

### Procedure {#cpu-procedure}

- Follow the cpu and interrupts stage in the porting guide and record the actual commands.

### Development findings {#cpu-findings}

- Collect the first cpu and interrupts observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#cpu-next_action}

- Inventory the required cpu and interrupts inputs before implementation.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- Identify the memory and dma hardware, resources and existing component interfaces for this board.

### Configuration {#memory-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for memory and dma.

### Procedure {#memory-procedure}

- Follow the memory and dma stage in the porting guide and record the actual commands.

### Development findings {#memory-findings}

- Collect the first memory and dma observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#memory-next_action}

- Inventory the required memory and dma inputs before implementation.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- Identify the storage and root hardware, resources and existing component interfaces for this board.

### Configuration {#storage-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for storage and root.

### Procedure {#storage-procedure}

- Follow the storage and root stage in the porting guide and record the actual commands.

### Development findings {#storage-findings}

- Collect the first storage and root observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#storage-next_action}

- Inventory the required storage and root inputs before implementation.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- Identify the display hardware, resources and existing component interfaces for this board.

### Configuration {#display-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for display.

### Procedure {#display-procedure}

- Follow the display stage in the porting guide and record the actual commands.

### Development findings {#display-findings}

- Collect the first display observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#display-next_action}

- Inventory the required display inputs before implementation.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Identify the input hardware, resources and existing component interfaces for this board.

### Configuration {#input-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for input.

### Procedure {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### Development findings {#input-findings}

- Collect the first input observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#input-next_action}

- Inventory the required input inputs before implementation.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Identify the gpu hardware, resources and existing component interfaces for this board.

### Configuration {#gpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for gpu.

### Procedure {#gpu-procedure}

- Follow the gpu stage in the porting guide and record the actual commands.

### Development findings {#gpu-findings}

- Collect the first gpu observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#gpu-next_action}

- Inventory the required gpu inputs before implementation.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Identify the network hardware, resources and existing component interfaces for this board.

### Configuration {#network-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for network.

### Procedure {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### Development findings {#network-findings}

- Collect the first network observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#network-next_action}

- Inventory the required network inputs before implementation.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Identify the audio hardware, resources and existing component interfaces for this board.

### Configuration {#audio-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for audio.

### Procedure {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### Development findings {#audio-findings}

- Collect the first audio observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#audio-next_action}

- Inventory the required audio inputs before implementation.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Identify the power hardware, resources and existing component interfaces for this board.

### Configuration {#power-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for power.

### Procedure {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.

### Development findings {#power-findings}

- Collect the first power observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#power-next_action}

- Inventory the required power inputs before implementation.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

### Hardware and dependencies {#packaging-inputs}

- Identify the image assembly hardware, resources and existing component interfaces for this board.

### Configuration {#packaging-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for image assembly.

### Procedure {#packaging-procedure}

- Follow the image assembly stage in the porting guide and record the actual commands.

### Development findings {#packaging-findings}

- Collect the first image assembly observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#packaging-next_action}

- Inventory the required image assembly inputs before implementation.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- Identify the diagnostics hardware, resources and existing component interfaces for this board.

### Configuration {#diagnostics-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for diagnostics.

### Procedure {#diagnostics-procedure}

- Follow the diagnostics stage in the porting guide and record the actual commands.

### Development findings {#diagnostics-findings}

- Collect the first diagnostics observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Hardware inputs and implementation are pending for this A31 Pro board.

### Next action {#diagnostics-next_action}

- Inventory the required diagnostics inputs before implementation.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
