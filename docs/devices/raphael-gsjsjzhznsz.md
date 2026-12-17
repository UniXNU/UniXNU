# Independent Redmi K20 Pro port; compile-only default with separately gated native handset bring-up \(Gsjsjzhznsz\)

[Gsjsjzhznsz/UniXNU-raphael](https://github.com/Gsjsjzhznsz/UniXNU-raphael)

<div v-pre>

Independent Redmi K20 Pro port: local APFS/SystemOS and original launchd main evidence; desktop incomplete, full source commit and public verification logs pending.

Source record: [porting.toml](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/porting.toml), `684cccb40278bb5add0999e909af88e7f2eb407c`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#configuration-inputs}

- SM8150 from this handset and Xiaomi raphael-p-oss 663db50e195a8a54c8565ac4ab0c6d9ba7d80db0; arm64 and ipados-17.7.11-21H461 profiles.

### Configuration {#configuration-configuration}

- Format2; soc\_source=sm8150; kit=raphael; canonical raphael\_defconfig plus arch:common.config and soc:sm8150.config. Arrays replace inherited lists. Local SoC/XNU/edk2 overrides are in ignored local.toml.

### Procedure {#configuration-procedure}

- From workspace: python3 scripts/check\_repository\_layout.py; run unixnu defconfig raphael\_defconfig, status --json and tree with -D UniXNU-raphael --out artifacts/layout-check; run scripts/porting-record.py check --device UniXNU-raphael from UniXNU.

### Development findings {#configuration-findings}

- The default intentionally disables unqualified hardware. Explicit handset wrapper adds SoftwareAES, VirtioMmioBlock and VerifiedRoot, handset-storage.series and native-diagnostic.series, storage/root/UFS recipes. ArmCpu upstream is not linked; independent SoC archive occupies its integration slot.
- Publication20261105 adds the full BSD-2-Clause-Patent license used by existing SPDX declarations and links it from each repository README. The public repositories contain licensed source snapshots; active hardware source pins remain unchanged.

### Completion criteria {#configuration-completion}

- All profile roots, source pins, overrides, component closure and patch order resolve; package maps to kits/raphael.

### Current limits {#configuration-limits}

- The shared SoC is published and pinned in feeds.toml and unixnu.lock. The default config is not handset qualification.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#configuration-next_action}

- Freeze complete reviewed device/SoC/workspace commits, then pin the published SoC feed and rerun the same resolution.

### Evidence {#configuration-evidence}

- `source`: [Canonical board and ordered static bootstrap inputs.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/board.toml)
- `source`: [Explicit handset development configuration.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/configs/raphael_handset_storage_defconfig)
- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Observed Android boot header v1/pagesize4096; current modified Android image, pinned Mu Basecore and DarwinBoot; EL1 handoff and observed FDT.

### Configuration {#firmware-configuration}

- Diagnostic DSC/FDF and PCD gates live in package/firmware/RaphaelPkg. PSCI SMC and RAM policy come from observed inputs; entry return and watchdog are explicit diagnostic operations.

### Procedure {#firmware-procedure}

- Use workspace scripts/build\_sec\_dxe.py or build\_handset\_sec\_dxe.py through the frozen handoff procedure; inspect the FD and image before any fastboot boot.

### Development findings {#firmware-findings}

- An explicit hardware-watchdog return mode re-arms the already qualified20/21s APSS watchdog at native capture and stops petting, instead of disabling it before fragile context recovery. Original userspace services and watchdogd remain unchanged. Actual C control-flow/ASan/UBSan pass; 896MiB handset automatically returned to Android without manual or fastboot recovery; bootreason bootloader does not identify the hardware reset branch. Only independent UFS logs are returned in this mode, not the full checkpoint.
- Explicit896MiB candidate selects an existing audited high-PA interval and extends exact loader/recovery policies; QEMU exercises the same high physical address regime. Original256/512/704MiB branches remain. High-PA recovery QEMU passes39 checks. The896MiB handset returned automatically to Android, with complete600/1000s process snapshots and3548 persistent UFS records; BackBoard proc-thrashing and a later CommCenter watchdog panic remain, no desktop.
- Bounded SEC/DXE and Darwin entry supply native XNU; success does not make vendor UEFI protocols generally reusable. Canonical source is now inside the board package.

### Completion criteria {#firmware-completion}

- Complete reproducible firmware/payload recipe, verified input inventory, entry and recovery evidence for the selected image.

### Current limits {#firmware-limits}

- No production firmware table or automatic blob extraction recipe is declared. Owner keys, binary images and device identity remain private; local frozen paths are workspace inputs.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#firmware-next_action}

- Declare a standard firmware recipe only after the diagnostic resource/gate contracts can be represented without bypasses.

### Evidence {#firmware-evidence}

- `source`: [Diagnostic platform configuration.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/package/firmware/RaphaelPkg/Diagnostic.dsc)
- `source`: [Diagnostic firmware integration.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/package/firmware/RaphaelPkg/Diagnostic.fdf)
- `source`: [Existing private source hashes and use boundaries.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/proprietary-files.txt)
- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- Observed affinities0..0x700; GICD0x17a00000/0x10000,GICR0x17a60000/0x100000; physical timer19.2MHz/INTID18.

### Configuration {#cpu-configuration}

- Independent SoC kits/Sm8150Platform CPU/GIC provider; one enabled boot CPU. Generic ArmCpu source is not linked. Explicit CPU profile enables architectural timer.

### Procedure {#cpu-procedure}

- Build with workspace scripts/build\_native\_bootstrap.py --cpu --native-diagnostic; inspect real XNU ABI compile and bounded IRQ/EOI/return telemetry.

### Development findings {#cpu-findings}

- Latest successful native phone run recorded1493 timer IRQs and1493 EOIs; IPI0. Timer-backed BSD sleep/wake preceded APFS/PID1 execution.

### Completion criteria {#cpu-completion}

- Native timer delivery, scheduler progress and recovery reproducible within the bounded single-CPU contract; SMP needs distinct evidence.

### Current limits {#cpu-limits}

- No SMP, secondary-core startup, IPI or global interrupt ownership qualification.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#cpu-next_action}

- Continue original PID1 execution under the existing timer/watchdog contract; qualify other cores separately.

### Evidence {#cpu-evidence}

- `source`: [Independent CPU archive recipe and XNU ABI use.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/scripts/build-raphael-cpu.py)
- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Observed RAM \[0x80000000,0xbbb00000\),\[0xc0000000,0x180000000\),\[0x180000000,0x280000000\), fixed reservations and diagnostic ownership records.

### Configuration {#memory-configuration}

- Canonical DTS includes SoC resources; only generated handset ADT/policies grant diagnostic owned spans. UFS DMA gate validates bounded owned buffers and restores controller state.

### Procedure {#memory-procedure}

- Compile DTS with dtc and compare memory/reservation/CPU/GIC resources; run read-only extent/DMA host validators and inspect handoff policies.

### Development findings {#memory-findings}

- 1536MiB extends the local exact recovery to multiple L1 slots with up to three L2 and two edge L3 pages; the original XNU bootstrap allocation order is checked across all16 pages. Actual C ASan/UBSan and independent Python verify every granted recovery page, edge exclusion and unchanged legacy transition bytes. High-PA multi-L1 original-kernel recovery QEMU passes39 checks with24576-byte transition tables; the1536MiB handset contrast is running, desktop unverified.
- Explicit896MiB candidate selects an existing audited high-PA interval and extends exact loader/recovery policies; QEMU exercises the same high physical address regime. Original256/512/704MiB branches remain. High-PA recovery QEMU passes39 checks. The896MiB handset returned automatically to Android, with complete600/1000s process snapshots and3548 persistent UFS records; BackBoard proc-thrashing and a later CommCenter watchdog panic remain, no desktop.
- 171336Z704MiB handset contrast:initial VM1801664KiB pages,378 independent UFS records,dropped0,complete360s snapshot;599 frames/0 transfer errors,22 watchdog checkins/0 failures,no recorded pressure kill or panic,3.70GiB reads versus512MiB5.12GiB.SpringBoard still waits for LS seeding;lsd parses application Info.plist.Android/root/transient cleanup verified;full return failed/null,no desktop.Next retains704MiB and uses qualified720/780s observer contract.
- 512MiB rootless QEMU qualified all39 checks after alignment-aware one-L1 placement and exact bootstrap-table bound256; captured real512MiB tables and corrupted-descriptor rejection also pass ASan/UBSan. Handset185720Z confirms real\_phys\_size536870912 and original launchd main with restored snapshots and Android cleanup; same critical tzinit status30 panic rejects full checkpoint. No new RAM ownership generalization.
- Explicit512MiB allocation candidate retains audited handset RAM/guards and one-L1 exact recovery mapping;39 host boundary/negative checks pass. Same frozen240s kernel; subsequent185720Z independently confirms actual allocation and recovery.
- DT-described RAM is not free RAM. Firmware, native mappings, signed extent plans and DMA ownership are separate contracts; dynamic Linux pools are not allocated by inspection DTS.

### Completion criteria {#memory-completion}

- Every touched span has explicit owner/lifetime/translation/cache and DMA policy; failures retain buffers until safe restoration.

### Current limits {#memory-limits}

- No general SMMU takeover, complete RAM ownership or arbitrary concurrent DMA qualification.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#memory-next_action}

- Preserve diagnostic allocations; extend ownership only with measured ranges and a recovery test.

### Evidence {#memory-evidence}

- `source`: [Board RAM and fixed reservations; inspection-only.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/dts/raphael.dts)
- `source`: [Sanitized observed resource inputs.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/hardware-observations.json)
- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## Storage and root {#storage}

`implemented`

Components: `VirtioMmioBlock`, `VerifiedRoot`, `SoftwareAES`.

### Hardware and dependencies {#storage-inputs}

- Observed UFS controller/LUN/GPT, owned DMA, inherited initialized PHY/clocks/reset/SMMU state, immutable unencrypted OS/SystemOS extents, signed per-block owner/root policies and original storage ABI.

### Configuration {#storage-configuration}

- SoC RaphaelUfsBlock is the actual handset provider. VirtioMmioBlock contributes audited original storage bindings, not a claim of phone VirtIO. Read-only requests are restricted to authorized extents; no cold controller/PHY initialization.

### Procedure {#storage-procedure}

- Use explicit --handset-ufs --native-diagnostic build with frozen storage-audit, storage-candidate and root-policy reports; run QEMU gate and controlled handset return procedure only with matching policies.

### Development findings {#storage-findings}

- 165251Z CommCenter-focus run:375 independent UFS records,305200 bytes,dropped0,complete360s snapshot and RETURNING;2 display frames,no transfer error,watchdog18 checkins/0 failures,no panic reason recorded.SpringBoard still waits for LS database;lsd in original signature scan;CommCenter main in CFRunLoop with active workers,no fixed deadlock proven.Android/root/new boot ID/transient cleanup verified;full return remains failed/null,no desktop.Next704MiB memory contrast retains360/420s contract and original service policy.
- 704MiB exact boot-grant option implemented in producer,SEC,MMU/pmap recovery,decoder and image checker after confirmed vm-pageshortage. Production C transition tables match independent Python decoder for256/512/704MiB;three rejection cases andASan/UBSan pass. Original loader already supports this aligned capacity. ADT changes only memory-size. New payload ready;old extent identity rejected beforeQEMU. No704MiB handset orQEMU success yet;current handset remains frozen512MiB CommCenter snapshot.
- 163051Z automatic return and cleanup:429 UFS log records,98309 bytes,dropped0. Original watchdogd reason persisted before unchanged panic and matches independently CRC-verified static text:CommCenter four induced crashes and180s without checkin;backboardd and other listed services healthy. Full delta overflow remains failed/null. Original vm-pageshortage kills observed. Next diagnostic samples CommCenter in existing8 slots at qualified360/420s contract before observed368/500s panics;no desktop or baseband root-cause claim.
- 102222Z handset confirms RAM Data isssd1. Automatic Android return and normal cleanup completed;297 independent UFS records,81044 bytes,dropped0. Original watchdogd selector2 requested panic before planned snapshot;1MiB delta overflow keeps full report failed/null. Independent7/8 mutable CRC ranges prove panic source but not its text. Next candidate persists original2048-byte selector2 reason through existing UFS log before unchanged panic; no desktop verified.
- 095342Z independent UFS snapshot:724 records/no loss,2349 retired frames,58 watchdog checkins/no failure, no desktop. lsd progressed from IconServices sync wait to original signing scan; IconServices ISStoreMapTable faults in original throttle\_lowpri\_io. OS/SystemOS report isssd1 while RAM Data reports isssd0. NativeRamBlock now publishes the standard solid-state medium dictionary before family startup, covering RAM and optional UFS flash store; original throttle policy,512MiB and720/780s bounds retained. Build and handset qualification pending.
- Sparse Data first all-zero writes now leave missing pages unallocated using serialized4KiB staging. Partial/short copies, existing-page zero writes and optional write-through zero commits preserved.4000 differential operations plus zero/short/OOM, existing overlay/direct and extracted production batching tests pass ASan/UBSan. Memory/desktop effect awaits handset.
- UFS-backed immutable volumes now publish standard Device Characteristics / Medium Type = Solid State before storage-family startup. Phone040940Z reported isssd0 while backboardd remained in dyld ObjC fixups and SpringBoard waited for BKSDisplayGetMainScreenInfo. Phone043333Z persisted325 records/288724 bytes with zero drops and complete service snapshot after manual Android recovery. OS/SystemOS report isssd1, confirming the property; display clients/frames remain0 and backboardd is still in dyld selector fixups. Existing counters show roughly15MiB/s early and5MiB/s in service startup with zero read errors; full recovery checkpoint and desktop remain rejected. A subsequent candidate batches contiguous native reads up to16KiB across five owned DMA pages while retaining each original4KiB authentication before publishing the whole chunk. Extent37, real UFS-model45 and actual-controller-method10 ASan/UBSan cases pass; full887-record kernel, prelink/payload and39 recovery-QEMU checks pass. Handset045614Z independently persisted371 records/297594 bytes with zero drops and a complete snapshot after manual Android recovery; early throughput reaches about21MiB/s with roughly3.95 blocks/command, service startup remains about5MiB/s with roughly1.2 blocks/command and zero read errors. Display clients4/frames0;11 watchdog checkins without failure. Full checkpoint remains failed. Preallocation with Android fallocate then in-place dd fixes the observed final-log-block fragmentation without relaxing the original contiguous-allocation gate.
- The native XNU provider now exposes a kernel-only synchronous diagnostic write entry with lifecycle/I/O serialization, aligned policy copy, exact capacity/preimage checks, immutable OS/SystemOS extent exclusion, explicit permission revocation and error quiescence. Default profiles do not invoke it or expose it to userspace. An explicit private --native-ufs-write-policy diagnostic links an owned8256-byte policy and one normal-thread observer caller, waits for controller readiness, stops after one terminal result, and requires exact preflight and post-reboot readback. The complete887-record XNU build and prelink pass; one linked caller and exact policy bytes are checked in both images. Handset100353Z fully passed native once-only write,63 stages,result/OCS0,revoked permission,nonce/full checkpoint,normal-reboot file/raw-media/guards and Android cleanup. The10-poll observer recorded1402.405ms/3 pets;205.900s automatic Android return. First094934Z independently wrote/persisted but failed the unchanged &gt;=2-pet checkpoint gate after208ms; preserved failed report. Explicit --ufs-console-log-report now links a nonblocking original-console queue and one bounded append session over a newly allocated immutable plaintext log file. Each4096-byte record contains a private boot identifier, sequence, physical counter and CRC; normal-thread flushes use WRITE10/FUA, SYNCHRONIZE CACHE and readback. Android extraction does not require a matching FDT return. Host queue/append ASan/UBSan and decoder tests pass. Phone030111Z followed by manual Android recovery independently qualifies191 persistent sequential records/60664 bytes/917 lines, zero reported drops, increasing counters, no invalid tail and unchanged guards. The original FDT checkpoint remains rejected; the log reaches service snapshot completion/RETURNING with clients/frames0.
- SEC C++ now explicitly inherits -mstrict-align: the frozen write candidate merged Completion initialization into an unaligned64-bit store at Transport+0x26c before the first command. AArch64 MMU-off validation with explicit SCTLR.A reproduces the old alignment fault and passes with strict alignment; complete firmware/recovery QEMU passes21 checks. The repaired candidate20261102T012856Z passed nonce, write/FUA/flush/readback and post-reboot media/guard checks; the two previous runs returned no native record and their media remained unchanged after Android recovery.
- Explicit diagnostic UFS write transport now implements WRITE10/FUA and exact-range SYNCHRONIZE CACHE10. Real QEMU8.2.2 UFS model passes68 cases plus40 cases after process restart, including actual firmware preimage gate, unchanged bytes outside the allocation, direction/FUA encoding, range/LUN/partial-block denial and residual/SCSI/OCS failures without retries. Handset20261102T012856Z independently passed all63 write-stage bits, ordinary Android reboot and exact file/raw-media readback with unchanged guards and full root/FDT cleanup. This qualifies one SEC diagnostic block, not native XNU writes or persistent Data. A new plaintext immutable12KiB project allocation grants only its middle4KiB, with both surrounding blocks preserved; firmware checks preimage before writing. Existing4392-byte FDT record is reused as version6 and normal Android reboot is followed by exact file/raw-media readback.
- Handset190907Z fully passed: original APFS Data stage4/status0/readonly0;226 seed entries and611715 bytes written/read back;RamBlock130 writes/zero failures/1437696 resident bytes. Original launchd early boot complete and SpringBoard PID26 observed;6677 PID1 syscalls. Data remains ephemeral; immutable OS/SystemOS UFS stays read-only. See evidence/native-ephemeral-data.json.
- Handset20261101T175421Z:120.098s,204 syscalls,1489957888 UFS bytes, zero transport/signature failures. Handset182129Z qualified owned DMA Normal-NC with both page AT/PAR guards,246 syscalls,1872835584 UFS bytes andzero errors; registers remain Device. Full132-page/135462-byte pmap plus recovery/cleanup passed.
- Local phone root disk1s1 and SystemOS union mounted;2159 reads/30929920 bytes/zero hardware failures. One terminal diagnostic abort explains final errno16. Apple autherr80 is not Apple seal success.

### Completion criteria {#storage-completion}

- Persistent read-only OS/SystemOS supply root and original PID1; sustained reads and bounded handback have evidence. Writable persistent Data and service boot need separate acceptance.

### Current limits {#storage-limits}

- The SEC and explicit native XNU single-block diagnostics have handset persistence proof; this does not qualify generic writable storage or continuous logs; new explicit diagnostic-window WRITE10/FUA and bounded SYNCHRONIZE CACHE10 implementation passes the isolated UFS model; generic writable volumes and persistent Data remain unverified. No GPT modification, cold PHY/clock/reset management, generic LUN access or persistent Data qualification. Owner authentication is not the Apple seal.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#storage-next_action}

- Preserve successful SEC and100353Z native write/persistence evidence. The used preimages are spent. Prepare a fresh owned policy before any new write and implement bounded boot-ID/sequence/CRC log records, synchronization and Android extraction separately. Keep OS/SystemOS read-only.

### Evidence {#storage-evidence}

- `source`: [Independent handset storage build and original ABI binding.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/scripts/build-raphael-ufs.py)
- `source`: [Read-only controller integration.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/patches/xnu/raphael-ufs-controller.patch)
- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## Display {#display}

`implemented`

### Hardware and dependencies {#display-inputs}

- Phone Samsung EA8076 command-mode panel1080x2340; framebuffer physical address/stride/format/lifetime and display power still require a native handoff contract.

### Configuration {#display-configuration}

- Board display adapter is packaged under kits/raphael. Explicit handset-display candidate adds original-family display to qualified ephemeral Data, gated by exact chosen unixnu,diagnostic-display=1. Firmware already backs up the full inherited framebuffer. Original358-slot ABI and dynamic Boot\_Video mapping remain checked.192545Z full887-record build and explicit193342Z QEMU opt-in branch passed:family/IOSurface/metaclass0,headless zero frames.193023Z handset fully passed original display startup and1080x2340 framebuffer mapping/full2527200-pixel restore with zero mismatch;clients/frames0,SpringBoard27 observed. No native UI frame yet. Next read-only selected-service saved-state capture keeps the240s budget.

### Procedure {#display-procedure}

- Compile the board adapter with its audited original display ABI; run existing QEMU display cycles; establish phone scanout/pixel evidence independently.

### Development findings {#display-findings}

- 172949Z长窗口已自动回Android，回收6710条/13949575字节/dropped0；600秒183进程883线程、1000秒209进程1092线程、1800秒189进程655线程均完整。SpringBoard27在1005秒进入原SBDashBoardSetupViewController欢迎文字动画，最终进入UIApplication事件循环，已越过原BKS签到等待；用户两次报告你好欢迎页且持续超过60秒。2698帧、13张RGB采样framebuffer差异0，实际查看低分辨率样本为深灰欢迎背景和细小元素，不能独立读出欢迎文字；无图标桌面。原watchdog165次签到/0失败，无记录panic/压力kill。Android/root/新boot ID/临时FDT清理成立；原完整failed/null保持。下一候选采用官方21H461 skip-setup及no-auto-dim临时Data偏好，已完成887记录内核、39项恢复QEMU和手机镜像。证据：artifacts/desktop-no-locationd-long/20261106T172309Z/interpretation.json。
- 北京时间2026-11-07约01:50，172949Z长窗口实机用户明确报告“目前开机了，显示的是苹果你好欢迎页面”。这是本机首次越过进度条进入原生首次设置欢迎UI的现场证据；当前采集仍运行，持续60秒及对应UFS/RGB待回收。D01仍未完成，欢迎页不等同含StatusBar/Dock的SpringBoard桌面；原failed/null完整checkpoint判据保持。后续重点由迁移阻塞转为原首次设置流程及桌面，取消常规画面询问。证据：artifacts/desktop-no-locationd-long/20261106T172309Z/native-hello-observation.json。
- The handset ADT omitted the resource-free direct arm-io display-subsystem and chosen display-scale enumeration policy already required by the same original userland in QEMU. The new generator adds the inherited framebuffer declaration and one logical pixel per physical pixel; strict normalization rejects extra MMIO/IRQ and preserves all qualified hardware bytes. Nine local host guards, staging QEMU and240s unchanged-kernel phone155924Z passed with full restoration and Android cleanup. Display clients/frames remain0 and original SpringBoard waits for both cfprefsd roles; backboardd is not observed. The360s comparison161209Z recovered matching-nonce CRC-verified globals with3 display clients and backboardd startup, still0 submissions/frames; original watchdogd critical exit panic rejects the full checkpoint. Android return520.653s, full framebuffer restore and reboot/root/transient cleanup passed. No desktop claim.
- QEMU display state and firmware GOP/pixel diagnostics cannot establish a handset XNU frame or SpringBoard desktop. The migrated recipe builds 358 original ABI slots plus the offline keystore. A pinned XNU allocation macro omits trailing kt\_zshared: allow that warning category with -Werror retained, matching the existing UFS recipe.

### Completion criteria {#display-completion}

- Visible native handset XNU frame, correct format/stride/lifetime, refresh and brightness recovery; desktop milestone additionally requires real system UI.

### Current limits {#display-limits}

- No handset desktop/display-presentation qualification; full panel timing/backlight/power hooks remain open.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#display-next_action}

- Current8192/704MiB native logs have complete720s snapshots and late RGB loading-bar samples,with one framebuffer sample mismatch. Qualify the standard console-to-graphics handoff before the first accepted frame;retain UFS logs and require physical desktop evidence.

### Evidence {#display-evidence}

- `source`: [Four submitted RGB thumbnails still show loading bar;one sampled framebuffer differs46 pixels. CPU-ledger display-submit work dominates sampled services;physical desktop absent. Standard console handoff candidate pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-late-frame.json)
- `source`: [Board display development adapter.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/package/drivers/RaphaelDesktopDisplay.cpp)
- `source`: [Audited ABI recipe using assembled package.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/scripts/build-raphael-desktop-display.py)
- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)
- `source`: [Explicit software key wrapping candidate covers12 unsupported AKS selector10 requests; actual generic C++ and board identity callback host checks pass. Handset effect pending; no hardware protection or desktop claim.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-aks-wrap.json)

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Observed qpnp\_pon/gpio-keys and Goodix GT9889 binding; sensor bus, pins/IRQ, protocol, firmware, touch IDs and coordinate transform need device-specific validation.

