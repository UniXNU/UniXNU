# Xiaomi 18 Pro Max, offline hardware survey

[Logic-Studio/UniXNU-madrid](https://github.com/Logic-Studio/UniXNU-madrid)

<div v-pre>

iOS 27.0.1 适配。Madrid Art v2 真机只读核对内存、Android 引导交接与双屏。未验证替代固件启动。

源记录: [porting.toml](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/porting.toml), `2878878bb0aa69ca3aa23d5c31dcd0171b9297ca`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `host-verified` |
| [固件与启动](#firmware) | `host-verified` |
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

`host-verified`

组件: `ArmDTPlatform`, `ArmCpu`, `DarwinBoot`, `XnuPrelink`.

### 硬件与依赖 {#configuration-inputs}

- SM8975 5176230，UniXNU 2d8ccca，iOS 27.0.1 24A446 的 iPhone17,1 身份

### 配置 {#configuration-configuration}

- Format 2，madrid\_ios27\_defconfig 与 madrid\_ios27\_4k\_defconfig，主机构建使用上游 v4 内嵌载荷格式

### 操作步骤 {#configuration-procedure}

- 在隔离的临时上游副本中解析本仓库的手机 profile，编译五个板级变体

### 开发经验 {#configuration-findings}

- 构建机根据公开上游 fixture 与两份按摘要核验的输入临时生成 D93AP 映射，归档只包含汇总。按 DarwinBoot 的 32 MiB 放置规则验证首核页表。为 KC 启用 chained fixups 和分段重定位。集成 iPhone17,1 XnuPrelink 和双页大小 fileset 检查。ArmCpu 的六个弱变量（ArmCpu 13a27d4 新增外接显示活动状态）及无 GPU 配置的活动查询在本地绑定，原生模式使用源码初始化。使用上游 corecrypto 与 libpthread 归档配方。增加 iPhone 24A446 原生内核双页大小构建，独立于预链接。CI 跟踪上游 main。基线五份 DTB 通过，16K 和 4K 两组配置均核对 99 个补丁的顺序和摘要。模拟 ADT 为 D93AP，只有首核、GIC 和 timer

### 完成条件 {#configuration-completion}

- 配置、静态树和模拟 ADT 的身份与资源检查通过

### 当前范围 {#configuration-limits}

- 最小集合预链接通过。未验证常驻内存布局、固件或 arm64e 运行时 ABI

### 下一步 {#configuration-next_action}

- 核对 Image4 和 AMFI 依赖的 ABI 与注册顺序
- 并行核实固件内存图与 CPU 特性

### 证据 {#configuration-evidence}

- `host`: [Actions 50506372654 两组 arm64e 最终链接均成功，boot\_args 布局与 Mach-O 入口检查通过](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/kernel.md)
  Command: <code>bash UniXNU-madrid/tools/kernel.sh unixnu-upstream UniXNU-sm8975-common madrid_ios27_defconfig</code>. Revision: `f9a4136c990283480627a811958165ac9cca70b4`.
- `host`: [在隔离副本中用 UniXNU 0f59c67 和 Madrid 本地 iOS profile 解析到 93 条补丁路径。早期试验未应用补丁。](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/roadmap.md)
  Command: <code>python3 -c "import sys,tempfile,pathlib; sys.path.insert(0,'tools'); import check_board as b; b.UPSTREAM='0f59c6709de4cab67de1e0dc5e69942ebda2d3d5'; t=tempfile.TemporaryDirectory(); p=pathlib.Path; b.resolve(p(t.name),p('../out/upstream-0f59c67').resolve(),p('../UniXNU-sm8975-common').resolve())" </code>. Revision: `8819a879cafe04186fc8dd342baa2bff69c878ff`.
- `host`: [双配置、93 条有序补丁摘要、DTB 和临时 ADT 验证通过，缺少 RAM 的真实树拒绝 ADT 生成](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/tools/check_board.py)
  Command: <code>python3 tools/check_board.py --soc ../UniXNU-sm8975-common --upstream ../unixnu-upstream</code>. Revision: `ccf33ec3aef8858c63e894fc33b666eb5ab76661`.

## 固件与启动 {#firmware}

`host-verified`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- uefi、uefi\_dtb、xbl\_config、cpucp\_dtb

### 配置 {#firmware-configuration}

- 原厂 ELF 仅作离线输入
- QEMU 使用原版 DarwinBoot、合成 Mach-O 和独立虚拟内存图

### 操作步骤 {#firmware-procedure}

- 用 trees.py 解码内嵌 FDT
- 比对两次只读采集与原厂清单

### 开发经验 {#firmware-findings}

- QEMU 中两种载荷均经 DarwinBoot 到达 EL1 合成入口
- Android 交接的 initrd 由运行树与 iomem 共同确认，FDT 物理地址和 EFI 内存图仍未知

### 完成条件 {#firmware-completion}

- 能解释固件选择及 RAM 交接

### 当前范围 {#firmware-limits}

- 原厂 UEFI 存在不代表可临时启动

### 下一步 {#firmware-next_action}

- 确认原厂交接寄存器、内存图与正常启动保障

### 证据 {#firmware-evidence}

- `host`: [QEMU virt 经 /chosen 和 v4 BootShim 交接均通过，PC 0x42000000，x0 0x42004000。未执行 XNU。](https://github.com/Logic-Studio/uefi-madrid/actions/runs/50478755361)
  Command: <code>cd ../uefi-madrid &amp;&amp; python3 tools/handoff.py</code>. Revision: `1e87c05ca55da0feea87c8dc1f50339b04d07193`.
- `source`: [两版各 23 份辅助 FDT，按索引哈希匹配](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/firmware.json)
- `device`: [Android 交接的 initrd 由运行树与 iomem 共同确认，FDT 物理地址和 EFI 内存图仍未知](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `3234670ad8a35edcff2d84c5388984cddc35f989`.

## CPU 与中断 {#cpu}

`planned`

### 硬件与依赖 {#cpu-inputs}

- ARMv8 CPU、GICv3、PSCI

### 配置 {#cpu-configuration}

- 原厂 CPU reg 0 到 0x700

### 操作步骤 {#cpu-procedure}

- 比对八份合并树的 CPU、中断与 timer
- 比对两次只读采集与原厂清单

### 开发经验 {#cpu-findings}

- 8 核在线，MIDR 分为 3、3、2 三组，4 KiB 页，运行树 timer 19.2 MHz

### 完成条件 {#cpu-completion}

- 实际核心拓扑和计时与描述相符

### 当前范围 {#cpu-limits}

- 无运行时亲和性数据

### 下一步 {#cpu-next_action}

- 核实 MPIDR 与 CNTFRQ

### 证据 {#cpu-evidence}

- `source`: [8 个节点且 timer 为 19.2 MHz，GIC 中断为三个单元](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)
- `device`: [8 核在线，MIDR 分为 3、3、2 三组，4 KiB 页，运行树 timer 19.2 MHz](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `3234670ad8a35edcff2d84c5388984cddc35f989`.

## 内存与 DMA {#memory}

`planned`

### 硬件与依赖 {#memory-inputs}

- memory 与 reserved-memory

### 配置 {#memory-configuration}

- 左闭右开，usable\_ram 未赋值

### 操作步骤 {#memory-procedure}

- 对 64 个静态区排序查重叠
- 比对两次只读采集与原厂清单

### 开发经验 {#memory-findings}

- 运行树主内存 22 对记录对应 20 段 System RAM，14 个 CMA 池共 530 MiB，单靠保留段覆盖无法确定显示池地址

### 完成条件 {#memory-completion}

- 运行时内存边界完整且保留集合已确认

### 当前范围 {#memory-limits}

- 未取得带名称的物理基址，推算结果不用于内存分配

### 下一步 {#memory-next_action}

- 核对带名称的动态保留区基址和固件占用

### 证据 {#memory-evidence}

- `source`: [静态区没有重叠，另有 12 个动态区及 1 个其他节点](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/memory-map.json)
- `device`: [运行树主内存 22 对记录对应 20 段 System RAM，14 个 CMA 池共 530 MiB](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `6181540eca6c462b00406f0cec5f4288514527e0`.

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

- `source`: [apps SMMU 在 0x2e00000，SID 为 0x60](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)

## 显示 {#display}

`planned`

### 硬件与依赖 {#display-inputs}

- HFI DSI 与面板时序

### 配置 {#display-configuration}

- 区分面板时序、Android 合成缓冲和启动扫描缓冲

### 操作步骤 {#display-procedure}

- 读取六个 Madrid 面板节点
- 比对两次只读采集与原厂清单

### 开发经验 {#display-findings}

- 主背屏面板名已确认。Android AB24 合成缓冲的行跨度分别为 1216 和 640 像素。显示堆关联 200 MiB 动态池，SDE 地址不能直接用于扫描

### 完成条件 {#display-completion}

- 取得实际主屏型号、格式与 stride

### 当前范围 {#display-limits}

- 六组电源组合已观察，Android 图形参数不能证明固件显示交接

### 下一步 {#display-next_action}

- 确认启动扫描缓冲地址、格式与行跨度

### 证据 {#display-evidence}

- `source`: [正屏 1208×2624，背屏 596×976](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)
- `device`: [主背屏面板名已确认。Android AB24 合成缓冲的行跨度分别为 1216 和 640 像素](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `6181540eca6c462b00406f0cec5f4288514527e0`.

## 输入 {#input}

`planned`

### 硬件与依赖 {#input-inputs}

- 两路 GENI SPI 与 TLMM

### 配置 {#input-configuration}

- 主屏 Input\_0 竖屏坐标按 100 单位每像素换算

### 操作步骤 {#input-procedure}

- 解析 GPIO 引用并比对输入范围，逐点匹配主屏五个目标

### 开发经验 {#input-findings}

- 主屏五点方向一致，横轴向右、纵轴向下。GT9926 与 GT9615 各有独立 SPI 控制器

### 完成条件 {#input-completion}

- 正背屏控制器和实际输入映射得到确认

### 当前范围 {#input-limits}

- 未验证触控固件与背屏触控方向

### 下一步 {#input-next_action}

- 核对控制器身份与固件版本

### 证据 {#input-evidence}

- `source`: [GT9926 与 GT9615 各有独立 SPI 控制器](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)
- `source`: [主屏五点与六组显示电源状态已记录，背屏触控跳过](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/runtime.md)

## GPU {#gpu}

`planned`

### 硬件与依赖 {#gpu-inputs}

- KGSL 与 GPU SMMU

### 配置 {#gpu-configuration}

- 每个基础树独立记录 chipid

### 操作步骤 {#gpu-procedure}

- 对照四组 msm-id 和 GPU compatible
- 比对两次只读采集与原厂清单

### 开发经验 {#gpu-findings}

- GPU 0x44051401 与 soc\_id 707、2.0、dtb\_idx 0 共同确认 Art v2

### 完成条件 {#gpu-completion}

- 明确当前硬件修订和固件接口

### 当前范围 {#gpu-limits}

- 没有 GPU 驱动

### 下一步 {#gpu-next_action}

- 核实 GPU 固件和实际 IOMMU 交接条件

### 证据 {#gpu-evidence}

- `host`: [QEMU virt 经 /chosen 和 v4 BootShim 交接均通过，PC 0x42000000，x0 0x42004000。未执行 XNU。](https://github.com/Logic-Studio/uefi-madrid/actions/runs/50478755361)
  Command: <code>cd ../uefi-madrid &amp;&amp; python3 tools/handoff.py</code>. Revision: `1e87c05ca55da0feea87c8dc1f50339b04d07193`.
- `source`: [两个修订 ID 为 0x44051400 和 0x44051401](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/firmware.json)
- `device`: [GPU 0x44051401 与 soc\_id 707、2.0、dtb\_idx 0 共同确认 Art v2](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/runtime.json)
  Command: <code>python3 -B tools/runtime.py --collect</code>. Revision: `3234670ad8a35edcff2d84c5388984cddc35f989`.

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

- `source`: [发现 wcn8850-bt 兼容串](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)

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

- `source`: [三个功放地址为 0x34、0x35、0x36](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)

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

- `source`: [两路地址同为 0x55，父总线不同](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/evidence/hardware.json)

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

- `source`: [boot 内核体相同，vendor\_boot DTB 偏移有差异](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/hardware.md)

## 诊断 {#diagnostics}

`host-verified`

### 硬件与依赖 {#diagnostics-inputs}

- Python 3.12 与 JSON 摘要

### 配置 {#diagnostics-configuration}

- 默认离线回归，显式启用真机只读采集

### 操作步骤 {#diagnostics-procedure}

- python3 tools/test\_hardware.py -v

### 开发经验 {#diagnostics-findings}

- QEMU virt 中两组内核进入 trust\_cache\_runtime\_init 后 panic。模拟 ADT 补充 AAPL,phandle。检查 D93AP 摘要、chained fixups 和 XnuPrelink 组件，归档上游 OS 补丁依赖，检查 DarwinBoot 组件和 v4 封装配置，记录上游提交，基线强校验补丁顺序和摘要，新提交报告差异，另有五组板级 DTB 和模拟 ADT 检查

### 完成条件 {#diagnostics-completion}

- 回归测试稳定通过且不需要原厂数据

### 当前范围 {#diagnostics-limits}

- 没有跨重启或自定义固件启动验证

### 下一步 {#diagnostics-next_action}

- 核对 Image4 与 AMFI 注册、控制台和虚拟中断，再补充跨启动周期的独立证据

### 证据 {#diagnostics-evidence}

- `host`: [21 项离线测试通过，另有五组板级 DTB 和模拟 ADT 检查](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/tools/test_hardware.py)
  Command: <code>python3 tools/test_hardware.py -v</code>. Revision: `6181540eca6c462b00406f0cec5f4288514527e0`.
- `host`: [25 项回归通过。另在 QEMU virt 复测两份最小集合，进入内核启动线程后在信任缓存初始化时 panic](https://github.com/Logic-Studio/UniXNU-madrid/blob/2878878bb0aa69ca3aa23d5c31dcd0171b9297ca/docs/collection.md)
  Command: <code>python3 tools/test_hardware.py -v</code>. Revision: `271650a256ba40daa01e7e67990965a64790619e`.

</div>
