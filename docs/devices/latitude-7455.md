# Dell Latitude 7455 \(Snapdragon X Elite X1E-80-100, Adreno X1-85\): native EL1 4 KiB macOS 27.3 bring-up via stock ARM64 UEFI

[haol666/UniXNU-latitude-7455](https://github.com/haol666/UniXNU-latitude-7455)

<div v-pre>

Dell Latitude 7455 \(X1E-80-100, Adreno X1-85\): Stage 1 Format 2 macOS 27.3 bring-up repository via native ARM64 UEFI, derived from the ccmd16 UniXNU-yoga-slim7x baseline.

Source record: [porting.toml](https://github.com/haol666/UniXNU-latitude-7455/blob/dc3acb43c27f25022a681c5d2a21a01e3b1db4f2/porting.toml), `dc3acb43c27f25022a681c5d2a21a01e3b1db4f2`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `planned` |
| [CPU and interrupts](#cpu) | `planned` |
| [Display](#display) | `planned` |
| [Storage and root](#storage) | `planned` |
| [GPU](#gpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
| [Input](#input) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |
| [Image assembly](#packaging) | `planned` |

## Configuration {#configuration}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Dell Latitude 7455 \(Qualcomm Snapdragon X Elite X1E-80-100, 12x Oryon v1, Adreno X1-85 0x43050c01, up to 32 GiB RAM, stock ARM64 UEFI + GOP\).
- Mainline Linux device files arch/arm64/boot/dts/qcom/x1e80100-dell-latitude-7455.dts and x1-dell-thena.dtsi as board evidence.
- mcclory/ubuntu-latitude-7455 field notes \(Ubuntu 26.10 Concept kernel, BIOS 2.16.0\) as hardware reference.

### Configuration {#configuration-configuration}

- Format 2 board.toml targets macos-27.3-26C5035r with latitude\_7455\_macos\_defconfig on the same sm8750 SoC feed as the Yoga Slim 7x baseline.
- Component set, kernel arguments and the chosen yoga-gpu node are inherited verbatim from the verified ccmd16/UniXNU-yoga-slim7x baseline \(same hamoa SoC, same Adreno X1-85\).

### Procedure {#configuration-procedure}

- Validate configuration with ./unixnu defconfig latitude\_7455\_macos\_defconfig -D ../UniXNU-latitude-7455 and porting-record.py check.
- Let .github/workflows/stage1-kernel.yml build the full Stage 1 USB root ESP on every push to main.

### Development findings {#configuration-findings}

- Release flow: stage1-kernel.yml also runs on v\* tags \(contents: write\) and publishes a pre-release with the ESP zip, SHA256SUMS, prelinked kernel, prelink report and a logs tarball, so contributors can download without a GitHub login.
- CI: the NativeMetal GPU addon stage now runs with continue-on-error, so a failure of that optional stage no longer blocks the ESP; the run summary records its outcome \(stage1-kernel.yml, run 49690796962\).
- CI cache fix: the XNU-object cache saved by a successful run was incomplete \(missing build/xnu/ios-obj/.../iokit/DEVELOPMENT\) while its .cache/xnu-work marker told the builder to skip the bootstrap pass, failing the ArmDTPlatform component build; bumped the cache key to latitude-xnu-v2 to force one clean rebuild \(run 49676135555 diagnosis\).
- CI fix: the prelink closure check required the canonical bundle id com.apple.iokit.IOStorageFamily; a miscased copy of the inherited heredoc failed the first full build after a healthy 0-unresolved prelink \(run 49594685949\).
- The Stage 1 board differs from the Yoga baseline only in board identity \(name, DTS, defconfig, payload volume/title\) and the X1E-80-100 SoC string; all SoC-level patches \(hamoa-series\) apply unchanged.
- The SM8750 Oryon kernel fragment and the Sm8550Platform kit pin from the Yoga repository are reused because X1E-80-100 is the same die family as X1E-78-100 \(12 cores, three clusters, same GIC layout\).
- The thena DTSI keeps keyboard@5 and touchpad@2c on i2c0 with HID descriptor register 0x20, different from the Yoga Slim 7x addresses; Stage 1 does not describe them yet.
- The touchscreen on this board enumerates at I2C 0x34 with VID:PID 1FD2:B011 instead of the DT-declared 0x09 \(LXST2021\), per the Ubuntu field notes \(LP \#2171354\); a Stage 1+ bring-up must probe instead of trusting the DT address.

### Completion criteria {#configuration-completion}

- Source pins resolve cleanly, porting-record check passes, and the Stage 1 macOS 27.3 kernel + USB root ESP builds green in CI.

### Current limits {#configuration-limits}

- Hardware: NOT RUN. Every board value is inherited from the Yoga Slim 7x baseline or derived from Linux device trees; nothing has been observed on a real Latitude 7455 yet.

### Next action {#configuration-next_action}

- Collect the first real boot attempt \(photo of the GOP console or yoga-boot.log\) from a Latitude 7455 owner.

### Evidence {#configuration-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Stock Dell ARM64 UEFI \(Insyde, BIOS 2.16.0 observed in the field notes\) with GOP framebuffer and external USB ESP boot.
- Qualcomm board firmware extracted from the Windows DriverStore \(qcom/x1e80100/dell/latitude-7455/\): qcdxkmsuc8380.mbn \(GPU ZAP\), qcadsp8380.mbn + adsp\_dtbs.elf, qccdsp8380.mbn + cdsp\_dtbs.elf, qcvss8380.mbn \(Iris\).

### Configuration {#firmware-configuration}

- Boot UniXNU.efi / Payloads/DarwinBoot.efi from an external USB ESP selected through the UEFI one-time boot menu; never touch the internal NVMe.

### Procedure {#firmware-procedure}

- Rebuild DarwinBoot.efi with tools/patch-darwinboot-el2.py so a firmware entry at EL2 drops cleanly to EL1h before XNU.
- Capture the first UEFI handoff log from ESP EFI/UniXNU/yoga-boot.log.

### Development findings {#firmware-findings}

- Firmware for this board comes from the Windows DriverStore; qcom-firmware-extract v20 needs the search-path guard patch and the missing qcvss8380.mbn list entry \(LP \#2171350, LP \#2171351\) per the Ubuntu field notes.
- The APSS watchdog, EFI boot log and EL2-to-EL1 handoff helpers are SoC-generic \(hamoa\) and reused unchanged from the Yoga baseline; the APSS base 0x17410000 is shared by all X1E boards.

### Completion criteria {#firmware-completion}

- DarwinBoot validates kernel/ADT/trustcache and hands off at EL1 with the GOP framebuffer active on a real Latitude 7455.

### Current limits {#firmware-limits}

- Hardware: NOT RUN. The Dell UEFI memory map and CurrentEL behavior at ExitBootServices are unknown.

### Next action {#firmware-next_action}

- Ask a contributor for one UEFI boot to the UniXNU.efi menu plus a photo of the first panic or console line, to learn the entry exception level and memory map.

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- Snapdragon X Elite X1E-80-100: 12x Oryon v1 cores in three clusters \(MPIDR 0x0/0x10000/0x20000 + steps of 0x100\), dual-core boost up to 4.0 GHz.

### Configuration {#cpu-configuration}

- dts/latitude\_7455.dts describes the 12 CPUs with PSCI smc enable-method; the hamoa-12-cpu ArmCpu overlay and hamoa-oryon-smp XNU patch come from the shared X1E baseline.

### Procedure {#cpu-procedure}

- Apply patches/armcpu/hamoa-12-cpu.patch before the kernel build in CI \(done by stage1-kernel.yml\).

### Development findings {#cpu-findings}

- The CPU topology, GICv3 base 0x17000000, redistributors 0x17080000 \(stride 0x40000\) and the 19.2 MHz timebase are identical to the Yoga Slim 7x because both boards are the same hamoa SoC; the only known difference between X1E-80-100 and X1E-78-100 is the frequency bin.

### Completion criteria {#cpu-completion}

- 12 CPUs online with IPIs working, confirmed from a real boot log or hw.ncpu output on hardware.

### Current limits {#cpu-limits}

- Hardware: NOT RUN. Cluster release timing and the timebase-hz=24000000 kernel-argument quirk are unverified on X1E-80-100.

### Next action {#cpu-next_action}

- Verify online core count and scheduler ticks from the first hardware boot log.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- 14-inch 2560x1600 touch eDP panel behind mdss\_dp3; panel ID LGD 0x0754 \(not in the panel-edp table\), reported as using conservative timings on Linux.

### Configuration {#display-configuration}

- Stage 1 uses the stock UEFI GOP framebuffer through GopFramebuffer \(no DPU programming\), exactly like the Yoga baseline.

### Procedure {#display-procedure}

- Confirm console text renders through the GOP extent at the first boot.

### Development findings {#display-findings}

- On Linux the dp\_aux\_backlight device exists with max\_brightness 0 \(brightness broken, LP \#2159387 family\); Stage 1 does not attempt backlight control, and GopFramebuffer scanout does not depend on it.
- The thena DTSI drives the panel with enable-gpios tlmm 74 and vreg\_edp\_3p3, where the fixed regulator has regulator-boot-on but not regulator-always-on; keep this difference in mind when display mode-set work starts.
- The Dell GOP resolution \(2560x1600\) differs from the Yoga panel \(2944x1840\); all GopFramebuffer behavior is resolution-independent per the baseline.

### Completion criteria {#display-completion}

- vc-text=1 console visible and legible on the internal panel at the first boot.

### Current limits {#display-limits}

- Hardware: NOT RUN. No brightness control, no DPU mode-set, no touch digitizer in Stage 1.

### Next action {#display-next_action}

- Photo of the first console output on the internal panel.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- Internal NVMe SSD on pcie6a \(a 512 GB Kioxia unit observed in the field notes\); external USB disk for the Stage 1 root.

### Configuration {#storage-configuration}

- Stage 1 boots the macOS System/Data fileset from an external USB root through the inherited ShengUfs source-storage runtime; the internal NVMe is never written.

### Procedure {#storage-procedure}

- Deploy the latitude-7455-usb-root-esp artifact to a FAT32 ESP on an external USB disk, boot it, and verify APFS mounts through the USB block path.

### Development findings {#storage-findings}

- Linux runs the same NVMe \(pcie6a\) and USB stack from first boot on this board, so the UniXNU USB storage path inherited from Yoga has a good chance to work unchanged.
- The field notes report USB-C PD charging at 29-32 W on both ports, so an externally powered USB root disk is not required.

### Completion criteria {#storage-completion}

- macOS base system boots from the external USB root with APFS volumes mounted read-only as designed.

### Current limits {#storage-limits}

- Hardware: NOT RUN. The internal NVMe is intentionally out of scope for Stage 1.

### Next action {#storage-next_action}

- Get the first USB root boot log showing the root storage return line.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

Components: `Adreno740`, `AdrenoMetal`, `ArmSmmu4K`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Adreno X1-85 \(A7xx architecture, chip id 0x43050c01\) driven through UniXNU Adreno740 + NativeMetal on the same hardware as the Yoga baseline.
- Board-specific GPU ZAP firmware qcom/x1e80100/dell/latitude-7455/qcdxkmsuc8380.mbn from the Windows DriverStore.

### Configuration {#gpu-configuration}

- The Stage 1 kernel embeds Adreno740 with the inherited yoga-gpu chosen node \(chip-id 0x43050c01, gpu/gmu/smmu/gpucc bases\); GPU acceleration is packaged as the CI-built NativeMetal addon.

### Procedure {#gpu-procedure}

- Build the GPU addon with tools/build-yoga-gpu-addon-ci.py in CI and package it as kernel.macho.gpuaddon.

### Development findings {#gpu-findings}

- The GPU registers, SPIs, SIDs and the gen70500 firmware are identical to the Yoga Slim 7x because it is the same X1-85 core; only the ZAP shader blob is board-specific and Dell needs its own driver-store copy.
- The iris video firmware qcvss8380.mbn on this board is also Dell-branded \(dell/latitude-7455/\) per the thena DTSI firmware-name properties.

### Completion criteria {#gpu-completion}

- Metal plugin loads with hardware acceleration on hardware.

### Current limits {#gpu-limits}

- Hardware: NOT RUN. The GPU addon is built and packaged in CI only.
- The Dell ZAP firmware has not been provided by any contributor yet; nothing GPU-related can be verified before that.

### Next action {#gpu-next_action}

- Collect qcdxkmsuc8380.mbn from a Latitude 7455 DriverStore backup and record its SHA-256 in proprietary-files.txt.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- Up to 32 GiB LPDDR5X on the hamoa memory map: low bank from 0x80000000 and a high window around 0x8\_8000\_4000, as on the Yoga Slim 7x.

### Configuration {#memory-configuration}

- dts/latitude\_7455.dts keeps the inherited 64 GiB addressing span memory@80000000 so XNU recognizes owned DRAM including the high window.

### Procedure {#memory-procedure}

- Compare the DarwinBoot-reported physical base and usable window against the Yoga observations \(MIDR 0x512F0011, base 0x880004000\) on the first boot log.

### Development findings {#memory-findings}

- The owned-memory window \(0x180000000\) and vmm-present defaults are inherited from the Yoga baseline; hamoa shares one DRAM layout across X1E bins.

### Completion criteria {#memory-completion}

- hw.memsize reports the expected RAM and no WIMG fallbacks appear in the boot log on hardware.

### Current limits {#memory-limits}

- Hardware: NOT RUN. The exact usable DRAM window on this BIOS version is unknown.

### Next action {#memory-next_action}

- Record the DarwinBoot memory map line from the first real boot.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- HID-over-I2C keyboard at i2c0 0x5 \(descriptor register 0x20\) and touchpad at i2c0 0x2c \(descriptor register 0x20\); touchscreen at i2c8 physical address 0x34, VID:PID 1FD2:B011.

### Configuration {#input-configuration}

- No input drivers are included in Stage 1; the keyboard/touchpad bring-up reuses the shared X1E I2C-HID approach from the Yoga baseline with thena addresses.

### Procedure {#input-procedure}

- Once hardware logs exist, add the i2c0 nodes with the thena addresses to the Stage 1+ DTS and re-run CI.

### Development findings {#input-findings}

- Notable board difference: the Yoga input devices use descriptor register 0x1 at addresses 0x15/0x3a/0x2c, while the thena keyboard/touchpad sit at 0x5/0x2c with descriptor register 0x20; only the touchpad address 0x2c coincides.
- The touchscreen reports at 0x34 with a zero-based descriptor register on this board \(LP \#2171354\), a different controller than the Yoga Goodix 27C6:0123; treat the DT entry in thena as wrong until probed.

### Completion criteria {#input-completion}

- Built-in keyboard and touchpad usable in macOS.

### Current limits {#input-limits}

- Hardware: NOT RUN. Stage 1 targets console output only.

### Next action {#input-next_action}

- Collect the report descriptors for keyboard@5 and touchpad@2c from a Linux dump to prepare the first input patch.

### Evidence {#input-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7850 Wi-Fi 7 \(PCI id 17cb:1107 behind pcie4\) and WCN7850 Bluetooth on uart14, identical to the Yoga baseline.

### Configuration {#network-configuration}

- No Wi-Fi or Bluetooth components are selected in Stage 1; networking is intentionally deferred.

### Procedure {#network-procedure}

- Port Ath12kWifi/QcaBluetooth from the Yoga baseline in a later stage, keeping the same pcie4/uart14 wiring.

### Development findings {#network-findings}

- The thena DTSI describes the same WCN7850 PMU wiring and supplies as the Yoga DTS, so the future port is expected to be address-compatible.
- The public X1E Wi-Fi stack in the reference projects is incomplete \(see the sqlsec repository issue tracker\); real Wi-Fi bring-up needs the upstream UniXNU Ath12kWifi work, not the Yoga repository alone.

### Completion criteria {#network-completion}

- Wi-Fi scan and WPA2 association work from the macOS menu.

### Current limits {#network-limits}

- Hardware: NOT RUN. No network in Stage 1.

### Next action {#network-next_action}

- Track the upstream UniXNU Ath12kWifi component availability before scheduling this area.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Four WSA8845 amplifiers on swr0/swr3 \(woofer/tweeter per side, port maps 1 2 3 7 10 13 and 4 5 6 7 11 13\), a WCD9385 codec on swr1/swr2 for the 3.5 mm jack, and VA DMIC microphones.

### Configuration {#audio-configuration}

- No audio components are selected in Stage 1.

### Procedure {#audio-procedure}

- Re-use the Yoga WSA8845 SoundWire bring-up verbatim \(identical amplifier topology\), then add the swr1/swr2 WCD9385 headphone path as a Dell-specific stage.

### Development findings {#audio-findings}

- This is the only X1E board of the three public ports with a WCD9385 headphone codec: the Yoga Slim 7x has no 3.5 mm jack and skips the codec entirely, so the headphone path has no baseline to inherit.
- The WSA8845 speaker topology, supplies \(vreg\_l15b\_1p8, vreg\_l12b\_1p2\) and port maps in the thena DTSI are byte-identical to the Yoga Slim 7x DTS.
- The ADSP audio topology on this board ships in dell/latitude-7455/adsp\_dtbs.elf; the AudioReach subgraph IDs must be re-derived from the Dell blob.

### Completion criteria {#audio-completion}

- Speakers and microphone usable in macOS.

### Current limits {#audio-limits}

- Hardware: NOT RUN. Audio is out of Stage 1 scope.

### Next action {#audio-next_action}

- Collect the Dell adsp\_dtbs.elf and cdsp\_dtbs.elf from a DriverStore backup.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Battery and charging managed through pmic-glink and the ADSP; USB-C PD observed at 29-32 W on both ports in the field notes.

### Configuration {#power-configuration}

- sleep-disabled=1 defaults are inherited from the baseline; no battery reporting in Stage 1.

### Procedure {#power-procedure}

- Once hardware boots, add battery reporting and evaluate the APSS watchdog arming behavior observed during EL2 handoff.

### Development findings {#power-findings}

- Linux on this board reports working deep suspend with Wi-Fi resume on the Concept kernel, evidence the pmic-glink path is functional; nothing is inherited for macOS yet.

### Completion criteria {#power-completion}

- Battery percentage visible and stable in macOS.

### Current limits {#power-limits}

- Hardware: NOT RUN.

### Next action {#power-next_action}

- Record the pmic-glink battery endpoints from a Linux dump as reference material.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- UEFI boot log at ESP EFI/UniXNU/yoga-boot.log and XNU kernel log volume from the Yoga baseline tooling.

### Configuration {#diagnostics-configuration}

- tools/read-yoga-boot-log.py decodes kernel-boot-log.bin; tools/capture-yoga-cdc.ps1 captures the early USB CDC console inherited from the baseline.

### Procedure {#diagnostics-procedure}

- Ask every hardware tester to attach: a photo of the first console frame, EFI/UniXNU/yoga-boot.log and the kernel-boot-log.bin from the data volume.

### Development findings {#diagnostics-findings}

- The CDC console switch \(yoga-usb-cdc=1, yoga-early-usb-debug=1\) is a Yoga-mechanism that writes through the same DWC3 controller present on this board and is expected to transfer.
- All inherited identifiers \(yoga-gpu chosen node, yoga-\* boot arguments\) are SoC-generic names kept for patch compatibility; they do not describe Lenovo-specific behavior.

### Completion criteria {#diagnostics-completion}

- A contributor can reproduce a boot and hand back complete logs through the issue template.

### Current limits {#diagnostics-limits}

- No diagnostics have run on real hardware.

### Next action {#diagnostics-next_action}

- First field boot attempt with log collection.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- macOS 27.3 26C5035r IPSW components fetched in CI; the Yoga USB root packaging pipeline.

### Configuration {#packaging-configuration}

- tools/pack-stage1-esp.py assembles the latitude-7455-usb-root-esp artifact: UniXNU.efi, EL2-capable DarwinBoot.efi, prelinked kernel, ADT from dts/latitude\_7455.dts, trust caches, root policies, Data seed and GPU addon.

### Procedure {#packaging-procedure}

- Run the stage1-kernel.yml workflow end-to-end and download the artifact zip for deployment.

### Development findings {#packaging-findings}

- Release assets are produced by the same run that builds them: the tag-triggered job uploads latitude-7455-usb-root-esp.zip \(176 MB\) plus SHA256SUMS, kernel.prelinked.macho, prelink-report.json and a logs tarball to the pre-release; RELEASE-NOTES-STAGE1.md is the bilingual release body.
- CI fix: the Mesa build tree was cached but its generated Meson cross file tree/build/mesa-tu-macos27.cross was not, so a cache hit failed with FileNotFoundError on that path \(run 49690796962\); the cache now stores the cross file and the key moved to latitude-nativemetal-v3 to rebuild the tree once cleanly.
- The GPU addon is optional at packaging time: pack-stage1-esp.py receives --gpu-addon and the owner TrustCache only when the addon step succeeded, otherwise it packs the baseline TrustCache \(no owner module\) and the ESP stays deployable without Adreno acceleration.
- CI cache key bumped to v2 in stage1-kernel.yml; the build compiles from scratch once and re-saves a consistent object tree. Keep the v1 cache untouched as a fallback if v2 ever regresses.
- CI fix: stage1-kernel.yml now matches the upstream yoga workflow closure check verbatim; confirmed against ccmd16 baseline run 49357589201 logs.
- The packer, deploy script and log reader are inherited from the Yoga baseline with only the DTS path, DTB name and artifact names changed.

### Completion criteria {#packaging-completion}

- CI produces a sha-verified ESP zip on every push to main.

### Current limits {#packaging-limits}

- The artifact has never been deployed to real hardware.

### Next action {#packaging-next_action}

- Deploy the first artifact on a contributor machine.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

</div>