### Configuration {#input-configuration}

- Firmware PMIC key diagnostics are separate from an XNU HID/Goodix driver; no other-board touch component selected.

### Procedure {#input-procedure}

- Inventory pinned Xiaomi Goodix driver and current-device binding; measure a read-only transaction, then design bounded IRQ/event/coordinate handling.

### Development findings {#input-findings}

- Firmware keys do not demonstrate native OS touch or reliable desktop interaction.
- 2026-11-07: original Hello UI and native lock screen observed; swiping has no effect because no native Goodix/HID provider is integrated. Independent Normandy packet decoding and read/ACK core pass host ASan/UBSan fixtures; native bus, HID delivery and physical interaction remain pending.

### Completion criteria {#input-completion}

- Native HID events with stable contact IDs and correct1080x2340 coordinates; press/move/release and key recovery visible in system UI.

### Current limits {#input-limits}

- No native handset touch/HID implementation or interaction proof.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#input-next_action}

- Pin the matching Goodix protocol/firmware and board interrupt/pin inputs before implementing a native input provider.

### Evidence {#input-evidence}

- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- SM8150 GPU/GMU resources, exact firmware, power sequencing, SMMU streams, command/fence protocol and selected Darwin frontend ABI.

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO=n. Upstream Adreno740/SM8550 parameters are not selected or copied to raphael.

