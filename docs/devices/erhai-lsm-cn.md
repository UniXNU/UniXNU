# OnePlus Pad 2 Pro: XNU from a RAM payload \(Lsm-cn\)

[Lsm-cn/UniXNU-erhai](https://github.com/Lsm-cn/UniXNU-erhai)

<div v-pre>

OnePlus Pad 2 Pro \(OPD2413\) on SM8750P: arm64 iPadOS 17.7.11 bring-up from configuration through the first kernel checkpoint.

Source record: [porting.toml](https://github.com/Lsm-cn/UniXNU-erhai/blob/e75865b5c25a8946fb013a6ffd7ab52dab0a9f87/porting.toml), `e75865b5c25a8946fb013a6ffd7ab52dab0a9f87`.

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
| [Network](#network) | `not-applicable` |
| [Audio](#audio) | `not-applicable` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- The board identity: OnePlus Pad 2 Pro OPD2413, SM8750P, and the iPadOS 17.7.11 21H461 arm64 profile it runs.
- The SM8750 shared layer that owns the SoC DTSI, the SoC configuration fragment and the SoC patch series.
- The component catalog in the UniXNU checkout and the archive recipes each selected component needs.

### Configuration {#configuration-configuration}

- board.toml selects the SM8750 path: soc\_source = sm8750, os\_profile = ipados-17.7.11-21H461, defconfig erhai\_defconfig, with the full config fragment and patch series lists.
- The component selection is ArmDTPlatform, ArmCpu, SoftwareAES, XnuPrelink, DarwinBoot, GopFramebuffer and NativeRamBlock; every kernel-stage one has a component: entry in \[kernel\] archives.
- feeds.toml pins the SM8750 shared layer at IssacL04/UniXNU-sm8750-common@feaa135df4763e3c19a155402e6b17b124a12e13, vendored under vendor/sm8750 so the build needs no second network round trip.

### Procedure {#configuration-procedure}

- Copy examples/device, rename configs/example\_defconfig to configs/erhai\_defconfig and dts/board.dts to dts/erhai.dts, then complete every file the template marks.
- Run unixnu status -D ../UniXNU-erhai-sm8750 to read the resolved arch, SoC, OS and device profiles, the component revisions and the patch order.
- Run scripts/package.sh --check --no-deps to exercise configuration resolution and patch application without a toolchain.

### Development findings {#configuration-findings}

- The build workflow pins the UniXNU tree by commit and offers exactly one OS choice: \[package.defconfig\] maps ipados-17.7.11-21H461 to erhai\_defconfig, so any other profile would resolve and then fail on a missing defconfig mapping.
- Format 2 ignores the format 1 \[payload.adt\] keys that sheng uses for its own generator: tool, cpu\_regs, ipad\_identity and trust\_cache have no reader, because the ADT is built from dts/erhai.dts by scripts/unixnu/devicetree.py. owned\_memory\_size, unique\_chip\_id, chip\_id, packed\_data\_ramdisk and root\_match\_volume\_uuid do take effect.
- The arch profile already selects ArmDTPlatform, ArmCpu and XnuPrelink, but the kernel-stage components still need explicit component: entries in \[kernel\] archives: archive\_plan\(\) raises '\[kernel\] archives needs component entries for: ...' when one is missing.
- \[kernel\] archives must not list a component: entry for GopFramebuffer when it is also named in \[kernel\] embedded\_components, and must list one for every other kernel-stage component.
- The sheng kernel command line carries dozens of offline-legacy-\*, offline-hid-\*, offline-mobile-graphics-\* and touch/gpu/wifi switches. Those are read by patches that live in sheng's own repository, not by the 79 patches this tree applies, so copying them here would only add unread arguments to a 1000-byte budget.
- The OS profile prelink root set includes com.apple.driver.AppleMobileFileIntegrity and com.apple.driver.ApplePMGR. AMFI panics with 'AMFI: No PMGR' when no policy manager publishes a nub, and nothing on this board publishes one, so the roots have to be reduced for this board before the prelink step is run.
- package-linux.yml carries the same configuration and adds no keys: it differs from package.yml only in the host, the toolchain source and the diagnostics its stop\_after choice allows. The Linux host is not a second description of the board, so the two workflows must be kept in step by hand when a board key changes.
- Its stop\_after choice exists because a first full run costs an hour and the failures come in order: check resolves board.toml without a toolchain, kernel proves the Linux kernel path, firmware proves the EDK II build, and only an empty stop\_after runs the whole release through pack and verify.
- The toolchain step also installs the xcrun, plutil and codesign shims into /usr/bin from the checked-out revision, because setup-toolchain.py writes them there for xnu's makefiles and the release asset only carries the /opt/unixnu-linux prefix.
- The workflow hands GITHUB\_TOKEN to every step as github.token: prepare-xnu-source.py and the other fetchers read Apple's sources through api.github.com, and a hosted runner's shared address has already spent the anonymous quota, which surfaces as HTTP 403 in the middle of the kernel step rather than as a board configuration error.

### Completion criteria {#configuration-completion}

- Every source pin resolves and unixnu status shows the intended profiles, component revisions and patch order.
- scripts/package.sh --check completes configuration resolution and applies all 62 patches of the arch, SoC, OS and device series in order.
- The record checker reports thirteen structured areas checked and no error.

### Current limits {#configuration-limits}

- The configuration has been resolved and the patch series applied on the host. The kernel, the firmware volume and the boot image have not been built: that step needs the macOS toolchain of scripts/linux/setup-toolchain.py and has not run for this board.
- The SM8750 shared layer is vendored under vendor/sm8750 and not fetched: unixnu status reports 'not reproducible: 1 local source\(s\) are not pinned by unixnu.lock' until feeds.toml carries a git commit for it.

### Next action {#configuration-next_action}

- Publish UniXNU-sm8750-common, then replace the placeholder commit in feeds.toml with the reviewed hash.
- Run scripts/package.sh --check --os ipados-17.7.11-21H461 on a host with dtc to exercise the preflight, then build the kernel on macOS.

### Evidence {#configuration-evidence}

- `source`: [The tracked file list, the resolve and verify commands, and the format 2 board configuration fields used in board.toml.](https://unixnu.com/porting/device-repository)
- `source`: [The porting steps, the template copy command and the completion requirements this record follows.](https://unixnu.com/porting/steps)
- `source`: [The format 2 board of the reference SM8550 device, used for the section layout of board.toml and the kernel argument set.](https://github.com/UniXNU/UniXNU-sheng/blob/main/board.toml)
- `source`: [The SM8750 SoC device tree this board's shared layer is derived from: eight CPUs at MPIDR 0 through 0x500 plus 0x10000 and 0x10100, a 19.2 MHz timebase, GICD at 0x16000000 and PSCI method smc.](https://github.com/IssacL04/UniXNU-sm8750-common/blob/main/dts/sm8750.dtsi)

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- The official OnePlus fastboot archive that carries the firmware inputs of this board.
- The Mu-Silicium device configuration, the DSC path and the firmware volume path of the board.
- The firmware volume layout the stock bootloader expects: the flash descriptor base and the boot shim.

### Configuration {#firmware-configuration}

- board.toml \[firmware\] names the erhai device configuration, the OnePlus erhaiPkg DSC, the SILICIUM\_UEFI.fd path and the Mu submodules the board needs.
- \[firmware.defines\] sets the board model, secure boot, memory protection and ship mode values.
- \[bootimg\] publishes the splash region node the stock bootloader expects, at 0xfc800000 with size 0x2b00000.

### Procedure {#firmware-procedure}

- Fill the \[firmware.image\] archive entry with the OnePlus release URL, its SHA-256, its MD5 and its byte count.
- List every extracted firmware input with its source and its SHA-256 in proprietary-files.txt.
- Wire the UniXNU modules into the platform package: the boot menu, the boot option registration and the log exporter in the DSC \[Components\] and the FDF, the RAM disk driver and the XNU loader in the DXE module list, and the UniXNULib, FdtLib and HobLib mappings in the DSC \[LibraryClasses\].

### Development findings {#firmware-findings}

- The OnePlus ABL replaces the ramdisk field of a fastboot boot image with the init\_boot ramdisk, so \[bootimg\] embed\_payload = true keeps the payload inside the kernel field.
- The vendor binary set of this board is not published as a separate archive by the vendor; it lives in the uefi and vendor partitions of the official over-the-air package.

### Completion criteria {#firmware-completion}

- The firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.
- Every firmware input in proprietary-files.txt is pinned by hash and the preflight passes on a clean checkout.

### Current limits {#firmware-limits}

- No firmware input is pinned yet and the firmware volume has not been built for this board.

### Next action {#firmware-next_action}

- Pin the official package in board.toml \[firmware.image\] and populate proprietary-files.txt from it.

### Evidence {#firmware-evidence}

- `source`: [The firmware integration requirements the DSC and FDF have to meet, including the RAM disk and file system support.](https://unixnu.com/porting/uefi-firmware)
- `source`: [The packaging steps the device script runs, in the order the record reports them.](https://unixnu.com/porting/packaging)

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- The CPU topology of the board: eight Oryon cores, cores 0 to 5 in cluster 0 and cores 6 and 7 in cluster 1, at MPIDRs 0x000 to 0x500, 0x10000 and 0x10100.
- The GIC layout: GICD at 0x16000000 with size 0x10000, the redistributor region at 0x16080000 with size 0x200000 and a 0x40000 stride.
- The architectural timebase of the SoC: 19.2 MHz.

### Configuration {#cpu-configuration}

- dts/erhai.dts enables the boot CPU only and keeps the seven secondary cores disabled.
- The ADT publishes one core and the kernel command line carries cpus=1.
- The SoC configuration fragment enables the PAN handling the Oryon cores need.

### Procedure {#cpu-procedure}

- Read the core list and the MPIDRs from the board and check them against the SoC DTSI.
- Bring the board up with one CPU, then confirm the kernel reaches the platform expert and the timer ticks.
- Enable the secondary cores one cluster at a time, with the secondary entry path, the per-core stacks and the redistributor bring-up qualified first.

### Development findings {#cpu-findings}

- The secondary-core entry path has not been exercised on this board, so the ADT publishes one core and kernel\_args carries cpus=1. Publishing eight cores while the kernel is told cpus=1 leaves seven CPUs nothing brings online, and an Apple kext that waits on secondaries times out on them.
- The GIC node carries unixnu,adt-name = "intc" and an \#interrupt-cells of 3, which is what the generator exports into arm-io; a node without unixnu,adt-name is not exported at all.
- The arm-io window is computed from the exported hardware registers, aligned to 16 MiB: the GIC at 0x16000000 produces a base of 0x16000000 and a 16 MiB span. An exported register below 16 MiB makes the generator refuse the tree.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and the timer and IPI handling work on each enabled CPU.
- The published CPU count matches the enabled CPU count in the device tree.
- The GIC and redistributor layout of the board matches the memory map of the firmware.

### Current limits {#cpu-limits}

- Only the boot CPU is published and the SMP path is untested on this board.
- The interrupt controller layout and the timer rate have not been read off this unit; the values come from the vendor device tree of the SoC.

### Next action {#cpu-next_action}

- Bring the board up with one CPU and record the first checkpoint, then enable a second core and repeat.

### Evidence {#cpu-evidence}

- `source`: [The SoC device tree this board includes: eight CPUs at MPIDR 0, 0x100 through 0x500, 0x10000 and 0x10100, a 19.2 MHz timebase, the GIC at 0x16000000 and the PSCI method smc.](https://github.com/IssacL04/UniXNU-sm8750-common/blob/main/dts/sm8750.dtsi)
- `source`: [The checkpoint order the CPU area reports against.](https://unixnu.com/porting/bring-up)

## Memory and DMA {#memory}

`planned`

Components: `GopFramebuffer`, `RamBlock`.

### Hardware and dependencies {#memory-inputs}

- The DRAM window of the board at 0x80000000 and the size the iPadOS 17.7.11 kernelcache is qualified against.
- The reserved regions the stock bootloader and the firmware volume need.
- The SMMU and the DMA engines of the SoC.

### Configuration {#memory-configuration}

- dts/erhai.dts declares one contiguous DRAM range of 2 GiB at 0x80000000, and board.toml carries the same size as payload.dram\_size.
- The reserved-memory nodes carry the splash region at 0xfc800000 with size 0x2b00000 and the hypervisor region at 0x80000000 with size 0x600000.
- The ADT hands a 256 MiB window to DarwinBoot through payload.adt.owned\_memory\_size.

### Procedure {#memory-procedure}

- Compile the board device tree and inspect the ADT resources the drivers consume.
- Compare the memory map of the firmware with the DRAM range and the reservations of the device tree.
- Check every DMA engine against its allocated range and its cache policy.

### Development findings {#memory-findings}

- The generator requires exactly one contiguous DRAM range and refuses a tree with two memory nodes or one node with two reg tuples.
- payload.dram\_size must equal the size in the device tree; the generator raises 'payload.dram\_size differs from the hardware DTS' otherwise.
- The owned-memory window must be 256 MiB to 16 GiB in 2 MiB steps. 256 MiB is the largest single Reserved descriptor in this board's firmware memory map, and DarwinBoot does AllocatePages\(AllocateAddress\) against one descriptor, so a larger request can never be satisfied.
- The unit carries 11.17 GiB usable DRAM, but the board declares 2 GiB: the physmap and the page allocator must not reach addresses the kernelcache was never qualified against.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and the ADT resources match the memory map of the firmware.
- Every enabled DMA engine accesses its allocated range with the documented cache policy.
- The kernel memory map matches the DRAM range published in the device tree.

### Current limits {#memory-limits}

- The size of the reserved regions has not been read off this unit; the splash region and the hypervisor region are the only ones described.
- The SMMU takeover for the GPU and the display engines is not part of this port.

### Next action {#memory-next_action}

- Record the reserved regions with their sizes from a device tree dump of the official package and compare them with dts/erhai.dts.

### Evidence {#memory-evidence}

- `source`: [The device tree conversion rules and the ADT resource layout the memory area reports against.](https://unixnu.com/porting/device-tree)
- `source`: [The reference board records 0x80000000 as the SMEM RAM-table value on its SoC and the window its kernelcache is qualified against.](https://github.com/UniXNU/UniXNU-sheng/blob/main/board.toml)

## Storage and root {#storage}

`planned`

Components: `NativeRamBlock`, `SoftwareAES`.

### Hardware and dependencies {#storage-inputs}

- The UFS host controller of the SoC at 0x1d84000 and its PHY.
- The partition layout of the unit and the Data seed the OS mounts.

### Configuration {#storage-configuration}

- CONFIG\_XNU\_NATIVE\_RAM\_BLOCK is enabled and CONFIG\_XNU\_NATIVE\_UFS is not set: the first stage has no storage root.
- dts/sm8750.dtsi describes the UFS host and PHY nodes with status = disabled.
- CONFIG\_XNU\_SOURCE\_CORECRYPTO14 and CONFIG\_XNU\_SOURCE\_PTHREAD provide the keystore and pthread providers the OS expects.
- SoftwareAES is selected because the iPadOS 17 profile of this board is arm64 and the arm64 arch profile carries it; the board's \[components\] list replaces that profile's, so the component and its archive recipe are named here explicitly.

### Procedure {#storage-procedure}

- Bring the board up with the RAM block only, then confirm the kernel reaches the root-device wait.
- Enable the UFS host, then the storage stack, then the root mount.

### Development findings {#storage-findings}

- The crypto bootstrap has to come from the prelinked kext rather than from the source provider: registering both trips assert\(\!prng\_ready\) during early\_boot, so CONFIG\_XNU\_CRYPTO\_BOOTSTRAP is "prelinked".

### Completion criteria {#storage-completion}

- The kernel mounts the OS volume and the Data volume and reaches the first user-space process.

### Current limits {#storage-limits}

- No storage root is configured; the board stops at the root-device wait.

### Next action {#storage-next_action}

- Enable CONFIG\_XNU\_NATIVE\_UFS and the UFS node once the RAM block path is verified on the unit.

### Evidence {#storage-evidence}

- `source`: [The UFS bring-up order and the storage inputs the record reports against.](https://unixnu.com/porting/ufs)

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- The panel of the board and the framebuffer the bootloader paints into.
- The GOP framebuffer the firmware publishes for the platform expert.

### Configuration {#display-configuration}

- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY is enabled: the first stage draws the video console straight into the framebuffer DarwinBoot fills from the UEFI GOP.
- The splash region at 0xfc800000 with size 0x2b00000 is reserved in dts/erhai.dts so the OS cannot allocate over the picture it is still scanning out.

### Procedure {#display-procedure}

- Bring the board up and confirm the platform expert publishes the framebuffer.
- Confirm the boot-progress checkpoints reach the screen.

### Development findings {#display-findings}

- The legacy display path is what makes a black screen distinguishable from a kernel that never started: without it there is no console at all on this board.

### Completion criteria {#display-completion}

- The platform expert publishes the framebuffer and the video console draws to the panel.

### Current limits {#display-limits}

- The panel driver and the GPU-backed display path are not part of this port.

### Next action {#display-next_action}

- Confirm the GOP framebuffer geometry against the splash reservation on the first boot.

### Evidence {#display-evidence}

- `source`: [The display bring-up order the record reports against.](https://unixnu.com/porting/display)

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- The three buttons the unit reports: power, volume-up and volume-down.
- The Novatek NT36536 touch controller.

### Configuration {#input-configuration}

- No input driver is selected for the first stage.

### Procedure {#input-procedure}

- Add the button node to the ADT through board.toml \[adt.buttons\] once the platform expert path is verified.
- Add the touch controller after the input stack is enabled.

### Development findings {#input-findings}

- A buttons node written in the device tree is ignored: the generator only reads \[adt.buttons\] from board.toml and emits it as a configured child of the ADT root.

### Completion criteria {#input-completion}

- The platform expert publishes the buttons and the touch controller reports events.

### Current limits {#input-limits}

- No input device is published yet.

### Next action {#input-next_action}

- Add \[adt.buttons\] to board.toml and verify the key events reach the console.

### Evidence {#input-evidence}

- `source`: [The input bring-up order the record reports against.](https://unixnu.com/porting/input)

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- The Adreno GPU of the SoC at 0x3d00000, its GMU and its SMMU.
- The GPU firmware the vendor ships in the vendor partition.

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO is not set: the first stage has no GPU.

### Procedure {#gpu-procedure}

- Enable the GPU nodes in the SoC DTSI, then the SMMU takeover, then the Metal path.

### Development findings {#gpu-findings}

- The GPU, GMU and GPU SMMU nodes are present in the shared DTSI but disabled, so no board gets them by accident.

### Completion criteria {#gpu-completion}

- The GPU initializes and the Metal path reaches the first command buffer.

### Current limits {#gpu-limits}

- No GPU support is part of this port.

### Next action {#gpu-next_action}

- Leave the GPU path out until the platform expert and the display console are verified on the unit.

### Evidence {#gpu-evidence}

- `source`: [The GPU bring-up order the record reports against.](https://unixnu.com/porting/gpu)

## Network {#network}

`not-applicable`

### Hardware and dependencies {#network-inputs}

- The board has no wired network controller and no Wi-Fi driver is part of this port.

### Configuration {#network-configuration}

- No network driver is selected.

### Procedure {#network-procedure}

- Revisit this area when a Wi-Fi or USB network path is added.

### Development findings {#network-findings}

- The first stage has no network stack, and nothing in this port depends on one.

### Completion criteria {#network-completion}

- Not applicable to this stage of the port.

### Current limits {#network-limits}

- No network support is part of this port.

### Next action {#network-next_action}

- Revisit only if a network path becomes a bring-up requirement.

### Evidence {#network-evidence}

- `source`: [The network bring-up order this area would follow.](https://unixnu.com/porting/network)

## Audio {#audio}

`not-applicable`

### Hardware and dependencies {#audio-inputs}

- The board audio path is not part of this port.

### Configuration {#audio-configuration}

- No audio driver is selected.

### Procedure {#audio-procedure}

- Revisit this area when the DSP and codec path is added.

### Development findings {#audio-findings}

- The first stage has no audio stack, and nothing in this port depends on one.

### Completion criteria {#audio-completion}

- Not applicable to this stage of the port.

### Current limits {#audio-limits}

- No audio support is part of this port.

### Next action {#audio-next_action}

- Revisit only if audio becomes a bring-up requirement.

### Evidence {#audio-evidence}

- `source`: [The audio bring-up order this area would follow.](https://unixnu.com/porting/audio)

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- The PMIC of the SoC and the two CPU frequency policies of the two clusters.
- The watchdog the firmware arms before the kernel starts.

### Configuration {#power-configuration}

- kernel\_args carries disable-watchdogd=1 so the firmware watchdog does not reset the board during bring-up.

### Procedure {#power-procedure}

- Disable the watchdog, then add the PMIC, then the CPU frequency policies.

### Development findings {#power-findings}

- The two clusters are separate frequency policies; cluster 1 holds the two prime cores and has to be treated as the prime cluster by any later power policy.
- The first image disables the kernel-side layers whose providers this tree does not carry: the mockfs fixture, the iPadOS display probe, the RAM block and the boot progress bar. None of them touches a clock or a rail, and each comes back as an own step with its component, so the board's power description is still the one below.

### Completion criteria {#power-completion}

- The board runs without a watchdog reset and the CPU frequency policies are published.

### Current limits {#power-limits}

- No power management is part of this port.

### Next action {#power-next_action}

- Keep the watchdog disabled until the kernel reaches a stable checkpoint on the unit.

### Evidence {#power-evidence}

- `source`: [The power bring-up order the record reports against.](https://unixnu.com/porting/power)

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- The macOS toolchain the kernel build needs.
- The platform seed of the unit, supplied through UNIXNU\_UNIQUE\_CHIP\_ID.

### Configuration {#packaging-configuration}

- \[package\] unixnu points at the UniXNU checkout and \[package.defconfig\] maps the OS profile to erhai\_defconfig.
- payload.adt.unique\_chip\_id = "required" keeps the per-unit seed out of the repository; payload.py reads it from --unique-chip-id or UNIXNU\_UNIQUE\_CHIP\_ID.
- \[payload\] size\_mib = 192 leaves room for the \~67 MiB prelinked kernel, the \~11 KiB ADT and a Data seed later.

### Procedure {#packaging-procedure}

- Run scripts/package.sh --check --os ipados-17.7.11-21H461 on a host with dtc.
- Run the full scripts/package.sh on macOS or on the workflow's macOS runner, with UNIXNU\_UNIQUE\_CHIP\_ID set as a secret.

### Development findings {#packaging-findings}

- package.yml builds against Lsm-cn/UniXNU pinned at a6ff7768bba6b9f285ac4c3e5b2c5d4904a016a3, not against UniXNU/UniXNU: the core tree has no embed\_payload support in scripts/unixnu/bootimg.py, and this board cannot boot without it.
- scripts/package.sh is fixed and identical in every device repository: a board changes board.toml, never the script.
- The prelink step reads the kernelcache from the OS profile's IPSW, and the kernel binary from the kernel build; it fails with 'not found; run "unixnu build kernel" first' when the kernel has not been built.
- panic\_screen stays false: payload.py shells out to scripts/patch-xnu-entry-probe.py for it, and that script is not in this tree, so enabling it fails the payload step after the whole kernel has been built.
- The macOS workflow cannot start at all: GitHub stopped handing out its hosted macOS runners, and a job labelled macos-26 sat queued with no runner and no steps for fifteen minutes before being cancelled. A probe across macos-26, macos-latest and macos-15 was starved the same way while ubuntu jobs started within seconds, so this is capacity, not configuration.
- package-linux.yml exists because of that: scripts/build-xnu-4k-baseline.sh already switches on uname -s and calls scripts/linux/prepare-xnu.py, and the two steps Linux cannot do \(--skip-setup and seed-data-grow\) are the two a RAM payload never uses.
- The Linux toolchain cannot come from a distribution clang: setup-toolchain.py rebuilds LLVM with llvm-xnu-builtin-type.patch and refuses one without \_\_builtin\_xnu\_type\_summary. Lsm-cn/UniXNU builds it once in its toolchain workflow and publishes it as the toolchain-v1 release asset, which package-linux.yml downloads instead of rebuilding.
- The toolchain download needs no credentials because it comes from a public release asset: actions/cache does not cross repositories, so a cache entry built by Lsm-cn/UniXNU would never be visible to this repository's job.
- That asset covers /opt/unixnu-linux only, while the kernel step also needs the three /usr/bin shims that setup-toolchain.py installs. Copying them from the review-pinned UniXNU checkout keeps the asset free of absolute paths outside its prefix and keeps the shims at the same revision as the toolchain they call.
- The build reaches api.github.com for Apple's DriverKit headers before it compiles anything, so the job authenticates those calls with github.token; without it the kernel step dies on an anonymous rate limit that has nothing to do with the board.

### Completion criteria {#packaging-completion}

- The packaging script runs deps, preflight, patches, build, pack and verify to success and writes a boot image whose kernel field carries the payload.

### Current limits {#packaging-limits}

- Only the --check path has been exercised: the kernel, the payload and the boot image have not been built for this board.

### Next action {#packaging-next_action}

- Run the full packaging script on a macOS host and record the artifacts it writes.

### Evidence {#packaging-evidence}

- `source`: [The packaging steps and the fixed device script this area reports against.](https://unixnu.com/porting/packaging)
- `source`: [The local build inputs and the environment variables the packaging step reads.](https://unixnu.com/reference/configuration)

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- The serial backend and the boot-progress checkpoints the kernel can print.

### Configuration {#diagnostics-configuration}

- kernel\_args carries -v, serial=3, debug=0x14e, boot-progress=2 and -enable\_kprintf\_spam.
- CONFIG\_XNU\_BOOT\_PROGRESS and CONFIG\_XNU\_EARLY\_BOOT\_PROGRESS are enabled so the S1..S6 screen checkpoints are compiled in.

### Procedure {#diagnostics-procedure}

- Boot the board with the debug command line and record the last checkpoint that reaches the screen.

### Development findings {#diagnostics-findings}

- boot-progress=2 is read by patches/xnu-12377/native-work-interval-trace.patch, so it is one of the few sheng arguments that does apply to this tree.
- A panic without panic\_screen prints to a serial port nothing is listening to and the screen simply stops; the boot-progress checkpoints are the substitute.

### Completion criteria {#diagnostics-completion}

- The last confirmed checkpoint of every boot is recorded with the command line and the image revision.

### Current limits {#diagnostics-limits}

- No boot has been recorded for this board yet.

### Next action {#diagnostics-next_action}

- Record the first boot's last checkpoint and the arguments used.

### Evidence {#diagnostics-evidence}

- `source`: [The green-bar diagnosis and the boot-progress checkpoints this area reports against.](https://unixnu.com/guide/debugging)

</div>
