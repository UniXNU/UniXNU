# OnePlus 8T \(yecw\)

[yecw/UniXNU-kebab](https://github.com/yecw/UniXNU-kebab)

<div v-pre>

OnePlus 8T KB2000，XNU 8796.141.3，16 KiB，20H392。已合并原版 IOSurface 和设备仓布局计划，完成主机回放与离线内核构建，尚未做本轮实机验证。

源记录: [porting.toml](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/porting.toml), `3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2`.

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
| [GPU](#gpu) | `planned` |
| [网络](#network) | `planned` |
| [音频](#audio) | `planned` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#configuration-inputs}

- SM8250 f5e358f1b691
- iPhone10,3 d22ap 20H392
- XNU 1b191cb58250

### 配置 {#configuration-configuration}

- schema\_version = 2，kebab\_defconfig，device:patches/xnu/series

### 操作步骤 {#configuration-procedure}

- 用配套的 20H392 profile 依次运行 defconfig、status、tree 和 release --check --no-deps。

### 开发经验 {#configuration-findings}

- 8796 清单采用 495 个板级补丁和 5 个兼容补丁。0641、0642 来自同板 8d89f94，保留原版 IOKit Sandbox 检查，不含 0643。
- 官方布局迁移进行中。dts/kebab.dts 与 local.toml.example 已加入仓库，生产 ADT 仍是 scripts/make-kebab-adt.py。布局文件补齐不是资格化里程碑。

### 完成条件 {#configuration-completion}

- 核对 500 项顺序、内容摘要、版本、构建树和组件依赖。

### 当前范围 {#configuration-limits}

- 主线没有随附该 OS profile，配套文件位于 UniXNU-main 的 profiles/os 下。

### 下一步 {#configuration-next_action}

- 发布时同时标明设备仓和含 20H392 profile 的主仓版本。

### 证据 {#configuration-evidence}

- `source`: [选用 SM8250、20H392 和独立的 8796 补丁系列。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/board.toml)
- `source`: [500 项顺序和内容逐一匹配同板 8d89f94 的前 500 项和本轮 16 KiB 构建输入。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/patches/xnu/series)
- `source`: [记录官方布局差距。生产 ADT 仍由 scripts/make-kebab-adt.py 生成。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/OFFICIAL-LAYOUT-MIGRATION.md)

## 固件与启动 {#firmware}

`implemented`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- UniXNU/DarwinBoot 28bf7ae，nuwa 8796 参数布局，独立 EFI 使用 Mu\_Basecore cfb93724，整机 FD 使用本地 Mu-Silicium a4c986f9

### 配置 {#firmware-configuration}

- 保留 UniXNU-kebab 的固件配置。下列固件记录来自 P33 参考仓，本次仅验证内核。

### 操作步骤 {#firmware-procedure}

- 运行 unixnu build package、scripts/build-darwinboot.sh 和 unixnu build firmware，解开固件卷，对照 PE、PDB 与内核 DWARF。

### 开发经验 {#firmware-findings}

- FD 仅含一个 DarwinBoot，匹配整机编译的 PE。按 nuwa 使用 608 字节命令行，结构大小 0x2e0，使用官方 32 MiB L2 对齐。
- P33 的 0236、0610 已随 498 项清单回放。同步 P33 的 GOP 和背光服务，DarwinBoot 主机解析通过，未写入 Preboot 或刷写固件。

### 完成条件 {#firmware-completion}

- 确认匹配的固件、ADT、入口与内核参数，取得同一版实机交接日志。

### 当前范围 {#firmware-limits}

- DEBUG 固件沿用同板 ENABLE\_SECUREBOOT=0、DEVICE\_MODEL=0。原始 FD 的空白区已在打包时注入 64 MiB FAT。

### 下一步 {#firmware-next_action}

- 保持相同加载器、原始清单及信任缓存，核对完整用户态。

### 证据 {#firmware-evidence}

- `source`: [编译时断言 BootFlags 位于 0x2d0，MemorySizeActual 位于 0x2d8。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/drivers/DarwinBoot/DarwinBootPkg/Driver/BootArgs.h)
- `source`: [保留历史启动镜像和预链接摘要，用于核对来源。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/CHECKPOINT-16K-t12keys0615-20261205.md)

## CPU 与中断 {#cpu}

`implemented`

### 硬件与依赖 {#cpu-inputs}

- SM8250 GIC 和架构定时器

### 配置 {#cpu-configuration}

- KEBAB，XNU\_NATIVE\_ARCH\_TIMER=y，XNU\_ARMCPU=n

### 操作步骤 {#cpu-procedure}

- 检查 KEBAB 编译记录和内建 CPU 源，核对链接归档。

### 开发经验 {#cpu-findings}

- KebabCPU 和 KebabPlatformExpert 已在 XNU 内建，无需再链接 ArmCpu。

### 完成条件 {#cpu-completion}

- 启动后核对 CPU 枚举、定时器和中断递送。

### 当前范围 {#cpu-limits}

- 本轮未验证 SMP。

### 下一步 {#cpu-next_action}

- 对照历史串口记录核对各 CPU 上线状态。

### 证据 {#cpu-evidence}

- `source`: [包含 KEBAB 的 GIC 和虚拟定时器接入。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/patches/xnu-8796-kebab/0031-gic-vtimer-kebab.patch)

## 内存与 DMA {#memory}

`implemented`

### 硬件与依赖 {#memory-inputs}

- 16 KiB 页和 32 MiB L2 块

### 配置 {#memory-configuration}

- arch.page\_size = 16384，ARM64\_LINK\_ADDR=0xfffffe0006004000

### 操作步骤 {#memory-procedure}

- 检查 KEBAB 编译宏、Mach-O 段、入口和 DarwinBoot 解析结果。

### 开发经验 {#memory-findings}

- 保留 0486 和 0489 的页表修正，移除固定 64 MiB 引导参数代填。

### 完成条件 {#memory-completion}

- 确认固件交接值有效且早期内存初始化完成。

### 当前范围 {#memory-limits}

- 静态检查不覆盖物理地址与 DMA。

### 下一步 {#memory-next_action}

- 核对匹配固件的 TopOfKernelData 和窗口布局。

### 证据 {#memory-evidence}

- `source`: [KEBAB 设置 \_\_ARM\_16K\_PG\_\_。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/patches/xnu-8796-kebab/0000-kebab-machine-config.patch)

## 存储与根卷 {#storage}

`implemented`

### 硬件与依赖 {#storage-inputs}

- 内建 Kebab UFS 和 20H392 IOStorageFamily

### 配置 {#storage-configuration}

- XNU\_NATIVE\_UFS=n，使用 0070 板级驱动。

### 操作步骤 {#storage-procedure}

- 使用本次编译树的 KebabPrelinkBindings.cpp 和 IOBlockStorageDevice.h 运行 audit-storage-abi.py。

### 开发经验 {#storage-findings}

- 移除 0490 的首块诊断读取。按同板 1335cfd 同步新 Preboot UUID，重编后通过供体 ABI 检查。
- 三卷补丁 0615 与 0255、0256 配套回放。P3.1 离线副本的存储 ABI 核对通过 10 个绑定和 22 个桥接槽位，设备卷标识尚未核实。
- 0640 的独立映射副本再次通过 10 个绑定和 22 个槽位检查。GOP 主机测试使用同目录 ADT 编解码器，未读写设备卷。
- 0641 包含 Preboot GPU overlay，缺少 staging 属性时不执行该写入。本轮仅主机模拟，默认内核和编译对照均通过存储绑定检查。

### 完成条件 {#storage-completion}

- 核对 10 个绑定与 22 个桥接槽位，再验证 APFS、SystemOS 和加密 Data 挂载。

### 当前范围 {#storage-limits}

- 20H392 userdata 写入有 121 组成功回执。当前镜像仅含 System 与 Preboot，无旧 Data。

### 下一步 {#storage-next_action}

- 0256 新增一次失败，APFS slot 1 已占用。工具 3 只读恢复通过，Data 未挂载。只查能保留 Preboot 的匹配参考，禁止重建、覆盖和重放。

### 证据 {#storage-evidence}

- `source`: [重放三个版本的卷查找实现，正式 Data 查询一致。30 份同板日志均在 disk1s2 匹配 Data，本机工具 3 在该位置匹配 Preboot。0459 补充主机测试通过两组基线并拒绝 18 个错误变体，严格编译仍失败。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/16K-P32-20261227.md)
- `source`: [提供供体存储类与编译头文件的 ABI 审计。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/scripts/driver-standardization/audit-storage-abi.py)

## 显示 {#display}

`implemented`

### 硬件与依赖 {#display-inputs}

- KB2000 当前 GOP 和 CPU 合成显示链路

### 配置 {#display-configuration}

- 保留 0377 CPU framebuffer 策略，XNU\_NATIVE\_LEGACY\_DISPLAY=n。

### 操作步骤 {#display-procedure}

- 核对 framebuffer、帧提交与实际面板画面。

### 开发经验 {#display-findings}

- GOP 与缩放脚本使用同一个 ADT 编解码器。主机测试拒绝 6 个非法显示描述和 9 个非法缩放或树结构。启动显示 5 组、CPU 缩放核心 31 例、客户端 15 例和面板呈现 21 例通过。CPU 合成与 GPU 加速的验收独立。
- 0629 和 0631 移除内置 scaler 和 KebabSurface 编译项。0632 只开关原版客户端，0633 从 GOP 读取来源 2 并拒绝来源 3，0634 使用 NLD 垂直同步快照。
- 16 KiB 内核已链接 GOP 显示库。预链接清单含 IOSurface、IOGPUFamily 和 IOMobileGraphicsFamily，未验收原版表面寿命与后段帧。
- 回放助手加入 0641 和 0642。kebab GOP 显示入口仍使用原版表面与未发布 AGX 探测路径。

### 完成条件 {#display-completion}

- 面板持续更新，触摸反馈与熄屏唤醒可见。

### 当前范围 {#display-limits}

- 没有本轮画面或刷新率测量。原版 IOSurface 收口仍缺实机 create/lookup/map 与后段帧证据。

### 下一步 {#display-next_action}

- 经设备测试授权后，仅 boot\_b 核对原版 IOCoreSurfaceRoot、表面寿命和后段帧。

### 证据 {#display-evidence}

- `source`: [保留线性 CPU framebuffer 路线。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/patches/xnu-8796-kebab/0377-kebab-configure-original-CA-linear-CPU-framebuffer-policy.patch)
- `source`: [记录原版 IOSurface 双栈残留、0625 至 0627 源码补丁和未完成的实机核对。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/IOSURFACE-MIGRATION.md)
- `source`: [停止匹配并注册内置 KebabSurfaceRoot，让原版 IOSurface 继续提供 IOCoreSurfaceRoot。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/patches/xnu-8796-kebab/0625-kebab-orig-iosurface-unpublish-builtin-surface-root.patch)

## 输入 {#input}

`implemented`

### 硬件与依赖 {#input-inputs}

- S3908、GPIO7、PON、IOHIDFamily

### 配置 {#input-configuration}

- 预链接根包含 IOHIDFamily 与 IOHIDEventDriver。

### 操作步骤 {#input-procedure}

- 核对 HID 依赖和 0612 至 0614，后续验证真实按键与触摸事件。

### 开发经验 {#input-findings}

- 17 份维护 ADT 的 GENI 匹配和资源窗口符合编译树，HID 掩码为 3。IOHIDEventDriver 是无可执行代码的组件。全画布和边缘触控主机测试通过。

### 完成条件 {#input-completion}

- 触摸坐标、按键及唤醒在实际界面可观察。

### 当前范围 {#input-limits}

- 只读启动未启用触控电源写入。供电失败会在 GENI 映射前返回，资源拒绝日志不足以判定 ADT 有误。

### 下一步 {#input-next_action}

- 将实际界面反应与 HID 事件逐项对应。

### 证据 {#input-evidence}

- `source`: [保留 S3908 触摸驱动。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/patches/xnu-8796-kebab/0119-kebab-touch-s3908.patch)

## GPU {#gpu}

`planned`

### 硬件与依赖 {#gpu-inputs}

- SM8250 Adreno 650

### 配置 {#gpu-configuration}

- XNU\_NATIVE\_ADRENO=n，板级历史补丁随 series 保留。

### 操作步骤 {#gpu-procedure}

- 区分时钟、离屏输出和实际桌面合成证据。

### 开发经验 {#gpu-findings}

- 同板 0609 客户端契约和 A6xx 中断解码主机测试通过。Adreno650 089f006 的 11 项测试中 10 项通过，队列控制字检查失败。该版本和 d9113c6 仍要求 4 KiB CPU 页。官方 8518725 有混合页测试，未验证 A650 硬件支持。
- pipa a45eb59 的 9 组 C++ 主机测试和 0609 基础契约通过。其内核仍要求 4 KiB CPU 页，方法 19 和 21 返回不支持。NativeMetal 9a01f21 的补丁可应用，A740 PM4 主机回归通过。
- P33 0640 构建归档了 35 个 A650 对象。已核对 20H392 两张虚表的布局、5 个入口摘要与 3 个绑定。AGXAccelerator 延迟初始化，未启用发布。插件 a62c1f8 的 iOS 构建通过，610 个导入匹配 20H392，尚未在设备上加载。
- 0642 主线与 alioth 编译对照均完成预链接。r514 插件 613 个导入匹配，126 项 Rust 测试和 589 项挂载模拟通过。旧 owner 记录拒绝新包。
- 20H392 QuartzCore 四组参考样本的 7 个独立阶段输入均生成 A650 IR3。隐式 imageblock 有 4 个拒绝，实际桌面着色器参数与像素结果待验。

### 完成条件 {#gpu-completion}

- 确认 20H392 上实际加速和可见输出。

### 当前范围 {#gpu-limits}

- 20H392 的 \_MTLDevice 为 528 字节，a28c12e 的 arm64 前端要求 536。新内核尚无 GPU IRQ、硬件离屏回读或 20H392 Metal 实测。
- 17 份维护 ADT 均无 0609 要求的四个 GPU 固件属性。原厂 Recovery 未提供可用的 ADB 文件读取通道，未取得手机原件。

### 下一步 {#gpu-next_action}

- 查找保留原版安全检查且适配 kebab GOP 实际启动路径的同板注册实现。现有 16K 内核没有读取 hios-gpu-metal 的入口。
- 查找同时满足内核参数间隔检查、32 MiB 物理基址对齐、版本 2 内存表和独立低地址 DMA 保留记录的同板 EFI 与测量流程。保留 CPU 显示路径，不回退 EFI。

### 证据 {#gpu-evidence}

- `source`: [主机调用同板编码器所得 72 字节策略匹配 0592、0593 和 0606 记录。当前加载器没有在参数页偏移 0x300 和 0x380 写入两项必需记录。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/16K-P32-20261227.md)
- `source`: [GMU 解析和四项固件的 ADT 内存往返通过。当前 DarwinBoot 的 16 KiB 间隔在原版 KldcCapture 主机复现中返回 4，旧版 4 KiB 间隔和空保留记录返回 1。本地独立 EFI 及 87 份同布局启动镜像中的两种加载器均未匹配 0592。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/16K-P32-20261227.md)
- `source`: [列出客户端版本、混合页测试、pipa 提交能力及失败项。公开来源的 GMU、SQE 和两份 ZAP 原件均符合编译树的长度与完整摘要。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/16K-P32-20261227.md)
- `source`: [历史 Soft GPU 记录只覆盖部分初始化步骤。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/16K-BRING-UP-20261203.md)
- `source`: [记录 0640 的预链接摘要、主机测试与 M4 冲突。未验证真实应用。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/GPU-16K-20261231.md)
- `source`: [两种预链接内核、r514 导入核对、权限回归与尚未实测的 M4 入口。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/GPU-M4-20H392.md)

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- KB2000 无线硬件及对应固件

### 配置 {#network-configuration}

- 当前组件清单未选择无线驱动。

### 操作步骤 {#network-procedure}

- 核对硬件型号、固件及 20H392 接口。

### 开发经验 {#network-findings}

- 现有记录未验收 Wi-Fi 或蜂窝网络。

### 完成条件 {#network-completion}

- 实机完成联网和双向数据传输。

### 当前范围 {#network-limits}

- 本阶段没有网络功能验证。

### 下一步 {#network-next_action}

- 确认板级资源和匹配的参考驱动。

### 证据 {#network-evidence}

- `source`: [网络功能仍缺完整实机验收。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/README.md)

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- KB2000 音频硬件和路由

### 配置 {#audio-configuration}

- 当前组件清单未选择音频驱动。

### 操作步骤 {#audio-procedure}

- 核查板级编解码器和音频路由。

### 开发经验 {#audio-findings}

- 现有记录未验收音频。

### 完成条件 {#audio-completion}

- 通过实机播放与录音验证。

### 当前范围 {#audio-limits}

- 内核构建不覆盖音频功能。

### 下一步 {#audio-next_action}

- 寻找同硬件与供体版本的参考实现。

### 证据 {#audio-evidence}

- `source`: [历史记录区分音量键 HID 和音频用户态。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/docs/16K-BRING-UP-20261203.md)

## 电源 {#power}

`implemented`

### 硬件与依赖 {#power-inputs}

- PMIC RTC、SPMI、原版 watchdog

### 配置 {#power-configuration}

- 保留 0611 和原版 AppleARMWatchdogTimer 预链接根。

### 操作步骤 {#power-procedure}

- 对比计时与唤醒记录，审计 watchdog 类名映射和原组件代码摘要。

### 开发经验 {#power-findings}

- 参考映射只修改已核对的 21 字节只读类名。

### 完成条件 {#power-completion}

- 时钟稳定且原监控路径有效。

### 当前范围 {#power-limits}

- 未实测休眠或功耗。

### 下一步 {#power-next_action}

- 核对固件时间源与唤醒后的 RTC。

### 证据 {#power-evidence}

- `source`: [保留现有 RTC 处理。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/patches/xnu-8796-kebab/0611-kebab-rtc-sheng-counter-regress.patch)

## 镜像组装 {#packaging}

`implemented`

组件: `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- 20H392 kernelcache、KEBAB 原生内核、FairPlay 重定位配置

### 配置 {#packaging-configuration}

- os\_overrides 使用 kits/XnuPrelink/emit\_prelink.py，子模块固定 yecw/XnuPrelink 117891a9171d 和 20H392 重定位配置。

### 操作步骤 {#packaging-procedure}

- unixnu build kernel 生成中间文件，再执行已有 watchdog 映射和存储审计。

### 开发经验 {#packaging-findings}

- 主线 0ac4483 缺少 --relocation-profile。使用设备提供的组件对同一 P3 原生内核回放，两阶段均逐字节一致。
- scripts/package.sh 与 package.yml 已加入官方布局位置。干净公开检出仍不能复现可刷镜像，打包脚本失败关闭。
- ioaccelerator-base-abi-20H392.json 对应本轮预链接的 IOGPUFamily 代码摘要。未封装启动镜像。

### 完成条件 {#packaging-completion}

- 原版代码哈希、预链接和存储 ABI 一致，后续单独验证启动镜像。

### 当前范围 {#packaging-limits}

- 已回读 64 MiB FAT 并按同板脚本封装 Android v2 镜像。尚未跑通完整 schema 2 打包命令。

### 下一步 {#packaging-next_action}

- 保持首次维护和正常启动配置分离，先验收新加密 Data。

### 证据 {#packaging-evidence}

- `source`: [提供 20H392 的重定位参数接口。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/scripts/p1-run/prelink-fix/emit_prelink.py)
- `source`: [官方打包入口失败关闭，公开检出不能产出可刷镜像。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/scripts/package.sh)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- 现有 USB CDC ACM 串口和早期控制台

### 配置 {#diagnostics-configuration}

- 保留 0091、0092 和 0165，XNU\_BOOT\_PROGRESS=n。

### 操作步骤 {#diagnostics-procedure}

- 将串口时间线与启动记录和实际画面核对。

### 开发经验 {#diagnostics-findings}

- 移除 0485、0487、0488、0490 和 0699。保留同板 0637 至 0640 的零亮度保护和显示属性诊断。
- 保留同板 0641、0642 的 overlay 和外部模块只读报告入口，未向手机发送命令。

### 完成条件 {#diagnostics-completion}

- 可区分启动阶段、故障与实际界面状态。

### 当前范围 {#diagnostics-limits}

- 已有实机 USB 日志和 PID 1 栈，仍缺实际画面与日志的对应记录。

### 下一步 {#diagnostics-next_action}

- 保留阶段性检查记录，区分预期的维护结束与意外 panic。

### 证据 {#diagnostics-evidence}

- `source`: [保留 USB 控制台。](https://github.com/yecw/UniXNU-kebab/blob/3aa4401ce7a5c48d317adf5975ec95b2ba1e19a2/patches/xnu-8796-kebab/0092-kebab-usb-console.patch)

</div>