### Procedure {#gpu-procedure}

- Inspect this handset and pinned Xiaomi GPU/GMU sources; establish firmware and memory ownership before any submission.

### Development findings {#gpu-findings}

- No transferable A740 qualification exists for this SM8150 target; QEMU framebuffer rendering is not GPU proof.

### Completion criteria {#gpu-completion}

- Validated power/firmware start, bounded command submission/fences and native presentation with recovery.

### Current limits {#gpu-limits}

- No handset GPU/Metal acceleration; exact firmware/power/IOMMU contract remains pending.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#gpu-next_action}

- Inventory the actual GPU/GMU revisions and firmware hashes, then define an owned-memory submission experiment.

### Evidence {#gpu-evidence}

- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Current-device Wi-Fi/BT controller identity, bus, firmware, IRQ/DMA and supported Darwin network interface ABI.

### Configuration {#network-configuration}

- No wireless component is selected in board.toml; upstream Ath12k support is not a target-device compatibility claim.

### Procedure {#network-procedure}

- Collect pinned primary board connectivity bindings and firmware identity; define transport/IRQ/DMA operations before choosing a component.

### Development findings {#network-findings}

- Android connectivity does not demonstrate an XNU network stack or target transport.

### Completion criteria {#network-completion}

- Native link establishment, packet transmit/receive, reconnect and recovery with measured DMA bounds.

