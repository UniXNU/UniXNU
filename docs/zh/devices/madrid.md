# Xiaomi 18 Pro Max, offline hardware survey

[Logic-Studio/UniXNU-madrid](https://github.com/Logic-Studio/UniXNU-madrid)

<div v-pre>

v0.0.1 离线硬件调查。两版固件、四种基础树，未建立真机启动能力。

源记录: [porting.toml](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/porting.toml), `75637d2ed3d37d0941726b170e34125a303274fd`.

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
| [诊断](#diagnostics) | `host-verified` |

## 配置 {#configuration}

`planned`

### 硬件与依赖 {#configuration-inputs}

- madrid / SM8975，目标 iPadOS 17.7.11

### 配置 {#configuration-configuration}

- Format 2，example 保持开启，组件为空

### 操作步骤 {#configuration-procedure}

- 核对两版 DTBO 的 model 和 msm-id

### 开发经验 {#configuration-findings}

- 两版都声明 Madrid，均包含四组 SoC 标识

### 完成条件 {#configuration-completion}

- 板型与一个运行中 FDT 唯一匹配

### 当前范围 {#configuration-limits}

- 尚未选定 SoC feed

### 下一步 {#configuration-next_action}

- 核对实际芯片修订和运行树

### 证据 {#configuration-evidence}

- `source`: [两版都声明 Madrid，均包含四组 SoC 标识](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/docs/hardware.md)

## 固件与启动 {#firmware}

`planned`

### 硬件与依赖 {#firmware-inputs}

- uefi、uefi\_dtb、xbl\_config、cpucp\_dtb

### 配置 {#firmware-configuration}

- 原厂 ELF 仅作离线输入

### 操作步骤 {#firmware-procedure}

- 用 trees.py 解码内嵌 FDT

### 开发经验 {#firmware-findings}

- 两版各 23 份辅助 FDT，按索引哈希匹配

### 完成条件 {#firmware-completion}

- 能解释固件选择及 RAM 交接

### 当前范围 {#firmware-limits}

- 原厂 UEFI 存在不代表可临时启动

### 下一步 {#firmware-next_action}

- 核对固件启动能力与内存交接条件

### 证据 {#firmware-evidence}

- `source`: [两版各 23 份辅助 FDT，按索引哈希匹配](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/firmware.json)

## CPU 与中断 {#cpu}

`planned`

### 硬件与依赖 {#cpu-inputs}

- ARMv8 CPU、GICv3、PSCI

### 配置 {#cpu-configuration}

- 原厂 CPU reg 0 到 0x700

### 操作步骤 {#cpu-procedure}

- 比对八份合并树的 CPU、中断与 timer

### 开发经验 {#cpu-findings}

- 8 个节点且 timer 为 19.2 MHz，GIC 中断为三个单元

### 完成条件 {#cpu-completion}

- 实际核心拓扑和计时与描述相符

### 当前范围 {#cpu-limits}

- 无运行时亲和性数据

### 下一步 {#cpu-next_action}

- 核实 MPIDR 与 CNTFRQ

### 证据 {#cpu-evidence}

- `source`: [8 个节点且 timer 为 19.2 MHz，GIC 中断为三个单元](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## 内存与 DMA {#memory}

`planned`

### 硬件与依赖 {#memory-inputs}

- memory 与 reserved-memory

### 配置 {#memory-configuration}

- 左闭右开，usable\_ram 未赋值

### 操作步骤 {#memory-procedure}

- 对 64 个静态区排序查重叠

### 开发经验 {#memory-findings}

- 静态区没有重叠，另有 12 个动态区及 1 个其他节点

### 完成条件 {#memory-completion}

- 运行时内存边界完整且保留集合已确认

### 当前范围 {#memory-limits}

- 主 memory 为占位值

### 下一步 {#memory-next_action}

- 核对运行树的 DRAM 和动态保留区

### 证据 {#memory-evidence}

- `source`: [静态区没有重叠，另有 12 个动态区及 1 个其他节点](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/memory-map.json)

## 存储与根卷 {#storage}

`planned`

### 硬件与依赖 {#storage-inputs}

- UFS 与应用 SMMU

### 配置 {#storage-configuration}

- 只记录 std、mcq、ice

### 操作步骤 {#storage-procedure}

- 解析 iommus 引用

### 开发经验 {#storage-findings}

- apps SMMU 在 0x2e00000，SID 为 0x60

### 完成条件 {#storage-completion}

- RAM 根卷隔离与无持久化写入经核实

### 当前范围 {#storage-limits}

- 未启用任何存储驱动

### 下一步 {#storage-next_action}

- 核对 UFS 中断格式和 RAM 根卷容量条件

### 证据 {#storage-evidence}

- `source`: [apps SMMU 在 0x2e00000，SID 为 0x60](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## 显示 {#display}

`planned`

### 硬件与依赖 {#display-inputs}

- HFI DSI 与面板时序

### 配置 {#display-configuration}

- 仅记录候选时序

### 操作步骤 {#display-procedure}

- 读取六个 Madrid 面板节点

### 开发经验 {#display-findings}

- 正屏 1208×2624，背屏 596×976

### 完成条件 {#display-completion}

- 取得实际主屏型号、格式与 stride

### 当前范围 {#display-limits}

- 无法确定活动面板

### 下一步 {#display-next_action}

- 查证已有显示交接信息

### 证据 {#display-evidence}

- `source`: [正屏 1208×2624，背屏 596×976](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## 输入 {#input}

`planned`

### 硬件与依赖 {#input-inputs}

- 两路 GENI SPI 与 TLMM

### 配置 {#input-configuration}

- 主背屏映射按坐标推断

### 操作步骤 {#input-procedure}

- 解析 GPIO 引用并比对输入范围

### 开发经验 {#input-findings}

- GT9926 与 GT9615 各有独立 SPI 控制器

### 完成条件 {#input-completion}

- 正背屏控制器和实际输入映射得到确认

### 当前范围 {#input-limits}

- 未验证触控固件

### 下一步 {#input-next_action}

- 核对控制器身份与固件版本

### 证据 {#input-evidence}

- `source`: [GT9926 与 GT9615 各有独立 SPI 控制器](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## GPU {#gpu}

`planned`

### 硬件与依赖 {#gpu-inputs}

- KGSL 与 GPU SMMU

### 配置 {#gpu-configuration}

- 每个基础树独立记录 chipid

### 操作步骤 {#gpu-procedure}

- 对照四组 msm-id 和 GPU compatible

### 开发经验 {#gpu-findings}

- 两个修订 ID 为 0x44051400 和 0x44051401

### 完成条件 {#gpu-completion}

- 明确当前硬件修订和固件接口

### 当前范围 {#gpu-limits}

- 没有 GPU 驱动

### 下一步 {#gpu-next_action}

- 用实际 GPU 身份交叉校验板型

### 证据 {#gpu-evidence}

- `source`: [两个修订 ID 为 0x44051400 和 0x44051401](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/firmware.json)

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- PCIe、CNSS、蓝牙

### 配置 {#network-configuration}

- 保留控制器状态

### 操作步骤 {#network-procedure}

- 比对 cnss-fig 和 bt\_fig

### 开发经验 {#network-findings}

- 发现 wcn8850-bt 兼容串

### 完成条件 {#network-completion}

- 总线枚举与固件版本可追溯

### 当前范围 {#network-limits}

- 无线型号未实测

### 下一步 {#network-next_action}

- 核对 PCIe 设备身份

### 证据 {#network-evidence}

- `source`: [发现 wcn8850-bt 兼容串](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- LPASS CDC 与 TFA98xx

### 配置 {#audio-configuration}

- 按总线位置记录

### 操作步骤 {#audio-procedure}

- 对照 I²C 子节点

### 开发经验 {#audio-findings}

- 三个功放地址为 0x34、0x35、0x36

### 完成条件 {#audio-completion}

- 确认音频拓扑与实际 codec

### 当前范围 {#audio-limits}

- 未实现音频

### 下一步 {#audio-next_action}

- 核对 codec 选择与 DSP 依赖

### 证据 {#audio-evidence}

- `source`: [三个功放地址为 0x34、0x35、0x36](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- PMK8850 与 BQ27Z561

### 配置 {#power-configuration}

- 区分主从 I²C 控制器

### 操作步骤 {#power-procedure}

- 读取电量计子节点

### 开发经验 {#power-findings}

- 两路地址同为 0x55，父总线不同

### 完成条件 {#power-completion}

- 供电和热保护条件经过验证

### 当前范围 {#power-limits}

- 未配置电源管理

### 下一步 {#power-next_action}

- 整理温度监控和被动保护要求

### 证据 {#power-evidence}

- `source`: [两路地址同为 0x55，父总线不同](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## 镜像组装 {#packaging}

`planned`

### 硬件与依赖 {#packaging-inputs}

- 两份固定 OTA 前缀

### 配置 {#packaging-configuration}

- 仅允许离线还原 11 个分区

### 操作步骤 {#packaging-procedure}

- 校验操作及最终分区摘要并解码镜像头

### 开发经验 {#packaging-findings}

- boot 内核体相同，vendor\_boot DTB 偏移有差异

### 完成条件 {#packaging-completion}

- 两版输入可重复核验

### 当前范围 {#packaging-limits}

- 没有生成启动包

### 下一步 {#packaging-next_action}

- 保持禁用打包，等待安全性与平台评估

### 证据 {#packaging-evidence}

- `source`: [boot 内核体相同，vendor\_boot DTB 偏移有差异](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/docs/hardware.md)

## 诊断 {#diagnostics}

`host-verified`

### 硬件与依赖 {#diagnostics-inputs}

- Python 3.12 与 JSON 摘要

### 配置 {#diagnostics-configuration}

- 仅主机检测

### 操作步骤 {#diagnostics-procedure}

- python3 tools/test\_hardware.py -v

### 开发经验 {#diagnostics-findings}

- 10 项离线测试通过

### 完成条件 {#diagnostics-completion}

- 回归测试稳定通过且不需要原厂数据

### 当前范围 {#diagnostics-limits}

- 不覆盖运行时行为

### 下一步 {#diagnostics-next_action}

- 补充经脱敏的运行态匹配测试

### 证据 {#diagnostics-evidence}

- `host`: [10 项离线测试通过](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/tools/test_hardware.py)
  Command: <code>python3 tools/test_hardware.py -v</code>. Revision: `65bd9ac63e96f59d4fcdb01adb68fec0aa5258a7`.

</div>
