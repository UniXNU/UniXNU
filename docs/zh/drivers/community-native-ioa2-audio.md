# NativeIOA2Audio（社区）

面向 UniXNU ARM64 平台的纯内核态 `IOAudio2Device` 音频驱动，目标为 iOS 27.0.1（`24A446`）原装预链接 `com.apple.iokit.IOAudio2Family`。驱动通过延迟 `OSMetaClass` 注册在内核中直接继承 `IOAudio2Device`，使原装 `audiomxd`（`HALS_IOA2Manager`）直接发现并驱动内置端点（`Speaker`、`Receiver`、`HPMic` 及可选 `Actuator`），无需用户态 HAL 插件，也不修改任何 Apple OS 文件。

| 仓库 | 维护者 | 范围 |
| --- | --- | --- |
| [NativeIOA2Audio](https://github.com/breezeczz/NativeIOA2Audio) | [breezeczz](https://github.com/breezeczz) | 与板级及触觉解耦的纯内核 `IOAudio2Device` 驱动（`BSD-2-Clause-Patent`），面向 `24A446` `IOAudio2Family`，支持可裁剪端点、可选 3 周期 ZTS 启动平滑与可选 `NativeIOA2ActuatorOps` 钩子。 |

## 设计与边界

- **仅负责前端，不含 DSP/Codec/功放驱动**：维护 `IOAudio2Device` 端点、48 kHz 16-bit LPCM 4096 帧（`kIOMemoryKernelUserShared`）共享环形缓冲、101 点 Q15 线性 dB 音量曲线（`-36 dB .. 0 dB`）与 `IOAudio2EngineStatus` 时间戳。具体硬件 PCM 后端（如高通 AudioReach/GPR、功放、麦克风与语音图）保留在 SoC 或设备仓库中，通过 `NativeIOA2SharedState`（或 `native_ioa2_audio_publish_into()`）交互。
- **解耦板级策略与可选触觉**：不含板级头文件、`boot-arg` 解析或触觉驱动符号。端点掩码（`endpoint_mask`）、声道数、延迟、安全偏移与 3 周期 ZTS 启动平滑（24 MHz 主机默认关闭；提供适用于 19.2 MHz 主机的 `{716, 1126, 1280}` 辅助函数）均由 `NativeIOA2Config` 传入；仅在 `enable_actuator` 为真且 `actuator_ops->start` 成功时发布 `Actuator` 端点。
- **延迟绑定 `24A446` ABI**：沿用 `SoftwareAES` 的延迟目标文件模式（`OriginalIOAudio2ABI.h`、`abi/ios27-24A446/IOAudio2Bindings.S` 中的 `vm_kernel_slide` + BTI 跳转桩，以及 `scripts/patch_ioa2_asm.py` 用于剥离 `__DATA,__mod_init_func`、导出初始化符号、修补 6 个未命名虚表槽位 PAC 鉴别器并可选对照用户本地 `kernelcache` 校验全部 197/197 槽位）。仓库不包含任何专有固件或 Apple 二进制。

## 状态

- **主机**（`b96ef3d6`）：`scripts/run_host_tests.sh` 在 GCC 15.2（`-fsanitize=address,undefined`）与 Clang 21.1（`SAN_FLAGS=""`）下以 `-Wall -Wextra -Werror` 全通过，覆盖独立纯 C `NativeIOA2Core.c` 的数学/时钟/平滑/包络/配置逻辑、纯 C11 头文件编译及 `patch_ioa2_asm.py`（含 `-Oz` `.zerofill` 保留测试）。
- **交叉编译与预链接**（`arm64e-apple-ios27.0`，`clang-24`，`-Oz`）：`NativeIOA2Core.o`（`-Oz` 下仅 `_memcpy` 未定义，`-O2` 下为 0）、`NativeIOA2Audio.late.o`（197/197 PAC 虚表鉴别器与 `24A446` `kernelcache.decompressed` 精确一致，0 个 `__mod_init_func`）与 `IOAudio2Bindings.o` 在零板级头文件下干净通过，0 条 FP/SIMD 指令，0 个板级/触觉/`boot-arg`/128 位除法/用户态写符号；通过严格 fileset prelink（`167` 个重定位虚表校验通过，0 未解析闭包引用，0 桩函数）。
- **真机**（一加 Ace 2 Pro `xigua`，SM8550，iOS 27.0.1 `24A446`，临时 RAM 启动，2026-12-16）：Stage 2（120 s）发布 `Speaker`、`Receiver`、`HPMic` 与 `Actuator`（`ring=4096 slew=1`），可选板级触觉钩子 `fault=0`；Stage 5（180 s，无人值守）完成 `audiomxd` 发现与缓冲映射（`maps=10`，`service ready status=0`），实际运行 `Speaker`（`startIO`/`stopIO`，`mixed=486720` 帧，`speaker_peak=293`，`ctrl=1`，ADSP PCM `1019/1019` 写入返回且 `fault=0`）与 `Actuator`（`startIO`/`stopIO`，空载 `env=0`），干净退出（`service end status=0`，0 panic，`phone_writes=false`）。拆分后的 `Receiver` 听筒播放、`HPMic` 采集与非零 `Actuator` 触觉包络波形待交互式复测（拆分前单文件基线已实机验证）。

## 维护

维护者拥有仓库和发布决定。UniXNU 文档记录驱动及其状态，不接管维护。
