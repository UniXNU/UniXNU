# QcomDwc3

面向 Apple 原生 `AppleUSBXDCI` 与 `AppleUSBXHCI` 协议栈的 Qualcomm DWC3 USB 设备与主机控制器驱动。

| 项目 | 说明 |
| --- | --- |
| 仓库 | [UniXNU/QcomDwc3](https://github.com/UniXNU/QcomDwc3) |
| 硬件 | Qualcomm DWC3、Synopsys eUSB2 PHY、PM8550B 中继器、QMP USB3/DP 复合 PHY、PS5169 Retimer |
| 支持的 OS 配置 | iPadOS 27.0.1 (`24A446`), macOS 27.3 (`26C5035r`) |
| 已验证设备 | `sheng` (Xiaomi Pad 6S Pro) |
| 适配指南 | [USB 适配](/zh/porting/usb) |

## 核心特性

- **双角色 USB 3 / USB 2**: `QcomDwc3Xdci` 与 `QcomDwc3Xhci` 分别继承 `AppleUSBXDCI` 与 `AppleUSBXHCI`，支持 10 Gbps USB 3 / 480 Mbps USB 2 设备枚举与主机角色切换。
- **Type-C 方向、UCSI 与 DP Alt-Mode**: 经由充电器 GLINK 通道处理 UCSI 连接与角色切换 (含 MiPPS 主机数据角色请求)，并协同 QMP 复合 PHY 与 PS5169 Retimer 处理正反插与 DisplayPort Alt-Mode。
- **一致性 SMMU 上下文**: 针对 `AppleUSBXDCI` 不执行显式缓存维护的特点，为流 `0x40` 建立独立的一级写回内共享 (WB-IS) 1 GiB 恒等映射 SMMU 上下文。
- **休眠唤醒恢复**: 跨平台休眠唤醒自动恢复 PHY、时钟、Retimer 与 USB 角色状态。

## 主机检查

```sh
clang++ -std=c++17 -I.. tests/ucsi_host.cpp && ./a.out
```
