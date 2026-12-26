# Xiaomi Redmi K60 Pro \(huoxk\)

[huoxk/UniXNU-socrates](https://github.com/huoxk/UniXNU-socrates)

<div v-pre>

Redmi K60 Pro 的 iOS 27.0.1、16 KiB 设备仓库整理基线。

源记录: [porting.toml](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/porting.toml), `41ffe3a85912cf803ecfa880144c2bab7cf5f681`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `planned` |
| [内存与 DMA](#memory) | `planned` |
| [存储与根卷](#storage) | `implemented` |
| [显示](#display) | `planned` |
| [输入](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [网络](#network) | `planned` |
| [音频](#audio) | `implemented` |
| [电源](#power) | `planned` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `planned` |
| [cellular](#cellular) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `AdrenoFirmware`, `AdrenoPM4`, `ArmSmmu4K`, `Sm8550Platform`, `VirtioMmioBlock`.

### 硬件与依赖 {#configuration-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#configuration-configuration}

- board.toml

### 操作步骤 {#configuration-procedure}

- 配置本地依赖后运行 python3 -B scripts/check-socrates-config.py。

### 开发经验 {#configuration-findings}

- 只保留 Socrates iOS 24A446 目标。共享配置按 arm64e、SM8550、iOS 顺序加载。
- Socrates 设备配置已解析为 iOS 27.0.1（24A446）、arm64e、16 KiB。
- 板级补丁序列最后应用 socrates-mach-clock.patch。E16IA 的设备树和计数器均为 19.2 MHz，Mach 使用 5/4 比例，timebase-hz=19200000 可保留原时基。

### 完成条件 {#configuration-completion}

- 核对正式依赖固定版本。

### 当前范围 {#configuration-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#configuration-next_action}

- 核对正式依赖固定版本。

### 证据 {#configuration-evidence}

- `source`: [Socrates 设备配置已解析为 iOS 27.0.1（24A446）、arm64e、16 KiB。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/board.toml)

## 固件与启动 {#firmware}

`implemented`

组件: `DarwinBoot`, `ShengPreflight`, `XnuPrelink`.

### 硬件与依赖 {#firmware-inputs}

- Redmi K60 Pro（socrates）板级配置。
- 已发布的 huoxk/uefi-socrates 固件源码和该仓库 local-inputs.sha256 所列的本地构建输入。

### 配置 {#firmware-configuration}

- proprietary-files.txt
- UEFI 源码提交 f4c67d3fe15f61e00888e546769baff7b56d90a3，通过 --uefi 或 UNIXNU\_UEFI 指定。

### 操作步骤 {#firmware-procedure}

- 配置本地依赖后运行 python3 -B scripts/check-socrates-config.py。

### 开发经验 {#firmware-findings}

- 固件预检核对 Socrates DSC、配置和 ABL DTB 的 SHA-256，不再引用平板 DTB。没有下载源时只核对本地输入。缺少本机 VPU 文件与哈希，暂停平板视频固件打包。
- 保留板级固件取材清单。

### 完成条件 {#firmware-completion}

- 核对 Socrates UEFI 来源和正式固件输入。

### 当前范围 {#firmware-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#firmware-next_action}

- 核对 Socrates UEFI 来源和正式固件输入。

### 证据 {#firmware-evidence}

- `source`: [保留板级固件取材清单。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/proprietary-files.txt)
- `source`: [发布的 Socrates 板级 DSC、FDF、内存映射与固件配置。配套 DTB 校验通过，完整固件构建和实机复测待完成。](https://github.com/huoxk/uefi-socrates/tree/f4c67d3fe15f61e00888e546769baff7b56d90a3)

## CPU 与中断 {#cpu}

`planned`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#cpu-configuration}

- configs/socrates\_ios27\_defconfig

### 操作步骤 {#cpu-procedure}

- 按仓库 README 整理板级输入。

### 开发经验 {#cpu-findings}

- 保留本地 Socrates CPU 配置。

### 完成条件 {#cpu-completion}

- 按原机 CPU 拓扑复核启动参数。

### 当前范围 {#cpu-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#cpu-next_action}

- 按原机 CPU 拓扑复核启动参数。

### 证据 {#cpu-evidence}

- `source`: [保留本地 Socrates CPU 配置。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/configs/socrates_ios27_defconfig)

## 内存与 DMA {#memory}

`planned`

组件: `ArmDTPlatform`.

### 硬件与依赖 {#memory-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#memory-configuration}

- dts/socrates.dts

### 操作步骤 {#memory-procedure}

- 按仓库 README 整理板级输入。

### 开发经验 {#memory-findings}

- XNU 从 Socrates DTS 生成 ADT，保留启动帧缓冲和五个基带区域。
- 保留板级设备树及内存描述。

### 完成条件 {#memory-completion}

- 核对保留区及 DMA 输入。

### 当前范围 {#memory-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#memory-next_action}

- 核对保留区及 DMA 输入。

### 证据 {#memory-evidence}

- `source`: [保留板级设备树及内存描述。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/dts/socrates.dts)

## 存储与根卷 {#storage}

`implemented`

组件: `AppleKeyStoreState`, `RamBlock`, `ShengUfs`, `VerifiedRoot`.

### 硬件与依赖 {#storage-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#storage-configuration}

- ShengUfs 固定于 d9cdb02ce0f9a601224612cbbc791dc71c101801。标准配置省略 ufs-rp=1。

### 操作步骤 {#storage-procedure}

- 由正常打包入口执行 prepare-socrates-ufs.py storage，在隔离源码上应用补丁并生成 UFS 存储归档。

### 开发经验 {#storage-findings}

- 设备补丁同时用于存储归档和驱动编译检查，子模块保留上游内容。补丁包含 SMMU 接管修复和可选的并行读取。

### 完成条件 {#storage-completion}

- 实机核对启动与 UFS 读写，再单独测试并行读取。

### 当前范围 {#storage-limits}

- 并行读取尚未实机测试，默认关闭。

### 下一步 {#storage-next_action}

- 在专项测试中对比同一镜像的读取耗时、UFS 超时和 rp= 计数。

### 证据 {#storage-evidence}

- `source`: [固定基线上的六个补丁文件与日常版驱动源码一致。主机模型测试通过，存储归档和驱动编译检查均使用同一份补丁后源码。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/patches/ShengUfs/socrates.patch)

## 显示 {#display}

`planned`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- Redmi K60 Pro（socrates）M11 OLED 背光、灵动岛/状态栏布局与 16 KiB 显示配置。

### 配置 {#display-configuration}

- backlight=1，vsync=120，M11Panel DBV 下限 8，kMinNits=1/kMidNits=2，CoreBrightness 息屏防置零补丁与 /private/var/ngpu/light 双目录挂载；SocratesUI.dylib 灵动岛整体上移 -8.83 pt、状态栏 18 pt 边距钳制及键盘听写通知风暴节流修复。

### 操作步骤 {#display-procedure}

- 按仓库 README 整理板级输入，合入 M11 OLED 背光、亮屏恢复补丁及 SocratesUI 布局/键盘防风暴适配源码。

### 开发经验 {#display-findings}

- 工作区 16 KiB 实机已验证 M11 OLED 背光调节、低亮度下限（DBV 8）、息屏亮屏后持续可调、120Hz 刷新、灵动岛单层遮盖挖孔、状态栏左右对齐及键盘输入流畅修复；本仓库尚未执行完整重建。环境光挂起。

### 完成条件 {#display-completion}

- 从本仓库干净构建并复测亮度控制与息屏唤醒。

### 当前范围 {#display-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#display-next_action}

- 从本仓库干净构建并复测亮度控制与息屏唤醒。

### 证据 {#display-evidence}

- `source`: [保存 M11 OLED 背光驱动、最低亮度下限与唤醒重同步逻辑，配套 UniXNUBacklight.dylib 挂载与 CoreBrightness 息屏防置零补丁。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/package/AppleARMBacklight.cpp)

## 输入 {#input}

`planned`

组件: `QcomGeniSpi`, `ShengHidInput`, `ShengNovatekTouch`.

### 硬件与依赖 {#input-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#input-configuration}

- package/GoodixTouchProbe.cpp

### 操作步骤 {#input-procedure}

- 按仓库 README 整理板级输入。

### 开发经验 {#input-findings}

- Goodix 使用 sheng-touch=4。共享构建仍读取 Novatek 输入，文件移至本地固件缓存。
- E16IA 记录单指按下和松开的时间，只在 IOA2 已有非零触感请求时区分轻触与长按。触控上报保持不变，多指操作不触发增强。

### 完成条件 {#input-completion}

- 核对 Socrates 触控配置和默认驱动选择。

### 当前范围 {#input-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#input-next_action}

- 核对 Socrates 触控配置和默认驱动选择。

### 证据 {#input-evidence}

- `source`: [Goodix 在更新触点数前记录单指持续时间，单独触摸不启动马达。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/package/GoodixTouchProbe.cpp)

## GPU {#gpu}

`planned`

组件: `Adreno740`, `NativeMetal`.

### 硬件与依赖 {#gpu-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#gpu-configuration}

- scripts/build-adreno740-kits.py

### 操作步骤 {#gpu-procedure}

- 按仓库 README 整理板级输入。

### 开发经验 {#gpu-findings}

- 保留日常版 socrates-canvas=1、dpu-scanout=0 和 dpu-ubwc=2。参数不代表硬件直出已经启用。
- 保存本机 GPU 构建配置改动。

### 完成条件 {#gpu-completion}

- 核对 NativeMetal 与显示版本。

### 当前范围 {#gpu-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#gpu-next_action}

- 核对 NativeMetal 与显示版本。

### 证据 {#gpu-evidence}

- `source`: [保存本机 GPU 构建配置改动。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/scripts/build-adreno740-kits.py)

## 网络 {#network}

`planned`

组件: `Ath12kWifi`, `QcaBluetooth`, `QcomDwc3`.

### 硬件与依赖 {#network-inputs}

- Redmi K60 Pro（socrates）WCN7850 Wi-Fi 7 电源轨与 PCIe0 PHY 配置（对照 live.dtb 与 WoA-socrates）。

### 配置 {#network-configuration}

- wifi=5 wifi-aj=0，PMIC reg 0x45=3，kRails 电压（smpg5=1000/smpg2=980/smpg4=1350/smpg6=1900 mV）及 PCIe0 PHY 电源轨（ldoe1=880/ldoe3=1200/ldof3=912 mV）。

### 操作步骤 {#network-procedure}

- 按仓库 README 整理板级输入，保留 WCN7850 电源轨与 PCIe0 PHY 适配。

### 开发经验 {#network-findings}

- USB 编译和源码哈希记录统一使用 package/QcomDwc3.cpp。复用 ABL 留下的 SID 0x40 映射并选择 USB 2.0 UTMI。共享子模块提供 PHY 和 UCSI 头文件，构建记录跟随实际的 iPhone USB ABI 文件。
- 日常开发版已确认蓝牙可用。蓝牙检查使用 Socrates 设备树和独立的旧版种子记录。Wi-Fi 事件测试使用主仓库共享补丁。
- 工作区实机已可正常开启 Wi-Fi 并扫描到周围网络；本仓库整理后尚未重新构建验证关联与吞吐。
- E16OC/E16OE/E16OF 实机验证：QcomDwc3.cpp 启动时由 /chosen/chip-id 与 unique-chip-id 动态生成 24 位十六进制 UDID 写入 IOPlatformSerialNumber 与 serialNumber，修复 Mac usbmuxd 信任配对 EINVAL；QcomUcsi.h 与 qcom\_dwc3\_vbus\(\)/cableChanged\(\) 修复单次 UCSI 命令超时锁死及小米墙充 ↔ Mac 电脑热插拔重枚举恢复。

### 完成条件 {#network-completion}

- 从本仓库干净构建并分别验证 Wi-Fi 连接与蓝牙。

### 当前范围 {#network-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#network-next_action}

- 完整构建后核对 USB 源码哈希，实机验证 Mac 首次识别和拔插重连。分别验证 Wi-Fi 连接与蓝牙。

### 证据 {#network-evidence}

- `source`: [USB 编译步骤仅选择板级源码，缺少源码或共享头文件时停止。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/scripts/build-gop-legacy-display-27.py)
- `source`: [保留 WCN7850 PMIC、电源轨电压与 PCIe0 PHY 电源轨适配。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/package/WifiProbe.cpp)

## 音频 {#audio}

`implemented`

组件: `NativeIOA2Audio`.

### 硬件与依赖 {#audio-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#audio-configuration}

- development/e16g/README.md
- BUILDING.md

### 操作步骤 {#audio-procedure}

- 设置 UNIXNU\_ROOT 后运行 python3 -B development/haptics/test\_clock.py 和 python3 -B package/tests/socrates\_haptics\_host.py。
- 实机长按主屏幕图标、切换设置开关，核对持久日志的启动、停止、触感回读与故障计数。

### 开发经验 {#audio-findings}

- AudioProbe 启动参数对齐为 audio=1 和 adsp-fw=modem:。早期版本仅在关机菜单有明显触感。
- E16G 历史实机已确认播放与录音。整理后的标准打包尚未验证。
- E16AI 实机通过 USB 读到四个 NativeIOA2Device，各有一个客户端，未发现 /product/haptics 或 AHSFirmwareReadyNotifier。E16AJ 在 iOS 27 设备树增加触感能力，并在 PM8550B 探测和 Actuator 注册成功后发布就绪通知。E16AJ 实机已读到两者及 79 个非零包络、14 次启动、14 次停止，写入错误为零，用户未感觉到振动。
- E16AK 单独在日常版 16K 配方中启用开机双脉冲，保持 1400 mV、5714 µs，选用 SPMI 输入并启用自动谐振、闭环制动。短触感保持 20 ms，取消立即停止，末次采样后 30 ms 超时。主机模拟及 518/518 打包检查通过。
- E16MG 起 AdspProbe 同步驱动 MPSS/IPA 基带轮询，BootLog 记录基带与 IPA 遥测。
- E16IA 基于 E16NY 的 16 KiB 开发镜像。触感驱动按硬件配置换算 1400 mV 上限，保留 5714 µs 周期，短脉冲保持 40 ms。仅在停止状态清除单独的 AUTO\_RES 锁存，启动识别最多进行 8 次只读尝试。
- E16IA 实机 244 秒内记录 164 次启动和 164 次停止。109 次轻触和 11 次长按的驱动码共回读匹配 120 次，读写错误为零。实机硬件配置为 0x03，首次探测即成功。
- E16IA 开发工作区使用 UniXNU-sheng 7ef60815836d540da312697b89712956094d2a77、UniXNU 6a8a3639b16b2bae452034e3701b03d8d9a4b111、SM8550 common 69cbd21c3b1172c7f5263ac5720302331170791c 和 NativeIOA2Audio b96ef3d69b65cd8a63dbb682481dc4711539c235，含本地修改。移植前公开设备基线为 7fcb5833dc8fba6b7b93cda0fae2b276124d6d5d。

### 完成条件 {#audio-completion}

- 正式构建后复测主屏长按、开关、播放与录音。

### 当前范围 {#audio-limits}

- 启动重试和配置 0x10 的增强路径在本轮仅经主机模拟验证。E16IA 的实测结果仅对应开发镜像。

### 下一步 {#audio-next_action}

- 标准构建后复测触感、播放和录音，并核对多次冷启动的探测计数。

### 证据 {#audio-evidence}

- `source`: [主机测试覆盖 5904 组 IOA2 环形缓冲区时序、90 组探测场景及故障保护。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/package/tests/socrates_haptics_host.py)
- `source`: [校验 Mach 时基换算、48 kHz 帧间隔、24 小时累计值和定时器取整与饱和。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/development/haptics/test_clock.py)
- `source`: [E16G 历史实机已确认播放与录音。整理后的标准打包尚未验证。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/development/e16g/README.md)

## 电源 {#power}

`planned`

### 硬件与依赖 {#power-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#power-configuration}

- board.toml

### 操作步骤 {#power-procedure}

- 按仓库 README 整理板级输入。

### 开发经验 {#power-findings}

- 配置启用 adsp=2、battery=1 和 backlight=1。
- 保留已有板级配置，电源适配结果待重新归档。
- E16OD/E16OE 实机验证：ShengBattery.cpp 将默认 USB SDP 输入限流提升至 1500 mA（支持 Mac Type-C 6 W 边连边充），并在 socrates 上回退至 ADSP 真实电池温度与 JEITA 保护（解除 sheng ADC5 虚拟温度误锁 300 mA，MiPPS 墙充实测 35 W+ 正常激活）。

### 完成条件 {#power-completion}

- 分别记录按键、电量和休眠实测。

### 当前范围 {#power-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#power-next_action}

- 分别记录按键、电量和休眠实测。

### 证据 {#power-evidence}

- `source`: [保留已有板级配置，电源适配结果待重新归档。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/board.toml)

## 镜像组装 {#packaging}

`implemented`

### 硬件与依赖 {#packaging-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#packaging-configuration}

- scripts/package.sh

### 操作步骤 {#packaging-procedure}

- 配置本地依赖后运行 python3 -B scripts/check-socrates-config.py。

### 开发经验 {#packaging-findings}

- 采用主仓库的通用 package.sh，单一 iOS 目标通过 board.toml 选择。手动工作流只检查构建计划。

### 完成条件 {#packaging-completion}

- 准备 Socrates 固件输入，再从干净检出构建。

### 当前范围 {#packaging-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#packaging-next_action}

- 准备 Socrates 固件输入，再从干净检出构建。

### 证据 {#packaging-evidence}

- `source`: [采用主仓库的通用 package.sh，单一 iOS 目标通过 board.toml 选择。手动工作流只检查构建计划。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/scripts/package.sh)

## 诊断 {#diagnostics}

`planned`

组件: `QcomIris`.

### 硬件与依赖 {#diagnostics-inputs}

- Redmi K60 Pro（socrates）板级配置。

### 配置 {#diagnostics-configuration}

- package/BootLog.c

### 操作步骤 {#diagnostics-procedure}

- 按仓库 README 整理板级输入。

### 开发经验 {#diagnostics-findings}

- 移除继承的平板测试报告，设备日志留在 Git 之外。
- 保留持久日志和诊断源码。
- BootLog 新增 MPSS、TFTP、IPA RX/TX 与 CommCenter 基带桥接状态行。
- E16IA 的 \[haptics\] 增加探测次数、失败阶段、配置采样、轻触与长按计数，以及驱动码回读匹配次数。

### 完成条件 {#diagnostics-completion}

- 核对新镜像的启动号和日志字段。

### 当前范围 {#diagnostics-limits}

- 本仓库整理后尚未重新构建或实测。

### 下一步 {#diagnostics-next_action}

- 核对新镜像的启动号和日志字段。

### 证据 {#diagnostics-evidence}

- `source`: [保留持久日志和诊断源码。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/package/BootLog.c)

## cellular {#cellular}

`implemented`

### 硬件与依赖 {#cellular-inputs}

- Socrates Snapdragon X70 / SM8550，iOS 27.0.1（24A446）。

### 配置 {#cellular-configuration}

- 保留原厂 MPSS、modem DTB、IPA、GSI 和 DSM 内存区域。开发版通过 mpss-start=4 启用基带与 IPA v5.5 数据面。

### 操作步骤 {#cellular-procedure}

- 核对内存交接，接入 QcomSdx70Baseband，并分阶段验证 QMI、SIM、数据、IMS、短信和通话。

### 开发经验 {#cellular-findings}

- 预检核对基带相关的五个 no-map 节点，蜂窝实验代码保留在设备仓库。
- E16MG–E16NY 开发版已完成 MPSS/IPA v5.5 冷启动、只读 RMTFS/TFTP 服务、QcomSdx70Baseband CommCenter 桥接、双卡 5G/4G 注册与信号格显示，以及 4 字节 QMAPv1 IPA WAN 数据面（含 31 ms HOLB 定时器与持续无线电状态轮询），实测可通过蜂窝网络浏览网页与加载视频。

### 完成条件 {#cellular-completion}

- 补齐 SMS-over-IMS 短信、IMS 注册、VoLTE/VoNR 电话拨接及双向通话音频。

### 当前范围 {#cellular-limits}

- 短信、IMS 注册与语音通话尚未完成；目前实机结果来自本地 16K 开发版构建。

### 下一步 {#cellular-next_action}

- 接入 IMS DCM（mux 5/6）与 native\_xigua\_voice/voice2，推进 SMS-over-IMS 与 VoLTE/VoNR。

### 证据 {#cellular-evidence}

- `source`: [记录同板基带保留区和移动数据、通话的独立验收路径。](https://github.com/huoxk/UniXNU-socrates/blob/41ffe3a85912cf803ecfa880144c2bab7cf5f681/development/baseband/README.md)

</div>
