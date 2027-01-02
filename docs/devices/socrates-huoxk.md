# Xiaomi Redmi K60 Pro \(huoxk\)

[huoxk/UniXNU-socrates](https://github.com/huoxk/UniXNU-socrates)

<div v-pre>

Redmi K60 Pro 的 iOS 27.0.1、16 KiB 设备仓库整理基线。

Source record: [porting.toml](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/porting.toml), `f6c260d9686e8d12808d874bb4664f2c8a89cd2b`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [cellular](#cellular) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `AdrenoFirmware`, `AdrenoPM4`, `ArmSmmu4K`, `Sm8550Platform`, `VirtioMmioBlock`.

### Hardware and dependencies {#configuration-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#configuration-configuration}

- board.toml

### Procedure {#configuration-procedure}

- 配置本地依赖后运行 python3 -B scripts/check-socrates-config.py。

### Development findings {#configuration-findings}

- 24A446 的 CoreMotion 配置表共 22 项，预检核对 E16KY 实机镜像中对应的 1788 字节和生成的 ADT。
- 只保留 Socrates iOS 24A446 目标。共享配置按 arm64e、SM8550、iOS 顺序加载。
- Socrates 设备配置已解析为 iOS 27.0.1（24A446）、arm64e、16 KiB。
- 板级补丁序列包含 socrates-mach-clock.patch。E16IA 的设备树和计数器均为 19.2 MHz，Mach 使用 5/4 比例，timebase-hz=19200000 可保留原时基。
- E16IR 启用 als=2，在时钟补丁之后应用 socrates-brightness-ready.patch。预检核对光感启动参数与 FastRPC 保留区。Git 排除本机缓存和生成的传感器头文件。

### Completion criteria {#configuration-completion}

- 核对正式依赖固定版本。

### Current limits {#configuration-limits}

- 本仓库整理后尚未重新构建或实测。

### Next action {#configuration-next_action}

- 核对正式依赖固定版本。

### Evidence {#configuration-evidence}

- `source`: [Socrates 设备配置已解析为 iOS 27.0.1（24A446）、arm64e、16 KiB。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`, `ShengPreflight`, `XnuPrelink`.

### Hardware and dependencies {#firmware-inputs}

- Redmi K60 Pro（socrates）板级配置。
- 已发布的 huoxk/uefi-socrates 固件源码和该仓库 local-inputs.sha256 所列的本地构建输入。

### Configuration {#firmware-configuration}

- proprietary-files.txt
- UEFI 源码提交 f4c67d3fe15f61e00888e546769baff7b56d90a3，通过 --uefi 或 UNIXNU\_UEFI 指定。

### Procedure {#firmware-procedure}

- 配置本地依赖后运行 python3 -B scripts/check-socrates-config.py。

### Development findings {#firmware-findings}

- 固件预检核对 Socrates DSC、配置和 ABL DTB 的 SHA-256，不再引用平板 DTB。没有下载源时只核对本地输入。缺少本机 VPU 文件与哈希，暂停平板视频固件打包。
- 保留板级固件取材清单。

### Completion criteria {#firmware-completion}

- 核对 Socrates UEFI 来源和正式固件输入。

### Current limits {#firmware-limits}

- 本仓库整理后尚未重新构建或实测。

### Next action {#firmware-next_action}

- 核对 Socrates UEFI 来源和正式固件输入。

### Evidence {#firmware-evidence}

- `source`: [保留板级固件取材清单。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/proprietary-files.txt)
- `source`: [发布的 Socrates 板级 DSC、FDF、内存映射与固件配置。配套 DTB 校验通过，完整固件构建和实机复测待完成。](https://github.com/huoxk/uefi-socrates/tree/f4c67d3fe15f61e00888e546769baff7b56d90a3)

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#cpu-configuration}

- configs/socrates\_ios27\_defconfig

### Procedure {#cpu-procedure}

- 按仓库 README 整理板级输入。

### Development findings {#cpu-findings}

- 保留本地 Socrates CPU 配置。

### Completion criteria {#cpu-completion}

- 按原机 CPU 拓扑复核启动参数。

### Current limits {#cpu-limits}

- 本仓库整理后尚未重新构建或实测。

### Next action {#cpu-next_action}

- 按原机 CPU 拓扑复核启动参数。

### Evidence {#cpu-evidence}

- `source`: [保留本地 Socrates CPU 配置。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/configs/socrates_ios27_defconfig)

## Memory and DMA {#memory}

`planned`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#memory-configuration}

- dts/socrates.dts

### Procedure {#memory-procedure}

- 按仓库 README 整理板级输入。

### Development findings {#memory-findings}

- XNU 从 Socrates DTS 生成 ADT，保留启动帧缓冲和五个基带区域。
- 保留板级设备树及内存描述。

### Completion criteria {#memory-completion}

- 核对保留区及 DMA 输入。

### Current limits {#memory-limits}

- 本仓库整理后尚未重新构建或实测。

### Next action {#memory-next_action}

- 核对保留区及 DMA 输入。

### Evidence {#memory-evidence}

- `source`: [保留板级设备树及内存描述。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/dts/socrates.dts)

## Storage and root {#storage}

`implemented`

Components: `AppleKeyStoreState`, `RamBlock`, `ShengUfs`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#storage-configuration}

- ShengUfs 固定于 d9cdb02ce0f9a601224612cbbc791dc71c101801。标准配置省略 ufs-rp=1。

### Procedure {#storage-procedure}

- 由正常打包入口执行 prepare-socrates-ufs.py storage，在隔离源码上应用补丁并生成 UFS 存储归档。

### Development findings {#storage-findings}

- 对比 9622694，E16KY 在 board.toml 中仅新增一项姿态融合修正，存储启动参数、UFS 补丁和分区配置均不变。
- source-drivers 单独缓存运动 HID 副本，storage 仍只处理原 ShengUfs 补丁。两者的 UFS 版本与补丁相同。
- 设备补丁同时用于存储归档和驱动编译检查，子模块保留上游内容。补丁包含 SMMU 接管修复和可选的并行读取。
- 亮度选择与自动模式保存在已有的 UFS 日志快照中。重启时从上次运行的有效槽位恢复，不增加分区或改变并行读取设置。

### Completion criteria {#storage-completion}

- 实机核对启动与 UFS 读写，再单独测试并行读取。

### Current limits {#storage-limits}

- 并行读取尚未实机测试，默认关闭。

### Next action {#storage-next_action}

- 在专项测试中对比同一镜像的读取耗时、UFS 超时和 rp= 计数。

### Evidence {#storage-evidence}

- `source`: [固定基线上的六个补丁文件与日常版驱动源码一致。主机模型测试通过，存储归档和驱动编译检查均使用同一份补丁后源码。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/patches/ShengUfs/socrates.patch)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- socrates M11 OLED，OS3.0.304.0.WMKCNXM 传感器配置与本机 persist 校准。

### Configuration {#display-configuration}

- backlight=1，als=2，log=1，vsync=120。手动调节 DBV 40 至 2047。保留灵动岛上移 8.83 pt、状态栏边距 18 pt 和键盘通知节流。

### Procedure {#display-procedure}

- 按 BUILDING.md 采集并验证传感器缓存，构建两个界面库，接入附加包与内核。

### Development findings {#display-findings}

- E16M6 实机确认键盘地球键位置恢复正常。1440×3200 内屏在显示服务启动前发布 526 ppi 的 dot-pitch，Spotlight 读到 6.90 pt/mm，地球键中心距左边缘约 48.6 pt。
- E16LT 实机确认 SocratesUI.m 关闭 SpringBoard Classic Mode 消除第三方应用上下 36 px 黑边，仅对 SBFluidSwitcherViewController 与 SBSwitcherModifier 钳制 24 pt 过渡圆角以消除动画结束跳变并保持灵动岛胶囊形状，并覆盖状态栏全部非展开区域与即时更新回调。
- E16KZ 实机确认前后光感独立响应。前光 144 lux、后光 3235 lux 时，融合后的短时照度为 338 lux，背光从 629 调至 793。后光无效时仅用前光，补偿上限为前光的两倍加 50 lux。
- E16KY 亮屏时磁力计按 50 Hz 请求采样，新样本到达后通知 HID。
- 亮屏时通过 SocMotionHIDJU 观察三路 HID 状态。加速度计和陀螺仪在新样本到达时通知 HID，原有旋转和通话距离判断仍使用 SSC 样本。
- 工作区实机已验证 M11 OLED 背光、120 Hz、灵动岛位置和键盘输入。环境光可驱动调光，E16IR 切换自动亮度后可以手动调节。
- E16IR 通过 QRTR、TFTP 和 FastRPC 加载本机光感注册表。主机测试覆盖开关切换、滑块回跳、息屏恢复、环境光防抖和传感器服务发布。
- E16JD 实机确认屏幕旋转，E16JF 实机确认听筒通话遮挡熄屏、移开亮屏。SpringBoard 读取 SocAccelerometer 和 SocCallProximity。免提和蓝牙仅验证主机判断逻辑。
- E16JO 测试镜像在 SSC 确认 pickup 订阅后停止熄屏连续加速度采样。三次拿起均在 DSP 事件后通过姿态判断，静置时采样计数保持不变。当时开关同步返回 0xe00002e2。
- E16JQ-L10n 实机确认显示与亮度页面有抬起唤醒开关，中文显示恢复。关闭后的底层订阅、重启保持和待机功耗尚未实测。
- SocratesUI.m 增加 InCallService 加载分支与 CallRoute.inc 切换听筒/免提，Proximity.h 联动免提状态避免遮挡误熄屏，ShengQrtr.c 为 ADSP 注册 QMI\_SERVREG\_NOTIF 0x42:b401。
- 关闭自动亮度后，backboardd 缓存已提交的手动背光值。工作区实机重启后 SocBootBrightness 来源为 2，保存值与实际值均为 790。SocDualLight 分别记录前置、后置及融合照度。
- 实机验证：M11Panel.h 增加最多 9 ms 的 120 Hz DSI0 空闲窗口短轮询（50 us 步进）与 3 ms 非同频重试（writes 命中率由 12% 恢复至 875 次零错误）；Brightness.h/Driver.inc 将自动与大跨度手动调光改为 8 ms 步进的人眼感知 Gamma 2.0 曲线，并修复开机 bootAutoOff 持久化（关闭自动亮度后 enabled=0 彻底生效）。

### Completion criteria {#display-completion}

- 主机检查亮度映射、自动调光、滑块回跳及息屏恢复。

### Current limits {#display-limits}

- 仓库整合版尚未完整构建或刷机。冷启动首次打开应用瞬间变亮的问题尚未确认解决。

### Next action {#display-next_action}

- 从本仓库干净构建并复测开关、滑块、满亮度重启与应用首次启动。

### Evidence {#display-evidence}

- `source`: [保存 M11 OLED 背光驱动、最低亮度下限与唤醒重同步逻辑，配套 UniXNUBacklight.dylib 挂载与 CoreBrightness 息屏防置零补丁。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/package/AppleARMBacklight.cpp)

## Input {#input}

`implemented`

Components: `QcomGeniSpi`, `ShengHidInput`, `ShengNovatekTouch`.

### Hardware and dependencies {#input-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#input-configuration}

- package/GoodixTouchProbe.cpp
- ShengHidInput 57ad33add7ec79c129c0c657307e009c2f09ff3a，D94AP 24A446。

### Procedure {#input-procedure}

- 按 BUILDING.md 提取本机传感器注册表，运行 python3 -B scripts/check-qsh-als-host.py，再对比实机三轴数据与姿态。

### Development findings {#input-findings}

- E16KW 增加平放静止时的三轴陀螺仪零偏补偿。E16KY 限制九轴融合对 Z 轴零偏的更新，实机对照另一部手机确认指南针静止漂移已修复。
- E16KV 实机确认冷启动系统指南针出现原生校准引导。只为系统指南针的北向会话自动打开引导，已启用引导的其他北向会话也可提前请求校准。
- E16KC 使用 HID 传感器页 0x20 和 CoreMotion 配置 34，实机测到加速度、角速度、磁场与融合姿态四路回调持续更新。加速度在 HID 输出转换符号，抬起唤醒沿用 SSC 原始方向。
- Goodix 使用 sheng-touch=4。共享构建仍读取 Novatek 输入，文件移至本地固件缓存。
- E16IA 记录单指按下和松开的时间，只在 IOA2 已有非零触感请求时区分轻触与长按。触控上报保持不变，多指操作不触发增强。
- Goodix 上电时对共享 TCS2 加锁，并记录供电进度供传感器启动判断。可选边缘手势补丁仅扩展竖屏左侧 60% 顶部 108 像素的起点判定，不改变触点坐标。

### Completion criteria {#input-completion}

- 核对触控和按键回归，检查三路 HID 数据及 CoreMotion 姿态回调。

### Current limits {#input-limits}

- 重启后按需重新校准。此次实测未量化航向误差或弹窗等待时间，发布配置尚未完整刷机复测。

### Next action {#input-next_action}

- 完整构建后复测冷启动引导、转动响应和普通姿态切换。

### Evidence {#input-evidence}

- `source`: [Goodix 在更新触点数前记录单指持续时间，单独触摸不启动马达。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/package/GoodixTouchProbe.cpp)
- `source`: [原版及已应用边缘手势补丁的 HID 源码均通过 arm64e 对象编译、触摸和电源键主机测试。用 475 帧历史样本回放检查三种姿势和九轴数据转换。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/patches/ShengHidInput/socrates.patch)

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `NativeMetal`.

### Hardware and dependencies {#gpu-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#gpu-configuration}

- scripts/build-adreno740-kits.py
- development/performance/README.md

### Procedure {#gpu-procedure}

- 在 development/performance 目录运行宿主机单元测试，并在实机上通过 read-perf.py 验证 GPU DCVS、VBlank、WALT、L3、DDR/LLCC BCM 投票与 SMEM 603 SHUB 频表。

### Development findings {#gpu-findings}

- 保留日常版 socrates-canvas=1、dpu-scanout=0 和 dpu-ubwc=2。参数不代表硬件直出已经启用。
- 保存本机 GPU 构建配置改动。
- GPU 内存池避开从 0xd0000000 起的 0x70000 字节，和 ADT 的音频、显示及 FastRPC 预留范围一致。
- 已移植 UniXNU-fuxi 的 GPU DCVS（msm\_devfreq\_active + simple\_ondemand + IFPC 轻负载恢复 + gmuHealthy）、INTF1 TEAR RD\_PTR VBlank 截止提频、CoreAnimation 应用帧主线程直跑超大核（WORK\_INTERVAL\_TYPE\_CA\_CLIENT = 0x3 &lt;&lt; 28）、L3 随超大核同步抬频、SM8550 LLCC 5 MB CPU 切片（error=0, banks=4, slice 1 active）、以及 DDR/LLCC 独立 BCM 投票与 AOP/QMP/GCC 0xf7/SMEM 603（0x1a8）实频回读。

### Completion criteria {#gpu-completion}

- 将 development/performance 的增量片段整理接入正式自动打包流程，并核对 NativeMetal 与显示版本。

### Current limits {#gpu-limits}

- GCC 0xf7 测点为 MEMNOC/SHUB 互连时钟，AOP 未分类记录无独立 LLCC 阵列驻留计数；正式自动打包集成尚未完成。

### Next action {#gpu-next_action}

- 将 development/performance 片段合入正式打包流程并核对 NativeMetal 与显示版本。

### Evidence {#gpu-evidence}

- `source`: [保存本机 GPU 构建配置改动。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/scripts/build-adreno740-kits.py)
- `source`: [实机验证 DDR 驻留（1555–4224 MHz）、GCC 0xf7（466.5–1066 MHz）与 SMEM 603 SHUB 频表 100% 命中、LLCC slice 1（5120 KB, 4 banks）激活、CA\_CLIENT 帧首帧直上 X3、L3 快速抬频与 GPU 空闲唤醒提频均正常工作；宿主机单元测试全部通过。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/development/performance/README.md)

## Network {#network}

`planned`

Components: `Ath12kWifi`, `QcaBluetooth`, `QcomDwc3`.

### Hardware and dependencies {#network-inputs}

- Redmi K60 Pro（socrates）WCN7850 Wi-Fi 7 电源轨与 PCIe0 PHY 配置（对照 live.dtb 与 WoA-socrates）。

### Configuration {#network-configuration}

- wifi=5 wifi-aj=0，PMIC reg 0x45=3，kRails 电压（smpg5=1000/smpg2=980/smpg4=1350/smpg6=1900 mV）及 PCIe0 PHY 电源轨（ldoe1=880/ldoe3=1200/ldof3=912 mV）。

### Procedure {#network-procedure}

- 按仓库 README 整理板级输入，保留 WCN7850 电源轨与 PCIe0 PHY 适配。

### Development findings {#network-findings}

- 对比 9622694，E16KY 的指南针修复未改动 USB、Wi-Fi、蓝牙启动参数或驱动选择。
- USB 编译和源码哈希记录统一使用 package/QcomDwc3.cpp。复用 ABL 留下的 SID 0x40 映射并选择 USB 2.0 UTMI。共享子模块提供 PHY 和 UCSI 头文件，构建记录跟随实际的 iPhone USB ABI 文件。
- 日常开发版已确认蓝牙可用。蓝牙检查使用 Socrates 设备树和独立的旧版种子记录。Wi-Fi 事件测试使用主仓库共享补丁。
- 工作区实机已可正常开启 Wi-Fi 并扫描到周围网络；本仓库整理后尚未重新构建验证关联与吞吐。
- E16OC/E16OE/E16OF 实机验证：QcomDwc3.cpp 启动时由 /chosen/chip-id 与 unique-chip-id 动态生成 24 位十六进制 UDID 写入 IOPlatformSerialNumber 与 serialNumber，修复 Mac usbmuxd 信任配对 EINVAL；QcomUcsi.h 与 qcom\_dwc3\_vbus\(\)/cableChanged\(\) 修复单次 UCSI 命令超时锁死及小米墙充 ↔ Mac 电脑热插拔重枚举恢复。
- 光感接入复用板级构建脚本。对比 41ffe3a，USB、Wi-Fi 和蓝牙的启动参数、驱动选择和版本均保持不变。
- 为 Apple80211 查询 106 返回有符号 RSSI 范围与 -80 dBm 门限，避免开机自动加入已知网络时误判信号过低。
- WifiNet.cpp 增加熄屏期间 30 秒 Wi-Fi 扫描节流（native\_legacy\_panel\_off 非零时延后返回缓存扫描结果，避免每 5 秒射频扫描耗电）。

### Completion criteria {#network-completion}

- 从本仓库干净构建并分别验证 Wi-Fi 连接与蓝牙。

### Current limits {#network-limits}

- 本仓库整理后尚未重新构建或实测。

### Next action {#network-next_action}

- 完整构建后核对 USB 源码哈希，实机验证 Mac 首次识别和拔插重连。分别验证 Wi-Fi 连接与蓝牙。

### Evidence {#network-evidence}

- `source`: [USB 编译步骤仅选择板级源码，缺少源码或共享头文件时停止。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/scripts/build-gop-legacy-display-27.py)
- `source`: [保留 WCN7850 PMIC、电源轨电压与 PCIe0 PHY 电源轨适配。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/package/WifiProbe.cpp)

## Audio {#audio}

`implemented`

Components: `NativeIOA2Audio`.

### Hardware and dependencies {#audio-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#audio-configuration}

- development/e16g/README.md
- BUILDING.md

### Procedure {#audio-procedure}

- 设置 UNIXNU\_ROOT 后运行 python3 -B development/haptics/test\_clock.py 和 python3 -B package/tests/socrates\_haptics\_host.py。
- 实机长按主屏幕图标、切换设置开关，核对持久日志的启动、停止、触感回读与故障计数。

### Development findings {#audio-findings}

- AudioProbe 启动参数对齐为 audio=1 和 adsp-fw=modem:。早期版本仅在关机菜单有明显触感。
- E16G 历史实机已确认播放与录音。整理后的标准打包尚未验证。
- E16AI 实机通过 USB 读到四个 NativeIOA2Device，各有一个客户端，未发现 /product/haptics 或 AHSFirmwareReadyNotifier。E16AJ 在 iOS 27 设备树增加触感能力，并在 PM8550B 探测和 Actuator 注册成功后发布就绪通知。E16AJ 实机已读到两者及 79 个非零包络、14 次启动、14 次停止，写入错误为零，用户未感觉到振动。
- E16AK 单独在日常版 16K 配方中启用开机双脉冲，保持 1400 mV、5714 µs，选用 SPMI 输入并启用自动谐振、闭环制动。短触感保持 20 ms，取消立即停止，末次采样后 30 ms 超时。主机模拟及 518/518 打包检查通过。
- E16MG 起 AdspProbe 同步驱动 MPSS/IPA 基带轮询，BootLog 记录基带与 IPA 遥测。
- E16IA 基于 E16NY 的 16 KiB 开发镜像。触感驱动按硬件配置换算 1400 mV 上限，保留 5714 µs 周期，短脉冲保持 40 ms。仅在停止状态清除单独的 AUTO\_RES 锁存，启动识别最多进行 8 次只读尝试。
- E16IA 实机 244 秒内记录 164 次启动和 164 次停止。109 次轻触和 11 次长按的驱动码共回读匹配 120 次，读写错误为零。实机硬件配置为 0x03，首次探测即成功。
- E16IA 开发工作区使用 UniXNU-sheng 7ef60815836d540da312697b89712956094d2a77、UniXNU 6a8a3639b16b2bae452034e3701b03d8d9a4b111、SM8550 common 69cbd21c3b1172c7f5263ac5720302331170791c 和 NativeIOA2Audio b96ef3d69b65cd8a63dbb682481dc4711539c235，含本地修改。移植前公开设备基线为 7fcb5833dc8fba6b7b93cda0fae2b276124d6d5d。
- MPSS 服务定位表新增 avs/audio 和 avtimer/avtimer。SocratesVoiceReach.h 提供 VCPM 双向语音图构建代码，双向通话出声与录音仍需单独验证。
- E16JF 的 AdspProbe 在 GLINK 轮询后处理传感器订阅。显示状态变化通过工作线程更新订阅，通话时保留距离事件。未改变通话音频路径。
- AdspProbe.cpp 增加 socrates\_ipcc\_sleep\_enter/should\_wake/leave/resume，在 S3 休眠期间屏蔽 LPASS/AOP 三个门铃，仅放行 Modem（client 2）唤醒 SPI 229。

### Completion criteria {#audio-completion}

- 正式构建后复测主屏长按、开关、播放与录音。

### Current limits {#audio-limits}

- 启动重试和配置 0x10 的增强路径在本轮仅经主机模拟验证。E16IA 的实测结果仅对应开发镜像。

### Next action {#audio-next_action}

- 标准构建后复测触感、播放和录音，并核对多次冷启动的探测计数。

### Evidence {#audio-evidence}

- `source`: [主机测试覆盖 5904 组 IOA2 环形缓冲区时序、90 组探测场景及故障保护。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/package/tests/socrates_haptics_host.py)
- `source`: [校验 Mach 时基换算、48 kHz 帧间隔、24 小时累计值和定时器取整与饱和。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/development/haptics/test_clock.py)
- `source`: [E16G 历史实机已确认播放与录音。整理后的标准打包尚未验证。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/development/e16g/README.md)

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#power-configuration}

- board.toml

### Procedure {#power-procedure}

- 按仓库 README 整理板级输入。

### Development findings {#power-findings}

- E16KY 沿用熄屏时的 10 Hz 磁力计配置和非唤醒投递策略，尚未测量功耗变化。
- E16KV 复用指南针现有会话，不增加后台传感器订阅，熄屏采样策略保持不变。
- 主机测试确认亮屏请求加速度 100 Hz、陀螺仪 200 Hz、磁力计 10 Hz。熄屏后停止陀螺仪和磁力计，抬起检测需要加速度时请求 10 Hz。功耗尚未量测。
- 配置启用 adsp=2、battery=1 和 backlight=1。
- 保留已有板级配置，电源适配结果待重新归档。
- E16OD/E16OE 实机验证：ShengBattery.cpp 将默认 USB SDP 输入限流提升至 1500 mA（支持 Mac Type-C 6 W 边连边充），并在 socrates 上回退至 ADSP 真实电池温度与 JEITA 保护（解除 sheng ADC5 虚拟温度误锁 300 mA，MiPPS 墙充实测 35 W+ 正常激活）。
- 自动亮度开启时，手动拖动后至少保持 30 秒，随后需环境光持续越过阈值。熄屏时停止面板调光，唤醒后优先恢复稳定亮度。
- 实机验证：ShengSleep.cpp 启用 iOS 27 S3 深度休眠（platform-sleep=1，副核 PSCI CPU\_OFF，CPU0 PSCI 0x40000004）并接入 AdspProbe IPCC 唤醒过滤，实测 entries=18 total\_ms=439925 last\_ms=74737 fail=0 sp=0。
- 实机验证：移植 UniXNU-fuxi 的 PMK8550 ADC5 10 通道板载热敏读取（socrates DTS pmk8550@0/vadc@9000 与 fuxi 通道完全一致：0x044、0x144..0x149、0x747、0x749、0x74d）与 xo-therm 78/80 C 迟滞温控策略，并将 BATT\_CHG\_CTRL\_LIM 从 OSThermalPressureLevel 解耦；实测 probe\_code=0、adc5\_ready=1、xo\_therm=38.01 C、skin\_mc=37.25 C、gpu\_tsens=58.50 C、mem\_tsens=59.70 C、pressure=0。
- 实机验证：ShengSleep.cpp iOS 27 休眠路径对齐 fuxi dpm\_suspend 顺序，启用 Wi-Fi 射频关闭 + MHI M3 挂起（wifi-sleep-off=2），并接入 FuxiMmRails 安全档显示电源轨降压（休眠时保持 disp\_cc\_pll0 325 MHz 锁定，仅将 mmcx.lvl 降至 Svs、mxc.lvl 降至 MinSvs，唤醒前在 WillPowerOn 恢复 Nominal，避免掉 Retention 引起花屏）；新增 FuxiMonotonicClock.c 导出 4 个 CTLFLAG\_KERN kern.monotonicclock\* sysctl（由常开 CNTVCT\_EL0 驱动），修复 S3 休眠期间锁屏时钟停走；ShengBattmgr.c 改为单电芯 1S 逻辑（优先 ADSP BATT\_CAPACITY、退化仅读 FG1），修复电量百分比减半问题；AdspProbe.cpp 记录 MPSS IPCC 唤醒信号分布。实测 entries=13 fail=0 mm\_rc=0 mm\_s=13 wifi\_m3=13 ipcc\_id=0x20000 ipcc\_s=11/0/0/0，单次连续睡眠达 133 s，电量 31%（1223/4266 mAh）一致。

### Completion criteria {#power-completion}

- 分别记录按键、电量和休眠实测。

### Current limits {#power-limits}

- 本仓库整理后尚未重新构建或实测。

### Next action {#power-next_action}

- 分别记录按键、电量和休眠实测。

### Evidence {#power-evidence}

- `source`: [保留已有板级配置，电源适配结果待重新归档。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/board.toml)
- `source`: [实机验证 PMK8550 ADC5 Gen3 探测成功（probe\_code=0，adc5\_ready=1），持续发布 xo\_therm、skin\_mc 及 xo-therm 78/80 C 迟滞温控等级。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/package/ThermalProbe.cpp)

## Image assembly {#packaging}

`implemented`

### Hardware and dependencies {#packaging-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#packaging-configuration}

- scripts/package.sh

### Procedure {#packaging-procedure}

- 配置本地依赖后运行 python3 -B scripts/check-socrates-config.py。

### Development findings {#packaging-findings}

- 采用主仓库的通用 package.sh，单一 iOS 目标通过 board.toml 选择。手动工作流只检查构建计划。
- 板级构建调用 extract-sensors.py 从本机缓存生成 266 项传感器输入，并编译 ShengFastRpc 与 ShengTftp。设置和控制中心还需要单独构建两个界面库。

### Completion criteria {#packaging-completion}

- 准备 Socrates 固件输入，再从干净检出构建。

### Current limits {#packaging-limits}

- 本仓库整理后尚未重新构建或实测。

### Next action {#packaging-next_action}

- 准备 Socrates 固件输入，再从干净检出构建。

### Evidence {#packaging-evidence}

- `source`: [采用主仓库的通用 package.sh，单一 iOS 目标通过 board.toml 选择。手动工作流只检查构建计划。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/scripts/package.sh)
- `source`: [手动预检使用 actions/checkout@v7 检出设备仓库，保留 persist-credentials: false。自托管 macOS 运行器通过 scripts/check-socrates-config.py 检查构建计划和设备树。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/.github/workflows/package.yml)

## Diagnostics {#diagnostics}

`implemented`

Components: `QcomIris`.

### Hardware and dependencies {#diagnostics-inputs}

- Redmi K60 Pro（socrates）板级配置。

### Configuration {#diagnostics-configuration}

- package/BootLog.c
- package/VideoToolboxProbe.cpp

### Procedure {#diagnostics-procedure}

- 按仓库 README 整理板级输入。

### Development findings {#diagnostics-findings}

- 移除继承的平板测试报告，设备日志留在 Git 之外。
- 保留持久日志和诊断源码。
- BootLog 新增 MPSS、TFTP、IPA RX/TX 与 CommCenter 基带桥接状态行。
- E16IA 的 \[haptics\] 增加探测次数、失败阶段、配置采样、轻触与长按计数，以及驱动码回读匹配次数。
- BootLog 增加 \[brightness\] 的手动亮度、自动模式与校验字段，并记录光感启动条件、传感器服务和 M11 刷新状态。
- E16JF 的 BootLog 增加 \[sensors\] prox1031 原始事件与各辅助传感器的启停、拒收和采样计数。可结合 SpringBoard 的 \[SocProx\] 区分距离变化和听筒路由判断。
- BootWatchdogPolicy.c 启用 wifi-aspm=1 native-ufs-ah8=15 armcpu-psci-idle=2 armcpu-edge=1 platform-sleep=1 并禁用崩溃循环守护进程 com.apple.aonsensed。
- 实机验证：同步 UniXNU-fuxi 的 QcomIris（9e49611c）、VideoToolboxProbe.cpp（为 AppleVideoToolboxParavirtualizationDriver 挂载 NativeSandboxGrantProcess = \* 并导出 native\_vt\_connect\_granted）与 fuxi-vt-kobj-grant.patch；Safari 网页视频连续出帧 451/452 帧零丢帧（avc1 HW decoder, dropped=0, cfq empty=0），WebKit.GPU 沙盒拒绝清零。

### Completion criteria {#diagnostics-completion}

- 核对新镜像的启动号和日志字段。

### Current limits {#diagnostics-limits}

- 本仓库整理后尚未重新构建或实测。

### Next action {#diagnostics-next_action}

- 核对新镜像的启动号和日志字段。

### Evidence {#diagnostics-evidence}

- `source`: [保留持久日志和诊断源码。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/package/BootLog.c)
- `source`: [实机验证 AppleVideoToolboxParavirtualizationDriver 挂载 NativeSandboxGrantProcess=\*，Safari 网页 H.264 硬解连续出帧零丢帧且 WebKit.GPU 沙盒拒绝为 0。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/package/VideoToolboxProbe.cpp)

## cellular {#cellular}

`implemented`

### Hardware and dependencies {#cellular-inputs}

- Socrates Snapdragon X70 / SM8550，iOS 27.0.1（24A446）。

### Configuration {#cellular-configuration}

- 保留原厂 MPSS、modem DTB、IPA、GSI 和 DSM 内存区域。开发版通过 mpss-start=4 启用基带与 IPA v5.5 数据面。

### Procedure {#cellular-procedure}

- 核对内存交接，接入 QcomSdx70Baseband，并分阶段验证 QMI、SIM、数据、IMS、短信和通话。

### Development findings {#cellular-findings}

- 预检核对基带相关的五个 no-map 节点，蜂窝实验代码保留在设备仓库。
- E16MG–E16NY 开发版已完成 MPSS/IPA v5.5 冷启动、只读 RMTFS/TFTP 服务、QcomSdx70Baseband CommCenter 桥接、双卡 5G/4G 注册与信号格显示，以及 4 字节 QMAPv1 IPA WAN 数据面（含 31 ms HOLB 定时器与持续无线电状态轮询），实测可通过蜂窝网络浏览网页与加载视频。
- 基带桥接接入 IMS DCM（QMI 0x302，双卡分别使用 QMAP mux 5 和 6），初始化两路 VOICE 状态。构建时 QcomImsBearer.inc 来自共享的 QcomSdx70Baseband 驱动。
- E16JF 通话版通过 VoiceLease.inc 只读查询通话授权，在系统未识别听筒时参考 DSP 阶段和免提标记。基础音频源码缺少所需通话接口，单独构建时不发布 SocCallProximity。
- 已接入 QMI\_SERVREG\_NOTIF、InCallService 免提路由（development/socrates-ui/CallRoute.inc）并修正 WCD9385 通话麦克风增益。SIM 1（460-01）在 5G NR（kRatNR）下实测通话同时上网（VoNR）与通话按键音（DTMF），基带上层日志确认 IMS supported=3（Voice+Sms）与 SMS over IMS is supported and set by baseband。
- 将 iOS 27 CommCenter NAS 0x0033 的 TLV 0xA5（0=4G，1=5G）安全转换为纯内存态 mode\_preference（0x0010/0x0054，强制 TLV 0x17=0 POWER\_CYCLE，不写 NV/EFS），实测 4G/自动 5G/启用 5G 正常切换、SIM 1 纯 4G 下同时通话与上网（VoLTE），并在真 VoLTE 时补齐 0x004e/0x004d TLV 0x19 的 CS\_PS 域与能力标志（含 bb\_nas\_forward\_state 路径）以恢复 4G 状态栏真实信号格。

### Completion criteria {#cellular-completion}

- 验证 SIM 2 的 IMS 注册与通话、SMS-over-IMS 收发。

### Current limits {#cellular-limits}

- SIM 2 的 new imsPref 为 None，VoWiFi/视频通话/紧急呼叫尚未验证；目前实机结果来自本地 16K 开发版构建。

### Next action {#cellular-next_action}

- 验证 SIM 2 的 IMS 承载与通话。

### Evidence {#cellular-evidence}

- `source`: [记录同板基带保留区和移动数据、通话的独立验收路径。](https://github.com/huoxk/UniXNU-socrates/blob/f6c260d9686e8d12808d874bb4664f2c8a89cd2b/development/baseband/README.md)

</div>
