# OnePlus Pad 3 Pro \(OPD2513 / OP6547L1, SM8850P, 12 GB RAM, 256 GB SAMSUNG UFS, 3392x2400\) \[12GB+256GB adaptation\] \(liuliujustin8-ly\)

[liuliujustin8-ly/UniXNU-iceland](https://github.com/liuliujustin8-ly/UniXNU-iceland)

<div v-pre>

OnePlus Pad 3 Pro \(OPD2513 / OP6547L1, SM8850P, 12 GB RAM, 256 GB SAMSUNG UFS, 3392x2400, Adreno 840 0x44050a31\) \[12GB+256GB adaptation of the upstream 16GB+512GB repo\]. Source-only UniXNU Format 2 device repository targeting macOS 27.3 \(26C5035r, arm64e\) on a dedicated 84 GiB UFS unixnu partition \(plan-B dual boot\) with Adreno 840 KMD + pure NativeMetal, DPU 13.0 direct scanout + dual KTZ8869 backlight, NT36536 SPI touch, SM8850P DWC3 USB-C, ADSP/GLINK + 6x TFA9866 TDM audio, WCN7860 PCIe0/Ath12kWifi + QUP3 SE5 Bluetooth, SCMI PDP0/PDP1 cpufreq, and SOCCP BATTMGR + SC8547D SuperVOOC telemetry.

Source record: [porting.toml](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/porting.toml), `530a80913e47de1e11534813a21eb8697a9f9e50`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `device-verified` |
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`, `GopFramebuffer`, `AppleKeyStoreState`, `RamBlock`, `VerifiedRoot`, `ArmSmmu4K`.

### Hardware and dependencies {#configuration-inputs}

- Live OPD2513 \(OP6547L1, ColorOS OPD2513\_16.0.10.500\(CN01\), Android 16, active slot \_b\) hardware baseline and live.dts.

### Configuration {#configuration-configuration}

- Format 2 board.toml targeting upstream macos-27.3-26C5035r \(Mac17,11 / chip\_id 6050, Snapdragon 8 Elite Gen 5 brand string\), local sm8850 SoC feed, portable archive wrapper scripts in scripts/, iceland\_macos\_defconfig with bound APFS Data volume UUID 0D5A03BA-A045-4978-B6C0-F38FEBD8EC96, and UniXNU porting-record CI workflow.

### Procedure {#configuration-procedure}

- ./unixnu defconfig iceland\_macos\_defconfig -D ../UniXNU-iceland &amp;&amp; ./unixnu fetch &amp;&amp; ./unixnu status --json &amp;&amp; ./unixnu tree

### Development findings {#configuration-findings}

- 2026-12-01: Phase 0 live capture on the 16GB+512GB baseline confirmed SM8850P 8-core topology, bootimg v4, 768 MiB fastboot max-download-size, and active slot \_b \(slot \_a unbootable\).
- 2026-12-06: \(upstream\) Bound dedicated non-overlapping 300.000 GiB sda16 unixnu partition \(LBA 45801216..124444415\), added dyld text\_fixups for 8-bit BGRA WindowServer scanout, reserved Low-DDR DMA arenas \(0xac000000 Audio + 0xb0000000 Wi-Fi\), and set product-soc-name to Qualcomm Snapdragon 8 Elite Gen 5.
- 2026-12-13: 12GB+256GB adaptation: live FDT of the SAMSUNG KLUEG4RHKF-F0H1 unit \(61,853,696 x 4096 B\) shows ddr-regions 2+4+6 GiB \(top 0xb00000000\); plan-B dual boot binds unixnu LBA 39833595..61853690 \(84 GiB, Android userdata 135 GiB\); dts high window 0x8c0000000 + 9 GiB; data\_gib 64.
- 2026-12-13: Added .github/workflows/macos-lab.yml: GitHub Actions macOS-26 runner builds the 26C5035r Data seed, XNU kernel, payload and boot image in the cloud \(no local Mac\); vendor DXE and GPU/touch firmware come from a private repo via deploy key; board.toml gained \[payload\] dram\_size=0x240000000 \(9 GiB ADT check\) and \[payload.runtime\] gpu\_addon=false for the first-boot milestone.
- 2026-12-19: macos-lab.yml pinned core\_ref to 46e733132a52 \(UIXNU main of 2026-12-12 whose patch series all iceland patches apply on; main moved to 173+ patches and broke iceland-4k-39bit-va on pmap.c\), added a pre-package Ath12kWifi object build step \(sheng build-ath12k-wifi.py with PYTHONPATH=UniXNU/scripts and UNIXNU\_XNU\_ARCH=arm64e/UNIXNU\_IOS\_VERSION=27.0\), and an SDK header diagnostic step.
- 2026-12-07: Removed machine-specific absolute paths from board.toml and Python build helpers via portable scripts/ wrappers and environment-overridable relative paths, and hardened .gitignore to exclude all binary/firmware artifacts.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order; repository stays strictly source-only.

### Current limits {#configuration-limits}

- SoC feed currently points to local ../UniXNU-sm8850-common until published.

### Next action {#configuration-next_action}

- Pin UniXNU-sm8850-common to a remote git commit in feeds.toml once published.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board configuration targeting macos-27.3-26C5035r with portable archive wrappers, 84 GiB plan-B unixnu LBAs \(39833595..61853690\), 12GB+256GB board description, data\_gib 64, and Low-DDR DMA reservations.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/board.toml)
- `source`: [Official UniXNU/UniXNU porting-record reusable CI workflow.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/.github/workflows/porting-record.yml)
- `source`: [Strict no-binaries ignore rules covering firmware, object, archive, image, and cache artifacts.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/.gitignore)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`, `GopFramebuffer`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium KaanapaliPkg + OPD2513 live memory map \(12 GB RAM on the 12GB+256GB unit: ddr-regions 2+4+6 GiB, high window 0x8c0000000 + 9 GiB; cont\_splash\_region 0xfc800000 / 43 MiB, 3392x2400\) + UniXNUPkg AdvancedLogDxe + Opd2513UfsLogDxe.

### Configuration {#firmware-configuration}

- Platforms/OnePlus/icelandPkg/iceland.dsc, iceland.fdf, Resources/Configs/iceland.toml; LibraryClasses.common.UEFI\_DRIVER bound to BaseDebugLibAdvancedLogger so DarwinBoot.efi logs into rawdump; OPD2513\_ENABLE\_GUNYAH\_WDT=0 \(PSCI reset used instead\); proprietary firmware cataloged in proprietary-files.txt without committing blobs.

### Procedure {#firmware-procedure}

- ./unixnu build package &amp;&amp; ./unixnu build firmware &amp;&amp; probes/ufs\_log\_loop.py loop

### Development findings {#firmware-findings}

- 2026-12-01: SILICIUM\_UEFI.fd boots live on OPD2513 via Android v4 boot.img; captured 650-line DARWINBOOT handoff log \(CurrentEL 1, ID\_AA64MMFR0\_EL1 0x2100122100001024 4 KiB granule supported, kernel va 0xFFFFFFF007004000 pa 0x8C0004000, 6 GiB owned window, 3392x2400 @ 0xFC800000\); confirmed Gunyah WDT bite routes into Qualcomm 900E on OnePlus XBL so WDT is disabled in favor of PSCI SYSTEM\_RESET.
- 2026-12-07: Expanded proprietary-files.txt to document all local-only GPU, Touch, Wi-Fi, Bluetooth, and ADSP firmware paths extracted from stock OPD2513 while keeping zero binary blobs in Git.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer, logs DarwinBoot handoff via UFS/QR, and preserves documented memory reservations.

### Current limits {#firmware-limits}

- UEFI repository uefi-iceland is currently local pending separate publication.

### Next action {#firmware-next_action}

- Publish uefi-iceland separately as a source-only repository and pin it in workspace docs.

### Evidence {#firmware-evidence}

- `source`: [Firmware build config for uefi-iceland \(iceland.dsc, 0x300000 FD, UEFI\_DRIVER AdvancedLogger, PSCI reset path\).](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/board.toml)
- `source`: [Complete local-only inventory of OPD2513 GPU, Touch, Wi-Fi, Bluetooth, and ADSP firmware files \(zero blobs tracked\).](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/proprietary-files.txt)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- SM8850P 8 Oryon cores: 6x M \(MIDR 0x512f0021, MPIDR 0x000..0x500\) + 2x P \(MIDR 0x513f0021, MPIDR 0x10000..0x10100\); GICv3 GICD 0x17000000 / GICR 0x17080000 \(stride 0x40000\); 19.2 MHz timer; PSCI 1.0 SMC; ARM SCMI PDP0/PDP1 fast-channel performance domains.

### Configuration {#cpu-configuration}

- UniXNU-sm8850-common/dts/sm8850.dtsi + dts/iceland.dts + ArmCpu + ArmDTPlatform + LowExceptionVectorBase PSCI 0x84000009 auto-reset + IcelandCpuFreqProbe.cpp.

### Procedure {#cpu-procedure}

- Phase 0.3 EL0 PAC probe on all 8 cores -&gt; Stage 3 4K MMU-ON + EL1 PAC init hardware probe -&gt; full 8-core SMP macOS 27.3 boot with SCMI cpufreq.

### Development findings {#cpu-findings}

- 2026-12-01: All 8 cores passed EL0 PAC probe \(page\_size=4096, ID\_AA64ISAR2\_EL1=0x5110 -&gt; APA3=5 QARMA3+FEAT\_FPAC, GPA3=1\). Verified live XNU Stage 3 with 4K MMU + EL1 PAC ON and prelinked MH\_FILESET 8-core SMP boot after 24-bit MPIDR AFF2 fix.
- 2026-12-06: Added PDP0/PDP1 SCMI cpufreq with Prime-core fast-channel control, TSENS thermal guard, 45s boot boost \(4.23 GHz\), and low idle OPP power-saving in IcelandCpuFreqProbe.cpp.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint, EL1 5-key PAC passes without Gunyah trap, SMP scheduling is stable, and SCMI cpufreq scales cleanly.

### Current limits {#cpu-limits}

- Interactive thermal/governor tuning across prolonged workloads remains ongoing.

### Next action {#cpu-next_action}

- Capture multi-core thermal and cpufreq telemetry logs across sustained macOS desktop workloads.

### Evidence {#cpu-evidence}

- `source`: [OPD2513 device tree referencing SM8850P 8-core topology, GICv3, and PSCI 1.0.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/dts/iceland.dts)
- `source`: [EL1 5-key PAC probe, LowExceptionVectorBase PSCI 0x84000009 reset, and opd\_vm\_ready guard.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/patches/xnu-12377/iceland-board-ufs-pac.patch)
- `source`: [SM8850P Oryon V3 ARM SCMI 0x13 PDP0/PDP1 cpufreq with TSENS guard and adaptive idle OPP.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/power/IcelandCpuFreqProbe.cpp)

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- 12 GB RAM \(low 0x81960000..0xff7fffff + high 0x880000000..0xaffffffff, 9 GiB window 0x8c0000000..0xb00000000\), apps-smmu@15000000 \(qcom,qsmmu-v500\), reserved-memory map from live.dts, 32-bit low-RAM UFS DMA window at 0x82900000 \(128 KiB\), fixed Low-DDR DMA arenas at 0xac000000 \(Audio\) and 0xb0000000 \(128 MiB Wi-Fi\).

### Configuration {#memory-configuration}

- dts/iceland.dts memory and reserved-memory nodes; board.toml owned\_memory\_outside\_reserved; iceland-4k-39bit-va.patch; iceland-wifi-dma-normal-nc.patch; package/common/IcelandSmmuBypass.h.

### Procedure {#memory-procedure}

- Verify every firmware/Gunyah/TZ/AOP/SMEM/splash reservation matches live.dts; keep Gunyah-safe SMMU bypass and Normal-NC DMA policies consistent across UFS, Audio, and Wi-Fi.

### Development findings {#memory-findings}

- 2026-12-01: Confirmed Gunyah EL2 traps direct apps-smmu@15000000 global register writes while ABL leaves UFS SID 0x60 in 32-bit bypass DMA; XNU UFS DMA runs from 0x82900000 with byte-wise IO helpers.
- 2026-12-04: Added 4K 39-bit VA support \(iceland-4k-39bit-va.patch\), shared Gunyah-safe SMMU helper \(package/common/IcelandSmmuBypass.h\), Normal-NC Wi-Fi DMA cache policy \(iceland-wifi-dma-normal-nc.patch\), and reserved Low-DDR DMA arenas in board.toml \(0xac000000 Audio + 0xb0000000 128 MiB Wi-Fi\).

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- PCIe/Wi-Fi SMMU dynamic mapping and Normal-NC DMA require continued stress testing under high throughput.

### Next action {#memory-next_action}

- Audit long-running DMA stability across concurrent UFS, Audio, GPU, and Wi-Fi transfers.

### Evidence {#memory-evidence}

- `source`: [12 GB RAM high window \(0x8c0000000 + 9 GiB\) and reserved-memory map extracted from the live 12GB+256GB OPD2513 \(upstream had the 16 GB window\).](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/dts/iceland.dts)
- `source`: [Shared SM8850P Gunyah-safe SMMU context-bank and bypass helpers.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/common/IcelandSmmuBypass.h)
- `source`: [4K page 39-bit VA address space support for SM8850P arm64e macOS 27.3.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/patches/xnu-12377/iceland-4k-39bit-va.patch)
- `source`: [Normal Non-Cacheable DMA attribute support for Peach WCN7860 rings.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/patches/xnu-12377/iceland-wifi-dma-normal-nc.patch)

## Storage and root {#storage}

`device-verified`

Components: `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- UFS 4.1 ufshc@1d84000 \(VER=0x400, CAP=0xD5C7031F, MCQ=0, SPI 0x109\), ufsphy\_mem@1d80000 \(qcom,ufs-phy-qmp-v4-canoe\), SAMSUNG KLUEG4RHKF-F0H1 61853696x4096B \(upstream baseline: XBSTOR XBUSC1B2AA9TF3 124444672x4096B\), rawdump first 8 MiB LBA 49736..51783, dedicated 84.000 GiB sda16 unixnu partition LBA 39833595..61853690 \(plan-B dual boot\).

### Configuration {#storage-configuration}

- UEFI Opd2513UfsLogDxe + XNU iceland-board-ufs-pac.patch + iceland-ufs-part-read.patch + IcelandUfs.cpp / IcelandSourceStorage.cpp built via scripts/build-iceland-source-storage.py \(TARGET\_OS\_OSX=1 IOBlockStorageDevice ABI\).

### Procedure {#storage-procedure}

- Real-device full-6subsys-v15 unattended boot on the 16GB+512GB baseline mounting OS/SystemOS/App + persistent APFS Data on 300 GiB sda16 unixnu partition; the 12GB+256GB adaptation follows the same flow on the 84 GiB plan-B unixnu partition.

### Development findings {#storage-findings}

- 2026-12-01: \(upstream\) 2 consecutive unmanned UEFI UFS 4.1 write/reset/readback rounds passed; non-destructive F2FS resize created 300.000 GiB sda16 unixnu partition \(LBA 45801216..124444415\).
- 2026-12-13: \(adaptation\) 256GB unit has no room for a 300 GiB partition; plan-B dual boot shrinks Android userdata to 135 GiB and creates 84 GiB unixnu \(LBA 39833595..61853690\), matching adapted/gpt-plan-B \(primary+backup GPT CRC-verified\).
- 2026-12-13: board.toml \[payload\] dram\_size=0x240000000 added \(ADT build-time check of the 9 GiB high window\) and \[payload.runtime\] gpu\_addon=false set for the first-boot milestone \(upstream NativeMetal has no A840 yet\); the plan-B LBAs in board.toml were already covered by the 2026-12-13 adaptation entry.
- 2026-12-13: build-iceland-source-storage.py dropped -Wno-unused-but-set-global \(removed from the Xcode 26 clang; CI round 3 failed on -Wunknown-warning-option for IcelandUfs.cpp\).
- 2026-12-13: IcelandSourceStorage.cpp defines the no-op sheng\_sched\_note\_gpu\_client\_thread hook: the UniXNU Adreno740 kit \(NativeAdrenoPublish runCore\) calls sheng's AMP scheduler hook which iceland does not patch in \(link fix, CI round 16\).
- 2026-12-02: Real-silicon verified on OPD2513 \(full-6subsys-v15\): IcelandUfs + IcelandSourceStorage mounted OS/SystemOS/App + persistent Data on sda16 and booted macOS 27.3 launchd/WindowServer cleanly.
- 2026-12-05: Serialized UFS heartbeat flushes with iceland\_ufs\_io\_lock, added iceland-ufs-part-read.patch for partition-backed firmware reads, and refactored build-iceland-source-storage.py to remove hardcoded workspace paths.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match inventory.
- Reads: SCSI capacity, GPT and known blocks match.
- Writes/Persistence: bounded log region and persistent APFS Data survive reboot.
- Root: OS/SystemOS/App volumes mount and launchd starts.

### Current limits {#storage-limits}

- MCQ queue path remains disabled \(legacy UTRD path used for Gunyah EL2 compatibility\).

### Next action {#storage-next_action}

- Evaluate sustained random I/O throughput and fsync latency on sda16 unixnu.

### Evidence {#storage-evidence}

- `source`: [SM8850P UFS 4.1 block driver \(Gunyah-safe, HIBERN8+SSU wake, serialized I/O lock\).](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/IcelandUfs.cpp)
- `source`: [SourceStorage volume provider mounting OS/SystemOS/App and persistent Data on sda16.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/IcelandSourceStorage.cpp)
- `source`: [Portable archive wrapper delegating to package/build-iceland-source-storage.py.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/scripts/build-iceland-source-storage.py)
- `device`: [Real-silicon OPD2513 \(16GB+512GB baseline\): IcelandUfs + IcelandSourceStorage mounted 300 GiB sda16 unixnu volumes and booted macOS 27.3 WindowServer with zero panics.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/evidence/full-6subsys-v15-boot.log)
  Command: <code>probes/ufs_log_loop.py loop build/guardian_macos_full_boot.img --label full-6subsys-v15 --rounds 1</code>. Revision: `29df95c0d7020fb5546a12851cb09461046d2e98`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- 9800000.qcom,mdss\_mdp \(DPU 13.0\), dual-DSI panel XN251\_P\_D\_A0024\_vid \(3392x2400 @ 120 Hz, PanelID 0x00AC8000\), cont\_splash\_region 0xfc800000 \(43 MiB\), dual KTZ8869 I2C backlight controllers on QUP3 SE1/SE2 \(0x11, max 4095\).

### Configuration {#display-configuration}

- NativeLegacyDisplay \(26C5035r PAC vtable bound via legacy-display-26C5035r.json\) + IcelandLegacyDisplayProbe.cpp + IcelandDpuDirect.cpp \(dpu-direct=1 zero-copy direct scanout + vsync-lock\) + IcelandBacklight.cpp \(AppleARMBacklight dual KTZ8869\) + dyld 8-bit BGRA text\_fixups.

### Procedure {#display-procedure}

- Real-device full-6subsys-v15 unattended boot on OPD2513 \(NativeLegacyDisplay + WindowServer 3392x2400\) followed by DPU 13.0 direct scanout and dual KTZ8869 backlight integration.

### Development findings {#display-findings}

- 2026-12-02: Real-silicon verified on OPD2513 \(full-6subsys-v15\): 3392x2400 NativeLegacyDisplay + NativeGOPPresenter + WindowServer 8-bit BGRA presentation active with zero faults.
- 2026-12-06: Implemented SM8850P DPU 13.0 zero-copy direct scanout \(package/IcelandDpuDirect.cpp, dpu-direct=1\) with Display SMMU context bank mapping and vsync-lock support, plus dual KTZ8869 I2C backlight control \(package/power/IcelandBacklight.cpp\).
- 2026-12-13: build-iceland-legacy-display.py dropped -Wno-unused-but-set-global \(Xcode 26 clang removed the option\).
- 2026-12-13: package/legacy-display-26C5035r.json gained the \_native\_legacy\_relbufinfo\_notify\_dispatch binding \(0xfffffe000ac2e780\) that sheng's ABI JSON has; the generated NativeLegacyDisplay referenced it and the link failed without it \(CI round 16\).

### Completion criteria {#display-completion}

- A known frame appears with correct 3392x2400 geometry and colors, WindowServer presents smoothly via DPU direct scanout, and macOS brightness controls drive dual KTZ8869 backlights.

### Current limits {#display-limits}

- Extended interactive DPU vsync-lock and 120 Hz frame-pacing verification logs pending archival.

### Next action {#display-next_action}

- Archive dedicated DPU 13.0 direct scanout + KTZ8869 backlight runtime verification log.

### Evidence {#display-evidence}

- `source`: [SM8850P DPU 13.0 zero-copy direct scanout and vsync-lock implementation.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/IcelandDpuDirect.cpp)
- `source`: [3392x2400 NativeLegacyDisplay probe and DPU direct scanout integration.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/IcelandLegacyDisplayProbe.cpp)
- `source`: [Portable archive wrapper delegating to package/build-iceland-legacy-display.py.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/scripts/build-iceland-legacy-display.py)
- `device`: [Real-silicon OPD2513: 3392x2400 NativeLegacyDisplay + WindowServer presentation active without faults.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/evidence/full-6subsys-v15-boot.log)
  Command: <code>probes/ufs_log_loop.py loop build/guardian_macos_full_boot.img --label full-6subsys-v15 --rounds 1</code>. Revision: `29df95c0d7020fb5546a12851cb09461046d2e98`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Touch IC novatek,nf\_nt36536 on 1a80000.spi \(qupv3\_4\_geni\_se@1ac0000, SPI IRQ 856, GPIOs 48..51 with SM8850P EGPIO\_ENABLE BIT\(12\) + IRQ 158\) + FW\_NT36536\_HUAXING.img; USB-C DWC3 dwc3@a600000 \(AppleUSBXDCI + AppleUSBXHCI, SPI IRQ 0x85, orient GPIO 60\).

### Configuration {#input-configuration}

- PIO/FIFO QcomGeniSpi + IcelandNvtProtocol \(verified NT36536 register map 0x130900 / 0x1FC825 / 0x1FCC30..0x1FCC80 / 0x1FB532\) + NativeHidInput/NativeHidTouch \(76 IOHIDDevice PAC bindings\); IcelandDwc3 \(299 AppleUSBXDCI/XHCI PAC bindings with USB30\_PRIM GDSC 0x39004 + clocks guard\).

### Procedure {#input-procedure}

- Real-device full-6subsys-v14 &amp; full-6subsys-v15 unattended boots on OPD2513 \(touch=4, touch-hid=1, offline-hid-input=1, usb=2\).

### Development findings {#input-findings}

- 2026-12-02: Real-silicon verified on OPD2513 \(full-6subsys-v15\): NT36536 identified \(id=15 0e 00 23 65 03 cascade=1\), firmware downloaded on att=1 polls=1 with 100% HW CRC match \(crcf=0x00, ilm=68d95ad2/68d95ad2, dlm=d654612f/d654612f, rst=a0, evbuf=0x130900, ver=0x15, max=33920x24000, txrx=60x40\), READY scanning, AppleUserHIDEventDriver bound to NativeHidInput &amp; NativeHidTouch \(start\(IOHIDInterface\) ok\); DWC3 USB-C verified \(gdsc=\(1,1\), clks=\(1,1,1\), GSNPSID=0x33313130, AppleUSBXDCI/XHCI loaded, READY stage=12, device role active cable\(true\)=0x8, live SOF ticking\).
- 2026-12-06: Added NT36536 HID event reporting refinements \(IcelandHidProbe.cpp / IcelandTouchProbe.cpp\) and DWC3 USB-C host/device role fixes \(IcelandDwc3.cpp / IcelandUsbProbe.cpp\), and made build\_touch.py macOS SDK path env-overridable via ICELAND\_MACOS\_SDK.
- 2026-12-13: build\_touch.py stages TargetConditionals.h/Availability\*.h and IOKit/graphics/IOGraphicsTypes.h from the Xcode SDKs \(iphoneos/macosx via xcrun, plus a glob over /Applications/Xcode\*.app\) before compiling ShengHidInput NativeHidInput.cpp: the CI build fakeroot does not carry these SDK-only headers.

### Completion criteria {#input-completion}

- Touches map to the 3392x2400 display, hardware buttons work, and USB-C XDCI/XHCI operates macOS desktop peripherals.

### Current limits {#input-limits}

- USB-C dual-role hot-swap edge cases and high-res multi-touch gestures continue to be refined during desktop testing.

### Next action {#input-next_action}

- Verify sustained USB-C hub/HID hot-plug and multi-touch gesture stability in interactive desktop sessions.

### Evidence {#input-evidence}

- `source`: [NT36536 PIO/FIFO SPI touch + NativeHidInput IOHIDDevice \(76 PAC bindings\) prelinked cleanly.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/touch/IcelandTouchProbe.cpp)
- `source`: [SM8850P DWC3 AppleUSBXDCI+XHCI \(299 PAC bindings\) with USB30\_PRIM GDSC/clock guards prelinked cleanly.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/usb/IcelandDwc3.cpp)
- `device`: [Real-silicon OPD2513: NT36536 id=15 0e 00 23 65 03 cascade=1, FW download rc=0 att=1 polls=1 crcf=0x00 ilm=68d95ad2/68d95ad2 dlm=d654612f/d654612f rst=a0 evbuf=0x130900 ver=0x15 max=33920x24000, AppleUserHIDEventDriver start\(IOHIDInterface\) ok; DWC3 GSNPSID=0x33313130 AppleUSBXDCI/XHCI READY stage=12 with live SOF ticking.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/evidence/full-6subsys-v15-boot.log)
  Command: <code>probes/ufs_log_loop.py loop build/guardian_macos_full_boot.img --label full-6subsys-v15 --rounds 1</code>. Revision: `29df95c0d7020fb5546a12851cb09461046d2e98`.

## GPU {#gpu}

`device-verified`

Components: `AdrenoFirmware`, `AdrenoPM4`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 840 real silicon \(chip\_id 0x44050a31, gen8\_2\_1, 18 MiB GMEM, 6 CCUs, 3 slices, qcom,kgsl-3d0@3d00000, kgsl-smmu@3da0000\), local stock gen80200\_&\#123;gmu.bin,sqe.fw,aqe.fw,zap.mbn&\#125;; UniXNU/NativeMetal \(A8XX register/bitfield/pipeline support, zero Vulkan/Turnip/LLVM\).

### Configuration {#gpu-configuration}

- libAdreno740.a built via scripts/build-iceland-adreno840.py \(AGXAccelerator ABI v2, MetalPluginName=NativeAdrenoMetal, ICELAND\_GPU\_FW\_DIR local firmware input\) + arm64e NativeAdrenoMetal.bundle.

### Procedure {#gpu-procedure}

- Real-device full-6subsys-v13 &amp; full-6subsys-v15 unattended boots on OPD2513 \(iceland-gpu=11, gpu-metal=1, gpu-addon=1, gpu-bundle-system=1\) + cargo test \(27/27 passed\).

### Development findings {#gpu-findings}

- 2026-12-02: Real-silicon verified on OPD2513 \(full-6subsys-v13 &amp; v15\): Adreno 840 KMD passed 34/34 submissions \(chip\_id=0x44050a31, gmu=0x50030027, slices=0x7, zap auth=0\), published AGXAccelerator \(MetalPluginName=NativeAdrenoMetal\); macOS 27.3 WindowServer and Installer Progress rendered through NativeAdrenoMetal.bundle and retired fence=7 cleanly \(sub=7 ret=7, opens=5, grants=3, zero hangs/faults, zero Vulkan/Turnip/LLVM\).
- 2026-12-06: Added level gpuIrq storm guard, Adreno 840 DCVS + TSENS awareness, A840 coherence probe, dynamic GPU DDR BW scaling + 160 MHz desktop idle power-save, and 45s boot boost before idle power-save in package/adreno840/IcelandGpuPower.cpp.
- 2026-12-13: build-iceland-adreno840.py dropped -Wno-unused-but-set-global \(Xcode 26 clang\) and pinned EXPECTED\_FIRMWARE to the 12GB+256GB unit's own gen80200 blobs \(gmu/sqe/zap differ from the 16+512 baseline\).

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, DCVS/idle power management works, and macOS WindowServer/NativeMetal renders smoothly.

### Current limits {#gpu-limits}

- Extended interactive desktop GMEM tile-mode tuning and PR \#69 A840 regression isolation remain tracked in the companion NativeMetal repo.

### Next action {#gpu-next_action}

- Continue interactive Adreno 840 GMEM tile-mode and power-efficiency tuning.

### Evidence {#gpu-evidence}

- `source`: [Adreno 840 KMD + AGXAccelerator \(MetalPluginName=NativeAdrenoMetal\) build and prelink with portable ICELAND\_GPU\_FW\_DIR resolution.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/build-iceland-adreno840.py)
- `source`: [Adreno 840 GMU/HFI bring-up, DCVS, coherence probe, gpuIrq guard, 45s boot boost, and 160 MHz idle power-save.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/adreno840/IcelandGpuPower.cpp)
- `device`: [Real-silicon OPD2513: KMD 34/34 ok \(chip\_id 0x44050a31\) + WindowServer &amp; Installer Progress NativeMetal rendering retired fence=7 \(sub=7 ret=7, opens=5, grants=3, zero hangs/faults\).](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/evidence/full-6subsys-v15-boot.log)
  Command: <code>probes/ufs_log_loop.py loop build/guardian_macos_full_boot.img --label full-6subsys-v15 --rounds 1</code>. Revision: `29df95c0d7020fb5546a12851cb09461046d2e98`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- PCIe0 pcie@1c00000 -&gt; qcom,cnss-peach WCN7860 hw2.0 \(17cb:110e, WLAN\_EN=GPIO 16, PERST\#=GPIO 102, CLKREQ\#=GPIO 103\); Bluetooth qcom,wcn786x on qcom,qup\_uart@1994000 \(QUP3 SE5, GPIOs 24..27, /dev/cu.BLTH + BlueTool\); shared WCN 6-rail RPMh VRM + pmh0104 GPIO5 power sequencer.

### Configuration {#network-configuration}

- IcelandWifiRuntime.cpp + IcelandWifiNet.cpp + IcelandWifiPcie.inc / IcelandWifiPower.inc / IcelandWifiDma.inc / IcelandPciePhyTable.h / IcelandWifiPbkdf2.h + Ath12kWifi + ShengEthernet.cpp \(en0, 26C5035r net-ether ABI\) + IcelandBluetoothProbe.cpp + QcaBluetooth qbt\_tty.c \(/dev/cu.BLTH\).

### Procedure {#network-procedure}

- Real-device full-6subsys-v15 unattended boot on OPD2513 \(wifi=2, bt=2\), followed by WCN7860 Phases 1-4 runtime, SMMU/Normal-NC DMA, and shared WCN RPMh power integration.

### Development findings {#network-findings}

- 2026-12-02: Real-silicon verified on OPD2513 \(full-6subsys-v15\): Wi-Fi PCIe0 RC 17cb:0123 brought up with GDSC/clocks/PIPE active; Bluetooth QUP3 SE5 HS-UART PIO ready \(fw=0x00000206, proto=2\), /dev/cu.BLTH registered \(rc=0\), bluetooth tty power=1.
- 2026-12-04: Refactored IcelandWifiProbe.cpp into modular IcelandWifiRuntime.cpp + IcelandWifiNet.cpp + IcelandWifiPcie.inc/Power.inc/Dma.inc + IcelandPciePhyTable.h + IcelandWifiPbkdf2.h covering WCN7860 Phases 1-4 \(QMP Gen3x2 PHY table, 6-rail RPMh power, Normal-NC 4K DMA/MRRS, Ath12kWifi mission mode, association event patch, and en0 interface\); expanded IcelandBluetoothProbe.cpp with pmh0104 GPIO5 + shared WCN RPMh power sequencing.
- 2026-12-13: build\_wifi.py added -Wno-missing-field-initializers: the pinned Ath12kWifi headers gained rx\_packet\_ex in nw\_wifi\_events and Xcode 26 clang with -Werror rejected the shorter aggregate initializer in IcelandWifiRuntime.cpp \(CI round 14\).
- 2026-12-13: IcelandWifiNet.cpp scan-multiple names offset now follows WifiScan.h at compile time \(SHENG\_WIFI\_SCAN\_MULTIPLE\_CHANNELS + SHENG\_WIFI\_SCAN\_CHANNELS\_READ \* SHENG\_WIFI\_SCAN\_CHANNEL\_ENTRY, 64-aligned\): sheng raised CHANNELS\_READ to 128 so the request copy \(2068 B\) outgrew the former hardcoded 0x600 \(1536 B\) and the static\_assert failed \(CI round 15\).

### Completion criteria {#network-completion}

- Wi-Fi PCIe enumeration/association/data path and Bluetooth /dev/cu.BLTH HCI pass reliably on real hardware.

### Current limits {#network-limits}

- Ath12kWifi objects are supplied externally via ICELAND\_ATH12K\_OBJS\_DIR or UNIXNU\_OUT; full Wi-Fi/BT interactive soak tests remain ongoing.

### Next action {#network-next_action}

- Archive end-to-end Wi-Fi association throughput and Bluetooth HCI pairing logs on OPD2513.

### Evidence {#network-evidence}

- `source`: [Modular SM8850P PCIe0 + QMP PHY + SMMU + WCN7860 \(17cb:110e\) Ath12kWifi runtime.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/wifi/IcelandWifiRuntime.cpp)
- `source`: [Wi-Fi networking, WPA2/PBKDF2 handshake, and en0 data path integration.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/wifi/IcelandWifiNet.cpp)
- `source`: [SM8850P QUP3 SE5 PIO UART + /dev/cu.BLTH + pmh0104 bt\_en driver.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/bluetooth/IcelandBluetoothProbe.cpp)
- `source`: [macOS 27.3 IOEthernetController/IOEthernetInterface PAC-bound network interface.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/ShengEthernet.cpp)
- `device`: [Real-silicon OPD2513: PCIe0 RC 17cb:0123 + GDSCs + clocks + PIPE active; QUP3 SE5 UART PIO ready \(fw=0x206, proto=2\) + /dev/cu.BLTH registered + bluetooth tty power=1.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/evidence/full-6subsys-v15-boot.log)
  Command: <code>probes/ufs_log_loop.py loop build/guardian_macos_full_boot.img --label full-6subsys-v15 --rounds 1</code>. Revision: `29df95c0d7020fb5546a12851cb09461046d2e98`.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- SM8850P ADSP \(remoteproc-adsp@03000000, SMEM 0x81d00000, IPCC 0x01106000 SPI 0xf6, adspslpi 0xa1400000\) + 6x NXP tfa9866 speaker amps on i2c@a80000 &amp; i2c@1a8c000 + macOS CoreAudio ShengAudio.driver.

### Configuration {#audio-configuration}

- IcelandAdspFirmware.c + IcelandAdspProbe.cpp + IcelandAudioProbe.cpp \(PRIMARY\_TDM\_RX\_0 12.288 MHz 8x32b, 2-stage 95 Hz HPF + 150 Hz bass EQ\) + IcelandTfa98xx.c \(6x TFA9866 init + 4-step DAPM\) + ShengAudioService.cpp.

### Procedure {#audio-procedure}

- Real-device full-6subsys-v15 unattended boot on OPD2513 \(adsp=2, audio=3\), followed by 6-speaker PRIMARY\_TDM\_RX\_0 and TFA9866 DAPM playback bring-up.

### Development findings {#audio-findings}

- 2026-12-02: Real-silicon verified on OPD2513 \(full-6subsys-v15\): ADSP SMEM/CMDDB/GLINK ready \(smem\_part=0, items=0x10c, rsc\_drv=0x00040300, GLINK tx=0x19d060\(16384\)\); ShengAudio IOKit service published \(postRc=0, 48kHz stereo HAL ready\); all 6 real NXP TFA9866 speaker amps ACKed and identified \(mask=0x3f, revs=9866x6\); coreaudiod running cleanly.
- 2026-12-05: Added BSD VFS ADSP firmware loader \(IcelandAdspFirmware.c\), full 6-speaker PRIMARY\_TDM\_RX\_0 \(12.288 MHz 8x32b\) AudioReach routing, TFA9866 factory init + 4-step DAPM sequence, and 2-stage speaker protection/EQ filter \(95 Hz Butterworth HPF + 150 Hz bass warmth EQ\).
- 2026-12-13: build\_audio.py dropped -Wno-unused-but-set-global \(Xcode 26 clang removed the option\).
- 2026-12-13: touch/build\_touch.py stages TargetConditionals.h/Availability\*.h and IOKit/graphics/IOGraphicsTypes.h from the Xcode SDKs \(iphoneos/macosx via xcrun, plus a glob over /Applications/Xcode\*.app\) before compiling ShengHidInput NativeHidInput.cpp: the CI build fakeroot does not carry these SDK-only headers.

### Completion criteria {#audio-completion}

- 6-speaker CoreAudio HAL playback and capture routes function cleanly without distortion or ADSP timeouts.

### Current limits {#audio-limits}

- Microphone capture path and multi-channel spatial calibration remain future improvements.

### Next action {#audio-next_action}

- Archive audio playback verification log and evaluate capture routing.

### Evidence {#audio-evidence}

- `source`: [SM8850P ADSP/GLINK + PRIMARY\_TDM\_RX\_0 6-speaker playback + 2-stage HPF/EQ + ShengAudioService integration.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/audio/IcelandAudioProbe.cpp)
- `source`: [BSD VFS ADSP firmware image loader for SM8850P.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/audio/IcelandAdspFirmware.c)
- `source`: [6x NXP TFA9866 I2C amplifier initialization and 4-step DAPM control.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/audio/IcelandTfa98xx.c)
- `device`: [Real-silicon OPD2513: ADSP GLINK ready + ShengAudioService published \(postRc=0\) + 6/6 NXP TFA9866 speaker amps probed \(mask=0x3f, revs=9866x6\).](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/evidence/full-6subsys-v15-boot.log)
  Command: <code>probes/ufs_log_loop.py loop build/guardian_macos_full_boot.img --label full-6subsys-v15 --rounds 1</code>. Revision: `29df95c0d7020fb5546a12851cb09461046d2e98`.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- PSCI 1.0 SYSTEM\_OFF / SYSTEM\_RESET \(0x84000009\), ARM SCMI PDP0/PDP1 \(0x19980000 / 0x81f08000\), SOCCP PMIC GLINK BATTMGR/UCSI \(remote-pid 0x13, IPCC client 0x0d\), SPMI arbiter@c400000 \(pmk8850 PON + pmh0101 GPIO6 buttons + pmh0104 GPIO5 bt\_en\), dual KTZ8869 backlight, dual SC8547D + WCD939x DPDM SuperVOOC path.

### Configuration {#power-configuration}

- package/power/build\_power.py compiling IcelandPlatformPower.cpp, IcelandCpuFreqProbe.cpp, IcelandBatteryProbe.cpp, IcelandButtonsProbe.cpp, IcelandWcnPower.cpp, IcelandBacklight.cpp, and IcelandSuperVooc.cpp.

### Procedure {#power-procedure}

- Build power subsystem objects into libNativeLegacyDisplay.late.a and verify PSCI reset, SCMI cpufreq, SOCCP BATTMGR telemetry, SPMI buttons, and safe SC8547D probe \(charge-pump off\).

### Development findings {#power-findings}

- 2026-12-01: Live test proved Gunyah HW WDT routes to Qualcomm 900E on OnePlus XBL; PSCI SYSTEM\_RESET \(0x84000009\) reliably returns to Android \_b.
- 2026-12-06: Implemented full SM8850P power suite: native SOCCP PMIC GLINK BATTMGR \(zero timeouts, fixed prop table\) publishing AppleSmartBattery + BatteryData \(100% health, mAh units\) + SOCCP 0x300 USB-PD 9V/27W + 5A FCC; SCMI PDP0/PDP1 cpufreq with TSENS thermal guard, 45s boot boost, and adaptive idle OPP; SPMI observer hardware buttons; shared WCN 6-rail RPMh power sequencer; dual KTZ8869 AppleARMBacklight; and SuperVOOC Phase B1/B1.5/B1.6 read-only SC8547D ADC + WCD939x DPDM + VOOC PHY handshake probe \(charge-pump switching disabled for safety\).

### Completion criteria {#power-completion}

- PSCI reset/shutdown works cleanly; battery/USB-PD telemetry, cpufreq/thermal control, backlight, and hardware buttons operate reliably on macOS.

### Current limits {#power-limits}

- SuperVOOC charge-pump switching \(SC8547D reg 0x07 bit 7\) remains intentionally disabled during Phase B1.x handshake/telemetry bring-up.

### Next action {#power-next_action}

- Archive battery/cpufreq/SuperVOOC handshake runtime logs and validate safe charge-pump criteria before enabling fast-charge switching.

### Evidence {#power-evidence}

- `source`: [PSCI SYSTEM\_OFF / SYSTEM\_RESET via PE\_halt\_restart and shared power diagnostic logger.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/power/IcelandPlatformPower.cpp)
- `source`: [Native SM8850P SOCCP BATTMGR + AppleSmartBattery + BatteryData \(mAh/100% health\) + USB-PD 9V/27W + 5A FCC.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/power/IcelandBatteryProbe.cpp)
- `source`: [Dual SC8547D I2C telemetry + WCD939x DPDM switch probe + safe VOOC PHY handshake probe \(CP off\).](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/power/IcelandSuperVooc.cpp)
- `source`: [Read-only SPMI observer power/volume button driver feeding NativeHidInput.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/power/IcelandButtonsProbe.cpp)
- `source`: [Shared WCN786x 6-rail RPMh VRM sequencer and pmh0104 GPIO5 Bluetooth enable.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/power/IcelandWcnPower.cpp)
- `source`: [Dual KTZ8869 QUP3 SE1/SE2 I2C AppleARMBacklight driver.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/power/IcelandBacklight.cpp)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`, `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#packaging-inputs}

- Upstream macos-27.3-26C5035r profile \(Mac17,11 / k114cap\), bootimg v4 \(page\_size 4096, max-download-size 768 MiB\), embedded ICELANDESP FAT32 volume, APFS data.dbr \(upstream seed UUID 0D5A03BA-A045-4978-B6C0-F38FEBD8EC96; the 12GB+256GB build generates its own seed and the runtime rebinds CONFIG\_XNU\_OWNER\_DATA\_VOLUME\_UUID automatically\).

### Configuration {#packaging-configuration}

- board.toml \[payload\], \[payload.adt\], \[payload.runtime\]; 9 board patches in patches/xnu-12377/series; SoftwareAES + AppleKeyStoreState PAC bindings; Linux cross-compile arm64e + pure-Go blacktop/ipsw AEA decryption.

### Procedure {#packaging-procedure}

- ./unixnu build kernel --out &lt;out-dir&gt; &amp;&amp; build prelinked MH\_FILESET boot.img

### Development findings {#packaging-findings}

- 2026-12-01: Built 136 MiB full prelinked MH\_FILESET kernel.macho on WSL2 Linux with zero unresolved symbols; decrypted all IPSW DMGs with 100% SHA-256 match and generated verified data.dbr \(UUID 0D5A03BA-A045-4978-B6C0-F38FEBD8EC96\).
- 2026-12-04: Completed 9-patch xnu-12377 series covering UFS/PAC/PSCI, 4K 39-bit VA, early panic diagnostics, Darwin 26 lockdown sysctl, block descriptor PAC, arm64e PTMF workloop, UFS partition reads, Wi-Fi association events, and Normal-NC Wi-Fi DMA; prelinked KeyStoreProbe and SoftwareAesProbe against 26C5035r.
- 2026-12-13: Forward-ported iceland-arm64e-ptmf-workloop.patch to the current main arch series: upstream arm64e-workloop-active-eventsource.patch \(added to the arch series 2026-12-04, after the author's tree\) inserts a ptrauth discrimination block before the controlG branch, so the board patch now anchors on the controlG block itself; verified with a local simulated tree \(upstream patch then board patch applies cleanly\).

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed cleanly, payload contains all declared inputs, and boot image matches OPD2513 bootimg v4 format.

### Current limits {#packaging-limits}

- End-to-end one-shot scripts/package.sh release automation is not yet wrapped for iceland.

### Next action {#packaging-next_action}

- Add an end-to-end source packaging script once companion uefi-iceland and UniXNU-sm8850-common repos are published.

### Evidence {#packaging-evidence}

- `source`: [APFS Data seed UUID \(auto-rebound by the runtime to the locally generated seed\) and enabled source storage, legacy display, and Adreno 840 archives.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/configs/iceland_macos_defconfig)
- `source`: [9-patch SM8850P OPD2513 XNU 12377 series cleanly ordered for arm64e macOS 27.3.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/patches/xnu-12377/series)
- `source`: [AppleKeyStoreState runtime probe prelinked into libNativeLegacyDisplay.late.a.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/KeyStoreProbe.cpp)
- `source`: [26C5035r IOAESAccelerator PAC-bound SoftwareAES probe.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/package/SoftwareAesProbe.cpp)

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Phase 0 host probes \(pac\_el0\_probe, phase0\_collect.py\), Phase 2 AdvancedLogDxe + UEFI\_DRIVER logging, Phase 3 rawdump UFS persistent log loop \(LBA 49736..51783\), and archived plain-text hardware boot logs.

### Configuration {#diagnostics-configuration}

- board.toml \[payload\] tools = true; OPD2513LOG01 header in rawdump first 8 MiB; PSCI auto-return to Android \_b for ADB dd pull; iceland-early-panic-diag.patch.

### Procedure {#diagnostics-procedure}

- probes/ufs\_log\_loop.py loop &lt;boot.img&gt; --rounds 1 -&gt; automatic fastboot boot, UFS log flush, PSCI return to Android \_b, ADB dd pull and decode.

### Development findings {#diagnostics-findings}

- 2026-12-01: Archived Phase 0 baseline, 8-core EL0 PAC JSON, 2-round unmanned UEFI UFS logs, 650-line DARWINBOOT log, and Stage 3 4K MMU-ON + PSCI auto-reset boot log.
- 2026-12-02: Archived full plain-text 6-subsystem hardware verification log \(evidence/full-6subsys-v15-boot.log\) confirming zero panics, zero 900E crashdumps, and clean automatic PSCI return to Android \_b.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, matching revision, and archived plain-text evidence.

### Current limits {#diagnostics-limits}

- Latest Dec 4-6 DPU/Wi-Fi/Audio/Battery/SuperVOOC run logs have not yet been condensed and archived into evidence/.

### Next action {#diagnostics-next_action}

- Archive condensed plain-text logs for DPU direct scanout, Wi-Fi association, 6-speaker audio, and SOCCP battery/SuperVOOC telemetry.

### Evidence {#diagnostics-evidence}

- `source`: [Implemented OPD2513LOG01 XNU rawdump writer, panic dump, and PSCI auto-reset loop.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/patches/xnu-12377/iceland-board-ufs-pac.patch)
- `device`: [Full plain-text unattended hardware boot log verifying storage, display, Adreno 840/NativeMetal, NT36536 touch, DWC3 USB-C, ADSP/6x TFA9866 audio, PCIe0 Wi-Fi, and QUP3 SE5 Bluetooth.](https://github.com/liuliujustin8-ly/UniXNU-iceland/blob/530a80913e47de1e11534813a21eb8697a9f9e50/evidence/full-6subsys-v15-boot.log)
  Command: <code>probes/ufs_log_loop.py loop build/guardian_macos_full_boot.img --label full-6subsys-v15 --rounds 1</code>. Revision: `29df95c0d7020fb5546a12851cb09461046d2e98`.

</div>
