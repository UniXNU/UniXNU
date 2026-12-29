# Xiaomi 18 Pro Max, offline hardware survey

[Logic-Studio/UniXNU-madrid](https://github.com/Logic-Studio/UniXNU-madrid)

<div v-pre>

Fresh Art v2 hardware and kernel port for V57AP. Boot and peripheral operation require target evidence.

Source record: [porting.toml](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/porting.toml), `8645545e323bc4c38f09b85feddf04f1b5b5ca9b`.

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
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [camera](#camera) | `implemented` |
| [sensors](#sensors) | `implemented` |
| [video](#video) | `implemented` |
| [baseband](#baseband) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#configuration-inputs}

- SM8975 SoC feed and the upstream arm64e and iOS 27 profiles.

### Configuration {#configuration-configuration}

- Resolve the device defconfig with a pinned Art common tree and no physical userdata fields.

### Procedure {#configuration-procedure}

- Run python3 tools/check\_board.py and review the resolved patches and archive order.

### Development findings {#configuration-findings}

- The additional EDK II tree is pinned to edk2-stable202502 for virtual display tests. It is separate from the EDK II used for the release application and boot driver.
- Both Linux builders now evaluate the DDR window against the pinned UEFI template after resolving and compiling the device tree.
- The two Linux hosts parse the compiled HID output with hash-pinned, host-only hid-tools and parse wheels. Neither package is linked into XNU.
- The package entry point uses the pinned sibling UniXNU checkout with the 16 KiB native V57AP profile. The local example omits device storage and setup overrides.
- ArmVirt test builds include mtools and use TianoCompress from the very same temporary EDK II tree. No ArmVirt settings are used by the Madrid firmware configuration.
- Expose explicit, generation-bound BGRX mappings separately from the boot console geometry. Providers must hold the display lock and pin coherent, disjoint backing.
- The read-only MadridBoard inventory publishes 19 fixed values. Six describe the GPU translation unit, table depth and ordinary, LPAC and GMU stream IDs. No SID is attached.
- Use the pinned UniXNU --local-package resolution with a fresh isolated source tree and check that the assembled package points to it. The resolved Mu revision must match the lock.
- Regenerate deterministic dual-panel NativeMetal fixtures in both Linux lanes with the offline Rust planner. Keep Cargo products outside the tracked source tree.
- Run a disconnected source-only XNU observation as part of the existing package job. Archive only sanitized serial text and structured diagnostics for the same revision. Report a failed boot in the job summary even when offline verification completes.
- The common UniXNU DEBUG smoke suite has a separate target, firmware report and artifact. Madrid RELEASE remains the only EFI input to the offline package.
- CI verifies the pinned source, stages a temporary test harness with four built-in actions and stops after the observed firmware exit. The original script and firmware remain unchanged.
- The QEMU guide comparison is an isolated job step over verified standalone inputs. No changes to board CPU page size, boot arguments, monitor configuration or hardware descriptions.
- Require the resolved SoC config to enable both XNU\_ARMCPU and XNU\_NATIVE\_ARCH\_TIMER. The arm64e audit also rejects the known early BCM routing sequence.
- AArch64 EFI CI now probes QMP against a known WFI loop before the firmware build. A failed packaging job only retains available sanitized observation files.
- The package workflow reports net preemption-disabled time and XNU threshold in microseconds next to the first panic. It does not change the boot configuration or scheduler limits.
- Select all six V57AP security extensions directly, restore both defaults matches and include Compression and AppleFSCompressionTypeZlib. Keep source pthread as the only pthread implementation.
- Validate the exact upstream XNU 12377 exclusion consumer and its architecture memory accounting dependency. The resolved patch series contains 112 entries and the default board ADT remains unchanged.
- The independent PCI UFS test installs a newer QEMU in a pinned Ubuntu container. EDK II and XNU clock controls retain their original environments.
- The offline workflow now requires the virtual UFS records from the same successful EFI run and a separate source-only memory span observation.
- The EFI workflow builds a second disposable ArmVirt FV with the pinned registrar, application, loader and Madrid RAM disk driver. No phone firmware configuration changes.
- Keep QEMU\_BOOT.fd isolated from device products. Only the disposable ArmVirt fixture and its manifest are retained for three days.
- Use the same successful EFI workflow for the QEMU-only ArmVirt ROM and its independent EL1 report. Build TianoCompress locally from the matching EDK II revision.
- Declare the V57AP AMFI platform-only policy and the absence of Apple CTRR on the SM8975 board. Preserve certificate state and all original validation.
- Run hermetic, negative QEMU media checks with both porting-record host architectures. The tests use no IPSW or device.
- UEFI CI now runs the diskless ARM64 peripheral suite and retains JSON and both panel readbacks. The whole-LUN DEVELOPMENT observer is a separate kernel target.
- The UEFI workflow publishes the offline peripheral report alongside PNG and WAV readbacks and runs the QEMU-version-specific synthetic UFS control on its AArch64 emulator.
- An isolated Linux job constructs the 24A446 QEMU Data fixture using the pinned Dodge APFS writer and apfsck versions. It has no firmware or host-device inputs.
- UEFI CI unpacks the generated Madrid DBRDISK1 artifact, compares the raw image and checks the restored APFS filesystem after a two-boot guest write test.
- The 24A446 V57AP fetch list now follows all seven inputs in AGENTS.md, including the separately pinned AppTrustCache and both AEA archives.

### Completion criteria {#configuration-completion}

- Match the locked source graph and the CPU code signing granule.

### Current limits {#configuration-limits}

- The selected OS identity alone cannot establish board compatibility.

### Next action {#configuration-next_action}

- Revalidate the CLI graph whenever upstream pins change.

### Evidence {#configuration-evidence}

- `source`: [The selected board resolves to V57AP with 107 ordered patches and an explicit IOAudio2 ABI provider.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Madrid full OTA OS4.0.31.0.XEOCNXM and Apple iPhone18,3 build 24A446.

### Configuration {#firmware-configuration}

- Select the Art v2 base with Qualcomm ID 707 and overlay index zero.

### Procedure {#firmware-procedure}

- Reconstruct only boot, init\_boot, vendor\_boot and dtbo, then compare component hashes against the restore manifest.

### Development findings {#firmware-findings}

- The OTA ledger now covers 55 EROFS files. The four new Art v2 codec profiles yield eight common nonsecure video modes. All 51 existing file entries, PAS segments and SSC records are unchanged.
- The OTA display comparison now includes 12 raw panel dimension fields across five primary variants and one rear panel. The 483 display fields and 35 timing records match.
- The OTA path index cross-checks the 55 extracted resources and four PAS manifests by role, source path and SHA-256. No binaries from the OTA are bundled.
- Offline comparison distinguishes 30 nominal and five QSync timing records across all six panel descriptions, including the 14 bytes of PHY timing per link, DSC version, RC flags, ROI policy and secondary skip-PPS.
- The same merged OTA tree exposes two SMEM IPCRTR edges with intent pairs 2048/5, 8192/3, 17408/2. Verification now checks 26 ADSP and 24 modem properties and links, including the location of service 400.
- Verified the 70-member FIG index, 60 EROFS members, 4 MDT files and 86 segments. Previous pinned digests are unchanged.
- Verify four additional OTA audio files, including distinct ODM 3-channel S32\_LE and generic vendor 2-channel S24\_LE profiles. The reference inventory now covers 64 EROFS files.
- Re-scanned all 64 OTA files. Five GPU candidates occur by name in msm\_kgsl.ko. Both GMU files match byte for byte. AQE, SQE, ZAP and GMU structural checks leave the candidate set unselected.
- The Madrid merge supplies four GENI I2C engines, 14 clients, 32 TLMM states and 66 camera supply requests. All nine module files matched the ledger and 405 malformed copies were refused.
- Require exactly 17 roots in the pinned V57AP donor before beginning the strict link. This does not qualify a boot image.
- Validated the five IM4P members against Customer Erase and Upgrade identities. The OS and SystemOS SHA-384 values describe the unwrapped media. The encoded AEA inputs have independent SHA-256 pins. The kernel builder does not download those disk images.
- Linux arm64 ipsw 3.1.758 decoded the two 24A446 AEA inputs. UniXNU read both as UDRW. The raw disks and decompressed kernel matched the profile SHA-256 values. Five IM4P members and both raw disks matched the Erase and Upgrade SHA-384 values.

### Completion criteria {#firmware-completion}

- Match OTA operation and partition digests, restore pins and fileset IDs.

### Current limits {#firmware-limits}

- The UEFI handoff is unobserved. Presence of a firmware file does not identify the fitted part.

### Next action {#firmware-next_action}

- Check a target handoff for the actual silicon revision, memory and device identity.

### Evidence {#firmware-evidence}

- `source`: [Four base FDTs share one overlay. V57AP exposes all twelve selected roots in its 301-entry collection.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/stock.json)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Art GICv3, 19.2 MHz timer, eight possible CPU addresses.

### Configuration {#cpu-configuration}

- Expose CPU0, the GIC and the timer. Keep secondary CPUs disabled.

### Procedure {#cpu-procedure}

- Compile the hardware tree and verify the enabled ADT children with a temporary memory fixture.

### Development findings {#cpu-findings}

- Cortex-A72 is the no-16-KiB control. The headless 16 KiB case uses dual Cortex-A710, PSCI HVC and GICv3. The panel cases retain max CPU. Guest-owned EL1 mappings are verified before running the portable drivers.
- A native-only QEMU experiment with the development link input reached arm\_init. The first data abort was at static\_if\_init+0x40. This input has LC\_DYLD\_CHAINED\_FIXUPS and no thread starts. Use the upstream standalone link mode for a separate QEMU image.
- Both virtual handoffs verify that the physical and virtual kernel addresses agree modulo 32 MiB. The source-only execution probe uses a single A710 under TCG and a synthetic virt ADT.
- The 100-byte thread-start table let the standalone kernel reach IOLibInit and OSlibkernInit under single-thread TCG with instruction counting. It stopped in trust\_cache\_runtime\_init before BSD initialization.
- The arm64e DEVELOPMENT audit now requires Madrid HID descriptor, maximum-contact feature, delivery, poll and shutdown symbols.
- The DEVELOPMENT symbol check covers mode selection, DSC region planning and separate APPS SMMU table staging. The AArch64 guest links the same no-I/O cases as the host.
- The 16 KiB kernel audit also requires the QRTR route, frame and five sensor HID interfaces. Board code converts event data using the pinned fixed-point QSH manager.
- The DEVELOPMENT kernel audit now requires the GPT and 16 KiB read routines. RELEASE stays the LTO reference and the CPU page shift is unchanged.
- The passive wireless description exports no additional CPU or interrupt controller into the ADT.
- Exercise Madrid CPU blits from the AArch64 EL1 guest into the selected ramfb after the loader returns. Require both transfer symbols in the DEVELOPMENT kernel.
- Exercise wraparound and signed Q15 audio on the guest test stack and require the production IOA2 PCM adapter symbols in DEVELOPMENT.
- The arm64e development link must now retain Madrid haptic open, pump and close alongside the PCM entry points.
- Run the two ramfb modes, UFS guest and chosen64 with the existing 16 KiB EL1 translation test. Require each new HID interrupt entry point in DEVELOPMENT.
- Regenerated the 84,400-byte Art v2 board FDT. CPU pages remain 16 KiB and the board archive still targets arm64e. The separate GPU TBU width does not widen CPU addressing.
- The 107349-byte device tree adds no RAM node and exports no new active SoC device. Both added portable driver sources compile for arm64e using -Oz.
- The 16 KiB DEVELOPMENT audit now requires the GLINK input, QSH and PCM entry points. Receive state and payloads come from the serialized provider. The parser has no allocator or hot-path diagnostics.
- Require five typed ADSP GLINK transmission symbols in the DEVELOPMENT Mach-O. The RELEASE reference remains free of the board archive.
- Check the four new sensor queue and feature entry points on the native arm64e image independently of the separately compiled IOHID client.
- Check six additional native presentation entry points. The isolated AArch64 guest validates read and write translations for every 4 KiB subpage of the aligned source texture.
- The DEVELOPMENT image must expose the SCSI volume lifecycle and the two-stage PCM send interface. Keep the standalone EL1 test area below 1 MiB with -Oz on the portable objects.
- Separate first entry times for OSKext initialization, interface registration, trust cache startup and the debugger. A missing exception return address still counts as a fault. A halted CPU cannot pass the early observation window.
- Read back SCTLR\_EL1, TCR\_EL1, both aligned translation bases and CNTFRQ\_EL0 at the first source-only panic. Check the generated CPU IDs, PSCI HVC, GICv3 ranges, DRAM and 62.5 MHz counter before comparing clocks. No secondary XNU CPU startup claim.
- PSCI CPU\_ON in an isolated A710 virtual guest now exercises a distinct CPU1 stack, entry context, MPIDR, affinity and a masked virtual timer. CPU0 confirms a second 62.5 MHz timer expiry after enabling 16 KiB page translation. This proves neither interrupt delivery nor XNU SMP.
- With TCG single-thread icount shift=1 and idle sleep, the Cortex-A710 pauses at the expected instruction after WFI. The source-only kernel still halts at the Image4 dependency.
- The isolated Cortex-A710 guest wakes CPU0's virt redistributor and delivers two successive virtual timer PPIs through real EL1 exception vectors. It checks pending, IAR1, completion and quiescence under 16 KiB translation. XNU SMP is untested.
- The Darwin arm64 panic arguments identify preemption-disabled timeouts. The recorded 62.5 MHz counter, gross duration, net interval and threshold are cross-checked before a control is accepted. Other timer panics do not qualify.
- QEMU 8.2 and 11.2 both entered the booter and security extension loaders and the source pthread registration. The standalone executable did not enter the prelinked extension reader or any monitored Image4, AMFI or CoreTrust registration before the panic.
- Compare two virtual timer acknowledgements for a single-member synthetic fileset against the identical EL1 executable guest with a nonidentity file mapping. No XNU boot claim.
- Verify the arm64 entry, fileset discovery and required empty kernel markers against the XNU arm\_init and arm\_vm\_init paths. Track the board capacity query in the DEVELOPMENT symbol set.
- Compare the standalone executable with one built from the same source in a kernel-only MH\_FILESET. The latter enters PE\_set\_kc\_header, readPrelinkedExtensions, the XML reader and both OSKext collection readers. Both require Image4 before BSD and stop without it.
- The development image check now requires the same Madrid UFS request entry used by the Cortex-A710 EL1 fixture.
- The 768 MiB span and contiguous control use the same standalone, AAVMF, CPU, timer and deadline. Verification reconstructs both ADT configurations without exporting the per-boot random seed.
- Observed the identical 35-entry source path on QEMU 8.2 and 11.2 at EL1 with both AAVMF and the firmware boot option. All four runs stopped at the Image4 interface requirement before BSD.
- The same strict 24A446 fileset on QEMU 11.2 reached BSD with original Image4, CoreTrust and AMFI. The missing CTRR input raised XNU assert 0xbffc in ml\_unsafe\_kernel\_text. An explicit 32-bit zero reached sdt\_init, fbt\_init and IOFindBSDRoot.
- In isolated single-CPU TCG on QEMU 8.2 and 11.2, the full V57AP collection reached the IOFindBSDRoot +1512 wait call. Both traces contain 49 data aborts with matching EL1 return PCs and increasing scheduler ticks.
- An independent EL1 guest executed the pinned VirtIO split-queue code on single-CPU A710 TCG in QEMU 8.2 and 11.2. Guest and QMP read counts agreed in both cases.
- PSCI HVC, virtual PPI 27 and two SGI 0 passes worked on 1, 2, 4 and 8 Cortex-A710 vCPUs. The QEMU GICD exposes INTIDs below 288. Multi-CPU V57AP selects the SGI path. Secondary entry alone did not ensure XNU scheduling progress.
- On QEMU virt single-threaded TCG, a 100 us virtual deadline on an unattached hub let the 2/4/8-vCPU V57AP controls mount root without changing the XNU interrupt or preemption limits. Collect per-CPU interrupt and execution evidence, including the processor\_boot and startThread race.

### Completion criteria {#cpu-completion}

- Verify delivery of the boot CPU timer interrupt and stable scheduling.

### Current limits {#cpu-limits}

- PSCI secondary entry and power states have no measured handoff.

### Next action {#cpu-next_action}

- Capture timer and GIC state from the exact board before enabling another CPU.

### Evidence {#cpu-evidence}

- `host`: [With a 100 us QEMU timer and default XNU lock budgets all seven secondary CPUs reported running and received SGI 0. Timer interrupts were observed on cores 0 to 3 before root authentication stopped this run.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/qemu-peripherals.md)
  Command: <code>python3 tests/qemu/v57ap.py --virtual-luns --peripherals --isolated-net --cpus 8 --timeout 320 --bundle "$BUNDLE" --linked "$LINKED" --trust-cache "$TRUST" --armvirt "$ARMVIRT" --compressor-dir "$TOOLS" --os-image "$OS" --systemos-image "$SYSTEMOS" --virtio-kernel "$LUNS" --output "$OUT"</code>. Revision: `597848db2ddbf19c6502699ddd63093e2a3b6f9c`.
- `source`: [The ArmCpu weak providers need storage at link time. A board patch defines them without initiating an idle transition.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/patches/xnu/madrid-armcpu.patch)
- `host`: [Both kernels passed segment bounds and stack checks. DEVELOPMENT has the counter, RELEASE does not. Full prelink failed separately.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52127360940/job/161185899101)
  Command: <code>bash tools/build.sh reference</code>. Revision: `5647a5018f40ec169c7a880fb4f01b457fa70dbd`.
- `host`: [All five QEMU guests passed. The max CPU entered the 16 KiB translation regime and the A72 controls did not. The same portable suite passed after each handoff.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52150986297)
  Command: <code>MADRID_QEMU_FIRMWARE=/tmp/virtual-panels bash tools/build.sh qemu</code>. Revision: `d5f77d1c03bf4267c568722bacfa1c5936c0d633`.
- `host`: [Local QEMU 11.2.0 executed the independent source kernel. Panic at trust\_cache\_runtime\_init.cold.3+0x28 reported image4 interface not available. No fileset, root disk, external NIC or hardware was supplied. The diagnostic returned failure.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52153193707)
  Command: <code>python3 tests/qemu/native.py --standalone madrid-standalone --efi madrid-darwinboot --firmware edk2-aarch64-code.fd --variables edk2-aarch64-vars.fd --output qemu-xnu --timeout 36</code>. Revision: `dc2b30963965a5556660e4e3aaf58c63c27c9762`.
- `host`: [New 49-object synthetic probe with the cited release EFI, Windows QEMU 11.2, Ubuntu AAVMF. Both shift 1 and 2 passed. With only one CPU the guest stopped at 08003 as required.](https://unixnu.com/reference/qemu)
  Command: <code>python3 tests/qemu/run.py --dtb madrid.dtb --efi madrid-darwinboot --firmware AAVMF_CODE.fd --variables AAVMF_VARS.fd --timers timers-95ffb76</code>. Revision: `95ffb76d30522612e910a9928f25e5a5e7e300c1`.
- `host`: [Windows QEMU 8.2.0 and 11.2.0 with the 64e23b4 EFI and DTB. Both clocks delivered CPU0 INTID 27 twice. The missing CPU1 control failed at 08003 with zero acknowledgements in its window.](https://github.com/qemu/qemu/blob/v8.2.2/hw/intc/trace-events#L107-L111)
  Command: <code>python3 tests/qemu/run.py --timers results --dtb madrid.dtb --efi madrid-darwinboot --firmware AAVMF_CODE.fd --variables AAVMF_VARS.fd</code>. Revision: `64e23b4ccef9c4eb930a2bf5bd8d8a2456acb7a1`.

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- Stock Art v2 reserved-memory node and upstream 4 KiB SMMU table builder.

### Configuration {#memory-configuration}

- Keep physical exclusions separate from IOVA pools and reject any invented DRAM bank.

### Procedure {#memory-procedure}

- Regenerate the exclusions with tools/reservations.py and compare with --check.
- Run python3 tools/memory.py for template checks. For a private snapshot supply --kernel, --fdt, --map, --version and --stride from the same target handoff.

### Development findings {#memory-findings}

- Only QEMU virt uses these test addresses. The 16 KiB CPU test maps a read-only alias of one backing page. EL1 read and write translations are checked separately and neighboring pages must remain unmapped.
- The default continuous window uses a 32 MiB block and a 256 MiB allocation. The static Kernel range alone falls short by 25182208 bytes after alignment. Only count candidates from same-boot GetMemoryMap descriptors intersected with populated DRAM and filtered by all fixed reservations.
- The upstream fixed payload page \[0xa70ff000,0xa7100000\) is inside the Madrid no-map ADSP/SLPI range \[0xa1400000,0xa7300000\). The staged DXE excludes 64 fixed board reservations and requires a dedicated firmware allocation with matching owner, raw bounds and page extent. Live DDR and 12 dynamic reservations remain unverified.
- Require resolved 64-bit reg tuples for all 12 required dynamic reservations, 459608064 bytes before alignment. Verify DDR containment, alignment, allowed extents, uniqueness and owner types. Missing nodes in a host capture remain unresolved.
- Use the current GetMemoryMap stride and version and one snapshot for the payload and every dynamic request. Count no read-protected, write-protected, runtime or read-only pages for kernel staging. No device address has been chosen.
- The 0x47fef000 ArmVirt working FDT overlapped the old synthetic dump region. The guest now reserves \[0x64000000,0x80000000\) above the payload and checks the PEI copy before creating either allocation. The physical map remains unknown.
- Require exclusive aligned ramfb pages and disjoint GOP and DarwinBoot windows. Check both bounding pages with AT S1E1R and replay the actual geometry from serial.
- The Madrid OTA CDSP FAR is a device aperture with no reg or size. Check its sole reciprocal compute-cb@10 binding, explicit 64-bit cells, type, range and two unique handles in DXE and on the host. No IOVA is used as RAM.
- Reject dynamic grants overlapping the binary FDT reserve block. A candidate descriptor must also have single-bank ADT geometry and coverage of every grant by one readable non-runtime reserved descriptor. Neither a candidate nor a synthetic fixture verifies a physical allocation.
- Compile the Madrid reservation and dedicated HOB checks with Mu Basecore FdtNodeOffsetByPropValue. The older FdtNodeOffsetByPropertyValue spelling is confined to the ArmVirt probe.
- Use one allocation check in PEI and DXE. The producer takes independent physical bounds, requires in-tree big-endian properties and a unique page-rounded reserved allocation before publishing the unrounded limits exactly once.
- The SEC argument must be one aligned UINT64 in exactly one HOB. Independently parse PHIT v9 to its END without following saved pointers, then compare the reserved allocation, saved bounds, FDT exclusion ranges and actual EFI page types.
- Count full 16 KiB pages to the next V57AP mapping or retained extension using mapped extents including zero fill, adjacent \_\_KLD and \_\_LASTDATA\_CONST. Attribute \_\_DATA in the Madrid input archives separately.
- Reserve a zero-fill texture only in the test executable. Keep the sub-MiB guest limit, leave a guard before and after the live source, and map 779 or 153 texture pages separately from the firmware framebuffer.
- Only the headless timer fixture maps three 16 KiB Device pages for the virtual distributor, CPU0 redistributor and PPI registers. Exception vectors and the result are bounded by the synthetic text and BSS.
- The complete 40-component selection occupies 140 disjoint native and retained segment extents across ten outer mappings. Recheck page headroom on every new kernel.
- Use the original DarwinBoot placement function against the contents read back from FAT. Check 16 KiB boundaries and the remaining test arena in host memory only. No Madrid firmware memory map was observed.
- Exercise DarwinBoot AllocateSpan on ArmVirt. AAVMF handed off three reserved ranges spanning 8495104 bytes in the synthetic 256 MiB test on QEMU 8.2 and 11.2. Covering every affected 16 KiB page withholds 8519680 bytes. The optional source XNU span test reads vm\_page\_excluded\_pages. A live board map is still required.
- Give the offline FAT test a 288 MiB synthetic bank. Reject a 256 MiB bank for the 256 MiB contiguous loader window because the kernel alignment alone costs 16793600 bytes.
- UFS receives into a separate 16 KiB page and stores the transfer list and UPIU in another 16 KiB page. Host tests reject overlaps and stale IOVAs.
- On QEMU 8.2.0 and 11.2.0 the stopped source XNU reported 502 excluded 16 KiB pages for four pre-exit ranges totaling 8192000 EFI bytes. Both stopped at the missing Image4 interface.
- The contiguous check rejects any unsafe AllocateWindow retry. The optional first-choice replay uses pinned DarwinWindowStart and DescribeWindow with fixed and automatic sizes. It never assigns a target address.
- Compare AAVMF and the firmware boot option with identical 256 MiB ADT settings and distinct seeds. Require the entire owned window below the synthetic PEI payload.
- ArmVirt adds its own explicit Apple CTRR capability to the virtual ADT and compares all other properties after serialization. Memory window and 16 KiB CPU policy are unchanged.
- The optional full-collection observer checks the exact return PC of each data abort within its own exception record. All 13 after entry to IOFindBSDRoot returned to their ELR in both diskless controls.
- Compare all 32 coherent 0x200-byte MMIO windows against the actual QEMU FDT. The EL1 queue uses identity-mapped physical DMA with caches and MMU off. XNU uses IOBufferMemoryDescriptor.
- The QEMU PEI handoff can reserve a packed V57AP payload below 0x62000000, leaving at least 32 MiB before the private test reservation. Board allocations are unchanged.
- The diskless endpoint guest tested 774 and 143 scatter/gather descriptors at 16 KiB. QEMU XNU uses physical segments of wired IOKit buffers instead of identity DMA addresses.

### Completion criteria {#memory-completion}

- Compare reservations with the firmware memory map and verify allocator ownership.

### Current limits {#memory-limits}

- The OTA is missing populated DRAM. A candidate count does not resolve dynamic reservations, prove allocation or establish ownership at ExitBootServices. Multiple banks cannot directly feed the current ADT serializer.

### Next action {#memory-next_action}

- Obtain real DRAM extents and boot-time exclusions.

### Evidence {#memory-evidence}

- `source`: [The extracted map contains 64 fixed and 12 dynamically allocated reservations. The OTA omits populated RAM banks.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/dts/madrid-reserved.dtsi)
- `host`: [On QEMU max, EL1 addresses for the four 4 KiB offsets matched the inactive ArmSmmu4K entries. Writes to the read-only alias and access to either neighbor were rejected by translation probes.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52150986297)
  Command: <code>MADRID_QEMU_FIRMWARE=/tmp/virtual-panels bash tools/build.sh qemu</code>. Revision: `d5f77d1c03bf4267c568722bacfa1c5936c0d633`.
- `host`: [The two diskless ArmVirt cases read back the exact Mu RELEASE driver from the firmware volume and verified the DT and dedicated allocation checks. Its SHA256 matched 0ca271b7605b332cc779d7ef1dfb4d9cdaa061804664dfa1eba0f7c533d312fa.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52184857702)
  Command: <code>MADRID_QEMU_FIRMWARE=/tmp/virtual-panels bash tools/build.sh qemu</code>. Revision: `985b214d3220d809b772ff87d031daee83ee93ae`.
- `host`: [The 32-bit and 64-bit /chosen tests each required verified loader placement via fw\_cfg, PEI rejection tests and one matching Mu RELEASE DXE. The eight virtual cases passed 121 trace checkpoints.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52186205527)
  Command: <code>MADRID_QEMU_FIRMWARE=/tmp/virtual-panels bash tools/build.sh qemu</code>. Revision: `94f85c3a297459c0de32d5a142edb0383af4ed8f`.
- `host`: [Eight virtual cases passed 123 milestones. Both saved 60 HOBs, 40960 FDT bytes, 86 reserved pages and the same 349568 packed bytes. The 32/64-bit cases had 93/106 actual EFI descriptors.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52187422901)
  Command: <code>MADRID_QEMU_FIRMWARE=/tmp/virtual-panels bash tools/build.sh qemu</code>. Revision: `1c11d3fde4b63a3c6c6868ca8d344a518768154c`.

## Storage and root {#storage}

`implemented`

### Hardware and dependencies {#storage-inputs}

- LUN 0 GPT pair for the 16 GB and 1 TB variant and LUN 4 A/B partition tables.

### Configuration {#storage-configuration}

- Keep the sda36 reference isolated from the active board configuration.

### Procedure {#storage-procedure}

- Pass compact primary and backup captures for both LUNs to package/check.py with the explicit variant.

### Development findings {#storage-findings}

- Regenerating the 44-rail map preserves UFS vccq sharing, PHY supplies and the 4 KiB DMA exclusion. All 51 UFS comparisons still pass.
- Transport checks cover the entire padded v4 envelope and any extra bytes in the boot partition. No GPT, userdata range or real storage action is inferred from a successful round trip.
- The Android v4 reader rejects literal legacy handoff addresses and signatures in the firmware prefix. A negative scan cannot qualify compressed firmware or an actual device.
- The 16 GB / 1 TB profile is checked in a read-only kernel routine using paired GPT snapshots, separate media geometry and a shared controller generation. Sector-relative reads preserve the first LBA and use only three sectors at the tail. There is no HCI activation or block write path.
- Local driver parity passed on 408 synthetic GPT cases \(61 accepted, 347 rejected\) and 1030 relative page indices. The real Madrid primary and backup tables have not been supplied.
- Prefix GPT sort keys to avoid an EDK II GUID type collision. All 408 host parity cases and 1030 page checks passed again. UFS supply links are unchanged.
- Require distinct LUN 0 and 4 Block I/O handles separated by absent LUNs 1..3. Split identification, capacity, primary and secondary read failures.
- The expanded regulator tree keeps both UFS providers unchanged. The stock comparison still verifies 51 UFS fields. Both reference LUN paths remain read-only.
- The enlarged power graph retains the same 51 UFS comparisons. No camera or VIDC staging path owns any storage buffers or requests a disk write.
- The aggregate capture audit requires independent media geometry together with all four primary and backup reference GPT exports. A different final block fails even when both GPT copies agree.
- Generate only SCSI READ CAPACITY\(16\) and READ\(16\) for one generation. Validate two fixed GPT headers and bounded array geometry before reading either array, then qualify the LUN 0 and 4 pair and expose only relative userdata pages. Reject short, oversize, stale, wrong-LUN and check-condition replies.
- Compare the synthetic UFS devices via SCSI I/O and Block I/O on QEMU. Require 16 exact CDBs, matching both GPT copies per LUN, the first and last user pages, and four reads across OS and SystemOS page boundaries. Neither virtual transport drives a physical SM8975 controller.
- Parse the pinned UniXNU v1 and v2 SHNGROOT manifest in one 4 KiB sector following mirrored GPT validation. Check the header digest and the two expected raw image hash fields. Reject malformed or stale mappings and expose only OS and SystemOS as bounded 512 byte read windows. This validates metadata only. Reading real media, validating its content and publishing live IOMedia services remain unverified.
- Exercise the generated windows with synthetic 33 and 35 sector disks, corrupt metadata with recomputed header digests, test cross-page transport failures and compare the chosen ADT root match against the exact selected volume UUID.
- Add the paired read-only IOBlockStorageDevice client. The two 512 byte media share one serialized SCSI channel. Validate lengths, reject writes and finish accepted reads once after releasing the lock. Synthetic tests exercise both windows, a short copy, I/O failure, partial startup, termination retry and a retained reference after shutdown.
- Check the actual iOS provider table with 190 slots including 14 pure methods, its 144 byte instance and seven block, media and APFS matching rules. The arm64e object remains separate until a real transport and the normal root policy are available. No device has been published on Madrid.
- Replay two MADRID-ROOT serial records for the synthetic OS and data views. Verify their first block, capacity, actual length and CRC32 across 16 KiB boundaries, and require no transfers on the failed CPU1 control.
- Resolve both include root and compiler paths, verify three IOStorageFamily header hashes and pin the full method order from the arm64e object. The 13 class-local methods are checked in executable text. The 15 provider imports include the constructor-referenced base vtable.
- A serialized UFSHCI slot encodes only READ CAPACITY\(16\) and READ\(16\). A failed completion poisons the queue and uncertain DMA retirement leaves both pages quarantined. Host tests reject 24 completion faults.
- On QEMU 11.2, 16 virtual PCI UFS requests reached both synthetic root windows via the board driver. A corrupted LUN 4 backup stopped after request 10. No SM8975 link, controller or media was accessed.
- Offline verification reconstructs both virtual UFS disk pairs and requires exact serial records for 16 transfers and rejection on transfer 10. The legacy model's swapped-length result cannot count as a read.
- Observed IOFindBSDRoot after original interface registration in an isolated VM. No root device, mount, authentication, launchd or phone execution was tested.
- The diskless deadline control halted at IOFindBSDRoot.cold.6 with Failed to mount root device. Verified both original APFS image hashes and checksummed volume UUIDs for 24A446. A separate DEVELOPMENT link defers source block classes until IOBSD and checks the 144-byte Apple superclass. No device UFS activation.
- The 24A446 unwrapped images match the profile SHA-256 and both customer BuildManifest SHA-384 values. Current APFS object maps resolve the exact volume IDs at blocks 65536 and 97427. SystemOS integrity metadata agrees with cssy. The OS APSB lacks the sealed flag. No personalized ticket was supplied.
- QEMU 8.2 and 11.2 both read 11 OS windows and 13 SystemOS windows via the component queue at bare EL1. Both disks report zero writes. Without a kernel transport the two attached disks stop at 22 reads each and BSD still waits at IOFindBSDRoot+1512.
- The production read queue and SHNGROOT decoder reproduced 16 original APFS windows twice on QEMU 11.2 EL1 with synthetic GPTs. All 30 commands matched, including two capacity queries. No writes or real hardware were involved.
- In the linked V57AP image, verify IOBlockStorageDriver, whole-disk APFS and both BSD clients, then require direct binding of kernel\_task and PAGE\_SHIFT\_CONST in APFS and all four dependent I/O families.
- Pin NativeVirtioBlock.cpp and IOBlockStorageDevice.cpp to their LF Git blobs, compare both with the selected commits, and compile exactly those inputs in the scratch directory. Reject mixed line endings and unrelated byte changes.
- The additional ArmVirt boot option can supply the original APFS pair through the same read-only backends, independently of the firmware FAT volume.
- The same GPT, SHNGROOT and 16 original image windows passed MadridStorage over two QEMU MMIO queues on 8.2 and 11.2. Both matched the 11.2 UFS window CRCs and QMP byte counts with no writes.
- Both original APFS devices remained read-only during the FV boot control. Each had 10 firmware reads and no XNU transport on the 4455cdb kernel.
- In the no-transport control, both IOStorageFamily and APFS called bdevsw\_add and only APFS called vfs\_fsadd. Neither requested a disk device node through devfs\_make\_node.
- Link the separately audited MadridRootDevice object only in the whole-LUN test kernel. Keep the two raw queues private and require matching LUN 0 and 4, GPT checks and the kernel SHNGROOT decoder before IOKit publication.
- MadridLunBinding and MadridRootDevice ran with the original VirtIO queue, XNU SHA-256 sources and IOKit doubles on QEMU 8.2 and 11.2. Each completed 16 read callbacks, refused writes and released both queues.
- The 8.2 paired-media control reached IOMedia matching with no APFS or IOStorageFamily devfs node requests. A separate LUN relink verifies MadridRootDevice against its source kernel before comparing all 190 dispatch slots in each test fileset.
- Default to writable test disks with private qcow2 overlays. Eight QEMU EL1 launches completed 60 writes and verified the data across restarts. Each QEMU version also completed four 16 KiB writes through the bounded OS and SystemOS clients. Both invalid headers stopped before publication with zero writes.
- Use the matched whole-LUN variant for the first boot. Direct APFS, read-only and bare EL1 controls remain available when isolating a storage fault.
- Convert the UFS LBA constant to uint64\_t before dividing by the root block size. This keeps the eight-sector translation in the virtual write path valid under the kernel compiler's C++20 enum rules.
- The 8c38659 direct VirtIO variant started both OS and SystemOS, read both APFS volume superblocks, requested six pairs of device nodes and mounted the selected OS. Root authentication then returned EAUTH \(80\). IOStorageFamily requests are distinct from a successful root mount.
- On d459ea9 the ArmVirt whole-LUN guest mounted OS after 220 reads and zero I/O failures. The kernel returned EAUTH \(80\) before PID 1. All three runs stopped with 11 SystemOS reads and no SystemOS volume superblock, versus 82 and one with direct media.
- Publish SystemOS before OS with both clients already started. The whole-LUN QEMU build waits at most five seconds for the selected SystemOS UUID and checks the matched parent chain before publishing OS. The device client and host fixture keep their original window numbering.
- SystemOS-first run f1f6506 reached the expected IOMedia UUID under the Madrid client before OS publication. SystemOS reads rose from 11 to 81, the guest read both volume superblocks and IOStorageFamily requested six device pairs. The 290 reads had no failures. Only the OS mount was observed.
- The f1f6506 Win64 control booted with ten additional peripherals and fresh whole-LUN overlays. Both block queues started, 290 reads succeeded and mountroot returned zero. Root authentication still returned 80. Only non-block coherent nubs are considered for the separate peripheral client.
- The portable suite replays the synthetic UFS guest, 16 transfers and a damaged LUN4 backup GPT rejection on 11.2. The 8.2 control counts only a malformed response-length rejection. The 2/4/8-vCPU whole-LUN controls each reached 290 successful reads and root authentication error 80.
- The 512 MiB APFS Data seed uses 4096-byte filesystem blocks, a V57AP-specific container and volume UUID, root and mobile directories and one disposable test file. No phone partition is selected.
- Dodge-style direct V57AP storage presents both stock containers read-only and a private writable APFS Data disk. Host-side SHNGDATA v1 persistence restored a single 4096-byte page across two EL1 boots. The reference Dodge reader independently produced the same snapshot SHA-256. XNU read all three volume superblocks with 311 reads and no failures. Root mount returned zero and authentication returned EAUTH 80 before PID 1. No Data mount confirmed.
- An independent cold-start test with the saved page restored the same three XNU queues and left generation 1 intact. This does not establish a Data mount or launchd execution.
- Booted the V57AP c4679f6 filesets on the three-disk and Madrid LUN paths. Both read checkpoint 499, its map, the active OS volume at block 65536 and the empty snapshot tree at block 82326. Findroot and mountroot returned zero. Root authentication returned 80 on each path before PID 1.
- Optional launchd library inspection found 56 arm64e Mach-O images in 13 text subcaches on the Linux-derived SystemOS. All 461 non-weak load commands had matching index entries. A weak libobjc-env.dylib reference had none. No binding or user execution inferred.
- Both QEMU DEVELOPMENT kernels now probe non-block VirtIO MMIO nubs. The direct variant still publishes the original OS, SystemOS and Data as separate disks. Only the whole-LUN variant captures transports and publishes the Madrid partition windows.
- Dodge always attaches the original OS and SystemOS images as read-only raw disks. Data is the only writable guest medium. The host reconstructs and commits its private working copy to the SHNGDATA v1 page store.
- The f04e2e1 direct kernel with the 01c5112 observer issued 199 OS reads, 82 SystemOS reads and 30 Data reads on both one and eight vCPUs. QMP confirmed read-only, read-only, writable. Neither run wrote a block. Both mounted OS and returned EAUTH 80 before init.

### Completion criteria {#storage-completion}

- Validate the actual GPT pair, UFS link and read-only volume identity.

### Current limits {#storage-limits}

- The current default has no physical write window or active storage controller.

### Next action {#storage-next_action}

- Capture layout metadata from a verified Madrid unit of this capacity.

### Evidence {#storage-evidence}

- `host`: [The c4679f6 24A446 XNU peripheral kernel on virtual LUNs 0 and 4 completed 290 reads without error. OS root lookup and mount returned zero. Root authentication returned 80 and there was no PID 1.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/qemu-peripherals.md)
  Command: <code>python3 tests/qemu/v57ap.py --virtual-luns --peripherals --isolated-net --cpus 8 --timeout 320 --bundle "$BUNDLE" --linked "$LINKED" --trust-cache "$TRUST" --armvirt "$ARMVIRT" --compressor-dir "$TOOLS" --os-image "$OS" --systemos-image "$SYSTEMOS" --virtio-kernel "$LUNS" --output "$OUT"</code>. Revision: `597848db2ddbf19c6502699ddd63093e2a3b6f9c`.
- `source`: [The reference inclusive bounds give 252954611 sectors. Both CRCs and complete partition arrays must agree.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/package/layout.toml)
- `host`: [Python and C agreed on both logical units, overflow bounds, misalignment, redundant headers and recomputed table mutations. A changed generation and a failed read clear the result.](https://uefi.org/specs/UEFI/2.11/05_GUID_Partition_Table_Format.html)
  Command: <code>python3 tools/test_drivers.py</code>. Revision: `fc2f65e4a5a2ebb8d58b138dfc2294ae07cd0154`.
- `host`: [A QEMU UFS device with only LUNs 0 and 4 exposed both GPT pairs. The guest verified first and partial last pages and rejected a stale device generation.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52169864934/job/161322202358)
  Command: <code>bash tools/build.sh qemu</code>. Revision: `aa52933e256769e5fc0ab5b75061580c8174a668`.
- `host`: [The in-memory SCSI target verifies all 12 CDBs and transfer sizes and rejects 96 completion faults, 16 content errors, concurrent access and requests beyond the tail.](https://github.com/tianocore/edk2/blob/fbe0805b2091393406952e84724188f8c1941837/MdePkg/Library/UefiScsiLib/UefiScsiLib.c)
  Command: <code>python3 tools/test_drivers.py</code>. Revision: `fbe0805b2091393406952e84724188f8c1941837`.

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- DSI-1 at 1208 by 2624 and DSI-2 at 596 by 976.

### Configuration {#display-configuration}

- Validate linear BGRA8 frames and independent APPS SMMU mappings for the two DSI connectors.

### Procedure {#display-procedure}

- Exercise both connectors at 24, 30, 60, 90 and 120 Hz and reject swapped surfaces.

### Development findings {#display-findings}

- The optional ArmVirt fixture adds 1208x2624 and 596x976 to the three standard ramfb modes. It uses real GOP QueryMode and SetMode. No DSI hardware is present in this environment.
- The generated panel inventory also carries raw physical dimensions. They agree across the five primary variants. A calibrated HID owner is required to confirm units.
- Refresh rates 24/30/60/90/120 map to cell indices 4/3/2/1/0. The five primary alternatives also advertise a distinct 120 Hz QSync at index 5 which is excluded. The primary accepts one full-width, 16-line-aligned region. The rear requires a full frame and skips PPS updates.
- The display provider can stage a separate read-only APPS translation after matching every supplied 4 KiB page to the immutable GPU table. The host compares all 3,728 leaves including different IOVA order and fragmentation. No table is installed.
- The disposable firmware retains its two additional ramfb modes. The synthetic PEI payload handoff is restricted to a different 2 GiB virtual machine, leaving both 1 GiB screen tests on their original boot path.
- The ArmVirt-only FDT compatibility function is compiled in the RAM disk module. It is not linked into PanelSelect or the kernel display driver.
- Both packed-volume paths passed on ArmVirt with the same UniXNU and DarwinBoot release binaries as the two ramfb panel selectors. Sensor source matching uses SSC buses, independent of DSI mode indices.
- Both temporary ArmVirt panel paths retain the stock 1 GiB geometry. The test PEI payload contract is limited to separate diskless 1.5 GiB VM runs.
- The temporary firmware now includes the UFS test alongside the unchanged panel selector. The two GOP cases remain separate from the storage probe.
- After adding radio power rails the overlay comparison still matches 735 display fields and 35 timing records.
- The shared ArmVirt build now restores each UFS descriptor length separately before preparing the same ramfb mode list.
- Accept only entire in-bounds rectangles, respecting separate source and destination pitches and preserving padding. Native host tests compare both padded framebuffers and the last two rows with guard words.
- Use independent QMP captures at menu and EL1 completion. Pin 3,751,488 visible pixels across separate 1208x2624 and 596x976 virtual modes. Physical display clocks and refresh remain untested.
- The disposable ArmVirt firmware links FdtLib for the independent volume application. The two ramfb modes and their RGB reference digests are unchanged.
- Both GOP modes reached the BGRX scanout in 4e73c99 before the independent diskless failure. Restrict the UART handoff checks to the ArmVirt DXE.
- Both HID descriptor replays still pass with the IOA2 haptic test and its generated RAM spans in the same guest binary.
- Both virtual panels now draw through a 16 KiB mapping. Check all 3096 and 572 inactive GPU leaves against the EL1 physical translations before comparing QMP scanout.
- The two staging pools map 3,728 leaves for each of 25 nominal refresh pairs. The panel scanout ABI now uses the common Art v2 identity. No DMA or refresh command is submitted. The GPU and SDE staging tables require exactly 14 and 12 pages. Sizing both pools at 16 pages leaves 80 KiB below the guest mapping limit.
- The 25 paired panel checks still walk 3728 GPU and SDE leaves. The codec has its own staging API and receives no privileged alias to either display pool.
- The new GLINK pools are independent of display timing and SDE mappings. The recompiled guest still checks both scanouts using the original two panel records.
- The ArmVirt build retains the same ramfb mode selection and isolated page allocations when embedding the independently compiled Mu disk module.
- Run the fw\_cfg PEI fixture only for packed test volumes with explicit placement data. The normal ramfb paths have no test placement and keep their own framebuffer allocation.
- The shared host test now emits five QSH reports after both digitizer packets. Keep the dual-display geometry checks and the AArch64 scanout fixture unchanged.
- Drive full-frame CPU copies from explicit NativeMetal waits and PresentDrawable records to both GOP destinations. Separate 4864 and 2560 byte producer pitches from 4832 and 2384 byte display pitches and require retirement before reuse.
- Keep the ArmVirt display modes and reserved framebuffer ranges intact alongside the SCSI test. The SCSI C type shims exist only in UfsProbe.
- The dual-screen host fixture shares its report capture with the freestanding EL1 test. It does not change either framebuffer mapping.
- Include the two OS image hash constants alongside the existing display routing and exercise the generated data in the synthetic UEFI storage test. Panel parameters are unchanged.
- The additional ArmVirt path uses the same aligned ramfb as the panel controls and requires the guest's generic GOP geometry.
- The FV driver may start before ConOut. The boot manager, 800x600 GOP and post-handoff EL1 output provide ordered evidence even when the DXE installation print is absent.
- The ArmVirt RELEASE firmware with ramfb support also handed off to source XNU on a serial console only. No physical display was activated.
- Both VirtIO GPU scanouts displayed the registration chart concurrently at 1208x2624 and 596x976. Readback matched all pixels before and after the per-panel gestures. The ArmVirt firmware console is a separate 800x600 RAM framebuffer.
- The offline hardware report links the two pre-touch and post-touch RGB readbacks to their respective results and separates virtual scanout tests from the firmware GOP handoff.

### Completion criteria {#display-completion}

- Confirm mode transitions and concurrent scanout on both panels.

### Current limits {#display-limits}

- The nonsecure checker restricts IOVAs to 32 bits. No SMMU installation, regulator requests, DSI power sequence or panel initialization was performed.

### Next action {#display-next_action}

- Verify handoff panel revision, regulator sequencing and actual link stability.

### Evidence {#display-evidence}

- `host`: [DarwinBoot delivered 800x600x32 GOP and XNU submitted two independent VirtIO 2D scanouts. RGB matched each native panel test pattern byte for byte.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/qemu-peripherals.md)
  Command: <code>python3 tests/qemu/v57ap.py --virtual-luns --peripherals --isolated-net --cpus 8 --timeout 320 --bundle "$BUNDLE" --linked "$LINKED" --trust-cache "$TRUST" --armvirt "$ARMVIRT" --compressor-dir "$TOOLS" --os-image "$OS" --systemos-image "$SYSTEMOS" --virtio-kernel "$LUNS" --output "$OUT"</code>. Revision: `597848db2ddbf19c6502699ddd63093e2a3b6f9c`.
- `source`: [The links share controller references and need independent panel and TE selection.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/drivers/MadridDisplay.cpp)
- `host`: [The control guest exercised both no-display and 800x600 input, including the new geometry checker. Neither was classified as a Madrid panel.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52149881645)
  Command: <code>bash tools/build.sh qemu</code>. Revision: `177eeb16798806c3ee54be83e2c44ff95f919294`.
- `host`: [The panel tests recorded 1208x2624 at 4832 bytes per row and 596x976 at 2384. Both independent VM boots passed all eleven checkpoints. QMP captured the actual UniXNU menus at these resolutions.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52150986297)
  Command: <code>MADRID_QEMU_FIRMWARE=/tmp/virtual-panels bash tools/build.sh qemu</code>. Revision: `d5f77d1c03bf4267c568722bacfa1c5936c0d633`.
- `host`: [QMP captured the EFI menu and a separate guest chart in each mode. Host and EL1 RGB rows matched byte for byte across 3,751,488 pixels.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52169864934/job/161322202358)
  Command: <code>bash tools/build.sh qemu</code>. Revision: `aa52933e256769e5fc0ab5b75061580c8174a668`.

## Input {#input}

`implemented`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Goodix GT9926 and GT9615 on separate GENI controllers.

### Configuration {#input-configuration}

- Bind each chip to its panel and guard the SPI metadata read on clocks and controller identity.

### Procedure {#input-procedure}

- Exercise both rotation maps across the complete rear sensor grid and test invalid coordinates.

### Development findings {#input-findings}

- The new admission tests do not connect the VIDC client to either touch controller. Both Goodix identities, six files and point fixtures are unchanged.
- The member checker verifies both MadridTouch.o and MadridGoodix.o even after extracting them from their final static library.
- The kernel bridge reports up to ten contacts in a 62-byte input report per panel. FIFO tests exercise simultaneous slot 7 on two controllers, both rear rotations, palm release, reentry rejection, failed delivery, retry and shutdown. hid-tools parsed both descriptors and the two corner contacts. No real device was opened.
- Damage rectangles use the post-rotation panel coordinate space. Source touch geometry and separate GT9926N and GT9615V HID streams were retested against the expanded display table.
- Sensor HID bindings use the current QSH generation, SUID and confirmed bus identity. They expose the upstream kind descriptor and consume fixed-point events once per timestamp, separately from Goodix reports.
- Both Goodix descriptors and ten-contact down/up sequences passed again with the storage code linked in the portable test.
- The two touch buses remain separate from FIG SPI. All 33 stock touch fields and both descriptor replays pass.
- Shared wiring generation still matches the Goodix files after adding the ODM audio parser, and both live HID fixture descriptors still decode ten fingers.
- Panel identities and controller assignments remain stable across regeneration of the Awinic waveform table. Both 10-contact HID fixtures parse.
- Support optional work-loop IRQ dispatch after an exclusive verified probe. Allow only Berlin single-byte sync to a separately confirmed touch address. Refusal retains one HID frame without replaying the SPI transfer. Ambiguous reads or writes force reprobe.
- Both SPI touch profiles and the six Goodix file fingerprints survived the GPU manifest regeneration. The host replay still parsed HID IDs 0 and 9 on both panels.
- The GENI camera wrappers use the confirmed QUP2 and QUP3 instances. Both Goodix SPI routes still emit the expected ten-contact HID reports with IDs 0 and 9.
- The additional remote transport records leave both Goodix routes intact. The two host HID decoders still see ten simultaneous contacts from the checked SPI path.
- Keep the two Goodix transports in the shared freestanding build. Their HID reports remain local and cannot enter the ADSP transmit queue.
- Compile the two Goodix IOHIDDevice endpoints as a separate arm64e client. Per-connector descriptor, feature and timestamped reports share the existing SPI session. Require ten actual kernel imports, retain rejected frames, and defer provider registration.
- Keep both IOHIDDevice objects independent. Verify matching family headers, separate service identities, the QSH Feature 1 interval and latency, and input report 2 for all five sensors.
- Reject nested close while IOService termination is in progress. Host-only consumer callbacks exercise both services during the termination attempt.
- Keep the freestanding memcpy declaration scoped to the Metal client so that neither HID compilation recipe can resolve kernel headers through it.
- Check the 207 compiler slots, 208-byte base and 49 imported methods of each arm64e HID client against the unchanged V57AP provider. The digitizer owns the manufacturer string and does not register a live provider.
- Latch the first real interrupt timestamp before deferred reads, preserve the original timestamp on a rejected frame, and validate all nine endpoint reports on the host and in EL1.
- Regenerate the shared board header with root image pins and keep both Goodix routes unchanged.
- Share the arm64e virtual dispatch and linker checks with the storage client, retaining the two original HID method fingerprints and the 207 slot IOHIDDevice contract.
- Normalize the temporary include root in the shared header reader. HID dispatch remains external-only and resolves 207 methods per client with no local method exceptions.
- The shared archive adds the UFS source. The host run retained Goodix IRQ and HID lifecycle tests.
- The bare guest used Madrid HID encoding on two display-bound tablets and on two multitouch devices. Ten contacts per head, mixed releases and keyboard transitions matched the host oracle. SDL smoke used dummy video.
- A freestanding xHCI guest enumerated the keyboard and tablet on PCI 00:04.0. Each device completed five control transfers and six interrupt reports matching QMP input, guest DMA and USB PCAP on QEMU 8.2 and 11.2.

### Completion criteria {#input-completion}

- Calibrate raw coordinates and verify contact down, move and lift on both panels.

### Current limits {#input-limits}

- The transport and descriptors have no validated V57AP IOHIDDevice sink. Raw MDSS values require confirmation in 100 micrometre units. Calibration, clocks, panel power, proprietary extended frames, interrupt acknowledgement and real HID delivery remain unverified.

### Next action {#input-next_action}

- Compare real contact reports with the guarded transforms.

### Evidence {#input-evidence}

- `host`: [The development kernel observed SYN reports for QMP-driven events on both tablet queues and on the keyboard queue. USB HID coverage is from the independent EL1 guest.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/qemu-peripherals.md)
  Command: <code>python3 tests/qemu/v57ap.py --virtual-luns --peripherals --isolated-net --cpus 8 --timeout 320 --bundle "$BUNDLE" --linked "$LINKED" --trust-cache "$TRUST" --armvirt "$ARMVIRT" --compressor-dir "$TOOLS" --os-image "$OS" --systemos-image "$SYSTEMOS" --virtio-kernel "$LUNS" --output "$OUT"</code>. Revision: `597848db2ddbf19c6502699ddd63093e2a3b6f9c`.
- `source`: [The rear controller reports 976 by 596. The same orientation as the front panel would misroute touches.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/drivers/Madrid.c)
- `host`: [Both SPI models passed version, IC and IRQ binding, six-byte TX-only sync, one-shot delivery retry, malformed frame, bus failure, timeout, release and reprobe checks. HID parsing used the IRQ output.](https://github.com/goodix/goodix_ts_berlin)
  Command: <code>python3 tools/test_drivers.py --hid</code>. Revision: `6c4b81587d43cf4ebf59cc63fe2916d77e4e8ce2`.
- `host`: [Both synthetic controllers passed simultaneous contact, allocation and delivery failure, release and termination retry, removal and reference ownership tests with a host-only IOHIDDevice double.](https://github.com/apple-oss-distributions/IOHIDFamily)
  Command: <code>python3 tools/test_drivers.py --hid</code>. Revision: `e31e90a24c27ad6cbe981650d12a1a4124065b03`.

## GPU {#gpu}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 850 v2 ID 0x44051401, 16 KiB CPU ownership and 4 KiB GPU translations.

### Configuration {#gpu-configuration}

- Select the native Metal backend and build inactive non-executable, unprivileged tables.

### Procedure {#gpu-procedure}

- Walk every read-only GPU leaf across a 1 GiB transition, fragmented backing and a second surface above 4 GiB. Check guard pages, token identity, producer completion and range rejection.

### Development findings {#gpu-findings}

- The guest uses the board ArmSmmu4K path to map its own real memory in an inactive three-level table, walks all four leaves and compares each PA to a CPU translation. No GPU context is installed.
- Member verification now requires the original Mach-O deployment target on MadridDisplay.o and ArmSmmu4K.o.
- The extra panel metadata does not alter scanout geometry or GPU address generation. All paired scanout cases were rerun with the extended structure.
- Two disjoint ArmSmmu4K pools cover the same physical frames for all 25 nominal refresh pairs. Tests corrupt the final leaf, permissions, pool link and shareability. Each mismatch refuses the display plan before touching the output table.
- The expanded portable archive includes the QSH HID and QRTR objects. The SDE staging suite runs before the new sensor tests and still checks the independent pair of 4 KiB translations.
- The shared driver archive now includes read-only storage. GPU 4 KiB leaf coverage remains distinct from 4 KiB UFS logical sectors.
- The new PCIe and FIG SID mappings use the APPS SMMU only. All 18 stock GPU checks pass.
- The CPU presentation adapter verifies an owned coherent BGRA8 view against the texture token, VA, address generation and completed producer sequence. This exercises no 850 command submission.
- The audio IOVA exclusion and stream identifiers belong to the APPS SMMU. No GPU VA, SDE pool or existing 4 KiB context is reused.
- The arm64e portable archive with the new audio source still uses the pinned NativeMetal schema and the 4 KiB walker.
- The QEMU test builds read-only NC ArmSmmu4K mappings over the actual aligned ramfb. Compare the first and last byte of every 4 KiB leaf to translated CPU addresses without activation.
- Reconcile 89 passive Adreno fields, six pools and 98 levels against the Madrid overlay. Cover GPUCC, GX, HFI, GMU, QMP, reserved sync memory, QFPROM metadata and both GEM paths. Keep the 49-bit TBU separate from 32 to 39-bit three-level GPU tables.
- All 248 selector, DDR and level queries matched the vendor rows, including distinct 1025 MHz bus votes. Only 29 whole rows are unique. No selector, memory type or calibration is guessed.
- Parsed the OTA GMU headers at 16 alignments and rejected 2,944 single-bit header changes. One 40-byte span at 0x10007f98 has no covering preallocation. All four spans are file metadata only. The kernel check uses corecrypto after initialization. No MMIO, firmware execution, secure context or NativeMetal submission.
- All 89 Adreno comparisons, 98 operating rows and six pools survived the clock updates. The new VIDC tables use the APPS profile and never attach to a GPU stream.
- The portable archive now includes a shared-memory receive parser. It has no GPU access and leaves the six Adreno pools, four selectors and 98 operating points unchanged.
- ADSP TX state is private CPU memory, not an additional GPU mapping. Rebuild the existing Gen8 and 4 KiB translation objects alongside it.
- Keep GPU objects in the portable archive while isolating the C++ IOHID compilation recipe and its dependency files. The per-object budget includes the Adreno tables.
- Use the real planner's PresentDrawable with one wait, one registered texture and one read-only relocation. Check the XNU backend, addresses, generation, producer context and retirement. A synthetic CPU fulfills test waits. No PM4 submission, GPU power or hardware execution.
- The EL1 timer test still checks four inactive 4 KiB GPU mappings before the interrupt test. Panel and generic framebuffer fixtures keep the virtual interrupt controller unmapped.
- Keep Adreno identification and page sizes unchanged in the generated wiring header alongside the new storage pins.
- The same source selection adds UFS alongside Adreno. Host coverage retains 4 KiB SMMU tests independent of the 16 KiB storage pages.
- VirtIO 2D transfers, fences, scanouts and clipped flushes worked on two heads. The transport does not implement an Adreno or NativeMetal GPU.

### Completion criteria {#gpu-completion}

- Validate GPU identity, context ownership, submission, fences and scanout on Art v2.

### Current limits {#gpu-limits}

- There is no active 850 context or accelerated Metal runtime.

### Next action {#gpu-next_action}

- Qualify a native Adreno 850 provider with the measured stream mapping.

### Evidence {#gpu-evidence}

- `host`: [VirtIO GPU 2D accepted both XNU backing lists and flushed 1208x2624 and 596x976 surfaces. This does not exercise Adreno or NativeMetal.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/qemu-peripherals.md)
  Command: <code>python3 tests/qemu/v57ap.py --virtual-luns --peripherals --isolated-net --cpus 8 --timeout 320 --bundle "$BUNDLE" --linked "$LINKED" --trust-cache "$TRUST" --armvirt "$ARMVIRT" --compressor-dir "$TOOLS" --os-image "$OS" --systemos-image "$SYSTEMOS" --virtio-kernel "$LUNS" --output "$OUT"</code>. Revision: `597848db2ddbf19c6502699ddd63093e2a3b6f9c`.
- `source`: [The currently catalogued NativeMetal chain pulls in a different Adreno platform. Madrid does not enable those providers.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/drivers/Madrid.c)
- `host`: [The inactive GPU table resolved all four 4 KiB leaves of the physical page shared with the live 16 KiB EL1 test. No hardware commands were submitted.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52150986297)
  Command: <code>MADRID_QEMU_FIRMWARE=/tmp/virtual-panels bash tools/build.sh qemu</code>. Revision: `d5f77d1c03bf4267c568722bacfa1c5936c0d633`.
- `host`: [Prior to extending GPU metadata the translated DSI-1 and DSI-2 tests matched 774 and 143 actual CPU pages to 3096 and 572 GPU leaves respectively. These are synthetic ramfb mappings.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52176048381)
  Command: <code>MADRID_QEMU_FIRMWARE=/tmp/virtual-panels bash tools/build.sh qemu</code>. Revision: `cf5400b95a4d879cf81f3b863fa87042b173c088`.
- `host`: [The locked offline Rust planner produced 768 bytes with SHA-256 92267ee692a9a8c58ce985d030078dd2af0eaeb98de6194cc67a77139aef662c. Host tests rejected 6144 individual bit changes and 6080 independently rechecksummed variants.](https://github.com/UniXNU/NativeMetal)
  Command: <code>python3 tools/metal.py</code>. Revision: `100be55dc19f8387753a0dee00e3eee9fc9fedf5`.

## Network {#network}

`implemented`

### Hardware and dependencies {#network-inputs}

- FIG, WCN8850, PCIe RC0, two GENI SPI paths, PMH0104 GPIO, MHI and direct-link nodes from the pinned Madrid OTA.

### Configuration {#network-configuration}

- Preserve inactive routes, IOVA exclusions and supply constraints. Leave the hardware revision and board file unselected.

### Procedure {#network-procedure}

- Compare the DTB with the merged OTA using tools/compare\_stock.py and recompute the FIG index with tools/firmware.py.

### Development findings {#network-findings}

- The allocation request does not specify a working WLAN transport.
- All 117 normalized fields match. WLAN and BT share six supply resources. The upper common bound on pmh0104\_c\_s3 is 1372000 microvolts.
- The 17cb:1111 PCI module alias is not live discovery. FIG has 70 entries and four Madrid board candidates. No calibration, MAC or region inferred.
- The audio subnode names a CNSS reservation. Treat its 384 MiB hole as an excluded range in the audio context only. All 117 wireless endpoint comparisons still pass.
- The GPU AOSS QMP clock has zero argument cells. Adding its provider metadata leaves all 117 FIG radio checks and the 70-member firmware inventory unchanged.
- All 117 radio comparisons still pass with the new camera I2C buses and shared interconnect providers in the DTB. FIG SPI pins and MHI routing are unchanged.
- Ten ARP replies matched the guest and QEMU capture on the restricted IPv4 user backend. No port forwarding, physical NIC or internet connection is required.
- The SMP scheduling timer uses an unpaired hub port without a guest NIC, backend or forwarding. It is independent of the optional isolated VirtIO network.

### Completion criteria {#network-completion}

- Validate the board bus, firmware, MAC and packet flow.

### Current limits {#network-limits}

- Only routing and metadata checks are implemented. No active PCIe, WLAN or BT transport.

### Next action {#network-next_action}

- Verify the installed silicon, providers, power and board identity on the actual device.

### Evidence {#network-evidence}

- `host`: [An isolated VirtIO network exchanged a local ARP request and response with the restricted QEMU gateway from XNU. No external connectivity was tested.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/qemu-peripherals.md)
  Command: <code>python3 tests/qemu/v57ap.py --virtual-luns --peripherals --isolated-net --cpus 8 --timeout 320 --bundle "$BUNDLE" --linked "$LINKED" --trust-cache "$TRUST" --armvirt "$ARMVIRT" --compressor-dir "$TOOLS" --os-image "$OS" --systemos-image "$SYSTEMOS" --virtio-kernel "$LUNS" --output "$OUT"</code>. Revision: `597848db2ddbf19c6502699ddd63093e2a3b6f9c`.
- `source`: [The allocation request does not specify a working WLAN transport.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/dts/madrid-reserved.dtsi)
- `source`: [Passive FIG and WCN8850 power and control paths with IOVA holes.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/dts/madrid-wireless.dtsi)
- `source`: [The driver alias is 17cb:1111. Neither firmware family nor board revision was selected.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/firmware.json)

## Audio {#audio}

`implemented`

Components: `NativeIOA2Audio`.

### Hardware and dependencies {#audio-inputs}

- Three TFA98xx devices, an Awinic haptic\_hv and V57AP IOAudio2.

### Configuration {#audio-configuration}

- Select the 24A446 binding and require all three amplifiers before publication.

### Procedure {#audio-procedure}

- Exercise the early rejection cases and publish into an isolated host callback sink.

### Development findings {#audio-findings}

- The XML reader selects video MIME entries only. Existing NativeIOA2Audio, TFA and Awinic checks passed against the updated 55-file inventory.
- The verifier checks that the separate 197-slot donor comparison matches the binding compiled by the kernel build, while the portable build retains its own audio objects.
- The common harness checks the amplifier topology alongside both HID streams and both display translation tables. The regenerated TFA and Awinic records are byte-identical.
- The QRTR service-400 tests use a separate six-port sensor client. The regenerated header preserves the three TFA addresses and Awinic identities. No audio endpoint is inferred from a sensor service.
- The build links the storage and IOAudio2 tests in one guest. The speaker routes, haptic candidates and readiness checks are unchanged.
- Adding WLAN and Bluetooth rails left all 21 audio comparisons intact.
- Match 141 sound card, pin, GPR, SMMU and Awinic properties. The ODM mixer and factory controls assign top 0x34, bottom 0x36, back 0x35. The PM3 name bottom maps to the back path.
- Require RX-4 stereo profile playback through a protected graph and an explicit calibrated three-channel matrix. Each 10 ms period converts the NativeIOA2 S16 ring to 5760 S32\_LE bytes in a separately leased 16 KiB page. Validate write completions independently of hardware clock progress. No graph setup, actual slot order, calibration, DMA or speaker output has been verified.
- Drive a bounded one-shot work loop from the actual NativeIOA2 7-bit peak stream. Require controller identity, RAM readback and provider calibration. Keep AHS unpublished and never choose an unverified motor or drive level.
- Both local RAM files match all 15 generated waveform spans. Single-bit mutation at each of 4699 byte positions was rejected by the C parser.
- All 141 audio routing checks still match. The Windows PCM fixture now rounds actual PE buffer addresses up to 16 KiB with spare capacity independently of the input section placement. PCM playback remains gated on the real graph and calibration.
- The 141 audio transport comparisons and PCM, haptic and amplifier host replays pass with the camera pins and additional supply clients present.
- Feed complete adsp\_apps messages into the calibrated PCM completion validator only on the ADSP edge with the expected stream generation. The 512-byte grant cannot release pages twice or advance the audio clock.
- Acquire the smallest suitable advertised ADSP intent before preparing a calibrated AudioReach WRITE\_V2. A GLINK completion removes a credit but leaves the mapped PCM page pending until the independently checked GPR completion.
- Compile the separate IOHID client with the board header closure, retaining IOAudio2 as an independent library and verification input.
- Verify the shared board archive with NativeMetal command validation while leaving the audio library, calling conventions and ownership separate.
- Count PCM frames only after the last GPR fragment commits. Pin the page across retries and refuse premature completions. Recheck IOA2 epoch, route and volume around every commit. A changed endpoint terminates the transfer even if a commit raced a stop. Clear the DMA pool after quiescence.
- Keep amplifier and haptic routes unchanged when generating the shared header with storage pins.
- The shared build adds UFS without sharing audio buffers. PCM, IOAudio2 and haptic host cases passed in the combined test.
- The EL1 guest mixed three synthetic channels with Madrid PCM and wrote 4800 stereo frames through VirtIO sound. All 9600 samples matched. The haptic guest emitted eight pulses and six stops to the virtual console.

### Completion criteria {#audio-completion}

- Validate all binding slots, PCM streaming and motor cancellation.

### Current limits {#audio-limits}

- Hardware DSP, routing and actuator providers are not running.

### Next action {#audio-next_action}

- Qualify PCM clocks, reset ordering and Awinic calibration on the board.

### Evidence {#audio-evidence}

- `host`: [The XNU PCM\_INFO request succeeded for 48 kHz stereo. Audio sample readback is an independent EL1 test. The whole-LUN run used the null audio backend.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/qemu-peripherals.md)
  Command: <code>python3 tests/qemu/v57ap.py --virtual-luns --peripherals --isolated-net --cpus 8 --timeout 320 --bundle "$BUNDLE" --linked "$LINKED" --trust-cache "$TRUST" --armvirt "$ARMVIRT" --compressor-dir "$TOOLS" --os-image "$OS" --systemos-image "$SYSTEMOS" --virtio-kernel "$LUNS" --output "$OUT"</code>. Revision: `597848db2ddbf19c6502699ddd63093e2a3b6f9c`.
- `source`: [The speaker path requires mask 7. The independent actuator needs a complete operations table and never implies firmware readiness.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/drivers/Madrid.c)
- `host`: [The post-build donor check verified all 197 IOAudio2Device vtable slots. The verified assembly matched the kernel build input. The overall job failed separately on signing and prelink.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52124664241/job/161177322879)
  Command: <code>bash tools/build.sh audio</code>. Revision: `c23ee297da5cc966886bfaf3de120ac9d6226582`.
- `host`: [All 197 slots matched. The validated assembly was byte-identical to the compiled input.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52127360940/job/161185899101)
  Command: <code>bash tools/build.sh audio</code>. Revision: `5647a5018f40ec169c7a880fb4f01b457fa70dbd`.
- `host`: [Windows x64 passed real 369-frame peak extraction, calibration gates, one-shot pacing, overrun, cancellation and failed stop retry with a virtual actuator.](https://github.com/UniXNU/NativeIOA2Audio)
  Command: <code>python3 tools/test_drivers.py --hid</code>. Revision: `7811db0fe7c533d1b0bffa2031682211769430c5`.
- `host`: [54 interrupted GPR transfers across nine split positions, stale and premature page completions, muted data, final submission accounting and pool clearing passed on a synthetic stream.](https://github.com/UniXNU/NativeIOA2Audio/blob/7811db0fe7c533d1b0bffa2031682211769430c5/include/NativeIOA2Audio.h)
  Command: <code>python3 tools/test_drivers.py</code>. Revision: `7811db0fe7c533d1b0bffa2031682211769430c5`.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Art reset lines, platform callbacks and PSCI SMC conduit.

### Configuration {#power-configuration}

- Keep the unsupported PMGR and secondary CPU paths disabled.

### Procedure {#power-procedure}

- Inspect the resolved XNU environment and release diagnostics guards.

### Development findings {#power-findings}

- The generated graph includes SDE CX, DCX, MX and MXC. Four new edges share one existing regulator and add three providers. OTAs and local graph checks agree on 53 supply links, 16 consumers and 44 regulators.
- 18 consumers and 70 supply references now cover 51 resources. Wireless calibration uses a PBS service with no inferred voltage.
- 20 consumers reference 54 resources through 74 direct links. Preserve separate GMXC votes on the shared rail and follow the GX voter to PMH0110 F S1. Generate no voltage or clock requests.
- Reproduced 33 consumers, 126 direct links and 64 resources. Preserve the separate MMCX and CX voter parents. The shared L5 rail has incompatible camera requests at 1.8 and 3.3 V. No vote is issued.
- Keep the existing guarded PMGR series and controller settings unchanged when adding the XNU memory range consumer.
- The PL031 clock test checks the alarm mask, clear and a one-second interval against the ARM virtual counter. It does not validate phone suspend or PMIC sequencing.
- On QEMU 8.2 and 11.2 the EL1 CPU1 affinity passed OFF/ON/OFF/ON with two timer wakes from WFI, four timer PPIs and two SGI round trips. This does not exercise board power rails.

### Completion criteria {#power-completion}

- Measure suspend, resume and thermal behavior within board limits.

### Current limits {#power-limits}

- No regulator vote or sleep state is qualified.

### Next action {#power-next_action}

- Obtain provider-specific clock, reset and rail sequencing.

### Evidence {#power-evidence}

- `source`: [Board callback storage establishes a static interface without declaring display or GPU activity.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/configs/madrid_defconfig)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- Android v4 slots, DarwinBoot and the V57AP RELEASE LTO reference.

### Configuration {#packaging-configuration}

- Limit the padded image to 100597760 bytes and independently account for any trailer.

### Procedure {#packaging-procedure}

- Check the actual v4 file and final encoded kernel\_args with package/check.py. Keep strict prelink enabled.

### Development findings {#packaging-findings}

- The AArch64 test guest is linked separately from XNU. Validate the PC-relative end symbol, every RELATIVE fixup and the dedicated CPU1 stack below 1 MiB. The Cortex-A710 case uses the same stock firmware and read-only ESP as the A72 control.
- Cross-run verification checks the binaries against the native and reference reports, both Linux builds against a fresh DTB, and each FAT input against the pinned identity. An optional independent link must reproduce both mapping reports and the exact private fileset.
- The standalone link uses the existing object tree with the arm64e thread-start linker mode for QEMU only. The fileset input must still carry its chained-fixups command and match the staged copy byte for byte.
- The native QEMU observer checks the executable and published EFI digests and constructs a read-only private ESP. There are no external disks, V57AP kernelcache components or root volume.
- The final fileset must contain 33 executable extensions and the source XNU. Check all 40 bundle records including 7 codeless KPIs, the 27 retained personalities and both Image4 defaults matches against the pinned input.
- The additional HID object is included in the normal -Oz archive and in the freestanding QEMU guest. The host-only report reader is excluded from both.
- The upstream package entry point supports a local --dry-run and --check. The offline bundle requires successful same-revision hardware and UEFI runs plus the kernel build, verifies the downloaded inputs and retains a source archive and checksums.
- An independent Android v4 reader checks padded sections, the gzip and FDT boundary, aligned UNXNFAT1 and hashes. A temporary volume-only fixture must round-trip and must fail the production inspection because it contains no executable FD.
- The DEVELOPMENT input audit requires the transfer planner and SDE table entry points. No table pools are embedded in the device kernel.
- The isolated ArmVirt build embeds the pinned UniXNURamDiskDxe source in its firmware volume with DiskIo and FAT. The test fixture supplies a synthetic HOB and two distinct packed FAT handoffs. Neither firmware nor fixture is a Madrid FD or a BootShim.
- edk2-stable202502 exports FdtGetProperty. An ArmVirt-only translation unit returns its Data member or NULL with the original length for the newer FdtGetProp call. The package source and release toolchain are unchanged.
- ArmVirt with the unchanged UniXNU RAM disk source booted the portable guest via the mailbox and FDT /chosen in independent virtual machines. Bundle assembly requires both serial logs and names the number of tested cases from the verifier.
- Supersede the virtual fixed-address handoff. Pin and stage only the FDT path of the RAM disk DXE from the upstream package. The read-only driver validates trusted allocation ownership, FDT disjointness and the complete packed FAT envelope before block publication. There is no board PEI, BootShim or flashable image yet.
- The UFS case uses two sparse, read-only QEMU media. The bundle requires the media geometry, GPT, slot and page-read checks before normal EFI handoff. The board image still omits physical userdata settings.
- Reset the descriptor length on each probe in the disposable edk2-stable202502 UFS driver after an absent unit would zero that in/out value. Do not change board firmware or add filler LUNs.
- Publish separate QMP menu and guest frames per virtual panel. Resolve the UFS scan source by its actual UfsPassThru.c filename under UfsPassThruDxe.
- Cross-check the five PCM entry points and the NativeIOA2 cursor, gain and DMA symbols in the arm64e DEVELOPMENT image.
- Check the live EFI descriptor, DRAM bank, memory reservation block and all resolved reserved-memory tuples before inspecting the first compressed byte. QEMU reserves a private 448 MiB test bank that is not embedded in any board configuration.
- ArmVirt reached the shell without a volume in chosen32 on 4e73c99. The disposable shim reports rejected map coverage, allocation and FDT checks without changing the DXE decision.
- The disposable payload and both DTB cell widths share a dedicated area below the dynamic test allocations. Recheck haptics symbols on the kernel path.
- Align only the ArmVirt ramfb allocation and guard its full rounded size before handoff. Run separate CPU-specific FDT exports for chosen32 and chosen64. Require unambiguous TGran16 and DXE results.
- DEVELOPMENT symbol inspection now requires the Adreno topology, explicit bin lookup, GMU directory and firmware identity checks. No GPU binary is added to the transport.
- Archive inspection derives the two additional objects from build\_drivers. DEVELOPMENT kernel auditing requires the camera probe, rail check, flash reservation and VIDC table entry points.
- Exercise CDSP FAR on both ArmVirt paths. The DXE checks the exact pair, rejects physical extensions, missing cell widths and broken references, and requires a valid status for each resolved grant. Both initrd widths still require the dedicated HOB and reserved allocation.
- Require the same new transport symbols in the unstripped DEVELOPMENT input as in the host suite. The board still uses -Oz with the unmodified V57AP closure and link policy.
- Include the RELEASE AArch64 MadridRamDiskDxe from the same Mu build as UniXNU.efi. Embed it as a PE32 section with the pinned file GUID and TRUE dependency. No stock fixed-mailbox driver or test-only recompilation enters the bundle.
- ArmVirt PEI gets the exact loaded interval via opt/madrid/placement in fw\_cfg. Only the disposable PEIM uses this interface. A production loader still needs validated DDR, resolved reservations and independent ownership data.
- Use raw EFI descriptors, the independently recorded interval and the sampled UNXNFAT1 table to check a saved handoff alongside the kernel window estimate and reference storage. This path has no board writer or load authorization.
- Retry pinned Mu Basecore and QcomQshSensors fetches at most twice on transient DNS, connection and upstream server failures. Any lock drift or unrelated error still fails the build.
- Audit actual fileset interval containment before accepting a candidate. Include the isolated source-interface object and symbol inventory in the offline bundle only, with no new prelink roots or device matches.
- Add the source-built MadridQshDevice.o and its dependency record to the explicit offline whitelist. Verify that all eight bridge names exist in the DEVELOPMENT kernel and no unqualified class is linked.
- Retain the strict XNU artifact whitelist when retrying a failed upload once. Include the full source texture only in the zero-fill span of the disposable QEMU Mach-O.
- Use the standard SCSI I/O protocol only in the disposable virtual UFS application. Replay both new read-only comparison markers, including lengths and command counts. Do not stage virtual media in platform packages.
- Require a matching source-only observation before bundling. Independently check the EFI inputs, DEVELOPMENT and standalone identities, command line, branch destination, symbol offsets, trap order and serial digest. Unknown faults or incomplete traces fail packaging. A recorded Image4 halt is explicitly an unsuccessful boot.
- The common suite runs the pinned package/Scripts/smoke.sh with a guarded menu count correction for Tools and finish-on-expect after the degraded exit action. All 20 cases must finish before the host cutoff. Its separate artifact selects text logs, PNGs and a manifest only. It cannot supply a release driver or disk to packaging.
- Publish six sanitised GDB reports and serial logs under madrid-qemu-clocks separately. Only transient host flags differ between tested clocks, with no guest mutation. Keep transient ADT seeds, firmware variables and general register dumps out of the archive.
- The local --timers probe requires matching published DTB and EFI digests and a blank AAVMF variable template. Its three serial captures and negative case do not generate release evidence. CI still requires the validation driver for all release guests.
- A bounded, acknowledged QMP sequence replaces the HMP batch on stdin. An incomplete observation fails immediately. Independent and GDB observations must agree on firmware code and the initial variable template.
- The offline EFI inventory includes a UART-delimited GIC log. Replaying this trace and matching its hash is required in addition to the CPU guest serial milestones.
- The separate clocks.json records sanitized start and end ticks, elapsed nanoseconds, net and threshold microseconds only for recognized preemption timeouts. Stack buffers and GDB side files remain temporary.
- Resolve both HID clients in a private Apple ld-classic relocatable link. Verify every import against the selected fileset and ship only the aggregate result with the original source objects.
- Use the kernel compile recipe for the temporary address definitions. Parse both Clang and ld-classic string pools, check client ABI and reject missing, duplicate or changed absolute bindings.
- Check all nine boot components against the unmodified input. Verify 13 initializer targets, nine module starts and required kernel interfaces before accepting the offline fileset.
- Reparse the FAT kernel, ADT and trust cache using the locked DarwinBoot loader functions and compare the destination span against the Mach-O reader. Require exact IOMedia root matching. In a separate QEMU test, start only the custom EL1 guest through a synthetic single-member fileset with different file and VM offsets.
- Check the KLD prelink section, 230 versioned dependencies, 33 kmod entries, 477 initializers and the unique early core provider record. Include the separate storage object and reports in the offline bundle. Keep transient linker definitions and the proprietary collection private.
- Recreate the kernel-only collection from the matched source build while checking both observations. Publish reports only for this comparison. The test collection has no extensions, trust data or root disk.
- Check the alignment and tail of the synthetic DRAM bank against the image base. The contiguous host parser must reject any exclusion table. No additional firmware address is configured on Madrid.
- The direct UFS guest is freestanding and excluded from device images. CI publishes UART records and a report without virtual disks or a guest binary.
- The package carries three isolated source traces and two virtual UFS logs. A successful collection does not imply that XNU booted.
- The direct FV fixture contains four distinct RELEASE modules. Its packed FAT is read back and contains only configuration and synthetic guest data. No ESP is attached.
- Read back the ArmVirt FFS2 headers, GUID-defined LZMA volume, four unique PE32 images and the variable protocol dependencies from the final pflash bytes.
- Round-trip the boot menu, source Mach-O and freshly generated ADT in a data-only packed FAT. Cross-check the ROM and its four release modules with independent EL1 evidence and omit all ROMs and disk images from the archive.
- Verify the 24A446 chosen policy, SHA-384 hash method, explicit CTRR capability and manifest-properties on actual FAT readback for both kernel paths.
- Keep the QEMU-only VirtioMmioBlock development link in a separate artifact. The native kernel and IOBSD object are restored and compared. No original storage image, trust input or collection goes in the artifact.
- A local-only command repeats strict prelink for the separate virtual transport kernel and checks the original RELEASE reference, parent hash, concrete storage ABI and full candidate. Production packaging remains independent of APFS media and private outputs.
- The macOS 26 Apple Silicon runner retains the arm64e Xcode 26.6 target. The isolated storage build uses LLVM 20 Mach-O symbol handling, prints each stage and bounds its extra link time.
- Rebuild the macOS target when either QEMU storage link input changes. Expose only bounded source compilation diagnostics on failure, before the rest of the fileset checks finish.
- The 192 MiB complete firmware-boot FAT round trip contained exactly the kernel, ADT, original trust cache and boot configuration. The local 4455cdb control packed to 29140848 bytes. Rebuild matching firmware for this larger test.
- The EL1 VirtIO test optionally presents the UFS test's temporary LUNs, leaving both source images and the device build untouched.
- Select Xcode 26.3 on macOS 15 or 26.6 on macOS 26 without changing the target after two hosted acquisition failures. Firmware comparisons accept a companion EL1 witness only with identical EFI files, guest and DTB.
- The 29,141,376 byte ArmVirt disk ran without an ESP on QEMU 8.2 and 11.2. The original EFI files, guest hash, DTB, kernel and trust cache matched both comparisons.
- Probe two upstream warning suppressions in the selected Apple Clang. Remove individually unsupported options only, keep -Werror, and repeat the probe before kernel builds.
- The extra madrid-qemu-luns artifact uses its own IOBSD link. Check the parent DEVELOPMENT kernel, root object and source digests. Allow the Intel macOS 15 hosted pool with the same arm64e compile targets.
- A private EL1 test extracts the locked corecrypto sources from Git. No target OS files or XNU runtime are included in the generated test ELF.
- Test the Mach-O copy utility on the actual arm64e client before its isolated storage link. Keep Xcode first for all compiler and linker calls. Check the parent kernel, original object, headers, RELEASE reference and variant sources on each LUN relink.
- Compile the writable MadridRootDevice variant only for the QEMU LUN kernel. Compare its 190 dispatch slots with the retained production object and check both source digests. Device builds do not enable the overlay transport.
- Use Xcode 26.6 for V57AP on both hosted Mac architectures. The 26.3 build failed the watchdog context check. An isolated layout comparison still had 387 unresolved imports across the 40 components and 28 in the framework test. Retain the existing symbol pins and strict prelink.
- Run the full V57AP mapping and framework link once by default for each QEMU variant. The optional --repeat compares a second fileset and both reports. The device build and trust inputs are unchanged.
- Keep the 24A446 launchd, dyld, static trust and shared cache inputs unchanged. Optional init-files.json records the original hashing units, direct dependency names and OS trust-cache membership without a second boot.
- Bound the RELEASE LTO step at 60 minutes and keep at most 30 short compiler lines on failure before fetching any restore media. Do not run the dependent payload or framework checks without their inputs.
- Compare the release SHA-256 and customer manifest SHA-384 in a single sequential pass per APFS container for the optional restore audit. No additional manifest pass is required for a QEMU boot.
- The hardware suite builds reusable ARM64 guests and can be rerun using --prebuilt without a compiler. Media, physical device paths and proprietary files are absent from this suite.
- Bundle the generated offline test index, individual reports, dual scanout PNGs and PCM loopback with the virtual peripheral CI results. The suite accepts the same prebuilt ELFs without a host compiler.
- The Linux job packages only the fresh Data seed as DBRDISK1 with the pinned DarwinBoot packer. Existing installations and both original system volumes remain outside the artifact.
- The direct storage profile pairs the separate madrid-qemu-storage build with madrid-dodge-data. Only the packed development seed, manifest and guest report are exported by the Data job. System media and mutable state remain local.
- The isolated Data probe syncs its raw 512 MiB working copy before submitting the test page to QEMU, so the guest flush covers its own change.
- The seven-input receipt keeps AEA, IM4P and unwrapped media digests distinct. QEMU root review pairs readings with their guest and offline program observations, without changing the startup trust bundle.
- The extra SystemOS subcache reads require --init-libraries and run only after QEMU stops. Default boot and the fast init index report retain their previous scope.
- Bind the non-storage VirtIO header digests to both QEMU-only link reports and exclude the diagnostic counter symbols from the production kernel. Keep the LUN overlay object audit exclusive to that layout.
- The three-disk run takes the two original Linux-decoded UDRW images directly. System qcow2 layers are excluded from this layout and the guest receives only the private Data working disk.

### Completion criteria {#packaging-completion}

- Produce a verified EFI driver, native and reference kernels, strict prelink and an in-budget image.

### Current limits {#packaging-limits}

- No accepted physical DRAM map, final boot image or device execution is asserted.

### Next action {#packaging-next_action}

- Check each build stage and retain only source-built products and hashes.

### Evidence {#packaging-evidence}

- `host`: [The portable runtime with the c4679f6 whole-LUN kernel, matching ArmVirt and unmodified 24A446 trust input reached root authentication. Only source and measurements are published.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/qemu-peripherals.md)
  Command: <code>python3 tests/qemu/v57ap.py --virtual-luns --peripherals --isolated-net --cpus 8 --timeout 320 --bundle "$BUNDLE" --linked "$LINKED" --trust-cache "$TRUST" --armvirt "$ARMVIRT" --compressor-dir "$TOOLS" --os-image "$OS" --systemos-image "$SYSTEMOS" --virtio-kernel "$LUNS" --output "$OUT"</code>. Revision: `597848db2ddbf19c6502699ddd63093e2a3b6f9c`.
- `source`: [The 96 MiB partition leaves 65536 bytes beyond the configured maximum. The upstream packaging limit caps ASCII arguments at 999 bytes.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/package/check.py)
- `host`: [The AArch64 EFI boot service driver passed the PE check at 48640 bytes and SHA-256 c051278be36da025f094e1802e1d597462cc072454ccf4dfa11cf10e15bcf343.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52124664241/job/161177323205)
  Command: <code>bash tools/build.sh package</code>. Revision: `c23ee297da5cc966886bfaf3de120ac9d6226582`.
- `host`: [A newly built arm64e fixture passed strict codesign verification with 16384-byte pages.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52127360940/job/161185899101)
  Command: <code>bash tools/build.sh signing</code>. Revision: `5647a5018f40ec169c7a880fb4f01b457fa70dbd`.
- `host`: [The 35-component strict profile on Xcode 26.6 reported six unresolved references across AppleARMPlatform, AppleImage4 and Image4. Candidate publication remained disabled.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52132877822/job/161203617312)
  Command: <code>bash tools/build.sh prelink</code>. Revision: `9b49663af41c8f8493102e0c341c5ac82538ae8a`.
- `host`: [Passed the native kernel FAT and EDK II transport test on macOS. No board memory handoff, Android image or hardware boot was attempted.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52139069457/job/161223484616)
  Command: <code>bash tools/build.sh volume</code>. Revision: `4c6afa0ecb5a041cd83c5bd4072f3ff70430bcfc`.
- `host`: [All 35 dependencies and the independent 9-component framework check linked without missing references. Windows repeated both reports and the 93798400-byte Mach-O hash bfde6c5aa5f5581319a84a4772cc55c29040ae164e31518252b43d6227f4404a. No runtime qualification.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52140270491/job/161227354592)
  Command: <code>bash tools/build.sh prelink &amp;&amp; bash tools/build.sh frameworks</code>. Revision: `3b274ce9e75f3ef35e8d87ef4b304e18569b67ff`.
- `host`: [Seven TCG guests and 79 ordered markers passed. Mailbox and chosen each booted from the compressed read-only 16 MiB FAT, verified the cross-chunk CRC and completed EL1 tests.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52162315806)
  Command: <code>bash tools/build.sh qemu</code>. Revision: `ba90a2c9c7f60dad53d351898866af33e2ccca2c`.
- `host`: [Pinned inputs verified. The fixed page is inside an ADSP/SLPI no-map reservation. The staged copy has no fixed mailbox access.](https://github.com/UniXNU/UniXNU/blob/1fdfbc52d9d3aa72e29ac7ff686a02887d22c1eb/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c#L227-L247)
  Command: <code>python3 tools/stage_ramdisk.py --check</code>. Revision: `1fdfbc52d9d3aa72e29ac7ff686a02887d22c1eb`.

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Offline stock reconstruction fixtures, generated DTB and portable drivers.

### Configuration {#diagnostics-configuration}

- Separate host checks from arm64e object audits and from device evidence.

### Procedure {#diagnostics-procedure}

- Run the mandatory Python suite and native driver tests on clean inputs.

### Development findings {#diagnostics-findings}

- The QEMU report now distinguishes address alignment from a live 16 KiB translation regime. It checks read-only text, writable data, a shared non-executable page and non-present mappings before running the portable tests.
- The five recorded runs contain 51 distinct ordered checks in total. Reject malformed archive members, incomplete serial sequences, injected success claims for excluded stages and inconsistent FAT manifests.
- The standalone audit rejected the unmodified development link input with empty thread starts. It checks the mode before accepting any QEMU executable.
- Native CPU checkpoints count TCG execution events beginning at arm\_init. Translation links and out-of-order events are ignored. Regression tests exercise both trace parsing and raw memory map validation.
- The collection verifier rejected ten inconsistent in-memory views of the private output. The cross-build check also rejected a standalone kernel paired with a different fileset input. Both QEMU and FAT now inspect the volatile CHRP partitions and checksums.
- The native Windows test and bare-metal guest share the same touch logic. A second reader decodes actual descriptors from the compiled host harness. All 44 altered input or feature samples were rejected in the host cross-check.
- Tests cover same-revision filtering, exclusion of unlisted inputs and rejection of broken or non-executable boot envelopes. Release assembly replays the checks against downloaded artifacts.
- Negative cases cover confusing 120 Hz QSync with the nominal mode, changed PHY or ROI data, a missing or writable last GPU leaf, display-pool aliasing, and a separate rear-only scanout.
- Two additional TCG cases require boot from a 16 MiB read-only packed FAT without an ESP disk. VolumeProbe requires the vendor device path, a host-matched cross-chunk CRC, rejection of bad reads, and loading the UniXNU application from that same volume.
- The ArmVirt build checks the INF for exactly one RAM disk implementation and retains compile-time implicit declaration errors.
- The combined driver tests now carry the five QSH lookups, attributes, events and stream changes over QRTR. They reject all 52 short control lengths, bad ports, malformed compact headers, sensor generation changes and modem traffic. Both RAM disk reports require distinct ordered markers.
- The virtual packed-volume tests now require independent 32-bit and 64-bit /chosen records, matching ownership, overflows and malformed chunk rejection, cross-boundary reads and boot from the same volume with the conflicting page outside RAM.
- Kernel C versus Python GPT tests use unaligned byte buffers, CRC-preserving mutations, non-ASCII labels and all 128 rows occupied. UFS guest serial evidence must include the QEMU PCI identifier and both LUNs.
- Reject swapped radio controls, invalid transport IDs, mismatched SID and MSI maps, incompatible radio voltages and accidental activation.
- Require an explicit sparse UFS enumeration marker before accepting the LUN 4 GPT results. Report whether a handle, media geometry, either header or the disk identity failed.
- Reject tail corruption, channel permutation, shifted rows and duplicate firmware cards even with valid PNG CRCs. Exercise the pinned UFS source path and reject duplicate enumeration edits.
- Simulate leased CPU pages, sample extremes, mute, wrapping, out-of-order completions, stale tokens, 56 byte mutations, stop and epoch turnover without DSP hardware.
- Exercise wrong page types, duplicate descriptors, overflow, missing dynamic claims, off-by-one boundary and alignment errors in the host audit and in the ArmVirt volume application.
- The ArmVirt-only serial probe can distinguish a pre-publication DXE refusal from a later application failure. It prints descriptor metadata without reading a rejected payload.
- The virtual-only pool avoids the live working FDT seen on the ArmVirt UART. The C and Python validators agree on the 12 relocated allocations and 96 invalid variants. Host and guest use the same IOA2 haptics fixture.
- Add translated scanout geometry checks and require exact order across MMU entry, inactive page walks, display rendering and the shared portable suite. Feed HID tools the down and backpressured lift from the IRQ path.
- The host suite checks 23 unaligned GMU headers, synthetic zero payloads, all single-bit header mutations and failed selectors. The 39-object guest keeps the large GMU test file on the host.
- The 43-object synthetic guest links camera and video fixtures. A host-only allocation avoids a dependency on Windows CRT stack probes. The 96 KiB video fixture is absent from kernel objects.
- The host C policy and Python both rejected 610 negative changes across an OTA copy with synthetic DRAM and a QEMU virt tree. The unmodified OTA still fails for absent real DRAM and unresolved grants.
- Use dtc for the generated virtual FDT and compare every original property and reservation. Regression inputs contain 0x0a, CRLF and 0x1a to catch Windows text-mode corruption.
- Generated seven receive pools from the merged OTA. An independent replay with 1344 messages, 12023 records and 21042 negative snapshot changes covered all 40 grants by size and count, while rejecting nine unrelated pools. No actual SMEM item was accessed.
- The freestanding tests include every 8-byte start in a 128-byte ring, 64 fragment lengths, full-size grants up to 17408 bytes, truncated and unrelated frames, duplicate deliveries, direct modem announcements and both ADSP consumers.
- Both diskless cases require a byte comparison of the unique driver section read back through FirmwareVolume2, followed by a digest match to the published PE file and the release report. The comparison oracle is confined to the disposable FAT test application.
- Diskless reports require PEI rejection of missing allocation, inconsistent length, a property outside the FDT and repeat publication followed by consumption of the retained first record in DXE.
- VolumeProbe retains a private copy of its HOB list, FDT and GetMemoryMap array in the ArmVirt guest. At EL1 completion the host checks the copy against the guest CRC and the whole volume against the loader input via QMP, then retains only counts and digests.
- Replay ADSP intent batches, stale or repeated completions, a blocked publish and wrapped data on independent SMEM rings. Feed the actual serialized bytes to the receive implementation, comparing QSH and PCM submissions with their expected datagrams.
- Check the actual arm64e symbol table, target and header provenance. Reparse private fileset ranges during independent verification. Test malformed nlist and zero-fill objects plus overlapping and discontinuous sections.
- Parse the sensor and touch reports from one compiled host test execution. Reject incorrect feature lengths, timestamps, latency, subscription generations and flags claiming a qualified HID binary.
- Validate each generated display request with the Rust serializer, independent host decoder and pinned native header. Verify framebuffer and texture mappings separately in each DSI guest.
- Require separate serial assertions for GPT and page identity through SCSI. Exercise reentrant calls, media changes and status/length mismatches at each command. Reproduce PCM cancellation before and during publication on the same guest.
- Both independent QEMU executions with the newer standalone kernels reached OSKext initialization before the Image4 interface was available. A direct panic call preceded the debugger trap. No Image4 registration, MadridBoard start, driver matching or BSD startup was observed. No fileset or root volume was executed.
- Recheck all 20 runs of the six common QEMU scenarios against the actual serial captures, including mandatory block slicing, all fourteen loader variants and both screenshots. Keep guest exit, runner timeout and satisfied expectations distinguishable.
- The pinned original script failed on 3 entries. Its own DEBUG console printed all 4 actions in Config.c. Explicitly verify the fourth Tools action as well as exit, reset and shutdown and the observed default action.
- On the same one- and two-CPU A710 ADTs, both default TCG and single-thread TCG reached kern\_timeout\_try\_panic. Single-thread TCG with shift 1 and sleep on instead reached the same missing Image4 panic as independent instruction tracing. The later fault is the actual XNU TRAP\_DEBUGGER word. The source-only guest failed before BSD.
- Compare QEMU dumpdtb RAM, GICv3, CPU identities, PSCI method, virtual timer PPI 27 and PL011 with the virtual ADT. On a matched 95ffb76 XNU the distribution AAVMF pair removed eight pre-application log messages while preserving all 20 native entrypoints and the later Image4 panic.
- A tiny WFI loop exercises the same QMP and filtered trace options as the XNU entry test. QMP errors, wrong responses, missing PC, a running CPU and premature EOF all fail the observation.
- The independent trace and GDB runner check the same virt machine geometry against each generated ADT, including RAM, CPU affinity and PPI 27. The stop observer accepts either 64-bit SCTLR spelling in QEMU XML and rejects missing or ambiguous results.
- With the 247dd39 source-only executable and AAVMF, QEMU 8.2.0 and 11.2.0 reproduced eight control preemption timeouts at 1931 to 3985 us net against the same 1920 us threshold. All four instruction-timed cases still stopped in the Image4 diagnostic. No hardware execution or boot success.
- Reject missing, ambiguous or different HID table entries and wrong symbol values. Recompute the provider map on an independent relink and keep runtime and hardware qualification separate.
- Record both the booter path and the observed loader order. A timeout, missing extension observation point, different registration sequence or unexplained panic must fail the offline classification. Check nine HID frames independently of the guest PASS marker.
- Keep the synthetic fileset hash, serial log and GIC acknowledgements distinct from the executable control and from the independent XNU panic. Compare both manifest versions with upstream output and cover failures across each UFS page.
- Reject a missing file-set marker, inconsistent loader address, unbounded prelink XML, incompatible dependency version, dependency cycle and invalid provider records. Exercise partial block client initialization and single-completion semantics in the host and EL1 fixtures.
- Compare complete ArmVirt ADTs with only the 256 bytes of per-boot entropy masked for the configuration hash. Require different original hashes, matching firmware inputs and matching panic origins. Independently read the post-exit exclusion table from the EL1 fixture.
- Reject wrong ordinals, non-text or misaligned local methods, and missing or changed storage headers. Report a failed relink verifier before attempting to parse any missing JSON.
- The 8.2.0 PCI UFS model returned 02 00 for the response segment length instead of 00 02 on the first capacity query. The legacy control demands rejection and never reports a successful read.
- Window controls compare normalized ADTs, first panic and VM page accounting. Host cases cover 65 holes in 64 slots, automatic high-bank growth, protected attributes and a conflicting fallback in either descriptor order.
- The new serial checks require BDS to select UniXNU as a firmware boot option and reject the previous FAT-application path, driver staging or validation-only handoffs.
- The first diskless firmware trace reached EL1 through Boot0000 and the UniXNU FV file. Requiring the earlier DXE print falsely rejected it. Thirty-three ordered markers survived replay and deleting any one failed.
- Compare five source-only observations including a 256 MiB AAVMF control and a firmware boot without ESP. Preserve failures and require matching panic sites and execution chronology for the equivalent controls.
- Scope the expected Image4 stop to the source-only controls. Independent local full-fileset observations verified actual registration calls, non-null interfaces, static trust-cache loading and BSD initialization.
- A local-only V57AP observer checks the original trust bundle, strict fileset, EFI manifests, security registration, actual IOFindBSDRoot wait caller, fault return and scheduler progress. A diskless timeout is not a successful boot.
- Record the actual return of FSIOC\_KERNEL\_ROOTAUTH only at its unique bsd\_init call site. An absent sample remains unknown. Read-only disk checks, a mount attempt and authentication have independent outcomes.
- Compare every reported VMDK extent and its original file before releasing the guest. An empty line duplicated the 24 KiB leading extent under QEMU 11.2 and was caught by the capacity check.
- QEMU 8.2 without disks and 11.2 with two originals agreed on all 75 first entries in the 4455cdb transport-free control. Kmod entry points confirm IOStorageFamily, all six security extensions, AppleFSCompressionTypeZlib and APFS execution. Kernel task was non-null, both shifts 14 and page\_size 16384.
- Verify a same-build ArmVirt firmware witness, four embedded modules and the board DTB before trying the V57AP file set without an ESP. Require firmware BDS and DarwinBoot handoff markers.
- QMP measured 24 reads on synthetic LUN 0 and four on LUN 4 with either VirtIO version. Reject stale generations, unsupported LUNs, writes, invalid lengths and out-of-bounds reads before submission.
- The ArmVirt 0210ca5 Boot0000 control executed the same 75 V57AP checkpoints in order as AAVMF on QEMU 11.2. Both waited at IOFindBSDRoot+1512.
- Report BSD and VFS requests by validating the traced entry PC and caller against the two executable ranges. Keep only request counts and paired device counts. This does not assert the calls succeeded.
- Capture each return from IOFindBSDRoot, vfs\_mountroot and the root-authentication ioctl separately. The ArmVirt whole-LUN 4455cdb control recorded fourteen firmware reads per LUN and no root return.
- Each QEMU version rejected two generated headers before a client was published. Both a bad header digest and an incorrect OS identity with a valid header digest stopped after nine reads.
- Collect only fixed boot labels from a bounded stopped XNU message ring. Tests cover wraparound, invalid ranges and an inconsistent LUN parent. The explicit root call returns remain the authentication evidence.
- Split firmware and XNU block requests at arm\_init and reconcile counts with QMP. Without a linked transport the writable controls recorded only firmware reads. Require direct root call returns before reporting mount or authentication.
- Preserve explicit XNU return codes alongside bounded APFS, root lookup and init error markers. The two focused host cases cover link counts and ring wraparound without running another guest.
- Trace proc\_find\(1\) before exec can change initproc. Correlate the PID 1 caller with each launchd path return and distinguish success from a later return to EL0 or a user SVC. The 8c38659 root rejection preceded PID 1 creation.
- Record the selected root and manifest presence at SecureDTInit, the APFS lookup messages and I/O between paired root calls. On d459ea9, APFS reported a missing root hash manifest and failed root snapshot lookup. The live tree matched OS and mapped TrustCache, with no boot manifest hash or snapshot key. No I/O was submitted during FSIOC\_KERNEL\_ROOTAUTH.
- On f1f6506 the live ADT matched OS and mapped TrustCache, with no boot manifest hash or snapshot property. APFS reported a missing root hash manifest and snapshot lookup failures. The XNU returns were 0 for root selection, 0 for mounting and 80 for authentication. No init process, userspace or desktop was observed.
- A shared QMP client collects topology, queue status and screen captures. The independent endpoint guest exercised seven modern devices at once. V57AP separately records ArmCpu and kernel I/O counters. Guest tests do not assert launchd execution.
- Record per-core GIC observations and bounded XNU timeout classifications without dumping registers. The local 15-case suite includes synthetic UFS and headless SDL, and does not imply an XNU or phone boot.
- The standalone Data job runs the upstream apfsck before packing the volume. The development marker is an ordinary file reserved for a block-level persistence check.
- Three-queue correlation distinguishes 10 firmware reads from 30 XNU reads on Data. It rejects extra media, conflicting assignments and mixed LUN or ESP layouts. The independent Data probe tests one file content page and reports no guest filesystem mount.
- The Linux CI Data guest failed at FLUSH under the shared one-second deadline. The Data-only probe bounds that operation at ten seconds and still requires one completion with the correct descriptor, length and success status.
- The IPSW fixture exercises seven distinct input roles, a mismatched AppTrustCache digest, different restore identities and damage to the AEA representation. The static and SystemOS boot trust modules remain unchanged.
- The original V57AP restore tree contains an empty 48-byte boot manifest hash. The live guest lacks that property. The comparison records field presence only and leaves incomplete init or I/O observations unknown.
- Root review reports offline subcache observations independently of PID 1, launchd exec and EL0. Aliases use the same image address and cycles are visited once.
- Check six XNU peripheral counters for the direct and LUN test variants. With --peripherals, require guest queue progress and both framebuffers regardless of the selected disk layout. Kernel results still depend on execution in QEMU.
- Record the observed QMP access modes in dodge\_data.access and require read-only OS and SystemOS plus writable Data before publishing the session. Negative tests cover unexpected write access on either original, read-only Data and absent observations.
- Both measured three-disk runs reached the same active OS checkpoint and empty snapshot tree. The first post-mount panic followed the root authentication result and preceded the debugger exception. Both registration frames and three input channels passed. A separate EL1 Data write, flush and cold read passed without mounting APFS.

### Completion criteria {#diagnostics-completion}

- Pass the pre-push hardware suite and coverage checker.

### Current limits {#diagnostics-limits}

- The host callbacks never access a real controller.

### Next action {#diagnostics-next_action}

- Add captured hardware traces only after confirming the device identity.

### Evidence {#diagnostics-evidence}

- `host`: [The 597848d observer confirmed all seven c4679f6 development endpoints, two matching scanouts and all three input paths with zero failed endpoint bits. Root authentication still stopped the boot.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/evidence/qemu-peripherals.md)
  Command: <code>python3 tests/qemu/v57ap.py --virtual-luns --peripherals --isolated-net --cpus 8 --timeout 320 --bundle "$BUNDLE" --linked "$LINKED" --trust-cache "$TRUST" --armvirt "$ARMVIRT" --compressor-dir "$TOOLS" --os-image "$OS" --systemos-image "$SYSTEMOS" --virtio-kernel "$LUNS" --output "$OUT"</code>. Revision: `597848db2ddbf19c6502699ddd63093e2a3b6f9c`.
- `source`: [Invalid phandles, mismatched capacities, malformed payloads and unsupported orientations fail closed.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/tools/test_hardware.py)
- `host`: [Nine dependencies of IOStorageFamily, IOAudio2Family and IOSurface linked in memory with no unresolved references. This did not qualify a complete system or produce an image.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52132877822/job/161203617312)
  Command: <code>bash tools/build.sh frameworks</code>. Revision: `9b49663af41c8f8493102e0c341c5ac82538ae8a`.
- `host`: [Both x86\_64 and AArch64 passed AddressSanitizer, UndefinedBehaviorSanitizer, driver fixtures, 34 hardware checks and 54 metal schema/plan tests. Neither job runs XNU.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52145222653)
  Command: <code>python3 tools/test_drivers.py</code>. Revision: `422171f21ce5bfced4f94b7d6b5dc58b4b204a6e`.
- `host`: [Release UniXNU and DarwinBoot passed all eight ordered milestones in each Cortex-A72 guest. The loader rejected 33 bad requests and eight malformed video cases. The portable suite ran at EL1 with the same DTB as both Linux builds. No XNU or device was booted.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52148272195)
  Command: <code>bash tools/build.sh package &amp;&amp; bash tools/build.sh qemu</code>. Revision: `f16845f2cc540dff22e35c11809ffc86f427178e`.
- `host`: [All eight virtual cases and 101 ordered milestones reproduced from the EFI artifact. This covers sparse UFS, the two panel images, two diskless RAM disk paths and three controls.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52169864934/job/161322202358)
  Command: <code>bash tools/build.sh qemu</code>. Revision: `aa52933e256769e5fc0ab5b75061580c8174a668`.
- `host`: [QEMU 11.2.0 TCG and Cortex-A710 observed 20 distinct checkpoints, trust\_cache\_runtime\_init.cold.3 +40, then panic, DebuggerTrapWithState +240 and halt\_all\_cpus. The boot command returned 1. Source-only runtime failed. The 16 KiB kernel was not modified.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52195729984)
  Command: <code>python3 tests/qemu/native.py --standalone ../private/madrid-standalone --efi ../private/madrid-darwinboot --firmware ../private/edk2-aarch64-code.fd --variables ../private/edk2-aarch64-vars.fd --timeout 36 --output ../private/observation</code>. Revision: `ca81011740f65b76b292c372557e0dec0e7a26b8`.
- `host`: [Local checker accepted 20 complete records plus two nonblank screens and rejected duplicate, failed, missing and mismatched fixtures. Actual AAVMF runs require the Linux workflow.](https://unixnu.com/reference/qemu)
  Command: <code>tests/qemu/smoke.py records() with generated log, RGB and failure fixtures</code>. Revision: `1fdfbc52d9d3aa72e29ac7ff686a02887d22c1eb`.
- `host`: [Observed four built-in actions and default exit on the DEBUG console. Six negative variants were rejected. The original smoke.sh expected three actions and failed.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52199967167)
  Command: <code>tests/qemu/smoke.py check_actions on the original degraded.clean.log</code>. Revision: `a136bb40cd4cb68616b72142c3ad5ca9b1feb811`.
- `host`: [Windows QEMU 11.2.0. Six UEFI handoffs, all at 16 KiB. Four control timeouts at kern\_timeout\_try\_panic+660. Both instruction-timed GDB stops match trust\_cache\_runtime\_init.cold.3+40 in the independent trace. No root volume or physical device.](https://unixnu.com/reference/qemu)
  Command: <code>python3 tests/qemu/guide.py --standalone madrid-standalone --efi madrid-darwinboot --native qemu-xnu --output clocks</code>. Revision: `ca81011740f65b76b292c372557e0dec0e7a26b8`.
- `host`: [Windows QEMU 11.2.0. WFI trace at 0x40200000 with stopped PC 0x40200004. QMP reported halt\_all\_cpus+56 after 20 XNU entries. The kernel panicked and the monitor exited normally.](https://www.qemu.org/docs/master/interop/qmp-spec.html)
  Command: <code>python3 tests/qemu/monitor.py and independent native.py with the matching 95ffb76 standalone and EFI artifacts</code>. Revision: `95ffb76d30522612e910a9928f25e5a5e7e300c1`.
- `host`: [Both independent QMP runs yielded 20 entries and one debugger trap after the Image4 panic, stopped at halt\_all\_cpus+56. No kernel timeout was recorded in either instruction-timed run. No root volume supplied.](https://github.com/qemu/qemu/blob/v8.2.2/target/arm/helper.c#L8837)
  Command: <code>python3 tests/qemu/native.py with the 64e23b4 standalone and EFI, using the same AAVMF pair under both QEMU versions</code>. Revision: `64e23b4ccef9c4eb930a2bf5bd8d8a2456acb7a1`.

## camera {#camera}

`implemented`

### Hardware and dependencies {#camera-inputs}

- Four GENI I2C sensor endpoints, nine module configurations, three flash sources and one PMH0101 emitter.

### Configuration {#camera-configuration}

- Join each bus, 7-bit address, CSI PHY, measured ID register and value with a provider-verified module suffix. Require a matching flash name before arbitration.

### Procedure {#camera-procedure}

- Run tools/test\_camera.py with the verified OTA and EROFS reader, then exercise the portable camera and shared LED tests.

### Development findings {#camera-findings}

- Camera tests still use explicit module identities and separate flash leases. Geometry results from the added console tests cannot authorize a camera or a flash.
- The generator kept all nine camera variants while separating the two DSI PHY records. Flash arbitration still runs in the same suite as dual-link scanout.
- The generated sensor sources identify the optical front by SSC bus 5 and IRQ 11. This identity is independent of camera CCI buses and does not claim the shared flash.
- The offline camera match and shared LED tests run after the storage fixture. No camera source or module index changed.
- All nine module records and 44 camera comparisons match with the new PMH0104 GPIO bank on the second SPMI bus.
- The additional ODM speaker policy is checked independently from the nine camera modules. All 44 camera properties still match the merged overlay.
- The generated audio spans are independent of the nine camera module records. The camera and flash policy test remains active in the shared driver fixture.
- The regenerated header retains the nine camera identities. All 44 camera endpoint checks match the merged Madrid DTB after adding GPU power and clock consumers.
- Keep four one-MHz GENI engines, both GPI controllers, CAMCC, 19.2 MHz sensor clocks, 14 endpoints and 32 pin states disabled. Preserve raw OIS reg cells without probing them.
- The combined ID read requires an independently matched calibration suffix, powered and owned bus, verified clocks and BE16 framing. Refuse state or generation drift even across a successful read or an atomic LED reservation. The host fixture covers nine module variants, short replies and every single-bit ID mutation.
- An independent walk of the raw vendor supply and voltage arrays matched the compiled C check on all 65536 client sets. Of these 8194 met static constraints, 49152 referenced missing endpoints and 8190 made disjoint L5 requests. No actual power transition or exposure was tested.
- The same guest still replays the nine camera identity candidates and shared power checks. The CDSP and camera buses have no route through the new receive table.
- The host suite executes the staged PEI test before replaying camera IDs and rail arbitration. The isolated reservation fixture never supplies a camera buffer.
- Compile the existing camera probing and rail checks with the new ADSP module. The camera DMA and control paths share no buffers with GLINK.
- Include zero-filled camera storage in the writable-data accounting of the shared archive. No camera object is added to the HID client.
- Preserve independent camera ID and rail tests in the shared executable when emitting calibrated sensor fixtures. Motion interval updates do not request a camera stream.
- Keep the compiled camera transport separate from the NativeMetal read-only texture contract. The scoped freestanding header is not used by the camera build.
- The shared driver test retains the camera ID and flash lease checks when the simulated HID lifecycle runs in EL1. There is no camera bus access.
- Regenerate the shared header with storage pins and check the existing camera and flash routes.
- The common driver source list adds UFS. The host suite still checks camera identification and rail sharing.
- Four synthetic camera slots delivered eight NV12 frames through fw\_cfg. The EL1 CPU produced 49152 bytes of previews matching host output after the board probe and software translation.

### Completion criteria {#camera-completion}

- Validate CSI PHY selection, frame capture and paired current limits.

### Current limits {#camera-limits}

- No physical calibration identity, CSI timing, power sequence, temperature cutoff, ISP or exposure control has been verified.

### Next action {#camera-next_action}

- Validate the installed modules and rail ownership against read-only Madrid data before any activation.

### Evidence {#camera-evidence}

- `source`: [Two sensors share address 0x10 on different GENI I2C controllers.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/dts/madrid-cameras.dtsi)
- `host`: [Both native Linux architectures passed 35 hardware tests, all nine camera identities and the exclusive flash lease checks. No physical camera was activated.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52146484162)
  Command: <code>python3 tools/test_hardware.py -v &amp;&amp; python3 tools/test_drivers.py</code>. Revision: `e752ddbefcd80a7f0e1e2d1332c1f12e133dc090`.

## sensors {#sensors}

`implemented`

### Hardware and dependencies {#sensors-inputs}

- Pinned QcomQshSensors core, fixed-point routines and SSC protocol, OTA default sensor selectors and ADSP carveouts.

### Configuration {#sensors-configuration}

- Bind service 400 and five default types. No axis map means discovery only. Require matching client, connection, generation, SUID and timestamp before delivering samples.

### Procedure {#sensors-procedure}

- Exercise the upstream QMI manager with a simulated QRTR peer, then replay the factory sensor inventory through the read-only OTA inspector.

### Development findings {#sensors-findings}

- The video parser reads four vendor XML files separately from the SSC registry. SUID selection and both TCS3760 routes remain unchanged.
- The member inventory verifies all six QSH objects in addition to MadridSensors.o. It does not attest to live SUIDs.
- SSC, Goodix and scanout tests run with independent time sources. Neither the nominal refresh indices nor the QSync exclusions change calibrated axis or proximity handling.
- The ADSP IPCRTR channel specifies network 2 and no-wake service 400. Provider-assigned nodes and six distinct ports feed direct v1 and compact version-byte 3 frames to QcomQshSensors. Flow control and physical transport remain outside the codec.
- The portable suite converts accel, gyro, mag, ALS and proximity to HID events. It rejects back TCS3760 bus 3/IRQ 224 for the front service, stale generations, repeated timestamps and unavailable attributes. No IOService was published.
- The archive now includes storage diagnostics next to the sensor codecs. Source and SUID generation checks still pass without a live DSP.
- Radio SPI and QRTR MHI remain separate from the ADSP sensor route.
- Audio GPR uses adsp\_apps. It is independent from QSH requests over IPCRTR on the same ADSP GLINK edge.
- Host playback still exercises the portable QSH and QRTR path alongside a faulting virtual motor.
- The regenerated firmware report preserves the full SSC and proximity records. The enlarged board archive still exercises QSH and HID host replays.
- The four camera I2C buses are not SSC service identities. QSH decoding, discovery, proximity and HID tests still pass on their independent transport.
- Assemble ADSP IPCRTR frames from descriptor 478 and FIFO 480 snapshots before dispatch to the SSC manager. The test delivers a split service-400 advertisement, rejects the modem route and obsolete generations, and retains the 2048-byte normal QSH cap.
- Frame each QSH request with the agreed ADSP QRTR route and remote intent. Verify link and client epochs on control and transmit, serialize the two directions, and accept reusable RX\_DONE only on a channel negotiated for reuse.
- Reuse the QSH board header path for the isolated Goodix compilation. The separate endpoint does not consume sensor events.
- Queue eight calibrated QTimer samples per verified source, associate separate Mach timestamps, keep full 16.16 values on HID saturation, and drop old demand on SSC replacement. Compile five QSH IOHIDDevice endpoints in a separate object for static ABI checks.
- Preserve the QSH ABI and separate source client build when adding the NativeMetal object to portable and kernel archives.
- ADSP IPCRTR keeps its existing wire format. The extra page owner and terminal PCM abort state are used only for adsp\_apps. The QSH loopback still checks blocked and fragmented transfers.
- The QSH client overrides setReport and inherits the manufacturer string. Check its full IOHIDDevice inheritance and class metadata with the digitizer while leaving SSC registration disabled.
- Use the same simulated receiver for the host and EL1 and compare timestamped accel, gyro, magnetometer, ambient light and proximity reports byte for byte.
- Regenerate the shared header with storage pins and check the existing sensor routes.
- Keep the five QSH sensor endpoints on the original HID contract when sharing the arm64e parser and relocatable link check with storage.
- Preserve the strict IOHIDDevice symbol policy for MadridQshDevice. Only the separate storage client allows its named class-local methods.
- The host suite runs QSH and QRTR cases alongside the newly linked UFS queue tests.
- Twenty synthetic SSC indications traversed the VirtIO console. Two HID reports per accelerometer, gyroscope, magnetic field, light and proximity endpoint matched and ten stale samples were rejected.

### Completion criteria {#sensors-completion}

- Confirm near and far events plus stable three-axis sampling.

### Current limits {#sensors-limits}

- No physical sensor, QRTR connection, HID publication or runtime hub calibration is verified.

### Next action {#sensors-next_action}

- Check the Art ADSP router handoff and the default live SUIDs before configuring device axes.

### Evidence {#sensors-evidence}

- `source`: [Proximity and vector events require service identity in addition to the message number.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/drivers/Madrid.c)
- `host`: [Decoding real compiled descriptors with a synthetic QRTR peer produced accelerometer -102/-204/-306, gyro and compass 1000/2000/3000 in milli-units, 1 lux and Consumer presence 255. Queue overflow, retry, resubscription and restart cases passed.](https://github.com/UniXNU/QcomQshSensors)
  Command: <code>python3 tools/test_drivers.py --hid</code>. Revision: `6fd6328913a59247ad386d10496faa49011738b8`.

## video {#video}

`implemented`

### Hardware and dependencies {#video-inputs}

- Art VIDC v2 and its video-region reservation.

### Configuration {#video-configuration}

- Validate AVC, HEVC and APV encode/decode plus AV1 and VP9 decode against the intersection of the four ordinary Art v2 profiles, then check three nonsecure data ranges.

### Procedure {#video-procedure}

- Regenerate the ledger from the OTA and run the driver tests for size, block rate, bitrate, alignment and per-context buffer bounds.

### Development findings {#video-findings}

- The current console is only a boot graphics snapshot. Its resolution is not used to admit a VIDC stream. Codec constraints still come from the four Art v2 configurations.
- The combined tests cover the eight non-secure modes alongside the new 32-bit display mapping. VIDC contexts and limits remain separate from the APPS display window.
- The QRTR 2048-byte minimum intent constrains only sensor messages. VIDC still uses the original three memory contexts, with 41 checks against the overlay.
- The regenerated header adds only storage limits. The nonsecure VIDC and overflow checks passed using the unchanged codec profiles.
- The PCIe and direct-link IOVAs are distinct from VIDC mappings. All 41 stock VIDC comparisons pass.
- The audio and VIDC memory contexts have different stream identifiers. All 41 VIDC fields still match the stock tree.
- The new private actuator test runs in the same arm64 guest as the validated VIDC buffers. The generated limits table is unchanged.
- The Art GPU provider and VIDC-v2 clock controllers are separate. Both revalidate against the same original overlay, including 41 VIDC comparisons.
- 54 VIDC comparisons include the video clock source and CNOC, DDR and LLCC paths. Interconnect metadata remains passive.
- Stage three inactive nonsecure SMMU roots per job in one bounded, 16 KiB-aligned physical pool. Restrict the input to read-only and require distinct backing. The fixture checks all 4116 PTEs for each of eight modes, both control SIDs, identical IOVAs, 1 GiB crossing, padding and guards. No firmware session or hardware DMA is started.
- The interleaved GLINK tests share the runner with the existing eight VIDC format and isolation tests. Receive storage is private CPU memory and never backs the inactive codec tables.
- Host PEI tests use private synthetic HOBs. The existing VIDC checks run in the same suite with no shared buffers or codec activity.
- The sender uses small per-channel CPU storage without modifying VIDC limits or its inactive address tables.
- Account for VIDC input sections via the shared board archive, independently of the IOHID object.
- Keep the existing VIDC and buffer tests in the host executable before exporting any HID data. The new output path is excluded from the guest.
- VIDC buffers cannot enter the new presentation path as opaque DMA spans. It requires an independently registered linear scanout texture and matching producer.
- Check the same VIDC request and format limits in the shared driver executable after adding the EL1 HID traces.
- Regenerate the shared header with storage pins and check the existing video mapping.
- The shared archive recipe adds UFS. Host VIDC range checks passed in the combined run.
- The EL1 camera test reads separate luma and chroma planes through Madrid-generated 4 KiB translation tables in software. This does not exercise a physical video codec or active SMMU.

### Completion criteria {#video-completion}

- Validate hardware decode and encode with bounded buffers.

### Current limits {#video-limits}

- These are configuration constraints. No VPU firmware selection, pixel layout, secure media, hardware session or sustained throughput has been validated.

### Next action {#video-next_action}

- Verify IOMMU, clocks and firmware ownership before session setup.

### Evidence {#video-evidence}

- `source`: [The codec depends on its reserved memory and an interrupt route before any session can run.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/dts/madrid.dts)

## baseband {#baseband}

`implemented`

### Hardware and dependencies {#baseband-inputs}

- Art modem PAS and five linked memory regions.

### Configuration {#baseband-configuration}

- Observe private snapshots of the incoming v1 SMP2P domain with distinct provider state per processor. Reject unknown features, ambiguous entries, stale sequences and the wrong local or remote PID.

### Procedure {#baseband-procedure}

- Check stock SMEM IDs and IPCC routes. Exercise boot, edges, stable levels and restart transitions for modem and ADSP without transmitting ACKs.

### Development findings {#baseband-findings}

- Adding nonsecure VIDC limits changed no remote mailbox or image entry. The modem and ADSP checks, 86 PAS segments and read-only SMP2P tests passed.
- The shared archive checker also verifies the architecture, deployment target and digest of MadridRemote.o.
- The regenerated link tables preserve both modem and ADSP SMP2P routes. Malformed-message and restart cases run in the same freestanding suite as the display checks.
- Modem IPCRTR uses mpss\_smem and IPCC 2/0, distinct from SMP2P 2/2. The ADSP uses adsp\_smem and 3/0. The SSC decoder rejects the modem channel. Both GLINK edges are disabled and there is no PAS, RF or SMEM activity.
- The shared test binary reruns modem and ADSP notification handling alongside the new disk generation checks. No remote processor was started.
- The FIG directory in the modem FAT is independent of the AP modem and ADSP MDT segments. MHI network 1 is not a GLINK route.
- The ADSP GPR service is a second endpoint beside sensor QRTR. It is not registered on the modem. All 24 modem and 26 ADSP transport comparisons still pass.
- The combined host suite retains SMP2P restart and signal ordering checks. The haptics work loop uses no modem channels.
- The added Gen8 firmware table contains only file identities and structural bounds. Existing ADSP and modem PAS inventories remain separate. All 26 and 24 respective routing checks pass.
- The board driver split keeps modem and audio DSP state handling intact. The same merged overlay matches all 24 modem and 26 ADSP checks.
- Accept only MPSS or ADSP RX data on their selected IPCC signal 0 with a known pool, remote channel, local intent and fresh generation. MPSS only reports direct QRTR new and delete announcements. No channel negotiation, RX\_DONE, PAS start, service invocation or radio traffic.
- Only accept the ADSP IPCRTR or adsp\_apps pool for transmit. Tests reject the matched MPSS IPCRTR pool even with valid channel numbers and epochs. Modem announcements stay receive-only.
- Keep the GLINK and modem objects in the shared board archive. Isolate the new IOHID dependencies from those transport builds.
- Do not expose GLINK or modem buffers as NativeMetal resources. The shared build retains the separate SMEM and display object boundaries.
- Keep the new PCM send accounting restricted to ADSP. MPSS remains receive-only and cannot obtain either a PCM page or a GLINK transmit intent.
- Regenerate the shared header with storage pins and check the existing modem mapping.
- SMP2P and GLINK SMEM tests still run in the host binary with the UFS suite.
- The isolated GLINK and QRTR simulation matched sixteen synthetic modem transitions, including stale fragmented input and a restart on a new port. No cellular radio or MPSS commands were involved.

### Completion criteria {#baseband-completion}

- Validate a supported modem handoff and transport.

### Current limits {#baseband-limits}

- The observer requires a stable provider copy and explicit state reset on link loss. It cannot authorize PAS, acknowledge restart, report a working baseband or activate RF.

### Next action {#baseband-next_action}

- Confirm the authorized modem handoff and IPC provider.

### Evidence {#baseband-evidence}

- `source`: [The modem and ADSP have different PAS regions and cannot share a firmware tuple.](https://github.com/Logic-Studio/UniXNU-madrid/blob/8645545e323bc4c38f09b85feddf04f1b5b5ca9b/firmware.toml)
- `host`: [The AArch64 runner passed SMP2P malformed header, route, sample order and restart tests. No hardware messages sent.](https://github.com/Logic-Studio/UniXNU-madrid/actions/runs/52145222653/job/161243179911)
  Command: <code>python3 tools/test_drivers.py</code>. Revision: `422171f21ce5bfced4f94b7d6b5dc58b4b204a6e`.

</div>
