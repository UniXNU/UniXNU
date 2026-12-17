# GPU and NativeMetal adaptation

::: warning Read LLM-Docs before GPU work or pull requests
Check [UniXNU/LLM-Docs](https://github.com/UniXNU/LLM-Docs) before starting GPU or display work to review current progress, boot arguments, architecture notes, known limits, and rejected paths. When opening a GPU or display pull request in any `UniXNU` repository, update the progress in `UniXNU/LLM-Docs` and cross-link both pull requests per [CONTRIBUTING.md](https://github.com/UniXNU/LLM-Docs/blob/main/CONTRIBUTING.md).
:::

Complete [platform DMA](/porting/platform), [page tables](/porting/page-tables), and basic [display presentation](/porting/display) first.

The mainline runtime path uses [NativeMetal](/drivers/native-metal):

```text
Metal API -> NativeMetal (AIR -> NIR -> IR3 + PM4) -> Adreno740 -> ArmSmmu4K (4 KiB GPU SMMU) -> Adreno 740
```

::: danger Deprecated / Not Recommended: metal2vulkan and AdrenoMetal
The older `AdrenoMetal` (`metal2vulkan` + Vulkan/Turnip) frontend is **deprecated and not recommended** for new ports or active development. Use [NativeMetal](/drivers/native-metal) for all macOS 27.3 and iOS/iPadOS 27 builds. See [AdrenoMetal (Deprecated)](/drivers/adreno-metal) only when maintaining legacy installations.
:::

Use [driver build integration](/porting/drivers#build-integration) to connect initialization, archive recipes, and the OS ABI, then run this page's hardware checks.

## Sources and interfaces {#source-map}

Match interfaces to the selected SoC, component, and OS versions. The linked device sources provide board integration examples.

| Implementation | Source | What to read and implement |
| --- | --- | --- |
| Mainline Metal frontend | [UniXNU/NativeMetal](https://github.com/UniXNU/NativeMetal) | Direct AIR -> NIR -> IR3 compiler, `metal-plan` planner, Adreno 740 PM4 emitter, `NativeAdrenoMetalV2` bundle |
| Power and firmware | [Adreno740 `NativeAdrenoGmuPlatform.h`](https://github.com/UniXNU/Adreno740/blob/main/NativeAdrenoGmuPlatform.h), [sheng `build-adreno740-kits.py`](https://github.com/UniXNU/UniXNU-sheng/blob/main/scripts/build-adreno740-kits.py) | `NativeAdrenoGmuPlatform::bind/services`, mapped windows, timers, and firmware inputs |
| Submission and memory | [Adreno740 `NativeAdrenoClient.h`](https://github.com/UniXNU/Adreno740/blob/main/NativeAdrenoClient.h), [Adreno740 `NativeAdrenoVm.h`](https://github.com/UniXNU/Adreno740/blob/main/NativeAdrenoVm.h) | `NativeAdrenoTransport`, `Method 21 SubmitManifestFlex`, BO lifetime, GPU mappings, and fences |
| GPU SMMU | [UniXNU/ArmSmmu4K](https://github.com/UniXNU/ArmSmmu4K) | 4 KiB GPU page tables with 2 MiB block and 64 KiB contiguous mappings |

## 1. Match the GPU generation and OS ABI

[Adreno740](/drivers/adreno740) implements the A740 kernel GPU interface (`NativeAdrenoABI v2`). [NativeMetal](/drivers/native-metal) targets A740 directly through `cpp/air-to-nir`, `cpp/pm4-a740`, and `rust/backend-xnu-adreno`. Identify the target GPU revision and compare register, firmware, packet, and memory interfaces. For another GPU generation, implement the matching kernel backend and PM4/compiler support before enabling its frontend.

For another A740 board, collect GPU/GMU registers, interrupts, SMMU context and stream IDs, firmware, power domains, clock/voltage levels, interconnect votes, RAM reservations, and scanout layout.

## 2. Adapt power and firmware inputs

Read [UniXNU-sm8550-common](https://github.com/UniXNU/UniXNU-sm8550-common/tree/main/kits) and the [reference board package](https://github.com/UniXNU/UniXNU-sheng/tree/main/package). `Sm8550Platform` supplies shared GMU operations and command-database handling. `ShengGmuVotes.c` and `ShengGmuVotesSource.h` supply the board's OPP and bandwidth policy.

The reference recipe `scripts/build-adreno740-kits.py` embeds these local inputs:

| Firmware | Purpose |
| --- | --- |
| `qcom/gmu_gen70200.bin` | GMU image |
| `qcom/a740_sqe.fw` | Command processor firmware |
| `qcom/sm8550/sheng/a740_zap.mbn` | Board's signed ZAP image |

Adapt the extraction paths and SHA-256 pins in `scripts/data/adreno-inputs.json` to the target's verified firmware and record provenance in `proprietary-files.txt`.

**Expected result:** GMU starts and responds over HFI before any command submission.

## 3. Establish memory and command submission {#memory-path}

1. Configure [ArmSmmu4K](/drivers/arm-smmu4k) with 4 KiB GPU page tables (matching either the default 16 KiB CPU + 4 KiB GPU hybrid mode or the optional 4 KiB CPU mode). Use 2 MiB block and 64 KiB contiguous entries for large aligned allocations to cut TLB misses.
2. Adapt reserved memory and GPU virtual-address windows so scanout, firmware, ring, and client allocations remain within owned ranges.
3. Confirm CP initialization, ring progress, `Method 21 SubmitManifestFlex` submissions, and fence completion with bounded PM4 work.
4. Verify client teardown, mapping lifetime, and guilty-job recovery on fault.

`Adreno740` and `ArmSmmu4K` follow these low-overhead rules:

| Operation | Rule |
| --- | --- |
| Object lookup | Indexed by handle, bounded by available memory. |
| Allocation | System memory `IOBufferMemoryDescriptor` (write-combined, wired via `prepare()`); contiguous allocations only when explicitly requested. |
| Map of owned memory | `ArmSmmu4KLiveMapContextBatchExclusive` skips existing-range alias checks; promotes aligned ranges to 2 MiB or 64 KiB mappings. |
| Map of imported memory | Exclusive fast path when cache class matches and pages do not overlap driver BOs; otherwise checked batch map. |
| Unmap | Up to 512 pages: per-page `TLBIVAL`; larger ranges: ASID invalidation. |
| Submission | No unconditional TLB invalidation; stalled fences invalidate during recovery. |

The boot log rows `[vm map]`, `[vm unmap]`, `[vm kinds]`, and `[bo memory]` report operation counts and timings.

## 4. Scheduling and preemption {#scheduling}

`gpu-preempt=2` enables two-ring scheduling: high, normal-high, and real-time requests run on ring 0 while normal, low, and background requests run on ring 1. Preemption saves GMEM, runs the counter SRAM postamble, and restores each ring's executed SMMU page table. Queues preserve FIFO ordering across priority changes.

`NativeMetal` and `Adreno740` use bidirectional GPU/DPU fence synchronization with [GopFramebuffer](/drivers/gop-framebuffer) so compositor `IOSurface` frames present directly to SM8550 DPU 9.0 pipes without tearing or unnecessary GPU copies.

## 5. Build and stage NativeMetal

1. Run offline schema, C++, Rust, and AIR compiler verification in `NativeMetal`:

```sh
python3 tools/verify_schemas.py
python3 tools/run_cpp_tests.py
RUSTFLAGS="-D warnings" cargo test --workspace
python3 tools/verify_rust_cpp_e2e.py
python3 cpp/air-to-nir/tools/run_air_tests.py
```

2. Build the `NativeAdrenoMetalV2` bundle for the target OS profile (`macos27` or `ios27`) and stage it into the runtime GPU addon (with `gpu-addon=1` and matching owner trust cache). See [Device packaging script](/porting/packaging).
3. Keep the existing Data seed so persistent Format-v3 AIR->NIR->IR3 shader caches and user data remain intact across updates.

**Expected result:** Metal device discovery, `NativeAdrenoABI v2` submission, AIR -> NIR -> IR3 compilation, GMEM/UBWC 4.0 rendering, and DPU 9.0 presentation all succeed with zero SMMU faults.

## 6. Frame diagnostics {#frame-path}

Enable [GPU frame diagnostics](/porting/gpu-diagnostics) (`log=1 gpu-trace=1 gpu-perf=1`) to trace command creation, `metal-plan` lowering, PM4 emission, `SubmitManifestFlex` kernel dispatch, GPU pass duration, and DPU 9.0 flip/latch timing on a unified timeline.

## Next step

Continue with [GPU frame diagnostics](/porting/gpu-diagnostics) or [Wi-Fi](/porting/network), or return to the [driver checklist](/porting/drivers).
