# Xiaomi Redmi Note 3 \(Kenzo\) Snapdragon 650

[CodeDevB7/UniXNU-kenzo](https://github.com/CodeDevB7/UniXNU-kenzo)

<div v-pre>

Xiaomi Redmi Note 3 \(kenzo\) Snapdragon 650 porting record.

Source record: [porting.toml](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/porting.toml), `3c9a028716d8010d694b776c4ef7300f9cb5fde4`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`, `RamBlock`, `GopFramebuffer`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Xiaomi Redmi Note 3, codename kenzo; Qualcomm MSM8956; selected profile ipados-17.7.11-21H461.
- Shared SoC feed points to CodeDevB7/UniXNU-msm8956-common at d6845aea8fc3e5c14993b269fcca92927e85fb45, corrected from the connected device's active FDT.

### Configuration {#configuration-configuration}

- board.toml selects ArmDTPlatform, ArmCpu, SoftwareAES, XnuPrelink and DarwinBoot; kenzo\_defconfig; SoC and OS config fragments; ordered arch, SoC, OS and device patch series.
- \[package\] unixnu is ../UniXNU and \[package.defconfig\] maps ipados-17.7.11-21H461 to kenzo\_defconfig.
- \[bootimg.image\] defines base=0x80000000, pagesize=2048, offsets; duplicate \[\[bootimg.dtb\_node\]\] for splash\_region was removed because Resources/DTBs/kenzo.dtb already contains /memory/splash\_region@83000000.
- Workflows pin upstream UniXNU/UniXNU at c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c \(ArmCpu@3c8744fc, ArmDTPlatform@8491e986, AppleKeyStoreState@25b0619f, DarwinBoot@e27fa7b0, GopFramebuffer@9c23b508, RamBlock@847e7207, SoftwareAES@f0a74896\) and board.toml enables boot-payload-release=1.

### Procedure {#configuration-procedure}

- Resolve board configuration from the UniXNU checkout with unixnu status -D UniXNU-kenzo.
- Run scripts/package.sh --check --os ipados-17.7.11-21H461 from the device repository after required local sources are available.
- Use .github/workflows/dts-adt.yml \(ubuntu-latest\) to compile the board DTS and generate the ADT; use kernel.yml \(macos-15 default, macos-26 selectable\) for the kernel build.

### Development findings {#configuration-findings}

- The current repository uses format 2 and the shared SoC feed; the older handoff's build workflow description predates the current package interface.
- The package script previously stopped immediately because \[package\].unixnu was absent; after recording the path and profile-to-defconfig mapping, host preflight resolved kenzo\_defconfig and all 59 patches.
- The extracted 86-DTB QCDT set contains reference roots only, but a live device-tree capture now identifies the bootloader-populated MSM8956 MTP tree and matching reference selector DTB 0.
- The kernel-only macOS workflow checks out UniXNU at c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c \(bumped from c34f018aafd6befd5dc93c05a8dccd5bdce6724b across kernel.yml, dts-adt.yml, and data-seed.yml\) and uploads the kernel binary and redacted text logs. Its pre-build helper removes only the optional Sheng PMGR probe hunk from the generic boot-progress patch, applies armcpu-gicv2.patch, and adds an XNU-10063 fallback defining VNODE\_LOOKUP\_NOFOLLOW\_ANY as VNODE\_LOOKUP\_NOFOLLOW in AppleKeyStoreState headers.
- Moved dts-adt.yml to ubuntu-latest \(instant DTC/ADT builds without consuming macOS runner capacity\) and switched kernel.yml/data-seed.yml default runner to macos-15 \(Apple Silicon, Xcode 26.0.1, with macos-26 selectable via workflow\_dispatch and -Wno-unknown-warning-option guarding -Wno-unnecessary-virtual-specifier\); CI runs 53300014362 \(kernel.macho on macos-15, 6m13s, commit 7437d06\) and 53299280467 \(kenzo.adt on ubuntu-latest, 19s, commit 5265aa7\) both succeeded, and companion uefi-kenzo@ab342e4 synced to UniXNU@c2ed8a2608a9 \(DarwinBoot@e27fa7b0\).
- Added root BSD-2-Clause-Patent LICENSE \(matching upstream UniXNU/UniXNU\) and SPDX-License-Identifier headers across scripts, DTS, and patches.
- Run 43170315275 completed successfully on macOS. The final build and prelink produced kernel.macho with SHA-256 43bad77f58e9a3582f330ebb3c70ad4b48d0c350188d17c2bd38ed8454b7650f. The bootstrap pass first reported unresolved mockfs symbols before the configured archive build; the later main kernel link succeeded.
- Updated board.toml with verified bootimg parameters \(base 0x80000000, pagesize 2048, offsets\) and removed the duplicate splash\_region dtb\_node after fdtput -c returned FDT\_ERR\_EXISTS on stock kenzo.dtb; UEFI firmware build and unixnu bootimg round-trip verify\(\) passed in CI run 45101031181.
- Updated board.toml \[payload\] kernel\_args \(memorystatus\_log\_level=3, boot-payload-release=1\), text\_fixups \(\#1-\#9: CoreImage OpenGL NULL + datamigrator\), owned\_memory\_size=0x52000000 \(1,312 MiB contiguous RAM, eliminating jetsam VMPAGESHORTAGE with 140 concurrent processes verified on Kenzo\), and \[adt\] \(artwork-display-gamut='sRGB', thin-bezel=1, sleep-disabled=1, kern.maxvnodes=16384, buttons\) for Stage 3 iPadOS 17.7.11 bring-up.

### Completion criteria {#configuration-completion}

- The pinned SoC source resolves; package preflight writes the selected configuration and patch resolution completes for the selected OS profile.

### Current limits {#configuration-limits}

- Package preflight, patch resolution, standalone DTS-to-ADT generation, kernel compilation/prelink, UEFI FD build, and UEFI-only boot.img packaging are host/CI-verified. Re-verification on physical Kenzo after bumping UniXNU to c2ed8a2608a9 is pending.

### Next action {#configuration-next_action}

- Verify updated kernel.macho and kenzo.adt built against UniXNU@c2ed8a2608a9 via temporary fastboot boot on physical Kenzo.

### Evidence {#configuration-evidence}

- `source`: [Root BSD-2-Clause-Patent license matching upstream UniXNU/UniXNU.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/LICENSE)
- `source`: [Format 2 board selection, package path/defconfig mapping, and boot-payload-release=1.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/board.toml)
- `source`: [Pinned MSM8956 shared SoC feed at d6845aea8fc3e5c14993b269fcca92927e85fb45.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/feeds.toml)
- `source`: [Local extracted roots identify Qualcomm reference platforms only; the live device FDT selector matches extracted DTB 0.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-dtb-inventory.md)
- `source`: [Local XNU patching needed a Sheng-only hunk workaround; builds on /mnt/c failed during atomic header replacement, and the ext4 retry was interrupted before completion.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-local-kernel-attempt.md)
- `source`: [Pre-build helper removes only the optional Sheng PMGR progress hunk and fails if its recognized layout changes.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/scripts/prepare-kernel-patches.py)
- `source`: [Compiles Kenzo DTS and generates the OS-specific ADT on macOS Actions using UniXNU@c2ed8a2608a9 and the pinned SoC feed.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/.github/workflows/dts-adt.yml)
- `source`: [Reusable macOS workflow provides a kernel-only build with redacted text logs and no image artifacts.](https://github.com/UniXNU/UniXNU/blob/c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c/.github/workflows/macos.yml)
- `host`: [Historical pass on WSL/Linux against SoC pin 894aea231e7ac7133b2947777b2dbc89bdd4c6aa \(not the corrected current pin\): wrote config for kenzo\_defconfig, extracted profile IPSW inputs, resolved 59 patches. UniXNU source revision 5a00e20157f3975d155f13ced7593347f9f5bf73.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-package-check.md)
  Command: <code>bash scripts/package.sh --check --os ipados-17.7.11-21H461</code>. Revision: `b9280aaa8c6f7fd2622bdc0b28aea8b9c35438a7`.
- `host`: [DTS compiled and generated a 12,888-byte ADT on WSL/Linux against the earlier SoC revision 894aea231e7ac7133b2947777b2dbc89bdd4c6aa; this does not validate the corrected current pin or verify UEFI/device boot. SoC revision 894aea231e7ac7133b2947777b2dbc89bdd4c6aa; UniXNU revision 5a00e20157f3975d155f13ced7593347f9f5bf73.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-adt-preflight.md)
  Command: <code>dtc -I dts -O dtb -i &lt;msm8956 DTSI&gt; -o /tmp/kenzo-hardware.dtb dts/kenzo.dts; python3 scripts/make-adt.py --dtb /tmp/kenzo-hardware.dtb --os-profile profiles/os/ipados-17.7.11-21H461/profile.toml --board ../UniXNU-kenzo/board.toml --output /tmp/kenzo.adt</code>. Revision: `b9280aaa8c6f7fd2622bdc0b28aea8b9c35438a7`.
- `host`: [Package check passed with bootimg image parameters and splash DTB node: 59 patches, configuration kenzo\_defconfig, OS profile 21H461.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-13-bootimg-package-check.md)
  Command: <code>bash scripts/package.sh --check --os ipados-17.7.11-21H461</code>. Revision: `dbdc31a1fcbf10ebb7db504806a4cedd9a6a12e3`.
- `host`: [CI run 45101031181 passed: SILICIUM\_UEFI.fd \(3,145,728 bytes, SHA-256 b8e8431502c4d5a6bd03bbfec352052ec3ad223f03a03023baad1308c0c2f414\) and kenzo-uefi-only-boot.img \(507,904 bytes, SHA-256 7b3e28d032c51335766d214c6d7221233f26a2333695cfc3b72cf050f1fb91e3\) verified.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-24-uefi-firmware-build.md)
  Command: <code>./unixnu build firmware -D ../device --uefi ../uefi-kenzo --target DEBUG; ./unixnu bootimg -D ../device --uefi ../uefi-kenzo --dtb ../uefi-kenzo/Resources/DTBs/kenzo.dtb --ramdisk none --target DEBUG -o ../kenzo-uefi-only-boot.img</code>. Revision: `6be596960f543c903290a487a95b49c531123de7`.

## Firmware and boot {#firmware}

`device-verified`

### Hardware and dependencies {#firmware-inputs}

- Kenzo stock Android boot image and extracted device-tree data are present in the sibling kenzo-dump directory.
- CodeDevB7/uefi-kenzo \(commit dc84ec0fd17f0429b06bda01b123898beeb5b862\) implements Platforms/Xiaomi/kenzoPkg directly on microsoft/mu\_basecore \(release/202608\) with PeilessSec, KenzoPlatformLib, KenzoSimpleFbDxe, KenzoFbSerialPortLib, KenzoArchTimerCounterLib, KenzoPlatformBootManagerLib, BootShim.S, Resources/Configs/kenzo.toml, and verified kenzo.dtb.

### Configuration {#firmware-configuration}

- board.toml configures \[firmware\] with dsc = 'Platforms/Xiaomi/kenzoPkg/kenzo.dsc', fd = 'Build/kenzoPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd', base = 0x9FC00000, size = 0x300000.
- kenzo.dsc configures GICv2 \(0x0B000000/0x0B002000\), verified Kenzo Arch Timer PPIs \(17, 18, 19, 20\) with KenzoArchTimerCounterLib \(19.2 MHz fallback when CNTFRQ\_EL0 == 0\), DxeCpuExceptionHandlerLib, SetupBrowserDxe, PSCI reset, emulated RAM variables, UniXNUPkg, DarwinBootPkg, DiskIoDxe, and FatPkg.

### Procedure {#firmware-procedure}

- Build firmware and UEFI-only boot image via GitHub Actions \(.github/workflows/firmware.yml in CodeDevB7/uefi-kenzo\) and boot temporarily via fastboot boot \(never fastboot flash\).

### Development findings {#firmware-findings}

- Physical fastboot boot on Xiaomi Redmi Note 3 \(kenzo, serial d6a8a3b1\) succeeded with CI run 45539339069 \(commit dc84ec0fd17f0429b06bda01b123898beeb5b862\): BootShim -&gt; PeilessSec -&gt; ArmConfigureMmu -&gt; DxeCore -&gt; KenzoSimpleFbDxe -&gt; ArmCpuDxe -&gt; ArmGicV2Dxe -&gt; ArmTimerDxe -&gt; BdsDxe -&gt; UniXNU.efi \(version 0.1.0\) all ran cleanly on device.
- Resolved 6 hardware bring-up blockers: LK aboot 32-bit text\_offset overflow \(fixed to 0x80000 / image\_size=0\), TPIDRRO\_EL0 zeroing, Non-Cacheable splash mapping, AArch64 DxeCpuExceptionHandlerLib, 19.2 MHz CNTFRQ\_EL0 fallback in KenzoArchTimerCounterLib, and SetupBrowserDxe for BdsDxe FormBrowser2.
- Hardware max-download-size verified as 0x20000000 \(512 MiB\); KLZM initrd decompression in uefi-kenzo handles high-DRAM placement \(0xA0000000\) past stock aboot's 0x82000000 window.
- Documented required Adreno 510 microcode blobs \(a530\_pm4.fw, a530\_pfp.fw -&gt; a510-pm4-fw, a510-pfp-fw\) in proprietary-files.txt for boot-payload staging via DarwinBoot@e27fa7b0.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- UEFI boot, KLZM FAT32 decompression, DarwinBoot -&gt; XNU handoff, and microSD Stage 3 boot are device-verified; optional /chosen/boot-payload microcode staging via DarwinBoot@e27fa7b0 awaits on-device verification.

### Next action {#firmware-next_action}

- Keep uefi-kenzo synchronized with DarwinBoot@e27fa7b0 and validate optional boot\_files staging of a530\_pm4.fw and a530\_pfp.fw into /chosen/boot-payload \(a510-pm4-fw / a510-pfp-fw\).

### Evidence {#firmware-evidence}

- `source`: [Documented Adreno 510 PM4/PFP firmware extraction paths and /chosen/boot-payload targets.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/proprietary-files.txt)
- `source`: [Complete mu\_basecore PeilessSec kenzoPkg implementation with LK text\_offset=0x80000 BootShim, KenzoSimpleFbDxe, KenzoArchTimerCounterLib, DxeCpuExceptionHandlerLib, and SetupBrowserDxe.](https://github.com/CodeDevB7/uefi-kenzo/commit/dc84ec0fd17f0429b06bda01b123898beeb5b862)
- `device`: [Verified on physical Kenzo d6a8a3b1: booted through PeilessSec, MMU, DXE, GICv2, 19.2 MHz Timer, BDS, and rendered graphical UniXNU 0.1.0 boot menu \(1080x1920 BGRX8888\) with working countdown.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-uefi-device-boot.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v7\kenzo-uefi-only-boot.img</code>. Revision: `dc84ec0fd17f0429b06bda01b123898beeb5b862`.
- `host`: [Initial CI run 45101031181 host build verification.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-24-uefi-firmware-build.md)
  Command: <code>./unixnu build firmware -D ../device --uefi ../uefi-kenzo --target DEBUG; ./unixnu bootimg -D ../device --uefi ../uefi-kenzo --dtb ../uefi-kenzo/Resources/DTBs/kenzo.dtb --ramdisk none --target DEBUG -o ../kenzo-uefi-only-boot.img</code>. Revision: `6be596960f543c903290a487a95b49c531123de7`.
- `source`: [No public Kenzo/MSM8956 EDK2/Mu-Silicium board config was found; standalone uefi-kenzo on mu\_basecore was built instead.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-uefi-research.md)
- `device`: [Read-only aboot hash recorded.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-aboot-readonly.md)
  Command: <code>adb exec-out su -c 'dd if=/dev/block/mmcblk0p19 bs=1M status=none'</code>. Revision: `0ea480d8cd8f025754767d74cae3a83e84acf960`.
- `device`: [Recorded SBL1, TZ and HYP partition hashes; TZ exposes version TZ.BF.3.0.3-00047.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-boot-chain-readonly.md)
  Command: <code>adb exec-out su -c 'dd if=/dev/block/mmcblk0p4 bs=1M status=none'; adb exec-out su -c 'dd if=/dev/block/mmcblk0p8 bs=1M status=none'; adb exec-out su -c 'dd if=/dev/block/mmcblk0p10 bs=1M status=none'</code>. Revision: `0ea480d8cd8f025754767d74cae3a83e84acf960`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- The connected Kenzo reports six online Linux CPUs and soc\_id 266 \(MSM8956\). Its active FDT identifies MSM8956 MTP, qcom,msm-id &lt;0x10a 0&gt;, qcom,board-id &lt;8 0&gt;; these selectors match extracted DTB 0. A draft postmarketOS Kenzo DTS requests revision 1.1 instead and does not match the live tree.
- The captured active FDT reports CPU MPIDRs 0-3, 0x100 and 0x103 as CPUs; 0x101 and 0x102 are NAK placeholders.

### Configuration {#cpu-configuration}

- The shared SoC DTSI sets /cpus/timebase-frequency to 19200000, observed CPU affinity values 0-3 and 0x100/0x103, PSCI method smc, GICv2 ranges 0x0b000000/0x1000 and 0x0b002000/0x1000, and exports the controller as intc. The debug UART uses captured range 0x078b0000/0x200 and interrupt &lt;0 0x6c 0&gt;.
- The board configuration selects ArmCpu; configs/kenzo\_defconfig disables CONFIG\_XNU\_NATIVE\_PAN \(ARMv8.0-A\) and enables CONFIG\_XNU\_DT\_PANIC\_REGION=y; patches/armcpu-gicv2.patch adds MSM8956 GICv2 + Virtual Timer PPI 20 + 19.2 MHz fallback.

### Procedure {#cpu-procedure}

- Compile dts/kenzo.dts with the pinned SoC include using dtc -I dts -O dtb.
- Build kernel.macho via .github/workflows/kernel.yml and boot via temporary fastboot boot on physical Kenzo.

### Development findings {#cpu-findings}

- The active device FDT confirms MSM8956 MTP selector cells, six CPU MPIDRs \(0-3, 0x100, 0x103\), PSCI SMC, the configured GIC ranges, timer tuples and debug UART range/interrupt.
- Device-verified on physical Kenzo d6a8a3b1 \(CI run 45571373335, commit 1f9298c\): clean ARMv8.0-A + GICv2 kernel.macho \(0 PAN instructions\) booted through ArmCpu GICv2 registration, Virtual Timer PPI 20 interrupts, kernel thread scheduling \(dlil\_init, lo0\), IONVRAM, AppleImage4, AMFI, Sandbox, CoreAnalyticsHub, APFS \(v2236.140.6\), and full \_bsd\_init\(\) all the way to 'Still waiting for root device' -&gt; 'Failed to mount root device'.
- 6-Core Heterogeneous SMP device-verified on physical Kenzo d6a8a3b1 \(CI run 45580061642, commit fb7ea65f27414d1c1d90b11859962af944cf11bd\) with MAX\_CPUS=8 and MPIDR Aff1 masking: ALL 6/6 cores \(4x Cortex-A53 cpu0..cpu3 + 2x Cortex-A72 cpu4=0x100, cpu5=0x103\) came online via PSCI CPU\_ON \(SMP=5 secondary running, ST=00 07 07 07 07 07\), exchanged 235/236 zero-loss cross-cluster GICv2 SGI IPIs across all 6 cores, and ran \~400k multi-cluster PPI 20 timer IRQs.
- Rebased patches/armcpu-gicv2.patch onto upstream ArmCpu@3c8744fc1032 \(UniXNU@c2ed8a2608a9\): preserves ARMCPU\_SMP\_SLOTS=16 compatibility, forces gSpiIpi=false on GICv2 across boot and secondary start\(\)/initCPU\(\) paths so GICv3 GICD\_IROUTER \(0x6000\) is never touched inside the 4 KiB GICv2 GICD mapping, routes all SPIs via GICD\_ITARGETSR byte writes, elevates Virtual Timer PPI priority to 0x60, and guards sleep/diag/quiesce GICv3 paths.
- Added package/KenzoCpuFreq.cpp \(kenzo-cpufreq=1 read-only probe, kenzo-cpufreq=2 Nominal 1017.6/1382.4 MHz, kenzo-cpufreq=3 SAW2 VCTL 1100 mV + Turbo 1401.6/1804.8 MHz + CCI 614.4 MHz\) and fixed the ULT\_HF buck high-range setpoint bitmask \(0x9F -&gt; 0x1F\) in readBuckMv\(\).

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- All 6/6 MSM8956 cores \(4x A53 + 2x A72\) are device-verified online with PSCI CPU\_ON, GICv2 PPI 20 timer IRQs, and cross-cluster GICv2 SGI IPIs; KenzoCpuFreq \(Nominal + SAW2 VCTL Turbo\) is implemented and awaiting re-verification with the rebased ArmCpu@3c8744fc GICv2 patch.

### Next action {#cpu-next_action}

- Verify the rebased ArmCpu@3c8744fc GICv2 kernel and KenzoCpuFreq voltage/PLL scaling via temporary fastboot boot on physical Kenzo.

### Evidence {#cpu-evidence}

- `source`: [Rebased GICv2 patch cleanly targeting upstream ArmCpu@3c8744fc1032 with gSpiIpi GICv2 guard and elevated PPI timer priority.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/patches/armcpu-gicv2.patch)
- `source`: [SoC DTSI provides the timebase, interrupt-parent and exported GIC node required by the ADT generator.](https://github.com/CodeDevB7/UniXNU-msm8956-common/commit/d6845aea8fc3e5c14993b269fcca92927e85fb45)
- `source`: [The live device selector matches reference DTB 0; its source memory values are zeroed and bootloader-populated at runtime.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-dtb-inventory.md)
- `source`: [The draft Linux DTS requests MSM8956 v1.1, which differs from the live device tree revision.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-kenzo-mainline-dts.md)
- `source`: [The board DTS compiled and standalone ADT generation completed on the host; physical XNU CPU/GIC behavior remains unverified.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-adt-preflight.md)
- `device`: [Captured the running Kenzo Android FDT; root selectors match DTB 0, and CPU/GIC/PSCI/UART values ground the SoC DTS correction. This does not verify XNU boot.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-live-device-tree.md)
  Command: <code>adb exec-out su -c 'toybox tar -C /proc/device-tree -cf - .' (SELinux temporarily Permissive with user authorization, restored to Enforcing)</code>. Revision: `1ebf05c7198156efb47a25aa8b6879b9e338b374`.
- `device`: [Physical Kenzo d6a8a3b1 printed live Darwin Kernel Version 23.6.0 boot console through pmap\_startup\(\), vm\_page\_bootstrap \(37971 free / 17565 wired pages\), zone\_init, Firehose/OSLog, MIG, and entered \_PE\_init\_iokit\(\) -&gt; OSKext::updateLoadedKextSummaries\(\).](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-xnu-live-console.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v9\kenzo-xnu-console.img</code>. Revision: `3fd164b50c7f5279388c39943b885f1511690a09`.
- `device`: [Physical Kenzo d6a8a3b1 ran live IOKit kexts \(CoreAnalyticsHub::start, AppleARMBootPerf, AppleARMSFRManifest\) and revealed exact AppleARMCPU fallback panic caused by upstream ArmCpu supporting GICv3/PPI 27 only vs Kenzo GICv2/PPI 20.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-iokit-gicv2-diagnosis.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v9\kenzo-xnu-console.img</code>. Revision: `3fd164b50c7f5279388c39943b885f1511690a09`.
- `device`: [Physical Kenzo d6a8a3b1 booted clean CI-built ARMv8.0-A + GICv2 kernel.macho \(run 45571373335, SHA-256 DB5729518434E4C95750199B364919079E0AEAED38AB2402BB12BABE50A6F1C5\) through ArmCpu GICv2 + PPI 20 timer IRQs, IONVRAM, AppleImage4, AMFI, Sandbox, CoreAnalyticsHub, APFS, and \_bsd\_init\(\) all the way to 'Still waiting for root device' -&gt; 'Failed to mount root device'.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-xnu-bsd-init-root-wait.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v9\kenzo-xnu-gicv2.img</code>. Revision: `1f9298c91e9d3eab18d59ceb04b7a2719a40fef7`.
- `device`: [Physical Kenzo d6a8a3b1 brought all 4/4 Cortex-A53 cores online \(SMP=3 secondary running, STEP=07, FAIL=0, PSCI rc=0\) with 266/266 \(100% zero-loss\) cross-core GICv2 SGI IPIs and 3,026 multi-core PPI 20 timer IRQs; cpu4/cpu5 capped by BCM2837 MAX\_CPUS=4.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-smp-4core-psci-ipi.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v9\kenzo-xnu-smp.img</code>. Revision: `1f9298c91e9d3eab18d59ceb04b7a2719a40fef7`.
- `device`: [Physical Kenzo d6a8a3b1 brought ALL 6/6 cores online \(4x A53 + 2x A72: SMP=05, ST=00 07 07 07 07 07\) with zero-loss cross-cluster GICv2 SGI IPIs \(IS=0xEB, IR=0xEC\) and \~400k multi-cluster PPI 20 timer IRQs.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-6core-smp-pmgr-sdhci-probe.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v9\kenzo-xnu-stage2.img</code>. Revision: `fb7ea65f27414d1c1d90b11859962af944cf11bd`.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- The live active FDT reports /memory/reg &lt;0 0x80000000 0 0x80000000&gt;, matching the current DTS 2 GiB window; Linux reports CPUs 0-5 online.
- Analysis of kenzo-dump/iomem.txt and extracted\_dtb\_0.dtb identifies exact physical firmware carveout nodes and sizes.

### Configuration {#memory-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for memory and dma.

### Procedure {#memory-procedure}

- Follow the memory and dma stage in the porting guide and record the actual commands.

### Development findings {#memory-findings}

- The active Android FDT confirms the 2 GiB DRAM range at 0x80000000. All memory gaps in iomem.txt are reconciled to device-tree nodes: other\_ext\_region \(5M at 0x86300000\), modem\_region \(86M at 0x86c00000\), reloc\_region \(23M at 0x8c200000\), and tzapp\_region \(25M at 0x8dd00000\). Upper System RAM from 0x8f600000 to 0xffffffff \(1802 MiB\) is continuous and free.
- Recommended placement for UEFI FD \(FD\_BASE\) is in upper RAM \(e.g. 0x90000000 or 0x9fc00000\), safely above all carveouts.
- Added BSD-2-Clause-Patent SPDX header to dts/kenzo.dts and configured GPU early-boot contiguous DMA pool default at 224 MiB \(tunable via kenzo-gpu-pool-mb=&lt;0\|64..320&gt;\) within the 1,312 MiB owned\_memory\_size budget.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- DRAM carveouts, UEFI FD base \(0x9FC00000\), and 1,312 MiB owned\_memory\_size are active on device; full SMMU per-process GPU context bank isolation remains unimplemented.

### Next action {#memory-next_action}

- Audit KGSL SMMU context bank ownership under TZ.BF.3.0.3-00047 and verify DMA pool sizing under graphical workloads.

### Evidence {#memory-evidence}

- `source`: [The live device selector matches generic DTB 0; the source memory reg is zeroed and bootloader-populated at runtime.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-dtb-inventory.md)
- `device`: [Live /memory confirms the 2 GiB physical window. No reserved-memory node is exposed; UEFI carveouts remain unknown.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-live-device-tree.md)
  Command: <code>adb exec-out su -c 'toybox tar -C /proc/device-tree -cf - .' (SELinux temporarily Permissive with user authorization, restored to Enforcing)</code>. Revision: `1ebf05c7198156efb47a25aa8b6879b9e338b374`.
- `source`: [Reconciled iomem.txt and extracted\_dtb\_0.dtb carveouts: modem \(86M\), reloc \(23M\), tzapp \(25M\), other \(5M\), and free upper bank 0x8f600000-0xffffffff \(1802 MiB\).](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-13-memory-map-analysis.md)

## Storage and root {#storage}

`device-verified`

Components: `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- Qualcomm MSM8956 SDCC1 \(16 GB eMMC @ 0x07824900 / core 0x07824000\) and SDCC2 \(32 GB external microSD @ 0x07864900 / core 0x07864000\).
- PM8950 LDO11 \(2.95V VDD\) and LDO12 \(2.95V VDD-IO\) controlled via RPM-SMD rpm\_requests channel over SMEM \(0x86300000\) and APCS IPC \(0x0B011008\); TLMM\_SDC2\_HDRV\_PULL\_CTL at 0x01109000.

### Configuration {#storage-configuration}

- dts/kenzo.dts exports sdhci@7864900 \(SDCC2 microSD\) for SHNGROOT \(OS + SystemOS\) so internal eMMC Android userdata stays untouched; kenzo\_defconfig enables CONFIG\_XNU\_SOURCE\_STORAGE=y, CONFIG\_XNU\_OWNER\_ROOT\_AUDIT=y, CONFIG\_XNU\_OWNER\_ROOT\_TRUST=y, CONFIG\_XNU\_OWNER\_CACHE\_MOUNT=y, CONFIG\_XNU\_OWNER\_CACHE\_STARTUP=y, CONFIG\_XNU\_OWNER\_BOOT\_MANIFEST=y, CONFIG\_XNU\_OWNER\_UNION\_SYSTEMOS=y, CONFIG\_XNU\_NATIVE\_RAM\_BLOCK=y, and CONFIG\_XNU\_OWNER\_DATA\_MOUNT=y.

### Procedure {#storage-procedure}

- Verify SDCC1 eMMC GPT and SDCC2 microSD MBR reads via uefi-kenzo \(4c06de6/1e0f15d\), write SHNGROOT \(OS + SystemOS\) to microSD, and boot Stage 3 XNU kernel with NativeSdhciBlock + NativeRamBlock.

### Development findings {#storage-findings}

- Device-verified on physical Kenzo d6a8a3b1 \(uefi-kenzo 4c06de6, CI run 45620754645\): RPM-SMD voted PM8950 LDO11+LDO12 2.95V with clean 0x0C ACKs, TLMM\_SDC2 \(0x01109000\) switched 0x00000BDB-&gt;0x00001FE4, SDCC1 eMMC entered TRAN and read LBA 1 'EFI PART', and SDCC2 32 GB microSD entered TRAN \(RCA=0xAAAA\) and read LBA 0 MBR 55 AA.
- Device-verified Stage 3 iPadOS 17.7.11 root+SystemOS+Data mount &amp; /sbin/launchd boot \(uefi-kenzo 1e0f15d 4-bit 50 MHz High-Speed + UniXNU-kenzo 7bfc1d2\): NativeSdhciBlock read &gt;9.1M sectors \(Q8B749B\) with 0 errors \(E00\), mounted OS + SystemOS + writable 3 GiB RamSparseDisk Data \(w04C0 = 1,216 APFS writes, tx\_flush xid 44\), validated 100% of the 3.07 GiB dyld\_shared\_cache \(B0C45, X035\), completed Early boot complete, and launched 90+ iPadOS daemons through SpringBoard.
- Added self-verifying 32-bit SDHCI ADMA2 DMA \(64 KiB physically contiguous bounce buffer with LBA 0 PIO-compare self-test and automatic PIO fallback\) and SDCC2 microSD persistent Data store exports \(data-persist=1\|2\) to NativeSdhciBlock.cpp.
- Updated NativeSdhciBlock.cpp for upstream RamBlock@847e7207: implemented batched native\_ufs\_store\_readv\(\), made ml\_static\_mfree\_prepare\(\) weak for optional loader-memory release compatibility, capped fallback-init clock boosts at 25 MHz Default Speed \(never asserting 50 MHz HS without CMD6\), tracked shngImageEndLba across all SHNGROOT windows, freed failed ADMA2 descriptors immediately, cleared gKenzoSdStoreCtrl on stop\(\)/free\(\), and added -Wno-unknown-warning-option in scripts/build-sdhci-block.py for macos-15 Xcode 26.0.1.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: eMMC GPT and microSD MBR/SHNGROOT sectors read cleanly; OS/SystemOS windows stay on microSD.
- Root: the configured volume mounts and launchd starts. Persistence: writes work in the RamBlock Data volume.

### Current limits {#storage-limits}

- SHNGROOT OS+SystemOS microSD reads, 3.07 GiB dyld\_shared\_cache validation, writable RamBlock Data APFS transactions, and /sbin/launchd -&gt; Early boot complete -&gt; SpringBoard startup are device-verified; persistent microSD Data store \(data-persist=1\|2\) with native\_ufs\_store\_readv\(\) awaits on-device verification.

### Next action {#storage-next_action}

- Verify data-persist=2 and native\_ufs\_store\_readv\(\) across reboots on physical Kenzo microSD.

### Evidence {#storage-evidence}

- `device`: [Physical Kenzo d6a8a3b1 verified live RPM-SMD LDO11+LDO12 2.95V, SDCC1 eMMC LBA 1 'EFI PART', and SDCC2 32 GB microSD TRAN + LBA 0 MBR 55 AA.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-sdcc1-emmc-sdcc2-microsd-verified.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_uefi_probe\kenzo-uefi-firmware-debug\kenzo-uefi-only-boot.img</code>. Revision: `4c06de6d1198b8ca4c2ceae069d385f3f69f5e53`.
- `device`: [Physical Kenzo d6a8a3b1 mounted OS + SystemOS + writable Data \(w04C0\), validated 100% of 3.07 GiB dyld\_shared\_cache \(B0C45, Q8B749B E00\), completed Early boot complete, and ran 90+ iPadOS 17.7.11 daemons through SpringBoard.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-26-ipados-17.7.11-launchd-springboard-bringup.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v9\kenzo-xnu-stage3.img</code>. Revision: `7bfc1d2394a9145a54a6646a564ef9e990510f7c`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`, `AppleKeyStoreState`.

### Hardware and dependencies {#display-inputs}

- BOE NT35532 1080p video mode DSI panel \(1080x1920\) with continuous splash region at 0x83000000 \(40 MiB\); verified on hardware that LittleKernel activates MDP5 RGB0 \(0x01A15000\) at 0x83200000 with pitch 0x0CA8 \(1080\*3\) 24-bit packed RGB888.
- DarwinBootPkg/Driver/BootVideo.h strictly requires 32-bit PixelBlueGreenRedReserved8BitPerColor \(BGRX8888\).
- PMI8950 WLED4 backlight controller on SPMI SID 3 \(ctrl 0xD800 PPID 0x3D8, sink 0xD900 PPID 0x3D9, 2 LED strings, 12-bit 0..4095 linear brightness\) via MSM8956 SPMI PMIC Arbiter v2 \(0x0200F000 / 0x02400000 / 0x02C00000\).

### Configuration {#display-configuration}

- CodeDevB7/uefi-kenzo includes Platforms/Xiaomi/kenzoPkg/Drivers/KenzoSimpleFbDxe/KenzoSimpleFbDxe.inf in APRIORI DXE and maps 0x83000000..0x85800000 as ARM\_MEMORY\_REGION\_ATTRIBUTE\_UNCACHED\_UNBUFFERED.
- UniXNU-kenzo enables CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y, GopFramebuffer, AppleKeyStoreState, package/KenzoDisplayProbe.cpp, package/KenzoBacklight.cpp \(backlight=1\), and scripts/build-kenzo-display.py with verified 358-slot IOMobileFramebufferLegacy bindings.

### Procedure {#display-procedure}

- Build SILICIUM\_UEFI.fd via uefi-kenzo CI and kernel.macho via UniXNU-kenzo CI, then test temporary fastboot boot on physical Kenzo to verify GOP and NativeLegacyDisplay presentation.

### Development findings {#display-findings}

- Device-verified on physical Kenzo d6a8a3b1 \(CI run 45539339069, commit dc84ec0fd17f0429b06bda01b123898beeb5b862\): KenzoSimpleFbDxe cleanly reconfigured MDP5 RGB0 from 24-bit RGB888 to 32-bit BGRX8888 @ 0x83200000 and rendered the full 1080x1920 UniXNU 0.1.0 graphical boot menu.
- Device-verified LIVE iPadOS 17.7.11 graphical Apple Logo presentation on physical Kenzo d6a8a3b1 \(commit 9e61000, CI run 45799836315\): with sRGB ADT + KenzoLegacyDisplay.cpp \(portrait scaling + multi-layer compositing\) + /arm-io/gop-display + IOSurface + AppleKeyStore \(aks-sls=3\), backboardd/SpringBoard rendered and presented the real composited Apple Logo cleanly to the 1080x1920 BOE NT35532 screen \(debug text console yielded on F001+\). Added KenzoBootPolicy.c \(sheng-disable-watchdogd=1, sheng-lite=1, sirius-skip-setup=1\), text\_fixups \#5-\#9 \(CoreImage/datamigrator\), and sirius-fb-wc=1/sirius-fb-cached=1.
- Added package/KenzoSpmi.h \(SPMI PMIC Arbiter v2 helper\) and package/KenzoBacklight.cpp \(PMI8950 WLED4 12-bit brightness + FadePeriod timer impersonating AppleARMBacklight, gated by backlight=1\).
- Updated KenzoDisplayProbe.cpp and KenzoLegacyDisplay.cpp for upstream GopFramebuffer@9c23b508 \(6-arg native\_legacy\_gpu\_offer plus native\_legacy\_gpu\_bind/native\_legacy\_gpu\_delivered hooks\), fixed KenzoLegacyDisplay resource leaks \(shadow/directPages/mdpMap/directSlots/surfaceMapCache\) and unretired swap error paths in kickOnce\(\), fixed KenzoBacklight atomic lastActiveLevel access and free\(\) timer/workLoop cleanup, added all GPU/SPMI headers to scripts/build-kenzo-display.py build-report.json, and added -Wno-unknown-warning-option for macos-15 Xcode 26.0.1.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- UEFI GOP 32-bit BGRX8888 scanout, XNU NativeLegacyDisplay online registration \(DB\), 5 userland display clients \(C05\), and live iPadOS 17.7.11 composited Apple Logo presentation are device-verified; transition to SpringBoard Lock/Home Screen with updated GopFramebuffer@9c23b508 and KenzoBacklight fixes awaits verification on the next CI kernel build.

### Next action {#display-next_action}

- Boot the rebuilt UniXNU@c2ed8a2608a9 kernel.macho + ADT and verify SpringBoard presentation and backlight transitions on physical Kenzo.

### Evidence {#display-evidence}

- `source`: [Identified 1080x1920 BOE NT35532 panel and verified cont\_splash framebuffer region at 0x83000000 \(40 MiB\).](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-13-memory-map-analysis.md)
- `source`: [KenzoSimpleFbDxe implemented with MDP5 24-&gt;32bpp BGRX8888 conversion and compiled into SILICIUM\_UEFI.fd \(run 45101031181\).](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-24-uefi-firmware-build.md)
- `device`: [Verified live 1080x1920 32-bit BGRX8888 GOP rendering of UniXNU 0.1.0 graphical boot menu on physical Kenzo BOE NT35532 panel.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-uefi-device-boot.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v7\kenzo-uefi-only-boot.img</code>. Revision: `dc84ec0fd17f0429b06bda01b123898beeb5b862`.
- `device`: [Verified NativeLegacyDisplay online 1080x1920 @ 0x83200000 \(D4\) and AppleKeyStore answering 72 userland calls \(K048\); identified missing IOSurface + /arm-io/gop-display DT node causing C00.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-26-ipados-17.7.11-launchd-springboard-bringup.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v9\kenzo-xnu-stage3.img</code>. Revision: `7bfc1d2394a9145a54a6646a564ef9e990510f7c`.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Live /proc/interrupts \(kenzo-dump/interrupts.txt\) + extracted\_dtb\_0.dtb identify Atmel maXTouch \(mxt-ts-1, family 0x82\) @ 7-bit I2C 0x4A on BLSP1 QUP4 \(0x078B8000, GPIO 14 SDA / GPIO 15 SCL func 3, GPIO 134 VDD LDO active-HIGH, GPIO 64 Reset active-LOW, GPIO 65 CHG IRQ active-LOW\).
- Physical buttons: Power &amp; VolDown via PM8950 PON \(SPMI SID 0 PPID 0x008, reg 0x810 bits 0 &amp; 1\); VolUp via TLMM GPIO 113 \(0x01071004 bit 0 == 0, active-LOW\).

### Configuration {#input-configuration}

- scripts/build-kenzo-display.py builds 207-slot late-staged NativeHidInput \(KenzoHidInput.cpp + hid-input-bindings.json extracted from iPadOS 17.7.11 kernel.macho\) and KenzoTouchButtons.cpp, gated by kenzo-hid=1, kenzo-buttons=1, kenzo-touch=1, and sheng-touch-hid=1.

### Procedure {#input-procedure}

- Build kernel.macho via CI and test kenzo-hid=1 kenzo-buttons=1 kenzo-touch=1 sheng-touch-hid=1 on physical Kenzo d6a8a3b1.

### Development findings {#input-findings}

- Implemented package/KenzoTouchButtons.cpp \(BLSP1 QUP4 I2C v2 tagged FIFO master + Atmel maXTouch T100/T9 10-finger reader + PM8950 PON &amp; GPIO 113 physical buttons + VolUp+VolDown synthetic Home chord\) wired to late-staged 207-slot NativeHidInput \(package/KenzoHidInput.cpp + package/hid-input-bindings.json\).
- Hardened KenzoTouchButtons.cpp teardown \(clear sink pointer with release semantics before clearing context pointer, and clean up pollTimer/workLoop in free\(\)\) and added class-name validation plus bounded 220-slot vtable copy to non-PAC edge::install\(\) in KenzoHidInput.cpp.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Driver source and 207-slot IOHIDDevice bindings are implemented and awaiting CI build and physical hardware verification on Kenzo d6a8a3b1.

### Next action {#input-next_action}

- Verify maXTouch @ 0x4A probe, touch contacts, and Power/VolUp/VolDown HID events on physical Kenzo.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- Qualcomm Adreno 510 GPU \(KGSL / A5x, rev 5.1.0, MMIO 0x01C00000, GFX3D GDSC / MMSS clocks\) on MSM8956 \(Snapdragon 650, 2 GiB RAM\).
- Stock Adreno 510/530 PM4 and PFP microcode \(a530\_pm4.fw, a530\_pfp.fw staged as a510-pm4-fw, a510-pfp-fw in /chosen or /chosen/boot-payload\) and upstream NativeAdrenoABI.h from UniXNU/Adreno740@9bf916094502.

### Configuration {#gpu-configuration}

- scripts/build-kenzo-display.py compiles KenzoGpuProbe.cpp, KenzoGpuKmd.cpp \(including NativeAdrenoA510Core.c\), and late-staged AGXAccelerator \(KenzoAccelerator.cpp subclassing iPadOS 17.7.11 IOAcceleratorES\).
- Boot-args: kenzo-gpu=1\|2\|3\|4 \(4 enables full KMD + AGXAccelerator\), kenzo-gpu-pool-mb=&lt;0\|64..320&gt; \(default 224 MiB contiguous DMA pool\), kenzo-gpu-grant-safari=1 \(opt-in MobileSafari sandbox grant; off by default while SMMU per-process isolation is absent\), kenzo-gpu-strict-bofree=0\|1 \(default 0 drains fences &amp; releases cleanly for legacy kenzo-gpu-addon.ngpu compatibility; 1 refuses BoFree while cpuMapped\).

### Procedure {#gpu-procedure}

- Build kernel.macho via .github/workflows/kernel.yml and verify Adreno 510 KMD self-test, PM4 ring submission, and Metal/Turnip client rendering with kenzo-gpu-addon.ngpu via temporary fastboot boot from microSD on physical Kenzo.

### Development findings {#gpu-findings}

- Implemented Adreno 510 KMD \(KenzoGpuKmd.cpp, KenzoGpuProbe.cpp, KenzoAccelerator.cpp, NativeAdrenoA510Core.&\#123;h,c&\#125;, NativeAdrenoA510HwInit.h, NativeAdrenoA510PM4.h\) publishing AGXAccelerator with NativeAdreno ABI user-client methods and early-boot physically contiguous DMA pool \(default 224 MiB\).
- Physical boot observation on Xiaomi Redmi Note 3 \(kenzo, d6a8a3b1, baseline commit cefdb82b25dec35c99ecc588f71333e445947d56\): temporary fastboot boot from microSD \(SHNGROOT\) with kenzo-gpu-addon.ngpu booted cleanly all the way to the iPadOS 17.7.11 Lock Screen with live Adreno 510 GPU rendering, but exhibited frame stutter and GPU rendering glitches/bugs.
- Synchronized package/NativeAdrenoABI.h with upstream Adreno740@9bf916094502 and implemented upstream ABI extensions in KenzoGpuKmd.cpp: ScopedImports on Submit \(method 5\), SubmitManifest \(method 19, 24-byte HasCpuTags and 16-byte legacy entries parsed directly without 4 KiB stack buffers\), GetSurfaceGen \(method 20\), SubmitManifestFlex \(method 21\), and read-only shared 4 KiB StatusPage \('STAT'\) with seqlock fence/fault publishing, while preserving 100% backward compatibility with Methods 1-18 and 0xA5100001/0xA5100002 notes for existing kenzo-gpu-addon.ngpu.
- Fixed KMD memory/concurrency/stutter bugs: removed complete\(\)-without-prepare\(\) in initBootDmaPool\(\); added fence drain and dirty bounce flush in BoFree/clientClose \(with legacy-safe kenzo-gpu-strict-bofree=0 default so existing kenzo-gpu-addon.ngpu never leaks BOs if BoFree precedes BoCpuUnmap\); fixed integer overflow in Submit IB bounds check; serialized Submit lock window and retry readPending handling; narrowed kmdCoreWmb\(\) flush to 32 KiB ring size; made retired/submitted/faults atomic with wraparound-safe fence comparisons and RBBM fault counting; added proactive 16 MiB DMA-pool low-water NativeAdrenoParamsMemoryPressure signaling in dmaPoolAlloc/dmaPoolFree; gated MobileSafari sandbox grant behind kenzo-gpu-grant-safari=1; added /chosen/boot-payload microcode lookup and ptblDesc leak cleanup in KenzoGpuProbe.cpp; paired with companion CodeDevB7/A510Metal@a388627 \(single-syscall 160-slot ScopedImports, bounce-safe RO StatusPage fast-path, AdrenoMetal@73f3045143 + PR \#79 monitor-deadlock backport, macos-15 CI\).

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Baseline Adreno 510 GPU KMD has booted physically on Kenzo from microSD to the iPadOS 17.7.11 Lock Screen with live GPU rendering, though with stutter and rendering glitches; the hardened KMD and upstream NativeAdrenoABI v2 fixes are implemented and awaiting physical fastboot re-verification \(SMMU per-process isolation also remains pending\).

### Next action {#gpu-next_action}

- Re-test the rebuilt hardened kernel.macho via temporary fastboot boot on physical Kenzo with existing microSD SHNGROOT and kenzo-gpu-addon.ngpu to confirm reduced stutter/glitches and zero BO-pool regressions.

### Evidence {#gpu-evidence}

- `device`: [Physical Kenzo booted iPadOS 17.7.11 from microSD to Lock Screen with live Adreno 510 GPU rendering \(microSD boot stable; frame stutter and GPU glitches observed and targeted by subsequent KMD hardening\).](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-12-07-gpu-adreno510-kmd-bringup.md)
  Command: <code>fastboot boot &lt;kenzo-ipados-microsd-boot.img&gt; (kenzo-gpu=4, kenzo-gpu-addon.ngpu)</code>. Revision: `cefdb82b25dec35c99ecc588f71333e445947d56`.
- `source`: [Hardened Adreno 510 KMD implementing NativeAdrenoABI methods 1..21, RO StatusPage, fence-drained BO teardown \(legacy-addon-safe default\), and boot-arg DMA pool/Safari controls.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/package/KenzoGpuKmd.cpp)
- `source`: [Upstream-synced NativeAdrenoABI.h from UniXNU/Adreno740@9bf916094502.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/package/NativeAdrenoABI.h)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Identify the network hardware, resources and existing component interfaces for this board.

### Configuration {#network-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for network.

### Procedure {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### Development findings {#network-findings}

- Collect the first network observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#network-next_action}

- Inventory the required network inputs before implementation.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Identify the audio hardware, resources and existing component interfaces for this board.

### Configuration {#audio-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for audio.

### Procedure {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### Development findings {#audio-findings}

- Collect the first audio observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#audio-next_action}

- Inventory the required audio inputs before implementation.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- iPadOS 17.7.11 \(21H461\) AMFI checks for ApplePMGRNub in IORegistry during multi-core boot \('AMFI: No PMGR?'\).
- Verified fixed prelink ApplePMGR symbol addresses in Kenzo's kernel.macho \(C2, D2, gMetaClass, readAon, writeAon, nub\_create, nub\_read, nub\_write\).

### Configuration {#power-configuration}

- configs/kenzo\_defconfig sets CONFIG\_XNU\_SHENG\_PMGR=y; board.toml runs scripts/build-kenzo-pmgr.py to build libShengPlatformPower.a from package/ShengPlatformPower.cpp; patches/xnu/0003-kenzo-pmgr-hook.patch invokes sheng\_pmgr\_run\(\) during bsd\_init\(\) when boot-arg sheng-pmgr=2 is set.

### Procedure {#power-procedure}

- Build kernel.macho with CONFIG\_XNU\_SHENG\_PMGR=y via CI and boot physical Kenzo with boot-arg sheng-pmgr=2.

### Development findings {#power-findings}

- Device-verified on physical Kenzo d6a8a3b1 \(CI run 45580061642, commit fb7ea65f27414d1c1d90b11859962af944cf11bd\): ShengPlatformPower reached stage 5 \(PM=05, status=0x00000000 kIOReturnSuccess\), published ApplePMGRNub synchronously into IORegistry, and completely cured the 'AMFI: No PMGR?' panic during 6-core SMP boot.
- Added BSD-2-Clause-Patent SPDX license header and -Wno-unknown-warning-option \(macos-15 Xcode 26.0.1 compatibility\) to scripts/build-kenzo-pmgr.py.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Zero-MMIO ApplePMGRNub publication for AMFI is device-verified; battery fuel-gauge and sleep/resume power rails remain unimplemented.

### Next action {#power-next_action}

- Keep sheng-pmgr=2 active for iPadOS 17.7.11 userland bring-up; add battery/thermal telemetry after launchd boot.

### Evidence {#power-evidence}

- `device`: [Physical Kenzo d6a8a3b1 published ApplePMGRNub \(PM: 05 00000000\) and booted through \_bsd\_init\(\) without 'AMFI: No PMGR?' panic.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-6core-smp-pmgr-sdhci-probe.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v9\kenzo-xnu-stage2.img</code>. Revision: `fb7ea65f27414d1c1d90b11859962af944cf11bd`.

## Image assembly {#packaging}

`device-verified`

### Hardware and dependencies {#packaging-inputs}

- Stock Kenzo LK aboot enforces ABOOT\_FORCE\_RAMDISK\_ADDR=0x82000000 \(16 MiB window before splash\_region@83000000 and XPU-protected carveouts\).
- Pre-built kernel.macho \(51.9 MiB, run 43171449006\) and kenzo.adt \(12.8 KB, run 45026987643\) for ipados-17.7.11-21H461.

### Configuration {#packaging-configuration}

- board.toml configures \[bootimg.image\] and \[payload\] for ipados-17.7.11-21H461; uefi-kenzo includes KenzoInitrdDecompressDxe \(commit 3fd164b\) to decompress KLZM-packed FAT32 ramdisks into protected high DRAM 0xA0000000..0xAFFFFFFF.

### Procedure {#packaging-procedure}

- Pack EFI/UniXNU/unixnu.toml + Payloads/kernel.macho + Payloads/kernel.macho.adt into a 64 MiB FAT32 volume, compress with strict known-size LZMA1 \('KLZM' prefix, 6.26 MiB\), pack with mkbootimg.py, and boot via temporary fastboot boot.

### Development findings {#packaging-findings}

- Device-verified on physical Kenzo d6a8a3b1: 6.85 MiB KLZM boot.img booted without EDL, decompressed 64 MiB FAT32 into 0xA0000000, mounted \\EFI\\UniXNU\\unixnu.toml, loaded kernel.macho + kenzo.adt via DarwinBoot, exited UEFI Boot Services \(green handoff bar\), and branched into XNU \_start \(0x140006F5\).
- Added patches/xnu/0004-kenzo-boot-policy.patch, patches/xnu/0005-kenzo-ui-trace.patch, and package/KenzoBootPolicy.c to write pre-launchd disabled.plist \(sheng-disable-watchdogd=1, sheng-lite=1\), SpringBoard/migration/purplebuddy plists, and log UI process exec/exit/jetsam reasons.
- Fixed package/KenzoBootPolicy.c to fail closed with EINVAL if strlcat\(\) truncates the XML header, watchdogd entry, or closing tail in disabled.plist, and added BSD-2-Clause-Patent SPDX headers to patches/xnu/0001..0005 and patches/armcpu-gicv2.patch.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Kernel-only FAT32 payload \(kernel.macho + kenzo.adt + unixnu.toml\) is device-verified through DarwinBoot -&gt; XNU branch; IPSW trust cache and Data ramdisk seed remain to be added after XNU early console/panic\_screen bring-up.

### Next action {#packaging-next_action}

- Enable panic\_screen / XNU entry probe in \[payload\] to inspect early XNU kernel execution and console output on the 0x83200000 framebuffer.

### Evidence {#packaging-evidence}

- `device`: [Verified on physical Kenzo d6a8a3b1: KLZM 64 MiB FAT32 decompressed to 0xA0000000, UniXNU loaded unixnu.toml, DarwinBoot verified CurrentEL 1 / video 0x83200000 1080x1920 32bpp / entry 0x140006F5, exited boot services \(green bar\), and branched to XNU kernel.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-25-darwinboot-xnu-handoff.md)
  Command: <code>fastboot -s d6a8a3b1 boot artifacts_v9\kenzo-xnu-klzm-boot.img</code>. Revision: `3fd164b50c7f5279388c39943b885f1511690a09`.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- Identify the diagnostics hardware, resources and existing component interfaces for this board.

### Configuration {#diagnostics-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for diagnostics.

### Procedure {#diagnostics-procedure}

- Follow the diagnostics stage in the porting guide and record the actual commands.

### Development findings {#diagnostics-findings}

- The MSM8956 feed lock now pins the live-FDT-grounded SoC correction d6845aea8fc3e5c14993b269fcca92927e85fb45; it corrects CPU MPIDR 0x103 and UART resources. This updates source resolution only and does not add an on-device XNU diagnostic probe.
- Updated package/KenzoDisplayProbe.cpp to invoke optional boot-arg-gated kenzo\_cpufreq\_run\(\), kenzo\_backlight\_start\(\), kenzo\_input\_start\(\), and kenzo\_gpu\_probe\_run\(\) hooks after NativeLegacyDisplay registration, and to provide upstream GopFramebuffer@9c23b508 plus weak ArmCpu@3c8744fc / AppleKeyStoreState@25b0619f static-link fallbacks.
- Updated package/KenzoGpuProbe.cpp with /chosen/boot-payload microcode lookup fallback \(a510-pm4-fw, a510-pfp-fw\) and ptblDesc cleanup on non-TZ-owned SMMU error paths, and updated scripts/prepare-kernel-patches.py with SPDX header, XNU-10063 VNODE\_LOOKUP\_NOFOLLOW\_ANY fallback for AppleKeyStoreState, and -Wno-unknown-warning-option guard for upstream build-arm-driver.py on macos-15.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Hardware inputs and implementation are pending for this example board.

### Next action {#diagnostics-next_action}

- Inventory the required diagnostics inputs before implementation.

### Evidence {#diagnostics-evidence}

- `source`: [MSM8956 feed is pinned to the corrected shared SoC revision.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/feeds.toml)
- `source`: [Resolved MSM8956 lock matches feeds.toml at d6845aea8fc3e5c14993b269fcca92927e85fb45.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/unixnu.lock)
- `device`: [Live FDT capture supplied the board evidence used for the SoC feed correction; XNU diagnostics remain unimplemented.](https://github.com/CodeDevB7/UniXNU-kenzo/blob/3c9a028716d8010d694b776c4ef7300f9cb5fde4/evidence/2026-11-12-live-device-tree.md)
  Command: <code>adb exec-out su -c 'toybox tar -C /proc/device-tree -cf - .' (SELinux temporarily Permissive with user authorization, restored to Enforcing)</code>. Revision: `1ebf05c7198156efb47a25aa8b6879b9e338b374`.

</div>
