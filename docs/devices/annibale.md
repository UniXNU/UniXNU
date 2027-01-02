# REDMI K90 \(annibale, SM8750, Adreno 830\) UniXNU bring-up targeting iOS 27.2.1 \(24B156\); repository scaffold, not bootable yet

[AnnibaleK90-RunIOS/UniXNU-annibale](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale)

<div v-pre>

REDMI K90 \(annibale, SM8750, Adreno 830\) UniXNU port. A-slot Android and B-slot UniXNU share a 256 GiB unixnu partition; the B-slot boot chain reaches the iOS lock screen, while locking leaves the device unresponsive and remains unresolved.

Source record: [porting.toml](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/porting.toml), `0d04d91cf91fb0d59093d6d5cd49141cfca93323`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `SoftwareAES`, `AppleKeyStoreState`, `AnnibalePlatform`, `AnnibaleSMC`.

### Hardware and dependencies {#configuration-inputs}

- Use iOS 27.2.1 \(24B156\) iPhone18,2/V54AP as the OS target.
- Keep K90 on 4 KiB CPU stage-1 page tables and the 24B156 reviewed prelink map.

### Configuration {#configuration-configuration}

- board.toml selects the K90 board components and points \[userdata\] at the unixnu GPT entry \(LBA 61514496..128623359\).
- The device repository is the K90 port under the AnnibaleK90-RunIOS organization.

### Procedure {#configuration-procedure}

- Run ./unixnu defconfig annibale\_defconfig -D ../UniXNU-annibale, then build via the nextmoe-build cloud session.

### Development findings {#configuration-findings}

- 2027-01-01: the AnnibalePlatform/AnnibaleSMC and migrated HackiOS driver sources are selected from the device tree; remaining bring-up values are recorded in the component areas.
- The repository now records the 256 GiB unixnu layout and the B-slot deployment path instead of the earlier HackiOS darwin layout.

### Completion criteria {#configuration-completion}

- The defconfig, board and component catalog resolve consistently and the cloud build produces the current deployment images.

### Current limits {#configuration-limits}

- The lock-screen responsiveness issue is a runtime problem tracked by the display and firmware areas.

### Next action {#configuration-next_action}

- Update the machine-readable porting record after each validated bring-up round.

### Evidence {#configuration-evidence}

