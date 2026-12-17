# Google Pixel 3

[Soneoylys/UniXNU-blueline](https://github.com/Soneoylys/UniXNU-blueline)

<div v-pre>

Google Pixel 3: persistent Data and main display registration are observed; current owner focus is software rendering and eight-core bring-up. Run 51 proved ICC\_SGI1R\_EL1 generates no SGI on this Mu/DarwinBoot path; run 52 tests ARE\_NS preservation and GICR software-pend and panicked in a stackshot debugger-sync timeout on CPU 6. The run-52 phone dump is still outstanding.

Source record: [porting.toml](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/porting.toml), `d4951ff90c00ad37cc6ba92c92354259f47360c1`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- SoC: SDM845 \(4x Cortex-A55 + 4x Cortex-A75\), GICv3 0x17a00000/0x17a60000 stride 0x20000, 19.2 MHz counter, PSCI over SMC, virtual timer PPI 3 \(stock boot.img dtb 0\).
- Target OS: the unchanged iPad7,11 iPadOS 18.7.11 \(22H384\) restore image \(iPad 7th generation, the last arm64 non-arm64e iPadOS build\), OS profile ipados-18.7.11-22H384 on a UniXNU branch.
- Shared SoC layer: UniXNU-sdm845-common \(soc.toml, dts/sdm845.dtsi, configs/sdm845.config, drivers/ArmCpu\).

### Configuration {#configuration-configuration}

- Format 2 device selects SDM845 and the ipados-18.7.11-22H384 profile; the memory node is 0xb8000000+0xc6000000 with a 2 GiB DarwinBoot window.
- Kernel 17 enables eight CPU nodes and highest regular SDM845 OSM LUT requests. The owner-chosen unverified darwin root uses explicit root-auth/SystemOS development gates, measured SystemOS UUID and original Apple trust caches.
- Kernel 18 explicitly enables native RamBlock and the separate default-off development Data gate, selects a stable Data UUID and carries per-key AMFI queries.

### Procedure {#configuration-procedure}

- ./unixnu defconfig blueline\_defconfig -D &lt;device&gt;; ./unixnu fetch; ./unixnu status --json; ./unixnu tree

### Development findings {#configuration-findings}

- Format 2 on the unpublished ipados-18 profile \(xnu-11417.140.69\); component runtime names and source pins remain unchanged.
- Kernel 17 explicitly selects the existing Pocket Max development root-auth/SystemOS path for the owner-chosen unverified UFS root. Actual compiler records enable those gates and native code-signature hash caching. BOOT-ARGS-AUDIT.md records the comparison with Sheng.
- Run 25 advances to userspace child execution; kernel 18 adds persistence and the per-key query, while preserving signed entitlement decisions and authenticated owner mount requirements.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Local device/SoC/component commits and the unpublished Mac OS18 profile are required beyond the original feed pins. Current source revisions are recorded in docs/PROGRESS.md; the Windows reference checkouts are not all the active build sources.

### Next action {#configuration-next_action}

- Use the run-39 UFS/Data evidence to verify the missing 22H384 command-buffer selector contract before changing the active Mac AdrenoMetal frontend.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board file on UniXNU-sdm845-common; unixnu status on the build Mac resolves the ARM64, sdm845, OS and device layers with ArmCpu from the SoC repository.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/board.toml)

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Stock bootloader b1c1-0.4-7617406 \(XBL UEFI FD at 0x9fc00000\), boot.img and dtbo.img of SP1A.210812.016.C2 \(proprietary-files.txt\).

### Configuration {#firmware-configuration}

- uefi-blueline branch blueline \(uefi-sheng plus Platforms/Google/bluelinePkg\); BLUELINE\_VENDOR\_HW = 0, SimpleFbDxe on ABL's framebuffer 0x9d400000; boot header v1, text\_offset 0x80000.

### Procedure {#firmware-procedure}

- tools/windows/build-firmware.ps1 -NoVendor -Display simplefb; scripts/package-blueline-boot.py; fastboot boot \(docs/PROGRESS.md\).

