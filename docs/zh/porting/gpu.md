# GPU 与 NativeMetal 适配

::: warning 开发或提交 GPU 相关 PR 前先阅读 LLM-Docs
开工或提交 GPU 与显示栈相关 PR 前，先查阅 [UniXNU/LLM-Docs](https://github.com/UniXNU/LLM-Docs) 中的当前进度、启动参数、架构路线、已知边界和已证伪方案。向 `UniXNU` 仓库提交 GPU 或显示栈相关 PR 时，必须按 [CONTRIBUTING.md](https://github.com/UniXNU/LLM-Docs/blob/main/CONTRIBUTING.md) 同步更新 `UniXNU/LLM-Docs` 进度并在两个 PR 中互链。
:::

请先完成[平台 DMA](/zh/porting/platform)、[页表配置](/zh/porting/page-tables)与基础[显示呈现](/zh/porting/display)。

主线运行路径使用 [NativeMetal](/zh/drivers/native-metal):

```text
Metal API -> NativeMetal (AIR -> NIR -> IR3 + PM4) -> Adreno740 -> ArmSmmu4K (4 KiB GPU SMMU) -> Adreno 740
```

::: danger 已废弃 / 不推荐: metal2vulkan 与 AdrenoMetal
旧版 `AdrenoMetal` (`metal2vulkan` + Vulkan/Turnip) 前端已**废弃且不推荐**用于新移植或主线开发。所有 macOS 27.3 与 iOS/iPadOS 27 构建均应使用 [NativeMetal](/zh/drivers/native-metal)。仅在维护旧版安装时参考 [AdrenoMetal（已废弃）](/zh/drivers/adreno-metal)。
:::

实现后按[驱动接入步骤](/zh/porting/drivers#build-integration)连接初始化调用、归档配方和 OS ABI，再执行本页对应的硬件验证。

## 源码与接口 {#source-map}

| 实现部分 | 源码 | 阅读与实现内容 |
| --- | --- | --- |
| 主线 Metal 前端 | [UniXNU/NativeMetal](https://github.com/UniXNU/NativeMetal) | 直接 AIR -> NIR -> IR3 编译器、`metal-plan` 规划器、Adreno 740 PM4 生成器、`NativeAdrenoMetalV2` |
| 电源与固件 | [Adreno740 `NativeAdrenoGmuPlatform.h`](https://github.com/UniXNU/Adreno740/blob/main/NativeAdrenoGmuPlatform.h), [sheng `build-adreno740-kits.py`](https://github.com/UniXNU/UniXNU-sheng/blob/main/scripts/build-adreno740-kits.py) | `NativeAdrenoGmuPlatform::bind/services`、映射窗口、计时器和固件输入 |
| 提交与内存 | [Adreno740 `NativeAdrenoClient.h`](https://github.com/UniXNU/Adreno740/blob/main/NativeAdrenoClient.h), [Adreno740 `NativeAdrenoVm.h`](https://github.com/UniXNU/Adreno740/blob/main/NativeAdrenoVm.h) | `NativeAdrenoTransport`、`Method 21 SubmitManifestFlex`、BO 生命周期、GPU 映射和 fence |
| GPU SMMU | [UniXNU/ArmSmmu4K](https://github.com/UniXNU/ArmSmmu4K) | 4 KiB GPU 页表 (支持 2 MiB 块与 64 KiB 连续页映射) |

## 1. 匹配 GPU 代际与固件输入

[Adreno740](/zh/drivers/adreno740) 实现 A740 内核接口 (`NativeAdrenoABI v2`)，[NativeMetal](/zh/drivers/native-metal) 直接针对 A740 生成 IR3 着色器与 PM4 命令流。参考配方 `scripts/build-adreno740-kits.py` 嵌入以下本地固件:

| 固件 | 用途 |
| --- | --- |
| `qcom/gmu_gen70200.bin` | GMU 镜像 |
| `qcom/a740_sqe.fw` | 命令处理器固件 |
| `qcom/sm8550/sheng/a740_zap.mbn` | 板级签名 ZAP 镜像 |

在 `proprietary-files.txt` 记录固件来源与校验值，确认 GMU 启动并通过 HFI 响应后再提交命令。

## 2. 建立内存映射、SMMU 与提交路径 {#memory-path}

1. 使用 [ArmSmmu4K](/zh/drivers/arm-smmu4k) 配置 4 KiB GPU 页表 (兼容默认 16 KiB CPU + 4 KiB GPU 混合模式及可选 4 KiB CPU 模式)，对对齐的大块缓冲区提升为 2 MiB 块或 64 KiB 连续页映射以降低 TLB 压力。
2. 保持低开销路径: `ArmSmmu4KLiveMapContextBatchExclusive` 映射独占 BO; 512 页以内逐页 `TLBIVAL`，更大区间按 ASID 失效; 正常提交不做无条件 TLB 刷新。
3. 验证 CP 初始化、`Method 21 SubmitManifestFlex` 提交、fence 推进与故障恢复。
4. 启用 `gpu-preempt=2` 双环抢占 (ring 0 高优先级/实时，ring 1 普通/后台) 以及与 [GopFramebuffer](/zh/drivers/gop-framebuffer) 的双向 GPU/DPU fence 同步。

## 3. 构建与验证 NativeMetal

在 `NativeMetal` 仓库运行离线检查:

```sh
python3 tools/verify_schemas.py
python3 tools/run_cpp_tests.py
RUSTFLAGS="-D warnings" cargo test --workspace
python3 tools/verify_rust_cpp_e2e.py
python3 cpp/air-to-nir/tools/run_air_tests.py
```

将构建好的 `NativeAdrenoMetalV2` 打包进运行时 GPU 附加包 (`gpu-addon=1` 与配套自签 trust cache)，详见[设备打包脚本](/zh/porting/packaging)。

启用 [GPU 帧诊断](/zh/porting/gpu-diagnostics) (`log=1 gpu-trace=1 gpu-perf=1`) 可统一追踪编码、`metal-plan`、PM4、`SubmitManifestFlex`、GPU pass 与 DPU 9.0 翻页耗时。

## 下一步

继续 [GPU 帧诊断](/zh/porting/gpu-diagnostics) 或 [Wi-Fi](/zh/porting/network)，或返回[驱动适配清单](/zh/porting/drivers)。
