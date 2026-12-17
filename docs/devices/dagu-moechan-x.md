# Xiaomi Pad 5 Pro 12.4 \(dagu\), China-region Wi-Fi model 22081281AC, SM8250-AC, iPadOS 17.7.11 / arm64 target \(Moechan-X\)

[Moechan-X/UniXNU-dagu](https://github.com/Moechan-X/UniXNU-dagu)

<div v-pre>

Bring-up repository for the Xiaomi Pad 5 Pro 12.4 \(dagu, China-region Wi-Fi, 22081281AC\). Inputs from public DTS, the unit itself \(bootloader unlocked\) and a UEFIReader dump of the stock xbl.elf. The Mu-Silicium firmware package lives in the private sibling repository Moechan-X/uefi-dagu and images build on the official macOS GitHub runner. The XNU kernel boots on the unit repeatedly through fastboot boot and reaches the end of arm\_vm\_init under an on-panel boot-progress diagnostic; iPadOS userspace has not been reached yet and no partition has been flashed.

Source record: [porting.toml](https://github.com/Moechan-X/UniXNU-dagu/blob/07e38b963e35c354ebf8c05c64e04b3fab3c6731/porting.toml), `07e38b963e35c354ebf8c05c64e04b3fab3c6731`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `host-verified` |
| [Storage and root](#storage) | `host-verified` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Board identity: Xiaomi Pad 5 Pro 12.4, China-region Wi-Fi, codename dagu, model 22081281AC.
- SoC: Qualcomm SM8250-AC \(Snapdragon 870\), Adreno 650, octa-core Kryo 585.
- Intended OS profile: ipados-17.7.11-21H461 \(iPadOS 17 / arm64\). iPadOS 27 and macOS 27 / arm64e are not selected.
- SoC feed: FFT-infra/UniXNU-sm8250-common commit 166235ec2480ff0992627b7aafa15c65ce6b4efa \(community SM8250 common; no UniXNU-org SM8250 repository\).
- Closest software cousins: elish \(Pad 5 Pro 11-inch Wi-Fi\) and enuma \(Pad 5 Pro 5G\). umi is a farther SM8250 phone reference; SoC-level items only.

### Configuration {#configuration-configuration}

- board.toml schema\_version = 2, board.name = dagu, board.soc = SM8250-AC, board.soc\_source = sm8250, board.os\_profile = ipados-17.7.11-21H461, board.kit = dagu.
- feeds.toml pins source sm8250 to https://github.com/FFT-infra/UniXNU-sm8250-common at 166235ec2480ff0992627b7aafa15c65ce6b4efa.
- kernel.defconfig = dagu\_defconfig; device\_tree.source = device:dts/dagu.dts; include\_dirs = \[soc:dts\].
- config\_fragments = \[arch:configs/common.config, soc:configs/sm8250.config, os:configs/ipados.config\].
- patch\_series = \[arch:patches/xnu/series, soc:patches/xnu/series, os:patches/xnu/series, device:patches/xnu/series\].
- components.include = \[ArmDTPlatform, ArmCpu, SoftwareAES, XnuPrelink, DarwinBoot\]. Storage, display, input and GPU components are not selected.

### Procedure {#configuration-procedure}

- Copy UniXNU/examples/device, rename the defconfig and DTS to dagu, then retarget board.toml and feeds.toml from SM8550 to SM8250-AC and the iPadOS 17.7.11 profile.
- Fill hardware comments from opened public DTS and device trees. Leave DRAM size and userdata LBA as TODO.
- From the UniXNU checkout: ./unixnu defconfig dagu\_defconfig -D ../UniXNU-dagu, then ./unixnu fetch -D ../UniXNU-dagu and python3 scripts/porting-record.py check --device ../UniXNU-dagu when the Linux host can run them.

### Development findings {#configuration-findings}

- On this Linux host, ./unixnu defconfig dagu\_defconfig -D ../UniXNU-dagu and ./unixnu fetch -D ../UniXNU-dagu resolved arch/arm64, FFT-infra/UniXNU-sm8250-common at 166235ec2480ff0992627b7aafa15c65ce6b4efa, ipados-17.7.11-21H461 and the dagu board, then wrote unixnu.lock. status showed the intended component set and the SoC SMP patches in the series.
- Official UniXNU does not ship a SM8250 common repository. Nearby format 2 ports pin FFT-infra/UniXNU-sm8250-common at 166235ec, which provides dts/sm8250.dtsi, soc/configs/sm8250.config and the two SMP patch series.
- The official template defaults to SM8550 and iPadOS 17.7.11. This board keeps the same OS profile and arm64 path and only changes the SoC layer.
- board.example is omitted because identity, the SoC pin and sourced DTS facts are filled. Unknown measured values are explicit TODOs rather than invented numbers.

### Completion criteria {#configuration-completion}

- unixnu defconfig and fetch resolve the intended ARM64, SM8250, iPadOS 17.7.11 and dagu profiles with the pinned SoC commit.
- status --json shows the complete fragment and patch order, and every selected component has a record area.

### Current limits {#configuration-limits}

- The configuration resolves and feeds image builds; the board still has no booted iPadOS userspace, so the profile choice is verified against build inputs, not against a running OS.

### Next action {#configuration-next_action}

- Keep feeds.toml pins reviewed when the core repository moves; the OS profile stays ipados-17.7.11-21H461 until the port needs a newer prelink.

### Evidence {#configuration-evidence}

- `source`: [Official format 2 layout, publication topic and array-replacement rules used for this skeleton.](https://unixnu.com/porting/device-repository)
- `source`: [Pinned SM8250 common commit used by nearby SM8250-AC community ports.](https://github.com/FFT-infra/UniXNU-sm8250-common/commit/166235ec2480ff0992627b7aafa15c65ce6b4efa)
- `source`: [Closest Wi-Fi family cousin \(elish\). Used for SoC/OS profile comparison only; board wiring was not copied.](https://github.com/hpadmx/UniXNU-elish)
- `source`: [Closest format 2 SM8250-AC iPadOS 17 port structure. Used as a layout reference; unique enuma values were not copied.](https://github.com/wh1stl3/UniXNU-enuma)
- `host`: [arch/arm64, the pinned SoC feed, the iPadOS 17.7.11 profile and the dagu board resolve; the committed lock file records the exact revisions every CI build since uses.](https://github.com/Moechan-X/UniXNU-dagu/blob/07e38b963e35c354ebf8c05c64e04b3fab3c6731/unixnu.lock)
  Command: <code>./unixnu defconfig dagu_defconfig -D ../UniXNU-dagu &amp;&amp; ./unixnu fetch -D ../UniXNU-dagu &amp;&amp; ./unixnu status --json -D ../UniXNU-dagu</code>. Revision: `99e3b6492ab56ee4d187855fd6512e704cdd0742`.

## Firmware and boot {#firmware}

`device-verified`

### Hardware and dependencies {#firmware-inputs}

- Target firmware checkout would be a future uefi-dagu Mu-Silicium package \(Platforms/Xiaomi/daguPkg/dagu.dsc\). It is not published.
- Stock software on the user's unit: HyperOS 2 OS2.0.9.0.ULZCNXM \(measured 2026-12-10, ro.build.version.incremental\), Android 14, fastboot ROM a9c862ab80 verified. Bootloader is UNLOCKED.
- PSCI method smc is provided by soc:dts/sm8250.dtsi.

### Configuration {#firmware-configuration}

- firmware.config = dagu, firmware.dsc = Platforms/Xiaomi/daguPkg/dagu.dsc, firmware.fd = Build/daguPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd.
- firmware.defines.DEVICE\_MODEL = dagu.
- payload.loader = firmware, payload.volume = DAGU, payload.size\_mib = 192, payload.kernel\_args = \[-v, serial=3\].
- No \[bootimg.image\] or splash \[\[bootimg.dtb\_node\]\] is set; those need a dagu bootloader and firmware DTB contract.

### Procedure {#firmware-procedure}

- Keep proprietary inputs out of git. List each extracted file in proprietary-files.txt only after a measured SHA-256 exists.
- Do not assemble or flash a boot image until an official unlock is available and userdata/DRAM inputs are measured.

### Development findings {#firmware-findings}

- 2026-12-11/12: the board firmware package \(Moechan-X/uefi-dagu, private sibling of this repository\) builds on the official macOS runner through this repository's package workflow, and the resulting images boot on the unit through fastboot boot: UEFI debug output, the UniXNU.app autostart countdown, the DarwinBoot handoff screen and a GOP framebuffer of 1600x2560 row 6400 32bpp reach XNU and are painted on. Nothing is flashed; the stock boot\_a partition is untouched.
- Rinko-Studio BoardConfig.mk uses Android boot header version 3 and pagesize 4096 for the stock Linux kernel. That is not evidence for UniXNU's mkbootimg layout on this board.
- A splash reserved region was not present in the opened dagu overlay or dagu-sm8250.dtsi. elish numbers were not copied.
- 2026-12-10: xbl.elf from the OS2.0.9.0 fastboot ROM identifies as BOOT.XF.3.2-00304-SM8250-2, the same platform build documented by the enuma port; its uefiplat.cfg lists UEFI FD 0x9FC00000+0x00300000, UEFI Stack 0x9FF90000+0x40000, Display Reserved 0x9C000000+0x2300000.
- 2026-12-10: MSMTools UEFIReader \(WOA-Project fork, built with .NET\) dumped the dagu XBL: DXE.inc 90 INF entries + 56 FILE FREEFORM RawFiles, APRIORI 84 entries, 159 modules; XBLCore dropped. Memory map and ConfigParameters match the enumaPkg template libraries with zero value mismatches \(22/22 rows, 21/21 params\), so the enuma experimental DXE Heap 2 window \(0x93200000+0x05700000\) is inherited to avoid the enuma on-device DxeMain heap ASSERT.
- 2026-12-10: local working tree D:/dagu-work/enuma-src \(wh1stl3/uefi-enuma Mu-Silicium fork, all six submodules at their pinned commits\) hosts the generated Platforms/Xiaomi/daguPkg: Include/&\#123;DXE,APRIORI,RAW&\#125;.inc regenerated from the dagu dump, Binaries/dagu with 129 vendor module directories + RawFiles, Resources/Configs/dagu.toml \(uefi\_fd base/size per cfg\), Resources/DTBs/dagu.dtb \(HyperOS live FDT from the dagu-mainline-linux port\). BootShim compiles via a local clang/llvm-objcopy pass \(make shim\) with FD\_BASE/FD\_SIZE.
- 2026-12-10: stock ABL evidence from the mainline dagu port: Android boot header v3, page size 4096, ABL rejects from-scratch mkbootimg v2/v3 images; repack the stock boot\_a with magiskboot rather than rebuilding headers. UniXNU bootimg parameters must be verified against this contract.

### Completion criteria {#firmware-completion}

- A board firmware package exists, builds, and documents framebuffer and memory handoff for dagu.
- Every required firmware member is listed with a measured hash in proprietary-files.txt.

### Current limits {#firmware-limits}

- The firmware package repository is private, so the FD itself has no public artifact; this repository carries the handoff contract \(panel geometry, Display Reserved window\) as measured from the images it builds.
- No firmware member SHA-256s are registered in proprietary-files.txt yet. Bootloader is unlocked; only fastboot boot \(one-shot\) is used, no partition has been flashed.

### Next action {#firmware-next_action}

- Register the required vendor firmware members with measured SHA-256 in proprietary-files.txt before any flashable release.

### Evidence {#firmware-evidence}

- `source`: [Stock Linux boot header version 3 is recorded; UniXNU boot image parameters remain TODO.](https://github.com/Rinko-Studio/android_device_xiaomi_dagu/blob/66695faea165da63e7a8eac781ea2241df06a6dd/BoardConfig.mk)
- `device`: [Firmware -&gt; DarwinBoot -&gt; XNU handoff observed on the unit's own panel with the documented 1600x2560 GOP mode; the panel identity mapping painted by the kernel proves the framebuffer address and pitch measured at handoff.](https://github.com/Moechan-X/UniXNU-dagu/blob/07e38b963e35c354ebf8c05c64e04b3fab3c6731/README.md)
  Command: <code>fastboot boot boot-dagu-bp11.img (images built by the package workflow from the private Moechan-X/uefi-dagu checkout); panel photographed 2026-12-12</code>. Revision: `3779e30e735f8dd312df33298227a1841b76ce6d`.

## CPU and interrupts {#cpu}

`planned`

### Hardware and dependencies {#cpu-inputs}

- SoC include dts/sm8250.dtsi: eight Kryo 585 cores, cpu@0..@300 Cortex-A55, cpu@400..@700 Cortex-A77, timebase-frequency 19200000, psci method smc.
- GICv3 at 0x17a00000 \(distributor 64 KiB\) and 0x17a60000 \(redistributors\), compatible arm,gic-v3, from the same SoC include.
- qcom,msm-id family 356 from kona.dtsi / kona-v2.dtsi / kona-v2.1.dtsi; board-id 51 0 from the dagu overlay.

### Configuration {#cpu-configuration}

- dagu.dts includes sm8250.dtsi and does not override CPU status; all eight SoC CPU nodes remain enabled.
- payload.adt.chip\_id = 356, derived from the kona qcom,msm-id, with unique\_chip\_id required.

### Procedure {#cpu-procedure}

- Keep CPU affinities and GIC ranges in the SoC repository. Record any dagu-specific enable or disable decisions in dts/dagu.dts.
- Confirm the live msm-id revision \(0x10000 / 0x20000 / 0x20001\) from a dagu firmware DTB or sysfs once the device can be read.

### Development findings {#cpu-findings}

- The dagu overlay is built against kona.dtb, kona-v2.dtb and kona-v2.1.dtb, so the running msm-id revision depends on silicon and the selected base DTB. SM8250-AC corresponds to kona v2.1 \(356 0x20001\).
- payload.adt.chip\_id is a software identity, not an ECID.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- No dagu host or device CPU bring-up has been run. cpu\_regs is not pinned in board.toml.

### Next action {#cpu-next_action}

- After a firmware package exists, confirm MPIDR / enabled cores from a dagu DTB or live FDT.

### Evidence {#cpu-evidence}

- `source`: [Eight-core map, PSCI smc, GICv3 0x17a00000/0x17a60000 and 19.2 MHz timebase.](https://github.com/FFT-infra/UniXNU-sm8250-common/blob/166235ec2480ff0992627b7aafa15c65ce6b4efa/dts/sm8250.dtsi)
- `source`: [dagu qcom,board-id = &lt;51 0&gt;.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/dagu-sm8250-overlay.dts)
- `source`: [kona v2.1 qcom,msm-id = &lt;356 0x20001&gt;.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/kona-v2.1.dtsi)

## Memory and DMA {#memory}

`host-verified`

### Hardware and dependencies {#memory-inputs}

- Public device documentation lists RAM SKUs of 6 GB, 8 GB and 12 GB paired with 128 GB, 256 GB and 512 GB UFS.
- The opened dagu overlay and dagu-sm8250.dtsi do not publish a /memory reg. Stock kona.dtsi uses a zero placeholder.
- Family-common reserved nodes inherited through xiaomi-sm8250-common.dtsi: xbl\_aop\_mem at 0x80600000 size 0x260000, disp\_rdump\_memory at 0xb0400000 size 0x01000000. These are not a complete dagu memory map.

### Configuration {#memory-configuration}

- dts/dagu.dts memory@0 currently has reg = &lt;0 0 0 0&gt; as an explicit placeholder.
- payload.dram\_size is intentionally unset so a single SKU is not pinned.

### Procedure {#memory-procedure}

- On the target SKU, record the live /memory ranges and reserved holes, then set a single memory node and payload.dram\_size for that SKU only.

### Development findings {#memory-findings}

- Inventing a dram\_size would silently exclude the other shipping SKUs. The skeleton records the variants and leaves a TODO.
- A conventional SM8250 DRAM base of 0x80000000 appears in other ports and in Linux board practice, but it is not written into this DTS as a measured dagu range.
- 2026-12-10: the user's unit measures MemTotal 7792072 kB via adb, i.e. the 8 GB SKU; board.toml payload.dram\_size is set to 0x200000000 for this unit only. 6/12 GB units must re-measure.
- 2026-12-12: boot-progress debugging pinned the kernel-side window budget on this unit. The DarwinBoot handoff gives a 256 MB kernel window \(BA window 0xD0000000+0x10000000 as printed on the handoff screen\); arm\_vm\_init\(\) pre-builds dynamic L3 page tables above virtual\_space\_start for 12MB + one framebuffer + 10MB per 256MB segment, and pmap\_map\_bd\(\) panics past that. Any early io\_map\(\) must fit the same budget; the 35MB Display Reserved window does not.

### Completion criteria {#memory-completion}

- The ADT DRAM range matches the measured SKU, and reserved regions used at handoff are accounted for.

### Current limits {#memory-limits}

- One SKU \(8 GB\) measured on the target unit; deeper reserved-hole accounting awaits the first live boot. The HyperOS live FDT \(dagu.dtb, from the dagu-mainline-linux port\) records reserved-memory regions matching the XBL cfg rows \(Display Reserved 0x9C000000+0x2300000, XBL Log Buffer ring at 0x9FFF7000\).

### Next action {#memory-next_action}

- Confirm /memory node ranges and holes against the first UniXNU boot log; keep the per-SKU warning in board.toml.

### Evidence {#memory-evidence}

- `source`: [Documents Memory SKUs 128GB/6GB, 256GB/8GB and 512GB/12GB RAM.](https://github.com/Rinko-Studio/android_device_xiaomi_dagu/blob/66695faea165da63e7a8eac781ea2241df06a6dd/README.md)
- `host`: [The committed live FDT blob carries the family memory/reservation layout \(DRAM from 0x80000000, Display Reserved 0x9C000000+0x2300000, XBL log ring 0x9FFF7000\); the XBL uefiplat.cfg rows and the UEFI RAM Partition log agree.](https://github.com/Moechan-X/UniXNU-dagu/blob/07e38b963e35c354ebf8c05c64e04b3fab3c6731/bootimg/dagu.dtb)
  Command: <code>dtc -I dtb -O dts bootimg/dagu.dtb | grep -A4 memory@  (live HyperOS FDT, dd of=/sys/firmware/fdt with DTBO applied, then parsed off-device)</code>. Revision: `99e3b6492ab56ee4d187855fd6512e704cdd0742`.

## Storage and root {#storage}

`host-verified`

### Hardware and dependencies {#storage-inputs}

- SoC UFS host ufshc@1d84000 and phy@1d87000 from UniXNU-sm8250-common dts/sm8250.dtsi, currently disabled until a storage component is selected.
- xiaomi-sm8250-common.dtsi enables &amp;ufsphy\_mem as qcom,ufs-phy-qmp-v4 and &amp;ufshc\_mem with regulator supplies. dagu-sm8250.dtsi adds only an hsg4\_synclength override.
- Userdata first\_lba, last\_lba and lba\_bytes are not filled. A published ArrowOS BOARD\_USERDATAIMAGE\_PARTITION\_SIZE of 114755874816 is a size, not GPT geometry, and storage SKUs differ.

### Configuration {#storage-configuration}

- No ShengUfs or other storage component is selected.
- board.toml omits \[userdata\] rather than inventing LBA numbers. configs/dagu\_defconfig leaves CONFIG\_XNU\_NATIVE\_UFS unset.

### Procedure {#storage-procedure}

- After an official unlock, read the userdata GPT entry and logical block size on the target unit and only then fill \[userdata\].
- Select a UFS component only after clocks, PHY, ICE, SMMU and LUNs for this board are inventoried.

### Development findings {#storage-findings}

- elish and enuma userdata LBA values must not be reused. Official porting rules require partition geometry from the target board.
- 2026-12-10: geometry taken from this board's own fastboot ROM \(dagu\_images\_OS2.0.9.0.ULZCNXM a9c862ab80\): rawprogram0.xml gives userdata start\_sector 2686976 \(0x290000\) on LUN 0 with SECTOR\_SIZE\_IN\_BYTES 4096, GROW\_LAST\_PARTITION\_TO\_FILL\_DISK; the device shows userdata as /dev/block/sda34 and /data 236877788 KiB \(256 GB SKU\). board.toml \[userdata\] carries first\_lba and lba\_bytes; last\_lba awaits a recovery sgdisk read on the live GPT.
- LUN map on this board \(device by-name listing\): LUN0 sda holds userdata \(sda34\); LUN4 sde holds the boot chain \(abl/tz/hyp/modem/dsp/boot/vendor\_boot a-b slots\).

### Completion criteria {#storage-completion}

- Host register, clock, link and SMMU facts match the dagu inventory, and OS/SystemOS windows stay within the measured userdata partition.

### Current limits {#storage-limits}

- No dagu GPT dump or on-device partition table is available in this skeleton.

### Next action {#storage-next_action}

- Measure userdata first\_lba, last\_lba and lba\_bytes on the target SKU; do not copy another board.

### Evidence {#storage-evidence}

- `source`: [UFS host 0x1d84000 and PHY 0x1d87000 documented at SoC scope.](https://github.com/FFT-infra/UniXNU-sm8250-common/blob/166235ec2480ff0992627b7aafa15c65ce6b4efa/dts/sm8250.dtsi)
- `source`: [dagu enables the common UFS nodes and only overrides hsg4\_synclength.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/dagu-sm8250.dtsi)
- `host`: [userdata first\_lba 0x290000 and lba\_bytes 4096 taken from this board's own flash package are filled into board.toml \[userdata\]; the 256 GB SKU and the LUN0 userdata / LUN4 boot-chain split are confirmed on the unit. No driver has touched the media yet.](https://github.com/Moechan-X/UniXNU-dagu/blob/07e38b963e35c354ebf8c05c64e04b3fab3c6731/board.toml)
  Command: <code>python3 -c "import xml.etree.ElementTree as ET; ..." over rawprogram0.xml of the verified OS2.0.9.0 fastboot ROM (gzip -t passed, 91 entries); adb side: ls /dev/block/by-name, df /data</code>. Revision: `99e3b6492ab56ee4d187855fd6512e704cdd0742`.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- Panel dtsi dsi-panel-l81a-42-04-0a-video.dtsi: dual DSI DPHY video panel, 800 x 2560 per DSI \(1600 x 2560 total\), 120 Hz, 4 lanes, bpp 24, DSC 8 bpc / 8 bpp, HDR enabled.
- Backlight: two KTZ8866 I2C devices at address 0x11 on qupv3\_se11\_i2c and qupv3\_se9\_i2c, hwen GPIO tlmm 139.
- dagu-sm8250.dtsi sets &amp;sde\_dp &\#123; status = ok &\#125; and panel supplies enp/enn plus vddio L7A at 1.832 V.
- Rinko-Studio README describes an IPS LCD, 120 Hz, HDR10, Dolby Vision, 500 nits. Dolby Vision is not separately named in the opened panel timing node.

### Configuration {#display-configuration}

- No display or GOP component is selected. CONFIG\_XNU\_NATIVE\_MOBILE\_DISPLAY and CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY are unset.
- Panel geometry and the L81A identifier are recorded in dts/dagu.dts comments for later wiring.

### Procedure {#display-procedure}

- Choose a handoff path \(inherit ABL framebuffer versus re-initialize DPU/DSI\) only after a firmware package can preserve or program the L81A panel.

### Development findings {#display-findings}

- The 1600 x 2560 geometry is confirmed by both the panel timing \(800+800\) and Himax display-coords in dagu-sm8250.dtsi.
- DSC bit-per-component 8 matches an 8-bit panel pipeline in the opened timing node.

### Completion criteria {#display-completion}

- A known frame appears with the documented 1600 x 2560 geometry and color format, and backlight control works.

### Current limits {#display-limits}

- No framebuffer handoff, stride or pixel format has been measured on device. No display component is selected.

### Next action {#display-next_action}

- Confirm the live panel variant and stride from a firmware DTB or a future UEFI GOP log.

### Evidence {#display-evidence}

- `source`: [L81A dual DSI 800x2560@120Hz, bpp 24, DSC 8 bpc, HDR enabled.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/dsi-panel-l81a-42-04-0a-video.dtsi)
- `source`: [KTZ8866 backlight at I2C 0x11, sde\_dp enabled, panel supplies and Himax 1600x2560 coords.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/dagu-sm8250.dtsi)

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Primary touch node himax\_ts@0 on &amp;qupv3\_se4\_spi, compatible himax,hxcommon, 4 MHz, spi-cpha, IRQ tlmm 39, reset tlmm 100, coords 0 1600 0 2560.
- vendor/xiaomi/dagu.config enables CONFIG\_TOUCHSCREEN\_HIMAX\_IC\_HX83121 and also CONFIG\_TOUCHSCREEN\_NT36523\_HOSTDL\_SPI. No NT36523 node was found in the opened dagu dtsi.
- Keyboard dock: nanosic,803 at &amp;qupv3\_se2\_i2c address 0x4c, IRQ tlmm 83, reset tlmm 141.
- Volume up comes from the shared xiaomi-sm8250-common gpio\_keys \(pm8150 GPIO 6\). Hall sensors are on tlmm 110 and 121. Volume down and power key nodes were not found in the opened dagu dtsi.

### Configuration {#input-configuration}

- No touch or HID component is selected. Wiring is documented in dts/dagu.dts comments only.

### Procedure {#input-procedure}

- Confirm the touch IC actually present on the target unit before selecting a driver. Do not assume elish's NT36523 wiring.

### Development findings {#input-findings}

- dagu's opened board DTS wires Himax on SE4 SPI, which is a different controller and bus setup from elish's Novatek NT36523 description. The extra NT36523 Kconfig flag is recorded as an unresolved SKU question, not as a second wired device.

### Completion criteria {#input-completion}

- Touches map to the 1600 x 2560 panel, contacts keep stable IDs, and buttons produce expected HID reports.

### Current limits {#input-limits}

- No touch firmware file name or hash is present in the opened DTS. Volume-down and power key locations remain TODO.

### Next action {#input-next_action}

- On the target unit, confirm the touch compatible string and firmware name; then decide whether a Himax or NT36523 driver applies.

### Evidence {#input-evidence}

- `source`: [Himax SPI touch and nanosic,803 keyboard nodes as cited in inputs.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/dagu-sm8250.dtsi)
- `source`: [Enables Himax HX83121 and also NT36523\_HOSTDL\_SPI.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/configs/vendor/xiaomi/dagu.config)

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- SoC include describes Adreno 650: gpu@3d00000 compatible qcom,adreno-650.2, gmu@3d6a000, gpu\_smmu@3da0000, all disabled until a GPU component with A650 scope is selected.
- soc/configs/sm8250.config leaves CONFIG\_XNU\_NATIVE\_ADRENO unset, noting that the A650 path is not provided by a catalog component yet.

### Configuration {#gpu-configuration}

- No Adreno or Metal component is selected in board.toml. dagu\_defconfig leaves CONFIG\_XNU\_NATIVE\_ADRENO unset.

### Procedure {#gpu-procedure}

- Reuse SoC-level A650 addresses from UniXNU-sm8250-common when a catalog component exists. Do not copy phone-board GPU policy from umi.

### Development findings {#gpu-findings}

- Nearby SM8250 ports also leave native Adreno off at the skeleton stage. Firmware names and hashes are not yet listed.

### Completion criteria {#gpu-completion}

- A selected A650 component completes submissions and presents a known image on this board.

### Current limits {#gpu-limits}

- No dagu GPU firmware hash, vote or SMMU stream inventory beyond the SoC include is recorded.

### Next action {#gpu-next_action}

- Wait for an A650-capable catalog component, then list firmware members from a verified official package.

### Evidence {#gpu-evidence}

- `source`: [Adreno 650, GMU and SMMU register windows at SoC scope, disabled by default.](https://github.com/FFT-infra/UniXNU-sm8250-common/blob/166235ec2480ff0992627b7aafa15c65ce6b4efa/dts/sm8250.dtsi)

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Wi-Fi device in kona.dtsi: wlan: qcom,cnss-qca6390@b0000000, compatible qcom,cnss-qca6390, wlan-en GPIO tlmm 20.
- Bluetooth in xiaomi-sm8250-common.dtsi: bt\_qca6390, compatible qca,qca6390, reset GPIO tlmm 21, sw-ctrl GPIO tlmm 124.
- dagu-sm8250.dtsi overrides &amp;wlan and &amp;bluetooth regulator supplies \(pm8150\_s6 digital, pm8150\_s5 rfa1 at 2.0 V\).

### Configuration {#network-configuration}

- No Wi-Fi component is selected. Chip identity and board regulator overrides are recorded in dts/dagu.dts comments.

### Procedure {#network-procedure}

- List QCA6390 firmware members and hashes from a verified official package before selecting a network component.

### Development findings {#network-findings}

- The wireless combo is QCA6390 \(CNSS + BT\) at SoC/family scope, with dagu-specific regulator overrides. This is a Wi-Fi-only board; see the cellular area.

### Completion criteria {#network-completion}

- Scanning, association and sustained traffic pass with the selected QCA6390 firmware.

### Current limits {#network-limits}

- No firmware file names or SHA-256 values are pinned. No association test has been run.

### Next action {#network-next_action}

- Import official QCA6390 firmware into .cache/firmware and record measured hashes.

### Evidence {#network-evidence}

- `source`: [dagu overrides &amp;wlan and &amp;bluetooth supplies for the QCA6390 combo.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/dagu-sm8250.dtsi)

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- This repository targets the China-region Wi-Fi model \(22081281AC\). There is no onboard cellular modem in scope.

### Configuration {#cellular-configuration}

- No modem, QRTR/QMI, SIM or IPA/QMAP component is selected, and none will be selected for this Wi-Fi model.

### Procedure {#cellular-procedure}

- Leave this area as not-applicable unless a different dagu SKU with a modem is explicitly targeted later.

### Development findings {#cellular-findings}

- enuma is the 5G cousin in the same tablet family and is not this board. Cellular work belongs on enuma, not on this Wi-Fi dagu skeleton.

### Completion criteria {#cellular-completion}

- The record continues to mark cellular as outside the scope of the Wi-Fi model.

### Current limits {#cellular-limits}

- not-applicable: Wi-Fi-only China-region dagu \(22081281AC\) has no modem to bring up in this repository.

### Next action {#cellular-next_action}

- No cellular measurement is planned for this model.

### Evidence {#cellular-evidence}

- `source`: [Boards without a modem use not-applicable for the cellular area.](https://unixnu.com/porting/records)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- dagu-sm8250.dtsi describes four Cirrus CS35L41 amplifiers on I2C \(addresses 0x40, 0x41, 0x43 appear in the opened file\) and includes dagu-audio-overlay.dtsi.

### Configuration {#audio-configuration}

- No DSP or audio component is selected. Amplifier compatible strings are recorded only as inventory.

### Procedure {#audio-procedure}

- Inventory ADSP firmware and routes after the platform and display stages have a recorded baseline.

### Development findings {#audio-findings}

- Audio hardware is present in the stock DTS but has no UniXNU implementation in this skeleton.

### Completion criteria {#audio-completion}

- Each declared route carries the selected format through playback or capture.

### Current limits {#audio-limits}

- No codec clock, firmware or route map has been turned into board configuration yet.

### Next action {#audio-next_action}

- Leave audio unselected until a driver with satisfied inputs is chosen from the catalog.

### Evidence {#audio-evidence}

- `source`: [CS35L41 amplifier nodes and dagu-audio-overlay include are present in the stock board DTSI.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/boot/dts/vendor/qcom/dagu-sm8250.dtsi)

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Rinko-Studio README: Li-Po 10000 mAh, non-removable battery.
- dagu.config enables QPNP SMB5 dagu, dual BQ27Z561 fuel gauge and BQ2597X charge-pump support.
- dagu-sm8250.dtsi sets mi,pd-power-max = &lt;67&gt; \(67 W\) on &amp;pm8150b\_pdphy.

### Configuration {#power-configuration}

- No battery or platform-power component is selected in this skeleton.

### Procedure {#power-procedure}

- Record regulator ownership and supported transitions after firmware handoff exists.

### Development findings {#power-findings}

- The 10000 mAh figure comes from public device documentation, not from a fuel-gauge dump on the target unit.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations on this board.

### Current limits {#power-limits}

- No on-device charge or capacity log is recorded here.

### Next action {#power-next_action}

- Leave power components unselected until a firmware package can report regulators and the fuel gauge.

### Evidence {#power-evidence}

- `source`: [Documents a non-removable Li-Po 10000 mAh battery.](https://github.com/Rinko-Studio/android_device_xiaomi_dagu/blob/66695faea165da63e7a8eac781ea2241df06a6dd/README.md)
- `source`: [Enables dagu SMB5, dual BQ27Z561 and BQ2597X charge-pump Kconfig.](https://github.com/LineageOS/android_kernel_xiaomi_sm8250/blob/6b34d24765327d746074c8e53b5ad0d24a51acc7/arch/arm64/configs/vendor/xiaomi/dagu.config)

## Image assembly {#packaging}

`host-verified`

### Hardware and dependencies {#packaging-inputs}

- OS profile ipados-17.7.11-21H461 supplies the IPSW URL, product iPad7,1, build 21H461 and prelink roots.
- scripts/package.sh is the official unmodified packaging script and reads \[package\] unixnu = ../UniXNU.
- This skeleton was produced on a Linux build box. Kernel and skip-setup steps that need Xcode or hdiutil require macOS or the official macOS GitHub runner.

### Configuration {#packaging-configuration}

- package.defconfig maps ipados-17.7.11-21H461 to dagu\_defconfig.
- payload.adt sets ipad\_identity and requires --unique-chip-id. root\_match\_volume\_uuid is unset until a userdata image exists.

### Procedure {#packaging-procedure}

- From UniXNU: ./unixnu defconfig dagu\_defconfig -D ../UniXNU-dagu &amp;&amp; ./unixnu fetch -D ../UniXNU-dagu.
- Do not run bootimg as a flashable release until DRAM, userdata, firmware and an official unlock are available.

### Development findings {#packaging-findings}

- The official OS profile already pins the iPadOS 17.7.11 IPSW member hashes. This board does not duplicate them, and it does not select a 27-series profile.
- 2026-12-11/12: eleven package runs on the official macOS runner produced boot.img + payload.img + kernel.macho + package.manifest.json; the manifest pins every feed revision \(xnu d8b80295, sm8250 166235ec, device 3779e30\). \[kernel\] archives is replacement semantics: the arch feed's default archive scripts must be re-listed in full before appending the board's own \(libDaguBP.a\). The runner occasionally cancels queued macOS jobs with zero steps after \~15 minutes \(platform incident, not a repository failure\): re-dispatch.
- 2026-12-11: package/ and tree/ checkout symlinks from the EDK2 package module can shadow a device repository's own package/ directory; the diagnostic source therefore lives in scripts/dagu-boot-progress/ \(mirrored into the tree by \_copy\_scripts\).

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed for the iPadOS 17.7.11 profile, the payload contains the declared inputs, and the boot image matches a verified dagu bootloader contract.

### Current limits {#packaging-limits}

- Linux hosts cannot run hdiutil or the iphoneos SDK path; the image builds run on the official macOS GitHub runner, not on a local Mac.
- Artifacts are retained for one day and carry a device-specific seed, so a local staging copy \(sha256 recorded in this record's history and in the maintainer ledger\) is the durable reference per revision.

### Next action {#packaging-next_action}

- Download each run's images, verify the kernel symbol/string inventory before booting a unit, and keep boot images out of git.

### Evidence {#packaging-evidence}

- `source`: [Documents Linux versus macOS host limits and the official defconfig/fetch/status sequence.](https://unixnu.com/building)
- `host`: [The bp11 revision built run 48920892026: boot-dagu-bp11.img sha256 eef909bcbdcb22ad7703404601486721478f2a9f78b4ae819951924af10eff57, kernel.macho sha256 860f6bc670317509f3424c890648cc633d5aa1b010bad8139b2431e73d12fbb3; disassembly cross-check confirmed all boot-progress hooks and the non-cacheable panel blocks inside the built kernel before the on-device run.](https://github.com/Moechan-X/UniXNU-dagu/blob/07e38b963e35c354ebf8c05c64e04b3fab3c6731/README.md)
  Command: <code>gh workflow run package.yml -R Moechan-X/UniXNU-dagu -f os=17; gh run download &lt;id&gt; -n images-17; sha256sum boot.img kernel.macho</code>. Revision: `3779e30e735f8dd312df33298227a1841b76ce6d`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- The official device-documentation workflow is retained and calls UniXNU/UniXNU/.github/workflows/porting-record.yml@main.
- Log transport, recovery commands and image revisions will be needed during bring-up; none have been captured from a dagu unit.

### Configuration {#diagnostics-configuration}

- No board-specific probe scripts are shipped in this skeleton beyond the official package.sh.

### Procedure {#diagnostics-procedure}

- Run python3 scripts/porting-record.py check --device ../UniXNU-dagu from the UniXNU checkout after record edits.
- Record the last confirmed checkpoint only from actual host or device logs.

### Development findings {#diagnostics-findings}

- 2026-12-11/12: the bring-up diagnostic channel is the panel itself. start.s identity-maps the GOP scanout window non-cacheable; a self-contained renderer in the kernel paints a stage log plus a 9x echo band through that mapping only, borrowing the bootstrap page tables around a paint when TTBR0 has moved off them. It calls no kernel display service, so it cannot be taken down by the subsystem it reports on.
- 2026-12-12: that design was forced by two self-inflicted deaths found in readings: \(a\) the panel identity mapping made Write-Back cached pixels invisible to scanout \(dashed text until the blocks were repainted non-cacheable\), and \(b\) an io\_map\(\) re-mapping at the arm\_vm\_init hand-off overran the kernel's pre-built dynamic L3 budget and panicked pmap\_map\_bd - while the panic path itself re-faulted on the still-NULL PE\_kputc. A diagnostic that must survive pre-console panics has to arm PE\_kputc early and paint its first death line from the first instruction of panic\_trap\_to\_debugger.
- Readings so far are taken from photographs of the unit's own panel \(no kernel panic log exists yet and none has been retrieved; USB CDC-ACM console exists in firmware for later runs\).

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a full source revision and an accessible result.

### Current limits {#diagnostics-limits}

- Panel readings are photographic evidence held off-repository; until storage works, no panic log or core dump can be persisted or read back.

### Next action {#diagnostics-next_action}

- Run the bp12 image on the unit: the tail probes of arm\_vm\_init, the first-instruction panic line and the kernel-mode fault log should take the reading past the arm\_vm\_init boundary into kernel\_bootstrap\_thread and bsd\_init.

### Evidence {#diagnostics-evidence}

- `source`: [Record schema, completion levels and the official checker command used to validate this file.](https://unixnu.com/porting/records)
- `device`: [The bp11 panel shows crisp stage text through the kernel identity mapping down to 'arm\_vm\_init: kernel tables built' and nothing after, which localized the io\_map overrun panic; the same renderer's 162 host smoke checks reproduce both deaths and verify the bp12 single-view model byte-for-byte at the glyph level.](https://github.com/Moechan-X/UniXNU-dagu/blob/07e38b963e35c354ebf8c05c64e04b3fab3c6731/scripts/dagu-boot-progress/BootProgress.c)
  Command: <code>fastboot boot boot-dagu-bp11.img; photograph the panel (2026-12-12); host smoke: cl /DBP_HOST_TEST host_main.c scenarios boot/borrow/noview/panicbegin</code>. Revision: `3779e30e735f8dd312df33298227a1841b76ce6d`.

</div>
