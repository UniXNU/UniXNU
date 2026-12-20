# Xiaomi 18 Pro Max, offline hardware survey

[Logic-Studio/UniXNU-madrid](https://github.com/Logic-Studio/UniXNU-madrid)

<div v-pre>

iOS 27.0.1 适配。Madrid Art v2 真机只读核对内存、Android 引导交接与双屏。未验证替代固件启动。

Source record: [porting.toml](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/porting.toml), `2878878bb0aa69ca3aa23d5c31dcd0171b9297ca`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `host-verified` |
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

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `DarwinBoot`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- SM8975 5176230，UniXNU 2d8ccca，iOS 27.0.1 24A446 的 iPhone17,1 身份

### Configuration {#configuration-configuration}

- Format 2，madrid\_ios27\_defconfig 与 madrid\_ios27\_4k\_defconfig，主机构建使用上游 v4 内嵌载荷格式

### Procedure {#configuration-procedure}

- 在隔离的临时上游副本中解析本仓库的手机 profile，编译五个板级变体

### Development findings {#configuration-findings}

- 构建机根据公开上游 fixture 与两份按摘要核验的输入临时生成 D93AP 映射，归档只包含汇总。按 DarwinBoot 的 32 MiB 放置规则验证首核页表。为 KC 启用 chained fixups 和分段重定位。集成 iPhone17,1 XnuPrelink 和双页大小 fileset 检查。ArmCpu 的六个弱变量（ArmCpu 13a27d4 新增外接显示活动状态）及无 GPU 配置的活动查询在本地绑定，原生模式使用源码初始化。使用上游 corecrypto 与 libpthread 归档配方。增加 iPhone 24A446 原生内核双页大小构建，独立于预链接。CI 跟踪上游 main。基线五份 DTB 通过，16K 和 4K 两组配置均核对 99 个补丁的顺序和摘要。模拟 ADT 为 D93AP，只有首核、GIC 和 timer

### Completion criteria {#configuration-completion}

- 配置、静态树和模拟 ADT 的身份与资源检查通过

### Current limits {#configuration-limits}

- 最小集合预链接通过。未验证常驻内存布局、固件或 arm64e 运行时 ABI

### Next action {#configuration-next_action}

- 核对 Image4 和 AMFI 依赖的 ABI 与注册顺序
- 并行核实固件内存图与 CPU 特性

### Evidence {#configuration-evidence}

- `host`: [Actions 50506372654 两组 arm64e 最终链接均成功，boot\_args 布局与 Mach-O 入口检查通过](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/kernel.md)
  Command: <code>bash UniXNU-madrid/tools/kernel.sh unixnu-upstream UniXNU-sm8975-common madrid_ios27_defconfig</code>. Revision: `f9a4136c990283480627a811958165ac9cca70b4`.
- `host`: [在隔离副本中用 UniXNU 0f59c67 和 Madrid 本地 iOS profile 解析到 93 条补丁路径。早期试验未应用补丁。](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/roadmap.md)
  Command: <code>python3 -c "import sys,tempfile,pathlib; sys.path.insert(0,'tools'); import check_board as b; b.UPSTREAM='0f59c6709de4cab67de1e0dc5e69942ebda2d3d5'; t=tempfile.TemporaryDirectory(); p=pathlib.Path; b.resolve(p(t.name),p('../out/upstream-0f59c67').resolve(),p('../UniXNU-sm8975-common').resolve())" </code>. Revision: `8819a879cafe04186fc8dd342baa2bff69c878ff`.
- `host`: [双配置、93 条有序补丁摘要、DTB 和临时 ADT 验证通过，缺少 RAM 的真实树拒绝 ADT 生成](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/tools/check_board.py)
  Command: <code>python3 tools/check_board.py --soc ../UniXNU-sm8975-common --upstream ../unixnu-upstream</code>. Revision: `ccf33ec3aef8858c63e894fc33b666eb5ab76661`.

## Firmware and boot {#firmware}

`host-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- uefi、uefi\_dtb、xbl\_config、cpucp\_dtb

### Configuration {#firmware-configuration}

- 原厂 ELF 仅作离线输入
- QEMU 使用原版 DarwinBoot、合成 Mach-O 和独立虚拟内存图

### Procedure {#firmware-procedure}

- 用 trees.py 解码内嵌 FDT
- 比对两次只读采集与原厂清单

### Development findings {#firmware-findings}

- QEMU 中两种载荷均经 DarwinBoot 到达 EL1 合成入口
- Android 交接的 initrd 由运行树与 iomem 共同确认，FDT 物理地址和 EFI 内存图仍未知

### Completion criteria {#firmware-completion}

- 能解释固件选择及 RAM 交接

### Current limits {#firmware-limits}

- 原厂 UEFI 存在不代表可临时启动

### Next action {#firmware-next_action}

- 确认原厂交接寄存器、内存图与正常启动保障

### Evidence {#firmware-evidence}

- `host`: [QEMU virt 经 /chosen 和 v4 BootShim 交接均通过，PC 0x42000000，x0 0x42004000。未执行 XNU。](https://github.com/Logic-Studio/uefi-madrid/actions/runs/50478755361)
  Command: <code>cd ../uefi-madrid &amp;&amp; python3 tools/handoff.py</code>. Revision: `1e87c05ca55da0feea87c8dc1f50339b04d07193`.
- `source`: [两版各 23 份辅助 FDT，按索引哈希匹配](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/firmware.json)
- `device`: [Android 交接的 initrd 由运行树与 iomem 共同确认，FDT 物理地址和 EFI 内存图仍未知](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `3234670ad8a35edcff2d84c5388984cddc35f989`.

## CPU and interrupts {#cpu}

`planned`

### Hardware and dependencies {#cpu-inputs}

- ARMv8 CPU、GICv3、PSCI

### Configuration {#cpu-configuration}

- 原厂 CPU reg 0 到 0x700

### Procedure {#cpu-procedure}

- 比对八份合并树的 CPU、中断与 timer
- 比对两次只读采集与原厂清单

### Development findings {#cpu-findings}

- 8 核在线，MIDR 分为 3、3、2 三组，4 KiB 页，运行树 timer 19.2 MHz

### Completion criteria {#cpu-completion}

- 实际核心拓扑和计时与描述相符

### Current limits {#cpu-limits}

- 无运行时亲和性数据

### Next action {#cpu-next_action}

- 核实 MPIDR 与 CNTFRQ

### Evidence {#cpu-evidence}

- `source`: [8 个节点且 timer 为 19.2 MHz，GIC 中断为三个单元](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)
- `device`: [8 核在线，MIDR 分为 3、3、2 三组，4 KiB 页，运行树 timer 19.2 MHz](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `3234670ad8a35edcff2d84c5388984cddc35f989`.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- memory 与 reserved-memory

### Configuration {#memory-configuration}

- 左闭右开，usable\_ram 未赋值

### Procedure {#memory-procedure}

- 对 64 个静态区排序查重叠
- 比对两次只读采集与原厂清单

### Development findings {#memory-findings}

- 运行树主内存 22 对记录对应 20 段 System RAM，14 个 CMA 池共 530 MiB，单靠保留段覆盖无法确定显示池地址

### Completion criteria {#memory-completion}

- 运行时内存边界完整且保留集合已确认

### Current limits {#memory-limits}

- 未取得带名称的物理基址，推算结果不用于内存分配

### Next action {#memory-next_action}

- 核对带名称的动态保留区基址和固件占用

### Evidence {#memory-evidence}

- `source`: [静态区没有重叠，另有 12 个动态区及 1 个其他节点](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/memory-map.json)
- `device`: [运行树主内存 22 对记录对应 20 段 System RAM，14 个 CMA 池共 530 MiB](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `6181540eca6c462b00406f0cec5f4288514527e0`.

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

- `source`: [apps SMMU 在 0x2e00000，SID 为 0x60](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- HFI DSI 与面板时序

### Configuration {#display-configuration}

- 区分面板时序、Android 合成缓冲和启动扫描缓冲

### Procedure {#display-procedure}

- 读取六个 Madrid 面板节点
- 比对两次只读采集与原厂清单

### Development findings {#display-findings}

- 主背屏面板名已确认。Android AB24 合成缓冲的行跨度分别为 1216 和 640 像素。显示堆关联 200 MiB 动态池，SDE 地址不能直接用于扫描

### Completion criteria {#display-completion}

- 取得实际主屏型号、格式与 stride

### Current limits {#display-limits}

- 六组电源组合已观察，Android 图形参数不能证明固件显示交接

### Next action {#display-next_action}

- 确认启动扫描缓冲地址、格式与行跨度

### Evidence {#display-evidence}

- `source`: [正屏 1208×2624，背屏 596×976](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)
- `device`: [主背屏面板名已确认。Android AB24 合成缓冲的行跨度分别为 1216 和 640 像素](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `6181540eca6c462b00406f0cec5f4288514527e0`.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- 两路 GENI SPI 与 TLMM

### Configuration {#input-configuration}

- 主屏 Input\_0 竖屏坐标按 100 单位每像素换算

### Procedure {#input-procedure}

- 解析 GPIO 引用并比对输入范围，逐点匹配主屏五个目标

### Development findings {#input-findings}

- 主屏五点方向一致，横轴向右、纵轴向下。GT9926 与 GT9615 各有独立 SPI 控制器

### Completion criteria {#input-completion}

- 正背屏控制器和实际输入映射得到确认

### Current limits {#input-limits}

- 未验证触控固件与背屏触控方向

### Next action {#input-next_action}

- 核对控制器身份与固件版本

### Evidence {#input-evidence}

- `source`: [GT9926 与 GT9615 各有独立 SPI 控制器](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)
- `source`: [主屏五点与六组显示电源状态已记录，背屏触控跳过](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/runtime.md)

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- KGSL 与 GPU SMMU

### Configuration {#gpu-configuration}

- 每个基础树独立记录 chipid

### Procedure {#gpu-procedure}

- 对照四组 msm-id 和 GPU compatible
- 比对两次只读采集与原厂清单

### Development findings {#gpu-findings}

- GPU 0x44051401 与 soc\_id 707、2.0、dtb\_idx 0 共同确认 Art v2

### Completion criteria {#gpu-completion}

- 明确当前硬件修订和固件接口

### Current limits {#gpu-limits}

- 没有 GPU 驱动

### Next action {#gpu-next_action}

- 核实 GPU 固件和实际 IOMMU 交接条件

### Evidence {#gpu-evidence}

- `host`: [QEMU virt 经 /chosen 和 v4 BootShim 交接均通过，PC 0x42000000，x0 0x42004000。未执行 XNU。](https://github.com/Logic-Studio/uefi-madrid/actions/runs/50478755361)
  Command: <code>cd ../uefi-madrid &amp;&amp; python3 tools/handoff.py</code>. Revision: `1e87c05ca55da0feea87c8dc1f50339b04d07193`.
- `source`: [两个修订 ID 为 0x44051400 和 0x44051401](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/firmware.json)
- `device`: [GPU 0x44051401 与 soc\_id 707、2.0、dtb\_idx 0 共同确认 Art v2](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `3234670ad8a35edcff2d84c5388984cddc35f989`.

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

- `source`: [发现 wcn8850-bt 兼容串](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)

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

- `source`: [三个功放地址为 0x34、0x35、0x36](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)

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

- `source`: [两路地址同为 0x55，父总线不同](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)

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

- `source`: [boot 内核体相同，vendor\_boot DTB 偏移有差异](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/hardware.md)

## Diagnostics {#diagnostics}

`host-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Python 3.12 与 JSON 摘要

### Configuration {#diagnostics-configuration}

- 默认离线回归，显式启用真机只读采集

### Procedure {#diagnostics-procedure}

- python3 tools/test\_hardware.py -v

### Development findings {#diagnostics-findings}

- QEMU virt 中两组内核进入 trust\_cache\_runtime\_init 后 panic。模拟 ADT 补充 AAPL,phandle。检查 D93AP 摘要、chained fixups 和 XnuPrelink 组件，归档上游 OS 补丁依赖，检查 DarwinBoot 组件和 v4 封装配置，记录上游提交，基线强校验补丁顺序和摘要，新提交报告差异，另有五组板级 DTB 和模拟 ADT 检查

### Completion criteria {#diagnostics-completion}

- 回归测试稳定通过且不需要原厂数据

### Current limits {#diagnostics-limits}

- 没有跨重启或自定义固件启动验证

### Next action {#diagnostics-next_action}

- 核对 Image4 与 AMFI 注册、控制台和虚拟中断，再补充跨启动周期的独立证据

### Evidence {#diagnostics-evidence}

- `host`: [21 项离线测试通过，另有五组板级 DTB 和模拟 ADT 检查](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/tools/test_hardware.py)
  Command: <code>python3 tools/test_hardware.py -v</code>. Revision: `6181540eca6c462b00406f0cec5f4288514527e0`.
- `host`: [25 项回归通过。另在 QEMU virt 复测两份最小集合，进入内核启动线程后在信任缓存初始化时 panic](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/collection.md)
  Command: <code>python3 tools/test_hardware.py -v</code>. Revision: `271650a256ba40daa01e7e67990965a64790619e`.

</div>
