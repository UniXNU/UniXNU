# NativeMetal

::: warning LLM-Docs progress and PR requirement
Before modifying `NativeMetal` or submitting a GPU pull request, check [UniXNU/LLM-Docs](https://github.com/UniXNU/LLM-Docs) for current progress, boot arguments, known limits, and previous findings. Any GPU pull request must update `UniXNU/LLM-Docs` and cross-link both pull requests per [CONTRIBUTING.md](https://github.com/UniXNU/LLM-Docs/blob/main/CONTRIBUTING.md).
:::

**`NativeMetal` is the mainline Metal frontend for UniXNU.** It compiles Apple AIR directly to Mesa NIR and Adreno 740 IR3 and emits native Adreno 740 PM4 command streams straight to [Adreno740](/drivers/adreno740) over `ArmSmmu4K` 4 KiB GPU page tables. It has **zero** `metal2vulkan`, Vulkan/Turnip runtime, or `libLLVM` dependency.

| Field | Value |
| --- | --- |
| Repository | [UniXNU/NativeMetal](https://github.com/UniXNU/NativeMetal) |
| Target GPU | Adreno 740 (`chip_id = 0x43050a01`, SM8550) |
| Supported OS profiles | macOS 27.3 (`26C5035r`), iOS / iPadOS 27 (`24A446`) |
| Page table modes | 16 KiB CPU + 4 KiB GPU hybrid (default), 4 KiB CPU + 4 KiB GPU option |
| Status | Mainline (replaces deprecated [AdrenoMetal](/drivers/adreno-metal)) |

## Architecture

```text
Metal API (WindowServer / QuartzCore / RenderBox / CoreImage / MPS / Apps)
        |
        v
objc/NativeAdrenoMetalV2/        arm64e Objective-C++ Metal bundle (+ PAC trampoline)
        |
        +--> cpp/air-to-nir/     Direct Apple AIR 2.9 -> Mesa NIR -> Adreno 740 IR3 + Format-v3 disk cache
        |
        v
rust/native-metal-v2-ffi/        Checked C ABI bridge (offset-based batch serialization)
        |
        v
rust/metal-plan/                 Render-pass / GMEM / UBWC 4.0 / hazard / residency / fence planner
        |
        +--> cpp/pm4-a740/       Adreno 740 PM4 emitter (pinned upstream Mesa XML headers)
        |
        +--> rust/backend-xnu-adreno/   XNU NativeAdrenoABI v2 (AGXAccelerator) + GopFramebuffer scanout
        +--> rust/backend-linux-msm/    Linux /dev/dri/renderD128 (drm/msm) silicon test backend
```

## Key design points

- **Direct shader compilation (`cpp/air-to-nir`)**: Parses Apple AIR bitcode directly into Mesa NIR and lowers to Adreno 740 IR3 without SPIR-V, `metal2vulkan`, or `libLLVM`. Compiled pipelines persist in an atomic POSIX Format-v3 disk cache.
- **Native PM4 emission (`cpp/pm4-a740`)**: Emits Adreno 740 PM4 packets directly for Sysmem and GMEM tile rendering, UBWC 4.0 compression, MSAA 4x, multi-MRT, indirect draws, primitive restart, and per-tile state using pinned upstream Mesa register headers.
- **Execution planning (`rust/metal-plan`)**: Provides `O(1)` resource hazard tracking, aliasing domains, GMEM tile planning, residency management, and fence retirement.
- **Checked FFI boundaries (`schema/` + `rust/native-metal-v2-ffi`)**: All cross-language batch, resource, and fence contracts use verified relative offsets and generation-tagged GPU addresses with zero raw pointers.
- **Flexible submission (`Method 21 SubmitManifestFlex`)**: Submits native PM4 command buffers directly through `Adreno740` (`NativeAdrenoABI v2`), taking advantage of 16 KiB or 4 KiB CPU pages paired with `ArmSmmu4K` 4 KiB GPU tables (including 2 MiB and 64 KiB contiguous mappings).
- **Direct scanout**: Coordinates with [GopFramebuffer](/drivers/gop-framebuffer) so compositor `IOSurface` targets hand off directly to SM8550 DPU 9.0 display pipes with bidirectional GPU/DPU fence synchronization.

## Repository layout

| Path | Role |
| --- | --- |
| `objc/NativeAdrenoMetalV2/` | `arm64e` Metal bundle (`MTLDevice`, queues, command buffers, render/compute/blit encoders, `IOSurface` import, `RustPacBoundary.c`) |
| `cpp/air-to-nir/` | Direct AIR bitcode -> NIR -> IR3 compiler, stitching graph lowering, and atomic disk cache |
| `cpp/pm4-a740/` | Adreno 740 PM4 command-stream emitter |
| `rust/metal-plan/` | Platform-agnostic execution, GMEM, UBWC 4.0, and hazard planner |
| `rust/native-metal-v2-ffi/` | Checked C ABI glue between Objective-C++, Rust, and C++ |
| `rust/backend-xnu-adreno/` | XNU `Adreno740` kernel transport and `GopFramebuffer` scanout backend |
| `rust/backend-linux-msm/` | Linux `drm/msm` backend for direct silicon verification |
| `schema/`, `manifests/`, `tools/` | Binary contract schemas, Mesa register pins, and offline verifiers |

## Offline verification

Run from the `NativeMetal` checkout:

```sh
python3 tools/verify_schemas.py
python3 tools/run_cpp_tests.py
RUSTFLAGS="-D warnings" cargo test --workspace
python3 tools/verify_rust_cpp_e2e.py
python3 cpp/air-to-nir/tools/run_air_tests.py
python3 tools/run_objc_tests.py   # macOS host only
```

## Related pages

- [GPU and NativeMetal adaptation](/porting/gpu)
- [Adreno740 kernel GPU driver](/drivers/adreno740)
- [GPU frame diagnostics](/porting/gpu-diagnostics)
- [AdrenoMetal (Deprecated / Legacy)](/drivers/adreno-metal)
