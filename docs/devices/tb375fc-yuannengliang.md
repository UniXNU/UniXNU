# Lenovo TB375FC \(MT6897 / MT8792\) \(yuannengliang\)

[yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27)

<div v-pre>

Lenovo Xiaoxin Pad Pro 12.7 \(2025\), BOE NT36532 panel. Community port. Lock screen documented, 4 GiB memory window and 60 Hz CPU blit. Wi-Fi validation pending.

Source record: [porting.toml](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/porting.toml), `722aff584fc8e75fd984715a9f695c3e1fa0501e`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [bluetooth](#bluetooth) | `planned` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#configuration-inputs}

- MT6897 与 BOE NT36532

### Configuration {#configuration-configuration}

- tb375fc / 24A446

### Procedure {#configuration-procedure}

- 比对板名、设备树和系统版本

### Development findings {#configuration-findings}

- 设备树入口为 dts/tb375fc.dts

### Completion criteria {#configuration-completion}

- 设备身份与组件一致

### Current limits {#configuration-limits}

- 仅覆盖 BOE 版本

### Next action {#configuration-next_action}

- 跟踪上游锁定版本

### Evidence {#configuration-evidence}

- `source`: [设备树入口为 dts/tb375fc.dts](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- UEFI 与 XnuLz.efi

### Configuration {#firmware-configuration}

- boot-uefi-menu-v7

### Procedure {#firmware-procedure}

- 记录菜单到 XNU 的各启动阶段

### Development findings {#firmware-findings}

- 项目记录了进入苹果启动画面的过程

### Completion criteria {#firmware-completion}

- 重复冷启动均能交接内核

### Current limits {#firmware-limits}

- 缺少逐次启动统计

### Next action {#firmware-next_action}

- 保存带版本的启动日志

### Evidence {#firmware-evidence}

- `source`: [项目记录了进入苹果启动画面的过程](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- 4×A510 与 4×A715

### Configuration {#cpu-configuration}

- 八核 SMP

### Procedure {#cpu-procedure}

- 核对各核上线顺序和中断计数

### Development findings {#cpu-findings}

- 开发记录描述了 SIGPdisabled 竞态修复

### Completion criteria {#cpu-completion}

- 八核负载下无断言

### Current limits {#cpu-limits}

- 缺长时间压力测试数据

### Next action {#cpu-next_action}

- 记录多轮启动与负载结果

### Evidence {#cpu-evidence}

- `source`: [开发记录描述了 SIGPdisabled 竞态修复](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- 8 GiB DRAM 与显示 DMA

### Configuration {#memory-configuration}

- 高地址 4 GiB 窗口

### Procedure {#memory-procedure}

- 比对可用区、固件保留区与 DMA 范围

### Development findings {#memory-findings}

- 当前窗口高于显示控制器的直接寻址范围

### Completion criteria {#memory-completion}

- 内存压力测试通过且显示缓冲区可寻址

### Current limits {#memory-limits}

- 7.03 GiB 为目标

### Next action {#memory-next_action}

- 核对低地址保留区

### Evidence {#memory-evidence}

- `source`: [当前窗口高于显示控制器的直接寻址范围](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## Storage and root {#storage}

`implemented`

Components: `VerifiedRoot`, `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS 与 APFS

### Configuration {#storage-configuration}

- VerifiedRoot 与持久化 Data

### Procedure {#storage-procedure}

- 检查根卷挂载和重启后的数据一致性

### Development findings {#storage-findings}

- 开发记录描述了 Data 卷配置与根卷挂载

### Completion criteria {#storage-completion}

- 多次启动均能挂载预期卷

### Current limits {#storage-limits}

- 分区布局依设备而异

### Next action {#storage-next_action}

- 保存脱敏挂载日志

### Evidence {#storage-evidence}

- `source`: [开发记录描述了 Data 卷配置与根卷挂载](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- BOE 2944×1840

### Configuration {#display-configuration}

- mtk-zerocopy=0, vsync=60

### Procedure {#display-procedure}

- 检查锁屏画面并测量帧间隔

### Development findings {#display-findings}

- README 收录了该面板的锁屏照片

### Completion criteria {#display-completion}

- 显示稳定且帧间隔可复测

### Current limits {#display-limits}

- 当前使用 CPU 拷贝，未验证 120 Hz

### Next action {#display-next_action}

- 记录帧时间和丢帧率

### Evidence {#display-evidence}

- `source`: [README 收录了该面板的锁屏照片](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- NT36532 与实体按键

### Configuration {#input-configuration}

- EINT9 与 BOE 触控固件

### Procedure {#input-procedure}

- 测试边缘触摸、多点跟踪及旋转

### Development findings {#input-findings}

- 维护者报告触控和按键可用

### Completion criteria {#input-completion}

- 旋转后触点坐标保持一致

### Current limits {#input-limits}

- 其他面板未验证

### Next action {#input-next_action}

- 补录触点与按键事件

### Evidence {#input-evidence}

- `source`: [维护者报告触控和按键可用](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- Mali-G615 与本地固件

### Configuration {#gpu-configuration}

- NativeMetal v11

### Procedure {#gpu-procedure}

- 核对命令提交与完成计数

### Development findings {#gpu-findings}

- 项目采用 AIR 到 Valhall 的编译路径

### Completion criteria {#gpu-completion}

- 测试场景渲染正确且无超时

### Current limits {#gpu-limits}

- 锁屏照片无法证明完整 Metal 兼容性

### Next action {#gpu-next_action}

- 记录渲染结果及错误计数

### Evidence {#gpu-evidence}

- `source`: [项目采用 AIR 到 Valhall 的编译路径](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## Network {#network}

`implemented`

### Hardware and dependencies {#network-inputs}

- MT6897 Wi-Fi

### Configuration {#network-configuration}

- Tb375fcConnSys.cpp

### Procedure {#network-procedure}

- 分别记录扫描、关联和数据传输结果

### Development findings {#network-findings}

- df2fda8 修改了 io\_copy\_to 对齐处理

### Completion criteria {#network-completion}

- 可重复联网且无对齐异常

### Current limits {#network-limits}

- 完整重编和连接验收待完成

### Next action {#network-next_action}

- 对照热修版和重编版日志

### Evidence {#network-evidence}

- `source`: [df2fda8 修改了 io\_copy\_to 对齐处理](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- 板载音频通路

### Configuration {#audio-configuration}

- 待确认设备路由

### Procedure {#audio-procedure}

- 先检查设备枚举与音频时钟

### Development findings {#audio-findings}

- 路线图将音频列入第三阶段

### Completion criteria {#audio-completion}

- 左右声道稳定播放

### Current limits {#audio-limits}

- 无播放验收记录

### Next action {#audio-next_action}

- 确认输出设备与编解码器

### Evidence {#audio-evidence}

- `source`: [路线图将音频列入第三阶段](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- BOE 面板与电源管理

### Configuration {#power-configuration}

- sleep-disabled = 1

### Procedure {#power-procedure}

- 区分背光关闭与系统休眠

### Development findings {#power-findings}

- 板级默认配置禁用系统休眠

### Completion criteria {#power-completion}

- 可重复唤醒并记录待机功耗

### Current limits {#power-limits}

- 尚未验收深度休眠

### Next action {#power-next_action}

- 建立亮屏及熄屏功耗基线

### Evidence {#power-evidence}

- `source`: [板级默认配置禁用系统休眠](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/board.toml)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- macOS 内核构建与 Linux 打包

### Configuration {#packaging-configuration}

- build\_v20at\_boe\_kernel.py 和 pack\_boe\_linux.py

### Procedure {#packaging-procedure}

- 检查镜像大小和 FAT 结构

### Development findings {#packaging-findings}

- 构建与本地固件回填分开进行

### Completion criteria {#packaging-completion}

- 同一版本的打包检查全部通过

### Current limits {#packaging-limits}

- 闭源固件需自行准备

### Next action {#packaging-next_action}

- 归档可公开的构建日志

### Evidence {#packaging-evidence}

- `source`: [构建与本地固件回填分开进行](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- 启动控制台与异常屏

### Configuration {#diagnostics-configuration}

- --panic-screen-only

### Procedure {#diagnostics-procedure}

- 关联异常码、调用栈和构建版本

### Development findings {#diagnostics-findings}

- 记录了 Wi-Fi 路径的 ESR 0x96000061

### Completion criteria {#diagnostics-completion}

- 异常可定位且正常启动无调试滚屏

### Current limits {#diagnostics-limits}

- 长期重启率未确认

### Next action {#diagnostics-next_action}

- 收集重复启动统计

### Evidence {#diagnostics-evidence}

- `source`: [记录了 Wi-Fi 路径的 ESR 0x96000061](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## bluetooth {#bluetooth}

`planned`

### Hardware and dependencies {#bluetooth-inputs}

- 蓝牙控制器

### Configuration {#bluetooth-configuration}

- 传输接口待确认

### Procedure {#bluetooth-procedure}

- 先检查控制器枚举

### Development findings {#bluetooth-findings}

- 蓝牙列入外设开发计划

### Completion criteria {#bluetooth-completion}

- 可扫描、配对并重连

### Current limits {#bluetooth-limits}

- 无配对验收记录

### Next action {#bluetooth-next_action}

- 确认控制器与固件需求

### Evidence {#bluetooth-evidence}

- `source`: [蓝牙列入外设开发计划](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

</div>
