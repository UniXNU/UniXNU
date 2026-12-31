# Redmi K70 Ultra / Dimensity 9300+ \| iPhone iOS 27.2.1 candidate \(ikun514\)

[ikun514/K70U-UniXNU-Port](https://github.com/ikun514/K70U-UniXNU-Port)

<div v-pre>

Redmi K70 Ultra, iPhone iOS 27.2.1 \(24B156\). F46bh verified G720 compute, 8 CPU timers and persistent Data over 120 s. CPU-composited nonblack submissions had a median interval of 128 ms without readback. USB SSH staging passed, but TCP connections were reset.

Source record: [porting.toml](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/porting.toml), `a9e52c6a62f583c181922cc382cc4779be097bb9`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `device-verified` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- 24B156 iPhone18,2 profile and MT6989 SoC pin

### Configuration {#configuration-configuration}

- board.toml selects the external ios-27.2.1-24B156 profile for rothko.

### Procedure {#configuration-procedure}

- Compare IPSW identity, phone ADT and source revision using scripts/verify-rothko.py --profile.

### Development findings {#configuration-findings}

- The optional --lab-gpu-pair requires the guarded 120 s AIR release profile. All previous profiles retain their one-submit layout.
- In the 24B156 owner profile --lab-low-log keeps the Data mount, public state ABI, cache watchdog, timed snapshots, CPU handoff and spawn layout. RT overrides are limited to the two N12 scanout buffers. 0045 separates timed operation from per-process diagnostics.
- 0044 matches the kernel copy of the Dropbear image name during exec as well as spawn. It leaves executable selection and permissions unchanged.
- The optional --lab-backlight path needs the CPU compositor, a timed boot and USB ECM.
- The timed iPhone build stages a single RothkoRamMedia archive for the storage, display and HID sources. --lab-keys adds a second HID device. 0044 is gated on the owner SSH experiment.
- Add --lab-ip and --lab-varstore to the timed lab build. Both default off.
- The Windows lab client and composite settings are documented in docs/linux-build.md.
- Optional --lab-ecm requires live ACM and CPU display submission.
- Add an opt-in --lab-g4-x2 transition after G3. Preserve G3 for a single connected lane.
- Allow --ram-var-mib 1024 for a larger volatile Data volume. Keep the default unchanged.
- Add an opt-in 512 MiB sparse volatile Data capacity alongside 128, 192 and 256 MiB eager profiles.
- Stage the G3 cache header across incremental builds. Only --small-reads enables its code and allocation.
- Select 192 MiB of Data without --small-reads for the next 300 s eight-core boot.
- Keep 128 MiB as the default and select 256 MiB for the ENOSPC comparison.
- Enable a 300 s eight-core G3 live ACM lab with the 12 GiB memory description.
- Small reads are opt-in for the G3 timed compositor experiment only.
- The compiled 24B156 CPU entry calculates the 128-byte target offset before the two CVAC loops and stores the initial phase after them. Check both operations in order.
- Keep --dual-core synonymous with --cpus 2. Default remains single CPU.
- --live-acm requires --lab-acm. --lab-g3 can also be tested independently of USB enumeration.
- Optional private ACM mode leaves the default kernel without a USB transport.
- Add an explicit lab transport probe option. Default build and clock programming unchanged.
- F46s adds 0037 to the 24B156 trace build.
- F46r selects 0036 for DEVELOPMENT trace kernels without SPTM.
- F46q adds 0035 to the selected 24B156 patch series for development failure sampling.
- F46p permits 420 seconds only for the timed CPU compositor with fast reset. Includes 0034.
- 0034 follows the F46o image. The iPhone resolver includes the Setup relaunch sampler.
- F46o registers patch 0033 after the F46m block trace, guarded by DEVELOPMENT and ROTHKO\_CACHE\_TRACE.
- Add 0028-secondary-mmu-stages.patch for the same two-core experiment. All 131 patches replayed.
- F46i adds the Setup process name to the timed census. All 130 pinned patches apply.
- Explicit --focal-probe requires timed CPU compositor on the N12 36 lab phone.
- F46g adds 0026-display-fault.patch on top of the single-core F46f profile.
- Optional 300 second window for the CPU compositor after F46d.
- Opt-in dual-core includes rothko-regboot=1 for the 24B156 callback order. Old startup retained without this flag.
- F46d permits up to 210 seconds for an explicit CPU compositor sample.
- F46c opt-in dual-core packaging limited to the F46 window and matching CPU probes.
- F46b 126 patches applied. 105 s sampling on the same fixed span.
- Opt-in Linux incremental owner-trust wrapper retains the dedicated output tree and checks source pins.
- F46a fixed 2560 MiB window, 3 exclusion slots. Upstream window-memory-excluded-ranges applied after 123 iPhone patches. No outside adoption.
- F45t uses the same 384 MiB and 85 s settings as F45s.
- F45s pins 0020-lsd-footprint after the spawn layout fix in both checked patch lists.
- F45r requested 512 MiB using the same F45p kernel. No allocation confirmation. Use the verified 384 MiB request for further tests.
- F45r restricts current F44 RAM Data window choices to 384 or 512 MiB. The earlier 768 MiB experiment is historical.
- F45q requested 768 MiB using the unmodified F45p kernel. Actual allocated size unknown.
- F45q allows a 768 MiB contiguous allocation request for the F44 RAM Data handoff. The legacy display-node experiment still requires 384 MiB.
- F45p limits transport reuse to the CPU compositor trace with paged verification.
- F45o 0017-display-wait.patch adds an independent lsd receiver in the DEVELOPMENT cache trace. The existing four-thousand-and-ninety-six capture bound applies to each role.
- F45n requires a newly exported 23-row startup layout with the 24B156 lsd directory.
- F45m allows an explicit 110 s CPU compositor window.
- F45l verified the 24B156 spawn layout fix on device. No changes to limit enforcement, trust, power or SwapWait.
- F45l translates 24B156 arm64 256-byte spawn attributes at import. It preserves limit enforcement and the legacy layout for other lengths.
- F45k uses the same 80 s window, trust-media, CPU display and fast reset.
- F45j retains the 80 s CPU display, trust-media and fast-reset baseline.
- F45i2 keeps the 80 s window and validates all eleven QC sites before arming the same three debug slots.
- F45i retains 80 s CPU display and development trace. Debug probes require existing developer mode and idle thread debug state.
- F45h uses the 80 s F45f CPU configuration with F45g read-only probes.
- F45g adds bounded sampling to the existing development trace only.
- F45g uses the same 80 s CPU compositor configuration.
- F45f retains the 80 s CPU compositor configuration and native power policy.
- F45e keeps F45d CPU display and timing settings, including HS-G1, fast reset and the 80 s first-attempt window.
- F45d resolves all 120 patches and retains the 80 s CPU-mode setup.
- F45c permits 80 s only with CPU discovery. 120 patches replayed against 24B156.
- F45b gates --cpu-compositor on --mobile-display. No CPU discovery endpoint in the default build.
- F45a resolves 120 patches including selective backboardd user stacks after mobile display use.
- F44y resolves 119 patches and allows 55 seconds only on the optional mobile path.
- F44x stages the pinned 24B156 display manifest and state-only service behind --mobile-display.
- F44w base CPU-only ADT check passed. Optional metadata-only internal display node after the GIC. Duplicate and changed GIC rejected.
- F44v resolves 118 patches including display discovery and EL0 trap observations.
- F44u resolves 117 patches including the IOKit observer on 24B156 arm64e with 4096-byte pages.
- Only --boot-frame adds the handoff define to start.o, preserving XNU\_NATIVE\_ARCH\_TIMER. All 116 patches replay.
- F44o --boot-frame requires the timed graphics configuration. Baseline unchanged.
- 115 patches including the Mach census helper replay against 24B156. Hardware behavior pending.
- The optional 5-30 second timed window requires --fast-reset with owner media, source crypto and volatile Data. The 115-patch profile replays on a clean checkout.
- F44m uses the live FDT PSCI 1.0 SMC conduit. The optional reset requires the existing guarded F44 pilot.
- 115 patches applied with a separate EXEC tag for system image replacement.
- Opt-in --fast-reset requires --trust-media, source crypto and --ram-var. Disabled by default.
- The 115-patch 24B156 replay includes a development-only read-only public state handler.
- The 114-patch 24B156 replay includes bounded backtrace\_user samples for PID 1 at \_\_pthread\_kill and abort\_with\_payload.
- Catalog matching also checks the launchd and MSUEarlyBootTask inputs from the verified 24B156 OS profile.
- F44i is opt-in via --f44 --ram-var LAYOUT --window-mib 384. The default ADT stays at the F44h configuration.
- The 114-patch profile samples existing ArmCpu counters without enabling secondary CPUs.
- F44g adds spawn and event hooks to the existing 114-patch 4 KiB profile.
- F44f sampled 43/38/0 both before volume creation and at cache access. The IPC panic and libobjc fault did not recur.
- F44f sets the final user geometry at bootstrap identity-map retirement and checks it at user table installation. TTBR1, IPC and pointer authentication are unchanged.
- F44e sampled live TCR fields at VMSTART. TTBR0 covers 43 bits, TTBR1 covers 38 and TG0 is 0.
- F44e resolves 114 patches for the 4 KiB arm64e profile and adds an early TCR sample.
- F44d generated 43-bit user and 38-bit kernel geometry. No live VMABI was captured before the kernel panic.
- The 24B156 trust build uses a 43-bit TTBR0 with a 16-entry L0 root, 4 KiB pages, and the original TTBR1 and bootstrap identity tables.
- F44c adds an opt-in --ram-var mode restricted to source crypto and the existing owner-trust build.
- The Linux builder and clean resolver share one ordered device patch check.
- F44b adds a bounded cache progress watchdog test only on the DEVELOPMENT trust path.
- The Linux build selects F35 through F42 and F44 from one media profile. Only --trust-media enables the existing F43 owner trust flags.
- The pinned iPhone profile resolves to arm64e, 4096-byte pages and 114 ordered patches including the optional volatile Data path and shared-region trace.
- The F43b boot path uses --trust-media PUBLIC\_ANCHOR --audit-crypto source. The default configuration does not enable owner trust.

### Completion criteria {#configuration-completion}

- Resolve a complete arm64e source tree with no legacy device patches.

### Current limits {#configuration-limits}

- The selected 24B156 fileset has a strict prelink. Other OS builds and full service compatibility are untested.

### Next action {#configuration-next_action}

- Keep the iPhone profile, dynamic media binding and normal matching order when tracing PID 1.

### Evidence {#configuration-evidence}

- `device`: [K70U-F46bm/boot.lab.bin. Low-log boot reached Setup with 87944 retained bytes. N12 scanout, 2 GiB persistent Data, CSF 3.6 store and sync passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `546f4e602f68042563594bf09748f262739ac106`.
- `host`: [131 patches applied. Host handoff and trace tests passed. Secondary execution not yet verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `ea0193d1d465975408bb4cbdbe0db929357a5e72`.
- `host`: [130 patches applied. Host trace, display, SPI6 power and handoff tests passed. Phone verification pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `host`: [SPI6 FIFO read packets and synthetic regulator state checks passed. Trace and handoff tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>zig c++ -std=c++17 -Wall -Werror kits/rothko/test_focal_spi.cpp -o TEST &amp;&amp; TEST</code>. Revision: `4bc19e5bc46433a2eebd6bcd512b133573450648`.
- `host`: [129 patches applied to the pinned 24B156 tree. Host trace test decodes APPFAULT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `300bd607557e13685d876b0adbe3a8a5f72eb835`.
- `host`: [128 patches applied to the pinned 24B156 tree. Host trace checks through 300 seconds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `host`: [127 patches applied to pinned iPhone XNU. Synthetic SMPRESET decoder test passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `84d71f3ebe09dc532258835220f8c987ea21d912`.
- `host`: [Synthetic RAMVAR, LSAPPS, 210 second watchdog and trace checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [Synthetic timer, SGI and PSCI trace checks passed. CPU1 runtime not yet established.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `host`: [RAM last block, overflow, three read-only providers, cache collisions, failed fills and reset passed. 197-directory metadata round trip and 29216-byte ADT verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `host`: [Native rebuild skipped bootstrap, preserved startup.o timestamp and linked 24097504 bytes. No claim of byte identity.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python3 scripts/build-iphone-linux.py DEPS WORK --incremental --trust-media PUBLIC_ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 85 --boot-frame --mobile-display --cpu-compositor -j 32</code>. Revision: `3c25cdbd18dbaf96d58547794bd5457346dbebd0`.
- `host`: [125 patches applied. RAM Data block tests and synthetic 64-bit EFI map trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `e569690be8e23df7d1ba9feab0a1f592b497eb58`.
- `host`: [Actual seed and storage paths tested for holes, multi-page writes, partial allocation failure, cleanup, last block, overflow, short buffer and read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `985b51fe0ba6b843007eedbbb99b8c9e6232551d`.
- `host`: [Synthetic trace replay passed for limits including signed -1, priority, available pages, high-water selection and pressure thresholds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `device`: [K70U-F45r/boot.lab.bin. No F44 start in returned pmsg. Neither larger request produced a usable XNU trace.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `2914566ebe0bb4c7b205904b1c0112c469acd106`.
- `host`: [384 and 512 MiB handoffs compared with all other fields identical. Rejected 768 MiB and invalid sizes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 512 --ram-var LAYOUT.json ...</code>. Revision: `2914566ebe0bb4c7b205904b1c0112c469acd106`.
- `device`: [K70U-F45q/boot.lab.bin. No F44 start in returned pmsg. Allocation failure cannot be confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `66d3c8276adcad60b0348fdd76e47acdffa1f7f0`.
- `host`: [Compared parsed ADTs with the 384 MiB handoff. All other properties identical. Invalid sizes rejected. 28 handoff reads checked.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 768 --ram-var LAYOUT.json ...</code>. Revision: `66d3c8276adcad60b0348fdd76e47acdffa1f7f0`.
- `host`: [Compiled the actual fetch path and tested hits, collision, failed fill, reinitialization, bounds, RAM access and three read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `host`: [Dual receive trace replay passed for separate roles.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `host`: [Trace replay passed including exact RAM completion, namei result classes and path component boundaries. New export compared to the original 22 rows.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `host`: [Trace replay passed at 55, 80 and 110 seconds, including the ten reload cap and new lsd records.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `device`: [K70U-F45l/boot.lab.bin. lsd relaunch loop cleared, LaunchServices synchronous reply pending at cutoff.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `host`: [Compiled actual import branch with distinct throttle, KQ limits and memory cap. Native fallback, copyin failure and trace replay passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `host`: [Host replay verified first sender retention, zero and oversized stack counts and unsigned 32-bit text offsets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `host`: [Trace replay passed with 64-bit reasons, absent vs PID 0, ring rollover and per-PID isolation. No device claim from replay.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `host`: [338030-byte replay passed, including both bypasses, comparator rearm, exact Setup path and receive stack deduplication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `host`: [336187-byte trace passed. Five PC positions, rejection of occupied debug state, 64-bit flags and disarm verified in host simulation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `host`: [335633-byte host trace, matched wait and cleanup states, ABI, masks, rectangles, format and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `host`: [335633-byte trace, cache, errors, tail and display samples passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335489-byte trace, two independent update flags, 24B156 ABI, masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `d5ef74b84b1672110eceb7d209162eb6bc50b868`.
- `host`: [335404-byte host trace and 24B156 ABI, layer masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `host`: [24B156 arm64e 4K, 120 patches applied. 334493-byte host trace including simulated update frame and negative cases passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `host`: [334427 bytes. MSABI actor filter, short and matching reply trace decoding, late method counters and reset windows passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `host`: [334373 bytes. Trace, error samples and both progress caps passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `host`: [CPU staging and negative configuration, packed frames, 333950-byte trace and reset tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `host`: [120 patches applied. 333830-byte synthetic trace passed including stack limits.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `host`: [119 patches applied. 318949-byte fixture, extended progress cap and reset retention passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `host`: [Packed request and state tests passed. 316953-byte trace fixture. Linux media archive and separate AppleKeyStoreState arm64e audit passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python3 drivers/NativeKeyStoreEvents/test_closed_boundary.py</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `host`: [Original 16116-byte ADT expanded to 16284. 16384 accepted in fixture, 16388 rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/check-iphone-adt.py DEPS DTB and fileset_volume.py --f44 --display-node --ram-var LAYOUT --window-mib 384</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `host`: [118 patches applied. 315436-byte synthetic trace decoded. Unknown path omitted.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `host`: [117 patches applied. 315232-byte synthetic trace decoded. Role filter, unknown name, method limit and independent open passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `host`: [116 patches, 28 reads, 21 refusals, 5 pulse states, two staging checks and 313323-byte trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_handoff.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and drivers/RothkoRamMedia/Test/test_handoff.py, test_trace.py, test_stage.py and test_panel.cpp</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `host`: [12 rejected configurations, three pulse cases and frame bounds passed. Signed 24B156 image verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py, strict_fileset.py</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `host`: [Synthetic trace 313323 bytes. Replay of 115 patches passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `4067c61a05cd9fe958c8ab8629c843bbfa325e68`.
- `host`: [313323-byte trace, timed/panic reset, retained CRC and 115-patch replay passed. Runtime process state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ac57b7a6a8d150634760d25c8b8db3003121fa65`.
- `host`: [313165-byte host replay, mock PSCI request and 115 patches passed. Hardware reset latency pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `e8efc189e7d65320a5ee4cd21fed2ff01b7ee845`.
- `host`: [313102-byte synthetic baseline and fast reset simulations passed with forced writer, 430-byte suffix and rolling slot cases.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `f8a074f8ead8ba4ba60502173c0555a2a58031cc`.
- `host`: [Synthetic 313070-byte baseline and isolated fast-reset pilot passed, including corruption and retry simulations. Device retention unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `972fe417e12e5b74d7b13330e8038d4c8b2da101`.
- `host`: [115 patches applied. Native kernel build succeeded. Runtime state lookup pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/patches/xnu/ios27/0012-public-state.patch)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `590651770fe2241a394f121d9de1dc67a12291d5`.
- `host`: [313070-byte synthetic trace and 114-patch replay passed. Signal path not yet tested on device.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ba1e3c29e3f193ce48c6d27bba39524e0e6fa142`.
- `host`: [F44h metadata replay matched 23 distinct candidate paths.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg SEED --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches replayed on 24B156 arm64e. Boot timing still needs a device measurement.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `host`: [Host resolver replayed 112 patches for arm64e 24B156 including the last two cache trace patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `host`: [Resolved iPhone18,2 24B156 arm64e with 4096-byte pages and applied 110 patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9b009c81644b5ebf4503e2c49729b5a8e42ee5ab`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `host`: [31 executable kexts and 7 KPIs, zero missing and zero stubs.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Run strict_fileset.py for F01 with the 24B156 manifest and matched reference</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `host`: [UniXNU selected the arm64e phone profile and applied 103 patches to ac9718fb. The resulting tree matched fe0381d9. No compilation or hardware run.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/iphone-check.md)
  Command: <code>python scripts/resolve-iphone.py ../deps</code>. Revision: `8eacda86ebe26dd71f618b04f737f75842777617`.
- `host`: [Clean native-only arm64e link passed with 103 patches. SHA-256 104791f0e8298391a9d78870b59aa843572167153f606b190a8c35f3a1993347.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Silicium-Rothko, DarwinBoot and MT6989 memory map

### Configuration {#firmware-configuration}

- board.toml retains the external Silicium-Rothko platform reference.

### Procedure {#firmware-procedure}

- Establish a recoverable non-LK boot path and reconcile the firmware reservations.

### Development findings {#firmware-findings}

- CSF 3.6 paired probe reuses the original firmware and AS0 mappings. A fixed marker precedes a tile at ring byte 256. Both streams are staged before AS0 publication.
- SSHIMAGE decodes image activation step, errno and PID.
- DSILIGHT now decodes the requested panel level, transaction result and DSI interrupt status.
- F46bi returned to Android A with a sealed panic trace before the display window. boot\_trace.py decodes service launch and key events.
- The SSH host adapter adds no service, credentials or new trust material to the boot payload.
- Read the Mali firmware directory in memory. Keep the vendor image off the repository and outside boot payloads.
- The F46al host decodes storage counters separately from USB. The device retains the F44 boot layout.
- Keep existing F44 payload and policy. Add trace decode for USB IPv4 and fixed Data store counters.
- F46ak uses the composite lab USB ID for live ACM plus ECM. The Windows monitor matched the ACM port and captured all 307 messages sent before DTR dropped.
- The completion handshake runs on the final timed tick for up to 120 ms with no WDT renewal. Continue CRC reset without a host.
- Android FDT, rothko.dtb and ADT have affinities 0x000..0x700 at 0x100 stride. Board and ADT use four E then four P. GICR spans 0x200000 at 0x0c440000.
- A failed lab gear transition requests the existing guarded CRC reset without retrying I/O.
- Use MT6989 XSPHY U2 common offset 0x300 and the USB0 IPPC. No PMIC, USB3 or USB1 programming.
- MT6989 USB0 MAC 0x11201000 and IPPC 0x11203e00 identified by Android FDT and controller debugfs. Do not assume a powered controller on XNU entry.
- The opt-in 12 GiB lab ADT description leaves the 2560 MiB owned window, floor and exclusion slots unchanged.
- F46s records the 240 s timed window edges and decodes their microsecond stamps independently of ACTIVE renewals.
- F46q keeps the first-attempt 420 s timed reset and 42 progress renewals with independent ACTIVE records.
- F46p keeps hardware watchdog configuration intact. After the final cache header, allow 42 progress renewals for the first armed 420 s run only.
- F46o retains the e759131 firmware handoff. APPATTR reports the user mapping type on a display alignment fault.
- F46n keeps e759131 and the existing F44 handoff. New FTHEAD and FTGRID records use the existing pmsg writer.
- F46i returned automatically to Android A in 579 seconds. B counters zero. One 410031 byte first boot log with valid CRC.
- F46i decodes Setup and guarded power-up observations alongside the existing reset trailer. No firmware change.
- F46h returned to Android A after 583 seconds. B priority and retries zero, single 407491 byte log with valid reset CRC.
- F46h measures the inherited SPI6 clock gate, pins and supply state. Bootloader handoff and boot policy unchanged.
- One 410809 byte first attempt, good CRC. Automatic recovery to Android A at 597 seconds, both B counters zero.
- F46f one 389205 byte first attempt with valid CRC. Android A at 578 seconds. B priority and tries zero.
- 578 seconds to Android A. B priority and retries zero. One 411559 byte capture, valid CRC.
- Armed 300 second first attempt bounded by 30 progress-dependent reloads. Hardware timeout unchanged.
- F46d single start, CRC valid, 381128 bytes, Android A at 490 seconds. B priority and tries zero.
- Reset phase records use aligned kernel data. No firmware, partition or pstore change.
- F46c one start, first pmsg 473546 bytes and valid CRC. Android A ready at 387 seconds, B retries and priority zero.
- F46d tests a bounded 20 reloads only on the armed first attempt with launchd progress.
- Use the same e759131 span and PSCI SMC interface.
- F46b one pmsg start, 473735 bytes. A successful with B retries and priority zero after automatic recovery.
- F46b uses the same e759131 with two 16 KiB units for the ADT. The request and exclusion table are unchanged.
- F46a separate e759131 firmware booted. Android A recovered in 363 s. One pmsg start, valid trailer and B priority and retries zero.
- The final fixed-window AppOS argument check passed with the separate high-memory RELEASE build.
- F46a requires the separate e759131 board overlay, two checked extents of the 12 GiB unit, and a 64 MiB gap around DRAMC. The 24 GiB driver stays out.
- F45t preserves the 384 MiB allocation, watchdog and reset behavior.
- F45s 445601 bytes, valid CRC. ADB 362 s and Android A 378 s. B retries and priority zero.
- F45s returns to the verified F45p allocation and 85 s timer.
- F45r three matching payload loads. Android A returned in 572 seconds, B retries and priority zero.
- F45r changes only the conventional memory allocation request from F45p.
- F45q three matching payload loads in RTC records. Android A returned in 572 seconds, B retries and priority zero.
- F45q changes the requested allocation size only. DarwinBoot chooses the region from conventional memory.
- F45p 437766 bytes with valid CRC, ADB 350 s and Android A ready 365 s. B priority and retries zero.
- F45p keeps the existing watchdog, HS-G1 and fast reset configuration.
- F45o 426940 bytes, valid CRC. ADB 362 s and Android A 375 s. B retries and priority zero.
- F45o retains the F45n watchdog and reset bounds.
- F45n 424415 bytes with valid CRC, ADB 359 s, Android A 375 s. B retries and priority zero.
- F45n keeps the existing reset and watchdog limits.
- F45m partial first attempt, no trailer, ten reloads. ADB 736 s, Android A ready 752 s with B retries and priority zero.
- F45m keeps the existing ten reload cap.
- F45l first attempt 415169 bytes with valid CRC. ADB 356 s, Android A 372 s. B retries and priority zero.
- F45l retains the 80 s graphics window and reset handling.
- F45k2 same boot\_b without flashing. 426767 bytes, CRC valid, ADB 356 s and Android A 371 s. B retries and priority zero.
- F45k first run 392391 bytes with valid CRC. ADB 356 s, Android A 371 s, B retries and priority zero.
- F45k preserves reset CRC and panel readback checks.
- F45j first attempt 429070 bytes with valid CRC. ADB 356 s, Android A 368 s. B retries and priority zero.
- F45j retains first-attempt reset and frame readback.
- F45i2 single 413616-byte pmsg, CRC valid. ADB 356 s, Android A ready 371 s. A successful, B priority and retries zero.
- F45i2 keeps the F45i fast reset and panel baseline.
- F45i first attempt 409192 bytes CRC valid. ADB 356 s, Android A 368 s. B retries and priority zero.
- F45i leaves the reset and boot frame paths unchanged.
- F45h first attempt 405468 bytes CRC valid, no trailing data. ADB 356 s, Android A 369 s. B retries and priority zero.
- F45h retains the boot frame and retry behavior.
- F45g first attempt 389928 bytes CRC valid, no trailing data. ADB 356 s, Android A 371 s. B retries and priority zero.
- F45g power snapshots use the existing bounded log, preserving retry markers.
- F45g no change to physical panel power or boot selection.
- F45f first attempt 404344 bytes CRC valid, no trailing data. ADB 356 s, Android A 372 s. B retries and priority zero.
- F45f retains UEFI scanout and retry behavior.
- F45e first attempt 403952 bytes CRC valid, no trailing data. ADB 356 s, Android A 368 s. B retries and priority zero.
- F45e retains the same pmsg and retry paths.
- F45d first attempt 403443 bytes valid CRC, no trailing data. ADB 356 s, Android A 368 s. B retries and priority zero.
- F45d keeps the first-attempt 80 s CPU window and preceding retry rules.
- F45c control reused live boot\_b. 400051 bytes CRC valid. ADB 356 s, Android A 372 s, B retries and priority zero.
- F45c one start. 396473 bytes CRC valid. ADB 356 s, Android A 371 s, B retries and priority zero.
- Tested 55 s and 80 s progress caps with no renewals on missing progress, invalid length or a later retry at the extended interval.
- F45b first attempt 390567 bytes, CRC valid, no trailing data. ADB 332 s, Android A 344 s. B priority and retries zero.
- F45b keeps 55 s, firmware scanout and fast reset with no new ADT nodes.
- F45a first attempt 396970 bytes. One start, valid CRC, no suffix. ADB 332 s, Android A ready 344 s. B retries and priority zero.
- F45a retains the reset trailer path and a separate limit for wait stack records.
- F44z single first-attempt trace, 388462 bytes with valid CRC and no suffix. ADB 332 s, Android A 344 s and B priority and retries zero.
- F44z retains fast reset and the 55 second mobile sample. Host trace replay passed with independent refresh and queue records.
- F44y first attempt 387942 bytes with valid CRC and no suffix after seven progress reloads. ADB 331 s and Android A ready 344 s. B retries and priority zero.
- Timed mobile first attempt can reload on launchd progress at most seven times in 85 s after part 81. No mode or length writes. Original shorter path retained.
- F44x 369286 bytes, one start, valid CRC and no suffix. ADB 301 s, Android A ready 314 s. B priority and retries zero.
- The F44x fixture bounds the new state, client and display events separately while retaining reset CRC verification.
- F44w 16284-byte ADT. First attempt 371298 bytes, CRC OK with no suffix. ADB in 298 s and Android A in 314 s. A successful and B priority and retries zero.
- F44w signed ADT size 16284, leaving 100 bytes. Host checked all original nodes unchanged and exact 16 KiB boundary.
- F44v first attempt retained 371722 bytes. RESET remaining=5 CRC OK trailing=0. ADB 298 s and Android A 314 s.
- F44v trace fixture decodes filtered registry paths, APPTRAP, APPESR and bounded APPFRAME with the same reset trailer tests.
- F44u first trace retained with remaining=5 and no CRC trailer. The 30 s window did not close. RTC gaps following the three payload loads were 210/211/212 s. ADB in 660 s, Android A in 676 s. Use 25 s next.
- F44u host decoder identifies five new IOKit records and preserves both intact and corrupted pmsg CRC tests. No firmware changes.
- 966c370 FD. No CON, TE, PHY or interrupt writes. 370575-byte retained trace CRC OK. Android A in 314 s.
- Retains the 966c370 RELEASE image and matches the observed firmware trigger sequence without writes to CON, TE or IRQ flags.
- 966c370 FD unchanged. No INTSTA or PHY reset writes. 370933-byte retained trace CRC OK. Android A in 314 s.
- Original FD retained. The RELEASE Silicium configuration selects null debug and serial backends. No last-refresh log is available from that configuration.
- Unchanged 966c370. The first sample is after ExitBootServices. No UEFI frame log in either Android ramoops export. One intact 369672-byte trace and automatic A recovery in 314 s.
- No FD or bootloader changes. The first CPU snapshots inherited registers after the low vector is installed and before enabling the MMU. This is downstream of ExitBootServices, not an observation inside firmware.
- F44q automatic Android A recovery in 314 s, one retained 369243-byte trace CRC OK. A successful and B retry count and priority zero.
- Both known frames fit the live reservation. The board guard still rejects a busy DSI.
- F44p automatic A in 314 seconds. One retained 368942-byte trace with valid CRC. All six LK loads observed.
- The display probe never acknowledges interrupts. Guarded reset is unchanged.
- F44o retained one trace with valid CRC. Android A ready after 314 s with all B retries exhausted.
- No firmware change. Host validated Android FDT framebuffer reservation, panel ID, display mutex, overlay and DSI ranges.
- F44n armed the 25 s timer at PID 1 call 4096 and reached call 13180. One intact pmsg. Automatic Android A recovery in 314 seconds.
- F44n uses the optional 25 s timer with the F44m guarded reset.
- The first build failed in BSD before packaging. No phone operation. The corrected series retains the timer and reset guards.
- The additional catalog fields are read by the host inspection mode only, with no firmware or reset configuration changes.
- A delayed kernel call starts at PID 1 call 4096 and replaces the 8192 sample cutoff only after timer allocation. Panic, PID 1 exit, retention CRC and decreasing B retry guards remain active.
- F44m PSCI trial returned Android A in 295 s. All six B image loads were recorded. The first RTC interval was 154 s and the four later measurable intervals were 22, 21, 22 and 21 s including firmware. No subsecond clock for reset assertion.
- Request standard PSCI SYSTEM\_RESET with zero arguments in place of SWRST. No change to watchdog mode, length or LK state.
- F44l retained a valid 356518-byte first trace with no bytes after the CRC. A ready in 311 s instead of 648 s. Vendor RTC intervals on the two later B image starts still measured about 46 s.
- Frozen trace simulations also suppress cache and event watchdog refreshes after the target.
- F44k captured remaining=5 with valid B slot metadata. First trace CRC at call 8192 verified but 430 bytes followed. A returned after 648 seconds. Fast retries not confirmed.
- Only the vendor MT6989 restart request is used after a trace CRC readback. No boot slot writes or scratch registers. A valid decreasing B retry count and intact trace are required to request an early restart.
- F44j fell back to Android A in 612 seconds. Three vendor records match its compressed size, with one retained UFS start. Actual XNU attempt count unknown.
- The denser syscall trace reuses the existing pmsg region and leaves the hardware watchdog policy unchanged.
- F44i used the original 966c370 firmware and reached PID 1 call 2856. Android A returned in 612 seconds.
- Startup program correlation runs after Android fallback with the saved pmsg and local 24B156 inputs. It does not modify the firmware.
- The 16116-byte F44i ADT differs from F44h only by the chosen darwinboot-memory-size value of 402653184.
- F44h returned to Android A in 657 seconds. Two bounded reloads were observed after reading the last numbered cache header.
- Positive event counts and successful PID 1 spawns share the same bounded three reloads within 45 seconds of the final cache header.
- F44g returned to Android A in 581 seconds. No additional event-driven watchdog reload was requested.
- The existing watchdog mode, timeout and automatic B retry policy are retained. Event progress reloads have a separate 10-second minimum spacing.
- B returned to Android A after 578 seconds. F44f passed the previous IPC exception and entered launchd event processing.
- F44f uses the same invalid TTBR0 handoff on the boot CPU and CPU resume paths before ordinary task activation.
- F44e handed off the 31-directory layout and booted Android A again in 253 seconds after the B test.
- F44e retains the local 31-directory handoff and requests a separate volatile IOKit volume after the read-only union check.
- F44d booted B and fell back to Android A after a panic following the PID 1 switch. Full boot\_b readback matched.
- F44d switches the user geometry on each CPU at first user table installation. The boot-time identity map is unchanged.
- F44c handed off a 16072-byte ADT and reached RAMVAR stage 4. Android A boot completed after 578 seconds.
- Local packaging extends only /chosen with 31 startup directory records. The 16072-byte ADT fits the 16 KiB limit.
- F44b recorded WDT mode 125 length 51200 and 81 bounded reloads. Android A returned after 565 seconds, boot complete after 580 seconds.
- The lab DT describes watchdog@1c00b000. The diagnostic only reloads an enabled timer on forward progress without programming its length or mode.
- F44 reached the f44 pmsg tag. ADB returned on Android A after 237 seconds. Boot reason values reboot and bootloader do not identify the reset source.
- The offline Data inspection reads the pinned 24B156 image and tar index without accessing handset storage.
- F44 packaging checks the 966c370 label and requires SYS08K, SYS32K and terminal diagnostics in the fileset.
- F44 preserves firmware 966c370 and adds a distinct UFS trace tag.
- The staged UFS logger preserves the historical per-image marker and counter tags for firmware 966c370.
- F43b uses SILICIUM\_UEFI-966c370-release.fd and the sparse fileset payload. The f43 tag is common to both F43 runs. Identify the corrected run by its artifact and successful union mount.
- The historical entry probes and menu fixture are isolated in scripts/legacy. The current build uses scripts/entry.

### Completion criteria {#firmware-completion}

- Verify handoff and storage ownership before any hardware run.

### Current limits {#firmware-limits}

- The F43b fallback source remains unknown. Later N12 output is verified in F46ah, F46aj and F46bh.

### Next action {#firmware-next_action}

- Validate new firmware regions against the live device tree, GCD and final EFI map before changing the two published ranges.

### Evidence {#firmware-evidence}

- `device`: [K70U-F46bx/boot.lab.bin. 23052cf FD. 64 MiB DRAMC exclusion, XNU max\_bytes=8053063680 and available\_pages=1886687. No full-pressure test.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744</code>. Revision: `fc24a5ee13fe7b7424f74fc69bfb38ca2c775df3`.
- `device`: [K70U-F46bw/boot.lab.bin. Clean aa80428 FD. Single 64 MiB DRAMC hole. XNU max\_bytes=6442450944 and available\_pages=1498522 at call 1.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 6208</code>. Revision: `10f1e41de62337e82c80159b74783f02876d86e1`.
- `device`: [K70U-F46bu/boot.lab.bin. Clean 13bc5be FD. Single 64 MiB DRAMC exclusion. XNU max\_bytes=4294967296, available\_pages=982916, eight CPUs and Data reopen passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 4160</code>. Revision: `4a79dce88bd18a2151db0cab050edcbe6e25dc0c`.
- `device`: [K70U-F46bn/boot.lab.bin. RELEASE ae66897 selected 0x16d004000 through 0x21d004000 exclusive. One measured span, one exclusion, first attempt CRC and Android A return confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 2816</code>. Revision: `393710b99a4a34cae7347b7010fa070de511ff75`.
- `device`: [K70U-F46al/boot.lab.bin. USB IP plus ECM and ACM active alongside the same boot authentication. Returned to Android A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ccddbef8e19cf83d7e9c72ddc39f664bfe9c838d`.
- `device`: [K70U-F46aj/boot.lab.bin. Reused the installed signed boot\_b without reflashing. Android A ready at 530 s with Enforcing.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46aj/boot.lab.bin. Android A ready by 530 s with Enforcing. RESET remaining 5 and no trailing data.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46ai/boot.lab.bin. CRC OK and no trailer bytes. Android A ready at 539 s with Enforcing.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `cba9717d4c57e981eb89fb345b1772bbfaa96839`.
- `device`: [K70U-F46ag/boot.lab.bin. Android A ready at 573 s. Enforcing.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c6764300c58d3ae5b888b87e472d728b1673dc05`.
- `device`: [K70U-F46af/boot.lab.bin. Android A ready by 378 s. Enforcing and CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6c35d4a4de6bc55b482a0bacd921bf0fd01be210`.
- `device`: [K70U-F46ae/boot.lab.bin. Android A already ready by 581 s. Enforcing, first boot CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `124b2889e554d735e5b77f3ad04440a2c500dcd6`.
- `device`: [K70U-F46ad/boot.lab.bin. ADB 559 s, Android A ready at 572 s, Enforcing.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6e2c4cd18c08878be2934b239678cf1988bd130a`.
- `device`: [K70U-F46ac/boot.lab.bin. Android A ready in 573 s after the four-core comparison.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `fbbfaa2b7f8767e733f62ea70b5577accd45d276`.
- `device`: [K70U-F46ab/boot.lab.bin. Android A ready after 621 s. Entire boot\_b readback matched. Only console-ramoops-0 retained.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `fbbfaa2b7f8767e733f62ea70b5577accd45d276`.
- `device`: [K70U-F46aa/boot.lab.bin. Android A ready at 575 s. Missing trailer, no panic recorded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c85e9382258dd19f7b0c95f4c094873666ae19bd`.
- `device`: [K70U-F46z/boot.lab.bin. Android A ready after 381 seconds, Enforcing.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `14fdff9c1d57d59d88797e56d40bcd83990af3d5`.
- `device`: [K70U-F46x/boot.lab.bin. Only boot\_b flashed. Android A returned at 320 s after short guarded experiment.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `280d779b7531ecabf11ca07488757f4f7b2afeb4`.
- `device`: [K70U-F46w/boot.lab.bin. Only boot\_b flashed. Android A ready after 296 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c556158d5997ef60fd47574beb9d242365a78639`.
- `device`: [K70U-F46v/boot.lab.bin. Only boot\_b flashed. One guarded CRC reset, Android A ready after 177 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6f1a0505256cf6561ca64731ba4bd8d2f646422e`.
- `device`: [K70U-F46u/boot.lab.bin. Only boot\_b flashed. Early reset after TRDONE. Android A ready at 165 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `3b6841cddfbb9e67134521376e1793396495aaea`.
- `device`: [K70U-F46t/boot.lab.bin. Only boot\_b flashed. Android A ready at 518 s. CRC OK. ACTIVE gap 21.920061 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `18cfa4f40b03b3d8c1d88a7614c0f831fc6e50f8`.
- `device`: [K70U-F46s/boot.lab.bin. Only boot\_b flashed, Android A recovered. Active gap 22.123881 s between renewals 2 and 3. 23 renewals, CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `85b869b8670bd922fca6366dc0d20d9061f984aa`.
- `device`: [K70U-F46r/boot.lab.bin. Only boot\_b flashed. ADB 342 s, Android A ready at 358 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `305d7b86d6218ed7d5bbff1553a3d5562d173e2d`.
- `device`: [K70U-F46q/boot.lab.bin. Only boot\_b flashed. ADB at 686 s and Android A ready at 702 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `170b8fe8e2c861ff42f307508c3ab604d27d3998`.
- `device`: [K70U-F46p/boot.lab.bin. Only boot\_b flashed. Android A recovered at 1013 s. Reset cause unknown.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50261b3d0fb08f37c1b27cfb2a294d44de1733e1`.
- `device`: [K70U-F46o/boot.lab.bin, second run. Reactivated slot B with the same image. Android A recovered at 579 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46o/boot.lab.bin. Only boot\_b flashed. Android A recovered at 582 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46n/boot.lab.bin. Only boot\_b flashed. Android A recovered at 582 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5c5a3f69e4b510451de7bb8cec8f06d7094cd41e`.
- `device`: [K70U-F46i/boot.lab.bin identified FT3683 on SPI6 and launched Setup. No HID test yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `host`: [Synthetic trace passed, 338416 bytes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py ZIG cc</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `device`: [K70U-F46h/boot.lab.bin. The owner observed iOS UI on the physical panel. No interaction yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a04eb88e7041606ad87bb318b23c513034c3634a`.
- `host`: [F46h synthetic FTID and MBOX decode passed, SPI6 probe requires live handoff checks.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `a04eb88e7041606ad87bb318b23c513034c3634a`.
- `device`: [K70U-F46g/boot.lab.bin. Repeated hardware triggers from backboardd. Possible home indicator observed. Touch and full panel presentation still unverified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `300bd607557e13685d876b0adbe3a8a5f72eb835`.
- `device`: [K70U-F46f/boot.lab.bin. backboardd SIGBUS after first selector 4, before validation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e9c09ead9376fa5d6b8f408170f166a8348f00f1`.
- `device`: [K70U-F46e2/boot.lab.bin. First three accepted BGRA requests and SpringBoard main loop. No display commit yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `host`: [128 patches applied to the pinned 24B156 tree. Host trace checks through 300 seconds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `device`: [K70U-F46d/boot.lab.bin. SpringBoard progressed beyond the LaunchServices synchronous receive between 192 and 197 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [127 patches applied to pinned iPhone XNU. Synthetic SMPRESET decoder test passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `84d71f3ebe09dc532258835220f8c987ea21d912`.
- `device`: [K70U-F46c/boot.lab.bin. CPU1 step 3, only CPU0 timer advanced.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `host`: [Synthetic RAMVAR, LSAPPS, 210 second watchdog and trace checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [Synthetic timer, SGI and PSCI trace checks passed. CPU1 runtime not yet established.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `device`: [K70U-F46b/boot.lab.bin. 197 directories, 128 MiB Data. Same SpringBoard synchronous receive from 32 to 105 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `host`: [RAM last block, overflow, three read-only providers, cache collisions, failed fills and reset passed. 197-directory metadata round trip and 29216-byte ADT verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `device`: [K70U-F46a/boot.lab.bin. Measured 2496 MiB usable with stock jetsam. lsd survived through 85 s. No compositor frame observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `49507ea3ed5369e1728db25124eddf711d5bc4f3`.
- `host`: [Cached owner-trust native rebuild passed without rerunning bootstrap. F46a first build used for local AppOS packaging.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python3 scripts/build-iphone-linux.py DEPS WORK --incremental --trust-media PUBLIC_ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 85 --boot-frame --mobile-display --cpu-compositor -j 32</code>. Revision: `3c25cdbd18dbaf96d58547794bd5457346dbebd0`.
- `host`: [125 patches applied. RAM Data block tests and synthetic 64-bit EFI map trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `e569690be8e23df7d1ba9feab0a1f592b497eb58`.
- `host`: [Actual seed and storage paths tested for holes, multi-page writes, partial allocation failure, cleanup, last block, overflow, short buffer and read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `985b51fe0ba6b843007eedbbb99b8c9e6232551d`.
- `device`: [K70U-F45s/boot.lab.bin. Confirmed lsd above its 16 MiB active soft limit while the system was below its soft page threshold.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `host`: [Synthetic trace replay passed for limits including signed -1, priority, available pages, high-water selection and pressure thresholds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `device`: [K70U-F45r/boot.lab.bin. No F44 start in returned pmsg. Neither larger request produced a usable XNU trace.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `2914566ebe0bb4c7b205904b1c0112c469acd106`.
- `host`: [384 and 512 MiB handoffs compared with all other fields identical. Rejected 768 MiB and invalid sizes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 512 --ram-var LAYOUT.json ...</code>. Revision: `2914566ebe0bb4c7b205904b1c0112c469acd106`.
- `device`: [K70U-F45q/boot.lab.bin. No F44 start in returned pmsg. Allocation failure cannot be confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `66d3c8276adcad60b0348fdd76e47acdffa1f7f0`.
- `host`: [Compared parsed ADTs with the 384 MiB handoff. All other properties identical. Invalid sizes rejected. 28 handoff reads checked.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 768 --ram-var LAYOUT.json ...</code>. Revision: `66d3c8276adcad60b0348fdd76e47acdffa1f7f0`.
- `device`: [K70U-F45p/boot.lab.bin. Lsd reached CSStore garbage collection and two high-water kills under the 384 MiB allocation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `host`: [Compiled the actual fetch path and tested hits, collision, failed fill, reinitialization, bounds, RAM access and three read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `device`: [K70U-F45o/boot.lab.bin. Observed a transient synchronous container lookup before LaunchServices registration.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `host`: [Verified independent sequence numbers, receive filtering, thread identity and stack deduplication for lsd and SpringBoard.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `device`: [K70U-F45n/boot.lab.bin. Volatile lsd directory created. Both lsd and SpringBoard first threads waiting for Mach receive.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `host`: [Trace replay passed including exact RAM completion, namei result classes and path component boundaries. New export compared to the original 22 rows.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `device`: [K70U-F45m/boot.lab.bin. Registration work in progress, no evidence of synchronous reply through sample 92.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `host`: [Trace replay passed at 55, 80 and 110 seconds, including the ten reload cap and new lsd records.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `device`: [K70U-F45l/boot.lab.bin. lsd relaunch loop cleared, LaunchServices synchronous reply pending at cutoff.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `host`: [Compiled actual import branch with distinct throttle, KQ limits and memory cap. Native fallback, copyin failure and trace replay passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `device`: [K70U-F45k/boot.lab.bin. Identical-image repeat reached nine lsd exits from the hard KQ workloop limit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `device`: [K70U-F45k/boot.lab.bin. Earlier exits, no lsd observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `host`: [Host replay verified first sender retention, zero and oversized stack counts and unsigned 32-bit text offsets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `device`: [K70U-F45j/boot.lab.bin. Twelve matching SIGKILL exits in lsd. No external sender identified. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `host`: [Trace replay passed with 64-bit reasons, absent vs PID 0, ring rollover and per-PID isolation. No device claim from replay.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `device`: [K70U-F45i2/boot.lab.bin. The second context skipped the merge. LaunchServices synchronous reply pending at the 80 s cutoff. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `host`: [338030-byte replay passed, including both bypasses, comparator rearm, exact Setup path and receive stack deduplication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `device`: [K70U-F45i/boot.lab.bin. Seven matched gates with two backboardd context IDs. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `host`: [336187-byte trace passed. Five PC positions, rejection of occupied debug state, 64-bit flags and disarm verified in host simulation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `device`: [K70U-F45h/boot.lab.bin. SwapWait succeeded. Six samples with both tested update bits clear. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `host`: [335633-byte host trace, matched wait and cleanup states, ABI, masks, rectangles, format and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `device`: [K70U-F45g/boot.lab.bin. Early backboardd exits before matched render samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335633-byte trace, cache, errors, tail and display samples passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335489-byte trace, two independent update flags, 24B156 ABI, masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `d5ef74b84b1672110eceb7d209162eb6bc50b868`.
- `device`: [K70U-F45f/boot.lab.bin. Only Apple logo observed. Mode properties read, 0xf7 persisted. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `host`: [335404-byte host trace and 24B156 ABI, layer masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `device`: [K70U-F45e/boot.lab.bin. Only Apple logo observed. 0xf7 in five matched samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `host`: [24B156 arm64e 4K, 120 patches applied. 334493-byte host trace including simulated update frame and negative cases passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `device`: [K70U-F45d/boot.lab.bin. Native IOSurface initialization reply confirmed, no first frame. Automatic A. Paused for review.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `host`: [8ee3326, iOS 27.2.1 24B156 arm64e, 4096 byte pages, 120 patches applied.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `device`: [K70U-F45c/boot.lab.bin. Reused without flashing. Property present, IOSurfaceRoot opened, no MSWAP or MCOMMIT. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `device`: [K70U-F45c/boot.lab.bin. 80 s complete. Earlier backboardd SIGKILL prevented selector 82 sampling. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `host`: [334373 bytes. Trace, error samples and both progress caps passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `device`: [K70U-F45b/boot.lab.bin. Passed the old polling point and opened IOSurfaceRoot, no compositor commit yet. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `host`: [CPU staging and negative configuration, packed frames, 333950-byte trace and reset tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `device`: [K70U-F45a/boot.lab.bin. QuartzCore waited for IOAcceleratorES. No compositor frame. Automatic return to A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `host`: [120 patches applied. 333830-byte synthetic trace passed including stack limits.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `device`: [K70U-F44z/boot.lab.bin. Active native clients with no observed vsync subscription. No swap. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `host`: [Pinned display and 320256-byte trace fixtures passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `device`: [K70U-F44y/boot.lab.bin. Native type 0 mobile client opened by backboardd. No recorded swap. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `host`: [119 patches applied. 318949-byte fixture, extended progress cap and reset retention passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `device`: [K70U-F44x/boot.lab.bin. Both services matched. Owner observed only the XNU Apple logo. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `host`: [Packed request and state tests passed. 316953-byte trace fixture. Linux media archive and separate AppleKeyStoreState arm64e audit passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python3 drivers/NativeKeyStoreEvents/test_closed_boundary.py</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `device`: [K70U-F44w/boot.lab.bin. Panel identity only. One dual-buffer XNU frame recorded. No compositor frame confirmed. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `host`: [Original 16116-byte ADT expanded to 16284. 16384 accepted in fixture, 16388 rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/check-iphone-adt.py DEPS DTB and fileset_volume.py --f44 --display-node --ram-var LAYOUT --window-mib 384</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `device`: [K70U-F44v/boot.lab.bin. Full 25 s sample. F44u trap not reproduced. Automatic Android A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `host`: [118 patches applied. 315436-byte synthetic trace decoded. Unknown path omitted.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `device`: [K70U-F44u/boot.lab.bin. Retained partial first attempt. Owner saw only the Apple logo. SpringBoard SIGTRAP. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and read-only boot timing inspection</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `host`: [315232-byte host replay. No raw service names.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `device`: [K70U-F44t/boot.lab.bin. Owner saw the Apple logo persist. One XNU submission, two verified layers. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and owner observation</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `host`: [Seven firmware paths, 21 refusals, five pulse cases, physical register order, trace and staging passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py, test_stage.py</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `device`: [K70U-F44s/boot.lab.bin. Qualified pair of overlays. START stopped, DSI\_EN did not read back. No drawing. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `host`: [Seven enable paths, 21 refusals, five pulse cases, handoff parity and trace tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `device`: [K70U-F44r/boot.lab.bin. Three identical snapshots, CON=0. No rendering. CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `host`: [116 patches, 28 reads, 21 refusals, 5 pulse states, two staging checks and 313323-byte trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_handoff.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and drivers/RothkoRamMedia/Test/test_handoff.py, test_trace.py, test_stage.py and test_panel.cpp</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `device`: [K70U-F44q/boot.lab.bin. DSIEND 1/1 at 650020 and 650019 ticks. No frame sent. User observed brief flash then black.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `host`: [17 rejected states, 3 pulse outcomes, mirrored pixel and boundary checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `device`: [K70U-F44p/boot.lab.bin. Command mode busy, layer identities and geometry validated. CHECKFB ready=0. Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `host`: [313323-byte synthetic trace passed. Runtime register state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `device`: [K70U-F44o/boot.lab.bin. GOP, SCANOUT and FBMAP passed. PANEL 0/0/0. 367400-byte first trace CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `host`: [12 rejected configurations, three pulse cases and frame bounds passed. Signed 24B156 image verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py, strict_fileset.py</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `device`: [K70U-F44n/boot.lab.bin. Two active UI processes, IOSurfaceRoot match, 367785 bytes retained CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `host`: [Incremental kernel build, local strict fileset and signed boot verification passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/build-iphone-linux.py DEPS OUT --trust-media ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 25 and strict_fileset.py</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `host`: [Synthetic trace 313323 bytes. Replay of 115 patches passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `4067c61a05cd9fe958c8ab8629c843bbfa325e68`.
- `host`: [733 jobs inspected from the existing 24B156 inputs.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `075a08f909b866b7b19c8982733a319fe36054ef`.
- `host`: [313323-byte trace, timed/panic reset, retained CRC and 115-patch replay passed. Runtime process state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ac57b7a6a8d150634760d25c8b8db3003121fa65`.
- `device`: [K70U-F44m/boot.lab.bin. Positive event deliveries, SpringBoard syscall 128, PID 1 fstat64 at 8192, first trace CRC intact, A fallback 295 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `e8efc189e7d65320a5ee4cd21fed2ff01b7ee845`.
- `host`: [313165-byte host replay, mock PSCI request and 115 patches passed. Hardware reset latency pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `e8efc189e7d65320a5ee4cd21fed2ff01b7ee845`.
- `device`: [K70U-F44l/boot.lab.bin. First sample at 8192 retained, CRC OK, zero trailing bytes, Android A fallback 311 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f8a074f8ead8ba4ba60502173c0555a2a58031cc`.
- `host`: [313102-byte synthetic baseline and fast reset simulations passed with forced writer, 430-byte suffix and rolling slot cases.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `f8a074f8ead8ba4ba60502173c0555a2a58031cc`.
- `device`: [K70U-F44k/boot.lab.bin. PID 1 passed the previous abort and reached at least 9217 calls. SpringBoard activation candidate, no display confirmation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `972fe417e12e5b74d7b13330e8038d4c8b2da101`.
- `host`: [Synthetic 313070-byte baseline and isolated fast-reset pilot passed, including corruption and retry simulations. Device retention unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `972fe417e12e5b74d7b13330e8038d4c8b2da101`.
- `device`: [K70U-F44j/boot.lab.bin. RAMVAR 8/0/31, 81/81, call 2854 ENOENT then SIGABRT at call 2858.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba1e3c29e3f193ce48c6d27bba39524e0e6fa142`.
- `host`: [313070-byte synthetic trace and 114-patch replay passed. Signal path not yet tested on device.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ba1e3c29e3f193ce48c6d27bba39524e0e6fa142`.
- `device`: [K70U-F44i/boot.lab.bin. RAMVAR 8/0/31, 81/81, 22 successful PID 1 spawns then SIGABRT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [F44h metadata replay matched 23 distinct candidate paths.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg SEED --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F44g/boot.lab.bin. 13/14 successful PID 1 spawns. Last entry 1367 workq\_kernreturn. No panic, PID 1 exit or service identity captured.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches replayed on 24B156 arm64e. Boot timing still needs a device measurement.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `device`: [K70U-F44c/boot.lab.bin. SystemOS disk3s1, RAMVAR 4/2/0, 81/81, REGION 83/105/0. Signal 11 at the same unslid address as F44b.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local 24B156 cache address correlation</code>. Revision: `204bb98b5b36031f7a04cc34be42f3d2e0253e4f`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `device`: [K70U-F44b/boot.lab.bin, 966c370. HS-G1 104.86 MiB/s. ACCEPT, SystemOS disk4s1, DYLD\_FLAGS\_8. CALL \#520 syscall 536 returned 0. FAIL and REASON after \#646.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after Android A recovery</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `device`: [K70U-F44/boot.lab.bin, kernel 83823b3, firmware 966c370. HS-G1 104.84 MiB/s, ACCEPT, SYS\_MOUNT\_OK /dev/disk1s1, DYLD\_FLAGS\_8, PID 1, 17/81 positive numbered reads, fcntl \#129 outstanding.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after boot_b header readback and Android A recovery</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `host`: [24B156. Found launchd configuration, log and run directories. The catalog lists 733 jobs. All eight sampled executables resolve to regular files.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `device`: [K70U-F43b/boot.lab.bin, firmware 966c370. Header k70u.uefi=966c370:f43. SystemOS mounted and PID 1 started. Automatic Android A fallback after 242 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read boot_b identity and pmsg-ramoops-0 after Android A recovery. Decode PID 1 records with python scripts/entry/boot_trace.py PMSG.</code>. Revision: `b441cafa54ce6a9fa8323e0ca12185ef061a75b9`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. The synthetic ADT provided eight logical CPUs in two clusters and boot CPU 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. b1720a returned after PE\_init\_platform and used the inherited N12 36 command-mode display pipeline.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. b17209 returned after PE\_init\_platform and used the inherited N12 36 command-mode display pipeline.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. Native arm\_init returned from PE\_init\_platform\(FALSE, BootArgs\).](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. Native startup set VBAR and SCTLR, then reached the first 19 arm\_init instructions.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra boot\_b b17202 recorded X:425b7001 at EL1 through the XNU entry and boot\_args loads. Intentional return before MMU. Automatic fallback to A succeeded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/entry-b17202.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' | python scripts/legacy/banner_evidence.py /local/K70U-b17202/boot.lab.bin /local/clean-native.macho</code>. Revision: `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.
- `source`: [RothkoRamDiskDxe publishes a bounded read-only volume. See docs/rothko-lab.md for the simulated Android harness.](https://github.com/ikun514/Silicium-Rothko/tree/db6311053464bbd1dbbfe313ce7b8d14eb68eed7/Platforms/Xiaomi/rothkoPkg)
- `host`: [Silicium-Rothko produced a 2097152-byte FD with 54 modules. No Android boot image or device execution.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python3 Platforms/Xiaomi/rothkoPkg/DeviceBuild.py TARGET=RELEASE ENABLE_SECUREBOOT=0 FD_BASE=0x40400000 FD_SIZE=0x200000 FD_BLOCKS=0x200 DEVICE_MODEL=0 DISABLE_DEBUG_MACRO_CHECK=TRUE</code>. Revision: `db6311053464bbd1dbbfe313ce7b8d14eb68eed7`.
- `host`: [The db63110 FD dispatched ArmGicDxe under Unicorn 2.1.4 and stopped on GICD\_TYPER.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python check_handoff.py shim.bin SILICIUM_UEFI.fd vendor_boot.img</code>. Revision: `48c5c0c8e14e55abd0dd564f724ab4ef44ee3163`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`, `MtkCpuFreq`.

### Hardware and dependencies {#cpu-inputs}

- MT6989 GICv3, PSCI and 13 MHz timer

### Configuration {#cpu-configuration}

- rothko\_defconfig requests ArmCpu and architectural timer support.

### Procedure {#cpu-procedure}

- Compare the SoC DTSI with the generated ADT and ArmCpu startup code.

### Development findings {#cpu-findings}

- The 35-vote middle cluster trial completed 150.228 s once. Warm repeat showed restoration on USB only. Repeat with a sealed trace at comparable starting temperatures before selecting a default.
- F46cg adds --lab-cpu-mid-900 to test the middle cluster at 35 votes after F46cf encountered the LVTS guard. The 39-vote baseline and thermal thresholds are unchanged.
- F46cb host trials check all three FDVFS tables and all eight prior votes before requesting 43/39/54. F46cb verified the requests and restoration over 150.225 s. Peak valid USB reading 47.902 C.
- Optional --lab-core-sample requests one local PACIA/AUTIA round trip on a real IPI on each core. Report PMU state and a short rate sample only if PMCCNTR is enabled, undivided and counting at EL1. No PMU writes.
- F46al passed two 300 s windows. F46bg CPU7 had an unexpired timer with SGI progress. F46bh passed all eight cores over 120 s.
- check\_smp.py reports the last two counter deltas per CPU, preserving the final adjacent snapshot check for both timer and SGI.
- Invalidate only the local 128-byte handoff slot at the first cached phase after MMU activation. Keep the original reset affinity as evidence.
- Capture the waiting CPU and advisory owner at a fatal ticket timeout only. Backtrace the waiting thread.
- The compiled 24B156 CPU entry calculates the 128-byte target offset before the two CVAC loops and stores the initial phase after them. Check both operations in order.
- Use eight 128-byte handoff slots indexed by Aff1 and logical CPU. Flush only the target slot. Report requested secondaries and timer/SGI counters per core.
- F46r verified both cores. CPU1 phase 25, step 7, no failure. All four interrupt counters increased between every pair of the 21 samples.
- The first F46r Mach-O omitted the SGI write in signalCPU, CNTVCT reads and the final PoC ISB. Use newlines in ArmCpu inline assembly and correct the self-probe SGI input and counter output.
- F46r cleans cpu\_ttep and bootstrap\_pagetables to PoC, then cleans and invalidates the secondary handoff before PE\_cpu\_start\_internal. CPU\_ON success alone does not establish CPU1 timer or SGI delivery.
- Separate warm reset milestones before enabling translation and after the branch into the kernel virtual trampoline. Check phase 25 against ArmCpu::initCPU, then timer and SGI counts.
- SMPRESET 2/4/256 and SMPSTEP 4/0/0. CPU\_ON returned success, CPU1 matched MPIDR 0x100 and entered start\_cpu. No initCPU marker, timer or SGI.
- In the 24B156 binary processor\_start aliases processor\_start\_from\_kext and returns 5. ml\_processor\_register calls processor\_boot first. F46e avoids overwriting CPU state after registration.
- F46c requested dual-core. All 27 snapshots at CPU1 step 3. No secondary timer or SGI. SMC path selected, late step writes masked earlier CPU\_ON progress.
- F46c host check of start.o found 24-bit MPIDR matching before the reset table walk. cpus=2 limits topology, sheng-smp=1 enables secondary registration.
- F44n CPU counters reported zero requested and running secondaries and timer bit 0 only. SMP not established.
- At calls 740 and 1163 ArmCpu reported no SMP request, no running secondaries and timer activity on CPU 0 only.
- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- F18 with kernel 283db29 retains default platform registration for the first time since the typed notification fix. Host emulation verified argument zero and 41 markers including configuration worker and BSD calls.
- F17 observed an IOAESAccelerator wait after boot CPU registration.
- F16 reached an unbounded IOKit matching wait during top-level publication.
- F15 completed typed notification delivery and boot CPU registration. Eight probes do not imply eight running cores.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F14 observed a kernel exception after PLATPM in platform expert startup.
- F13 reached the candidate start call during synchronous matching.
- F12 entered the CPU registration wait in kperf\_init\_early.
- F11 reached VMLIM\! after initiating IOKit service matching.
- F10 reached the \_\_PRELINK\_TEXT mapping update in arm\_vm\_prot\_finalize.
- F09 reached machine\_lockdown after OSKextRemoveKextBootstrap.
- F08 completed PE\_init\_iokit and initialize\_screen after adding AAPL,phandle.
- F07 reached IRQMAP 16. The GIC node has phandle but lacks AAPL,phandle.
- F06 completed IOLibInit and reached IODeviceTreeAlloc.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- BootCpuData, first thread and the configured 13 MHz time base were checked immediately after rtclock\_early\_init. b1720b host readback from topology\_info and the early clock reports eight configured CPUs, two clusters, boot CPU zero and a 13 MHz platform timebase. Android reports arch\_timer on GICv3 INTID 27. K70U ArmCpu uses ArmCpuStartupPolicy.h and omits obsolete framebuffer markers. The shared ArmDTPlatform is linked. The host test checks the device CPU affinities, GICv3, PSCI and 13 MHz timer settings. Android measured advancing 13 MHz counters on all eight CPUs across two runs. CPU 7 required a targeted sample while awake. The matching vendor base DTB maps node names to the same eight reg values used by the generated ADT.

### Completion criteria {#cpu-completion}

- Capture eight CPU starts and timer interrupts on the candidate.

### Current limits {#cpu-limits}

- Some boots failed the final timer, SGI or handoff checks. F46bn passed PACIA/AUTIA on CPUs 0-7 and sampled 1005.01, 935.10, 936.23, 928.27, 688.67, 680.09, 701.24 and 1278.95 MHz respectively. Short PMU samples do not prove sustained frequency. The timed lab uses 16 LVTS channels, with a guard that can end the vote before the deadline.

### Next action {#cpu-next_action}

- Distinguish a pending deadline and an idle IPI target from a missed interrupt using per-core progress during a sustained workload.

### Evidence {#cpu-evidence}

- `device`: [K70U-F46cg/boot.lab.bin. Warm repeat. WinUSB sampled raised requests 1118/910/1404 MHz at 167.735 s and restored requests by 179.777 s. 227 valid LVTS readings, 33.246 to 49.938 C. No timed all-votes verdict with ring=2.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_summary.py ACM WATCH</code>. Revision: `bd7fcf4ff1796cd44db472338bd148be17ef5773`.
- `device`: [K70U-F46cg/boot.lab.bin. Three requests 1118/910/1404 MHz, 150.228 s with all votes restored. 29 snapshots over 120.034690 s. Eight PAC checks passed. LVTS counts 15152..16429.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample --all-votes --mid-900</code>. Revision: `bd7fcf4ff1796cd44db472338bd148be17ef5773`.
- `device`: [K70U-F46cf/boot.lab.bin. Second run, 29 samples over 120.033910 s and PAC OK. LVTS guard ended the raised requests after 99.075 s. Timed all-votes failed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample</code>. Revision: `6f4a4064b26fd527616f0b32abe1dc3fe66eae1f`.
- `device`: [K70U-F46cf/boot.lab.bin. 29 snapshots over 120.037896 s, PAC passed. 1118/1014/1404 MHz requests, thermal guard exit after 97.257 s on invalid LVTS channel 3 sample below the count floor. Timed all-votes failed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample</code>. Revision: `6f4a4064b26fd527616f0b32abe1dc3fe66eae1f`.
- `device`: [K70U-F46cd/boot.lab.bin. 29 groups over 120.036096 s with PAC. Three-domain requests verified and restored, 146.221 s raised. Timed 150 s qualification failed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample</code>. Revision: `8466d362eccd1d533bc63363e403be61d62535ab`.
- `device`: [K70U-F46cb/boot.lab.bin. 29 snapshots over 120.035666 s, eight PAC checks passed. CPU0-7 PMU samples 1062.65, 1118.00, 1118.00, 1084.12, 949.69, 984.54, 951.19 and 1414.26 MHz. All requests verified before, during and after.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample --all-votes</code>. Revision: `d172d55c9fe3dc032e5b7a5c3d15216a0700cd9e`.
- `device`: [K70U-F46ca/boot.lab.bin. 29 snapshots over 120.034200 s. PAC passed. CPU0-7 PMU samples 1022.17, 1032.00, 958.29, 1022.17, 925.13, 959.79, 917.89 and 1327.93 MHz.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample</code>. Revision: `e699f6755536fa07e19c7e4cdc118f3c42042602`.
- `device`: [K70U-F46bz/boot.lab.bin. 29 snapshots over 120.036096 s, eight PAC checks passed. CPU0-7 short PMU samples 1022.17, 1032.00, 958.29, 958.29, 994.98, 958.87, 901.92 and 1292.95 MHz. Initial votes 39/27/49.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample --timed-vote</code>. Revision: `062348a3538deb197d404e6de17c5231b780daeb`.
- `device`: [K70U-F46by/boot.lab.bin. 29 snapshots over 120.032434 s, eight PAC checks passed. CPU0-7 short PMU samples 1022.17, 1003.07, 958.29, 966.92, 925.13, 967.50, 978.51 and 1327.77 MHz.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample --timed-vote</code>. Revision: `d7d576f55c3ee5579519cdb7713f06497944c749`.
- `device`: [K70U-F46bx/boot.lab.bin. All PAC checks and 29 snapshots passed over 120.035744 s. CPU0-7 short PMU samples 1032.00, 993.78, 933.29, 958.29, 958.17, 966.22, 1031.88 and 1281.12 MHz.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample</code>. Revision: `fc24a5ee13fe7b7424f74fc69bfb38ca2c775df3`.
- `device`: [K70U-F46bw/boot.lab.bin. Eight PAC checks, 29 snapshots and CRC passed over 120.033670 s. CPU4-6 sampled 1166.61, 1247.41 and 1205.93 MHz.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample</code>. Revision: `10f1e41de62337e82c80159b74783f02876d86e1`.
- `device`: [K70U-F46bn/boot.lab.bin. All eight PACIA/AUTIA round trips and 29 strict snapshots passed. First IPI samples estimated 680.09 to 1278.95 MHz. No clock control.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8 --core-sample</code>. Revision: `393710b99a4a34cae7347b7010fa070de511ff75`.
- `device`: [K70U-F46bm/boot.lab.bin. All 29 snapshots passed over 120.037943 seconds. CPU7 last timer and SGI deltas were 2099 and 42.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_smp.py PMSG --cpus 8</code>. Revision: `546f4e602f68042563594bf09748f262739ac106`.
- `device`: [K70U-F46bg/boot.lab.bin. Eight CPUs reached step 7 in 29 snapshots. Strict SMP check failed on two equal final CPU7 timer counts. SGIs advanced by 17 with timer enabled and deadline pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `e5c5a1c1a58ed485c100a0ed2ed9e6e4e6030ee3`.
- `device`: [K70U-F46an/boot.lab.bin. Eight cores, 65 snapshots. Final CPU6 timer unchanged at 105379 while SGI increased by ten. Strict check failed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ec4ccd0b061763b0c0bdb5aceb8337b2d0afc912`.
- `device`: [K70U-F46al/boot.lab.bin. 65 snapshots passed for all eight CPUs.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ccddbef8e19cf83d7e9c72ddc39f664bfe9c838d`.
- `device`: [K70U-F46ak/boot.lab.bin. CPU5 timer advanced by 376 with SGI unchanged at 215156 across the final snapshots. Strict SMP check failed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `00a6b38589540ea9aadfead37e74548db7af4a08`.
- `device`: [K70U-F46aj/boot.lab.bin. All seven handoffs matched. CPU1 SGI stayed at 247949 during 297..300 s while its timer advanced by 378. Strict final pair failed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46aj/boot.lab.bin. All eight cores passed 65 snapshots over 300.103669 s with CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46ai/boot.lab.bin. 8 CPUs passed the strict check in 65 snapshots over 300.106000 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `cba9717d4c57e981eb89fb345b1772bbfaa96839`.
- `device`: [K70U-F46ag/boot.lab.bin. All seven handoffs matched, final timer mask 0xff. Missing CRC prevented strict SMP acceptance.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c6764300c58d3ae5b888b87e472d728b1673dc05`.
- `device`: [K70U-F46af/boot.lab.bin. All seven secondary handoffs matched the recorded affinity, including CPU6 at 0x600 after the local invalidate.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6c35d4a4de6bc55b482a0bacd921bf0fd01be210`.
- `device`: [K70U-F46ae/boot.lab.bin. 65 snapshots over 300.099071 s. CPU6 timer and SGI increased, but the reset affinity retained the sentinel. Strict SMP verification failed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `124b2889e554d735e5b77f3ad04440a2c500dcd6`.
- `device`: [K70U-F46ad/boot.lab.bin. 7 of 7 secondaries. No bounded KLOCK or KFRAME captured during the stall.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6e2c4cd18c08878be2934b239678cf1988bd130a`.
- `device`: [K70U-F46ac/boot.lab.bin. All four CPUs at step 7 and mask 15. Same early PID 1 stall as F46aa without CPUs 4 through 7.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `fbbfaa2b7f8767e733f62ea70b5577accd45d276`.
- `device`: [K70U-F46aa/boot.lab.bin replay. Eight-core replay without reflashing. Ticket spinlock timeout before first frame. Owner unknown.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c85e9382258dd19f7b0c95f4c094873666ae19bd`.
- `device`: [K70U-F46aa/boot.lab.bin. Eight cores active until the last snapshot at 22 s. CPU6 timers and CPU0 SGIs continued while PID 1 call count stayed flat.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c85e9382258dd19f7b0c95f4c094873666ae19bd`.
- `device`: [K70U-F46z/boot.lab.bin. 32 snapshots before panic. Seven secondaries and all eight step 7 in last snapshot. No long-window pass.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `14fdff9c1d57d59d88797e56d40bcd83990af3d5`.
- `device`: [K70U-F46x/boot.lab.bin. 8-core 80.027736 s. All 168 core records at step 7, no failures. 7 phase-25 handoffs with PSCI success. All timers and SGIs grow.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `280d779b7531ecabf11ca07488757f4f7b2afeb4`.
- `device`: [K70U-F46w/boot.lab.bin. Both timer and SGI counters rising, 16 CPUS snapshots. ACTIVE gap 21.552377 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c556158d5997ef60fd47574beb9d242365a78639`.
- `device`: [K70U-F46t/boot.lab.bin. Two active timers. CPU1 timer 12073 to 234565 and SGI 250 to 138367.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `18cfa4f40b03b3d8c1d88a7614c0f831fc6e50f8`.
- `device`: [K70U-F46s/boot.lab.bin. 48 samples at phase 25 and step 7 through 217 s. Both timer and SGI totals advanced. 34 CPUS samples with two timers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `85b869b8670bd922fca6366dc0d20d9061f984aa`.
- `device`: [K70U-F46r/boot.lab.bin. 21 snapshots with CPU1 running, phase 25, step 7, timer mask 3. CPU1 timer 10852 to 26606 and SGI 335 to 63564. CPU0 timer 4654 to 20566 and SGI 816 to 62129.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `305d7b86d6218ed7d5bbff1553a3d5562d173e2d`.
- `host`: [131 patches applied. Host handoff and trace tests passed. Secondary execution not yet verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `ea0193d1d465975408bb4cbdbe0db929357a5e72`.
- `device`: [K70U-F46e2/boot.lab.bin. First three accepted BGRA requests and SpringBoard main loop. No display commit yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `host`: [127 patches applied to pinned iPhone XNU. Synthetic SMPRESET decoder test passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `84d71f3ebe09dc532258835220f8c987ea21d912`.
- `device`: [K70U-F46c/boot.lab.bin. CPU1 step 3, only CPU0 timer advanced.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `host`: [Synthetic timer, SGI and PSCI trace checks passed. CPU1 runtime not yet established.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `device`: [K70U-F44n/boot.lab.bin. Two active UI processes, IOSurfaceRoot match, 367785 bytes retained CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `device`: [K70U-F18/boot.lab.bin reached BSD initialization and the call to vfsinit. Android A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `7083ad36cf1debe671590d8d18b1d68151904832`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `device`: [K70U-F14/boot.lab.bin. 14 markers through PLATPM. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F14 boot_b and pmsg following recovery</code>. Revision: `4ba2aea92046db319326aeb556fca29a248ce1ef`.
- `device`: [K70U-F13/boot.lab.bin. 8 markers through STARTD. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F13 boot_b and pmsg following recovery</code>. Revision: `6ffd8982f892d0f9b0bc0d4dd20f9640bcb67107`.
- `device`: [K70U-F12/boot.lab.bin. 11 markers through CPUSLP. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F12 boot_b and pmsg following recovery</code>. Revision: `fd93b12a53842ece37ed0156a9f86edc50d071de`.
- `device`: [K70U-F11/boot.lab.bin. 25 markers through VMLIM\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F11 boot_b and pmsg following recovery</code>. Revision: `3029c4975e4b45090a674621cffaf4f20adfbe65`.
- `device`: [K70U-F10/boot.lab.bin. 8 markers through PLKTXT. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F10 boot_b and pmsg following recovery</code>. Revision: `9bd1d072d8d0c69a5dad4a6119ce0a6af43d2596`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. BootCpuData, first thread and the configured 13 MHz time base were checked immediately after rtclock\_early\_init.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `host`: [The local ArmCpu and shared ArmDTPlatform passed the arm64e object audit and linked without undefined symbols.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.
- `host`: [All eight affinities matched only their own reset target and produced distinct SGI targets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python3 scripts/check-rothko-dts.py ../deps/soc</code>. Revision: `6610484ec5dc1ba4863ca32f55fb5d034b18b083`.

## Memory and DMA {#memory}

`implemented`

Components: `RamBlock`.

### Hardware and dependencies {#memory-inputs}

- Reserved memory, kernel page size and DMA mappings

### Configuration {#memory-configuration}

- F43b uses a 4 KiB arm64e kernel and a bounded UEFI placement window.

### Procedure {#memory-procedure}

- Compare live memory ranges with the UEFI exclusion list and kernel page tables.

### Development findings {#memory-findings}

- Use ae66897 only with --window-mib 2816 --lab-dram-12g on the measured 12 GiB board. Keep e759131 for 2560 MiB. Verify the selected span and final exclusion against max\_bytes.
- F46bl replay with scripts/entry/check\_memory\_window.py confirms one 64 MiB DRAMC exclusion and 156 samples at 2496 MiB. Firmware e759131 requires the fixed 2560 MiB span.
- F46bh and F46bi report max\_bytes=2617245696 \(2496 MiB\). --lab-dram-12g changes the DRAM description only.
- A 1024 MiB sparse Data volume uses a 2 MiB index plus installed 4 KiB blocks and allocator overhead.
- The optional 512 MiB Data volume needs a 1 MiB table plus installed blocks and allocator overhead. Blocks remain allocated until device teardown.
- The 256 MiB Data experiment allocates 128 MiB more kernel memory for the independent volatile container.
- One boot-lifetime 64 MiB optional untrusted data buffer for the short live G3 build, allocated after media checks.
- Aligned 128-byte reset slots isolate secondary PoC invalidations while retaining the same bootstrap page coverage.
- Android FDT reports 12 GiB from 0x40000000. F46s left 218120192 bytes of EFISPAN above the ADT DRAM limit. The host-only correction covers the span without changing memory ownership.
- APPMAP records the effective MAIR register and physical page policy on alignment traps. Explicit mapping flags can override page policy.
- 0036 uses CTR\_EL0.DminLine, the address of cpu\_ttep storage, BOOTSTRAP\_TABLE\_SIZE and a dedicated 128-byte handoff. The page-table base stored in cpu\_ttep is a physical address.
- F46q records virtual page, protection, fault type, current PID and available pages for KERN\_MEMORY\_ERROR.
- F46o tests the existing WCOMB index only for VM\_WIMG\_RT in DRAM. MMIO, default memory, permission checks and NX bits stay unchanged.
- F46b max\_mem 2617245696, 439127 pages available at call 39424. 128 MiB RAM Data and 16 MiB transport cache.
- F46b retains the 2560 MiB window and default jetsam. RAM Data still preallocates the entire volume.
- F46a EFIRUN 485 MiB raw, 468697088 bytes aligned. EFISPAN 2560 MiB, EFIHOLE 64 MiB. Measured XNU max\_mem 2617245696 bytes on the 12 GiB board.
- F44j measured max\_mem 402653184 with 33473 available pages at the terminating signal.
- F44i requested a 384 MiB contiguous allocation. The prior memorystatus panic did not recur. No independent kernel RAM counter was recorded.
- The F44i 384 MiB request uses DarwinBoot AllocateWindow, without a specified base or memory exclusions. It requires conventional memory granted by UEFI.
- F44h ended with the memorystatus victims-exhausted panic under the default 256 MiB DarwinBoot window. The exact pressure cause was not recorded.
- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- F17 observed an IOAESAccelerator wait after boot CPU registration.
- F16 reached an unbounded IOKit matching wait during top-level publication.
- F15 completed typed notification delivery and boot CPU registration. Eight probes do not imply eight running cores.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F14 observed a kernel exception after PLATPM in platform expert startup.
- F13 reached the candidate start call during synchronous matching.
- F12 entered the CPU registration wait in kperf\_init\_early.
- F11 reached VMLIM\! after initiating IOKit service matching.
- F10 reached the \_\_PRELINK\_TEXT mapping update in arm\_vm\_prot\_finalize.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 host emulation resolved both startup mappings through the generated L1 and L2 tables. The physical pmsg address has no bootstrap identity mapping.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- The separate return probe used a 24 MiB bootstrap mapping. The b1720b return checks the virtual CPU entry and initial thread pointers, and restores the incoming CONTEXTIDR\_EL1 before Linux. XnuPrelink 0ac4483 layout.validate accepted a 0x592c000 fileset layout at 4 KiB. This exceeds the 24 MiB native-only carrier window. K70U-b17207/boot.lab.bin returned P:087bc001. The full 0x480-byte BootArgs copy and both PE and SecureDT bounds agree. The c94ea72 threaded starts adapter lets XNU perform its own early rebases and structor setup. The boot\_args copy and SecureDT bounds match on host. K70U-b17206/boot.lab.bin returned N:07e53ff1. x29 and SCTLR.M match the EL1t frame. The exception pair returned on the expected SP\_EL1. b17206 host trace reaches the arm\_init frame with native SCTLR.M/C enabled and the EL1t vector prefix. K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered. K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA. Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered. The original input held just 11 whole blocks. The b17203 host probe now checks 34 pages and two 12-block maps before TCR\_EL1. The 12 GiB live FDT pstore reservation and ramoops boot arguments match the reserved firmware range. The inferred pmsg range is 0x480f0000 through 0x4816ffff. The rooted Android A boot reports 12 GiB. The revised system ranges do not intersect the 57 fixed reservations. Dynamic allocations remain unverified. The native build uses 4 KiB CPU pages. Android reports 4 KiB pages. The device exposes reservation names but not their ranges to the shell. Static RAM ranges span 1 GiB in the vendor DTB and 7 GiB in the public DTS. Neither qualifies the upstream 24 GB layout. PlaceImage used 23.75 MiB in a synthetic 256 MiB window. Two static low memory ranges have sufficient space before firmware allocations.

### Completion criteria {#memory-completion}

- Reconcile all CPU and DMA mappings without overlap.

### Current limits {#memory-limits}

- The largest tested span is 7744 MiB, with 7680 MiB after the DRAMC exclusion. The 12 GiB ADT extent does not grant additional memory. A 5 GiB allocated-page sweep passed across both banks. Full-capacity coverage remains open.

### Next action {#memory-next_action}

- Repeat the allocated-page sweep over longer workloads and reconcile DMA reachability before any further expansion.

### Evidence {#memory-evidence}

- `device`: [K70U-F46cg/boot.lab.bin. 7680 MiB owned. 122247 + 1188473 pages, 5 GiB held and checked. Zero faults, 3.018191 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744 --sweep</code>. Revision: `bd7fcf4ff1796cd44db472338bd148be17ef5773`.
- `device`: [K70U-F46cf/boot.lab.bin. Second run, 122504 + 1188216 pages, 5 GiB check and recovery in 3.027225 s. No faults.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744 --sweep</code>. Revision: `6f4a4064b26fd527616f0b32abe1dc3fe66eae1f`.
- `device`: [K70U-F46cf/boot.lab.bin. 7680 MiB owned. 5120 MiB checked, banks 125414 + 1185306 pages, zero faults, 3.044418 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744 --sweep</code>. Revision: `6f4a4064b26fd527616f0b32abe1dc3fe66eae1f`.
- `device`: [K70U-F46cd/boot.lab.bin. 7680 MiB owned. 5120 MiB checked, 129461 + 1181259 pages, no faults, 3.028663 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744 --sweep</code>. Revision: `8466d362eccd1d533bc63363e403be61d62535ab`.
- `device`: [K70U-F46cb/boot.lab.bin. 5120 MiB sweep across both banks, 121758 + 1188962 pages, zero faults, 3.022091 s including release.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744 --sweep</code>. Revision: `d172d55c9fe3dc032e5b7a5c3d15216a0700cd9e`.
- `device`: [K70U-F46ca/boot.lab.bin. 5120 MiB simultaneously held, 130097 + 1180623 pages checked, zero faults, 3.298335 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744 --sweep</code>. Revision: `e699f6755536fa07e19c7e4cdc118f3c42042602`.
- `device`: [K70U-F46bz/boot.lab.bin. 7680 MiB limit. Repeated 5120 MiB sweep verified 1310720 pages in two banks, zero faults, 3.307608 s including release.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744 --sweep</code>. Revision: `062348a3538deb197d404e6de17c5231b780daeb`.
- `device`: [K70U-F46by/boot.lab.bin. 7680 MiB XNU limit. Simultaneously held 5120 MiB, verified all 1310720 pages across both banks in 3.306315 s including release. Minimum sampled free pages 568756, after release 1879732.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744 --sweep</code>. Revision: `d7d576f55c3ee5579519cdb7713f06497944c749`.
- `device`: [K70U-F46bx/boot.lab.bin. 23052cf FD. 64 MiB DRAMC exclusion, XNU max\_bytes=8053063680 and available\_pages=1886687. No full-pressure test.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 7744</code>. Revision: `fc24a5ee13fe7b7424f74fc69bfb38ca2c775df3`.
- `device`: [K70U-F46bw/boot.lab.bin. Clean aa80428 FD. Single 64 MiB DRAMC hole. XNU max\_bytes=6442450944 and available\_pages=1498522 at call 1.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 6208</code>. Revision: `10f1e41de62337e82c80159b74783f02876d86e1`.
- `device`: [K70U-F46bn/boot.lab.bin. The measured 2816 MiB window excluded 64 MiB at DRAMC. XNU max\_bytes=2885681152 and available\_pages=644219 at call 1.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_memory_window.py PMSG --window-mib 2816</code>. Revision: `393710b99a4a34cae7347b7010fa070de511ff75`.
- `device`: [K70U-F46aj/boot.lab.bin. 231280 of 262144 blocks installed on sparse volatile Data, 903.44 MiB.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46ai/boot.lab.bin. Peak 234497 of 262144 installed blocks, about 916.00 MiB excluding index and allocator overhead.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `cba9717d4c57e981eb89fb345b1772bbfaa96839`.
- `device`: [K70U-F46ag/boot.lab.bin. Last MEMORY sample 529414 available pages. Data blocks occupied 256 KiB plus table and allocator overhead.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c6764300c58d3ae5b888b87e472d728b1673dc05`.
- `device`: [K70U-F46x/boot.lab.bin. 12 GiB ADT. No VMERR or APPFAULT observed during the short eight-core window.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `280d779b7531ecabf11ca07488757f4f7b2afeb4`.
- `device`: [K70U-F46t/boot.lab.bin. Corrected DRAM extent covers EFISPAN. Owned RAM unchanged. No alignment faults or VMERR during 240 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `18cfa4f40b03b3d8c1d88a7614c0f831fc6e50f8`.
- `device`: [K70U-F46s/boot.lab.bin. Both alignment faults returned Device-GRE on managed WCOMB pages outside declared DRAM. EFISPAN ends at 0x20d004000, beyond ADT 0x200000000.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `85b869b8670bd922fca6366dc0d20d9061f984aa`.
- `device`: [K70U-F46r/boot.lab.bin. Two cores reached the end of the 80 s window without VMERR. This did not reach the late F46p fault interval.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `305d7b86d6218ed7d5bbff1553a3d5562d173e2d`.
- `device`: [K70U-F46q/boot.lab.bin. No KERN\_MEMORY\_ERROR recorded. Both backboardd faults were alignment errors with code 257.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `170b8fe8e2c861ff42f307508c3ab604d27d3998`.
- `device`: [K70U-F46b/boot.lab.bin. 197 directories, 128 MiB Data. Same SpringBoard synchronous receive from 32 to 105 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `host`: [RAM last block, overflow, three read-only providers, cache collisions, failed fills and reset passed. 197-directory metadata round trip and 29216-byte ADT verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `device`: [K70U-F46a/boot.lab.bin. Measured 2496 MiB usable with stock jetsam. lsd survived through 85 s. No compositor frame observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `49507ea3ed5369e1728db25124eddf711d5bc4f3`.
- `device`: [K70U-F44j/boot.lab.bin. RAMVAR 8/0/31, 81/81, call 2854 ENOENT then SIGABRT at call 2858.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba1e3c29e3f193ce48c6d27bba39524e0e6fa142`.
- `device`: [K70U-F44i/boot.lab.bin. RAMVAR 8/0/31, 81/81, 22 successful PID 1 spawns then SIGABRT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `device`: [K70U-F14/boot.lab.bin. 14 markers through PLATPM. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F14 boot_b and pmsg following recovery</code>. Revision: `4ba2aea92046db319326aeb556fca29a248ce1ef`.
- `device`: [K70U-F13/boot.lab.bin. 8 markers through STARTD. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F13 boot_b and pmsg following recovery</code>. Revision: `6ffd8982f892d0f9b0bc0d4dd20f9640bcb67107`.
- `device`: [K70U-F12/boot.lab.bin. 11 markers through CPUSLP. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F12 boot_b and pmsg following recovery</code>. Revision: `fd93b12a53842ece37ed0156a9f86edc50d071de`.
- `device`: [K70U-F11/boot.lab.bin. 25 markers through VMLIM\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F11 boot_b and pmsg following recovery</code>. Revision: `3029c4975e4b45090a674621cffaf4f20adfbe65`.
- `device`: [K70U-F10/boot.lab.bin. 8 markers through PLKTXT. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F10 boot_b and pmsg following recovery</code>. Revision: `9bd1d072d8d0c69a5dad4a6119ce0a6af43d2596`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `host`: [F02 bootstrap roots map the expected startup code, stack and inputs. No physical pmsg mapping.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Run check_f02.py with the F01 fileset and matched native kernel</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. The separate return probe used a 24 MiB bootstrap mapping.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. The full 0x480-byte BootArgs copy and both PE and SecureDT bounds agree.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. x29 and SCTLR.M match the EL1t frame. The exception pair returned on the expected SP\_EL1.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `622293df7b1751afc1961a3370450947baf517bd`.
- `host`: [Page stamp 0 and both startup compilation records agree with the 4096-byte profile.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Storage and root {#storage}

`device-verified`

Components: `SoftwareAES`, `RamBlock`, `AppleKeyStoreState`, `VerifiedRoot`, `NativeMtkUfs`, `NativeAES`, `NativeRamBlock`, `RothkoRamMedia`.

### Hardware and dependencies {#storage-inputs}

- UFS4 controller, root volume and read-only policy

### Configuration {#storage-configuration}

- The lab device uses a dedicated unixnu partition \(sdc93\), with OS and SystemOS over read-only UFS and AppOS in RAM. The signed policy bundle begins at offset 16128 MiB in unixnu.
- F42 uses audit only. F43b selects --trust-media with source crypto and XNU\_OWNER\_ROOT\_TRUST=1. The root must meet the existing verified read-only provider and device binding checks.

### Procedure {#storage-procedure}

- Use the pinned 24B156 inputs and existing public anchor. Run the local signed-window replay and stage the F43 profile with scripts/build-iphone-linux.py --trust-media PUBLIC\_ANCHOR --audit-crypto source.
- Check BIND, POLICY, AUTH and ACCEPT together, then verify the selected SystemOS device, read-only union and dyld flags in the same boot.

### Development findings {#storage-findings}

- The paired lab reserves one GFIRST record independently of the 194 retained queue, result and pixel records. No changes to UFS transfers or the Data layout.
- The shared boot trace reserves space for SSHIMAGE in the existing owner-service quota.
- The shared media archive handles USB brightness requests in the presentation lock. Neither UFS transfers nor Data layout change.
- F46bi reopened Data at XID 4871. The combined media archive now skips the RGB count for dropped display records. Storage I/O and Data bounds are unchanged.
- F46ap allows the normal finite link and renewal budget with missing DBGC signature only on the verified first B attempt with matching watchdog state. Retained writes and CRC reset remain disabled in that case.
- ECM boot diagnostics can start on the validated B pilot even if retained pmsg cannot be appended. F46an and F46ao retained the earlier link and watchdog conditions.
- The ECM data query replays the latest VST and RAMVAR counters without issuing UFS I/O.
- The USB transport host test under RothkoRamMedia/Test is independent of persistent storage and does not access a phone.
- Optional settings comparison uses the pinned APFS reader and checks the selected Data checkpoint and volume UUID. No settings bytes or fingerprints enter source control.
- The Android A metadata verifier limits reads to the provisioning marker and Data extent. Synthetic APFS descriptor rings exercise wraparound, foreign UUIDs, corruption and short reads.
- Fixed sdc93 APFS at \[17409,19457\) MiB with a separate 4 KiB provisioning record at 17408 MiB.
- Build the network sibling with BSD types and keep the UFS engine on its existing ABI. Opt-in 2 GiB APFS varstore inside sdc93. Provision only a zero extent, verify each seed page then publish a marker. Bounds checked FUA writes, no raw LU or unmap. Host CDB tests cover all 524288 start blocks.
- Check both connected lane counts, host and peer gear limits before G4 Rate A x2. Host tests cover promotion, single-lane retention and stale readback.
- Test the 1024 MiB sparse container through its final block. Keep on-device UFS providers read-only.
- Allow completed SystemOS read milestones to cover the early launchd logging wait on the 512 MiB compositor. Initial 60 s after cache part 81 only.
- Use F45t demand allocation for 512 MiB RAM Data. Host tests cover seed, holes, failed allocation before copy and final block. Compare VARPAGES with NOSPACE and SpringBoard startup.
- Sample ENOSPC syscall returns by PID, code and time. Do not log paths or parameters.
- Compare 192 MiB volatile Data without the optional 64 MiB small-read cache to F46z and F46aa.
- Generate APFS capacity and volatile media size from one value. Compare 256 MiB with 128 MiB after F46z ENOSPC.
- Optional 64 MiB four-way SystemOS cache for 1 to 4 blocks below VerifiedPair. No speculative reads or digest exemptions. Fall back to physical reads if allocation fails.
- Media registry samples SMPCORE counters for every requested CPU, retaining CPUS timer mask.
- --lab-g3 verifies single-lane G1 Rate A and local and peer limits. Require PMC success and readback of all eight attributes before any faster read.
- ACM test starts after the same verified media probes and sends only progress. No change to link settings or media authentication.
- Android reports G4 Rate B x2. Sample PA\_MAXRXHSGEAR on both ends after unchanged G1 Rate A verification before considering faster reads.
- The optional DRAM description does not modify the RAM Data layout, block mappings or UFS DMA policy.
- F46s logs MAIR\_EL1 alongside VMABI only on the first cache header. No UFS transfer or verification changes.
- F46p raw trace shows UTP timeout before SystemOS 0x487d9 and OS 0x154c9 read failures. F46q rechecks the same slot after deadline without resubmission, then applies the original response and verification checks.
- After F46p, the pmsg writer reserves separate counts for 42 ACTIVE and 21 FTSCAN records. No change to storage I/O.
- F46p reduces dense call logging to 512 in extended windows to preserve pmsg capacity. No storage format changes.
- F46o gives FTHEAD and FTGRID a separate 40-record budget in the media trace. No storage path changes.
- F46n changes the optional HID poller built alongside RothkoRamMedia. No storage command, mount or on-disk format changes.
- Existing media snapshot reads the same aligned secondary phase and affinity words.
- Guarded optional FT3683 start in the service snapshot, no change to media transfers.
- F46h ACCEPT and 81/81 positive shared cache reads. One lsd to 300 seconds and 221 app hashes.
- SPI6 probe is independent of the HS-G1 transfer path. No persistent input state.
- One lsd instance to 300 seconds, 708105 calls, 221 distinct app hashes. No LSEXIT or LSHIWAT.
- F46g keeps the same read-only media, cache and RAM Data configuration.
- F46f lsd 696214 calls, 221 distinct app hashes, no high water or exit in 300 seconds.
- F46f trace and display changes leave F46d VAR2 and cache settings intact.
- F46e2 lsd 692698 calls and 221 distinct app hashes. No LSEXIT or LSHIWAT through 300 seconds. csstore 9 found, 4 noleaf, 8 errors.
- F46e2 retains 16 MiB transport cache and 128 MiB VAR2 with the F46d 197-directory gate.
- F46d one lsd, 697836 calls, 221 distinct app hashes, no skipped probes. csstore found 7, noleaf 4, errors 8. No LSHIWAT or LSEXIT.
- F46c RAMVAR 8/0/197 but state client refused open. Same VAR2 mismatch as F46b. lsd 92613 calls at 110 seconds.
- The VAR2 parser requires all 197 directories. State-only AKS opens only on RAMVAR 8/0/197.
- F46c keeps the F46b HS-G1 cache, Data and trust policy. RAMDIR2 now decodes the numeric suffix.
- RAMDIR2 197/14580/128, RAMVAR 8/0/197, 213866 cache hits at 229376 requests. lsd PID 110 to 105 s, 221955 calls, no LSEXIT or LSHIWAT.
- F46b volatile APFS 128 MiB and 16 MiB raw read cache. All 188 seed subdirectories plus nine runtime directories encoded. Persistent media remains read-only.
- F46a ACCEPT and 81/81 parts read. RAMVAR 8/0/32. One lsd PID sampled to 85 s with 131325 calls and no LSHIWAT or LSEXIT. lsd-dir and csstore still have ENOENT.
- Incremental staging refreshes the RAM Data seed and HS-G1 driver while preserving the existing on-device policy.
- F45t stopped after host tests without flashing. F46a restored F45s eager RAM Data with unchanged HS-G1, owner trust and media.
- F45t keeps 8192 logical blocks in volatile Data and allocates memory for nonzero seed pages and writes. Empty pages read as zero. No UFS writes.
- F45s returned to 384 MiB with RAMVAR 8/0/32. Available memory at two high-water selections fell 2187 and 4221 pages below the pressure threshold.
- F45s retains the RAM volume and F45p transport settings.
- F45r keeps the same volatile Data and media boundaries.
- F45q preserves the 32-directory RAM layout and read-only media path.
- F45p 298988 raw hits at 327680 requests. SystemOS busy time fell from 22.197 s to 13.208 s over requests 65536 to 131072. HS-G1 104.83 MiB/s and 81/81.
- F45p adds 256 volatile raw index slots after the media probes. Every page and data block still goes through VerifiedPair. No verification result is cached.
- F45o SystemOS busy time rose 22.197 s over 29.242 s between 65536 and 131072 requests. Five csstore and two db/lsd group ENOENT results by sample 77.
- F45o samples cumulative SystemOS busy time at later request counts without changing reads or verification.
- F45n RAMVAR 8/0/32 confirmed the additional db/lsd directory on the volatile volume. No observed namei result for groups 18-20 through sample 85.
- F45n adds only db/lsd \(501:501, 0755\) to the fixed startup export, for 32 RAM directories including the original nine additions.
- F45m RAMVAR 8/0/31. The 24B156 first-boot seed contains mobile-owned db/lsd, missing from the RAM layout. System CoreServices contains a 999884-byte com.apple.launchservices.lsd.csdb.
- F45m keeps the existing in-memory var layout and owner media.
- F45l HS-G1 104.85 MiB/s, ACCEPT, disk5s1, 81/81, SYS64K and RAMVAR 8/0/31.
- F45l preserves the 31 startup directories and user data boundary.
- F45k2 HS-G1 104.90 MiB/s. ACCEPT, disk5s1, 81/81, SYS64K, RAMVAR 8/0/31.
- F45k HS-G1 104.95 MiB/s. ACCEPT, disk2s1, 81/81, SYS64K, RAMVAR 8/0/31.
- F45k keeps failure history and fixed startup directories unchanged.
- F45j HS-G1 104.83 MiB/s. ACCEPT, disk3s1, 81/81, SYS64K, RAMVAR 8/0/31. Five recorded failed namei calls per lsd under /usr and /Library.
- F45j classifies failed lookups after namei retries and distinguishes the writable var prefixes without logging path strings.
- F45i2 HS-G1 104.85 MiB/s. ACCEPT, disk5s1, 81/81, SYS64K and RAMVAR 8/0/31.
- F45i2 trace replay covers cache pairs and terminal errors.
- F45i HS-G1 104.80 MiB/s. ACCEPT, disk5s1, 81/81, SYS64K and RAMVAR 8/0/31.
- F45i host replay includes cache coverage, pairs and errors.
- F45h HS-G1 104.86 MiB/s. ACCEPT, disk5s1, 81/81, SYS64K and RAMVAR 8/0/31.
- F45h retained cache and error markers in 335633-byte host replay.
- F45g HS-G1 104.81 MiB/s. ACCEPT, disk3s1, 81/81, SYS64K and RAMVAR 8/0/31.
- F45g extended trace replay retains all cache coverage and error markers.
- F45g host trace retains cache and reset milestones.
- F45f HS-G1 104.75 MiB/s. ACCEPT, disk3s1, 81/81, SYS64K and RAMVAR 8/0/31.
- F45f host replay retains reset and storage milestones.
- F45e HS-G1 104.86 MiB/s. ACCEPT, disk5s1, 81/81, SYS64K and RAMVAR 8/0/31.
- F45e trace replay retained storage and reset checks.
- F45d HS-G1 104.85 MiB/s. ACCEPT, disk1s1, 81/81, SYS64K and RAMVAR 8/0/31.
- The expanded trace fixture passed cache and reset checks.
- F45c control HS-G1 104.79 MiB/s. ACCEPT, disk1s1, 81/81, SYS64K, RAMVAR 8/0/31.
- F45c HS-G1 104.80 MiB/s. ACCEPT, disk1s1, 81/81, SYS64K, RAMVAR 8/0/31.
- F45c host fixture retained cache milestones and reset checks.
- F45b HS-G1 104.85 MiB/s. ACCEPT, SystemOS /dev/disk3s1, 81/81, SYS64K and RAMVAR 8/0/31.
- Trace fixture retained its progress and reset tests alongside the new discovery records.
- F45a HS-G1 104.76 MiB/s. Owner ACCEPT, SystemOS /dev/disk3s1, 81/81, SYS64K and RAMVAR 8/0/31.
- Synthetic F45a trace includes stack error and record saturation while retaining cache and CRC checks.
- F44z HS-G1 104.80 MiB/s. ACCEPT, SystemOS /dev/disk3s1, 81/81, SYS64K and RAMVAR 8/0/31.
- Trace replay retained the progress reload cap and CRC trailer checks with refresh observations enabled.
- F44y HS-G1 104.78 MiB/s. ACCEPT, SystemOS /dev/disk1s1, 81/81 and SYS64K. RAMVAR 8/0/31.
- The simulated watchdog and pmsg tests covered stalled calls, retry ceiling and invalid hardware length. No policy change.
- F44x HS-G1 104.88 MiB/s. ACCEPT, SystemOS /dev/disk3s1, 81/81 and SYS64K. RAMVAR 8/0/31.
- AppleKeyStoreState opens only once volatile RAMVAR reports 8/0/31. Host test rejects all tested unsupported selectors. No change to root policy.
- F44w HS-G1 104.98 MiB/s. ACCEPT, SystemOS /dev/disk5s1, 81/81 and SYS64K.
- F44w preserves the signed RAM Data layout and reuses the F44v strict kernel.
- HS-G1 104.92 MiB/s. ACCEPT, SystemOS /dev/disk1s1, 81/81 positive reads and SYS64K.
- BootTrace fixture retained the cache, reset CRC and error checks after adding independently budgeted graphics records.
- F44u HS-G1 104.95 MiB/s. ACCEPT, SystemOS /dev/disk5s1, 81/81 positive reads and SYS64K.
- BootTrace host replay with the new client samples retained cache and failure markers and validated the reset CRC.
- HS-G1 104.92 MiB/s, 81/81 positive reads, SYS64K.
- The synthetic trace and both staging checks still pass. No change to the UFS path or reset.
- HS-G1 104.92 MiB/s, 81/81 positive reads, SYS64K.
- Timed and frozen trace test still passes. Controller logic runs after UFS qualification.
- HS-G1 104.92 MiB/s, 81/81 positive reads, SYS64K. Installed trust policy unchanged.
- The retained trace regression and both staging tests pass. The installed policy, reset logic and UFS settings are unchanged.
- HS-G1 104.91 MiB/s, 81/81 cache parts, SYS64K. Early display probe did not prevent SystemOS reads.
- Early display check runs only with valid media layout. Synthetic trace and both staging checks passed.
- 81 cache parts, SYS64K and 104.99 MiB/s on HS-G1.
- Sampling still runs through the existing service callback. No UFS register, speed or policy changes.
- HS-G1 104.89 MiB/s, 81 positive cache part reads and SYS64K.
- Panel code is opt-in and uses the sampling callback. Media staging and trace regression passed.
- F44n HS-G1 104.86 MiB/s. All 81 parts, SYS64K and owner ACCEPT. No change to the installed policy.
- Source-backed media with the service scan built on Linux. HS-G1 and policy untouched.
- Timed and fixed UFS log retention still pass the synthetic test.
- The existing seed and OS job catalog remain local. Inspection only reports activation flags and service counts.
- Host replay exercises the staged UFS trace with the fixed cutoff, timed sampling and the original no-reset configuration.
- Retained first 356628-byte trace with valid CRC and no suffix. Slot countdown observed from five to zero, Android A marked successful. HS-G1 104.88 MiB/s.
- Reset simulation still requires the gated slot reader and an intact checksum on retry.
- The first sample observed B remaining 5. A subsequently successful, B priority and tries both zero. HS-G1 104.95 MiB/s.
- F44k host replay verified the CRC before 430 trailing bytes. The pilot freezes forced and rolling writers before CRC readback.
- HS-G1 measured 104.87 MiB/s. The pilot observed A/B priorities 6/7 via one READ\(10\) at LBA 8. Android A recovered with B remaining zero.
- The pilot reads one 4 KiB sector at LBA 8 through READ\(10\) only after GPT header, entries and exact misc location checks. Only CRC-checked slot fields are inspected.
- The F44j trace regression checks the terminal events independently of positive cache reads. HS-G1 and the owner policy are unchanged.
- HorizonSetup and snapshottool activation errors match absent paths on the unmounted local 24B156 OS image.
- The F44i handoff preserves all RAM directory metadata and existing verified storage inputs.
- RAMVAR 8/0/31, 81/81, successful region map and SYS32K in the same F44h boot. HorizonSetup and snapshottool were absent from the local OS scan.
- Host tests cover service snapshot fields and shared watchdog limits without altering the verified UFS transport.
- F44g maintained RAMVAR 8/0/31, 81/81 numbered reads, successful shared mapping and SYS32K.
- The local var\_input.py --inspect --spawns report matches a synthetic logd identifier in the 733-entry catalog and leaves an unknown identifier unresolved.
- Cache header servicing remains bounded. Only a positive PID 1 event result can request one of three additional reloads within 45 seconds of the final header.
- One boot reached RAMVAR 8/0/31, 81/81 numbered reads, 82 successful registrations, REGION 83/105/0 and SYS32K.
- The F44e RAM volume and read-only UFS providers are unchanged for the F44f timing comparison.
- F44e mounted separate writable RAM-backed APFS at /private/var after the union check. VARVOL 0/15/1, VARMNT 0, first RAM write and RAMVAR 8/0/31 including the local directory record file.
- Mock descriptors confirmed that OS, SystemOS and AppOS reject writes. Volatile Data rejects short buffers, block overflows and out-of-range requests, and round-trips the last block.
- A separate 32 MiB provider accepts RAM writes only. Mount requires one matching APFS volume from this provider, a verified block node and a writable mount with nosuid and nodev.
- F44d resolved /private/var, /dev/md0 and recordStore.data successfully. The mount stage still returned ENOENT.
- The simulated F44d writer reports separate mountpoint, device and source lookup errors and retains the RAMVAR stage.
- VARPATH separately reports mountpoint, md0 identity and source-file lookup errors before the APFS mount.
- F44c registered md0. Mount returned ENOENT at stage 4 with no directories created. The shared region was mapped after all 81 positive cache reads.
- F44c uses a fresh 32 MiB APFS image for md0 with no UFS write path. Verify the backing range and writable mount before populating directories.
- F44b reached SYS08K. All 81 numbered parts had positive reads. 82 signature registrations returned zero. Shared region mapping succeeded with 83 files and 105 mappings.
- The build checks the exact device patch tail before staging the selected media.
- SystemOS reports cumulative blocks and transfer time every 256 successful requests, including verification and copy-out.
- F44 read headers from the main cache and numbered parts 01 through 17. SYS02K was reached during fcntl \#117. No SYS04K or shared region result.
- The offline F44 cache decoder counts distinct positive reads for the 81 expected numbered parts, separately from region mapping results.
- F44 adds SYS08K and SYS32K plus numeric PID 1 cache pread results. Policy and device binding are unchanged.
- F43b \(b441caf\) loaded 32241 policy blocks over HS-G1 at 104.89 MiB/s. Apple EAUTH \(80\) was recorded. The owner-verified root was accepted with owner\_authorized=1.
- The observed SystemOS node was /dev/disk5s1. Device numbers can change between boots. SYS02K counts 2048 successful SystemOS read requests, independent of transfer length.
- RothkoRamMedia/Ufs owns the read-only engine, IOBlockStorageDevice provider and runtime. The build stages fixed sources with a generated feature header and an external public anchor. F42 and F43 use the page index and asynchronous registration without the F40/F41 sleeps.
- F28 reached GPTOK after device reset. F30 mounted the OS root. The F34 diagnostic continuation after EAUTH does not qualify as trusted root acceptance.
- F42 reached AUTH with trust disabled and released the full policy table before service registration. F43b retained the page index and verified block reads.
- The local 24B156 first-var.tar.gz seed has 189 directories, 56 files and one symbolic link. It includes the launchd database and log directories.

### Completion criteria {#storage-completion}

- Establish a verified read-only path and identify the matching root volume.

### Current limits {#storage-limits}

- Persistent 2 GiB Data is verified on the reserved lab extent. A recurring LBA 1 transport error remains.

### Next action {#storage-next_action}

- Characterize LBA 1 error 0x60102 and correlate future storage failures with page-ins.

### Evidence {#storage-evidence}

- `device`: [K70U-F46cg/boot.lab.bin. 13 valid checkpoints at xid 9531. Four plists parsed and five matching fingerprints on independent reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 9321 --diting DITING --validate-plists</code>. Revision: `bd7fcf4ff1796cd44db472338bd148be17ef5773`.
- `device`: [K70U-F46cg/boot.lab.bin. 13 checkpoints at xid 9321, four settings parsed, five stable fingerprints on independent reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 9163 --diting DITING --validate-plists</code>. Revision: `bd7fcf4ff1796cd44db472338bd148be17ef5773`.
- `device`: [K70U-F46cf/boot.lab.bin. 13 valid checkpoints at xid 9163, four settings parsed, five fingerprints stable on reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 8955 --diting DITING --validate-plists</code>. Revision: `6f4a4064b26fd527616f0b32abe1dc3fe66eae1f`.
- `device`: [K70U-F46cf/boot.lab.bin. 13 valid checkpoints at xid 8955. Four settings parsed. Five fingerprints stable on independent reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 8696 --diting DITING --validate-plists</code>. Revision: `6f4a4064b26fd527616f0b32abe1dc3fe66eae1f`.
- `device`: [K70U-F46ce/boot.lab.bin. Second start of same image, 13 checkpoints at xid 8696. Four settings dictionaries parsed, five fingerprints stable on reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 8507 --diting DITING --validate-plists</code>. Revision: `9d34d5d2725b1ebf8154788e0e2f5fd61435973d`.
- `device`: [K70U-F46ce/boot.lab.bin. 13 checkpoints at xid 8507. Four settings dictionaries parsed, five fingerprints stable on reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 8265 --diting DITING --validate-plists</code>. Revision: `9d34d5d2725b1ebf8154788e0e2f5fd61435973d`.
- `device`: [K70U-F46cb/boot.lab.bin. 13 checkpoints at xid 7888. Four settings dictionaries parsed. Five stable fingerprints on reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 7687 --diting DITING --validate-plists</code>. Revision: `d172d55c9fe3dc032e5b7a5c3d15216a0700cd9e`.
- `device`: [K70U-F46ca/boot.lab.bin. 13 checkpoints at xid 7687. Four settings dictionaries parsed. Five stable fingerprints on reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 7553 --diting DITING --validate-plists</code>. Revision: `e699f6755536fa07e19c7e4cdc118f3c42042602`.
- `device`: [K70U-F46bz/boot.lab.bin. 13 checkpoints at xid 7553, four settings dictionaries parsed. Global preferences changed. Five fingerprints stable on independent reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 7264 --diting DITING --validate-plists</code>. Revision: `062348a3538deb197d404e6de17c5231b780daeb`.
- `device`: [K70U-F46by/boot.lab.bin. 13 checkpoints at xid 7264, four settings dictionaries parsed. Global preferences changed. Five fingerprints stable on post-boot reread.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 7055 --diting DITING --validate-plists</code>. Revision: `d7d576f55c3ee5579519cdb7713f06497944c749`.
- `device`: [K70U-F46bx/boot.lab.bin. Data reopened at xid 7055, 13 checkpoints and four valid plists. Global and SpringBoard preferences changed. All five stable on second read.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 6936 --diting DITING --validate-plists</code>. Revision: `fc24a5ee13fe7b7424f74fc69bfb38ca2c775df3`.
- `device`: [K70U-F46bw/boot.lab.bin. 13 valid checkpoints, xid 6936. Four parsed preferences. Only global preferences changed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 6784 --diting DITING --validate-plists</code>. Revision: `10f1e41de62337e82c80159b74783f02876d86e1`.
- `device`: [K70U-F46bq/boot.lab.bin second trial. Data root persisted as 0:0 mode 0755, 12 valid checkpoints, xid 6260.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 5906</code>. Revision: `df5c7f6454f3da77b9d0a57bfc82d19e2650c90a`.
- `device`: [K70U-F46bn/boot.lab.bin. Data reopened, 13 checkpoints, latest xid 5760. The early LBA 1 error recurred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 5552</code>. Revision: `393710b99a4a34cae7347b7010fa070de511ff75`.
- `device`: [K70U-F46bl/boot.lab.bin. Four union mounts and image activation passed. All twelve service exits had codesigning reason 4, launch constraint violation. Five USB resets, no login.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e94c9f63b32d861b19d5a99e14afafd96e433a23`.
- `device`: [K70U-F46bh/boot.lab.bin. Data reopened, 13 valid checkpoints and newest XID 4870. No NOSPACE. One LBA 1 UFSERR.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `087f70eb9bca3ba30ec3f83c073e6a3c24d500fa`.
- `device`: [K70U-F46bf/boot.lab.bin. 13 valid checkpoints, xid 4249 to 4394, all four preferences parsed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `d06e71057fceefa63e38ce4d43ee4471be94f28b`.
- `device`: [K70U-F46bd/boot.lab.bin. 13 checkpoints, xid 3856 to 4046. Global preferences changed, all four plists parse.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `029647468b31da4752f01c0f366c81ab1e1c3bd4`.
- `device`: [K70U-F46bc/boot.lab.bin. Android A in 560 s, xid 3815 to 3856. Five matching baseline files.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `a8dff7ef274a1938e58b25ec129ea0643d276cda`.
- `device`: [K70U-F46ba/boot.lab.bin. Android A in 560 s, 13 checkpoints, xid 3694 to 3757, five matching baseline files.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `ce6a50891a54d4d9781627239649d9f4eb70aa51`.
- `device`: [K70U-F46az/boot.lab.bin. Android A readback verified 13 checkpoints, xid 3624 to 3694 and five matching settings objects.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `bc6acf411bfeaf4a81caf3af04e58050f9a6f094`.
- `device`: [K70U-F46ay/boot.lab.bin. Data transaction advanced to 3624 and five baseline objects and contents matched.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `4ecd871e257bcf7191e867e9e5db3bd17c84e95a`.
- `device`: [K70U-F46ax/boot.lab.bin. Data reopened and committed transaction 3548 without NOSPACE.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `9c0e6e8fb61b505bd33e75673a3e11bc47119784`.
- `device`: [K70U-F46aw/boot.lab.bin. Data reopened and mounted. No NOSPACE, newest transaction 3427, 13 valid checkpoints.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `2d0676d409e5fc9534148e9f112c33f840eedf51`.
- `device`: [K70U-F46av/boot.lab.bin. Data reopened and mounted, no NOSPACE. Android A confirmed 13 valid checkpoints and transaction 3271.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `7024128e377dc6f2fe7ba01a3aef9abd109e3c31`.
- `device`: [K70U-F46au/boot.lab.bin. Data reopened at xid 3076. No NOSPACE. Single recovered LBA 1 retry. Policy read 691.91 MiB/s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `64f9b93275867cff49ca3fde5e6420bb9255323a`.
- `device`: [K70U-F46at/boot.lab.bin. Reopened Data reached xid 2963. Policy read 691.94 MiB/s. One recovered GPT retry.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ee481c0cba5114894ea08756c5b26aca33e8d144`.
- `device`: [K70U-F46as/boot.lab.bin. Reopened at stage 8. Data xid increased from 2566 to 2814. No observed NOSPACE.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `e384ee631a5d1ab91e820a4f15bb05696e1f1f93`.
- `device`: [K70U-F46ar/boot.lab.bin. 692.31 MiB/s. Reopened Data checkpoint 2566. Only the recovered LBA 1 UNIT ATTENTION. No NOSPACE.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `980d42e261c1776dbee7813ae260d706eafcd57f`.
- `device`: [K70U-F46aq/boot.lab.bin. First UFSERR is a recovered raw GPT LBA 1 UNIT ATTENTION. Reopened Data advanced to xid 2440.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `794de6d7f9bf82caa805459bbd5b8fd5a8aa08de`.
- `device`: [K70U-F46ap/boot.lab.bin. Data reopened. Checkpoint 2250. Four unchanged files and one updated readable preferences dictionary.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `1c91a264faad35ff9995053da07bae5cd308413d`.
- `device`: [K70U-F46ao/boot.lab.bin. Data reopened at stage 8, checkpoint 1960. Five baseline files unchanged.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `4a16ba319543543a6cd2e049c508eab64c4a74f1`.
- `device`: [K70U-F46an/boot.lab.bin. VST=2, mounted with 197 directories, no NOSPACE. Xid 1857. Updated global preferences still parse. Four other sampled records unchanged.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ec4ccd0b061763b0c0bdb5aceb8337b2d0afc912`.
- `device`: [K70U-F46am/boot.lab.bin. Compared Android A snapshots across B boots. Valid Data checkpoint advanced from 1497 to 1599. Four preference files and the local DarwinDirectory database retained identity, creation time and bytes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `80336adc21c9aa07c87877da6cbf5f9b9db7c63a`.
- `device`: [K70U-F46al/boot.lab.bin. Reopened the provisioned 2 GiB Data with VST=2, mount success and 197 directories. Xid advanced to 1497. Setup still sampled at 297 s. CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 1295 and window_summary.py PMSG</code>. Revision: `ccddbef8e19cf83d7e9c72ddc39f664bfe9c838d`.
- `device`: [K70U-F46al/boot.lab.bin. Reboot without flashing. Validated 13 checkpoints, newest xid advanced to 1295. No pmsg to verify mount status.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_varstore.py --after 1176</code>. Revision: `ccddbef8e19cf83d7e9c72ddc39f664bfe9c838d`.
- `device`: [K70U-F46al/boot.lab.bin. Provisioned sdc93 Data only within the reserved extent. Mounted 2 GiB with 197 directories. Post-reset checks found 13 valid NXSB checkpoints through xid 1176.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ccddbef8e19cf83d7e9c72ddc39f664bfe9c838d`.
- `device`: [K70U-F46ak/boot.lab.bin. G4 x2 policy read 690.23 MiB/s. Peak 235343 of 262144 sparse blocks. No NOSPACE. One early GPT LBA 1 status 0x60102.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `00a6b38589540ea9aadfead37e74548db7af4a08`.
- `device`: [K70U-F46aj/boot.lab.bin. G4 Rate A x2, 691.51 MiB/s policy read. Peak 929.60 MiB of sparse backing. No ENOSPC observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46aj/boot.lab.bin. G4 Rate A x2 verified after G3. CRX CTX LRX LTX all 2. Policy 689.56 MiB/s. 81 parts over 54.457638 s. No ENOSPC observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46ai/boot.lab.bin. 1024 MiB sparse volatile Data mounted with 197 directories. No NOSPACE observed. G3 x1 policy read 329.42 MiB/s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `cba9717d4c57e981eb89fb345b1772bbfaa96839`.
- `device`: [K70U-F46ag/boot.lab.bin. 512 MiB sparse Data confirmed. 64 resident blocks throughout seconds 2 to 22. No ENOSPC or BIOERR.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c6764300c58d3ae5b888b87e472d728b1673dc05`.
- `device`: [K70U-F46af/boot.lab.bin. First ENOSPC from logd\_helper at window +20.405560 s on 128 MiB Data. At least 32768 errors across multiple processes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6c35d4a4de6bc55b482a0bacd921bf0fd01be210`.
- `device`: [K70U-F46ae/boot.lab.bin. 128 MiB volatile Data. G3 x1 at 330.66 MiB/s policy read. 81 parts over 62.154885 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `124b2889e554d735e5b77f3ad04440a2c500dcd6`.
- `device`: [K70U-F46ad/boot.lab.bin. RAMDIR2 192 MiB. Last SYSIO 147456 requests, 1576877 blocks and 42.342101 s cumulative busy time.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6e2c4cd18c08878be2934b239678cf1988bd130a`.
- `device`: [K70U-F46ac/boot.lab.bin. 192 MiB volatile Data confirmed. Last live SYSIO 147456. No VRERR or BIOERR.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `fbbfaa2b7f8767e733f62ea70b5577accd45d276`.
- `device`: [K70U-F46aa/boot.lab.bin. RAMDIR2 confirmed 256 MiB volatile Data and 197 directories. Last SYSIO 163840 requests.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c85e9382258dd19f7b0c95f4c094873666ae19bd`.
- `device`: [K70U-F46z/boot.lab.bin. 128 MiB volatile Data. ENOSPC before repeated SpringBoard traps. G3 326.36 MiB/s, 39135 hits in 679936 small reads.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `14fdff9c1d57d59d88797e56d40bcd83990af3d5`.
- `device`: [K70U-F46x/boot.lab.bin. G3 Rate A x1, 326.98 MiB/s policy. Cache headers 1 to 81 in 62.497481 s. No VRERR or BIOERR.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `280d779b7531ecabf11ca07488757f4f7b2afeb4`.
- `device`: [K70U-F46w/boot.lab.bin. G3 Rate A x1, 328.44 MiB/s policy. Cache headers 1 to 81 in 62.244930 s, 36.6 percent less than F46t.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c556158d5997ef60fd47574beb9d242365a78639`.
- `device`: [K70U-F46v/boot.lab.bin. VROK and both media probes completed on G1 x1 before ACM attach.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6f1a0505256cf6561ca64731ba4bd8d2f646422e`.
- `device`: [K70U-F46u/boot.lab.bin. G1 x1. Local and peer maximum HS gears both 5. Verified media probes passed, 104.86 MiB/s policy read.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `3b6841cddfbb9e67134521376e1793396495aaea`.
- `device`: [K70U-F46t/boot.lab.bin. Same early GPT retry. No UTP deadline, VRERR or BIOERR. Cache headers 1 to 81 in 98.107397 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `18cfa4f40b03b3d8c1d88a7614c0f831fc6e50f8`.
- `device`: [K70U-F46s/boot.lab.bin. Initial GPT unit attention recovered. No UTPEND, VRERR, BIOERR or VMERR. 81/81 cache parts.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `85b869b8670bd922fca6366dc0d20d9061f984aa`.
- `device`: [K70U-F46r/boot.lab.bin. Recovered initial GPT unit attention. 245760 successful SystemOS requests, no UTP deadline, VRERR, BIOERR or VMERR.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `305d7b86d6218ed7d5bbff1553a3d5562d173e2d`.
- `device`: [K70U-F46q/boot.lab.bin. GPT unit attention recovered. 409600 successful SystemOS requests. No UTP timeout, verified read or copy-out errors. The deadline recheck was not exercised on device.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `170b8fe8e2c861ff42f307508c3ab604d27d3998`.
- `device`: [K70U-F46p/boot.lab.bin. ACCEPT, /dev/disk5s1 and RAMVAR 8/0/197, 81/81 cache parts. Later page-in failures need attribution.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50261b3d0fb08f37c1b27cfb2a294d44de1733e1`.
- `device`: [K70U-F46o/boot.lab.bin, second run. ACCEPT, /dev/disk5s1, RAMVAR 8/0/197, 81/81 cache parts.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46o/boot.lab.bin. ACCEPT, /dev/disk2s1 and RAMVAR 8/0/197. All 81 cache parts read.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46n/boot.lab.bin. ACCEPT, /dev/disk1s1 and RAMVAR 8/0/197. All 81 cache parts read.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5c5a3f69e4b510451de7bb8cec8f06d7094cd41e`.
- `host`: [131 patches applied. Host handoff and trace tests passed. Secondary execution not yet verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `ea0193d1d465975408bb4cbdbe0db929357a5e72`.
- `host`: [130 patches applied. Host trace, display, SPI6 power and handoff tests passed. Phone verification pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `device`: [K70U-F46h/boot.lab.bin. The owner observed iOS UI on the physical panel. No interaction yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a04eb88e7041606ad87bb318b23c513034c3634a`.
- `host`: [SPI6 FIFO read packets and synthetic regulator state checks passed. Trace and handoff tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>zig c++ -std=c++17 -Wall -Werror kits/rothko/test_focal_spi.cpp -o TEST &amp;&amp; TEST</code>. Revision: `4bc19e5bc46433a2eebd6bcd512b133573450648`.
- `device`: [K70U-F46g/boot.lab.bin. Repeated hardware triggers from backboardd. Possible home indicator observed. Touch and full panel presentation still unverified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `300bd607557e13685d876b0adbe3a8a5f72eb835`.
- `host`: [129 patches applied to the pinned 24B156 tree. Host trace test decodes APPFAULT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `300bd607557e13685d876b0adbe3a8a5f72eb835`.
- `device`: [K70U-F46f/boot.lab.bin. backboardd SIGBUS after first selector 4, before validation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e9c09ead9376fa5d6b8f408170f166a8348f00f1`.
- `host`: [24B156 host test of admission, request reuse, multiple slots and rejection. Synthetic trace checks cover MQUEUE and MREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig c++</code>. Revision: `e9c09ead9376fa5d6b8f408170f166a8348f00f1`.
- `device`: [K70U-F46e2/boot.lab.bin. First three accepted BGRA requests and SpringBoard main loop. No display commit yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `host`: [128 patches applied to the pinned 24B156 tree. Host trace checks through 300 seconds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `device`: [K70U-F46d/boot.lab.bin. SpringBoard progressed beyond the LaunchServices synchronous receive between 192 and 197 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `device`: [K70U-F46c/boot.lab.bin. CPU1 step 3, only CPU0 timer advanced.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `host`: [Synthetic RAMVAR, LSAPPS, 210 second watchdog and trace checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [Synthetic timer, SGI and PSCI trace checks passed. CPU1 runtime not yet established.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `device`: [K70U-F46b/boot.lab.bin. 197 directories, 128 MiB Data. Same SpringBoard synchronous receive from 32 to 105 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `host`: [RAM last block, overflow, three read-only providers, cache collisions, failed fills and reset passed. 197-directory metadata round trip and 29216-byte ADT verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `device`: [K70U-F46a/boot.lab.bin. Measured 2496 MiB usable with stock jetsam. lsd survived through 85 s. No compositor frame observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `49507ea3ed5369e1728db25124eddf711d5bc4f3`.
- `host`: [Cached owner-trust native rebuild passed without rerunning bootstrap. F46a first build used for local AppOS packaging.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python3 scripts/build-iphone-linux.py DEPS WORK --incremental --trust-media PUBLIC_ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 85 --boot-frame --mobile-display --cpu-compositor -j 32</code>. Revision: `3c25cdbd18dbaf96d58547794bd5457346dbebd0`.
- `host`: [125 patches applied. RAM Data block tests and synthetic 64-bit EFI map trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `e569690be8e23df7d1ba9feab0a1f592b497eb58`.
- `host`: [Actual seed and storage paths tested for holes, multi-page writes, partial allocation failure, cleanup, last block, overflow, short buffer and read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `985b51fe0ba6b843007eedbbb99b8c9e6232551d`.
- `device`: [K70U-F45s/boot.lab.bin. Confirmed lsd above its 16 MiB active soft limit while the system was below its soft page threshold.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `host`: [Synthetic trace replay passed for limits including signed -1, priority, available pages, high-water selection and pressure thresholds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `host`: [384 and 512 MiB handoffs compared with all other fields identical. Rejected 768 MiB and invalid sizes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 512 --ram-var LAYOUT.json ...</code>. Revision: `2914566ebe0bb4c7b205904b1c0112c469acd106`.
- `host`: [Compared parsed ADTs with the 384 MiB handoff. All other properties identical. Invalid sizes rejected. 28 handoff reads checked.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 768 --ram-var LAYOUT.json ...</code>. Revision: `66d3c8276adcad60b0348fdd76e47acdffa1f7f0`.
- `device`: [K70U-F45p/boot.lab.bin. Lsd reached CSStore garbage collection and two high-water kills under the 384 MiB allocation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `host`: [Compiled the actual fetch path and tested hits, collision, failed fill, reinitialization, bounds, RAM access and three read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `device`: [K70U-F45o/boot.lab.bin. Observed a transient synchronous container lookup before LaunchServices registration.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `host`: [Verified independent sequence numbers, receive filtering, thread identity and stack deduplication for lsd and SpringBoard.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `device`: [K70U-F45n/boot.lab.bin. Volatile lsd directory created. Both lsd and SpringBoard first threads waiting for Mach receive.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `host`: [Trace replay passed including exact RAM completion, namei result classes and path component boundaries. New export compared to the original 22 rows.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `device`: [K70U-F45m/boot.lab.bin. Registration work in progress, no evidence of synchronous reply through sample 92.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `host`: [Trace replay passed at 55, 80 and 110 seconds, including the ten reload cap and new lsd records.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `device`: [K70U-F45l/boot.lab.bin. lsd relaunch loop cleared, LaunchServices synchronous reply pending at cutoff.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `host`: [Compiled actual import branch with distinct throttle, KQ limits and memory cap. Native fallback, copyin failure and trace replay passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `device`: [K70U-F45k/boot.lab.bin. Identical-image repeat reached nine lsd exits from the hard KQ workloop limit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `device`: [K70U-F45k/boot.lab.bin. Earlier exits, no lsd observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `host`: [Host replay verified first sender retention, zero and oversized stack counts and unsigned 32-bit text offsets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `device`: [K70U-F45j/boot.lab.bin. Twelve matching SIGKILL exits in lsd. No external sender identified. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `host`: [Trace replay passed with 64-bit reasons, absent vs PID 0, ring rollover and per-PID isolation. No device claim from replay.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `device`: [K70U-F45i2/boot.lab.bin. The second context skipped the merge. LaunchServices synchronous reply pending at the 80 s cutoff. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `host`: [338030-byte replay passed, including both bypasses, comparator rearm, exact Setup path and receive stack deduplication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `device`: [K70U-F45i/boot.lab.bin. Seven matched gates with two backboardd context IDs. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `host`: [336187-byte trace passed. Five PC positions, rejection of occupied debug state, 64-bit flags and disarm verified in host simulation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `device`: [K70U-F45h/boot.lab.bin. SwapWait succeeded. Six samples with both tested update bits clear. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `host`: [335633-byte host trace, matched wait and cleanup states, ABI, masks, rectangles, format and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `device`: [K70U-F45g/boot.lab.bin. Early backboardd exits before matched render samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335633-byte trace, cache, errors, tail and display samples passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335489-byte trace, two independent update flags, 24B156 ABI, masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `d5ef74b84b1672110eceb7d209162eb6bc50b868`.
- `device`: [K70U-F45f/boot.lab.bin. Only Apple logo observed. Mode properties read, 0xf7 persisted. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `host`: [335404-byte host trace and 24B156 ABI, layer masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `device`: [K70U-F45e/boot.lab.bin. Only Apple logo observed. 0xf7 in five matched samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `host`: [24B156 arm64e 4K, 120 patches applied. 334493-byte host trace including simulated update frame and negative cases passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `device`: [K70U-F45d/boot.lab.bin. Native IOSurface initialization reply confirmed, no first frame. Automatic A. Paused for review.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `host`: [334427 bytes. MSABI actor filter, short and matching reply trace decoding, late method counters and reset windows passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `device`: [K70U-F45c/boot.lab.bin. Reused without flashing. Property present, IOSurfaceRoot opened, no MSWAP or MCOMMIT. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `device`: [K70U-F45c/boot.lab.bin. 80 s complete. Earlier backboardd SIGKILL prevented selector 82 sampling. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `host`: [334373 bytes. Trace, error samples and both progress caps passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `device`: [K70U-F45b/boot.lab.bin. Passed the old polling point and opened IOSurfaceRoot, no compositor commit yet. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `host`: [CPU staging and negative configuration, packed frames, 333950-byte trace and reset tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `device`: [K70U-F45a/boot.lab.bin. QuartzCore waited for IOAcceleratorES. No compositor frame. Automatic return to A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `host`: [120 patches applied. 333830-byte synthetic trace passed including stack limits.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `device`: [K70U-F44z/boot.lab.bin. Active native clients with no observed vsync subscription. No swap. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `host`: [Pinned display and 320256-byte trace fixtures passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `device`: [K70U-F44y/boot.lab.bin. Native type 0 mobile client opened by backboardd. No recorded swap. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `host`: [119 patches applied. 318949-byte fixture, extended progress cap and reset retention passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `device`: [K70U-F44x/boot.lab.bin. Both services matched. Owner observed only the XNU Apple logo. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `host`: [Packed request and state tests passed. 316953-byte trace fixture. Linux media archive and separate AppleKeyStoreState arm64e audit passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python3 drivers/NativeKeyStoreEvents/test_closed_boundary.py</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `device`: [K70U-F44w/boot.lab.bin. Panel identity only. One dual-buffer XNU frame recorded. No compositor frame confirmed. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `host`: [Original 16116-byte ADT expanded to 16284. 16384 accepted in fixture, 16388 rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/check-iphone-adt.py DEPS DTB and fileset_volume.py --f44 --display-node --ram-var LAYOUT --window-mib 384</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `device`: [K70U-F44v/boot.lab.bin. Full 25 s sample. F44u trap not reproduced. Automatic Android A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `host`: [118 patches applied. 315436-byte synthetic trace decoded. Unknown path omitted.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `device`: [K70U-F44u/boot.lab.bin. Retained partial first attempt. Owner saw only the Apple logo. SpringBoard SIGTRAP. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and read-only boot timing inspection</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `host`: [117 patches applied. 315232-byte synthetic trace decoded. Role filter, unknown name, method limit and independent open passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `device`: [K70U-F44t/boot.lab.bin. Owner saw the Apple logo persist. One XNU submission, two verified layers. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and owner observation</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `host`: [Seven firmware paths, 21 refusals, five pulse cases, physical register order, trace and staging passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py, test_stage.py</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `device`: [K70U-F44s/boot.lab.bin. Qualified pair of overlays. START stopped, DSI\_EN did not read back. No drawing. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `host`: [Seven enable paths, 21 refusals, five pulse cases, handoff parity and trace tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `device`: [K70U-F44r/boot.lab.bin. Three identical snapshots, CON=0. No rendering. CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `host`: [116 patches, 28 reads, 21 refusals, 5 pulse states, two staging checks and 313323-byte trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_handoff.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and drivers/RothkoRamMedia/Test/test_handoff.py, test_trace.py, test_stage.py and test_panel.cpp</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `device`: [K70U-F44q/boot.lab.bin. DSIEND 1/1 at 650020 and 650019 ticks. No frame sent. User observed brief flash then black.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `host`: [17 rejected states, 3 pulse outcomes, mirrored pixel and boundary checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `device`: [K70U-F44p/boot.lab.bin. Command mode busy, layer identities and geometry validated. CHECKFB ready=0. Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `host`: [313323-byte synthetic trace passed. Runtime register state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `device`: [K70U-F44o/boot.lab.bin. GOP, SCANOUT and FBMAP passed. PANEL 0/0/0. 367400-byte first trace CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `host`: [12 rejected configurations, three pulse cases and frame bounds passed. Signed 24B156 image verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py, strict_fileset.py</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `device`: [K70U-F44n/boot.lab.bin. Two active UI processes, IOSurfaceRoot match, 367785 bytes retained CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `host`: [Incremental kernel build, local strict fileset and signed boot verification passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/build-iphone-linux.py DEPS OUT --trust-media ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 25 and strict_fileset.py</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `host`: [Synthetic trace 313323 bytes. Replay of 115 patches passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `4067c61a05cd9fe958c8ab8629c843bbfa325e68`.
- `host`: [733 jobs inspected. No dynamic readiness inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `075a08f909b866b7b19c8982733a319fe36054ef`.
- `host`: [313323-byte trace, timed/panic reset, retained CRC and 115-patch replay passed. Runtime process state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ac57b7a6a8d150634760d25c8b8db3003121fa65`.
- `device`: [K70U-F44m/boot.lab.bin. Positive event deliveries, SpringBoard syscall 128, PID 1 fstat64 at 8192, first trace CRC intact, A fallback 295 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `e8efc189e7d65320a5ee4cd21fed2ff01b7ee845`.
- `host`: [313165-byte host replay, mock PSCI request and 115 patches passed. Hardware reset latency pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `e8efc189e7d65320a5ee4cd21fed2ff01b7ee845`.
- `device`: [K70U-F44l/boot.lab.bin. First sample at 8192 retained, CRC OK, zero trailing bytes, Android A fallback 311 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f8a074f8ead8ba4ba60502173c0555a2a58031cc`.
- `host`: [313102-byte synthetic baseline and fast reset simulations passed with forced writer, 430-byte suffix and rolling slot cases.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `f8a074f8ead8ba4ba60502173c0555a2a58031cc`.
- `device`: [K70U-F44k/boot.lab.bin. PID 1 passed the previous abort and reached at least 9217 calls. SpringBoard activation candidate, no display confirmation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `972fe417e12e5b74d7b13330e8038d4c8b2da101`.
- `host`: [Synthetic 313070-byte baseline and isolated fast-reset pilot passed, including corruption and retry simulations. Device retention unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `972fe417e12e5b74d7b13330e8038d4c8b2da101`.
- `host`: [313070-byte synthetic trace and 114-patch replay passed. Signal path not yet tested on device.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ba1e3c29e3f193ce48c6d27bba39524e0e6fa142`.
- `host`: [F44h trace replay. 24 unique candidate matches across 23 distinct paths. No executable or trace exported.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F44g/boot.lab.bin. 13/14 successful PID 1 spawns. Last entry 1367 workq\_kernreturn. No panic, PID 1 exit or service identity captured.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `host`: [Synthetic 186084-byte trace and local catalog lookup passed. No child readiness inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and var_input.py --inspect --spawns PMSG</code>. Revision: `fbedbea158064dd2ce7cde8e20466d63e83a1cac`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches replayed on 24B156 arm64e. Boot timing still needs a device measurement.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [Host replay passed for the actual block transfer method with mocked IOKit dependencies.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_vario.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `6ceb331c4dabba113deaebb8701a7b458c734736`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay passed with Zig cc, 185489 bytes. The simulated TCR does not measure hardware.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py clang++</code>. Revision: `da41677bcb5a0356e21c183a4eee5ed1c59e6050`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `device`: [K70U-F44c/boot.lab.bin. SystemOS disk3s1, RAMVAR 4/2/0, 81/81, REGION 83/105/0. Signal 11 at the same unslid address as F44b.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local 24B156 cache address correlation</code>. Revision: `204bb98b5b36031f7a04cc34be42f3d2e0253e4f`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `device`: [K70U-F44b/boot.lab.bin, 966c370. HS-G1 104.86 MiB/s. ACCEPT, SystemOS disk4s1, DYLD\_FLAGS\_8. CALL \#520 syscall 536 returned 0. FAIL and REASON after \#646.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after Android A recovery</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Host resolver replayed 112 patches for arm64e 24B156 including the last two cache trace patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `device`: [K70U-F44/boot.lab.bin, kernel 83823b3, firmware 966c370. HS-G1 104.84 MiB/s, ACCEPT, SYS\_MOUNT\_OK /dev/disk1s1, DYLD\_FLAGS\_8, PID 1, 17/81 positive numbered reads, fcntl \#129 outstanding.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after boot_b header readback and Android A recovery</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `device`: [K70U-F43b/boot.lab.bin, firmware 966c370. HS-G1 104.89 MiB/s. XNU\_OWNER\_ROOT\_TRUST=1, owner=1, readonly=1, rootdev=mount\_device=selected\_device=0x1000007. ACCEPT, SYS\_MOUNT\_OK: /dev/disk5s1, DYLD\_FLAGS\_8 and SYS02K.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read boot_b identity and pmsg-ramoops-0 after Android A recovery. Decode PID 1 records with python scripts/entry/boot_trace.py PMSG.</code>. Revision: `b441cafa54ce6a9fa8323e0ca12185ef061a75b9`.
- `host`: [Nine profiles staged with the expected feature flags. Incomplete trust inputs rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_stage.py</code>. Revision: `9b009c81644b5ebf4503e2c49729b5a8e42ee5ab`.
- `device`: [K70U-F42/boot.lab.bin firmware 966c370. HS-G1 104.84 MiB/s. VRFREE VROK\!\! SUBMIT OSR001 OSUUID ROOT BIND POLICY AUTH. owner=1 readonly=1 mount\_device=selected\_device=rootdev=0x1000008 apple\_autherr=80 trust=0 owner\_authorized=0. No ACCEPT. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F42 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `dce666e3b205a9b91231d786baeeffa3fcaa3b64`.
- `device`: [K70U-F40/boot.lab.bin firmware 966c370. 480 bytes. G1GOOD VRLOAD VRHEAD VRYLD\! without VRWAKE before publication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F40 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `948162fb1b9c7494488cc2cb1a142d7a6b54ea43`.
- `device`: [K70U-F39/boot.lab.bin firmware 966c370. 1824 bytes. OSPASS SYPASS and NOTIFY OSSYNC OSPUB\! MSTATE OSMAT\! without OSBACK or first upper request.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F39 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `6cb891a5850ba8b3f3e475d7fbaf8096126a98c0`.
- `device`: [K70U-F38/boot.lab.bin firmware 966c370. 1776 bytes. VRREAD at 1201210 us, policy opening 175958 us, OSPASS and SYPASS then SUBMIT. No MSTATE or upper read observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F38 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `e8a54f9c33fd9219dfcc10f548feadb6b26a7639`.
- `device`: [K70U-F37/boot.lab.bin kernel 2801c8d firmware 966c370. 1648 bytes. G1GOOD, VRREAD, VROK\!\!, SUBMIT. 104.92 MiB/s for policy load. No ROOT or AUTH. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F37 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `088debee42c0d1d7a9758611add2260ad0616ac9`.
- `device`: [K70U-F36/boot.lab.bin kernel 243a9e7 firmware 966c370. 272 bytes, reached VRHEAD but no VRHALF or policy decision. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F36 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `434a0b1d6e9e7d39fd62a3a61f937dd2c5c08676`.
- `device`: [K70U-F35/boot.lab.bin on rothko, 966c370. 632 bytes. ROOT and AUTH reported 0x1000006, APFS errno 80, owner\_authorized 0. No ACCEPT or INIT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read boot_b header and decode pmsg-ramoops-0 using scripts/entry/boot_trace.py after Android A fallback</code>. Revision: `e23e540e11f5c575572a29310c0f67a8d2c8f6c5`.
- `device`: [F34 boot.lab.bin handover and 1712-byte device log. OS and SystemOS mounted. Root auth returned 80. The experiment continued to launchd exec and four EL0 faults. No verified root or launchd main loop.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F34 boot_b header, sdc93 geometry and pmsg-ramoops-0 on Android A</code>. Revision: `92e33047fe15f42540e1423cc20448f016c722e4`.
- `device`: [Android A mock service plane only. SystemOS submitted before OS. No partial submissions for six injected failures.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python drivers/NativeMtkUfs/Test/publish-pair.py --android SERIAL zig cc -x c++</code>. Revision: `321dea4b99636cfed5af5cb685c4918f9a06a6a5`.
- `device`: [Android A file replay of 141-10399-248.dmg, 33 block requests and 20 root entries. Restore launchd and dyld read only. No mount.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python drivers/NativeMtkUfs/Test/replay-apfs.py --android SERIAL --directory --boot-files DITING RestoreRamDisk IMAGE zig cc -x c++</code>. Revision: `19ee342267ab4f2ee478cdd32bb1135bc6dd52b2`.
- `device`: [K70U-F26/boot.lab.bin 12 markers in 288 bytes. BASEOK CLASOK LISTEN SUBMIT WHOLER READOK WHOLER APPUUI. The descendant IOMedia UUID matched AppCryptex. Android A booted at 251 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `356faa9d1799e1870215eca70a07c1500f51c7eb`.
- `device`: [K70U-F25/boot.lab.bin observed 23 markers in 464 bytes. STORAG BLOCKD BLOCKR IMEDIA MEDBSD before PLATOK, APFSLD APCONT APVOLM VOLBSD SCHEME between ROOTIN and MDGOOD, then RDWAIT. No ROOTOK or MOUNT\!. Android A booted at 250 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `e99d90ab3f92bce1416a2027bde175364f2ce253`.
- `device`: [K70U-F24/boot.lab.bin MDADD\! MDNXSB RDWAIT. XNU registered a memory device with the expected 16 MiB APFS header. No root mount. Android A returned at 253 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `425700832c9835cdd3ca47f4348a28fa4b7fd085`.
- `host`: [AppCryptex UUID and XID 15 through the block callback. Directory parser rejected block 21 after 19 byte-matched reads. No mount.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python drivers/NativeMtkUfs/Test/replay-apfs.py --directory DITING AppOS IMAGE zig cc -x c++</code>. Revision: `e19e0ef31ce7cc3831ae49d64cedaacb82871830`.
- `host`: [F23-derived arm64e driver built at 374288 bytes. Partial link 73752 bytes, all 202 remaining import names found in standalone XNU. No device driver activation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python3 drivers/NativeMtkUfs/Test/build-object.py TREE STORAGE OUT --test-ld64 LD64</code>. Revision: `22f40b70cfa8d91741c12c35f03ad1ab1aa85705`.
- `host`: [Linux 24B156 arm64e partial link resolved 7 base names. All 202 remaining imports named by standalone XNU and the fileset kernel. No loading or hardware tests.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python3 drivers/NativeMtkUfs/Test/build-object.py TREE STORAGE OUT --test-ld64 LD64</code>. Revision: `65159987a19e4db499b194d92a26b2fe4665f28c`.
- `device`: [K70U-F23/boot.lab.bin pmsg REF=3 XOU=102 IPV=01450000 with HCE=0. RDWAIT without ROOTOK or MOUNT. Android A returned at 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `cbd2572fcf7783af8cfa88bb789f8139fb89b2fb`.
- `device`: [K70U-F22/boot.lab.bin PWR and PHY e2f3000d PDN 0 CAP 55c7051f VER 400 HCE 0 then RDWAIT. No register writes. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `ad14ae795d862b4ccef46222512e9f9b3d8a87c7`.
- `device`: [K70U-F21/boot.lab.bin TOP 07050202 AO 00000000 then RDWAIT. No root or UFS access. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `a530be010bf694746aaf3044a67c503979e3dd2f`.
- `host`: [NativeMtkUfs.o arm64e MH\_OBJECT 376608 bytes. Symbol name comparison only. No hardware access or link test.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python3 drivers/NativeMtkUfs/Test/build-object.py $TREE $STORAGE $OUT followed by llvm-nm comparisons in docs/rothko-lab.md</code>. Revision: `e46e37467dc856ffb7a48f0d035418350120833c`.
- `device`: [F20 boot.lab.bin reached RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback observed. A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `10a94c94c5192703779c57169b150182e558082e`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `source`: [The direct-DMA guard precedes register mapping. The 32-bit and 64-bit span calculations use subtraction.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/NativeMtkUfs/NativeMtkUfs.cpp)
- `host`: [Synthetic partition, manifest and APFS bounds passed. A separate stdin run rejected the old range on this unit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>c++ -std=c++17 -Wall -Wextra -Werror drivers/NativeMtkUfs/Test/read-window.cpp -o read-window &amp;&amp; ./read-window</code>. Revision: `7244a2d34932e7f89c6429f7e5d61947aca67fba`.
- `source`: [An empty approval denies access. Two v1 read-only image entries must fit the partition and contain their APFS regions.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/NativeMtkUfs/RothkoMedia.h)
- `device`: [LU2 uses 4096-byte blocks. The reference unixnu range overlaps userdata. No storage selected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read sysfs SCSI addresses, queue geometry and sdc partition start and size after F02</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`, `NativeMobileDisplay`.

### Hardware and dependencies {#display-inputs}

- 1220x2712 panel and GOP framebuffer

### Configuration {#display-configuration}

- The previous framebuffer ABI is version-specific.

### Procedure {#display-procedure}

- Validate stride, format, flush and the iPhone compositor interface.

### Development findings {#display-findings}

- F46ch-r2 sealed trace verified one AIR tile at swap 1 and both 12288-pixel readbacks. The paired probe still publishes one tile, gated on two separate stores and counters.
- Separate N12 handoff and submit budgets of 650000 ticks. Host tests cover both submit bounds, a delayed idle transition after 40 ms and a 100 ms pre-DCS timeout. The command completion budget remains 20 ms.
- Host panel tests exercise three N12 DCS levels, command completion, timeout and restoration of frame submission. No physical brightness result yet.
- F46bh recorded 47 consecutive intervals at a median 128.381 ms. Subsequent source changes count RGB on frames 1 through 48 and every 128th through 16384. Host trace replay passed.
- Android lcd-backlight reports mode 4 and a hardware brightness range of 1 through 16383. No direct panel write tested.
- FT3683 grid now reaches both endpoints of the 1220 by 2712 panel without scaling interior positions.
- Sample the held BGRA source of a successful commit at half resolution for an opt-in USB preview.
- Compare median observed commit intervals before attributing visible lag to input. Intervals include producer wait and display work, not just copy time.
- Stream the MREAD sequence and mismatch count and retain sparse late MCOMMIT observations.
- F46s uses the MCOMMIT ticket as a microsecond stamp and separates successful submissions from nonblack ones.
- F46p transport failure preceded the five display client page faults. Their individual backing blocks were not sampled.
- F46p. At least 81 frames. Eight matching readbacks, one backboardd and four SpringBoard KERN\_MEMORY\_ERROR faults.
- F46p retains the F46o single-core CPU compositor and first-commit gate. Allow 420 seconds for late Setup.
- F46o recorded 40 swaps, 39 commits and five matching dual-buffer readbacks. backboardd PID 65 still present at 297 s.
- F46n backboardd faulted before the first HID send. F46o tests whether normal non-cacheable RT RAM permits the CoreGraphics vector writes.
- F46n maps the FT3683 grid to a portrait 1220 x 2712 panel. Android physical sweeps confirmed increasing X and Y with no swap or inversion.
- Setup PID 208 appeared at seconds 227 through 267 then exited under SpringBoard with 0x8badf00d. At least 48 commits with six matching readbacks through frame 49.
- Handoff data for CPU1 moved to arm\_init.c. The display array and all 28 mapped handoff reads are unchanged.
- Verified the unchanged 24B156 packed display ABI and 28 handoff reads with the extended decoder.
- F46h panel photo confirms the iOS status bar, lower prompt, home indicator and round button. Both framebuffers agreed on six samples through frame 49, including 4831 to 5044 nonblack pixels in the bottom 128 rows.
- F46h bounds nonblack pixels in the readback and counts the bottom 128 rows.
- F46g first real DSI0 submissions. At least 48 BGRA swaps and 48 MCOMMIT pulses, 7161 to 13328 nonblack pixels. First three complete readbacks match, no differing pixels. Pulse 5 leaves panel completion unconfirmed.
- Keep the F46f queue correction. Trace a possible failure between the first SwapBegin and validation.
- F46f BGRA queue path not reached. No MSWAP, MQUEUE, MREAD or MCOMMIT. Boot image mirror 51849 pixels.
- F46f remembers up to eight pairs from the validation callback. A live single-layer head must still match its request, surface and backing constraints.
- First three MSWAP from backboardd PID 65, BGRA and check 0, three pending queue heads refused at MOBILE 13/1. Zero MCOMMIT.
- F46e2 late compositor queries at multiples of 1024 from 6144 through 24576.
- F46d backboardd opened state service, selectors 0, 17, 35 succeeded. Only early backboardd contexts sampled. No MSWAP or MCOMMIT. Mirror readback 51849.
- No display register changes. Secondary markers are independent of the panel handoff.
- F46c mirror readback 51849 pixels, no MSWAP or MCOMMIT.
- F46b refused AKS open after a successful VAR2 mount. Host tests now reject VAR1, partial directories and initialization errors.
- F46c retains the compositor probes while measuring secondary interrupts.
- F46b fifteen AddContext entries from backboardd, three status 247 samples. No swap or commit. Mirror readback 51849 pixels.
- F46b retains display probes, extends sampling to 105 s and preserves the last SpringBoard receive across state changes.
- F46a SpringBoard alive at 85 s. All 13 context entry samples belong to backboardd. Five status 247 updates, zero swap or commit.
- The cached 85-second graphics build included both mobile display and CPU composition.
- F46a retains F45s display sampling and 85 s timer.
- F45t retains the SpringBoard receive, context and swap probes.
- F45s SpringBoard receive 259 still in CoreServices +0x2b598 at 85 s. Fifteen AddContext samples all from backboardd. No swap or commit.
- F45s retains the two receiver and context owner probes.
- F45p SpringBoard still at receive 260 in CoreServices +0x2b598 through sample 85. Two distinct AddContext IDs, both from backboardd PID 65. No swap or commit.
- F45p retains the 85 s CPU compositor trial, SpringBoard and lsd receiver sampling.
- F45o SpringBoard still waiting in CoreServices +0x2b598 at 85 s. Seven AddContext samples all owned by backboardd. No swap or commit.
- F45o keeps the SpringBoard receive and compositor probes in the same 85 s experiment.
- F45n SpringBoard receive 260 still in CoreServices +0x2b598 at 85 seconds. Six AddContext samples all owned by backboardd. No swap or commit.
- F45n retains the requirement that all RAM directories and the user record store are ready before enabling the state client.
- F45m SpringBoard receive 259 still in CoreServices +0x2b598 through sample 92. Eight AddContext samples all owned by backboardd. No swap or commit.
- F45m adds later SpringBoard receive samples to track LaunchServices progress.
- F45l lsd survived, but SpringBoard receive 262 still mapped to CoreServices +0x2b598 through 80 s. Six AddContext samples belonged to backboardd alone. No swap or commit.
- F45l retains the SpringBoard synchronous receive and AddContext probes.
- F45k2 SpringBoard receive 260 remains in CoreServices +0x2b598 at 80 s. Ten sampled AddContext entries belong to backboardd. No swap.
- F45k first run lost both backboardd instances before tracked display activity. No AddContext, swap or commit.
- F45k keeps F45i2 AddContext and SpringBoard wait evidence for comparison.
- F45j SpringBoard receive 261 remains in the synchronous LaunchServices call through 80 s. Ten sampled context entries all belong to backboardd. No swap or commit.
- F45j retains the F45i2 context probes and SpringBoard wait census.
- F45i2 sampled nine backboardd AddContext entries across six cycles. All three later second contexts branched at +0x5f8f4 to +0x5fb80. No aggregate for them. Six gates read 0x80010 and four cleanup samples read 0xf7. No swap or commit.
- F45i2 follows the second context across the flag merge or either early exit, with no power or SwapWait changes.
- F45i 11 context entries at seven sampled updates belong to backboardd. At +0x5f948 the first context had sp170=0x20 once then 0, spf0=0x10000800008 once then 0x10000800000. Gate flags=0x80010, byte761d=0, flags5f2=0x52. No swap.
- F45i traces render context IDs, PID provenance, roots, seeds, flags and prepare counts without modifying the F45h display lifecycle.
- F45h matched IOMobileFramebuffer +0x1300 via QuartzCore +0x8faf4 and +0x37c6c. SwapWait\(0,0x80000003\) returned 0. Six cleanup samples showed state\[4\]=1, byte\_2c3=0xff, byte\_75e0=0, flags\_140=0x80010, status=0xf7. No swap.
- F45h restores b357a78 NativeLegacyDisplay byte for byte. Removed experimental PM lifecycle only.
- F45g registered logical PM and requested state 1 successfully. No observed callback or backboardd SwapWait. No measured display-state bytes, allocation or swap.
- F45g checks SwapWait\(0, options, 0\) and six power bytes with original Legacy return values. No synthetic success.
- F45g joins IOKit logical power management for existing firmware scanout. Original setPowerState dispatch retained.
- F45f both mode dictionaries read. RequestPowerChange\(1\) succeeded. All six sampled render updates still reported 0xf7 before begin\_update. No swap.
- F45f adds one 60 Hz SDR registry mode only when both mode properties are absent. No clock, DSI0 or power programming changes.
- F45e five render\_for\_time cleanup samples with status 247 \(0xf7\), entries 1 then 2, updated=1. Native IOSurface limits all INT\_MAX. No surface allocation or swap observed.
- F45e checks IOSurface width, height and row maxima independently from actual allocations, swaps and DSI triggers.
- F45d direct refresh property hit and valid IOSurface method 13 reply. Backtrace resolves to IOSurfaceClientGetPropertyMaximum. No observed create via selector 0, swap via 4/5, queue kick or panel commit.
- F45d checks the native 40-byte inline reply shape and version predicate of IOSurface method 13. No client input or pixels captured.
- F45c control boot. IOMFBDisplayRefresh read directly. Six actual QuartzCore callers identified selector 82 as GetProtectionOptions. No evidence of cancellation, framebuffer submission or a surface create via selector 0.
- F45c MOBILE 16 1/1 confirmed native refresh properties. Two opens by other PIDs, no backboardd display open, MSWAP or MCOMMIT.
- F45c uses native refresh properties before registration in CPU mode and samples the selector 82 caller.
- F45b identity match on native IOAcceleratorES. Two successful iterator creations. backboardd opened IOSurfaceRoot and reached 41 recorded display calls including 20 selector 82 returns. No MSWAP or MCOMMIT.
- F45b tests the hakios discovery approach with a 136-byte native parent and no hardware plug-ins. Keep checking the first genuine IOSurface request.
- F45a observed the same 14 display methods as F44y/z and no kick, swap or commit. Eight backboardd waits traced to the 24B156 QuartzCore IOAcceleratorES enumeration loop. Await review.
- F45a captures selected mobile method return paths and sampled BSD 334 and Mach semaphore waits in backboardd only.
- F44z backboardd opened NativeLegacyDisplay. Same 14 display calls as F44y. Powered, no observed listener, kick or swap. Timer scheduled at 216666 ticks.
- F44z uses the family work loop and the pinned 24B156 subscription offset 6840 to drive software refresh only for powered listeners.
- F44y matched all three services on 16 scans. backboardd opened AppleKeyStore and the native framebuffer and issued 14 display methods. No MSWAP or MCOMMIT. Check refresh listeners next.
- F44y host decoded a coalesced full-queue peer, depth, limit and message ID separately from display client attempts.
- F44x matched IOMobileFramebuffer, IOSurfaceRoot and AppleKeyStore on all ten service scans. One KeyStore open and selector 0 success of unknown origin. No mobile client open or swap in 25 s.
- The F44x CPU display backend accepts bounded full-frame IOSurfaces. Host fixture rejected non-default transforms and extra layers.
- F44w added only the internal panel ADT identity. No recognized display query, mobile framebuffer match, client open or compositor swap through the 25 s endpoint. F44u/v/w remain at the same display stage. Await manual review.
- The optional disp0 leaf has only name, device\_type and Rothko compatible. No MMIO or DCP binding.
- F44v one verified dual-buffer XNU submission. No visual report requested. No selected registry discovery or mobile framebuffer open observed. No compositor frame.
- Display discovery checks now separate registry path hits, child iterators and direct property queries. No DSI writes added.
- F44u owner again saw the steady Apple logo only. 51849 nonblack pixels per layer. No identified mobile framebuffer request, successful open or compositor swap in this partial trace. Original AppleCLCD2 matches disp0,t8150 or dispext0,t8150. Neither is a Rothko controller.
- The F44u host fixture distinguishes matching, notification, open and dispatch results. Panel submission is unchanged.
- F44t single XNU boot frame visible to owner. Both 1220x2712 layers read back 51849 nonblack pixels. INTSTA stayed 0x800a5014 with CON=0. Three mutex enables followed by START 0 then 1. No observable new busy edge.
- F44t removes the F44s control write. The N12 36 dual-layer test requires bounded busy observation, the physical entry record, unchanged command fields, both active RDMA controls and verified geometry. The only MMIO writes are three mutex enables and START 0 then 1.
- F44s START changed from 1 to 0. Writing DSI\_EN read back CON=0 immediately and at the late sample. INTSTA=0x800a5014 and DBG6/7 stayed unchanged. No image written. Owner saw flash or black early.
- F44s qualifies the inherited CON=0 with matching physical entry, OVL/RDMA, command and mode fields. Issues a single START=0 and DSI\_EN=1 only with both verified buffer mappings. Requires control readback before drawing.
- F44r captured identical 28 reads at first physical entry, before volume publication and at the first service scan. START=1, INTSTA=0x800a5014, CON=0, MODE\_CTRL=0, TXRX=0x1023c. Both OVL RDMA controls are 1. DSI enable check refused the frame. Owner observed flash or black.
- F44r follows 966c370 PushFrame for a stable inherited command engine. A high INTSTA bit after 50 ms is qualified separately from a new pulse. Both buffers and all group checks remain mandatory.
- F44q reported DSI busy before and after each 50 ms wait, both before publishing volumes and at the first PID 1 service sample. Neither stage rendered or submitted a frame. Owner observed a flash then black. Three trials stopped before drawing. Await review.
- F44q samples DSI twice with at most one frame. Requires both F44p buffers. A host model verifies row packing and allocation boundaries.
- F44p DSI command mode started busy and readiness still failed after 96011 polls. OVL unit 0 has two 1220x2712 layers at the known first and second buffers with pitches 4992 and 4880. No DSI start or frame written.
- The device focaltech\_touch\_rothko module includes a type 2 path with eight-byte contacts and four fractional bits per axis. Host parser validates a complete SPI response and ten unique slots. Active wire variant unconfirmed. No transport enabled.
- F44p inspects inherited DSI, group zero and OVL state. Unknown physical addresses are never printed. A busy DSI gets at most 250000 polls or 650000 ticks before rechecking.
- F44o GOP and console agree on 1220x2712, depth 32, pitch 4992, verified first layer and page translations. PANEL 0/0/0 before rendering, no DSI request from this code. Screen appearance unconfirmed.
- Optional --boot-frame reuses the inherited 1220x2712 command-mode layer. Simulated invalid state refused submission in 12 cases. Hardware observation pending.
- IOSurfaceRoot, IOCPU and IOMedia matched in all ten 32-class scans. No IOMobileFramebuffer or IOFramebuffer match. Process activity alone does not verify display.
- Early tests used the boot logo helper now archived in scripts/legacy. F43b records PID 1 execution only.
- F17 models bounded matching labels after TOPLST on 24 emulated sites. The F15 drivers and hardware policy remain unchanged.
- F16 host check passed 40 top-level publication and wait markers with the F15 kernel. No peripheral or storage changes.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F09 reached machine\_lockdown after OSKextRemoveKextBootstrap.
- F08 completed PE\_init\_iokit and initialize\_screen after adding AAPL,phandle.
- F07 reached IRQMAP 16. The GIC node has phandle but lacks AAPL,phandle.
- F06 completed IOLibInit and reached IODeviceTreeAlloc.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- F01 ran DarwinBoot from UniXNU and printed the window and video parameters after placing the fileset. Earlier results follow.
- The owner saw UEFI after selecting B with the 68e275f RELEASE. boot\_logo.c and Linux test images are historical diagnostics only. The iOS display driver remains unverified. The L:a6712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The DSI controller toggled from idle to busy and back to idle after submission. b1720a samples INTSTA.BUSY without clearing any status bits. Host simulation distinguishes a new pulse from an already high level. The L:80712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The panel appearance is not established by register writes alone. d02 ended in kernel panic. b17209 uses the live N12 36 display path with one validated DSI start pulse after platform init. d01 gated off before module loading. d02 tests the live banner via an independent nonblocking kmsg reader. d01 adds a RAM-only Linux KMS handoff for the observed DSI panel. A successful commit still requires visual confirmation. K70U-b17208/boot.lab.bin returned L:00002d02. Owner observed no visible Apple logo. Two boot RAM layers yielded 11522 nonblack samples. b17208 host run with live FDT produced matching XNU boot artwork on both simulated layers. Panel refresh remains unverified. The phone profile carries display identity only. The test ADT contains only the interrupt controller under arm-io. Android binds n12\_36\_02\_0b\_dsc\_cmd on this unit. No display initialization is in this kernel target.

### Completion criteria {#display-completion}

- Demonstrate sustained updates at native resolution.

### Current limits {#display-limits}

- CPU composition. Submission intervals do not establish scanout rate or input latency. Command completion does not confirm physical brightness.

### Next action {#display-next_action}

- Check visible brightness and compare frame intervals after draining the inherited transfer. Measure touch-to-display latency independently.

### Evidence {#display-evidence}

- `device`: [K70U-F46cg/boot.lab.bin. First submissions at 126.975085 and 123.226070 s. First nonblack at 132.565839 and 130.268447 s. Medians 69.078 and 73.045 ms across the first 47 gaps, all 48 BUSY cycles complete on both starts.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py FIRST.gpu --repeat SECOND.gpu --air --scanout --power released --timing --compare-bgra tile.bgra</code>. Revision: `bd7fcf4ff1796cd44db472338bd148be17ef5773`.
- `device`: [K70U-F46cg/boot.lab.bin. First submission 126.975 s. First nonblack at 132.566 s. Median over 47 gaps 69.078 ms. DCS 1500, 512, 1500 under 0.1 ms each.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `bd7fcf4ff1796cd44db472338bd148be17ef5773`.
- `device`: [K70U-F46cf/boot.lab.bin. First commit at 124.319 s, first nonblack at 131.382 s. Median 79.979 ms across 47 consecutive pairs.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `6f4a4064b26fd527616f0b32abe1dc3fe66eae1f`.
- `device`: [K70U-F46cb/boot.lab.bin. First commit 125.655 s, first nonblack 126.664 s, 47 intervals median 60.115 ms. DCS transactions under 0.1 ms.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `d172d55c9fe3dc032e5b7a5c3d15216a0700cd9e`.
- `device`: [K70U-F46ca/boot.lab.bin. First nonblack 136.847 s. 47 adjacent intervals median 68.218 ms. Three DCS transactions in 0.089 to 0.097 ms.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `e699f6755536fa07e19c7e4cdc118f3c42042602`.
- `device`: [K70U-F46bz/boot.lab.bin. First commit 130.068 s, first nonblack 134.246 s. 47 intervals median 63.869 ms. Three DCS completions in 0.088 to 0.103 ms. Physical brightness unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `062348a3538deb197d404e6de17c5231b780daeb`.
- `device`: [K70U-F46by/boot.lab.bin. First commit 130.960 s, 47 adjacent intervals median 78.018 ms. Three DCS completions in 0.096 to 0.099 ms. Physical brightness unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `d7d576f55c3ee5579519cdb7713f06497944c749`.
- `device`: [K70U-F46bx/boot.lab.bin. Three DCS commands completed in 0.091 to 0.100 ms. Median 78.357 ms for 47 consecutive intervals. Physical brightness unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `fc24a5ee13fe7b7424f74fc69bfb38ca2c775df3`.
- `device`: [K70U-F46bw/boot.lab.bin. First-frame drain. 47 consecutive intervals at 74.453 ms median. Three successful DCS changes, subsequent submissions about 6 ms.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `10f1e41de62337e82c80159b74783f02876d86e1`.
- `device`: [K70U-F46bt/boot.lab.bin. N12 RDMA drain cleared BUSY. Fresh CMD\_DONE at 1500, 512 and 1500. Median 90.018 ms for 47 consecutive intervals.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `4a79dce88bd18a2151db0cab050edcbe6e25dc0c`.
- `device`: [K70U-F46bn/boot.lab.bin. Three brightness operations aborted before DCS with BUSY still set after 100 ms. 47 consecutive intervals at 133.326 ms median. Three ECM captures.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `393710b99a4a34cae7347b7010fa070de511ff75`.
- `device`: [K70U-F46bg/boot.lab.bin. Both starting pages measured Attr 0x44. Steady direct intervals fell from 240.811 to 133.616 ms across boots. Four matching readbacks. Pulse 5 does not prove panel completion.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `e5c5a1c1a58ed485c100a0ed2ed9e6e4e6030ee3`.
- `device`: [K70U-F46aq/boot.lab.bin. 33 observed nonblack commits. Five readbacks agree. Final preview has status bar and home indicator over black.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `794de6d7f9bf82caa805459bbd5b8fd5a8aa08de`.
- `device`: [K70U-F46ap/boot.lab.bin. Frames 2-33 have nonzero ink, five readbacks match. Preview shows a mostly black background and status bar.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `1c91a264faad35ff9995053da07bae5cd308413d`.
- `device`: [K70U-F46al/boot.lab.bin. First nonblack commit at 247.196 seconds of uptime. All five MREAD samples matched.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ccddbef8e19cf83d7e9c72ddc39f664bfe9c838d`.
- `device`: [K70U-F46ak/boot.lab.bin. 33 nonblack commits and 5 matching mirror samples. Four 610 by 1356 previews including Spanish and English swipe prompts. No full-screen ink sample.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `00a6b38589540ea9aadfead37e74548db7af4a08`.
- `device`: [K70U-F46aj/boot.lab.bin. 38 nonblack commits including 26 full-screen frames. Five matching readbacks. Median intervals 823.694 ms without observed readback and 1651.644 ms with it.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46aj/boot.lab.bin. Setup PID 402 lived from window 144.005411 through 300 s. First nonblack frame at boot 238.246304 s. 33 commits and 5 matching readbacks.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46ai/boot.lab.bin. 33 nonblack commits, 5 matching readbacks. Setup PID 409 alive from 148.589711 through 300 s without observed exit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `cba9717d4c57e981eb89fb345b1772bbfaa96839`.
- `device`: [K70U-F46ag/boot.lab.bin. SpringBoard PID 30 receive 24 in os\_log\_create at 7 to 22 s. No Setup or commit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c6764300c58d3ae5b888b87e472d728b1673dc05`.
- `device`: [K70U-F46af/boot.lab.bin. Three SpringBoard traps at BaseBoardUI +0x33f0 after ENOSPC. No Setup or commits.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6c35d4a4de6bc55b482a0bacd921bf0fd01be210`.
- `device`: [K70U-F46ae/boot.lab.bin. SpringBoard PID 30 receive 1027 at 112..300 s. ActivityKit via BoardServices and a synchronous XPC reply wait. No Setup or commit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `124b2889e554d735e5b77f3ad04440a2c500dcd6`.
- `device`: [K70U-F46aa/boot.lab.bin. No MCOMMIT before the interruption. Too early to compare directory creation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c85e9382258dd19f7b0c95f4c094873666ae19bd`.
- `device`: [K70U-F46z/boot.lab.bin. No frame. Three SpringBoard traps at BaseBoardUI +0x33f0 in mapped image cache directory creation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `14fdff9c1d57d59d88797e56d40bcd83990af3d5`.
- `device`: [K70U-F46x/boot.lab.bin. No MCOMMIT or MREAD in the 80 s trial. No conclusions on graphics stability.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `280d779b7531ecabf11ca07488757f4f7b2afeb4`.
- `device`: [K70U-F46t/boot.lab.bin. 48 nonblack commits logged from 195.844 s. Six MREAD samples through frame 49 with no difference.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `18cfa4f40b03b3d8c1d88a7614c0f831fc6e50f8`.
- `device`: [K70U-F46s/boot.lab.bin. One black frame at window +239.434550 s. Two backboardd alignment faults, vImage read and platform memset write.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `85b869b8670bd922fca6366dc0d20d9061f984aa`.
- `device`: [K70U-F46q/boot.lab.bin. One black frame. Two backboardd alignment faults in vImage +0x230770, both attr 0x0c.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `170b8fe8e2c861ff42f307508c3ab604d27d3998`.
- `device`: [K70U-F46p/boot.lab.bin. At least 81 frames. Eight matching readbacks, one backboardd and four SpringBoard KERN\_MEMORY\_ERROR faults.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50261b3d0fb08f37c1b27cfb2a294d44de1733e1`.
- `device`: [K70U-F46o/boot.lab.bin, second run. No swaps or commits in 300 s. Owner saw logo or black screen. No terminal display fault.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46o/boot.lab.bin. 40 swaps, 39 commits and five matching dual-buffer readbacks. backboardd PID 65 still present at 297 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46n/boot.lab.bin. One commit. backboardd faulted on an unaligned STP Q pair in \_\_platform\_memset\_pattern16 before any touch.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5c5a3f69e4b510451de7bb8cec8f06d7094cd41e`.
- `device`: [K70U-F46i/boot.lab.bin identified FT3683 on SPI6 and launched Setup. No HID test yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `host`: [131 patches applied. Host handoff and trace tests passed. Secondary execution not yet verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `ea0193d1d465975408bb4cbdbe0db929357a5e72`.
- `host`: [130 patches applied. Host trace, display, SPI6 power and handoff tests passed. Phone verification pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `device`: [K70U-F46h/boot.lab.bin. The owner observed iOS UI on the physical panel. No interaction yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a04eb88e7041606ad87bb318b23c513034c3634a`.
- `host`: [SPI6 FIFO read packets and synthetic regulator state checks passed. Trace and handoff tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>zig c++ -std=c++17 -Wall -Werror kits/rothko/test_focal_spi.cpp -o TEST &amp;&amp; TEST</code>. Revision: `4bc19e5bc46433a2eebd6bcd512b133573450648`.
- `device`: [K70U-F46g/boot.lab.bin. Repeated hardware triggers from backboardd. Possible home indicator observed. Touch and full panel presentation still unverified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `300bd607557e13685d876b0adbe3a8a5f72eb835`.
- `host`: [129 patches applied to the pinned 24B156 tree. Host trace test decodes APPFAULT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `300bd607557e13685d876b0adbe3a8a5f72eb835`.
- `device`: [K70U-F46f/boot.lab.bin. backboardd SIGBUS after first selector 4, before validation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e9c09ead9376fa5d6b8f408170f166a8348f00f1`.
- `host`: [24B156 host test of admission, request reuse, multiple slots and rejection. Synthetic trace checks cover MQUEUE and MREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig c++</code>. Revision: `e9c09ead9376fa5d6b8f408170f166a8348f00f1`.
- `device`: [K70U-F46e2/boot.lab.bin. First three accepted BGRA requests and SpringBoard main loop. No display commit yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `host`: [128 patches applied to the pinned 24B156 tree. Host trace checks through 300 seconds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `device`: [K70U-F46d/boot.lab.bin. SpringBoard progressed beyond the LaunchServices synchronous receive between 192 and 197 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [127 patches applied to pinned iPhone XNU. Synthetic SMPRESET decoder test passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `84d71f3ebe09dc532258835220f8c987ea21d912`.
- `device`: [K70U-F46c/boot.lab.bin. CPU1 step 3, only CPU0 timer advanced.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `host`: [Synthetic RAMVAR, LSAPPS, 210 second watchdog and trace checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [Synthetic timer, SGI and PSCI trace checks passed. CPU1 runtime not yet established.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `device`: [K70U-F46b/boot.lab.bin. 197 directories, 128 MiB Data. Same SpringBoard synchronous receive from 32 to 105 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `host`: [RAM last block, overflow, three read-only providers, cache collisions, failed fills and reset passed. 197-directory metadata round trip and 29216-byte ADT verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `device`: [K70U-F46a/boot.lab.bin. Measured 2496 MiB usable with stock jetsam. lsd survived through 85 s. No compositor frame observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `49507ea3ed5369e1728db25124eddf711d5bc4f3`.
- `host`: [Cached owner-trust native rebuild passed without rerunning bootstrap. F46a first build used for local AppOS packaging.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python3 scripts/build-iphone-linux.py DEPS WORK --incremental --trust-media PUBLIC_ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 85 --boot-frame --mobile-display --cpu-compositor -j 32</code>. Revision: `3c25cdbd18dbaf96d58547794bd5457346dbebd0`.
- `host`: [125 patches applied. RAM Data block tests and synthetic 64-bit EFI map trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `e569690be8e23df7d1ba9feab0a1f592b497eb58`.
- `host`: [Actual seed and storage paths tested for holes, multi-page writes, partial allocation failure, cleanup, last block, overflow, short buffer and read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `985b51fe0ba6b843007eedbbb99b8c9e6232551d`.
- `device`: [K70U-F45s/boot.lab.bin. Confirmed lsd above its 16 MiB active soft limit while the system was below its soft page threshold.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `host`: [Synthetic trace replay passed for limits including signed -1, priority, available pages, high-water selection and pressure thresholds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `device`: [K70U-F45p/boot.lab.bin. Lsd reached CSStore garbage collection and two high-water kills under the 384 MiB allocation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `host`: [Compiled the actual fetch path and tested hits, collision, failed fill, reinitialization, bounds, RAM access and three read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `device`: [K70U-F45o/boot.lab.bin. Observed a transient synchronous container lookup before LaunchServices registration.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `host`: [Verified independent sequence numbers, receive filtering, thread identity and stack deduplication for lsd and SpringBoard.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `device`: [K70U-F45n/boot.lab.bin. Volatile lsd directory created. Both lsd and SpringBoard first threads waiting for Mach receive.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `host`: [Trace replay passed including exact RAM completion, namei result classes and path component boundaries. New export compared to the original 22 rows.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `device`: [K70U-F45m/boot.lab.bin. Registration work in progress, no evidence of synchronous reply through sample 92.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `host`: [Trace replay passed at 55, 80 and 110 seconds, including the ten reload cap and new lsd records.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `device`: [K70U-F45l/boot.lab.bin. lsd relaunch loop cleared, LaunchServices synchronous reply pending at cutoff.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `host`: [Compiled actual import branch with distinct throttle, KQ limits and memory cap. Native fallback, copyin failure and trace replay passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `device`: [K70U-F45k/boot.lab.bin. Identical-image repeat reached nine lsd exits from the hard KQ workloop limit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `device`: [K70U-F45k/boot.lab.bin. Earlier exits, no lsd observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `host`: [Host replay verified first sender retention, zero and oversized stack counts and unsigned 32-bit text offsets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `device`: [K70U-F45j/boot.lab.bin. Twelve matching SIGKILL exits in lsd. No external sender identified. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `host`: [Trace replay passed with 64-bit reasons, absent vs PID 0, ring rollover and per-PID isolation. No device claim from replay.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `device`: [K70U-F45i2/boot.lab.bin. The second context skipped the merge. LaunchServices synchronous reply pending at the 80 s cutoff. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `host`: [338030-byte replay passed, including both bypasses, comparator rearm, exact Setup path and receive stack deduplication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `device`: [K70U-F45i/boot.lab.bin. Seven matched gates with two backboardd context IDs. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `host`: [336187-byte trace passed. Five PC positions, rejection of occupied debug state, 64-bit flags and disarm verified in host simulation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `device`: [K70U-F45h/boot.lab.bin. SwapWait succeeded. Six samples with both tested update bits clear. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `host`: [335633-byte host trace, matched wait and cleanup states, ABI, masks, rectangles, format and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `device`: [K70U-F45g/boot.lab.bin. Early backboardd exits before matched render samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335633-byte trace with both call chains, state bytes, vtable rejection and 64-bit flags passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335489-byte trace, two independent update flags, 24B156 ABI, masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `d5ef74b84b1672110eceb7d209162eb6bc50b868`.
- `device`: [K70U-F45f/boot.lab.bin. Only Apple logo observed. Mode properties read, 0xf7 persisted. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `host`: [335404-byte host trace and 24B156 ABI, layer masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `device`: [K70U-F45e/boot.lab.bin. Only Apple logo observed. 0xf7 in five matched samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `host`: [24B156 arm64e 4K, 120 patches applied. 334493-byte host trace including simulated update frame and negative cases passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `device`: [K70U-F45d/boot.lab.bin. Native IOSurface initialization reply confirmed, no first frame. Automatic A. Paused for review.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `host`: [334427 bytes. MSABI actor filter, short and matching reply trace decoding, late method counters and reset windows passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `device`: [K70U-F45c/boot.lab.bin. Reused without flashing. Property present, IOSurfaceRoot opened, no MSWAP or MCOMMIT. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `device`: [K70U-F45c/boot.lab.bin. 80 s complete. Earlier backboardd SIGKILL prevented selector 82 sampling. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `host`: [334373 bytes. Trace, error samples and both progress caps passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `device`: [K70U-F45b/boot.lab.bin. Passed the old polling point and opened IOSurfaceRoot, no compositor commit yet. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `host`: [CPU staging and negative configuration, packed frames, 333950-byte trace and reset tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `device`: [K70U-F45a/boot.lab.bin. QuartzCore waited for IOAcceleratorES. No compositor frame. Automatic return to A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `host`: [120 patches applied. 333830-byte synthetic trace passed including stack limits.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `device`: [K70U-F44z/boot.lab.bin. Active native clients with no observed vsync subscription. No swap. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `host`: [Pinned display and 320256-byte trace fixtures passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `device`: [K70U-F44y/boot.lab.bin. Native type 0 mobile client opened by backboardd. No recorded swap. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `host`: [119 patches applied. 318949-byte fixture, extended progress cap and reset retention passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `device`: [K70U-F44x/boot.lab.bin. Both services matched. Owner observed only the XNU Apple logo. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `host`: [Packed request and state tests passed. 316953-byte trace fixture. Linux media archive and separate AppleKeyStoreState arm64e audit passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python3 drivers/NativeKeyStoreEvents/test_closed_boundary.py</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `device`: [K70U-F44w/boot.lab.bin. Panel identity only. One dual-buffer XNU frame recorded. No compositor frame confirmed. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `host`: [Original 16116-byte ADT expanded to 16284. 16384 accepted in fixture, 16388 rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/check-iphone-adt.py DEPS DTB and fileset_volume.py --f44 --display-node --ram-var LAYOUT --window-mib 384</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `device`: [K70U-F44v/boot.lab.bin. Full 25 s sample. F44u trap not reproduced. Automatic Android A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `host`: [118 patches applied. 315436-byte synthetic trace decoded. Unknown path omitted.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `device`: [K70U-F44u/boot.lab.bin. Retained partial first attempt. Owner saw only the Apple logo. SpringBoard SIGTRAP. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and read-only boot timing inspection</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `host`: [117 patches applied. 315232-byte synthetic trace decoded. Role filter, unknown name, method limit and independent open passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `device`: [K70U-F44t/boot.lab.bin. Owner saw the Apple logo persist. One XNU submission, two verified layers. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and owner observation</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `host`: [Seven firmware paths, 21 refusals, five pulse cases, physical register order, trace and staging passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py, test_stage.py</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `device`: [K70U-F44s/boot.lab.bin. Qualified pair of overlays. START stopped, DSI\_EN did not read back. No drawing. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `host`: [Seven enable paths, 21 refusals, five pulse cases, handoff parity and trace tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `device`: [K70U-F44r/boot.lab.bin. Three identical snapshots, CON=0. No rendering. CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `host`: [116 patches, 28 reads, 21 refusals, 5 pulse states, two staging checks and 313323-byte trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_handoff.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and drivers/RothkoRamMedia/Test/test_handoff.py, test_trace.py, test_stage.py and test_panel.cpp</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `device`: [K70U-F44q/boot.lab.bin. DSIEND 1/1 at 650020 and 650019 ticks. No frame sent. User observed brief flash then black.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `host`: [17 rejected states, 3 pulse outcomes, mirrored pixel and boundary checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `device`: [K70U-F44p/boot.lab.bin. Command mode busy, layer identities and geometry validated. CHECKFB ready=0. Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `host`: [Synthetic bounds, CRC, status, report type, distinct IDs, 10 contacts and coordinate limits passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/kits/rothko/test_focaltech.cpp)
  Command: <code>zig cc -std=c++17 -fno-exceptions -fno-rtti -Wall -Werror kits/rothko/test_focaltech.cpp -o TEST &amp;&amp; TEST</code>. Revision: `0b707ad5d4261a3a2a129775392e9161a00c884c`.
- `host`: [313323-byte synthetic trace passed. Runtime register state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `device`: [K70U-F44o/boot.lab.bin. GOP, SCANOUT and FBMAP passed. PANEL 0/0/0. 367400-byte first trace CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `host`: [12 rejected configurations, three pulse cases and frame bounds passed. Signed 24B156 image verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py, strict_fileset.py</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `device`: [K70U-F44n/boot.lab.bin. Two active UI processes, IOSurfaceRoot match, 367785 bytes retained CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. The L:a6712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The DSI controller toggled from idle to busy and back to idle after submission.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. The L:80712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The panel appearance is not established by register writes alone.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17208/boot.lab.bin returned L:00002d02. Owner observed no visible Apple logo. Two boot RAM layers yielded 11522 nonblack samples.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.
- `host`: [Both boot layers match expected pixels on the host. Invalid SecureDT bounds prevent any display writes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python scripts/legacy/table_probe.py b17208.offline.bin clean-native.macho &lt; live.dtb</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.

## Input {#input}

`device-verified`

Components: `NativeHidInput`, `GoodixBerlin9916K`.

### Hardware and dependencies {#input-inputs}

- FocalTech SPI6 on the test phone and physical keys

### Configuration {#input-configuration}

- Optional --focal-probe --focal-start --focal-hid on N12 36. Only submit after IOHID binding and a valid SPI frame.

### Procedure {#input-procedure}

- Check HID descriptors and coordinate mapping against phone orientation.

### Development findings {#input-findings}

- F46ah and F46aj had owner-confirmed touch response. MT6363 edges and GPIO196/KPCOL0 deduplication passed host tests. F46bi stopped before HID registration.
- Live Android FDT and input capability bits agree. MT6363 SID4 maps power to 116 and home to volume down \(114\). GPIO196 active low and keypad slot 0 both advertise volume up \(115\). XNU key edges still need verification.
- Host replay of 136 F46n pairs changed three X values \(mean absolute error 11.9 to 8.0 pixels for those three\). No changed Y samples. Map only the outer tenth of a cell to reach HID endpoints. Physical edge verification pending.
- The operator confirmed visible response to real touch on F46ah with 486 or more reports.
- Stream event and return code plus cumulative FTSCAN successes without coordinates.
- The F46s display probe retains the first-commit touch gate and independent FTSCAN quota.
- The host test keeps all 21 FTSCAN summaries after filling the shared FTSEND budget.
- F46p. HID mask 15. 31 down/up pairs and at least 186 successful reports. Owner saw severe lag and possible response.
- F46p adds bit 8 to the FTHID step 4 mask if an IOHIDEventServiceUserClient is present below the digitizer.
- F46n submitted 42 successful HID reports across five real contacts. F46o recorded HID binding 7. At least 512 reads, 18 matrix samples, nine sampled peaks of 5 to 9 and no FTSEND.
- F46m activated IOHIDDevice, IOHIDInterface, IOHIDEventDriver and IOHIDEventService. All 19 sampled headers were 0x5f. No input delivered.
- Android A FT3683 in host processing mode uses A5 5F while idle and touched. A 17 x 37 signed big-endian difference grid starts at byte 64. F46n tracks a single peak with 300/220 hysteresis and a weighted neighborhood.
- F46i confirmed FT3683 identity. Voltage selector 12 and 13, both enables verified, GPIO3/4 high, SPI6 pins 0x2222. Both ID bytes returned status 0. No touch events yet.
- FT3683 cold start requires --focal-start and --focal-probe. Check GPIO232, reset latch, gate, VANT18 selector 12 and VCN33\_3 selector 13. Only enable analog then IO at the existing settings.
- F46h N12 36 handoff has both rails disabled, GPIO3 low, SPI6 pins 0x2202, clock 7 ungated. ID skipped as intended. Verify voltage selectors before power-up.
- Namespaced SPI6 gate bit 18 after kernel build exposed a collision. No PMIC programming or firmware updates.
- Android A FT3683 SPI6 mode 0, 15 MHz, GPIO reset 3 and IRQ 4. Host tests cover ID reads, CRC, timeout and rail state. Hardware result pending.
- No matching HID touch service at the F44q endpoint. Offline type 2 decoder remains outside this boot image.
- The device focaltech\_touch\_rothko module includes a type 2 path with eight-byte contacts and four fractional bits per axis. Host parser validates a complete SPI response and ten unique slots. Active wire variant unconfirmed. No transport enabled.
- No matching IOHIDDevice, IOHIDEventService or AppleMultitouchDevice. Android reports focaltech\_ts.
- Android reports SPI6 on GICv3 INTID 303 and FocalTech on mtk-eint 4. Android binds focaltech\_ts on spi6.0 with ten slots. DTBO specifies 100 units per pixel and a 15 MHz SPI ceiling. The legacy Goodix initialization is unsuitable for this unit. Input remains disabled.

### Completion criteria {#input-completion}

- Verify UI hit targets and key wake across lock cycles.

### Current limits {#input-limits}

- Single finger with visible lag. Edge accuracy, physical keys and wake remain unverified.

### Next action {#input-next_action}

- Verify key registration and one press/release pair per physical key, then check edge gestures.

### Evidence {#input-evidence}

- `device`: [K70U-F46cb/boot.lab.bin. FTSCAN 11 accepted reports. FTSEND captured down, seven motion samples and up, all recorded results zero. No physical key event or confirmed UI gesture.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d172d55c9fe3dc032e5b7a5c3d15216a0700cd9e`.
- `device`: [K70U-F46bj/boot.lab.bin. Dedicated HID client connected, MT6363 enable mask 0x1b, KPCOL0 idle samples through poll 6000. No physical press test.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `810fca1ac0c88e7bb4fb3d9af2f408aa90b281e0`.
- `device`: [K70U-F46aj/boot.lab.bin. Operator confirmed response with obvious lag. FTSCAN 10000/9723/309. 34 down and 34 up samples without reported errors.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46aj/boot.lab.bin. FTHID result 15 and FTSCAN 10000/9960/0. Incomplete read at sample 1024, later matrix samples recovered. Interaction not established.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46ai/boot.lab.bin. FTHID step 4 result 15. FTSCAN 10000/9946/0 with no touch reports.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `cba9717d4c57e981eb89fb345b1772bbfaa96839`.
- `device`: [K70U-F46af/boot.lab.bin. No presentation and no FTSEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6c35d4a4de6bc55b482a0bacd921bf0fd01be210`.
- `device`: [K70U-F46ae/boot.lab.bin. FTHID step 3 only. The poller requires a presentation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `124b2889e554d735e5b77f3ad04440a2c500dcd6`.
- `device`: [K70U-F46z/boot.lab.bin. FTHID stopped at step 3 before a frame.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `14fdff9c1d57d59d88797e56d40bcd83990af3d5`.
- `device`: [K70U-F46x/boot.lab.bin. FTHID reached step 3. No gesture testing.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `280d779b7531ecabf11ca07488757f4f7b2afeb4`.
- `device`: [K70U-F46t/boot.lab.bin. FTHID 4/15. Unattended FTSCAN 3000/2924/15. No intentional gesture validation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `18cfa4f40b03b3d8c1d88a7614c0f831fc6e50f8`.
- `device`: [K70U-F46q/boot.lab.bin. FTHID step 4 reached 15. FTSCAN 4000/3878/0. This storage run did not qualify UI gestures.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `170b8fe8e2c861ff42f307508c3ab604d27d3998`.
- `device`: [K70U-F46p/boot.lab.bin. HID mask 15. 31 down/up pairs and at least 186 successful reports. Owner saw severe lag and possible response.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50261b3d0fb08f37c1b27cfb2a294d44de1733e1`.
- `device`: [K70U-F46o/boot.lab.bin, second run. Owner tried physical gestures. No first frame, so the timer never polled. HID startup reached step 3.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46o/boot.lab.bin. HID binding 7. At least 512 reads, 18 matrix samples, nine sampled peaks of 5 to 9 and no FTSEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46n/boot.lab.bin. Five physical taps or swipes and 42 successful HID reports. No verified UI response.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5c5a3f69e4b510451de7bb8cec8f06d7094cd41e`.
- `device`: [K70U-F46m/boot.lab.bin activated the HID stack. FTSCAN 1000/917/0, 19 sampled variant frames.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0eaac42321107aedb1bfe8a9eb4d7a26ae0f5358`.
- `device`: [K70U-F46i/boot.lab.bin identified FT3683 on SPI6 and launched Setup. No HID test yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `host`: [130 patches applied. Host trace, display, SPI6 power and handoff tests passed. Phone verification pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `device`: [K70U-F46h/boot.lab.bin. The owner observed iOS UI on the physical panel. No interaction yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a04eb88e7041606ad87bb318b23c513034c3634a`.
- `host`: [F46h synthetic FTID and MBOX decode passed, SPI6 probe requires live handoff checks.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `a04eb88e7041606ad87bb318b23c513034c3634a`.
- `host`: [SPI6 FIFO read packets and synthetic regulator state checks passed. Trace and handoff tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>zig c++ -std=c++17 -Wall -Werror kits/rothko/test_focal_spi.cpp -o TEST &amp;&amp; TEST</code>. Revision: `4bc19e5bc46433a2eebd6bcd512b133573450648`.
- `device`: [K70U-F44q/boot.lab.bin. DSIEND 1/1 at 650020 and 650019 ticks. No frame sent. User observed brief flash then black.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `host`: [Synthetic bounds, CRC, status, report type, distinct IDs, 10 contacts and coordinate limits passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/kits/rothko/test_focaltech.cpp)
  Command: <code>zig cc -std=c++17 -fno-exceptions -fno-rtti -Wall -Werror kits/rothko/test_focaltech.cpp -o TEST &amp;&amp; TEST</code>. Revision: `0b707ad5d4261a3a2a129775392e9161a00c884c`.
- `device`: [K70U-F44n/boot.lab.bin. Two active UI processes, IOSurfaceRoot match, 367785 bytes retained CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- Immortalis-G720 resources and memory ownership

### Configuration {#gpu-configuration}

- Lab-only GPUEB power and identity diagnostics. Optional --lab-csf stages private firmware in a temporary contiguous allocation on the CPU. Optional --lab-as0 cleans the allocation to PoC and round-trips the inactive GPU address space. --lab-mcu requests L2 and a one-shot CSF version, ping and halt. The optional AIR lab renders a fixed GPU layer. The CPU stages it into the two display buffers on the first nonblack IOSurface swap.

### Procedure {#gpu-procedure}

- Use --lab-meters --lab-gpueb --lab-gpu-id and compare gpustatus, gpupower, gpuactive, gpuid and gpupath over USB.

### Development findings {#gpu-findings}

- F46ci verified two INSERTs on CS0 in one residency. Both results were checked after HALT and GPU cache clean. EXTRACT alone cannot attest to completion at the point of the second submission.
- Host models for --lab-gpu-pair cover a second CS0 INSERT after the first EXTRACT, stale or invalid progress, faults and replay. Independent counters are checked after HALT and cache clean. The two stores use separate offsets in the existing result page.
- F46cg repeated AIR tile retirement and GPUEB release on two boots. The independent GPU1 stream covers the entire tile and shutdown even without a sealed pmsg.
- F46cf verified the same signed image across two independent starts. Each boot matched 362 GPU and display events through POWER\_OFF between USB and pmsg, with zero final power and active counts.
- F46ce paired MFG2\_BEFORE\_OFF with L2 power, then accepted IDLE and POWER\_OFF. USB observed both references at zero after tile retirement.
- F46ca host compiler produced a repeatable 384-byte Valhall program from hand-authored AIR via NativeMetal and Mesa. The LLVM fixture matched the F46bz GPU tile. F46ca executed the compiled program and verified swap 3.
- NativeMetal 100be55d uses IR3 compiler options during AIR lowering and selects XnuAdrenoBackend in the FFI. Separate target options and resource planning before integrating Valhall and CSF. See the source audit in docs/rothko-lab.md.
- F46ba verified CSF handshaking. F46bb and F46bh executed a fixed Valhall store and observed the sync value. F46bz verified a GPU tile through CPU-assisted display submission and swap completion.
- Host replay reserves a fixed compute ring, read-only executable shader and separate writable result page in 933888 bytes. F46bz verified submission and readback. MCUSTEP emits bounded ACM and retained markers around L2, AS0, cache and MCU operations. The host GPUEB transport test checks the eight-word status request and the K70U receive offset. Optional --lab-gpueb initializes status in the first 16 KiB of GPUEB\_SHARED. --lab-gpu-id pairs firmware power and optional runtime-active requests around one guarded identity sample.
- gpuas0 and gpusmmu report cached translation state with no table pointer export. After a successful active identity read, gpupresent and gpummu expose cached hardware masks and address-space capabilities. The gpuid masks show READY, while gpustatus reports shader\_present. The GPUEB inventory resolves named IPI offsets from the live FDT. The gpueb query exposes only GPR13 presence, stability and GPUFREQ channel status bits.
- BoardMeters checks MFG0 and MFG1 power plus EMI and RPC isolation before any optional core identity read. Only the opt-in trial requests firmware power.
- F46aw staged ten table pages and 180 ordinary pages in one XNU allocation. Firmware requests 164 cached, four uncached and 12 cached-coherent shared pages. Later trials confirmed AS0 binding and GPU stores.
- Host staging of the Android A CSF 0.3 firmware matched all bytes across 180 ordinary pages including 12 shared pages. 64 protected pages excluded. No hardware mappings or device firmware writes.
- Android reports Immortalis-G720 12 cores r0p0 product 0xC870, shader mask 0x7700bb. Board CSF 0.3 has 27 records, nine mappings and one shared window. Subsequent F46bd ran a CSF compute store under XNU.
- No AGXAccelerator, AGXDevice, IOGPU or IOAccelerator match across ten snapshots.
- The archived boot\_logo helper draws through the inherited framebuffer. Its output does not establish GPU acceleration.
- F17 models bounded matching labels after TOPLST on 24 emulated sites. The F15 drivers and hardware policy remain unchanged.
- F16 host check passed 40 top-level publication and wait markers with the F15 kernel. No peripheral or storage changes.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- The b1720a controller observation adds no MMIO stores and submits no GPU commands. b17209 preserves display routing and uses no GPU work. Only the existing display mutex and DSI START can be written. d02 only changes the DRM handoff condition. No GPU work is submitted. d01 uses DRM dumb buffers without GPU command submission. b17208 boot\_logo.c uses CPU stores to boot display RAM only. It does not start the GPU or use the compositor. No native GPU driver selected.

### Completion criteria {#gpu-completion}

- Verify a rendered frame with independent completion evidence.

### Current limits {#gpu-limits}

- Unpaired L2 power on the old MCU path can still stall GPUEB. Use the timed AIR release profile for this board. F46ca verified an AIR-generated tile with CPU staging. Direct GPU writes to IOSurface and general Metal composition remain open.

### Next action {#gpu-next_action}

- Measure host visibility of the first sync before advancing the second INSERT. Retain both post-clean checks and verify retirement and power release.

### Evidence {#gpu-evidence}

- `device`: [K70U-F46ci/boot.lab.bin. CS0 168 then 480, two markers and two unit syncs, AIR 768 pixels with 48 guards, both layers, pulse 3, retirement and power off. 361 matched events. CPU desktop.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --pair --air --scanout --power released --timing --match-usb GPU1 --compare-bgra fixture.bgra</code>. Revision: `da4859bf8b3fd2b28a0811b1ed7693e223ddfbd4`.
- `host`: [F46ci. Paired CS0 model passed 22 cases including stalls, regressing EXTRACT and extra completions. ARM64 Android shell tests also passed against the board firmware layout. No XNU hardware submission in this test.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>c++ -std=c++17 -Wall -Wextra -Werror -DROTHKO_LAB_GPU_TILE=1 -DROTHKO_LAB_GPU_AIR=1 -DROTHKO_LAB_GPU_PAIR=1 kits/rothko/test_csf_submit.cpp -o /tmp/test_csf_submit &amp;&amp; /tmp/test_csf_submit</code>. Revision: `04c62233468075f1be5066c29dcb99853b47b531`.
- `device`: [K70U-F46ch/boot.lab.bin, r2 retained pmsg. Single 224-byte submission, swap 1, both copies, 768 pixels, 48 guards, final counts 0/0, 79.375 ms median across 47 intervals.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --air --scanout --power released --timing --compare-bgra tile.bgra</code>. Revision: `f49ee9213f84cd0e7c763775df8df779a117be82`.
- `device`: [K70U-F46cg/boot.lab.bin. Two independent GPU1 captures, 362 events each. Both completed swap 4, two 12288-pixel checks, IDLE and POWER\_OFF. Second boot lacked a sealed system trace.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py FIRST.gpu --repeat SECOND.gpu --air --scanout --power released --timing --compare-bgra tile.bgra</code>. Revision: `bd7fcf4ff1796cd44db472338bd148be17ef5773`.
- `device`: [K70U-F46cg/boot.lab.bin. Swap 4, sync=1. 768 pixels, 48 guards and both scanout copies verified. Both references released and all 362 events matched.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --air --scanout --power released --match-usb GPU1 --compare-bgra tile.bgra</code>. Revision: `bd7fcf4ff1796cd44db472338bd148be17ef5773`.
- `device`: [K70U-F46cf/boot.lab.bin. Two starts of the same signed boot image. Sealed pmsg and USB pairs both passed. 362 matching events per start, swaps 4 and 5 retired before IDLE and POWER\_OFF.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py FIRST --repeat SECOND --air --scanout --power released --compare-bgra tile.bgra</code>. Revision: `6f4a4064b26fd527616f0b32abe1dc3fe66eae1f`.
- `device`: [K70U-F46cf/boot.lab.bin. All 362 events matched. 768 pixels, 48 guards, sync=1, both scanout copies at swap 4. IDLE and OFF confirmed. Both counts zero.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --match-usb GPU1 --scanout --air --power released --compare-bgra tile.bgra</code>. Revision: `6f4a4064b26fd527616f0b32abe1dc3fe66eae1f`.
- `device`: [K70U-F46ce/boot.lab.bin. MFG2 pre-sleep confirmed with L2 still ready. IDLE reply 7 at footprint 0x56. POWER\_OFF done 182877 ms. WinUSB read back zero power and active counts twice before window end.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_summary.py ACM WATCH</code>. Revision: `9d34d5d2725b1ebf8154788e0e2f5fd61435973d`.
- `device`: [K70U-F46cd/boot.lab.bin. L2 on at 0x86, power\_count=1 and active\_count=2. Guard refused pre-sleep. No L2 drain or tile.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_summary.py ACM WATCH</code>. Revision: `8466d362eccd1d533bc63363e403be61d62535ab`.
- `device`: [K70U-F46cc/boot.lab.bin. G720 AIR frame 4, reset acknowledged. IDLE reached footprint 0x4b with both references retained, no reply or OFF. Incomplete trace.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_summary.py ACM WATCH</code>. Revision: `462afa027c2b52e7b70aaa99f14fb927401ffbbb`.
- `device`: [K70U-F46cb/boot.lab.bin. Repeated AIR tile, 768 pixels, 48 guards, sync=1. Swap 4 retired after 12288 verified pixels per scanout copy. GPUEB references held.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --air --scanout --power held</code>. Revision: `d172d55c9fe3dc032e5b7a5c3d15216a0700cd9e`.
- `device`: [K70U-F46ca/boot.lab.bin. NativeMetal and Mesa compiled a fixed AIR tile. 224-byte queue, 768 pixels, 48 guards, sync=1. Both CPU-staged scanout buffers matched and swap 3 retired. Both references held.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --air --scanout --power held</code>. Revision: `e699f6755536fa07e19c7e4cdc118f3c42042602`.
- `device`: [K70U-F46bz/boot.lab.bin. 768 pixels, 48 guards, sync=1. CPU staged the GPU tile into both scanout buffers. 12288 matching pixels each, BUSY pulse and swap 4 complete. DVM connected, both GPUEB references held.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --scanout --power held</code>. Revision: `062348a3538deb197d404e6de17c5231b780daeb`.
- `device`: [K70U-F46by/boot.lab.bin. 192 pixels, 24 guards, sync=1. Confirmed MCU shutdown and AS0 restoration. Active and power references held.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --power held</code>. Revision: `d7d576f55c3ee5579519cdb7713f06497944c749`.
- `device`: [K70U-F46bx/boot.lab.bin. Repeated 16x12 BGRA readback and reset. GPUEB active and power both held at 1.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --power held</code>. Revision: `fc24a5ee13fe7b7424f74fc69bfb38ca2c775df3`.
- `device`: [K70U-F46bw/boot.lab.bin. All pixels and guards passed. Reset IRQ 0x100 with idle AS0 and MCU. GPUEB counts held at 1/1.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG --power held</code>. Revision: `10f1e41de62337e82c80159b74783f02876d86e1`.
- `device`: [K70U-F46bt/boot.lab.bin. G720 fixed offscreen gradient. All 192 BGRA pixels and 24 row guards passed, extract 2480, sync 1. Power held.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/check_offscreen.py PMSG</code>. Revision: `4a79dce88bd18a2151db0cab050edcbe6e25dc0c`.
- `device`: [K70U-F46bf/boot.lab.bin. Fixed Valhall write and independent sync verified at 81.897 s. GPUEB references held until reset.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `d06e71057fceefa63e38ce4d43ee4471be94f28b`.
- `device`: [K70U-F46be/boot.lab.bin. CSF 3.6 fixed store, independent sync 1 and extract 168 confirmed before the CPU display comparison.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `639b1278396b0ca53dbb25f2ce1a0b95dc42ca57`.
- `device`: [K70U-F46bd/boot.lab.bin. CSF 3.6 compute verified before a complete 120 s UI window. GPUEB references held until reset. No normal idle confirmation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `029647468b31da4752f01c0f366c81ab1e1c3bd4`.
- `device`: [K70U-F46bc/boot.lab.bin. Repeated the 168-byte store with expected value and sync 1. System I/O progressed after GPU reset. No observed idle reply before power off.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `a8dff7ef274a1938e58b25ec129ea0643d276cda`.
- `device`: [K70U-F46bb/boot.lab.bin. First Valhall STORE.i64 on CSF 3.6. Extract 168, group terminated, result 0x4b37305543534631, independent sync 1, verified phase 6.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `126b6b310579616d962b551fface208aa0e49723`.
- `device`: [K70U-F46ba/boot.lab.bin. First CSF 3.6 handshake, PING acknowledged, HALT and disable confirmed. Flags 15, AS0 restored, L2 off. No job yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `ce6a50891a54d4d9781627239649d9f4eb70aa51`.
- `device`: [K70U-F46az/boot.lab.bin. MCU\_STATUS reached 1. MMU raw bit 16 prematurely aborted handshake. AS0 restored at phase 7, L2 off, no PING.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `bc6acf411bfeaf4a81caf3af04e58050f9a6f094`.
- `device`: [K70U-F46ay/boot.lab.bin. CSF staged at 70.633 s. USB stopped before a result was available. No claim of MCU boot or handshake.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `4ecd871e257bcf7191e867e9e5db3bd17c84e95a`.
- `device`: [K70U-F46ax/boot.lab.bin. AS0 round trip passed. Both updates completed with checks 15, config 0x420001c6, no faults or pinned pages. MCU stayed disabled.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `9c0e6e8fb61b505bd33e75673a3e11bc47119784`.
- `device`: [K70U-F46aw/boot.lab.bin. CSF 0.3 CPU staging passed on device with 786432 contiguous bytes, 12 shared pages at offset 729088. No AS0 binding or GPU execution.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `2d0676d409e5fc9534148e9f112c33f840eedf51`.
- `device`: [K70U-F46av/boot.lab.bin. AS0 table unset, TRANSCFG\_LO=1, no AS fault. MFG SMMU IDR0 0x080f363f, CR0/ACK and GBPA zero. Power and active references returned to zero. No translation writes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `7024128e377dc6f2fe7ba01a3aef9abd109e3c31`.
- `device`: [K70U-F46au/boot.lab.bin. Hardware PRESENT 0x7700bb matches GPUEB. MMU 0x2830, 48-bit VA, 40-bit PA, eight address spaces, CSF ID 0x04200412, MCU disabled.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `64f9b93275867cff49ca3fde5e6420bb9255323a`.
- `device`: [K70U-F46at/boot.lab.bin. Runtime activation and 5 ms settling allowed a guarded direct GPU\_ID read of 0xc8700008. Firmware reports 260 MHz, on and active counts returned to zero. No GPU work submitted.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ee481c0cba5114894ea08756c5b26aca33e8d144`.
- `device`: [K70U-F46as/boot.lab.bin. One GPUEB power reference acquired and released. MFG1 on at 0xc001220d then back to 0x3312. RPC protection check skipped the identity read.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `e384ee631a5d1ab91e820a4f15bb05696e1f1f93`.
- `device`: [K70U-F46ar/boot.lab.bin. GPUEB shared status command acknowledged. Returned shader mask 0x7700bb matches Android, power\_count remains zero. No GPU power or execution.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `980d42e261c1776dbee7813ae260d706eafcd57f`.
- `device`: [K70U-F46aq/boot.lab.bin. Three stable GPR13 presence samples. No GPUFREQ channel traffic observed at sample times. MFG1 remains isolated.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `794de6d7f9bf82caa805459bbd5b8fd5a8aa08de`.
- `device`: [K70U-F46ao/boot.lab.bin. MFG0 powered, MFG1 isolated with clock disabled. GPU ID read skipped.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `4a16ba319543543a6cd2e049c508eab64c4a74f1`.
- `device`: [K70U-F46an/boot.lab.bin. Read MFG0 power acknowledgements 3, isolation 0 and clock disable 0 via the SPM window. Core state not observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ec4ccd0b061763b0c0bdb5aceb8337b2d0afc912`.
- `device`: [K70U-F44n/boot.lab.bin. Two active UI processes, IOSurfaceRoot match, 367785 bytes retained CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.

## Network {#network}

`device-verified`

Components: `RothkoRamMedia`.

### Hardware and dependencies {#network-inputs}

- MT6989 USB0 in peripheral mode
- MT6639 Wi-Fi and Bluetooth controller

### Configuration {#network-configuration}

- Enable --lab-ecm with live ACM and CPU scanout.
- No radio service selected.

### Procedure {#network-procedure}

- Use usb\_debug.py watch on a trusted Windows host and compare status with ACM.
- Inventory bus, clocks and firmware transport.

### Development findings {#network-findings}

- The optional paired probe appends GFIRST as GPU1 event 14. Existing event numbers, 384-record bound and POWER\_OFF freeze are unchanged.
- USB ACM now includes the owner service image activation result even when launched through a proxy.
- USB opcode 146 queries the N12 transaction. Opcodes 147 through 149 request fixed levels and are excluded from watch sampling.
- USB IPv4, diagnostic commands and screenshots work. F46bh returned five TCP resets on port 2222. F46bi failed in the launch probe.
- An OpenSSH ProxyCommand carries a single TCP stream over kue0. Synthetic handshake and data tests passed. Early trials returned TCP resets. F46bq-r2 authenticated mobile over WinUSB after Data owner normalization.
- WinUSB ipcheck sends ARP and ICMP with 32, 900 and 1472 byte payloads to kue0. Console is a local diagnostic client.
- Use the BSD kpi\_interface compile record for the new kue0 XNU Ethernet path. It multiplexes ARP and IPv4 alongside the private screenshot and status frames.
- No radio service selected.
- F46al enables XNU IPv4 separately from private Ethernet diagnostics. F46al had no shell.

### Completion criteria {#network-completion}

- Demonstrate bidirectional ECM diagnostics and capture a submitted frame.
- Demonstrate stable Wi-Fi association and Bluetooth discovery independently.

### Current limits {#network-limits}

- Private USB mobile public-key login only. Wi-Fi and Bluetooth remain unverified.

### Next action {#network-next_action}

- Pin the persisted host key and repeat a mobile shell command alongside each timed hardware trial.

### Evidence {#network-evidence}

- `device`: [K70U-F46bq/boot.lab.bin second trial. Ed25519 mobile authentication and /bin/sh command exit 0 at 97.6 s, no stderr.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>scripts/entry/usb_ssh.py Stream over WinUSB</code>. Revision: `df5c7f6454f3da77b9d0a57bfc82d19e2650c90a`.
- `device`: [K70U-F46bj/boot.lab.bin. Five TCP resets on USB port 2222, no direct service spawn observed. Two screenshots.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `810fca1ac0c88e7bb4fb3d9af2f408aa90b281e0`.
- `device`: [K70U-F46bh/boot.lab.bin. USB IP active, two screenshots. Six owner files staged and three mounts verified. Five TCP resets on port 2222, no SSH login.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `087f70eb9bca3ba30ec3f83c073e6a3c24d500fa`.
- `device`: [K70U-F46ap/boot.lab.bin. Four ARP, twelve ICMP and three complete previews with missing pmsg signature.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `1c91a264faad35ff9995053da07bae5cd308413d`.
- `device`: [K70U-F46an/boot.lab.bin. WinUSB returned 19 sets of boot, mount and process snapshots including Setup receive 990 at 297 s. Four ARP, twelve ICMP replies and three previews, no bad frames or drops.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ec4ccd0b061763b0c0bdb5aceb8337b2d0afc912`.
- `device`: [K70U-F46al/boot.lab.bin. Received TCP reset from the fixed SSH endpoint after first frame. No SSH service or interactive login.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>scripts/entry/usb_ssh.py Stream over WinUSB</code>. Revision: `ccddbef8e19cf83d7e9c72ddc39f664bfe9c838d`.
- `device`: [K70U-F46al/boot.lab.bin. XNU kue0 attached with NIP=0. Four ARP and twelve ICMP echo exchanges passed with up to 1472 bytes of echo payload. NDR=0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ccddbef8e19cf83d7e9c72ddc39f664bfe9c838d`.
- `device`: [K70U-F46ak/boot.lab.bin. WinUSB on the ECM IAD handled 81 requests including four full previews and multiple reopens. ERQ 81 ETX 14341 EBD 0 EFB 4. No IP stack or SSH.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `00a6b38589540ea9aadfead37e74548db7af4a08`.
- `source`: [Private EtherType 0x88B5 with three fixed messages on EP4.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Ufs/Mtu3Ecm.h)

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- MT6989 modem and IPC inventory

### Configuration {#cellular-configuration}

- No cellular integration selected.

### Procedure {#cellular-procedure}

- Identify the modem transport and service boundary.

### Development findings {#cellular-findings}

- No cellular integration selected.

### Completion criteria {#cellular-completion}

- Document transport availability before any service claim.

### Current limits {#cellular-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#cellular-next_action}

- Identify the modem transport and service boundary.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Board codec, DSP and speaker routing

### Configuration {#audio-configuration}

- No audio driver selected.

### Procedure {#audio-procedure}

- Trace the playback path and required power sequencing.

### Development findings {#audio-findings}

- Private AW ACF v1 contains 10 CRC-checked sections, including two monitor sections. Both Android monitors enabled. Android reports DC protection disabled. No XNU amplifier output.
- MT6989 plus MT6681 and two AW882xx smart amplifiers on the Android device. Preserve board-specific ACF, monitor, temperature, excursion and current protections before enabling output.
- No audio driver selected.

### Completion criteria {#audio-completion}

- Demonstrate controlled output and stream teardown.

### Current limits {#audio-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#audio-next_action}

- Trace the playback path and required power sequencing.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`device-verified`

Components: `MtkCpuFreq`.

### Hardware and dependencies {#power-inputs}

- Battery gauge, charger, thermal and CPU clocks

### Configuration {#power-configuration}

- Old fixed frequency requests are disabled.

### Procedure {#power-procedure}

- Map power domains and sensor interfaces before enabling policy.

### Development findings {#power-findings}

- The host can convert a measured MCU row using chip-specific Android coefficients. Invalid channels are reported separately.
- Optional --lab-meters reads fixed MT6989 SPM, CPU firmware and MCU LVTS offsets only for specific ECM requests. Host-checked register offsets.
- All 32 LVTS coefficients matched the Android driver. F46bn sampled 16 valid MCU channels at 32.539 to 38.961 C under XNU. No clock changes.
- Android has three mtk-cpufreq-hw policy domains \(0, 4, 7\) and four MT6989 LVTS windows. MT6991 offsets and raw calibration do not transfer.
- Keep the MTK watchdog mode and length. Early sparse Data boots share the original renewal counter, deadline and minimum 10 s interval between I/O and launchd.
- Old fixed frequency requests are disabled.

### Completion criteria {#power-completion}

- Verify telemetry, thermal response and resume separately.

### Current limits {#power-limits}

- F46an inherited requests of 1014000, 702000 and 1274000 kHz, state 3 per domain. F46bn PMU samples are short observations. F46bw verified a bounded CPU4-6 vote and thermal rollback. No production governor or resume.

### Next action {#power-next_action}

- Validate longer sustained operation across the full graphics window at comparable starting temperatures.

### Evidence {#power-evidence}

- `device`: [K70U-F46cb/boot.lab.bin. Requests 1118/1014/1404 MHz held 150.225 s. Restored 1014/702/1274 MHz. 240 USB readings at 30.107 to 47.902 C, 32 unavailable. Minimum raw count 15161.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `d172d55c9fe3dc032e5b7a5c3d15216a0700cd9e`.
- `device`: [K70U-F46ca/boot.lab.bin. Timed vote failed after 88.020 s. Sensor 3 VALID stale at raw 15608. Phase 4 restored 27. USB LVTS 235 valid samples at 27.371 to 42.964 C, 37 unavailable.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `e699f6755536fa07e19c7e4cdc118f3c42042602`.
- `device`: [K70U-F46bz/boot.lab.bin. CPU4-6 vote 39 held 149.496 s, restored 27. First conversion pending before admission. USB LVTS 16 channels, 230 valid readings at 27.344 to 44.465 C, 42 invalid.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `062348a3538deb197d404e6de17c5231b780daeb`.
- `device`: [K70U-F46by/boot.lab.bin. CPU4-6 vote 39 held 150.202 s, restored 27. USB LVTS 16 channels, 221 valid readings at 25.832 to 43.201 C, 51 invalid.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `d7d576f55c3ee5579519cdb7713f06497944c749`.
- `device`: [K70U-F46bx/boot.lab.bin. CPU4-6 vote 39, request 1014000 kHz, restored to 27 after 149.998 s by timer. LVTS 16 channels, 242 valid readings from 25.592 to 41.588 C and 30 invalid readings.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `fc24a5ee13fe7b7424f74fc69bfb38ca2c775df3`.
- `device`: [K70U-F46bw/boot.lab.bin. FDVFS 27 to 47 for 103.865 s. LVTS sensor 3 valid at raw 14999 triggered rollback to 27. USB measured 33.412 to 50.450 C.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `10f1e41de62337e82c80159b74783f02876d86e1`.
- `device`: [K70U-F46bt/boot.lab.bin. All eight PAC checks passed. FDVFS mode 3. CPU4 vote 27 to 47, then restored on LVTS sample guard. Later PMU samples for cores 4 to 6 were 688 to 707 MHz.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4a79dce88bd18a2151db0cab050edcbe6e25dc0c`.
- `device`: [K70U-F46bn/boot.lab.bin. LVTS groups 0 through 3 returned 16 valid readings at 171-184 s. Range 32.539 to 38.961 C.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py lvts0 --lvts-cal CAL</code>. Revision: `393710b99a4a34cae7347b7010fa070de511ff75`.
- `device`: [K70U-F46an/boot.lab.bin. Read three CPU LUT heads and 16 valid MCU LVTS channels via USB. Host conversion using local trims gave 34.813 to 37.576 degrees C. No clock or trip writes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ec4ccd0b061763b0c0bdb5aceb8337b2d0afc912`.
- `host`: [Checked MT6989 channel routing, calibration mode and measurement conversion. All 32 calibration coefficients also matched a local Android replay.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>c++ -std=c++17 kits/rothko/test_lvts.cpp -o test-lvts &amp;&amp; ./test-lvts</code>. Revision: `ae96289ded96aa8b54185e9fcf0530a6f77521ac`.

## Image assembly {#packaging}

`host-verified`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- External iPhone profile and K70U firmware adapter

### Configuration {#packaging-configuration}

- The F43b path uses strict\_fileset.py, fileset\_volume.py --f43 and lab\_sign.py. Offline probes are kept under scripts/legacy.

### Procedure {#packaging-procedure}

- Check the pinned profile, strict 24B156 closure, matching F43 marker and the firmware version. Keep keys and images outside the checkout.

### Development findings {#packaging-findings}

- --lab-gpu-pair sets ROTHKO\_LAB\_GPU\_PAIR only for the existing release lab. No extra firmware, boot arguments or partition inputs.
- F46bl adds a read-only /usr/libexec union before publishing the launch cache. Rebuild the private addon to select /usr/libexec/dropbear. The server, shell, authorized key and trust module format are unchanged.
- The timed builder stages the N12 panel extension under an explicit option. The default build retains the existing frame trigger.
- The iPhone Linux builder selects the lab archive and optional HID and USB owner inputs. F46bi passed strict prelink. The default package.sh path is still unavailable.
- Include 0041 to preserve existing Data directories and DarwinDirectory recordStore when reopening the same provider.
- Stage Mtu3Ecm.h only in the live lab composite profile.
- The G4 experiment includes the existing verified G3 path and the timed transport probe.
- Build a 262144-block seed using the same sparse format as the 512 MiB profile.
- For --ram-var-mib 512, generate the 131072-block APFS seed with ROTHKO\_SPARSE\_VAR. Default 128 MiB is unchanged.
- Add 0040 to the development cache trace after 0039.
- Apply 0039 after 0038 in the development cache trace. Keep panic handling and spin timeouts unchanged.
- Stage the G3 cache header across incremental builds. Only --small-reads enables its code and allocation.
- Allow an intermediate 192 MiB --ram-var-mib and exercise its final logical block.
- --ram-var-mib selects 128 or 256 MiB. mkapfs and apfsck still run on the fresh image and only nonzero seed pages are embedded.
- Permit G3 and live ACM for timed graphics windows through 300 seconds.
- Add optional --small-reads to the short live G3 experiment and include 0038 launchd latency after the mapping trace.
- The compiled 24B156 CPU entry calculates the 128-byte target offset before the two CVAC loops and stores the initial phase after them. Check both operations in order.
- --cpus accepts 2, 4 or 8 in F46. More than two requires measured DRAM and the new kernel probes.
- Live USB and G3 support timed transport builds through 300 seconds. The live mode skips the early reset.
- In-house F44 only. Require the gated transport probe for ACM. Non-unique 1209:0001 is for private testing only and must never ship.
- --lab-transport-probe requires F44 fast reset. Request a CRC reset before publishing media after the capability sample.
- --lab-dram-12g requires the F46 dual-core high window. Replay on the original F46s ADT changed only chosen/dram-size and rejected five malformed or already corrected inputs.
- F46s keeps the 2-core handoff with a 240 s graphics window and the 0036 cache clean.
- F46r pairs --dual-core with an 80 s graphics window, fast reset and the F46q storage probes.
- F46q selects 0035 with the F46p single-core display and touch package, retaining 9838ebd trace budgets.
- F46p requires --fast-reset --graphics-seconds 420 --cpu-compositor and the same strict 214 plus 50 branches.
- 0034 changes diagnostic sampling only. Both F46o tests use 112539c without 0034.
- F46o adds 0033 to the selected series and the arm64e patch resolver. Keep 214 base and 50 HID branches.
- F46n uses the F46m --focal-hid package recipe and extends the host decoder for 16-byte headers and grid peak samples.
- F46i 24116376 native and 93618176 prelinked bytes, 214 branches, local AVB verified 49881088 bytes.
- The patch resolver now requires the secondary MMU trace after the Setup census. All 131 steps apply in order.
- F46i opt-in guarded start requires the timed CPU compositor build.
- F46h prelink 93618176 bytes, 214 branches checked, zero missing and stubbed. Local AVB verified 49872896 bytes.
- F46h stages the SPI6 header only on request and retains all existing compositor dependencies.
- F46g native 24115376 and prelinked 93618176 bytes, 214 branches, local AVB verified 49872896 bytes.
- F46f native 24115200 and strict 93618176 bytes. All 214 branches matched. Local AVB verified 49872896 bytes.
- F46e2 native 24115096, prelinked 93618176, no unresolved references or stubs. Verified 214 branches and local AVB covering 49868800 bytes.
- F46e was built only. Combine SMP and late sampling for the next device run with F46e2.
- F46d local AVB verified 49868800 bytes. Strict cloud kernel 93618176 bytes. 214 branch targets preserved.
- F46e requires SMPRESET and the matching kernel boot argument before dual-core assembly.
- F46c strict prelink, 214 targets, local AVB verified 49864704 bytes.
- F46d cloud incremental build uses 210 seconds and the source audit. Kernel size 24114856 bytes.
- The optional --dual-core entry requires a matching memory profile and secondary boot markers.
- F46b 24113920 native and 93618176 strict. Matching local and remote body digests. AVB verified 49864704 bytes locally.
- F46b cloud prelink 93618176 bytes with no unresolved or stubbed references and 214 matching branches. Unsigned body 49848320 bytes.
- F46a kernel feb181d, strict 93618176 bytes, no missing or stubbed references. AppOS argument checked at 49507ea, AVB verification 49864704 bytes.
- F46a final AppOS check accepts window-auto=0 only in the span profile. Incremental repeat used cached kernel headers and objects.
- F46a ADT 16372 bytes within 16 KiB, prior 384/512 MiB controls 16168 bytes each. No change to AppOS alignment.
- F45t host media staging, trace replay and block I/O tests passed.
- F45s native 24096120 bytes. Strict 93618176, zero unresolved or stubbed references. 214 branch targets match F45p. AVB verified 49856512 bytes.
- F45s resolved 123 patches with the pinned 24B156 profile.
- F45r reused the strict F45p kernel with zero unresolved or stubbed references. AVB verified 49856512 bytes.
- F45r reuses the F45p strict kernel. Only the requested allocation size changed between the parsed 16168-byte handoffs.
- F45q reused the strict 93618176-byte F45p kernel with zero unresolved and stubbed references. AVB verified 49856512 bytes.
- F45q uses the strict F45p kernel from 4319eb4. Only the chosen size value differs between the two parsed 16168-byte device trees.
- F45p native 24095872 bytes. Strict 93618176, zero unresolved or stubbed references. 214 branch targets match F45o. AVB verified 49856512 bytes.
- F45p host staging, block transport and trace tests passed.
- F45o native 24095560 bytes. Strict 93618176, zero unresolved or stubbed references. 214 branch targets match F45n. AVB verified 49856512 bytes.
- F45o resolved 122 patches and replayed the dual-process receiver probe.
- F45n native 24095512 bytes. Strict 93618176, zero unresolved or stubbed references. 214 branch targets match F45m. AVB verified 49856512 bytes.
- F45n resolves 122 patches and pins the new layout export.
- F45m native 24095336 bytes. Strict 93618176, zero unresolved or stubbed references. 214 branch targets match F45l. AVB verified 49856512 bytes.
- F45m resolved 122 patches for the extended trace.
- F45l native 24095144 bytes, strict 93618176 with no unresolved or stubbed references, 214 targets match F45k. AVB verified 49856512 bytes.
- F45l resolved all 122 patches with the spawn layout checks.
- F45k native 24094976 bytes. Strict 93618176, zero unresolved or stubbed, 214 targets match F45j. AVB verified 49856512 bytes.
- F45k resolved all 121 patches.
- F45j native 24094696 bytes. Strict 93618176, zero unresolved or stubbed. 214 targets match F45i2. AVB verified 49856512 bytes.
- F45j resolved 121 patches including 0018-lsd-exit.
- F45i2 native 24093424 bytes. Strict 93618176 bytes, zero unresolved or stubbed. 214 branch targets match F45i. AVB verified 49848320 bytes.
- F45i2 resolved all 120 patches at 553cc16.
- F45i native 24092448 bytes. Strict 93618176, zero unresolved or stubbed. All 214 branch targets match F45h. AVB verified 49844224 bytes.
- F45i resolved 120 patches including the development-only context probe.
- F45h native 24091504 bytes. Strict 93618176, zero unresolved or stubbed. All 214 branch targets match F45f. AVB verified 49844224 bytes.
- F45h resolved 120 patches. Host 24B156 ABI, layer and bounds checks passed.
- F45g native 24092848 bytes. Strict 93618176, zero unresolved or stubbed. 213 direct native branches unchanged. Legacy setPowerState via original vtable target verified. AVB verified 49844224 bytes.
- F45g updated source resolved 120 patches, host trace replay passed.
- F45g resolved 120 patches. Host ABI and layer checks passed.
- F45f native 24091008 bytes. Strict 93618176, zero unresolved or stubbed, 214 native branches, AVB verified 49844224 bytes.
- F45f retained 120 patches and the generated 379-slot Legacy ABI.
- F45e native 24073904 bytes. Strict 93618176, zero unresolved or stubbed, 214 native branches, AVB verified 49840128 bytes.
- F45e patch 0017 replays in the original 120-patch series without a new binding.
- F45d native 24073632 bytes. Strict 93618176, zero unresolved or stubbed, 214 native branches, AVB verified 49840128 bytes.
- F45d updated patch 0017 in the existing 120-patch chain. No changes to the driver binding list or fileset layout.
- F45c native 24072856 bytes. Strict 93618176, zero unresolved, zero stubs, AVB verified 49840128 bytes.
- F45c retained strict fileset and owner trust inputs with no new GPU plug-in.
- F45b 24072208 bytes native, 93618176 strict, zero unresolved or stubbed. Two new native IOGPUFamily branches. AVB verified 49836032 bytes.
- The 24B156 kernelcache matched the diting accelerator manifest. CPU mode stages only the native IOAcceleratorES bindings and the discovery subclass.
- F45a native 24067856 bytes. Strict 93601792 bytes with no unresolved or stubbed references. All 212 original branches unchanged from F44z. AVB verified 49836032 bytes.
- The 24B156 resolver applied 120 ordered patches for arm64e 4096 bytes.
- F44z strict 93601792 bytes, zero unresolved and zero stubbed, 212 original branches. Only directly inherited stop and free removed after timer lifecycle overrides.
- F44z display test checked the original vsync binding, 379-slot manifest and client list location for 24B156.
- F44y native 24066504 bytes, strict 93601792 bytes, zero unresolved and zero stubbed. AVB verified 49831936 bytes.
- F44y 24B156 patch replay includes 0016 for the selected arm64e 4096-byte target.
- F44x 93601792 bytes strict with zero unresolved or stubbed. 206 original IOMobileGraphicsFamily and 8 IOSurface branches. AVB verified 49831936 bytes.
- The staged arm64e archive built with the 379-slot legacy ABI checks. Device publication is a separate check.
- F44w used the strict F44v fileset unchanged, 93536256 bytes with zero unresolved or stubbed. Local AVB verified 49803264 bytes.
- K70U-F44w/boot.lab.bin reuses F44v strict fileset with no unresolved references or stubs. AVB verified 49803264 bytes.
- F44v 23980160 native bytes. Strict 93536256 bytes with zero missing and zero stubs. AVB verified 49803264 bytes.
- The 118-patch resolver selects arm64e, 4096 bytes and 24B156. Device qualification separate.
- F44u 23979352 native bytes. Strict 93536256 bytes with 0 missing and 0 stubs. AVB verified 49803264 bytes. Seven IOKit observation paths confirmed in the native build.
- The 117-patch resolver and host trace fixture passed. Strict image verification remains a separate step.
- F44t 23978304 native bytes, 93536256 strict bytes with zero missing and zero stubbed. AVB verified 49799168 bytes.
- Uses the same --boot-frame, --graphics-seconds 25, --fast-reset, owner media and source crypto configuration.
- F44s 23978512 native bytes, 93536256 strict bytes with zero missing and zero stubbed. AVB verified 49799168 bytes.
- No new boot arguments or firmware components.
- F44r native 23978008 bytes and strict 93536256 bytes with zero missing and zero stubbed. Physical probe instructions and data location checked in both. AVB verified 49799168 bytes.
- F44r retains the signed F44 format, 384 MiB request and volatile Data. No firmware binary edits.
- F44q 23977352-byte native kernel and 93536256-byte strict fileset with zero unresolved and zero stubs. AVB verified 49795072 bytes.
- Only --boot-frame selects the panel path. No packaging or trust changes.
- F44p signed boot\_b with 23977176-byte native kernel, strict 93536256-byte fileset, zero unresolved and zero stubbed.
- F44p carries the F44o optional display flag and 25 s sampling configuration.
- F44o signed boot\_b with 23960504-byte native kernel, strict 93536256-byte fileset, zero unresolved and zero stubbed.
- Strict F44o 93536256 bytes, zero missing and zero stubbed. Local AVB verification 49795072 bytes.
- F44n strict fileset with 0 unresolved references and 0 stubs booted after local AVB verification.
- F44n native 23942800 bytes and strict 93536256 bytes. Zero unresolved and zero stubs. Local AVB verified 49795072 bytes.
- Decoder includes the Apple KeyStore daemon. No bundle or key changes.
- Static launch job inspection does not alter the volatile startup layout or any image.
- No change to image format or signing inputs. The timer duration is a build-time option.
- F44m preserves the 384 MiB request and 32 MiB RAM Data. AVB covers 49790976 bytes. Strict fileset again has zero unresolved references and zero stubs.
- No image layout change. F44m preserves --trust-media --audit-crypto source --ram-var with optional --fast-reset.
- F44l retained the same strict fileset size, AVB coverage and 384 MiB allocation. No runtime evidence yet of an immediate reset.
- The existing --fast-reset option still requires source crypto, owner media and a volatile RAM volume.
- F44k used the gated public state query, 384 MiB memory request and opt-in reset pilot. Strict prelink remained at zero unresolved references and zero stubs.
- Existing RAM volume, HS-G1, VerifiedRoot owner policy and AVB layout are retained.
- The native Linux build completed with the 24B156 sysctl handler and source crypto.
- F44j AVB covered 49790976 bytes. Strict fileset 93536256 bytes with no unresolved references or stubs.
- The diagnostic ENTRY record now includes the main executable header for offline address correlation. The image layout is unchanged.
- K70U-F44i/boot.lab.bin kept the F44h strict fileset. Only the extra darwinboot-memory-size ADT property changed in the handoff.
- The extended --spawns inspection only reads existing local OS inputs. It leaves the signed handoff and var seed unchanged.
- F44i reused the exact F44h strict fileset, 0 missing and 0 stubbed. Verified the signed AVB extent of 49786880 bytes.
- K70U-F44h/boot.lab.bin used the default DarwinBoot window and a 93536256-byte strict fileset, zero missing or stubbed references and a verified 49786880-byte AVB extent.
- F44h retains the same source-crypto profile, local RAM layout and signed boot-only format.
- K70U-F44g/boot.lab.bin retained the 93536256-byte strict fileset and 49786880-byte AVB extent. Storage class sizes match the 24B156 original.
- The F44g diagnostic build keeps the same trust-media and volatile Data inputs.
- K70U-F44f/boot.lab.bin passed local AVB verification over 49786880 bytes with zero missing or stubbed references in the 93536256-byte strict fileset.
- The F44f timing patch is selected by the existing trust-media kernel profile and leaves boot image layout unchanged.
- K70U-F44e/boot.lab.bin passed local AVB verification over 49786880 bytes, with a 93536256-byte strict fileset and zero unresolved references or stubs.
- F44e reuses the staged blank APFS pages and local ADT. The native kernel includes the RAM provider and upstream trust checkpoint.
- K70U-F44d/boot.lab.bin, 93536256-byte strict fileset, zero unresolved references or stubs and 49782784-byte verified AVB extent.
- The user table geometry is selected only for the owner-trust diagnostic kernel.
- K70U-F44c/boot.lab.bin contains the empty RAM APFS pages and a local directory layout. Verified the signed 49778688-byte payload.
- The blank APFS volume is generated at build time. Seed metadata is added locally before signing. No archive or filesystem is tracked.
- K70U-F44b/boot.lab.bin used a 23836376-byte native kernel and 93519872-byte strict fileset. AVB verified the signed 49811456-byte payload.
- The source build rejects a reordered or incomplete patch sequence.
- F44b keeps the f44 header and adds WDT, FCNTL and SYSIO markers.
- K70U-F44/boot.lab.bin used a 23834480-byte native kernel and 93519872-byte strict fileset with zero unresolved references and zero stubs.
- The existing 246-entry Data seed lacks six of the directories created by the reference seed builder. Keep the archive outside the boot image.
- fileset\_volume.py --f44 and lab\_sign.py use the f44 header while retaining independent F43 input validation.
- The F44 trust build keeps source crypto and the F43b SystemOS checks.
- The UFS archive builder compiles the C verification sources with the startup record and the C++ transport with the IOKit record. Historical hook scripts are outside the build.
- F43b used a 23826200-byte native kernel and a 93519872-byte strict fileset with zero unresolved references and zero stubs. The signed boot artifact was 49807360 bytes.
- The existing F43b fileset produced a 49790976-byte unsigned body in a separate host packaging check.

### Completion criteria {#packaging-completion}

- Reproduce a complete iPhone package with tracked inputs.

### Current limits {#packaging-limits}

- F46bn verified the packaged 12 GiB SMP image. F46bq-r2 verified the existing opt-in lab SSH service and mobile shell. No general service launch policy is implied.

### Next action {#packaging-next_action}

- Require the same strict prelink and image checks on any future kernel build.

### Evidence {#packaging-evidence}

- `device`: [K70U-F46bm/boot.lab.bin. All 12 spawns passed image activation. Pre-signature MAC error was zero. Launch constraint violation during process\_signature. No SSH session.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/window_summary.py PMSG</code>. Revision: `546f4e602f68042563594bf09748f262739ac106`.
- `device`: [K70U-F46ab/boot.lab.bin. Verified decompressed 8-core arguments, 12 GiB DRAM description and matching first three firmware blocks.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `fbbfaa2b7f8767e733f62ea70b5577accd45d276`.
- `device`: [K70U-F46x/boot.lab.bin. All 264 strict branches. 18 matching IIG copies and 10 compiled per-core slot calculations. Payload cpus=8 verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `280d779b7531ecabf11ca07488757f4f7b2afeb4`.
- `device`: [K70U-F46w/boot.lab.bin. All 264 bindings, 18 IIG copies matched. Signed 24B156 dual-core G3 and ACM trial.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c556158d5997ef60fd47574beb9d242365a78639`.
- `device`: [K70U-F46v/boot.lab.bin. 18 identical IIG copies and 264 strict branches. Only the private lab build opts into ACM.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6f1a0505256cf6561ca64731ba4bd8d2f646422e`.
- `device`: [K70U-F46u/boot.lab.bin. F44 early probe. 18 IIG copies matched. 0 missing, 0 stubs, 264 bindings.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `3b6841cddfbb9e67134521376e1793396495aaea`.
- `device`: [K70U-F46t/boot.lab.bin. Only ADT dram-size changed in the expanded F46s payload. Retained all 264 bindings and verified AVB.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `18cfa4f40b03b3d8c1d88a7614c0f831fc6e50f8`.
- `device`: [K70U-F46s/boot.lab.bin. Two cores, 240 s. Native 24149776, strict 93634560, zero unresolved or stubbed references, all 264 branches unchanged.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `85b869b8670bd922fca6366dc0d20d9061f984aa`.
- `device`: [K70U-F46r/boot.lab.bin. Two cores, 80 s. Native 24149128, strict 93634560, zero unresolved or stubbed references, all 264 branch bindings unchanged.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `305d7b86d6218ed7d5bbff1553a3d5562d173e2d`.
- `device`: [K70U-F46q/boot.lab.bin. Native 24149224, strict 93634560, no unresolved or stubbed references. All 264 bindings identical to F46m. AVB verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `170b8fe8e2c861ff42f307508c3ab604d27d3998`.
- `device`: [K70U-F46p/boot.lab.bin. Native 24147344, strict 93634560, zero missing or stubbed references, same 264 branch bindings as F46m. AVB verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50261b3d0fb08f37c1b27cfb2a294d44de1733e1`.
- `device`: [K70U-F46o/boot.lab.bin. Native 24147224, strict 93634560, zero missing or stubbed references, 214 base and 50 IOHIDFamily branches identical to F46m. AVB verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46n/boot.lab.bin. Native 24147088, strict 93634560, no missing or stubbed references and identical 264 branch bindings to F46m. AVB verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5c5a3f69e4b510451de7bb8cec8f06d7094cd41e`.
- `device`: [K70U-F46i/boot.lab.bin identified FT3683 on SPI6 and launched Setup. No HID test yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `host`: [Patch order and apply passed on arm64e.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `ea0193d1d465975408bb4cbdbe0db929357a5e72`.
- `host`: [130 patches applied. Host trace, display, SPI6 power and handoff tests passed. Phone verification pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `device`: [K70U-F46h/boot.lab.bin. The owner observed iOS UI on the physical panel. No interaction yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a04eb88e7041606ad87bb318b23c513034c3634a`.
- `host`: [SPI6 FIFO read packets and synthetic regulator state checks passed. Trace and handoff tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>zig c++ -std=c++17 -Wall -Werror kits/rothko/test_focal_spi.cpp -o TEST &amp;&amp; TEST</code>. Revision: `4bc19e5bc46433a2eebd6bcd512b133573450648`.
- `device`: [K70U-F46g/boot.lab.bin. Repeated hardware triggers from backboardd. Possible home indicator observed. Touch and full panel presentation still unverified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `300bd607557e13685d876b0adbe3a8a5f72eb835`.
- `device`: [K70U-F46f/boot.lab.bin. backboardd SIGBUS after first selector 4, before validation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e9c09ead9376fa5d6b8f408170f166a8348f00f1`.
- `device`: [K70U-F46e2/boot.lab.bin. First three accepted BGRA requests and SpringBoard main loop. No display commit yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `host`: [128 patches applied to the pinned 24B156 tree. Host trace checks through 300 seconds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `device`: [K70U-F46d/boot.lab.bin. SpringBoard progressed beyond the LaunchServices synchronous receive between 192 and 197 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [127 patches applied to pinned iPhone XNU. Synthetic SMPRESET decoder test passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `84d71f3ebe09dc532258835220f8c987ea21d912`.
- `device`: [K70U-F46c/boot.lab.bin. CPU1 step 3, only CPU0 timer advanced.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `host`: [Native arm64e kernel built on the persistent builder.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/build-iphone-linux.py DEPS OUT --trust-media ANCHOR --audit-crypto source --incremental --ram-var --fast-reset --graphics-seconds 210 --boot-frame --mobile-display --cpu-compositor</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [Synthetic timer, SGI and PSCI trace checks passed. CPU1 runtime not yet established.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `device`: [K70U-F46b/boot.lab.bin. 197 directories, 128 MiB Data. Same SpringBoard synchronous receive from 32 to 105 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `host`: [RAM last block, overflow, three read-only providers, cache collisions, failed fills and reset passed. 197-directory metadata round trip and 29216-byte ADT verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `device`: [K70U-F46a/boot.lab.bin. Measured 2496 MiB usable with stock jetsam. lsd survived through 85 s. No compositor frame observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `49507ea3ed5369e1728db25124eddf711d5bc4f3`.
- `host`: [Native rebuild skipped bootstrap, preserved startup.o timestamp and linked 24097504 bytes. No claim of byte identity.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python3 scripts/build-iphone-linux.py DEPS WORK --incremental --trust-media PUBLIC_ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 85 --boot-frame --mobile-display --cpu-compositor -j 32</code>. Revision: `3c25cdbd18dbaf96d58547794bd5457346dbebd0`.
- `host`: [125 patches applied. RAM Data block tests and synthetic 64-bit EFI map trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `e569690be8e23df7d1ba9feab0a1f592b497eb58`.
- `host`: [Actual seed and storage paths tested for holes, multi-page writes, partial allocation failure, cleanup, last block, overflow, short buffer and read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `985b51fe0ba6b843007eedbbb99b8c9e6232551d`.
- `device`: [K70U-F45s/boot.lab.bin. Confirmed lsd above its 16 MiB active soft limit while the system was below its soft page threshold.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `host`: [Synthetic trace replay passed for limits including signed -1, priority, available pages, high-water selection and pressure thresholds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `device`: [K70U-F45r/boot.lab.bin. No F44 start in returned pmsg. Neither larger request produced a usable XNU trace.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `2914566ebe0bb4c7b205904b1c0112c469acd106`.
- `host`: [384 and 512 MiB handoffs compared with all other fields identical. Rejected 768 MiB and invalid sizes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 512 --ram-var LAYOUT.json ...</code>. Revision: `2914566ebe0bb4c7b205904b1c0112c469acd106`.
- `device`: [K70U-F45q/boot.lab.bin. No F44 start in returned pmsg. Allocation failure cannot be confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `66d3c8276adcad60b0348fdd76e47acdffa1f7f0`.
- `host`: [Compared parsed ADTs with the 384 MiB handoff. All other properties identical. Invalid sizes rejected. 28 handoff reads checked.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 768 --ram-var LAYOUT.json ...</code>. Revision: `66d3c8276adcad60b0348fdd76e47acdffa1f7f0`.
- `device`: [K70U-F45p/boot.lab.bin. Lsd reached CSStore garbage collection and two high-water kills under the 384 MiB allocation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `host`: [Compiled the actual fetch path and tested hits, collision, failed fill, reinitialization, bounds, RAM access and three read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `device`: [K70U-F45o/boot.lab.bin. Observed a transient synchronous container lookup before LaunchServices registration.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `host`: [Verified independent sequence numbers, receive filtering, thread identity and stack deduplication for lsd and SpringBoard.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `device`: [K70U-F45n/boot.lab.bin. Volatile lsd directory created. Both lsd and SpringBoard first threads waiting for Mach receive.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `host`: [Trace replay passed including exact RAM completion, namei result classes and path component boundaries. New export compared to the original 22 rows.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `device`: [K70U-F45m/boot.lab.bin. Registration work in progress, no evidence of synchronous reply through sample 92.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `host`: [Trace replay passed at 55, 80 and 110 seconds, including the ten reload cap and new lsd records.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `device`: [K70U-F45l/boot.lab.bin. lsd relaunch loop cleared, LaunchServices synchronous reply pending at cutoff.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `host`: [Compiled actual import branch with distinct throttle, KQ limits and memory cap. Native fallback, copyin failure and trace replay passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `device`: [K70U-F45k/boot.lab.bin. Earlier exits, no lsd observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `host`: [Host replay verified first sender retention, zero and oversized stack counts and unsigned 32-bit text offsets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `device`: [K70U-F45j/boot.lab.bin. Twelve matching SIGKILL exits in lsd. No external sender identified. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `host`: [Trace replay passed with 64-bit reasons, absent vs PID 0, ring rollover and per-PID isolation. No device claim from replay.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `device`: [K70U-F45i2/boot.lab.bin. The second context skipped the merge. LaunchServices synchronous reply pending at the 80 s cutoff. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `host`: [338030-byte replay passed, including both bypasses, comparator rearm, exact Setup path and receive stack deduplication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `device`: [K70U-F45i/boot.lab.bin. Seven matched gates with two backboardd context IDs. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `host`: [336187-byte trace passed. Five PC positions, rejection of occupied debug state, 64-bit flags and disarm verified in host simulation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `device`: [K70U-F45h/boot.lab.bin. SwapWait succeeded. Six samples with both tested update bits clear. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `host`: [335633-byte host trace, matched wait and cleanup states, ABI, masks, rectangles, format and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `device`: [K70U-F45g/boot.lab.bin. Early backboardd exits before matched render samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335633-byte trace with both call chains, state bytes, vtable rejection and 64-bit flags passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335489-byte trace, two independent update flags, 24B156 ABI, masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `d5ef74b84b1672110eceb7d209162eb6bc50b868`.
- `device`: [K70U-F45f/boot.lab.bin. Only Apple logo observed. Mode properties read, 0xf7 persisted. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `host`: [335404-byte host trace and 24B156 ABI, layer masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `device`: [K70U-F45e/boot.lab.bin. Only Apple logo observed. 0xf7 in five matched samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `host`: [24B156 arm64e 4K, 120 patches applied. 334493-byte host trace including simulated update frame and negative cases passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `device`: [K70U-F45d/boot.lab.bin. Native IOSurface initialization reply confirmed, no first frame. Automatic A. Paused for review.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `host`: [8ee3326, iOS 27.2.1 24B156 arm64e, 4096 byte pages, 120 patches applied.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `device`: [K70U-F45c/boot.lab.bin. 80 s complete. Earlier backboardd SIGKILL prevented selector 82 sampling. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `host`: [334373 bytes. Trace, error samples and both progress caps passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `device`: [K70U-F45b/boot.lab.bin. Passed the old polling point and opened IOSurfaceRoot, no compositor commit yet. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `host`: [CPU staging and negative configuration, packed frames, 333950-byte trace and reset tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `device`: [K70U-F45a/boot.lab.bin. QuartzCore waited for IOAcceleratorES. No compositor frame. Automatic return to A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `host`: [120 patches applied. 333830-byte synthetic trace passed including stack limits.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `device`: [K70U-F44z/boot.lab.bin. Active native clients with no observed vsync subscription. No swap. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `host`: [Pinned display and 320256-byte trace fixtures passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `device`: [K70U-F44y/boot.lab.bin. Native type 0 mobile client opened by backboardd. No recorded swap. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `host`: [119 patches applied. 318949-byte fixture, extended progress cap and reset retention passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `device`: [K70U-F44x/boot.lab.bin. Both services matched. Owner observed only the XNU Apple logo. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `host`: [Packed request and state tests passed. 316953-byte trace fixture. Linux media archive and separate AppleKeyStoreState arm64e audit passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python3 drivers/NativeKeyStoreEvents/test_closed_boundary.py</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `device`: [K70U-F44w/boot.lab.bin. Panel identity only. One dual-buffer XNU frame recorded. No compositor frame confirmed. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `host`: [Original 16116-byte ADT expanded to 16284. 16384 accepted in fixture, 16388 rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/check-iphone-adt.py DEPS DTB and fileset_volume.py --f44 --display-node --ram-var LAYOUT --window-mib 384</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `device`: [K70U-F44v/boot.lab.bin. Full 25 s sample. F44u trap not reproduced. Automatic Android A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `host`: [118 patches applied. 315436-byte synthetic trace decoded. Unknown path omitted.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `device`: [K70U-F44u/boot.lab.bin. Retained partial first attempt. Owner saw only the Apple logo. SpringBoard SIGTRAP. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and read-only boot timing inspection</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `host`: [117 patches applied. 315232-byte synthetic trace decoded. Role filter, unknown name, method limit and independent open passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `device`: [K70U-F44t/boot.lab.bin. Owner saw the Apple logo persist. One XNU submission, two verified layers. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and owner observation</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `host`: [Seven firmware paths, 21 refusals, five pulse cases, physical register order, trace and staging passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py, test_stage.py</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `device`: [K70U-F44s/boot.lab.bin. Qualified pair of overlays. START stopped, DSI\_EN did not read back. No drawing. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `host`: [Seven enable paths, 21 refusals, five pulse cases, handoff parity and trace tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `device`: [K70U-F44r/boot.lab.bin. Three identical snapshots, CON=0. No rendering. CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `host`: [116 patches, 28 reads, 21 refusals, 5 pulse states, two staging checks and 313323-byte trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_handoff.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and drivers/RothkoRamMedia/Test/test_handoff.py, test_trace.py, test_stage.py and test_panel.cpp</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `device`: [K70U-F44q/boot.lab.bin. DSIEND 1/1 at 650020 and 650019 ticks. No frame sent. User observed brief flash then black.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `host`: [17 rejected states, 3 pulse outcomes, mirrored pixel and boundary checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `device`: [K70U-F44p/boot.lab.bin. Command mode busy, layer identities and geometry validated. CHECKFB ready=0. Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `host`: [313323-byte synthetic trace passed. Runtime register state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `device`: [K70U-F44o/boot.lab.bin. GOP, SCANOUT and FBMAP passed. PANEL 0/0/0. 367400-byte first trace CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `host`: [12 rejected configurations, three pulse cases and frame bounds passed. Signed 24B156 image verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py, strict_fileset.py</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `device`: [K70U-F44n/boot.lab.bin. Two active UI processes, IOSurfaceRoot match, 367785 bytes retained CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `host`: [Incremental kernel build, local strict fileset and signed boot verification passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/build-iphone-linux.py DEPS OUT --trust-media ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 25 and strict_fileset.py</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `host`: [Synthetic trace 313323 bytes. Replay of 115 patches passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `4067c61a05cd9fe958c8ab8629c843bbfa325e68`.
- `host`: [733 jobs inspected. No dynamic readiness inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `075a08f909b866b7b19c8982733a319fe36054ef`.
- `host`: [313323-byte trace, timed/panic reset, retained CRC and 115-patch replay passed. Runtime process state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ac57b7a6a8d150634760d25c8b8db3003121fa65`.
- `device`: [K70U-F44m/boot.lab.bin. Positive event deliveries, SpringBoard syscall 128, PID 1 fstat64 at 8192, first trace CRC intact, A fallback 295 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `e8efc189e7d65320a5ee4cd21fed2ff01b7ee845`.
- `host`: [313165-byte host replay, mock PSCI request and 115 patches passed. Hardware reset latency pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `e8efc189e7d65320a5ee4cd21fed2ff01b7ee845`.
- `device`: [K70U-F44l/boot.lab.bin. First sample at 8192 retained, CRC OK, zero trailing bytes, Android A fallback 311 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f8a074f8ead8ba4ba60502173c0555a2a58031cc`.
- `host`: [313102-byte synthetic baseline and fast reset simulations passed with forced writer, 430-byte suffix and rolling slot cases.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `f8a074f8ead8ba4ba60502173c0555a2a58031cc`.
- `device`: [K70U-F44k/boot.lab.bin. PID 1 passed the previous abort and reached at least 9217 calls. SpringBoard activation candidate, no display confirmation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `972fe417e12e5b74d7b13330e8038d4c8b2da101`.
- `host`: [Synthetic 313070-byte baseline and isolated fast-reset pilot passed, including corruption and retry simulations. Device retention unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `972fe417e12e5b74d7b13330e8038d4c8b2da101`.
- `host`: [115 patches applied. Native kernel build succeeded. Runtime state lookup pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/patches/xnu/ios27/0012-public-state.patch)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `590651770fe2241a394f121d9de1dc67a12291d5`.
- `device`: [K70U-F44j/boot.lab.bin. RAMVAR 8/0/31, 81/81, call 2854 ENOENT then SIGABRT at call 2858.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba1e3c29e3f193ce48c6d27bba39524e0e6fa142`.
- `host`: [313070-byte synthetic trace and 114-patch replay passed. Signal path not yet tested on device.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ba1e3c29e3f193ce48c6d27bba39524e0e6fa142`.
- `device`: [K70U-F44i/boot.lab.bin. RAMVAR 8/0/31, 81/81, 22 successful PID 1 spawns then SIGABRT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [24 F44h matches, no new seed generated.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg SEED --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F44g/boot.lab.bin. 13/14 successful PID 1 spawns. Last entry 1367 workq\_kernreturn. No panic, PID 1 exit or service identity captured.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches selected for the existing iPhone profile.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `device`: [K70U-F44c/boot.lab.bin. SystemOS disk3s1, RAMVAR 4/2/0, 81/81, REGION 83/105/0. Signal 11 at the same unslid address as F44b.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local 24B156 cache address correlation</code>. Revision: `204bb98b5b36031f7a04cc34be42f3d2e0253e4f`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `device`: [K70U-F44b/boot.lab.bin, 966c370. HS-G1 104.86 MiB/s. ACCEPT, SystemOS disk4s1, DYLD\_FLAGS\_8. CALL \#520 syscall 536 returned 0. FAIL and REASON after \#646.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after Android A recovery</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Host resolver replayed 112 patches for arm64e 24B156 including the last two cache trace patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `device`: [K70U-F44/boot.lab.bin, kernel 83823b3, firmware 966c370. HS-G1 104.84 MiB/s, ACCEPT, SYS\_MOUNT\_OK /dev/disk1s1, DYLD\_FLAGS\_8, PID 1, 17/81 positive numbered reads, fcntl \#129 outstanding.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after boot_b header readback and Android A recovery</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `host`: [24B156. Found launchd configuration, log and run directories. The catalog lists 733 jobs. All eight sampled executables resolve to regular files.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `host`: [Repacked the existing F43b fileset offline. LZ4 49784632 bytes, ADT 14352 bytes, trust caches 97432 bytes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/fileset_volume.py --f43 DEPS DTB MANIFEST FILESET IMAGES SHIM FD OUTPUT.offline.bin</code>. Revision: `9b009c81644b5ebf4503e2c49729b5a8e42ee5ab`.
- `host`: [105 patches applied to pinned 4 KiB target.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py ../../work</code>. Revision: `283db29457000c331854b73c26fc0ac37ca938c0`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. B used the b17201 parent and init image and recovered to a successful A with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. Only boot\_b changed. b17201 init\_boot\_b and vbmeta\_b were retained. A recovered with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. The known b17201 init\_boot and lab parent replaced d02. Only boot\_b, init\_boot\_b and vbmeta\_b changed. A recovered with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17208/boot.lab.bin returned L:00002d02. Only boot\_b changed. The display helper ran after XNU platform init and A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. Read back the adapted Mach-O and 369 chain starts from boot\_b. Six loader length records match. A restored with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. Only boot\_b changed. The matching B loader length occurred six times. A recovered with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra boot\_b b17202 recorded X:425b7001 at EL1 through the XNU entry and boot\_args loads. Intentional return before MMU. Automatic fallback to A succeeded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/entry-b17202.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' | python scripts/legacy/banner_evidence.py /local/K70U-b17202/boot.lab.bin /local/clean-native.macho</code>. Revision: `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.
- `host`: [Native-only MH\_EXECUTE, 23760648 bytes, 18 segments and 27 load commands. No boot image.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- UEFI handoff and kernel progress markers

### Configuration {#diagnostics-configuration}

- F43b uses the F43 media tag and DEVELOPMENT BootTrace.cpp counters. The original entry experiments are archived in scripts/legacy.

### Procedure {#diagnostics-procedure}

- Assign a source revision and artifact name to every captured boot stage.
- On F46ap and newer, use usb\_debug.py watch --processes --health for live counters alongside ACM. F46aq adds --smp and firstio. Summarize the two host streams with usb\_summary.py ACM WATCH. The ACM listener tolerates device removal during disposal after the end marker. check\_smp.py accepts 80, 120, 240 or 300 second CRC trials.

### Development findings {#diagnostics-findings}

- check\_offscreen.py --air --pair checks ordered GFIRST and GQUEUE extracts of 168 and 480, distinct markers and independent sync values, including USB matching and repeat validation.
- F46bj recorded 263 xpcproxy spawns. Trace the owner service at name lookup, permission checking, first read and image activation.
- The Windows ACM monitor now admits SSH and button events as well as DSILIGHT. The USB summary test decodes all three event groups.
- F46bi matched the faulting instruction to copyinstr + 0x38 in the SSH probe. a3890e2 supplied the length output. Patch replay passed, pending device verification.
- SMPTICK records the local timer state at the latest IPI for each core.
- The WinUSB client supports a bounded read timeout for interleaving synchronous USB reads and writes.
- csf\_inventory.py reports CSF section spans from private input without exporting firmware contents.
- Separate VST provisioning mode and cumulative VRD/VWR blocks from the MTU3 stream.
- Decode NIP NIN NOU NDR VST VRD VWR and VFL in the lab transport record.
- Use a high-resolution host counter for ECM timings and distinguish repeated captures by timestamp and actual frame number.
- scripts/entry/usb\_debug.py uses WinUSB on the ECM interface. Check cookie, frame, offsets and length before producing a PNG.
- Opt-in ACM plus ECM composite with fixed ping, status and RGB565 preview requests. Decode EAL ERQ ETX EBD EFB on exit.
- Allow Windows COM enumeration to catch up with removal on ACM disposal. Rethrow errors on a port that remains present.
- Distinguish decreasing counters from a flat final pair without changing the strict SMP acceptance criteria.
- Summarize adjacent successful presentation intervals separately for frames with and without recorded readback. Exclude sequence gaps.
- Decode CRX and CTX connected lanes separately from active LRX and LTX. G4GOOD follows successful readback.
- Report peak VARPAGES and the largest observed NOSPACE count with first time since boot.
- Alternate live CPU slots to leave TX space for VARPAGES. Preserve both pmsg samples. IOFEED identifies ACTIVE renewals caused by SystemOS progress.
- VARPAGES reports installed 4 KiB blocks and logical capacity in pmsg, with the call and installed count also sent over ACM. Maximum 72 samples.
- Record liveactivitiesd receive sequence and first-thread frames. Sample chronod and liveactivitiesd every 20 s. Trace ENOSPC counts without pathnames.
- F46ae delivered the final live WINDOW before USB removal. Allow Windows to lose the COM device during disposal.
- 0039 takes one bounded kernel backtrace on ticket lock timeout or negative vnode use count. Report the failing CPU and advisory owner CPU or vnode tag and type. Never stream raw kernel data.
- window\_summary.py also groups observed SSH startup stages, signature inputs and decoded exits. It counts accepted key press/release pairs independently of touch reports and failed submissions.
- Summarize CRC, elapsed window, sampled nonblack frames, Setup PIDs and HID bounds independently in window\_summary.py.
- Verify 80, 240 or 300 s SMP windows. Retain 72 per-CPU snapshots and sample every 128th late presentation through frame 16384.
- Time PID 1 system calls over 250 ms. Track small transport hits independently of policy page hits. Host lowers DTR after the final WINDOW line.
- The compiled 24B156 CPU entry calculates the 128-byte target offset before the two CVAC loops and stores the initial phase after them. Check both operations in order.
- Separate budgets for 64 CPU summaries, 64 samples per requested CPU and 8 handoff transitions per secondary. Preserve older two-core decoder.
- --live-acm sends numeric progress for RELOAD, SYSIO, FTHID, ACTIVE, CPUS, WINDOW and MCOMMIT after DTR. Best effort with no application payloads.
- --lab-acm tries USB2 device-mode PIO on the measured dormant USB0. Limit to 12 seconds and fixed progress after DTR, then disconnect and restore IPPC and PHY.
- Opt-in F44 transport snapshot after media probes, only on guarded B try 5. Gate USB0 reads on MT6989 power, clocks, IP identity and reset state. No USB writes.
- Replay the F46s ADT with check\_lab\_dram.py. Recheck APPMAP, nonblack MCOMMIT and Setup PID changes on two cores before scaling.
- F46s timestamps WINDOW, MCOMMIT, Setup APPSTART and SpringBoard CHILD. Setup starts and SpringBoard exits have independent limits.
- F46r retains SMPRESET phase 1..25 and the independent ACTIVE and FTSCAN quotas.
- F46q distinguishes raw read, policy acquisition, hash, media and VM failure stages. UTPEND reports the post-deadline sample. Only failures collect PID and available pages.
- After F46p, synthetic 301 s and 420 s traces verify progress logging after exhausting task and touch budgets. Device verification pending.
- F46p. Setup PID 208 watchdog exit. PID 243 sampled after relaunch. LIVE to 377 s, no 420 s end or CRC. ACTIVE hit shared budget.
- F46p reserves 96 additional late LIVE samples for SpringBoard, backboardd and Setup. Host trace tests cover 301 and 420 seconds.
- 0034 rebinds the Setup receiver to the first BSD caller on relaunch. Frames must match the sampled thread. Receive sequences and the capture limit span launches.
- F46o completed 300 s with a valid trace CRC. No KSTATE, APPTRAP or APPFAULT. Setup PID 207 watchdog termination, PID 239 alive at 297 s.
- F46o samples the translated memory type on a terminal display alignment fault. APPATTR attr=256 means translation failed. The physical address is not logged.
- F46m Setup receive 215 traced to MCFeatureAutoLockTime=300 with a port wait. 440 was QuartzCore snapshot synchronization. 444 was RunningBoard assertion acquisition with TH\_RUN at all six samples. F46n trace replay passed with FTHEAD and FTGRID.
- First Setup process census. CHILD status 9 namespace 10 reason 0x8badf00d. Need targeted first-thread wait sampling without changing watchdog policy.
- SMPRESET phase 25 and legacy phase 4 decoded correctly with the F46i trace schema.
- FTVOLT, FTSTART and Setup role 20 verified with synthetic traces.
- F46h 300 second census includes SpringBoard, backboardd, mobileactivationd and lsd. No Setup role in this capture. No APPFAULT or APPTRAP.
- FTPINS, FTPOWER, FTBUS, FTID and MBOX trace fields. No contact or pixel content logged.
- All 53 sampled heads passed identity and had changed headers. No repeat of the F46f SIGBUS during 300 seconds. SpringBoard and backboardd alive at end.
- Capture display EL0 faults before exception triage and extend exit stacks to SIGBUS and SIGSEGV.
- After a successful SwapBegin, backboardd exited with signal 10. SpringBoard receive 5085 in a BackBoardServices synchronous call from 277 through 300 seconds.
- MQUEUE distinguishes head and surface identity from a second packed-header check. MREAD measures mirror nonblack pixels and mismatches.
- SpringBoard PID 29 has a rooted render context. Receive 10641 at 300 seconds in GSEventRunModal, UIApplicationMain and SBSystemAppMain.
- Extend SpringBoard receives and liveness past the F46d 192-second wait, reserve pmsg space and retain failure channels.
- SpringBoard receive 263 from 32 through 192 seconds in CoreServices, then 818 at 197 seconds. Receive 1563 at 210 seconds in CoverSheet and PosterBoardServices.
- SMPRESET tracks the CPU\_ON call and physical reset vector independently of the registration thread.
- SpringBoard receive 268 at 22 through 110 seconds in ControlCenterServices, os\_log and libdispatch. No LSEXIT or LSHIWAT.
- LSAPPS measures boot-wide top-level app coverage. Extended samples reserve pmsg space for later SpringBoard receives.
- SMPSTEP, SMPIRQ and SMPBOOT record the first secondary and the boot CPU separately. RAMDIR2 decoding replayed on F46b.
- F46b late lsd call 196608 in CFBundleCopyResourceURLForLocalization. SpringBoard receive 271 at 32 through 105 s with CoreServices +0x2b750, still synchronous.
- F46b retains the latest receive independent of thread state and adds late lsd work samples. Compare LIVE and receive sequences before inferring a wait.
- F46a MSBWAIT sampled only to 17 s. Neither LaunchServices registration completion nor the late SpringBoard call site is established.
- The retained owner-trust build keeps the F46a trace flags and XNU compile records. The incremental run did not start the bootstrap pass.
- EFIRUN measures the pre-extension conventional and aligned maxima. EFISPAN and EFIHOLE describe the loaded window.
- F45t VARPAGES reports resident 4 KiB pages and logical capacity alongside process footprint samples.
- F45s lsd footprint 18035520 and 18051776 bytes against 16777216 bytes. Priority 140, active/inactive 16/12 MiB. Both selected PIDs exited with reason 1/2.
- F45s records the original lsd physical footprint and current threshold operands plus available pages before high-water handling. Logs emitted after list unlock.
- F45r pmsg contained 96 bytes without UFSIN. No inference about lsd or display behavior is possible.
- F45r retains the 85 s F45p probes and checks actual memory size via MEMORY.
- F45q pmsg contained 96 bytes without a UFSIN marker. No XNU memory, jetsam or swap measurements available.
- F45q checks the allocation via MEMORY and tracks high-water exits using the same trace.
- F45p lsd PIDs 112 and 117 reached 7053 and 6773 calls and exited with OS\_REASON\_JETSAM / JETSAM\_REASON\_MEMORY\_HIGHWATER \(1/2\). CS\_KILLED clear. Saw CSStore garbage collection.
- F45p RAWIO reports cumulative index page requests and transport hits for the two read-only volumes.
- F45o lsd PID 113 receive 37 maps to \_LSServerMain via container query and synchronous XPC at 57, 62 and 67 s. Progress resumed by 72 s. One exec and 660 calls at 85 s.
- F45o captures the first lsd caller's Mach receive stack independently of SpringBoard and reports only while the census still identifies that waiting thread.
- F45n lsd PID 114 executed once. 166 calls, two waiting threads, first hint Mach receive at 72, 77, 82 and 85 seconds. No exit.
- F45n counts regular namei exits with a leaf, without a leaf and with an error by path group. Lookup does not establish successful file I/O.
- F45m one lsd PID 109. Call 768 in \_LSCreateRegistrationData, 1024 reading bundle information, 1536 reading plist data and 2048 looking up localized resources.
- F45m captures lsd syscall stacks and recent lookup failures independently of exit.
- F45l lsd PID 110 exec once, 256-byte attributes, throttle 1 and KQ soft/hard 0/0. Alive from 32 through 77 s, 157 calls at 67 s and 533 at 77 s. No lsd exit recorded.
- F45l decodes SPAWNLIM and adds lsd to the process census.
- F45k2 nine identical kernel stacks confirm a fatal kqworkloop resource notification caused SIGKILL in lsd. The 24B156 throttle field at 0xb8 aliases the native hard limit field.
- F45k first 80 s run did not capture any lsd exec or signal. PIDs 65 and 113 were killed, SpringBoard 29 exited and 116 and 118 received SIGKILL. Recheck identical image for timing variation.
- F45k takes bounded kernel text offsets at first SIGKILL delivery to lsd. The signal path does not emit log records.
- F45j all 12 lsd exits report namespace 2 code 9, self PID as sender and delivery context, no direct kill caller, no CS\_KILLED or jetsam flags. Identical kevent\_id exit stacks. The kernel signal path is unresolved.
- F45j reports committed lsd exit reasons, signal provenance, code signing and memory flags. Isolated bounded failure histories cover syscalls and namei.
- F45i2 SpringBoard first thread remained at receive 260 from 57 through 80 s. The waiting synchronous proxy calls getServerStoreNonBlockingWithCompletionHandler: during LSApplicationRecord lookup for ControlCenterServices. All eight observed lsd execs ended with SIGKILL. Sender unknown.
- F45i2 exercises two AddContext bypass paths and a thread-correlated Mach receive census, with no IPC payload logging.
- F45i SpringBoard PID 29 had four waiting threads from 57 through 77 s. First thread hint 2 is Mach receive. No SpringBoard-owned context in sampled updates. Second context not sampled at aggregation.
- F45i replays AddContext entry, traversal, aggregation and gate with a mock per-thread debug interface. No live breakpoint claim from host replay.
- F45h backboardd 65 and SpringBoard 29 visible at 77 s. Selector 6 used the callback path. No in-call power sample. No observed signal 9 exit for either process.
- F45h verified a79be6e probe and decoder identity. Matched wait and cleanup replay passed.
- F45g backboardd PIDs 65 and 113 exited on signal 9. PID 61 client open is not evidence of compositor progress. Pause for review after F45e through F45g.
- F45g correlates site 1006 and cleanup using a validated 24B156 display frame. Reject mismatched vtables and invalid copyin.
- F45g matched stack replay separates bits 1 and 3, rejects other return chains and handles copyin failure.
- F45f 79 queries 76, 74, 121, 65 returned 0xe00002c7. No observed request 64. backboardd and SpringBoard present at 77 s.
- F45f identifies timing and color property queries and caps MBLOCK at 24 independent records.
- F45e distinguishes a pre-begin\_update branch from failed allocation. backboardd and SpringBoard still present at 77 s. No APPTRAP, MSWAP or MCOMMIT.
- F45e matches four 24B156 return sites and records only bounded numeric state at the update cleanup path. Host replay rejects alternate callers and failed reads.
- F45d 4 of 6 madvise samples in QuartzCore run loop, 2 different AGX lookup sites, at least 2048 GetProtectionOptions calls. No APPTRAP or exit observed for backboardd or SpringBoard.
- F45d separates stack budgets for AGX lookups, IOSurface calls, framebuffer operations and madvise after queries.
- F45c control captured a minimum of 2048 selector 82 invocations and one surface selector 13. backboardd 6892 calls, SpringBoard 1886 at 77 s. No exit observed for either.
- F45c first backboardd sampled sending 11603 to a full logd queue. KeyStore opened later. Five backboardd processes exited by signal 9 before display. Cause unknown.
- Separate MFBOP and MSURFOP samples preserved a first error on call 65 of selector 82 and selector 5 after 48 ordinary method records.
- F45b no sampled 334 sleep in the previous QuartzCore loop. backboardd 4464 BSD calls and SpringBoard 1906, no observed graphical SIGTRAP. The per-role method budget was exhausted.
- CPUDISP separates family load, subclass registration, startup and base service lookup. IOITER now identifies IOAcceleratorES by name.
- F45a 14 backtraces of 16 frames with zero unwind errors. All eight BSD 334 samples return from usleep to QuartzCore +0x3e6694. SpringBoard and backboardd present through 55 s. No observed graphical SIGTRAP.
- MSTACK and MFRAME track 22 current-thread samples of up to 16 frames independently of SpringBoard SIGTRAP evidence.
- F44z all six backboardd AppleKeyStoreUserClient methods successful. Repeated backboardd syscall 334 snapshots. No graphical SIGTRAP.
- Separate MREFRESH and MKICK budgets distinguish notification calls from queue changes, validation and hardware trigger.
- F44y transient sends from SpringBoard to notifyd and backboardd to logd. 55 s PID 1 \#18161, SpringBoard 696 calls, backboardd 1875 calls. Neither exited in the sample. 19 other signal 9 exits.
- MSEND samples the latest full-queue send per graphics PID between snapshots. AKSPID distinguishes successful and refused openers.
- F44x PID 1 \#11816. SpringBoard 215 calls, first thread port receive. backboardd 121 calls, one thread port send. No observed SIGTRAP. Locate the waiting IPC peer.
- F44x distinguishes registration, client open, validation, hardware trigger and retirement.
- F44w PID 1 \#13507. SpringBoard 686 and backboardd 1453 calls. Six AppleKeyStore misses. No observed graphical SIGTRAP or PID 1 failure. Three rounds without display progress.
- F44w retains F44v IOKit, EL0 and 25 s reset probes. No XNU change.
- F44v 25 s at PID 1 call 13561. PID 29 at 710 and PID 65 at 1373. No observed APPTRAP, SIGTRAP exit or display tree query in this shorter sample. Three AppleKeyStore misses.
- F44v correlates PC and LR in handle\_user\_breakpoint with an independent SIGTRAP exit backtrace on the current graphical process only.
- F44u PID 29 entered exit\_with\_reason with SIGTRAP between census labels 17 and 22. Its count stayed at 736 through 27. PID 65 reached 2357 calls, queried AppleKeyStore six times with kIOReturnNotFound and registered 16 notifications. No causal link established.
- F44u bounds IOKit requests by process role and operation group, records only fixed class IDs and distinguishes iterator allocation from a single match.
- PID 1 reached 13223. SpringBoard 659 and backboardd 1140 calls. IOSurfaceRoot matched, no mobile framebuffer match.
- FRAMEPATH records the selected firmware case. DSISNAP and the historical DSIEN decoder remain available.
- DSIEN step 2. PID 1 reached 13015. SpringBoard 686 and backboardd 1379 calls.
- DSIEN separates precondition, stop readback, enable readback and success. Snapshot stage 5 follows the enable attempt.
- DSI DBG6=0x01000008, DBG7=1. All five sampled CG values zero. Data does not show whether TE reached the pending command. At 25 s PID 1 reached 13130, SpringBoard 671 and backboardd 1516.
- 28 read operations in entry order match the mapped DSI, OVL, RDMA, clock, SPM and mutex snapshot. Status bits are read without acknowledgement.
- At 25 s SpringBoard PID 29 and backboardd PID 65 reached 737 and 1716 BSD calls. Both first enumerated threads runnable. PID 1 call 13140 returned 0. No direct evidence of readiness.
- DISPLAY phases 1 and 2 surround volume publication and first process service scan. DSIEND provides the end busy bit and elapsed ticks. MIRROR verifies second-layer pixels.
- F44p reached PID 1 call 13400. SpringBoard 694 calls and backboardd 1440 at 25 seconds. No sampled exit for either.
- Added CHECKFB, DSIMODE, MUTEX, OVERLAY, EXTENT, LAYER and FORMAT with a separate service sample budget.
- Timer expired at PID 1 call 12890. SpringBoard reached 661 calls, backboardd 1392. No framebuffer provider match or visual confirmation.
- GOP, SCANOUT, FBMAP, FBPAGE and PANEL distinguish mismatch from an observed DSI busy pulse.
- SpringBoard PID 29 and backboardd PID 65 reached 728 and 1425 Unix calls. Both first sampled threads waited for port receive at the end. No recorded exit for either. No identification of the remote port.
- A service scan uses existing OSSymbol names and a matched service enumeration. Process scans include applekeystored. Timed runtime results pending.
- The BSD build exposes opaque tasks. Moved thread inspection to the Mach translation unit and added applekeystored as role 18 without renumbering proxies.
- The 733-entry 24B156 catalog includes regular SpringBoard and backboardd binaries with RunAtLoad and KeepAlive. No standalone com.apple.WindowServer entry. mobileactivationd and applekeystored each declare two Mach services without an explicit RunAtLoad flag.
- F44n samples named process activity, first enumerated thread wait hint and aggregate proxy counts. One matched IOService traversal separates an unavailable scan from an absent provider.
- PID 29 matched the SpringBoard activation ID and issued at least 128 Unix calls under the same name. No backboardd sample or visual readiness evidence before the 8192 target.
- Power-of-two syscall samples for the two graphical process names identify activity without recording user buffers or arguments.
- F44l again activated a SpringBoard candidate and delivered three positive kevent\_id results before sample 8192. The only EXEC record belonged to PID 7.
- F44l distinguishes image replacement from initial activation and reports bytes after a valid reset checksum.
- Four positive kevent\_id results, successful activation matching SpringBoard at PID 29 and 81 matching xpcproxy. No terminal signal, panic or evidence of GUI readiness.
- Simulated retries keep the first pmsg byte-identical. Missing or truncated terminal CRC, invalid slot metadata and unexpected watchdog state do not trigger the retry shortcut.
- The new query is limited to platform binaries or holders of the state entitlement. It calls get\_lockdown\_mode\_state, preserving the existing policy and state source.
- F44j captured 24 frames at call 2858. A sysctl lookup failed with ENOENT before launchd called into the signal path. The public Lockdown Mode state query exists in 24B156 and is missing from the development kernel.
- F44j records up to four PID 1 signal stacks of 24 PCs, memory counters and dense syscall pairs through call 4096, retaining the rolling tail thereafter.
- The rolling LAST slot captured successful \_\_pthread\_kill at call 2856 then PID 1 REASON 6/2/6. No BREAK, FAIL or kernel panic.
- Local launchd XML and MSUEarlyBootTask C strings supplement the job catalog. Ambiguous IDs remain unresolved. All 24 F44h activations have a single local candidate.
- F44i retains the F44h event and pressure traces to compare the contiguous memory request with the prior boot.
- F44h captured 24 program activations and 22 successful PID 1 spawns. IOSurfaceRoot, IOCPU and IOMedia were observed twice. All other queried classes were inconclusive.
- F44h captures a system executable ID immediately after exec\_save\_path and reports activation status before execargs\_free. Event returns trigger bounded snapshots of 16 IOKit classes.
- F44g logged 25 direct kevent\_id successes with zero events and 13 non-shadow child exit requests. Spawn 921 returned ENOENT. No saved-path tags survived at the late cleanup site.
- Host trace replay checks child status, positive event delivery, reload limits and a synthetic service identifier.
- F44g samples completed kevent\_id calls, catalog identifiers from saved system executable paths and child exit reasons. No arguments or full path strings are logged.
- PID 1 interleaved 26 successful kevent\_id returns with 14 posix\_spawn results, including ENOENT at call 920 and 13 successes. Last observed entry 1366 was workq\_kernreturn. No panic or PID 1 exit.
- F44f checks for the requested geometry on user table installation. Compare VMSTART, SWITCH and KSTATE with F44e to evaluate the timing change.
- F44e KSTATE identifies a kernel pointer authentication exception in ipc\_kobject\_disable\_locked+0x38 after the PID 1 switch. INIT index 1 was not reached.
- VMSTART samples TCR before creating volatile Data. KSTATE captures the saved PC, LR and ESR on a kernel exception. VARVOL and VARMNT separate publication from the mount syscall.
- F44d reached SWITCH then K70PAN before INIT index 1 or any user fault. Only the panic format survived.
- The F44d trace test injects a synthetic TCR on every host, checks 43/38-bit reporting and preserves 64-bit fault context after generic trace saturation.
- VMABI samples user and kernel address widths and the TG0 encoding during the first successful numbered cache read.
- F44c captured slide 0x90e0000 and translation fault 0x92000004. The PC resolves to libobjc.A.dylib at 0x18041b170 after mprotect \#648.
- RAMVAR records setup stage, errno and completed directory count. SLIDE and CONTEXT identify the shared region and failed user access.
- All 646 recorded F44b calls returned. After mprotect, PID 1 reported an invalid address at PC 0x18b84f170 and REASON 11/2/11. The first var lookup followed exit handling.
- Both Linux and host verification require the cache steps patch after the cache trace.
- F44b timestamps fcntl commands, signature reads and registration. A new numbered header may service the running watchdog for up to 120 seconds.
- F44 logged 199 successful fault results and 128 paired calls. CALL \#129 entered fcntl \(92\) at 43147982 us with no observed return or panic.
- Inspect the launchd job catalog and program paths separately from runtime service publication.
- A synthetic 32769-call host replay exercised the fixed last-transition slot, pairing, lookup categories, cache suffixes and terminal events in 185174 bytes.
- F44 samples calls 1 through 2048 and faults 1 through 512, then milestones. A fixed pmsg slot tracks later syscall transitions.
- Offline staging tests cover all nine F35 through F43 profiles, including rejection of incomplete trust inputs.
- F43b launchd exec succeeded after shadow cleanup. FAULT \#1..32 and \#128 all returned result=0. All first 128 CALL/RETURN pairs were present. No BREAK, FAIL, REASON or K70PAN was captured.
- The last paired syscall was pread \(153\), error=0. The next scheduled CALL sample was \#512. SYS02K alone does not identify cache files.

### Completion criteria {#diagnostics-completion}

- Reproduce early kernel checkpoints with redacted evidence.

### Current limits {#diagnostics-limits}

- SETWAIT records the latest receive. F46p hit both job and input log caps. Its first trace was not sealed.

### Next action {#diagnostics-next_action}

- Check final USB completion before disconnect. Retain CRC recovery and investigate the recurring ACTIVE gap.

### Evidence {#diagnostics-evidence}

- `device`: [K70U-F46bj/boot.lab.bin. Corrected copyinstr probe, 120.037624 s, eight CPUs and CRC passed. G720 compute confirmed, Setup survived.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `810fca1ac0c88e7bb4fb3d9af2f408aa90b281e0`.
- `device`: [K70U-F46bi/boot.lab.bin. CRC OK. G720 compute succeeded before the first spawn. Kernel panic at copyinstr + 0x38 from the new USB service path probe. No graphics window.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `2d6c039d9092a8444744742da8ce2437ea2a0b96`.
- `device`: [K70U-F46bh/boot.lab.bin. G720 compute and eight CPU snapshot checks passed. 47 direct nonblack submission intervals, median 128.381 ms, no MREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `087f70eb9bca3ba30ec3f83c073e6a3c24d500fa`.
- `device`: [K70U-F46bg/boot.lab.bin. 120.041728 s CRC OK. All 96 presentation timing rows matched over USB and retained trace. Setup PID 294 alive at reset. One UFSERR on LBA 1.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `e5c5a1c1a58ed485c100a0ed2ed9e6e4e6030ee3`.
- `device`: [K70U-F46bf/boot.lab.bin. Matched 48 presentation timings. Median primary plus secondary copy and pixel count 699.229 ms with mirror and 156.427 ms direct. Four matching readbacks. 120 s CRC and 29 eight-core snapshots passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `d06e71057fceefa63e38ce4d43ee4471be94f28b`.
- `device`: [K70U-F46be/boot.lab.bin. ACM and WinUSB window 120.037 s with no CRC. Four matching readbacks. Median intervals 789 ms mirror versus 251.5 ms direct, 10 each.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `639b1278396b0ca53dbb25f2ce1a0b95dc42ca57`.
- `device`: [K70U-F46bd/boot.lab.bin. Reset CRC OK, 29 snapshots on eight CPUs, 34 nonblack frames, 5 matching readbacks, Setup PID 311 live at end.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `029647468b31da4752f01c0f366c81ab1e1c3bd4`.
- `device`: [K70U-F46bb/boot.lab.bin. MCUSTEP 61 confirmed the store. GPU soft reset acknowledged, last step 41 at 82.003 s. Power release unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `126b6b310579616d962b551fface208aa0e49723`.
- `device`: [K70U-F46ba/boot.lab.bin. Last ACM step 41 after requesting GPUEB idle at 81.811 s. No reset CRC.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `ce6a50891a54d4d9781627239649d9f4eb70aa51`.
- `device`: [K70U-F46az/boot.lab.bin. ACM MCUSTEP through 20 at 82.025 s. Incomplete window without reset CRC.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `bc6acf411bfeaf4a81caf3af04e58050f9a6f094`.
- `device`: [K70U-F46ay/boot.lab.bin. Last ACM SYSIO at 80.495 s. Incomplete pmsg without CRC or window. Android A returned after 557 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `4ecd871e257bcf7191e867e9e5db3bd17c84e95a`.
- `device`: [K70U-F46ax/boot.lab.bin. USB observed checks 15 through the window. CPU6 final timer flat with ten new IPIs and a continuing countdown, strict check failed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `9c0e6e8fb61b505bd33e75673a3e11bc47119784`.
- `device`: [K70U-F46aw/boot.lab.bin. Observed csfstage=5 before and after WinUSB reconnect. Retained trace passed strict eight-core checks. CPU6 final timer +204 and SGI +44.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `2d0676d409e5fc9534148e9f112c33f840eedf51`.
- `device`: [K70U-F46av/boot.lab.bin. USB recorded 33 nonblack commits, 5 equal readbacks, 3 captures and no VMERR. CPU6 final timer flat in retained trace, SGI advanced by 7.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `7024128e377dc6f2fe7ba01a3aef9abd109e3c31`.
- `device`: [K70U-F46au/boot.lab.bin. CRC OK. CPU6 timer unchanged during final 3 seconds, SGI advanced by 12. Strict SMP check failed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `64f9b93275867cff49ca3fde5e6420bb9255323a`.
- `device`: [K70U-F46at/boot.lab.bin. 120.038005 s, CRC and 29 eight-core snapshots passed. Setup survived to the end.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ee481c0cba5114894ea08756c5b26aca33e8d144`.
- `device`: [K70U-F46as/boot.lab.bin. 120.038 seconds via USB, no pmsg CRC. Per-core final timer and SGI deltas positive.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `e384ee631a5d1ab91e820a4f15bb05696e1f1f93`.
- `device`: [K70U-F46ar/boot.lab.bin. CRC OK over 120.041782 s. Setup PID 300 survived, all 29 eight-core snapshots passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `980d42e261c1776dbee7813ae260d706eafcd57f`.
- `device`: [K70U-F46aq/boot.lab.bin. ACM 120.035 s. All eight cores report step 7, no failure and positive final USB timer and SGI deltas. No pmsg CRC.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `794de6d7f9bf82caa805459bbd5b8fd5a8aa08de`.
- `device`: [K70U-F46ap/boot.lab.bin. Ring 2, timed 1, gear 4. ACM start and finish 300.089 s apart. No CRC. Last error snapshot at 365.090 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `1c91a264faad35ff9995053da07bae5cd308413d`.
- `device`: [K70U-F46ao/boot.lab.bin. USB available despite missing pmsg magic. Last ACTIVE at 152.197 s. No CRC.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/usb_debug.py console</code>. Revision: `4a16ba319543543a6cd2e049c508eab64c4a74f1`.
- `device`: [K70U-F46an/boot.lab.bin. CRC OK over 300.095239 s. No KSTATE, APPFAULT, APPTRAP, VMERR, VRERR or BIOERR. One GPT LBA 1 UFSERR. First nonblack frame at 140.664 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ec4ccd0b061763b0c0bdb5aceb8337b2d0afc912`.
- `device`: [K70U-F46am/boot.lab.bin. No observed ACM or ECM enumeration and no retained pmsg. No live samples from this build. Verified the signed boot\_b digest after returning to A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `80336adc21c9aa07c87877da6cbf5f9b9db7c63a`.
- `device`: [K70U-F46al/boot.lab.bin. Window 300.100844 seconds CRC OK. Three ECM screenshots. Decode varstore mode and XNU network counters in window\_summary.py.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ccddbef8e19cf83d7e9c72ddc39f664bfe9c838d`.
- `device`: [K70U-F46ak/boot.lab.bin. CRC OK after 300.099 s. ACM delivered 307 records before the host listener exited. ECM status worked again through 375.500 s of device uptime.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `00a6b38589540ea9aadfead37e74548db7af4a08`.
- `device`: [K70U-F46aj/boot.lab.bin. 300.103671 s with CRC OK and 435 ACM messages including the end marker. Windows reported device removal during disposal.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46aj/boot.lab.bin. 353 ACM messages including WINDOW end. ACTIVE max gap 12.490741 s. No panic or VM errors.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d2e827c966a7dba9f8940f6292929f4434ff9a5d`.
- `device`: [K70U-F46ai/boot.lab.bin. 352 ACM packets including WINDOW end. ACTIVE max gap 12.273845 s. No panic, VM, verification or block I/O failures.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `cba9717d4c57e981eb89fb345b1772bbfaa96839`.
- `device`: [K70U-F46ag/boot.lab.bin. Only one ACTIVE. SystemOS continued for 23.017 s after it. ACM loss at about 49.22 s. No CRC.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c6764300c58d3ae5b888b87e472d728b1673dc05`.
- `device`: [K70U-F46af/boot.lab.bin. 13 ACTIVE samples, max gap 21.182650 s. CRC OK with no WINDOW end. CPU6 vnode panic during reboot unmount.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6c35d4a4de6bc55b482a0bacd921bf0fd01be210`.
- `device`: [K70U-F46ae/boot.lab.bin. CRC OK. ACM delivered all 280 submitted packets including WINDOW end. ACTIVE max gap 21.250165 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `124b2889e554d735e5b77f3ad04440a2c500dcd6`.
- `device`: [K70U-F46ad/boot.lab.bin. One ACTIVE, PID 1 last call 361 at 107.754450 s. Missing CRC and no recorded panic.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6e2c4cd18c08878be2934b239678cf1988bd130a`.
- `device`: [K70U-F46ac/boot.lab.bin. Single ACTIVE, last PID 1 call 361 at 108.094009 seconds. Neither panic nor CRC captured.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `fbbfaa2b7f8767e733f62ea70b5577accd45d276`.
- `device`: [K70U-F46ab/boot.lab.bin. No ACM enumeration or pmsg. No runtime verdict for the 192 MiB profile.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `fbbfaa2b7f8767e733f62ea70b5577accd45d276`.
- `device`: [K70U-F46aa/boot.lab.bin replay. No CRC. Captured ticket spinlock timeout, last PID 1 call 361 at 108.215329 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c85e9382258dd19f7b0c95f4c094873666ae19bd`.
- `device`: [K70U-F46aa/boot.lab.bin. No CRC or WINDOW end. Single ACTIVE and no new PID 1 call beyond 15978 while storage and CPU counters progressed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c85e9382258dd19f7b0c95f4c094873666ae19bd`.
- `device`: [K70U-F46z/boot.lab.bin. CRC intact with vnode\_rele\_ext negative use count panic. No end marker. First ACTIVE gap 21.054474 s, no matching long PID 1 syscall.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `14fdff9c1d57d59d88797e56d40bcd83990af3d5`.
- `device`: [K70U-F46x/boot.lab.bin. 203 of 204 ACM packets. All 81 RELOAD, 89 SYSIO and 21 CPUS received. Final WINDOW only recovered from valid CRC trace.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `280d779b7531ecabf11ca07488757f4f7b2afeb4`.
- `device`: [K70U-F46w/boot.lab.bin. 185 of 186 USB packets, all 81 cache headers, final WINDOW missing on USB only. CRC valid.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `c556158d5997ef60fd47574beb9d242365a78639`.
- `device`: [K70U-F46v/boot.lab.bin. Windows received 45 of 45 high-speed ACM packets during the 12 s guarded USB0 probe.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6f1a0505256cf6561ca64731ba4bd8d2f646422e`.
- `device`: [K70U-F46u/boot.lab.bin. Guarded USB0 probe reached IPPC with matching ID. Device powered down, reset asserted, no MAC access. CRC valid.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `3b6841cddfbb9e67134521376e1793396495aaea`.
- `device`: [K70U-F46t/boot.lab.bin. Setup PID 307 from 186.314 s to window end. Watchdog exit belonged to PID 124. No APPFAULT or KSTATE.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `18cfa4f40b03b3d8c1d88a7614c0f831fc6e50f8`.
- `device`: [K70U-F46s/boot.lab.bin. Setup reached the main loop at 192 s. PID changed from 312 to 383. No SpringBoard watchdog code logged. Exit cause undetermined.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `85b869b8670bd922fca6366dc0d20d9061f984aa`.
- `device`: [K70U-F46r/boot.lab.bin. 80 s, 8 renewals, first-attempt CRC OK. No KSTATE, APPFAULT or APPTRAP. No first frame during this window.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `305d7b86d6218ed7d5bbff1553a3d5562d173e2d`.
- `device`: [K70U-F46q/boot.lab.bin. 420 s, first-attempt CRC OK, 42 ACTIVE records. No KSTATE or VMERR. lsd PID 112 present at 420 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `170b8fe8e2c861ff42f307508c3ab604d27d3998`.
- `device`: [K70U-F46p/boot.lab.bin. Setup PID 208 watchdog exit. PID 243 sampled after relaunch. LIVE to 377 s, no 420 s end or CRC. ACTIVE hit shared budget.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50261b3d0fb08f37c1b27cfb2a294d44de1733e1`.
- `device`: [K70U-F46o/boot.lab.bin, second run. 300 s and valid CRC. Setup PID 243 first observed at 272 s, receive 206 mapped to ManagedConfiguration. Last two samples runnable.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46o/boot.lab.bin. 300 s, CRC OK. No KSTATE, APPTRAP or APPFAULT. Setup PID 207 watchdog termination, PID 239 alive at 297 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `112539cd67b3deef7ad73b1f51dc20c21249d734`.
- `device`: [K70U-F46n/boot.lab.bin. 300 s. First-attempt CRC OK. No KSTATE. One backboardd SIGBUS before first contact.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5c5a3f69e4b510451de7bb8cec8f06d7094cd41e`.
- `device`: [K70U-F46i/boot.lab.bin identified FT3683 on SPI6 and launched Setup. No HID test yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `host`: [131 patches applied. Host handoff and trace tests passed. Secondary execution not yet verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `ea0193d1d465975408bb4cbdbe0db929357a5e72`.
- `host`: [130 patches applied. Host trace, display, SPI6 power and handoff tests passed. Phone verification pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `af246b443c256f97995b681040d1a749f95292e8`.
- `device`: [K70U-F46h/boot.lab.bin. The owner observed iOS UI on the physical panel. No interaction yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a04eb88e7041606ad87bb318b23c513034c3634a`.
- `host`: [SPI6 FIFO read packets and synthetic regulator state checks passed. Trace and handoff tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>zig c++ -std=c++17 -Wall -Werror kits/rothko/test_focal_spi.cpp -o TEST &amp;&amp; TEST</code>. Revision: `4bc19e5bc46433a2eebd6bcd512b133573450648`.
- `device`: [K70U-F46g/boot.lab.bin. Repeated hardware triggers from backboardd. Possible home indicator observed. Touch and full panel presentation still unverified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `300bd607557e13685d876b0adbe3a8a5f72eb835`.
- `host`: [129 patches applied to the pinned 24B156 tree. Host trace test decodes APPFAULT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `300bd607557e13685d876b0adbe3a8a5f72eb835`.
- `device`: [K70U-F46f/boot.lab.bin. backboardd SIGBUS after first selector 4, before validation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e9c09ead9376fa5d6b8f408170f166a8348f00f1`.
- `host`: [24B156 host test of admission, request reuse, multiple slots and rejection. Synthetic trace checks cover MQUEUE and MREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig c++</code>. Revision: `e9c09ead9376fa5d6b8f408170f166a8348f00f1`.
- `device`: [K70U-F46e2/boot.lab.bin. First three accepted BGRA requests and SpringBoard main loop. No display commit yet.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `host`: [128 patches applied to the pinned 24B156 tree. Host trace checks through 300 seconds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `d7d1fce14f67c393e76888812660ea457f59f8bb`.
- `device`: [K70U-F46d/boot.lab.bin. SpringBoard progressed beyond the LaunchServices synchronous receive between 192 and 197 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [127 patches applied to pinned iPhone XNU. Synthetic SMPRESET decoder test passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `84d71f3ebe09dc532258835220f8c987ea21d912`.
- `device`: [K70U-F46c/boot.lab.bin. CPU1 step 3, only CPU0 timer advanced.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `host`: [Synthetic RAMVAR, LSAPPS, 210 second watchdog and trace checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9457e2d022203b26bcb6c186dd917c6b84a97b65`.
- `host`: [Synthetic timer, SGI and PSCI trace checks passed. CPU1 runtime not yet established.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `d82d1a5bbf753a8d2030fb342a81ab39644d3ea5`.
- `device`: [K70U-F46b/boot.lab.bin. 197 directories, 128 MiB Data. Same SpringBoard synchronous receive from 32 to 105 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `host`: [RAM last block, overflow, three read-only providers, cache collisions, failed fills and reset passed. 197-directory metadata round trip and 29216-byte ADT verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `5427d2117247e77d6d694a6182c39e7a8f98441e`.
- `device`: [K70U-F46a/boot.lab.bin. Measured 2496 MiB usable with stock jetsam. lsd survived through 85 s. No compositor frame observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `49507ea3ed5369e1728db25124eddf711d5bc4f3`.
- `host`: [Cached owner-trust native rebuild passed without rerunning bootstrap. F46a first build used for local AppOS packaging.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python3 scripts/build-iphone-linux.py DEPS WORK --incremental --trust-media PUBLIC_ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 85 --boot-frame --mobile-display --cpu-compositor -j 32</code>. Revision: `3c25cdbd18dbaf96d58547794bd5457346dbebd0`.
- `host`: [125 patches applied. RAM Data block tests and synthetic 64-bit EFI map trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `e569690be8e23df7d1ba9feab0a1f592b497eb58`.
- `host`: [Actual seed and storage paths tested for holes, multi-page writes, partial allocation failure, cleanup, last block, overflow, short buffer and read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `985b51fe0ba6b843007eedbbb99b8c9e6232551d`.
- `device`: [K70U-F45s/boot.lab.bin. Confirmed lsd above its 16 MiB active soft limit while the system was below its soft page threshold.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `host`: [Synthetic trace replay passed for limits including signed -1, priority, available pages, high-water selection and pressure thresholds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `7ff25dbf641ec96ea5225d3b3e57c3c37f64fe15`.
- `device`: [K70U-F45r/boot.lab.bin. No F44 start in returned pmsg. Neither larger request produced a usable XNU trace.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `2914566ebe0bb4c7b205904b1c0112c469acd106`.
- `host`: [384 and 512 MiB handoffs compared with all other fields identical. Rejected 768 MiB and invalid sizes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 512 --ram-var LAYOUT.json ...</code>. Revision: `2914566ebe0bb4c7b205904b1c0112c469acd106`.
- `device`: [K70U-F45q/boot.lab.bin. No F44 start in returned pmsg. Allocation failure cannot be confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `66d3c8276adcad60b0348fdd76e47acdffa1f7f0`.
- `host`: [Compared parsed ADTs with the 384 MiB handoff. All other properties identical. Invalid sizes rejected. 28 handoff reads checked.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 768 --ram-var LAYOUT.json ...</code>. Revision: `66d3c8276adcad60b0348fdd76e47acdffa1f7f0`.
- `device`: [K70U-F45p/boot.lab.bin. Lsd reached CSStore garbage collection and two high-water kills under the 384 MiB allocation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `host`: [Compiled the actual fetch path and tested hits, collision, failed fill, reinitialization, bounds, RAM access and three read-only providers.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `4319eb4887e1cf2ef82b4805563e1ab5704c25f3`.
- `device`: [K70U-F45o/boot.lab.bin. Observed a transient synchronous container lookup before LaunchServices registration.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `host`: [Verified independent sequence numbers, receive filtering, thread identity and stack deduplication for lsd and SpringBoard.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `140bd82da522fdc813e99ae70c105c94c9f560b3`.
- `device`: [K70U-F45n/boot.lab.bin. Volatile lsd directory created. Both lsd and SpringBoard first threads waiting for Mach receive.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `host`: [Trace replay passed including exact RAM completion, namei result classes and path component boundaries. New export compared to the original 22 rows.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `e86f73cdb0fd9c8bcdaa21979c91f003818af796`.
- `device`: [K70U-F45m/boot.lab.bin. Registration work in progress, no evidence of synchronous reply through sample 92.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `host`: [Trace replay passed at 55, 80 and 110 seconds, including the ten reload cap and new lsd records.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `62fdb693876b81d8c44acb1a0234c3c4c35f2544`.
- `device`: [K70U-F45l/boot.lab.bin. lsd relaunch loop cleared, LaunchServices synchronous reply pending at cutoff.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `host`: [Compiled actual import branch with distinct throttle, KQ limits and memory cap. Native fallback, copyin failure and trace replay passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `5ca29f44a20e5cc7bbe961f076d101957a851122`.
- `device`: [K70U-F45k/boot.lab.bin. Identical-image repeat reached nine lsd exits from the hard KQ workloop limit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `device`: [K70U-F45k/boot.lab.bin. Earlier exits, no lsd observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `host`: [Host replay verified first sender retention, zero and oversized stack counts and unsigned 32-bit text offsets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f595c4c1966920a565e6b374d78276308f59bfce`.
- `device`: [K70U-F45j/boot.lab.bin. Twelve matching SIGKILL exits in lsd. No external sender identified. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `host`: [Trace replay passed with 64-bit reasons, absent vs PID 0, ring rollover and per-PID isolation. No device claim from replay.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b9fe6c9dbc7daad7520315b180e1ccecd4965a93`.
- `device`: [K70U-F45i2/boot.lab.bin. The second context skipped the merge. LaunchServices synchronous reply pending at the 80 s cutoff. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `host`: [338030-byte replay passed, including both bypasses, comparator rearm, exact Setup path and receive stack deduplication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `553cc16a73c3175927d6311bdba9238b9e0d8581`.
- `device`: [K70U-F45i/boot.lab.bin. Seven matched gates with two backboardd context IDs. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `host`: [336187-byte trace passed. Five PC positions, rejection of occupied debug state, 64-bit flags and disarm verified in host simulation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `6017fc5c59cd2305e30a7470d1c2f32a9e66edae`.
- `device`: [K70U-F45h/boot.lab.bin. SwapWait succeeded. Six samples with both tested update bits clear. Apple logo only. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `host`: [335633-byte host trace, matched wait and cleanup states, ABI, masks, rectangles, format and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `7f047791635805af792976b2fc74c63c82d14552`.
- `device`: [K70U-F45g/boot.lab.bin. Early backboardd exits before matched render samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335633-byte trace with both call chains, state bytes, vtable rejection and 64-bit flags passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `a79be6e3c4f722ac2922dc5f79a63787cba6f0a3`.
- `host`: [335489-byte trace, two independent update flags, 24B156 ABI, masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `d5ef74b84b1672110eceb7d209162eb6bc50b868`.
- `device`: [K70U-F45f/boot.lab.bin. Only Apple logo observed. Mode properties read, 0xf7 persisted. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `host`: [335404-byte host trace and 24B156 ABI, layer masks, packed rectangles and bounds passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc</code>. Revision: `b357a788df2880542557f603b7f34c6bdcb73538`.
- `device`: [K70U-F45e/boot.lab.bin. Only Apple logo observed. 0xf7 in five matched samples. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `host`: [24B156 arm64e 4K, 120 patches applied. 334493-byte host trace including simulated update frame and negative cases passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `f0fe149028d82cebed4dee965255bb521723bd87`.
- `device`: [K70U-F45d/boot.lab.bin. Native IOSurface initialization reply confirmed, no first frame. Automatic A. Paused for review.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `host`: [334427 bytes. MSABI actor filter, short and matching reply trace decoding, late method counters and reset windows passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `8ee332600acd12053c6400203cf2c67a82968146`.
- `device`: [K70U-F45c/boot.lab.bin. Reused without flashing. Property present, IOSurfaceRoot opened, no MSWAP or MCOMMIT. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `device`: [K70U-F45c/boot.lab.bin. 80 s complete. Earlier backboardd SIGKILL prevented selector 82 sampling. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `host`: [334373 bytes. Trace, error samples and both progress caps passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `ba8e760edbcadec65cbe699c3f89bc1b43a57e86`.
- `device`: [K70U-F45b/boot.lab.bin. Passed the old polling point and opened IOSurfaceRoot, no compositor commit yet. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `host`: [CPU staging and negative configuration, packed frames, 333950-byte trace and reset tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `9228d10d42d669f831ec6854ecf2ff41f8dbd5be`.
- `device`: [K70U-F45a/boot.lab.bin. QuartzCore waited for IOAcceleratorES. No compositor frame. Automatic return to A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `host`: [120 patches applied. 333830-byte synthetic trace passed including stack limits.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `503c3a852d038e64b82ed6f9da551c3282a1c07e`.
- `device`: [K70U-F44z/boot.lab.bin. Active native clients with no observed vsync subscription. No swap. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `host`: [Pinned display and 320256-byte trace fixtures passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `50b41e17e754c62270111dbb1a0da9a7961f737a`.
- `device`: [K70U-F44y/boot.lab.bin. Native type 0 mobile client opened by backboardd. No recorded swap. No visual observation. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `host`: [119 patches applied. 318949-byte fixture, extended progress cap and reset retention passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `4d39c4b1311b965e8cf2cb4e204ffecd77069e1d`.
- `device`: [K70U-F44x/boot.lab.bin. Both services matched. Owner observed only the XNU Apple logo. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `host`: [Packed request and state tests passed. 316953-byte trace fixture. Linux media archive and separate AppleKeyStoreState arm64e audit passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_mobile.py DITING zig cc and python3 drivers/NativeKeyStoreEvents/test_closed_boundary.py</code>. Revision: `ef739ca86ff3c84f4b6556942abe4a053158f4ed`.
- `device`: [K70U-F44w/boot.lab.bin. Panel identity only. One dual-buffer XNU frame recorded. No compositor frame confirmed. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `host`: [Original 16116-byte ADT expanded to 16284. 16384 accepted in fixture, 16388 rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/check-iphone-adt.py DEPS DTB and fileset_volume.py --f44 --display-node --ram-var LAYOUT --window-mib 384</code>. Revision: `0398a26c265682e47d582109e86150850705dd18`.
- `device`: [K70U-F44v/boot.lab.bin. Full 25 s sample. F44u trap not reproduced. Automatic Android A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `host`: [118 patches applied. 315436-byte synthetic trace decoded. Unknown path omitted.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `345239fcdebd734e3aefa96fdec5fdec7b1fd6d9`.
- `device`: [K70U-F44u/boot.lab.bin. Retained partial first attempt. Owner saw only the Apple logo. SpringBoard SIGTRAP. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and read-only boot timing inspection</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `host`: [117 patches applied. 315232-byte synthetic trace decoded. Role filter, unknown name, method limit and independent open passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py DEPS and python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `0d92ee9e8596fdaeb7bed5e49aa03f1f233d8acd`.
- `device`: [K70U-F44t/boot.lab.bin. Owner saw the Apple logo persist. One XNU submission, two verified layers. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and owner observation</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `host`: [Seven firmware paths, 21 refusals, five pulse cases, physical register order, trace and staging passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py, test_stage.py</code>. Revision: `c69641b6a9dc596c09988c1a69cf0eb254c3fa2f`.
- `device`: [K70U-F44s/boot.lab.bin. Qualified pair of overlays. START stopped, DSI\_EN did not read back. No drawing. Automatic A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `host`: [Seven enable paths, 21 refusals, five pulse cases, handoff parity and trace tests passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_handoff.py, test_trace.py</code>. Revision: `1caee39db7f32e510d5c372ae7144e5f60068548`.
- `device`: [K70U-F44r/boot.lab.bin. Three identical snapshots, CON=0. No rendering. CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `host`: [116 patches, 28 reads, 21 refusals, 5 pulse states, two staging checks and 313323-byte trace passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_handoff.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and drivers/RothkoRamMedia/Test/test_handoff.py, test_trace.py, test_stage.py and test_panel.cpp</code>. Revision: `0b9081a95240baae2f3b63ee686b8067086d8a03`.
- `device`: [K70U-F44q/boot.lab.bin. DSIEND 1/1 at 650020 and 650019 ticks. No frame sent. User observed brief flash then black.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `host`: [17 rejected states, 3 pulse outcomes, mirrored pixel and boundary checks passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc -std=c++17 drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py</code>. Revision: `f2b4d79f1ca0d2da6bd397822b58c562c2978b34`.
- `device`: [K70U-F44p/boot.lab.bin. Command mode busy, layer identities and geometry validated. CHECKFB ready=0. Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `host`: [313323-byte synthetic trace passed. Runtime register state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `b154061f2ae28ef02ffe672cd5a470787ddb7c3b`.
- `device`: [K70U-F44o/boot.lab.bin. GOP, SCANOUT and FBMAP passed. PANEL 0/0/0. 367400-byte first trace CRC OK.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `host`: [12 rejected configurations, three pulse cases and frame bounds passed. Signed 24B156 image verified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_panel.cpp)
  Command: <code>zig cc drivers/RothkoRamMedia/Test/test_panel.cpp and test_trace.py, test_stage.py, strict_fileset.py</code>. Revision: `07fab8f29810010bee3ba08f62d9a1e8d00d87c7`.
- `device`: [K70U-F44n/boot.lab.bin. Two active UI processes, IOSurfaceRoot match, 367785 bytes retained CRC OK, Android A successful.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `host`: [Incremental kernel build, local strict fileset and signed boot verification passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>python scripts/build-iphone-linux.py DEPS OUT --trust-media ANCHOR --audit-crypto source --ram-var --fast-reset --graphics-seconds 25 and strict_fileset.py</code>. Revision: `54772fbb77d1e17ce2c63e52d62354b225161305`.
- `host`: [Synthetic trace 313323 bytes. Replay of 115 patches passed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `4067c61a05cd9fe958c8ab8629c843bbfa325e68`.
- `host`: [733 jobs inspected. No dynamic readiness inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `075a08f909b866b7b19c8982733a319fe36054ef`.
- `host`: [313323-byte trace, timed/panic reset, retained CRC and 115-patch replay passed. Runtime process state pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ac57b7a6a8d150634760d25c8b8db3003121fa65`.
- `device`: [K70U-F44m/boot.lab.bin. Positive event deliveries, SpringBoard syscall 128, PID 1 fstat64 at 8192, first trace CRC intact, A fallback 295 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `e8efc189e7d65320a5ee4cd21fed2ff01b7ee845`.
- `host`: [313165-byte host replay, mock PSCI request and 115 patches passed. Hardware reset latency pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `e8efc189e7d65320a5ee4cd21fed2ff01b7ee845`.
- `device`: [K70U-F44l/boot.lab.bin. First sample at 8192 retained, CRC OK, zero trailing bytes, Android A fallback 311 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `f8a074f8ead8ba4ba60502173c0555a2a58031cc`.
- `host`: [313102-byte synthetic baseline and fast reset simulations passed with forced writer, 430-byte suffix and rolling slot cases.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `f8a074f8ead8ba4ba60502173c0555a2a58031cc`.
- `device`: [K70U-F44k/boot.lab.bin. PID 1 passed the previous abort and reached at least 9217 calls. SpringBoard activation candidate, no display confirmation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `972fe417e12e5b74d7b13330e8038d4c8b2da101`.
- `host`: [Synthetic 313070-byte baseline and isolated fast-reset pilot passed, including corruption and retry simulations. Device retention unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `972fe417e12e5b74d7b13330e8038d4c8b2da101`.
- `host`: [115 patches applied. Native kernel build succeeded. Runtime state lookup pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/patches/xnu/ios27/0012-public-state.patch)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `590651770fe2241a394f121d9de1dc67a12291d5`.
- `device`: [K70U-F44j/boot.lab.bin. RAMVAR 8/0/31, 81/81, call 2854 ENOENT then SIGABRT at call 2858.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `ba1e3c29e3f193ce48c6d27bba39524e0e6fa142`.
- `host`: [313070-byte synthetic trace and 114-patch replay passed. Signal path not yet tested on device.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `ba1e3c29e3f193ce48c6d27bba39524e0e6fa142`.
- `device`: [K70U-F44i/boot.lab.bin. RAMVAR 8/0/31, 81/81, 22 successful PID 1 spawns then SIGABRT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [F44h trace replay. 24 unique candidate matches across 23 distinct paths. No executable or trace exported.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Identical F44h kernel and trace format in a locally verified payload.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F44g/boot.lab.bin. 13/14 successful PID 1 spawns. Last entry 1367 workq\_kernreturn. No panic, PID 1 exit or service identity captured.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `host`: [Synthetic 186084-byte trace and local catalog lookup passed. No child readiness inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and var_input.py --inspect --spawns PMSG</code>. Revision: `fbedbea158064dd2ce7cde8e20466d63e83a1cac`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches replayed on 24B156 arm64e. Boot timing still needs a device measurement.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay passed with Zig cc, 185489 bytes. The simulated TCR does not measure hardware.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py clang++</code>. Revision: `da41677bcb5a0356e21c183a4eee5ed1c59e6050`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `device`: [K70U-F44c/boot.lab.bin. SystemOS disk3s1, RAMVAR 4/2/0, 81/81, REGION 83/105/0. Signal 11 at the same unslid address as F44b.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local 24B156 cache address correlation</code>. Revision: `204bb98b5b36031f7a04cc34be42f3d2e0253e4f`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `device`: [K70U-F44b/boot.lab.bin, 966c370. HS-G1 104.86 MiB/s. ACCEPT, SystemOS disk4s1, DYLD\_FLAGS\_8. CALL \#520 syscall 536 returned 0. FAIL and REASON after \#646.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after Android A recovery</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Host resolver replayed 112 patches for arm64e 24B156 including the last two cache trace patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `device`: [K70U-F44/boot.lab.bin, kernel 83823b3, firmware 966c370. HS-G1 104.84 MiB/s, ACCEPT, SYS\_MOUNT\_OK /dev/disk1s1, DYLD\_FLAGS\_8, PID 1, 17/81 positive numbered reads, fcntl \#129 outstanding.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after boot_b header readback and Android A recovery</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `host`: [24B156. Found launchd configuration, log and run directories. The catalog lists 733 jobs. All eight sampled executables resolve to regular files.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `device`: [K70U-F43b/boot.lab.bin, firmware 966c370. INIT index=1 errno=0, launchd PID 1. FAULT \#1..32/\#128 all result=0. CALL \#128 returned from 153 with error=0. SYS02K observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read boot_b identity and pmsg-ramoops-0 after Android A recovery. Decode PID 1 records with python scripts/entry/boot_trace.py PMSG.</code>. Revision: `b441cafa54ce6a9fa8323e0ca12185ef061a75b9`.
- `device`: [K70U-F42/boot.lab.bin firmware 966c370. HS-G1 104.84 MiB/s. VRFREE VROK\!\! SUBMIT OSR001 OSUUID ROOT BIND POLICY AUTH. owner=1 readonly=1 mount\_device=selected\_device=rootdev=0x1000008 apple\_autherr=80 trust=0 owner\_authorized=0. No ACCEPT. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F42 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `dce666e3b205a9b91231d786baeeffa3fcaa3b64`.
- `device`: [K70U-F40/boot.lab.bin firmware 966c370. 480 bytes. G1GOOD VRLOAD VRHEAD VRYLD\! without VRWAKE before publication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F40 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `948162fb1b9c7494488cc2cb1a142d7a6b54ea43`.
- `device`: [K70U-F39/boot.lab.bin firmware 966c370. 1824 bytes. OSPASS SYPASS and NOTIFY OSSYNC OSPUB\! MSTATE OSMAT\! without OSBACK or first upper request.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F39 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `6cb891a5850ba8b3f3e475d7fbaf8096126a98c0`.
- `device`: [K70U-F38/boot.lab.bin firmware 966c370. 1776 bytes. VRREAD at 1201210 us, policy opening 175958 us, OSPASS and SYPASS then SUBMIT. No MSTATE or upper read observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F38 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `e8a54f9c33fd9219dfcc10f548feadb6b26a7639`.
- `device`: [K70U-F37/boot.lab.bin kernel 2801c8d firmware 966c370. 1648 bytes. G1GOOD, VRREAD, VROK\!\!, SUBMIT. 104.92 MiB/s for policy load. No ROOT or AUTH. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F37 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `088debee42c0d1d7a9758611add2260ad0616ac9`.
- `device`: [K70U-F36/boot.lab.bin kernel 243a9e7 firmware 966c370. 272 bytes, reached VRHEAD but no VRHALF or policy decision. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F36 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `434a0b1d6e9e7d39fd62a3a61f937dd2c5c08676`.
- `device`: [K70U-F35/boot.lab.bin on rothko, 966c370. 632 bytes. ROOT and AUTH reported 0x1000006, APFS errno 80, owner\_authorized 0. No ACCEPT or INIT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read boot_b header and decode pmsg-ramoops-0 using scripts/entry/boot_trace.py after Android A fallback</code>. Revision: `e23e540e11f5c575572a29310c0f67a8d2c8f6c5`.
- `device`: [F34 boot.lab.bin handover and 1712-byte device log. OS and SystemOS mounted. Root auth returned 80. The experiment continued to launchd exec and four EL0 faults. No verified root or launchd main loop.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/rothko-lab.md)
  Command: <code>Read F34 boot_b header, sdc93 geometry and pmsg-ramoops-0 on Android A</code>. Revision: `92e33047fe15f42540e1423cc20448f016c722e4`.
- `device`: [K70U-F26/boot.lab.bin 12 markers in 288 bytes. BASEOK CLASOK LISTEN SUBMIT WHOLER READOK WHOLER APPUUI. The descendant IOMedia UUID matched AppCryptex. Android A booted at 251 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `356faa9d1799e1870215eca70a07c1500f51c7eb`.
- `device`: [K70U-F25/boot.lab.bin observed 23 markers in 464 bytes. STORAG BLOCKD BLOCKR IMEDIA MEDBSD before PLATOK, APFSLD APCONT APVOLM VOLBSD SCHEME between ROOTIN and MDGOOD, then RDWAIT. No ROOTOK or MOUNT\!. Android A booted at 250 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `e99d90ab3f92bce1416a2027bde175364f2ce253`.
- `device`: [K70U-F24/boot.lab.bin MDADD\! MDNXSB RDWAIT. XNU registered a memory device with the expected 16 MiB APFS header. No root mount. Android A returned at 253 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `425700832c9835cdd3ca47f4348a28fa4b7fd085`.
- `device`: [K70U-F23/boot.lab.bin pmsg REF=3 XOU=102 IPV=01450000 with HCE=0. RDWAIT without ROOTOK or MOUNT. Android A returned at 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `cbd2572fcf7783af8cfa88bb789f8139fb89b2fb`.
- `device`: [K70U-F22/boot.lab.bin PWR and PHY e2f3000d PDN 0 CAP 55c7051f VER 400 HCE 0 then RDWAIT. No register writes. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `ad14ae795d862b4ccef46222512e9f9b3d8a87c7`.
- `device`: [K70U-F21/boot.lab.bin TOP 07050202 AO 00000000 then RDWAIT. No root or UFS access. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `a530be010bf694746aaf3044a67c503979e3dd2f`.
- `device`: [F20 boot.lab.bin reached RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback observed. A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `10a94c94c5192703779c57169b150182e558082e`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `device`: [K70U-F18/boot.lab.bin reached BSD initialization and the call to vfsinit. Android A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `7083ad36cf1debe671590d8d18b1d68151904832`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `device`: [K70U-F14/boot.lab.bin. 14 markers through PLATPM. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F14 boot_b and pmsg following recovery</code>. Revision: `4ba2aea92046db319326aeb556fca29a248ce1ef`.
- `device`: [K70U-F13/boot.lab.bin. 8 markers through STARTD. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F13 boot_b and pmsg following recovery</code>. Revision: `6ffd8982f892d0f9b0bc0d4dd20f9640bcb67107`.
- `device`: [K70U-F12/boot.lab.bin. 11 markers through CPUSLP. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F12 boot_b and pmsg following recovery</code>. Revision: `fd93b12a53842ece37ed0156a9f86edc50d071de`.
- `device`: [K70U-F11/boot.lab.bin. 25 markers through VMLIM\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F11 boot_b and pmsg following recovery</code>. Revision: `3029c4975e4b45090a674621cffaf4f20adfbe65`.
- `device`: [K70U-F10/boot.lab.bin. 8 markers through PLKTXT. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F10 boot_b and pmsg following recovery</code>. Revision: `9bd1d072d8d0c69a5dad4a6119ce0a6af43d2596`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. The static pending banner changed to a checked early clock result in ramoops.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. The boot\_b readback and previous kernel banner agree. All three negative refresh markers were rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. The boot\_b readback and previous kernel banner agree. All three negative refresh markers were rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17208-d01/init\_boot.img and vbmeta.img ran. XNU L:00002d02, PID 1 gate 0, no module request, black panel. A restored.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `2721d92f5466f7ef875ff758e516b07ea991cb25`.
- `device`: [K70U-b17208/boot.lab.bin returned L:00002d02. The display helper counted both boot layers. The panel did not show the logo.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. The marker joins the observed SecureDT root and initialized flag. Negative cases rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. The EL1t vector handled the SVC prefix. The diagnostic handler checked ELR and SPSR and executed ERET.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `622293df7b1751afc1961a3370450947baf517bd`.
- `device`: [Redmi K70 Ultra boot\_b b17202 recorded X:425b7001 at EL1 through the XNU entry and boot\_args loads. Intentional return before MMU. Automatic fallback to A succeeded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/entry-b17202.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' | python scripts/legacy/banner_evidence.py /local/K70U-b17202/boot.lab.bin /local/clean-native.macho</code>. Revision: `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.
- `host`: [Compiler checks passed for runtime authenticated null operations. Static authenticated null initialization and hardware PAC remain unqualified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/a9e52c6a62f583c181922cc382cc4779be097bb9/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

</div>
