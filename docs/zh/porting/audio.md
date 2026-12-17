# 音频适配

请先完成 [平台内存、中断与 DMA](/zh/porting/platform)。UniXNU 根据目标系统配置支持两条音频路径:

- **iOS / iPadOS 27 纯内核路径 (`NativeIOA2Audio`)**: 使用 [NativeIOA2Audio](/zh/drivers/community-native-ioa2-audio) 在内核直接继承 `IOAudio2Device` (`com.apple.iokit.IOAudio2Family`)，由原厂 `audiomxd` (`HALS_IOA2Manager`) 直接发现并驱动 `Speaker`、`Receiver`、`HPMic` 与可选 `Actuator`，无需用户态 HAL 插件，也不修改任何 Apple 系统文件。
- **macOS 27.3 路径 (SM8550 ADSP / GPR / AudioReach + CS35L43 HALO DSP + CoreAudio HAL)**: 通过板级 ADSP/AudioReach 音频图、I2C CS35L43 HALO DSP 功放与 WCD938x SoundWire 麦克风采集对接 `/Library/Audio/Plug-Ins/HAL` 下的 macOS CoreAudio HAL 插件。

## 1. iOS / iPadOS 27 纯内核音频 (`NativeIOA2Audio`) {#ios27-ioa2}

1. 使用 `scripts/patch_ioa2_asm.py` 基于目标 `24A446` kernelcache 编译 `NativeIOA2Core.o`、`NativeIOA2Audio.late.o` 与 `IOAudio2Bindings.S` (校验全部 197 个 PAC 虚表槽位)。
2. 填写 `NativeIOA2Config` (`endpoint_mask`、声道数、安全偏移，19.2 MHz 主机可选 3-wrap ZTS 启动斜坡 `{716, 1126, 1280}`，以及可选 `NativeIOA2ActuatorOps`)。
3. 调用 `native_ioa2_audio_publish_into()` 发布端点，并通过 `NativeIOA2SharedState` 与板级 DSP/功放后端交换 48 kHz 16-bit LPCM 4096 帧环形缓冲区状态。

详见 [NativeIOA2Audio](/zh/drivers/community-native-ioa2-audio)。

## 2. SM8550 ADSP、GPR 与 AudioReach {#adsp-audioreach}

1. **ADSP 与 GLINK**: 在 4 GiB 以下保留 ADSP 内存，完成固件鉴权与 SMP2P 就绪握手后打开 GPR 通道。
2. **缓冲区与 SMMU**: ADSP 周期缓冲区需位于 4 GiB 以下 (高字携带流索引 `0x1001 & 0xf`)，音频流保持 SMMU 直通。
3. **PRM 时钟与宏门控**: 使用 PRM 端口与 PRM 时钟 ID (例如 TX 核心时钟 `0x30c`)，同时打开 TX 与 VA 宏门控。
4. **CS35L43 HALO DSP 功放**: 在启动扬声器播放图之前通过 I2C 初始化 CS35L43 HALO DSP 固件与 TDM 时隙。
5. **WCD938x SoundWire 麦克风采集**: 释放复位 (`gpio108`) 并使能供电 (`ldob15`)，枚举 TX SoundWire (`0x6d30000`) 编解码器并路由 AMIC3 / ADC2 到 `TX3` 48 kHz 单声道采集图。
6. **24 MHz 时基校准**: CoreAudio 默认假设 24 MHz 主机时钟; 19.2 MHz 硬件计数器需启用 `timebase-hz=24000000` (macOS) 或音频时钟校准/ZTS 斜坡，避免周期拉长 25% 导致卡顿。

## 3. 验证

- `audio=4` 可在启动阶段直接采集 2 秒麦克风样本 (`[mic]`、`[mic capture]`)。
- `adsp=2 audio=12` 启动完整运行时音频服务 (`[audio-io]`)。
- macOS 配置 `payload.runtime.audio_target = "arm64e-apple-macos27.0"` 打包 HAL 插件并保留 `BTAudioHALPlugin.driver`。

## 下一步

继续 [视频编解码](/zh/porting/video)，或返回 [驱动适配清单](/zh/porting/drivers)。
