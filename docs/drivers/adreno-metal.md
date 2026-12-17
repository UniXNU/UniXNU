# AdrenoMetal (Deprecated)

::: danger Deprecated / Not Recommended
`AdrenoMetal` (`metal2vulkan` + Vulkan/Turnip) is **deprecated and not recommended** for new ports or active development. Use [NativeMetal](/drivers/native-metal) (direct AIR -> NIR -> IR3 + native Adreno 740 PM4, zero `metal2vulkan` or Vulkan/Turnip dependency) as the mainline Metal frontend for macOS 27.3 and iOS/iPadOS 27.
:::

::: warning LLM-Docs progress and PR requirement
Before modifying GPU components or submitting a GPU pull request, check [UniXNU/LLM-Docs](https://github.com/UniXNU/LLM-Docs) for current progress, boot arguments, known limits, and previous findings. Any GPU pull request must update `UniXNU/LLM-Docs` and cross-link both pull requests per [CONTRIBUTING.md](https://github.com/UniXNU/LLM-Docs/blob/main/CONTRIBUTING.md).
:::

`AdrenoMetal` is the legacy Metal frontend that publishes a Metal device through `MTLAddDevice`, translates AIR through `metal2vulkan`, compiles SPIR-V with Turnip, and submits work to [Adreno740](/drivers/adreno740). For active development and new boards, migrate to [NativeMetal](/drivers/native-metal).

## Legacy runtime integration

`AdrenoMetal` builds against the `UniXNU/metal2vulkan` fork (`development` branch).
Its source revision and file checksums are pinned in
`scripts/data/gpu-metal-vulkan-inputs.json`, and the repository carries 15 patches
under `drivers/AdrenoMetal/bridge/patches` alongside the fork changes.

```sh
python3 scripts/check-metal2vulkan-pin.py --latest
python3 scripts/build-adreno-metal-bridge.py --target macos27 --check-only
```

The target check type-checks arm64e without linking a plugin or assembling an
image.

Memoryless textures use pooled private storage. Two-plane YCbCr IOSurfaces
convert via compute with seed-tracked refreshes. Read-only no-copy host-memory
buffer imports and zero-copy in-place linear textures (with
`VK_EXT_attachment_feedback_loop_layout`) are supported, and cubic samplers fall
back to linear filtering. Tile pipelines, extended-range conversions and kernels
requiring the external stage helper remain unintegrated and report errors.
Runtime v2 exposes no resource overlap query, so the frontend retains its
conservative dependency wait.

The native display driver presents completed images. Runtime initialization
uses the explicit nonpresenting instance contract, which omits surface and
swapchain requirements and retains all rendering and memory checks. DEBUG
device-open failures include the full runtime reason in stderr and `timing.log`.

## Rendering and interfaces

| Area | Behavior |
| --- | --- |
| MSAA policy | All clients use one sample for textures, pipelines and render passes by default. Resolve targets receive the rendered output; load and store-and-resolve preserve the source. `NATIVE_METAL_SINGLE_SAMPLE=0` preserves a process's requested sample counts; `1` forces single-sample rendering. |
| Indirect resources | Single and batch `useResource` and `useHeap` declarations retain their owners through GPU completion. Compute and render barriers use the runtime hazard tracking. |
| Native display | IOSurface writes publish scheduling after the final driver submission, so the display fence snapshot includes the current frame without waiting for GPU completion. |
| Heap resources | Buffer and texture `makeAliasable` release their heap ranges. |
| Texture layout | The frontend retains `allowGPUOptimizedContents` metadata. Runtime v2 does not expose a separate layout-policy option. |
| Texture channels | Texture descriptors and views preserve all four swizzles, including explicit zero and one. |
| Copies and raster state | Blits cover the requested mip and slice ranges. Viewport and scissor setters forward every entry, up to 16. |
| Compressed input | A zero-length no-copy compressed texture infers its DroidVM layout size and retains the owner's deallocator through use. |
| Source compilation | `mathMode` selects safe, relaxed or fast arithmetic. `mathFloatingPointFunctions` independently selects fast or precise FP32 functions. Older option objects use `fastMathEnabled`. |
| Functions | Function constant dictionaries expose names, indices and types. Function and compute-pipeline completion selectors report results. `specializedName` is the exported name; source lookup retains the original definition. |
| Constant tables | Dynamically indexed constant tables larger than 4 KiB use shared constant storage. Constant pointer casts and GEP expressions retain their offsets. |
| Memory accounting | Device allocation totals include pooled, dedicated and imported backing. Texture sizes come from their backing allocation. The recommended working set is RAM / 4, capped at 2 GiB. |
| Queue capacity | `newCommandQueueWithMaxCommandBufferCount:` uses the runtime's outstanding-buffer limit. Uncommitted destruction releases a slot; completion releases it after handlers return. |

A render pass that fails encoding returns an encoder and reports a command-buffer error. This supports callers that cache encoder methods.

Uniform shader arrays span the aligned device uniform range limit. This covers the residual offset of a binding within a shared descriptor range. The compiler cache identity includes the array layout semantics.


Small buffers share 64 KiB blocks with 256-byte placement alignment. Placement
leases live until the runtime releases every GPU reference. The runtime expires
idle allocations after 250 ms and retains at most one 16 MiB reserve per memory
class. Imported writable memory keeps a stable Darwin VM alias until Vulkan
releases the import. Reusing the caller's address does not replace the live
import's pages.

## Native half arithmetic

On A740, half FMA uses float32 multiply-add followed by conversion to half, with a one-half-ULP bound for normal half operands and results. Half division scales both operands by the same power of two to keep the native divisor in `[2^-14, 2^14]`: large divisors use `2^-2`, small divisors use `2^10`. Normal operands and results follow Vulkan's 2.5-half-ULP bound; the device's float controls determine denormal behavior.

Other eligible half operations use `RelaxedPrecision` with `HalfChainPolicy::AtExits`. The source-derived arithmetic inventory records each operation's `PrecisionNote`; the runtime policy log records the selected device capabilities.

Run the source audit against the selected core and translator checkouts:

```sh
python3 drivers/AdrenoMetal/tools/audit-runtime-fast-paths.py \
  --core /path/to/UniXNU --translator /path/to/metal2vulkan \
  --mesa-source /path/to/mesa --output build/runtime-fast-paths.json
```

The report lists policy defaults, Turnip options and each arithmetic gate's availability in the selected revision. `--runtime-policy` attaches a captured device profile and runtime verdicts.

## Cache and priority

Clients with the same UID use `Library/Caches/org.unixnu.metal` under their account home when writable. Sandbox restrictions select a private cache. `NATIVE_METAL_SHARED_CACHE_DIR` selects another shared root; an empty value disables sharing. The cache covers Apple frontend output, runtime artifacts and Turnip IR3. Concurrent pack imports use distinct temporary files. Pipeline journals are per process.

Submission placement follows the rewritten runtime's device checks. The old
`metal-flow` mode selection and v1 `FL` counters are unavailable.

Turnip chooses tile memory or system memory for each render pass, and concurrent binning is on. `tu-debug=<flags>` sets `TU_DEBUG` for every Metal process: `gmem` renders every pass in tile memory and `nocb` turns concurrent binning off. `tum=a` alternates between Turnip's choice and tile memory every eight seconds for measurement.

Logical Metal queues share one Vulkan queue and kernel queue per process. The frontend forwards the most urgent **current** request among live queues. Lowering or destroying a queue removes its boost. Getters report each queue's own request; setters report backend acceptance. The kernel chooses foreground or background priority from the task's GPU role. Priority policy does not use process names.

## Shader priming and diagnostics

Source and packaging: [AdrenoMetal](https://github.com/UniXNU/AdrenoMetal/pull/38), [UniXNU](https://github.com/UniXNU/UniXNU/pull/271), [sheng](https://github.com/UniXNU/UniXNU-sheng/pull/107).

On macOS, open **Shader Cache** and click **Start** to compile the system inventory. The window shows library progress, compiled functions, failures and missing inputs. **Stop** finishes the current compilation before stopping. Starting again keeps successful checkpoints and retries failed entries. Administrator authorization gives the worker access to the shared system cache. Closing the window keeps the requested task running.

The macOS addon installs `/Applications/Shader Cache.app` and a login agent that registers it with LaunchServices in each Aqua session. Registration does not start shader compilation. Build it with the macOS plugin:

```sh
python3 scripts/build-adreno-metal-plugin.py --target macos27 --no-replay
```

The runtime build inventories `.metallib` files from OS, SystemOS and App. The worker uses reflected constants and vertex inputs for default compute pipelines and BGRA8/RGBA16Float render variants. Apple GPU machine-code archives are counted separately. A library enters `prime-done` after all selected variants compile. Missing inputs and refused variants produce an incomplete result.

The worker stores status in `shader-cache.plist`, its active-task lock in `shader-cache.lock`, and checkpoints beside `prime.log` under `/private/var/tmp/NativeAdrenoMetal.cache`. Checkpoints retain the translator and Turnip identity. All Metal clients read the shared cache through `/Library/GPUBundles/NativeAdrenoMetal.cache`.

Read status or summarize a captured cache:

```sh
'/Applications/Shader Cache.app/Contents/MacOS/ShaderCache' --status
python3 scripts/analyze-metal-prime.py CAPTURED_CACHE_DIRECTORY
```

On iPadOS, the render server compiles the inventory while idle and reports progress through `PR`, `PRb` and `PRc`.

With `diag=1`, `MEM2` records live memory gauges and `RT2` records submissions,
copies, pipeline creation, cache activity, allocations and first-use waits. The
old runtime-v1 statistics queries report an unavailable schema. The bounded bridge
ring records commit and completion events; it does not provide Vulkan submission
timestamps. Detailed sampling stays off in release configurations.

With `diag=1` or `gpu-trace=1`, the system cache also holds bounded `timing.log` (512 KiB) and `runtime-policy.log` (64 KiB). The timing log contains per-encoder timings and command buffers taking at least 8 ms. The policy log records the actual device policy, float controls and runtime path checks. Both files are included in sheng's diagnostic export.

Imported surfaces and padded textures take the runtime's in-place route after its device check accepts the layout and usage. The runtime selects submission grouping and queue sharing from the device's supported capabilities and its submission checks. Idle resource cleanup waits for the next expiration deadline.

## Performance acceptance

Use a fixed scene, display mode, battery range and temperature range. Record the source revisions and window state with the capture. The performance target has these checks:

| Area | Target |
| --- | --- |
| Shader coverage | This boot's whole-system pass reports complete, with every eligible library finished and no failed or missing entry. The warmed scene adds no compilation misses. |
| Fast paths | Every policy field has a recorded device-capability decision. Supported native approximate operations retain their required precision semantics. |
| Frame cadence | During continuous animation, the 99th-percentile display interval fits one scan period, allowing timestamp resolution. At 120 Hz the period is 8.333 ms. |
| Scheduling | GPU-ready work has at most 0.25 ms of avoidable scheduling delay at the 99th percentile. Every larger interval has a trace identifying its dependency or bottleneck. |
| Hardware throughput | Isolated arithmetic and bandwidth probes reach at least 95 percent of the same device's calibrated native throughput with matching formats, precision, clocks and temperature. |
| Correctness | The scene completes with matching output, no GPU faults or recovery, and no client crashes. |

Compare CPU and GPU durations within their own clock domains. Calibrate timestamps before combining them. Retain the capture for each unmet target and use it to select the next change.

## Build and checks

From the resolved iOS 27 target tree:

```sh
python3 scripts/build-turnip-darwin.py --target ios27
python3 scripts/build-adreno-metal-plugin.py --target ios27
python3 scripts/check-native-metal-frontend-host.py
```

`NMB_PREBUILT_BRIDGE` selects a bridge archive metadata file. The builder checks its target, translator tree, component, wrapper, fixtures, manifest and archive digest against the selected sources before reuse. Source builds retain a two-hour Cargo budget. `python3 scripts/package-metal-bridge.py OUTPUT.tar.zst --target macos27` packages the current archive, its identity and tracked component sources for CI reuse.

The normal build uses the pinned `UniXNU/metal2vulkan` fork and recorded Turnip patches, and enables Mesa's disk shader cache. The host check programs exercise rendered pixels, resolves, resource aliasing, swizzles, copies, callbacks, queue limits and priority aggregation. End-to-end macOS 27.3 rendering, zero-copy host-import linear textures and fault-free SMMU/GPU execution have been validated on `sheng`.

See the [GPU adaptation procedure](/porting/gpu) for staging and board inputs.

Frame diagnostics retain allocation, command, completion and GPU/display timing. Pixel capture is disabled. See [GPU frame diagnostics](/porting/gpu-diagnostics).

With `gpu-trace=1`, kernel event 65 identifies the Metal device and command queue used by `iconservicesagent`. Up to eight `metal-work` records report completion status, draw count and dispatch count for command buffers with GPU work.

`wallpaper-freeze=1` isolates wallpaper rendering. A Poster renderer retains its first successfully drawn and stored IOSurface output of at least two million pixels, then parks later command buffers before runtime submission. Parked buffers remain committed and unscheduled; their owners and queue leases stay retained. Previously submitted work completes normally. PosterBoard, backboardd and other clients continue submitting. The mode defaults to off.

Detailed latency records identify slow encoder calls, callback invoke addresses and resource destruction. Kernel sampling of the render, encode and completion threads correlates upstream waits.

With `diag=1`, encoding batch end records (type 14, phase 3) store encoding-thread CPU microseconds in field `d`. Compare this with paired start/end wall time to distinguish work from waits. `TUC` reports Turnip BO cache lookups, hits, inserts, evictions and full flushes.

The Darwin backend selects cached-coherent memory only when the kernel advertises `NativeAdrenoParamsOwnedCoherent`, matching its CPU mapping mode. Calibrated timestamps use the native GMU timestamp ABI after a successful monotonic clock probe. DEBUG logs record both capability sources. The local coherent-memory test profile requires `gpu-owned-coherent=1`; device rendering remains to be qualified.

## Compositor worker scheduling

The render server installs user-interactive QoS before each runtime worker is ready. Once the encoder adopts CoreAnimation's Mach scheduling policy, it transfers that policy to the four runtime workers. Thread rights are bounded and failed applications are retried. The Darwin fence watcher inherits its requesting thread's QoS and relative priority. Ordinary clients, compiler threads and cache helpers keep their scheduling behavior. The additive `nmb_device_open_with_worker_start` accepts a process-lifetime, thread-safe callback; the original open function remains available.
