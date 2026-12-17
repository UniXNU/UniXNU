# NativeMetal

::: warning LLM-Docs 进度与 PR 规范
修改 `NativeMetal` 或提交 GPU PR 前，请先查阅 [UniXNU/LLM-Docs](https://github.com/UniXNU/LLM-Docs) 了解当前进度、启动参数、已知限制与历史结论，并按 [CONTRIBUTING.md](https://github.com/UniXNU/LLM-Docs/blob/main/CONTRIBUTING.md) 同步更新与双向关联 PR。
:::

**`NativeMetal` 是 UniXNU 的主线 Metal 前端驱动。** 它直接将 Apple AIR 编译为 Mesa NIR 与 Adreno 740 IR3，并原生生成 Adreno 740 PM4 命令流提交给 [Adreno740](/zh/drivers/adreno740) 与 `ArmSmmu4K` (4 KiB GPU 页表)，**零依赖** `metal2vulkan`、Vulkan/Turnip 运行时或 `libLLVM`。

| 项目 | 说明 |
| --- | --- |
| 仓库 | [UniXNU/NativeMetal](https://github.com/UniXNU/NativeMetal) |
| 目标 GPU | Adreno 740 (`chip_id = 0x43050a01`, SM8550) |
| 支持的 OS 配置 | macOS 27.3 (`26C5035r`), iOS / iPadOS 27 (`24A446`) |
| 页表支持 | 16 KiB CPU + 4 KiB GPU 混合 (默认), 4 KiB CPU + 4 KiB GPU 可选 |
| 状态 | 主线推荐 (取代已废弃的 [AdrenoMetal](/zh/drivers/adreno-metal)) |

## 架构

```text
Metal API (WindowServer / QuartzCore / RenderBox / CoreImage / MPS / Apps)
        |
        v
objc/NativeAdrenoMetalV2/        arm64e Objective-C++ Metal 包 (+ PAC trampoline)
        |
        +--> cpp/air-to-nir/     Apple AIR 2.9 -> Mesa NIR -> Adreno 740 IR3 编译器 + Format-v3 磁盘缓存
        |
        v
rust/native-metal-v2-ffi/        受检 C ABI 桥接 (基于偏移的批处理序列化)
        |
        v
rust/metal-plan/                 渲染通道 / GMEM / UBWC 4.0 / 冒险追踪 / 驻留 / 栅栏规划器
        |
        +--> cpp/pm4-a740/       Adreno 740 原生 PM4 生成器 (锁定上游 Mesa XML 寄存器定义)
        |
        +--> rust/backend-xnu-adreno/   XNU NativeAdrenoABI v2 (Method 21 SubmitManifestFlex) + GopFramebuffer
        +--> rust/backend-linux-msm/    Linux /dev/dri/renderD128 (drm/msm) 硬件验证后端
```

## 离线验证

```sh
python3 tools/verify_schemas.py
python3 tools/run_cpp_tests.py
RUSTFLAGS="-D warnings" cargo test --workspace
python3 tools/verify_rust_cpp_e2e.py
python3 cpp/air-to-nir/tools/run_air_tests.py
python3 tools/run_objc_tests.py   # 仅 macOS 主机
```

## 相关页面

- [GPU 与 NativeMetal 适配](/zh/porting/gpu)
- [Adreno740 内核驱动](/zh/drivers/adreno740)
- [GPU 帧诊断](/zh/porting/gpu-diagnostics)
- [AdrenoMetal (已废弃)](/zh/drivers/adreno-metal)
