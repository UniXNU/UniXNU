# Preliminary garnet bring-up; not bootable

[Scarpy19/UniXNU-garnet](https://github.com/Scarpy19/UniXNU-garnet)

<div v-pre>

Preliminary research scaffold; no verified build or device boot.

源记录: [porting.toml](https://github.com/Scarpy19/UniXNU-garnet/blob/86e64537fa71951f420b0b3ef442455b936e6c71/porting.toml), `86e64537fa71951f420b0b3ef442455b936e6c71`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `planned` |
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

`planned`

组件: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#configuration-inputs}

- Pinned UniXNU and preliminary SM7435 sources; target OS profile.

### 配置 {#configuration-configuration}

- Example guard remains enabled; profile 27 is unverified.

### 操作步骤 {#configuration-procedure}

- Resolve sources and inspect configuration after required inputs are established.

### 开发经验 {#configuration-findings}

- The SoC feed is pinned; ARM64e compatibility is not established.
- WSL defconfig and status resolve garnet and its SM7435 feed. Empty kernel.archives selects automatic component recipes, while auxiliary archives and several components' research-profile ABI support need review.
- The guarded board selects a provisional OS patch series without the incompatible boot-progress layer; equivalent diagnostics and profile compatibility are unverified.
- The guarded board file describes candidate UEFI package roots and submodules, not a verified build configuration.
- The user authorized system packages and administrator access for compilation; the WSL host check reports llvm-config missing. The official installer was started as WSL root; completion is pending.

### 完成条件 {#configuration-completion}

- Configuration and all selected component dependencies resolve with reviewed inputs.

### 当前范围 {#configuration-limits}

- The board is deliberately incomplete and is not ready to build.

### 下一步 {#configuration-next_action}

- Verify PAC and complete the board resource inventory.

### 证据 {#configuration-evidence}

按下一步操作收集证据。

## 固件与启动 {#firmware}

`planned`

### 硬件与依赖 {#firmware-inputs}

- Garnet UEFI source, firmware files, device DTB, and redistribution terms.

### 配置 {#firmware-configuration}

- Guarded board configuration lists candidate garnet DSC, FD, package roots and source-declared submodules; it does not apply the UEFI patch or supply the required vendor files.

### 操作步骤 {#firmware-procedure}

- Audit the exact UEFI revision and integrate UniXNU and DarwinBoot modules.

### 开发经验 {#firmware-findings}

- The audited garnet firmware configuration does not establish UniXNU integration.
- The user reports that HakiOS boots garnet; its source specifies boot header version 4 and a separate loader workflow that must not be assumed compatible with UniXNU.
- The candidate firmware package roots and submodules follow its DeviceBuild.py; vendor binaries and their provenance are not verified.
- A preliminary DSC/FDF integration patch avoids redeclaring inherited DiskIo, FAT, HobLib and FdtLib; it has not been compiled or booted.
- A read-only checker rejects unknown firmware revisions and modified relevant files before checking patch applicability.
- UniXNU firmware.patches targets EDK II, not Mu-Silicium, so the device UEFI patch is not automatically applied by that setting.
- A read-only inventory extracts garnet binary INF and RAW references from the pinned UEFI source without redistributing or validating their files.
- The proposed UniXNUDxe can modify nonvolatile UEFI boot variables; the platform includes VariableRuntimeDxe but its backing store, manual-launch path and recovery remain unverified.

### 完成条件 {#firmware-completion}

- Firmware builds with required modules and boots on the target with logs.

### 当前范围 {#firmware-limits}

- Firmware sources and device-specific binary inputs are not yet integrated.
- Do not test firmware with UniXNUDxe before evaluating persistent variable writes and recovery.

### 下一步 {#firmware-next_action}

- Identify the firmware input list and audit provenance.

### 证据 {#firmware-evidence}

按下一步操作收集证据。

## CPU 与中断 {#cpu}

`planned`

### 硬件与依赖 {#cpu-inputs}

- SM7435 CPU topology, PSCI, interrupt controller, timer, and PAC.

### 配置 {#cpu-configuration}

- The preliminary boot arguments request one CPU.

### 操作步骤 {#cpu-procedure}

- Verify boot CPU and PAC, then record timer and secondary CPU checkpoints.

### 开发经验 {#cpu-findings}

- The shared SMP patch does not apply to the selected XNU 27 profile after its architecture changes; the provisional board omits that series and keeps cpus=1.
- Android on the connected target reported eight processors and did not advertise paca or pacg in its CPU feature list; this does not establish EL1 behavior under UEFI.

### 完成条件 {#cpu-completion}

- Each enabled CPU, timer, and interprocessor interrupt works on the target.

### 当前范围 {#cpu-limits}

- No CPU or PAC behavior has been observed on the target.

### 下一步 {#cpu-next_action}

- Collect target CPU feature and boot CPU evidence.

### 证据 {#cpu-evidence}

按下一步操作收集证据。

## 内存与 DMA {#memory}

`planned`

### 硬件与依赖 {#memory-inputs}

- Device RAM banks, reservations, firmware memory map, and DMA requirements.

### 配置 {#memory-configuration}

- The board DTS intentionally has no memory node.

### 操作步骤 {#memory-procedure}

- Compare target memory descriptions with the exact UEFI memory map.

### 开发经验 {#memory-findings}

- A shared SoC description cannot establish the board's usable RAM ranges.
- A prebuilt reference DTB reports multiple memory entries, including zero-size entries; it has not been validated against the target and dtc emits warnings.
- The JosephMontfort firmware baseline adds reservations compared with the candidate UEFI revision; the HakiOS device overlay further changes the kernel region and adds an XNU payload reservation. None is validated as a UniXNU memory map.

### 完成条件 {#memory-completion}

- RAM and reservations match target observations and loader allocations.

### 当前范围 {#memory-limits}

- RAM and reservation ranges have not been verified.

### 下一步 {#memory-next_action}

- Obtain target-specific memory and firmware map evidence.

### 证据 {#memory-evidence}

按下一步操作收集证据。

## 存储与根卷 {#storage}

`planned`

### 硬件与依赖 {#storage-inputs}

- Garnet UFS controller, firmware block I/O, partition and root inputs.

### 配置 {#storage-configuration}

- Native UFS is not selected.

### 操作步骤 {#storage-procedure}

- Identify the controller and verify read-only access before considering writes.

### 开发经验 {#storage-findings}

- HakiOS reports storage support; this does not establish UniXNU support.

### 完成条件 {#storage-completion}

- Storage reads, root access, and any approved persistence work on the target.

### 当前范围 {#storage-limits}

- No storage path has been tested in this port.

### 下一步 {#storage-next_action}

- Inventory the UFS interface and compatible UniXNU components.

### 证据 {#storage-evidence}

按下一步操作收集证据。

## 显示 {#display}

`planned`

### 硬件与依赖 {#display-inputs}

- Garnet panel, firmware framebuffer, pixel format, and backlight.

### 配置 {#display-configuration}

- No display driver or board display wiring has been selected.

### 操作步骤 {#display-procedure}

- Inspect the firmware framebuffer and validate a known frame on the target.

### 开发经验 {#display-findings}

- A reference project reports display output, not a result for this port.

### 完成条件 {#display-completion}

- Correct display output and backlight operation are observed on the target.

### 当前范围 {#display-limits}

- No display output has been tested in this port.

### 下一步 {#display-next_action}

- Identify the target framebuffer and display interfaces.

### 证据 {#display-evidence}

按下一步操作收集证据。

## 输入 {#input}

`planned`

### 硬件与依赖 {#input-inputs}

- Garnet touchscreen, bus, power rails, firmware, and physical buttons.

### 配置 {#input-configuration}

- No input driver or board wiring has been selected.

### 操作步骤 {#input-procedure}

- Check target hardware and driver interfaces before implementing input.

### 开发经验 {#input-findings}

- Reference touchscreen claims require target and ABI verification.

### 完成条件 {#input-completion}

- Touch and physical buttons are observed working on the target.

### 当前范围 {#input-limits}

- No input implementation has been tested in this port.

### 下一步 {#input-next_action}

- Verify touchscreen model and required firmware provenance.

### 证据 {#input-evidence}

按下一步操作收集证据。

## GPU {#gpu}

`planned`

### 硬件与依赖 {#gpu-inputs}

- Adreno 710 revision, GPU firmware, clocks, mappings, and driver ABI.

### 配置 {#gpu-configuration}

- Native Adreno support is not selected.

### 操作步骤 {#gpu-procedure}

- Audit compatible drivers and firmware before enabling GPU access.

### 开发经验 {#gpu-findings}

- A separate project reports OpenGL ES; it is not evidence for this port.

### 完成条件 {#gpu-completion}

- A verified graphics workload renders correctly on garnet.

### 当前范围 {#gpu-limits}

- No GPU driver has been built or tested for this port.

### 下一步 {#gpu-next_action}

- Inventory the GPU interface and legally obtained firmware.

### 证据 {#gpu-evidence}

按下一步操作收集证据。

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- Garnet wireless hardware, firmware, transport, and compatible drivers.

### 配置 {#network-configuration}

- No network component is selected.

### 操作步骤 {#network-procedure}

- Identify hardware and dependencies after core boot milestones.

### 开发经验 {#network-findings}

- Network functionality remains unverified.

### 完成条件 {#network-completion}

- Network hardware associates and transfers traffic on the target.

### 当前范围 {#network-limits}

- No network implementation has been tested.

### 下一步 {#network-next_action}

- Identify wireless hardware and firmware inputs.

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- Audio DSP, amplifiers, firmware, and board routing.

### 配置 {#audio-configuration}

- No audio component is selected.

### 操作步骤 {#audio-procedure}

- Audit target audio hardware and available compatible drivers.

### 开发经验 {#audio-findings}

- Reference audio support is reported as partial.

### 完成条件 {#audio-completion}

- Basic audio playback is observed on the target.

### 当前范围 {#audio-limits}

- No audio implementation has been tested.

### 下一步 {#audio-next_action}

- Inventory audio hardware and firmware requirements.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- Garnet PMIC, battery, charging, thermal limits, and power management.

### 配置 {#power-configuration}

- No board-specific power component is selected.

### 操作步骤 {#power-procedure}

- Identify safe read-only measurements and compatible power interfaces.

### 开发经验 {#power-findings}

- Battery status and charging behavior are not established for this port.

### 完成条件 {#power-completion}

- Battery reporting and charging behavior are validated on the target.

### 当前范围 {#power-limits}

- No power management implementation has been tested.

### 下一步 {#power-next_action}

- Inventory power controllers and identify safe measurement methods.

### 证据 {#power-evidence}

按下一步操作收集证据。

## 镜像组装 {#packaging}

`planned`

### 硬件与依赖 {#packaging-inputs}

- Verified UEFI FD, hardware DTB, XNU payload, image format, and seed.

### 配置 {#packaging-configuration}

- No boot image or package settings are complete.

### 操作步骤 {#packaging-procedure}

- Review the selected boot chain and build artifacts before packaging.

### 开发经验 {#packaging-findings}

- Reference Android and UEFI build paths use different boot header versions.

### 完成条件 {#packaging-completion}

- A reproducible image passes structural checks and an approved device test.

### 当前范围 {#packaging-limits}

- No image has been built or validated.

### 下一步 {#packaging-next_action}

- Establish the firmware and bootloader handoff requirements.

### 证据 {#packaging-evidence}

按下一步操作收集证据。

## 诊断 {#diagnostics}

`planned`

### 硬件与依赖 {#diagnostics-inputs}

- Safe device access, recovery procedure, firmware log and kernel log transport.

### 配置 {#diagnostics-configuration}

- Only host scaffold checks exist.

### 操作步骤 {#diagnostics-procedure}

- Prepare log capture and obtain approval before device commands.

### 开发经验 {#diagnostics-findings}

- The example guard rejects the kernel build; syntax checks are not hardware evidence.
- Host regression checks verify the candidate firmware paths and guard, and that the UEFI patch does not redeclare inherited library or disk dependencies.
- The original XNU series failed at a board-specific boot-progress patch; a guarded research series preserves the other OS patches and omits that layer. Equivalent diagnostics remain required before a device test.

### 完成条件 {#diagnostics-completion}

- Logs identify each verified firmware and kernel handoff checkpoint.

### 当前范围 {#diagnostics-limits}

- No logs have been collected from the target.

### 下一步 {#diagnostics-next_action}

- Identify a safe log transport and recovery procedure.

### 证据 {#diagnostics-evidence}

按下一步操作收集证据。

</div>
