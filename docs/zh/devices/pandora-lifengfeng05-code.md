# Xiaomi 17 Pro \(pandora, SM8850\) \(lifengfeng05-code\)

[lifengfeng05-code/UniXNU](https://github.com/lifengfeng05-code/UniXNU)

<div v-pre>

Xiaomi 17 Pro \(pandora, SM8850\) runs iOS 27.3 build 24C69 through the UniXNU tooling in this repository. Configuration exists; firmware, storage, display, input, GPU and network work is still planned, and each area records what it needs next.

源记录: [porting.toml](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/porting.toml), `bae802c188f7485ec7e65df1370354738586cab6`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `planned` |
| [CPU 与中断](#cpu) | `planned` |
| [内存与 DMA](#memory) | `planned` |
| [存储与根卷](#storage) | `planned` |
| [显示](#display) | `planned` |
| [输入](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [网络](#network) | `planned` |
| [音频](#audio) | `planned` |
| [电源](#power) | `planned` |
| [镜像组装](#packaging) | `planned` |
| [诊断](#diagnostics) | `planned` |

## 配置 {#configuration}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`, `RamBlock`, `VerifiedRoot`, `GopFramebuffer`, `AppleKeyStoreState`.

### 硬件与依赖 {#configuration-inputs}

- pandora is SM8850 \(qcom,canoe\); its CPU topology is 6 performance cores at MPIDR Aff2 0 and 2 prime cores at Aff2 1.
- The target is Apple build 24C69 taken from the iPhone18,1 restore image \(v53ap, t8150, chip 33104, board 12\).

### 配置 {#configuration-configuration}

- board.toml sets name pandora, soc SM8850, soc\_source sm8850, kit pandora and os\_profile ios-27.3-24C69 with 16K CPU pages.
- The SM8850 SoC source is local: soc/soc.toml, soc/dts/sm8850.dtsi, soc/configs/sm8850.config and soc/patches/xnu/series, selected by feeds.toml with local = "soc".
- os-profiles/ios-27.3-24C69 carries its own configs/ipados.config and patches/xnu/series, so the OS layer does not point at another family's section.
- feeds.toml selects the local SoC manifest because the sm8850 git feed carried no soc.toml and resolve\_soc rejected it.
- unixnu.lock records every resolved source commit.

### 操作步骤 {#configuration-procedure}

- Run ./unixnu defconfig pandora\_ipados27\_defconfig -D ../UniXNU along with fetch, status and tree.
- Run tools/build-kernel.sh on a macOS host, or .github/workflows/kernel.yml from Actions with os ios-27.3-24C69.

### 开发经验 {#configuration-findings}

- unixnu resolves a device os-profiles directory after the core profiles/os directory, so the 24C69 profile needs no change in UniXNU.
- unixnu remembers -D only in out/state.json, so every workflow step passes it explicitly.
- package/PandoraPlatformStubs.c defines the six board hooks ArmCpu links against as no-ops, and \[kernel\] archives builds it into libPandoraPlatform.a before the final link.
- board.toml sets device\_tree.include\_dirs to soc:dts, so dts/pandora.dts includes the shared sm8850.dtsi instead of carrying a private copy of the GIC and PSCI nodes.
- A workflow step that pipes unixnu into tee reports tee's status; the job now runs under bash -o pipefail so a failed step fails the job.
- The kernel job builds and prelinks 24C69: run 52611902749 produced kernel.macho as an MH\_FILESET of 94093312 bytes, sha256 0687cd8678175b7196ae30639962cb88fabaab993334c408872f00e909081e29, closed over 65 collection images, and the native link produced the MH\_EXECUTE input of 22919832 bytes, sha256 5b78a6c13b86d3ed01231ee573ac43908d90b0e73fa353381974a97f17db8ff4.
- CONFIG\_XNU\_CRYPTO\_BOOTSTRAP has to be source here. With prelinked, emit\_prelink stops in fileset\_segmented.patch\_entry\_header with 'Expected one 32-byte corecrypto HMAC field', because that path reseals the collection's \_\_fips\_hmacs section and this kernel links build-corecrypto-14.py instead of carrying one.
- The fileset reference build cannot serve pandora yet: build-fileset-release-reference.py force-loads libArmCpu.a without the board stub archive and has no stub rule for the arm64\_platform\_\* hooks, so prelink runs without --fileset-reference and --allow-missing.

### 完成条件 {#configuration-completion}

- Every source pin resolves and ./unixnu status --os ios-27.3-24C69 reports the intended profile and patch order.

### 当前范围 {#configuration-limits}

- The kernelcache sha256 is pinned; early\_security\_init and the root volume anchors of 24C69 are not filled yet.

### 下一步 {#configuration-next_action}

- Start the package stage: build the firmware inputs the payload consumes.

### 证据 {#configuration-evidence}

- `source`: [Board identity, components, archives and payload inputs for pandora.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/board.toml)
- `source`: [SM8850 SoC manifest with the reviewed source revision.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/soc/soc.toml)
- `source`: [OS profile for Apple build 24C69 on arm64e.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/os-profiles/ios-27.3-24C69/profile.toml)
- `source`: [Kernel workflow that runs the documented unixnu sequence on macos-26.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/.github/workflows/kernel.yml)

## 固件与启动 {#firmware}

`planned`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- No pandora UEFI repository exists; board.toml keeps the sheng fork pinned as a placeholder.

### 配置 {#firmware-configuration}

- firmware.config is pandora and firmware.dsc names Platforms/Xiaomi/pandoraPkg/pandora.dsc.

### 操作步骤 {#firmware-procedure}

- Create pandoraPkg with UniXNU, UniXNUDxe, DarwinBoot, UniXNURamDiskDxe, DiskIoDxe and FAT drivers.
- Run ./unixnu build firmware with --uefi pointing at the pandora UEFI checkout.

### 开发经验 {#firmware-findings}

- The firmware volume base and size are unknown until the pandora boot image header is read from the vendor boot image.
- board.toml keeps the firmware paths as a placeholder: the DSC and FD names are pandoraPkg, which no published UEFI repository provides yet.

### 完成条件 {#firmware-completion}

- The firmware build emits SILICIUM\_UEFI.fd and the payload volume is readable from the boot menu.

### 当前范围 {#firmware-limits}

- No firmware can be built for pandora yet.

### 下一步 {#firmware-next_action}

- Create the pandoraPkg platform package.

### 证据 {#firmware-evidence}

- `source`: [Firmware section with the pandora DSC and FD paths plus the placeholder preflight.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/board.toml)

## CPU 与中断 {#cpu}

`planned`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- SM8850 brings cores up through PSCI 1.0 over SMC and configures power through SCMI over PDP.

### 配置 {#cpu-configuration}

- dts/pandora.dts includes soc/dts/sm8850.dtsi and declares the eight Oryon cores with their MPIDR affinity values, cpu0-cpu5 as the E cluster and cpu6-cpu7 as the P cluster.

### 操作步骤 {#cpu-procedure}

- Record ID\_AA64ISAR1\_EL1 and ID\_AA64ISAR2\_EL1 on every core for the FEAT\_PAuth requirement of the arm64e profile.
- Boot with smp=1 and armcpu-self-ipi=1 and collect the per-core telemetry.

### 开发经验 {#cpu-findings}

- The device tree carries only the GIC and timer bindings the kernel needs; no clock or interconnect driver exists.

### 完成条件 {#cpu-completion}

- Every enabled core reaches the idle loop without a panic and reports its frequency.

### 当前范围 {#cpu-limits}

- Clock and interconnect control is not implemented.

### 下一步 {#cpu-next_action}

- Record the PAC capability of each core and port the PMGR and SCMI operations.

### 证据 {#cpu-evidence}

- `source`: [CPU nodes, affinity values and cluster types.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/dts/pandora.dts)

## 内存与 DMA {#memory}

`planned`

组件: `DarwinBoot`.

### 硬件与依赖 {#memory-inputs}

- The pandora memory map is not measured; the owned window in board.toml is a placeholder.

### 配置 {#memory-configuration}

- payload.adt owned\_memory\_size is 0x130000000 until the UEFI map is read.

### 操作步骤 {#memory-procedure}

- Dump the UEFI memory map and record the free ranges, then set owned\_memory\_size and owned\_memory\_excluded\_ranges from it.

### 开发经验 {#memory-findings}

- The vendor device tree reserves the splash region at 0xfc800000 with a length of 0x2b00000.

### 完成条件 {#memory-completion}

- The kernel adopts the published window and the reserved ranges stay outside it.

### 当前范围 {#memory-limits}

- Window sizing per memory SKU is not measured.

### 下一步 {#memory-next_action}

- Capture the UEFI memory map and update the payload ADT window.

### 证据 {#memory-evidence}

- `source`: [Placeholder ADT memory window for the boot bring-up.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/board.toml)

## 存储与根卷 {#storage}

`planned`

组件: `RamBlock`, `VerifiedRoot`.

### 硬件与依赖 {#storage-inputs}

- SM8850 uses a UFS host controller with a QMP PHY; the pandora register windows are not verified.

### 配置 {#storage-configuration}

- The ufshc and ufsphy nodes are present and disabled until the addresses are confirmed.
- CONFIG\_XNU\_NATIVE\_RAM\_BLOCK provides the RAM block device for the Data seed; VerifiedRoot carries the owner root policy.

### 操作步骤 {#storage-procedure}

- Read the pandora device tree from the vendor boot image, correct the two nodes, then enable them together with a live partition read.

### 开发经验 {#storage-findings}

- ShengUfs binds SM8550 register windows and cannot be reused unchanged.

### 完成条件 {#storage-completion}

- A read of the userdata partition returns the expected magic bytes at the documented offset.

### 当前范围 {#storage-limits}

- No UFS driver is selected.

### 下一步 {#storage-next_action}

- Confirm the UFS register windows from the vendor device tree.

### 证据 {#storage-evidence}

- `source`: [Disabled UFS controller and PHY nodes with placeholder addresses.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/dts/pandora.dts)

## 显示 {#display}

`planned`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- The panel and the DPU register block of pandora are not measured.

### 配置 {#display-configuration}

- The splash region is declared at 0xfc800000 with length 0x2b00000 for the replaced framebuffer.
- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY links the legacy display path that GopFramebuffer feeds.

### 操作步骤 {#display-procedure}

- Capture the UEFI framebuffer geometry from the boot menu and record the panel mode before writing a display driver.

### 开发经验 {#display-findings}

- The legacy display path is linked but no pandora DPU driver exists.

### 完成条件 {#display-completion}

- The kernel draws the boot log on the internal panel.

### 当前范围 {#display-limits}

- No scanout is implemented.

### 下一步 {#display-next_action}

- Measure the UEFI framebuffer and the DPU register block.

### 证据 {#display-evidence}

- `source`: [Splash region node applied to the boot image device tree.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/board.toml)

## 输入 {#input}

`planned`

### 硬件与依赖 {#input-inputs}

- Volume and power keys are reported by the PMK8850 PON block and TLMM GPIOs.

### 配置 {#input-configuration}

- The buttons node names hold, voldown and volup and sets home-button-type 2.

### 操作步骤 {#input-procedure}

- Add a touch driver for the pandora panel and record key and touch events.

### 开发经验 {#input-findings}

- No pandora touch driver exists and ShengHidInput binds sheng hardware.

### 完成条件 {#input-completion}

- Key presses and touch events reach the kernel event driver.

### 当前范围 {#input-limits}

- Touch is not implemented.

### 下一步 {#input-next_action}

- Identify the touch controller and its bus from the vendor device tree.

### 证据 {#input-evidence}

- `source`: [Button declaration with the three pandora keys.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/dts/pandora.dts)

## GPU {#gpu}

`planned`

### 硬件与依赖 {#gpu-inputs}

- pandora carries an Adreno 840; the UniXNU catalog has no Adreno840 component.

### 配置 {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO is n in every pandora defconfig so the SM8550 GPU driver is never linked.

### 操作步骤 {#gpu-procedure}

- Add an Adreno840 component with its GMU, SMMU and firmware inputs, then re-enable the GPU switch.

### 开发经验 {#gpu-findings}

- Adreno740 depends on Sm8550Platform, which does not match SM8850.

### 完成条件 {#gpu-completion}

- The kernel enumerates the GPU and a Metal command buffer completes.

### 当前范围 {#gpu-limits}

- No GPU driver is selected.

### 下一步 {#gpu-next_action}

- Port the Adreno 840 kernel driver.

### 证据 {#gpu-evidence}

- `source`: [GPU switch disabled for the SM8850 board.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/configs/pandora_ipados27_defconfig)

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- Wireless hardware of pandora is not identified from a live capture.

### 配置 {#network-configuration}

- No network component is selected in the components include list.

### 操作步骤 {#network-procedure}

- Identify the wireless chipset from the vendor device tree, then select or port its component.

### 开发经验 {#network-findings}

- Ath12kWifi and QcaBluetooth bind SM8550 hardware and are not selected.

### 完成条件 {#network-completion}

- A scan request returns access points.

### 当前范围 {#network-limits}

- No network support is selected.

### 下一步 {#network-next_action}

- Identify the pandora wireless chipset.

### 证据 {#network-evidence}

- `source`: [Component list without network drivers.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/board.toml)

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- The pandora codec and amplifier chain are not identified.

### 配置 {#audio-configuration}

- No audio component is selected.

### 操作步骤 {#audio-procedure}

- Identify the codec and amplifiers from the vendor device tree and add the components.

### 开发经验 {#audio-findings}

- NativeIOA2Audio requires measured ABI input for the target build.

### 完成条件 {#audio-completion}

- A short tone plays on the internal speaker.

### 当前范围 {#audio-limits}

- No audio support is selected.

### 下一步 {#audio-next_action}

- Identify the pandora codec and amplifier chain.

### 证据 {#audio-evidence}

- `source`: [Component list without audio drivers.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/board.toml)

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- The PMIC and thermal policy of pandora are not measured.

### 配置 {#power-configuration}

- payload kernel arguments disable the watchdog so short test sessions are not interrupted.

### 操作步骤 {#power-procedure}

- Port the PMIC operations and record thermal readings during a test session.

### 开发经验 {#power-findings}

- No power or thermal policy is implemented.

### 完成条件 {#power-completion}

- The board reports battery and thermal values from the PMIC.

### 当前范围 {#power-limits}

- Sleep and thermal mitigation are not implemented.

### 下一步 {#power-next_action}

- Identify the PMIC blocks from the vendor device tree.

### 证据 {#power-evidence}

- `source`: [Payload arguments used for the first test session.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/board.toml)

## 镜像组装 {#packaging}

`planned`

组件: `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- The kernel needs the original 24C69 kernel collection and the root images of the same build.

### 配置 {#packaging-configuration}

- The kernel step builds a native kernel and prelinks it against the collection taken from the IPSW.

### 操作步骤 {#packaging-procedure}

- Extend the workflow with the package, payload and bootimg steps once the kernel step succeeds.

### 开发经验 {#packaging-findings}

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

### 完成条件 {#packaging-completion}

- The workflow uploads a boot image that the device accepts.

### 当前范围 {#packaging-limits}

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

### 下一步 {#packaging-next_action}

- Run fastboot boot on the produced image and record the first kernel log.

### 证据 {#packaging-evidence}

- `source`: [Kernel workflow with artifact upload of the kernel and every step log.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/.github/workflows/kernel.yml)

## 诊断 {#diagnostics}

`planned`

### 硬件与依赖 {#diagnostics-inputs}

- Kernel logs are collected from the build host; on-device capture is not configured.

### 配置 {#diagnostics-configuration}

- The workflow writes the decoded kernelcache digest and the last lines of the failing log into the job summary.

### 操作步骤 {#diagnostics-procedure}

- Record the first captured kernel log from the device and the checkpoint it reached.

### 开发经验 {#diagnostics-findings}

- No on-device log channel is configured.

### 完成条件 {#diagnostics-completion}

- A kernel boot log from the device is attached to the board record.

### 当前范围 {#diagnostics-limits}

- Nothing has been captured from the device yet.

### 下一步 {#diagnostics-next_action}

- Configure a serial channel and capture the first boot log.

### 证据 {#diagnostics-evidence}

- `source`: [Job summary and log artifact for each run.](https://github.com/lifengfeng05-code/UniXNU/blob/bae802c188f7485ec7e65df1370354738586cab6/.github/workflows/kernel.yml)

</div>
