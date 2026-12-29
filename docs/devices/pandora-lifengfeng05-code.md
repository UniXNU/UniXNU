# Xiaomi 17 Pro \(pandora, SM8850\) \(lifengfeng05-code\)

[lifengfeng05-code/UniXNU](https://github.com/lifengfeng05-code/UniXNU)

<div v-pre>

Xiaomi 17 Pro \(pandora, SM8850\) runs iOS 27.3 build 24C69 through the UniXNU tooling in this repository. Configuration exists; firmware, storage, display, input, GPU and network work is still planned, and each area records what it needs next.

Source record: [porting.toml](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/porting.toml), `8424c0fccadbee8deccf8da74d351500146dee75`.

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

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`, `RamBlock`, `VerifiedRoot`, `GopFramebuffer`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- pandora is SM8850 \(qcom,canoe\); its CPU topology is 6 performance cores at MPIDR Aff2 0 and 2 prime cores at Aff2 1.
- The target is Apple build 24C69 taken from the iPhone18,1 restore image \(v53ap, t8150, chip 33104, board 12\).

### Configuration {#configuration-configuration}

- board.toml sets name pandora, soc SM8850, soc\_source sm8850, kit pandora and os\_profile ios-27.3-24C69 with 16K CPU pages.
- The SM8850 SoC source is local: soc/soc.toml, soc/dts/sm8850.dtsi, soc/configs/sm8850.config and soc/patches/xnu/series, selected by feeds.toml with local = "soc".
- os-profiles/ios-27.3-24C69 carries its own configs/ipados.config and patches/xnu/series, so the OS layer does not point at another family's section.
- feeds.toml selects the local SoC manifest because the sm8850 git feed carried no soc.toml and resolve\_soc rejected it.
- unixnu.lock records every resolved source commit.

### Procedure {#configuration-procedure}

- Run ./unixnu defconfig pandora\_ipados27\_defconfig -D ../UniXNU along with fetch, status and tree.
- Run tools/build-kernel.sh on a macOS host, or .github/workflows/kernel.yml from Actions with os ios-27.3-24C69.

### Development findings {#configuration-findings}

- unixnu resolves a device os-profiles directory after the core profiles/os directory, so the 24C69 profile needs no change in UniXNU.
- unixnu remembers -D only in out/state.json, so every workflow step passes it explicitly.
- package/PandoraPlatformStubs.c defines the six board hooks ArmCpu links against as no-ops, and \[kernel\] archives builds it into libPandoraPlatform.a before the final link.
- board.toml sets device\_tree.include\_dirs to soc:dts, so dts/pandora.dts includes the shared sm8850.dtsi instead of carrying a private copy of the GIC and PSCI nodes.
- A workflow step that pipes unixnu into tee reports tee's status; the job now runs under bash -o pipefail so a failed step fails the job.

### Completion criteria {#configuration-completion}

- Every source pin resolves and ./unixnu status --os ios-27.3-24C69 reports the intended profile and patch order.

### Current limits {#configuration-limits}

- The kernelcache sha256, early\_security\_init and root volume anchors of 24C69 are not filled yet.

### Next action {#configuration-next_action}

- Run the kernel workflow and record the decoded kernelcache sha256 in the profile.

### Evidence {#configuration-evidence}

- `source`: [Board identity, components, archives and payload inputs for pandora.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)
- `source`: [SM8850 SoC manifest with the reviewed source revision.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/soc/soc.toml)
- `source`: [OS profile for Apple build 24C69 on arm64e.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/os-profiles/ios-27.3-24C69/profile.toml)
- `source`: [Kernel workflow that runs the documented unixnu sequence on macos-26.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/.github/workflows/kernel.yml)

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- No pandora UEFI repository exists; board.toml keeps the sheng fork pinned as a placeholder.

### Configuration {#firmware-configuration}

- firmware.config is pandora and firmware.dsc names Platforms/Xiaomi/pandoraPkg/pandora.dsc.

### Procedure {#firmware-procedure}

- Create pandoraPkg with UniXNU, UniXNUDxe, DarwinBoot, UniXNURamDiskDxe, DiskIoDxe and FAT drivers.
- Run ./unixnu build firmware with --uefi pointing at the pandora UEFI checkout.

### Development findings {#firmware-findings}

- The firmware volume base and size are unknown until the pandora boot image header is read from the vendor boot image.
- board.toml keeps the firmware paths as a placeholder: the DSC and FD names are pandoraPkg, which no published UEFI repository provides yet.

### Completion criteria {#firmware-completion}

- The firmware build emits SILICIUM\_UEFI.fd and the payload volume is readable from the boot menu.

### Current limits {#firmware-limits}

- No firmware can be built for pandora yet.

### Next action {#firmware-next_action}

- Create the pandoraPkg platform package.

### Evidence {#firmware-evidence}

- `source`: [Firmware section with the pandora DSC and FD paths plus the placeholder preflight.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8850 brings cores up through PSCI 1.0 over SMC and configures power through SCMI over PDP.

### Configuration {#cpu-configuration}

- dts/pandora.dts includes soc/dts/sm8850.dtsi and declares the eight Oryon cores with their MPIDR affinity values, cpu0-cpu5 as the E cluster and cpu6-cpu7 as the P cluster.

### Procedure {#cpu-procedure}

- Record ID\_AA64ISAR1\_EL1 and ID\_AA64ISAR2\_EL1 on every core for the FEAT\_PAuth requirement of the arm64e profile.
- Boot with smp=1 and armcpu-self-ipi=1 and collect the per-core telemetry.

### Development findings {#cpu-findings}

- The device tree carries only the GIC and timer bindings the kernel needs; no clock or interconnect driver exists.

### Completion criteria {#cpu-completion}

- Every enabled core reaches the idle loop without a panic and reports its frequency.

### Current limits {#cpu-limits}

- Clock and interconnect control is not implemented.

### Next action {#cpu-next_action}

- Record the PAC capability of each core and port the PMGR and SCMI operations.

### Evidence {#cpu-evidence}

- `source`: [CPU nodes, affinity values and cluster types.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/dts/pandora.dts)

## Memory and DMA {#memory}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#memory-inputs}

- The pandora memory map is not measured; the owned window in board.toml is a placeholder.

### Configuration {#memory-configuration}

- payload.adt owned\_memory\_size is 0x130000000 until the UEFI map is read.

### Procedure {#memory-procedure}

- Dump the UEFI memory map and record the free ranges, then set owned\_memory\_size and owned\_memory\_excluded\_ranges from it.

### Development findings {#memory-findings}

- The vendor device tree reserves the splash region at 0xfc800000 with a length of 0x2b00000.

### Completion criteria {#memory-completion}

- The kernel adopts the published window and the reserved ranges stay outside it.

### Current limits {#memory-limits}

- Window sizing per memory SKU is not measured.

### Next action {#memory-next_action}

- Capture the UEFI memory map and update the payload ADT window.

### Evidence {#memory-evidence}

- `source`: [Placeholder ADT memory window for the boot bring-up.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

## Storage and root {#storage}

`planned`

Components: `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- SM8850 uses a UFS host controller with a QMP PHY; the pandora register windows are not verified.

### Configuration {#storage-configuration}

- The ufshc and ufsphy nodes are present and disabled until the addresses are confirmed.
- CONFIG\_XNU\_NATIVE\_RAM\_BLOCK provides the RAM block device for the Data seed; VerifiedRoot carries the owner root policy.

### Procedure {#storage-procedure}

- Read the pandora device tree from the vendor boot image, correct the two nodes, then enable them together with a live partition read.

### Development findings {#storage-findings}

- ShengUfs binds SM8550 register windows and cannot be reused unchanged.

### Completion criteria {#storage-completion}

- A read of the userdata partition returns the expected magic bytes at the documented offset.

### Current limits {#storage-limits}

- No UFS driver is selected.

### Next action {#storage-next_action}

- Confirm the UFS register windows from the vendor device tree.

### Evidence {#storage-evidence}

- `source`: [Disabled UFS controller and PHY nodes with placeholder addresses.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/dts/pandora.dts)

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- The panel and the DPU register block of pandora are not measured.

### Configuration {#display-configuration}

- The splash region is declared at 0xfc800000 with length 0x2b00000 for the replaced framebuffer.
- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY links the legacy display path that GopFramebuffer feeds.

### Procedure {#display-procedure}

- Capture the UEFI framebuffer geometry from the boot menu and record the panel mode before writing a display driver.

### Development findings {#display-findings}

- The legacy display path is linked but no pandora DPU driver exists.

### Completion criteria {#display-completion}

- The kernel draws the boot log on the internal panel.

### Current limits {#display-limits}

- No scanout is implemented.

### Next action {#display-next_action}

- Measure the UEFI framebuffer and the DPU register block.

### Evidence {#display-evidence}

- `source`: [Splash region node applied to the boot image device tree.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Volume and power keys are reported by the PMK8850 PON block and TLMM GPIOs.

### Configuration {#input-configuration}

- The buttons node names hold, voldown and volup and sets home-button-type 2.

### Procedure {#input-procedure}

- Add a touch driver for the pandora panel and record key and touch events.

### Development findings {#input-findings}

- No pandora touch driver exists and ShengHidInput binds sheng hardware.

### Completion criteria {#input-completion}

- Key presses and touch events reach the kernel event driver.

### Current limits {#input-limits}

- Touch is not implemented.

### Next action {#input-next_action}

- Identify the touch controller and its bus from the vendor device tree.

### Evidence {#input-evidence}

- `source`: [Button declaration with the three pandora keys.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/dts/pandora.dts)

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- pandora carries an Adreno 840; the UniXNU catalog has no Adreno840 component.

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO is n in every pandora defconfig so the SM8550 GPU driver is never linked.

### Procedure {#gpu-procedure}

- Add an Adreno840 component with its GMU, SMMU and firmware inputs, then re-enable the GPU switch.

### Development findings {#gpu-findings}

- Adreno740 depends on Sm8550Platform, which does not match SM8850.

### Completion criteria {#gpu-completion}

- The kernel enumerates the GPU and a Metal command buffer completes.

### Current limits {#gpu-limits}

- No GPU driver is selected.

### Next action {#gpu-next_action}

- Port the Adreno 840 kernel driver.

### Evidence {#gpu-evidence}

- `source`: [GPU switch disabled for the SM8850 board.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/configs/pandora_ipados27_defconfig)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Wireless hardware of pandora is not identified from a live capture.

### Configuration {#network-configuration}

- No network component is selected in the components include list.

### Procedure {#network-procedure}

- Identify the wireless chipset from the vendor device tree, then select or port its component.

### Development findings {#network-findings}

- Ath12kWifi and QcaBluetooth bind SM8550 hardware and are not selected.

### Completion criteria {#network-completion}

- A scan request returns access points.

### Current limits {#network-limits}

- No network support is selected.

### Next action {#network-next_action}

- Identify the pandora wireless chipset.

### Evidence {#network-evidence}

- `source`: [Component list without network drivers.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- The pandora codec and amplifier chain are not identified.

### Configuration {#audio-configuration}

- No audio component is selected.

### Procedure {#audio-procedure}

- Identify the codec and amplifiers from the vendor device tree and add the components.

### Development findings {#audio-findings}

- NativeIOA2Audio requires measured ABI input for the target build.

### Completion criteria {#audio-completion}

- A short tone plays on the internal speaker.

### Current limits {#audio-limits}

- No audio support is selected.

### Next action {#audio-next_action}

- Identify the pandora codec and amplifier chain.

### Evidence {#audio-evidence}

- `source`: [Component list without audio drivers.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- The PMIC and thermal policy of pandora are not measured.

### Configuration {#power-configuration}

- payload kernel arguments disable the watchdog so short test sessions are not interrupted.

### Procedure {#power-procedure}

- Port the PMIC operations and record thermal readings during a test session.

### Development findings {#power-findings}

- No power or thermal policy is implemented.

### Completion criteria {#power-completion}

- The board reports battery and thermal values from the PMIC.

### Current limits {#power-limits}

- Sleep and thermal mitigation are not implemented.

### Next action {#power-next_action}

- Identify the PMIC blocks from the vendor device tree.

### Evidence {#power-evidence}

- `source`: [Payload arguments used for the first test session.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- The kernel needs the original 24C69 kernel collection and the root images of the same build.

### Configuration {#packaging-configuration}

- The kernel step builds a native kernel and prelinks it against the collection taken from the IPSW.

### Procedure {#packaging-procedure}

- Extend the workflow with the package, payload and bootimg steps once the kernel step succeeds.

### Development findings {#packaging-findings}

- Only the kernel step is automated today.
- .github/workflows/kernel.yml runs under bash -o pipefail, so a failing unixnu step fails the job instead of reporting tee's status.
- The macOS job waits on a ubuntu-latest preflight, and tools/retry-kernel-run.py re-queues runs that GitHub cancelled without a runner.

### Completion criteria {#packaging-completion}

- The workflow uploads a boot image that the device accepts.

### Current limits {#packaging-limits}

- No boot image is produced yet.

### Next action {#packaging-next_action}

- Add the package and payload steps after the kernel builds.

### Evidence {#packaging-evidence}

- `source`: [Kernel workflow with artifact upload of the kernel and every step log.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/.github/workflows/kernel.yml)

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- Kernel logs are collected from the build host; on-device capture is not configured.

### Configuration {#diagnostics-configuration}

- The workflow writes the decoded kernelcache digest and the last lines of the failing log into the job summary.

### Procedure {#diagnostics-procedure}

- Record the first captured kernel log from the device and the checkpoint it reached.

### Development findings {#diagnostics-findings}

- No on-device log channel is configured.

### Completion criteria {#diagnostics-completion}

- A kernel boot log from the device is attached to the board record.

### Current limits {#diagnostics-limits}

- Nothing has been captured from the device yet.

### Next action {#diagnostics-next_action}

- Configure a serial channel and capture the first boot log.

### Evidence {#diagnostics-evidence}

- `source`: [Job summary and log artifact for each run.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/.github/workflows/kernel.yml)

</div>