### Current limits {#network-limits}

- No native phone Wi-Fi/BT implementation or packet evidence.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#network-next_action}

- Identify target bus/controller/firmware and map the OS network interface before implementing transport.

### Evidence {#network-evidence}

- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Target ADSP/codec, clocks, firmware services, regulators and playback/capture routes from handset and pinned source.

### Configuration {#audio-configuration}

- No audio component or native audio route is selected.

### Procedure {#audio-procedure}

- Inventory codec/DSP topology and firmware ownership; define clock/service and PCM-buffer contracts.

### Development findings {#audio-findings}

- No current native playback/capture evidence; firmware presence does not provide the required OS service ABI.

### Completion criteria {#audio-completion}

- Native playback and recording with correct routing/clocking, bounded DMA and power/recovery transitions.

### Current limits {#audio-limits}

- No native audio implementation; codec/service/route contracts remain pending.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#audio-next_action}

- Record the exact DSP/codec topology and required IPC/services before audio driver work.

### Evidence {#audio-evidence}

- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Observed watchdog register/clock contract and inherited firmware power state; regulators, battery units, display/GPU/DSP clocks and suspend ownership remain separate inputs.

### Configuration {#power-configuration}

- Hardware watchdog20s; explicit version1 pet budget60000ms with physical40000ms observer is locally qualified. Version2 selects180000ms pet budget/120000ms observer; handset20261101T175421Z qualified120097.983ms and235 pets; minimum pet interval500ms. Version3 is a pending240s physical observer/300s pet-budget candidate; hardware20s remains fixed. Original100 polls measured13.1421009896s.

### Procedure {#power-procedure}

- Use exact readback/restore checks and physical counter telemetry; reject mismatched watchdog values before XNU. Keep terminal handback bounded.

### Development findings {#power-findings}

- 2026-11-07: the explicit hardware-return profile preserves the armed 20-second watchdog and waits for hardware reset after log capture. Recovered long-window handset runs retain original watchdogd, UFS logs and Android return evidence; the full FDT checkpoint remains failed/null and is not replaced by hardware-return success.
- Explicit watchdog-method-checkpoint diagnostic preserves original method/hardware checks and360s/420s v4 bounds, but stops after the first completed original daemon method and at least10 polls. Default builds do not select it. Full887-record build162658Z and QEMU39 gates passed; phone163215Z fully passed first selector0 result0,3 method calls,1 checkin,no failure/exception,231300.639ms/437pets. Android return452.986s/full restore and cleanup passed. This early return is not full360s observer qualification. Next entry checkpoint164851Z had no Android/native return through665.674s; xnu\_executed=null, physical recovery pending, unchanged rerun prohibited. Its marker2 initially-zero client status cannot prove completed return. Marker3 sets NotReady before entry and publishes actual parent return afterward; full887-record165046Z kernel/prelink/payload prepared, no handset boot.
- V33/223537Z returned matching native records and complete Android cleanup;3 opens/2 closes but no externalMethod entry. Corrected v32/v33 original-executable symbolication resolves BRK0x10000b160 and callers0x100009ef8/0x10000895c, not selector0 failure. The daemon first requires IOService with IOPropertyMatch IOPMUPrimary numeric1. Candidate exposes that diagnostic registry handle on the bounded watchdog service and verifies the actual original property-matching path; inherited setProperties remains unsupported, no PMU hardware or metadata persistence acknowledged.20s hardware and360s/420s bounds unchanged. Full887-record build and real original-property-match QEMU passed. Phone225501Z accepted temporary boot but USB return absent through664.258s; native execution unknown. User confirmed black screen and forced reboot; independent Android/root/new-boot-ID/no-transient-FDT recovery check passed on20261102T004239Z. Do not rerun that image. V35 keeps all hardware/method checks, selecting the already supported v2 physical120s observer/180s absolute pet contract in a new ADT and1200poll kernel limit. The first frozen3600poll candidate was rejected by the unchanged handset build budget gate before any boot; client admission permits only exact v2 or v4 contracts. Same-run deadline and return evidence remain required.
- Original watchdogd first exception in phone211750Z resolves to missing IOWatchdog service. v30 was rejected before handset execution by QEMU duplicate metaclass panic. New candidate inherits the supplied248-byte/171-slot abstract class with complete compiled-slot audit and late registration; original Apple private initialization/hardware callbacks are excluded. Root/type1/exclusive-owner client uses the existing bounded hardware pet backend;20s missed-checkin and420s absolute limit remain. Full887-record build and QEMU39 gates passed, including real original-module load, subclass ancestry and service publication with hardware unavailable. Phone215950Z automatic Android return/cleanup passed but normal checkpoint rejected: original protobox explicitly denies iokit-open-service RaphaelDiagnosticWatchdog; service published/hardware armed but0 opens/checkins. V32/221554Z cleared that denial and reached3 opens/2 closes; the original pre-method primary-registry lookup fails,0 method entries/checkins, originalproc\_exit panic. Full Android cleanup passed. Next candidate adds first actual external-method argument/result telemetry only; request validation and watchdog behavior stay unchanged.
- The rootless QEMU DT-policy fixture has an explicit40s counter deadline before the original missing-root timeout; this is not handset120s coverage.
- Local run20261101T171229Z cleared the original AMFI PMGR dependency using the original ApplePMGRNub unsupported-AON branch, with no hardware PMGR claim; 40.104766s/77pets and full recovery passed. Same-window scalar DMA-copy run20261101T172012Z reached78syscalls/494388224 UFS bytes with zero failures. Hardware thresholds remain20s; explicit longer pet budgets require their own qualification.

### Completion criteria {#power-completion}

- Bounded diagnostic return remains reproducible; full power acceptance additionally requires measured battery units, regulator/clock state changes and suspend/resume.

### Current limits {#power-limits}

- Only diagnostic watchdog/return is implemented; no general PMGR, battery, sleep/wake or peripheral power qualification.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#power-next_action}

- Continue original dyld/PID1 after the qualified120s physical observation/180s pet budget, and inventory actual board power interfaces separately.

### Evidence {#power-evidence}

