# QcomDwc3

Qualcomm DWC3 USB device and host controller driver behind Apple's native `AppleUSBXDCI` and `AppleUSBXHCI` stacks.

| Field | Value |
| --- | --- |
| Repository | [UniXNU/QcomDwc3](https://github.com/UniXNU/QcomDwc3) |
| Hardware | Qualcomm DWC3, Synopsys eUSB2 PHY, PM8550B repeater, QMP USB3/DP combo PHY, PS5169 retimer |
| Supported OS profiles | iPadOS 27.0.1 (`24A446`), macOS 27.3 (`26C5035r`) |
| Verified devices | `sheng` (Xiaomi Pad 6S Pro) |
| Adaptation guide | [USB adaptation](/porting/usb) |

## Architecture

`QcomDwc3Xdci` subclasses `AppleUSBXDCI` and `QcomDwc3Xhci` subclasses `AppleUSBXHCI`. The driver supplies the DWC3 register window, interrupts, power rails, PHYs, and SMMU coherence so `IOUSBDeviceFamily`, `AppleUSBDeviceMux`, `IOUSBHostFamily`, `configd`, and `lockdownd` run unchanged.

## Capabilities

- **Dual-role USB 3 / USB 2**: Device mode (`05ac:12ab` at 10 Gbps USB 3 and 480 Mbps USB 2) and host mode (`AppleUSBXHCI`), switched cleanly with a core soft reset between roles.
- **Type-C orientation and UCSI**: Tracks Type-C connector orientation, cable partner state, and UCSI `SET_UOR` host-data role requests (including MiPPS charger authentication) over the charger GLINK channel.
- **DisplayPort Alt-Mode**: Coordinates the QMP USB3/DP combo PHY and PS5169 retimer for Type-C orientation and DP Alt-Mode lane assignment.
- **Coherent stage-1 SMMU context**: `AppleUSBXDCI` performs no explicit cache maintenance, so stream `0x40` runs in a dedicated stage-1 identity SMMU context mapped as write-back inner-shareable 1 GiB blocks.
- **Sleep and wake recovery**: Reinitializes PHY, clock, retimer, and role state across platform sleep and wake transitions.

## Interfaces

| Symbol / argument | Role |
| --- | --- |
| `qcom_dwc3_bring_up()`, `qcom_dwc3_publish()` | Controller bring-up and provider publication |
| `qcom_dwc3_vbus(int)` | Reports charger VBUS online state |
| `qcom_ucsi_start()`, `qcom_ucsi_receive()`, `qcom_ucsi_tick()`, `qcom_ucsi_polling()` | UCSI message loop over charger GLINK |
| `usb=1` / `2` / `3` | Enables driver, register sampling, or disconnect/reconnect cycle |
| `usb-host=<s>`, `usb-back=<s>` | Forces host role after a delay, then restores cable role |
| `native_usb_stats` | Telemetry printed in `[usb]` boot log rows (`log-sys=1`) |

## Host checks

```sh
clang++ -std=c++17 -I.. tests/ucsi_host.cpp && ./a.out
```

See [USB adaptation](/porting/usb) for board wiring, prelink roots, and Mac pairing checks.
