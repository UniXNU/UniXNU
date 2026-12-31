# Xiaomi Pad 7 Ultra O80 12 GiB - host validation only

[yanghoalin/UniXNU-jinghu](https://github.com/yanghoalin/UniXNU-jinghu)

<div v-pre>

小米 Pad 7 Ultra 12GB 机型的原生 macOS 离线适配。仅验证主机代码与原厂资料，未启动平板。

源记录: [porting.toml](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/porting.toml), `4ecd86095915fcfc9445c840c02e4a28b57da5c4`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `planned` |
| [显示](#display) | `implemented` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `planned` |
| [网络](#network) | `planned` |
| [音频](#audio) | `planned` |
| [电源](#power) | `planned` |
| [镜像组装](#packaging) | `planned` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `XnuPrelink`.

### 硬件与依赖 {#configuration-inputs}

- UniXNU 主仓库与玄戒 O1 公共层的固定提交。

### 配置 {#configuration-configuration}

- 选择 jinghu\_macos\_defconfig，目标为 16 KiB 页的原生 ARM64e。

### 操作步骤 {#configuration-procedure}

- 按架构、板级和系统顺序解析模块与补丁，再逐一在临时索引验证。

### 开发经验 {#configuration-findings}

- Pin the Boot 140 dependencies and compare five patched trees using separate Git indexes. Linux host runs also check equal-block conversion against both O80 frame shapes.

### 完成条件 {#configuration-completion}

- 全部源码入口存在，固定补丁顺序产生相同的源码树。

### 当前范围 {#configuration-limits}

- 内核与独立固件卷分开构建，未预链接扩展，未启动设备。

### 下一步 {#configuration-next_action}

- 核对匹配的扩展及根卷输入，并单独验证完整板级固件。

### 证据 {#configuration-evidence}

- `source`: [确认 5 个组件取自预期源码。处理器使用玄戒实现，子模块提交与组件目录默认值有差异。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/tools/integration.py)

## 固件与启动 {#firmware}

`implemented`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- Mu-XringO1 的 jinghuPkg、DarwinBoot 和 EDK II 头文件。

### 配置 {#firmware-configuration}

- 诊断程序只用控制台、固件协议、内存描述符与计数器信息。

### 操作步骤 {#firmware-procedure}

- 模拟固件服务，检查视频参数、内存表和设备树配置表，对比内存盘与文件系统两种交接路径。用 tools.firmware\_events 回放优先级变化和退出重试。

### 开发经验 {#firmware-findings}

- 原版 Mu 队列与定时器通过五组场景。DarwinBoot 与 Mu 退出重试共九组，含连续标识过期后第三次取表失败，以及第二次退出返回设备错误。仅在主机回放。

### 完成条件 {#firmware-completion}

- 在目标机取得有效内存表、屏幕参数和可复现的内核入口日志。

### 当前范围 {#firmware-limits}

- 已编译的诊断程序尚未在目标机执行。

### 下一步 {#firmware-next_action}

- 先确认实际固件能否提供只读文件卷和日志出口，再另行决定是否开展实机验证。

### 证据 {#firmware-evidence}

- `source`: [Ultra 固件提供设备树表。仍需对接启动载荷的交接方式。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/firmware/probe.c)

## CPU 与中断 {#cpu}

`implemented`

组件: `ArmCpu`, `ArmDTPlatform`.

### 硬件与依赖 {#cpu-inputs}

- 原厂 O80 的十个 CPU 标识、中断控制器和通用计时器。

### 配置 {#cpu-configuration}

- 保留统一处理器调度，暂不对不同性能的核心分组。

### 操作步骤 {#cpu-procedure}

- 将补丁后的核心查找和计时换算函数单独编译，输入十个核心的硬件编号。

### 开发经验 {#cpu-findings}

- 静态链接仍要求弱引用的休眠回调。此板禁用休眠，仅在受哈希约束的构建副本中移除回调注册，保持其他核心的启动逻辑。

### 完成条件 {#cpu-completion}

- 核对实机计数器频率、十核启动、中断和定时精度。

### 当前范围 {#cpu-limits}

- 当前频率为同型号芯片参考值，未验证大小核调度。

### 下一步 {#cpu-next_action}

- 先核对计数器，再分开记录首核和其余九核的启动情况。

### 证据 {#cpu-evidence}

- `source`: [16 个处理器槽位足够。38.4 MHz 到 24 MHz 的换算比为 5/8。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/tools/kernel_logic.py)

## 内存与 DMA {#memory}

`implemented`

### 硬件与依赖 {#memory-inputs}

- 同版出厂设备树、社区固件内存源码及安卓实机记录。

### 配置 {#memory-configuration}

- 离线内存样本取 3584 MiB，内部测试窗口取 3072 MiB。

### 操作步骤 {#memory-procedure}

- 检查 26 个固定保留区、边界、固件内存段与对齐规则。另用 tools.interop 比较同一份合成输入在 Mu、本地解析器和 O80Capacity 中的结果。

### 开发经验 {#memory-findings}

- The 174-patch and 185-patch kernels produce the same initial pmap file. An optional scoped delta reproduces the public O80 pmap bytes without changing the configured memory aperture.

### 完成条件 {#memory-completion}

- 在启动环境复核实际可分配内存与全部保留区。

### 当前范围 {#memory-limits}

- 样本地址不会限制 DarwinBoot 真实分配，不能据此规划分区。

### 下一步 {#memory-next_action}

- 读取启动时的内存描述符和最终设备树，结合实际内核偏移复查。

### 证据 {#memory-evidence}

- `source`: [Mu 原版解析器回放静态 O80 得到 8 GiB。12 GiB 为目标规格，运行时保留区仍未知。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/tools/ram.py)

## 存储与根卷 {#storage}

`planned`

### 硬件与依赖 {#storage-inputs}

- O80 闪存控制器描述与本机槽位记录。

### 配置 {#storage-configuration}

- 设备树保持 UFS 关闭，不设置分区起止、卷位置或写入目标。

### 操作步骤 {#storage-procedure}

- 用 python -m tools.storage 核对控制器查找、服务挂接和块请求。在合成控制器上运行原版启动、传输、停止与资源释放方法。

### 开发经验 {#storage-findings}

- Replay the unchanged Boot 140 partition test from synthetic inputs. Check selection, backup header, ESP identification and 245 read-only translations independently without assuming any device layout.

### 完成条件 {#storage-completion}

- 确认当前划分、恢复路径和只读系统卷挂载。

### 当前范围 {#storage-limits}

- 未获得分区边界，也没有进行实机存储操作。

### 下一步 {#storage-next_action}

- 验证只读类初始化、提供服务的节点与挂接失败清理。控制器交接和只读介质发布仍待核实。

### 证据 {#storage-evidence}

- `source`: [记录时 B 槽正在使用。分区别名不能给出扇区范围。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/dts/jinghu.dts)

## 显示 {#display}

`implemented`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- 四份 O80 命令模式面板描述和 Ultra 固件的图形输出服务。

### 配置 {#display-configuration}

- 保留固件图形参数验证，尚未安装内核刷新后端。

### 操作步骤 {#display-procedure}

- 模拟固件刷新和退出回调。用 tools.frame\_stage 对照两种方向的整帧结果，用 tools.interop 核对局部复制，用 tools.display\_swap 回放完成和取消。

### 开发经验 {#display-findings}

- Follow GPU submission in both directions through the original sheng LegacyDisplayProbe and keep the board group out of the native kernel until its imports and lifecycle are resolved.

### 完成条件 {#display-completion}

- 退出启动服务后连续帧可刷新，退出前后画面方向与行跨度一致。

### 当前范围 {#display-limits}

- 未测目标机面板修订版、实际刷新率或亮度。

### 下一步 {#display-next_action}

- 补齐匹配的显示接口与工作队列，验证真实完成通知和面板持续刷新。映射失败时另行验证客户端清理。

### 证据 {#display-evidence}

- `source`: [固件退出时取消约 30 Hz 的刷新定时器。正确取得帧缓冲地址也可能只显示静态画面。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/tests/gop_test.c)

## 输入 {#input}

`implemented`

### 硬件与依赖 {#input-inputs}

- O80 汇顶 7997F 文件、安卓触控范围、SPI9 公共代码。

### 配置 {#input-configuration}

- 区分坐标模式和原始数据模式。未知模式禁止读取，配置保持只读。

### 操作步骤 {#input-procedure}

- 核对文件头，模拟两次读取、切换帧、手指和笔数据。将同一合成矩阵交给两个解码器，逐帧比较触点集合。

### 开发经验 {#input-findings}

- Explicit TLV mode checks the header, whole frame, subrecord bounds and matrix plausibility. Rejected and pen-only frames keep the last output and calibration unchanged. Fixed-offset packets retain their own API.

### 完成条件 {#input-completion}

- 验证实际芯片信息和输入模式，确认按下、移动、抬起及手写笔事件。

### 当前范围 {#input-limits}

- 没有实机数据帧，未把原始感应数据转换为触点，未接入输入服务。

### 下一步 {#input-next_action}

- 先获得协议版本和经确认的样本，再做系统输入接口。

### 证据 {#input-evidence}

- `source`: [两个配置编号均不同于旧驱动常量。旧驱动对固件总线字段的解释也与设备树冲突。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/drivers/Goodix/jh_info.c)

## GPU {#gpu}

`planned`

### 硬件与依赖 {#gpu-inputs}

- Mali G925、同版本厂商固件和 XringMaliCsf 测试。

### 配置 {#gpu-configuration}

- 图形固件只供电脑上的数据解析测试。

### 操作步骤 {#gpu-procedure}

- 比对 7S Pro 哈希，检查固件段和模拟映射。

### 开发经验 {#gpu-findings}

- 同版 Mali 固件回放仍解析到 9 段，模拟映射 240 页，使用 10 张页表。测试不占用真实设备内存。

### 完成条件 {#gpu-completion}

- 真实队列执行、共享图面、Metal 渲染和桌面合成通过。

### 当前范围 {#gpu-limits}

- 没有实机命令提交记录，用户态图形插件尚未移植。

### 下一步 {#gpu-next_action}

- 核对 macOS 图形接口和内核内存共享要求。

### 证据 {#gpu-evidence}

- `source`: [解析到 9 段，模拟映射 240 页，使用 10 张页表。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/fixtures/firmware.json)

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- MT6639 的两份无线文件和蓝牙文件。

### 配置 {#network-configuration}

- 只使用模拟总线，禁止用另一型号的射频校准参数推断当前设备。

### 操作步骤 {#network-procedure}

- 运行 Wi-Fi 固件分段解析和蓝牙传输模拟。

### 开发经验 {#network-findings}

- 三份固件文件与 7S Pro 清单一致。本次完整回放通过 MT6639 主机测试和 49 项蓝牙自检，未验证实机校准与供电。

### 完成条件 {#network-completion}

- 完成真实枚举、联网、蓝牙配对、断开和恢复。

### 当前范围 {#network-limits}

- 测试不包含射频发射或真实连接。

### 下一步 {#network-next_action}

- 核对供电顺序、芯片复位、校准来源和系统网络接口。

### 证据 {#network-evidence}

- `source`: [三份固件文件都与 7S Pro 清单一致。校准与供电仍属板级工作。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/tools/native.py)

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- Ultra 音频路由以及板级扬声器和功放型号。

### 配置 {#audio-configuration}

- 首阶段不选音频组件，保持无音频输出。

### 操作步骤 {#audio-procedure}

- 比较公开设备树与 7S Pro 功放实现。

### 开发经验 {#audio-findings}

- 两者的功放描述存在差异，兼容标识不足以推断焊接型号。

### 完成条件 {#audio-completion}

- 确认各通道、保护参数及音量限制后逐一验证。

### 当前范围 {#audio-limits}

- 未确认实际功放和电路。

### 下一步 {#audio-next_action}

- 先核对物料、路由与校准数据。

### 证据 {#audio-evidence}

- `source`: [两者的功放描述存在差异，兼容标识不足以推断焊接型号。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/target.toml)

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- 玄戒公共电源、电池和低电量保护逻辑。

### 配置 {#power-configuration}

- 保持原有固件策略，未设置频率、电压、充电或休眠。

### 操作步骤 {#power-procedure}

- 只在电脑运行电量与保护状态测试。

### 开发经验 {#power-findings}

- 公共层的电池、低电量和电源管理芯片程序通过主机复测。板级热保护缺少实测。

### 完成条件 {#power-completion}

- 温度、电压和电量可信，过温和低电量时行为符合目标板保护策略。

### 当前范围 {#power-limits}

- 没有平板功耗、续航或睡眠验证。

### 下一步 {#power-next_action}

- 先核对传感器映射和只读读数。

### 证据 {#power-evidence}

- `source`: [公共层可以测试边界条件，板级热保护缺少实测。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/tools/native.py)

## 镜像组装 {#packaging}

`planned`

### 硬件与依赖 {#packaging-inputs}

- 苹果系统配置、合法取得的系统输入、可用工具链和固件交接。

### 配置 {#packaging-configuration}

- 开启示例板限制，只输出源码和验证结果。

### 操作步骤 {#packaging-procedure}

- 检查上游拒绝生产构建。原厂包只按需读取，镜像与专有文件不随源码分发。

### 开发经验 {#packaging-findings}

- 板级归档仍仅用于隔离的链接诊断，内存测试包只含合成源码、清单和许可。没有发布镜像或内核。

### 完成条件 {#packaging-completion}

- 完成原生内核链接、启动载荷与独立的恢复验证后再评估实机。

### 当前范围 {#packaging-limits}

- 没有可启动的镜像。

### 下一步 {#packaging-next_action}

- 准备对应工具链与系统输入，再复核驱动链接和系统卷匹配。

### 证据 {#packaging-evidence}

- `source`: [可重复生成离线硬件描述与局部目标文件。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/board.toml)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- 本地引用源码、模拟服务、编译器与固定测试样本。

### 配置 {#diagnostics-configuration}

- 默认离线。完整模式额外核对同版本原厂包并交叉编译。

### 操作步骤 {#diagnostics-procedure}

- 重新编译测试程序，回读设备树并检查错误输入。

### 开发经验 {#diagnostics-findings}

- The optional 175-patch ARM64e build includes the checked full-frame decoder. A separate display and touch group resolves the GPU offer and completion paths by name only. No device boot was tested.

### 完成条件 {#diagnostics-completion}

- 在新目录重复执行并得到一致的结果。

### 当前范围 {#diagnostics-limits}

- 没有设备启动串口或内核运行日志。

### 下一步 {#diagnostics-next_action}

- 保留报告供后续实机结果对照。

### 证据 {#diagnostics-evidence}

- `source`: [验证报告明确区分主机测试和实机结果。](https://github.com/yanghoalin/UniXNU-jinghu/blob/4ecd86095915fcfc9445c840c02e4a28b57da5c4/check.py)

</div>