- `source`: [Watchdog readback and restoration.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/package/firmware/RaphaelPkg/Drivers/DiagnosticReturnDxe/NativeWatchdog.c)
- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`, `RamBlock`, `AppleKeyStoreState`.

### Hardware and dependencies {#packaging-inputs}

- XNU d8b80295118ef25ac3a784134bcf95cd8e88109f; selected iPadOS17.7.11/21H461 profile; original kernelcache, original trust caches, storage/display ABI audit and owner-signed read-only policy.

### Configuration {#packaging-configuration}

- Ordered arch/SoC/selected OS bootstrap/device patches; wrapper appends explicit storage/diagnostic series. Package is linked as kits/raphael. RamBlock belongs to explicit QEMU or handset ephemeral Data candidates; AppleKeyStoreState remains QEMU-only.

### Procedure {#packaging-procedure}

- Run python3 scripts/check-packaging.py, then scripts/package.sh --no-deps --check --os 17 with an isolated --out. The fixed upstream launcher invokes release: deps, preflight, patches, build, pack, verify; --check stops before build. Diagnostic handset execution still follows the separate handoff gate chain.

### Development findings {#packaging-findings}

- Handset182935Z original initproc\_spawned=1 and original launchd boot tasks establish main; critical child tzinit exited30 on readonly var and triggered original proc\_exit panic. Full experiment rejected; Android ordinary reboot/root/cleanup passed. See evidence/native-launchd-main.json.
- The package launcher is copied unchanged from UniXNU c96b29975645b711dc06bc435c3ad27321ce817c. Only ipados-17.7.11-21H461 is configured; default and OS17 checks resolve 62 patches. A separate local runtime leaves the frozen handset backend unchanged. Manual macOS workflows check the layout or gate full builds on complete recipes; no remote run or full package build is claimed.
- Original launchd exec and22 syscalls are observed locally; dyld completion and launchd main are not. Ephemeral offline keystore/scratch Data do not establish secure or persistent phone services. Explicit --offline-keystore may now accompany the handset diagnostic scratch-Data/display profile, using its owned display opt-in rather than an implicit handset boot argument. The pinned generic state component and selector semantics remain unchanged; host boundary, full887-record build and rootless QEMU39 checks pass. Phone032503Z fully passes native checkpoint, automatic Android return and cleanup: state service stage2/opens2/calls4; original MKB\_INIT completes without the fatal recovery request. UFS log79 records/48962 bytes/zero drops persists independently. Display clients/frames remain0; no desktop.

### Completion criteria {#packaging-completion}

- Reproducible source-pinned kernel/package/firmware/payload and temporary image; original services and desktop require additional device evidence.

### Current limits {#packaging-limits}

- No standalone production firmware/payload recipe; private Apple inputs and workspace orchestration remain required. Original trust cache is not a full Apple authentication chain.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#packaging-next_action}

- Translate the existing diagnostic ownership, recovery, storage ABI and owner-policy gates into qualified firmware/payload/bootimg recipes; pin a publishable SoC source and official firmware input metadata, then run full release on a clean checkout. Keep 26/27 unqualified until their ABI and defconfigs are implemented.

### Evidence {#packaging-evidence}

- `source`: [Package ownership, static recipes and firmware startup contracts.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/package/README.md)
- `source`: [Ordered board patch selection.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/patches/xnu/series)
- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)
- `source`: [Unmodified upstream templates/package.sh; all board selection is in TOML.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/scripts/package.sh)
- `source`: [Sanitized local adoption checks, explicit incomplete release recipe and no handset claim.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/packaging-20261102.json)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Nonce-bound returned FDT, native checkpoints/PC and syscalls, exact frozen image IDs, bounded timer/watchdog and Android cleanup records.

### Configuration {#diagnostics-configuration}

- Only temporary fastboot boot, no flash/erase or partition edits. QEMU uses emulator resources and is a separate gate. runtime-only results do not assert a new full boot-partition hash comparison.

### Procedure {#diagnostics-procedure}

- Check source/config/ABI and gates; run one changed variable; decode matching returned records; verify Android/root/cleanup. Never rerun an unreadable unchanged image.

### Development findings {#diagnostics-findings}

- 180944Z官方skip-setup/no-auto-dim候选唯一临时启动已接受；仅更改独立临时Data种子中的官方21H461首次设置/保持亮屏配置，保留1536MiB/32MiB日志/2Hz及1800/1860秒合同、原watchdogd和现有服务策略。887记录内核、39项恢复QEMU及手机镜像已通过。自动回收进行中，不再常规询问画面；原欢迎UI已实机确认，主屏幕仍待验。候选：artifacts/desktop-skip-setup/20261106T175720Z。
- 同无定位服务配置长窗口候选构建通过：只将已有720/780秒合同改为1800/1860秒及既有600/1000/1800进程采样，原seed/服务/1536MiB/32MiB日志/2Hz显示与20秒硬件阈值保持。887记录内核、预链接/载荷、39项恢复QEMU及临时镜像通过；等待原PNG启动快照编码及迁移是否继续。无新桌面证据。候选：artifacts/desktop-no-locationd-long/20261106T172309Z。
- 170225Z实机自动回Android，2717条/5552176字节/dropped0，720秒完整199进程1040线程；locationd/CommCenter不在完整快照，无记录watchdog panic/压力kill。迁移child248最终线程不再有CLInternalPerformMigration，thread2258采样在原SplashBoard启动快照PNG编码（ImageIO/libz deflate），thread2245等定时信号量；单样本不能证明持续进展或死锁。SB仍等原BKS签到，851帧/五张RGB采样framebuffer差异0，末张已打开仍进度条，无桌面；原完整failed/null保留。下一轮保持服务/内存/显示，仅使用已有1800/1860秒匹配合同及600/1000/1800秒进程采样，判别冷启动快照生成与持续等待；旧30分钟轮次仍有FairPlay阻塞，不能代替当前配置。用户要求取消常规画面询问，继续自动回收。证据：artifacts/desktop-no-locationd/20261106T165808Z/interpretation.json。
- Next first-desktop profile adds onlycom.apple.locationd to disabled-job preference following actual CoreLocation migration/UI-service wait.Originalwatchdogd,priorfairplay/adid configuration,other seed/OS and720/780s contract retained.Full887-record kernel,prelink/payload,recoveryQEMU39 andhandset image pass.No synthetic service replies orbaseband claim.Actual watchdog/service progress anddesktop pending.
- NoCommCenter handset163425Z:2605records/5277844bytes/dropped0,complete720s197processes973threads.NoCommCenter in complete snapshot,no originalwatchdog panic/pressure kill.MIG1203 absent;BackBoard/LS mainCFRunLoop.SB stillBKS;child263 migration waitsCoreLocation,location background threads waitActivityKit/SpringBoard,BLS andIDS;causal startup cycle unproven.977frames/fiveRGB samples differences0,last viewed loading bar,no desktop.Originalfailed/null preserved.Next onlylocationd excluded via ephemeral originallaunchd preference,originalmigration error paths/watchdogd retained.
- Next first-desktop profile adds onlycom.apple.CommCenter to disabled-job preference following actual CommCenter180s watchdog panic.Originalwatchdogd,priorfairplay/adid configuration,other seed/OS and720/780s contract retained.Full887-record kernel,prelink/payload,recoveryQEMU39 andhandset image pass.No synthetic service replies orbaseband claim.Actual watchdog/service progress anddesktop pending.
- Service-profile handset155932Z:2387records/4712675bytes/dropped0;complete720s named service sections,but originalwatchdogd CommCenter180s panic interrupts ALLPROC\_0171\_000.Whole snapshot remains incomplete;170 closed processes840threads recovered,original logs unchanged.No fairplay/AES starts,priorMIG1203 absent,locationd mainCFRunLoop.SB stillBKS;CFPrefs/migration waits persist.871frames/fiveRGB samples differences0,last viewed loading bar,no desktop.Clean hardware-return predicate verified;no redundant Android reboot,cleanup new-boot fieldnull.Originalfailed/null preserved.Next onlyCommCenter disabled,originalwatchdogd retained.
- First-desktop ephemeral launchd disabled.plist profile forfairplayd.A2/adid builds; original seed entries/payload retained,one root0644 file appended.Original OS/SystemOS,AES special-key rejection and other services unchanged.No synthetic service replies.Full887-record kernel,prelink/payload,recoveryQEMU39 andhandset image pass.1536MiB/32MiB/720s observer780s pet/hardware return.Override consumption,migration anddesktop await handset.
- AES handset153706Z:1459records/3261754bytes/dropped0,complete360s154processes.All14 original fairplay requests use specialAES selector2201,128bits,32bytes,presentIV,encrypt0; SoftwareAES returnsUnsupported0xe00002c7 before rawCBC. No key material/substitute keys. MIG1203 remains queued atlaunchd.222frames/two framebuffer samples differences0,last viewed loading bar,no desktop.Originalfailed/null retained.Next ephemeral original launchd disabled-job preference for first desktop; specialAES remains unsupported.
- Scoped SoftwareAES fairplay entry/eight original returns observer builds. Removing instrumentation restores original source byte-identically; original returns/callbacks and original driver retained.No key material logged.Full887-record kernel,prelink/payload,recoveryQEMU39 andhandset image pass.1536MiB/32MiB/360s observer420s pet/hardware return.Original AES error anddesktop await handset.
- OriginalFairPlay handset063216Z:1464records/3255897bytes/dropped0,complete360s151processes619threads.All16 original driver matches/iterator/open succeed; daemon16 normal exits follow line233 AES-helper errors.Static original helper converts any nonzero IOAES vtable0x550 return toEINVAL\(-22\); rawAES result/arguments unknown.MIG1203 still queues atlaunchd.261frames,two RGB/framebuffer samples differences0,last viewed loading bar.No recorded panic/pressure kill.Originalfailed/null retained,no desktop.Next scoped original AES result logging,no key material.
- Explicit original21H461 FairPlayIOKit integration responds to observed null-iterator daemon lookup. Actual prelink preserves original executable bytes and26 symbolic addends.155 frozen branch-skipped inline words retain original bytes; actual inventory rejects fallthrough/direct-incoming mutations.Indirect control flow unproven;360/420s handset candidate building,no runtime or desktop claim.
- IOKit handset060806Z:2531records/5112724bytes/dropped0;complete720s195processes934threads.Originalfairplay51queries requestcom\_apple\_driver\_FairPlayIOKit,all return no iterator then normalstatus0exit;driver absent from selected prelink. Concrete startup dependency gap confirmed.921frames/five framebuffer samples differences0,last viewed loading bar.No recorded panic/pressure kill.Originalfailed/null retained,no desktop.Next original21H461 driver with360/420s diagnostic contract.
- Scoped original fairplay IOKit matching/iterator/open result observer implemented; existing original function statements restored byte-identically when diagnostics removed, call counts and returns unchanged.Full887-record kernel,recoveryQEMU39,handset image pass.Original daemon exit cause and desktop await handset.
- IPC handset053927Z:2428records/4825634bytes/dropped0,complete720s191processes.229IPC samples match mach\_msg2 PC;locationd MIG1203 destination owned bylaunchd1,queue4.Originalfairplayd.A2 exits51times withstatus0 andno reason;otherMIG1203clients also waitlaunchd.No fairplay process at final941frames/fiveRGB loading-bar samples/framebuffer differences0.Originalfailed/null retained,no desktop.Original daemon exit cause awaits IOKit lookup/iteration/open evidence.
- 32MiB handset045854Z automatically returned;6290records/12905853bytes/dropped0,complete1800093ms snapshot. 600/1000/1800s190/211/212processes880/763/769threads,zero truncation. OriginalBackBoard/LS/CommCenter survive; SpringBoard waitsBKS,BackBoard waitsDataMigration,migration waitsCoreLocation,locationd remainsMIG1203. No fairplay in three snapshots; runtime destination unknown.2975frames/13RGB loading-bar samples/framebuffer differences0. No recorded panic or pressure kill.Originalfailed/null retained,no desktop.Next720sIPC-peer observation.
- 1536MiB handset041456Z automatically returned;4096records/8622633bytes/dropped0,1137.068s prefix then append allocation exhausted.600/1000s188processes867threads and211processes772threads complete;matched-name replacement instances136-&gt;4,originalBackBoard57/LS98/CommCenter83 retained.SpringBoard waitsBKS checkin;BackBoard waitsDataMigration;current migration plugin waitsCoreLocation.1585frames/eightRGB loading-bar samples/framebuffer differences0.Final process/panic state unknown after capacity.Original failed/null retained,no desktop.Next32MiB log with same1536MiB/services.
- 095332Z ledger-reference correction handset:835records/444209bytes/no drops,all five LS captures and720079ms final snapshot completed.Third-capture interruption absent this run.2774frames/no display transport errors,watchdog58checkins/no failures,UFS errors0,no recorded pressure kill/panic.LS advances through plist/plugin/signature scanning;final MCM query,SpringBoard still waits for seeding.Android boot\_completed/root/new boot ID/transient cleanup confirmed.Original failed/null retained;onsite progress bar,no verified desktop.Next single variable1800/1860s cold scan window.
- 092115Z pmap try-lock handset:321 records/100972 bytes/no drops,360922ms,two LS samples,third capture lsd98/thread599 lacks return,last438 frames/UFS failures0/no final snapshot.Onsite black screen.Independent log salvaged read-only during Android system\_server ActivityStarter NPE/RescueParty recovery;one normal ADB reboot eventually confirmed boot\_completed/root/new boot ID/transient cleanup.Causal relation of Android crash to native run unknown.Original failed/null remains,no desktop.Reference-balance correction now building.
- Confirmed diagnostic lifetime defect in pinned compiled ARM pmap APIs:pmap\_reference only increments pmap ref\_count,but pmap\_destroy unconditionally ledger\_dereference even on nonfinal pmap release.Capture now retains pmap ledger under target task lock before pmap\_reference.Actual native wrappers reproduce old ledger-reference drain;corrected acquisition balances both counts across2000 captures,including busy/null-pmap/null-ledger cases under ASan/UBSan.Handset effect and desktop not yet verified.704MiB/720/780s and original service policy unchanged.
- 085206Z task try-lock handset result:329 records/101912 bytes/no drops,361206ms,two complete LS samples.Third lsd98 thread601 capture again lacks return;task-mutex root cause unproven.Last638 frames,UFS failures0,no final snapshot.Onsite progress bar,no desktop.Android/root/new boot ID/transient cleanup confirmed;original failed/null preserved.Next changes only diagnostic pmap lookup from spinning pmap\_find\_phys to original pmap\_try\_lock+pmap\_vtophys,holding shared lock through physical read and explicitly marking busy.704MiB and720/780s unchanged;handset pending.
- 081841Z phase tracing recovered324 records/97865 bytes/zero drops at361s.Third sample completed four lsd98 threads,but thread781 capture entry had no return;internal blocking versus exception unknown.Two full LS samples,no final snapshot.Onsite startup text then black.Android/root/new boot ID/transient cleanup confirmed;original failed/null preserved,no desktop.Next changes only target-task acquisition to original task\_lock\_try;busy task explicitly skips user unwind.704MiB and720/780s unchanged.Host actual branch contention/refcount/null-pmap tests pass ASan/UBSan;handset pending.
- 072851Z LS-progress run recovered297 records/93412 bytes/zero drops,only361s log and two samples;lsd98 is in original system-content scan at the second sample.Last poll2841/457 frames,UFS failures0,no final snapshot or recorded panic/pressure kill.Log stops near third sampling boundary;interrupted operation unknown.Full1800s execution and LS deadlock not proven.Android/root/new boot ID/transient cleanup confirmed,original failed/null preserved,no desktop.Next adds normal-context sampling phase markers with existing720/780s contract.
- Explicit v6 cold-start contract adds1800s observer/1860s absolute pet while retaining20s hardware threshold,old contracts and704MiB grant. Only this selected root\_limit18000 samples one lsd process/eight referenced threads every120 physical seconds,up to16 independent named UFS sections,without consuming final eight slots.Actual C interval/lifetime/sample-bound tests and watchdog boundary/rejection cases pass ASan/UBSan;old snapshot decode identical,new progress roundtrip passes. Kernel/prelink/payload build,39 recovery-QEMU checks and handset image structure inspection passed for artifacts/desktop-ls-scan-window/20261104T182635Z. Contract v6 confirms1800000/1860000ms and704MiB. User requested stop after build;handset\_boot\_attempted=false,desktop\_verified=false;no new handset experiment.
- 180247Z MCM receiver sampling:727 independent UFS records,360463 bytes,dropped0,complete720s snapshot,2237 frames and55 watchdog checkins without transfer or heartbeat failure,no pressure kill/panic recorded.Both MCM receivers captured;one CFRunLoop,other actively creates metadata after SetDataProtection.lsd98 progressed beyond sync signing reply into original plugin registration.SpringBoard still waits for seeding.Android/root/transient cleanup verified;full return failed/null,no desktop.Next samples LS progress every120s during one explicit1800s cold boot.
- 173412Z704MiB/720s independent UFS recovery:727 records,358407 bytes,dropped0,complete snapshot and RETURNING;2299 retired frames,0 transfer errors,55 watchdog checkins,0 failures,no recorded pressure kill or panic.SpringBoard still waits for LS seeding;lsd99 synchronously waits for MCM code-signing update.Two containermanager processes64/92 omitted by eight-slot priorities.Next prioritizes MCM receivers with original memory,budgets and service behavior.Android/root/transient cleanup verified;full return remains failed/null,no desktop.
- 092714Z:720101.807ms observer completed in independent UFS log;731 records/no loss,2107 frames/zero transfer errors,58 watchdog checkins/no failure. Original full checkpoint failed; manual Android recovery; onsite loading bar then black, no desktop. Renderer continued and sampled ledger below limit. SpringBoard waits for LS database; lsd synchronously awaits IconServices cache invalidation; receiver iconservicesagen112 omitted by prior sampler. Next candidate prioritizes receiver without service-policy changes.
- 085854Z zero-write candidate skipped225280 bytes, resident142708736; one valid nonblack frame and18 watchdog checkins, no recorded service exits, onsite progress bar then black. Renderer kernel return identifies private thread CPU ledger blocking; duration unknown. Explicit v5 extends observer360s-&gt;720s and absolute pet420s-&gt;780s with original20s hardware threshold. Old/default contracts retained; spare128-word thread tail samples existing CPU ledger, without policy changes. Host exact-contract/physical-boundary tests pass; device pending.
- 080848Z independent UFS logs captured451 validated/submitted/retired nonblank compositor frames, zero transfer errors and22 watchdog checkins without recorded service exits; onsite loading bar then black, no desktop. Small-read median4.99-&gt;6.97MiB/s after redundant SMMU scan removal. SpringBoard waits for LS database; original libmis calls online-auth-agent148, plus container service wait. Followup samples these receivers and existing sparse Data resident counters, with original service policy retained.
- 074823Z manual recovery returned363 valid continuous records/298301 bytes, zero drops. Original watchdogd52 terminated BackBoard57 for ping send failure and516s without checkin. Replacement106 reached WindowServer/PUIProgressWindow; lsd registering bundles. Frames0. Next single behavior change removes redundant read-time SMMU full scan under existing exclusive single-CPU ownership; admission, write gates and authentication retained; host checks pass, handset effect pending.
- Phone072550Z full recovery timed out, but manual Android recovery returned375 independent UFS records/305557 bytes with zero drops and13 complete snapshot sections. BackBoard57/120 exited with status9, OS\_REASON\_WATCHDOG20/code1/flags5 approximately59s apart; current134 entered WindowServer and waits for original migration while SpringBoard27 waits for LaunchServices. Clients6/kicks2/frames0: no desktop. A read-only followup reports original reason descriptions and syscall sender and prioritizes the actual com.apple.datami, lsd and watchdogd process names. Two actual-selector ASan/UBSan cases and reason formatting pass; its new full build and handset run are pending. Original service policy and bounds are unchanged.
- Phone045614Z has backboardd PID109 after original PID57, but earlier PID-selected samples exhaust the eight slots before109. Source now retains the eight-slot ABI and replaces lower-priority samples for late display services, clears evicted process-slot links and old thread tails, and reports committed original exit status/reason plus periodic VM counters. Three actual-selection ASan/UBSan replays, three exit formatter cases, existing8 capture/14 rejection/4 decoder regressions and final887-record kernel with zero undefined symbols pass. This followup is host-only, with no new boot image or handset execution; the actual BackBoard exit cause and black screen are unresolved. User requested stop after local repair.
- 2026-11-04 service-wait comparison redecodes both frozen returned snapshots with identical old/new results. SpringBoard waits for CFPrefs while a keybagd thread is already inside CFPrefsDaemon source-message handling;41 proxies have no thread samples, so root cause remains unknown. Explicit service-spawn-waits adds up to64 one-thread proxy snapshots at the unchanged first-method marker1 stop, keeping the named-service ABI. Host8 ASan/UBSan cases,14 decoder rejections and4 compatibility cases,887-record build/zero undefined symbols, prelink/payload,39 rootless-QEMU checks and image review passed. QEMU has zero proxy processes. Handset180921Z accepted the sole temporary boot after live preflight, but had no Android/native return within665.449s: passed=false,xnu\_executed=null. Independent manual recovery182112Z verified Android/root/new boot/no transient FDT; failed report preserved. Menu timeout0/default exit verified from actual FAT/frozen source and same-source QEMU, requiring no key, but no handset menu-return telemetry. No same-image retry or desktop proof.
- 2026-11-04 first-method-plus-5s candidate adds a separate physical-counter record and marker4; the frozen first-method patch is restored byte-for-byte. Hardware20s, observer360s, absolute pet420s and original method guards stay unchanged. Actual C ASan/UBSan, decoder rejection cases, full887-record build with zero undefined symbols, prelink/payload checks and39 recovery-QEMU checks pass. The selected display source matches the frozen successful baseline; the live status-recording fix is preserved. Handset165957Z accepted one temporary marker4 boot after live Android/root/FDT/extent preflight and onsite recovery confirmation, but no Android/native return arrived within664.924s. passed=false and XNU execution remains unknown; the physical5s window is not qualified. Independent manual recovery171923Z passed Android/root/new-boot/FDT cleanup without matching native telemetry; the failed experiment is preserved and the same image must not be retried. Frozen163215Z contains68 processes/41 xpcproxy, not four total processes; original backboardd plist has RunAtLoad/KeepAlive and no session constraint. Comparison161209Z console contains both cfprefsd and backboardd; startup-time root cause remains unknown.
- Runtime-only late-return collection can resume one already accepted temporary boot after USB absence, preserving the failed source report and checking the returned nonce before cleanup. It never calls fastboot boot and does not claim USB observation time as Android boot duration. Host control-flow checks cover no-reboot on nonce mismatch and no-image-boot on resume.
- Explicit service-observer candidate adds bounded original pid1..255 names and8 selected services/8 referenced threads each at the unchanged240s deadline. Original proc\_lock/uthread list and preemption exclusion preserve sampling lifetime; no service behavior, memory grant or keystore policy changes. v4 full887-record build and200137Z QEMU39 checks passed, including actual original kernel-task thread saved-stack capture in the rootless fixture. Phone200315Z automatically returned and cleaned up, but rejected checkpoint: ordinary EL0 BRK1 was intercepted before the service deadline. Remove only the lower-EL diagnostic hook so original XNU handles user BRKs; retain EL1 diagnostic/panic bridge and strict checkpoint acceptance. Phone202022Z fixed EL0 routing and fully passed normal checkpoint, read-only services and cleanup: SpringBoard27 waits at ipc\_mqueue\_receive\_continue; backboardd absent,display clients/frames0. Phone204217Z fully passed resident-only user-stack capture, UUID-matched cache symbolication and Android cleanup: SpringBoard waits for original CFPrefs system/user cfprefsd reply; no cfprefsd/backboardd or display frames. Phone210023Z with360s observer proved originalcfprefsd90/93 andbackboardd57 startup in restored console; SpringBoard repeatedly crashes and criticalwatchdogd95 exits signal5, causing originalproc\_exit panic. Normal checkpoint rejected, Android cleanup passed; no frames. V29 adds first-exception records for four key services, retains original handling and360s/420s bounds; host actualC ASan/UBSan and final original-triage branch checks pass. No further blind extension. Resident-only user-stack frames and actual cached task slide hold a pmap reference and reject all physical addresses outside admitted RAM; host7 ASan/UBSan guards and6 v2 decoder cases pass. Host decoder now reads original PID1-only initproc\_spawned and CRC-verified original msgbuf; old frozen reports remain unchanged. 182935Z is execution progress with rejected checkpoint, not a passed240s observer.
- Handset180628Z reached the compiled checkpoint but its active pmap graph exceeded128KiB after109 pages; experiment rejected and Android cleanup passed. Increase producer/serializer/receiver/decoder bound to512KiB and return FDT to4MiB; actual libfdt validates full1MiB delta plus512KiB pmap and all other maximum records; full table validation remains mandatory.
- Latest normal handset checkpoint163215Z completed the original watchdog method and one check-in, with display clients/frames0. Later170735Z required manual recovery. Latest165957Z also had no returned native telemetry; XNU execution stays unknown; independent manual recovery171923Z passed Android/root/new-boot/FDT cleanup. Historical APFS/SystemOS/PID1 progress and QEMU AMFI failures remain separate evidence.
- Phone034350Z observer-bound attempt did not establish Android return within665.169s; original full-checkpoint report remains failed with xnu\_executed=null. After user power recovery, independent UFS console yielded210 records/65721 bytes/zero drops through SERVICE SNAPSHOT DONE; RETURNING. Last tick2011 recorded5 display clients but0 frames. Detailed service stacks and the physical360s deadline were not returned; no desktop or normal checkpoint claim.
- Existing bounded service snapshots and display/watchdog counters now optionally serialize through the qualified UFS console from the original observer, before handback. The actual C serializer with ASan/UBSan roundtrips13 sections/126284 bytes from the original032503Z returned memory; existing service and exception decoders match exactly and a truncated section is not accepted. Full887-record kernel, rootless recovery QEMU39 checks and new image pass; phone040940Z timed out in full recovery, then manual Android recovery yielded322 valid UFS records and a complete13-section independent service snapshot. It covers360046.222ms with6 watchdog checkins and0 failures; display clients/validations/kicks/frames remain0. Full checkpoint and desktop remain unverified; no budget/service-policy change.

### Completion criteria {#diagnostics-completion}

- Image/source/firmware identified, matching native checkpoint returned, recovery verified and milestone evidence readable.

### Current limits {#diagnostics-limits}

- Public immutable logs/full source commit and remote CI remain missing. No desktop or reliable completion ETA.
- This source snapshot does not replace the exact source state of historical experiments. Raw logs and device inputs remain private; source summaries do not establish a formal public verification level.

### Next action {#diagnostics-next_action}

- Standard console handoff is observed and five sampled framebuffer images agree,but still show loading bar. Compare existing differential copy against398.639s cumulative copy elapsed time while retaining704MiB/8192/720s and original services. Preserve rejected full-checkpoint reports;require visible handset desktop.

### Evidence {#diagnostics-evidence}

- `source`: [Sanitized source-maintained progress and evidence limits; no public device-log assertion.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/porting-status-20261101.md)
- `source`: [Returned diagnostic ABI and bounded records.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/package/firmware/RaphaelPkg/Include/RaphaelDiagnostic.h)
- `source`: [Sanitized local watchdog exit observation and focused read-only followup; no desktop claim.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-service-watchdog.json)
- `source`: [Local handset30-minute log:14 LS samples complete;8MiB capacity exhausted during final snapshot. Complete persisted prefix shows SpringBoard waiting for LS,8912 retired frames and zero transport errors;onsite progress then black,no desktop. Original checkpoint failure retained.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-ls-ledger-long.json)
- `source`: [Local handset runtime VFS counters confirm1024 target vnodes and actual count reaches1024;namecache enabled,not observed full.720s LS and final snapshot complete;SpringBoard still waits for LS,no handset desktop.8192-vnode comparison pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-vfs-cache.json)
- `source`: [Local native8192 vnode setting confirmed,5620 actual vnodes and namecache5738/9011;720s complete snapshots still show SpringBoard waiting for LS scan.2724 retired frames,zero transport errors;onsite black,no desktop. Android recovery verified.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-vnode8192.json)
- `source`: [Explicit diagnostic-only nonblocking90x195 RGB sampling every120 physical seconds, with sampled inherited-framebuffer equality counters. No physical-panel or desktop assertion. Host actual helper sanitizer tests pass; handset pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/package/drivers/RaphaelFrameProbe.h)
- `source`: [Four late native RGB thumbnails show loading bar,one framebuffer sample differs46 pixels;writer unknown. Complete720s snapshots and Android recovery;no desktop. Source inspection identifies missing standard console-to-graphics handoff;next comparison pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-late-frame.json)
- `source`: [Standard console release observed,five loading-bar RGB samples with changing details all match sampled framebuffer. Last copy elapsed398.639s includes preemption;BackBoard submit thread419.649 CPU seconds. Full720s independent snapshots,zero logged transport/watchdog failures,Android recovery verified;no desktop. Differential copy comparison next.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-console-handoff.json)
- `source`: [Existing64-byte cached-shadow differential helper selected in isolated handset adapter,retaining standard console release and timing. Host887-record kernel,prelink/payload,39 recovery-QEMU checks and image pass. Handset130408Z completed720s independent snapshots:copy elapsed366.571s versus398.639s,BackBoard submit still400.070 CPU seconds;4267 retired frames and zero recorded transfer errors. Five loading-bar RGB samples match framebuffer;Android recovery verified,no desktop.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-frame-diff.json)
- `source`: [Explicit2Hz software presentation cadence uses original getRefreshAttributes at slot301 and original display-refresh property publisher. Inherited hardware mode unchanged;generated358-slot ABI ownership and publisher bytes checked.887-record kernel,prelink/payload,39 recovery-QEMU checks and handset image pass. Handset133438Z recovered complete720s snapshots:published1 but zero frames;SpringBoard EXC\_BREAKPOINT at original FBSDisplayMode validity check,32 occurrences. Android recovery verified;candidate regresses display initialization,no desktop.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-software-refresh.json)
- `source`: [From working differential-copy parent,original nominal display metadata preserved;original-workloop timer defers validated pending presentations to500ms minimum spacing.887-record kernel,prelink/payload,39 recovery-QEMU checks and handset image pass;handset141301Z recovered complete720s snapshots,9 retired frames,13 kicks,11 validations,no selected-service exception.Actual2Hz not verified.Source onlyPending rejects queued successors;next fixes head removal and continued scheduling.Final servicePID1..255 bound omits latePIDs;LS completion unknown.Android recovery verified,no desktop.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-copy-pace.json)
- `source`: [Original-mode paced submission now handles a validated pending head with successors using TAILQ semantics and rearms after completion.Actual source FIFO1..8 and malformed-link ASan/UBSan tests pass;887-record kernel,prelink/payload,39 recovery-QEMU checks and handset image pass.Handset145317Z complete720s independent snapshots show855 retired frames and sustained1.997Hz,zero transfer errors.Copy elapsed73.178s and BackBoard submit23.579 CPU seconds.Four loading-bar thumbnails match sampled framebuffer;SpringBoard now waits for BKSSystemShellService check-in.BackBoard8-thread capture truncated;receiver pending.Android recovery verified,onsite progress then black,no desktop.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-copy-queue.json)
- `source`: [SpringBoard original BKSSystemShellService check-in waits while BackBoard first8-thread sample is truncated.Add independent32-thread receiver snapshot,retaining original8-slot ABI and service policy.Actual C lifetime/capacity sanitizer tests,new decoder and old-record compatibility pass;Observed profiled141 is also prioritized because LS and migration both wait for MCProfileConnection checkIn;actual selection sanitizer passes.Full kernel,prelink/payload,39 recovery-QEMU checks and handset image pass.Handset153215Z captures all21 BackBoard threads with no truncation and profiled142.SpringBoard,BackBoard URL lookup and profiled await LS reseeding;LS still actively scans.BKS wait is not stationary.868 frames/zero errors,loading-bar RGB;Android recovery and cleanup verified.Final native screen unknown,no desktop.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-bks-receiver.json)
- `source`: [Complete BackBoard and profiled samples converge on active LaunchServices reseeding;several background threads sampled in original throttle\_lowpri\_io.All volumes already solidstate.Add exact original PE\_get\_default25/100/500ms to0/0/0ms startup-window comparison,retain periods/services/display.Host ADT reversibility and malformed-policy checks pass;Full kernel,prelink/payload,39 recovery-QEMU checks and handset image pass.Handset160537Z confirms windows0/0/0,sleep counts143/147/0;965 lossless log records,720s snapshots,868 frames and loading-bar RGB,no desktop.LS serves store replies;SpringBoard waits BKS and data migration waits profiled.Android/root/cleanup verified.Next collects all live processes and LS path samples.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-io-window.json)
- `source`: [All live-process snapshot via original proc\_iterate/NOWAITTRANS,no PID255 limit;512-thread bound per process and32-thread streaming with explicit totals/truncation/duration.Old selected8 ABI unchanged.LS saved path arguments use resident pages only and require matching syscall PC.Host actual C lifetime/path sanitizer and old decoder compatibility pass;full kernel,prelink,payload,39 recovery-QEMU checks and handset image pass.Handset pending,no desktop.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-all-services.json)
- `source`: [Handset independent UFS log:125 processes648 threads,no truncation,capture1.546s;917 frames remain progress bar. LS database waiter returned by605.709s;migration waits for install placeholder work. Confirmed configd gethostuuid waits for IOPlatformUUID and lockdownd waits for SCPreferences. Android/root/cleanup confirmed;original failed/null report retained,no desktop.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-all-services.json)
- `source`: [Confirmed configd waits for missing IOPlatformUUID. Supply stable private port-assigned UUIDv4 to existing original-first adapter;no Apple/hardware identity claim. Exact ADT delta and persistent identity checks pass;kernel behavioral sources unchanged;new log binding rebuilt,39 recovery QEMU and image passed.Handset171504Z confirms configd advances beyond gethostuuid into CFRunLoop and added configuration threads;lockdownd no longer sampled in PreferencesMonitor.LS continues active plist work at720s,no desktop.Android/root/cleanup verified.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-platform-uuid.json)
- `source`: [After confirmed UUID repair,LS still actively parses original bundle metadata at720s. Extend only existing observer/pet contract to1800/1860s,retain20s hardware threshold and current2Hz display. Exact ADT restoration confirms other properties unchanged.Full build and39 recovery QEMU passed.Handset1271 records/8 LS samples ended early:original watchdogd requests panic for missed media/audio/thermal checkins.BackBoard exit namespace1/code4 confirms VM page shortage Jetsam;Data wired buffers reach225MiB.No final snapshot or desktop.Android/root/cleanup verified.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-platform-long.json)
- `source`: [Implement pageable CPU-only Data buffers with matched original IOMallocPageableZero/IOFreePageable;retain wired pointer tables and scratch. Addresses observed BackBoard VM-page-shortage Jetsam and225MiB wired Data allocation. Existing4000-operation sparse differential and error-path ASan/UBSan,record/layout,full build,39 recovery QEMU and image pass.Handset183513Z:Data I/O failures0,wired last74764 versus parent127816 at different elapsed times;media/audio/thermal now checkin.BackBoard exit namespace1/code5 process-thrashing Jetsam;CommCenter misses checkins and original watchdogd panics. Eight RGB samples remain progress bar,no final allproc,1205 frames,no desktop.Android/root/cleanup verified.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-pageable-data.json)
- `source`: [Original watchdogd panics before1800s final snapshot. Add independently named allproc snapshots at600s and1000s;retain final snapshot,original services,pageable Data,704MiB and display. Actual C scheduling/reference pairing,0-513 threads,PID1024,ASan/UBSan and partial/old decoder compatibility pass.Full native build,prelink,payload,39 recovery QEMU checks and handset image passed;handset not attempted.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-early-processes.json)
- `source`: [Two early allproc captures complete with127/130 processes and573/624 threads,no truncation; BackBoard VM-page shortage and media watchdog panic remain. No desktop.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-early-processes.json)
- `source`: [Original locationd MIG1203 request statically matches fairplayd.A2 server24-byte handler;runtime receiver remains unknown.Add nonblocking IPC destination/special-reply-copyout identities in unused128-word thread fields and original fairplay/location exit reasons.Original OSFMK/BSD Werror objects and18 actual helper sanitizer/decoder cases,3 malformed rejections pass.No new handset or desktop claim.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-ipc-peer.json)
- `source`: [Sanitized local complete1800s UFS/frames/processes result; original full-checkpoint failed/null retained, no desktop.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-log32-complete.json)
- `source`: [Scoped original IOKit result trace host build; runtime dependency and desktop pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-fairplay-iokit-trace.json)
- `source`: [Original FairPlayIOKit integration and actual prelink/mutation checks; original executable bytes retained, runtime and desktop await handset.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-original-fairplay.json)
- `source`: [Original AES result/nonsecret-argument observation host build; actual failure phase and desktop pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-fairplay-aes-trace.json)
- `source`: [First-desktop ephemeral service configuration host build; original specialAES failure remains unsupported and actual handset desktop pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-desktop-services-profile.json)
- `source`: [Single additional CommCenter first-desktop exclusion host build; original watchdogd retained,actual desktop pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-no-commcenter-profile.json)
- `source`: [Single additional locationd first-desktop exclusion host build; original watchdogd retained,actual desktop pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-no-locationd-profile.json)
- `source`: [Same service configuration with existing1800/1860s observation; host complete,handset pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-no-locationd-long.json)
- `source`: [Official21H461 skip-setup/no-auto-dim seed,host complete; unique handset boot accepted,desktop pending.](https://github.com/Gsjsjzhznsz/UniXNU-raphael/blob/684cccb40278bb5add0999e909af88e7f2eb407c/evidence/native-skip-setup.json)

</div>
