# Orange Pi 5 Plus \(RK3588, 8 GB, SD only, HDMI only\)

[Hange777/UniXNU-opi5plus](https://github.com/Hange777/UniXNU-opi5plus)

<div v-pre>

Orange Pi 5 Plus \(RK3588, 8 GiB, SD only, HDMI only\). The iPadOS 17.7.11 userland boots from this repository's payload and 250+ processes run; at 2560x1440 the compositor's frames reach the panel through the firmware's GOP frame buffer and a forked IOMobileFramebufferLegacy, and the board shows its lock screen. Input does not reach the userland yet: no USB device enumerates, and the two names earlier rounds cited as evidence are retired - IOHIDSystem is not a class of this kernel, and the XHCI start lines are the firmware's, not XNU's - so the UI is visible and cannot be driven. The three places where this board differs from the RK3588 EVB10 reference port \(SD instead of eMMC, HDMI through GOP instead of a DSI panel and VOP2, three RAM banks instead of one\) are all implemented; the banding inside the large glyphs closed in round 11 under direct scanout \(the mapping-attribute audit eliminated the write-combining and dirty-cache candidates for kernel writers; what remains is the scanout-racing-CPU-writes conjecture\), and the picture still carries the white blocks.

源记录: [porting.toml](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/porting.toml), `ecd0df26eb747d8bc9df0306c799c919beb744a9`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `planned` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `device-verified` |
| [显示](#display) | `device-verified` |
| [输入](#input) | `device-verified` |
| [GPU](#gpu) | `implemented` |
| [网络](#network) | `planned` |
| [音频](#audio) | `not-applicable` |
| [电源](#power) | `not-applicable` |
| [镜像组装](#packaging) | `planned` |
| [诊断](#diagnostics) | `planned` |
| [software-aes](#software-aes) | `planned` |

## 配置 {#configuration}

`planned`

组件: `XnuPrelink`, `ArmDTPlatform`.

### 硬件与依赖 {#configuration-inputs}

- UniXNU checkout \(Python 3.11 or newer\) with its module submodules initialised \(kits/XnuPrelink and drivers/\* are submodules and are empty after a plain clone\).
- UniXNU-rk3588-common pinned at bff921845d3e72151e6b6cda528cd80eb652b70a in feeds.toml; the pin was verified to exist upstream with git ls-remote/git fetch of that exact object before it was written here.
- The OS profile profiles/os/ipados-17.7.11-21H461 \(iPad7,1 / j120ap / build 21H461 / chip 0x8011\) from the UniXNU checkout; it supplies the IPSW identity, the prelink inputs and the Apple device-tree identity, so no \[ipsw\], \[kernel.prelink\] or \[adt.root\] table is repeated here.
- A platform seed for --unique-chip-id that is not stored in any repository, and the trust caches of the IPSW.
- board/current-opi5plus.dts \(the board's own decompiled device tree, 348 KB\) as the fact source for memory, CPUs and peripheral addresses.

### 配置 {#configuration-configuration}

- schema\_version = 2; \[board\] name/soc/soc\_source/os\_profile/kit; \[components\] include lists all six canonical components explicitly, XnuPrelink included, because the include array replaces rather than merges the arch and SoC layers.
- \[kernel\] config\_fragments names all three fragments \(arch, soc, os\) and \[kernel\] patch\_series all four series files \(arch, soc, os, device\) for the same reason: an array in board.toml replaces the inherited one, it does not extend it.
- \[kernel\] archives lists a component: entry for exactly ArmCpu, ArmDTPlatform and AppleKeyStoreState —the three catalog components whose build\_stage is kernel —and does not name GopFramebuffer \(embedded\), DarwinBoot \(firmware\) or XnuPrelink \(prelink\).
- \[payload\] dram\_size is in \[payload\], not \[payload.adt\]; \[payload.adt\] carries chip\_id, unique\_chip\_id, owned\_memory\_size, packed\_data\_ramdisk and root\_match\_volume\_uuid \(the OS window's APFS volume UUID 04769D26-2CA0-4825-B443-E2E5F88300F2; devicetree.py writes /chosen/root-matching from it\), and omits the format 1 keys cpu\_regs / psci\_method \(both are ignored in format 2 and the values come from the DTS\).
- \[payload\] kernel\_args enables only arguments that something in the resolved build parses; each group names its reader. Arguments for absent hardware are commented out with the step that will switch them on.

### 操作步骤 {#configuration-procedure}

- From the UniXNU checkout, in WSL: ./unixnu defconfig opi5plus\_defconfig -D ../UniXNU-opi5plus; ./unixnu fetch -D ../UniXNU-opi5plus; ./unixnu status --json -D ../UniXNU-opi5plus; ./unixnu tree -D ../UniXNU-opi5plus; python3 scripts/porting-record.py check --device ../UniXNU-opi5plus.
- Device tree alone: dtc -I dts -O dtb -o /tmp/opi5plus.dtb dts/opi5plus.dts -i ../UniXNU-rk3588-common/dts.
- Every command has to run on Linux or macOS. The Windows host of this project drives a WSL distribution \(wsl -d unixnu -u root -e bash -lc ...\) because scripts/unixnu/cli.py only has Linux and Darwin branches.

### 开发经验 {#configuration-findings}

- The five commands pass. defconfig writes out/opi5plus/ipados-17.7.11-21H461/opi5plus/.config by concatenating arch:configs/common.config, soc:configs/rk3588.config, os:configs/ipados.config and configs/opi5plus\_defconfig in that order; status --json reports six components, the four configuration\_sources and the resolved patch order; tree assembles the build tree; the porting record validates.
- dram\_size belongs to \[payload\] and is compared with the single memory range of the device tree \(scripts/unixnu/devicetree.py generate\(\): payload.get\('dram\_size'\)\). Written into \[payload.adt\] it is silently ignored, and the DTS would then never be checked against the hardware. UniXNU-evb10 also keeps it in \[payload\].
- In format 2, \[payload.adt\] cpu\_regs and psci\_method do nothing: the ADT's /cpus children come from the DTS CPU nodes' reg \(the MPIDR affinity\) and /psci comes from the DTS /psci node's method. Only scripts/unixnu/payload.py's format 1 branch passes them to an external ADT tool.
- The include / config\_fragments / patch\_series / archives arrays replace the inherited value. Merging is by dictionary key only \(scripts/unixnu/profiles.py merge\(\)\), so an omitted entry is an omitted feature, not a default.
- The SoC repository's soc.toml has no \[kernel\] table: it contributes \[soc\] and \[components\] include = \[ArmCpu, ArmDTPlatform\] only. Every fragment, series and archive this board needs is therefore named in this repository.
- unique\_chip\_id = "required" makes the payload step refuse to run without --unique-chip-id; devicetree.py also rejects a zero seed \('Platform identity requires a nonzero u64 seed and u32 chip ID'\). A zero seed in unixnu.local.toml, like the local example file this project started from, fails at the payload step, not at defconfig.
- The console arguments carry over from the EVB10 unchanged because serial@feb50000 is the same Synopsys DesignWare 16550-compatible UART at the same 1.5 Mbaud: the SoC patch rk3588-pe-serial-16550.patch and the node in rk3588.dtsi are shared, not copied.

### 完成条件 {#configuration-completion}

- Status planned. Reached: the repository materialises, resolves, assembles a tree and validates its record on a Linux host, and the device tree compiles without a warning.
- Remaining for host-verified: a kernel build and a payload build from this configuration on the build host, which needs the Linux toolchain \(scripts/linux/setup-toolchain.py\), the external Apple inputs and a platform seed.
- Remaining for device-verified: a payload that boots on the board.

### 当前范围 {#configuration-limits}

- This area's own status is still the skeleton's: the repository materialises, resolves, assembles a tree and validates, and nothing here is claimed beyond that.
- The 1000-byte command-line limit is enforced by payload.py before the volume is written; the two packed payloads measure 946 bytes / 52 arguments \(round 1\) and 993 bytes / 54 arguments \(round 2\), the second read back from the running kernel's own boot-args line.

### 下一步 {#configuration-next_action}

- M3: fill patches/xnu/series, build the kernel and the payload, and turn this area host-verified with the build command and its revision.
- When the repository is published, add its entry to UniXNU's devices.toml \(the RK3588 section has only evb10 today\) and commit unixnu.lock.

### 证据 {#configuration-evidence}

- `source`: [The format 2 configuration: eight sections, the six canonical components, the four patch series entries, the boot-argument rationale](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/board.toml)
- `source`: [One kernel configuration: profiles' Adreno/mockfs/UFS/VirtIO switched off, CS hash cache and trust-cache runtime on, no board archive linked yet](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/configs/opi5plus_defconfig)
- `source`: [SoC source pinned to bff921845d3e72151e6b6cda528cd80eb652b70a](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/feeds.toml)

## 固件与启动 {#firmware}

`implemented`

组件: `DarwinBoot`, `GopFramebuffer`.

### 硬件与依赖 {#firmware-inputs}

- A uefi-opi5plus checkout: an edk2-rk3588 derived Mu-Silicium tree with UniXNUPkg, DarwinBoot, UniXNURamDiskDxe, DiskIoDxe and Fat in its DSC/FDF. It does not exist yet \(plan.md M1\).
- orangepi-5plus\_UEFI\_Release\_v1.1.img \(6,915,584 bytes\) from the edk2-rk3588 v1.1 release, as the prebuilt baseline that proves HDMI, USB and the serial port before anything self-built is flashed.
- 16 MiB SPI NOR, currently holding the vendor loader \(BL31/OP-TEE/U-Boot FIT\). board/spi-backup-16MB.bin, sha256 1571be2188fe764eaaa3f0e8154719e651b7d124f9e92a3b7a5bee20cf9d74c4, is the rollback.
- The 3-pin debug UART \(GND/RXD/TXD, 3.3 V\) on the board's left edge and a USB-TTL module that supports 1 500 000 baud \(CH343, CP2102N or FT232RL\). The two Type-C ports are not serial: one is power only, the other is OTG/data.

### 配置 {#firmware-configuration}

- \[board\] kit = "opi5plus" names the device package mount point \(kits/opi5plus in the build tree\); there is no package/ directory yet, and unixnu tree supplies the UniXNU UniXNUPkg, so the tree still assembles.
- \[payload\] volume = "OPI5PLUSESP" \(11 characters is the FAT limit; the name is exactly 11\), size\_mib = 128, loader = "firmware", title.
- \[payload\] kernel\_args console group: -v, serial=1, debug=0x10014e. serial=1 keeps the console on the UART and clears the INPUT bit, so the receive FIFO has a single reader \(the reset hook in package/NativeSd\); debug=0x10014e lifts the serial-output lock and restarts after a panic instead of parking in KDP.
- ROM boot order and the SPI layout are the firmware repository's business; this repository only assumes the firmware loads the payload volume and prints to UART2.

### 操作步骤 {#firmware-procedure}

- M1 on the board: flash orangepi-5plus\_UEFI\_Release\_v1.1.img to /dev/mtd0 with flash\_erase + flashcp, or through the data Type-C port in MaskROM with RKDevTool; then check the HDMI menu, USB keyboards and the serial log at 1 500 000 baud.
- Rollback: flashcp board/spi-backup-16MB.bin /dev/mtd0, or MaskROM plus RKDevTool if nothing boots.

### 开发经验 {#firmware-findings}

- The console facts match the EVB10 exactly: rk3588.dtsi declares serial@feb50000 as a Synopsys DesignWare APB UART \(16550 compatible\) with reg-shift 2 and reg-io-width 4, and the SoC series carries rk3588-pe-serial-16550.patch to bind it. Only the \[userdata\] geometry and the display path differ, so the console half of the EVB10 bring-up applies unchanged.
- The board has no eMMC and no NVMe, so the only way to reach a root volume from the firmware today is a USB or SD mass-storage device that this XNU does not drive. That is why \[userdata\] is a placeholder and why this area stays planned even though the firmware itself is the same code base as the EVB10's.
- The board's own device tree leaves uart2 disabled and the boot firmware enables it \(its bootargs carry console=ttyS2,1500000\). The device tree here therefore enables &amp;uart2 explicitly; without it the ADT would have no uart16550 node and the kernel console would fall back to nothing.

### 完成条件 {#firmware-completion}

- Done, and verified on the board: the firmware shows its menu on HDMI, USB input works through the opi5-hid arguments, UART2 logs at 1 500 000 baud, the OPI5PLUSESP payload volume this repository writes is listed by the firmware and handed to DarwinBoot, and the DarwinBoot hand-off log prints the kernel base, entry and frame buffer.

### 当前范围 {#firmware-limits}

- No firmware repository exists for this board, so \[firmware\] is absent from board.toml and unixnu bootimg cannot work: the SPI NOR keeps the vendor loader and every self-built image goes in as a payload volume on the SD card. Writing SPI is refused by policy \(plan.md section 9\).

### 下一步 {#firmware-next_action}

- None while the payload-volume route works; revisit only if a self-built UEFI image is needed to change the memory map.

### 证据 {#firmware-evidence}

- `source`: [Console node enabled on the shared rk3588.dtsi; eMMC left disabled with the reason written next to it](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/dts/opi5plus.dts)

## CPU 与中断 {#cpu}

`implemented`

组件: `ArmCpu`, `ArmDTPlatform`.

### 硬件与依赖 {#cpu-inputs}

- Eight cores: 4x Cortex-A76 at up to 2.304 GHz and 4x Cortex-A55 at 1.8 GHz \(docs/hardware.md, MemTotal and cpuinfo from the running board\).
- GIC-600 \(GICv3\) at 0xfe600000 with redistributors at 0xfe680000, 128 KiB per core; 24 MHz generic timer, both from the shared rk3588.dtsi and programmed by the firmware.
- PSCI 1.0 over SMC: TF-A BL31 runs at EL3 and cores started by CPU\_ON arrive at EL2, which is what rk3588-smp-el2.patch handles.

### 配置 {#cpu-configuration}

- dts/opi5plus.dts inherits /cpus and /psci from rk3588.dtsi unchanged. The SoC file lists the four Cortex-A76 cores first \(reg 0x400..0x700\) and the four Cortex-A55 cores after \(reg 0x000..0x300\), because XNU numbers logical CPUs in node order and this kernel's scheduler takes the lowest-numbered idle core; rk3588-boot-cpu-mpidr.patch makes XNU pick its boot CPU by MPIDR instead of by node order, so the boot A55 can be the fifth node.
- \[payload\] kernel\_args cpu group: sheng-smp=1 \(ArmCpu.cpp: secondary startup is opt-in\), armcpu-self-ipi=1 and armcpu-mmio-sgi=0 \(the IPI path\), cpumask=31 and sched-slowcpus=240.
- cpumask counts logical CPUs: 31 = 0x1f keeps logical 0..4, i.e. the four A76 cores plus the boot A55, and parks the other three A55s. sched-slowcpus=240 \(0xf0\) marks logical 4..7 as slow.
- No unixnu,cluster-type on the CPU nodes. The generator supports it \(devicetree.py emits cluster-type 'E' or 'P'\), but the RK3588 SoC repository's own guide says the working kernel runs without it, and adding it would be an untested claim; the SoC facts stay in the SoC repository.

### 操作步骤 {#cpu-procedure}

- Build the kernel and check XNU's own CPU enumeration in the serial log, then run the payload on the board: the ARM64 and SoC series must apply to a fresh XNU clone first.

### 开发经验 {#cpu-findings}

- The DTS needs no CPU or PSCI work of its own: the whole topology, the MPIDR numbering and the PSCI method come from the shared rk3588.dtsi, which is exactly the split the SoC repository is for. devicetree.py then reads /cpus/\*/reg for the ADT's cpuN reg values and /psci/method for the ADT's psci node, so \[payload.adt\] cpu\_regs and psci\_method are redundant in format 2 and are not written.
- Listing the A76 cores first is a scheduler workaround, not a hardware fact: the nodes are numbered cpu4..cpu7 then cpu0..cpu3 in rk3588.dtsi, and the firmware still starts an A55. Both patches that make this consistent \(rk3588-boot-cpu-mpidr and the ArmCpu boot-core slot patch applied by the SoC's apply-armcpu-patches.py\) are in the SoC layer and are named in \[kernel\] archives ahead of component:ArmCpu.
- apply-armcpu-patches.py must run before component:ArmCpu in \[kernel\] archives: ArmCpu has no patch channel of its own, so the SoC script patches the checkout first. Getting that order wrong silently builds an unpatched ArmCpu.

### 完成条件 {#cpu-completion}

- Done: eight cores are discovered, sheng-smp=1 brings the secondaries up under the EL2 entry path, and cpumask=31 leaves five logical CPUs running \(the four A76 cores plus the boot A55\).

### 当前范围 {#cpu-limits}

- Frequency scaling, thermal behaviour and the A76/A55 split under load are unmeasured; sched-slowcpus=240 marks logical 4..7 slow on the SoC repository's recommendation rather than on a measurement from this board.

### 下一步 {#cpu-next_action}

- Measure the split only if the display or GPU work turns out to be CPU-bound.

### 证据 {#cpu-evidence}

- `source`: [Board DTS inherits /cpus and /psci from rk3588.dtsi and adds no cluster-type](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/dts/opi5plus.dts)

## 内存与 DMA {#memory}

`implemented`

### 硬件与依赖 {#memory-inputs}

- 8 GiB fitted, but not contiguous. The board's own device tree \(board/current-opi5plus.dts, decompiled\) describes three banks: &lt;0x0 0x00200000 0x0 0xefe00000&gt;, &lt;0x1 0x00000000 0x1 0x00000000&gt; and &lt;0x2 0xf0000000 0x0 0x10000000&gt;, with the rest of the property padded with zeros.
- Resulting split: low bank 0x0000\_0000-0xefff\_ffff minus the 2 MiB the firmware keeps, high bank 0x1\_0000\_0000-0x1\_ffff\_ffff, and a 256 MiB bank at 0x2\_f000\_0000. The gap 0x0f00\_0000-0x0fff\_ffff and everything between 0x2\_0000\_0000 and 0x2\_f000\_0000 is not described as RAM.
- A 0x1000\_0000 CMA reservation at 0x1000\_0000 in the vendor tree's reserved-memory, plus ramoops at 0x110000 and disabled minidump regions.
- The UEFI memory map of the firmware, which has not been read on this board yet; it is the real input for owned\_memory\_size.

### 配置 {#memory-configuration}

- One enabled memory node with exactly one reg range: memory@100000000 &\#123; reg = &lt;1 0x00000000 1 0x00000000&gt; &\#125; = 4 GiB at 0x1\_0000\_0000, the largest single bank. devicetree.py refuses more than one range \('ADT handoff requires one contiguous DRAM range'\) and refuses a memory node with several ranges, so 8 GiB cannot be declared as the board really is.
- \[payload\] dram\_size = "0x100000000" \(4 GiB\) matches that range byte for byte. A mismatch fails with 'payload.dram\_size differs from the hardware DTS'.
- \[payload.adt\] owned\_memory\_size = "0xF8000000" \(3.875 GiB; raised from 0x80000000 on 2026-11-09\). This is the window DarwinBoot claims from the UEFI memory map: the first run of conventional memory long enough to hold it, taken from that run's first 2 MiB boundary.
- Why the high bank and not the low one: the high 4 GiB range has no TF-A, OP-TEE, firmware-volume or Rockchip carve-out in it, and it lies entirely above 4 GiB, so a 32-bit DMA engine cannot reach it by accident. The low bank is 3.83 GiB and carries the firmware's own reservations.

### 操作步骤 {#memory-procedure}

- Compare three things on the board: the firmware memory map \(UEFI shell memmap or the DarwinBoot log\), the memory node in dts/opi5plus.dts, and the dram-base/dram-size/darwinboot-memory-size the generated ADT carries. The ADT sidecar can be read out of the payload image with mcopy -i payload/payload.img ::/EFI/UniXNU/Payloads/kernel.macho.adt.

### 开发经验 {#memory-findings}

- plan.md's M2 table assumes dram\_size 0x200000000 \(8 GiB\) for this board. That is not expressible: the board's RAM is three ranges, and the ADT handoff takes one contiguous range whose size \[payload\] dram\_size must equal. Declaring 8 GiB would describe memory the board does not have between 0x0f00\_0000 and 0x1\_0000\_0000 and between 0x2\_0000\_0000 and 0x2\_f000\_0000.
- The vendor tree pads the memory reg property with zeros to a fixed length \(the property carries 46 cells for three ranges\). This is why reading it needs care: the trailing zeros are padding, not a fourth range starting at 0.
- The 2 MiB at the bottom \(0x0-0x1f\_ffff\) is not RAM in the vendor description; the low bank starts at 0x0020\_0000. Any future decision to declare the low bank instead of the high one starts from 0x0020\_0000, not from 0.
- The 2 GiB starting value was justified with 'the kernel's DMA reaching only the low 4 GiB is a constraint of the board's controllers'. That does not hold for the only block device this board has: package/SdHost is PIO only \(SdHost.h:19-22 'IDMAC is left out on purpose', :529 'DMA off'\), so nothing on the storage path needs a 32-bit-reachable window.
- Measured on the board 2026-11-09 with the firmware carrying gEfiMdeModulePkgTokenSpaceGuid.PcdImageLargeAddressLoad=FALSE \(logs/boot-r2a-3.log\): owned\_memory\_size 0xF8000000 makes DarwinBoot take the window from the high bank, 'DARWINBOOT: ARM64 ... pa=0x10007C000 ... owned=0xF8000000' and 'window 0xF8000000 bytes', and XNU reports vm\_page\_bootstrap: 967425 free pages \(3.69 GiB\) and 84 processes by t+355 s. The same 128 MiB payload at 2 GiB took the low bank at pa=0x5807C000 with 483496 free pages, so the upper bank is one contiguous run once the firmware stops pinning the prebuilt Realtek UNDI driver at 0x180000000.
- The high bank is contiguous only because of that firmware change: before it, DxeCore loaded RtkUndiDxe.efi at its linked address 0x180000000, which split 0x1\_0000\_0000-0x2\_0000\_0000 into two \~2 GiB runs and left no run long enough for 3.875 GiB.

### 完成条件 {#memory-completion}

- Done: the ADT's dram-base/dram-size match the declared node, DarwinBoot reports the 3.875 GiB window it took at pa=0x10007C000 in the high bank, and XNU's live RAM counters agree with it \(967425 free pages, 84 processes by t+355 s\).

### 当前范围 {#memory-limits}

- Memory is not the runtime constraint the earlier wording of this entry claimed. Round 2 \(2026-11-11\) ends at 6,180 free pages \(about 24 MB\) at t+3600, down from 568,193 at t+600, with vspec 236,942 and vcomp 0 for the whole run, but free + speculative never dropped below about 0.92 GB in the long runs \(round 2 bottoms there: vfree 1,111 at t+1710 with vspec \~242,000 pages, logs/boot-round2.log:9860; rounds 1 and 3 end at 2.03 GB and 1.30 GB\), and round 11's fully-loaded GUI holds vext at \~600,000 pages ≈2.3 GB of file cache \(evidence/round11-result.md\) — a large allocation request is served out of the file cache, not refused. 254 processes fit in round 2 and 224 peak in round 11. The VM compressor is in mode 8 \(freezer semantics; the board never has a suspended process, so vcomp 0 is by design\), and jetsam's available-memory reading includes the file cache and stays far above the \~490 MB pressure threshold, so nothing is killed. The real platform boundary is the declaration, not a shortage: the ADT takes one contiguous range and this port declares only the high 4 GiB bank — the low bank \(0x0\_0020\_0000-0x0\_0fff\_ffff, firmware reservations included\) is not declared to XNU. That is a hardware/ADT fact, not a memory bottleneck; the next entry records it as well.
- 8 GiB fitted but not contiguous: the ADT takes one contiguous range \(the high 4 GiB\), so the owned window is 3.875 GiB of it and the other banks stay outside.
- The memory region that package/Opi5plusDisplay/NativeLegacyDisplay.cpp publishes at 0x1\_0000\_0000 for 256 MiB now overlaps the owned window, which starts at 0x1\_0000\_7C000. The node only carries properties and nothing maps it, but the placement was chosen on the assumption that the kernel does not own that bank and must not survive the vram retirement.

### 下一步 {#memory-next_action}

- Keep the unused banks out of the owned window; wanting them later is an ADT decision, not a driver change.
- Align the three memory values: dts/opi5plus.dts memory@100000000 reg and \[payload\] dram\_size are 4 GiB while \[payload.adt\] owned\_memory\_size is 3.875 GiB. That is legal today because devicetree.py only compares dram\_size with the node, but the node still declares 4 GiB of DRAM the window does not take.

### 证据 {#memory-evidence}

- `source`: [The declared range, the three real banks and the arithmetic that reconciles them with the fitted 8 GiB](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/dts/opi5plus.dts)
- `source`: [dram\_size in \[payload\] and owned\_memory\_size in \[payload.adt\] with their constraints](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/board.toml)
- `source`: [DarwinBoot takes pa=0x10007C000 with owned=0xF8000000 and XNU bootstraps 967425 free pages](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m2/M2-01-owned-window-3g875.md)
- `source`: [The 2 GiB and 3.875 GiB runs side by side: pa, the free-page counts and what the window predicts](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m2/M2-01-owned-window-3g875.md)

## 存储与根卷 {#storage}

`device-verified`

组件: `AppleKeyStoreState`.

### 硬件与依赖 {#storage-inputs}

- The board's only block device: a 30 GB SD card behind mmc@fe2c0000 \(0xfe2c0000, 16 KiB of registers, SPI 203\), compatible rockchip,rk3588-dw-mshc / rockchip,rk3288-dw-mshc, 4-bit, up to 150 MHz, currently GPT with one 30 GB ext4 partition starting at LBA 32768 \(board/sd-snapshot.txt\).
- No eMMC \(mmc@fe2e0000\) and no NVMe on this board \(docs/hardware.md: no mmcblk0, no NVMe in lspci\).
- The IPSW's OS and Cryptex1,SystemOS images for the two windows, and the APFS volume UUID of the OS window for /chosen/root-matching \(both M4\).
- An eMMC module for OPi5, 32 or 64 GB, as Plan A \(plan.md §3.2\).

### 配置 {#storage-configuration}

- \[userdata\] first\_lba = 32768, last\_lba = 62914559, lba\_bytes = 512, windows = OS and Cryptex1,SystemOS. The capacity is \(62914559 - 32768 + 1\) \* 512 = 32 212 992 KiB = 30.72 GiB, a placeholder sized for a 32 GiB card's largest partition; it is NOT the geometry of the card in the board today and no image has been built against it.
- \[payload.adt\] root\_match\_volume\_uuid is present in board.toml \(04769D26-2CA0-4825-B443-E2E5F88300F2, the OS window's APFS volume UUID read out of the image by tools/wsl/330-find-apfs-volume-uuid.py\) and devicetree.py writes /chosen/root-matching from it, so the kernel matches the root media by UUID instead of falling back to the Apple\_HFS content search that no APFS volume matches.
- dts/opi5plus.dts leaves &amp;emmc disabled and declares mmc@fe2c0000 with status disabled; neither carries unixnu,adt-name, so neither reaches the Apple device tree and neither can be mistaken for a published block device.
- No emmc=\* kernel arguments. Their parser is the Rk3588Emmc driver, which this board cannot use until the module exists.
- sd-clock-div is parsed in package/NativeSd/NativeSd.cpp start\(\) \(default 0, the divider off\); sd-clock-div=1 was round 7's measurement and is not on the production command line. The read-back evidence is the one-time line 'opi5plus: sd clock: CLKDIV=%x CLKSRC=%x CLKENA=%x' that NativeSd prints after a clock update lands: at div=0 it reads CLKDIV=0 CLKSRC=0 CLKENA=1 \(logs/boot-round9.log:1700\), while the boot log's own 'CLKDIV=1' dump is the firmware's, taken before the driver took over, and describes nothing the driver ran.

### 操作步骤 {#storage-procedure}

- Plan A \(preferred\): fit the eMMC module, create a GPT with a userdata partition of at least 12 GiB in Linux, add the Rk3588Emmc submodule and the two EVB10 archive entries \(build-&lt;board&gt;-drivers.py Rk3588Emmc, bind-emmc-storage.py\) back into \[kernel\] archives, set the real first\_lba/last\_lba, and enable emmc=4 plus the emmc-data-\* group in kernel\_args.
- Plan B \(fallback\): write an XNU host driver for mmc@fe2c0000 in SD mode —DesignWare MSHC with the SDHCI register set, GPT parsing and the same window publication —then the same userdata layout and the same arguments, renamed to the new driver's arguments. The current board path is PIO \(CPU-driven, no DMA — evidence/sd-clock-investigation.md\); a DMA path would be a new design, not a parameter of this one.
- Plan B's binding half, once the driver source exists: python3 scripts/audit-sd-storage.py \(only when the kernelcache pin changes, and only against a kernel built without the archive\), python3 scripts/build-sd-driver.py NativeSd, python3 scripts/bind-sd-storage.py, then python3 scripts/bind-sd-storage.py --verify-kernel ../kernel/kernel.json. tools/wsl/176-test-bind-sd.sh runs the whole sequence and refuses with a message instead of a traceback when the object is absent.
- Either way: ./unixnu build userdata --ipsw &lt;ipsw&gt; --dry-run first, to check capacity against the manifest before writing 8.8 GiB of image.

### 开发经验 {#storage-findings}

- Round 2 \(2026-11-11\) found and fixed what the round-1 daemons were dying of, and it was not the mount. The mobile directories on the Data volume were owned by root: the seed's skeleton created /private/var/mobile, mobile/Library and mobile/tmp as root, opi5plus\_ensure\_dir\(\) skipped a directory that already existed, the seed returned early on a volume that already carried .opi5plus-seeded, and launchd's fixup-mobile-tmp job skips existing directories too - so the owner was never corrected, mobile \(501\) could not mkdir inside its own tmp, and the daemons that do this at startup exited 1 every 10 s - 243, 266 and 280 exit lines \(\`code 1\`\) for callservicesd, nsurlsessiond and biomed in logs/boot-round1.log. Patch 0002 \(commit ca0cef3af5d351624786ff1aad40d23957a73686\) now creates those directories with their final owner and applies the attributes on EEXIST, so the result no longer depends on which of the four steps runs first. The stat probe then reports 501:501 040755 for all three and 0:0 041777 for /private/var/tmp, and biomed, callservicesd and nsurlsessiond stop exiting; bluetoothd keeps its own loop because it is the one process that prints its TMPDIR failure and continues; the 54 accepted swaps and the lock screen that this unlocked are the display area's round-2 findings.
- This is the largest difference from the EVB10 and the reason the area cannot be scaffolded beyond placeholders. The EVB10 reuses Rk3588Emmc \(rockchip,rk3588-dwcmshc at 0xfe2e0000\) and its evidence covers eMMC root and Data; this board has no card on that controller at all.
- The SD controller is a different block: mmc@fe2c0000 is DesignWare MSHC driven in SD mode \(Linux bounds it as dw\_mmc, the vendor tree calls it rockchip,rk3588-dw-mshc\), 4-bit and up to 150 MHz, where the eMMC path uses the SDHCI-compatible dwcmshc in 8-bit HS400 at 200 MHz. Sharing one driver would be a rewrite, not a parameter.
- Plan A needs no device-tree change: mmc@fe2e0000 is part of the SoC and is described in rk3588.dtsi already, so fitting the module is a hardware and \[userdata\] change plus two archive entries. That is why the skeleton keeps the node with status = "disabled" and a comment saying exactly this.
- AppleKeyStoreState is selected in \[components\] include and is listed as this area's component because the storage path is what publishes the volumes AppleKeyStore reads; it is a catalog component with build\_stage kernel, so it also appears in \[kernel\] archives.
- \[userdata\] first\_lba/last\_lba were chosen as the largest partition of a 32 GiB card \(LBA 32768 to 62914559, the same start LBA the current card uses for its single partition\) so that a real layout is plausible in size, not because anything was measured on the current 30 GB card. The current card's last LBA is 62929886, and its single ext4 partition spans the whole card.
- The binding half of Plan B now exists offline: scripts/audit-sd-storage.py records the original IOBlockStorageDevice ABI from the pinned kernelcache \(190 vtable slots, 176 kernel bindings, 14 pure virtual\) into scripts/data/opi5plus-storage-interface-audit.json, scripts/build-sd-driver.py compiles the submodule source to an object, and scripts/bind-sd-storage.py checks that object slot by slot against the record and emits build/native-sd/libNativeSd.a with the 18 non-exported addresses as absolute symbols. The record is a property of the pinned original kernelcache \(sha256 f18b4df865405f2a287b84977d7aca745e056d656d9fc9df1662970ce2969de7\), which is the same image the EVB10 port was audited against, so every recorded address matches that port.
- Plan A no longer needs the EVB10's archive entries: this board has its own pair \(build-sd-driver.py NativeSd, bind-sd-storage.py\) at the end of \[kernel\] archives, and configs/opi5plus\_defconfig force-loads build/native-sd/libNativeSd.a after the link stubs. Adding Rk3588Emmc would still be the EVB10 pair.
- The audit cannot be regenerated from a kernel that carries libNativeSd.a: .globl/.set makes the linker publish the bound names, so the candidate exports 183 of the 190 recorded names instead of the original image's 176, and the audit's 'unexpected original/native kernel binding count' check refuses. The EVB10 has the same property and simply never regenerates its committed JSON during a build; regenerate this one only after removing libNativeSd.a from CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES.
- The Data volume's directory skeleton was incomplete, and that is a container failure, not a mount failure: 0002 mounts /private/var correctly \(device-verified display62/63\) but opi5plus\_ensure\_dirs only made the launchd-level directories \(/private/var/db, vm, mobile, tmp, keybags, preferences, root, run, log, protected\), so neither /private/var/containers nor /private/var/hardware existed. iPadOS keeps its persistent state in the container tree, and mobileactivationd's \_performMigration creates group\(systemgroup.com.apple.mobileactivationd\)/Library/ucrt before it serves anything: with the parent missing it reports 'Failed to create %@', takes the failure branch of main\(\), traps in \_main.cold.5 and never boots its XPC server, which is the daemon SpringBoard's main thread waits on without a deadline \(evidence/m7/M7-09, M7-10\).
- The skeleton now lists that tree one level at a time -- containers, containers/Shared, containers/Shared/SystemGroup, the mobileactivationd system group container with Library/ucrt, Library/dcrt and Library/internal, containers/Data, containers/Data/System -- plus /private/var/hardware and /private/var/hardware/MobileActivation, and the parent directories of the activation files Apple delivers \(hardware/dcrt, hardware/sdcrt, hardware/factory, mobile/Library/mad\). The files themselves are still never created by this port. Every entry is a 0755 mkdir, root-owned because the kernel makes it, in table order \(opi5plus\_mkdir makes exactly one directory per call, so a parent has to precede its child\), and a repeat boot only reports EEXIST. Ran on the board in round 2 \(2026-11-11, evidence/round2-result.md\): the first boot after 0002 gained these entries created the tree and booted through it — device-verified, with the stat probe reading the container node at 040755 \(logs/boot-round2.log:1936\).
- 0002 now seeds the Data volume the way UniXNU-evb10's evb10-userland-mounts.patch does, because a mount is not a first boot: the OS volume's /private/var tree is copied in from mount-&gt;mnt\_vnodecovered \(directories, regular files through the OS volume's decmpfs, symbolic links, the source's mode and owner, staged\_system\_apps left out\), the runtime directories /private/var/keybags, mobile, mobile/tmp, tmp and run are made, and five XML preference plists are written into /private/var/mobile/Library/Preferences \(com.apple.purplebuddy, .purplebuddy.notbackedup, .managedconfiguration.notbackedup, .springboard, .migration\) so that the Setup assistant is skipped and SpringBoard keeps the screen on; three MobileGestalt caches are unlinked on every boot rather than once, because a cached MainScreenScale=0 is what turns FBSDisplayMode into 1072x1904 scale 0. The marker /private/var/.opi5plus-seeded is written only on a persistent Data volume and only after a copy with no failures, so sd-data-seed=0 is the way back; on the 64 MiB RAM seed the marker cannot survive a reset and that boot seeds again. Ran on the board: round 2 \(2026-11-11\) booted with this seed and carried a real userland's containers on the persistent Data volume \(evidence/round2-result.md\) — device-verified.
- sheng-aks=1 and offline-key-events=1 are enabled in kernel\_args, and they are what makes this kernel register an AppleKeyStore IOService at all: package/KeyStoreProbe.cpp native\_keyevents\_probe\(\) returns early without both \(offline-key-events at :78, then the ephemeral-storage-or-sheng-aks gate at :92\) and attaches the owned service only when no AppleKeyStore metaclass exists yet \(:93-117\). Without that service MKBEventsRegister\(\) answers NULL, SessionSyncEngine.Keybag's singleton initialiser takes the cbz and brk \#1s, and liveactivitiesd - the carrier of the com.apple.activitykit BSService domain and the mach name com.apple.sessionservices - dies in its own initialisation, which is why chronod's synchronous XPC to it never returns and SpringBoard waits there instead of drawing. The lock state it reports is an answer, not a state: no SEP, no passcode, sheng-aks-sls \(default 0 = unlocked\) selects the number, and every real keybag operation fails.
- Rounds 4-10 \(2026-11-12\) priced the PIO read path with counters that ride the display beat line \(evidence/round4-6-result.md, evidence/sd-clock-investigation.md\): a 64 KiB chunk costs 5.67 ms at about 11.5 MB/s. Round 4's first sample read 12,484 STATUS polls per chunk; round 5's two-phase loop \(fill to a 128-word watermark, then drain\) cut that to 121, round 8's batch 32 raised it to 449, and the chunk time did not move in either case - so the poll count and the batch size are both falsified as the constraint. The fill/drain split \(round 9\) puts 81.6% of the chunk time in phase 1, waiting for the FIFO to fill against the card, and 8.8% in the CPU's drain; the CLKDIV/CLKSRC/CLKENA read-back \('opi5plus: sd clock: CLKDIV=0 CLKSRC=0 CLKENA=1', logs/boot-round9.log:1700\) shows the divider off at div=0. Round 7's sd-clock-div=1 doubled the chunk time \(5,671 -&gt; 10,957 us, 11.5 -&gt; 5.99 MB/s, logs/boot-round7.log:1967\), so the CIU divider is linearly effective. Round 10's fill-per-burst at batch 128 lands on 41.4 us - the \~26 MHz base-clock prediction \(39.4 us, +5% off\), with the 52 MHz prediction \(19.7 us\) excluded by 2.1x - i.e. the card clock is about 26 MHz from the CRU clock tree, PIO runs at 89% of the 13 MB/s it offers, and the next 2x is clock-tree work, not driver work.
- Round 18 \(2026-11-13\) tied that ceiling to the wedge: through the frozen window \(swap static t+1810-2700, logs/boot-round18.log, evidence/round18-result.md\) the read path ran at its exact ceiling the whole time - requests +79,580 \(89.4/s\), blocks +10,233,600 \(11,498 blocks/s = 5.61 MiB/s\), failures 0, terminal values within \~0.1% of round 17's - while the SystemOS window's lock rotated through 19 user-mode holders and every uninterruptible waiter \(including SpringBoard's main thread, 7 samples\) queued behind it. The wedge is demand-paging bandwidth starvation on the \~11.5 MB/s PIO path, not a deadlock; the standing 2x CRU clock-tree lever \(\~23 MB/s\) is now the primary fix candidate for the UI-freeze line, not just a storage throughput item.

### 完成条件 {#storage-completion}

- Device-verified 2026-11-11 \(round 2\): kernel 45fbfab3cae0c66dcf73b85ba08a82ae7a580b0c4e6beabab1d81f76dc0a3893, payload 80e4f2965501789a851974bd8366fd686c56aacc6bc443ceb2f3c36fc527d2e1, command line 993 bytes / 54 arguments, patch 0002 at commit ca0cef3af5d351624786ff1aad40d23957a73686. The mobile directories carry uid 501 gid 501, the Data volume takes 61,272 blocks of writes \(dbavail 392,450 at t+5 -&gt; 331,178 at t+3600\) inside 286,338 requests with 0 failures, and four of the five sampled daemons stop exiting \(bluetoothd's loop is not this fix's\). Log: logs/boot-round2.log in the project working tree \(not committed\); the summarised record is evidence/round2-result.md.
- Done: NativeSd publishes the OS and SystemOS windows read-only, XNU mounts the root from SystemOS with the dyld shared cache, /private/var is the writable Data volume with the kernel's directory skeleton, and launchd reaches 'Early boot complete. Continuing system boot.'
- Device-verified 2026-11-08: with sd-data-persist=1 the Data volume is a 64 MiB card window at userdata lba 62796767..62929886 \(SDDATA01 header v1 state 2, gen 1\), formatted once and reused on later boots; kernel 03eb54fd \(bounce-cache fix\) + payload 152e1184 \(display63\): '/private/var is the Data volume now' on disk3s1 OwnerData, 0 ENOSPC lines through t+505 \(RAM baseline: 477\). Logs: logs/display61-uefi.log, logs/display62-uefi.log, logs/display63-uefi.log.

### 当前范围 {#storage-limits}

- Round 2 wrote about 239 MiB into the Data volume \(dbavail 392,450 -&gt; 331,178, 61,272 blocks at 4 KiB\) and read 19.1 GiB \(40,139,008 blocks\) before t+2400, with 0 failures: the volume now carries a real userland's containers rather than a seed, and its size is still the 2048 MiB window, not yet measured against a full container.
- SD sequential read is about 11 MiB/s \(sd-clock-div=0 removes the firmware divider\). The Data volume used to be a 64 MiB RAM seed that filled from about t+500 s \(free\_blocks 349 of 16384\), driving an ENOSPC storm; with sd-data-persist=1 it is a 64 MiB card window at the end of userdata instead \(display62: 0 ENOSPC lines through t+505 vs 477 on the RAM baseline\). The container size is inside the seed's superblock but the seed does not have to be the whole container: NativeSd accepts containerBytes &gt;= seed size and zeroes what the seed does not cover, so the 64 MiB window becomes a 2048 MiB one carrying 8.90 MiB of front \(evidence/m7/M7-04\).
- The PIO read path is at its card's delivery rate and no software change will move it: \~11.5 MB/s measured against the \~13 MB/s a 26 MHz 4-bit card clock offers \(89% efficient, evidence/sd-clock-investigation.md\). The constraint is the CRU clock tree, not the driver - poll shape, batch size and phase split were all tried and all left the 5.67 ms chunk unchanged. Doubling throughput means moving the sdmmc source clock to 52 MHz in the CRU \(UniXNU-rk3588-common\) and re-measuring with the same counters.

### 下一步 {#storage-next_action}

- Match the card Data volume in launchd mount-phase \(-P 1 role lookup\); the kernel patch mount on /private/var already succeeds \(device-verified display62/63\).

### 证据 {#storage-evidence}

- `source`: [Round 2: the mobile directories' owner as the cause of the 10 s daemon exits and the fix in patch 0002, the 993-byte command line, and the stat probe that reads 501:501 for /private/var/mobile&\#123;,/Library,/tmp&\#125;](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round2-result.md)
- `source`: [The placeholder \[userdata\] geometry, the comment recording both plans and why neither is verified, and the ordering comment for the two SD archive entries at the end of \[kernel\] archives](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/board.toml)
- `source`: [SD controller declared and disabled, eMMC node left disabled with the Plan A note](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/dts/opi5plus.dts)
- `source`: [The original IOBlockStorageDevice ABI as it stands in the pinned kernelcache: 190 vtable slots, 176 kernel bindings \(162 inherited, 14 pure virtual\), vtable 0xfffffff005cb44c0, metaclass 0xfffffff006add1d0. Produced by scripts/audit-sd-storage.py; the addresses are a property of the image, not of the driver.](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/scripts/data/opi5plus-storage-interface-audit.json)
- `source`: [Refuses to emit build/native-sd/libNativeSd.a unless the compiled object matches the record slot by slot, has no pure virtual slots, imports no unbound original symbol and does not import the abstract D1/D0; --verify-kernel re-checks the linked kernel's extents afterwards](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/scripts/bind-sd-storage.py)
- `source`: [opi5plus\_ensure\_dirs\(\) now creates the container tree -- /private/var/containers, containers/Shared/SystemGroup/systemgroup.com.apple.mobileactivationd/Library/&\#123;ucrt,dcrt,internal&\#125;, containers/Data/System -- and /private/var/hardware/MobileActivation as ordered 0755 mkdirs, plus only the parent directories of the Apple-delivered activation files, which the kernel never writes](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/patches/xnu/0002-mount-data-volume.patch)
- `source`: [opi5plus\_seed\_tree\(\) with opi5plus\_seed\_copy\_dir\(\)/opi5plus\_seed\_prefs\_write\(\): the first-boot seed of the Data volume, five XML preference plists and the marker /private/var/.opi5plus-seeded, plus opi5plus\_wipe\_mobilegestalt\(\) and its three cache paths on every boot. Generated by tools/wsl/331-patch-xnu-data-mount.py and emitted by tools/wsl/334-make-device-xnu-patch.sh; sd-data-seed=1 in \[payload\] kernel\_args](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/patches/xnu/0002-mount-data-volume.patch)
- `device`: [Rounds 7-10 on the board, 2026-11-12: the SD PIO read path measured with its own counters. A 64 KiB chunk costs 5.67 ms at \~11.5 MB/s; sd-clock-div=1 doubles it \(11.5 -&gt; 5.99 MB/s, the CIU divider linearly effective\); batch 128 -&gt; 32 and the two-phase poll shape both left the chunk time unchanged \(two falsified models\); the fill/drain split reads 81.6% waiting for the card and 8.8% CPU; the CLKDIV/CLKSRC/CLKENA read-back shows CLKDIV=0 at div=0; and the fill per 128-word burst is 41.4 us, the \~26 MHz base-clock prediction \(+5%\), with 52 MHz excluded by 2.1x. Conclusion: the card clock is \~26 MHz from the CRU clock tree, PIO is 89% efficient, and doubling throughput means moving the sdmmc source clock to 52 MHz in the CRU, not a driver change. Logs: logs/boot-round&\#123;7,8,9,10&\#125;.log in the project working tree, not committed.](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/sd-clock-investigation.md)
  Command: <code>py -3 tools/boot-uefi.py --port COM3 --baud 1500000 --log logs/boot-round10.log</code>. Revision: `818f9b64bbe0facfe3f6b982d4dccc6a822edd4f`.
- `device`: [Round 2 on the board, 2026-11-11: the directory-owner fix measured. The stat probe reads /private/var/mobile, /mobile/Library and /mobile/tmp at 501:501 040755 \(round 1: 040711 on the first two, and a /private/var/mobile/tmp that mobile \(501\) could not mkdir in - EACCES 13 - because the seed's skeleton had created it as root and every later step skipped it, which is what the round-1 10 s daemon exits were\) and /private/var/tmp at 0:0 041777; the round-1 exit loop of callservicesd, nsurlsessiond and biomed \(243, 266 and 280 \`code 1\` lines\) reads 0 in round 2; \`swap ok\` goes 0 -&gt; 54 accepted, 0 refused, and the lock screen renders. Log: logs/boot-round2.log in the project working tree, not committed; the stat-probe and round-1 exit lines are excerpted verbatim \(with the log's sha256\) in evidence/round2-result.md. The revision named here is this repository's initial import, which carries both the patch-0002 owner fix and this evidence page; the fix's original commit ca0cef3af5d351624786ff1aad40d23957a73686 is not resolvable in the fresh repository.](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round2-result.md)
  Command: <code>powershell -File tools/deploy-payload.ps1 -SkipMaskrom &amp;&amp; py -3 tools/boot-uefi.py --port COM3 --baud 1500000 --log logs/boot-round2.log</code>. Revision: `a72f3c4dcea069e574a57030c7b3b7d7300c96b8`.

## 显示 {#display}

`device-verified`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- HDMI0 only: hdmi@fde80000 \(two 64 KiB register windows at 0xfde80000 and 0xfde90000, five SPIs 169-172 and 360, compatible rockchip,rk3588-dw-hdmi\), fed by VOP2 at vop@fdd90000.
- No DSI panel and no touch screen; the board's own device tree has hdmi0 enabled and every dsi node disabled or absent.
- The firmware's GOP frame buffer, at the native 2560x1440 the EDID selects: PE\_current\_console returns it directly \(video 0xe6760000 + 0xe10000\), so nothing has to be pinned in the firmware.
- The display archive, which now exists: build/native-legacy-display/libNativeLegacyDisplay.late.a, built by scripts/build-native-legacy-display.py from package/Opi5plusDisplay \(backend, probe, KeyStore stub, GOP presenter and the 358-slot ABI for the original IOMobileFramebufferLegacy\).

### 配置 {#display-configuration}

- \[components\] include carries GopFramebuffer \(its build\_stage is embedded, so it must NOT appear in \[kernel\] archives\) and the SoC repository's Rk3588VopDirect.
- Two kernel passes: configs/opi5plus\_defconfig keeps CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=n, and configs/opi5plus\_display\_defconfig sets it to y, which is what force-loads the archive already built against the first pass.
- kernel\_args carry the offline-legacy-\* group \(parsed in package/Opi5plusDisplay\) plus rk3588-vop-direct=1, rk3588-vop-esmart=2 and rk3588-vop-vp=2 \(parsed by Rk3588VopDirect\), each entry naming its parser in board.toml.
- dts/opi5plus.dts keeps vop@fdd90000 and hdmi@fde80000 disabled and without unixnu,adt-name: Rk3588VopDirect drives both through its own rk3588-vop-\* arguments and finds the frame buffer itself, so no ADT node is involved.

### 操作步骤 {#display-procedure}

- Build pass A, then pass B with the archive. Check logs/archive-15-build-opi5plus-display.log for error: and take the kernel sha256 from the build output: unixnu build kernel returns 0 even when the archive fails to compile and the payload step would pack the previous kernel.
- Boot and read the serial log rather than the screen: the probe prints D1..DA, the beat line reports process count and stage, and the display's own line reports swap ok / copy / retired / frames plus the VOP direct flips.
- The frame path to watch is compositor swap -&gt; VOP2 latch \(direct scanout, opi5-gop-mirror=0 since round 11\); with the mirror on it was compositor swap -&gt; backend copy \(14745600 B, status 0\) -&gt; VOP2 latch. When a frame does not appear, the family's default\_fb\_surface is the first thing to check.

### 开发经验 {#display-findings}

- Round 2 \(2026-11-11\) put a real UI on the panel. The compositor's surfaces are Apple's two-plane lossless 'b3a8' spelling, whose accessor reports the last plane's row \(width bytes\) while the pixels sit in plane 0; the backend now accepts that format and copies with width \* 4 as the source row \(commit 1ef2c87b29215d1b56cb851f207d3513066dbdeb\). The run then shows 54 swaps accepted and 0 refused, 54 GOP blits of 14,745,600 B \(88.6-95.7 ms a frame, 796,262,400 B in total\), up to 22 framebuffer clients and 273 calls, and the lock screen on the panel.
- The display difference is not just "HDMI instead of DSI": the EVB10 composites and scans out through VOP2 with zero-copy and a GPU fence, which is where its 52 fps comes from. A GOP frame buffer is a linear buffer the firmware already scans out, so the kernel side is a CPU copy or a GPU blit into it. plan.md M5 already sequences it that way \(picture first, VOP2 only if the frame rate is not enough\).
- GopFramebuffer is verified on a different device in the catalog \(verified\_devices = \[sheng\]\) and is the component the UniXNU docs describe for exactly this situation: a board whose firmware keeps the display. Selecting it here does not make this area verified; it makes the sources available.
- The EVB10's second defconfig \(evb10\_display\_defconfig\) exists because its display archive is built from an earlier kernel pass. This port has one defconfig because there is no such archive to build yet; when there is, it will need the same two-pass arrangement, which is worth remembering before inventing a different one.
- M5 state after the 2026-11-07 runs \(evidence/m5/M5-09\): the display archive, the GOP presenter and the SoC repository's Rk3588VopDirect component all build and are linked; userland opens IOMobileFramebuffer at about t+780 s \(IOMFB\_FDR\_Loader, then backboardd\) and VOP direct initialises on the board \(VOP IOMMU paging on, Esmart window e6760000\), but the compositor's first swap fails inside the original driver with 'IOMFB: default\_fb\_surface: No Default FB Surface found', the 5 s swap\_wait\_gated timeout follows, and the cancellation path reaches abstract slot 345, where this port's guard panics. The GOP CPU-copy path cannot complete a swap, which is why the VOP2 component was brought in.
- Pinning Rk3588VopDirect also moved the SoC pin to b5f5d949, whose rk3588.config turns CONFIG\_XNU\_NATIVE\_AES on; the kernel link then requires build/software-aes/libSoftwareAES.a, so \[kernel\] archives and \[components\] include both gained SoftwareAES plus build-software-aes-bindings.py. Omitting the component from include fails with '\[kernel\] archives: component SoftwareAES is not selected'.
- The model-transfer path in package/Opi5plusDisplay/NativeLegacyDisplay.cpp refuses a swap with kIOReturnNotReady for ten different reasons and used to say only that; native\_legacy\_transfer\_diagnosed\(\) now records the surface half \(width, height, format, planes, stride, allocation, descriptor length\) and the firmware console half \(PE\_Video base, width, height, depth, rotation, stride\) plus the display's own size, and the periodic report prints them once per distinct refusal. The abort that follows \(abstract slot 345 through the guard\) is a symptom of that refusal, not a separate fault.
- M5 state after the 2026-11-08 runs \(evidence/m5/M5-15\): the swap completes. At 2560x1440 the compositor opens IOMobileFramebuffer, submits three swaps, the backend copies 14745600 bytes each with status 0, retires three generations and VOP2 latches three flips \(mean 9.3 ms, worst 16.5 ms\). The picture then stops because the original family refuses 'default\_fb\_surface: No Default FB Surface found' and the presentation selector 6 answers kIOReturnBusy \(0xe00002d5\) for surface id 0x80000000 while 1, 0x80000001 and 0x80000003 succeed. Supplying that surface through the original IOSurfaceRoot factory is the remaining piece; the reference implementation stops in the same place, so this is parity with it rather than a regression.
- The exit report \(sd-exit=1, the kern\_exit.c hook plus a ring the beats flush\) exists because launchd only says 'Process\[x\] crashed: name. Too many corpses being created.' and a userland that dies on its first frame says nothing else. It separates exit\(code\) from signal death in one line and it found the open item on this board: about twenty daemons including backboardd receive SIGKILL in one beat window at t+690 with no memorystatus or shutdown message anywhere, and launchd restarts them. The sender of those SIGKILLs is the next thing to trace.
- The default framebuffer surface turned out to be at original field +5656, not behind the 'create\_default\_fb\_surface\(\)' slot the documentation's wording suggests \(that slot, 316, is a 20-byte no-op on the swap-completion path\). The family's own creator is slot 299, it stores what it built at +5664, and it returns early unless the byte at +6016 is set - and nothing in the prelinked family writes that byte, because it belongs to the platform driver this port does not ship. The adapter now sets the byte before start\(\), retains what start\(\) created and publishes it at +5656; evidence/m5/M5-16 has the addresses and the four risks.
- The 64 MiB Data seed cannot be grown by shipping a bigger seed: the APFS container size is inside the image \(mkapfs, tools/wsl/tmp-make-seed64.sh\), so extra payload bytes would be unused. The volume sits at 349-1000 free blocks of 16384 from about t+500 s, which is what every writing daemon runs into; the fixes are a Data window on the SD card or fewer guest writes, not a bigger ramdisk.
- The default framebuffer surface needs a display memory REGION, not a slot and not a hand-made surface \(evidence/m5/M5-17\). Slot 299 asks IOSurface for a surface in the region named 'PurpleGfxMem', which in turn is the alias IOSurfaceRoot gives the region it builds from a /vram registry node; without that node the region count is zero, installMemoryRegions\(\) returns at once, and every surface the family lays out carries a null region. layout\_buffers\(\) dereferences that region as its fifth instruction \(0xfffffff00578d110\), so all four experiments that produced a region-less surface reset the board, including the one that never published it. Both adapter paths now read \[surface+0x28\] and refuse to publish without a region.
- The ADT generator can only publish hardware nodes under /arm-io \(devicetree.py writes cpus, psci, arm-io and chosen\), while IORegistryEntry::fromPath\("/vram"\) wants a root child named vram. So the region has to come from a platform driver that publishes that service, or from a change to the ADT generator; a device-tree node alone cannot reach it. Until then the display keeps the M5-15 behaviour: three compositor frames, swap completed, default\_fb\_surface unanswered.
- The display archive now publishes the /vram node itself \(an IOService named 'vram' carrying &\#123;0x1\_0000\_0000, 256 MiB&\#125;; owned\_memory\_size is 2 GiB inside the firmware's low bank, so that 4 GiB bank is DRAM the kernel does not own\). IOSurfaceRoot still reports a region count of zero: IORegistryEntry::fromPath\("/vram"\) answers 0 in both the service and the device-tree planes for all three placements tried \(attached to getServiceRoot\(\) = the platform expert J120AP, to its parent, and to getRegistryRoot\(\)\), and the service's own start\(\) returns success without filling the table. The image export for that node must therefore be replaced by writing the region table where the service's start\(\) would have written it \(+0x158 name, +0x168 alias, +0x178 cache word, count at +0x180\) and calling the installer it keeps at +0x188; evidence/m5/M5-18 has the placements and the offsets.
- A build trap cost two runs: unixnu build kernel exits 0 even when the display archive fails to compile, and the payload step then packs the previous kernel. The checks that are trustworthy are the error count in logs/archive-15-build-opi5plus-display.log, the 'kernel: &lt;sha256&gt;' line of the build, and a string that only the new code contains in kernel.macho. Two compile rules of that file: the device-tree plane symbol is gIODTPlane \(IOKit/IODeviceTreeSupport.h is not in the archive's include set, so export it\), and an extern "C" declaration inside a function body is ill-formed - it belongs at file scope above the class.
- Round 12 \(2026-11-12\) signed the mali user-message relay with the owning process \(package/Mali/Mali.cpp, in the nested repository package/Mali: ownerPid captured at initWithTask, the relay line is now \`mali: user: %s\[%d\]: %s\`\) and retargeted the sampler: bt3=WidgetRenderer\_D, bt5/bt6 dropped, command line 939 B / 51 arguments. On the board \(evidence/round12-result.md; log logs/boot-round12.log in the project working tree, not committed\): every one of the 3,756 relay lines carries a pid - backboardd\[57\] 3,643, SpringBoard\[27\] 96, CollectionsPoste\[528\] 16, WidgetRenderer\_D\[491\] 1 \(only its bundle-loaded line, :8607\) - so the 75 degrade/VK\_ERROR\_INITIALIZATION\_FAILED lines are 100% backboardd\[57\]. The round-2-era A8Unorm 332x200/rows-352 signature did not reproduce at all \(0 occurrences in the whole capture\), which retires the degrade-is-the-white-block reading; the mechanism is revised \(conjecture\) to a surface-content problem - a WidgetRenderer surface is created but never rendered into and the compositor composites the white fallback; the next step is surface-commit/content observability on the WidgetRenderer\_D side, pending the user's decision. The validateSwap rejection print \(surface width/height/format/rowBytes, request size, client pid, once per minute\) is in the payload and was never triggered - rej 0 throughout, zero \`swap rejected\` lines; recorded as untriggered, not as pass. lsr: card reads were dense from the first beat, so the round-11 '-' marker \('never read'\) has no triggering condition on this boot and stays unexercised; the fixed 0 semantics \('read within the last second'\) leaves no ambiguity in the data \(first beat lsr 0, final beats 2/7/12/17/22, +5 per 5 s beat\). Parity vs round 11: 0 copies on every swap, gop 0/104, copy fallbacks 0, latch mean 10,654 us / longest 16,976 / 0 over 50 ms, back to boot 1, injector fails 0, procs peak 224; swap ok 104 vs round 11's 158 recorded as-is \(capture windows differ\).
- Round 13 \(2026-11-12\) added the surface census to the direct path \(boot-arg opi5-surface-census=1, board.toml's display group with the parser named in its comment; package/Opi5plusDisplay/NativeLegacyDisplay.cpp +163 lines, pure addition: the ledger of up to 32 surfaces :140-168, the argument parse in startDirect :271-274, the direct-slot registration call :342-350, the latchTick hook after a latch confirms :436-438 and censusPoll/censusSample :444-545 - each ledger surface sampled once per 30 s, 25 pixels on a 5x5 grid over the visible rectangle, uniform/near-uniform/mixed classification, a global soft cap of 2 census lines per 5 s, map failures marked unmappable; with the argument absent the direct path is exactly round 12\). Command line 961 B / 52 arguments \(round 12: 939 B / 51\), FAT read-back + the launchd echo :2362 double-verified. On the board \(evidence/round13-result.md; log logs/boot-round13.log in the project working tree, not committed\): the census logged all 12 lines \(3 registered + 9 surf\), no ledger-full and no unmappable line anywhere. Three surfaces, all 2560x1440 fmt 0x42475241 stride 10240: 0x19a631000 pid 57 \(backboardd\) - three lock-screen samples near-uniform n=2 \(0xff000000\*24 + 0xffffffff\*1, ages 0/57/734 s\) then mixed n=14 on the desktop \(:9569\); 0x1ab873000 pid 57 - the same shape \(its white point 0xfffcfcfc at age 676, :9049\) then mixed n=14 \(:9568\); 0x1bfa4e000 pid 73 \(PerfPowerService\) - mixed n=16 from its first sample \(:9291\). No uniform line exists anywhere in the capture \(0 occurrences\), so no surface the compositor scans is a plain white layer: the white the panel shows is INSIDE the composited frame \(high-confidence conjecture: a widget-placeholder region whose content is blank/white, composited by backboardd as-is; 1 white grid point in 25 covers about 1/25 of the panel, \~512x288, the white block's area fraction, and the user's new observation - the App Store icon renders on top of the block - puts the block below the icon layer\). Parity vs rounds 11/12: swap ok 175, rej 0 \(r11 158, r12 104, recorded as-is\), 0 copies on every swap, gop 0/175, copy fallbacks 0, latch mean 11,829 us / longest 17,058 / 0 over 50 ms, back to boot 0, injector fails 0 \(485 gestures / 11,155 reports at t+2704\), procs 228, no real panic; surfaces mapped 3 matches the census's 3 registered. lsr: 538 beats, first 0, final 15, no '-' \(the marker unexercised again\). Kernel 8ee03b7e1611dc8ec7cce6d6b3d25d15b98a0aa5675d387f477fa0d0a43d9515 \(51,716,096 B, +16,384 vs round 12, one-pass build\); payload d92daecdb4d3984308a2a4eec90457e44d1d7f4b545035f5e26f49810454d163 \(96 MiB\); first non-zero swap t+775 s \(round 12 t+750, same phase\); the capture ran its full 2,700 s and the board stayed in XNU - no 0x1d sent \(reset quota 1/2 used by the push itself\). Next-step options, user decision: \(a\) region-level sampling at the user-calibrated white-block coordinates to upgrade the attribution to confirmed, or \(b\) accept the attribution and move to another line.
- Round 15 \(2026-11-13\) verified \`mali-sched-wait=2\` on the board \(evidence/round15-result.md; log logs/boot-round15.log in the project working tree, not committed; same kernel 8463916c3426b570af4edfaa17105d1e06fb79ce001b998c045095c6dce048ea, payload a9c363c613f56c26df68b146087785fab66548ce9cd1ddd7543e06c8959ce0bc, command line 54 arguments / 990 B\). Through the user's interaction storm the fence population collapsed: all 66 fence lines read \`0 of N swaps arrived with GPU work not done; 0 flips waited \(0 us, 0 gave up\)\`, including the peak \(\`0 of 372 swaps\` at t+1690\) - the round-14 shape \(2,503/2,551 arrived, longest 250,346 us, 2 gave up, swap frozen\) did not reproduce, and the storm's own terminal state differs: 394 swaps, every one retired, 0 copies, latch mean 10,136 us / longest 17,050 us / 0 over 50 ms. Two corrections the same boot forces: the white blocks are still on the panel \(user, confirmed\) while the census reads mixed n=16-21 on all three composited surfaces - the 5x5 full-frame grid cannot sample the block's region, so a white-block verdict needs region-level sampling at the user's coordinates next round, and \`fff2f2f7\` 0 occurrences says nothing about the block's interior; and the screen froze anyway at the App Store hover with the swap counter frozen at 394 and no fence backlog - a second wedge mechanism independent of the fence gave-up path \(round 14's mach\_msg2 thread PCs 0x1daf40b58 / 0x1daf46bdc stand as first suspect; this round adds CollectionsPoste's own-text crash sites 0x1b6fe4844 / 0x1b68af448, esr 0x82000007\), with the CollectionsPoste SIGKILL loop thinner \(5 exits in the t+1590-1680 90 s window, \~1.5x round 13's spacing\) and silent after t+1680 only because the wedge stopped the render side. Parity through the wedge: the kernel kept beating \(beat 2205: requests 270,542, failures 0, procs 224, vfree 1,901 - the designed floor\), the USB poll loop stayed clean \(221 poll lines errors=0, mouse\_seq 10,524\), no real panic; exit-78 storm unchanged \(191 lines, the known cryptex layer\). The board was left on XNU overnight by the user's instruction.

### 完成条件 {#display-completion}

- Implemented and device-verified on the board 2026-11-11 \(round 2\): at 2560x1440 the compositor's swaps complete and their frames reach the panel, so the board shows its lock screen - 54 swaps accepted and copied, 54 GOP blits of 14,745,600 B with 0 refused, up to 22 framebuffer clients and 273 calls, kernel 45fbfab3cae0c66dcf73b85ba08a82ae7a580b0c4e6beabab1d81f76dc0a3893, commit 1ef2c87b29215d1b56cb851f207d3513066dbdeb, log logs/boot-round2.log, summarised in evidence/round2-result.md. What the picture still gets wrong is in the limits.

### 当前范围 {#display-limits}

- The picture's defects as of round 2 were the banding inside the large glyphs and the white blocks; the static screen \(54 frames in 3,600 s\) meant not tearing, and the standing candidate was the metal2vulkan-degrade-shadowed-texture warning - 'a 2D A8Unorm texture of 332x200 over a buffer at offset 64 with rows of 352 bytes ... the driver refuses a DRM\_FORMAT\_MOD\_LINEAR image for host allocations with rows 352 bytes apart \(ERROR\_INITIALIZATION\_FAILED\)' - while the GOP copy itself was byte-complete \(pitch 10240 = 2560 \* 4, 14,745,600 B a frame, 0 refused\). Round 11 closed the banding as a phenomenon: it is avoided by direct scanout \(opi5-gop-mirror=0, evidence/round11-result.md\) and the mirror copy, the early console's writes and the early paints are its producers \(CPU writes into the buffer the VOP scans\); the mapping-attribute audit \(evidence/round11-result.md\) eliminated both microarchitectural candidates for kernel writers - no kernel mapping that can write a scanout buffer is write-combining or cacheable-dirty \(bootMapping maps Device nGnRnE via kIOMapInhibitCache, the frame buffer lies outside the ADT DRAM window, each kernel write is followed by dsb sy\) - leaving the scanout racing unsynchronized CPU writes into the live buffer as the remaining conjecture; the byte-complete readback could not have distinguished the candidates it replaced \(a readback through the same mapping sees the writer's view\). The white blocks \(three white rounded rectangles\) remain and are independent of the banding; round 12 \(evidence/round12-result.md\) retired the round-2-era reading that tied them to the A8Unorm 332x200 degrade line - the signature did not reproduce at all while the blocks were on the panel, and the degrade/failure population is 100% backboardd\[57\] - and revised the hypothesis \(conjecture\) to a WidgetRenderer surface-content problem: a surface is created but never rendered into and the compositor composites the white fallback; the next step is surface-commit/content observability on the WidgetRenderer\_D side, pending the user's decision. They are the display line's open defect.
- The refresh path never runs: all 62 vsync lines from t+590 to t+3575 read 'vsync hz=60 sent=0 arms=0 idle=0 late=0 start=1 refresh=1' and no line in the log carries a non-zero sent, so 54 swaps complete without the userland ever arming a vsync.
- The scanout path is verified end to end \(evidence/m7/M7-06\): a green fill written into the boot framebuffer and pointed at by the window appeared on the panel, so the VOP scans the address this port programs and CFG\_DONE latches it; the next compositor swap then replaced it with its own surface. What the panel shows is therefore the content of the compositor's frames.
- Those frames are the boot screen's own picture, not a UI: after the third swap the window moved to another compositor surface \(slot 3, physical 0x1ccdf3000\) and the panel went back to the Apple logo, with the surface's corner pixels uniformly opaque black. SpringBoard is not producing a real frame yet.
- The default surface is NOT what blocks the UI, and the region table is a dead end in this form \(evidence/m7/M7-07\): filling IOSurfaceRoot's region entry with the fields its own start\(\) writes makes the service report a region \(region count after installer 1\) and then stops userland surface allocation altogether - the Mali surface cache stays at n=0 bytes=0, the render server never submits a swap in 1590 s, and the panel keeps the boot logo, where the same payload with an empty table makes three frames at t+935. An entry with no memory behind it \(there is no /vram node to attach a range to\) is worse than no entry, so the fill is offline-legacy-vram-region, default 0. Surface id 0x80000000 still answers e00002d5 \(kIOReturnNoSpace\) and a region-less surface still faults in layout\_buffers at 0xfffffff00578d110, but the EVB10 port reaches its lock screen without either: it never calls create\_default\_fb\_surface\(\) and never touches +5656.
- The fence is required and bounded: with rk3588-vop-fence=1, 2 of 2 swaps arrived with GPU work not done and both flips waited \(mean 7.6 ms, longest 8.3 ms, 0 gave up\). The 81% measurement in package/Mali/docs/notes.zh-CN.md reproduces on this board.
- The activation XPC has to be answered, not failed \(evidence/m7/M7-10\): refusing the daemon's exec \(opi5plus-block-exec=mobileactivationd, patch 0006\) does make launchd's spawn fail, but SpringBoard's main thread stays in the same synchronous -\[MadGate getActivationState:\] wait - launchd keeps the request and neither answers nor drops it. Replacing the binary is the way: patch 0007 mounts a payload directory over /usr/libexec and the resolved path went from 2960496 bytes \(the sealed daemon\) to 70176 \(the stand-in\), with the rest of the boot unchanged.
- The stand-in is killed by AMFI before it runs: 'Launch Constraint Violation \(enforcing\), \(Constraint not matched\) launching proc: /usr/libexec/mobileactivationd', SIGKILL 56 times between t+775 and t+1320, so it never checks in and never answers. The trust cache carries its cdhash \(all three modules load\); the missing piece is that an owner-trusted binary's constraint category is not the platform one. The base series already has the switch: mac\_proc\_check\_launch\_constraints\(\) returns 0 when sheng-no-lc=1 is on the command line, and that argument was not on this payload.
- SpringBoard is the gate, not the render server \(evidence/m7/M7-08\): the sampler shows its main thread inside dyld and the Objective-C runtime from t+360 to t+1100 \(single threaded, four consecutive samples on the same realizeClassWithoutSwift pc\), then blocked from t+1140 to the end of the capture in a synchronous XPC with no timeout - -\[SBLockdownManager lockdownState\] -&gt; \_MAEGetActivationStateWithError -&gt; -\[MadGate getActivationState:\]. Two more SpringBoard threads wait the same way on biomed \(BiomeFoundation \_BMXPCFileManager\) and on the TCC permission service \(PowerLog\). The daemons being waited on are the ones that die: mobileactivation SIGTRAP 17 times in 1470 s, biomed exit 1 57 times, and 564 process exits in total.
- gop X/Y in the beat line is the letterbox's presents/refusals, not a GOP-write count: opi5\_gop\_present\(\) increments Y when its null gate refuses \(evb10-fb-w/-h are not on this payload's command line, so opi5\_fb\_override never maps anything\), and it is called for every successful transfer \(LegacyDisplayProbe.cpp:58, :357, gate :802-804\). 'gop 0/4' therefore says the letterbox ran four times and refused four times; it does not say the GOP was never written. The frame-buffer writes of the direct path are counted as native\_legacy\_gop\_mirror. The output is HDMI1 \(DetectDisplays: HDMI0 Not Found, HDMI1 Success, VP2's only enabled plane is Esmart2\); docs/hardware.md and plan.md still say HDMI0 and are wrong, and this repository's AGENTS.md said so too until it was corrected with the evidence.
- Since 2026-11-11 the direct path also writes the frame buffer \(boot-arg opi5-gop-mirror, default 1; NativeLegacyDisplay::gopMirrorPresent\): the frame the window just latched is copied into the firmware's GOP through bootMapping and the window is pointed back at it, so every successful swap ends with a real GOP write and the beat line prints 'gop blit N frames \(M refused\), last B us'. It also runs the content scan the CPU copy path used to own, which is why frames becomes non-zero on a direct-only boot. The cost is the CPU copy the M5 path always had \(tens of ms per frame\); opi5-gop-mirror=0 restores zero-copy scanout. Take the frame-buffer base from PE\_current\_console, never from a note: boot-stub-5 had it at 0xe6740000, not the 0xe6760000 the M5 records carry.
- Round 11 \(2026-11-12\) turned the mirror off and verified direct scanout end to end \(evidence/round11-result.md; log logs/boot-round11.log in the project working tree, not committed\): \`gop 0/158\`, every swap line \`copy N \(status 0, 14745600 B, 0 copies\)\`, \`copy fallbacks 0\`, and no \`gop blit\` line anywhere in the capture - the 88.6-95.7 ms-a-frame mirror CPU copy no longer runs. The 30 s readback line says 'window on a compositor surface' in every sample from the first swap \(t+665\) to the end, with the window reading the compositor's black pixels while the boot buffer still holds its green fill - the decisive proof the window never goes back to the boot buffer, which the mirror=1 era's readbacks did touch. Latch mean 13,965 us / longest 17,108 us / 0 over 50 ms; swap ok 158, rej 0, retired 158/158; and the first frame-rate measurement on this board - the unlock animation hands over at about 50 fps \(busiest second 61, mean gap 19,999 us, logs/boot-round11.log:9947/:9951\). The banding verdict is the same run's: it is gone under direct scanout \(confirmed\), and its producers are CPU writes into the buffer the VOP scans - the mirror copy, the early console's own writes \(its base 0xE6740000 IS the Esmart2 scanout buffer, :1936\) and the early paints; the mapping-attribute audit \(evidence/round11-result.md\) eliminated the write-combining and dirty-cache candidates for kernel writers - every kernel mapping that can write a scanout buffer is non-cacheable \(bootMapping Device nGnRnE via kIOMapInhibitCache, each write followed by dsb sy\) - and what remains is conjecture: scanout racing unsynchronized CPU writes into the live buffer \(in the early boot the writer is the firmware's DarwinBoot diagnostic console, whose UEFI mapping attributes are not visible here\). The white blocks remain and are independent of the banding \(this run split them apart\); they point at WidgetRenderer rendering an empty surface - a reading round 12 revised \(conjecture: a surface-content problem, the 332x200 signature absent, the degrade path 100% backboardd\[57\]\). Resolved by source read \(post-commit review\): the single window-to-boot at t+1595 is the designed blank-swap path - kickOnce\(\)'s surface==nullptr branch paints the boot buffer black \(directToBoot -&gt; flip\(bootIova\) -&gt; fill\_pixels 0xff000000\) while the unlock session is torn down and rebuilt, and the next surface swap flips back; one occurrence because blank swaps only happen at session transitions; not a copy fallback \(fallbacks 0 throughout\); why IOMFB issues a blank swap at teardown is not answerable from our logs. The board now boots with the mirror off: \`opi5-gop-mirror=0\` is in board.toml's kernel\_args, so flipping back is one line there.

### 下一步 {#display-next_action}

- Boot the stand-in again with sheng-no-lc=1 on the command line \(the base series' mac\_proc\_check\_launch\_constraints escape\): the stub should then check in to com.apple.mobileactivationd.lockdown and answer getActivationState: with Activated. Two witnesses: the sampler's SpringBoard chain moving off \_mach\_msg2\_trap, and the panel.
- Finish mobileactivationd, which the UI is synchronously blocked on: its 16 SIGTRAPs are the brk \#1 at the end of \_main.cold.5 \(0x1001eeac0 unslid, pc == lr, per-launch slide, one brk at page offset 0xac0 in the image and the frame distance 0x198704 fixed across launches\). main\(\) takes its failure branch, the noreturn die call returns, and the compiler's unreachable trap becomes the signal. Resolve the two chained-fixup imports called just before the brk \(0x1001eeab4 and 0x1001eeabc\) to name the call that returns; the crash line already prints their target registers when they are called.
- Find why the storage group cannot start \(evidence/m7/M7-09\): PerfPowerService aborts in PowerLog startStorage -&gt; \_err -&gt; abort, assistantd, dmd and ScreenTimeAgent abort in the same frames, biomed/biomesyncd/nsurlsessiond/bluetoothd/callservicesd exit 1 instead - on a Data volume with 96% free and 0 NativeSd failures. Sandbox, container layout and the APFS view are the three candidates; sd-trace-io=1 is the next instrument.

### 证据 {#display-evidence}

- `source`: [Round 2: the lock screen renders \(54 accepted swaps, 54 GOP blits, 22 clients\) through the two-plane b3a8 surface the fix accepts, and the two defects that remain \(banding inside the large glyphs, vsync sent=0 arms=0\)](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round2-result.md)
- `source`: [Both display switches off, with the reason the archive is what gates them](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/configs/opi5plus_defconfig)
- `source`: [Three compositor swaps copied \(14745600 B, status 0\) and latched by VOP2 at 2560x1440; the picture then stops on the original family's missing default surface](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m5/M5-15-native-resolution-compositor-frames.md)
- `source`: [The default surface lives at original field +5656 and the family's creator \(slot 299\) is gated by an unset byte at +6016; the adapter sets the byte, retains the created surface and publishes it at +5656](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m5/M5-16-default-surface-lookup.md)
- `source`: [The surface the family needs must carry a display memory region from a /vram node this port does not publish; four runs that produced a region-less surface reset at 0xfffffff00578d110, so both adapter paths now refuse to publish one](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m5/M5-17-display-memory-region-required.md)
- `source`: [The archive publishes /vram \(IOService, 256 MiB at 0x1\_0000\_0000\) and fills the region table directly through the service's own installer; fromPath\("/vram"\) answers 0 in both planes for all three placements, so the table fill replaces the path lookup](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m5/M5-18-vram-region-campaign.md)
- `source`: [The scanout follows this port's window: the hand-painted green reached the panel and the third compositor swap put the boot picture back, so the frames reach the panel and their content is the boot screen](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-06-window-follows-green-then-snapshot.md)
- `source`: [The region table fills exactly as IOSurfaceRoot::start\(\) would and the count reads 1, but the render server then creates no surface at all \(J surface cache n=0\) and submits no frame; the fill is now off by default](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-07-region-table-stops-surfaces.md)
- `source`: [The thread sampler names what the UI is blocked on: SpringBoard's main thread is in a synchronous XPC from -\[SBLockdownManager lockdownState\] to -\[MadGate getActivationState:\], waiting on a mobileactivationd that traps 17 times in 1470 s, with two more threads waiting on biomed and the TCC permission service](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-08-springboard-waits-on-mobileactivation.md)
- `source`: [The crash trace names the signal deaths: mobileactivationd's SIGTRAP is the brk \#1 ending \_main.cold.5 \(its main\(\) failure path\) \(its main\(\) failure path\); fitcored traps in SeymourServices Sandbox.bootstrap and liveactivitiesd in SessionSyncEngine \(Swift assertions\), while PerfPowerService, assistantd, dmd and ScreenTimeAgent abort out of a storage path \(startStorage -&gt; \_err -&gt; abort\); mobileactivationd's own site is still unresolved](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-09-crash-sites.md)
- `source`: [Refusing the daemon's exec does not unblock SpringBoard \(launchd keeps the request\); the payload stand-in does reach /usr/libexec through patch 0007 \(2960496 -&gt; 70176 bytes\) but AMFI kills it for launch constraints 56 times, and the base series' sheng-no-lc=1 is the switch that clears that check](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-10-stub-launch-constraints.md)
- `device`: [Round 11 on the board, 2026-11-12: direct scanout verified without the GOP mirror \(opi5-gop-mirror=0\). \`gop 0/158\`, every swap line \`0 copies\`, \`copy fallbacks 0\`, and no \`gop blit\` line anywhere - the 88.6-95.7 ms-a-frame mirror CPU copy no longer runs; the 30 s readback says 'window on a compositor surface' in every sample from the first swap at t+665, so the window never returns to the boot buffer \(which the mirror=1 era's readbacks touched\). Latch mean 13,965 us / longest 17,108 us / 0 over 50 ms; swap ok 158, rej 0, retired 158/158; unlock animation about 50 fps \(busiest second 61, mean gap 19,999 us\). The banding closes as a phenomenon - avoided by direct scanout, its producers being CPU writes into the buffer the VOP scans, the early console's own buffer being the Esmart2 scanout buffer at 0xE6740000 \(:1936\); the mapping-attribute audit \(evidence/round11-result.md\) eliminated the write-combining and dirty-cache candidates for kernel writers, leaving the scanout racing unsynchronized CPU writes as the remaining conjecture - and the white blocks split off as a separate defect \(WidgetRenderer empty surface\). Command line 985 B / 53 arguments; kernel 6a3a3a9df6be6967bfef5a471faba49b2152cfd94e0a1edd65db16e84c850c63 \(51,699,712 B\); payload 4104427298fa01ba01a77764e55f1db6c22565c433559f802cd9e35c221b5cf8 \(96 MiB\); the beat line now carries vinact/vact/vext/vpur/vcact/vcmode/lsr, with vcmode 8 / vcact 0 the before baseline for a future vm\_compressor=2 comparison boot. Log: logs/boot-round11.log in the project working tree, not committed; the lines these verdicts rest on are excerpted verbatim \(with the log's sha256\) in evidence/round11-result.md.](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round11-result.md)
  Command: <code>cmd.exe /c py -3 tools\boot-uefi.py --port COM3 --baud 1500000 --log logs\boot-round11.log --tail-secs 2700 --local-payload artifacts\m5\payload-round11.img</code>. Revision: `85434d9650177b65e4ed7d97a2fa47c8d3deff47`.
- `device`: [Round 12 on the board, 2026-11-12: the mali user-message relay is signed with the owning process \(\`mali: user: %s\[%d\]: %s\`, package/Mali/Mali.cpp in the nested repository package/Mali\) and the sampler retargeted - bt3=WidgetRenderer\_D, bt5/bt6 dropped, command line 939 B / 51 arguments \(FAT read-back + the launchd echo :2364, double-verified\). Every one of the 3,756 relay lines carries a pid: backboardd\[57\] 3,643, SpringBoard\[27\] 96, CollectionsPoste\[528\] 16, WidgetRenderer\_D\[491\] 1 \(only its bundle-loaded line, :8607\); the 75 degrade/VK\_ERROR\_INITIALIZATION\_FAILED lines are 100% backboardd\[57\]; the round-2-era A8Unorm 332x200/rows-352 signature printed zero times, so the white-block hypothesis is revised \(conjecture\) to a WidgetRenderer surface-content problem - a surface created but never rendered into, composited as the white fallback; next step surface-commit/content observability on the WidgetRenderer\_D side, pending the user's decision. The validateSwap rejection print \(surface geometry, request size, client pid, once per minute\) is in the payload and stayed untriggered \(rej 0 throughout\). lsr: the round-11 '-' marker has no triggering condition on this boot \(reads dense from the first beat\), the fixed 0 semantics leaves no ambiguity \(first beat lsr 0, final beats 2/7/12/17/22\). Parity vs round 11: 0 copies on every swap, gop 0/104, copy fallbacks 0, latch mean 10,654 us / longest 16,976 / 0 over 50 ms, back to boot 1, injector fails 0, procs peak 224, no real panic; swap ok 104 vs round 11's 158 recorded as-is. Kernel 5f101d81d1581567c015a4af81e9119b28d059e948dc88d433b6506cb7007354 \(51,699,712 B, one-pass build\); payload 6eeb9888090e9b51bcec4e1862d2a1fbcee4df4aa4da713c571ecd024a59cdff \(96 MiB\). The user was not at the panel: the three round-11 human-eye observations \(white blocks still there / no stripes / consistent animation\) are due on the next boot. Log: logs/boot-round12.log in the project working tree, not committed; the lines these verdicts rest on are excerpted verbatim \(with the caliber note\) in evidence/round12-result.md.](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round12-result.md)
  Command: <code>cmd.exe /c py -3 tools\boot-uefi.py --port COM3 --baud 1500000 --log logs\boot-round12.log --tail-secs 2700 --local-payload artifacts\m5\payload-round12.img</code>. Revision: `8ccac997dff0bd0cf82139c8ad126bc65a3614c2`.
- `device`: [Round 13 on the board, 2026-11-12: the surface census took its first archive - all 12 lines logged \(3 registered + 9 surf\), no ledger-full and no unmappable line. Three surfaces, all 2560x1440 fmt 0x42475241 \('ARGB' byte order\) stride 10240: 0x19a631000 pid 57 \(backboardd\) - three lock-screen samples near-uniform n=2 \(0xff000000\*24 + 0xffffffff\*1, ages 0/57/734 s, :4126/:4473/:9050\) then mixed n=14 on the desktop \(:9569\); 0x1ab873000 pid 57 - the same shape \(its white point 0xfffcfcfc at age 676, :9049\) then mixed n=14 \(:9568\); 0x1bfa4e000 pid 73 \(PerfPowerService\) - mixed n=16 from its first sample \(:9291\). No uniform line exists anywhere in the capture \(0 occurrences\), so no surface the compositor scans is a plain white layer: the white the panel shows is INSIDE the composited frame \(high-confidence conjecture: a widget-placeholder region whose content is blank/white, composited by backboardd as-is; 1 white grid point in 25 covers about 1/25 of the panel, \~512x288, the white block's area fraction\). The user was at the panel: the white blocks are still there \(confirmed\) and this round's new observation is that the App Store icon renders ON TOP of the white block \(confirmed\) - the block sits below the icon layer. Parity vs rounds 11/12: swap ok 175, rej 0 \(r11 158, r12 104, recorded as-is\), 0 copies on every swap, gop 0/175, copy fallbacks 0, latch mean 11,829 us / longest 17,058 / 0 over 50 ms, back to boot 0, injector fails 0 \(485 gestures / 11,155 reports at t+2704\), procs 228, no real panic; surfaces mapped 3 matches the census's 3 registered. lsr: 538 beats, first 0, final 15, no '-' \(the marker unexercised again\). Command line 961 B / 52 arguments \(FAT read-back + the launchd echo :2362, double-verified\); kernel 8ee03b7e1611dc8ec7cce6d6b3d25d15b98a0aa5675d387f477fa0d0a43d9515 \(51,716,096 B, +16,384 vs round 12, one-pass build\); payload d92daecdb4d3984308a2a4eec90457e44d1d7f4b545035f5e26f49810454d163 \(96 MiB\); first non-zero swap t+775 s \(round 12 t+750, same phase\); the capture ran its full 2,700 s and the board stayed in XNU - no 0x1d sent \(reset quota 1/2 used by the push itself; after the capture the board's state is not verifiable from this side, XNU has no SSH\). Log: logs/boot-round13.log in the project working tree, not committed; the lines these verdicts rest on are excerpted verbatim \(with the caliber note - this page's line numbers are the CR-inclusive Select-String count, an LF-only count drifts behind\) in evidence/round13-result.md.](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round13-result.md)
  Command: <code>cmd.exe /c py -3 tools\boot-uefi.py --port COM3 --baud 1500000 --log logs\boot-round13.log --tail-secs 2700 --local-payload artifacts\m5\payload-round13.img</code>. Revision: `488e13b88f66ac7af10e935132447dc1806bba6d`.
- `device`: [Round 15 on the board, 2026-11-13: the upstream fence fix \`mali-sched-wait=2\` verified on this board's interaction storm \(kernel unchanged at 8463916c3426b570af4edfaa17105d1e06fb79ce001b998c045095c6dce048ea, 51,736,576 B; payload a9c363c613f56c26df68b146087785fab66548ce9cd1ddd7543e06c8959ce0bc, 96 MiB; command line 990 B / 54 arguments = round 14's 972/53 + \`mali-sched-wait=2\`, FAT read-back + the launchd echo :2447, double-verified\). All 66 fence lines of the capture read \`0 of N swaps arrived with GPU work not done; 0 flips waited \(mean 0 us, longest 0 us, 0 gave up\)\` - zero non-zero lines, first fence line already \`0 of 3 swaps\` at t+730 where round 13's same-phase line read \`1 of 2\` and degraded to its frozen 170/171 with 1 gave up - against round 14's terminal \`2503 of 2551 swaps arrived, 1805 flips waited \(mean 11,879 us, longest 250,346 us, 2 gave up\)\`. The interaction storm ran 6 -&gt; 38 -&gt; 119 -&gt; 241 -&gt; 394 swaps \(t+1650-1690, busiest second 60, mean handover gap \~29 ms\) with every one retired, 0 copies, gop 0/394, timeouts 0, prepare-fail 0, latch mean 10,136 us / longest 17,050 us / 0 over 50 ms. The user confirmed the white blocks are still on the panel and the screen froze at the App-Store hover with the swap counter frozen at 394 from t+1690 and no fence backlog, so the freeze is a second wedge mechanism independent of the fence gave-up path \(round 14's mach\_msg2 thread PCs 0x1daf40b58 / 0x1daf46bdc stand\); CollectionsPoste's SIGKILL loop ran thinner \(5 exits, t+1590-1680, \~18 s spacing vs round 13's 12 s, two at new own-text sites 0x1b6fe4844 / 0x1b68af448 esr 0x82000007\) and silent after t+1680 only because the wedge stopped the render side. The 5x5 census grid cannot sample the white block's region \(mixed n=16-21 coexists with the blocks; fff2f2f7 0 occurrences says nothing about the block's interior\), so the white-block verdict needs region-level sampling at the user's coordinates next round. Parity through the wedge: the kernel kept beating and feeding the watchdog \(beat 2205: requests 270,542, failures 0, procs 224, stage 32, vfree 1,901 - the designed floor, not exhaustion\), the USB poll loop stayed clean \(all 221 poll lines errors=0, mouse\_seq 10,524, hid\_total 10,530\), no real panic; the exit-78 storm is unchanged \(191 lines, the known cryptex layer\). The capture ran detached for its full 2,700 s and the board was left on XNU overnight by the user's instruction - no 0x1d sent, the reset quota unused this round. Log: logs/boot-round15.log in the project working tree, not committed; the lines these verdicts rest on are excerpted verbatim \(with the log's sha256 caliber note\) in evidence/round15-result.md.](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round15-result.md)
  Command: <code>cmd.exe /c py -3 tools\boot-uefi.py --port COM3 --baud 1500000 --log logs\boot-round15.log --tail-secs 2700 --local-payload artifacts\m5\payload-round15.img</code>. Revision: `3e735c5f7ed487a0bc7855974859608b5692fac9`.

## 输入 {#input}

`device-verified`

### 硬件与依赖 {#input-inputs}

- No touch panel and no input controller on the board's own wiring: no ads7846, no focaltech or novatek node, no DSI connector.
- USB: the SoC's xHCI/DWC3 controllers and the board's USB ports; USB keyboards, mice and standard HID touch screens are the intended input devices \(plan.md §3.2 lists a USB HID touch screen as a P2 purchase\).
- A serial or scripted injection channel, which needs no hardware and is the first step in plan.md M6.

### 配置 {#input-configuration}

- The HID device is configured outside board.toml: configs/opi5plus\_display\_defconfig force-loads build/opi5-hid/libOpi5plusHid.a \(package/Opi5plusHid/NativeHidInput.cpp plus package/Opi5plusHidProbe.cpp\), and the payload script passes the arguments it reads - opi5-hid=1 loads the original IOHIDFamily, opi5-hid-input=1\|2 selects device only or device plus injector, sheng-touch-hid adds the digitizer collection, offline-hid-auto-home=&lt;seconds&gt; the unattended Home presses. board.toml's kernel\_args lists none of them.
- The EVB10's panel half \(evb10-touch\*, evb10-touch-xmax/ymax, evb10-vop\*\) has no counterpart here - no DSI panel, no touch controller and no VOP2 scan-out for it - so none of it is enabled. The EVB10's HID half is the half that applies, and package/Opi5plusHid is its port.

### 操作步骤 {#input-procedure}

- M6 step 1: a scripted injection channel \(the counterpart of the EVB10's evb10-touch-demo\) to drive the UI and measure frame rate without hardware; opi5-hid-input=2 selects it in the round-3 payload.
- M6 step 2: USB input over the SoC's DWC3 xHCI controllers. The host stack is not written here - 21H461 already carries IOUSBHostFamily, AppleUSBXHCI and IOUSBHostHIDDevice - so the step is getting those kexts into the prelink in front of this SoC's controllers rather than writing a HID driver; the limits size that work.

### 开发经验 {#input-findings}

- USB S1/S2 landed at source level \(2026-11-13\), not device-verified. S1: package/Opi5plusUsb/NativeUsb.cpp \(new; the board copy of UniXNU-orangepi5's package/Opi5Usb at pin 729ba25f, polled OHCI 0xfc840000/0xfc8c0000 + the boot-protocol HID mailbox native\_usb\_\*\) with scripts/build-opi5plus-usb.py and the weak opi5\_usb\_start\(\) call in package/LegacyDisplayProbe.cpp. S2 \(this change\): the upstream Evb10Hid consumer is merged into package/Opi5plusHid/NativeHidInput.cpp \(weak native\_usb\_\* externs, mouseDescriptor report 4, usbHidFlush\(\)/mouseFlush\(\) driven by the device's IOTimerEventSource tick, the mouseOnly device form native\_hid\_mouse\_allocate\(\)\) and package/Opi5plusHidProbe.cpp \(native\_hid\_mouse\_allocate + addKernelPointerPersonality: an IOHIDEventDriver personality with Transport "USB", DeviceUsagePairs \(1,1\)/\(1,2\) and IOProbeScore 0x500 registered through IOCatalogue::addDrivers, beating the original image's DriverKit AppleUserHIDEventDriver 0x4b1 whose dext process driverkitd never starts\). The consumption is gated on the weak symbol addresses \(native\_usb\_kbd\_seq / native\_usb\_mouse\_seq\) plus sequence-number changes, so it is dormant while the USB driver is not linked and while no IOHIDEventDriver has attached; the synthetic injector \(opi5-hid-input&gt;=2\) is unchanged and coexists with the real input as upstream's does.
- Measured on the board 2026-11-12 \(round 3, log \`logs/boot-round3.log\` in the project working tree, not committed; evidence/round3-result.md\): the synthetic injector's reports are accepted and they reach the userland. The injector armed with the digitizer collection \('inject: armed, mode 2, digitizer 1, 21 samples x 20 ms', line 1743\), the digitizer properties were published on the event service itself \('digitizer properties published on the event service 0xfffffff361568a40', line 1869 - the line round 2 never printed\), the injector saw the driver appear on it \(line 1870\) and IOHIDEventDriver had already opened the device \(line 1756\). 210 gestures produced 4,830 reports \(exactly 23 per gesture: two for the Home press/release plus 21 for the swipe\), fails 0 and last result 0x0 in every one of the 39 heartbeats from t+34 s to t+1171 s, open 1 throughout, and none of the three failure lines \('waiting: no event driver', 'waiting: not open', 'giving up on the open gate'\) appears anywhere in the capture.
- The reports move the UI: 16 of the round's 20 \`gop blit\` frames are copied in the 40 s after the lock screen first appears \(4 frames held from t+900 to t+1560, then 5 at t+1575, 7 at t+1580, 11 at t+1595, 13 at t+1600, 16 at t+1605, 20 at t+1615, static to t+1800\), and the operator saw the panel go Apple logo \(about 00:05\) -&gt; lock screen \(about 00:20\) -&gt; home screen with nothing plugged in. Round 2, with no injector, held 4 frames at t+1500, crept to 54 by t+3575 and stayed on the lock screen for all 63 minutes. The only command-line difference between the two runs is opi5-hid-input=1 -&gt; =2, so the unlock is attributable to the injection and not to a display change.
- Negative results of the same run: no 'ignoring digitizer event ... from unsupported service' and no 'unsupported service' anywhere, so the reports were not accepted by the kernel and then dropped by backboardd; \`vsync sent\` is still 0 in every line, so the unlock happens without a vsync ever being armed; and a wireless mouse hot-plugged during the run still changed nothing, which is the expected result while the kernel has no USB host stack.
- Measured on the board 2026-11-11 \(round 2\): no USB device ever attaches \(a wireless mouse hot-plugged during the run changed nothing\) and no HID report reaches the userland, so the UI is visible and cannot be driven. Two readings of that run are retired as evidence and must not be used as gates again: the three 'XhcDriverBindingStart: XHCI started for controller @ ...' lines are UEFI output from the firmware's own XhciDxe.efi, printed before 'DARWINBOOT: hand-off' \(evidence/round2-result.md\), so they say the firmware has USB and nothing about XNU's kernel stack; and 'IOHIDSystem absent' - repeated in all 120 registry reports, one every 30 s from t+30 to t+3600 - asked for a class this kernel does not have. Both questions round 2 left open are now settled, and both are answered yes: IOHIDSystem is not a service this userland starts because the class does not exist anywhere in 21H461 \(evidence/m5/M5-08\), and the EVB10 touch code is the HID path this port has - its device is the one HID device in the build, and the same log shows 'NativeHidInput:0x... open by IOHIDEventDriver:0x...', so the original event driver does open it.
- The absence is total, measured on the 21H461 binary in round 3: the kernelcache's 40 IOHID\* class names do not include IOHIDSystem, the 'site.' metaclass strings do not include site.IOHIDSystem, no C++ mangled name contains 11IOHIDSystem, and none of the 237 prelinked kexts has a personality with IOClass IOHIDSystem \(com.apple.iokit.IOHIDFamily itself has seven: IOHIDResource, IOHIDEventServiceUserClient, IOHIDLibUserClient, R1 Merge, HID Game Controller Pointing Driver, ShuttleExpress and StarkPorscheWheel\). The image carries the string exactly once, in \_\_TEXT.\_\_os\_log at file offset 0xabfeac, as the macOS stackshot log 'IOHIDSystem posted stackshot event 0x%08x'.
- The event path that does exist, and the metric to use from now on: backboardd goes through the user-space IOHIDEventSystem/IOHIDEventSystemClient in BackBoardHIDEventFoundation, enumerates the kernel objects whose IOClass is IOHIDEventService, and IOServiceOpen creates IOHIDEventServiceUserClient or IOHIDEventServiceFastPathUserClient; nothing in that path goes through IOHIDSystem. backboardd's own 746 imports carry neither \_IOHIDEventSystemClientCreate nor the strings IOHIDSystem, IOHIDResource or IOHIDDevice. Count matched IOHIDEventService instances, not a macOS class name.
- Round 2's 'input completely dead' was a command-line result, not a broken link. NativeHidInput sets touchEnabled only for sheng-touch-hid=1, and the round-2 line did not carry it, so the published report descriptor holds a keyboard collection and no digitizer collection: report ID 3 does not exist. native\_touch\_set\_sink\(\) is an empty function on this board \(package/Opi5plusHidProbe.cpp:43\), so touchSend\(\) is dead code, and the only report that fires on its own - the Home report - is refused by native\_hid\_input\_requested\(\) \(package/Opi5plusHidProbe.cpp:48-63\) unless offline-hid-auto-home=&lt;seconds&gt; is on the command line, which round 2 also lacked. No report could ever have arrived, by design; the device was healthy \(the same boot runs 'init 1 attach 1 start 1' and then IOHIDEventDriver opens it\). Round 3's fix reuses the opi5-hid-input value instead of adding an argument name: 1 is round 2's behaviour \(device only\), &gt;=2 builds the device, forces the digitizer collection on so report ID 3 exists, and starts the synthetic report injector, and a new name was not affordable because the line has 7 bytes left of its 1000.
- Input is the area where copying the EVB10 would be most tempting and most wrong: the touch half \(Evb10Touch, its DSI panel and the evb10-touch-xmax/ymax coordinate arguments\) is a board-specific I2C controller that has no counterpart here. The HID half is different and was already ported as package/Opi5plusHid - it is the device round 2 saw start.
- A USB HID touch screen is the cheapest way to get real touch events, because it speaks the standard HID report descriptor that IOHIDFamily already understands - the work then sits in the USB host path, not in a device-specific driver.
- The GOP frame buffer gives the input work a fixed, known coordinate space \(the firmware's resolution\) instead of a panel's native one, which removes the scaling problem the EVB10 solved with evb10-touch-xmax/ymax.
- USB is a prelink question, not a driver one: the 21H461 image carries the whole host stack \(IOUSBHostFamily, AppleUSBXHCI, AppleUSBOHCI, AppleUSBEHCI, AppleUSBHub, AppleUSBHostCompositeDevice and IOUSBHostHIDDevice with its 'Generic Keyboard' personality on provider IOUSBHostInterface\), and IOHIDFamily/IOHIDEventDriver are already in this port's prelink. The macOS names are all absent - AppleUSBHostFamily, AppleUSBXHCIPCI, AppleUSBTCKeyboard, IOUSBHIDDriver, AppleUSBHIDDriver - so a PCIe-matched route has no object. The RK3588's USB is SoC MMIO straight to three DWC3 xHCI controllers at 0xFC000000/0xFC400000/0xFCD00000 \(two ports each\) and two EHCI controllers \(one port each\), none of it on PCIe. The kernel side is not a symbol gap either: all-kpi.exp's 5,807 entries contain no USB symbol \(the kexts provide those\) and IOCreateReceivePort does not exist in XNU 10063.141.1 at all, so no stub for it. The real gap is 17 kexts that would have to enter the prelink \(dependency closure 29, of which the current 31 roots cover 12\); only com.apple.driver.watchdog and com.apple.iokit.IOACPIFamily are declared but have no binary in the image.
- Round 4 closed bluetoothd at the exec gate with zero code: opi5plus-block-exec=bluetoothd \(patch 0006, the same patch the mobileactivationd work uses\) makes the kernel refuse the daemon's exec \('opi5plus: exec of /usr/sbin/bluetoothd blocked', logs/boot-round4.log:2439\) and the 'exit bluetoothd\[' corpse lines fell from 268 in round 3 to 0 in round 4 - the daemon never starts at all, so its 10 s restart loop is gone rather than silenced. The board still reached the desktop by itself that round, so the unlock path never needed bluetoothd.
- Round 6's serial=1 \(INPUT bit clear\) closed the console's receive path for input purposes and gave its FIFO to NativeSd's reset hook \(the Ctrl-\] board reset, tools/wsl/serial-reset.py, verified on the board at about 19 s back to Linux; evidence/round4-6-result.md S4\). Serial input is therefore not a channel on this board until the hook and a future serial reader agree on arbitration.
- Round 14 \(2026-11-13\) made the S1/S2 source device-verified on the board in two tiers \(evidence/round14-result.md; log logs/boot-round14-usb5.log in the project working tree, not committed; kernel 8463916c3426b570af4edfaa17105d1e06fb79ce001b998c045095c6dce048ea, payloads fdd3eabb.../a77a50f7..., command line 972 B / 53 tokens = round 13's 961/52 + opi5-usb=5\). Real input works on the board: tier 3 \(opi5-usb=3, logs/boot-round14-usb3.log\) verified enumeration alone - the Razer Viper V2 Pro receiver vid 0x1532 pid 0xa6 enumerates on ohci1 port 0 \(boot mouse iface0 ep 1 + boot keyboard iface1 ep 2 + the vendor iface2; mouse report protocol id -1, 8 bytes, buttons@0/3 x@32/16 y@48/16 wheel@24/8; VBUS\_EN GPIO3\_B7 high; dma pools ohci0 0x62000000 / ohci1 0x62010000 bounce non-cacheable; no hub-refusal line - the S0 topology closure on Linux confirmed both USB 2.0 Type-A ports sit on the OHCI chains fc840000/fc8c0000 with no hub between, and the GL3523 hub's real VID is 05e3, correcting an earlier 05a3 typo, on the xHCI chain tier 5 never starts\); tier 5 \(opi5-usb=5\) verified the mailbox end to end - 'HID polling started \(keyboard 1, mouse 1\)' at boot, errors=0 in all 193 poll lines, 4 operator interaction sessions produced 24 non-zero windows \(first 1,998 reports, largest 3,701; wheel 0-&gt;4, kbd\_seq 2-&gt;8\), terminal counters hid\_total=32161 kbd\_seq=8 mouse\_seq=32153 wheel=4 with hid\_total = kbd\_seq + mouse\_seq exactly, and the consumer's final 6154 reports handed to handleReport with last result 0x0, motion 6067 - while the synthetic injector coexisted unchanged \(gesture 347: 7,981 reports, fails 0\). hid\_total \(32,161\) &gt;&gt; handed \(6,154\) is the designed 8 ms aggregation tick \(NativeHidInput.cpp:529-536\). Hot-plug was not measured this round. Display parity at the final beats: swap ok 2596 rej 0, 0 copies, gop 0/2596, latch mean 11,600 us / longest 17,096 / 0 over 50 ms, procs 224, panic 0; the fence line first recorded gave-ups \(2 of 2,551 swaps gave up, longest wait 250,346 us\) under interactive load. Interaction also exposed a new application-launch problem \(exit xpcproxy ... rv 0x4e00 code 78 storm, 163 lines; a UI/render-thread wedge with backboardd/WidgetRenderer\_D threads parked at 0x1daf40b58/0x1daf46bdc while the compositor froze at swap 2596\) - recorded in the gpu/display context and evidence/round14-result.md S4, not an input-path defect: the input chain stayed healthy through the freeze.
- Round 16 \(2026-11-13, unattended forensics run; evidence/round16-result.md; log logs/boot-round16.log in the project working tree, not committed; kernel b81136989882f55992978435c3696a4ca349e0d605f407b51c5c87897e7e8c4b 51,736,576 B, payload 12badb7934e57033b5fac23d0aad2aebf98bce11cb67bea3a7cf05d475f2a533 96 MiB, command line 52 tokens / 940 B: sd-exec=1 added, census/hid-input/bt4 dropped for headroom, both new in board.toml\) settled the exit-78 storm the round-14 interaction exposed, and the reading is corrected: the storm is the bluetoothd block-exec retry echo, not an application-spawn failure. Evidence, counted at event granularity from the capture: 93 \`exit xpcproxy\[...\] rv 0x4e00 code 78\` events and 93 \`exec of /usr/sbin/bluetoothd blocked\` events form a strict B-X-B-X alternation \(refusal first, corpse second\), 0 orphans, pids 81-&gt;373 monotonically, \~1 per 10 s from t+\~315 \(the desktop daemon spawn wave: procs 2 -&gt; 108 between beats t+310 and t+320\) to t+1240; a later re-attach \(logs/boot-round16-cap2.log, beats t+1305-1330\) continues the same pairing 3:3, pids 401-&gt;412. Mechanism: launchd/xpcproxy spawn through posix\_spawn\(2\), not execve\(2\) - patch 0006's comment recorded that long ago - so the round-18 sd-exec execve hook correctly saw only three exec lines \(launchd x2, apfs\_boot\_util, :1992/:1995/:2240\), the new xpcproxy watch and its nr-59 ENOENT exception stayed unexercised \(no \`sysnum xpcproxy\[..\] nr 59\` line exists anywhere\), and the 0006 gate refuses bluetoothd at the spawn entry: refusal and EX\_CONFIG corpse are one event seen twice. The exec-ENOENT reading of the storm is falsified for the observed data, and the exit-78 layer is removed from the application-launch problem list - the storm is the designed self-noise of the round-4 block-exec trade \(the crash loop became a refusal loop; the corpse line reappears as xpcproxy's EX\_CONFIG\) and is interaction-independent \(round 15 measured it unchanged through the user's storm; round 16 with nobody at the panel\). Kept findings from the same boot: the round-1-era sysnum churn continues, now with named Data-volume paths \(keybagd\[45\] nr 475 errno 17 path /var/logs :2514; nsurlsessiond\[244\] nr 475/136 errno 17 on its Library and tmp dirs, nr 10 errno 1 EPERM :4656-:4661 - a small independent permission-class item\); a new thread flood - \`process contextstored\[56\] crossed thread count high watermark \(32\), EXC\_RESOURCE suppressed\` \(:5531\), the same line also for PerfPowerService\[73\] \(:4494\); fence 0% held on an idle desktop \(all 24 beat fence lines 0 waited, 0 gave up - sched-wait=2 verified again\); and the idle-boot shape itself: the USB receiver enumerated on ohci0 and configured at boot but untouched \(124 poll lines, reports=0, hid\_total=0\), the lock screen never passed without the injector, procs steady at 161, no real panic, capture ended naturally at beat t+1240. Not reproduced in this window: round 14's named launchd &lt;Error&gt; line and webbookmarksd \(0 occurrences\) - that lead stays separate. Bluetoothd-noise disposal is a user decision recorded, not changed, this round.
- Round 17 \(2026-11-13, unattended board test merged with the R19 static analysis and the R20 local symbolization; evidence/round17-result.md; log logs/boot-round17.log in the project working tree, not committed; kernel cf419cb101a2840b66f42f70de3bdc3c9b1657f5c57aa15d994a934d1e707ff5 51,752,960 B, payload 4111da9ead9e38388a47c5f200ea8ff15b041c987ced46563ebab69508fe6826 96 MiB, command line 52 tokens / 988 B\) put the spawn path on the UART and turned the freeze into a named chain. The spawn ledger \(patch 0006's posix\_spawn trace, opi5plus-trace-spawn=1\): 723 printed entries = 512 ordinary \(the exact soft cap\) + 211 refused, every refusal bluetoothd on one line \(\`spawn pid=N ret=1 path=/usr/sbin/bluetoothd \(block-exec\)\`\); one tally line \(\`capped at 512, 256 more suppressed\`\) makes 768 ordinary spawn events; 136 unique ordinary paths; the exit ring holds 443 lines over 36 names - xpcproxy code-78 x211 \(1:1 with the refusals, the round-16 verdict holds a third time\) and a NEW fairplayd.A2 spawn-&gt;exit rv-0 age-3 loop x190. The app-launch tap \(NativeHidInput injectTapTick: after the first completed gesture, one tap at panel \(1591,439\) every 30 s\) ran its 90 taps to t+2683 and produced ZERO AppStore spawns, and the closure failed at the injector's own gate: the kernel-side IOHIDEventDriver took the open gate at t+0, the unlock gesture ran out at \~t+3 against nothing that draws, and backboardd spawned between beats t+595 and t+600 \(\~9.9 min later, :2615/:2794/:2858\), so every tap fell on the lock screen; the fix \(hang the gesture after backboardd, name it instead of 'any driver'\) is recorded for the next round. The freeze it reproduces is now read frame by frame: swap 0 -&gt; 2 \(by t+1535\) -&gt; 3 \(by t+1900\), then frozen &gt;=800 s through t+2700 with the taps invisible to the compositor. The t+2700 sampler block \(slide 0x1594c000 on all 204 headers; WidgetRenderer\_D and CollectionsPoste never spawned, their slots silent\) symbolized through dsc.py: SpringBoard main thread tid 0x12a st 0x9 = TH\_WAIT\|TH\_UNINT inside the CoreUI BOM read of a mmap'd .car asset \(14 frames: \_UIAssetManager imageNamed -&gt; CUICatalog namedVectorGlyph -&gt; CUIStructuredThemeStore -&gt; \_BOMTreeGetValueSize -&gt; \_BOMStreamReadUInt16+0xb0\), SpringBoard tid 0x19e7 \(the IconFoundation icon-bitmap decode\) parked on the SAME event 0xfffffff61a66f698, backboardd and runningboardd every thread healthy - the only unhealthy threads are SpringBoard's, and two independent paths share one uninterruptible event. Reading \[conjecture, high-confidence\]: the page-in of the same mapped asset file, riding this port's storage path. The R20 local symbolization of the older rounds completes the picture: r14 SpringBoard 0x109b = DoNotDisturb queryState sync XPC, 0x1132 = KeyboardArbiter dispatch\_sync; CollectionsPoste dies inside \_\_ulock\_wait/\_\_dlock\_wait \(the wedge layer itself\); WidgetRenderer\_D = UIKitCore \_loadInitializationContext dispatch\_once / UIKitServices applicationInitializationContext sync XPC; the r15 'wild jump' PCs are real call edges \(MediaToolbox FigPictureTileCursorServiceGetClassID+0, VideoToolbox VTTileDecompressionSessionCreate+0; L1 fetch translation fault read as on-demand paging miss + kill-moment artifact\); r14's backboardd 'wedge' tid corrects to QuartzCore IOMFBServer thread\_body+0x1ac - a runloop idling normally. R19 settles the app fate: the apps the user opened in r14 \(AppStore\[540\]/Preferences\[530\]/MobileSlideShow\[544\]\) spawned successfully, stayed alive with zero Metal and zero IOMFB clients and never exited, r15's taps produced no app process at all, sig 5/6 zero cases, and CollectionsPoste's SIGKILL loop lands inside the wedge layer \(the dying threads stop at the same mach\_msg2/ulock\_wait PCs\) - so the 'app opens and instantly quits' was never the app dying; it is the composition layer freezing while the app waits behind the same parse. Unified wedge narrative \[conjecture -&gt; high-confidence\]: SpringBoard parses icon assets -&gt; CoreUI .car mmap page fault -&gt; page-in rides the storage path -&gt; uninterruptible hang; r14 storm, r15 hover and r17 taps all align on it. Next steps recorded: kernel-side stack capture at the ev channel to name the page-in site; the disabled.plist evaluation \(conditionally feasible: label com.apple.bluetoothd, mechanism locked to our pinned launchd, timing ok, minimal form = seed dir + disabled.migrated + disabled.plist, block-exec then -31 B\) implemented only on the user's decision; the gesture-timing fix.
- Round 18 \(2026-11-13, unattended board test; evidence/round18-result.md; log logs/boot-round18.log in the project working tree, not committed; kernel f9e14341de8eb46d3026f805fdb320847e95841d963c2a88fef927205f65373a 51,752,960 B, payload 3940e422faaf8c4b283e31a8e39269f37a269565b009a92a9c8707a7d22f593b 96 MiB, command line 51 tokens / 957 B - block-exec left the line, -31 B exact\) named the wedge's lock and its holders, and upgraded the conclusion. The new bh==1 reverse lookup \(patch 0004: wait\_event = LCK\_MTX\_EVENT = the mutex's state word, lck\_mtx\_t at wait\_event-8, owner = low 28 bits through ctid\_get\_thread\_unsafe, strictly read-only\) plus the NativeSd lock inventory \(gate 0xfffffff5f21f6070 / SystemOS 0xfffffff5f21f6f50 / OS 0xfffffff5f21f66c0 / Data 0xfffffff5f21e99f0\) read the whole capture's 25 bh==1 samples: gate x1 \(holder xpcproxy tid 0x146 at t+600\), SystemOS x23, OS and Data zero - every uninterruptible waiter in the boot queues on the SystemOS card-read window, and the lock rotates through 19 distinct user-mode owner processes \(healthd, mediaremoted, biomed, routined, timed, remoted, lsd, mobileassetd, backboardd, audioaccessoryd, studentd, calaccessd, mediaserverd, remindd, financed, identityservices, chronod, searchd\), none holding across a sampling interval - queue saturation, not deadlock. Two nested waits caught in the act \(mediaremoted at t+660, mediaserverd at t+1800: holding SystemOS, uninterruptibly waiting on the gate\). SpringBoard's main thread tid 0x12a appears 8 times - once on the gate, seven times on the SystemOS mutex across the frozen window \(t+2070 to t+2640\) - the round-17 asset-parsing thread is in the SD read queue. The freeze window's read rate reproduces the r17 baseline exactly \(requests +79,580 = 89.4/s, blocks +10,233,600 = 11,498 blocks/s = 5.61 MiB/s, failures 0; terminal values within \~0.1% of r17\) - the wedge is SystemOS cryptex demand-paging BANDWIDTH STARVATION on the SD window lock \[confirmed, upgraded from r17's page-in conjecture\], and the standing CRU clock-tree lever \(2x to \~23 MB/s, evidence/sd-clock-investigation.md\) is the primary fix candidate. The disabled.plist launched: both files written every boot \(error 0\), bluetoothd 0 spawns / 0 refusals, the exit-78 storm collapsed 211 -&gt; 1 \(the single xpcproxy\[354\] corpse at t+\~2332 has no named launchd line in this capture - the WebBookmarks attribution of the round ledger is not reproducible from the log and stays unconfirmed\), block-exec left the command line. The deferred unlock behaved as coded and exposed its own tension: the 600-s fallback fired at t+600 on 'backboardd 1 swap 0' and the gesture ran against an undrawn lock screen, first tap t+606, 70 taps fails 0, zero AppStore spawns - and the new layer is real: the display registry printed 'IOHIDSystem absent' on all 90 registry lines t+30..t+2700, so the synthetic events had no consumer; appstored \(pid 367\) appears only in the final census, its spawn line swallowed by the 512-entry cap \[conjecture: spawned t+2400-2700\]. Recorded fixes: the fallback should also require a swap; the spawn trace needs a per-name reservation for named misses; IOHIDSystem's absence is its own next question. Seed-timing note: with sd-data-persist=1 the first-boot seed is marker-skipped from boot 2 on \('seeded by an earlier boot ... nothing copied' :1970\), which is why the disabled state rides the every-boot path before the MobileGestalt wipe.

### 完成条件 {#input-completion}

- Reached for the scripted-injection half of the condition, measured on the board 2026-11-12 \(round 3, evidence/round3-result.md\): the injected HID reports reach the userland - 4,830 reports, 0 fails, last result 0x0, the event service open 1 for the whole run - and they move the UI reproducibly: the same 5.4 s gesture cycle drove SpringBoard from the lock screen into the home screen, which round 2 did not do in 63 minutes. The pointer-and-keyboard half of the condition is still unmet, because no USB device enumerates.
- Remaining for the condition as written \(\`pointer and keyboard events reach the userland\`\): a USB HID keyboard, mouse or touch screen over the SoC's xHCI controllers, which needs the host stack in the prelink; the injector stands in for it until then.

### 当前范围 {#input-limits}

- The injection is a scripted gesture stream, not a touch panel: one Home press/release plus one vertical swipe down the centre line every 5.4 s from t+20. It proves the HID event path end to end and says nothing about coordinates from a real digitiser, pressure, multi-touch or a second finger.
- \`vsync sent\` is still 0 in every vsync line of round 3, exactly as in round 2: the injected gesture reaches the compositor without any vsync being armed, so this round says nothing about the refresh path and the counter stays an open question.
- A wireless mouse hot-plugged during this run still changed nothing. That is the expected result, not a new symptom: \`configs/\` carries no USB configuration and IOUSBHostFamily / AppleUSBXHCI are not in the prelink, so there is no host stack for the device to attach to. The \`XHCI: Initialize DWC3\` / \`XhcDriverBindingStart\` lines in the same log are the firmware's XhciDxe.efi, printed before \`DARWINBOOT: hand-off\`.
- USB is 6-15 working days \(1.5-3 weeks\) at best, far more than one round: 17 kexts into the prelink with a dependency closure of 29, platform glue for three DWC3 xHCI controllers that are not on PCIe, and two declared dependencies \(com.apple.driver.watchdog, com.apple.iokit.IOACPIFamily\) that the image does not carry. The recommendation is a prelink feasibility decision first, not a scheduled port.

### 下一步 {#input-next_action}

- M6 round 4 candidate 1: keep the injector in the payload as the regression input for every later round - it is the only thing that has ever moved this UI - and make the gesture set reproducible \(a fixed Home press/release plus a swipe the log can name\) before the round that changes the display or the GPU underneath it.
- M6 round 4 candidate 2: decide whether the USB host stack is feasible as a prelink exercise at all \(17 kexts, closure 29, 6-15 working days as the limits record\). This is a feasibility decision, not a port, and it is what stands between scripted injection and a real pointer or touch screen.
- M6 round 4 candidate 3: \`vsync sent=0\`, still unexplained after two rounds, and the horizontal banding inside the large glyphs, which this round did not revisit. Neither is blocking input; both are carried in evidence/round3-result.md.
- Keep counting matched IOHIDEventService / IOHIDEventDriver instances and never ask for IOHIDSystem again: 0 was a correct reading of a class that does not exist, and non-zero counts are what the round-3 probe prints.

### 证据 {#input-evidence}

- `device`: [Round 3's board measurement, 2026-11-12: the injected HID reports are accepted \(649 gestures, 14,927 reports, 0 fails, last result 0x0, event service open 1\) and they drive SpringBoard from the lock screen into the home screen, which round 2 did not do in 63 minutes; 16 of the round's 26 \`gop blit\` frames fall in the 40 s after the lock screen appears. The capture itself is \`logs/boot-round3.log\` in the project working tree, not committed, and the page cites its line numbers. The revision named here is the commit that carries the three source changes this run measured and the evidence pages that describe it: verified on the board in commit add944299c5d4ce98a417aea53b678b6031fb387.](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round3-result.md)
  Command: <code>py -3 tools/boot-uefi.py --port COM3 --baud 1500000 --log logs/boot-round3.log</code>. Revision: `add944299c5d4ce98a417aea53b678b6031fb387`.
- `source`: [Round 2's input measurements, corrected in round 3: 0 USB devices after a hot-plug, no HID report observed, IOHIDSystem absent from every 30 s registry report \(a class that cannot exist\), and the EVB10 touch driver running on a board with no touch controller while IOHIDEventDriver opens its device](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round2-result.md)
- `source`: [The early record that IOHIDSystem is a macOS name: no such class in the kernelcache, no personality creating one, and the iOS event path is IOHIDEventService](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m5/M5-08-iohidsystem-does-not-exist-on-ipados.md)
- `source`: [The superseded 'backboardd waits for IOHIDSystem' gate, kept as the record this area no longer builds on](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m5/M5-06-display-published-iohidsystem-missing.md)
- `source`: [native\_touch\_set\_sink\(\) is empty \(line 43\) and native\_hid\_input\_requested\(\) \(lines 48-63\) refuses the Home report without offline-hid-auto-home, which is why round 2 received nothing](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/package/Opi5plusHidProbe.cpp)
- `source`: [touchEnabled and the digitizer collection exist only for sheng-touch-hid=1 in round 2; opi5-hid-input=1 builds the device, &gt;=2 also forces the digitizer collection on and starts the synthetic report injector](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/package/Opi5plusHid/NativeHidInput.cpp)
- `source`: [The round-3 build identity: kernel 0359b168..., payload 407ac58a..., command line 993 B / 54 arguments including opi5-hid-input=2, and the independent read-back of that line from the payload image](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round3-baseline/README.md)
- `source`: [board.toml's kernel\_args enable no input argument; the payload script supplies the HID arguments, as the configuration entries say](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/board.toml)
- `device`: [Rounds 4 and 6 on the board, 2026-11-12: opi5plus-block-exec=bluetoothd \(patch 0006\) refuses the daemon's exec \('opi5plus: exec of /usr/sbin/bluetoothd blocked', logs/boot-round4.log:2439\) and the 'exit bluetoothd\[' corpse lines fall from 268 in round 3 to 0 - the daemon never starts, with zero driver code, and the board still reaches the desktop by itself. Round 6's serial reset hook \(Ctrl-\] 0x1d over the UART, tools/wsl/serial-reset.py\) ends a round without the power cable: about 19 s back to Linux, verified over SSH \(/proc/uptime 29.7 s, journalctl shows a fresh boot\); serial=1 gives the hook the receive FIFO and closes serial input until a future reader arbitrates with it. Logs: logs/boot-round&\#123;4,6&\#125;.log in the project working tree, not committed.](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round4-6-result.md)
  Command: <code>py -3 tools/boot-uefi.py --port COM3 --baud 1500000 --log logs/boot-round4.log</code>. Revision: `818f9b64bbe0facfe3f6b982d4dccc6a822edd4f`.
- `device`: [Round 14 on the board, 2026-11-13: the S1/S2 polled-OHCI input path verified in two tiers - real keyboard and mouse reach handleReport through the native\_usb\_\* mailbox, the area's core criterion \('real input works on the board'\). Tier 3 \(opi5-usb=3, logs/boot-round14-usb3.log\): enumeration alone - the Razer Viper V2 Pro receiver \(vid 0x1532 pid 0xa6\) on ohci1 port 0, boot mouse iface0 + boot keyboard iface1 + vendor iface2, mouse report protocol id -1, 8 bytes, buttons@0/3 x@32/16 y@48/16 wheel@24/8, VBUS\_EN GPIO3\_B7 high, dma pools 0x62000000/0x62010000 bounce non-cacheable, no hub-refusal line, \~2 s re-enumeration by design \(NativeUsb.cpp:694/:751\), no poll lines \(tier 3 publishes no reports\). Tier 5 \(opi5-usb=5, logs/boot-round14-usb5.log\): 'HID polling started \(keyboard 1, mouse 1\)' at boot, errors=0 in all 193 poll lines, 4 operator interaction sessions -&gt; 24 non-zero windows \(first 1,998, largest 3,701 reports; wheel 0-&gt;4, kbd\_seq 2-&gt;8\), terminal hid\_total=32161 kbd\_seq=8 mouse\_seq=32153 wheel=4 \(hid\_total = kbd\_seq + mouse\_seq exactly\), and the consumer's final 6154 reports handed to handleReport, last result 0x0, with motion 6067, while the synthetic injector coexisted \(7,981 reports, fails 0\); hid\_total &gt;&gt; handed is the designed 8 ms aggregation tick \(NativeHidInput.cpp:529-536\). Display parity at t+1920: swap ok 2596 rej 0, 0 copies, gop 0/2596, latch mean 11,600 us / 0 over 50 ms, procs 224, panic 0. Command line 972 B / 53 tokens \(round 13's 961/52 + opi5-usb=5, FAT read-back + the launchd echo, double-verified\); kernel 8463916c3426b570af4edfaa17105d1e06fb79ce001b998c045095c6dce048ea \(51,736,576 B\); payload a77a50f7b3de39f795d5ea1709f4af5fa40c6e3e0d2b21a77eb48d79bca45c67 \(96 MiB\). Hot-plug not measured; interaction exposed an application-launch problem \(exit 78 storm + UI-thread wedge\) recorded in evidence/round14-result.md S4. Log: logs/boot-round14-usb5.log in the project working tree, not committed; the lines these verdicts rest on are excerpted verbatim \(with the caliber note\) in evidence/round14-result.md. The revision named here is the commit that carries this round's documentation and the findings entry; the measured S1/S2 source is its parent 800f9e5f \(usb: port the upstream polled-OHCI input path\).](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round14-result.md)
  Command: <code>cmd.exe /c py -3 tools\boot-uefi.py --port COM3 --baud 1500000 --log logs\boot-round14-usb5.log --tail-secs 2700 --local-payload artifacts\m5\payload-round14-usb5.img</code>. Revision: `e363c2de9587222192d38cbb9927e4d275da0482`.

## GPU {#gpu}

`implemented`

### 硬件与依赖 {#gpu-inputs}

- Mali-G610 MP4 at gpu@fb000000 \(0xfb000000, 2 MiB, SPIs 92-94\), the same GPU as the EVB10 \(docs/hardware.md: /sys/class/misc/mali0, driven by panfrost under Linux\).
- The Mali CSF firmware mali\_csffw.bin: Arm Valhall, arch 10.8, 274432 bytes. This board's copy comes from the Rockchip BSP image the board itself runs, /lib/firmware/mali\_csffw\_g15p0/mali\_csffw.bin, sha256 ad91511a77fa110af46a2a29cad9e225524d9cfa9fe35bdce96606d354e607de. It is NOT the EVB10's 8e7c821a build: same size and same CSF format, different content, and it reports header 0.2 with the entry list ending at 880 where the EVB10's build reports 0.3 ending at 960.
- package/Mali, the driver submodule shared with the EVB10 \(Ken-u/Mali\), now initialised.
- MaliMetal \(Ken-u/MaliMetal\) for the user-space stack \(PanVK plus metal2vulkan\): cloned, not built or packed yet.

### 配置 {#gpu-configuration}

- package/Mali is initialised and builds: \[kernel\] archives runs build-mali-firmware.py \(package/Mali/tools/gen-fw-inc.py over .cache/firmware/mali\_csffw.bin\) and build-opi5plus-drivers.py Mali \(package/Mali/Mali.cpp -&gt; build/mali/libMali.a\), and configs/opi5plus\_display\_defconfig force-loads that archive next to libLinkStubs/libNativeSd/libRk3588VopDirect/libOpi5plusHid.
- board.toml kernel\_args carry mali=8 \(power, GPU\_ID, firmware, MCU, several groups, the service\). mali-metal waits for MaliMetal and the payload's NativeMaliMetal.addon; the pll/div/ycbcr/aflush/epri tuning arguments stay commented out.
- The five inert stubs that stood in for mali\_start, mali\_fence\_take/done/describe and mali\_clean\_caches are deleted from package/LegacyDisplayProbe.cpp; libMali.a defines all five \(llvm-nm reports them as T\), so the display archive and the VOP direct component link against the driver instead of against no-ops.
- gpu@fb000000 is described in rk3588.dtsi with status disabled and no unixnu,adt-name, because the Mali driver addresses the GPU by its fixed physical base rather than through the device tree. That is a SoC-level fact and is inherited, not restated.

### 操作步骤 {#gpu-procedure}

- M7: add the Mali driver submodule and its firmware include builder, enable the mali\* argument group, then verify in this order: context creation and command submission, readback, a composited frame, and only then the frame rate over a scripted 60 s scroll.

### 开发经验 {#gpu-findings}

- The GPU is the one subsystem where this board matches the EVB10 closely enough that the work was mostly reuse: same Mali-G610 MP4, same firmware architecture, same driver. What had to be done was packaging \(submodule, firmware digest, the archive wiring\), not hardware.
- Refusing to copy the EVB10's firmware digest turned out to be right: this board's copy is a different Arm build \(ad91511a vs 8e7c821a\). An inherited digest would either have failed the extraction or, worse, accepted a file nobody had hashed -- and the difference is real, not cosmetic: this build reports CSF header 0.2 with entries ending at 880.
- Measured on the board 2026-11-09 with mali=8 \(logs/boot-mali-1.log\): power domain 12 comes on, GPU\_ID 0xa8670005 \(arch 10.8.6 product 7\), L2/MCU/MMU described, clock probed at 198 MHz, CPU memory fill 52176 MB/s and copy 22500 MB/s, a 512 MiB pool of 2 MiB granules, the 274432-byte firmware mapped in 7 sections with 36864 bytes of page tables at 0x12de00000, AS0 enabled, the MCU booted and raised its interrupt, CSF interface v1.1.0 with 8 groups, the global interface config and ping acknowledged \(req 0x10e ack 0x10e\) and MaliService registered with a sandbox grant list that already names backboardd, SpringBoard, PosterBoard, WidgetRenderer\_D and the poster extensions.
- The GOP display path changes what the GPU has to do: without a VOP2 scan-out there is no zero-copy flip, so the composition target is the firmware's frame buffer and every frame crosses the bus once more. plan.md's &gt;=30 fps target at 1080p is the thing to measure, not the EVB10's 52 fps to match.
- The CoreAnimation preference that keeps the render server on 8-bit BGRA is written by patch 0003, and the Data seed of 0002 took it away again: the seed copies the OS volume's /private/var over the Data volume with O\_CREAT\|O\_TRUNC, so the stock .GlobalPreferences.plist landed on top of the one just written. Every earlier round logged pref bits 0xf \(deep 0, BGRA surfaces, swaps accepted\); the seed round logged 0xc, deep 1 and 'b3a8' 10-bit biplanar surfaces, which NativeLegacyDisplay::validateSwap\(\) refuses with reason 4. The GPU add-on call now runs below the seed block in kern\_exec.c, so the key is written last before launchd.

### 完成条件 {#gpu-completion}

- Half done. The driver brings the GPU up on this board and registers its service; what is still missing is everything above it: a context submitting and reading back, a GPU-composited UI at 1080p, and a recorded frame rate over a scripted interaction.

### 当前范围 {#gpu-limits}

- A live run now exists with the GPU stack visible and a Data volume that fits \(evidence/m7/M7-05\): 1505 s, 150 processes, the add-on mounted at stage 5, the render server loading the plug-in through the union, 26 Vulkan pipelines with 0 failures, and the compositor's five swaps completing \(5 x 14745600 B, status 0\) with five VOP2 flips latched.
- The five flipped frames do not reach the panel: the screen still shows the firmware's boot logo. Either the composited surface is not what we think \(surface id 0x80000000 still answers e00002d5 while 0x80000001 and 0x80000003 succeed\), or the VOP window we program \(0xe6740000, from PE\_Video\) is not the window the panel scans \(the firmware set Esmart2 to 0xe6730000 at boot\).
- Only five swaps ever arrive, because a static UI draws once; that is expected but it means the run says nothing about the frame rate yet.
- The round before this one panicked at t+660 s inside Apple's storage stack, in its error path after this port's block device refused a zero-length request during a write burst \(evidence/m7/M7-05 has the disassembly\). The fix - complete zero-length requests, chunked writes through the bounce buffer, log and retry refusals - survived 242067 requests and 29034112 blocks with 0 failures.
- The Data volume is 2048 MiB on the card \(lba 58735583 + 4194304 blocks\) and the payload carries only its 9330688-byte front; the first boot reformatted it, later boots keep it \(header v1 state 2\).
- No frame-rate measurement on this board yet: five frames is not a rate.

### 下一步 {#gpu-next_action}

- One boot, one change: fill the VOP window with a solid colour at initialisation and let it latch. If the panel changes colour the flips do reach the display and the composited content is the problem; if it stays on the logo, the window/base pair \(0xe6730000 versus 0xe6740000\) is.
- Then the default surface \(0x80000000, M5-15/M5-16\) for the client calls that still answer e00002d5, and after that a scripted 60 s scroll for the frame rate.

### 证据 {#gpu-evidence}

- `source`: [This board's firmware digest \(ad91511a...\) with its provenance, and why the EVB10's does not apply](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/proprietary-files.txt)
- `source`: [The whole M0..M8 bring-up: GPU\_ID, 198 MHz, the 512 MiB pool, firmware in 7 sections, MCU boot, CSF v1.1.0 handshake, MaliService registered](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-02-mali-bringup-on-board.md)
- `source`: [What each mali=&lt;milestone&gt; level covers and which arguments tune it](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/package/Mali/README.md)
- `source`: [The user-space stack built: PanVK dylib, Rust bridge, plug-in bundle and the addon, with their cdhashes, the commands, and the two inputs that had to be substituted](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-01-mali-metal-stack-built.md)
- `source`: [The add-on unpacked and mounted: 3 files written, stage 5 \(our bundle visible next to the sealed ones\), 3 trust modules loaded, AGXAccelerator registered with NativeMaliMetalDevice](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-03-gpu-addon-delivered.md)
- `source`: [Userland reaches the compositor: 106 processes, SpringBoard/backboardd/IOMFB\_FDR\_Loader running, 5 framebuffer clients and 19 calls; swap ok 0 rej 0 \(no swap submitted\) because that run skipped the union mount; the 64 MiB Data volume is the seed's own size, and the front of a 2048 MiB container is 9330688 bytes](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-04-userland-reaches-compositor.md)
- `source`: [The first run with the union mounted and a Data volume that fits: 1505 s, 150 processes, 26 Vulkan pipelines 0 failures, five swaps accepted and copied \(14745600 B, status 0\) and five VOP2 flips latched, while the panel still shows the boot logo; plus the zero-length-request panic the SD fixes removed](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-05-frames-flipped-screen-unchanged.md)
- `source`: [The fence on this board: 2 of 2 swaps arrived with GPU work not done, both flips waited \(mean 7.6 ms, longest 8.3 ms, 0 gave up\); and the readback that shows the scanout following the window this port programs](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/m7/M7-06-window-follows-green-then-snapshot.md)

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- Intel AX210 \(Wi-Fi 6E\) on PCIe, and two Realtek RTL8125 2.5GbE controllers on PCIe \(docs/hardware.md: wlP2p33s0 up, enP3p49s0 and enP4p65s0 down with no cable\).
- PCIe controllers fe150000/fe160000/fe170000/fe180000/fe190000 on the SoC; the RTL8125 and the AX210 are both PCIe endpoints.
- No network driver exists for either device in the UniXNU catalog \(Ath12kWifi is Qualcomm PCIe, not Intel or Realtek\).

### 配置 {#network-configuration}

- Nothing. The only kernel arguments that could apply \(network stack options\) are not in the payload, and no PCIe node is enabled in dts/opi5plus.dts.

### 操作步骤 {#network-procedure}

- M8 optional work only. plan.md §1 lists the network as out of scope for this phase.

### 开发经验 {#network-findings}

- Network is out of scope for the whole phase \(plan.md §1: no App Store, no Apple ID, no iCloud, no network\), so this area records the hardware and stops. The AX210 works under the running Linux, which is how the board's evidence was collected, but that says nothing about XNU.
- The board's PCIe is also where an NVMe drive would live, and it has none; if storage Plan A and Plan B both fail, a PCIe NVMe adapter is the third option, but it would be a new driver rather than reuse.

### 完成条件 {#network-completion}

- Out of scope for this phase. If it comes back in scope: an interface enumerates, associates and carries traffic.

### 当前范围 {#network-limits}

- Nothing implemented, nothing attempted, and the PCIe nodes are not described in the device tree.

### 下一步 {#network-next_action}

- None in this phase. If M8 picks it up, start with the RTL8125 \(a simple PCIe Ethernet MAC\) rather than the AX210 \(full firmware download and 802.11 state machine\).

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`not-applicable`

### 硬件与依赖 {#audio-inputs}

- No audio driver is part of this port, and no audio device is selected in the device tree.

### 配置 {#audio-configuration}

- None.

### 操作步骤 {#audio-procedure}

- None.

### 开发经验 {#audio-findings}

- plan.md §1 puts audio out of scope, and the userland runs without an audio device. The board does have an HDMI audio path through hdmi@fde80000, but it is unused while the display goes through the firmware's GOP frame buffer.

### 完成条件 {#audio-completion}

- Out of scope.

### 当前范围 {#audio-limits}

- Audio is outside the current scope of the board.

### 下一步 {#audio-next_action}

- Choose a codec or the HDMI audio path when the scope extends.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`not-applicable`

### 硬件与依赖 {#power-inputs}

- The board is mains powered through its own Type-C power port \(5 V, no PD negotiation\).

### 配置 {#power-configuration}

- \[adt.defaults.u32\] sleep-disabled = 1 through board.toml, and vmm-present = 1 so that watchdogd exits cleanly instead of trapping \(without the latter, launchd restarts it and the kernel panics when the third instance dies\).

### 操作步骤 {#power-procedure}

- None.

### 开发经验 {#power-findings}

- Suspend and resume are out of scope \(plan.md §1\). The CPUs run at the firmware's clock and the GPU at a fixed clock, so there is no frequency management to describe.
- The board has no battery and no fuel gauge, which is what the Apple power-management paths expect; sleep-disabled is therefore a statement of fact, not a workaround that will be removed.

### 完成条件 {#power-completion}

- Out of scope.

### 当前范围 {#power-limits}

- No regulator, clock or thermal management beyond what the drivers need to start.

### 下一步 {#power-next_action}

- Add CPU and GPU frequency control if the frame-rate work needs it \(the EVB10 pins the GPU at 750 MHz for exactly that reason\).

### 证据 {#power-evidence}

按下一步操作收集证据。

## 镜像组装 {#packaging}

`planned`

组件: `XnuPrelink`, `DarwinBoot`.

### 硬件与依赖 {#packaging-inputs}

- XNU at the OS profile's revision, the ARM64, SoC, OS and device patch series in that order, the Apple device tree generated from dts/opi5plus.dts, a 96 MiB payload volume, and the owner trust-cache digests.
- A platform seed for --unique-chip-id and the trust-cache bundle, neither of which is in a repository.

### 配置 {#packaging-configuration}

- \[payload\] volume = "OPI5PLUSESP" \(FAT labels are truncated at 11 characters\), size\_mib = 96, loader = "firmware", title = "UniXNU Orange Pi 5 Plus", panic\_screen = false.
- \[payload\] trust\_cache\_sha256 repeats the OS profile's two digests explicitly: the first is the profile's own, the second covers the SystemOS cryptex of the owner image. An array here would replace the profile's, so both are written out.
- \[payload.adt\] chip\_id = "0x1" and unique\_chip\_id = "required"; packed\_data\_ramdisk = false because the Data seed is a raw APFS container.
- \[adt\] supplies defaults \(sleep-disabled, vmm-present\), product \(model "xunlong,orangepi-5-plus", thin-bezel\) and buttons \(hold/voldown/volup, home-button-type 2\). Root defaults, chosen-node strings and the Apple product identity come from the OS profile.

### 操作步骤 {#packaging-procedure}

- From the UniXNU checkout: defconfig, fetch, status --json, tree, porting-record check. Then, at M3: ./unixnu build kernel, ./unixnu build package, ./unixnu build payload --unique-chip-id &lt;hex&gt; --trust-cache &lt;bundle&gt; --data-ramdisk &lt;seed&gt;, ./unixnu bootimg.
- Note the step names: build takes kernel, package, firmware, payload, userdata plus all and prelink. There is no build uefi; firmware is built with ./unixnu build firmware --uefi &lt;Mu-Silicium checkout&gt;.

### 开发经验 {#packaging-findings}

- Round 2 \(2026-11-11\) packed and booted this configuration's payload: 993 bytes of command line with 54 arguments, read back from the running kernel's own boot-args line and 7 bytes under the 1000-byte ceiling payload.py enforces; kernel 45fbfab3cae0c66dcf73b85ba08a82ae7a580b0c4e6beabab1d81f76dc0a3893 \(51,695,616 B\), payload 80e4f2965501789a851974bd8366fd686c56aacc6bc443ceb2f3c36fc527d2e1 \(100,663,296 B\). The two sampler slots dropped to fit were opi5plus-bt7 and opi5plus-bt8 \(evidence/round2-baseline/README.md\).
- The four arrays in board.toml \(components include, config\_fragments, patch\_series, archives\) are replacements, not merges, so each one is written in full. The six components are all six the RK3588 port needs, XnuPrelink included: the OS profile's \[kernel.prelink\] tool points at kits/XnuPrelink/emit\_prelink.py, and dropping it from include would drop the prelink tool.
- The four patch series files are all named even though patches/xnu/series is empty: the arch, SoC and OS series are where the actual patches are, and an empty device series is a valid fourth segment. patches.plan\(\) skips comments and blank lines, so a series file with only a comment resolves to nothing and is accepted.
- kernel\_args has a hard 1000-byte limit and a strict character class \(\[A-Za-z0-9\_.\\-\]+ with an optional =\[A-Za-z0-9\_.,/\\-\]+ value\), both enforced by payload.py before the volume is written. The enabled list is 158 bytes and every argument matches.
- \[kernel\] archives names exactly the three catalog components whose build\_stage is kernel. Naming an embedded, firmware or prelink component there does not fail —archive\_plan\(\) silently skips those —which makes a wrong entry easy to miss; the comment in board.toml says which three are required and why the others must stay out.
- The SoC's apply-armcpu-patches.py has to precede component:ArmCpu: ArmCpu has no patch channel of its own, so the SoC script applies the RK3588 fixes to the checkout first.

### 完成条件 {#packaging-completion}

- Planned. Done means: a kernel and a payload built from this configuration boot on the board through the firmware, with the DarwinBoot hand-off log and the kernel version printed on UART2.

### 当前范围 {#packaging-limits}

- No kernel build, no payload build and no boot has been attempted from this repository. The Apple inputs \(kernelcache, trust caches, Data seed\) and a platform seed are prerequisites for the last two steps and none is in a repository.

### 下一步 {#packaging-next_action}

- M3: fill patches/xnu/series, build the two steps, and record the command, the revision and the kernel hash in this area.

### 证据 {#packaging-evidence}

- `source`: [The kernel, payload and command line as they were booted on 2026-11-11: 45fbfab3..., 80e4f296..., 993 bytes / 54 arguments](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/evidence/round2-result.md)
- `source`: [The payload and ADT tables, the archive order and the boot-argument rationale](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/board.toml)
- `source`: [The device series exists and is empty, with what it is expected to gain and when](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/patches/xnu/series)

## 诊断 {#diagnostics}

`planned`

### 硬件与依赖 {#diagnostics-inputs}

- UART2 at serial@feb50000, 1 500 000 baud, 3.3 V TTL on the board's left edge \(GND/RXD/TXD\), which is the only channel that sees UEFI, DarwinBoot and early XNU output.
- The two Type-C ports are not usable for logs: one is power only, the other is OTG/data and presents no serial device.

### 配置 {#diagnostics-configuration}

- \[payload\] kernel\_args console group: -v, serial=1, debug=0x10014e. serial=1 keeps the console on the UART and clears the INPUT bit \(serial=3's 0x02\), so serial\_keyboard\_poll never starts and the receive FIFO belongs to NativeSd's reset hook; output is unaffected. debug=0x10014e lifts the serial-output lock and restarts after a panic instead of parking in KDP, which is what makes a bare board recoverable without a debugger.
- panic\_screen = false: no panic text overlaid on the frame buffer, because there is no display yet.

### 操作步骤 {#diagnostics-procedure}

- Capture from the host with a USB-TTL module and log to a file for the whole boot, then split the log at the bring-up stage boundaries \(firmware, UniXNU menu, payload, DarwinBoot, kernel entry, launchd\). On this bench the adapter is COM3 at 1 500 000 8N1 and only one reader may hold the port at a time.

### 开发经验 {#diagnostics-findings}

- Round 2 made the exit line name the image a frame belongs to: opi5plus\_text\_base\(\) takes the start of the lowest executable mapping of the task's map \(the main executable's \_\_TEXT on iOS\) and the sampler prints it as 'text 0x...' after the process name \(commit 1ef2c87b29215d1b56cb851f207d3513066dbdeb\), so a user frame at 0x100xxxxxx no longer needs the ASLR slide guessed before it means anything. The map's read lock is taken only if it is free, because this runs on the exit path; a held lock, a vanished map or a start off the 16 KB page prints 'text -'.
- The console is the same UART at the same rate as the EVB10, so the EVB10's diagnostics arguments carry over unchanged. Its diagnostic patches did not, at first, because they instrument process bookkeeping and user stacks through EVB10 code paths; two pieces were then ported in reduced form and are now this port's own \(patches/xnu/0004-thread-sample.patch and 0005-crash-trace.patch - a named-process user-stack sampler called from the heartbeat, and a signal-death fault dump\). With the dyld shared cache extracted to /opt/uland and dsc.py --slide, every address they print becomes a function name, which is how SpringBoard's blocking synchronous XPC was found \(evidence/m7/M7-08\).
- A board with no storage and no native display has exactly one diagnostic channel, and it is the serial port. That makes the UART wiring a P0 purchase in plan.md §3.2, and it means the first bring-up evidence has to be text, not a screenshot.
- The stage marker set the port grew is the thing that made the display work readable: the probe prints D1..DA over the same UART, the display keeps beat counters \(swaps, copies, flips, latch time\), and the kernel patches add sd-exec, sd-ps, sd-exit, sd-syscall, sd-trace-io and sd-clock-div. sd-exit matters most: launchd only says 'Too many corpses being created', while the kern\_exit hook separates exit\(code\) from signal death in one line and found that about twenty daemons including backboardd were SIGKILLed in one window.
- The board must be able to recover without a debugger. sd-watchdog=15 reprograms the firmware's DW watchdog and kicks it every 5 s, and sd-auto-reboot panics \(rather than returning through the watchdog path\) when its budget runs out, because a hang was observed where the watchdog line never printed 'armed' and the old path sat in XNU for thirty minutes. A panic resets the SoC over PSCI, which is the only reset available once the payload owner has the CPU.
- A panic screen does not clear itself across a reset: the firmware leaves video memory alone, so the previous boot's panic banner stays on the HDMI output until something repaints the frame buffer. A live beat line in the capture, not the screen, is what says the current boot is healthy.

### 完成条件 {#diagnostics-completion}

- Done means: a boot log from power-on to launchd is captured, stored with its sha256, and each bring-up stage can be pointed at in it. That has been true since M3; what remains is the frame-buffer-side evidence, which the display area owns.

### 当前范围 {#diagnostics-limits}

- The UART capture stops at the end of its window rather than at a marker, so a run that is quiet for longer than the capture looks the same as a hang; the beat counters exist to tell those apart.
- The board's clock is wrong after a reset, so durations are taken from /proc/uptime or from the kernel's own t+N s beats, never from wall-clock timestamps.

### 下一步 {#diagnostics-next_action}

- Keep the beat line in every diagnostic payload; when the display path stabilises, add a frame counter to the same line so 'has a picture' is readable from the serial log alone.

### 证据 {#diagnostics-evidence}

- `source`: [The console argument group and panic\_screen = false](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/board.toml)
- `source`: [The named-process thread sampler: each thread's last-trap user registers and frame-pointer chain, from the heartbeat, off unless opi5plus-bt names a process. Eight name slots \(opi5plus-bt / -bt2 ... -bt8, 16 characters each\), added when SpringBoard turned out to wait on a fourth process](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/patches/xnu/0004-thread-sample.patch)
- `source`: [The signal-death fault dump: saved user registers and user frame chain from exit\_with\_reason\(\), same symbolisation path](https://github.com/Hange777/UniXNU-opi5plus/blob/ecd0df26eb747d8bc9df0306c799c919beb744a9/patches/xnu/0005-crash-trace.patch)

## software-aes {#software-aes}

`planned`

组件: `SoftwareAES`.

### 硬件与依赖 {#software-aes-inputs}

- Pinning Rk3588VopDirect moved the SoC pin to b5f5d949, whose rk3588.config turns CONFIG\_XNU\_NATIVE\_AES on; the kernel link then wants build/software-aes/libSoftwareAES.a.

### 配置 {#software-aes-configuration}

- \[kernel\] archives and \[components\] include both carry SoftwareAES, plus build-software-aes-bindings.py in \[components\] scripts.

### 操作步骤 {#software-aes-procedure}

- Build the kernel and confirm libSoftwareAES.a is produced and linked; the component is otherwise idle because this SoC has no AES engine the kernel drives.

### 开发经验 {#software-aes-findings}

- SoftwareAES is a link-time consequence of the SoC pin, not a board feature: no device tree node, no driver and no boot path in this port exercises it. It was added because omitting it fails the kernel link with '\[kernel\] archives: component SoftwareAES is not selected', and the display area already records that history.

### 完成条件 {#software-aes-completion}

- The kernel builds and links with the component selected, which the display-area builds have done since the pin moved.

### 当前范围 {#software-aes-limits}

- Nothing has been encrypted or decrypted through this path on the board; the area exists so the component selection stays documented and the porting record stays complete.

### 下一步 {#software-aes-next_action}

- Leave as link-only; revisit only if a future component starts using the kernel's AES API.

### 证据 {#software-aes-evidence}

按下一步操作收集证据。

</div>