### Development findings {#firmware-findings}

- ABL requires text\_offset 0x80000 in the kernel header \(run 1\).
- The Mu-only firmware reaches the UniXNU menu, reads the payload volume and the PM8998 keys \(runs 2-4\). Both stock-driver variants crash \(runs 3 and 5\).

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- No UFS, USB or charging in the Mu-only firmware.

### Next action {#firmware-next_action}

- Print the DRAM map ABL passes so dts/blueline.dts and dram\_size can be filled.

### Evidence {#firmware-evidence}

- `device`: [Run 4: the UniXNU menu from the payload volume, PM8998 keys working, no crash \(runs 1-5 in the same file\).](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)
  Command: <code>fastboot boot blueline-unixnu-mu-simplefb-menu.img</code>. Revision: `c8570314411b3b795f13adc8f1c190f3303cc35f`.

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Stock Pixel 3 DTB: virtual timer INTID 19, PSCI SMC, affinities 0x000..0x700; cpucc OSM power/performance windows 0x17d43000+0x1400 and 0x17d45800+0x1400.
- erikkunz/pixel3-ios 5849d065053d76759e28202c12eb17eb2f589d28 patches 0101/0106/0112/0117 and LOG.md: eight-core startup, firmware LUT clocks, coherent idle and write-fault-loop workaround.

### Configuration {#cpu-configuration}

- bluecpufreq=1 maps the measured domains, selects the highest non-turbo firmware LUT index and honors per-core DCVS. Nominal regular ADT frequencies: Silver 1766400000 and Gold 2649600000 Hz. Disabled controllers receive no writes.
- The SoC series omits whole-cache set/way flushing on coherent idle and adds development-only sdm845-fault-loop=1 recovery after repeated successful translation/write faults.
- Board defaults remain cpus=1 sheng-smp=0, but the current owner-authorized run-48 software-render payload retains run 47's cpus=8 sheng-smp=1 and armcpu-ipi-sgi=1. All eight measured affinities/clocks and other boot arguments are unchanged; passive CPU counters observe delivery without an active logger probe.

### Procedure {#cpu-procedure}

- Build kernel and payload on the Mac; inspect final symbols and actual FAT/ADT CPU properties; run ArmCpu tests/CpuFreq.cpp with clang++ ASan/UBSan; boot the eight-core image, then one-core fallback if needed.

### Development findings {#cpu-findings}

