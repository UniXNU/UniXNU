# Xiaomi 17 Pro \(pandora, SM8850\) \(lifengfeng05-code\)

[lifengfeng05-code/UniXNU](https://github.com/lifengfeng05-code/UniXNU)

<div v-pre>

Xiaomi 17 Pro \(pandora, SM8850\) runs iOS 27.3 build 24C69 through the UniXNU tooling in this repository. Configuration exists; firmware, storage, display, input, GPU and network work is still planned, and each area records what it needs next.

Source record: [porting.toml](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/porting.toml), `efe2eb8ed65716942bc7d492a5532fdaead7b666`.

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
- The kernel job builds and prelinks 24C69: run 52611902749 produced kernel.macho as an MH\_FILESET of 94093312 bytes, sha256 0687cd8678175b7196ae30639962cb88fabaab993334c408872f00e909081e29, closed over 65 collection images, and the native link produced the MH\_EXECUTE input of 22919832 bytes, sha256 5b78a6c13b86d3ed01231ee573ac43908d90b0e73fa353381974a97f17db8ff4.
- CONFIG\_XNU\_CRYPTO\_BOOTSTRAP has to be source here. With prelinked, emit\_prelink stops in fileset\_segmented.patch\_entry\_header with 'Expected one 32-byte corecrypto HMAC field', because that path reseals the collection's \_\_fips\_hmacs section and this kernel links build-corecrypto-14.py instead of carrying one.
- The fileset reference build cannot serve pandora yet: build-fileset-release-reference.py force-loads libArmCpu.a without the board stub archive and has no stub rule for the arm64\_platform\_\* hooks, so prelink runs without --fileset-reference and --allow-missing.

### Completion criteria {#configuration-completion}

- Every source pin resolves and ./unixnu status --os ios-27.3-24C69 reports the intended profile and patch order.

### Current limits {#configuration-limits}

- The kernelcache sha256 is pinned; early\_security\_init and the root volume anchors of 24C69 are not filled yet.

### Next action {#configuration-next_action}

- Start the package stage: build the firmware inputs the payload consumes.

### Evidence {#configuration-evidence}

- `source`: [Board identity, components, archives and payload inputs for pandora.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/board.toml)
- `source`: [SM8850 SoC manifest with the reviewed source revision.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/soc/soc.toml)
- `source`: [OS profile for Apple build 24C69 on arm64e.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/os-profiles/ios-27.3-24C69/profile.toml)
- `source`: [Kernel workflow that runs the documented unixnu sequence on macos-26.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/.github/workflows/kernel.yml)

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

- `source`: [Firmware section with the pandora DSC and FD paths plus the placeholder preflight.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/board.toml)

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

- `source`: [CPU nodes, affinity values and cluster types.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/dts/pandora.dts)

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

- `source`: [Placeholder ADT memory window for the boot bring-up.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/board.toml)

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

- `source`: [Disabled UFS controller and PHY nodes with placeholder addresses.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/dts/pandora.dts)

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

- `source`: [Splash region node applied to the boot image device tree.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/board.toml)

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

- `source`: [Button declaration with the three pandora keys.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/dts/pandora.dts)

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

- `source`: [GPU switch disabled for the SM8850 board.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/configs/pandora_ipados27_defconfig)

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

- `source`: [Component list without network drivers.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/board.toml)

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

- `source`: [Component list without audio drivers.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/board.toml)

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

- `source`: [Payload arguments used for the first test session.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/board.toml)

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
- The kernel stage is finished: prelink emits an MH\_FILESET of 94093312 bytes over 65 collection images and the native input is an MH\_EXECUTE of 22919832 bytes.
- package and firmware both need a UEFI checkout whose Platforms/Xiaomi holds pandoraPkg. Silicon/Qualcomm/KaanapaliPkg targets SM8850 \(its PcdSmbiosProcessorPartNumber is SM8850-AC\) and Platforms/OnePlus/infinitiPkg is a complete SM8850 platform package, so pandoraPkg is modelled on infinitiPkg rather than hand-written.
- The token that drives this repository cannot create repositories or forks \(the fork API answers 403\), so pandoraPkg arrives as uefi-overlay/ in this repository and CI copies it over the shared UEFI checkout before building.
- .github/workflows/kernel.yml runs under bash -o pipefail, so a failing unixnu step fails the job instead of reporting tee's status.
- The macOS job waits on a ubuntu-latest preflight, and tools/retry-kernel-run.py re-queues runs that GitHub cancelled without a runner.
- The firmware builds: run 52640288717 produced Build/pandoraPkg/DEBUG\_CLANGPDB/FV/SILICIUM\_UEFI.fd, 3145728 bytes, sha256 9df53ad9f9ecc549f67b0ca3e2d108cc73ac21e4bceea4ea9a218cb926bc2370, with FVMAIN at 99% and FVMAIN\_COMPACT at 32%.
- The package is built from source modules only. The reference board's include lists named 197 lines of its signed Qualcomm binaries under Binaries/infiniti, which are neither present nor ours to ship, so they were removed.
- Homebrew has no llvm bottle for the x64 macOS 26 image and compiles it for over an hour; LLVM-19.1.7-macOS-X64.tar.xz from the LLVM release page brings clang, ld.lld and llvm-objcopy in about four minutes.
- The payload refuses to invent the platform seed: with adt.unique\_chip\_id = required it stops unless --unique-chip-id HEX is passed, because the seed is deliberately kept out of every repository. The workflow takes it as an input; the bring-up value is the public 00000001 that the reference port's package.sh also defaults to.
- A first-install seed needs more than a flag: runtime.prepare only creates one as root \(or with passwordless sudo\), from a data\_seed\_tool, the OS disk image pulled out of the 13 GiB IPSW, and a 215 GiB sparse seed, and it refuses --init-data unless the same invocation builds the kernel. \[payload.runtime\] enabled = false therefore ships for the first image, which is the same state the annibale bring-up records.
- The payload compiles dts/pandora.dts into device-tree/hardware.dtb under the work directory, not into the build/pandora/pandora.dtb that \[bootimg\] dtb names, so the boot image step passes --dtb explicitly.
- The payload carries kernel.macho and reads it from the same workspace, so the firmware job builds the kernel itself; it does not inherit the kernel job's output.

### Completion criteria {#packaging-completion}

- The workflow uploads a boot image that the device accepts.

### Current limits {#packaging-limits}

- Two firmware values were inherited from the SM8850 reference and are now measured: the frame buffer is 1220x2656 \(wm size on the device, density 520\), and the ADT chip id is 0x294 from sys/devices/soc0/soc\_id 660. PcdCPUCoresStackBase \(0xC6E0D000\) is still the reference value.
- The device reports MemTotal 15446996 kB, a 16 GB unit, while dts/pandora.dts still carries a 0x80000000 placeholder window and payload.adt.owned\_memory\_size is 0x130000000. The window needs measuring from the UEFI memory map before it is widened.
- The whole chain builds: run 52682737986 passed firmware, kernel and payload, and pack the boot image, producing boot/boot.img of 29687808 bytes, sha256 45d78cf9a7bc13f7f53a2c26a6b7116c682d813e2db4d667ddf08a2515512862, with the ANDROID\! magic and header version 4 \(kernel 29677215 bytes, empty ramdisk\). The firmware volume of that run is SILICIUM\_UEFI.fd, 3145728 bytes, sha256 19a097999860304334c48844c9ddc012011bf6b6d2da48b3d83ce752f3419008.
- The image boots on hardware. fastboot boot accepted it \(28992 KB sent, Booting OKAY\) and the phone showed the UEFI console: BootShim and the volume started, SEC ran its constructors, the HOB list carried the FW handoff, DxeCore loaded at 0x000C202000 and drivers came up through DtPlatformDxe, GraphicsConsoleDxe and DiskIoDxe. The frame buffer, PcdCPUCoresStackBase and the DRAM window therefore work well enough to reach BDS.
- The first hardware stop is an ASSERT, not a crash: SaveRamManagerDxe reported Failed to Locate RAM Partition Protocol and RamManagerDxe asserted in AutoGen.c\(359\), which halts a DEBUG build. The protocol came from the signed Qualcomm binaries this package does not ship, so RamManagerDxe is out of the firmware volume for now.
- With RamManagerDxe out, the second hardware boot reached BDS: the phone drew the Project Silicium splash and logged the boot attempt. BDS then stopped with Unable to locate any 964E5B22-6459-11D2-8E39-00A0C969723B handles \(the Simple File System protocol\) and USB boot desired, but no USB devices found: the volume carried no boot option because the UniXNU application, UniXNUDxe, UniXNURamDiskDxe and DarwinBoot were never placed in it.
- The reference board splits those four: the application and UniXNUDxe in its FDF, RamDiskDxe and DarwinBoot in its DXE include, and all four in its DSC components. pandoraPkg now does the same, and the build log of run 52697282172 shows all four compiling, together with the UniXNULib and FdtLib library instances the DSC had to declare.
- FVMAIN is at 99% of its container after the boot chain went in \(5444192 of 5447680 bytes used, 3488 free\), so the next module needs a bigger volume rather than another INF line.
- The third hardware boot showed the UniXNU menu itself: logo, the four actions, and drivers 0 loaded / 0 failed, kits 0, acpi 0, with no entry found in red. The application runs, so BDS and the boot chain work, but the payload volume was never mounted and the built-in configuration has no boot entries.
- The payload handoff is a fixed-address mailbox: BootShim.S stores magic UNXNRDK1, the payload pointer and its length into 0xA70FF000, described there as inside FD Reserved, and UniXNURamDiskDxe reads the same address. That only holds when the volume sits at 0xA7100000, which the reference port uses; pandora inherited 0xC6900000 from the SM8850 package, so the mailbox landed in unrelated memory. \[uefi\_fd\] base is 0xA7100000 now and the UEFI stack follows at 0xA760D000.
- The payload does carry its own configuration: payload.py writes EFI/UniXNU/unixnu.toml with an xnu entry pointing at Payloads/kernel.macho, so a mounted volume gives the menu its entries without further files.
- The ADT the launcher boots carries everything the kernel reads before it has a console: chosen with dram-base, dram-size and random-seed, cpus with timebase-frequency and clock-frequency, arm-io and interrupt-controller, chip-id, unique-chip-id, and sweet-fbcon with reg, width, height and stride. tools/loader/check-adt.py checks those properties and workflows/loader.yml runs it, because a missing property stops the kernel before serial\_init, where nothing can report it.
- No kernel log yet: the run stopped at the menu before DarwinBoot handed off to XNU. The area stays planned until a boot reaches XNU.
- GitHub disabled Actions for the repository, so no workflow can be dispatched until it is re-enabled in the repository settings.

### Next action {#packaging-next_action}

- Run fastboot boot on the produced image and record the first kernel log.

### Evidence {#packaging-evidence}

- `source`: [Kernel workflow with artifact upload of the kernel and every step log.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/.github/workflows/kernel.yml)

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

- `source`: [Job summary and log artifact for each run.](https://github.com/lifengfeng05-code/UniXNU/blob/efe2eb8ed65716942bc7d492a5532fdaead7b666/.github/workflows/kernel.yml)

</div>
