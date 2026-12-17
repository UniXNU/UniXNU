# Xiaomi Pad 8 Pro: first XNU boot from RAM \(OnePlus 13T base\) \(xiaomi-pad-8-pro-development\)

[xiaomi-pad-8-pro-development/android_device_xiaomi_piano-unixnu](https://github.com/xiaomi-pad-8-pro-development/android_device_xiaomi_piano-unixnu)

<div v-pre>

Xiaomi Pad 8 Pro \(piano, SM8750\): first XNU boot from RAM, not booted yet.

源记录: [porting.toml](https://github.com/xiaomi-pad-8-pro-development/android_device_xiaomi_piano-unixnu/blob/d4f160c8ee60c11b293b5425af375846fcd438ff/porting.toml), `d4f160c8ee60c11b293b5425af375846fcd438ff`.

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

- Identify the configuration hardware, resources and existing component interfaces for this board.

### 配置 {#configuration-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for configuration.

### 操作步骤 {#configuration-procedure}

- Follow the configuration stage in the porting guide and record the actual commands.

### 开发经验 {#configuration-findings}

- Collect the first configuration observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### 当前范围 {#configuration-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#configuration-next_action}

- Inventory the required configuration inputs before implementation.

### 证据 {#configuration-evidence}

按下一步操作收集证据。

## 固件与启动 {#firmware}

`planned`

### 硬件与依赖 {#firmware-inputs}

- Identify the firmware and boot hardware, resources and existing component interfaces for this board.

### 配置 {#firmware-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for firmware and boot.

### 操作步骤 {#firmware-procedure}

- Follow the firmware and boot stage in the porting guide and record the actual commands.

### 开发经验 {#firmware-findings}

- Collect the first firmware and boot observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### 当前范围 {#firmware-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#firmware-next_action}

- Inventory the required firmware and boot inputs before implementation.

### 证据 {#firmware-evidence}

按下一步操作收集证据。

## CPU 与中断 {#cpu}

`planned`

### 硬件与依赖 {#cpu-inputs}

- Identify the cpu and interrupts hardware, resources and existing component interfaces for this board.

### 配置 {#cpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for cpu and interrupts.

### 操作步骤 {#cpu-procedure}

- Follow the cpu and interrupts stage in the porting guide and record the actual commands.

### 开发经验 {#cpu-findings}

- Collect the first cpu and interrupts observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### 当前范围 {#cpu-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#cpu-next_action}

- Inventory the required cpu and interrupts inputs before implementation.

### 证据 {#cpu-evidence}

按下一步操作收集证据。

## 内存与 DMA {#memory}

`planned`

### 硬件与依赖 {#memory-inputs}

- Identify the memory and dma hardware, resources and existing component interfaces for this board.

### 配置 {#memory-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for memory and dma.

### 操作步骤 {#memory-procedure}

- Follow the memory and dma stage in the porting guide and record the actual commands.

### 开发经验 {#memory-findings}

- Collect the first memory and dma observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### 当前范围 {#memory-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#memory-next_action}

- Inventory the required memory and dma inputs before implementation.

### 证据 {#memory-evidence}

按下一步操作收集证据。

## 存储与根卷 {#storage}

`planned`

### 硬件与依赖 {#storage-inputs}

- Identify the storage and root hardware, resources and existing component interfaces for this board.

### 配置 {#storage-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for storage and root.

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

### 硬件与依赖 {#display-inputs}

- Identify the display hardware, resources and existing component interfaces for this board.

### 配置 {#display-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for display.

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

- Identify the input hardware, resources and existing component interfaces for this board.

### 配置 {#input-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for input.

### 操作步骤 {#input-procedure}

- Follow the input stage in the porting guide and record the actual commands.

### 开发经验 {#input-findings}

- Collect the first input observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### 当前范围 {#input-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#input-next_action}

- Inventory the required input inputs before implementation.

### 证据 {#input-evidence}

按下一步操作收集证据。

## GPU {#gpu}

`planned`

### 硬件与依赖 {#gpu-inputs}

- Identify the gpu hardware, resources and existing component interfaces for this board.

### 配置 {#gpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for gpu.

### 操作步骤 {#gpu-procedure}

- Follow the gpu stage in the porting guide and record the actual commands.

### 开发经验 {#gpu-findings}

- Collect the first gpu observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### 当前范围 {#gpu-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#gpu-next_action}

- Inventory the required gpu inputs before implementation.

### 证据 {#gpu-evidence}

按下一步操作收集证据。

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- Identify the network hardware, resources and existing component interfaces for this board.

### 配置 {#network-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for network.

### 操作步骤 {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### 开发经验 {#network-findings}

- Collect the first network observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### 当前范围 {#network-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#network-next_action}

- Inventory the required network inputs before implementation.

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- Identify the audio hardware, resources and existing component interfaces for this board.

### 配置 {#audio-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for audio.

### 操作步骤 {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### 开发经验 {#audio-findings}

- Collect the first audio observation, its cause when established, and the resulting implementation decision.

### 完成条件 {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### 当前范围 {#audio-limits}

- Hardware inputs and implementation are pending for this example board.

### 下一步 {#audio-next_action}

- Inventory the required audio inputs before implementation.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- Identify the power hardware, resources and existing component interfaces for this board.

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

### 硬件与依赖 {#packaging-inputs}

- Identify the image assembly hardware, resources and existing component interfaces for this board.

### 配置 {#packaging-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for image assembly.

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

- Identify the diagnostics hardware, resources and existing component interfaces for this board.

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
