# OPPO Pad mini \(OPD2515 / OP6548L1, SM8845P Alor, 12 GiB / 256 GiB\) \(nansi00\)

[nansi00/UniXNU-opd2515](https://github.com/nansi00/UniXNU-opd2515)

<div v-pre>

OPPO Pad mini \(OPD2515 / OP6548L1, Qualcomm SM8845P Alor, 12 GiB / 256 GiB\) Format-2 UniXNU port targeting arm64e iPadOS 27.0.1 \(XNU 12377.121.6\). Device-verified through BDS Fastboot, DarwinBoot handoff, EL1 PAC, 6 GiB DRAM MMU, 8/8 Oryon SMP \(Aff2 fix\), scrolling GOP framebuffer console, IOMobileFramebufferLegacy default surface \(1680x2520 status 0x0 valid 1\), and read-only UFS 4.0 HS-G5 Hibern8 exit + SCSI/GPT + 36-bit HLOS DMA. Stage 6b/7 ShengUfs + SourceStorage \(bsd\_init hook\) + 16 KiB user VA alignment kernel built green on CI \(Run \#50042518892\); paused cleanly for future continuation while tablet storage is dedicated to macOS 27.3.

Source record: [porting.toml](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/porting.toml), `8be7098ca238a14b0253cf38c1786278e303cbb7`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `device-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Live hardware facts from OPD2515 / OP6548L1 \(SM8845P / Alor, soc\_id 727, 12 GiB RAM, 256 GiB UFS, Android 17 kernel 6.12.69-4k\).
- Shared Format-2 SoC repository https://github.com/nansi00/UniXNU-sm8845-common pinned at commit 50a5a6748eb8843c608fe4f8d196279e2f378dd2 \(with SM8845 MPIDR Aff2 8-core SMP fix\) in feeds.toml.

### Configuration {#configuration-configuration}

- board.toml sets schema\_version = 2, soc = SM8845, soc\_source = sm8845, os\_profile = ipados-27.0.1-24A446, and defines an optional ipados-17.7.11-21H461 arm64 fallback override.
- kernel\_args sets -v serial=3 debug=0x14e use\_contiguous\_hint=0 kt\_fixed\_zones=120 -no\_slto\_panic disable-watchdogd=1; \[adt.defaults.u32\] sets vmm-present = 1 and \[adt.chosen.u32\] sets kernel-ctrr-to-be-enabled = 0.
- UNIXNU\_UNIQUE\_CHIP\_ID stays outside Git and is supplied only via local environment or GitHub Actions repository secret.

### Procedure {#configuration-procedure}

- Resolve configuration with ./unixnu defconfig opd2515\_ipados27\_defconfig -D ../UniXNU-opd2515 and ./unixnu status --json.
- Validate porting.toml with python3 ../UniXNU/scripts/porting-record.py check --device .

### Development findings {#configuration-findings}

- Live ADB inspection confirmed the unit reports model OPD2515 / device OP6548L1 with 12 GiB RAM and 256 GiB UFS \(different userdata LBA range than 512 GiB units\).
- CONFIG\_XNU\_CRYPTO\_BOOTSTRAP="source", CONFIG\_XNU\_KERNEL\_CHAINED\_FIXUPS=y, CONFIG\_XNU\_DT\_PANIC\_REGION=y, and \[kernel.prelink\] regression\_policy = "" produced a clean prelinked arm64e kernel.macho \(95,764,480 B\) on GitHub Actions macos-26.
- use\_contiguous\_hint=0 is required with 4 KiB kernel pages and native-4k-block-split.patch to pass arm\_vm\_prot\_finalize\(\); without it the kernel asserts at arm\_vm\_init.c:1107 on va=0xfffffff007190000.

### Completion criteria {#configuration-completion}

- board.toml, feeds.toml, and porting.toml parse cleanly and pass unixnu status --json and porting-record.py check.
- UniXNU-sm8845-common is published to GitHub and its remote URL + reviewed commit SHA are pinned in feeds.toml.

### Current limits {#configuration-limits}

- Storage, display, input, GPU, Wi-Fi, audio, and power components remain intentionally omitted while moving from Stage 5 to Stage 6.

### Next action {#configuration-next_action}

- Add framebuffer text console and SM8845 MPIDR Aff2 patches, then begin Stage 6 UFS storage bring-up.

### Evidence {#configuration-evidence}

- `source`: [Documents live OPD2515/OP6548L1 hardware identity, CPU topology, PAC flags, memory map, and peripheral addresses.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/live-hardware-inventory.txt)
- `device`: [Resolved Format-2 configuration booted iPadOS 27 \(arm64e\) XNU 12377.121.6 on OPD2515 all the way through bsd\_init to IOFindBSDRoot \(\`Failed to mount root device @IOKitBSDInit.cpp:1001\`\).](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-iofindbsdroot-stage5-pass.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.

## Firmware and boot {#firmware}

`device-verified`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Unlocked stock GBL/BDS fastboot environment \(serial 0000000000000000\) supporting memory-only \`fastboot boot\` of AArch64 PE/COFF EFI binaries.
- UniXNU-bds.efi \(111,616 B, built with Mu\_Basecore + CLANGPDB + BDS ramdisk/Security2 patch\) and DarwinBoot.efi \(48,128 B\).

### Configuration {#firmware-configuration}

- bootimg.image sets header\_version = 0, base = 0x10000000, kernel\_offset = 0x8000, tags\_offset = 0x100, pagesize = 4096.
- tools/build-bds-efi.sh applies patches/unixnu/0001-bds-ramdisk-and-security2-driver-load.patch \(208 MiB safe descriptor threshold, zero userdata writes\) and packs a 208 MiB FAT payload with unixnu.toml and DarwinBoot.efi.

### Procedure {#firmware-procedure}

- Enter BDS Fastboot \(hold Volume Down at white boot text; serial 0000000000000000\), never flash or erase any partition.
- Run \`fastboot boot out/boot-darwinboot-test.img\` and confirm config:\\EFI\\UniXNU\\unixnu.toml loads, the xnu boot entry appears, and \`drivers 1 loaded / 0 failed\` is displayed.

### Development findings {#firmware-findings}

- Stock OPPO ABL fastboot \(serial 7b94398a\) prints \`Booting Normal Boot\` and safely returns to fastboot when given a raw PE/COFF UniXNU.efi.
- BDS Fastboot \(serial 0000000000000000\) executes UniXNU.efi directly. Lowering the BootRamDisk descriptor scan minimum to 1 MiB hit a Gunyah/TZ-protected low descriptor and tripped Qualcomm 900E; keeping the scan threshold at &gt;= 208 MiB cleanly matched the 208 MiB fastboot buffer.
- Always enter a fresh BDS Fastboot session before sending a 208 MiB image; reusing a long-idle BDS session after a prior 208 MiB boot dropped USB mid-transfer into 900E.
- With 208 MiB boot-ipados27.img, UniXNU v0.1.0 mounted the FAT payload, loaded DarwinBoot.efi \(\`drivers 1 loaded / 0 failed\`\), validated kernel.macho \(95.7 MB\) + ADT + v2 TrustCache, exited boot services at CurrentEL 1 \(pa=0x9C0004000, owned=0x180000000, video=0xFC800000 1680x2520\), and handed off cleanly to XNU.

### Completion criteria {#firmware-completion}

- BDS executes UniXNU.efi, mounts the FAT payload ramdisk, loads DarwinBoot.efi, validates trust cache, and hands off to XNU.

### Current limits {#firmware-limits}

- Memory-only \`fastboot boot\` via fresh BDS Fastboot is verified with zero userdata writes and zero partition flashes.

### Next action {#firmware-next_action}

- Maintain the 208 MiB BDS ramdisk contract as kernel and driver components expand.

### Evidence {#firmware-evidence}

- `device`: [BDS Fastboot \(0000000000000000\) booted boot-smoke.img \(sha256=080c98b4...\) in 0.006s; UniXNU v0.1.0 menu rendered clearly on screen and returned cleanly to BDS Fastboot on key press.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/bds-unixnu-menu-smoke.jpg)
  Command: <code>fastboot boot out/boot-smoke.img</code>. Revision: `861c3829815fd1ec89e09a725d33c0c28abff491`.
- `device`: [BDS Fastboot booted 208 MiB boot-darwinboot-test.img \(sha256=794e5fc0...\) in 4.654s; mounted FAT payload, read \\EFI\\UniXNU\\unixnu.toml, loaded DarwinBoot.efi \(\`drivers 1 loaded / 0 failed\`\), and dispatched the iPadOS 27 \(arm64e\) XNU entry.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/bds-darwinboot-loaded.jpg)
  Command: <code>fastboot boot out/boot-darwinboot-test.img</code>. Revision: `3317f56e186e3b90daf87edf88d02e1f2b14bfaf`.
- `device`: [DarwinBoot validated kernel.macho + ADT + trustcache, exited boot services \(CurrentEL 1, SCTLR\_EL1=0x30D0190D, TCR\_EL1=0x80803514, pa=0x9C0004000, owned=0x180000000, video=0xFC800000 1680x2520\), and all three early stage squares \(green/blue/magenta\) illuminated.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-darwinboot-handoff-3squares.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- 8x Qualcomm Oryon cores \(implementer 0x51, part 0x002\): 6x cluster0 \(0x0..0x500\) + 2x cluster1 \(0x10000..0x10100\).
- GICv3 at 0x17000000 \(GICD\) and 0x17080000 \(GICR, stride 0x40000, \#interrupt-cells = 3\), PSCI 1.0 \(smc\), 19.2 MHz generic timer.
- All 8 cores report paca and pacg in Linux /proc/cpuinfo under Gunyah EL2.

### Configuration {#cpu-configuration}

- dts/sm8845.dtsi defines all 8 Oryon MPIDRs \(6x cluster0 0x0..0x500 + 2x cluster1 0x10000..0x10100\), cluster-type E/P, PSCI smc, 19.2 MHz timer, and GICv3.
- sm8845-mpidr-aff2.patch preserves MPIDR\_AFF2\_MASK in ml\_get\_cpu\_number\(\) and \#0xFFFFFF in start.s; kernel\_args enables smp=1 armcpu-self-ipi=1.

### Procedure {#cpu-procedure}

- Compile dts/opd2515.dts with dtc \(all 8 CPUs enabled\) and generate ADT via make-adt.py for ipados-27.0.1-24A446.
- Boot with smp=1 armcpu-self-ipi=1 and verify all 8 cores register, come online via PSCI CPU\_ON, and take live GICv3 SGI IPIs and timer interrupts.

### Development findings {#cpu-findings}

- SM8845 GICv3 base \(0x17000000 / 0x17080000\) and \#interrupt-cells \(3\) differ from SM8550 \(0x17100000 / 0x17180000, 4 cells\).
- Device-verified: arm64e EL1 PAC key registers and pointer authentication do NOT trap under Gunyah EL2 on SM8845P Oryon; XNU 12377.121.6 boots cleanly through ArmCpu, GICv3, CoreCrypto POST, AMFI, IOKit, APFS, and bsd\_init to IOFindBSDRoot.
- When smp=0 and secondary CPU nodes are present in ADT, ArmCpu::probe\(\) declines cpu1..cpu5 and prelinked AppleARMCPU \(IOProbeScore 100\) claims them, consuming ml\_processor\_register slots and causing \`ArmCpu: CPU 0 registration failed: 5 @ArmCpu.cpp:662\`.
- Device-verified 8/8 SMP: with sm8845-mpidr-aff2.patch + \`smp=1 armcpu-self-ipi=1\`, OPD2515 reported \`topo=8 real=8 online=8/8\` across both clusters \(\`cl=0\` 0x0..0x500 and \`cl=1\` 0x10000..0x10100\), with live architectural timer interrupts \(\`timer=10, 4\`\) and GICv3 SGI IPIs delivered on all 8 cores \(\`ipi=2, 6, 7, 8, 1, 1, 1, 1\`\).

### Completion criteria {#cpu-completion}

- EL1 PAC key registers and PACIA/AUTIA are verified non-trapping on every enabled core.
- Boot CPU completes MMU enable and reaches XNU C startup; secondary cores come online via PSCI CPU\_ON with working timer and IPIs.

### Current limits {#cpu-limits}

- All 8 Oryon cores, EL1 PAC, GICv3, PSCI CPU\_ON, timers, and SGI IPIs are device-verified; cluster Edge migration tuning \(armcpu-edge=1\) and CPUFreq scaling remain for later stages.

### Next action {#cpu-next_action}

- Proceed with Stage 6 UFS storage and display bring-up on the verified 8-core arm64e baseline.

### Evidence {#cpu-evidence}

- `source`: [Records verified Oryon MPIDR affinities, GICv3 0x17000000/0x17080000, PSCI smc, and Linux paca/pacg flags.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/live-hardware-inventory.txt)
- `device`: [Captured \`ArmCpu: CPU 0 registration failed: 5 @ArmCpu.cpp:662\`, identifying prelinked AppleARMCPU claiming declined secondary CPU nubs under smp=0.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-armcpu-reg-failed-5.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.
- `device`: [With single-core cpu0 ADT, arm64e EL1 PAC + ArmCpu + GICv3 + timer passed cleanly and booted through \_kernel\_bootstrap\_thread -&gt; \_bsd\_init -&gt; \_IOFindBSDRoot \(\`Failed to mount root device @IOKitBSDInit.cpp:1001\`\).](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-iofindbsdroot-stage5-pass.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.
- `device`: [Device-verified 8/8 Oryon cores online \(\`OPD2515 SMP: topo=8 real=8 online=8/8\`\), cl=0 \(0x0..0x500\) + cl=1 \(0x10000..0x10100\), live timers and GICv3 SGI IPIs on every core.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-smp8-online-all8-cores.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `d0bc56676deb229928931fbaa9f84226420d38db`.

## Memory and DMA {#memory}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- 12 GiB LPDDR5X RAM from live /memory and /proc/iomem.
- 69 fixed /reserved-memory nodes from live /sys/firmware/fdt.

### Configuration {#memory-configuration}

- dts/opd2515.dts and board.toml select the 6 GiB contiguous bring-up DRAM window 0x980000000..0xB00000000.
- reserved-memory declares splash\_region at 0xFC800000 + 0x2B00000 \(no-map\); kernel\_args pass use\_contiguous\_hint=0 kt\_fixed\_zones=120.

### Procedure {#memory-procedure}

- Audit the selected DRAM window against all /reserved-memory regions and /proc/iomem before every memory-window expansion.
- Compile hardware.dtb with dtc, generate ADT, and verify XNU pmap/MMU initialization through Stage 5 on hardware.

### Development findings {#memory-findings}

- The 0x980000000..0xB00000000 window has zero overlap with all 69 fixed /reserved-memory regions in live FDT.
- Device-verified: DarwinBoot placed XNU at pa=0x9C0004000 \(owned=0x180000000\); XNU enabled MMU \(4 KiB granule\) and managed pages=0x17447e \(free=0x1734bf\) cleanly through arm\_vm\_init, arm\_vm\_prot\_finalize, IOKit, APFS, and bsd\_init without faulting on Gunyah or firmware reserved memory.
- First post-MMU boot hit arm\_vm\_init.c:1107 ARM\_PTE\_HINT assertion in arm\_vm\_prot\_finalize on va=0xfffffff007190000; passing use\_contiguous\_hint=0 resolved it cleanly.
- Ported 16 KiB 64-bit user VA and ASLR slide alignment patch \(patches/xnu-12377/opd2515-vm-align-16k-user-va.patch, adapted from yzddmr6/onepluspad-2pro-macos\) while keeping hardware page size at 4 KiB; verified green on macos-26 CI Run \#50042518892.

### Completion criteria {#memory-completion}

- XNU completes pmap/MMU initialization using the declared memory window without faulting on Gunyah or firmware reserved memory.

### Current limits {#memory-limits}

- Only the 6 GiB contiguous window \(0x980000000..0xB00000000\) of the tablet's 12 GiB RAM is adopted so far; DMA/SMMU windows for UFS remain to be configured in Stage 6.

### Next action {#memory-next_action}

- Audit APPS SMMU \(0x15000000\) and DMA buffers for UFS bring-up, and evaluate adopting additional DRAM ranges later if needed.

### Evidence {#memory-evidence}

- `source`: [Audited 12 GiB RAM ranges and 69 reserved-memory nodes against the 6 GiB bring-up window.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/live-hardware-inventory.txt)
- `device`: [First post-MMU XNU boot verified 6 GiB DRAM \(pages=0x17447c\) and captured arm\_vm\_init.c:1107 ARM\_PTE\_HINT assert inside \_arm\_vm\_prot\_finalize.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-arm64e-first-post-mmu-panic.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.
- `device`: [With use\_contiguous\_hint=0 kt\_fixed\_zones=120, XNU completed MMU/pmap/lockdown/IOKit/bsd\_init cleanly with pages=0x17447e free=0x1734bf.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-iofindbsdroot-stage5-pass.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `RamBlock`, `VirtioMmioBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- UFS host controller /soc/ufshc@1d84000 \(UFSHCI 4.0, ICE 0x1d88000, MCQ 0x1da0000, SPI 265\), PHY /soc/ufsphy\_mem@1d80000 \(qcom,ufs-phy-qmp-v4-canoe\), APPS SMMU 0x15000000 \(SID 0x60, 36-bit IOVA, dma-coherent\).
- Dedicated Triple-Boot iPadOS partition p18 unixnu\_ipados \(/dev/block/sda18\): 4096-byte sectors, first\_lba = 51302912, last\_lba = 61853439 \(40.25 GiB\).
- Owner-signed VerifiedRoot headers and SHNGROOT v2 image for iPadOS 27.0.1 \(24A446\) OS + SystemOS.

### Configuration {#storage-configuration}

- drivers/ShengUfs adapts ShengUfs for SM8845P: RootLayout.h locks exclusively to GPT partition unixnu\_ipados, SmmuTakeover.h adopts firmware VA64 bypass on SMR\[0\]-&gt;cb0 without triggering SBFES, and NativeUfs.cpp issues DME\_HIBER\_EXIT \(0x18\) + IS.UHXS wait before starting UTP transfers.
- board.toml \[userdata\] records p18 unixnu\_ipados 4K LBA bounds \(51302912..61853439\) and enables native-source-storage=1 native-ufs-root=1 data-persist=2.

### Procedure {#storage-procedure}

- Verify read-only UFS 4.0 Hibern8 exit, NOP OUT, START STOP UNIT wake, INQUIRY, READ CAPACITY \(16\), LBA 1 GPT read, and 36-bit HLOS DMA on hardware.
- Build arm64e XNU with SM8845P ShengUfs + SourceStorage + RamBlock + VerifiedRoot policies and verify APFS OS/SystemOS/Data mount from p18 unixnu\_ipados.

### Development findings {#storage-findings}

- Device-verified UFS 4.0 HS-G5 handoff \(commit 3672243\): UEFI leaves UFSHCI 4.0 in Legacy SDB mode with UniPro Hibern8 active and APPS SMMU SMR\[0\]=0x80000060 -&gt; cb0 \(CBAR=0x1f000, CBA2R=1 VA64, SCTLR=0x0a9f00e0 M=0 bypass\).
- Device-verified read-only SCSI &amp; 36-bit HLOS DMA \(commit 3672243\): DME\_HIBER\_EXIT \(0x18\) + IS.UHXS \(0x20\) cleanly woke HS-G5 \(\`h8exit=0x0\(uhxs=1\) g=5/5\`\), START STOP UNIT woke SAMSUNG KLUEG4RHKF-F0H1 from mode=0x33 to 0x11, CAP16 returned last\_lba=61853695 blk=4096, LBA 1 read \`EFI PART\`, and 36-bit HLOS DRAM DMA at pa=0x8c4969000 succeeded with ocs=0x0, is=0x0, gfsr=0x0.
- Moving SMR\[0\] from cb0 to cb79 without global SMMU TLBIALLNSNH caused SBFES \(0x20000\); adopting firmware's clean VA64 bypass cb0 avoids SBFES entirely.
- First Stage 6b/7 boot \(Run \#49992689624\) reached IOFindBSDRoot cleanly without calling ShengUfs because bsd\_init lacked a call to native\_source\_storage\_start\(\) and dts/opd2515.dts left &amp;ufs disabled. Added patches/xnu-12377/opd2515-source-storage.patch and enabled &amp;ufs in dts/opd2515.dts \(verified green on CI Run \#50009508974 and \#50042518892\).

### Completion criteria {#storage-completion}

- XNU UFS driver initializes ufshc@1d84000, reads GPT cleanly, and mounts the configured iPadOS root volume from p18 unixnu\_ipados without touching Android or macOS partitions.

### Current limits {#storage-limits}

- Read-only UFS 4.0 HS-G5 SCSI/GPT/36-bit HLOS DMA is device-verified; full ShengUfs + SourceStorage APFS root/SystemOS/Data mount is built and awaiting first hardware boot test.

### Next action {#storage-next_action}

- Boot the Stage 6b/7 kernel with root-policies.bin and the 22 GiB iPadOS Data seed to verify APFS root mount and launchd startup.

### Evidence {#storage-evidence}

- `device`: [Read-only probe confirmed UFSHCI 4.0 Legacy SDB handoff \(ver=0x400, hce=1, hcs=0x10f, cfg=0, utrlba=0xd48d7000\) and APPS SMMU 0x15000000 geometry \(idr1=0x60000050, idr2=0x5211, SMR\[0\]=0x80000060\).](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-ufs-smmu-probe-live.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `d0bc56676deb229928931fbaa9f84226420d38db`.
- `device`: [Device-verified UFSHCI 4.0 HS-G5 Hibern8 exit, NOP OUT, SSU wake \(0x33-&gt;0x11\), INQUIRY \(SAMSUNG KLUEG4RHKF-F0H1\), CAP16 \(last\_lba=61853695, blk=4096\), LBA 1 GPT read \(EFI PART\), and 36-bit HLOS DRAM DMA \(pa=0x8c4969000, ocs=0x0, gfsr=0x0\).](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-ufs-gpt-readonly-pass.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `36722434f41eb2743e2c70c44cf8d009905d7543`.

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- BOE XN254\_P\_D\_A0040 DSC command-mode panel \(1680x2520, 420 dpi\).
- cont\_splash\_region framebuffer at 0xFC800000 + 0x2B00000 \(32 bpp, 6720-byte stride\); MDSS MDP @ 0x9800000, DSI ctrl0 @ 0x9ac0000, ctrl1 @ 0x9ac3000.

### Configuration {#display-configuration}

- dts/opd2515.dts and bootimg.dtb\_node publish cont\_splash\_region at 0xFC800000; board.toml enables GopFramebuffer via build-opd2515-legacy-display-27.py and offline-legacy-phase=4.

### Procedure {#display-procedure}

- Build NativeLegacyDisplay + NativeGOPPresenter bound against legacy-display-24A446.json and verify IOMobileFramebufferLegacy scanout on the 1680x2520 GOP framebuffer.

### Development findings {#display-findings}

- Live bootargs and FDT confirm BOE XN254\_P\_D\_A0040 DSC command-mode panel with continuous splash at 0xFC800000; UEFI, DarwinBoot, panic\_screen, and XNU scrolling framebuffer text console are already verified on hardware.
- Passing offline-mobile-graphics-client=1 on iPadOS 27 \(24A446\) panicked inside offline-component-load-probes.patch with \`wrong externalMethod for IOUserClient2022 @IOUserClient.cpp:6640\`. Removing offline-mobile-graphics-client=1 while keeping offline-mobile-graphics-load=1 + offline-legacy-register=1 resolved the panic and allowed IOMobileFramebufferLegacy::start\(\) to register and create the 1680x2520 default surface \(\`opd2515-fb: default surface ... status 0x0 valid 1 1680x2520 stride 6784 bytes 17096704\`\).

### Completion criteria {#display-completion}

- UEFI/DarwinBoot and XNU panic screen render cleanly on the 1680x2520 framebuffer, followed by GopFramebuffer scanout and backlight control.

### Current limits {#display-limits}

- GopFramebuffer / NativeLegacyDisplay is integrated for CPU-presented GOP scanout; hardware testing with iPadOS userland and backlight/DPU scanout remain in progress.

### Next action {#display-next_action}

- Boot iPadOS 27 userland with GopFramebuffer enabled and verify BackBoardd/SpringBoard presentation on the 1680x2520 framebuffer.

### Evidence {#display-evidence}

- `source`: [Documents BOE XN254\_P\_D\_A0040 1680x2520 panel and cont\_splash\_region at 0xFC800000 + 0x2B00000.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/live-hardware-inventory.txt)
- `device`: [Verified continuous GOP framebuffer handoff and live scrolling XNU text console on the 1680x2520 display; GopFramebuffer LegacyDisplay integration is prepared for userland presentation.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-fbconsole-verbose-log.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `0ec6ad31004a63a6b01919f7c99aeba116bde4b0`.
- `device`: [Device-verified IOMobileFramebufferLegacy::start\(\) and opd2515-fb default surface creation on hardware \(\`status 0x0 valid 1 1680x2520 stride 6784 bytes 17096704\`\) after removing offline-mobile-graphics-client=1.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-iomfb-legacy-surface-pass.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `18d5124ea6b6a8ef59b1a6d87f17b29aec31a700`.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Touch controller: Goodix GT9966 \(/soc/goodix\_gt9966@0, SPI hbp\_spi\) with OPPO Pencil 3 stylus support.
- Physical keys: pmic\_pwrkey, pmic\_resin, gpio-keys.

### Configuration {#input-configuration}

- board.toml \[adt.buttons\] declares hold, voldown, and volup button names; XNU touch/HID components remain disabled for initial bring-up.

### Procedure {#input-procedure}

- Use firmware ConIn volume/power keys for UniXNU menu navigation during bring-up; develop or adapt a Goodix GT9966 SPI driver after userland boots.

### Development findings {#input-findings}

- OPD2515 uses Goodix GT9966 over SPI \(not Novatek NT36532E\), so ShengNovatekTouch is not applicable.

### Completion criteria {#input-completion}

- Firmware keys navigate the UniXNU menu, and XNU HID delivers calibrated multitouch and button events to iPadOS.

### Current limits {#input-limits}

- No XNU Goodix GT9966 touch or button driver is implemented yet.

### Next action {#input-next_action}

- Defer XNU touch/HID work until display and rootfs bring-up are underway.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 829 \(Gen8: qcom,adreno-gpu-gen8-9-0 @ 0x3d00000\), GMU \(qcom,gen8-gmu @ 0x3d37000\), GPU SMMU \(qcom,qsmmu-v500 @ 0x3da0000\).

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO is disabled; Adreno740/AdrenoMetal are not selected because SM8845 uses Adreno Gen8 \(A829\), not A740.

### Procedure {#gpu-procedure}

- Keep software/GOP framebuffer rendering during initial bring-up; evaluate Gen8 Adreno / Turnip support after userland boots.

### Development findings {#gpu-findings}

- SM8845 GPU is Adreno Gen8 \(829\) with a different GMU register layout \(0x3d37000\) than SM8550 Adreno 740 \(0x3d6a000\).

### Completion criteria {#gpu-completion}

- Gen8 Adreno kernel driver and Metal presentation render and present frames reliably.

### Current limits {#gpu-limits}

- No Adreno Gen8 XNU driver exists in UniXNU upstream yet.

### Next action {#gpu-next_action}

- Keep GPU disabled until userland boots on GOP framebuffer.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7750 Wi-Fi/BT subsystem \(qca\_cld3\_wcn7750, ICNSS direct-link / QRTR, BT UART @ 0x898000\).

### Configuration {#network-configuration}

- No network component is selected during initial bring-up.

### Procedure {#network-procedure}

- Collect WCN7750 firmware and ICNSS/QRTR interface requirements after userland and storage are operational.

### Development findings {#network-findings}

- Live dmesg confirms WCN7750 using ICNSS direct-link \(not discrete PCIe WCN7850\), so Ath12kWifi/PCIe cannot be reused directly.

### Completion criteria {#network-completion}

- Wi-Fi scan, association, IP traffic, and Bluetooth pairing pass with pinned board firmware.

### Current limits {#network-limits}

- Network and Bluetooth bring-up are not started.

### Next action {#network-next_action}

- Defer Wi-Fi/BT work until iPadOS userland boots.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- WCD9378 audio codec \(alor-mtp-wcd9378-snd-card\) and Qualcomm ADSP.

### Configuration {#audio-configuration}

- No audio component is configured.

### Procedure {#audio-procedure}

- Defer ADSP/GLINK/GPR and WCD9378 codec bring-up until userland is running.

### Development findings {#audio-findings}

- Live input/audio enumeration identifies WCD9378 on alor-mtp-wcd9378-snd-card.

### Completion criteria {#audio-completion}

- Speaker playback and route switching work in iPadOS.

### Current limits {#audio-limits}

- Audio is not started.

### Next action {#audio-next_action}

- Defer audio until after storage, display, and input.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#power-inputs}

- PSCI 1.0 \(smc\) under Gunyah EL2; Qualcomm PMIC/RPMh/ADSP battery manager.

### Configuration {#power-configuration}

- adt.defaults sets sleep-disabled = 1 and vmm-present = 1 for bring-up stability.

### Procedure {#power-procedure}

- Keep sleep disabled during bring-up; verify PSCI reset/shutdown first, then add RPMh/battery telemetry.

### Development findings {#power-findings}

- PSCI uses smc; Gunyah owns EL2 power management.

### Completion criteria {#power-completion}

- Clean shutdown/reboot via PSCI, battery telemetry, and stable power management.

### Current limits {#power-limits}

- Sleep, CPUFreq scaling, and battery reporting are not implemented.

### Next action {#power-next_action}

- Verify PSCI reset/poweroff during kernel entry testing.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`device-verified`

### Hardware and dependencies {#packaging-inputs}

- UniXNU upstream repository, UniXNU-sm8845-common \(1e153f4\), iPadOS 27.0.1 \(24A446\) IPSW, v2 trust cache bundle \(88,308 B\), and local UNIXNU\_UNIQUE\_CHIP\_ID.

### Configuration {#packaging-configuration}

- .github/workflows/macos-build.yml builds and caches arm64e XNU 12377.121.6 kernel.macho on GitHub Actions macos-26.
- tools/pack-ipados27-bootimg.sh compiles hardware.dtb and ADT in WSL2, injects entry probes + panic\_screen with Linux clang 18 \(-fomit-frame-pointer -fno-unwind-tables\), re-seals source corecrypto POST HMAC, packs a 208 MiB FAT32 payload, and wraps UniXNU-bds.efi into out/boot-ipados27.img.

### Procedure {#packaging-procedure}

- Run macos-build.yml on GitHub Actions, download kernel.macho to out/kernel.macho, run tools/pack-ipados27-bootimg.sh in WSL2 with local UNIXNU\_UNIQUE\_CHIP\_ID, and boot memory-only with \`fastboot boot out/boot-ipados27.img\` in fresh BDS Fastboot.

### Development findings {#packaging-findings}

- GitHub Actions run 49742207542 completed green in 22m37s, producing kernel.macho \(95,764,480 B, sha256=4a7cc00c...\) and populating the CI build cache.
- Ubuntu clang 18 emits 0xa37 B for xnu-panic-screen.c \(7 B past PANIC\_CAVE\_END\); passing CCC\_OVERRIDE\_OPTIONS="\# +-fomit-frame-pointer +-fno-unwind-tables +-fno-asynchronous-unwind-tables" shrinks it to 0xa27 B with zero upstream script edits.
- seal-source-crypto-kernel.py must run after patch-xnu-entry-probe.py with UNIXNU\_XNU\_ARCH=arm64e UNIXNU\_IOS\_VERSION=27.0 so source corecrypto POST passes on the patched \_\_text.

### Completion criteria {#packaging-completion}

- macOS CI produces kernel.macho, hardware.dtb, payload.img, and a verified fastboot-bootable boot.img.

### Current limits {#packaging-limits}

- Kernel compilation uses GitHub Actions macos-26 while DTS/ADT/EFI/boot.img assembly runs locally in WSL2.

### Next action {#packaging-next_action}

- Keep tools/pack-ipados27-bootimg.sh synced with board.toml as framebuffer console, SMP, and UFS storage inputs are added.

### Evidence {#packaging-evidence}

- `host`: [Built and prelinked arm64e iPadOS 27.0.1 kernel.macho \(95,764,480 B, sha256=4a7cc00c61fbf5d479e4fe9033ef3a13ba9837b51f330dc38f7d2f1ec7aac512\) and populated CI cache.](https://github.com/nansi00/UniXNU-opd2515/actions/runs/49742207542)
  Command: <code>gh workflow run macos-build.yml -R nansi00/UniXNU-opd2515 -f os=27 -f build_payload=false</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.
- `device`: [218,222,592 B boot-ipados27.img \(sha256=2e039341...\) booted on BDS Fastboot in 4.650s and ran XNU through CoreCrypto POST and bsd\_init to IOFindBSDRoot.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-iofindbsdroot-stage5-pass.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Live ADB/KernelSU inspection output and /sys/firmware/fdt from OPD2515 / OP6548L1.
- UniXNU entry stage probes \(green/blue/magenta squares\) and freestanding framebuffer panic\_screen \(xnu-panic-screen.c + Mu-Silicium Font.h\).

### Configuration {#diagnostics-configuration}

- payload.panic\_screen = true and kernel\_args include -v serial=3 debug=0x14e.
- tools/pack-ipados27-bootimg.sh injects patch-xnu-entry-probe.py --panic-screen --no-reset on a working copy before corecrypto POST re-sealing.

### Procedure {#diagnostics-procedure}

- Record every build command, commit SHA, artifact hash, symbolized backtrace, and device photo in docs/evidence/ and porting.toml.

### Development findings {#diagnostics-findings}

- Entry stage squares \(green = DarwinBoot ExitBootServices, blue = XNU entry, magenta = MMU enable\) and framebuffer panic\_screen rendered legibly on the 1680x2520 display across hardware runs with full register dumps, backtraces, and page counters.
- Symbolizing the Stage 5 panic backtrace via llvm-nm on kernel.macho decoded \_IOFindBSDRoot.cold.6+0x68 &lt;- \_IOFindBSDRoot+0xfa0 &lt;- \_bsd\_init+0x714 &lt;- \_kernel\_bootstrap\_thread+0x3ec &lt;- \_Call\_continuation+0x70.
- opd2515-framebuffer-console.patch \(switch\_to\_video\_console + initialize\_screen\(NULL, kPETextScreen\)\) enabled live scrolling verbose boot output on the 1680x2520 display, showing AppleImage4, AMFI \(\`Booted in a VM\`\), Sandbox, vnguard, both external trust cache modules \(0 &amp; 1\), MAC, dlil/lo0, APFS v3288.2.1, AppleFSCompressionTypeZlib, and \`Waiting on IOMedia UUID 2F8E6EED-68D5-4261-B8A3-12571BAA2DD4\`.

### Completion criteria {#diagnostics-completion}

- Every milestone has reproducible host commands, commit SHAs, and device-observed log or photo evidence.

### Current limits {#diagnostics-limits}

- Logs are currently read visually from the 1680x2520 framebuffer console; persistent RAM ramoops capture for direct \`adb\` text retrieval is planned next.

### Next action {#diagnostics-next_action}

- Inspect OPD2515 Android pstore/ramoops physical address via read-only ADB and add a RAM-only console tee for direct text log extraction.

### Evidence {#diagnostics-evidence}

- `source`: [Baseline hardware inventory captured directly from the target tablet.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/live-hardware-inventory.txt)
- `device`: [First framebuffer panic\_screen capture showing arm\_vm\_init.c:1107 assert with full register dump and symbolized backtrace.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-arm64e-first-post-mmu-panic.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.
- `device`: [Stage 5 completion capture showing \`Failed to mount root device @IOKitBSDInit.cpp:1001\` and symbolized \_IOFindBSDRoot &lt;- \_bsd\_init &lt;- \_kernel\_bootstrap\_thread stack.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-iofindbsdroot-stage5-pass.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `1c6f081ea88e7d662833c1c491cffc00d8fb7a29`.
- `device`: [Verified live scrolling framebuffer console showing AppleImage4, AMFI, Sandbox, vnguard, both external trust caches, APFS v3288.2.1, AppleFSCompressionTypeZlib, and Waiting on IOMedia.](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-fbconsole-verbose-log.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `0ec6ad31004a63a6b01919f7c99aeba116bde4b0`.
- `device`: [Verified live scrolling framebuffer console under 8-core SMP \(\`smp=1 armcpu-self-ipi=1\`\).](https://github.com/nansi00/UniXNU-opd2515/blob/8be7098ca238a14b0253cf38c1786278e303cbb7/docs/evidence/xnu-ipados27-smp8-fbconsole.jpg)
  Command: <code>fastboot boot out/boot-ipados27.img</code>. Revision: `0ec6ad31004a63a6b01919f7c99aeba116bde4b0`.

</div>
