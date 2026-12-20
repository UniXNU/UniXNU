# Gree G0245D \(格力手机·色界\) \(midopix\)

[midopix/UniXNU-g0245d-ios](https://github.com/midopix/UniXNU-g0245d-ios)

<div v-pre>

Gree G0245D \(GREE\) iOS 16.5 \(20F66\) XNU bring-up on MSM8996. Stage-1 LK/aboot BootShim contract proven end-to-end; kernel reaches IOKit with framebuffer console diagnostics \(pinned rows + bit-grid\). v783 adds block-path SCSI discipline \(IS W1C, sense capture, REQUEST SENSE UA clear, retry&lt;=6\) after v782 proved the UFS transport retires commands but the SCSI layer returns CHECK CONDITION on READ\(10\) from an uncleared power-on UNIT ATTENTION. Next: boot v783, read the row-55 failure-scene counters, then iterate GPT/APFS root matching on the real UFS LUN.

Source record: [porting.toml](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/porting.toml), `3e94ded68242708759034931f9861a9ac517bce1`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Stock QFIL package G0245D\_Gree\_user\_QFIL\_images.zip \(2.6 GB\) extracted: 573 files, incl. vmlinux 193 MB with symbols, boot.img, xbl.elf, M8996AAAAAAAAQ1234.elf, prog\_ufs\_firehose\_8996\_ddr.elf, NON-HLOS.bin 83 MB, splash.img, rawprogram\_unsparse\*.xml, gpt\_main\*.bin.
- Mainline Linux msm8996.dtsi supplies CPU/GIC/UFS/GPU/MDP5/SMMU resources \(pinned in soc.toml\).
- UniXNU format 2 device template and sheng reference repository reviewed.

### Configuration {#configuration-configuration}

- board.toml selects soc=msm8996, os\_profile=ios-16.5-20F66, payload volume G0245D, dram\_size 0x100000000, chip\_id 820.
- dts/g0245d.dts includes msm8996.dtsi, 4 GB memory at 0x80000000, cpu0-only stage 1, real splash\_region 0x83401000/0x23ff000.
- configs/g0245d\_defconfig enables the stage 1 minimal kernel set.
- kernel\_args extended with console=ttyHSL0,115200,n8 \(stock cmdline, BLSP2 UART2\).

### Procedure {#configuration-procedure}

- Created UniXNU-msm8996-common \(soc.toml, dts/msm8996.dtsi, configs, patches series\).
- Created this repository from examples/device with board values replaced.
- Extracted board.dtb from boot.img and transcribed board facts into dts/ and porting.toml.

### Development findings {#configuration-findings}

- local.toml.example now names the -ios checkout and spells out the build contract that goes with an unpinned SoC feed: feeds.toml keeps REQUIRED\_SOC\_COMMIT until a reviewed commit lands, so local.modules.msm8996 is the supported override in the meantime. The sample also records the Ghidra path the firmware analysis workflow expects and the shared cache directory, which are the only two entries a fresh host has to edit.
- MSM8996 GICv3 uses \#interrupt-cells = &lt;3&gt; \(SM8550 uses 4\): ArmCpu 3-cell path must be verified before enabling secondary CPUs.
- ShengUfs \(UFS 3.x/4.x\), Adreno740/AdrenoMetal \(A7xx\), DPU display and GENI serial do not cover MSM8996; new components are required \(NativeUfs8996, Adreno530, Mdp5, BlspI2c\).
- Stock kernel is Linux 3.18.20-perf \(GCC 4.9, 2018-11-16\) — a vendor CAF tree, not mainline; board.dtb is the authoritative hardware description.

### Completion criteria {#configuration-completion}

- SoC feed pinned to a reviewed commit; status shows the intended overrides and patch order; no REQUIRED\_ placeholders remain.

### Current limits {#configuration-limits}

- feeds.toml still pins REQUIRED\_SOC\_COMMIT; no host build yet.

### Next action {#configuration-next_action}

- Pin the SoC commit; run scripts/extract-files.py output through the Mu-Silicium platform draft.

### Evidence {#configuration-evidence}

- `source`: [firmware/extracted/G0245D\_Gree\_user\_QFIL\_images/board.dtb \(341047 bytes\) -&gt; board.dts \(16530 lines\).](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/board.toml)
- `source`: [README.md, AGENTS.md, LICENSE, scripts/, patches/xnu/series, REA-WORKFLOW.md added.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/configs/g0245d_defconfig)

## Firmware and boot {#firmware}

`implemented`

### Hardware and dependencies {#firmware-inputs}

- QFIL images classified by scripts/extract-files.py \(40 files, see proprietary-files.txt + firmware/g0245d-firmware.json\): xbl.elf, M8996AAAAAAAAQ1234.elf \(+ \_SENSOR variant\), RPM\_AAAAANAAR.elf, prog\_ufs\_firehose\_8996\_ddr.elf, NON-HLOS.bin 83 MB, adspso.bin 16 MB, BTFM.bin \(BT firmware\), G0245D\_fs\_image\_golden\_copy\_srdsds\_mbnautosel\_asdiv\_1031.img \(UFS golden copy\), splash.img, boot.img, board.dtb, rawprogram/gpt XMLs, qca\_cld\_wlan.ko.
- boot.img \(Android v0\): kernel\_addr 0x80008000, ramdisk\_addr 0x81000000, tags\_addr 0x80000100, page\_size 4096, cmdline at offset 64.
- Board identity: msm-id 0xf6/0x30000 \(MSM 8996 v3.0\), pmic-id 0x20009/0x2000a, board-id 0x03/0x00.

### Configuration {#firmware-configuration}

- Record the Mu-Silicium msm8996 platform configuration: \[uefi\_fd\] base/size, boot image parameters, BootShim flags.

### Procedure {#firmware-procedure}

- Follow the firmware stage of the porting guide with scripts/extract-files.py; record the actual commands.
- readelf/strings/python header parsing on xbl.elf, M8996AAAAAAAAQ1234.elf, emmc\_appsboot.mbn, splash.img \(pre-Ghidra layout pass, 2026-10-25\).

### Development findings {#firmware-findings}

- Partition map from rawprogram\_unsparse\*.xml \(4096 B sectors\): rpm@s6, xbl@s6\(xbl.elf\), tz@s262, hyp@s1286, fsg@s1542, sec@s2054, pmic@s2058, modem@s2314+24320s \(NON-HLOS.bin, 95 MiB\), dsp@s26634 \(adspso.bin\), mdtp@s30986, boot@s39690+16384s, misc@s73736, devcfg@s74120, aboot@s39178+256s \(emmc\_appsboot.mbn = the LK-based Android Bootloader\), persist@s8+1173s, cache@s8200, system@s56074, userdata@s74312, splash@s859852+8356s, lksecapp@s859147, keymaster@s859211, cmnlib@s859467, cmnlib64@s859595, bluetooth@s858891 \(BTFM.bin\), devinfo@s858890, weakchg@s868720, weakbat@s871792.
- Boot chain: PBL -&gt; xbl.elf \(XBL core @0x6208000, entry 0x6213de0; DDR training RWE @0x80200000/0xf0000; IMEM LOADs @0x21e000/0x207000/0x217800\) -&gt; emmc\_appsboot.mbn \(LK + aboot, aboot partition\) -&gt; boot.img kernel.
- M8996AAAAAAAAQ1234.elf is a combined XBL+QURT\(SLPI\) image \(entry 0xb0100000; segments 0xb0000000..0xb0429000; contains QURT kernel strings\) and is NOT programmed by any rawprogram XML - QFIL flat-build artifact only.
- emmc\_appsboot.mbn \(757884 B\): standard Qualcomm MBN \(ELF32 header describing 64-bit segments - readelf misparses it as ELF64\). e\_entry = 0x91600000; main PT\_LOAD: file 0x8000..0xb907c -&gt; 0x91600000..0x916b107c \(filesz 0xb107c, memsz 0xc4478, RWX\); no signature trailer; address mapping vaddr = 0x91600000 + \(file\_offset - 0x8000\), verified by 946 string-pointer literals \(e.g. '/G0245D\_shared/mdp5.c'\). Contains boot\_verifier.c strings, VERIFIED\_BOOT\_SIG, 'Android Bootloader - UART\_DM Initialized\!\!\!', ANDROID\! magic at file 0x7e168 \(vaddr 0x91676168\), DTB patching strings, bootselect A/B support; EMMC\_BOOT\_IMG\_HEADER\_ADDR = 0x8F6FF000 \(public MSM8996 LK constant\).
- splash.img format decoded: 1536-byte header 'SPLASH\!\!' \(width=1080, height=1920 as uint32 LE at +8/+12\) + exactly 3 RGB888 frames of 6220800 B \(18662400 B payload, 18663936 B total\). The MDP/ABL renders frame 0 into cont\_splash\_mem@0x83401000.
- vmlinux \(Linux 3.18.20-perf, AArch64 EXEC, entry 0xffffffc000080000\) symbol pass: cnss\_pci.c \(PCIe WLAN\), ufs\_qcom phy init/vreg helpers, mdss\_mdp.c, kgsl \(Adreno\), synaptics\_dsx\_i2c + synaptics\_rmi4\_i2c, fts\_ts \(both touch drivers compiled; DTS selects synaptics@20\), panel driver candidates nt35596/tm23\_g..tm30\_g compiled but DTS selects ft8716.
- boot.img kernel slot DTB table \(2026-10-25\): after the gzip stream \(8399161 B, decompressing to a 26375904 B ARM64 Image with text\_offset 0x80000 \(real kernel text at 0x80008000+0x80000=0x80088000, clear of the appended-DTB region 0x80000100-0x800536F7\), image\_size 0x1b88000, magic 'ARMd'\) follow 90 concatenated FDTs \(330177-349324 B each, 30944820 B total, no table header\). The 90 trees are the Qualcomm MSM8996/APQ8096 reference-board family \(FLUID, CDP, MTP, LiQUID, DragonBoard, ... variants\); FDT\#0 is 'MSM 8996 v3.0 FLUID' \(msm-id 0xf6/0x30000, board-id 0x03/0x00, pmic-id 0x20009/0x2000a/0/0\) and is byte-identical to the standalone board.dtb. aboot strings confirm the matcher: 'ERROR: Couldn't find the suitable DTB\!', 'qcom,pmic-id\(%d\) or qcom,board-id\(%d\) in device tree is not a multiple of \(%d %d\)', 'Failed to move/resize dtb buffer', 'Device tree addresses overlap with aboot addresses.'.
- xbl.elf XBL/UEFI memory map \(string table, 32 entries; embedded \_\_FILE\_\_ path QcomPkg/XBLCore/UefiPlatCfg.c\) resolves the firmware DDR carveouts: HLOS 0 0x80100000-0x80200000, XBL's own UEFI FD 0x80200000-0x80300000, Display Reserved 0x80400000-0x80C00000 \(8 MB, XBL early framebuffer\), HLOS 2 0x84000000-0x85800000, HYP 0x85800000-0x85E00000, SMEM 0x86000000-0x86200000, TZ 0x86400000-0x86600000, Stargate 0x87400000-0x88800000, PIL\_REGION 0x88800000-0x90F00000 \(135 MB = modem/ADSP/venus/MBA/wlan\). No separate fixed GPU \(Adreno\) carveout exists; GPU memory is carved at runtime via KGSL/PIL inside PIL\_REGION - the 'GPU/venus/mba carveout' open item is closed.
- The v305/v306 "flash OK but old kernel" symptom points at the boot layer \(backup/bootbak partition, cached boot, or a warm path that never reloads the kernel\) rather than a kernel defect; see the packaging and diagnostics areas.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented reservations.

### Current limits {#firmware-limits}

- Mu-Silicium msm8996 platform package does not exist yet; port from the closest MSM8996 UEFI reference.
- Ghidra must load emmc\_appsboot.mbn as raw binary: base 0x91600000, image = file\[0x8000:\] \(Qualcomm MBN ELF32 format, not a corrupt ELF64\) — per-Ghidra BootShim contract now captured in the packaging area.
- aboot boot\_verifier is non-fatal on a locked retail device \(unsigned boot.img still boots\); unlock skips verification. QFIL/E DL remains the flashing/bypass path if the boot partition is protected.

### Next action {#firmware-next_action}

- Draft the MSM8996 Mu-Silicium UEFI platform package and build the genuine stage-1 UEFI firmware volume; the current kernel-specific work continues in the diagnostics area.

### Evidence {#firmware-evidence}

- `source`: [readelf -h/-l/-S on xbl.elf \(17 program headers, no sections\) and M8996AAAAAAAAQ1234.elf \(8 LOAD segments, entry 0xb0100000\).](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/proprietary-files.txt)
- `source`: [python struct parse of emmc\_appsboot.mbn header + ANDROID\! @0x7e168 context; strings grep for boot\_verifier/VERIFIED\_BOOT\_SIG/DTB.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/extract-files.py)
- `source`: [splash.img header decode: 'SPLASH\!\!' magic, w=1080, h=1920, 3 frames x RGB888 = 18663936 B total.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/extract-qfil.sh)
- `source`: [readelf -sW vmlinux: fts\_ts/synaptics\_dsx\_i2c/cnss\_pci/ufs\_qcom/mdss\_mdp/kgsl symbols; strings: nt35596, tm23\_g..tm30\_g panel names.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/README.md)
- `source`: [rawprogram\_unsparse\*.xml full label-&gt;filename map \(boot/aboot/modem/xbl/splash/...\).](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/proprietary-files.txt)
- `source`: [xbl.elf strings -t x: 32-entry XBL/UEFI memory map table \(QcomPkg/XBLCore/UefiPlatCfg.c\); key DDR carveouts HLOS0 0x80100000, UEFI FD 0x80200000, Display Reserved 0x80400000/8MB, HLOS2 0x84000000, HYP 0x85800000, SMEM 0x86000000, TZ 0x86400000, Stargate 0x87400000, PIL\_REGION 0x88800000-0x90F00000 \(135 MB\).](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/extract-files.py)

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- 4x Kryo 280 \(Cortex-A72 class\), MPIDR 0x0/0x1/0x100/0x101, PSCI smc, GICv3 3-cell specifiers, 19.2 MHz timebase.

### Configuration {#cpu-configuration}

- cpu0 enabled in stage 1; cpu1..cpu3 disabled until the GIC 3-cell check passes.

### Procedure {#cpu-procedure}

- Build with cpu0-only; enable secondaries one at a time; verify IPI/timer per core.

### Development findings {#cpu-findings}

- Collect the per-CPU entry observation and the GIC specifier behavior.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- GICv3 3-cell specifier support in ArmCpu unverified.

### Next action {#cpu-next_action}

- Run scripts/check-gic-cells.sh against the ADT converter once a host build exists.

### Evidence {#cpu-evidence}

- `source`: [board.dts cpu nodes: compatible 'arm,cortex-a72','qcom,kryo'; reg &lt;0 0x0&gt;/&lt;0 0x1&gt;/&lt;0 0x100&gt;/&lt;0 0x101&gt;; enable-method 'qcom,psci'.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- DRAM 4 GB at 0x80000000; stock reserved-memory from board.dts: removed\_regions@85800000 0x3000000 \(48 MB\), modem\_region@88800000 0x6200000 \(98 MB\), peripheral\_region@8ea00000 0x2b00000 \(43 MB, slpi\), dfps\_data\_mem@83400000 0x1000, cont\_splash\_mem@83401000 0x23ff000 \(36 MB\), cont\_splash\_mem\_hdmi@b1c00000 0x23ff000; shared pools: adsp 4 MB, qseecom 0x1400000 \(20 MB\), secure 0x5c00000 \(92 MB\).
- xbl.elf program headers \(17 segments\): XBL/TZ core resident at 0x6208000-0x66b4400 \(low DDR, below the DRAM base\) and 0x85e00000-0x85ec9a08 \(inside removed\_regions\); DDR training scratch 0x80200000-0x81100000 \(transient\); IMEM 0x207000-0x219970.
- aboot resident image 0x91600000-0x916c4478 \(emmc\_appsboot.mbn main segment, entry 0x91600000\); aboot is still running when BootShim starts.
- BootShim handoff: kernel image window 0x80008000-0x81c03570 \(decompressed shim+FD + stock kernel BSS top\); tags 0x80000100; boot header read scratch 0x8F6FF000 inside peripheral\_region.
- smmu-v2 at 0xb40000 \(adreno\_smmu\); GPU carveout to be read from the XBL memory map.

### Configuration {#memory-configuration}

- Board DTS carries the contiguous DRAM range; ADT memory-map placeholders come from the generator.
- UniXNU FD placement fixed: FD\_BASE=0x92000000, FD\_SIZE=0x300000, in the free window 0x916c4478-0xb1c00000 \(about 508 MB\) above the aboot image and below cont\_splash\_mem\_hdmi; recorded as unixnu\_fd\_region in dts/g0245d.dts.
- Dynamic pools pinned at 0x178c00000-0x180000000 \(116 MB from the top of 4 GB\) so the layout matches the stock kernel carve.

### Procedure {#memory-procedure}

- Compare firmware RAM map, carveouts, framebuffer and payload allocations; record SMMU context ownership per DMA device.

### Development findings {#memory-findings}

- Collect the first handoff-region observation from the UEFI memory map.
- Free-window derivation: every firmware-owned DDR consumer at BootShim entry is below 0x916c4478 \(XBL/TZ 0x85e00000-0x85ec9a08, modem 0x88800000-0x8ea00000, peripheral 0x8ea00000-0x91500000, aboot 0x91600000-0x916c4478\) or above 0xb1c00000 \(hdmi splash 0xb1c00000-0xb3fff000\). The dynamic pools are carved by the Linux kernel, which never runs, so they are free at handoff; UniXNU pins them at the top of RAM instead.
- XBL/UEFI memory map \(xbl.elf string table, 32 entries; embedded \_\_FILE\_\_ path QcomPkg/XBLCore/UefiPlatCfg.c confirms it is the authoritative XBL memory map\) resolves the firmware carveouts: HLOS 0 0x80100000-0x80200000, XBL's own UEFI FD 0x80200000-0x80300000, Display Reserved 0x80400000-0x80C00000 \(8 MB, XBL early framebuffer, WRITE\_THROUGH\), HLOS 2 0x84000000-0x85800000, HYP 0x85800000-0x85E00000, SMEM 0x86000000-0x86200000, TZ\_STAT 0x86200000-0x86300000, TAGS 0x86300000-0x86400000, TZ 0x86400000-0x86600000, Stargate \(CPU DFD\) 0x87400000-0x88800000, PIL\_REGION 0x88800000-0x90F00000 \(135 MB = modem/ADSP/venus/MBA/wlan\). The XBL map has NO separate fixed GPU \(Adreno\) carveout — GPU memory is carved at runtime via KGSL/PIL inside PIL\_REGION; the 'GPU/venus/mba carveout' open item is therefore closed \(venus/MBA live inside PIL\_REGION; GPU is dynamic\).
- Free-window reconciliation against the XBL map: PIL\_REGION ends at 0x90F00000 and aboot starts at 0x91600000, so the gap 0x90F00000-0x91600000 \(\~7 MB\) plus 0x916c4478-0xb1c00000 are free at BootShim entry. FD\_BASE=0x92000000 sits inside that upper free window \(above aboot, below hdmi splash 0xb1c00000\), confirmed consistent with the XBL memory map. cont\_splash\_mem@0x83401000 \(36 MB, the GOP handoff framebuffer\) lies inside the XBL-free band 0x80C00000-0x84000000 \(between Display Reserved and HLOS 2\) and is owned by the ABL/Linux, not XBL.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- GPU carveout is dynamic \(no fixed region in the XBL map\); if UniXNU's Adreno530 needs a static reserved range, derive it from KGSL/Linux board.dts at enablement time rather than the XBL map.
- The 0x92000000 FD window is confirmed clear of aboot's decompression target \(kernel\_addr 0x80008000, per Ghidra\) and of every XBL carveout \(PIL\_REGION ends 0x90F00000, aboot 0x91600000-0x916c4478, hdmi splash 0xb1c00000\).

### Next action {#memory-next_action}

- Capture the XBL/UEFI memory map from the extracted xbl.elf and reconcile against the DTS carveouts; verify the aboot decompression destination in Ghidra before locking FD\_BASE.

### Evidence {#memory-evidence}

- `source`: [board.dts reserved-memory node transcribed verbatim into porting.toml inputs.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)
- `source`: [xbl.elf: 17 program headers parsed; LOAD segments cover 0x6208000/0x625f000/0x626a000/0x6680000/0x6683000/0x66a2000 \(low\), 0x85e00000/0x85e80000/0x85eb0000/0x85ec0000 \(high, inside removed\_regions\), 0x80200000 \(DDR training 0xf0000\), IMEM 0x21e000/0x207000/0x217800/0x219800.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/board.toml)
- `source`: [emmc\_appsboot.mbn MBN parse: entry 0x91600000, main segment file 0x8000..0xb907c -&gt; 0x91600000..0x916b907c.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)
- `source`: [boot.img v0 header: kernel\_addr 0x80008000 confirmed by vmlinux entry 0xffffffc000080000 \(PHYS\_OFFSET 0x80000000\).](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/board.toml)

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS 2.0 controller ufshc@624000, PHY ufsphy@627000, SPI 265; 64 GB part; stock GPT from the QFIL rawprogram XML \(4096 B sectors, multi-LUN\).
- Partition geometry from rawprogram\_unsparse\*.xml \(scripts/extract-files.py\): userdata LBA 74312..14526452 \(55.13 GiB\), system 56074..842457 \(3.00 GiB\), boot 39690..56073 \(64 MiB\), persist 8..1180, cache 8200..40986; board.toml now carries the real userdata window.
- UFS golden copy image present: G0245D\_fs\_image\_golden\_copy\_srdsds\_mbnautosel\_asdiv\_1031.img \(UFS firmware\).

### Configuration {#storage-configuration}

- userdata LBA geometry 74312..14526452 recorded in board.toml from the stock rawprogram XMLs.

### Procedure {#storage-procedure}

- Implement NativeUfs8996 \(UFS 2.0 register set, not ShengUfs\); then verify capacity, GPT and known blocks.
- Interim path for bring-up: CONFIG\_XNU\_SOURCE\_MOCKFS=y gives the kernel an in-memory root \(patch\_v289 mdevadd, rd=md0\), so mount root and PID1 exec can be exercised before any storage driver exists.

### Development findings {#storage-findings}

- NativeUfs8996 is board-local source rather than a catalog entry: no MSM8996 UFS transport is registered in UniXNU's components.toml. The id stays in \[components\].include because the build depends on it, not because it is published upstream: configs/g0245d\_defconfig force-loads build/native-ufs-8996/libNativeUfs8996.a and the bsd\_init probes call ufs8996\_ver / ufs8996\_uic\_\* directly, so dropping the archive fails the link with symbol\(s\) not found. Registering the transport upstream is what would turn this into an ordinary component.
- 2026-11-24 device observation: devfs\_kernel\_mount returns 0 and bsd\_init completes \(v303 mc vfs ret 0 -&gt; v300 dkm km ret 0 -&gt; v300 post devfs -&gt; siginit / utaskbootstrap / mountroot\_post\_hook done -&gt; v248 bsd init done\).
- mdevstrategy serves a 4096-byte read at blkoff 0 from the mockfs memory disk \(v312 devid 0 / count 4096 / bufmap ok / mdflags 1 / v313 read virt / v314 biodone ok\).
- Correction to an earlier entry in this file: PID1 exec of /sbin/launchd does NOT return 0. Probe v329 reports v329 pan i 2 with v329 pan err 8 and the expanded message 'Process 1 exec of /sbin/launchd failed, errno 8', i.e. ENOEXEC after the third attempt. The earlier 'v318 execve ret 0' line came from a different call site and was misread.
- The synthetic launchd image was itself invalid. mach\_header\_64 needs eight uint32 fields \(32 bytes\) and patch\_v289 emitted seven, so ncmds held 352 and sizeofcmds held 1. The loader walked 352 bogus load commands, which is what produced the EL1 data aborts \(ESR\_EC 0x25\) seen during exec.
- patch\_v330 rebuilds the image correctly: 392 bytes total, ncmds=2, sizeofcmds=360, cpusubtype=ARM64\_ALL, LC\_SEGMENT\_64 with filesize matching the real 0x100c bytes, and the standard 34-field arm64 thread state \(count=68, cpsr=0 for EL0t, pc=0x101000, sp=0x102000\).
- After the image fix the next wall is PID1's scratch page. load\_init\_program allocates it with mach\_vm\_allocate\_kernel\(current\_map\(\), VM\_FLAGS\_ANYWHERE, ...\) and discards the return value, so the page can land at 0x1000 with only a lazy mapping; copyout then faults on every byte \(v328 far 0x1000 followed by repeated ESR\_EC 0x25\). patch\_v331 logs the allocation result and attempts vm\_map\_wire\_kernel on that page.
- Linking the NativeUfs8996 archive \(v321/v322\) reproducibly breaks the exec path even with no ufshc device-tree node enabled, so the driver is kept out of the kernel link.
- The UFS 2.0 controller has not been brought up on hardware: no link-up, capacity read or GPT parse has been observed.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory. Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata. Root: the configured volume mounts and launchd starts.

### Current limits {#storage-limits}

- The UFS driver exists only as a read-only register probe \(drivers/NativeUfs8996\). It is not linked because linking it destabilises the exec path, so CONFIG\_XNU\_BUILD\_ARCHIVES and CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES are off in configs/g0245d\_defconfig.
- The mounted root is mockfs \(RAM\), not UFS, and the launchd it execs is a synthetic Mach-O rather than the real binary.
- As of the last verified image the exec still does not complete: it ends either in ENOEXEC or in an early data abort while copying argv into the scratch page.

### Next action {#storage-next_action}

- Make PID1's scratch page usable: check the mach\_vm\_allocate\_kernel return value and wire the page explicitly, or fix the pmap fault path for the first manufactured process, then confirm execve returns 0.
- Then implement the real UFS 2.0 init path: clocks and resets from the QFIL GCC table, UIC DME\_LINKSTARTUP, UTRL/UTRD transfers, and a GPT parse that matches the rawprogram extents.
- Root-cause why merely linking NativeUfs8996 disturbs exec before enabling that driver again.

### Evidence {#storage-evidence}

- `source`: [rawprogram\_unsparse\*.xml and gpt\_main\*.bin parsed; firehose programmer prog\_ufs\_firehose\_8996\_ddr.elf present.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/board.toml)
- `source`: [firmware/g0245d-firmware.json carries the per-partition LBA table.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/extract-qfil.sh)
- `device`: [devfs\_mount completes once the SHA-256 in vm\_kernel\_addrhash\_internal is replaced by an integer mix; the trace advances 74 lines past v304's dm kalloc freeze.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/patch_v311.py)
  Command: <code>fastboot flash boot auto/v311/boot.img &amp;&amp; fastboot reboot; photo of the on-screen trace ring</code>. Revision: `eebf337e89a70e511ecb0376b531da8b4b699e11`.
- `device`: [devfs\_kernel\_mount returns 0, siginit / utaskbootstrap / mountroot\_post\_hook complete, bsd\_init returns \(v248 bsd init done\).](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/patch_v320.py)
  Command: <code>fastboot flash boot auto/v320/boot.img &amp;&amp; fastboot reboot; photo of the on-screen trace ring</code>. Revision: `eebf337e89a70e511ecb0376b531da8b4b699e11`.
- `device`: [mdevstrategy serves a 4096-byte read from the mockfs memory disk \(v313 read virt, v314 biodone ok\) before exec runs.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/patch_v320.py)
  Command: <code>fastboot flash boot auto/v320/boot.img &amp;&amp; fastboot reboot; read the final heartbeat and label</code>. Revision: `eebf337e89a70e511ecb0376b531da8b4b699e11`.
- `device`: [v329 pan i 2 / v329 pan err 8 / 'Process 1 exec of /sbin/launchd failed, errno 8' prove the exec result was ENOEXEC, correcting the earlier v320-based reading.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/patch_v329.py)
  Command: <code>fastboot flash boot auto/v329/boot.img &amp;&amp; fastboot reboot; photo of the trace ring</code>. Revision: `9def9a981e9e15a45680c5bf690659b7f165d290`.
- `device`: [with the rebuilt Mach-O the ENOEXEC disappears; the failure moves to v328 far 0x1000 plus repeated ESR\_EC 0x25, i.e. the scratch-page copyout.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/patch_v330.py)
  Command: <code>fastboot flash boot auto/v330/boot.img &amp;&amp; fastboot reboot; photo of the trace ring</code>. Revision: `9def9a981e9e15a45680c5bf690659b7f165d290`.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- MDP5 mdss@900000, mdp@901000, DSI0 dsi@994000, DSI PHY 28nm@994400.
- Panel identified: FocalTech ft8716 1080p video mode DSI panel \(qcom,mdss\_dsi\_ft8716\_1080p\_video\). 1080x1920, 60 fps, 24 bpp rgb\_swap\_rgb, 4 lanes, burst mode; porches hfp 32/hbp 32/hpw 4, vfp 16/vbp 16/vpw 2; backlight min 1 max 953; reset sequence \[1,10,0,10,1,10\] ms; lp11-init.
- Full DCS on/off sequences decoded into dts/panel-ft8716.txt \(18 on packets + 2 off packets, qcom binding format\).

### Configuration {#display-configuration}

- Stage 1 uses the firmware framebuffer \(GOP handoff\) via GopFramebuffer; splash\_region 0x83401000/0x23ff000 now recorded in board.toml and dts.

### Procedure {#display-procedure}

- Read the ABL framebuffer log for base/size/stride; enable GopFramebuffer; then implement Mdp5 native path with dts/panel-ft8716.txt.

### Development findings {#display-findings}

- Collect the first known-frame observation with geometry and colors.
- splash.img holds 3 RGB888 frames of 1080x1920 behind a 'SPLASH\!\!' header; the ABL/MDP decodes one frame into cont\_splash\_mem@0x83401000 - the handoff framebuffer is RGB888 \(3 B/px\) while the panel runs 24bpp rgb\_swap\_rgb, so GopFramebuffer must declare the actual splash pixel format.
- xbl.elf reserves 'Display Reserved' 0x80400000-0x80C00000 \(8 MB, WRITE\_THROUGH\) as the XBL early framebuffer, distinct from the ABL-&gt;OS continuous splash cont\_splash\_mem@0x83401000 \(36 MB\). The UniXNU GOP handoff framebuffer is cont\_splash\_mem@0x83401000 with geometry 1080x1920 and RGB888 stride \(from splash.img decode\); XBL's Display Reserved region is not used by UniXNU and may be reclaimed.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Backlight controller \(PMIC LPG vs WLED\) still to confirm from the DTS pwm/wled node; panel status-command reg-read mode needs the DSI 2.0 read path.

### Next action {#display-next_action}

- Locate the backlight node \(qcom,mdss-dsi-bl-pmic-control-type\) in board.dts; implement Mdp5 + DSI 0 controller stage.

### Evidence {#display-evidence}

- `source`: [board.dts line 1510: qcom,mdss\_dsi\_ft8716\_1080p\_video with full timing/porch/init data.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/panel-ft8716.txt)
- `source`: [splash.img: 'SPLASH\!\!' header w=1080 h=1920 + 3x6220800 B RGB888 frames \(total 18663936 B\).](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Touch identified: Synaptics DSX \(compatible 'synaptics,dsx'\) at I2C 0x20 on i2c@75ba000 \(BLSP2 I2C, SPI 106, 400 kHz\), irq GPIO 125 \(active-high\), reset GPIO 89, regulators vdd/avdd; display coords 0..1599 x 0..2559, panel coords 0..1599 x 0..2703.
- Fingerprint: Goodix GF on SPI \(goodix,gf, 10 MHz\), irq GPIO 121, reset GPIO 51.
- Hardware buttons hold/voldown/volup.

### Configuration {#input-configuration}

- Button HID mapping mirrors sheng \(home-button-type = 2\).

### Procedure {#input-procedure}

- Implement BlspI2c; port a Synaptics DSX \(S3xxx/S3700\) touch driver; verify coordinate scaling.

### Development findings {#input-findings}

- Collect the first I2C scan and touch report observation.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Touch firmware \(Synaptics PR = product ID / config image\) not yet identified; display/panel coord mismatch \(1600x2560 vs 1080x1920\) needs the DSX config blob.

### Next action {#input-next_action}

- REA: locate the synaptics config/firmware blob \(persist partition or touch firmware file\) and extract the product ID; then implement BlspI2c + DSX driver.

### Evidence {#input-evidence}

- `source`: [board.dts line 4608: synaptics@20 on i2c@75ba000 with gpio/regulator/coords.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)
- `source`: [board.dts line 8326: goodix\_touchfinger@0 \(fingerprint, SPI\).](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 530 \(qcom,adreno-530.2\) gpu@b00000, SPI 300, smmu-v2 0xb40000; GPU reserved memory to be read from the XBL memory map.

### Configuration {#gpu-configuration}

- GPU disabled in stage 1-3; Metal acceleration is a later milestone.

### Procedure {#gpu-procedure}

- Implement Adreno530 \(A5xx KGSL register set, GMU-equivalent, ZAP firmware adoption\) and an A5xx Metal translation path.

### Development findings {#gpu-findings}

- Collect the first submission/fence observation.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Adreno740/AdrenoMetal are A7xx-only; the A5xx stack is new work with no catalog component.

### Next action {#gpu-next_action}

- Inventory the KGSL/GMU firmware blobs from the QFIL package with REA \(gpu firmware in NON-HLOS.bin / vendor partition\).

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Wi-Fi/BT identified: QCA6174. CNSS PCIe node \(qcom,cnss, wlan-en-gpio 0xf9 0x08, bootstrap gpio 46, 4 regulators, 4-case bus voting\) + bt\_qca6174 node \(reset gpio 0xf9 0x13, 4 regulators with voltage levels\) + qca\_cld\_wlan.ko module in the QFIL package.
- PCIe controllers at 0x600000/0x608000/0x610000.

### Configuration {#network-configuration}

- Wi-Fi enablement follows the PCIe stage; the CNSS regulators/GPIOs are recorded here for the driver.

### Procedure {#network-procedure}

- Bring up PCIe root complex; port a CNSS/QCA6174 host driver \(ath10k-family CNSS or qcacld\) and the BT UART path \(bt\_qca6174 + BTFM.bin\).

### Development findings {#network-findings}

- Collect the first scan/association observation.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- QCA6174 firmware blobs \(wlan mdsp mbn + board bin + BTFM.bin\) present in the package but the host-driver port \(CNSS probe/PCIe power sequencing\) is unstarted.

### Next action {#network-next_action}

- REA: inventory the QCA6174 firmware set from the QFIL package; map CNSS register accesses from qca\_cld\_wlan.ko.

### Evidence {#network-evidence}

- `source`: [board.dts line 8176: qcom,cnss node; line 16507: bt\_qca6174 node; qca\_cld\_wlan.ko in QFIL images.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- ADSP \(slpi\) region 0x8ea00000/43 MB with pas-id 0x0c, edge 'dsps', smem-id 0x1a8, gpio err-fatal/proxy-unvote/err-ready 0x152; glink/smp2p peers, Q6 DSP firmware \(adsp.mbn / slpi.mbn\).

### Configuration {#audio-configuration}

- Audio deferred until DSP glink transport works.

### Procedure {#audio-procedure}

- Adopt the Q6 firmware through QcomMdt; bring up QcomGlink/QcomSmp2p against msm8996 RPM.

### Development findings {#audio-findings}

- Collect the first DSP boot and route observation.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- DSP firmware and glink channel layout unverified.

### Next action {#audio-next_action}

- Extract slpi/adsp firmware; confirm the glink edge layout against the stock sources.

### Evidence {#audio-evidence}

- `source`: [board.dts line 8208: qcom,ssc@1c00000 \(slpi\) with full PAS/glink properties.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- RPM glink \(rpm-msg-ram@68000\), tcsr\_mutex@740000, SPMI bus@400f000, regulators; battery itech\_3000mah \(max 4.26 V, cut-off 3.30 V, term 100 mA, 2000 mA fast charge, full fg-profile-data\).
- tsens@4ad000 \(8 sensors\) for thermal.

### Configuration {#power-configuration}

- sleep-disabled = 1 until suspend is implemented.

### Procedure {#power-procedure}

- Bring up QcomRpmh/QcomSmem against the msm8996 RPM; then battery and CPU frequency policy.

### Development findings {#power-findings}

- Collect the first RPM transaction and regulator observation.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- RPM firmware protocol version unverified.

### Next action {#power-next_action}

- Confirm the RPM message RAM layout from the stock XBL.

### Evidence {#power-evidence}

- `source`: [board.dts qcom,battery-data + qcom,itech-3000mah node transcribed.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)

## Image assembly {#packaging}

`implemented`

### Hardware and dependencies {#packaging-inputs}

- Android boot image v0 header from the stock boot.img \(scripts/extract-files.py\): kernel\_addr 0x80008000, ramdisk\_addr 0x81000000, tags\_addr 0x80000100, page\_size 4096, kernel 39343981 B, ramdisk 7778033 B.
- Stock cmdline \(v0 header, offset 64\): 'console=ttyHSL0,115200,n8 androidboot.console=ttyHSL0 androidboot.hardware=qcom user\_debug=31 msm\_rtb.filter=0x237 ehci-hcd.park=3 lpm\_levels.sleep\_disabled=1 cma=32M@0-0xffffffff'.
- Mu-Silicium msmoot image config; payload volume G0245D 192 MiB inside userdata \(LBA 74312..14526452\).

### Configuration {#packaging-configuration}

- \[bootimg\] dtb\_node carries the real cont\_splash\_region 0x83401000/0x23ff000 for the stock bootloader.

### Procedure {#packaging-procedure}

- Pack the boot image; verify header, ramdisk\_bytes and DTB round-trip; flash with fastboot.

### Development findings {#packaging-findings}

- scripts/package.sh is the device-independent release entry point imported from the pinned tools baseline: it reads \[package\].unixnu from board.toml and forwards to \`unixnu release\`, so board changes stay in board.toml and the script is never edited per device. Its hash is pinned in ci/pins.toml.
- The archived build wrappers under docs/bringup/build-scripts/ are the transcript of the v456-v520 packaging line \(per-version run-\*.sh around the unixnu payload and bootimg steps\). They were de-sensitised to $HOME in the same pass and are kept for traceability only; the live entry point is scripts/linux/auto-v212-pipeline.sh.
- Boot chain on G0245D is LK-based \(not UEFI\): xbl.elf -&gt; emmc\_appsboot.mbn \(aboot\) -&gt; boot.img. BootShim therefore replaces the boot.img kernel slot; aboot still parses the ANDROID\! header, verifies the image \(boot\_verifier.c / VERIFIED\_BOOT\_SIG\) and patches the DTB chosen/bootargs before jumping to the kernel entry.
- aboot DTB strings confirm it supports appended-DTB boot.img variants and moves/resizes the dtb buffer, so the BootShim image can carry a DTB for the UEFI stage.
- Stock boot.img kernel slot is gzip\(ARM64 Image\) + FDT appended with no gap: gzip stream 8399161 B decompresses to a 26375904 B Image \(text\_offset 0x80000 — CORRECTED from the earlier 0x0 note; image\_size 0x1b88000, magic 'ARMd', code0 0x91005a4d\), immediately followed by a 341047 B FDT byte-identical to the standalone board.dtb. Real kernel text sits at 0x80008000+0x80000=0x80088000, clear of the appended-DTB region 0x80000100-0x800536F7. The appended-DTB path is therefore already proven on this aboot: UniXNU packs gzip\(BootShim+FD\)+DTB the same way.
- Ghidra raw-binary analysis of emmc\_appsboot.mbn \(base 0x91600000, image file\[0x8000:\], pyghidra decompilation of FUN\_91635204 = boot-from-mmc and FUN\_91634f74 = boot\_linux jump\) answers the BootShim five-question contract: \(1\) GZIP TARGET — gunzip output is memcpy'd to kernel\_addr 0x80008000 via FUN\_916484e0 \(memcpy\); \(2\) APPENDED-DTB COPY — FUN\_9161981c matches one of the 90 FDTs by qcom,msm-id/board-id/pmic-id and memcpy's it to tags\_addr 0x80000100 \(same dest for both the dtb\_size==0 appended path and the QCDT path\); a 'Tags addresses overlap with aboot' guard exists but protects only the aboot image, not the kernel window; \(3\) JUMP CONTRACT — FUN\_91634f74 patches the DTB \(update\_device\_tree\), checks \*\(kernel+0x38\)=='ARMd', builds a TZ-handoff struct \(\_DAT\_916b7000: +0x00 DTB/tags\_addr, +0x48 kernel\_entry\), then issues an SCM call \(FUN\_9161b2bc scm cmd=\(1&lt;&lt;10\)\|0xf, or FUN\_9161b508 scm\_call id=0x200010f\); TrustZone sets x0=DTB and jumps to kernel\_entry=0x80008000; aboot never returns \(a return prints 'Failed to jump to kernel'\); the 32-bit fallback is \(\*entry\)\(0, dtb, x2\); \(4\) ARM64 HEADER CHECK — double-validated: FUN\_91635204's FUN\_91633e50\(0x916b9b80, \*\(img+0x38\)==0x644d5241\) and FUN\_91634f74's \`if\(\*\(int\*\)\(kernel+0x38\)==0x644d5241\)\`; BootShim MUST keep a valid ARM64 header with the 'ARMd' magic; \(5\) boot\_verifier GATING — at DAT\_9168da00==1 \(unlocked\) FUN\_9160f7cc returns success immediately; FUN\_91635160 prints 'Device is unlocked\! Skipping verification...' and mdelay\(5000\); gating is PATH A \(skip sig verify\) iff unlocked &amp;&amp; \_DAT\_916b8af4==0, else PATH B \(FUN\_91633d24\). PATH B failures are NON-FATAL \(print only; \_DAT\_916b8b00 set; 'androidboot.authorized\_kernel=false' appended to cmdline by FUN\_9163436c\) and never block a normal boot \(fastboot\_flag==0\). Conclusion: a locked retail G0245D with an unsigned boot.img still boots \(errors printed, launch not blocked\); an unlocked device skips verification entirely.
- Header address fixup \(FUN\_91633e50\) passes kernel\_addr/ramdisk\_addr/tags\_addr through a memory-map identity translation for DDR \(FUN\_91603c1c reads the 64-bit base 0x916b2528 = 0x80000000 for the 4 GB part; DDR addresses map to themselves\), so the effective load addresses remain 0x80008000 / 0x81000000 / 0x80000100 — consistent with the v0 header and safe for FD\_BASE=0x92000000 \(above aboot 0x916c4478, below hdmi splash 0xb1c00000; aboot decompresses only into 0x80008000, never into the FD window\).
- BootShim entry state: aboot decompresses the gzip stream to kernel\_addr 0x80008000 \(vmlinux entry 0xffffffc000080000 confirms PHYS\_OFFSET 0x80000000\) and jumps there with x0 pointing at the appended DTB at tags\_addr 0x80000100. The decompressed image starts with the ARM64 header, so the shim must keep REQUIRES\_KERNEL\_HEADER=1 semantics with a valid head.S-style code0 branch.
- BootShim.S WRITTEN \(uefi-g0245d/BootShim/BootShim.S\) implements this exact contract: REQUIRES\_KERNEL\_HEADER=1 emits the ARM64 head \(code0 \`b\` to real entry, +0x38 magic 0x644d5241, +0x08 = FD\_BASE 0x92000000, +0x10 = len\(shim\)+FD\_SIZE\); runtime preserves x0=DTB, relocates the firmware volume from \(load+shim\_size\) to FD\_BASE 0x92000000 and branches to the UEFI SEC entry. clang --target=aarch64-none-elf compiled it to a 120-byte shim.o that passes every package-g0245d-boot.py assertion \(ARM\\x64 magic, header fields, \_Payload at end\).
- v298-v306 \(2026-11-23\): every version built a kernel.macho, packed a 56,741,888-byte boot.img \(v305 md5 70aa12b2e75221fdfd101542a486d01f, v306 md5 4047de719134bd6dbbe65f676d917c89\), verified each probe string inside boot.img and payload, and flashed over fastboot with OK. No v305/v306 text appeared on screen and the v304 trace sequence continued, a conclusion superseded by v366 on-device evidence, which proves that a newer kernel does execute.

### Completion criteria {#packaging-completion}

- BootShim stage 1 implemented and the boot image packs end-to-end: gzip\(120-byte shim + 0x300000 FD\) + single appended DTB, v0 header round-trip, gzip/FD/DTB round-trip, 16384 B container within the 64 MiB boot partition. The image is structurally accepted by aboot per the Ghidra-proven contract; flashing to hardware is the only remaining step.

### Current limits {#packaging-limits}

- Stock bootloader unlock state confirmed by Ghidra: a locked retail G0245D boots an unsigned boot.img \(boot\_verifier errors are non-fatal\); unlock \(fastboot oem unlock, writes DAT\_916902f4\) skips verification entirely. QFIL/E DL remains the flashing/bypass path if the boot partition is write-protected.
- The stock cmdline requests cma=32M and lpm\_levels.sleep\_disabled=1; UniXNU supplies its own cmdline, so these are informational only.
- BootShim code at kernel\_addr 0x80008000 must avoid the appended-DTB region 0x80000100-0x800536F7; it is placed above it, so the default layout is safe. FD\_BASE=0x92000000 is confirmed clear of aboot's decompression target.
- SILICIUM\_UEFI.fd in this build is a PLACEHOLDER \(0x300000 bytes, marked G0245D-PLACEHOLDER-UEFI-FD-V0\). A real firmware volume needs the Mu-Silicium EDK2 framework \(not fetchable in this sandbox\), nasm \(missing on PATH\) and the msm8996 NativeUfs8996/Adreno530/Mdp5/BlspI2c components \(upstream not yet written\); build it on a full Linux/macOS host then re-run package-g0245d-boot.py.

### Next action {#packaging-next_action}

- Current device step: confirm v367 executes, then use the ESR/FAR/PC/x0/x1 evidence to identify the post-switch EL1 data abort before selecting a kernel fix.

### Evidence {#packaging-evidence}

- `source`: [boot.img v0 header parsed; cmdline at offset 64 \(name\[16\]+unused\[2\] precede it\).](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/package-g0245d-boot.py)
- `source`: [boot.img kernel slot: zlib decompressobj\(31\) -&gt; 26375904 B Image + unused\_data starting d0 0d fe ed \(FDT totalsize 341047\), byte-identical to board.dtb.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/board.toml)
- `source`: [boot.img DTB table: 90 concatenated FDTs \(each 330177-349324 B, totals 30944820 B, no index header\) after the gzip stream; FDT\#0 == board.dtb; root ids qcom,msm-id=&lt;0xf6 0x30000&gt;, qcom,board-id=&lt;0x03 0x00&gt;, qcom,pmic-id=&lt;0x20009 0x2000a 0x00 0x00&gt;.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/flash-boot.sh)
- `source`: [vmlinux ELF64 LOAD segments: entry 0xffffffc000080000, phys 0x80008000-0x81c03570.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/package-g0245d-boot.py)
- `source`: [emmc\_appsboot.mbn strings: boot\_verifier.c, VERIFIED\_BOOT\_SIG, 'Failed to jump to kernel', 'Cannot update chosen node \[bootargs\]', ANDROID\! @0x7e168; aboot partition mapping from rawprogram XML.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/board.toml)
- `source`: [scripts/package-g0245d-boot.py end-to-end validated: real 120-byte BootShim \(clang, REQUIRES\_KERNEL\_HEADER=1\) + 0x300000 FD \(placeholder\) -&gt; gzip\(shim+FD\)+DTB container; v0 header round-trip, gzip/FD/appended-DTB round-trip, 16384 B container inside the 64 MiB boot partition; g0245d-uefi.img written to build/g0245d/boot/.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/flash-boot.sh)
- `source`: [Ghidra raw-binary analysis of emmc\_appsboot.mbn \(pyghidra, base 0x91600000, image file\[0x8000:\], analyze=False on the existing project at /tmp/test-proj-arm32\): decompiled FUN\_91635204 \(boot-from-mmc: read boot.img -&gt; gunzip to buffer tail -&gt; FUN\_916484e0 memcpy to kernel\_addr 0x80008000 -&gt; FUN\_9161981c DTB match -&gt; memcpy to tags\_addr 0x80000100 -&gt; FUN\_91633e50 header fixup\), FUN\_91634f74 \(boot\_linux: update\_device\_tree -&gt; 'ARMd' check at +0x38 -&gt; SCM call FUN\_9161b2bc scm cmd \(1&lt;&lt;10\)\|0xf / FUN\_9161b508 id 0x200010f -&gt; TZ jumps kernel\_entry with x0=DTB\), and the boot\_verifier gate \(FUN\_9160f7cc / FUN\_91635160 / FUN\_91633d24 / FUN\_9163436c\); xref/string scans over 102515 instructions across 725116 B.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/package-g0245d-boot.py)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Serial console confirmed: BLSP2 UART2 @ 0x75b0000, SPI 114 \(0x72\), status ok in the stock DTS; cmdline console=ttyHSL0,115200,n8.
- USB Type-C debug cable; vmlinux \(193 MB with symbols\) available for offline analysis of the stock kernel.

### Configuration {#diagnostics-configuration}

- kernel\_args carries console=ttyHSL0,115200,n8 for the serial stage.

### Procedure {#diagnostics-procedure}

- Add the firmware log exporter; capture QR logs; then persistent capture after storage works.

### Development findings {#diagnostics-findings}

- The Device documentation check now runs the unchanged official record checker from ci/upstream/ with the tested midopix component catalog from ci/fork/. The strict upstream catalog fails on \`device: unknown component NativeUfs8996\`; the pinned fork catalog adds the board-local MSM8996 components and their dependencies. Both the checker and catalogs are SHA-256 pinned in ci/pins.toml, so a silent upstream drift cannot change the verdict.
- The v386-v406 diagnostic helpers, the pipelines/ flash-and-watchdog scripts and the host-side guards \(scripts/desensitize.py, scripts/linux/check-public-safety.py\) are the reproducible form of these probes: build-host paths now read $HOME and the device serial reads $G0245D\_SERIAL, so the same tree runs unchanged on another machine. desensitize.py is pattern-only and idempotent; check-public-safety.py ignores 16-digit all-identical runs, which were a false positive on a quoted NULL read-back.
- v366 photos \(2026-11-25\): after flash, trace ring showed v356 post and repeated v357 s9, followed by v329 panic msg / Kernel data abort / v328 ec 37; heartbeat advanced. This proves the newer kernel executed and passed the prior pmap/TLBI switch blocker before hitting a new EL1 DABORT. v367 \(boot MD5 6b21b112fb20d35a56fc7a5f43479971\) was flashed successfully on 2026-11-25, but fresh post-boot display evidence is pending.
- The applied XNU osfmk/arm/machine\_routines\_apple.c defines configure\_timer\_apple\_regs\(\), configure\_misc\_apple\_boot\_args\(\) and configure\_misc\_apple\_regs\(\) as empty functions. An Apple-specific register trap is not established; wfe\_timeout\_configure\(\) and wfe\_timeout\_init\(\) in osfmk/arm64/machine\_routines.c remain active candidates.
- The v212 diagnostic-only patch is applied and its kernel finished compiling on 2026-11-20 \(kernel.macho sha256 870dd404469d7a643d6d686edd78dffaf42a227f1817e8ec58cb650962c404ee\); the payload was rebuilt \(24 MiB\) and verified to contain that kernel. No boot image was packed: linux/ios-pipeline.py aborted at its staged-kernel readback \(FileNotFoundError on payload/stage/EFI/UniXNU/Payloads/kernel.macho\), so v212 has not been flashed. Its sequential checkpoints are 1660 before configure\_timer\_apple\_regs\(\), 1680 after it, 1700 after wfe\_timeout\_configure\(\), 1720 after wfe\_timeout\_init\(\), 1740 after configure\_misc\_apple\_boot\_args\(\), and 1760 after configure\_misc\_apple\_regs\(\). These execute between existing raw 1500 and raw 1520; raw 1480 remains the later arm\_vm\_init\(\) entry boundary. No v212 boot or fault location is verified yet.
- v298-v306 \(2026-11-23\): on-device framebuffer trace probes followed the XNU VFS root-mount chain: v298 reached VFS\_ROOT, v300 entered namei, v301 froze in lookup\_consider\_update\_cache \(name cache\), v302 bypassed the name cache and reached mount\_common, v303 passed mount\_common \(mount\_zone Z\_WAITOK\), and v304 entered devfs\_mount \(dm kalloc ok\) before the DEVFS\_LOCK region.
- Historical screen-era detail: the v298-v306 ring once appeared to continue v304; that observation was later superseded by the 2026-11-25 v366 photos, which prove a newer kernel executed. The trace\_seq value itself restarts on a real reboot, while a static screen can retain a prior value.
- Historical: v305/v306 boot images once appeared not to change the on-screen trace, and the boot-layer blocker was inferred from that limited evidence. v366 photos later proved newer kernels execute, so this old inference is void; the current blocker is the post-switch EL1 DABORT.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Device availability not established; serial line wiring from the service manual.

### Next action {#diagnostics-next_action}

- Inspect the first fresh post-v367 screen or BLSP2 UART2 log; confirm whether v367 executes, then read ESR/FAR/PC/x0/x1 and map the faulting symbol before selecting a code fix.
- Confirm the debug UART wiring and cable from the service manual; use the stock vmlinux + board.dts for offline driver reference.

### Evidence {#diagnostics-evidence}

- `source`: [The stock DTS reference records serial@075b0000 enabled and serial@07570000 disabled; a captured XNU serial log is still pending.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/dts/g0245d.dts)
- `source`: [The raw 1500 marker follows boot\_progress\_init\(\); raw 1520 follows configure\_timer\_apple\_regs\(\), wfe\_timeout\_configure\(\), wfe\_timeout\_init\(\), configure\_misc\_apple\_boot\_args\(\) and configure\_misc\_apple\_regs\(\). Local v211 photo IMG\_20261120\_151717.jpg contains the former marker and lacks the latter at its calibrated position; the photo is not published in this repository.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/patches/xnu/zzz211-g0245d-ios165-midinit-marks.patch)
- `source`: [Adds six checkpoints using the existing framebuffer helper without changing initialization calls. The applied arm\_init.c in the build tree reverse-applies this patch cleanly, and the compiled kernel carries the six new band store sites. No image or device success is asserted.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/patches/xnu/zzz212-g0245d-ios165-timer-wfe-marks.patch)
- `source`: [v298 probe set first reached VFS\_ROOT; the cumulative v298-v306 checkpoint series is committed in scripts/linux/.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/patch_v298.py)
- `source`: [v306 adds a BOOT SENTINEL at kernel\_bootstrap\(\) \(startup.c\) as the earliest on-screen marker, used to prove whether a freshly flashed kernel actually executes.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/patch_v306.py)
- `device`: [v367 boot image MD5 6b21b112fb20d35a56fc7a5f43479971. Built and flashed successfully to serial $G0245D\_SERIAL on 2026-11-25; fastboot product MSM8996, flash and reboot returned OKAY. Await new post-boot screen/serial evidence before claiming v367 executed.](https://github.com/midopix/UniXNU-g0245d-ios/blob/3e94ded68242708759034931f9861a9ac517bce1/scripts/linux/pipelines/v367-pipeline.sh)
  Command: <code>fastboot -s $G0245D_SERIAL flash boot auto/v367/boot.img &amp;&amp; fastboot -s $G0245D_SERIAL reboot</code>. Revision: `eebf337e89a70e511ecb0376b531da8b4b699e11`.

</div>