- Existing ArmCpu already supports eight PSCI slots and the SoC secondary patch matches Affinity1. Enabling E/P tags would exceed the one-cluster personality limit.
- The actual clock planner passes disabled/no-regular/turbo/termination/40-row/per-core tests with ASan/UBSan. Kernel 17 contains its clock counters and the fault-loop tunable; extracted ADTs contain all eight measured affinities and physical clock windows.
- Run 28 kernel 20 eight-core reaches userland after the AMFI fix, then panics in pmap teardown during stackshot activity. Run 29 one-core reaches persistent writable var and SpringBoard startup.
- Run 51 dump: every core, including the boot core, keeps SIGPdisabled, \`sgi\` stays 0 after 140 sent IPIs, and GICR ISPENDR0 never shows the IPI SGI pending; ICC\_SGI1R\_EL1 generates nothing on the Mu/DarwinBoot path. Run 49 \(SPI IPIs\) reached CPU 6 but missed one SIGPdebug. Run 52 therefore tests GICD\_CTLR ARE\_NS preservation, timed ICC\_SGI1R, and GICR software-pend.
- Run 52 panic photo: stackshot debugger rendezvous timed out on CPU 6 \(model\_dep.c:1182\), frames symbolize to DebuggerXCallReturn/handle\_debugger\_trap/kdp\_trap/stackshot\_trap/unix\_syscall. No dump yet, so the run-52 SGI test results and IPI delivery remain unread.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Eight-core stability, IPI delivery and actual clock measurements remain unqualified. SGI 1/SPI/GICR paths each still miss at least one core under stackshot; run 52 is the first test that records GICD\_CTLR and per-core SGI generation/pend. Dynamic power governance and suspend/resume are pending.

### Next action {#cpu-next_action}

- Read the run-52 UFS capture: \`\[gicd\]\` entry/after-are, per-core \`\[sgit\]\` \(ticks, HPPIR1, ISPENDR0, taken, remote taken\), \`\[smp\]\` sig/check and \`\[gicr\]\`. Decide the IPI path \(keep SGI 1, enable armcpu-gicr-ipi, or SPI\) only from that evidence; do not change the ARE\_NS firmware patch or debug-ack timeout from the panic photo alone.

### Evidence {#cpu-evidence}

- `source`: [Stock-DTB register/affinity evidence; pixel3-ios patch provenance and XNU 11417 adaptation.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/BOOT-ARGS-AUDIT.md)
- `source`: [Prepared run 25: kernel 17 builds; actual planner ASan/UBSan and final binary/FAT/ADT checks pass. ArmCpu.cpp SHA-256 f0572f7d6f5fcbba97e541984b95751dd5c75d39ddf4b8c8160097a5dcd78f1a; source is uncommitted, hardware is pending.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- DRAM base 0x80000000, 4 GiB \(every retail Pixel 3\); ABL fills the stock /memory on the phone. Carve-outs of the stock DTB are in bluelinePkg's memory map.

### Configuration {#memory-configuration}

- dram\_size 0x100000000, matching the DTS memory node \(the ADT /chosen dram-base and dram-size, which the iOS 18 arm\_init requires\).
- owned\_memory\_size 0x80000000: a 2 GiB DarwinBoot window. The window is one contiguous run of the UEFI memory map, so it is smaller than the RAM; the firmware declares 0xB8000000 + 0xC8000000 as one static region \(run 6: before that the largest run was 134 MiB; run 7: two adjacent entries, and DxeCore allocates inside one entry only\).

### Procedure {#memory-procedure}

- Measure the DRAM ranges on the phone.

### Development findings {#memory-findings}

- Not measured yet.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- The 4 GiB size is the nominal part size, not read on this phone. The largest free run for the window is not measured: DarwinBoot prints it \(NO WINDOW ... BIG RUN\) when a request does not fit.

### Next action {#memory-next_action}

- Run the rebuilt blueline-unixnu-mu-simplefb-xnu18.img \(run 8\) and see whether DarwinBoot allocates the 2 GiB window.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `VirtioMmioBlock`, `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- UFS 2.1 host qcom,sdm845-ufshc at 0x1d84000, apps\_smmu stream 0x100 mask 0xf; MICRON 128GB-UFS-MT. Root image partition darwin on LUN 0 \(native-ufs-partition=darwin\): first\_lba 0x5f9000, last\_lba 0x1dc36ff, 4096-byte blocks, fastboot partition-size:darwin 0x17CA700000, split from the end of userdata \(was 0x1f9000..0x1dc37fa, read by NativeUfs in run 20\); Android keeps userdata 0x1f9000..0x5f8fff \(16 GiB\).

### Configuration {#storage-configuration}

- ShengUfs resolves to the SDM845 NativeUfs copy; CONFIG\_XNU\_NATIVE\_UFS\_VERIFIED=n is the owner choice. Measured darwin geometry and read-only OS/SystemOS windows remain. SystemOS publishes first.
- The development BSD-device lookup requires the exact 22H384 SystemOS UUID 3C5B8DDB-FEED-44F1-852D-F5F64FAB3EBB and exactly one IOMedia descendant under this driver's attached SystemOS window. The kernel mounts it read-only as a union over / before launchd.
- RamBlock packed 80 GiB Data seed, UUID 789552B2-C2BA-476F-BE80-99D2ECA02A7C; write overlay LBA 0x98347f..0x1d836ff within darwin, 1 GiB tail reserve. debug-data-mount=1 -apfs\_shared\_datavolume sheng-data-persist=2; authenticated owner Data mount remains off.

