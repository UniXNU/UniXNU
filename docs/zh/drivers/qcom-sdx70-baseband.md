# QcomSdx70Baseband

面向 iOS 27 的 Qualcomm 骁龙 X70 / SM8550 MPSS 基带驱动，致谢并源自 [breezeczz/unixnu-xigua](https://github.com/breezeczz/unixnu-xigua)。

::: info Wi-Fi 专用平板说明
`sheng` (Xiaomi Pad 6S Pro) 为纯 Wi-Fi 平板，不含蜂窝基带，不使用该驱动。仅在搭载骁龙 X70 / SM8550 MPSS 调制解调器的蜂窝手机与平板上启用。
:::

| 项目 | 说明 |
| --- | --- |
| 仓库 | [UniXNU/QcomSdx70Baseband](https://github.com/UniXNU/QcomSdx70Baseband) |
| 硬件 | Qualcomm 骁龙 X70 / SM8550 MPSS 调制解调器 |
| 支持的 OS 配置 | iOS 27.0.1 (`24A446`) |
| 参考来源 | [breezeczz/unixnu-xigua](https://github.com/breezeczz/unixnu-xigua) (一加 Ace 2 Pro) |
| 适配指南 | [基带与移动网络适配](/zh/porting/baseband) |

## 核心特性

- **SM8550 MPSS 启动**: 经由 PAS/SMEM/SMP2P 启动调制解调器并通过 GLINK/QRTR 建立 QMI 控制通道。
- **双卡 CBD `0x4f`**: 支持 iOS 27 `CommCenter` 所需的双卡槽路由与 CBD `0x4f` 帧处理。
- **QMI NAS `0x0044 -> 0x0040` 运营商名称桥接**: 将 QMI NAS 运营商/服务网络响应 (`0x0044`) 转换并桥接至 `0x0040`，使状态栏与设置正确显示运营商名称。
- **AP-IMS**: 提供 VoLTE / IMS 所需的 AP 侧 IMS 控制路径。
- **Skywalk `pdp_ip`**: 通过 Skywalk `pdp_ip` 接口承载 iOS 27 蜂窝数据通道。

## 相关页面

- [基带与移动网络适配](/zh/porting/baseband)
- [QcomBaseband (SC7180 / IPA v4.2)](/zh/drivers/qcom-baseband)
- [组件目录](/zh/reference/components)
