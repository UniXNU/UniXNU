# QcomIris

Qualcomm SM8550 Iris/Venus 硬件视频编解码内核驱动，通过 VideoToolbox 半虚拟化主机桥为 Apple 媒体框架提供硬件视频解码与编码能力。

| 项目 | 说明 |
| --- | --- |
| 仓库 | [UniXNU/QcomIris](https://github.com/UniXNU/QcomIris) |
| 硬件 | Qualcomm SM8550 视频子系统 (VPU30 / Iris HFI v6) |
| 支持的 OS 配置 | iPadOS 27.0.1 (`24A446`), macOS 27.3 (`26C5035r`) |
| 适配指南 | [视频编解码适配](/zh/porting/video) |

## 核心特性

- **硬件编解码**: 支持 H.264、HEVC (8-bit / 10-bit)、VP9 与 AV1 硬件解码，以及 H.264 / HEVC 硬件编码。
- **零拷贝 `IOSurface` 格式**: 支持线性与 UBWC 4.0 的 NV12 / P010 表面，直接交由 SM8550 DPU 9.0 VIG 管线扫描输出。
- **HFI v6 与固件打包**: 管理 VPU30 寄存器、GDSC 电源域、`ArmSmmu4K` 4 KiB SMMU 映射与 HFI v6 队列; 使用 `scripts/stage-video-firmware.py` 打包签名视频固件。

详见 [视频编解码适配](/zh/porting/video)。
