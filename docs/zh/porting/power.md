# DSP、音频与电源驱动

先完成[平台内存、中断和 DMA](/zh/porting/platform)。分别实现传输层、设备协议和 OS 服务。
按硬件与固件接口选择下面的源码参考，每一步都对应具体接口或可观察结果。

## 1. 确认目标接口

从目标 DTS、固件源码和厂商驱动收集以下输入：

| 功能 | 输入 | 实现产物 |
| --- | --- | --- |
| DSP | 固件/PAS ID、内存预留、邮箱中断、共享内存布局、时钟和电源归属 | 固件加载器和消息传输 |
| 音频 | codec/功放 ID、总线、时钟、路由、DSP 拓扑、支持格式和 OS 音频 ABI | 端点配置、流引擎和 OS 服务 |
| 电池 | 电量计或固件协议、属性 ID、单位、电流符号和通知消息 | 测量值解码器和 power-source 服务 |
| 电源 | 时钟域、OPP 表、稳压器、固件投票和温控限制 | 调用相应控制器接口的板级策略 |

在[固件清单](/zh/porting/device-repository)中记录每个二进制的来源和版本。
直接连接 I2C 电量计的板型实现该芯片的寄存器协议，使用 DSP 电池管理器的板型实现其消息协议。
先确定传输方式，再选择参考代码。

## 2. 实现 DSP 传输 {#dsp}

| 源码 | 阅读内容 |
| --- | --- |
| [AdspProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/AdspProbe.cpp) | 固件加载、SMEM、SMP2P、GLINK、邮箱和资源初始化 |
| [ShengAdsp.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengAdsp.h) | `ShengAdspClient`、通道注册和发送队列 |
| [LegacyDisplayProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/LegacyDisplayProbe.cpp) | DSP 与消费者的初始化顺序 |

链接的文件提供 Qualcomm GLINK 集成参考。使用该接口时：

1. 按目标硬件适配固件认证、预留内存和电源投票。打开通道前，先建立邮箱和 ready/crash 通知路径。
2. 实现 `ShengAdspClient` 的通道状态和接收回调。回调运行于 DSP 线程，应将收到的字节复制到
   有界队列，再唤醒消费者工作循环。请求处理和等待放在消费者侧。
3. 调用 `sheng_adsp_channel(name, intent_size, intent_count, initiator, callbacks, context)`
   注册目标通道。通道名、接收缓冲大小和打开方向采用目标服务协议的定义。
4. 处理 `sheng_adsp_send` 返回值：`0` 表示已入队，`-1` 表示队列已满或消息过长，`-2` 表示参数错误。
   参考 API 的消息上限是 `SHENG_ADSP_MAX_MESSAGE`，即 560 字节。
   更大消息的服务需要相应的传输和接收缓冲支持。
5. 断开时取消请求，使远端句柄失效；重连后重新协商通道并恢复订阅，再恢复消费者。

**结果：** 通道能够打开、完成一次有超时的请求/响应、报告失败并重连。
用[日志抓取](/zh/porting/log-capture)保存通道名称和响应字节。

## 3. 实现音频流 {#audio}

Qualcomm AudioReach/GPR 固件按执行顺序参考以下源码：

