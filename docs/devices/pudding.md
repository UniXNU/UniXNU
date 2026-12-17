# Xiaomi 17 \(pudding, qcom,canoe, SM8850\)

[daisukiKaffuChino/UniXNU-pudding](https://github.com/daisukiKaffuChino/UniXNU-pudding)

<div v-pre>

Xiaomi 17 \(pudding / SM8850, iPadOS 17.7.11 21H461\). Hardware-verified RAM-only boots through SpringBoard with Adreno 840v2 Metal/AGX acceleration, 120 Hz zero-copy DPU scanout + GPU fence sync, DSI0 Video Mode backlight, 8-core Oryon SMP + SCMI CPUFreq, Synaptics S3910P touch, PMK8850/TLMM buttons, RTC + BQ27z561 battery, and WCN7860 Wi-Fi with wifid live AP scanning.

Source record: [porting.toml](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/porting.toml), `6571dfc1220614027e09e4a82239955628343cc5`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `host-verified` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- SM8850 SoC inputs dual-verified from live Xiaomi 17 \(pudding\) DT/DTBO and SM8850 pandora cross-checks.
- iPadOS 17.7.11 \(21H461\) OS profile with prelinked crypto bootstrap and upgraded AppleKeyStoreState \(309cf585\) offline compatibility callbacks.

### Configuration {#configuration-configuration}

- board.toml selects ArmDTPlatform, ArmCpu, SoftwareAES, RamBlock, XnuPrelink, DarwinBoot, VerifiedRoot, GopFramebuffer and AppleKeyStoreState.
- configs/pudding\_defconfig enables CoreCrypto 14, pthread, ARM DT platform, ARMCPU, CONFIG\_XNU\_NATIVE\_AKS\_STATE=y, and links libAppleKeyStoreState.a + libPuddingAksCallbacks.a.
- .gitignore excludes generated local proprietary GPU microcode headers \(scripts/pudding\_adreno840\_\*\_fw.h\) while keeping all open-source board drivers tracked.

### Procedure {#configuration-procedure}

- Build offline AppleKeyStoreState callbacks via scripts/build-pudding-aks-callbacks.py and verify closed-boundary selector tests.
- Track all hardware milestones, candidate hashes and runner transcripts in docs/BRINGUP\_STATUS.md.

### Development findings {#configuration-findings}

- 2026-10-26: SoC feed sm8850 drafted \(UniXNU-sm8850-common local\). Board config written from p11u dtbo + pandora cross-checks.
- bootimg header v4 confirmed \(TWRP BoardConfig BOARD\_BOOT\_HEADER\_VERSION=4, pagesize 4096, boot partition 0x6000000\).
- 2026-11-30: board.toml kernel\_args includes sheng-aks=1, offline-key-events=1 and offline-keystore=0 matching drivers/PuddingAksCallbacks.cpp; all three values verified in payload readback.
- 2026-12-06/07: Combined offline AKS callbacks, tmpfs /private/var overlay, and lite disabled.plist achieved zero-crash iPadOS 17.7.11 Hello \(e572dbba\), full Batch 1+2 peripheral bring-up \(eec46e74\), and direct SpringBoard entry via pudding\_skip\_setup=1 \(a0ad1296\).
- 2026-12-08/11: Upgraded AppleKeyStoreState to 309cf585 with native\_aks\_device\_id\(\) in drivers/PuddingAksCallbacks.cpp \(accepting both aks=1 and sheng-aks=1\), added .gitignore guards for local proprietary GPU firmware headers, and verified Simplified Chinese \(zh-Hans-CN\) default locale through SpringBoard \(ebd231e6, 4e735228\).

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- feeds.toml commit remains REQUIRED\_SOC\_COMMIT until UniXNU-sm8850-common is published.
- RAM-only bring-up builds currently relink audited board objects over the frozen 21H461 baseline rather than a published clean-room release feed.

### Next action {#configuration-next_action}

- Publish UniXNU-sm8850-common and pin its commit in feeds.toml.

### Evidence {#configuration-evidence}

- `source`: [Offline AppleKeyStoreState \(309cf585\) board callbacks and native\_aks\_device\_id\(\) for 21H461 userland.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/drivers/PuddingAksCallbacks.cpp)
- `source`: [Upgraded upstream AppleKeyStoreState 309cf585 software keybag and wrap/unwrap implementation.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/vendor/AppleKeyStoreState/NativeKeyStoreEvents.cpp)
- `source`: [Builds libPuddingAksCallbacks.a for the assembled XNU tree.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/build-pudding-aks-callbacks.py)
- `source`: [Documents the 2026-12-06 through 2026-12-11 hardware milestones and SHA-256 verification ledger.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

## Firmware and boot {#firmware}

`host-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#firmware-inputs}

- Pudding UEFI DSC/FDF and Resources/Configs/pudding.toml; UniXNU board.toml expects a 3 MiB SILICIUM\_UEFI.fd and boot-image header v4.
- Proprietary stock Xiaomi 17 firmware blobs \(Adreno 840v2 gen80200\_\* and WCN7860 peach/\*\) are extracted locally from the user's device vendor image and never committed to this repository.

### Configuration {#firmware-configuration}

- board.toml \[firmware\] selects Platforms/Xiaomi/puddingPkg/pudding.dsc and Build/puddingPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd.
- pudding.toml sets FD base 0xC6900000, size 0x300000 and Android boot-image header v4 with 4096-byte pages.
- proprietary-files.txt records verified sizes and SHA-256 digests for stock Adreno 840v2 and WCN7860 firmware inputs.

### Procedure {#firmware-procedure}

- Capture UEFI and Mu\_Basecore working source into isolated WSL paths; verify submodule gitlink heads and run the UniXNU firmware builder with preflight enabled.
- Extract proprietary Adreno 840v2 and WCN7860 firmware files from stock vendor\_boot/vendor images and verify SHA-256 hashes against proprietary-files.txt.

### Development findings {#firmware-findings}

- 2026-11-30: Isolated DEBUG firmware build passed \(UEFI HEAD 66421cb7bb5694843aec8de1ca3d1de4c20cca38, Mu\_Basecore HEAD cfb93724a06ff86ff5ba971413368a7809ee42a5, 3,145,728-byte FV SHA-256 dfb1e5251b226a1a25ce6a5514b23d67f7e6a8edaa68f28a7fb4da05ef1a5d4d\).
- 2026-11-30: UniXNU bootimg embeds the payload FAT in the expanded Android kernel \(destination 0xCD000000, limit 0xD1000000, RD\_SIZE=0 for UFS root\).
- 2026-12-06/07: RAM-only Android v4 boot wrappers \(e572dbba, eec46e74, a0ad1296\) booted cleanly via fastboot boot and handed off GOP 1220x2656 @ 0xfc800000 into XNU and iPadOS userland.
- 2026-12-08/11: Documented verified SHA-256 digests in proprietary-files.txt for local stock Adreno 840v2 \(gen80200\_sqe.fw, gen80200\_gmu.bin, gen80200\_zap.mbn\) and WCN7860 Peach v2 firmware \(peach/amss20.bin, board-2.bin, regdb.bin, m3.bin, Data.msc, phy\_ucode20.elf\) used during live hardware bring-up.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Pudding UEFI fork \(Platforms/Xiaomi/puddingPkg\) is not yet published upstream.
- Persistent System/Data APFS pairing remains pending; current boots use a read-only pinned System root plus tmpfs /private/var overlay.

### Next action {#firmware-next_action}

- Publish the pudding UEFI fork and align formal payload/bootimg build gates with the verified RAM-only milestones.

### Evidence {#firmware-evidence}

- `host`: [Isolated 3 MiB DEBUG firmware built and FDF/FV gate passed for UniXNURamDiskDxe, DiskIoDxe and FAT \(FV SHA-256 dfb1e5251b226a1a25ce6a5514b23d67f7e6a8edaa68f28a7fb4da05ef1a5d4d\).](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)
  Command: <code>python3 -B &lt;workspace&gt;/device-dump/pudding-data-dense-mdev-20261130/firmware-qualification-20261130/run-firmware-captured-source.py &amp;&amp; python3 -B &lt;workspace&gt;/device-dump/pudding-data-dense-mdev-20261130/firmware-qualification-20261130/verify-firmware-integration.py</code>. Revision: `66421cb7bb5694843aec8de1ca3d1de4c20cca38`.
- `source`: [SHA-256 inventory of locally extracted stock Adreno 840v2 and WCN7860 Peach v2 firmware blobs.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/proprietary-files.txt)

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- SM8850 eight Oryon cores: 6 performance cores \(cpu@0..500, MPIDR Aff2=0\) + 2 prime cores \(cpu@10000, 0x10100, MPIDR Aff2=1\); PSCI 1.0 SMC CPU\_ON.
- GICv3 GICD 0x17000000, GICR 0x17080000 \(stride 0x40000\), ITS 0x17040000; SGI 1 \(ICC\_SGI1R\_EL1 bit 24\) used for cross-CPU IPI.
- SM8850 uses SCMI-over-PDP \(PDP0 @ 0x19980000, PDP1 @ 0x1a980000, pdp-sram @ 0x81f08000 TX +0x100\) rather than SM8550 EPSS, with three TSENS blocks \(0xc22a000, 0xc22c000, 0xc22e000\).

### Configuration {#cpu-configuration}

- Upgraded ArmCpu \(7620b651 in scripts/vendor/ArmCpu/\) with SM8850 MPIDR Aff2 0xffffff mask, PoC dc civac before PSCI CPU\_ON, kSgiPpiEnable restoring SGI 1 \(0x800ffff\), direct GIC SPI sharing \(armcpu\_spi\_share\), and armcpu-idle-latency-us=50.
- scripts/pudding\_cpu.c + scripts/pudding\_cpu\_idle.c run a 16ms SCMI Method 2 fast-channel schedutil governor \(384-3628 MHz / 768-4396 MHz\), handheld TSENS thermal protection \(85C step-down / 95C hotplug / 100C min-OPP\), and 600ms input boost.

### Procedure {#cpu-procedure}

- Compile isolated start.o, machine\_routines.o, libArmCpu.a, pudding\_cpu\_idle.o and pudding\_cpu.o; verify disassembly of \_reset\_vector \(0xffffff\), ArmCpu::enableGic \(0x800ffff\), ArmCpu::signalCPU \(msr ICC\_SGI1R\_EL1 + isb\) and PoC dc civac sequences.
- Boot RAM-only with sheng-smp=1 armcpu-self-ipi=1 pudding\_cpu=2 and inspect \[PUSMP\] and \[PUCPU\] telemetry in the persistent log ring.

### Development findings {#cpu-findings}

- 2026-12-06 \(296fc0e9\): All 8 Oryon cores booted \(steps=0,7,7,7,7,7,7,7, fail=0\) and SCMI PDP0/PDP1 Method 2 fast-channel + TSENS initialized on first boot, but upstream ArmCpu.cpp inline asm ';' comments silently dropped msr icc\_sgi1r\_el1 \(sgi=0\), deadlocking 4 cores at 104.2C.
- 2026-12-07 \(eec46e74, RAM-only hardware pass\): Fixing all 16 inline-asm newlines, switching to SGI 1, and lowering TSENS cap to 85/95/100C verified online=8, fail=0, psci=0, ipi=4746/4744 \(sgi=11,2035,2105,585,1,4,2,1\), and cool steady junction temperature 54.0C/54.4C \(cold-boot peak 76.8C\).
- 2026-12-08/11: Upgraded to ArmCpu 7620b651 in scripts/vendor/ArmCpu/ \(fixing kSgiPpiEnable so SGI 1 stays enabled alongside SGI 0, and adding armcpu\_spi\_share\(\) for live GPU/DPU/PCIe GIC SPI dispatch\) — sustained across 120 Hz Metal + WCN7860 live sessions \(ebd231e6, 4e735228\).

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint, timer/IPI handling works across all 8 cores, shared GIC SPIs dispatch cleanly, and SCMI CPUFreq + TSENS thermal throttling keep junction temperatures safe under load.

### Current limits {#cpu-limits}

- ArmCpu 7620b651 board adaptations live under scripts/vendor/ArmCpu/ until unified into the clean-build SoC feed.

### Next action {#cpu-next_action}

- Upstream the SM8850 SGI 1 kSgiPpiEnable and Aff2/PoC patch cleanly into UniXNU-sm8850-common.

### Evidence {#cpu-evidence}

- `source`: [SM8850 SCMI PDP0/PDP1 Method 2 fast-channel CPUFreq governor, 85/95/100C TSENS thermal cap, 600ms input boost, and \[PUSMP\]/\[PUCPU\] telemetry.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_cpu.c)
- `source`: [osfmk helpers \(pudding\_cpu\_started, pudding\_cpu\_idle\_mach, pudding\_cpu\_recommend\) bridging processor idle/recommended-core state to BSD governor.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_cpu_idle.c)
- `source`: [Upgraded ArmCpu 7620b651 with SM8850 Aff2, PoC cache clean, SGI 1 enable, and direct GIC SPI sharing.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/vendor/ArmCpu/ArmCpu.cpp)
- `source`: [Logs eec46e74, ebd231e6, and 4e735228 8-core Oryon SMP and thermal verification.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- SM8850 16 GB LPDDR5X; 5 GiB usable window at 0x8c00000000, splash\_region 0xfc800000/0x2b00000, apps-smmu@15000000 \(qsmmu-v500, 81 context banks, UFS SID 0x60 passthrough on CB0\), adreno-smmu@03da0000.

### Configuration {#memory-configuration}

- dts/pudding.dts declares the 5 GiB DRAM window and 0xfc800000 splash reservation; QUP4 SPI/GPI \(0x536/0x523\), QUP1 GPI \(0x506/0x503\), and WCN7860 PCIe0 \(0x1401 -&gt; bank 78\) SMMU mappings are programmed by board drivers; Adreno 840v2 uses dedicated ARM64 LPAE page tables on adreno-smmu@03da0000.

### Procedure {#memory-procedure}

- Audit reserved memory regions and SMMU SIDs from pudding DTB/DTBO before enabling each DMA peripheral.

### Development findings {#memory-findings}

- 2026-11-19: DTS comment-only update \(panel reference corrected to 1220x2656 DSC video mode\); the 5 GiB DRAM window at 0x8c00000000 and the splash reservation at 0xfc800000/0x2b00000 are unchanged.
- 2026-12-06/07: Registering QUP4 GPI/SPI SMMU streams 0x536 and 0x523 into apps-smmu CB0 passthrough enabled live Synaptics S3910P GPI DMA transfers without SMMU faults.
- 2026-12-08/11: Verified QUP1 GPI DMA \(SMMU SIDs 0x506/0x503\), Adreno 840v2 adreno-smmu@03da0000 LPAE CB0/CB1 per-context GPU VA translation \(0 faults across 19,344 fences\), and WCN7860 PCIe0 SID 0x1401 -&gt; apps-smmu bank 78 passthrough on live hardware.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- Per-device SMMU helper APIs are currently embedded in individual board drivers rather than a shared SoC SMMU package.

### Next action {#memory-next_action}

- Consolidate SM8850 apps-smmu and adreno-smmu stream management into UniXNU-sm8850-common.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`implemented`

Components: `VerifiedRoot`, `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8850 UFS host reuses bootloader-initialized UTRL; UFS LUN 0xD0; SMMU SID 0x60 remains bootloader passthrough; 4 KiB native blocks; userdata GPT range 3535360..128627706.
- Persistent diagnostics are limited to the pinned iosroot file's unused tail, after the 2,290,688-block image boundary \(668 FIEMAP extents\); no Android partition or slot writes.

### Configuration {#storage-configuration}

- BSD bdevsw root reader \(bsd/dev/pudding\_ufs.c\) validates READ CAPACITY\(10\) 4 KiB blocks, GPT CRCs, exact userdata bounds, direction-aware cache maintenance, yield doorbell polling, and DKIOCISSOLIDSTATE=1.
- scripts/pudding\_var\_overlay\_mount.c mounts a writable tmpfs overlay on /private/var, sets /private/var/mobile/tmp to 501:501 01777, installs the lite disabled.plist, seeds skip-setup + Simplified Chinese \(zh-Hans-CN\) default locale plists, and exposes stock vendor firmware files read-only under /private/var/tmp/firmware/ for WCN7860.

### Procedure {#storage-procedure}

- Generate bsd/dev/pudding\_ufs.c with scripts/patch-pudding-ufs.py and stage APFS/owner-manifest/log-ring providers via scripts/stage-pudding-watchdog.py.
- Boot only with RAM-only fastboot boot via runner; retrieve the pinned log tail read-only from Android after return.

### Development findings {#storage-findings}

- 2026-11-11: Compact signed-prefix BSD VerifiedRoot integration and staging bounce-lock bounds fixes passed host tests and ARM64 focused compilation.
- 2026-11-30: Provider-integrated isolated v3 staging installed real APFS, owner-manifest, and fbcon log-ring providers; isolated XNU link and prelink passed.
- 2026-12-06 \(e572dbba, RAM-only hardware pass\): tmpfs /private/var overlay with PUTMP mobile attr rc=0 \(501:501 01777\) and \[PULITE\] disabled.plist \(32 entries, rc=0\) eliminated all 69 prior daemon crashes \(\[PUCRASH-PC\]=0, \[PUCRASH-CI\]=0, \[PUCRASH-DYLD\]=0\) and booted cleanly into iPadOS 17.7.11 Hello with zero log wrap \(251 KB / 7,416 lines\).
- 2026-12-07 \(a0ad1296, RAM-only hardware pass\): pudding\_skip\_setup=1 wrote all 5 UniXNU skip-setup + no-auto-dim plists \(\[PUSKIP\] skip-setup prefs written, rc=0\); Setup.app launched 0 times and the system booted directly into SpringBoard\[27\] with zero log wrap \(348 KB / 9,117 lines\).
- 2026-12-10/11 \(ebd231e6, 4e735228, RAM-only hardware passes\): Updated scripts/pudding\_var\_overlay\_mount.c with Simplified Chinese \(zh-Hans-CN\) default locale seeding, AGX/Metal compatibility plists, and read-only firmware staging for WCN7860 while keeping the 668-extent pinned UFS root untouched and zero log wrap across 8.3-minute runs.

### Completion criteria {#storage-completion}

- Host: capacity, GPT, pinned extents, write allowlist and focused compilation pass.
- Device: current RAM boot mounts the pinned APFS root, persists zero-wrap logs to the pinned tail, and supplies a writable /private/var overlay through SpringBoard.

### Current limits {#storage-limits}

- Current /private/var state is volatile tmpfs; persistent paired APFS Data volume remains future work \(analyzed in docs/CORE\_UPGRADE\_AND\_STORAGE\_ASSESSMENT.md\).

### Next action {#storage-next_action}

- Keep the read-only 668-extent pinned root untouched; evaluate persistent APFS Data volume pairing after Wi-Fi association stabilizes.

### Evidence {#storage-evidence}

- `source`: [BSD UFS reader, GPT/capacity validation, bounded logger write window, and logger-only try-lock implementation.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_ufs.c.txt)
- `source`: [Static FIEMAP extent table for the pinned image, including the dedicated log tail.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_ufs_extents.h)
- `source`: [Generates the maintained UFS implementation into the active XNU work tree.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/patch-pudding-ufs.py)
- `source`: [tmpfs /private/var overlay, /private/var/mobile/tmp 501:501 01777 fix, lite disabled.plist, skip-setup + zh-Hans-CN locale seeding, and firmware staging.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_var_overlay_mount.c)
- `source`: [Stages UFS, APFS, owner-manifest and fbcon log-ring providers into the isolated XNU source tree.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/stage-pudding-watchdog.py)
- `source`: [Documents UFS throughput upgrades and ShengUfs/persistent-storage evolution plan.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/CORE_UPGRADE_AND_STORAGE_ASSESSMENT.md)
- `source`: [Documents e572dbba, eec46e74, a0ad1296, ebd231e6, and 4e735228 storage and overlay verification.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

## Display {#display}

`implemented`

### Hardware and dependencies {#display-inputs}

- Live panel is qcom,mdss\_dsi\_p3\_42\_02\_0a\_mp\_dsc\_vhm \(1220x2656 120 Hz DSC video mode, DSI0 @ 0x09ac0000, MDSS DPU @ 0x0ae00000, splash/GOP @ 0xfc800000/0x2b00000\).

### Configuration {#display-configuration}

- scripts/pudding\_dpu.c implements SM8850 MDSS DPU hardware scanout \(direct SSPP0\_SRC0\_ADDR zero-copy IOSurface page-flipping with MDSS CTL\_FLUSH + 120 Hz VSYNC pacing\) and DSI0 Video Mode DCS 0x51 BLLP hardware backlight control.
- scripts/pudding\_legacy\_display\_probe.cpp wires 21H461 NativeLegacyDisplay/IOMFB to zero-copy DPU scanout and awaits Adreno 840v2 GPU completion fences before issuing CTL\_FLUSH to eliminate top-of-frame tearing.

### Procedure {#display-procedure}

- Build pudding\_dpu.o and pudding\_legacy\_display\_probe.o against verified 21H461 prelink bindings and verify \[PUDPU\], \[PUDISP-HB\], and \[PUDPU-FENCE\] telemetry in the persistent log ring.

### Development findings {#display-findings}

- 2026-12-06 \(e572dbba, RAM-only hardware pass\): First userland frames presented on Xiaomi 17 — 94 accepted swaps \(rej=0\) into iPadOS 17.7.11 Hello.
- 2026-12-07 \(eec46e74 &amp; a0ad1296\): Confirmed interactive touch/buttons and @3x SpringBoard presentation over GOP framebuffer copy.
- 2026-12-10/11 \(ebd231e6 &amp; 4e735228, RAM-only hardware passes\): Ported SM8850 MDSS DPU zero-copy direct IOSurface scanout \(120 Hz\), DSI0 Video Mode DCS 0x51 hardware backlight dimming, and GPU-to-DPU fence synchronization. Verified smooth 120 Hz UI with zero top-of-screen flicker \(ebd231e6: gwait=6,680/6,900, gmax=11.6 ms, gto=0, 7,153 swaps, 0 faults; 4e735228: 15,000+ zero-copy DPU frames, 10,151 swaps, 0 faults\). User confirmed '屏幕和中文ok'.

### Completion criteria {#display-completion}

- Zero-copy hardware DPU scanout presents 120 Hz userland frames tear-free with working hardware DSI0 backlight control.

### Current limits {#display-limits}

- Panel power-off/on \(LP11/ULPS sleep/resume\) transitions are not yet enabled; brightness control adjusts live active-panel luminance cleanly.

### Next action {#display-next_action}

- Add clean DSI0/DPU panel blank/unblank support when system sleep/wake is brought up.

### Evidence {#display-evidence}

- `source`: [SM8850 MDSS DPU 120 Hz zero-copy SSPP scanout, VSYNC pacing, and DSI0 Video Mode DCS 0x51 hardware backlight driver.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_dpu.c)
- `source`: [SM8850 21H461 Legacy display probe, zero-copy DPU presenter wiring, GPU fence wait, and \[PUDISP-HB\] swap telemetry.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_legacy_display_probe.cpp)
- `source`: [Records ebd231e6 and 4e735228 120 Hz zero-copy DPU, GPU fence sync, and backlight verification.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- Primary touch on live Xiaomi 17: Synaptics S3910P \('S3910VA0A0-15.20', 1200x2608, TouchComm v1 / THP 0xc0 frames\) on QUP4 SE0 SPI @ 0x1a80000 \(GPI DMA GPII 1 @ 0x1a14000, SMMU SIDs 0x536/0x523, irq GPIO 158, reset GPIO 66, avdd GPIO 117, iovdd RPMh L4I\_E0 1800mV via apps RSC drv-2 v4.3\).
- Physical buttons: Power and Vol- on PMK8850 PON SPMI v8 \(arbiter 0xc400000, pon\_apid=465\); Vol+ on TLMM GPIO 101 \(real base 0x0f100000, active low\).

### Configuration {#input-configuration}

- scripts/pudding\_hid\_input.cpp implements 21H461 IOHIDDevice \(207 vtable slots / 52 bindings\) for PuddingTouchHid and PuddingButtonsHid plus PuddingEdge FromEdgeTip hook \(validating kext-local IOHIDEventDriver slots 168..219 and orig\[198\]\).
- scripts/pudding\_touch.c drives QUP4 SE0 GPI DMA SPI, RPMh L4I\_E0 power, Synaptics TCM v1 / THP peak detection, and calls pudding\_cpu\_input\_boost\(\) on touch.
- scripts/pudding\_keys.c polls PMK8850 SPMI v8 PON and TLMM GPIO 101, calls pudding\_cpu\_input\_boost\(\), and also provides PMK8850 SPMI v8 RTC \(rtc@6100\) wall-clock read helpers.

### Procedure {#input-procedure}

- Compile pudding\_hid\_input.o, pudding\_touch.o, and pudding\_keys.o against verified 21H461 IOHIDDevice bindings and audit symbols before packaging.
- Verify \[PUHID\], \[PUTOUCH\], and \[PUKEY\] log markers plus real touch/button interaction on RAM-only boot.

### Development findings {#input-findings}

- 2026-12-06 \(296fc0e9\): Synaptics 'S3910VA0A0-15.20' touch \(L4I\_E0 1800mV, SMMU 0x536/0x523, QUP4 SE0 GPII 1\) and PMK8850 SPMI v8 \(pon\_apid=465\) + GPIO 101 buttons initialized on first boot; identified PuddingEdge::install e=3 rejection from comparing relocated IOService base slots 0..167.
- 2026-12-07 \(eec46e74, RAM-only hardware pass\): \[PUHID\] bound touch\_ed=1 edges=1\(k=1,e=0\) btn\_ed=1; live \[PUKEY\] vol- down/up and power down/up captured; user confirmed both touch and physical buttons work interactively.
- 2026-12-07/11 \(a0ad1296, ebd231e6, 4e735228\): Buffered single-line tc\_hex\(\) restored full \[PUTOUCH\] telemetry and scripts/pudding\_keys.c was extended with PMK8850 SPMI v8 RTC read support alongside stable Power/Vol+/Vol- HID reporting.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, FromEdgeTip edge swipes work, and physical buttons produce expected HID reports.

### Current limits {#input-limits}

- Current driver supports Synaptics S3910P \(present on the test unit\); FocalTech and Novatek multi-source panel alternates are not yet implemented.

### Next action {#input-next_action}

- Keep Synaptics S3910P + PMK8850/TLMM buttons as the verified baseline; add FocalTech/Novatek fallbacks later if needed for other retail units.

### Evidence {#input-evidence}

- `source`: [21H461 IOHIDDevice bridge for PuddingTouchHid and PuddingButtonsHid plus FromEdgeTip edge-swipe hook.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_hid_input.cpp)
- `source`: [SM8850 QUP4 SE0 GPI DMA SPI, RPMh v4.3 L4I\_E0 power, and Synaptics S3910P TouchComm v1 / THP driver.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_touch.c)
- `source`: [PMK8850 SPMI v8 PON \(power/vol-\), TLMM GPIO 101 \(vol+\) button driver, and PMK8850 RTC helper.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_keys.c)
- `source`: [Documents eec46e74, a0ad1296, ebd231e6, and 4e735228 live touch, edge-swipe, and physical button verification.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- Live Xiaomi 17 Adreno 840v2 \(chipid 0x44050a31, gen8\_2\_0, UBWC mode 6\): kgsl\_3d0 @ 0x03d00000, GMU gen8 @ 0x03d37000 + ao\_blk @ 0x03d40000, adreno-smmu @ 0x03da0000 \(qsmmu-v500\), GPU SPI 300 / HFI SPI 304 / GMU SPI 305.
- Local proprietary stock microcode blobs \(gen80200\_sqe.fw, gen80200\_gmu.bin, gen80200\_zap.mbn\) documented in proprietary-files.txt and excluded from Git.

### Configuration {#gpu-configuration}

- scripts/pudding\_gpu.c implements the SM8850 Adreno 840v2 kernel driver: GMU gen8 boot &amp; HFI messaging, adreno-smmu ARM64 LPAE CB0/CB1 per-context VA page tables, SQE CP ringbuffer submission, fence completion IRQ/polling, and GPU-&gt;DPU fence sync export.
- scripts/pudding\_adreno\_accel.cpp + scripts/pudding\_adreno\_uc.cpp + scripts/vendor/adreno/ expose the IOAccelerator / AGX user-client bridge and Metal command-buffer / AIR-to-Adreno shader submission path for iPadOS 17.7.11 SpringBoard, backboardd, and UIKit apps.

### Procedure {#gpu-procedure}

- Generate local firmware headers from stock vendor blobs \(verified against proprietary-files.txt\), compile pudding\_gpu.o, pudding\_adreno\_accel.o, pudding\_adreno\_uc.o, and scripts/vendor/adreno/ objects, and link into the RAM-only candidate.
- Inspect \[PUGPU\] and \[PUDPU-FENCE\] telemetry across live SpringBoard/app navigation in the persistent log ring.

### Development findings {#gpu-findings}

- 2026-10-26: DTB confirmed Adreno840v2 \(qcom,adreno-gpu-gen8-2-1\), GMU gen8, and adreno-smmu @ 0x03da0000.
- 2026-12-08/10: Brought up SM8850 Adreno 840v2 GMU gen8 HFI, adreno-smmu LPAE page tables, SQE CP submission, and 21H461 AGX/Metal IOAccelerator user-client bridge on live Xiaomi 17 hardware; verified SpringBoard frosted glass blur, live wallpapers, and Settings rendering.
- 2026-12-11 \(ebd231e6 &amp; 4e735228, RAM-only hardware passes\): Paired Adreno 840v2 Metal submission with GPU-&gt;DPU fence waiting and 120 Hz zero-copy DPU scanout — sustained 19,344+ GPU fences \(ebd231e6 gwait=6,680/6,900, gmax=11.6 ms, gto=0; 4e735228 19,344 fences, 10,151 swaps\) with 0 GPU/SMMU faults across 8.3-minute interactive sessions.

### Completion criteria {#gpu-completion}

- GPU submissions complete with zero SMMU/CP faults, Metal/AGX clients render SpringBoard and apps, and GPU-&gt;DPU fence synchronization presents smooth 120 Hz frames.

### Current limits {#gpu-limits}

- Stock Adreno 840v2 firmware blobs \(gen80200\_sqe.fw, gen80200\_gmu.bin, gen80200\_zap.mbn\) must be supplied locally by the user from their device.
- Complex 3D shader/feature coverage for third-party Metal games remains under active hardening in docs/ADRENO840\_PORTING\_PLAN.md.

### Next action {#gpu-next_action}

- Continue hardening Metal shader/pipeline coverage and power-management transitions as tracked in docs/ADRENO840\_PORTING\_PLAN.md.

### Evidence {#gpu-evidence}

- `source`: [SM8850 Adreno 840v2 GMU gen8, adreno-smmu LPAE, SQE ringbuffer, and GPU fence synchronization driver.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_gpu.c)
- `source`: [21H461 IOAccelerator/AGX kernel service registration for Adreno 840v2.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_adreno_accel.cpp)
- `source`: [21H461 AGX user-client bridge translating Metal command buffers and shared memory into Adreno 840v2 submissions.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_adreno_uc.cpp)
- `source`: [Complete Adreno 840v2 architecture notes, bring-up stages, and live hardware verification milestones.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/ADRENO840_PORTING_PLAN.md)
- `source`: [Records ebd231e6 and 4e735228 live Adreno 840v2 Metal + 120 Hz DPU fence verification \(19,344 fences, 0 faults\).](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

## Network {#network}

`implemented`

### Hardware and dependencies {#network-inputs}

- Live Xiaomi 17 Wi-Fi: Qualcomm WCN7860 Peach v2 \(PCIe0 Gen3 x2, VID:DID 17cb:110e, apps-smmu SID 0x1401 -&gt; bank 78, CESTA v3 + PCIe0 PHY/RC bring-up\).
- Local stock WCN7860 firmware blobs \(peach/amss20.bin, board-2.bin, regdb.bin, m3.bin, Data.msc, phy\_ucode20.elf\) documented in proprietary-files.txt and excluded from Git.
- Upstream WCN7860 driver base adapted from u0er/unixnu-wcn7860-wifidriver \(license and provenance files preserved in scripts/vendor/wcn7860/\).

### Configuration {#network-configuration}

- scripts/pudding\_wifi.c implements SM8850 PCIe0 RC/PHY, CESTA v3 clock voting, apps-smmu SID 0x1401 mapping, and MHI/WCN7860 firmware staging for the vendored Peach driver in scripts/vendor/wcn7860/.
- scripts/pudding\_wlan.cpp publishes IO80211Interface \(en0\) and IONetworkStackUserClient::setProperties\(\) compatibility for 21H461 wifid/configd, paired with ADT /arm-io/wlan \(qcom,wcn7860\) and /chosen/mac-address-wifi0.
- scripts/vendor/wcn7860/PeachApple80211.c handles iPadOS 17.7.11 Apple80211 ioctls including 5520-byte scan requests \(S t=10\) and scan result queries \(G t=11\).

### Procedure {#network-procedure}

- Stage stock peach/\* firmware into the local vendor image path, compile pudding\_wifi.o, pudding\_wlan.o, and scripts/vendor/wcn7860/\*.o, and inject ADT /arm-io/wlan + /chosen/mac-address-wifi0 during candidate assembly.
- Boot RAM-only and verify all 16 WCN7860 bring-up phases, wifid/wifip2pd lifetime, \[PUWIFI-IOC\] ioctl traces, and live AP scan counts in the persistent log ring.

### Development findings {#network-findings}

- 2026-12-10/11 \(ebd231e6, RAM-only hardware pass\): Ported WCN7860 Peach v2 driver onto SM8850 PCIe0 Gen3 x2 \(CESTA v3 + SID 0x1401 -&gt; bank 78\) — passed all 16 bring-up phases, cold calibration, and passive scanning of 18-19 live nearby APs on en0; offline disassembly of 21H461 com.apple.wifid.plist, /sbin/launchd, and /usr/sbin/wifid identified the 4 userland blockers preventing wifid startup.
- 2026-12-11 \(4e735228, RAM-only hardware pass\): Added ADT /arm-io/wlan + /chosen/mac-address-wifi0, IO80211Interface + IONetworkStackUserClient::setProperties\(\) in scripts/pudding\_wlan.cpp, and iOS 17 Apple80211 ioctl updates in PeachApple80211.c. First-ever live launch of wifid \(pid=43\) and wifip2pd \(pid=207\) with 0 crashes/exits over 8.3 minutes, 235+ Apple80211 ioctls serviced, and 19 on-demand live WCN7860 scans \(S t=10 len=5520 -&gt; rc=0, 20-32 live APs per scan\). Identified that 21H461 G t=11 expects 1228-byte AppleScanResult structs \(+64 B over iOS 16\).

### Completion criteria {#network-completion}

- Scanning, association, WPA2/WPA3 handshake, DHCP address configuration, and sustained RX/TX traffic pass on en0.

### Current limits {#network-limits}

- Kernel 16-phase bring-up, en0 publication, wifid/wifip2pd startup, and 19 live on-demand AP scans \(20-32 APs each\) are verified, while 21H461 1228-byte AppleScanResult layout alignment and Settings Wi-Fi WPA2 association/data path are the active next step.
- Stock WCN7860 firmware blobs \(peach/\*\) must be provided locally from the user's device.

### Next action {#network-next_action}

- Align the 21H461 1228-byte AppleScanResult layout for G t=11 / G t=103 and verify end-to-end Settings Wi-Fi WPA2 join and DHCP traffic.

### Evidence {#network-evidence}

- `source`: [SM8850 PCIe0 Gen3 x2, CESTA v3, SMMU SID 0x1401, and WCN7860 Peach v2 platform host driver.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_wifi.c)
- `source`: [21H461 IO80211Interface subclass and IONetworkStackUserClient::setProperties\(\) compatibility layer for wifid.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_wlan.cpp)
- `source`: [WCN7860 Peach Apple80211 ioctl bridge updated for iPadOS 17.7.11 5520-byte scan requests and \[PUWIFI-IOC\] diagnostics.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/vendor/wcn7860/PeachApple80211.c)
- `source`: [Upstream provenance and licensing notes for the vendored u0er/unixnu-wcn7860-wifidriver base.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/vendor/wcn7860/SOURCE.txt)
- `source`: [Logs ebd231e6 \(16-phase bring-up + 19 live APs\) and 4e735228 \(wifid/wifip2pd 0-crash launch + 19 on-demand scans of 20-32 APs\).](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Pudding DTBO confirms dual CS35L43 speaker amps at QUP3 SE0 I2C \(0x1980000, 0x40 bottom / 0x42 top\) driven by ADSP + AudioReach over LPASS TDM0.

### Configuration {#audio-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for audio.

### Procedure {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### Development findings {#audio-findings}

- 2026-12-07: Verified dual CS35L43 hardware match with SM8850 pandora \(0x40/0x42 on QUP3 SE0 I2C\); scheduled after Wi-Fi association.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Scheduled after Wi-Fi Settings association/DHCP completes.

### Next action {#audio-next_action}

- Port ADSP SCM/GLINK/GPR and dual CS35L43 speaker route.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- Pudding DTBO confirms BQ27z561 fuel gauge \(bq27z561\_standlone@55\) on QUP1 SE5 GPI DMA I2C @ 0x0a94000 \(SMMU SIDs 0x506/0x503\), PMK8850 SPMI v8 RTC \(qcom,pmk8350-rtc @ 0x6100\), and PMIH010x/SOCCP charger management.

### Configuration {#power-configuration}

- scripts/pudding\_gpi.c + scripts/pudding\_gpi.h implement a reusable SM8850 QUP GPI DMA I2C transport used by BQ27z561.
- scripts/pudding\_battery.c polls live BQ27z561 SOC, voltage, current, temperature, capacity, cycle count, and charge/unplug status over QUP1 SE5 GPI DMA.
- scripts/pudding\_power\_services.cpp publishes IOPMPowerSource \(PuddingBattery\) and PuddingBacklight \(with IOService fallback matching for AppleARMBacklight\) via regular \_\_mod\_init\_func registration to avoid kext-lock AB-BA deadlocks.

### Procedure {#power-procedure}

- Compile pudding\_gpi.o, pudding\_battery.o, and pudding\_power\_services.o and verify \[PURTC\], \[PUBATT\], \[PUBATT-IO\], and \[PUBL\] telemetry plus live plug/unplug charging state in iOS.

### Development findings {#power-findings}

- 2026-12-07: Live BQ27z561 over QUP1 SE5 GPI DMA I2C succeeded on first hardware boot \(\[PUBATT\] soc=46% v=3832mV i=232mA t=32.0C rem=2847/6185mAh cyc=430\).
- 2026-12-07/08: Resolved AppleARMBacklight duplicate-class panic on 21H461 by renaming to PuddingBacklight with IOService match fallback and moving registration into standard \_\_mod\_init\_func to eliminate the sStalledClassesLock/sKextLock AB-BA deadlock.
- 2026-12-08: Fixed charger plug/unplug detection hysteresis and live current polarity reporting in scripts/pudding\_battery.c and scripts/pudding\_power\_services.cpp; user confirmed live battery percentage, RTC wall clock, and USB plug/unplug charging indicator work accurately \('充电修好了'\).

### Completion criteria {#power-completion}

- Declared power controls, RTC wall clock, backlight brightness, and live battery/charging status match hardware observations.

### Current limits {#power-limits}

- System deep sleep/resume \(S3/suspend\) is not yet implemented; active runtime power, charging telemetry, RTC, and backlight control are live.

### Next action {#power-next_action}

- Maintain live BQ27z561 + PMK8850 RTC + PuddingBacklight services; add suspend/resume hooks when sleep bring-up starts.

### Evidence {#power-evidence}

- `source`: [SM8850 QUP GPI DMA I2C controller driver used by QUP1 SE5 BQ27z561.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_gpi.c)
- `source`: [Public interface for SM8850 QUP GPI DMA transport.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_gpi.h)
- `source`: [BQ27z561 fuel-gauge I2C reader and plug/unplug charging detector.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_battery.c)
- `source`: [IOPMPowerSource \(PuddingBattery\) and PuddingBacklight IOKit services.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_power_services.cpp)
- `source`: [Documents live BQ27z561, PMK8850 RTC, charging state fix, and PuddingBacklight verification.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

## Image assembly {#packaging}

`implemented`

### Hardware and dependencies {#packaging-inputs}

- 21H461 System and Cryptex inputs are locally verified. RAM-only Android v4 boot wrappers package prelinked kernel, ADT, trustcache, and unixnu.toml without modifying phone partitions or slots.

### Configuration {#packaging-configuration}

- board.toml selects payload.adt.packed\_data\_ramdisk=false and persistent\_data=false.
- patches/xnu/series includes 0001-pudding-fbcon-console.patch through 0005-pudding-dt-interrupt-null-guards.patch.

### Procedure {#packaging-procedure}

- Run offline prelink, Android bootimg wrapper, FAT member/ADT readback audit, and runner dry-run gate before any authorized single RAM-only fastboot boot.

### Development findings {#packaging-findings}

- 2026-11-30: Fixture-only payload v3 FAT round-trip and dense RAMDisk ADT verified.
- 2026-12-06/07: Added 0004-pudding-apple-keystore-state.patch and 0005-pudding-dt-interrupt-null-guards.patch; audited RAM-only wrappers e572dbba, eec46e74, and a0ad1296 \(including lossless RAM-only ADT identity round-trip with byte-identical trustcache\) booted cleanly via single fastboot boot.
- 2026-12-11 \(4e735228\): Extended lossless ADT round-trip packaging to inject /arm-io/wlan and /chosen/mac-address-wifi0 while keeping trustcache byte-identical and Android slot \_a completely untouched.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- feeds.toml still contains REQUIRED\_SOC\_COMMIT until UniXNU-sm8850-common is published.

### Next action {#packaging-next_action}

- Keep all RAM-only boot gates strict \(zero flashing/slot/GPT changes\).

### Evidence {#packaging-evidence}

- `source`: [Board XNU patch series including AppleKeyStoreState and DT interrupt null guards.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/patches/xnu/series)
- `source`: [Wires offline AppleKeyStoreState integration into XNU.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/patches/xnu/0004-pudding-apple-keystore-state.patch)
- `source`: [Null guards for DT interrupt lookup on SM8850.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/patches/xnu/0005-pudding-dt-interrupt-null-guards.patch)
- `source`: [Records all offline packaging gates, ADT round-trip checks, and boot image SHA-256 hashes.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Persistent pinned-tail log ring \(257 contiguous 4 KiB blocks after the 2,290,688-block root image boundary\), kernel stall/exception tracer \(scripts/pudding\_stall\_trace.c\), DWC3 USB audit/CDC scaffolding \(scripts/pudding\_usb.c, scripts/vendor/qcomusb/\), and structured telemetry tags \(\[PUDISP-HB\], \[PUDPU\], \[PUGPU\], \[PUWIFI-IOC\], \[PUHID\], \[PUKEY\], \[PUTOUCH\], \[PUSMP\], \[PUCPU\], \[PUBATT\], \[PUSKIP\], \[PUCRASH-\*\]\).

### Configuration {#diagnostics-configuration}

- Watchdog compatibility driver \(drivers/PuddingWatchdog.cpp\), scripts/pudding\_stall\_trace.c, and staged provider scripts keep early diagnostics non-destructive and auditable.

### Procedure {#diagnostics-procedure}

- Inspect zero-wrap persistent log rings read-only from Android after each single RAM-only boot and record exact SHA-256 hashes in docs/BRINGUP\_STATUS.md.

### Development findings {#diagnostics-findings}

- 2026-11-23: PuddingWatchdog compatibility candidate and 21H461 selector-0 MonitoringDisabled path documented.
- 2026-12-06/07: Persistent pinned-tail log ring captured complete zero-wrap logs across e572dbba, eec46e74, and a0ad1296.
- 2026-12-08/11: Added scripts/pudding\_stall\_trace.c for early-boot deadlock/fault attribution and scripts/pudding\_usb.c + scripts/vendor/qcomusb/ for SM8850 DWC3 USB CDC / SMMU Page 0 auditing; persistent zero-wrap log rings captured full GPU/DPU/WCN7860/wifid telemetry across ebd231e6 and 4e735228 \(423 KB / 10,185 lines\).

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- USB CDC live serial enumeration on Windows currently reports Code 43 descriptor failure under SM8850 DWC3; persistent pinned-tail UFS log ring remains the primary verified diagnostic channel.

### Next action {#diagnostics-next_action}

- Keep the persistent pinned-tail UFS log ring as the lossless verification channel; revisit SM8850 DWC3 USB PHY/enumeration after Wi-Fi association.

### Evidence {#diagnostics-evidence}

- `source`: [RAM-only watchdog compatibility driver.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/drivers/PuddingWatchdog.cpp)
- `source`: [Kernel boot-stall and fault diagnostic tracer.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_stall_trace.c)
- `source`: [SM8850 DWC3 USB controller and apps-smmu Page 0 diagnostic/CDC bring-up helper.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/scripts/pudding_usb.c)
- `source`: [Complete milestone ledger with log byte counts, line counts, zero-wrap checks, and SHA-256 hashes.](https://github.com/daisukiKaffuChino/UniXNU-pudding/blob/6571dfc1220614027e09e4a82239955628343cc5/docs/BRINGUP_STATUS.md)

</div>
