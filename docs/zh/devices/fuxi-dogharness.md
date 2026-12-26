# Xiaomi 13 \(fuxi, SM8550\) - personal dual-boot port \(Dogharness\)

[Dogharness/UniXNU-fuxi](https://github.com/Dogharness/UniXNU-fuxi)

<div v-pre>

Xiaomi 13 \(fuxi, SM8550\) personal dual-boot port, iPadOS 27 + macOS 27.3

源记录: [porting.toml](https://github.com/Dogharness/UniXNU-fuxi/blob/0411711688f320061e226c5736278fb5c36461d0/porting.toml), `0411711688f320061e226c5736278fb5c36461d0`.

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

组件: `SoftwareAES`, `AppleKeyStoreState`.

### 硬件与依赖 {#configuration-inputs}

- Identify the SoC, target OS profiles \(ipados-27.0.1-24A446 default, optional macos-27.3-26C5035r override\), security state \(SoftwareAES, AppleKeyStoreState\), and optional Apple ID compatibility \(apple\_auth\_compat\).

### 配置 {#configuration-configuration}

- Record board.toml fields, \[arch\] page\_size = 16384, OS profile overrides, DTS properties, and defconfig selections \(example\_defconfig and optional example\_4k\_defconfig\).

### 操作步骤 {#configuration-procedure}

- Follow the configuration stage in the porting guide and record the actual commands.

### 开发经验 {#configuration-findings}

- Collect the first configuration observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#configuration-completion}

- All source pins resolve; every selected component and dependency has a record; status shows the intended overrides, security/Apple ID settings, and patch order.

### 当前范围 {#configuration-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#configuration-next_action}

- Inventory the required configuration, OS profile, and security inputs before implementation.

### 证据 {#configuration-evidence}

按下一步操作收集证据。

## 固件与启动 {#firmware}

`planned`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- Identify the UEFI firmware checkout, DarwinBoot handoff, stock firmware archive, and proprietary firmware inputs for this board.

### 配置 {#firmware-configuration}

- Record board.toml \[firmware\] fields, \[firmware.image\] pins, and proprietary-files.txt hashes.

### 操作步骤 {#firmware-procedure}

- Follow the firmware and boot stage in the porting guide and record the actual commands.

### 开发经验 {#firmware-findings}

- Collect the first firmware and boot observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#firmware-completion}

- Firmware image builds, enters UniXNU via DarwinBoot, publishes the framebuffer, and preserves the documented memory reservations.

### 当前范围 {#firmware-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#firmware-next_action}

- Inventory the required firmware and boot inputs before implementation.

### 证据 {#firmware-evidence}

按下一步操作收集证据。

## CPU 与中断 {#cpu}

`planned`

组件: `ArmDTPlatform`, `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- Identify the CPU topology, MPIDR affinities, GICv3 ranges, generic timer frequency, and PSCI method for this board.

### 配置 {#cpu-configuration}

- Record the board DTS CPU nodes, ArmDTPlatform/ArmCpu wiring, and defconfig values.

### 操作步骤 {#cpu-procedure}

- Follow the CPU and interrupts stage in the porting guide and record the actual commands.

### 开发经验 {#cpu-findings}

- Collect the first CPU and interrupts observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### 当前范围 {#cpu-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#cpu-next_action}

- Inventory the required CPU and interrupts inputs before implementation.

### 证据 {#cpu-evidence}

按下一步操作收集证据。

## 内存与 DMA {#memory}

`planned`

组件: `ArmSmmu4K`.

### 硬件与依赖 {#memory-inputs}

- Identify the DRAM memory map, reserved regions, and SMMU stream IDs for hybrid 16 KiB CPU + 4 KiB GPU SMMU page tables \(with optional 4 KiB CPU mode via \*\_4k\_defconfig\).

### 配置 {#memory-configuration}

- Record \[arch\] page\_size = 16384, CONFIG\_XNU\_ARM64\_16K\_PAGES=y, ArmSmmu4K stream ownership, and reserved memory nodes in board.dts.

### 操作步骤 {#memory-procedure}

- Follow the memory and DMA stage in the porting guide and record the actual commands.

### 开发经验 {#memory-findings}

- Collect the first memory, hybrid page-table, and SMMU observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#memory-completion}

- All handoff regions are accounted for, 16 KiB CPU + 4 KiB GPU SMMU hybrid translation operates cleanly, and each enabled DMA engine accesses its allocated range with the documented cache policy.

### 当前范围 {#memory-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#memory-next_action}

- Inventory the memory map, reserved carveouts, and SMMU contexts before implementation.

### 证据 {#memory-evidence}

按下一步操作收集证据。

## 存储与根卷 {#storage}

`planned`

### 硬件与依赖 {#storage-inputs}

- Identify the storage controller, userdata partition geometry, and root verification inputs \(such as RamBlock and VerifiedRoot\) for this board.

### 配置 {#storage-configuration}

- Record the board.toml \[userdata\] geometry, UFS DTS properties, and storage defconfig values.

### 操作步骤 {#storage-procedure}

- Follow the storage and root stage in the porting guide and record the actual commands.

### 开发经验 {#storage-findings}

- Collect the first storage and root observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### 当前范围 {#storage-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#storage-next_action}

- Inventory the required storage and root inputs before implementation.

### 证据 {#storage-evidence}

按下一步操作收集证据。

## 显示 {#display}

`planned`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- Identify the UEFI GOP framebuffer handoff, DPU scanout geometry, backlight control, and optional QcomIris hardware video codec inputs for this board.

### 配置 {#display-configuration}

- Record the GopFramebuffer wiring, panel resolution/format properties, and optional QcomIris firmware staging.

### 操作步骤 {#display-procedure}

- Follow the display stage in the porting guide and record the actual commands.

### 开发经验 {#display-findings}

- Collect the first display observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### 当前范围 {#display-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#display-next_action}

- Inventory the required display inputs before implementation.

### 证据 {#display-evidence}

按下一步操作收集证据。

## 输入 {#input}

`planned`

### 硬件与依赖 {#input-inputs}

- Identify the touch controller, bus wiring \(SPI/I2C\), GPIO interrupts, and physical button mappings for this board.

### 配置 {#input-configuration}

- Record the board.toml ADT button properties, touch firmware pin, and HID driver configuration.

### 操作步骤 {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### 开发经验 {#input-findings}

- Collect the first input observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### 当前范围 {#input-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#input-next_action}

- Inventory the required input hardware and firmware inputs before implementation.

### 证据 {#input-evidence}

按下一步操作收集证据。

## GPU {#gpu}

`planned`

组件: `Adreno740`, `NativeMetal`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### 硬件与依赖 {#gpu-inputs}

- Identify the Adreno GPU, GMU firmware, ZAP shader, power policy, and NativeMetal mainline userspace driver inputs \(noting AdrenoMetal / m2v only as deprecated fallback\).

### 配置 {#gpu-configuration}

- Record \[payload.runtime\] gpu\_backend = native, NativeMetal/Adreno740 component selection, and GPU SMMU 4 KiB page-table configuration.

### 操作步骤 {#gpu-procedure}

- Follow the GPU stage in the porting guide and record the actual commands.

### 开发经验 {#gpu-findings}

- Collect the first GPU and NativeMetal observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#gpu-completion}

- GPU submissions complete over 4 KiB SMMU mappings, fence/shared-event handling is correct, a known image renders, and NativeMetal presents it cleanly.

### 当前范围 {#gpu-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#gpu-next_action}

- Inventory the required GPU, GMU, and firmware inputs before implementation.

### 证据 {#gpu-evidence}

按下一步操作收集证据。

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- Identify the Wi-Fi \(for example Ath12kWifi\), Bluetooth \(QcaBluetooth\), USB \(QcomDwc3\), and optional cellular baseband \(QcomSdx70Baseband\) hardware and firmware for this board.

### 配置 {#network-configuration}

- Record board.toml network component selections, PCIe/UART/modem DTS properties, and firmware manifests.

### 操作步骤 {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### 开发经验 {#network-findings}

- Collect the first network observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### 当前范围 {#network-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#network-next_action}

- Inventory the required network and optional cellular modem inputs before implementation.

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`planned`

组件: `NativeIOA2Audio`.

### 硬件与依赖 {#audio-inputs}

- Identify the ADSP/AudioReach backend, speaker/headphone codecs, microphone routes, NativeIOA2Audio \(IOAudio2Device\) integration on iPadOS 27, and optional CoreAudio HAL plug-in for macOS.

### 配置 {#audio-configuration}

- Record NativeIOA2Audio component selection, IOAudio2Family prelink root, and board PCM/DSP routing.

### 操作步骤 {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### 开发经验 {#audio-findings}

- Collect the first audio observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop cleanly.

### 当前范围 {#audio-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#audio-next_action}

- Inventory the required audio DSP, codec, and routing inputs before implementation.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- Identify the PMIC, RPMh rails, battery manager, thermal sensors, and sleep/reset controls for this board.

### 配置 {#power-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for power.

### 操作步骤 {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.

### 开发经验 {#power-findings}

- Collect the first power observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### 当前范围 {#power-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#power-next_action}

- Inventory the required power inputs before implementation.

### 证据 {#power-evidence}

按下一步操作收集证据。

## 镜像组装 {#packaging}

`planned`

组件: `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- Identify the kernel prelink closure \(XnuPrelink\), runtime Data seed workflow, payload volume budget, and boot image limits for this board.

### 配置 {#packaging-configuration}

- Record \[package\], \[payload\], \[payload.runtime\], and \[bootimg\] settings in board.toml and verify scripts/package.sh --dry-run.

### 操作步骤 {#packaging-procedure}

- Follow the image assembly stage in the porting guide and record the actual commands.

### 开发经验 {#packaging-findings}

- Collect the first image assembly observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### 当前范围 {#packaging-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#packaging-next_action}

- Inventory the required image assembly inputs before implementation.

### 证据 {#packaging-evidence}

按下一步操作收集证据。

## 诊断 {#diagnostics}

`planned`

### 硬件与依赖 {#diagnostics-inputs}

- Identify the diagnostics hardware, serial/log export path, and host/device verification scripts for this board.

### 配置 {#diagnostics-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for diagnostics.

### 操作步骤 {#diagnostics-procedure}

- Follow the diagnostics stage in the porting guide and record the actual commands.

### 开发经验 {#diagnostics-findings}

- Collect the first diagnostics observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### 当前范围 {#diagnostics-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#diagnostics-next_action}

- Inventory the required diagnostics inputs before implementation.

### 证据 {#diagnostics-evidence}

按下一步操作收集证据。

</div>
