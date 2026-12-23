# Ath12kWifi

Ath12kWifi 在 XNU 上运行 Linux 的 ath12k、mac80211 和 cfg80211，
通过 MHI、QRTR 和 QMI 启动设备，使用用户态 wpa_supplicant 2.12
完成 SME/WPA 认证。普通网络数据包在内核中传输。

| 字段 | 值 |
| --- | --- |
| 仓库 | [UniXNU/Ath12kWifi](https://github.com/UniXNU/Ath12kWifi) |
| 源码 | 固定版本的 Linux v7.0.14、配套头文件和 supplicant 2.12 |
| 板级输入 | 电源、PCIe、BAR、MSI、DMA、固件和网络接口 |
| 原生接口 | `include/nw_abi.h`、`org.unixnu.wifi.control` |
| 已选认证类型 | 开放网络、支持 PMF 的 WPA2-PSK |

按[网络适配流程](/zh/porting/network)准备板级输入并接入构建，
依赖项见[组件目录](/zh/reference/components)。

## 运行路径与性能

生产构建在 ath12k 之前启动 cfg80211/mac80211，使用主线 station
实现。原生控制通道在无线工作线程上串行处理扫描、认证、关联、密钥、
EAPOL 和无线电命令，通过所有者编号与连接代次匹配当前请求。

supplicant 负责密码派生、握手和换钥，运行配置保存在内存中；wifid
负责选择网络并提供系统保存的凭据。无线电打开后等待网络选择，
控制服务退出时释放所属接口。

mac80211 负责聚合、重排序、FQ 和 AQL。DMA 克隆和 A-MSDU 分片
共享存储；发送从保留的 mbuf 直接复制到 DMA，接收从分片复制到对齐的
缓存 mbuf，每批提交最多 64 帧。NAPI 每轮预算为 256 包或 2 ms，
工作队列每轮为 64 项或 2 ms。MSI 和待处理期限控制线程休眠，
PHY 速率与 RSSI 直接读取已有缓存。

## sheng 的 iPadOS 27 集成

WifiProbe 提供板级硬件操作，WifiNet 提供 en0 和 Apple80211。
WCN7850 导出为 `/arm-io/wlan`，满足 24A446 系统 wifid 服务的
设备树条件。Wi-Fi DMA 窗口为 128 MiB。

签名后的 supplicant 通过 Data 支持的只读映射运行于
`/usr/libexec/unixnu-wpa_supplicant`，配置位于
`/private/var/ngpu/etc/wifi/`。打包时保留原有系统任务，合入独立
服务任务，通过 Apple `plutil binary1` 序列化 launchd 缓存，
同时打包匹配的独立签名和信任哈希。

固件在 addon 解包完成后通过 VFS 从
`/private/var/ngpu/firmware/ath12k/WCN7850/hw2.0/` 加载。
板级 `package/WifiFirmware.h` 统一定义加载与打包路径，
`firmware/wcn7850/manifest.json` 固定文件长度和 SHA-256。

在 24A446 上，即使扫描类型 3 只请求缓存结果，`Apple80211ScanAsync`
仍会等待扫描完成事件（事件 10）。命中缓存时，WifiNet 将结果列表的游标
移回起点，并安排在 20 ms 后发送完成事件。缓存为空时，驱动沿用正常扫描策略。
重复请求共用待发送的事件。命中缓存不会提前结束正在进行的无线扫描，也不会
缩短扫描限流时的两秒等待。

对于 656 字节的关联请求，事件 9 的 `result` 和 `has_result` 分别位于
`0x214` 和 `0x218`。接收端决定了结果结构的长度。

| 接收端 | 结果结构 | 加上 16 字节接口名后的长度 |
| --- | ---: | ---: |
| iPadOS 27.0.1（24A446） | 540 字节 | 556 字节 |
| macOS 27.3（26C5035r） | 548 字节，含已连接的 BSSID 和填充字节 | 564 字节 |

旧版 592 字节请求在收到事件后另行查询结果。UniXNU 的 arm64e 配置已包含
`native-wifi-association-event.patch`，可传输较大的事件。板级代码在
`package/WifiNet.cpp` 中选择相应格式。

在 24A446 上，cipher 10 接受 8 至 63 字节的口令，也接受不含 NUL 且至少
含一个非十六进制字符的 64 字节 SAE 口令。若 64 字节全是十六进制字符，
supplicant 会将其识别为 PMK，因此 WifiNet 会拒绝这类 cipher 10 请求。
cipher 6 仍接受 32 字节 PMK。端口授权后才报告连接成功。取消操作只结束
一次待处理请求，无结果的连接在 30 秒后超时。断开连接和关闭无线电时，
驱动会发送 BSD 与 Apple80211 断链事件。

RSSI 来自关联 BSS，并每秒从 peer 缓存更新一次；变化至少 3 dB
时通知系统，SNR 最小为零。

| 设置 | 当前行为 |
| --- | --- |
| `wifi=5` | 启动主线 Wi-Fi 栈 |
| `wifi-aj=0` | 由设置页面和 wifid 选择网络 |
| `wifi-hw-csum=0` | iPadOS 27 的原生 ifnet 接口默认由软件计算和验证校验和。设为 `1` 可对照测试硬件卸载。macOS 默认启用卸载。 |
| `log-wifi=1` | 开启 Wi-Fi 诊断 |
| `log-gpu=0 log-display=0` | 跳过 GPU 和显示诊断采集 |
| 自动重启 | 当前临时启动镜像已关闭 |

## macOS 27.3 扫描结果

定向扫描将请求的频道频率传给 supplicant。WifiNet 返回 0x8e8 字节的记录，
在 0x8d0 处提供计入睡眠时间的连续时钟时间戳。已连接网络的结果按最新记录返回。
模块清理超过两分钟未更新的网络，sheng 过滤超过 60 秒未更新的结果。
认证期间和连接建立后的前 15 秒保留当前频道；连接稳定后，按至少 20 秒的间隔
刷新请求的频道。

## 验证状态

在 `UniXNU-sheng` 目录中运行以下板级检查。关联测试模拟无线电和定时器，
覆盖 iPadOS 27、macOS 27 和旧版 ifnet 接口。事件测试需要在并列的 UniXNU
目录中准备好 24A446 内核构建树。固件测试需要将指定版本的文件放在
`.cache/firmware/wcn7850/` 下。

```sh
python3 scripts/check-wifi-association.py
python3 scripts/check-wifi-event.py
python3 scripts/check-wifi-firmware.py
python3 scripts/check-wifi-rx.py
```

在 Ath12kWifi 中按改动运行相关检查：

```sh
python3 tools/fetch-sources.py --check
python3 tools/test-mainline-runtime.py
python3 tools/test-supplicant.py
python3 tools/test-cfg80211-control.py
python3 tools/check-mainline-link.py --build-report FILE --kernel FILE
```

此前的实机测试覆盖了 Wi-Fi 开关、SSID 扫描、WPA2 关联、DHCP、网络流量和
连接结果通知。验收这次 24A446 改动时，需要分别在列表为空和已有扫描结果时
重新进入 Wi-Fi 设置，再连接、断开并重新加入测试网络。使用默认校验和设置
验证 DHCP 和双向通信。请在 [sheng 网络记录](/zh/devices/sheng#network)
中分别记录 SAE、取消、超时、信号显示、固件启动和持续传输的测试结果。
