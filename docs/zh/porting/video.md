# 视频编解码适配

请先完成 [平台内存与 DMA](/zh/porting/platform) 和 [显示与亮度](/zh/porting/display)。在 SM8550 平台上，硬件视频解码与编码由 [QcomIris](/zh/drivers/qcom-iris) 配合 VideoToolbox 半虚拟化主机桥实现。

## 架构

```text
AVFoundation / MediaToolbox / WebKit
        |
        v
VideoToolbox 半虚拟化主机桥 (IOSurface NV12 / P010 零拷贝)
        |
        v
QcomIris (SM8550 Iris/Venus HFI v6 内核驱动, ArmSmmu4K 4 KiB SMMU)
        |
        v
SM8550 VPU30 硬件视频子系统 --> DPU 9.0 VIG 管线直接扫描输出
```

## 1. 硬件与固件输入

- **MMIO、中断与电源**: 记录 VPU30 寄存器窗口、HFI 队列中断、GDSC 电源域、视频核心时钟与 DDR/LLCC 带宽投票。
- **SMMU 映射**: 为像素与非像素视频流分配 `ArmSmmu4K` 4 KiB 上下文。
- **签名视频固件**: 通过 `scripts/stage-video-firmware.py` 从设备官方固件包提取并打包到运行时附加包，同时在 `proprietary-files.txt` 记录来源与哈希。

## 2. HFI v6 启动与 VideoToolbox 桥接

1. 按顺序开启电源域与时钟，通过 PAS/SCM 加载并鉴权 Iris 固件，完成 `SYS_INIT` 与 `SYS_IMAGE_VERSION` 握手。
2. 向 VideoToolbox 桥发布支持的硬解/硬编配置 (H.264、HEVC 8/10-bit、VP9、AV1 解码; H.264/HEVC 编码)。
3. 将 `IOSurface` (线性或 UBWC 4.0 的 NV12 / P010 格式) 零拷贝映射到 Iris SMMU，并直接交由 DPU 9.0 VIG 管线扫描输出，避免 CPU 转换与 GPU 拷贝。
4. 发生会话错误或固件超时时，安全回退未完成帧、重置 VPU 并清理悬空 DMA 映射。

## 3. 验证

1. 验证 Iris 固件 `SYS_INIT` 启动与空闲电源折叠恢复。
2. 验证 H.264 与 HEVC 码流硬件解码输出一致性。
3. 在 Safari 或 QuickTime 播放 1080p / 4K60 视频，确认低 CPU 占用且无 SMMU 缺页。

## 下一步

继续 [基带与移动网络](/zh/porting/baseband) (蜂窝设备) 或 [安全与 Apple 服务](/zh/porting/security-services)。
