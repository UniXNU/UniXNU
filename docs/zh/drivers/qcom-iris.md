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

## SM8475 上的 Iris 2

上面的 SM8550 配置默认使用 VPU3。适配 SM8475 时，选择提供 `qcom_iris_core_set_vpu_gen()` 的 `QcomIris` 版本，并为目标设备准备签名固件 `vpu20_4v.mbn`。

1. 在 `qcom_iris_core_setup()` 之后、`qcom_iris_core_init()` 之前调用 `qcom_iris_core_set_vpu_gen(core, 2)`。会话注册到核心时会继承 VPU2 设置。
2. 如果平台需要不同的页表遍历或映射属性，在 `qcom_iris_mmu_prepare()` 和 `qcom_iris_mmu_program()` 之间调用 `qcom_iris_mmu_configure()`。默认使用非一致性页表遍历，映射采用写回缓存和内部共享属性。
3. 解码一段 10 位 HEVC 视频。确认首次参数变化后会话能返回 P010 表面，并在排空缓冲区后恢复解码。其他编解码格式需在目标设备上分别验证。

详见 [视频编解码适配](/zh/porting/video)。