### Procedure {#storage-procedure}

- Run 29 kernel 20 one-core: inspect the persistent store header/bitmap across two boots; dump bitmap-selected pages through TWRP; reconstruct the stable APFS Data seed plus overlay on the Mac and mount read-only. Commands and hashes: docs/PROGRESS.md run 29.

### Development findings {#storage-findings}

- Run 25 photo confirms userland child execution after the prior root-auth wall, but does not show SystemOS/Data mount logs. Kernel 17 had no Data seed or writable var.
- Kernel 18 copies 41 initial var files from the unchanged 22H384 OS and adds empty upstream fixture directories. Data mount refuses volatile/failed storage and checks the actual device/APFS/writability. Host tests pass for fresh/resumed overlays and failure paths.
- Run 29: store resumes with generation 1 by design; bitmap nonzero bytes grow from 9465 to 9825 on the second boot. The 78388 written pages \(306.2 MiB\) reconstruct readable var logs. Persistent writable var is device verified.
- Readback logs show 103 processes and repeated SpringBoard SIGTRAP because main CADisplay is missing; this is the next display/GPU issue.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- Persistent writable var and logs are observed on this phone. GPU addon staging must preserve the stable Data identity, UUID and store geometry. Block verification remains owner-selected disabled. Full SpringBoard operation and display are pending.

### Next action {#storage-next_action}

- Keep the stable seed and existing root/store; stage GPU files without resetting or replacing Data identity.

### Evidence {#storage-evidence}

- `source`: [Measured window, immutable seed identity, upstream overlay/mount gates and reproducible commands; 22H384 bindings 190 virtual slots/24 overrides/zero unresolved imports.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PERSISTENT-DATA.md)
- `host`: [Device base plus recorded uncommitted changes. Run 26 candidate: 16 actual mount-path cases and RamBlock tests under ASan/UBSan; hardware pending.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)
  Command: <code>python3 ~/blueline/ios18-tools/check-paths.py; bash ~/blueline/ios18-tools/check-overlay.sh</code>. Revision: `2470d1acea847b480df66c5b914a2e28f0442151`.
- `device`: [Run 29: two one-core boots grow the persistent bitmap; Data overlay readback reconstructs readable APFS var and live userland logs.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)
  Command: <code>fastboot boot build/boot/blueline-unixnu-mu-simplefb-xnu18-k20-onecpu.img (two boots); TWRP dd header/bitmap/pages and adb pull; hdiutil attach -readonly -nomount -imagekey diskimage-class=CRawDiskImage ~/blueline/data-readback/run29-data.img</code>. Revision: `2470d1acea847b480df66c5b914a2e28f0442151`.

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- 1080x2160 panel; ABL's continuous splash at 0x9d400000 \(cont\_splash\_region, 0x2400000\).

### Configuration {#display-configuration}

- GopFramebuffer NativeLegacyDisplay uses the derived 22H384 368-slot ABI, board startup/observers and ABL GOP. Display scale 3 gives 360x720 logical points; the foreign SM8550 direct-DPU path is not used.
- Since run 46 \(owner, 2026-10-28\): software rendering. The kernel archives are built with CPU\_COPY=1, so the CPU copy stays, with fajita's write-combined framebuffer and cached source reads \(fajita-fb-wc=1, fajita-fb-src-cached=1\); offline-legacy-cpu-present=1 retires each swap after its copy. The GPU candidate \(sheng-fb-gpu=1 through NativeGOPPresenter, CPU copy removed\) is off until input and the rest work.

### Procedure {#display-procedure}

- Build package/build-blueline-display.py against the original 22H384 kernelcache and candidate; byte-check bindings, link the board hooks, then inspect CADisplay discovery and separate swap/transfer/GPU completion counters in phone readback.

### Development findings {#display-findings}

