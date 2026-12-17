# QcaBluetooth

适用于 XNU 的 Qualcomm WCN7850 蓝牙驱动。通过 Qualcomm GENI UART 执行 Linux `btqca.c` 初始化流程，并经由 `UART.SK` 将 H4 帧桥接到 Apple 原生 `bluetoothd` 协议栈。

| 项目 | 说明 |
| --- | --- |
| 仓库 | [UniXNU/QcaBluetooth](https://github.com/UniXNU/QcaBluetooth) |
| 硬件 | Qualcomm WCN7850 UART 蓝牙控制器、Qualcomm GENI SE UART |
| 支持的 OS 配置 | iPadOS 27.0.1 (`24A446`), macOS 27.3 (`26C5035r`) |
| 已验证设备 | `sheng` (Xiaomi Pad 6S Pro) |
| 适配指南 | [蓝牙适配](/zh/porting/bluetooth) |

## 核心特性

- **原生协议栈**: 配对、密钥存储、BLE Continuity (含 RPA) 与 A2DP 音频完全运行在原厂 `bluetoothd` 中。
- **Wi-Fi / AWDL 共存**: 与 [Ath12kWifi](/zh/drivers/ath12k-wifi) 共享 WCN7850 电源投票 (`sheng_wcn_power_get`/`put`) 并支持共存调度。
- **GENI SE DMA**: 采用四个 2048 字节 RX 缓冲区与一个 4096 字节 TX 缓冲区，配合 IBS 睡眠帧处理。
- **内核接口与诊断**: 提供 `kern.qbt_boot`、`kern.qbt_power_on`、`kern.qbt_firmware` 只读 sysctl，以及 `log-bluetooth=3` 有界 `[bluetooth hci]` 跟踪。

## 主机检查

```sh
python3 tools/test-runtime.py
python3 tools/test-geni.py
python3 tools/build-bluetool.py
python3 tools/build-type0.py
```
