# Xiaomi 17 Pro \(pandora, SM8850\) \(lifengfeng05-code\)

[lifengfeng05-code/UniXNU](https://github.com/lifengfeng05-code/UniXNU)

<div v-pre>

Xiaomi 17 Pro \(pandora, SM8850\) runs iOS 27.3 build 24C69 through the UniXNU tooling in this repository. Configuration exists; firmware, storage, display, input, GPU and network work is still planned, and each area records what it needs next.

源记录: [porting.toml](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/porting.toml), `8424c0fccadbee8deccf8da74d351500146dee75`.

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

### 完成条件 {#configuration-completion}

- Every source pin resolves and ./unixnu status --os ios-27.3-24C69 reports the intended profile and patch order.

### 当前范围 {#configuration-limits}

- The kernelcache sha256, early\_security\_init and root volume anchors of 24C69 are not filled yet.

### 下一步 {#configuration-next_action}

- Run the kernel workflow and record the decoded kernelcache sha256 in the profile.

### 证据 {#configuration-evidence}

- `source`: [Board identity, components, archives and payload inputs for pandora.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)
- `source`: [SM8850 SoC manifest with the reviewed source revision.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/soc/soc.toml)
- `source`: [OS profile for Apple build 24C69 on arm64e.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/os-profiles/ios-27.3-24C69/profile.toml)
- `source`: [Kernel workflow that runs the documented unixnu sequence on macos-26.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/.github/workflows/kernel.yml)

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

- `source`: [Firmware section with the pandora DSC and FD paths plus the placeholder preflight.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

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

- `source`: [CPU nodes, affinity values and cluster types.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/dts/pandora.dts)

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

- `source`: [Placeholder ADT memory window for the boot bring-up.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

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

- `source`: [Disabled UFS controller and PHY nodes with placeholder addresses.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/dts/pandora.dts)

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

- `source`: [Splash region node applied to the boot image device tree.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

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

- `source`: [Button declaration with the three pandora keys.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/dts/pandora.dts)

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

- `source`: [GPU switch disabled for the SM8850 board.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/configs/pandora_ipados27_defconfig)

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

- `source`: [Component list without network drivers.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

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

- `source`: [Component list without audio drivers.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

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

- `source`: [Payload arguments used for the first test session.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/board.toml)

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
- .github/workflows/kernel.yml runs under bash -o pipefail, so a failing unixnu step fails the job instead of reporting tee's status.
- The macOS job waits on a ubuntu-latest preflight, and tools/retry-kernel-run.py re-queues runs that GitHub cancelled without a runner.

### 完成条件 {#packaging-completion}

- The workflow uploads a boot image that the device accepts.

### 当前范围 {#packaging-limits}

- No boot image is produced yet.

### 下一步 {#packaging-next_action}

- Add the package and payload steps after the kernel builds.

### 证据 {#packaging-evidence}

- `source`: [Kernel workflow with artifact upload of the kernel and every step log.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/.github/workflows/kernel.yml)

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

- `source`: [Job summary and log artifact for each run.](https://github.com/lifengfeng05-code/UniXNU/blob/8424c0fccadbee8deccf8da74d351500146dee75/.github/workflows/kernel.yml)

</div>