- Firmware console/menu work \(runs 2-4\). Run 29's missing CADisplay caused SpringBoard SIGTRAP; run 30 readback subsequently confirms FB Count 1, a main CADisplay and 1080x2160 pixels at scale 3.
- The 16383x16383 current-mode log is an all-ones mode ID, not the real framebuffer size \(run 30 shared-cache analysis\). Slot 355 dpLinkState is implemented for the run 31 timeout logging path.
- Run 39 UFS readback has display stage 10 and presenter initialized, but zero swap validations/refusals, refused GPU offers, transfers, retirements and GPU completions in all 509 retained slots. Seven backboardd reports abort on unsupported setResponsibleTaskIDs:count: during QuartzCore Metal command-buffer setup; no presented frame is qualified.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Display discovery is observed, but no GPU-rendered frame, successful GPU scanout or backlight control is qualified. Status remains implemented because full presentation criteria are unmet. Scale 3 is not a verified iPhone MobileGestalt idiom.

### Next action {#display-next_action}

- Verify/fix the OS18 Metal command-buffer interface gap first; then correlate plugin scanout startup with swap validations, transfer status, retirements and GPU completions on a new candidate.

### Evidence {#display-evidence}

- `source`: [Original kernelcache slot/field/binding derivation and current board integration paths.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/DISPLAY-22H384.md)
- `source`: [Run 30 readback confirms display discovery; runs 31-39 record integration and latest photo limits separately from unverified GPU presentation.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)

## Input {#input}

`implemented`

Components: `ShengHidInput`.

### Hardware and dependencies {#input-inputs}

- PM8998 PON \(power, RESIN volume down\) and GPIO6 \(volume up\) over the SDM845 SPMI arbiter v5 \(core 0xc440000, obsrvr 0xe600000, cnfg 0xc40a000\).
- 22H384 IOHIDFamily-2115 IOHIDDevice: vtable 0xfffffff006d64688, C2 0xfffffff005c7ae5c, D2 0xfffffff005c7ae80, gMetaClass 0xfffffff007be2960 \(kernelcache addresses; prelinked at -0x1000000\), 207 slots, pure slot 180, 0xd0 bytes.

### Configuration {#input-configuration}

- Firmware: BluelineKeyInputDxe \(uefi-blueline\).
- Kernel 32: BluelineButtons.cpp polls PON RT\_STS every 20 ms \(read-only observer channel\) and feeds ShengHidInput 5f3a37c NativeHidInput report 2 \(Consumer Power, Volume Decrement\) on the original IOHIDFamily; started from native\_legacy\_display\_late\_probe; blueline-keys=0 turns it off.

### Procedure {#input-procedure}

- build-blueline-kernel-archives.sh runs build-blueline-hid.py \(ABI checks against the kernelcache and the built kernel\) and links libBluelineHid.a into libAdreno740.a.

### Development findings {#input-findings}

- The firmware key driver works on the phone \(run 4\).
- Run 40: PreBoard dims the display for idle after 30 s and nothing can wake it without input.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- No touch. Volume up is not read \(GPIO 6 as ABL leaves it does not follow the key\).
- Kernel keys not yet run on the phone.

### Next action {#input-next_action}

- Run 41: press power with the display dark; read the \[keys\] log line.

### Evidence {#input-evidence}

