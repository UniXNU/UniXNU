# QcomSdx70Baseband

Qualcomm Snapdragon X70 / SM8550 MPSS baseband driver for UniXNU on iOS 27, derived from and crediting [breezeczz/unixnu-xigua](https://github.com/breezeczz/unixnu-xigua).

::: info Wi-Fi-only boards
`sheng` (Xiaomi Pad 6S Pro) is a Wi-Fi-only tablet with no cellular baseband and does not use this driver. Use this component on SM8550 smartphones and tablets equipped with a Snapdragon X70 / MPSS modem.
:::

| Field | Value |
| --- | --- |
| Repository | [UniXNU/QcomSdx70Baseband](https://github.com/UniXNU/QcomSdx70Baseband) |
| Hardware | Qualcomm Snapdragon X70 / SM8550 MPSS modem |
| Supported OS profiles | iOS 27.0.1 (`24A446`) |
| Reference origin | [breezeczz/unixnu-xigua](https://github.com/breezeczz/unixnu-xigua) (OnePlus Ace 2 Pro) |
| Adaptation guide | [Baseband and cellular adaptation](/porting/baseband) |

## Capabilities

- **SM8550 MPSS bring-up**: Boots the integrated Snapdragon X70 / SM8550 modem subsystem over PAS/SMEM/SMP2P and connects QMI services over GLINK/QRTR.
- **Dual-SIM CBD `0x4f` handling**: Supports dual-SIM slot routing and CBD `0x4f` framing required by modern iOS `CommCenter`.
- **QMI NAS `0x0044 -> 0x0040` carrier name bridging**: Translates and synthesizes QMI NAS serving-system / operator name responses (`0x0044` to `0x0040`) so `CommCenter` displays accurate carrier names and roaming indicators.
- **AP-IMS support**: Exposes the application-processor IMS control and registration path needed for VoLTE / IMS services.
- **Skywalk `pdp_ip` data path**: Delivers cellular packet data through Skywalk-backed `pdp_ip` interfaces for modern iOS 27 networking stacks.

## Related pages

- [Baseband and cellular adaptation](/porting/baseband)
- [QcomBaseband (SC7180 / IPA v4.2)](/drivers/qcom-baseband)
- [Component catalog](/reference/components)
