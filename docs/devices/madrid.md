# Xiaomi 18 Pro Max, offline hardware survey

[Logic-Studio/UniXNU-madrid](https://github.com/Logic-Studio/UniXNU-madrid)

<div v-pre>

v0.0.1 离线硬件调查。两版固件、四种基础树，未建立真机启动能力。

Source record: [porting.toml](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/porting.toml), `75637d2ed3d37d0941726b170e34125a303274fd`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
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
| [Diagnostics](#diagnostics) | `host-verified` |

## Configuration {#configuration}

`planned`

### Hardware and dependencies {#configuration-inputs}

- madrid / SM8975，目标 iPadOS 17.7.11

### Configuration {#configuration-configuration}

- Format 2，example 保持开启，组件为空

### Procedure {#configuration-procedure}

- 核对两版 DTBO 的 model 和 msm-id

### Development findings {#configuration-findings}

- 两版都声明 Madrid，均包含四组 SoC 标识

### Completion criteria {#configuration-completion}

- 板型与一个运行中 FDT 唯一匹配

### Current limits {#configuration-limits}

- 尚未选定 SoC feed

### Next action {#configuration-next_action}

- 核对实际芯片修订和运行树

### Evidence {#configuration-evidence}

- `source`: [两版都声明 Madrid，均包含四组 SoC 标识](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/docs/hardware.md)

## Firmware and boot {#firmware}

`planned`

### Hardware and dependencies {#firmware-inputs}

- uefi、uefi\_dtb、xbl\_config、cpucp\_dtb

### Configuration {#firmware-configuration}

- 原厂 ELF 仅作离线输入

### Procedure {#firmware-procedure}

- 用 trees.py 解码内嵌 FDT

### Development findings {#firmware-findings}

- 两版各 23 份辅助 FDT，按索引哈希匹配

### Completion criteria {#firmware-completion}

- 能解释固件选择及 RAM 交接

### Current limits {#firmware-limits}

- 原厂 UEFI 存在不代表可临时启动

### Next action {#firmware-next_action}

- 核对固件启动能力与内存交接条件

### Evidence {#firmware-evidence}

- `source`: [两版各 23 份辅助 FDT，按索引哈希匹配](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/firmware.json)

## CPU and interrupts {#cpu}

`planned`

### Hardware and dependencies {#cpu-inputs}

- ARMv8 CPU、GICv3、PSCI

### Configuration {#cpu-configuration}

- 原厂 CPU reg 0 到 0x700

### Procedure {#cpu-procedure}

- 比对八份合并树的 CPU、中断与 timer

### Development findings {#cpu-findings}

- 8 个节点且 timer 为 19.2 MHz，GIC 中断为三个单元

### Completion criteria {#cpu-completion}

- 实际核心拓扑和计时与描述相符

### Current limits {#cpu-limits}

- 无运行时亲和性数据

### Next action {#cpu-next_action}

- 核实 MPIDR 与 CNTFRQ

### Evidence {#cpu-evidence}

- `source`: [8 个节点且 timer 为 19.2 MHz，GIC 中断为三个单元](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- memory 与 reserved-memory

### Configuration {#memory-configuration}

- 左闭右开，usable\_ram 未赋值

### Procedure {#memory-procedure}

- 对 64 个静态区排序查重叠

### Development findings {#memory-findings}

- 静态区没有重叠，另有 12 个动态区及 1 个其他节点

### Completion criteria {#memory-completion}

- 运行时内存边界完整且保留集合已确认

### Current limits {#memory-limits}

- 主 memory 为占位值

### Next action {#memory-next_action}

- 核对运行树的 DRAM 和动态保留区

### Evidence {#memory-evidence}

- `source`: [静态区没有重叠，另有 12 个动态区及 1 个其他节点](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/memory-map.json)

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- UFS 与应用 SMMU

### Configuration {#storage-configuration}

- 只记录 std、mcq、ice

### Procedure {#storage-procedure}

- 解析 iommus 引用

### Development findings {#storage-findings}

- apps SMMU 在 0x2e00000，SID 为 0x60

### Completion criteria {#storage-completion}

- RAM 根卷隔离与无持久化写入经核实

### Current limits {#storage-limits}

- 未启用任何存储驱动

### Next action {#storage-next_action}

- 核对 UFS 中断格式和 RAM 根卷容量条件

### Evidence {#storage-evidence}

- `source`: [apps SMMU 在 0x2e00000，SID 为 0x60](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- HFI DSI 与面板时序

### Configuration {#display-configuration}

- 仅记录候选时序

### Procedure {#display-procedure}

- 读取六个 Madrid 面板节点

### Development findings {#display-findings}

- 正屏 1208×2624，背屏 596×976

### Completion criteria {#display-completion}

- 取得实际主屏型号、格式与 stride

### Current limits {#display-limits}

- 无法确定活动面板

### Next action {#display-next_action}

- 查证已有显示交接信息

### Evidence {#display-evidence}

- `source`: [正屏 1208×2624，背屏 596×976](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- 两路 GENI SPI 与 TLMM

### Configuration {#input-configuration}

- 主背屏映射按坐标推断

### Procedure {#input-procedure}

- 解析 GPIO 引用并比对输入范围

### Development findings {#input-findings}

- GT9926 与 GT9615 各有独立 SPI 控制器

### Completion criteria {#input-completion}

- 正背屏控制器和实际输入映射得到确认

### Current limits {#input-limits}

- 未验证触控固件

### Next action {#input-next_action}

- 核对控制器身份与固件版本

### Evidence {#input-evidence}

- `source`: [GT9926 与 GT9615 各有独立 SPI 控制器](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- KGSL 与 GPU SMMU

### Configuration {#gpu-configuration}

- 每个基础树独立记录 chipid

### Procedure {#gpu-procedure}

- 对照四组 msm-id 和 GPU compatible

### Development findings {#gpu-findings}

- 两个修订 ID 为 0x44051400 和 0x44051401

### Completion criteria {#gpu-completion}

- 明确当前硬件修订和固件接口

### Current limits {#gpu-limits}

- 没有 GPU 驱动

### Next action {#gpu-next_action}

- 用实际 GPU 身份交叉校验板型

### Evidence {#gpu-evidence}

- `source`: [两个修订 ID 为 0x44051400 和 0x44051401](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/firmware.json)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- PCIe、CNSS、蓝牙

### Configuration {#network-configuration}

- 保留控制器状态

### Procedure {#network-procedure}

- 比对 cnss-fig 和 bt\_fig

### Development findings {#network-findings}

- 发现 wcn8850-bt 兼容串

### Completion criteria {#network-completion}

- 总线枚举与固件版本可追溯

### Current limits {#network-limits}

- 无线型号未实测

### Next action {#network-next_action}

- 核对 PCIe 设备身份

### Evidence {#network-evidence}

- `source`: [发现 wcn8850-bt 兼容串](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- LPASS CDC 与 TFA98xx

### Configuration {#audio-configuration}

- 按总线位置记录

### Procedure {#audio-procedure}

- 对照 I²C 子节点

### Development findings {#audio-findings}

- 三个功放地址为 0x34、0x35、0x36

### Completion criteria {#audio-completion}

- 确认音频拓扑与实际 codec

### Current limits {#audio-limits}

- 未实现音频

### Next action {#audio-next_action}

- 核对 codec 选择与 DSP 依赖

### Evidence {#audio-evidence}

- `source`: [三个功放地址为 0x34、0x35、0x36](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PMK8850 与 BQ27Z561

### Configuration {#power-configuration}

- 区分主从 I²C 控制器

### Procedure {#power-procedure}

- 读取电量计子节点

### Development findings {#power-findings}

- 两路地址同为 0x55，父总线不同

### Completion criteria {#power-completion}

- 供电和热保护条件经过验证

### Current limits {#power-limits}

- 未配置电源管理

### Next action {#power-next_action}

- 整理温度监控和被动保护要求

### Evidence {#power-evidence}

- `source`: [两路地址同为 0x55，父总线不同](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/evidence/hardware.json)

## Image assembly {#packaging}

`planned`

### Hardware and dependencies {#packaging-inputs}

- 两份固定 OTA 前缀

### Configuration {#packaging-configuration}

- 仅允许离线还原 11 个分区

### Procedure {#packaging-procedure}

- 校验操作及最终分区摘要并解码镜像头

### Development findings {#packaging-findings}

- boot 内核体相同，vendor\_boot DTB 偏移有差异

### Completion criteria {#packaging-completion}

- 两版输入可重复核验

### Current limits {#packaging-limits}

- 没有生成启动包

### Next action {#packaging-next_action}

- 保持禁用打包，等待安全性与平台评估

### Evidence {#packaging-evidence}

- `source`: [boot 内核体相同，vendor\_boot DTB 偏移有差异](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/docs/hardware.md)

## Diagnostics {#diagnostics}

`host-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Python 3.12 与 JSON 摘要

### Configuration {#diagnostics-configuration}

- 仅主机检测

### Procedure {#diagnostics-procedure}

- python3 tools/test\_hardware.py -v

### Development findings {#diagnostics-findings}

- 10 项离线测试通过

### Completion criteria {#diagnostics-completion}

- 回归测试稳定通过且不需要原厂数据

### Current limits {#diagnostics-limits}

- 不覆盖运行时行为

### Next action {#diagnostics-next_action}

- 补充经脱敏的运行态匹配测试

### Evidence {#diagnostics-evidence}

- `host`: [10 项离线测试通过](https://github.com/Logic-Studio/UniXNU-madrid/blob/75637d2ed3d37d0941726b170e34125a303274fd/tools/test_hardware.py)
  Command: <code>python3 tools/test_hardware.py -v</code>. Revision: `65bd9ac63e96f59d4fcdb01adb68fec0aa5258a7`.

</div>