- `source`: [Run 41 preparation: build-blueline-hid.py passes its ABI checks \(207 slots, 52 bindings\) against the 22H384 kernelcache and kernel 31.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoMetal`, `AdrenoFirmware`, `AdrenoPM4`, `ArmSmmu4K`.

### Hardware and dependencies {#gpu-inputs}

- Pixel stock SP1A.210812.016.C2 DTB0: chip 0x06030001, GPU 0x05000000/0x40000, GPUCC 0x05090000/0x9000, GMU 0x0506a000/0x30000, SMMU 0x05040000/0x10000; IRQs 300/304/305.
- A630 GPU SID 0, secure SID 2/1, GMU user/kernel SIDs 4/5. Stock 257..710 MHz GPU OPPs, initial 257 MHz; GMU common 200 MHz level. Firmware hashes pinned in firmware/adreno630.json.
- A630 RSCC GMU+0x23000 and SDM845 PDC subwindows 0x0b280000/0x0b480000; ZAP reservation 0x8c415000/0x2000. Board XO is 19.2 MHz. Run 30 reads command-db 0x85fe0000, size 0xdc0, version 1; later runs survey five SMMU banks/SMRs and select unowned slots.

### Configuration {#gpu-configuration}

- Reuse UniXNU NativeAdreno memory/VM/client interfaces with explicit A6 ring/CP/context profiles; SDM845 operations live in UniXNU-sdm845-common/kits/Sdm845Gpu and stock OPP policy stays in the device package.
- The board lifecycle links the core, pinned firmware, native publication and a 22H384 IOAcceleratorES binding. The A740 service/SM8550 platform are excluded. Keep NativeAdreno ABI v2 \(128 IBs\); do not copy flame ABI-v1 client binaries.
- blueline-gpu=2 enables the full GPU/Metal candidate \(off since run 46, software rendering\); one CPU, GPU-only presentation, no bars and the existing Data seed remain required. The Mac plugin disables A740 replay and accepts the observed OS18 600-byte \_MTLDevice base.

### Procedure {#gpu-procedure}

- Use the board archive builders and Mac OS18 profile, then build Turnip/AdrenoMetal and package the GPU addon without changing Data identity. Inspect firmware/HFI, CP/fence/ZAP, publication, userspace discovery/rendering and presentation as separate checkpoints; commands/hashes are in docs/PROGRESS.md.

### Development findings {#gpu-findings}

- Historical host checks cover legacy HFI \(54 compiled AArch64 cases\), command-db bounds \(902\), board policy \(21\) and A6/A7 ring/CP/context lifetime. SDM845 platform checks reached 992 after RSC changes; these fixtures are not hardware rendering proof.
- Runs 30-38 qualify bring-up incrementally: GPLL0 FSM behavior, CX-before-memnoc ordering, single volatile SMMU MMIO, unused-slot S2CR quirk, RSC sequencing and value-before-deadline HFI polling. Run 38 reaches CP fence/ZAP checks and Metal accelerator registration.
- Run 39 readback matches plugin CDHash 5bbc1760f7e4b59d1f66c2fc9a7c4446b2e2ab86. Markers 6802/6803 show device made/returned to discovery; 34 opens/grants/closes, 4728 calls, zero refusals, attributed to backboardd. This progresses beyond run 38's \_MTLDevice ABI refusal.
- Seven backboardd reports show SIGABRT/NSInvalidArgumentException for unrecognized setResponsibleTaskIDs:count:; QuartzCore start\_command\_buffer/start\_render\_encoder is the shared exception path. The active Mac frontend lacks this selector; verify its actual receiver and 22H384 signature before coding.
- No GPU presentation is recorded. The UFS logger continues to uptime 1266s and 674 rounds with zero errors; the final pre-read gpu+2018 marker is not a whole-machine hang diagnosis.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Device creation/discovery is observed, but backboardd aborts on an unsupported OS18 selector before a completed frame. Pipelines, known rendered output, sustained submissions, GPU scanout and performance remain unverified; status stays implemented.

### Next action {#gpu-next_action}

- Verify the 22H384 setResponsibleTaskIDs:count: call contract and actual receiver in active Mac AdrenoMetal; add a focused test and smallest correct compatibility implementation, then build/check before a new phone candidate.

### Evidence {#gpu-evidence}

- `source`: [Board lifecycle connects SDM845 power/HFI, A6 CP/fence/ZAP checks, native publication and the 22H384 accelerator.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/package/BluelineGpu.cpp)
- `source`: [Pinned references and stock firmware/DT facts; current checkpoint separates bring-up/device creation from unverified rendering and presentation.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/GPU-A630.md)
- `source`: [Run 39 attached UFS/Data capture: device creation markers, 1266s logger uptime, seven matching unsupported-selector backboardd reports and zero GPU completions. No runtime fix/build during analysis.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)
- `host`: [Historical device base plus then-uncommitted component/SoC changes: 30 ARM64/iOS core objects and board policy; host fault/reference checks passed before hardware integration.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/GPU-A630.md)
  Command: <code>Sdm845Gpu/build-native.py; package/build-gpu-policy.py; tests/platform.c; tests/command-db.c; tests/register-policy.py</code>. Revision: `2470d1acea847b480df66c5b914a2e28f0442151`.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- WCN3990 Wi-Fi.

### Configuration {#network-configuration}

- None.

### Procedure {#network-procedure}

- Pending.

### Development findings {#network-findings}

- None yet.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Not started.

### Next action {#network-next_action}

- Later.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- ADSP audio.

### Configuration {#audio-configuration}

- None.

### Procedure {#audio-procedure}

- Pending.

### Development findings {#audio-findings}

- None yet.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Not started.

### Next action {#audio-next_action}

- Later.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PM8998/PMI8998.

### Configuration {#power-configuration}

- None.

### Procedure {#power-procedure}

- Pending.

### Development findings {#power-findings}

- CPU OSM requests are implemented through ArmCpu in the SoC repository, based on pixel3-ios and stock-DTB ranges; firmware retains voltage/thermal control. Battery, brightness, PMGR service and suspend/resume are not implemented.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- No actual clock/thermal measurement on this phone; no dynamic CPU governor, battery driver or suspend/resume validation.

### Next action {#power-next_action}

- Later.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`implemented`

Components: `SoftwareAES`, `RamBlock`.

### Hardware and dependencies {#packaging-inputs}

- The OS profile's IPSW members, trust caches and prelink roots.

### Configuration {#packaging-configuration}

- Latest candidate: run 48/kernel 39, eight-core SGI-1 software-render payload, CPU\_COPY=1, no GPU addon or colour bars. Original Apple trust cache and stable packed 80 GiB Data seed/UUID/geometry remain unchanged. Android header v1/text\_offset 0x80000, existing Mu firmware and 80 MiB payload; exact hashes in docs/PROGRESS.md.

### Procedure {#packaging-procedure}

- Build kernel/plugin/payload on the Mac and package with scripts/package-blueline-boot.py on Windows. Preserve named candidates. Verify archive contents/hash; capture the phone UFS log before booting another XNU candidate.

### Development findings {#packaging-findings}

- Run 48 rebuilds board archives, kernel/prelink and payload on the Mac, then packages on Windows. Final kernel startup disassembly has no active probe call; only BluelineLog.o differs among the 42 merged archive objects. CPU copy is kept; actual FAT hashes and eight-core SGI-1 loader arguments pass.
- Boot image SHA-256 54d3ab2130ab31f341f505f658d7cdc1638ca43ac9e7e5666dc73aeb8317d481 \(84951040 bytes\); four-file archive 87708811a7cde90635bdeab4db30fda74480955ca07b9cb0f7bf79b2366c548d \(8593810 bytes\). Manifest, 7z test, boot image round-trip and full local/external download hashes pass. Prior run-47 image is untouched.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Run 48 host checks are not a phone result. Watchdog root cause/recovery and eight-core IPI delivery remain unconfirmed; a targeted probe-removal candidate is provided rather than a claimed hardware fix. Device logger edits remain uncommitted, with source hashes recorded.

### Next action {#packaging-next_action}

- Owner temporarily boots run 48 once and returns a UFS capture before another XNU boot; preserve root/Data inputs and separate host checks from hardware boot, CPU, storage, display, input and GPU observations.

### Evidence {#packaging-evidence}

- `source`: [Payload volume builder used for runs 3-5.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/scripts/build-blueline-payload.py)
- `host`: [Kernel and prelink succeed on the Intel build Mac \(Xcode 26.6\): kernel.macho sha256 eabccbc2..., experimental candidate \(loadable=false, runtime unqualified\).](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)
  Command: <code>./unixnu build kernel -D ../UniXNU-blueline</code>. Revision: `d799c7aaa33aef9f9a5ce077305d36e514daca68`.
- `host`: [Device base plus recorded uncommitted changes. Prepared run 26: kernel 18 ad622a97dd41b69463fec44ccd70e3b5685128e317b2b74a30a9350fb0d00198; both boot image verifiers PASS.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)
  Command: <code>python build/resume-k18/verify-eightcpu.py; python build/resume-k18/verify-onecpu.py</code>. Revision: `2470d1acea847b480df66c5b914a2e28f0442151`.

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Photos of the phone screen; fastboot getvar all.

### Configuration {#diagnostics-configuration}

- Panic/status text retained, all diagnostic colour bars/blocks disabled. BluelineLog writes the bounded last 32 MiB of darwin from LBA 0x1dc1700 every two seconds and at GPU status checkpoints. SHLOG001 v4 slots hold status, driver ring and, since kernel 31, Metal plugin/client telemetry; persistent Data enables separate var readback.

### Procedure {#diagnostics-procedure}

- Boot the existing TWRP reader and run the bundled blueline-dump.ps1 without -Data initially; decode blueline-log.bin with scripts/blueline-log.py. Use -Data only if var evidence is needed. Capture before another XNU boot replaces the header/message buffer.

### Development findings {#diagnostics-findings}

- Run 27's AMFI note identified the stack-headroom check; kernel 20 fixes that isolated shift. Run 29 var readback proves persistent userland and the former missing CADisplay failure.
- Run 47 image hash and two identical watchdog attempts are owner-confirmed. The supplied recovery archive contains an 18-minute boot 0x1ce64c8b without the run-47 probe line; it is likely retained earlier evidence, not a result for either failing attempt.
- Run 48 removes automatic interrupt probing from logger startup while preserving passive CPU counters, SGI 1 and software rendering. Full compile, archive object comparison and final kernel disassembly confirm only BluelineLog.o changes and no logger-startup probe/selftest call. Root cause still needs phone evidence; no watchdog policy or panic-screen disabling change.
- Run 51 dump 0x1fddd974 \(134 rounds, 266 s\): all eight cores keep SIGPdisabled, \`sgi\` 0 after 140 IPIs, GICR ISPENDR0 never pending for the IPI SGI; the logger records \`\[cpu\]\`, \`\[gic\]\`, \`\[smp\]\` and \`\[gicr\]\`.
- Run 52 adds \`\[gicd\]\` \(GICD\_CTLR entry/after ARE\_NS\) and per-core \`\[sgit\]\` tests plus a firmware patch that keeps ARE\_NS at ExitBootServices. Its panic photo shows a stackshot debugger-sync timeout on CPU 6; the dump is still needed to judge the SGI tests.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- No serial/USB kernel console, panic-flush hook or automatic fastboot return. UFS headers and panic photos carry no image hash, so a capture or photo is tied to a build only by context and artifact hashes. The run-52 panic photo does not resolve the SGI/ARE\_NS tests.

### Next action {#diagnostics-next_action}

- Capture the run-52 UFS window through TWRP before another XNU boot and read boot ID, \`\[gicd\]\`, \`\[sgit\]\`, \`\[smp\]\`, \`\[gicr\]\` and msgbuf together; keep the panic photo with its transcription and the image hash.

### Evidence {#diagnostics-evidence}

- `source`: [Device runs and current photo limits are recorded separately from prepared candidates and host archive checks.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/docs/PROGRESS.md)
- `source`: [Bounded UFS writer, checkpoint locking and per-slot GPU/plugin telemetry.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/package/BluelineLog.c)
- `source`: [Host decoder for raw SHLOG001 windows read by the TWRP dump script.](https://github.com/Soneoylys/UniXNU-blueline/blob/d4951ff90c00ad37cc6ba92c92354259f47360c1/scripts/blueline-log.py)

</div>