| 源码 | 用途 |
| --- | --- |
| [ShengGpr.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengGpr.h)、[ShengAudioReach.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengAudioReach.h) | 包头、APM 就绪查询、graph 打开与配置、内存映射、PRM 投票和时钟 |
| [AudioProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/AudioProbe.cpp)、[ShengCs35l43.c](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengCs35l43.c) | 通过 I2C 配置功放、graph 启动、周期缓冲区流程、codec SoundWire 启动、麦克风采集 |
| [ShengAudioService.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengAudioService.cpp)、[ShengAudioPlugIn.c](https://github.com/UniXNU/UniXNU-sheng/blob/main/hal/ShengAudioPlugIn.c) | 供系统音频服务使用的音频服务及其插件 |
| [Linux q6apm.h](https://github.com/torvalds/linux/blob/v6.12/sound/soc/qcom/qdsp6/q6apm.h)、[q6apm.c](https://github.com/torvalds/linux/blob/v6.12/sound/soc/qcom/qdsp6/q6apm.c) | 图生命周期、内存映射和读写请求 |
| [Linux audioreach.c](https://github.com/torvalds/linux/blob/v6.12/sound/soc/qcom/qdsp6/audioreach.c)、[topology.c](https://github.com/torvalds/linux/blob/v6.12/sound/soc/qcom/qdsp6/topology.c) | 模块配置、图连接、媒体格式和端点参数 |
| [Linux q6apm-dai.c](https://github.com/torvalds/linux/blob/v6.12/sound/soc/qcom/qdsp6/q6apm-dai.c) | `q6apm_dai_prepare`、流事件和周期缓冲区数据流 |

Linux 提供协议和流生命周期参考。使用选定 XNU 的接口实现其中的分配、调度、DMA 和完成通知，
复用代码时保留相应源码许可证。

1. **打开并识别服务。** 确认目标固件的 GPR domain、port、包大小和 opcode，用 token 匹配响应。
   先完成就绪查询，验证第一条协议交互。
2. **描述一条完整路由。** 为一个播放或采集端点记录图/子图 ID、模块实例 ID、连接、codec 端口、
   功放配置、时钟和声道映射。这些值来自目标固件拓扑和 codec 驱动。
   实现该路由的寄存器操作和上电顺序。
3. **实现图命令。** 参考 `q6apm_graph_*` 实现打开、配置、准备、启动、停止和关闭。
   检查每个响应，将图 ID 和状态保存在所属流中。后续操作失败时释放已经创建的对象。
4. **实现缓冲路径。** 分配 DSP 可访问的周期缓冲区，通过固件协议映射，设置 PCM 格式与声道映射，
   再准备并启动图。播放通过相当于 `q6apm_write_async` 的操作提交，采集通过 `q6apm_read` 提交空缓冲。
   完成时同步缓存、更新流位置并复用已完成的缓冲。解除映射和关闭图前，先停止未完成工作。
5. **接入 OS 服务。** 从选定 kernelcache 和框架中确认音频 provider、必需方法、请求布局、
   映射内存类型和完成通知。按[内置驱动集成](/zh/porting/driver-development#compile-against-the-kernel-abi)记录这些 ABI 输入。
   将格式选择、启停、位置和缓冲完成接到流引擎，仅发布端点已经实现的格式和路由。
6. **验证路由。** 播放已知 PCM 信号或录制已知输入，检查声道顺序、采样率、流位置和缓冲内容。
   重复启停，检查缓冲耗尽、超时和 DSP 重启。直接流路径成功后，再验证 OS 应用的播放或录音。

在 SM8550 上，以下固件细节决定通路能否启动：

- DSP 接收的缓冲区地址是 32 位地址，高 32 位放流索引（`0x1001 & 0xf`）。周期缓冲区要放在 4 GiB 以下。
- DSP 先提供小的 GLINK intent，请求后再给大的。远端 intent 表满时也要保留新给的 intent。
- PRM 请求从 PRM 自己的端口发出，使用 PRM 时钟 ID；TX core 时钟是 `0x30c`，不是设备树里的编号。
- VA macro 和 TX macro 都要打开 TX SoundWire master 的时钟门控。
- CoreAudio 假定 host clock 为 24 MHz。时基为 19.2 MHz 时，音频服务在启动时修正 CoreAudio 的这个常量，否则音频服务器的 IO 周期会长 25%，播放和录音都会卡顿。

**结果：** 一条完整路由传输 PCM 数据、报告进度并释放资源。
保存路由描述、格式、流计数和采集结果。下一端点使用自己的路由配置和观察记录。

### 麦克风采集 {#microphone}

采集路由在上面的流步骤之外，还需要 codec 和 SoundWire 链路。

1. **给 codec 上电。** 释放复位并打开供电。投票 TX 和 VA macro 时钟，再打开两者的
   门控：SM8550 上 VA macro 也门控 TX SoundWire master。
2. **建立 SoundWire 链路。** 启动 TX master，等待 codec 枚举。配置前先读取厂商和器件 ID。
3. **配置模拟通路。** 选择麦克风输入、偏置和 ADC，设置 ADC 增益，再把 ADC 映射到
   codec 数据端口和通道。
4. **配置数字通路。** 把 master 端口接到读取它的 TX decimator，再把 decimator 接到
   DSP graph 使用的 codec DMA 接口。
5. **读取缓冲区。** 通过读请求排队采集缓冲区。每个应答带有字节数和偏移，只取这些
   字节；周期不满是正常的。
6. **发布输入。** 直接采集已知声音成功后，再发布输入流。

参考路由见 [AudioProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/AudioProbe.cpp)：

| 阶段 | 参考取值 |
| --- | --- |
| Codec | WCD938x，复位 gpio108，供电 ldob15，TX master（0x6d30000）上的 SoundWire 设备 1 |
| 模拟 | AMIC3、micbias 3、ADC2 |
| 链路 | codec 数据端口 1 通道 2 到 master 端口 2 |
| 数字 | TX decimator 0 读取 SWR_MIC1，codec DMA TX3 |
| 格式 | 单声道，48 kHz |
| iOS | HAL 插件的输入端口；iOS 只在 Thunderbolt 传输类型下接受它 |

用 `audio=4` 检查采集，它在启动时读取两秒：`[mic]` 和 `[mic capture]` 日志行
给出返回的周期、字节数、非零样本比例和峰值。随后在应用中录音并读取 `[audio-io]`。

## 4. 实现电池状态上报 {#battery}

| 源码 | 用途 |
| --- | --- |
| [ShengBattmgr.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengBattmgr.h)、[ShengBattmgr.c](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengBattmgr.c) | 请求/响应格式、刷新状态机和单位转换 |
| [ShengBattery.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengBattery.cpp) | `IOPMPowerSource` 属性、工作循环、计时器和通知处理 |
| [BatteryProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/BatteryProbe.cpp) | 类注册与服务启动 |
| [XNU IOPMPowerSource.h](https://github.com/apple-oss-distributions/xnu/blob/xnu-10063.141.1/iokit/IOKit/pwr_mgt/IOPMPowerSource.h) | power-source 属性设置与状态发布 API，使用时匹配选定 XNU 版本 |
| [Linux qcom_battmgr.c](https://github.com/torvalds/linux/blob/v6.12/drivers/power/supply/qcom_battmgr.c) | Qualcomm 电池管理器协议变体和属性处理 |

1. 实现目标电量计读取或固件请求。使用参考 PMIC GLINK 协议时，接收值前核对 owner、消息类型、
   opcode、属性 ID 和响应长度。每次保留一个未完成请求，处理其超时后再推进刷新周期。
2. 分别保存有效读数与缺失/失败状态。实现包含电池存在、外接电源、充电状态、容量、电压、电流、
   温度和剩余时间的快照，记录每项原始值到 OS 值的转换。
   参考实现将电压/电流从微单位转换为毫单位，将以 0.01% 为单位的容量值转换为百分比，将秒转换为分钟。
   使用前确认目标协议的单位和充电电流符号。
3. 使用选定 XNU 头文件继承 `IOPMPowerSource`，创建工作循环、响应队列和请求/刷新计时器。
   将收到的消息交给解码器，在快照完整后更新属性。
4. 初始有效属性准备好后调用 `registerService()`，后续变化调用 `updateStatus()`。
   电池存在、外接电源和充电状态应与容量及测量值一致。按目标 OS 属性定义填写适配器信息。
5. 订阅变化通知并安排周期刷新。传输断开时取消请求，在驱动中将读数标为过期；
   刷新成功前，按选定 OS 的规则处理不可用数据。
6. 将原始读数和发布属性与目标电量计或原厂系统读数比较。验证插拔电源、充放电、响应超时和服务重启。
   分别检查协议响应与 OS 可见更新。

**结果：** OS 收到单位明确、及时更新的测量值。
固件负责充电控制时保留其所有权，驱动实现测量值发布。
主机控制的充电器需要独立的控制协议、限值和温控策略。

### sheng 的 PD、PPS 和 MiPPS {#sheng-charging}

Sheng 的 DSP 电池管理器负责 PD/PPS 合约、充电泵、电流限制和温度调节。`package/ShengChargeAuth.c` 使用 HMAC-SHA256 认证两个电量计，再认证提供 SVID `0x2717` 和有效 PDO2 的小米充电器。USB 请求将数据角色切换为 host。认证在每次连接时运行一次，与电池管理器共用串行请求队列。

Linux 工具通过小米 `qcom-battery` sysfs 接口运行同一份 C 状态机。在匹配的 Linux 内核中准备 Python 3、C 编译器和 C 头文件，从 sheng 设备仓库运行：

```sh
python3 scripts/charge-sheng-linux.py --out charge-before.json
sudo python3 scripts/charge-sheng-linux.py --authenticate --out charge-auth.json
```

采集内容包括充电器标识、认证状态、PD/PPS 属性、两个充电泵和电池测量值。使用相同充电器、线缆、电量和温度，与 macOS `log-power=1` 的充电日志比较。主机协议检查覆盖认证和连接变化，实际协商功率需要连接充电器测量。

#### 在 sheng 的 iPadOS 27 上判断电池是否充入电量 {#sheng-ipados-charge}

接入 USB 后，外部供电可能只够承担部分系统负载，电池仍会放电。在同一次连接、同一电量来源下，对照
`ExternalConnected`、`IsCharging`、电池净电流 `ShengBatteryCurrentMA`（正值表示充入）
和 `ShengChargeRawMAH` 的变化。普通下行端口（SDP）供电时，净放电超过 50 mA 会立即清除
`IsCharging`。若 DSP 报告正在充电，但连续三次净电流不大于零，也会清除此标志。缺少状态或电流读数时，驱动不会判为正在充电。

驱动连续两轮读取两套双电芯属性，并与独立的电量百分比核对。`ShengChargeABI` 表示匹配的属性布局，不能据此确认 DSP 固件版本。

| 值 | 两个电芯的剩余容量和满容量属性 | 键盘盖属性 | 板级写入 |
| --- | --- | --- | --- |
| 0，未知 | 读数不全、超出合理范围或无法唯一匹配 | 暂缓 | 等待唯一匹配 |
| 1，OS1 | `86/87`、`9e/9f` | `dc` | 使用 OS1 编号，禁用 `smart_chg` 操作 |
| 2，7.3.4 | `8a/8b`、`a6/a7` | `e4` | 沿用原编号，支持 `smart_chg` |

属性编号均为十六进制。驱动按满容量判断两个电芯使用 mAh 还是 µAh。双电芯数据无效时，查看独立的电量百分比和电量计数器。`ShengGaugeValid` 变化后需要重新分段比较。

- 首次 UCSI 复位默认等待一轮电池刷新完成，最早在 250 毫秒后执行，最长等待 1500 毫秒。显式指定的 `ucsi-delay` 以秒为单位，设为零也生效。
- 只有电脑端口的各项读数一致时才允许请求输入电流上限。请求不超过端口报告的最大值，SDP 最高 900 mA，充电下行端口（CDP）最高 1500 mA。`usb-sdp-ma=0` 将 SDP 限流交给固件。PD/PPS、OTG 反向供电和输入挂起时均不发送此请求。
- `ShengChargeGuard` 为 1 或 2 时暂停主机侧协商。进入协商时的温度阈值为 44 °C，验证后为 45.5 °C。温度降至 41 °C 或以下且读数有效并大于零后解除。供电合约、充电泵和硬件温控仍由 DSP 管理。
- 值为 3 表示电量低于 95% 且长时间没有增长。持续低电流或非充电状态时观察 180 秒，其他情况观察 360 秒。容量增加 15 mAh 或电量增加 0.20 个百分点即重新计时。触发后仅清除充电指示，不强制重新协商供电。

对比墙充与电脑供电时，在同一次开机内接回电脑，读取 `ShengChargeHistoryV1`。内存最多保存 64 行，每行 72 字节。
跳过序号为零的行，按序号排序，再按连接编号、端口、属性布局和电量来源分段。`package/ShengChargePolicy.h`
中的 `ShengChargeRow` 定义了各个有符号 32 位字段。缺失的测量值记为 `INT32_MIN`，未知的在线状态记为 −1。

`ShengPDVerified` 是固件报告的状态。`ShengMiPPSVerified` 表示主机完成了认证交互，且写入 PD 标志已收到成功应答。适配器标称功率和单个 USB 电流读数都无法证明总充电功率，验收快充时需独立测量输入功率。

在 sheng 设备仓库中运行离线检查。

```sh
python3 scripts/check-charge-policy-host.py
python3 scripts/check-battery-host.py
python3 scripts/check-charger-auth-host.py  # 需要 macOS CommonCrypto
```

### sheng Linux 充电读取镜像

充电读取镜像包含 Linux 7.3.4、静态程序 `sheng-charge`、ADSP 固件和驱动模块依赖。
在主机上构建：

```sh
python3 ../UniXNU-sheng/scripts/prepare-linux-charge-reader.py \
  --unixnu . --busybox /path/to/static-aarch64-busybox \
  --out /path/to/sheng-linux-charge.img
```

平板进入 fastboot 后，在主机启动充电器测试：

```sh
python3 ../UniXNU-sheng/scripts/run-sheng-charge-test.py \
  --serial SERIAL --reader /path/to/sheng-linux-charge.img \
  --out /path/to/charge-capture
```

加入 `--snapshot` 可保持电脑连接，采集当前电源和电池读数。

主机启动读取镜像，显式运行 `/bin/sheng-charge-setup` 加载充电模块，并等待电池管理服务
成功响应属性读取，最长 30 秒。认证使用与 macOS
相同的 `ShengChargeAuth.c` 状态机，在独立会话中忽略 SIGHUP，标准输入重定向到
`/dev/null`，输出写入 RAM 文件。按照主机提示接入 PD 充电器，保持 140 秒，再于提示的
时限内接回电脑。

主机读取 `charge.log`、`charge-console.log`、内核日志及程序退出状态，执行 `rebootbl`
并确认 fastboot。`result.json` 记录认证和设备返回结果。主机总时限为 270 秒，读取镜像
在加载充电模块之前启动独立的 300 秒返回定时器。

加载 ADSP 模块前，`/bin/sheng-charge --arm-fastboot` 通过当前设备树定位 SDAM 重启原因
单元，将偏移 `0x48` 的位 7:1 写为 bootloader 值 2，保留位 0，并读回验证。验证失败时
执行 `rebootbl`。内核使用 `panic=5` 和 `qcom_scm.download_mode=off`，panic 重启路径
保留预先写入的 bootloader 原因。

采集内容包含燃料计、适配器和充电泵读数。小米属性位于 `pmic_glink.power-supply` 辅助
设备的 `xiaomi` 目录，工具自动查找该路径。

## 5. 实现调频与电源操作 {#power}

阅读 [CpuFreqProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/CpuFreqProbe.cpp) 的 EPSS LUT 和 CPU/L3 工作点访问、[QcomRpmh.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/QcomRpmh.h) 的资源投票，
以及 [ShengPlatformPower.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengPlatformPower.cpp) 的 OS 平台电源集成。这些实现供对应 Qualcomm 硬件接口参考。
[GpuPowerProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/GpuPowerProbe.cpp) 包含 GPU 调频。

1. 将 CPU affinity 映射到性能域。读取目标 LUT、参考时钟和使能状态，按该控制器编码换算频率。
2. 实现工作点请求和状态回读，按规定顺序执行目标稳压器、互连和温控要求。
3. 为外设电源投票明确所有权和引用计数。停止依赖的 DMA 和中断后再释放资源。
4. 接入选定 OS 电源回调。休眠/唤醒时保存所需状态，恢复时钟与映射、重新使能中断，再恢复消费者。
5. 在负载下测量频率，然后在依赖驱动运行时逐项验证外设转换和恢复。

SM8550 上的调频输入：

- CPU：每 16 ms 读取调度器记录的各 CPU 空闲时间。频域跟随其中最忙的 CPU，留 1.25 倍余量，连续四个较闲的窗口后才降频。
- GPU：读取 GMU XO 忙碌计数器，按让 GPU 约一半时间忙碌的档位通过 HFI 投票，同时投该档位的带宽。
- 触摸：收到触摸报告后，P 频域和 GPU 保持最高档，直到最后一次报告后 1 s（`cpufreq-boost-ms`、`gpu-dcvs-boost-ms`）。
- 帧：最近 4 个窗口中有 2 个有 GPU 提交时，所有 CPU 频域在 300 ms 内不低于各自最高档的 60%。GPU 从空闲降频后恢复工作时，50 ms 内以当前频率的两倍运行，至少 578 MHz。
- fence 等待：等待者睡眠到 fence 中断为止，最长 1 ms（`gpu-pause-us`），不再轮询。

**结果：** 频率请求和电源转换产生可观察效果，并保持依赖设备正常运行。

### Sheng CPU 频率快照 {#sheng-cpufreq}

包含板级 `CpuFreqSnapshot.h` 接口的内核提供本地用户可读的只读快照：

```sh
sysctl -n kern.unixnu_cpufreq
# 每秒读取四次；按 Ctrl-C 停止。
while :; do sysctl -n kern.unixnu_cpufreq; sleep 0.25; done
```

`cpufreq=4` 每个 governor 窗口更新缓存，标称间隔为 16 ms。模式 1-3 随板级日志
轮询更新，`busy_valid=0`。读取时在 governor 锁内复制缓存，解锁后格式化；读取路径
不访问 MMIO、不投频率、不导出诊断、不做存储 I/O。快照独立于 `diag`、`gpu-trace`
和 `diag-export`。

| 行或字段 | 含义 |
| --- | --- |
| `version=1`、`available`、`sequence` | 文本格式版本、是否已有样本、样本序号。探针初始化前 `available=0`，此时频率和负载字段不可用。 |
| `sample_ns`、`age_ns`、`interval_ns` | 换算为纳秒的 Mach absolute 采样时间、读取时的样本年龄、governor 负载窗口长度。序号不变而年龄持续增加表示采样停止；`available=1` 时仍须检查年龄。 |
| `mode`、`busy_valid`、`touch_boost`、`frame_floor` | 配置模式、是否已采负载、当前 governor 触摸 boost 和帧频率下限标志。 |
| `d0`、`d1`、`d2` | EPSS 调频域：CPU0-2 A510/E；CPU3-6 A715/A710/P；CPU7 X3/P。这是三个频率域；XNU 将这些核归入 E/P 两类调度组。 |
| `mapped`、`enabled`、`ready` | MMIO 是否映射、采样时硬件是否使能、governor 档位表是否就绪。未使能或未映射域的当前状态和投票无效；模式 1-3 也为 `ready=0`。 |
| `state_khz` | EPSS domain-state 寄存器换算的 kHz。空闲时可下降；这是硬件状态观测，不是周期计数器测频或性能分数。 |
| `vote_khz`、`vote_valid` | 最近一次软件频率请求，仅在 `vote_valid=1` 时有效，与 `state_khz` 分开判断。 |
| `busy_pm`、`cpu_busy_pm` | 窗口内域中最忙 CPU、以及 CPU0-7 的利用率，单位千分比，1000 表示 100%；仅在 `busy_valid=1` 时有效。 |
| `lut_min_khz`、`lut_max_khz` | 原始非 turbo LUT 上下界，不含配置的 floor/cap；在域首次使能时缓存。 |
| `min_khz`、`max_khz` | 经过 floor/cap 筛选的 governor 档位表上下界，表建立前为零；不保证硬件能持续运行在最高档。 |

接口需要构建包含板级修改的内核，并启动该内核后才能读取。设备仓库的
`scripts/check-cpufreq-snapshot-host.py` 使用模拟寄存器验证采样及有界输出；实际
EPSS 数值、开销和持续频率需要实机验证。调整调度策略前，将 boot 标识、负载、
序号/年龄、频率和利用率放在同一轮记录中。

### 原始 LUT 缓存与受门禁控制的 turbo {#sheng-cpufreq-boost}

运行配套内核后，按二进制保存 LUT，再从设备源码目录运行解码器：

```sh
sysctl -b kern.unixnu_cpufreq_lut > sheng-cpufreq-lut.bin
python3 scripts/decode-cpufreq-lut.py sheng-cpufreq-lut.bin
```

ABI v2 包含三个频域，每个已采集频域保留全部 40 个原始行、采集/启用
标志和第一组相邻相同频率的后一个行索引。重复索引只供分析，不会令
解码器丢弃后续行，也不证明硬件表终止位置。读取仅复制锁保护的缓存，
不执行实时 MMIO 或调频。source-storage builder 将 CpuFreqSnapshot.h
纳入输入哈希，ABI 头变化会使对应增量产物失效。

Governor 将末尾单核 turbo 行与普通档位分开。已核验 sheng LUT 的
域 2 提供 3187200 kHz，普通上限为 2956800 kHz；cpufreq-cap 同样限制
turbo。触摸 boost 和帧频率下限仅使用普通档位。Turbo 要求
cpufreq-boost=1、负载至少 900‰、ThermalProbe 就绪、温度有效，且没有
thermal-over 或 LMh 拒绝；硬件状态低于前次投票的 80% 也会拒绝。
Boost 期间触发限制会立即回落普通档位。

通用实现初始关闭，配套 sheng macOS 的 BootWatchdogPolicy.c 通过
内建 cpufreq-boost=1 开启；显式 cpufreq-boost=0 可关闭。
cpufreq-boost-max-c 默认 85°C，限制在 50..105°C；
cpufreq-boost-resume-c 默认低七度，并必须低于上限。降至回差阈值
或以下才解除温度锁存。未显式选择 thermal 时，开启 turbo 会启用
只读温度采样；显式 thermal=0 会令 turbo 因温控未就绪而被拒绝。

文本快照新增 boost_enabled、boost_khz、boost_active。boost_active
表示软件投票，不等于持续实测频率。保存的 cf2 / macOS 27.3 日志
确认投票 3187200 kHz 和保护回退，但对应满载硬件采样仍是
2956800 kHz；sc2 确认策略启用并识别 turbo 档。这些证据证明请求和
保护路径，不证明持续运行 3.1872 GHz 或性能收益。

运行设备 scripts/check-cpufreq-snapshot-host.py 检查十种生产快照/
governor 场景和 ABI v2 解码。实机资格化应同时记录 boot ID、负载、
软件投票与硬件状态。

### Sheng 平台睡眠

`platform-sleep=1` 选择板级 XNU 睡眠 hook 和 ArmCpu 挂起路径。辅助 CPU 通过
PSCI CPU_OFF 关闭，启动 CPU 等待开盖、电源键或 `platform-sleep-wake-after=<秒数>`
指定的期限。被拒绝的中断会被确认，唤醒后恢复保存的中断使能状态。睡眠期间，板级
回调每 10 秒喂一次已接管的固件看门狗。

开盖或按电源键会请求完整唤醒。背光等待两帧显示后恢复，最长等待 1500 ms；没有帧计数时
等待 600 ms。触摸板报告间隔超过 60 ms 时重新建立触点位置。合盖时释放屏幕触点，
后续触摸报告在开盖后恢复。

[设备记录](https://github.com/UniXNU/UniXNU-sheng/blob/main/porting.toml)
列出了这些路径的构建检查和设备验证证据。

## 6. 构建并验证接口

按[驱动接入步骤](/zh/porting/drivers#build-integration)加入源码、ABI 绑定、初始化调用和归档输入。
参考 [build-gop-legacy-display.py](https://github.com/UniXNU/UniXNU-sheng/blob/main/scripts/build-gop-legacy-display.py) 中 DSP、电池服务和音频探测的编译方式，以及 [LegacyDisplayProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/LegacyDisplayProbe.cpp) 中的调用顺序。
为目标选择满足平台、传输和 OS 依赖的初始化时机。

选定目标后，从主仓库运行：

```sh
./unixnu status --json
./unixnu kernel
./unixnu payload
./unixnu bootimg
```

构建前准备选定 OS 和[本地输入](/zh/reference/configuration#local-build-inputs)，
使用目标文档中的启用参数。在[适配记录](/zh/porting/records)中保存协议响应、图或服务发布、
数据流和重启行为，再继续[启动验证](/zh/porting/bring-up)。

### 热快照与内存带宽投票

板级代码通过 IOLock 发布完整热采样，拒绝未知 LMh 状态以及超过
max(1秒，三个采样周期)的样本。LMh pending 使用 EPSS GT_IRQ_STATUS bit 2 确认。

governor 模式默认启用内存投票，可用 `cpufreq-mem-bcm=0` 关闭。
负载选择 MC0/SH0 档位，升档立即执行、降档延后。`cpufreq-e-min` 设置
E域下限，默认768 MHz。文本快照中的L3和mem_bcm是缓存投票状态，并非实测带宽。

BCM以RSC IRQ状态，或控制器idle加各命令完成状态确认完成。有限等待结束后，
governor仍保留共享apps-SMMU锁，在后续窗口继续检查；确认后才发布保存的目标档位
与投票值，再按当前负载调整。缺少所有权接口时拒绝投票。硬件永久不完成时会
继续持锁并阻塞其他共享调用方，恢复机制需另行实机验证，不能以经过时间或启动成功
推断请求已完成。

在设备树运行 `python3 scripts/check-cpufreq-snapshot-host.py`。回归包含共享
所有权、未完成/延迟完成和零档释放；主机模拟不能替代实机压力与睡眠唤醒检查。
