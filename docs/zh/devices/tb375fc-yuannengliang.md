# Lenovo TB375FC \(MT6897 / MT8792\) \(yuannengliang\)

[yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27)

<div v-pre>

Lenovo Xiaoxin Pad Pro 12.7 \(2025\), BOE NT36532 panel. Community port. Lock screen documented, 4 GiB memory window and 60 Hz CPU blit. Wi-Fi validation pending.

源记录: [porting.toml](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/porting.toml), `722aff584fc8e75fd984715a9f695c3e1fa0501e`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `implemented` |
| [显示](#display) | `implemented` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [网络](#network) | `implemented` |
| [音频](#audio) | `planned` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `implemented` |
| [bluetooth](#bluetooth) | `planned` |

## 配置 {#configuration}

`implemented`

组件: `ArmDTPlatform`.

### 硬件与依赖 {#configuration-inputs}

- MT6897 与 BOE NT36532

### 配置 {#configuration-configuration}

- tb375fc / 24A446

### 操作步骤 {#configuration-procedure}

- 比对板名、设备树和系统版本

### 开发经验 {#configuration-findings}

- 设备树入口为 dts/tb375fc.dts

### 完成条件 {#configuration-completion}

- 设备身份与组件一致

### 当前范围 {#configuration-limits}

- 仅覆盖 BOE 版本

### 下一步 {#configuration-next_action}

- 跟踪上游锁定版本

### 证据 {#configuration-evidence}

- `source`: [设备树入口为 dts/tb375fc.dts](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/board.toml)

## 固件与启动 {#firmware}

`implemented`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- UEFI 与 XnuLz.efi

### 配置 {#firmware-configuration}

- boot-uefi-menu-v7

### 操作步骤 {#firmware-procedure}

- 记录菜单到 XNU 的各启动阶段

### 开发经验 {#firmware-findings}

- 项目记录了进入苹果启动画面的过程

### 完成条件 {#firmware-completion}

- 重复冷启动均能交接内核

### 当前范围 {#firmware-limits}

- 缺少逐次启动统计

### 下一步 {#firmware-next_action}

- 保存带版本的启动日志

### 证据 {#firmware-evidence}

- `source`: [项目记录了进入苹果启动画面的过程](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## CPU 与中断 {#cpu}

`implemented`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- 4×A510 与 4×A715

### 配置 {#cpu-configuration}

- 八核 SMP

### 操作步骤 {#cpu-procedure}

- 核对各核上线顺序和中断计数

### 开发经验 {#cpu-findings}

- 开发记录描述了 SIGPdisabled 竞态修复

### 完成条件 {#cpu-completion}

- 八核负载下无断言

### 当前范围 {#cpu-limits}

- 缺长时间压力测试数据

### 下一步 {#cpu-next_action}

- 记录多轮启动与负载结果

### 证据 {#cpu-evidence}

- `source`: [开发记录描述了 SIGPdisabled 竞态修复](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## 内存与 DMA {#memory}

`implemented`

### 硬件与依赖 {#memory-inputs}

- 8 GiB DRAM 与显示 DMA

### 配置 {#memory-configuration}

- 高地址 4 GiB 窗口

### 操作步骤 {#memory-procedure}

- 比对可用区、固件保留区与 DMA 范围

### 开发经验 {#memory-findings}

- 当前窗口高于显示控制器的直接寻址范围

### 完成条件 {#memory-completion}

- 内存压力测试通过且显示缓冲区可寻址

### 当前范围 {#memory-limits}

- 7.03 GiB 为目标

### 下一步 {#memory-next_action}

- 核对低地址保留区

### 证据 {#memory-evidence}

- `source`: [当前窗口高于显示控制器的直接寻址范围](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## 存储与根卷 {#storage}

`implemented`

组件: `VerifiedRoot`, `RamBlock`.

### 硬件与依赖 {#storage-inputs}

- UFS 与 APFS

### 配置 {#storage-configuration}

- VerifiedRoot 与持久化 Data

### 操作步骤 {#storage-procedure}

- 检查根卷挂载和重启后的数据一致性

### 开发经验 {#storage-findings}

- 开发记录描述了 Data 卷配置与根卷挂载

### 完成条件 {#storage-completion}

- 多次启动均能挂载预期卷

### 当前范围 {#storage-limits}

- 分区布局依设备而异

### 下一步 {#storage-next_action}

- 保存脱敏挂载日志

### 证据 {#storage-evidence}

- `source`: [开发记录描述了 Data 卷配置与根卷挂载](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## 显示 {#display}

`implemented`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- BOE 2944×1840

### 配置 {#display-configuration}

- mtk-zerocopy=0, vsync=60

### 操作步骤 {#display-procedure}

- 检查锁屏画面并测量帧间隔

### 开发经验 {#display-findings}

- README 收录了该面板的锁屏照片

### 完成条件 {#display-completion}

- 显示稳定且帧间隔可复测

### 当前范围 {#display-limits}

- 当前使用 CPU 拷贝，未验证 120 Hz

### 下一步 {#display-next_action}

- 记录帧时间和丢帧率

### 证据 {#display-evidence}

- `source`: [README 收录了该面板的锁屏照片](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## 输入 {#input}

`implemented`

### 硬件与依赖 {#input-inputs}

- NT36532 与实体按键

### 配置 {#input-configuration}

- EINT9 与 BOE 触控固件

### 操作步骤 {#input-procedure}

- 测试边缘触摸、多点跟踪及旋转

### 开发经验 {#input-findings}

- 维护者报告触控和按键可用

### 完成条件 {#input-completion}

- 旋转后触点坐标保持一致

### 当前范围 {#input-limits}

- 其他面板未验证

### 下一步 {#input-next_action}

- 补录触点与按键事件

### 证据 {#input-evidence}

- `source`: [维护者报告触控和按键可用](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## GPU {#gpu}

`implemented`

### 硬件与依赖 {#gpu-inputs}

- Mali-G615 与本地固件

### 配置 {#gpu-configuration}

- NativeMetal v11

### 操作步骤 {#gpu-procedure}

- 核对命令提交与完成计数

### 开发经验 {#gpu-findings}

- 项目采用 AIR 到 Valhall 的编译路径

### 完成条件 {#gpu-completion}

- 测试场景渲染正确且无超时

### 当前范围 {#gpu-limits}

- 锁屏照片无法证明完整 Metal 兼容性

### 下一步 {#gpu-next_action}

- 记录渲染结果及错误计数

### 证据 {#gpu-evidence}

- `source`: [项目采用 AIR 到 Valhall 的编译路径](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## 网络 {#network}

`implemented`

### 硬件与依赖 {#network-inputs}

- MT6897 Wi-Fi

### 配置 {#network-configuration}

- Tb375fcConnSys.cpp

### 操作步骤 {#network-procedure}

- 分别记录扫描、关联和数据传输结果

### 开发经验 {#network-findings}

- df2fda8 修改了 io\_copy\_to 对齐处理

### 完成条件 {#network-completion}

- 可重复联网且无对齐异常

### 当前范围 {#network-limits}

- 完整重编和连接验收待完成

### 下一步 {#network-next_action}

- 对照热修版和重编版日志

### 证据 {#network-evidence}

- `source`: [df2fda8 修改了 io\_copy\_to 对齐处理](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- 板载音频通路

### 配置 {#audio-configuration}

- 待确认设备路由

### 操作步骤 {#audio-procedure}

- 先检查设备枚举与音频时钟

### 开发经验 {#audio-findings}

- 路线图将音频列入第三阶段

### 完成条件 {#audio-completion}

- 左右声道稳定播放

### 当前范围 {#audio-limits}

- 无播放验收记录

### 下一步 {#audio-next_action}

- 确认输出设备与编解码器

### 证据 {#audio-evidence}

- `source`: [路线图将音频列入第三阶段](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## 电源 {#power}

`implemented`

### 硬件与依赖 {#power-inputs}

- BOE 面板与电源管理

### 配置 {#power-configuration}

- sleep-disabled = 1

### 操作步骤 {#power-procedure}

- 区分背光关闭与系统休眠

### 开发经验 {#power-findings}

- 板级默认配置禁用系统休眠

### 完成条件 {#power-completion}

- 可重复唤醒并记录待机功耗

### 当前范围 {#power-limits}

- 尚未验收深度休眠

### 下一步 {#power-next_action}

- 建立亮屏及熄屏功耗基线

### 证据 {#power-evidence}

- `source`: [板级默认配置禁用系统休眠](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/board.toml)

## 镜像组装 {#packaging}

`implemented`

组件: `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- macOS 内核构建与 Linux 打包

### 配置 {#packaging-configuration}

- build\_v20at\_boe\_kernel.py 和 pack\_boe\_linux.py

### 操作步骤 {#packaging-procedure}

- 检查镜像大小和 FAT 结构

### 开发经验 {#packaging-findings}

- 构建与本地固件回填分开进行

### 完成条件 {#packaging-completion}

- 同一版本的打包检查全部通过

### 当前范围 {#packaging-limits}

- 闭源固件需自行准备

### 下一步 {#packaging-next_action}

- 归档可公开的构建日志

### 证据 {#packaging-evidence}

- `source`: [构建与本地固件回填分开进行](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/README.md)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- 启动控制台与异常屏

### 配置 {#diagnostics-configuration}

- --panic-screen-only

### 操作步骤 {#diagnostics-procedure}

- 关联异常码、调用栈和构建版本

### 开发经验 {#diagnostics-findings}

- 记录了 Wi-Fi 路径的 ESR 0x96000061

### 完成条件 {#diagnostics-completion}

- 异常可定位且正常启动无调试滚屏

### 当前范围 {#diagnostics-limits}

- 长期重启率未确认

### 下一步 {#diagnostics-next_action}

- 收集重复启动统计

### 证据 {#diagnostics-evidence}

- `source`: [记录了 Wi-Fi 路径的 ESR 0x96000061](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

## bluetooth {#bluetooth}

`planned`

### 硬件与依赖 {#bluetooth-inputs}

- 蓝牙控制器

### 配置 {#bluetooth-configuration}

- 传输接口待确认

### 操作步骤 {#bluetooth-procedure}

- 先检查控制器枚举

### 开发经验 {#bluetooth-findings}

- 蓝牙列入外设开发计划

### 完成条件 {#bluetooth-completion}

- 可扫描、配对并重连

### 当前范围 {#bluetooth-limits}

- 无配对验收记录

### 下一步 {#bluetooth-next_action}

- 确认控制器与固件需求

### 证据 {#bluetooth-evidence}

- `source`: [蓝牙列入外设开发计划](https://github.com/yuannengliang/xiaoxin-pad-pro-12.7-2025-ipados27/blob/722aff584fc8e75fd984715a9f695c3e1fa0501e/docs/PROGRESS-AND-ROADMAP.md)

</div>
