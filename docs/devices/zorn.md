# Redmi K80 \(zorn\)

[kerrinz/UniXNU-zorn](https://github.com/kerrinz/UniXNU-zorn)

<div v-pre>

K80 iOS 26 r398-r399: 48 stock apps, WCN7850 Wi-Fi, ADSP audio, NativeMetal bb5a94e, and always-on 3-buffer SwapWait zero-copy at 97.22 wall / 102.00 fps.

Source record: [porting.toml](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/porting.toml), `1f9e46fd47fedb5077ea20a9e23d76fb4665eed0`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

### Hardware and dependencies {#configuration-inputs}

- K80 / SM8650-AB; iPad7,1 / j120ap, iPadOS17.7.11 /21H461, XNU d8b80295118ef25ac3a784134bcf95cd8e88109f; source-pins.json and unixnu.lock bind the prepared dependencies.

### Configuration {#configuration-configuration}

- Root board schema2; record schema1. ARM64, tracked board-local SoC slice, OS and device layers; zorn\_union\_defconfig and explicit complete patch/archive arrays.

### Procedure {#configuration-procedure}

- Resolve with unixnu status --json in a separate output root; validate this record and compile dts/zorn.dts before building a new format2 image.

### Development findings {#configuration-findings}

- Format2 board and concise record match unixnu64 and iPadOS17 compat. 23G90 profile isolates arm64e 16K ABI; package.yml adds data\_size\_gib and NativeMetal bb5a94e staging checks, CI pins 06bd2528, and configs use repo-relative paths.

### Completion criteria {#configuration-completion}

- Identity, selected components, source pins, configuration fragments, patch order and board package match the intended build route.

### Current limits {#configuration-limits}

- 23G90 native release requires the pinned Xcode and private prepared source tree, runtime and firmware inputs.

### Next action {#configuration-next_action}

- Keep the compiled 23G90 release bound to its exact source and firmware input checksums.

### Evidence {#configuration-evidence}

- `source`: [Root board now uses schema2 with four profiles,9 components and explicit157-patch order. The retained diagnostic board is SHA-pinned; host migration checks do not qualify a new native kernel or device run.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/repository-format.md)
- `source`: [Format2 four-layer/9-component/157-patch resolution, DTS/ADT/tree, official catalog metadata simulation and fixed legacy-selection host checks passed. Source/record files remain uncommitted; this is not a new native kernel or phone result.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/format2-documentation-sync-2026-10-30.json)
- `source`: [Exact historical record;all original evidence and limits retained. Internal references use the repository root. Not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)
- `source`: [Current root parses and stays below48KiB;size guard and official-scanner regression reject truncated history and accept complete concise input. No published historical source revision is reassigned.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/catalog-ingestion-2026-11-17.md)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- uefi-zorn board package; existing Mu-Silicium/EDKII and giulia SM8650 DXE inputs; GOP and PSCI SMC handoff.

### Configuration {#firmware-configuration}

- FD base0xA7100000/size0x300000; shim window0xA8000000..0xB8000000; mailbox0xA7601000; menu countdown5s.

### Procedure {#firmware-procedure}

- Stage the board package, verify FD/module input manifests and use the guarded device packer; each device observation requires independent watchdog and bounded recovery.

### Development findings {#firmware-findings}

- UEFI menu and DarwinBoot handoff reach the recorded kernel. Existing touch power/clock handoff supports the FT3683 kernel path. Latest CPU/display trials reused the bound FD.

### Completion criteria {#firmware-completion}

- Firmware, menu, sidecars, memory window and actual kernel agree, and fresh recovery evidence is bound to the run.

### Current limits {#firmware-limits}

- The board repository is not the full Mu-Silicium tree. Vendor DXE inputs remain proprietary; the exact hardware reset source was not separately established.

### Next action {#firmware-next_action}

- Preserve the known FD and touch handoff. The closed checkpoint FD and distinct terminal media candidate are built/audited in isolation. The latter remains unexecuted pending exact owner permission and all fresh runtime guards.

### Evidence {#firmware-evidence}

- `source`: [Archived UEFI touch power/clock handoff supports the FT3683 kernel communication path; this update reused the recorded FD and made no firmware build.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/touch-power-handoff-result.json)
- `source`: [Publication reconciles current244 evidence,retained17/Data baselines and exact source ownership. Fixed official package entry only plans the default17 profile;26 source archive is not a generic release claim. Existing dated source/host/device scopes remain distinct;no historical revision is reassigned,no new firmware build or device action by publication.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/progress-2026-11-16-ios26.md)
- `source`: [Exact historical record;all original evidence and limits retained. Internal references use the repository root. Not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- Actual per-core MIDR/MPIDR, PSCI CPU\_ON, GIC,19.2MHz timer, IPIs and original XNU startup interfaces; all8 core gates and9 mapping rounds.

### Configuration {#cpu-configuration}

- Eight-core debug builds default to publication1, other profiles0; explicit0 remains a diagnostic control. Original2s gate and all preflight checks remain.

### Procedure {#cpu-procedure}

- Independently assemble current start.s, compare the complete object SHA, audit final code, and bind boot/kernel/inputs/fresh log before interpreting a run.

### Development findings {#cpu-findings}

- 75b9ca39: 0-fail/1-pass; cleaning cpu\_ttep \(8B\) passed all 8 cores/9 mapping rounds.
- Two uninstrumented layouts 16KiB apart passed preflight; old 5b claim withdrawn \(stale start.o\).
- c50 final capture passed status0 on all 8 cores with USER/SYSTEM accounting.
- CPU-owned memory caller exports full preflight gate; tracked CPU evidence scrubbed to repo-relative paths.
- r300 policy: touch+present idle CPU2-7 preference with 81/85C hysteresis; no RT override.

### Completion criteria {#cpu-completion}

- Per-core identity/timer/IPI/bound work and mapping cleanup pass; startup failures remain preserved and stress/long-term stability are tested separately.

### Current limits {#cpu-limits}

- The narrow publication evidence does not explain every historical GUI stall. a889 passed CPU/Data/dim64 but remained on the Apple logo. Accounting is cumulative and serial, not simultaneous utilization, idle%, MHz or FPS.

### Next action {#cpu-next_action}

- Preserve the existing iOS 26 CPU-rendered lockscreen baseline. Use the observed iOS 26 eight-core accounting result as the CPU checkpoint for the lockscreen branch.

### Evidence {#cpu-evidence}

- `source`: [Archived identical75b9ca39-kernel controls:0-fail/1-pass/0-fail/1-pass, with late TTBR1=0 versus the CPU0 root; original gates unchanged.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/cpu1-root-publication-controlled-2026-10-30.json)
- `source`: [The owner-accepted iOS 26 CPU desktop boot 996ff287 again reported eight online cores. All eight IDs showed increasing XNU USER and SYSTEM accounting. The boot returned automatically to TWRP.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-ios26-cpu-desktop-touch-eightcore-milestone-2026-11-13.json)
- `source`: [Exact historical record;all original evidence and limits retained. Internal references use the repository root. Not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Nominal12GiB SKU; actual UEFI memory ownership,4KiB page tables, PAN, DMA constraints and reserved regions.

### Configuration {#memory-configuration}

- Qualified debug profile uses8192MiB. The256MiB decompression window is separate from XNU-owned RAM. The new DTS nominal map is not qualification of all12GiB.

### Procedure {#memory-procedure}

- Check reserved regions, owned allocation, page tables and UFS DMA separately; use bound mapping/cleanup results.

### Development findings {#memory-findings}

- An 8GiB window reached lock screen/desktop; original VM-map init and cross-core mapping paths retained; memory evidence scrubbed to repo-relative paths.

### Completion criteria {#memory-completion}

- No region overlap or DMA escape, with repeated allocation/free, mapping and stress/error-path evidence.

### Current limits {#memory-limits}

- Full12GiB, long-term pressure and every historical lock/pmap/exec compatibility change remain unqualified.

### Next action {#memory-next_action}

- Audit the migrated hardware description and reserved regions before any new memory-window qualification; do not enlarge the tested window or clear locks.

### Evidence {#memory-evidence}

- `source`: [Board memory/VM-map investigation and compatibility limits are retained; the8GiB desktop result does not qualify the full nominal12GiB map.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/review-2026-10-28-official-houji.md)
- `source`: [Exact historical record;all original evidence and limits retained. Internal references use the repository root. Not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)

## Storage and root {#storage}

`implemented`

Components: `VerifiedRoot`, `RamBlock`, `AppleKeyStoreState`, `SoftwareAES`.

### Hardware and dependencies {#storage-inputs}

- Actual UFS capacity/GPT evidence, SHNGROOT manifest and owner policy, original APFS/IOStorageFamily, immutable seed and retained Data marker.

### Configuration {#storage-configuration}

- OS/SystemOS read-only. After owner stock reflash:slotA/OrangeFox, dedicated64GiB unixnu, exact GUID b279731f-ccad-4ef5-a8b7-e7440cd08de3 andLBA47271680..64048895. New8GiB Data window:unixnu-relative16GiB/2097217 blocks; same seedUUID C7D77FF3-6437-4C4A-8E05-E8E239AC1641, fresh metadata cookie1535636492. Old192GiB/cookie2dde8229 evidence is historical.

### Procedure {#storage-procedure}

- Verify window/seed/marker and reject out-of-range access; preserve existing initialization and observe APFS mount and cross-boot retention.

### Development findings {#storage-findings}

- 23G90 HFSX Data \(r20..r286\): APFS spoof, clonefile/VNOP\_LINK, race-free placeholders \(48/48 apps, Boot2 nstg=3/0/0/0/0\), ZornWallpaperLog26, 128KiB hfs\_journal cap, OSKext guards, WB GPU pool, Route3 NativeMetal+LLCC, WaitFence fast path, QSEED 25ms retry, TSENS 105C stop, --display-gamut sRGB, --zorn-audio-adt, --data-size-gib 1..4.
- r300 pack checks 5 baseline + Metal/PosterInit/HAL CDHashes and linked bytes; r298 missing six rejected offline. No new Data admission.

### Completion criteria {#storage-completion}

- Read-only system identity, bounded Data reads/writes, retained metadata and refusal/recovery errors remain traceable.

### Current limits {#storage-limits}

- Android boot/switching, power-loss and storage stress unqualified. Dedicated 64GiB unixnu retains 17 Data 8GiB and 26 Data 4GiB. Writable 23G90 APFS remains pending.

### Next action {#storage-next_action}

- Keep verified HFSX baseline and journal/OSKext/GPU-pool guards while advancing writable 23G90 APFS.

### Evidence {#storage-evidence}

- `source`: [d123c2b1:5961 files/6 containers,17 INVALID\_PERSONA. f3b09784:skipsetup,no getfsstat scan/apps by 290s,0 Data errors,TWRP 336.37s,7 guards. APFS UUID/data kept.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-ios26-migration-catalog-23g90.json)
- `host`: [05af3f55: 5 rollback cuts pass; first APFS resume compares 454824 pages. 23G90 writer pending.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-ios26-apfs-data-23g90.json)
  Command: <code>python3 patches/storage/ios26-apfs-volume/check-provider-package.py ../out/zorn/ios26-stock-app-scan-inputs-23g90/official-apfs-data/serialized-store-barrier/kernel</code>. Revision: `25c57e0e9b68bf452dd1986914525edc9d2320bc`.
- `source`: [8GiB UFS kept Data UUID/cookie,0 RAM/Data errors,touch unresponsive.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/data8-retained-touch-result.json)
- `source`: [Historical ledger, repo-relative paths.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)
- `source`: [Short-write completion passed 11 host cases and 16KiB arm64e link/pack. Unbooted. App cause unproven.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-ios26-keystore-output-2026-11-26.json)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- GOP framebuffer0xFC400000,1440x3200,5760row bytes,32bpp; O11 DSI panel and DCS0x51/0x52.

### Configuration {#display-configuration}

- CPU presentation/display-mode3; brightness-mode3 fixes XNU panel value64 and reads it back. Optional v19 retirement/vsync observation retains old log fields.

### Procedure {#display-procedure}

- Bind actual linked display objects, menu and fresh log; qualify screen appearance independently of transfer counters.

### Development findings {#display-findings}

- v572 held 2-TE 552.84s; startup-dim10 sets DBV/10. r245 verified dynamic wallpaper \(ZornPosterInit26\); added drivers/QcomIris + SM8650 video/SMMU driver. r368-r384 verified 1-scan DPU SMMU zero-copy direct scanout \(zc=80000003, &gt;99.8% direct flips, 0 faults\) and ZornUiSwipe26.inc \#ifndef ZORN\_SWIPE\_BENCH guard.

### Completion criteria {#display-completion}

- Correct stride/pixels, observed system output and bounded brightness readback; continuous presentation and recovery require separate tests.

### Current limits {#display-limits}

- Single camera frames do not qualify full observation window. Value64 is not calibrated nits/percent.

### Next action {#display-next_action}

- Publish SupportRelbufInfoCb \(type 7\) for 3-buffer swapchain and advance QcomIris HEVC decode.

### Evidence {#display-evidence}

- `source`: [dd0a871d:DBV307-&gt;30;autoTWRP337.19s;7windows unchanged;Data6/6 retained. Native fsctl ENOTTY;no personal persona/App scan/cadence.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-ios26-native-fs-control-2026-11-26.json)
- `source`: [Presenter wakes producers on terminal failure and retains unknown frames. Kernel d9f6759d linked offline.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/gpu-k80-presenter-terminal26.json)
- `source`: [Historical exact-input results,commands and limits preserved at linked artifact/archive;not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v251-lazy-session-observed-2026-11-16.json)
- `source`: [v261 returned to TWRP in 333.63 s. Owner confirmed desktop and basic gestures, then a Settings long-press freeze. Low FPS and BoMap NoResources persisted.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v261-client-failure-observed-2026-11-17.json)
- `source`: [Five draw threads averaged 5.19 ms. 304 DSI completions in 12.010 s. GPU image and fence passed. Auto TWRP in 334.96 s, seven windows matched. Physical FPS pending.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v469-presenter-workers-device-2026-11-21.json)
- `source`: [Exact attended run 9f7345c51b69420f891fe99af13bf935. Manual return to TWRP and seven protected windows verified.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v572-manual-end-device-2026-11-22.json)
- `source`: [23G90 device CDC reported VIDC unscheduled before the stock loader panic. TWRP returned.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-ios26-iris33-cdc-23g90.json)

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- FT3683/firmware35,40TXx18RX matrix; existing power/GPIO SPI path and original IOHIDFamily parsing ABI.

### Configuration {#input-configuration}

- Retain touch-handoff/runtime/edges/kernel-parser/trace/fast-poll and the qualified portrait Y direction.

### Procedure {#input-procedure}

- Verify frame CRC, matrix/baseline, IDs and releases; qualify owner-visible taps/swipes separately from pre-HID traces.

### Development findings {#input-findings}

- 42f3/v261 confirmed unlock/gestures; r44..r54 wired ZornButtons26.inc \(SPMI APID 533 PON/559 GPIO6, SPI 481, HID 0x30/0xE9/0xEA, 350ms cooldown\); r306+ added ZornButtons26 benchLock\(\) under ZORN\_SWIPE\_BENCH and atomic gHid release store.

### Completion criteria {#input-completion}

- Single-touch hit/release and gestures pass; system multi-touch, calibration and long-run responsiveness are distinct qualifications.

### Current limits {#input-limits}

- GPIO polling is not proof of60/120Hz input. Two sensor IDs do not prove system pinch/zoom; Volume HUD on Vol+/Vol- remains pending.

### Next action {#input-next_action}

- r304 SE4 boot CPU IRQ works. Check long runs. Complete SpringBoard/audiomxd/mediaremoted volume routing for Vol+/Vol- HUD, and qualify GPII 0 touch path.

### Evidence {#input-evidence}

- `source`: [v362 returned TWRP 333.659s. GPII 0 unallocated; GPI 0xb6 and QUP 0xa3 unmatched-fault. 1397 GPIO reads, known GPU task and 17 DSI confirmations in 500 ms.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v362-touch-gpi-route-device-2026-11-19.json)
- `source`: [v361 one-shot, TWRP 333.593s, protected archive verified. SE4 SPI and clocks live, IF\_DISABLE=1 and DMA\_MODE=1 with idle sequencer. 1403 successful GPIO reads; controlled gestures pending. Known GPU task and 19 DSI confirmations in 500 ms.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v361-touch-geni-kernel-abi-device-2026-11-19.json)
- `source`: [Pinned K80 vendor GPII 0 route and streams. Full-duplex FT descriptors match vendor bytes and exact XNU kernel C++ compile passes. Ring and DMA integration pending.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-ft3683-gpi-transfer-offline-2026-11-19.json)
- `source`: [Archived42f3 desktop/unlock/icon-tap owner confirmation is bound to boot/kernel/fresh log and124 inputs; no new device test is asserted here.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/touch-desktop-fast-qualified.json)
- `source`: [Exact historical record;all original evidence and limits retained. Internal references use the repository root. Not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- Cached K80 Adreno750v2/gen7-9-1 profile, fixed stock AQE/SQE/GMU/ZAP and KGSL hashes; pinned OEM and Xiaomi14/OnePlusAce5 partial references.

### Configuration {#gpu-configuration}

- CPU presentation remains selected. A default-off CPU-owned backing preflight is now integrated in main device sources; one canonical compatibility full build and bounded CPU-owned-memory device trial pass. The GPU frontend and hardware activation are not selected.

### Procedure {#gpu-procedure}

- Verify stock provenance and firmware requirements, explicit stopped ownership, Gen7 rings and per-command startup semantics before platform power/security/memory integration.

### Development findings {#gpu-findings}

- r286-r384: Route3 NativeMetal V2 \(GMEM5\_FB, ca-free-wakeup\), scoped v1 imports, DPU SMMU zero-copy \(zc=80000003\), in-ring CP\_SMMU\_TABLE\_UPDATE, 60Hz poster pacing; r384 scored 79.64 wall/82.81 fps \(L 90.88, R 93.31, N 79.14, C 67.67\), 0 GPUERR, &lt;=70.9C GPU.

### Completion criteria {#gpu-completion}

- Firmware authentication, owned mappings, power/clock transitions, command submission, fences, recovery and actual rendering require matching K80 device evidence and native Darwin23 ABI/link audits.

### Current limits {#gpu-limits}

- On r384, the two-surface swapchain waited 2.2-3.6ms on TE lease and full-size LINLS SYSMEM passes limited Control. The r395 plugin still needs device evidence.

### Next action {#gpu-next_action}

- Package the offline r395 plugin candidate and compare with the r394 SwapWait baseline.

### Evidence {#gpu-evidence}

- `source`: [NativeMetal 13855c6 and optional Mesa ir3 archives built offline. r394 remains the device baseline.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/ios26-upstream-r395.md)
- `source`: [10Hz r308/309 680/231MHz. Auto lock r315+. r346-350 copies/s 72.47/72.08/73.16/72.83/72.53. r349 CTL/DSI levels static. r350 scoped NativeMetal target matches 1171/1254, INTF 120.51Hz, zero direct flips. Recovery. r351 SID holds offline.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/ios26-mainline.md)
- `source`: [v445: K80 GPU known image and fence pass, 311 DSI completions in 12s, restored scanout, 67.5C CPU and 57.0C GPU, TWRP in 335s.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/ios26-mainline.md)
- `source`: [v372 uses one drain deadline. Host tested, linked and verified.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v372-fence-drain-budget-offline-2026-11-19.json)
- `source`: [335: TWRP 332.212s. Held TE+14/120ms, INTF/MDP flat. CTL0 routes DSI0 and two VIGs.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v335-held-dpu-device-2026-11-19.json)
- `source`: [305/309 owner confirmed scroll after reopening Settings; 309 saw blur/tearing. 306 CRC718ed2ce. 318: 29.74 GOP copies/s, DPU skipped.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/progress-2026-11-18-ios26-upstream-gpu.md)
- `source`: [Historical exact-input results,commands and limits preserved at linked artifact/archive;not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v247-known-present-observed-2026-11-16.json)
- `source`: [Historical exact-input results,commands and limits preserved at linked artifact/archive;not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v251-lazy-session-observed-2026-11-16.json)
- `source`: [Historical exact-input results,commands and limits preserved at linked artifact/archive;not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v260-platform-identity-observed-2026-11-16.json)
- `source`: [279 updated Metal/runtime:actual iOS Mach+bounded VM adapters,arm64e/PAC compile/full userland link/sign pass. v1 Turnip retained;new root/kernel/boot/hardware/FPS pending.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v279-upstream-userland-offline-2026-11-17.json)
- `source`: [Official630b85a3 core snapshot/blob/tree/fsck verified;origin/main refreshed,dirty local main preserved.41host tests pass/1tool skip. GPU pins recorded,not integrated or hardware-qualified.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/upstream-refresh-2026-11-17.json)
- `source`: [278 CPU stage-cost source/full kernel/boot/host controls pass. Existing ADB5039 absent:preclaim refusal,boot0,no phone writes or actual timing. Full acceptance incomplete.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v278-present-cost-offline-2026-11-17.json)
- `source`: [Exact277:owner confirms unlock/menu show+dismiss/Home;Settings list cannot scroll,not system hang,and is deferred. LowFPS unresolved;fences72..90/ROI93,CF no backend failure,compact drop1.333.48sTWRP,7protections/BCB pass. Full acceptance incomplete.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v277-manual-acceptance-observed-2026-11-17.json)
- `source`: [Exact269:Metal/CRC718ed2ce,120presents/exit0,4native closes;camera checkerboard and synthetic CPU-policy home-screen transition;verifiedTWRP332.75s,7protected pairs equal. Serial sampled black transition. GPU desktop/Settings/cross-task/FT3683 incomplete.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v269-autonomous-ui-observed-2026-11-17.json)
- `source`: [Exact historical record;all original evidence and limits retained. Internal references use the repository root. Not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)
- `source`: [Exact previous public record preserved,including281 original host failure and Drop2;no old result is requalified as282.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v281-device-2026-11-18.toml)

## Network {#network}

`implemented`

### Hardware and dependencies {#network-inputs}

- Board WLAN/Bluetooth hardware, firmware, power/bus/IRQ/DMA and OS interface inputs still need independent qualification.

### Configuration {#network-configuration}

- Development Wi-Fi identity only supplies system metadata; existing explicit service policy is retained.

### Procedure {#network-procedure}

- Identify actual hardware and firmware before adding interfaces; qualify packet traffic and recovery independently.

### Development findings {#network-findings}

- 23G90 WCN7850 \(17cb:1107, r151..r286\): PCIe0/SMMU 0x1401 + drivers/Ath12kWifi + wpa\_supplicant + ZornWifiNet26.inc brought up en0; 5GHz WPA2-PSK, DHCP, Safari browsing passed; r286 sets zorn\_direct\_wc\_enabled=0u for NativeMetal coherent stability.

### Completion criteria {#network-completion}

- Real interface publication, association, transmit/receive and recovery have matching device evidence.

### Current limits {#network-limits}

- Safari HTML5 video playback \(e.g. bilibili.com\) crashes MobileSafari/mediaplaybackd because Iris VideoToolbox and hardware audio are not wired; sustained Wi-Fi throughput, sleep/wake and Bluetooth remain unqualified.

### Next action {#network-next_action}

- Keep WCN7850 Wi-Fi/HTTPS browsing baseline and address VideoToolbox/hardware audio separately from Wi-Fi bring-up; keep Bluetooth planned.

### Evidence {#network-evidence}

- `source`: [23G90 WCN7850 PCIe0/SMMU/ath12k/wpa\_supplicant/en0; r162 verified 5GHz join and HTTPS Safari browsing \(apple.com, bilibili.com\) with 0 panics/0 WebKit.GPU crashes; video playback crashes pending Iris/audio.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/native/wifi/ZornWifi26.inc)

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- K80 modem, modem firmware and board transport.

### Configuration {#cellular-configuration}

- No modem path selected.

### Procedure {#cellular-procedure}

- Verify firmware, shared memory and control/data transport from vendor source.

### Development findings {#cellular-findings}

- No iOS modem endpoint or SIM/network result has been recorded.

### Completion criteria {#cellular-completion}

- Check SIM, registration, data and reset on the exact build.

### Current limits {#cellular-limits}

- Mobile service is unavailable in the current port.

### Next action {#cellular-next_action}

- Identify the K80 modem stack and transport.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- Actual DSP, codec, amplifier, clocks, firmware and board routes remain required.

### Configuration {#audio-configuration}

- Original Apple audio bundles may be retained for boot dependencies; no K80 audio endpoint is claimed.

### Procedure {#audio-procedure}

- Qualify hardware/firmware, clocks and output/input routing before playback/record tests.

### Development findings {#audio-findings}

- r245..r286 verified SM8650 ADSP/Glink/AudioReach + dual CS35L43 I2C speaker playback \(AUDIO26 st=12 err=0\) via ZornAudio.driver HAL \(acoustic-id=0x1f55\): ringtones, slider/keys work with &lt;=30% clamp \(+-9830\); r286 adds pre-watchdog CS35L43 mute eliminating reboot pop.

### Completion criteria {#audio-completion}

- Device-backed endpoints, playback, recording, volume and error recovery pass separately.

### Current limits {#audio-limits}

- Microphone capture, earpiece/headset routing and DSP sleep/power-collapse remain pending; output intentionally capped at &lt;=30% for speaker safety.

### Next action {#audio-next_action}

- Add microphone capture and ADSP power management while preserving the &lt;=30% speaker protection cap.

### Evidence {#audio-evidence}

- `source`: [SM8650 ADSP/Glink/AudioReach + CS35L43 speaker playback \(&lt;=30% +-9830 clamp\) and ZornAudio.driver HAL verified on r245 Boot1/Boot2 \(AUDIO26 st=12 err=0, AUDIODBG loads=1\).](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/drivers/ZornAudio/ZornAudioProbe26.cpp)

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Original ApplePMGRNub ABI, board panel DSI and independent Gunyah watchdog; full PMIC/battery data is missing.

### Configuration {#power-configuration}

- PMGR compatibility covers object lifetime/AON methods/service publication; panel dimming uses the existing DCS path.

### Procedure {#power-procedure}

- Audit the actual ABI and final calls, use bounded operations/readback and preserve independent recovery.

### Development findings {#power-findings}

- PMGR service publication and hardware dimming have results; these do not implement complete Qualcomm power/charging/DVFS.

### Completion criteria {#power-completion}

- Local ABI/panel scope is accurate; battery, charging, thermal and sleep/wake each need real hardware qualification.

### Current limits {#power-limits}

- Battery/charging policy, thermal management, DVFS and full sleep/wake are unqualified.

### Next action {#power-next_action}

- Preserve dimming/watchdog behavior and keep complete power management separate.

### Evidence {#power-evidence}

- `source`: [Actual SMMU PM private claimant opens/retains real base controller and rechecks ownership around existing power transitions. Independent runtime/suspend grants and source PM algorithm retained. One iOS26 TU/full1390-input kernel5df5a34c zero compile warnings/undefined,loader parse passes. No PM/native/device execution or hardware permission supplied;bootc1132857 remains4b18a29f.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/gpu-k80-smmu-pm-provider-claim26.json)
- `source`: [Implemented PMGR compatibility covers service publication and original ABI/object lifetime. It does not claim charging, DVFS or sleep/wake support.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/native/pmgr/README.md)
- `source`: [Exact historical record;all original evidence and limits retained. Internal references use the repository root. Not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Pinned donor kernelcache/trust cache, owner policy, seed, ADT, FD, SDK and audited board archives.

### Configuration {#packaging-configuration}

- 192MiB FAT32 with512B clusters; Android header4/gzip; no Android ramdisk or appended DTB. Canonical debug builder retains flat output via fixed compatibility board.

### Procedure {#packaging-procedure}

- Require source/object/final-link/FAT/ready audits and complete immutable input archives before a new temporary boot.

### Development findings {#packaging-findings}

- Legacy 157-patch and 23G90 native release packaging pass offline; 23G90 trustcache/release scripts updated for persistent Data/app staging, repo-relative paths, and v371 4 GiB Data guard.

### Completion criteria {#packaging-completion}

- Every build uses known inputs and refuses stale objects, mismatched archives or failed audits.

### Current limits {#packaging-limits}

- Historical ABI audit inputs and prepared SDK/cache are still required. Repeated incremental links are not clean-bootstrap/cross-machine reproducibility. The 23G90 release rebuilds the kernel and carrier and reuses pinned FD, loader, ADT and installed-root inputs. It has no new device result.

### Next action {#packaging-next_action}

- Keep the release host evidence linked to exact sources, firmware inputs and package hashes.

### Evidence {#packaging-evidence}

- `source`: [23G90 local release rebuilt 1400 arm64e objects, linked with no undefined symbols and passed the upstream verifier and independent FAT/boot readback. Pending device validation.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-ios26-native-release-2026-11-19.json)
- `source`: [Current signed Metal/Turnip actually integrated into separate local rootef11f75a with numeric metadata/signature/HFSX checks. Exact digest bound into kernel4b18a29f+ADT+offline carrier;1390inputs/1 replacement/zero undefined. Original phone rootb56 preserved;new root NOT installed,no device/native execution or GPU qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/gpu-k80-metal-root-integration26.json)
- `source`: [Exact270:7ROI chunks resolve Photos/Settings after synthetic CPU unlock;Metal/120presents/exit0/4closes pass.332.19sTWRP,7protected pairs equal. Receiver tuple-key JSON failure preserved,offline raw redecoded and actual finalJSON regression passed. GPU desktop/Settings/FT incomplete.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v270-settled-roi-observed-2026-11-17.json)
- `source`: [Exact historical record;all original evidence and limits retained. Internal references use the repository root. Not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)
- `source`: [Exact267 root:7395retained/46preimage pages checked;46pages18groups read back,8protected pairs unchanged. Remained verifiedTWRP,no system boot.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-metal-v267-root-installed-2026-11-17.json)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Fixed92988a43/zorn/b; existing single4KiB log block and recovery BCB; independent watchdog and bounded automatic recovery.

### Configuration {#diagnostics-configuration}

- Owner explicitly resumed unattended GPU adaptation after the Git pause. Runtime logs remain hash-bound; original v18/v19/E20/v21 history and touch traces are preserved. No cross-core running-thread stack reads.

### Procedure {#diagnostics-procedure}

- Only interpret a recovered run with a changed raw log and exact boot/kernel/input/archive identity. Camera lock screen vs Apple logo is a separate result.

### Development findings {#diagnostics-findings}

- Guarded unixnu64 runner enforces Recovery/BCB readback/7 windows \(v572..r384\); r306-r352 swipe-bench &amp; thermal logs \(docs/evidence/k80-r306..r352\*\) plus submit-path/handover/drain telemetry &amp; r380-r384 dark-idle verification.

### Completion criteria {#diagnostics-completion}

- A fresh traceable log and bounded recovery exist, with unknown/error readings preserved and qualification limits explicit.

### Current limits {#diagnostics-limits}

- Sampled telemetry omits uncaptured intervals. Host CI tests do not substitute for full on-device soak.

### Next action {#diagnostics-next_action}

- Track r385+ 3-buffer swapchain and SYSMEM/PassFusion telemetry with dark-idle swipe-bench checks.

### Evidence {#diagnostics-evidence}

- `source`: [K80 GENI reported completion of the nonce-tagged transmit after qualifying the inherited UART, default master IRQ mask and disabled GIC interrupt. TWRP returned automatically and protected samples matched. Host wire capture requires an external adapter.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-ios26-geni-send-observed-2026-11-13.json)
- `source`: [Exact269:Metal/CRC718ed2ce,120presents/exit0,4native closes;camera checkerboard and synthetic CPU-policy home-screen transition;verifiedTWRP332.75s,7protected pairs equal. Serial sampled black transition. GPU desktop/Settings/cross-task/FT3683 incomplete.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/evidence/k80-gpu-v269-autonomous-ui-observed-2026-11-17.json)
- `source`: [Exact historical record;all original evidence and limits retained. Internal references use the repository root. Not current qualification.](https://github.com/kerrinz/UniXNU-zorn/blob/1f9e46fd47fedb5077ea20a9e23d76fb4665eed0/docs/history/porting-through-v261-2026-11-17.toml)

</div>