- `source`: [Current K90 build, sealing, flashing and rollback procedure.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- K90 boot\_b is 96 MiB; the UEFI, payload and AVB footer must fit that partition.
- Use the uefi-annibale fork as the UEFI base.

### Configuration {#firmware-configuration}

- The boot image is built with header version 4, UEFI-chunks payload, nonzero os\_version and a 96 MiB AVB hash footer.

### Procedure {#firmware-procedure}

- Rebuild kernel, package, firmware and payload in nextmoe-build, seal boot.img with avbtool and flash boot\_b after matching the B-slot chain.

### Development findings {#firmware-findings}

- 2027-01-01: K90 ABL rejected a zero boot OS version and an unsealed boot\_b; the deployment uses os\_version 15.0.0 with a valid AVB footer.
- 2027-01-01: the B slot reaches the iOS lock screen after vbmeta\_b verification is disabled; Locking leaves the device without USB and is unresolved.
- The A slot Android remains the rollback target and has not been overwritten.

### Completion criteria {#firmware-completion}

- The firmware and sealed boot image boot from B and can be rolled back to A.

### Current limits {#firmware-limits}

- Firmware reaches the lock screen but does not survive locking yet.

### Next action {#firmware-next_action}

- Capture UEFI/kernel crash evidence for the lock-screen hang.

### Evidence {#firmware-evidence}

- `source`: [Boot sealing and B-slot flashing procedure with deployed hashes.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8750 eight-core topology and the 4 KiB stage-1 page-table constraint.

### Configuration {#cpu-configuration}

- The board defconfig keeps the 4K CPU configuration and the SM8750 CPU/timer nodes.

### Procedure {#cpu-procedure}

- Build kernel and boot image; verify the SMP path through the iOS lock screen.

### Development findings {#cpu-findings}

- 2027-01-01: the current kernel boots through CPU bring-up to the iOS lock screen.
- The lock-screen loss of responsiveness is not yet attributed to CPU bring-up.

### Completion criteria {#cpu-completion}

- All enabled CPUs enter the kernel and interrupt/timer handling remains stable.

### Current limits {#cpu-limits}

- Long-running stability is not verified.

### Next action {#cpu-next_action}

- Collect a fresh kernel log during the lock-screen failure.

### Evidence {#cpu-evidence}

- `source`: [Bring-up log and validated boot path.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- K90 16 GB memory map and DarwinBoot owned-memory window.

### Configuration {#memory-configuration}

- board.toml keeps the 2 GiB DarwinBoot window and the SM8750 memory reservations.

### Procedure {#memory-procedure}

- Build and boot the current image; compare the UEFI memory map with the DarwinBoot allocation.

### Development findings {#memory-findings}

- 2027-01-01: the current image reaches the iOS lock screen with the configured memory window.
- Residual memory pressure or resource exhaustion after locking remains unproven.

### Completion criteria {#memory-completion}

- Allocations remain within the reserved ranges and no boot-time exhaustion is observed.

### Current limits {#memory-limits}

- Not verified under long interactive use.

### Next action {#memory-next_action}

- Check panic/crash resources if the lock-screen hang repeats.

### Evidence {#memory-evidence}

- `source`: [Memory-window and boot-result history.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## Storage and root {#storage}

`device-verified`

Components: `RamBlock`, `VirtioMmioBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- K90 UFS LUN 0 GPT layout and the 256 GiB unixnu partition.
- SHNGROOT root image, 2 GiB development Data seed and B-slot boot chain.

### Configuration {#storage-configuration}

- board.toml \[userdata\] selects unixnu at LBA 61514496..128623359; NativeUfs and build-native-ufs use unixnu.

### Procedure {#storage-procedure}

- Build root image, flash unixnu, flash boot\_b, set\_active b and verify Android A can be restored.

### Development findings {#storage-findings}

- 2027-01-01: 256 GiB unixnu was carved from Android userdata; Android A returned with 221 GiB /data and the verify command passed.
- 2027-01-01: the root image is 16,904,093,696 bytes and was flashed to unixnu; the 2 GiB Data seed is in the payload.
- B-slot boot reaches the iOS lock screen; the lock-screen hang is a runtime issue rather than a partition error.

### Completion criteria {#storage-completion}

- The unixnu partition, root image and Android userdata boundaries match the plan and survive reboot.

### Current limits {#storage-limits}

- The Data seed remains 2 GiB; growing it to fill the partition requires a macOS host.
- Long-running storage writes are not verified.

### Next action {#storage-next_action}

- Optionally grow the Data seed on macOS after the lock-screen issue is fixed.

### Evidence {#storage-evidence}

- `source`: [Complete K90 build, sealing, flashing and rollback procedure with recorded hashes.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)
- `device`: [256 GiB unixnu visible; Android A returned with 221 GiB /data and root after reboot; partition verify passed.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)
  Command: <code>python3 scripts/unixnu-partition.py verify --plan out/unixnu-partition/256-plan/plan.json --serial $ANDROID_SERIAL</code>. Revision: `9e9dd2a3f4da27e6ca1265fd1ca59c76a03e0540`.

## Display {#display}

`implemented`

Components: `AnnibalePanel`.

### Hardware and dependencies {#display-inputs}

- K90 panel, DSI, DPU and backlight path from the HackiOS port.
- Display presentation and backlight validation under UniXNU.

### Configuration {#display-configuration}

- AnnibalePanel is built into the kernel and selected by board.toml.

### Procedure {#display-procedure}

- Boot B slot and observe the UEFI menu and iOS lock-screen presentation.

### Development findings {#display-findings}

- 2027-01-01: the current B-slot image reaches and displays the iOS lock screen.
- After locking, the device stops responding; display validity beyond the lock-screen frame is not established.

### Completion criteria {#display-completion}

- The panel shows correct frames and user interaction remains responsive after lock/unlock.

### Current limits {#display-limits}

- Lock-screen hang is unresolved.

### Next action {#display-next_action}

- Correlate the lock-screen event with the display and GPU logs.

### Evidence {#display-evidence}

- `source`: [Display bring-up and device-observed lock-screen result.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## Input {#input}

`implemented`

Components: `AnnibaleInput`.

### Hardware and dependencies {#input-inputs}

- K90 Goodix touch, SPMI PMIC buttons and HID event path.

### Configuration {#input-configuration}

- AnnibaleInput is built and selected; input=1 is retained in the board build.

### Procedure {#input-procedure}

- Verify HID publication on a normal B-slot boot and exercise touch/buttons.

### Development findings {#input-findings}

- 2027-01-01: the input component is part of the current kernel image.
- Interactive validation is still blocked by the device becoming unresponsive after locking.

### Completion criteria {#input-completion}

- Touch and buttons produce stable HID reports through lock and unlock.

### Current limits {#input-limits}

- No full interactive regression after the lock-screen hang.

### Next action {#input-next_action}

- Capture HID logs during the first failing lock-screen transition.

### Evidence {#input-evidence}

- `source`: [Input bring-up and HID publication log.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## GPU {#gpu}

`implemented`

Components: `Adreno830`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 830 GPU, GMU, SMMU and firmware path.
- NativeMetal A830 resource contract.

### Configuration {#gpu-configuration}

- Adreno830 is selected by board.toml; NativeMetal's A830 resource constants are in the organization mainline.

### Procedure {#gpu-procedure}

- Boot the current image and inspect GPU publication and lock-screen behavior.

### Development findings {#gpu-findings}

- 2027-01-01: the A830 component is linked into the deployed kernel and the image reaches the iOS lock screen.
- NativeMetal A830 contract constants were added on its organization mainline; full A830 rendering is not verified.
- The lock-screen hang remains unresolved and may involve display/GPU state.

### Completion criteria {#gpu-completion}

- GPU submissions, fences and a known render complete without losing device responsiveness.

### Current limits {#gpu-limits}

- Full A830 rendering and post-lock stability are unverified.

### Next action {#gpu-next_action}

- Compare GPU and display state at lock time using the next capture round.

### Evidence {#gpu-evidence}

- `source`: [GPU bring-up records and current boot limitation.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- K90 Wi-Fi, Bluetooth and cellular baseband from the HackiOS port.

### Configuration {#network-configuration}

- No network component is selected in the current UniXNU deployment.

### Procedure {#network-procedure}

- Bring up network after the lock-screen runtime issue is resolved.

### Development findings {#network-findings}

- 2027-01-01: network is not yet part of the current deployment; only the boot-to-lock-screen path has been exercised.

### Completion criteria {#network-completion}

- Wireless and cellular paths are validated on UniXNU.

### Current limits {#network-limits}

- Not started in UniXNU.

### Next action {#network-next_action}

- Map the K90 wireless and modem drivers to UniXNU components.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- K90 ADSP and speaker/earpiece/microphone routing from the HackiOS port.

### Configuration {#audio-configuration}

- No audio component is selected in the current UniXNU deployment.

### Procedure {#audio-procedure}

- Verify playback and capture after the core runtime is stable.

### Development findings {#audio-findings}

- 2027-01-01: audio is not yet verified under the current UniXNU image.

### Completion criteria {#audio-completion}

- Playback and capture routes work through the selected audio components.

### Current limits {#audio-limits}

- Not started in UniXNU.

### Next action {#audio-next_action}

- Port the K90 audio routing and codec components.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

Components: `AnnibaleBattery`, `AnnibaleBatteryCore`, `AnnibaleSMC`.

### Hardware and dependencies {#power-inputs}

- K90 PMIC, RPMh rails, battery, charging and thermal data.

### Configuration {#power-configuration}

- AnnibaleBattery, AnnibaleBatteryCore and AnnibaleSMC are linked in the current kernel build.

### Procedure {#power-procedure}

- Observe battery and power services during B-slot boot.

### Development findings {#power-findings}

- 2027-01-01: the power components are included in the deployed image; battery and charging behavior is not independently validated.
- The lock-screen hang is not attributed to power management.

### Completion criteria {#power-completion}

- Battery readings and power rails match device observations across reboot and sleep.

### Current limits {#power-limits}

- Not validated after locking.

### Next action {#power-next_action}

- Collect battery/power service logs around lock and wake.

### Evidence {#power-evidence}

- `source`: [Power component integration history.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Kernel prelink closure, payload volume budget \(boot\_b 96 MiB\), Data seed and boot image format.

### Configuration {#packaging-configuration}

- scripts/package.sh is the unmodified UniXNU device script; board.toml sets header v4, embedded ramdisk and uefi-chunks compression.

### Procedure {#packaging-procedure}

- Use the nextmoe-build cloud session for kernel/package/firmware/payload/boot; build userdata-root.img locally; seal boot\_b with avbtool.

### Development findings {#packaging-findings}

- 2027-01-01: cloud builds produced the kernel, package, UEFI firmware, payload and boot image used for the K90 deployment.
- 2027-01-01: boot\_b is sealed to 100,663,296 bytes with a valid AVB footer and nonzero OS version; the pre-release XnuPrelink symbols are on the K90 branch.
- The root image is 16,904,093,696 bytes and is kept outside git.

### Completion criteria {#packaging-completion}

- All deployment artifacts build from the recorded revisions and fit their target partitions.

### Current limits {#packaging-limits}

- Runtime lock-screen hang remains a post-packaging issue.

### Next action {#packaging-next_action}

- Keep the build inputs and hashes synchronized with the deployment documentation.

### Evidence {#packaging-evidence}

- `source`: [Cloud-build, image-sealing and flash commands with hashes.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- UEFI panic/crash logs, fastboot logs and device-side boot observations.

### Configuration {#diagnostics-configuration}

- The deployment and migration docs carry the reproducible commands and known hashes.

### Procedure {#diagnostics-procedure}

- Use serial/fastboot logs and the A-slot fallback path; never overwrite boot\_a.

### Development findings {#diagnostics-findings}

- 2027-01-01: A-slot rollback was used after the B-slot lock-screen hang and Android booted normally.
- 2027-01-01: B-slot boot reaches the iOS lock screen; post-lock logs are not yet captured.

### Completion criteria {#diagnostics-completion}

- Every claimed milestone has a reproducible command, source revision and accessible result.

### Current limits {#diagnostics-limits}

- Post-lock diagnosis is still open.

### Next action {#diagnostics-next_action}

- Capture the UEFI/kernel crash ring during the next B-slot lock-screen failure.

### Evidence {#diagnostics-evidence}

- `source`: [Deployment verification and rollback procedure.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)

</div>
