# Meizu 21: UniXNU transition with retained Darwin22 kernel and protected APFS root \(XiaoChen8371\)

[XiaoChen8371/unixnu-meizu21](https://github.com/XiaoChen8371/unixnu-meizu21)

<div v-pre>

UniXNU transition: host menu/protocol verified; retained Darwin22 hardware path; r20 not device-tested.

Source record: [porting.toml](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/porting.toml), `6e644239a9c937ec1ffebe17f171a72cfba7a2ec`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `host-verified` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `host-verified` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `host-verified` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `host-verified` |

## Configuration {#configuration}

`host-verified`

### Hardware and dependencies {#configuration-inputs}

- SM8650, retained iOS16.5/Darwin22.5, source pins in unixnu.lock.

### Configuration {#configuration-configuration}

- Format 2 resolves the custom OS profile; inherited Darwin23 archives are explicitly replaced.

### Procedure {#configuration-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#configuration-findings}

- Format 2 resolves the custom OS profile; inherited Darwin23 archives are explicitly replaced.

### Completion criteria {#configuration-completion}

- Replace retained drivers with ABI-audited native component recipes.

### Current limits {#configuration-limits}

- The selected native DarwinBoot source is for review only; stage 1 uses the board protocol adapter.

### Next action {#configuration-next_action}

- Replace retained drivers with ABI-audited native component recipes.

### Evidence {#configuration-evidence}

- `host`: [Format 2 resolves the custom OS profile; inherited Darwin23 archives are explicitly replaced.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/configure.log)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## Firmware and boot {#firmware}

`host-verified`

### Hardware and dependencies {#firmware-inputs}

- Exact r19 DEBUG FD; real UniXNU 04573c5; retained loader SHA0be90c00; physical FB E3940000.

### Configuration {#firmware-configuration}

- DEBUG menu and production bridge compile; the bridge fits the existing embedded-loader slot.

### Procedure {#firmware-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#firmware-findings}

- DEBUG menu and production bridge compile; the bridge fits the existing embedded-loader slot.

### Completion criteria {#firmware-completion}

- Confirm menu and kernel handoff on Meizu21 after the owner returns.

### Current limits {#firmware-limits}

- No r20 hardware boot. Current original firmware sources diverge from the stable binary.

### Next action {#firmware-next_action}

- Confirm menu and kernel handoff on Meizu21 after the owner returns.

### Evidence {#firmware-evidence}

- `host`: [DEBUG menu and production bridge compile; the bridge fits the existing embedded-loader slot.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/packaging-check.json)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- Retained loader uses GICD17100000/GICR17180000, core shift8, and default cpus=1.

### Configuration {#cpu-configuration}

- CPU/interrupt code is preserved in the independent kernel snapshot; no SMP behavior changed.

### Procedure {#cpu-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#cpu-findings}

- CPU/interrupt code is preserved in the independent kernel snapshot; no SMP behavior changed.

### Completion criteria {#cpu-completion}

- Preserve the working primary-core path while auditing native GIC/timer ABI.

### Current limits {#cpu-limits}

- No new native ArmCpu integration or SMP verification.

### Next action {#cpu-next_action}

- Preserve the working primary-core path while auditing native GIC/timer ABI.

### Evidence {#cpu-evidence}

- `source`: [CPU/interrupt code is preserved in the independent kernel snapshot; no SMP behavior changed.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/kernel-snapshot.json)

## Memory and DMA {#memory}

`host-verified`

### Hardware and dependencies {#memory-inputs}

- FD A4000000+400000, payload F0000000+3800000, retained kernel window B0000000..D8000000.

### Configuration {#memory-configuration}

- All firmware file offsets and MemoryMap stay unchanged; bounded parser passes 100000 mutations.

### Procedure {#memory-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#memory-findings}

- All firmware file offsets and MemoryMap stay unchanged; bounded parser passes 100000 mutations.

### Completion criteria {#memory-completion}

- Audit native DarwinBoot placement against 16KiB pages and actual free windows.

### Current limits {#memory-limits}

- QEMU does not establish DMA or SMMU behavior on SM8650.

### Next action {#memory-next_action}

- Audit native DarwinBoot placement against 16KiB pages and actual free windows.

### Evidence {#memory-evidence}

- `host`: [All firmware file offsets and MemoryMap stay unchanged; bounded parser passes 100000 mutations.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/xnup-r20-test.log)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## Storage and root {#storage}

`implemented`

### Hardware and dependencies {#storage-inputs}

- Existing UFS/APFS root and cryptex occupy protected super; boot\_a must remain intact.

### Configuration {#storage-configuration}

- Packaging carries forward the exact small root ramdisk and meizu\_ufs/root\_apfs arguments.

### Procedure {#storage-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#storage-findings}

- Packaging carries forward the exact small root ramdisk and meizu\_ufs/root\_apfs arguments.

### Completion criteria {#storage-completion}

- After menu validation, confirm existing root still mounts; keep super immutable.

### Current limits {#storage-limits}

- No root-image transformation, new partition geometry, userdata recipe or storage hardware test.

### Next action {#storage-next_action}

- After menu validation, confirm existing root still mounts; keep super immutable.

### Evidence {#storage-evidence}

- `source`: [Packaging carries forward the exact small root ramdisk and meizu\_ufs/root\_apfs arguments.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/inputs.json)

## Display {#display}

`host-verified`

### Hardware and dependencies {#display-inputs}

- Physical 1080x2340, BGRx32, stride4320, framebuffer E3940000.

### Configuration {#display-configuration}

- Real UniXNU renders a portrait menu at this geometry in QEMU; r16 Dock correction is retained.

### Procedure {#display-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#display-findings}

- Real UniXNU renders a portrait menu at this geometry in QEMU; r16 Dock correction is retained.

### Completion criteria {#display-completion}

- Check menu and Dock on the phone without changing memory reservations.

### Current limits {#display-limits}

- QEMU validates menu layout, not phone panel presentation, backlight or acceleration.

### Next action {#display-next_action}

- Check menu and Dock on the phone without changing memory reservations.

### Evidence {#display-evidence}

- `host`: [Real UniXNU renders a portrait menu at this geometry in QEMU; r16 Dock correction is retained.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/qemu-result.log)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- Goodix GPIO48/49/50/51, reset161, IRQ162; raw coordinates10800x23400; TCS0 power path.

### Configuration {#input-configuration}

- Existing persistent quiet touch kernel and libhakios/backboardd bridge are preserved.

### Procedure {#input-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#input-findings}

- Existing persistent quiet touch kernel and libhakios/backboardd bridge are preserved.

### Completion criteria {#input-completion}

- Verify repeated iOS touches after r20 boot before replacing the HID path.

### Current limits {#input-limits}

- r20 has not been phone-tested; touch input for the UEFI menu is not implemented.

### Next action {#input-next_action}

- Verify repeated iOS touches after r20 boot before replacing the HID path.

### Evidence {#input-evidence}

- `source`: [Existing persistent quiet touch kernel and libhakios/backboardd bridge are preserved.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/kernel-snapshot.json)

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- A750/SM8650; native DT profiles43051400 and43051401; stock Meizu firmware pins preserved locally.

### Configuration {#gpu-configuration}

- GPU probe remains off. Neither A740 rendering nor Ace5 preparation proves A750 rendering here.

### Procedure {#gpu-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#gpu-findings}

- GPU probe remains off. Neither A740 rendering nor Ace5 preparation proves A750 rendering here.

### Completion criteria {#gpu-completion}

- Read real SoC/GPU revision first, then port power and memory ownership before firmware execution.

### Current limits {#gpu-limits}

- No Meizu GPU power/SMMU/GMU/HFI/CP submission, frontend ABI or Metal verification.

### Next action {#gpu-next_action}

- Read real SoC/GPU revision first, then port power and memory ownership before firmware execution.

### Evidence {#gpu-evidence}

- `source`: [GPU probe remains off. Neither A740 rendering nor Ace5 preparation proves A750 rendering here.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/inputs.json)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Native WLAN adaptation and firmware transport are not migrated by the boot manager.

### Configuration {#network-configuration}

- No networking driver from another board is enabled in this transition.

### Procedure {#network-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#network-findings}

- No networking driver from another board is enabled in this transition.

### Completion criteria {#network-completion}

- Inventory Meizu WLAN transport/firmware after the boot/GPU migration stage.

### Current limits {#network-limits}

- No working network claim or new radio operation.

### Next action {#network-next_action}

- Inventory Meizu WLAN transport/firmware after the boot/GPU migration stage.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- SM8650 DSP/codec routing requires board-specific firmware and service adaptation.

### Configuration {#audio-configuration}

- Existing code is preserved; no Ace5 audio or modem initialization is imported.

### Procedure {#audio-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#audio-findings}

- Existing code is preserved; no Ace5 audio or modem initialization is imported.

### Completion criteria {#audio-completion}

- Audit actual board audio resources and services before enabling a native driver.

### Current limits {#audio-limits}

- No audio playback/capture result.

### Next action {#audio-next_action}

- Audit actual board audio resources and services before enabling a native driver.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Approved touch rails: ldob9=2960mV, ldob12=1800mV, HPM7; verified TCS0 response masks.

### Configuration {#power-configuration}

- The working touch voltage/ACK/recovery implementation remains in the retained kernel.

### Procedure {#power-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#power-findings}

- The working touch voltage/ACK/recovery implementation remains in the retained kernel.

### Completion criteria {#power-completion}

- Preserve existing touch power behavior; audit GPU resource ownership separately.

### Current limits {#power-limits}

- No GPU rail write, new PMIC configuration, battery or suspend migration.

### Next action {#power-next_action}

- Preserve existing touch power behavior; audit GPU resource ownership separately.

### Evidence {#power-evidence}

- `source`: [The working touch voltage/ACK/recovery implementation remains in the retained kernel.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/kernel-snapshot.json)

## Image assembly {#packaging}

`host-verified`

### Hardware and dependencies {#packaging-inputs}

- Pinned complete r19 image, exact legacy loader, current linked kernel, stock DTB, DEBUG menu.

### Configuration {#packaging-configuration}

- Repacked image is unpacked and compared; kernel/root/cmdline/shim/DTB remain exact.

### Procedure {#packaging-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#packaging-findings}

- Repacked image is unpacked and compared; kernel/root/cmdline/shim/DTB remain exact.

### Completion criteria {#packaging-completion}

- Device-test r20 boot\_b while retaining the complete r16 rollback.

### Current limits {#packaging-limits}

- r20 unflashed; native UniXNU userdata, generic payload and bootshim recipes are not used.

### Next action {#packaging-next_action}

- Device-test r20 boot\_b while retaining the complete r16 rollback.

### Evidence {#packaging-evidence}

- `host`: [Repacked image is unpacked and compared; kernel/root/cmdline/shim/DTB remain exact.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/packaging-check.json)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## Diagnostics {#diagnostics}

`host-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#diagnostics-inputs}

- Logs include production DEBUG builds, bounded-parser sanitizers and QEMU menu/protocol receiver.

### Configuration {#diagnostics-configuration}

- The QEMU receiver exits before any phone kernel or hardware operation. Sources and image pins are recorded.

### Procedure {#diagnostics-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### Development findings {#diagnostics-findings}

- The QEMU receiver exits before any phone kernel or hardware operation. Sources and image pins are recorded.

### Completion criteria {#diagnostics-completion}

- Record the first phone menu/kernel/desktop checkpoint with image SHA after the owner returns.

### Current limits {#diagnostics-limits}

- Host evidence must not be labelled hardware verification; native DarwinBoot ABI is still incompatible.

### Next action {#diagnostics-next_action}

- Record the first phone menu/kernel/desktop checkpoint with image SHA after the owner returns.

### Evidence {#diagnostics-evidence}

- `host`: [The QEMU receiver exits before any phone kernel or hardware operation. Sources and image pins are recorded.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/qemu-result.log)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

</div>
