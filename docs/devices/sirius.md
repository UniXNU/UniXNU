# Xiaomi Mi 8 SE \(sirius\)

[57UU/UniXNU-sirius](https://github.com/57UU/UniXNU-sirius)

<div v-pre>

Xiaomi Mi 8 SE boots XNU 23.6.0 and iPadOS 17.7.11 through U-Boot UEFI with persistent eMMC Data. All eight cores use 16 KiB pages. Adreno 616 uses 4 KiB GPU pages and NativeMetal ABI 2 for the phone UI. Networking, audio and suspend remain unfinished.

Source record: [porting.toml](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/porting.toml), `918ecbdba2300a314b5c1146651f0f69570dd827`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `device-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [boot-chain](#boot-chain) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Xiaomi Mi 8 SE with SDM710 and eMMC. The measured baseline is the 4 GB model. A second unit has 6 GB. The SoC feed owns GIC-500, the 19.2 MHz counter and PSCI over SMC.
- The iPad7,1 21H461 profile supplies the IPSW identity, prelink roots, slide, early initializer and original trust modules.

### Configuration {#configuration-configuration}

- Format 2 resolves ARM64, SDM710, iPadOS and the device in that order. Keep patches/xnu/series last. The default CPU page size is 16384.
- The presentation identity is iPhone13,2 with a D53g phone layout. The system volumes and prelink remain on the iPad7,1 profile.

### Procedure {#configuration-procedure}

- Run scripts/prepare-unixnu.sh to clone or check the sibling 57UU/UniXNU checkout. Select sirius\_defconfig, fetch sources and inspect ./unixnu status --json and ./unixnu tree.

### Development findings {#configuration-findings}

- 22H390 now pins the 11-file NativeMetal ad9c3c7 + wallpaper graphics pair \(trust a5426a96..., addon a266550f...\), sets sirius-pts=360 with display-scale=3 for 1080x2240 DPU 4.1 zero-copy direct scanout \(59.67 fps verified on device\) and enables sirius-bt-native=1 while keeping boot-args under 1000 bytes.
- 22H390 selects sirius-pts=360, dpu-scanout=2 and the guarded 504 MHz cap. Its chosen display scale and driver default are 2. The tuned IRQ comparison uses 994 bytes. 21H461 keeps its original kernel arguments.
- The 22H390 BCM2837 build has CONFIG\_VNODES=1024. Boot4 lacked /defaults/kern.maxvnodes, so bsd\_startupearly clipped its RAM estimate. The override supplies a 32-bit 66560 like the 4 GiB 21H461 profile. Both generated device trees retain sleep-disabled=1.
- The power archive includes the WCN3990 probes on both 16 KiB profiles. 22H390 enables Bluetooth, audio ID, Wi-Fi preflight and camera ID by default. 22H390 adds ca-triple-buffer=1 and queues initial DBV 512. 21H461 keeps its original boot arguments and firmware brightness.
- The opt-in J171AP 22H390 profile selects Darwin 24.6.0, XNU 11417.140.69 and a separate 69-patch series. The ADT matches OS volume C14D385C-1CEA-4BB7-A6CB-67A37F310C92. All 80 default 21H461 patch hashes and their order are unchanged.
- The default USB console uses mode 3. The 512 MiB owned\_memory\_size is the contiguous bootstrap allocation. The ADT reserves 64 exclusion slots. Both RAM variants use the same configuration.
- Kernel, Data seed and porting checks use 57UU/UniXNU at 3d137320318c3076cc20d27df4c1a98587b519f0. The fork already includes the component catalog and packager changes.
- Profile lists replace inherited values. A selected component must reach the archive list or have a named embedding recipe. The Adreno6xx build is embedded in build-sirius-gpu.py.
- The launchd mount phases require a boot-set identity under /chosen. Preserve the Data UUID and both read-only SHNGROOT windows on updates.

### Completion criteria {#configuration-completion}

- The selected layers resolve to the expected pins and the finished image starts the eight-core system, applications and graphics service.

### Current limits {#configuration-limits}

- These partition bounds, PMIC configuration and volume identities are specific to the reference phone.

### Next action {#configuration-next_action}

- After changing a source pin, inspect the patch order, archive list, ADT, trust modules and Data UUID before deploying.

### Evidence {#configuration-evidence}

- `device`: [The 21H461 image reached launchd, SpringBoard and backboardd with eight CPUs, 28 read-only application views and the selected phone canvas.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Board overrides, geometry, resources and component ownership.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/board.toml)

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- The pinned U-Boot provides GOP, eMMC, EFI services and a FAT volume on vendor. The framework supplies UniXNU.efi.

### Configuration {#firmware-configuration}

- The payload loader selects Payloads/DarwinBoot.efi through EFI/UniXNU/unixnu.toml. Boot files and the automatic boot marker live on the same volume.

### Procedure {#firmware-procedure}

- Verify the completed FAT image, reboot with the normal boot environment and inspect the XNU memory window and first GPU copy.

### Development findings {#firmware-findings}

- Synced DarwinBoot with upstream UniXNU \(e27fa7b, 44dd5f0, f47689c, 5243c68\): cleans DarwinEnter instructions to PoC before disabling MMU/caches, hardens ExitBootServices and handoff square cache flush, and reports outside-window memory and floor while preserving SGI-only GIC prep and INTID 19. Host test drivers/DarwinBoot/Test/outside.c passes; device boot verification is pending.
- DarwinBoot examines the full map on every ExitBootServices attempt. It adjusts the DRAM endpoint and both boot bases, then publishes aligned holes and the usable byte count. Only the diagnostic summary is limited to 32 entries.
- The build verifies the GMU, SQE and ZAP files against their pinned digests before embedding them. See proprietary-files.txt for firmware provenance.
- DarwinBoot prepares only the SGIs before ExitBootServices. ArmCpu unmasks INTID 19 after it has a handler.
- The firmware reports free runs and the merged UEFI map under /chosen. Physical placement can change across builds.

### Completion criteria {#firmware-completion}

- The marker selects the EFI entry, DarwinBoot loads the kernel and sidecars, and XNU publishes its memory and display geometry.

### Current limits {#firmware-limits}

- This device uses the U-Boot finalizer. The standard UEFI firmware builders for other devices do not generate its boot partition.

### Next action {#firmware-next_action}

- Check the GIC mask, GOP stride and final memory map after changing either EFI binary.

### Evidence {#firmware-evidence}

- `device`: [An unattended reboot reached XNU, reported the 0xaa000000-byte window and presented the 1170 by 2532 surface through GOP.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Firmware URLs, SHA-256 digests and the source of each system module.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/proprietary-files.txt)
- `source`: [Firmware memory and interrupt handoff.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/drivers/DarwinBoot/DarwinBootPkg/Driver/DarwinBoot.c)

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Six Kryo 360 efficiency cores and two performance cores use Affinity1 0 through 7. GICD is at 0x17a00000 and GICR at 0x17a60000.

### Configuration {#cpu-configuration}

- ArmCpu claims the eight CPU nodes with sheng-smp=1, cpus=8, armcpu-self-ipi=1 and armcpu-timer-intid=19. Enable the native architectural timer and PAN.

### Procedure {#cpu-procedure}

- Capture SIRIUS core for each MPIDR. Check CurrentEL, ID\_AA64MMFR0\_EL1 and TG0/TG1 on all eight cores against the active 16 KiB configuration.

### Development findings {#cpu-findings}

- Synced ArmCpu with upstream eac4e92: raised ARMCPU\_SPI\_SLOTS from 24 to 64 with a 64-bit IRQ dispatch mask fix while preserving INTID 19, sheng-smp=1 and PAN. Verified by host tests and the 22H390 container kernel build; device verification is pending.
- On the 4 GB phone, 22H390 boot3 recorded eight EL1 IRQ samples with TG0/TG1 2/1, topology=8 available=8 run=7 irq\_mask=ff finalized=1. CPUs 1 through 7 each reached step 7 with PSCI status 0.
- On the 22H390 BCM2837 build ml\_processor\_register starts each CPU. ArmCpu now sets its number and initial state first, cleans sysreg\_restore and cpu\_ttep before CPU\_ON, and waits for actual online CPUs before scheduler completion. The 21H461 path still calls processor\_start.
- Crossing the 64 GiB L1 boundary requires both L1 entries and disjoint low-global reservations. Bootstrap mappings stay within the 512 MiB allocation. The loader matches the kernel address modulo 32 MiB even when free banks below the kernel move the physical and virtual bases.
- The virtual timer is PPI 3, INTID 19. The BCM local interrupt route is absent. The board keeps GIC affinity routing enabled.
- The six little cores report MMFR0 0x101122 and the other two report 0x101124. All advertise TGran16=1. EL1 uses TG0/TG1 2/1 for 16 KiB pages.
- The native PAN configuration is required for copyin and copyout across exception entry and context switches.

### Completion criteria {#cpu-completion}

- All eight CPUs report matching page settings and the kernel reaches a working user space with the board timer.

### Current limits {#cpu-limits}

- Boot3 confirms all eight cores on 22H390. The first capture lacks the evidence needed to distinguish which startup change restored SMP. Timer and IPI latency per core remain unmeasured.

### Next action {#cpu-next_action}

- Collect independent interrupt counts on each cluster when changing interrupt or idle handling.

### Evidence {#cpu-evidence}

- `device`: [Cores 0 through 7 reported EL1, TGran16=1, TCR 0x226519a519 and TG0/TG1 2/1. The launchd checkpoint confirmed 16384-byte pages.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.

## Memory and DMA {#memory}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- The DTS bounds the whole family at 0x80000000 through 0x1ffffffff. The final EFI descriptors determine memory ownership on each device. GOP lives at 0x9c000000.
- SDCC1 ADMA2 needs 32-bit DMA buffers. The GPU uses 4 KiB pages in its own SMMU.

### Configuration {#memory-configuration}

- The 16 KiB XNU 10063 configuration uses 39-bit virtual addresses and 32 MiB bootstrap blocks. The active package and image checks require this CPU page size.
- Keep the kernel page size separate from GPU descriptors. Check DWC3 DMA alignment and width. Leave the application SMMU stream registers as configured by firmware.

### Procedure {#memory-procedure}

- Check NEMMC window and SIRIUS startup against kernel.json. Exercise the cross-page client command test, eMMC and USB transfers before interactive rendering.

### Development findings {#memory-findings}

- Boot4 recorded 637 distinct process exits with jetsam namespace 1 and vnode reason 3 from 55.3 to 89.4 seconds. XNU 11417 defaults to overflow deallocation, with a maximum twice desiredvnodes. Check desired=66560 max=133120 and vnode\_exits=0 through normal startup on the next 22H390 boot.
- The Darwin 24 patch uses vm\_page\_get for the linear page array and excludes EFI holes from both startup release paths. The linked boot TCR has TG0=2 and TG1=1 and arm\_init sets PAGE\_SHIFT\_CONST to 14. Physical bank admission still needs a device log.
- On the 4 GB phone the usable total is 0xe8f08000 bytes, up 1007.03 MiB. The XNU 10063 backport preserves the linear page numbers, leaves holes unmapped and skips them during allocation. Low free banks return through ml\_static\_mfree. Host tests cover gaps, runtime memory, unaligned boundaries and addresses above 4 GiB.
- Before reusing an intermediate user page table, invalidate the full range covered by its descriptor. Keep ordinary leaf invalidations local to the affected pages.
- The managed span crosses 4 GiB, so the eMMC transport explicitly bounds its bounce buffer. The GPU subdivides each CPU page into four SMMU pages.

### Completion criteria {#memory-completion}

- The native kernel executes applications, performs DMA and switches GPU address spaces without translation stalls.

### Current limits {#memory-limits}

- Only the 4 GB layout is device verified. The 6 GB layout has host coverage. The amount reclaimed depends on the final EFI map and heap peak.

### Next action {#memory-next_action}

- Capture the same counters on the 6 GB model and stress low and high pages alongside eMMC, USB and GPU transfers.

### Evidence {#memory-evidence}

- `source`: [UEFI span, excluded ranges, usable memory and linear VM page count.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-memory-display.log)
- `device`: [XNU reported 16384-byte pages, DWC3 allocated 0x4000 bytes, the GPU reported 4096-byte descriptors and the two-page client command verified successfully.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.

## Storage and root {#storage}

`device-verified`

### Hardware and dependencies {#storage-inputs}

- SDCC1 controls the eMMC. The GPT places vendor at LBA 11010048 and userdata at 17301504 through 122142686, in 512-byte sectors.
- The original 21H461 kernelcache supplies IOStorageFamily imports. SHNGROOT describes the two read-only OS images.

### Configuration {#storage-configuration}

- NativeEmmc uses a 256-block ADMA2 transfer limit. Preserve tuned HS200 at 100 MHz and 8-bit width only after checking the handoff, GPT and multiblock reads.
- The Data container begins at LBA 35627008 for this image. sirius-data-write=1 enables its 16777216 sectors. The transport checks the request against that window and the outer partition.

### Procedure {#storage-procedure}

- Check storage bindings against the selected OS prelink. Verify the eMMC handoff, window lengths, clean mount flags, fsck result and orderly unmount in a timed test.

### Development findings {#storage-findings}

- ts-bt-boot.log confirms the bounded FAT16 template declared 16384 sectors with 256 physically available. The reader obtained 227332 patch bytes and 4615 NVM bytes.
- The final Bluetooth BPB log omitted the signature and total counts. The printed geometry passes with 256 logical sectors. A bounded reader for this GPT layout handles a logical-end signature or an oversized mirrored FAT template and rejects out-of-partition chains. The failure reason is now logged. Physical media validation remains pending.
- The 1 MiB bluetooth partition reports 4096-byte sectors and four sectors per cluster. Convert BPB geometry once to 512-byte blocks. Host tests cover the reported layout, fragmented reads and overlarge volumes.
- The read-only FAT12/16/32 path validates both GPT CRCs, rejects overlapping partitions and bounds every transfer below userdata. Host fixtures cover fragmented files and invalid chains. The Data-only write fences are unchanged.
- The heartbeat still retries CPU votes. Periodic interrupt-disabled PMU sampling requires sirius-cpufreq-diag=1. The Data write window is unchanged.
- The 22H390 IOBlockStorageDevice constructor adds the vptr bias separately. Cache inspection resolved 18 bindings in the 190-slot table. The OS and SystemOS volume UUIDs and raw hashes match the profile. The block driver and persistent Data still require device testing.
- RAM-backed Data and graphics inputs check the full extent for excluded memory before converting addresses. SDCC1 keeps its 32-bit bounce restriction.
- Keep the transport lock through the final copy to prevent concurrent reads from swapping blocks. Poll card status after writes and flush the card cache.
- OS is 17303552+11870275 sectors and SystemOS is 29175808+6451200. The APFS device number varies with enumeration. Use volume identity to match Data.
- The 16 KiB kernel validates original code-signature slots. In the normal boot, the eMMC read counter advanced by 31084544 bytes between launchd and fsck.

### Completion criteria {#storage-completion}

- The existing Data volume mounts read-write, both system windows remain read-only and fsck exits successfully.

### Current limits {#storage-limits}

- The geometry is image-specific. A fresh seed changes the APFS UUID and cannot serve as a routine update. The development SystemOS mount uses the existing owner-root policy.

### Next action {#storage-next_action}

- Confirm clean unmount and matching volume identity before recovery tests. Re-derive IOStorageFamily imports on an OS change.

### Evidence {#storage-evidence}

- `device`: [The normal image retained tuned 100 MHz HS200, validated the GPT, mounted the existing clean Data container and completed fsck with status 0.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [The timed build unmounted Data and completed the system unmount sequence.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-long-run.log)

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- The handoff GOP is 1080 by 2240 with a 4320-byte row stride. UIKit uses the phone identity and the original CollectionsPoster resources.

### Configuration {#display-configuration}

- 21H461 scales a 1170 by 2532 canvas. The 22H390 native canvas is 1080 by 2240 at 2x. Keep the firmware 2244-line fetch and the original touch axes.
- GopFramebuffer coordinates the producing IOSurface fence and its own presentation fence. The work loop rechecks pending producers and uses a timer when hardware timing is unavailable.

### Procedure {#display-procedure}

- Compare the full panel self-test to the source, preview the physical cutout and check frame grids while entering App Library and leaving Settings. Compare fb copies to GPU frames.

### Development findings {#display-findings}

- On 22H390 hardware \(sirius-pts=360, dpu-scanout=2, display-scale=3\), DPU 4.1 zero-copy direct scanout achieved 59.67 fps \(interval 16757/16878 us over 126 samples\) with 137/137 direct\_flips, 0 GOP fallbacks, 0 fb copies and a2d\_us=0/0. Publishing the experimental SiriusPanelBacklight \(AppleARMBacklight subclass\) caused backboardd to exit before selector 12 on 22H390, so publishPanelLight now defaults to off \(opt-in via backlight-control=1\) while retaining NativeSandboxGrantProcess and DSI0/USB brightness control.
- Synced GopFramebuffer with upstream 9c23b50 \(94af491, 0e2a917, ddd62f1, da567c5, 439baa2 and compatible multi-layer frontend changes\): ports VBlank CoarseOvershoot protection, unified PM standby lock DAG with displayHardwareReady sleep swap, no-HW-rotation reporting, protectionBits=0 override and activeRequest handling while preserving DPU 4.1 scanout and 390-point layout. Host tests and 22H390 kernel build pass; device verification is pending.
- On 22H390 NativeLegacyDisplay advertised backlight-control without AppleARMBacklight conformance. The frame submitter waited on a mutex while the owner sent synchronous libEDR notifications. The framebuffer now omits this key on Darwin 24 and keeps DSI0, USB and IOMFB brightness handling. Host tests cover discovery and initial brightness on both profiles.
- The 22H390 constructor initializes seven distinct notification heads. Type 7 is invalid. PID 57 installed type 3 and mask 7. Selector 68 operation 7 reaches the original unsupported slot 338. The tenth recorded gap leaves 4990642 microseconds between the preceding report and last successful poll. The mutex owner remains unknown in this capture.
- The final scaled A2D run recorded 14 submissions, retirements and type 3 sends with mask 7 in scr3/cap.log. Selector 6 blocked once for 16768 microseconds. Its nonblocking path bypasses the 5000 ms sleep. GOP reports now use copy completion time and count missing async references separately. The cause of sparse submissions remains open.
- Iteration B captures iterB-60fps-boot and scr2/cap show PID 57 registering only type 3, with selectors 72, 73 and 74 succeeding. The live sample had 43 frame reports for 43 flips, zero type 5 sends and no submit for 38.57 seconds. The kernel and H9P use +0x16e0 for type 5. A type 3 callback cannot receive the different VSync payload. The cause of the long gaps remains unverified.
- The updated driver handles the gated type 5 transition at slot 324 and includes swap flags and H9P delta semantics in type 3 reports. A host replay alternates two surfaces every 16667 microseconds for 60 flips. A separate clear observation before the same TE's DONE plus idle transfer permits release. Uncertain ordering retains the extra hold. Device throughput remains unmeasured.
- The 22H390 fps-check capture reached 128 validated, transferred and retired frames with 128 direct flips and no GOP fallback. The first selector 6 Busy was a nonblocking poll after retirement and before the next selector 5 submission. The capture cannot attribute long submission gaps to a particular client.
- 22H390 now publishes a fixed 60 Hz refresh, updates the family frame clock between swaps and delivers type 5 VSync and type 3 frame timing under the gate. Host checks exercise registration, notification payloads, independent DONE holds and the clock watchdog. New interactive measurements are pending.
- Iteration A produced a red status bar at native 3x. The new 2x configuration keeps the same scanout dimensions. Check the status bar and edge touches on the next boot.
- In ios18-boot4.timeline PID 57 returned success from selector 12 at 30.7 s. It died from vnode jetsam at 64.6 s. PID 305 entered selector 12 at 69.5 s with no captured return. USB dropped bytes, so compare the cumulative compositor entered and returned counts across status snapshots.
- On 22H390, selector 12 checks display byte +0x8c before slot 232. The original Legacy start clears the byte. The primary GOP now seeds the firmware-on power words and enables requests after logical PM registration. The default single-layer path publishes MaxNumLayers=1 and FullFrameRequired=1. Boot4 reached SpringBoard.
- SiriusDpu41 captures read-only firmware CTL, SSPP, PP0, DSI0 and Apps SMMU routing before brightness and IRQ setup. USB reads the cached summary. The supplied device snapshot identifies VIG0 through CTL0 and LM0 with 2244 rows and auto-refresh. SMR 5 and 6 select disabled CB3. Host tests replay the snapshot and exercise GOP recovery, black padding, delayed release and fault quarantine. The updated timing path still needs a device capture.
- The display publishes cached DBV target, last sent value, fault and hardware VBlank count for USB status without acquiring the display gate.
- The 22H390 IOMFB dispatch table at 0xfffffff006d4bb90 maps selectors 4/5/6/12 to create/submit/wait/power. With sirius-spawn-log=1 the first three calls per selector per tracked client have paired entry and return records. Validation, transfer and retirement have separate bounded samples.
- Both display archives bind the original setProperties at slot 44. Host tests cover Q16.16, the HS 0x51 FIFO words and power loss. 22H390 also handles registry writes through verified slot 23. Control Center delivery needs a live check.
- Host checks cover PP0 overshoot recovery and both display archive layouts \(358 and 368 slots\). Mode 4 now defers single-layer retirement until the CP fence and CCU tag agree. Recheck sustained frame pacing on hardware.
- The 22H390 framebuffer has 368 slots, a 0x19c0-byte instance and dimensions at 6088 and 6092. Presentation after a compositor restart remains unverified.
- The 21H461 queue uses target timestamps. DPU 4.1 delivered PP0 read-pointer interrupts on INTID 115, with GIC readback 0xa002. A timer covers lost interrupts. Optional 2 to 4 layer BGRA composition blends on the CPU before A616 scaling. Multi-layer composition has host coverage only.
- Use the device corner radius independently of the iPhone point geometry. The phone wallpaper collection needs an index and decoded assets from the pinned 21H461 image.
- The display queue acquires a read only after outstanding producers finish and retires the swap after copying. The scheduler gives a waiting display priority at the next submission boundary.

### Completion criteria {#display-completion}

- The status bar fits around the panel cutout, App Library retains its background and sampled frames match the hardware output within the scaling tolerance.

### Current limits {#display-limits}

- The driver can fall back to CPU copies. Compositor ticks do not measure physical vblank. App Library and large blur transitions still have long frame intervals.

### Next action {#display-next_action}

- Confirm zero five-second mutex waits, sustained swap retirement during scrolling and DSI0 brightness on 22H390.

### Evidence {#display-evidence}

- `source`: [PP0 IRQ delivery, presentation sample and first GOP transfer.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-memory-display.log)
- `device`: [The normal build scaled the phone canvas to 1080 by 2240 and recorded 5199 GPU frames for 5199 copies at the final capture checkpoint.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Enter and leave App Library with no out-of-tolerance samples.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-panels.log)
- `source`: [Full-screen scale and Settings exit samples.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-bringup.log)

## Input {#input}

`device-verified`

Components: `ShengHidInput`, `ShengNovatekTouch`, `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- The ST FTS521 is at I2C address 0x49 on QUP1 SE1 at 0x0a84000. The interrupt uses GPIO125 and reset uses GPIO99.

### Configuration {#input-configuration}

- Use sirius-touch=1, sirius-touch-hid=1, touch-hid=1 and dk=0. ShengHidInput brings catalog dependencies on ShengNovatekTouch and QcomGeniSpi. The physical transport here is the board I2C driver.

### Procedure {#input-procedure}

- Check the chip ID, combined HID publication and IOHIDEventDriver match. Perform physical swipes and compare down and up counts with the continuing presentation counter.

### Development findings {#input-findings}

- 22H390 uses GPIO125 and TLMM INTID 240 with a 64 ms watchdog. Host checks cover level masking, wakeup and spurious interrupts.
- Boot4 published IOHIDEventDriver but the captured reports stayed at zero. The J171 22H390 cache and prelink agree on IOHIDDevice slot 181, IOHIDEventDriver slot 198 and IOHIDEvent slots 18 and 23 through 25. A FIFO batch now preserves both transitions of a short tap or reused contact ID. Verify physical taps and edge swipes with USB HID reports, downs, contacts and edges.
- The J171AP 22H390 IOHIDDevice has 207 slots and a 208-byte instance. The 18 base overrides and the abstract slot were checked on the original cache.
- The combined keyboard and touch collection is handled by the kernel event driver. The controller uses native coordinates across the full panel.
- The installed image accepts physical touch input and has no gesture generator.

### Completion criteria {#input-completion}

- The physical panel reports contact and release and drives scrolling, page changes and application transitions.

### Current limits {#input-limits}

- The ADT describes power and volume buttons. Physical button handling, multi-touch edge cases and wake gestures require additional testing.

### Next action {#input-next_action}

- Check contact continuity during simultaneous touches near every edge and after display power transitions.

### Evidence {#input-evidence}

- `device`: [FTS521 identification and IOHIDEventDriver publication succeeded. The normal startup trace recorded 77 physical down and 77 up events in 260 seconds.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.

## GPU {#gpu}

`device-verified`

Components: `Adreno6xx`, `AdrenoPM4`, `AdrenoFirmware`, `ArmSmmu4K`.

### Hardware and dependencies {#gpu-inputs}

- The A616 reports chip ID 0x06010500. Its dedicated SMMU is at 0x05040000. Power CX before accessing it. Use board firmware for the GMU, SQE and authenticated A615-family ZAP.
- NativeMetal and the Gen6 patches are pinned by scripts/metal/native-inputs.toml. Mesa provides the static compiler libraries. The kernel consumes the pinned Adreno6xx source with an SDM710 patch.

### Configuration {#gpu-configuration}

- sirius-gpu=4 with sirius-metal=2 selects the native driver and ABI 2. Mode 3 selects the A2D display path. NativeMetal ABI 2 is the only supported Metal package.
- Use HFI v1, gfx.lvl at 0x30050 and the selected profile cap. SID 5 uses CB1 for the GMU. SID 0 uses CB0 for GPU address spaces. GPU mappings and access manifests use 4096-byte units.

### Procedure {#gpu-procedure}

- Run scripts/test-sirius-native-metal.sh. Check graphics.json and the two pinned hashes. Run a pre-mount test, then use sirius-verbose=1 for detailed GPU command statistics.
- Measure completed swaps with time requests and inspect separate grid requests. Wait for the queue to drain before comparing submitted and retired.

### Development findings {#gpu-findings}

- Upgraded NativeMetal to upstream ad9c3c73d621cbc8bb000a9ad49753fbf02b0c12 \(+130 commits, rebased Gen6 and sirius-a616 patches, binary archive codec\) and ported Adreno740/Adreno6xx kernel features to A616: two-phase unlocked retirement dc civac with cross-VM exclusion, gpu-impw-seed-skip=2 default, priority-aware admission with compositor turns, aging and 1200 us minimum slice, lock-free native\_adreno\_both\_rings\_fences async scanout sync, task-scoped IOAccelSurface GL drawable broker, and bounded CP/SMMU stall snapshot with WPTR reissue and GBIF drain. Verified by test-sirius-native-metal.sh, 65 host tests and 22H390 kernel link/prelink \(kernel.macho SHA-256 8dca8981523f409c3786e5e56c7d10dc5bebab16cdb1c3f9277b1092ca538196\); device verification is pending.
- The ts-bt run recorded a maximum outer GPU wait of 14757 microseconds. The native compositor uses separate submit, callback and completion executors. The monitor classifies matching thread labels without logging thread names.
- The five-second GPU monitor logging interval does not gate the completion worker. USB reports the existing outer wait counts, pauses and maximum duration across clients. User-space waits are outside those counters.
- The sirius-pts=360 GOP fallback retains producer reads and CP plus CCU completion for an unfiltered 1080 by 2240 parity copy. Host fixtures exercise 4320 and 4352 byte pitches. The firmware GOP remains the destination.
- Direct scanout caches four independently wired descriptors. Host tests check every leaf on reuse, changed backing, cacheable page cleaning, LRU eviction and TLB synchronization before unwiring. Normal-NC pages skip cache maintenance. The producer read is renewed per presentation.
- USB status samples application submission statistics through the existing scheduler try-lock. An unavailable or busy scheduler is reported separately from zero render work.
- The native host test runner also builds the radio fixtures. The probes reuse the EFI reserved range query without changing GPU or application SMMU mappings.
- Host-only A616 changes batch parity blits and retain the GOP plus three pinned sources. Tests cover LRU rotation, 16 KiB page walks, 4 KiB range merging and synchronized slot eviction. The 22H390 request for 504 MHz requires bin 1, NOM rails and acknowledged BCM votes. SPI 300 wakes the work loop by default on 22H390. All new hardware paths await measurement.
- The 22H390 IOAcceleratorES constructor, destructor and metaclass are selected by the pinned kernelcache. The NativeMetal ABI 2 frontend is unqualified on iPadOS 18.
- A616 stages the ArmSmmu4K large-page patch with its headers and sources. A full GOP test maps four 2 MiB blocks, nineteen 64 KiB groups and eleven plain leaves. Partial unmap and synchronization failures are tested on the host. The first GOP transfer on the 4 GB phone confirmed the same distribution.
- CPU pages can cover multiple GPU mappings. Maintain the imported IOSurface cache before submission and after a completed write. Release references only after completion. Incomplete manifests take the conservative path.
- A616 uses 32 VSC pipes, 512 KiB GMEM with a 16 KiB reserve and 32 by 32 alignment. The instrumented GMEM run reached 29944 nested buffers. System-memory rendering gave lower median Settings scroll and exit times.
- The native module directly emits PM4. Its ten dynamic imports are system libraries. It has no runtime dependency on metal2vulkan, the Vulkan loader or Turnip.

### Completion criteria {#gpu-completion}

- The CP writes its fence, the client crosses a page boundary and actual Metal draws retire with matching hardware frame counts and no faults.

### Current limits {#gpu-limits}

- This is a tested compositor and application subset. Some sandboxed processes receive an access denial. Measure can trap after requesting its device. Camera and AR remain unavailable.

### Next action {#gpu-next_action}

- Profile long frames and validate more shader, synchronization and application workloads while preserving client access checks.

### Evidence {#gpu-evidence}

- `source`: [A616 SMMU mapping distribution and NativeMetal submission counters.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-memory-display.log)
- `device`: [The installation verified ABI 2, the two-page client command, the separate mount and 5593 completed render submissions out of 5593 at the final checkpoint.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Same-kernel comparison including PM4 draw, nested execution, ranges, retries, presentation and frame intervals.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-metal.log)
- `source`: [Hardware fences, full-panel test, application exit and the Measure failure.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-bringup.log)
- `source`: [Content-pinned user-space sources and Gen6 patch set.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/scripts/metal/native-inputs.toml)

## Network {#network}

`implemented`

### Hardware and dependencies {#network-inputs}

- SDM710 WCN3990 uses QUP0 SE6 for Bluetooth and SNOC for Wi-Fi. Firmware and calibration requirements are listed in docs/peripherals.zh-CN.md.

### Configuration {#network-configuration}

- 22H390 starts both radio probes. Use sirius-bt=0 or sirius-wifi=0 to disable either. Both remain opt-in on 21H461. Use sirius-power=2 for PM660 rail samples.

### Procedure {#network-procedure}

- Exercise the host packet and register fixtures. Check power and clock prerequisites before any device transport work.

### Development findings {#network-findings}

- On 22H390 hardware with sirius-bt-native=1 and QcaBluetooth qbt\_transport compiled in, WCN3990 completed firmware/NVM download and 3.2 Mbaud HCI Reset \(err=0\), registered com.apple.uart.sk.bluetooth \(error=0\) and published /arm-io/bluetooth while leaving bluetoothd enabled in disabled.plist. Live UI scanning/pairing and WCN3990 SNOC Wi-Fi data path remain open.
- Ported upstream QcaBluetooth GENI UART6 runtime transport, H4/IBS framing, baud-switch settling, stricter TLV validation and optional native qbt\_transport bridge \(com.apple.uart.sk.bluetooth and kern.qbt\_\* sysctls via SIRIUS\_QCA\_BLUETOOTH and sirius-bt-native=1\) while keeping sirius-bt=1 probe safety unchanged. Verified by host radio/UART6 tests and 22H390 kernel build; hardware pairing remains unverified.
- mach-send-boot.log confirms Bluetooth HCI Reset and Wi-Fi preflight together. Shared rails read 0e then 0f without repeat votes. RF\_CLK2 and both WLAN files passed.
- mutex-bt-boot.log confirms WCN3990 HCI Reset at 3200000 after 227332 patch bytes and 4615 NVM bytes. Wi-Fi found both files but skipped RF\_CLK2 with error 2. The accompanying status mask 0x09 lacks L6A and L9A.
- ts-bt-boot.log reached BT error 17 with five incomplete H4 bytes and secondary IRQ 0xc00. The worker now drains the optional version CC at 115200 and stops RX before switching to 102.4 MHz with 32x sampling. A mock transfer exercises the live file lengths, mode 3 and HCI Reset.
- The earlier final-boot capture reported BT error 13. The new FAT12 and FAT16 host fixtures exercise crbtfw21.tlv and crnv21.bin through the bounded Bluetooth reader.
- Wi-Fi checks MSA exclusion and four rails, requests RF\_CLK2 and reads both modem files in bounded chunks. MPSS and QRTR remain unconfirmed. No SNOC access is attempted.
- The UART6 worker votes PM660 rails and checks GENI before the two power pulses, ROM read, speed change, EDL downloads and Reset. Host fixtures exercise timeouts, unexpected chip IDs and rejected responses. Wi-Fi checks the EFI MSA reservation and skips SNOC MMIO without confirmed power and RF\_CLK2.

### Completion criteria {#network-completion}

- Verify controller initialization and pairing, then Wi-Fi association, traffic and recovery.

### Current limits {#network-limits}

- The bounded FAT16 reads succeeded. No UART.SK, live QRTR, IO80211 or en0 is available.

### Next action {#network-next_action}

- Verify modem handoff, RF clock, MSA permissions and both IOMMU domains before enabling CE access.

### Evidence {#network-evidence}

- `source`: [Mocked FIFO, H4, IBS, TLV download, QRTR, WLFW, CE and MSA tests.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/tests/radio.c)
- `source`: [Board wiring, firmware inventory and limits of each probe.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/peripherals.zh-CN.md)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- The TAS2557 uses SE7 at 0x4c, L13A and GPIO95. Its DSP firmware is on vendor.

### Configuration {#audio-configuration}

- 22H390 probes PGID by default. sirius-audio=0 skips the probe.

### Procedure {#audio-procedure}

- Trace the vendor routes and power dependencies before testing playback.

### Development findings {#audio-findings}

- mach-send-boot.log reports TAS2557 ID 00a0 and IMX363 ID 0363 with zero probe and cleanup errors.
- Iteration B stopped at SE7 DMA\_MODE\_EN=1. The probe now checks both sequencers, DMA activity and FIFO occupancy before disabling GSI events and clearing the DMA mode bit.
- The host fixture checks the page, book, soft reset and repeated-start PGID read. GPIO95 is low after probing. No audio stream is configured.

### Completion criteria {#audio-completion}

- Exercise playback and capture for each implemented route.

### Current limits {#audio-limits}

- No route has been verified.

### Next action {#audio-next_action}

- Verify the audio route and DSP prerequisites before playback.

### Evidence {#audio-evidence}

- `source`: [Host TAS2557 PGID and IMX363 CCI tests include power and bus failures.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/tests/devices.cpp)

## Power {#power}

`device-verified`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#power-inputs}

- PSCI supports reset and CPU start. PM660 exposes the fuel gauge, USB power and RTC through SPMI. The clusters use Qualcomm cpufreq-hw.

### Configuration {#power-configuration}

- Keep sleep-disabled=1. Use sirius-power=2 for the power source and sirius-cpufreq=1 for the highest non-boost requests. Set rtc0 only after checking the individual unit.

### Procedure {#power-procedure}

- Verify IOPMPowerSource registration and observe voltage, temperature and USB state across the boot. Test a normal shutdown separately from suspend.

### Development findings {#power-findings}

- Updated AppleKeyStoreState submodule from 42ff83e to upstream 25b0619 \(software keybag, selector 42/43/74/84/105 support and weak static-link hooks\) and aligned KeyStoreProbe.cpp. Verified by host tests and the 22H390 container kernel build; device verification is pending.
- DRV2 acknowledged L9A, L6A, L19A and later L5A in order. The Wi-Fi handoff now resamples PM660, records failed reads and permits one enable retry per disabled shared rail without dropping any vote. The later combined run passed without an enable retry.
- Iteration B completed the C070 PLAY write with arbiter status 1 and an immediate zero readback. Only the start trigger uses DONE plus C00A fault checks. Shutdown still verifies PLAY zero and module disable.
- Iteration A torch result 2 was completion. Haptic result 6 did not identify a register. Iteration B uses zero for success, reports failed masked reads and preserves PM660 calibration during fixed-rate playback.
- The status command reads the last valid PM660 battery sample and aggregate AKS counters without making a new gauge or keystore request.
- The 22H390 fixture accepts aks-sls as an alias for sheng-aks-sls. The latter takes precedence. The default sls remains 0. Bounded state query logs include PID, selector and status only.
- PM660 Gen2 PON uses SID 0 register 0x088f. The v5 arbiter selects an EE 0 write channel for PPID 0x008 using the owner table at cnfg + 0x700. Host tests cover all 256 original bytes, preserving bit 0 and setting bits 7 through 1 to mode 2 for ABL Fastboot.
- Bluetooth uses the existing serialized DRV2 transaction for L9A, L6A and L19A. PMIC pulses require EE 0 APIDs, masked writes and observer verification. Physical output has not been verified.
- The PMGR and AppleKeyStoreState archives compiled against 11417. The PMGR recipe checks the deployment target for each OS build. Darwin 24 behavior still needs device evidence.
- The clock driver checks both cluster domains again after secondary startup. A clock vote and an effective rate are different measurements.
- The development AppleKeyStoreState service answers state queries. It stores no keys and offers no hardware-backed protection.

### Completion criteria {#power-completion}

- The power source registers, reports changing readings and survives an orderly reset.

### Current limits {#power-limits}

- Suspend, button behavior, charge calibration and dynamic clock policy remain open. This development device cannot provide secure key storage.

### Next action {#power-next_action}

- Compare gauge readings with independent measurements before introducing power policy or suspend.

### Evidence {#power-evidence}

- `device`: [PM660 published IOPMPowerSource with a 100 unit maximum and reported USB present and battery measurements during the normal boot.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Thermal and load samples with an orderly APFS close and reset.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-long-run.log)

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- UniXNU Format 2 supplies the 21H461 OS profile, XnuPrelink, the shared scripts/package.sh template and EFI build inputs. The release uses the Sirius U-Boot packager.
- The original IPSW supplies StaticTrustCache and Cryptex1,SystemTrustCache. The selected graphics plugin must be signed and paired with its exact trust bundle and addon.

### Configuration {#packaging-configuration}

- Use scripts/xnu-container.sh release --os 17 and select --gpu-backend native with the matching arguments and assets in docs/build.zh-CN.md.
- The package fixes arch.page\_size at 16384 and selects the native backend. Preserve the kernel, boot, payload and manifest as one set.

### Procedure {#packaging-procedure}

- Verify the template against UniXNU, run the host tests and use scripts/flash-sirius.py --work W without --apply for offline checks. Compare page\_size, command line, kernel and payload hashes with the intended release.

### Development findings {#packaging-findings}

- Merged wallpaper.gpuaddon into the 22H390 NativeMetal ad9c3c7 graphics.gpuaddon \(11 files, SHA-256 a266550fea37e2417b5c951abe798e4a3b88a026eb5d1d7b9cc584dd7f205437\) and verified live mount on 22H390 hardware \(SIRIUS poster list=5/0 assets=5/0 collection=17, views=5/0/5\) alongside 59.67 fps zero-copy DPU 4.1 direct scanout and QcaBluetooth UART.SK registration. All 71 host tests pass.
- Integrated upstream NativeMetal ad9c3c73d621cbc8bb000a9ad49753fbf02b0c12, Adreno740 A616 scheduling/retire/GL-broker ports, synced GopFramebuffer/ArmCpu/DarwinBoot/AppleKeyStoreState and QcaBluetooth WCN3990 transport. All 65 host tests, test-sirius-native-metal.sh and the 22H390 container kernel build/prelink \(kernel.macho SHA-256 8dca8981523f409c3786e5e56c7d10dc5bebab16cdb1c3f9277b1092ca538196\) passed.
- The 22H390 cache verifier now checks the seven notification heads, continuous Mach clock, operation 7 and the pthread mutex wait hint. Host builds exercise both pinned ABI selections against the available 11417 build tree.
- 22H390 ABI checks now pin the blocking deadline, completion stores, wakeup, task-aware async reference setter and common frame report and VSync sender. The scratch archive build used recorded XNU 11417 headers with both target ABIs and relinked the 22H390 kernel.
- Host checks build nm-gpubench from the pinned source digest in either NativeMetal checkout. The 22H390 display recipe verifies the inherited registry slot.
- The isolated 22H390 incremental build compiled the timing mount, FTS521, display probe and boot progress changes. The 16 KiB prelink passed the 228-module, 291-target check including the HID tables. Scratch kernel SHA-256 f3f6464245710622d8e84fc7110b7495d6f25be4b3d90f676d970febd8417d6d. No payload was deployed.
- The 22H390 ABI verifier checks original and prelinked IOMFB selectors 3, 4, 5, 6, 12, 50, 55, 68, 72, 73, 74 and 88. The original cache pins the notification list, registration, mask and delivery instructions and client slots 168 and 175. The host power handoff test checks the exact byte and four words written.
- Host tests check the standalone --status request, fragmented replies, unrelated log filtering and rejection of mixed commands.
- Host simulations exercise both CPU startup contracts, delayed and incomplete startup, AKS argument precedence and the IOMFB trace budget with unchanged method results.
- Host builds produced separate stock and tuned development graphics pairs for 21H461 and 22H390, each with the same arm64 nm-gpubench. The verifier requires sirius-bench=1 and an exact pair. Normal release pins are unchanged.
- The Linux 22H390 candidate passed the 291-target postlink check. The original Static and System trust modules pack to SHA-256 f88df9c3b2fe529b49097a143ca53969a2de188ffbce6f3e6688693bbd740b74. No iOS 18 graphics bundle has been qualified.
- The 4 GB image passed 27 host checks, final FAT verification and direct CRC read-back of all five extents. See docs/evidence/sirius-20270102-memory-display.log for the installed hashes.
- The packager and offline verifier check the sparse-memory ADT against the loader and prelinked kernel. A previous complete image remains usable as a fallback.
- Framework integration lives in 57UU/UniXNU. The device preparation step checks existing copies without applying patches or switching branches.
- The release container mounts both checkouts at their host paths. The packager installs the EFI binaries, ADT, signed resources and boot marker. Verify the CPU page size in kernel.json.
- The prelink recipe can derive storage bindings from the OS profile before the first kernel output exists. The final verifier rejects mixed driver and trust files and test-only arguments in normal images.

### Completion criteria {#packaging-completion}

- The manifest validates offline and the selected kernel, boot image and payload pass the on-device startup checkpoints.

### Current limits {#packaging-limits}

- The build requires an owner-provided IPSW, SDK and matching toolchain. Boot image and FAT metadata can change across builds. Compare the signed inputs and recorded outputs individually.

### Next action {#packaging-next_action}

- Check the dry run and validate the complete 16 KiB package after any toolchain or profile change.

### Evidence {#packaging-evidence}

- `source`: [Installed kernel, boot and payload hashes with eMMC read-back checks.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-memory-display.log)
- `device`: [The 52068352-byte prelinked kernel booted with 16 KiB CPU pages and the paired native graphics assets. The manifest and release evidence identify all three images.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Tested preparation, packaging, validation and deployment commands.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/build.zh-CN.md)

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- DWC3 exports a CDC-ACM stream. The kernel adds process exec and exit events, eMMC read counters, page size, per-core translations and independent render and presentation counters.

### Configuration {#diagnostics-configuration}

- Use sirius\_usb=3 on a trusted host for logs, on-demand screen and timing requests and orderly restart. Mode 2 keeps logs only. No restart timer is configured by default.

### Procedure {#diagnostics-procedure}

- Use distinct log files for each USB interval of at most 280 seconds. Check continuity with the kernel timestamps. The ring may replay earlier output when the host reconnects.
- Correlate a process exit with the shutdown marker and the last completed GPU work. For startup use differences of the 19.2 MHz counter and the eMMC byte counter.

### Development findings {#diagnostics-findings}

- Integrated upstream GPU stall snapshot/recovery, updated AKS/display probes and WCN3990 BT native transport diagnostics. All 65 host tests and 22H390 kernel prelink \(kernel.macho SHA-256 8dca8981523f409c3786e5e56c7d10dc5bebab16cdb1c3f9277b1092ca538196\) passed; live USB capture on hardware is pending.
- mach-send-boot.log identifies com.apple.libEDR.Notification at launchd with queue 6/6, sequence 0, message ID 0 and timeout 5000 ms. The accompanying status reports 64 samples on the same port. The isolated 22H390 candidate passed prelink ABI verification \(56066048 bytes, SHA-256 aa493ab158f0c62268aa4ebfe0477fc777911ec487fa3acfd869a8001be9f518\). Device retest pending.
- The supplied 22H390 status recorded a pthread mutex owner in Mach send with a five-second deadline in 67 of 67 samples. The monitor now checks IPC\_MQUEUE\_FULL, snapshots the locked destination and distinguishes the outer mach\_msg2 ID from the queued head. No receiver was recorded in the original capture.
- Decimal wait hint 11 is a pthread mutex in XNU 11417. The new monitor samples a referenced same-task turnstile inheritor with a nonblocking waitq lock. USB reports the last observed owner wait, deadline, roles and notification type masks.
- The 22H390 monitor samples the last submitter wait hint and soft deadline during idle gaps. USB timing separates frame report, successful and Busy polls, creation and submission. No kernel pointers, port names or callback addresses are printed.
- The peripheral fixtures exercise the live Bluetooth BPB, self-clearing PLAY, failed shutdown and inherited SE7 DMA mode. Live firmware download, vibration and PGID confirmation are pending.
- AUDIO, CAM and WIFI expose one-shot hardware probe results. Camera teardown asserts reset, disables MCLK0 and releases only acquired rails. Host tests cover clock refusal, NACK, timeout and cleanup.
- USB mode 3 queues one HAPT or TORC pulse. STATUS reports the last PMIC results and WCN3990 progress through HCI Reset. The 22H390 command line stays at 902 bytes.
- USB status counts async rejections, cache reuse, CP and touch IRQs and the selected GPU OPP. Timing covers producer acquisition, display cache maintenance, observed A2D completion and swap retirement.
- The on-disk 22H390 native tuned reference for boot4 has boot SHA-256 cd8321e1bbd11afc47260bb23ce91ed50670390ca8213b4782972d277ffcf2cf and payload SHA-256 06b742173c7ebf40398744975ea8c5a30b70f27f42131d9d61d23b9205b0ee1e. Status counts vnode exits independently of USB log drops.
- The 11417 series supplies a missing D53g.Default.plist via a read-only union over /System/Library/EventTimingProfiles after Data validation. The fallback is an empty dictionary. Check D53g event timing error=0 and the SpringBoard alert on device.
- The boot3 22H390 native tuned release on disk has kernel 4cbf5ac6a4b0ea4a1ebe09a185a94fbba21dfeba6a019f21edf159421128521a and payload 3495441bfe064ff39a661917fbfec82dbb19e61a6f6add3fa34ecbfcdfba58fa. PID 57 returned e00002c7 from selector 12, then success from selector 6 with option 80000003. No selector 4 or 5 was observed. The new trace follows compositor clients by name and samples later failures.
- In sirius\_usb=3 an eight-byte S8:STAT request sets a pending flag. Only the USB worker prints SIRIUS STATUS lines after polling, with AKS last. The host reads for approximately 1.5 seconds without requesting a replay.
- The pre-change 22H390 native tuned kernel 779e27d93de9e0f284933b5dc97fa6dc8d4605f7484fb8b924c0749bcbbcc415 and payload 6616a5e4d1efeb92c5abbc9a57b2d2d87be8c4360f289e10e7ca7a7293477150 match the captured configuration. USB showed only CPU 0 by backboardd exec and one retired render job without a GOP copy. New SIRIUS SMP records separate scheduler availability, secondary initCPU, PSCI status and IRQ samples. Device verification is pending.
- Interactive USB forwards fixed brightness requests from the worker to the display gate. A separate --bootloader or --fastboot invocation sends one S8:BOOT request. The worker verifies the PM660 reason before XNU sync and Data unmount, then the reset hook checks it again before PSCI SYSTEM\_RESET. Both restart paths leave misc untouched. Direct ABL Fastboot entry still needs device verification.
- Use GPU A616 async hit, miss, clean and fence\_irq counters with USB timing. The signed UniXNU benchmark measures offscreen commands. No new phone capture or image deployment was performed.
- The 11417 series keeps USB and early diagnostics. The Darwin 24 fault and USB probes use the split VM headers. The Linux scratch build linked and prelinked a 55,836,672-byte candidate \(SHA-256 0ee506e3e63917e3db8223b433a1589fe7f2ef90fa50b259a3068758335057ee\). No hardware test was performed.
- USB iomfb status separates the compositor port, callback subscription, type 5 gate change and current queue state. Latch status reports arm to TE, TE to DONE and work-loop delay. Selector probes omit port names, callback addresses and refcons.
- USB status separates raw TE, DONE, family clock and listener counters from completed presentation FPS and mean and p90 intervals. Compare selector 5 submission gaps to blocking selector 6 waits and nonblocking Busy polls during continuous interaction.
- USB status publishes cached direct scanout counters. Timing observes completed flips, while the grid requests GOP copies. Full snapshots hold the shown descriptor against retirement.
- A shutdown watchdog allows XNU 20 seconds, then waits for two seconds of idle eMMC writes or a five-second cap. A forced PSCI reset can precede Data unmount. The reset hook rechecks PM660 for bootloader requests. Host tests simulate stalls and cancellation.
- USB restart retains the post-unmount heartbeat fallback. The 4 GB phone returned stable lock-screen and Home Screen captures, a 99-frame timing sample and 37800 pixel checks with zero out-of-tolerance samples. The USB log reports usable bytes separately from the physical span and excluded bytes. The first GOP copy reports its page layout. Hardware timing has distinct IRQ and watchdog counters.
- The first host column restarts with each capture. The 19.2 MHz kernel counter measured 0.867 seconds from launchd to fsck on the sparse-memory build.
- The same kernel reports render totals and accepts sirius-verbose=1 for detailed GPU logging. Timing requests read only completion timestamps. Separate grid requests sample the source and output with a channel tolerance of four for scaled frames.
- The first-boot migration remains skipped. Read-only views and verified file-ID lookup expose the staged system bundles. The development watchdog and stackshot limitations remain in force.

### Completion criteria {#diagnostics-completion}

- Trace a normal deployment to user-space graphics and distinguish failures from clean exits and test shutdown.

### Current limits {#diagnostics-limits}

- Some launch services and widgets still fail or consume substantial CPU. The USB log can drop bytes. A capture is evidence only for its observation window.

### Next action {#diagnostics-next_action}

- Compare widget startup against the process timeline and repeat transition measurements on the same image before revising scheduling.

### Evidence {#diagnostics-evidence}

- `device`: [Two 260-second captures after reboot showed normal exits of Settings and Magnifier, a subsequent Settings launch and no panic, GPU error or exit of SpringBoard or backboardd.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Timed shutdown and background CPU warnings.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-long-run.log)
- `source`: [Sample counts and pixel checks in both directions of the App Library transition.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-panels.log)

## boot-chain {#boot-chain}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#boot-chain-inputs}

- ABL starts the pinned 57UU U-Boot on boot. U-Boot provides the UEFI interface to the 256 MiB FAT payload on vendor p80. The EFI loader then invokes DarwinBoot.

### Configuration {#boot-chain-configuration}

- The normal environment honors explicit BCB requests, checks /EFI/UniXNU/BOOTUNIXNU on mmc 0:50, then uses the existing fallback path. The development environment waits for USB.

### Procedure {#boot-chain-procedure}

- Build the development and normal loaders from the pinned submodule. Verify the DTB and intended mode offline. Confirm the serial, product, loader, SHNGROOT and GPT layout.
- Use direct flash. The development loader checks the vendor data in four 64 MiB reads and checks the complete normal boot image before rebooting. Do not download and launch a temporary boot image.

### Development findings {#boot-chain-findings}

- Six U-Boot staging buffers retain their LMB reservations and can return up to 440 MiB as loader data. A separate optional protocol reports the maximum heap break. DarwinBoot rechecks it after firmware shutdown before using untouched heap pages.
- The assembled tree selects UniXNU/package for BOOTAA64.EFI and the board driver for DarwinBoot.efi. The payload report records the hashes of both programs.
- mmc 0:50 is p80 in hexadecimal. The USB gadget maps boot\_a and vendor\_a to the unslotted partitions. A failed optional super probe does not describe the subsequent flash or CRC result.
- The regular environment leaves no pending BCB request when starting XNU. A development payload can resume from installed media after verification.

### Completion criteria {#boot-chain-completion}

- A full reset through the normal U-Boot starts the installed XNU image without host intervention. CRCs match every written extent.

### Current limits {#boot-chain-limits}

- These checks require the Sirius development gadget. A copy of boot and vendor cannot restore the user data partition.

### Next action {#boot-chain-next_action}

- Recheck both environments and recovery access after each change to U-Boot or the partition layout.

### Evidence {#boot-chain-evidence}

- `device`: [Four vendor readbacks and one boot readback matched the host. Reboot succeeded and the first GOP copy arrived at 64.0 seconds of the normal capture.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Boot selection, partition aliases and read-only layout probes.](https://github.com/57UU/UniXNU-sirius/blob/918ecbdba2300a314b5c1146651f0f69570dd827/uboot/unixnu-sirius.env)

</div>
