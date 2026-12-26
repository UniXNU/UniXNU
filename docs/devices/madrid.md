# Xiaomi 18 Pro Max, offline hardware survey

[Logic-Studio/UniXNU-madrid](https://github.com/Logic-Studio/UniXNU-madrid)

<div v-pre>

QEMU 通过 Stage 5。Stage 6 的 Mu 双屏菜单、DarwinBoot 和原生 XNU 诊断集合在同一次开机中挂载 D93OS，Apple 根认证返回 EAUTH 80。真机待验。

Source record: [porting.toml](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/porting.toml), `9683ba39018ce8dc515913a2d5a6fb4beec77f66`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `host-verified` |
| [CPU and interrupts](#cpu) | `host-verified` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `host-verified` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `host-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `DarwinBoot`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU main ef97191，SM8975 公共树 36007f9，iPhone17,1 24A446

### Configuration {#configuration-configuration}

- Format 2，madrid\_defconfig 为 16 KiB，madrid\_4k\_defconfig 为对照。madrid\_virt\_defconfig 单独使用上游 16 KiB 独立 arm64e 链接方式

### Procedure {#configuration-procedure}

- 在临时导出的上游提交中解析三份配置，编译 DTB 并检查 ADT

### Development findings {#configuration-findings}

- 原生静态链接报告七个 ArmCpu 可选导入缺少提供方。设备级补丁为当前无硬件后端的配置提供六个弱变量与一个本地 GPU 活跃查询。弱函数残留一个 chained import，XnuPrelink 拒绝，故为无 GPU 的构建提供本地函数。独立 QEMU 对照内核使用 16 KiB 和 \_\_thread\_starts，默认配置保留集合链接。D93AP 的 AppleARMPlatform 需要带字典参数的 DriverKit CallPlatformFunction。设备系列增加对应的 IORPC 客户端。硬件检查工作流用 C++17 编译实际补丁，覆盖直接分发、Invoke、错误传播、对象释放和畸形回复。两种页大小都先引入 boot-progress 依赖的条件块，保持 sheng PMGR 关闭。独立内核的 msgbuf 只见版本，随后报缺失 Image4 接口。增加仅由 QEMU 开启的开发版启动参数输出，并使用带原厂提供方的预链接路径。macos-26 排队期间增加 macos-15 执行器选项，Xcode 26.3 的 Clang 17 不识别上游驱动的 -Wno-unnecessary-virtual-specifier，先实测，不支持才移除这一项并保持 -Werror。虚拟设备运行另存日志与板级计数。存储工作流另用 16 KiB 模拟配置副本生成同版菜单、内核和 RELEASE 参考，独立检查签名块读取策略、硬件接口与源类的 ABI，原始认证审计保持开启。硬件工作流增加 Stage 6 恢复身份、介质、封装和拒绝路径检查。为 Intel 主机增加 arm64e 编译探针与产物 CPU 子类型检查。macOS 内核仅安装上游所需的 Xcode 辅助工具，LLVM 与 LLD 由 Linux 菜单任务提供。D93AP 系统配置按上游字段声明双卷窗口、卷 UUID、原始磁盘摘要和 OS 匹配规则。三种配置的解析结果与合成 ADT 的选根 UUID 一致。Madrid 板级配置缺少已核实的手机 GPT 范围，first\_lba 与 last\_lba 均保持未设置。未将虚拟盘偏移用于手机。固定公共树 36007f9。五种板级 DTB 均核对 UFS 的 PHY、复位、SMMU 和 ITS 路由，保持禁用。现有硬件工作流使用 C++17 编译并运行与来宾相同的 SHNGROOT 解析器，检查清单字段、两个窗口的边界和异常输入。主机测试覆盖 40 份清单。

### Completion criteria {#configuration-completion}

- 配置、板型、内存负例和 IORPC 客户端主机测试均通过

### Current limits {#configuration-limits}

- 可选符号只承担静态链接，不提供真机待机、面板或 GPU 功能

### Next action {#configuration-next_action}

- 真实后端接入前复核七个可选符号的提供者

### Evidence {#configuration-evidence}

- `host`: [实际补丁的 C++17 主机测试在 Linux 与 Windows 上通过。3 份配置各解析 110 项补丁，5 份设备树与离线硬件记录一致。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/tools/test_platform_rpc.py)
  Command: <code>python3 tools/test_platform_rpc.py</code>. Revision: `2343f23925d160b2dd50cae74ac70f780c168213`.
- `source`: [主机测试从未修改的开放测试程序生成独立 ELF，CI 重复两轮检查 EL0 异常返回与两种权限错误。只使用测试页表，不附加 IPSW 或设备盘。](https://github.com/UniXNU/UniXNU/blob/ef97191f9624513d043f72de91f778d8e3f4f3d3/scripts/qemu-entry/native-user.S#L1-L44)
- `host`: [三份配置和五个 DTB 通过，缺失 DRAM 被拒绝，模拟 ADT 10800 字节](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/tools/check_board.py)
  Command: <code>python3 tools/check_board.py --upstream ../UniXNU --soc ../UniXNU-sm8975-common</code>. Revision: `4a9aab78c1f42c1819ad8e994da7743e4ad1e14a`.
- `source`: [QEMU 构建沿用本次 BSD kern\_exec.o.json 的编译参数来导出进程字段。只生成单独的临时目标文件，不链接到内核。主机工作流独立检查原厂服务声明、静态文件完整性和进程身份采样。](https://github.com/UniXNU/UniXNU/blob/ef97191f9624513d043f72de91f778d8e3f4f3d3/scripts/build-sheng-source-storage.py#L228-L233)

## Firmware and boot {#firmware}

`host-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Madrid OS4.0.36.0.XEOCNXM 只读记录，Mu-Silicium 0842714，UniXNU 4a9aab7

### Configuration {#firmware-configuration}

- 2 MiB 虚拟 FD，8 个 Cortex-A710，GICv3，2 GiB，双 RAM GOP

### Procedure {#firmware-procedure}

- 复核卷内驱动、两条只读 RAM 卷路径、菜单键盘与双缓冲读回，在 EL1 检查接收器

### Development findings {#firmware-findings}

- 主屏 1208×2624 行宽 1216，背屏 596×976 行宽 640。两次 EBS 后接收器 PC 0x42000000

### Completion criteria {#firmware-completion}

- 虚拟固件与菜单通过。真实 XNU 使用独立的上游 EDK II ESP 测试

### Current limits {#firmware-limits}

- 固件仅启动核执行。未验证物理引导入口、非易失变量或硬件面板

### Next action {#firmware-next_action}

- 取得 Madrid 可分配内存和启动参数的独立证据

### Evidence {#firmware-evidence}

- `host`: [Mu 平台构建、QEMU 正负例、两次交互菜单和两次最小载荷交接通过](https://github.com/Logic-Studio/uefi-madrid/actions/runs/51754089580)
  Command: <code>bash board/tools/build.sh mu madrid soc unixnu</code>. Revision: `093bd1cde46ffd280e6867afc0d21c8f824d6733`.

## CPU and interrupts {#cpu}

`host-verified`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- SM8975 八核与 19.2 MHz 静态描述，QEMU virt 八核与 62.5 MHz 虚拟时基

### Configuration {#cpu-configuration}

- TCG、8 个 Cortex-A710、GICv3、PSCI HVC、16 KiB 页、512 MiB 内核窗口

### Procedure {#cpu-procedure}

- 同一只读 ESP 独立冷启动四次。检查 arm\_init、平台专家和控制台，读取 PPI 27 与每核 SGI，再确认时钟中断后的实际线程调度

### Development findings {#cpu-findings}

- 原生对照缺少 Image4。加载原厂提供方后，虚拟树缺少 CTRR 说明引起开发版断言。按 QEMU 特性补齐说明后，观察到三项注册、八核在线和连续时钟中断

### Completion criteria {#cpu-completion}

- 入口、日志、平台匹配和调度均有观测证据

### Current limits {#cpu-limits}

- 只验收 QEMU，未验证 Madrid 的物理 GIC、19.2 MHz、中断亲和性或真实功耗。自发 SGI 不证明跨核 IPI。未声明虚拟机时 AMFI 等待 PMGR，声明后停在无磁盘的根设备查找

### Next action {#cpu-next_action}

- Stage 6 先处理集合缺口和存储，真机继续核实内存边界和引导交接

### Evidence {#cpu-evidence}

- `host`: [8 核可用，7 副核启动，GICv3 与 NVRAM 代理就绪，命中第 9 次 rtclock\_intr 和时钟后的第 3 次 thread\_dispatch。延长到第 17 次的测试因 AMFI 缺 PMGR 失败](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/stage5.json)
  Command: <code>python3 tools/stage5.py --upstream ../UniXNU --kernel ../madrid-kernel --package ../madrid-package --collection ../collection --firmware ../qemu/share/qemu/edk2-aarch64-code.fd --ipsw ../iPhone17,1_27.0.1_24A446_Restore.ipsw --out ../stage5-run</code>. Revision: `3f070a94aae62e228eb11efdd8e2e02e70f46057`.
- `host`: [仅 QEMU 的虚拟机声明使等待位置从 PMGR 推进到根设备。8 核、17 次时钟和第 8 次调度通过，未挂载磁盘](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/qemu-vmm.json)
  Command: <code>python3 tools/stage5.py --upstream ../UniXNU --kernel ../madrid-kernel --package ../madrid-package --collection ../collection --firmware ../qemu/share/qemu/edk2-aarch64-code.fd --ipsw ../iPhone17,1_27.0.1_24A446_Restore.ipsw --out ../qemu-vmm --extended</code>. Revision: `19fe6420de3899e9a85c7d4ebe00570f96d37207`.
- `host`: [两轮独立运行共六次冷启动，逐次归档。每轮的正常 16 KiB 用户映射两次从 EL0 进入 EL1h 并正确返回，只读数据与禁止执行负例通过。仅验证启动核，未提供 BSD 调用服务，未运行 XNU 或 launchd。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/el0.json)
  Command: <code>python3 -B tools/qemu_el0.py --upstream ../UniXNU</code>. Revision: `d0e6ce757efabf71edac011b29e46a2b4ed82c73`.
- `host`: [三个 QEMU ESP 的首次上下文切换参数可读且相异。另见 thread\_dispatch，全程重跑通过 8 核及第 17 次时钟。不能据此断言两个停点在同一核。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/qemu-switch.json)
  Command: <code>python3 tools/stage5.py --upstream ../UniXNU --kernel ../madrid-kernel --package ../madrid-package --collection ../collection --firmware ../qemu/share/qemu/edk2-aarch64-code.fd --ipsw ../iPhone17,1_27.0.1_24A446_Restore.ipsw --out ../switch --extended</code>. Revision: `ccd2dc1b4e25d518e007812f39ce375164c8cebe`.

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

Collect evidence using the next action.

## Storage and root {#storage}

`host-verified`

### Hardware and dependencies {#storage-inputs}

- D93AP 24A446 原厂 IPSW、正常 Erase 和 Upgrade 身份、OS 与 SystemOS 原始只读卷，策略归档 17823885469，Madrid 31 与 36 的 DTBO 和八份基础树

### Configuration {#storage-configuration}

- 按上游成员名绑定 KernelCache、DeviceTree 和两份信任缓存。仅在独立 QEMU 配置接入只读 VirtioMmioBlock、VerifiedRoot 和 SoftwareAES，不启用 UFS 或 owner 根信任

### Procedure {#storage-procedure}

- 核对归档、卷名配对、每项 SHA-256 与清单 SHA-384。按对象映射读取卷头，解出 isys 原始载荷，重跑 5 次标准 ESP 和一次 Mu 同链双盘。比对审计参数与全局变量。另做 SystemOS 优先发布对照，按卷 UUID 及其 VirtIO 祖先核对窗口，再发布 OS。校验本地 DTB 摘要并重放两组覆盖层，按提供方而非 phandle 数值核对 UFS

### Development findings {#storage-findings}

- 旧分支默认组在挂载后报 EAUTH 80，双匹配组在选根前报 magazine 7。重核 ef97191 的三个组件，源码提交与归档策略对应版本一致。复核原始 D93AP 加速器族接口和块设备签名。构建 51938040297 的 16 KiB 内核、菜单与 RELEASE-LTO 符号均通过。标准 ESP 5 次冷启动通过。Mu 同次开机校验 2 个设备和 281 个块，确认 D93OS 挂载。审计全局变量和现场 x0 均为 80，实际挂载及选根设备相同，未触发未绑定调用。再以双盘、逆序双盘、单盘分别回读 XNU DTRootNode 与全部 TrustCache、RootPolicies。三次现场确认 bsd\_init 调用 VNOP\_IOCTL 后直接返回 80，原始 isys 载荷一致。两种双盘顺序均确认 OS、SystemOS 对应服务的 UUID、BSD 名称和注册状态。单盘仅观察到 OS。setRootMedia 所选对象与挂载设备号逐次对应。主线存储构建 51942033399 再过 5 次 ESP 冷启动。三次 Mu 复验中 QMP 观察到各设备一条深度 8 的只读队列。OS 读取 199 次，SystemOS 在两组双盘均读取 82 次，主客机计数一致，原生认证仍返回 80。已独立核对两个 AEA 原始成员的 SHA-256 和两个 raw 整盘的 SHA-384，后者均与原厂 Erase、Upgrade 两身份的 Digest 一致。正式 OS 选根规则冷启动仍在原厂认证处返回 80。两次上游 SHNGROOT 封装的整文件摘要相同。QEMU 正反序映射同一容器的只读双窗口，均验证 281 块，原厂认证返回 80。来宾未解析分区表。同一 a79ed3b 内核在两种接盘顺序下到第 2 次读取时均已发出两个块服务的注册调用，首次卷 UUID 写入出现在第 177 或 178 次读取时。构建 51950780811 的独立发布线程在两种槽位布局均先确认 SystemOS，于第 82 块后启动 OS 驱动，第 83 块为 OS 首读。并发对照与两组顺序实验均验证 281 块，原厂认证仍为 80。缺少 SystemOS 时超时，OS 驱动未启动。八份原厂合成树的 UFS 板级数据一致。八项供电引用对应七个稳压器，IOVA 记录没有物理地址。未初始化真机控制器。为单一只读 VirtIO 端点增加来宾 SHNGROOT 分区解析。相同 C++ 解析器已在主机通过 40 份清单及窗口首尾边界检查。构建 51957286952 检出块设备 init 需要显式字典参数，已为内部队列与两个卷设备传入空字典指针。单盘和双盘在不同 MMIO 布局下成功读取并验证 281 个卷数据块，两个卷各自的范围摘要一致。只提供头部时，在发布窗口前拒绝。

### Completion criteria {#storage-completion}

- 严格预链接无未绑定接口，根卷认证、ignition\_blob 返回与 launchd 启动分别有证据

### Current limits {#storage-limits}

- 只验证主机模拟的只读传输和挂载，未启用 UFS。AppleARMPlatform 已绑定。严格检查仍有四处 Image4 缺项。原生认证拒绝，ignition\_blob 与 launchd 未到达

### Next action {#storage-next_action}

- 优先在正式 ESP 复验原厂根卷交接、ignition\_blob 和 PID 1。可用单盘缓存减少复验空间。Image4 四项完整实现后置，严格链接仍待验

### Evidence {#storage-evidence}

- `host`: [主分支 51977619912 重建后复验五次 ESP 和两次 Mu。单盘与双盘均校验相同的 281 个卷数据块，单盘另读一次容器头。认证均返回 80。缺卷对照在数据块读取前返回 2，未执行根认证。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/launchd-exec.json)
  Command: <code>python3 tools/test_userland.py -v</code>. Revision: `a1cb18ad29a32a8b33fa802b11e1e1831f99ae40`.
- `host`: [使用同一构建复跑单盘。临时缓存的两个硬链接均已回收，原件不变，缓存副本为 0 字节。容器摘要和卷内范围不变。原生认证 80，未到达 PID 1。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/userdata-cache.json)
  Command: <code>python3 tools/test_stage6.py -v</code>. Revision: `a52cbf4a31edfcf64051db100485dbdce40ee43c`.
- `host`: [四次 Mu 引导均从存储驱动入口观测到唯一一次 IOFindBSDRoot 和两个卷的首次读取。接盘顺序各两次，范围与 281 个块的单盘对照一致。原始认证错误均为 80，未观察到 PID 1 或 launchd。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/pre-root.json)
  Command: <code>python3 tools/test_stage6.py -v</code>. Revision: `d9f7ffb8d8fe058e8863fc702baaecffa4a9933a`.
- `host`: [原版同构建进程布局通过主机校验。QEMU 默认和逆序双盘共六处采样均只见 PID 0，原始 ioctl 和审计均返回 80，未观察到 PID 1 或用户态入口。另一次顺序观测提前中止，单独记入文档。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/userland.json)
  Command: <code>python3 tools/test_userland.py -v</code>. Revision: `300235c7bee30ea38ea9589e406658c888ef5d5a`.
- `host`: [revision 为 Actions 内核与菜单的源码。用本分支的仿真工具观察 Mu 至 XNU 同次开机，OS 匹配且挂载成功，原生根认证 EAUTH 80 后停机。Stage 6 命令退出 1。未做真机测试。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/qemu-storage.json)
  Command: <code>python3 tools/stage6.py --uefi ../uefi-madrid --bundle ../bundle --upstream ../UniXNU --kernel ../kernel --package ../package --collection ../collection --run ../esp-run --ipsw ../stock.ipsw --os ../OS.dmg --systemos ../SystemOS.dmg --policy ../policy --out ../mu-run</code>. Revision: `1b669e37e6efb211789040cc522622346fb2c84c`.
- `host`: [revision 指 Actions 51950780811 内核与菜单源码。使用本分支只读观测器冷启动，OS 挂载后原厂认证返回 80，initproc 为空，无 ignition\_blob 调用和 EL0 入口。命令退出 1。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/launchd-stop.json)
  Command: <code>python3 tools/stage6.py --uefi ../uefi-madrid --bundle ../bundle --upstream ../UniXNU --kernel ../kernel --package ../package --collection ../collection --run ../esp-run --ipsw ../stock.ipsw --os ../OS.dmg --systemos ../SystemOS.dmg --policy ../policy --observe-queues --observe-publication --systemos-first --out ../mu-init</code>. Revision: `9661f07eb2d857bc9ffb60c76eca3e404476faab`.
- `host`: [revision 指 Actions 51950780811 的内核和菜单源码。Mu 冷启动，原厂根认证返回 80 后两个解压类型均已登记，当前未观测到实际文件解压、ignition\_blob 或 launchd。退出 1。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/compression.json)
  Command: <code>python3 tools/stage6.py --uefi ../uefi-madrid --bundle ../bundle --upstream ../UniXNU --kernel ../kernel --package ../package --collection ../collection --run ../esp-run --ipsw ../stock.ipsw --os ../OS.dmg --systemos ../SystemOS.dmg --policy ../policy --observe-queues --observe-publication --systemos-first --out ../mu-compression</code>. Revision: `9661f07eb2d857bc9ffb60c76eca3e404476faab`.
- `host`: [使用构建 51959572703 的 16 KiB 内核、符号参考及菜单，五次 ESP 验证通过。Mu 单个只读端点 282 次请求，含一次封装头读取。卷内读取范围摘要与双端点对照相同，原厂根认证均为 80。未进入用户空间，Stage 6 命令退出 1。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/guest-userdata.json)
  Command: <code>python3 tools/stage6.py --uefi ../uefi-madrid --bundle ../bundle --upstream ../UniXNU --kernel ../kernel --package ../package --collection ../collection --run ../esp-run --ipsw ../stock.ipsw --os ../OS.dmg --systemos ../SystemOS.dmg --policy ../policy --guest-userdata --observe-ranges --out ../mu-guest</code>. Revision: `6bd1bc60a373af9f7d4f6b2636005d1f34cb4fa9`.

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

Collect evidence using the next action.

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

Collect evidence using the next action.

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

Collect evidence using the next action.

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

Collect evidence using the next action.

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

Collect evidence using the next action.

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

Collect evidence using the next action.

## Image assembly {#packaging}

`host-verified`

### Hardware and dependencies {#packaging-inputs}

- 两份固定 OTA 前缀，madrid\_defconfig 和同一提交的内核、符号参考及 EFI 组件

### Configuration {#packaging-configuration}

- OTA 仅离线还原 11 个分区。QEMU ESP 独立组装原厂 D93AP 依赖与本地 16 KiB 内核

### Procedure {#packaging-procedure}

- 校验操作及最终分区摘要并解码镜像头。核对独立的设备、主框架、组件提交和三个归档，严格模式报告与 QEMU 诊断逐项对照

### Development findings {#packaging-findings}

- boot 内核体相同，vendor\_boot DTB 偏移有差异。上游 stage-esp.py 将 ADT、缓存与内核同目录放置。对照 D93AP 与 J820AP 两版的调用结构、消息编号和缓冲区长度，要求输出集合的 AppleARMPlatform 导入指向 Madrid IORPC 客户端且保留指针属性。存储配置单独复核 APFS、看门狗的 9 个指针槽和读写锁入口。扩展 fixture 后完整重算，确认 IOStorageFamily、APFS、AppleImage4 匹配规则不变。离线解包与 UFS 清单复用同一 libfdt 入口，按原始 DTBO 和基础 DTB 的 SHA-256 重放八次覆盖。

### Completion criteria {#packaging-completion}

- 两版 OTA 输入可重复核验。KPI 缺口和报告点相符，未执行任何未实现调用

### Current limits {#packaging-limits}

- 诊断集合含不可返回的报告点，不能用作系统发布或手机启动包

### Next action {#packaging-next_action}

- 真机打包需独立评估入口与内存边界

### Evidence {#packaging-evidence}

- `host`: [Ubuntu 构建菜单及 DarwinBoot，macOS 构建 DEVELOPMENT 内核和 RELEASE-LTO 参考。原厂集合仅在本地使用](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/51762265408)
  Command: <code>./unixnu build package</code>. Revision: `3f070a94aae62e228eb11efdd8e2e02e70f46057`.
- `host`: [主机编译实际客户端并验证调度、返回值与错误。D93AP 重新组装后客户端目标和指针属性正确，严格报告仅余四处 Image4 导入。诊断集合的八核 QEMU 测试通过，未接系统盘。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/d93-platform-rpc.json)
  Command: <code>python3 tools/test_platform_rpc.py</code>. Revision: `1d3f3b1065a6ca2c4482bc27788a83d41fbafe66`.

## Diagnostics {#diagnostics}

`host-verified`

### Hardware and dependencies {#diagnostics-inputs}

- 原厂 IPSW 和上游未修改的 unixnu.ipsw

### Configuration {#diagnostics-configuration}

- 使用新临时目录，禁止复用历史提取缓存

### Procedure {#diagnostics-procedure}

- 整包匹配后调用 Ipsw.extract，按清单检查每份输入并核对 OS 和 SystemOS 的信任缓存归属

### Development findings {#diagnostics-findings}

- 旧整包摘要字段与上游按文件名查表的接口不兼容。归档摘要单独核对，四项启动成员由 Ipsw.extract 提取并核验。再以只读 ZIP 流核对两份 .aea 文件的 SHA-256。另查两个完整逻辑磁盘与 Erase、Upgrade 清单的四项 SHA-384 比对。ESP 重新提取两份缓存，核对所有文件摘要，按独立冷启动记录入口、中断和调度。第 8 次调度亦可能处在处理器首次激活。改在首次时钟后的首次 machine\_switch\_context 校验 x0 与 x2 的互异性和可读性，另查分派轨迹和第 17 次时钟后的 ESP。存储诊断复用同一组构建摘要和严格报告验证，并对带两个必要驱动参数的命令行单独比对。新增板级 UFS 引用测试，重复 phandle、参数宽度错误、目标不符及混入物理预留均被拒绝。

### Completion criteria {#diagnostics-completion}

- 原厂输入通过，摘要错误、解包身份错误及缓存配对错误在主机检查被拒绝

### Current limits {#diagnostics-limits}

- 只能说明文件和元数据相符，不能证明 Image4 或根卷认证

### Next action {#diagnostics-next_action}

- 启动下一阶段前复核原生认证、Image4 返回与首个用户态入口

### Evidence {#diagnostics-evidence}

- `host`: [主机实测整包及四成员均匹配 D93AP 24A446。工具未启动设备。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/tools/check_inputs.py)
  Command: <code>python3 tools/check_inputs.py --upstream ../UniXNU --ipsw ../iPhone17,1_27.0.1_24A446_Restore.ipsw</code>. Revision: `4a9aab78c1f42c1819ad8e994da7743e4ad1e14a`.
- `source`: [从 dyld 栈取得主映像头，检查 EL0 首条指令完成与原始文件内容。D93AP 原厂 launchd 的 LC\_MAIN 偏移是 0x18458，十项直接依赖均有 SystemOS 缓存映射。当前只有离线文件和未到达用户态的 QEMU 证据。](https://github.com/UniXNU/UniXNU/blob/ef97191f9624513d043f72de91f778d8e3f4f3d3/scripts/qemu-entry/gdb-stop.py#L842-L872)
- `source`: [主机在提供方登记后交出观测控制，复用真实根查找停点。进程采样和驱动观测在同一次冷启动中完成。](https://github.com/Logic-Studio/uefi-madrid/blob/91cdbc4053a96deaffdf0095c614d9ca30df38b1/tools/xnu_chain.py#L130-L195)
- `source`: [根据 XNU 版本 3 注册表布局，在 16 KiB 来宾中核实类型 4 与 14 的 fetch 字段均非空。仅比较集合链接入口的 32 字节，不调用或追踪来宾函数指针。](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/bsd/sys/decmpfs.h#L263-L275)
- `source`: [进程唯一标识和原父进程身份由 proc\_ro 提供。独立样例与 b295cb9 的 16 KiB arm64e 归档均已导出字段宽度和偏移。全局 initproc 只读取是否为空，另核对内核自身的两次进程查找与 PID 1 身份。](https://github.com/apple-oss-distributions/xnu/blob/ac9718fb1af618d5ce8678d0dc6e8a58f252216f/bsd/sys/proc_ro.h#L69-L77)
- `host`: [两个构建均定位四个 load\_init\_program\_at\_path 调用和一处直接 \_\_mac\_execve 调用。四次 Mu 双卷启动和独立缺卷组都未进入候选路径。正向协议只在主机测试中覆盖。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/launchd-exec.json)
  Command: <code>python3 tools/test_userland.py -v</code>. Revision: `a1cb18ad29a32a8b33fa802b11e1e1831f99ae40`.
- `host`: [原厂 launchd 的 705 项与 xpcproxy 的 196 项导入均命中指定库或其重导出。52 个程序的 40144 个普通必需名称均定位，11 条弱引用未命中，另有 44 条动态查找。未验证运行时绑定。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/launchd-symbols.json)
  Command: <code>python3 tools/test_userland.py -v</code>. Revision: `424c08e13b2b170bba2da3aeadaa0ce288be10d7`.
- `host`: [核对 4697 个缓存映像和独立库。launchd 与 xpcproxy 分别可达 50 和 41 个必需库。52 个起点的 33783 条必需引用均定位，34 条弱引用涉及 19 个未定位名称。未执行来宾程序。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/launchd-closure.json)
  Command: <code>python3 tools/test_userland.py -v</code>. Revision: `1681845648db6051229a7950868180e193185b26`.
- `host`: [729 条原厂服务声明与对应 plist 的身份和程序相符。选取 50 个候选程序及 launchd、xpcproxy，1371 项必需直接引用均可定位。连同 dyld 共核对 53 个文件的 31814 个原始代码槽和静态缓存条目。只验证文件完整性。](https://github.com/Logic-Studio/UniXNU-madrid/blob/9683ba39018ce8dc515913a2d5a6fb4beec77f66/evidence/launchd-jobs.json)
  Command: <code>python3 tools/test_userland.py -v</code>. Revision: `300235c7bee30ea38ea9589e406658c888ef5d5a`.

</div>
