# Adreno740

::: warning LLM-Docs progress and PR requirement
Before modifying `Adreno740` or submitting a GPU pull request, check [UniXNU/LLM-Docs](https://github.com/UniXNU/LLM-Docs) for current progress, boot arguments, known limits, and previous findings. Any GPU pull request must update `UniXNU/LLM-Docs` and cross-link both pull requests per [CONTRIBUTING.md](https://github.com/UniXNU/LLM-Docs/blob/main/CONTRIBUTING.md).
:::

Adreno740 implements the A740 kernel GPU interface on SM8550. It owns GPU memory mappings, command submission, fences and CP/GMU initialization. The board supplies firmware, power votes and display integration. See the [GPU adaptation procedure](/porting/gpu).

## Runtime path

Mainline: `Metal API -> NativeMetal (AIR -> NIR -> IR3 + PM4) -> Adreno740 -> ArmSmmu4K (4 KiB GPU SMMU) -> A740`.

Each client has an address space and queue range. The GPU uses 4 KiB SMMU pages via [ArmSmmu4K](/drivers/arm-smmu4k) (with 2 MiB block and 64 KiB contiguous mapping promotion), pairing seamlessly with both the default 16 KiB CPU page tables and the optional 4 KiB CPU mode. `NativeAdrenoABI v2` provides **Method 21 (`SubmitManifestFlex`)** for direct native PM4 command-buffer submission from [NativeMetal](/drivers/native-metal) with bidirectional GPU/DPU fence synchronization. Owned buffers use system memory; imported pages retain their owners. Allocation capacity follows available memory. Mapping handles are indexed, and unmap invalidates the affected translations.

(The legacy `AdrenoMetal` / `metal2vulkan` / Turnip path is deprecated and not recommended.)

## Scheduling

| Requested priority | Ring in mode 2 |
| --- | --- |
| High (0), normal-high (4), real-time (5) | 0 |
| Normal (1), low (2), background (3), unspecified | 1 |

The task's GPU role selects its foreground or background request. Ring 0 takes precedence; ring 1 gets service when ring 0 is idle or its oldest job has waited 250 ms. An aging grant gives ring 1 a 2 ms service interval, preventing immediate switch oscillation. Switch completion immediately reevaluates queued high-priority work. Scanout observes the completed prefix across both rings. A queue stays on its existing ring until its outstanding prefix completes, preserving FIFO across priority changes. IB handles identify command storage and do not infer resource dependencies. Client queues share kernel FIFO ordering; unresolved syncs wait for producer submission.

Each ring tracks its queued context and page table. The CP records the executed table after `CP_SMMU_TABLE_UPDATE`, and preemption restores that snapshot. Context switching saves GMEM, runs the performance-counter SRAM postamble and holds the GMU keepalive vote until the incoming WPTR is restored. Read pointers come from each ring's own shadow. Active jobs retain their ring identity when the fence-history table wraps.

The reference enables mode 2 with `gpu-preempt=2`. Mode 1 sends only low/background requests to ring 1; mode 0 uses one ring. CPU-only page-table switching also uses ring 0. The switch watchdog is 1 s. A failed switch disables further preemption and recovery replays pending work on ring 0; diagnostics retain the failure. `gpu-preempt-min-slice-us` (default `1200`, range `0..4000`) sets the minimum ring 1 execution slice in microseconds when ring 0 has no queued work.

## Client import coherence and cache maintenance

- **Opt-in WB-IS RW coherent imports**: When `gpu-import-rw-coherent=1` (default), non-compositor clients can opt into write-back inner-shareable RW imports (`NativeAdrenoParamsImportRwCoherent = 128`) for eligible surfaces, excluding compositor scanout and `ownerUncached` pages.
- **Verified WC import probing**: `BoMap` accepts `NativeAdrenoMapFlagRequireUncached = 1` (`NativeAdrenoParamsImportUncachedProbe = 256`) and succeeds only when the imported pages are verified `ownerUncached`, allowing userspace to skip redundant submit-time `dc cvac`.
- **Two-phase unlocked completion retirement**: Completion-side `dc civac` executes after releasing the global submit lock while blocking concurrent submissions for cross-VM alias safety and preserving per-ring retirement order.
- **Submit cache skipping and scheduler hook**: `gpu-impw-seed-skip` defaults to `2` (skipping eligible read and write submit cleans when `cpu_tag` and page ranges match while keeping completion maintenance). `NativeAdrenoPublish.cpp` exports `native_adreno_submit_count()` and calls the weak-imported `sheng_sched_note_gpu_client_thread()` hook on non-compositor submissions.

See [Boot arguments](/xnu/boot-arguments#gpu-driver-arguments) for the full list of kernel switches and rollback values.

Scheduling recovery replays every unfinished job from the oldest fence. A captured SMMU fault selects guilty-job recovery and records the fault before reset. Each failed switch contributes one timeout. GPU trace event 70 records the recovery fence, completed prefix, replay count, policy flags and SMMU registers.

## Build and verification

From the resolved iOS 27 target tree, with `UNIXNU_XNU_ARCH=arm64e` and `UNIXNU_IOS_VERSION=27.0`:

```sh
python3 scripts/build-arm-driver.py Adreno740
python3 scripts/build-adreno740-kits.py
python3 scripts/check-native-adreno-scheduling.py
```

The host scheduling check runs the real ring, preemption and submit code over software register peers with address and undefined-behavior sanitizers. It checks packets, GMEM and keepalive sequencing, timeout handling, page-table snapshots, priority routing, FIFO and fence-history rollover. Hardware qualification requires concurrent clients, repeated ring switches, correct pixels and frame-pacing measurements.

See [NativeMetal](/drivers/native-metal) for the mainline Metal frontend, shader caches, and plugin staging (and [AdrenoMetal](/drivers/adreno-metal) only for deprecated legacy installations).

Frame diagnostics retain allocation, command, completion and GPU/display timing. Pixel capture is disabled. See [GPU frame diagnostics](/porting/gpu-diagnostics).

The hang check captures CP state before recovery and retains it until the next hang. `native_adreno_stall_hang` identifies the snapshot. For faults whose upper address word is zero, `native_adreno_stall_fault` searches the job's IB1s and up to 512 referenced IB2s for the low word and nearby bases followed by zero. These are candidates for inspection, not decoded address operands. A new snapshot clears the previous search.
