# Lenovo Legion Y700 \(2025\), UEFI bring-up \(seilent\)

[seilent/UniXNU-tb321fu](https://github.com/seilent/UniXNU-tb321fu)

<div v-pre>

Lenovo Legion Y700 \(2025\). The UEFI, its v2 boot image and the macOS payload build here. On the tablet the a97c57c UEFI images draw the UniXNU menu and every watchdog bite lands in fastboot, and the stage 2 image \(boot image sha256 a5b03f08\) boots the payload to DarwinBoot's hand-off to the kernel. The stage 3 images \(boot image sha256 d22b338c and 0a8ff0a6\) run the kernel to its wait for the root device. The kernel pings the watchdog, and the deadline bite and the hang bite each land in fastboot \(2026-12-07\). The stage 4 kernel puts its console on the USB cable \(boot image sha256 038d5e92\), the stage 4-smp image \(boot image sha256 1bb845b6\) runs all eight cores to the deadline, and the stage 4b image \(boot image sha256 f6d9e8e7\) reaches the same deadline with slot a active \(2026-12-08\).

Source record: [porting.toml](https://github.com/seilent/UniXNU-tb321fu/blob/24ec971c900d294839a649ccb0194c302dc8c603/porting.toml), `24ec971c900d294839a649ccb0194c302dc8c603`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `planned` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `not-applicable` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`planned`

### Hardware and dependencies {#configuration-inputs}

- UniXNU 0c1bac3d, uefi-sheng 66421cb7, the sm8650 SoC repository 0ecf7ae0, Linux 7475ea8b for the board DTS.
- scripts/seed-data-grow.py from UniXNU ce025d6b, seed\_grow\_commit in upstream.toml. The copy at 0c1bac3d resizes before the attached APFS container shows and picks the attached disks by hdiutil's output order; ce025d6b waits for the container and picks the disks by type.

### Configuration {#configuration-configuration}

- board.toml selects ArmDTPlatform, ArmCpu, XnuPrelink and DarwinBoot with the macos-27.3-26C5035r profile.
- The patch series runs the arch series, the SoC patches, the OS series and patches/xnu-12377 in that order. The kernel links corecrypto 14 and libpthread from source, with ArmDTPlatform, ArmCpu and the source storage archive of scripts/build-tb321fu-source-storage.py, last in \[kernel\] archives.
- board.toml \[adt.chosen.u32\] sets /chosen kernel-ctrr-to-be-enabled to 0.
- configs/tb321fu\_macos\_defconfig sets CONFIG\_XNU\_SOURCE\_STORAGE and force loads build/tb321fu-source-storage/libTb321fuSourceStorage.a through CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES. CONFIG\_XNU\_NATIVE\_UFS stays off, so no IOKit personality starts the UFS driver.
- The defconfig turns on the owner root chain of UniXNU-sheng's macOS 27.3 defconfig: OWNER\_ROOT\_AUDIT and OWNER\_ROOT\_TRUST accept a root that only the owner signed policies authenticate, OWNER\_CACHE\_MOUNT and OWNER\_CACHE\_STARTUP mount the SystemOS cryptex and start dyld from its cache, OWNER\_BOOT\_MANIFEST publishes the boot manifest, OWNER\_DATA\_MOUNT with NATIVE\_RAM\_BLOCK mounts Data from the seed on NativeRamBlock, and OWNER\_UNION\_SYSTEMOS puts SystemOS over / as a union. CONFIG\_XNU\_EXTRA\_CFLAGS is the build's default warning list and -DXNU\_TB321FU\_OWNER\_ROOT=1; scripts/check-tb321fu-kernel.py requires \_native\_owner\_root\_authenticated\_opens, the counter the owner root open gate defines only when its code is compiled in. SOURCE\_STORAGE\_TABLES, DT\_PANIC\_REGION, NATIVE\_LEGACY\_DISPLAY and NATIVE\_ADRENO stay off: the policy headers carry no tables, panics are read on the USB console, and the display and GPU parts come with a desktop.

### Procedure {#configuration-procedure}

- unixnu fetch, defconfig tb321fu\_macos\_defconfig and status --json from the UniXNU checkout.

### Development findings {#configuration-findings}

- The kernel configuration fragments come from the arch and OS profiles.
- The macOS OS series applies zzz-boot-progress.patch over the bsd\_init context of the SoC patch sm8650-platform-power.patch. XNU\_SHENG\_PMGR is not set, so its call compiles out.
- The SoC repository's patches/xnu-12377/series starts with a UTF-8 byte order mark, so its comment line reads as a patch name. patches/xnu-12377/soc-series lists the two SoC patches in that series' order.
- Two OS patches reach board parts this kernel does not build: the authenticated open fallback reads the owner root globals of the source storage build, and exit\(\) calls the board exit trace. patches/xnu-12377 compiles both calls out until XNU\_TB321FU\_OWNER\_ROOT and XNU\_TB321FU\_EXIT\_TRACE are set. The defconfig sets XNU\_TB321FU\_OWNER\_ROOT, since OWNER\_ROOT\_TRUST defines the owner root globals in bsd\_init, so an authenticated open that APFS answers with EAUTH on the owner root takes the owner check. XNU\_TB321FU\_EXIT\_TRACE stays unset, so exit\(\) makes no trace call.
- CONFIG\_XNU\_CRYPTO\_BOOTSTRAP is source, as on sheng: the prelinked mode drops the source provider entries OSKext still calls.
- The XnuPrelink 26C5035r fixture binds the AMFI stack room check to unixnu\_kernel\_stack\_shift. patches/xnu-12377/sheng-kernel-stack-shift.patch is the osfmk/kern/stack.c section of UniXNU/UniXNU-sheng 68800685 zzzz-sheng-ipados27-bringup.patch, sheng's code lines without its comments, with a dated notice line added to stack.c: it aligns the whole guarded stack allocation and publishes the shift.
- patches/xnu-12377/sheng-user-va-47bit.patch carries the T0SZ\_USER hunks of UniXNU/UniXNU-sheng 1dea4c65 zzzz-sheng-ipados27-bringup.patch, which b822327 added on 2026-10-28, for proc\_reg.h, arm\_init.c, start.s, pmap.c, pmap.h, pmap\_pt\_geometry.h, arm\_vm\_init.c, vm\_param.h and sleh.c, with sheng's code lines and none of its comments, and a dated notice line added to each file. It leaves out sheng's other hunks to those files: the 16-bit ASID check, the two wimg\_to\_pte changes, the batch cache sync and native\_pmap\_user\_mappings in pmap.c, CACHE\_ATTRINDX\_RT in proc\_reg.h and the profiling ring in sleh.c. It and tb321fu-user-va-width.patch run last in patches/xnu-12377/series, on the tree that every series before them leaves.
- patches/xnu-12377/tb321fu-user-va-width.patch gives the user range to the two values that kept T0SZ\_BOOT: the machdep.virtual\_address\_size handler in bsd/dev/arm64/sysctl.c and gT0Sz in osfmk/arm64/arm\_vm\_init.c. Nothing in the kernel reads gT0Sz; lldb's StripUserPAC does.
- patches/unixnu/seed-floor-1gib.patch lowers the smallest --gib of UniXNU's make-macos-data-seed.py \(0c1bac3d\) and seed-data-grow.py \(ce025d6b\) from 3 to 1, and the seed job applies it after it checks both out. seed-data-grow.py took the floor of 3 when fd15087 added it on 2026-10-21; neither that commit's message nor a comment or document gives a reason, and make-macos-data-seed.py \(8c277d2\) and make-data-seed.py \(474cfee\) repeat it before they call seed-data-grow.py. UniXNU's docs/concepts/payload.md and userdata.md let the kernel take a Data disk of up to 1 TiB and keep only the nonzero pages above 2 GiB. The 1 GiB target is above the 512 MiB base make-macos-data-seed.py packs, so seed-data-grow.py grows it with the same resizeContainer step as to 237 GiB and keeps its check that the container ends within 64 MiB of the target.
- CONFIG\_XNU\_OWNER\_DATA\_VOLUME\_UUID is the volume UUID of the Data seed, which the Data mount looks up on NativeRamBlock.
- patches/ramblock holds the port's patches to UniXNU's drivers/RamBlock at its submodule commit 737f6da, applied in the order of patches/ramblock/series by scripts/build-tb321fu-source-storage.py to a copy of the driver in its own repository: 0001 keeps the store write through, 0002 stops the boot on a mode 2 store that is not kept.
- patches/xnu-12377/tb321fu-source-storage-start.patch calls native\_source\_storage\_start right after vfsinit in bsd\_init, with a plain declaration where UniXNU-sheng's source-storage-runtime.patch takes a weak import. An undefined weak import fails the arm64e kernel link: the 2026-12-06 package run 47689019717 stopped on \_native\_exit\_trace and its l\_native\_exit\_trace$auth\_ptr$ia in kern\_exit.o. The defconfig always links the archive that defines the call. tb321fu-boot-watchdog-policy.patch declares sheng\_boot\_watchdog\_policy the same way.
- board.toml \[firmware\] darwinboot\_patches lists the DarwinBoot patches the firmware build applies.
- board.toml \[payload\] size\_mib sets the payload FAT to 56 MiB, and its kernel\_args carry vc-text=1 and usb-console=1, which fit stages 4 to 6c.
- board.toml \[payload.adt\] packed\_data\_ramdisk names the Data seed's memory-map record PackedRAMDisk, and owned\_memory\_size asks DarwinBoot for a 2 GiB window.
- board.toml \[firmware.defines\] DEAD\_MAN\_BITE\_PROBE builds the bite probe, and \[\[bootimg.dtb\_node\]\] adds /reserved-memory/splash\_region to 006.dtb.
- The UniXNU pin's kernel reads neither uefi-watchdog nor autoreset: no source of the patched xnu-12377 tree, of ArmDTPlatform and ArmCpu or of the SoC repository names them, so at stage 2 nothing pinged the watchdog the firmware armed, and the panel went dark about 37 s after DarwinBoot's hand-off screen drew. patches/xnu-12377/tb321fu-uefi-watchdog.patch adds osfmk/arm64/tb321fu\_watchdog.c \(MIT\) to the arm64 build: with uefi-watchdog=1 and autoreset= a TUNABLES hook reads the watchdog status and pings it once, and an EARLY\_BOOT hook pings it again and starts a kernel thread that pings at 10 s steps from the takeover and stops autoreset= seconds after it, for an autoreset= of 1 to 2400 s. It never arms or re-arms the timer.
- With the stage 3a image \(boot image sha256 15eef571, 2026-12-07\) the kernel loaded its external trust caches and panicked in machine\_lockdown at arm\_vm\_init.c:1376, the contiguous hint assert, pc 0xfffffff00c28fe4c in arm\_vm\_page\_granular\_helper with no KASLR slide. In this kernel collection the kernel's \_\_TEXT lies inside \_\_PRELINK\_TEXT. arm\_vm\_prot\_init maps \_\_TEXT with the contiguous hint, 64 KiB groups on 4 KiB pages, and arm\_vm\_prot\_finalize maps all of \_\_PRELINK\_TEXT RNX again without the hint while the tables are live. patches/xnu-12377/tb321fu-prelink-text-hint.patch maps \_\_TEXT without the hint when it overlaps \_\_PRELINK\_TEXT. UniXNU/UniXNU-sheng, hannana-26/UniXNU-houji-ios27 and limingerf/UniXNU-tb710fu boot with use\_contiguous\_hint=0, which drops the hint from every static mapping and the physical aperture. limingerf/UniXNU-tb710fu also carries patches/xnu/core/0008-tb710fu-prelink-overlap-no-hint.patch for the same overlap; that repository has no licence, and this patch is written here.
- With the stage 3a2 image \(boot image sha256 6bb917d2, 2026-12-07\) the kernel ran past machine\_lockdown, IOKit, the BSD start and dlil\_init, then panicked with Assertion failed: \_unsafe\_kernel\_text\_initialized, the assert in ml\_unsafe\_kernel\_text \(machine\_routines.c:3671\), the one function with it. sdt\_init, a dtrace pseudo-device init of bsd\_autoconf, calls dtrace\_sdt\_probes\_restricted and ml\_unsafe\_kernel\_text. Only ml\_unsafe\_kernel\_text\_init sets the flag, at TUNABLES, from a u32 /chosen kernel-ctrr-to-be-enabled, which iBoot writes on Apple SoCs; the payload ADT had none. board.toml \[adt.chosen.u32\] sets it to 0, as UniXNU/UniXNU-sheng board.toml:150 and hannana-26/UniXNU-houji-ios27 board.toml:77 do for this SoC without CTRR. The hint patch and the collection layout take no part.
- The XNU patches that change Apple's files are APSL-2.0: sheng-kernel-stack-shift.patch and sheng-user-va-47bit.patch \(each with UniXNU-sheng's BSD-2-Clause-Patent notice\), tb321fu-prelink-text-hint.patch, tb321fu-cpu-start-ttep.patch, tb321fu-owner-root-open-gate.patch, tb321fu-exit-trace-gate.patch, the osfmk/conf/files.arm64 part of tb321fu-uefi-watchdog.patch, the osfmk/conf/files.arm64, osfmk/console/serial\_console.c and osfmk/kern/debug.c parts of tb321fu-usb-console.patch, tb321fu-source-storage-start.patch, tb321fu-boot-watchdog-policy.patch and tb321fu-user-va-width.patch \(README.md License, LICENSES/APSL-2.0.txt, Apple's text of xnu-12377.121.6\). Each adds one dated line in every Apple file it changes, naming the change, below Apple's header, or at the top of osfmk/conf/files.arm64, which has none, and puts no other comment into an Apple file. osfmk/arm64/tb321fu\_watchdog.c and osfmk/arm64/tb321fu\_usb\_console.c are MIT.
- patches/xnu-12377/tb321fu-usb-console.patch adds osfmk/arm64/tb321fu\_usb\_console.c to the arm64 build. serial\_console.c copies every byte console\_write and console\_write\_unbuffered take into its ring, before their disableConsoleOutput and console\_io\_allowed checks, so a muted console still reaches USB; the \_cnputs and \_cnputc writers below them copy nothing. Without usb-console=1 the ring stops taking bytes at TUNABLES. debug.c drains the ring right after SavePanicInfo writes the panic log and again before the panic path resets or spins.

### Completion criteria {#configuration-completion}

- Every source resolves to its pin and status shows the intended patch order.

### Current limits {#configuration-limits}

- The kernel configuration holds the platform selection, the source storage archive, the owner root chain and the Data volume UUID.

### Next action {#configuration-next_action}

- None.

### Evidence {#configuration-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium LanaiPkg in uefi-sheng, the stock xbl\_config\_a memory map, the ABL framebuffer at 0xd5100000.
- DarwinBoot 5243c68, the UniXNU pin, with firmware/patches/darwinboot-lzma-kernel.patch. LzmaCustomDecompressLib \(LZMA SDK 19.00\) in Mu\_Basecore cfb93724.

### Configuration {#firmware-configuration}

- FD at 0xA7100000, 0x300000 bytes. Framebuffer 1600x2560, 32 bit. DEAD\_MAN\_BUDGET 180 s. DEAD\_MAN\_BITE\_PROBE FALSE.
- DarwinBoot links LzmaCustomDecompressLib and DxeExtractGuidedSectionLib through its component in tb321fu.dsc, and builds with DARWINBOOT\_REFUSAL\_WAIT, the key wait of its refusal screen.

### Procedure {#firmware-procedure}

- scripts/build-tb321fu-firmware.py deploys firmware/overlay into uefi-sheng, applies the darwinboot\_patches of board.toml to a copy of UniXNU's DarwinBoot and runs unixnu build firmware with that copy.

### Development findings {#firmware-findings}

- The volume holds open source DXE drivers only. The build guard checks the FDF. The FV check reads the built FD: every library each module links, the storage protocols each image names, no EFI image in a data file.
- DarwinBoot 5243c68 reads the kernel as a plain Mach-O. The patch expands a DBKLZMA1 kernel with LzmaDecode before ParseKernel and checks its result, the expanded size, the input it consumed and its end state. The library's own LzmaUefiDecompress returns success for a stream that ends before the declared size, so the patch calls LzmaDecode.
- The patch names every check of DarwinBoot's boot path that can refuse. A refusal clears the panel with a form feed and draws DARWINBOOT: boot refused with the check, its detail and the status in the firmware log, then waits for a key, since the UniXNU menu redraws the whole screen when the entry returns. Every LZMA refusal, an allocation failure included, returns CRC Error, a status no other check on the path returns.
- The a97c57c menu image draws the UniXNU 0.1.0 menu from EFI/UniXNU/unixnu.toml on the panel \(stage 1, 2026-12-07\).
- The first stage 2 image \(boot image sha256 f5887271, 2026-12-07\) drew the payload menu, and the macOS entry returned Bad Buffer Size from DarwinBoot's window check, which runs after the LZMA expand and the kernel parse. DarwinBoot's code replayed on that payload's files refuses at the same check.
- The second stage 2 image \(boot image sha256 a5b03f08, 2026-12-07\) went from the menu countdown to DarwinBoot's hand-off screen under its green hand-off bar: the LZMA kernel expanded, the packed seed was placed and boot services exited. DarwinBoot's ConOut lines fell between two camera frames, and the bar covers the top lines of the hand-off screen.

### Completion criteria {#firmware-completion}

- fastboot boot of the stage 2 image reaches DarwinBoot's hand-off screen and its green hand-off bar.

### Current limits {#firmware-limits}

- DarwinBoot's refusal screen has not drawn on the tablet.

### Next action {#firmware-next_action}

- Keep the firmware half unchanged through the stage 6a rounds.

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Eight cores: two Cortex-A520, five Cortex-A720 and one Cortex-X4, MPIDR 0x000 to 0x700.

### Configuration {#cpu-configuration}

- dts/tb321fu.dts marks the A520 cores E and the A720 and X4 cores P.

### Procedure {#cpu-procedure}

- scripts/check-tb321fu-adt.py checks the cores of every payload's device tree against the live FDT.
- Kernel entry with all eight cores in the ADT.

### Development findings {#cpu-findings}

- The live FDT lists all eight cores with no status property: none is fused off on this unit.
- DarwinBoot's hand-off screen reads CurrentEL 1, ID\_AA64MMFR0\_EL1 0x2100022200101122 \(PARange 2, 4 KiB granule supported\) and ID\_AA64PFR0\_EL1 0x1101110003111111 \(stage 2, 2026-12-07\).
- The payload's device tree gives the kernel all eight cores with the live FDT's MPIDR values: cluster type E for the two cores of the lowest capacity-dmips-mhz \(1024\) and P for the six others \(1792, and 1894 for the X4\), cpu0 \(MPIDR 0x000\) running and the rest waiting, a timebase of 19200000 Hz as the live arch timer, and PSCI over SMC as the live FDT \(check-tb321fu-adt.py on payload dfc802fe of boot image sha256 6bb917d2, 2026-12-07\).
- check-tb321fu-adt.py checks /chosen kernel-ctrr-to-be-enabled in the same payload ADT as the cores.
- With the stage 3 images \(boot image sha256 d22b338c and 0a8ff0a6, 2026-12-07\) the kernel ran to the root device wait. Their arguments carry no smp=1.
- With the stage 4-smp image \(boot image sha256 9e87681b, round unixnu-s4smp, 2026-12-08\) the tb321fu cpus line of each of cores 1 to 7, MPIDR 0x100 to 0x700, read stopped at start step 3, fail 0, seen 0x0, psci 0. psci starts at 0, so it is CPU\_ON's result only because ml\_processor\_register starts the core: processor\_boot, cpu\_start and PE\_cpu\_start\_internal reach ArmCpu::startCPU, which sets step 4 and keeps CPU\_ON's result \(UniXNU drivers/ArmCpu/ArmCpu.cpp:1030-1032\). finishSecondary and startThread then write steps 2 and 3 over it \(ArmCpu.cpp:615-659\).
- Then the entry probe's magenta bar drew, from the msr SCTLR\_EL1 in common\_start that the other cores reach through start\_cpu, and no core reached cpu\_init: the console showed only the boot core running to 60 s. These cores load TTBR1 from cpu\_ttep there with the MMU off. arm\_vm\_init writes cpu\_ttep with the caches on, on one cache line with vm\_first\_phys and vm\_last\_phys, and neither XNU nor ArmCpu cleans it to memory: ArmCpu cleans the reset vectors, ResetHandlerData and const\_boot\_args, and cpu\_start the core's CpuDataEntries entry and cpu\_data. That is a reading of the code and the kernel's symbols. patches/xnu-12377/tb321fu-cpu-start-ttep.patch cleans cpu\_ttep to memory in cpu\_start before each core starts.
- No line marked the reset about 79 s after the takeover. The last ping line was ping 7 at 60 s: after the first minute the watchdog prints one ping a minute.
- With the stage 4-smp image of that patch \(boot image sha256 1bb845b6, round unixnu-s4smp2, 2026-12-08\) every tb321fu cpus line, from the first at 10 s to the deadline, read running 0x0 0x100 0x200 0x300 0x400 0x500 0x600 0x700, 8 in all: each core reached cpu\_init. No core read a stopped line, and no panic or reset came before the deadline.
- The live FDT read under stock Android on 2026-12-07 lists the arm,armv8-timer clock-frequency after interrupts, and the 2026-11-09 one right after compatible. check-tb321fu-adt.py reads it from the timer node's own properties wherever it sits: 0x124f800, 19.2 MHz, in both.

### Completion criteria {#cpu-completion}

- Every core reaches its entry checkpoint and takes timer interrupts.

### Current limits {#cpu-limits}

- The boot core runs alone except at stage 4-smp: ArmCpu starts the other cores only with smp=1 \(UniXNU drivers/ArmCpu/ArmCpu.cpp:332-336\), which the payload check allows on stage 4-smp alone.
- The tb321fu cpus line names a core running once ArmCpu's start reaches its last step; whether each core takes timer interrupts is not read.

### Next action {#cpu-next_action}

- Read each core's timer interrupts on the USB console at a stage 4-smp boot.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- The stock UEFI memory map in xbl\_config\_a, the MicroOS board DTB and the live FDT /memory node.

### Configuration {#memory-configuration}

- RAM\_High 0x8C0000000, 0x340000000 bytes, conventional memory and the one DTS memory node.
- board.toml \[payload.adt\] owned\_memory\_size 0x80000000: DarwinBoot places the kernel in a 2 GiB window of RAM\_High, where the default is 256 MiB.

### Procedure {#memory-procedure}

- scripts/check-tb321fu-memory-map.py before every firmware build.
- scripts/check-tb321fu-adt.py --payload &lt;payload.img&gt; --live-dts &lt;live.dts&gt; on every payload, once with the live FDT read under MicroOS on 2026-11-09 and once with the one read under stock Android on 2026-12-07: the DRAM and the window its device tree gives the kernel, against MemoryMapLib and the live FDT.

### Development findings {#memory-findings}

- The board map matches the stock map except the FD split and RAM\_High. No UEFI memory overlaps a DTS carveout.
- With the 256 MiB default window the stage 2 inputs took 164855808 of its 266338304 bytes in DarwinBoot's placement replay, leaving the 136 MiB kernel about 97 MiB to run in. With 2 GiB the same inputs take 164855808 of 2145386496 bytes. Other SM8650 ports run 2 GiB \(bmk-keyeast/UniXNU-tb710fu, Axiang-dev/UniXNU-caihong\), 5 GiB \(limingerf/UniXNU-tb710fu on macOS 27.3\) or 8 GiB \(hannana-26/UniXNU-houji-ios27 at 98d0eb05 since its r74, 2 GiB before, with houji-start-ram8g-clamp.patch capping the temporary bootstrap mapping of start.s at 448 MiB\).
- The payload's /chosen dram-base and dram-size are RAM\_High, 13 GiB at 0x8C0000000, the largest contiguous run of the live FDT's 14 /memory ranges \(15.26 GiB in all\), with no live /reserved-memory region inside it, and the 2 GiB window of board.toml fits in it. No MemoryMapLib region the UEFI adds as writable memory overlaps any of the live FDT's 34 no-map regions, ramoops@0xa2000000 among them \(check-tb321fu-adt.py on payload dfc802fe of boot image sha256 6bb917d2, 2026-12-07\).
- check-tb321fu-adt.py refuses a payload ADT whose /chosen kernel-ctrr-to-be-enabled is not a u32 0.
- With the stage 3 images \(boot image sha256 d22b338c and 0a8ff0a6, 2026-12-07\) and the 2 GiB window of board.toml the kernel ran through IOKit, the BSD start and APFS to the root device wait.
- With the stage 4b image \(boot image sha256 f6d9e8e7, 2026-12-08\) pmap\_startup and vm\_page\_bootstrap read 476289 free and 47999 wired pages with slot a active \(round unixnu-s4b\) and 476288 and 48000 with slot b \(round unixnu-s4b-b\). Two slot b boots of the 71b602c kernel read 47996 and 47994 wired pages. The count changes from boot to boot on either slot: arm\_vm\_init slides the physical aperture by a random page offset below 1 GiB, drawn by early\_random\(\) from the ADT's random-seed and the timebase, and takes 52, 51, 50 or 49 L3 table pages behind it as dynamic\_memory\_begin lies 0, 2, 4 or 6 MiB into an 8 MiB block \(osfmk/arm64/arm\_vm\_init.c of xnu-12377.121.6\).
- The live FDT read under MicroOS on 2026-11-09 and the one read under stock Android on 2026-12-07 carry the same /memory and /reserved-memory: 41 nodes with reg in each, and no reg differs.
- The stage 6a payload of 1b78d18 passes check-tb321fu-adt.py against both live FDTs \(payload 5a449977 of boot image sha256 6a43d6e5, 2026-12-09\).
- With the stage 6a image \(boot image sha256 6a43d6e5, round unixnu-s6a, 2026-12-09\) launchd ran dyld, and 90.6 s after the takeover, 0.3 s after dyld mapped its cache, the kernel panicked with pmap\_enter\_options\_internal: attempt to map illegal VA 0x767a000000. The check fires on an address at or above the pmap's max, which is 1 &lt;&lt; pmap\_user\_va\_bits \(XNU osfmk/arm/pmap/pmap.c:6225, 3077, 12958 at ac9718fb\), and pmap\_user\_va\_bits is 64 - T0SZ\_BOOT. With 4 KiB pages and \_\_ARM64\_PMAP\_SUBPAGE\_L1\_\_, which UniXNU's BCM2837.h sets, T0SZ\_BOOT is 26 \(proc\_reg.h:1092\), so user pmaps spanned 38 bits, 256 GiB: that kernel's \_pmap\_user\_va\_bits is mov w0, \#38. UniXNU's macos-user-address-space.patch sets the user map max to 0x7FFFFE000000, and that kernel's arm64\_pmap\_max\_offset\_default reads 0x7ffffe000000, which exec gives every 64-bit map \(mach\_loader.c:817, vm\_map.c:19589\), so the VM took a mapping the pmap could not hold. 0x767a000000 is 474 GiB, inside the 455 to 512 GiB that the same patch says xzone malloc maps with VM\_FLAGS\_FIXED. That patch takes a 47-bit TTBR0 from the board port, as UniXNU-sheng's T0SZ\_USER gives it. patches/xnu-12377/sheng-user-va-47bit.patch carries it: user pmaps take a four-level 4 KiB layout with T0SZ 17, each core sets that TCR with TTBR0 walks off once it runs at kernel addresses and turns them on when TTBR0 holds the empty table or a user table, and TTBR1 keeps T1SZ\_BOOT, 38 bits.
- Three more values kept the boot width after the T0SZ\_USER change. sleh.c's PAC error code match on EnhancedPAC2 cores masked from bit 38, so a user fault above 256 GiB would read as a pointer authentication failure; sheng-user-va-47bit.patch takes sheng's T0SZ\_USER line for it. Whether this SoC's cores take that branch \(gARM\_FEAT\_PAuth2\) is not read. machdep.virtual\_address\_size reported 38 \(bsd/dev/arm64/sysctl.c\), which user code reads to size pointer masks, and gT0Sz held 26: tb321fu-user-va-width.patch sets both to the user range. The 193fd06 kernel's \_virtual\_address\_size stores mov w8, \#38 and its \_gT0Sz reads 26.

### Completion criteria {#memory-completion}

- DarwinBoot places the kernel inside RAM\_High and the kernel maps it.

### Current limits {#memory-limits}

- The live FDTs were read under MicroOS and stock Android only.
- The 47-bit user range has not booted on the tablet.

### Next action {#memory-next_action}

- Boot stage 6a with sheng-user-va-47bit.patch and read launchd past dyld's cache map.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

### Hardware and dependencies {#storage-inputs}

- UFS on LUN0, userdata 256 GiB at LBA 3613096.
- The host at 0x1d84000 and the UFS\_PHY power domain and clock branches at GCC 0x177000, the apps SMMU at 0x15000000 and the UFS stream 0x60 \(Linux sm8650.dtsi ufshc, apps\_smmu, gcc-sm8650.c\).

### Configuration {#storage-configuration}

- ShengUfs pinned at 99d8bcd3, with patches/ufs/series.
- The root image carries one policy table per window, OS.vroot, SystemOS.vroot and App.vroot, as data objects of a version 2 SHNGROOT manifest after the three windows. scripts/policies/26C5035r holds each window's signed header, its verification record and the one public anchor.
- The kernel links the source storage archive: the IOBlockStorageDevice base registered below the loaded IOStorageFamily class, the patched NativeUfs.cpp, UniXNU's NativeRamBlock.cpp with patches/ramblock, package/SourceStorage.cpp, SourceRootPolicies.cpp, SourceRootBinding.cpp, BootWatchdogPolicy.c and BootLog.c, VerifiedRoot's verified\_root.c and xnu\_crypto.c, and the anchor.
- For the root, native-ufs-root=1 with native-source-storage=1, the runtime reads the root policies DarwinBoot hands over in /chosen/memory-map and opens each with the anchor, loads APFS, registers NativeRamBlock beside the storage classes, starts ShengUfs, and then starts NativeRamBlock on the Data seed of /chosen/memory-map, as UniXNU-sheng's SourceStorage.cpp does. A root boot with no seed stops with a panic that names it.

### Procedure {#storage-procedure}

- Probe the UFS host and the SMMU from RAM, then the userdata bounds, then write the root image from MicroOS.
- Actions &gt; userdata makes the policy tables with scripts/make-tb321fu-root-tables.py, then builds userdata-root.img and userdata-root.json with them on the macOS runner. With its sign input it signs the policy headers and uploads them as root-policies. With its upload input it encrypts the image with age to the two recipients of .github/age-recipients and uploads userdata-root.img.age and userdata-root.json as one artifact.
- The headers and the anchor of a sign run go in scripts/policies/26C5035r, one directory per window.
- The kernel job of Actions &gt; package runs scripts/build-tb321fu-source-storage.py, the last entry of \[kernel\] archives, which exports the ShengUfs pin, applies patches/ufs/series, runs the checks and builds build/tb321fu-source-storage/libTb321fuSourceStorage.a. After the link it runs scripts/check-tb321fu-kernel.py on kernel.macho.

### Development findings {#storage-findings}

- userdata is LUN0 entry 16, LBA 3613096 to 70721959, 4096 byte blocks. The UEFI block devices sit on the payload RAM disk only.
- With the stage 3 images \(boot image sha256 d22b338c and 0a8ff0a6, 2026-12-07\) the kernel loaded APFS and waited for the root IOMedia by its UUID \(the Waiting on line\) until the bite.
- UniXNU's userdata build \(scripts/unixnu/userdata.py at the pin\) writes the OS, SystemOS and App disk images of the IPSW, byte for byte and 1 MiB aligned, behind a 1 MiB SHNGROOT manifest, and each --object file after them, 1 MiB aligned, as a version 2 data object. Its report userdata-root.json carries image\_bytes, image\_sha256, the manifest's SHA-256 and the offset, size and SHA-256 of each window and each object.
- ShengUfs 99d8bcd publishes a window only once an owner signed policy for its size verifies, and checks every 4 KiB block it reads against the policy's table before it serves it \(NativeUfs.cpp configureVerification and doAsyncReadWrite\). A whole policy does not fit the boot image: the OS window alone is 3538432 blocks, 113229824 bytes of SHA-256, beside the 87547904 byte ABL budget for the kernel and ramdisk. So the payload carries the 544 byte signed headers only, and the driver reads each table from the data object &lt;window&gt;.vroot of the root image \(readPolicyTable\), which VerifiedRoot's vr\_open checks against the table digest the header signs, bytes 88 to 119.
- scripts/make-tb321fu-root-tables.py streams each window's raw disk, read the way UniXNU's userdata build reads it \(hdiutil on macOS\), into VerifiedRoot's manifest.make with a key the run makes, as UniXNU's make-root-policies.py makes it, and keeps the table only, with no copy of a window on the runner disk. A table is the SHA-256 of each 4 KiB block, so the same images give the same tables under any key: each one is checked against the committed header of scripts/policies/26C5035r before the build, and the headers of the run's own key are dropped with the key.
- A sign run copies one window at a time out of the built image, checks it against its whole signed table with VerifiedRoot's C check \(verify\_image.py\), removes the copy, and keeps each window's 544 byte header, its verification record and the 395 byte public anchor. The record leaves out verify\_image.py's trusted\_key\_sha256: it is the sha256 of trusted-key.bin beside it, and a secret scanner reads the line as a key. Every check takes that digest from trusted-key.bin and compares it with bytes 120 to 151 of the header: the table pass, the userdata check, the source storage recipe against the anchor it compiles into the kernel, and scripts/check-tb321fu-kernel.py against the \_verified\_root\_key bytes of the linked kernel. Its upload guard refuses any other file, a record that carries trusted\_key\_sha256 and any file with a PRIVATE KEY line, and the private key is removed before the upload.
- The sign run \(userdata run 48044640277 on eb808e6, 2026-12-08\) made the three tables in 3 min 45 s and the 17603493888 byte image in 77 s: OS 3538432 blocks, SystemOS 712192 and App 13312, their tables 113229824, 22790144 and 425984 bytes after the windows. VerifiedRoot's C check passed every block of the three windows, each carved out of the image with 50 GiB or more free. The three headers carry the OS profile's image sha256 and volume UUID and one anchor, sha256 5059b92b. scripts/build-tb321fu-source-storage.py refuses a header whose volume UUID, bytes 40 to 55, is not the profile's, or whose image size, bytes 24 to 31, is not the image\_bytes of its verification record. It also refuses one whose size is not its block size times its block count, bytes 16 to 23 and 32 to 39, which fails closed: a window that does not end on a whole block stops the build. The three windows end on whole 4096 byte blocks. The committed records are that run's with trusted\_key\_sha256 taken out. The runner had 96 GiB free at the start, OpenSSL 4.1.0 on PATH and openssl@3 3.5.9 for the headers.
- scripts/check-tb321fu-userdata.py reads the manifest back against the report and the committed headers: version 2, the windows, then one &lt;window&gt;.vroot object per window in window order, each object 32 bytes a block of its window and its SHA-256 the header's table digest, each window the size and image the header signs, and the last object ending the image. It hashes the image, each window and each object, refuses a nonzero byte outside the manifest, the windows and the objects and an image past the userdata of board.toml, and mounts each window read only to apply the account, home, automatic login, kcpassword and Setup Assistant rules of check-tb321fu-seed.py.
- patches/ufs keeps every change of ShengUfs inside the ranges scripts/build-tb321fu-source-storage.py names by patch: NativeUfs.cpp 92 to 100 \(0001\), 180 to 222 and 995 to 1012 and new lines after RootQueue.h line 2 \(0002\), 824 to 859 and 2167 to 2216 \(0003\). The build applies each patch alone to the pin and checks it against its own ranges, then the series against them all. A patch outside them, or a patch the list does not name, stops the build. Three fixture patches that apply to the pin are refused at every build: RootLayout.h line 108, a line added inside hostStopQueue at RootQueue.h line 18, and the store write at NativeUfs.cpp line 1328.
- 0001 makes read32 and write32 two functions that the compiler keeps out of line, one ldr and one str of a w register with register operands, so no access writes back and no store takes wzr. At stage 4 a post-index load from the SMMU's S2CR faulted, ESR 0x96000010. The build disassembles both functions and refuses anything but one such access, and refuses fixtures holding the stage 4 load and a store of wzr.
- 0002 moves probe 2's power and clock test into ufsBusRefusal in RootQueue.h, which probe 2 and hostBringUp both call: the UFS\_PHY GDSC on, and the AXI and AHB branches enabled with AXI's CLK\_OFF clear. hostBringUp reads those three GCC words at 0x177000 before its first host read and stops on a refusal, then hostTakeoverCheck refuses a host whose MEM\_CFG bit 0 selects MCQ, since ShengUfs rings the legacy doorbell only. CAP bit 29 is printed and never refused: Linux gives sm8650 UFSHCD\_QUIRK\_BROKEN\_LSDBS\_CAP and rings the legacy doorbell there. Probe 2 also prints MEM\_CFG, AHIT and both doorbells, and CAP bits 29 and 24 decoded.
- 0003 makes probe 7 a dry run of the UFS route: it maps the SMMU's 0xd0000 bytes as the root path does, allocates a physically contiguous 139264 byte buffer \(kDmaBytes, which a build case compares\), runs planUfsSmmu for stream 0x60 and prints the plan, every valid group's SMR and S2CR and banks 63 to 70, writing nothing. Probe 10 prints the group and bank its route took, and probe 11 every window and data object of the manifest with its SHA-256 head.
- package/SourceStorageGate.h starts the driver only for native-ufs-probe 2, 7, 10 or 11 alone, or native-ufs-root=1 and native-source-storage=1 together, and panics on any other value or mix and on sheng-wifi, sheng-dpu or sheng-dpu-scanout beside them. Probes 3 to 5 and 9 zero the firmware's request list and aim the host's DMA there, 12 and 13 start the root. With none of the three arguments the runtime returns at once.
- UniXNU's NativeRamBlock.cpp weak imports native\_ufs\_store\_write\_cached, which ShengUfs 99d8bcd does not define, and an undefined weak import fails the arm64e kernel link. patches/ramblock/0001-tb321fu-store-write-through.patch takes out that import and the write back path that tests for it, so the Data store writes through with forced unit access. scripts/build-tb321fu-source-storage.py also compiles the file without the patches and refuses it by the symbol check.
- patches/ramblock/0002-tb321fu-store-stops-the-boot.patch adds PersistStop.h to NativeRamBlock: with sheng-data-persist=2 \(store mode 2\) the end of attachStore panics NativeRamBlock: persistent store state &lt;n&gt; on state 0 \(not opened\), 4 \(refused or failed to open; a failed restore happens in mode 1 only\) and 7 \(no Data of this seed, no reset asked\), and directReadWrite, the only I/O path of a mode 2 store, which is always direct, panics on state 5 \(a store read or write failed\), naming the read or write, its size and its Data offset. Without them NativeRamBlock would run Data from the seed alone, or fail the request and every later write. The recipe finds one stop at the end of attachStore and one in directReadWrite's store error block, refuses the pin's file and a stop moved out of directReadWrite, and runs scripts/ufs-cases/PersistStop.cpp. Each package run builds its own Data seed, so a 6c boot after a 6c-first boot takes an image with the same seed: a store of another seed reads as state 7.
- The root path starts the log writer after NativeRamBlock. ShengUfs 99d8bcd opens the log window only with sheng-log=1 and once it has read the root layout \(native\_ufs\_log\_open answers no root layout before\), so the writer asks again every second until then, and any other refusal stops it with its reason on the console. scripts/build-tb321fu-source-storage.py runs scripts/ufs-cases/BootLogOpen.cpp, the host case of the log open rule, at every build.
- The macOS profile's kernel defines PE\_builtin\_boot\_args itself, a weak empty string that a board object may replace \(UniXNU profiles/os/macos-27.3-26C5035r kperf-static-if-builtin-args.patch\). The archive defines none, and scripts/check-tb321fu-kernel.py takes only that one weak definition with an empty first byte in the linked kernel.
- board.toml selects ArmDTPlatform, ArmCpu, XnuPrelink and DarwinBoot only, so the build tree links neither VerifiedRoot nor VirtioMmioBlock, whose VerifiedBlockPolicy.h NativeUfs.cpp includes: the first kernel job with the archive \(package run 48053697422\) stopped there on verified\_root.h. scripts/build-tb321fu-source-storage.py takes both from the UniXNU checkout the tree's components.toml links to.
- With the stage 5a-hc image \(boot image sha256 5cc953c9, round unixnu-s5a-hc, 2026-12-08\) probe 2 read the UFS host as the ABL leaves it: the UFS\_PHY GDSC on \(f822f800\), AXI 00000001 and AHB 80000003, the host read, CAP f5c7031f with LSDBS 1 and 64AS 1, version 00000400, IS 00000400, HCS 0000010f, HCE 1, both doorbells 0, MEM\_CFG 0, AHIT 0 and the request list at d2f34000. Two bits are readings, not checks: AHB bit 31 \(CLK\_OFF\) set beside bit 1 \(HW\_CTL\) is the AHB branch idle under hardware gating, and IS bit 10 is UIC command completion, left by the boot loader's last UIC command. Neither is in kUfsFatalStatus, 0x71880, and the bus clock test takes AHB bit 0 alone.
- With the stage 5a-smmu image \(boot image sha256 766c588c, round unixnu-s5a-smmu, 2026-12-08\) probe 7 read sCR0 002d0406, 107 stream match groups, 71 context banks and 128 pages, as the USB console's survey, and planned stream 0x60 for its 139264 byte buffer at 0x8cbbc5000: group 105, bank 69, no reuse, no error. Two groups were valid: group 3, SMR 80021c00 and S2CR 00000003, which matches stream 0x1c00 with mask 0x2 and translates through bank 3, a route the boot loader leaves for another master \(a reading\), and group 106, the USB console's stream 0x40 through bank 70. Banks 63 to 69 read CBAR and CBA2R 0 with SCTLR bit 0 clear, and bank 70 the console's CBAR 00010000, CBA2R 00000001 and SCTLR 0. scripts/ufs-cases/SmmuPlan.cpp plans the same route from that printout, scripts/ufs-cases/smmu-5a-smmu.txt, at every build, and moves to bank 68 when bank 69 is held by another stream or translates.
- With the stage 5a image \(boot image sha256 3bc6f1df, round unixnu-s5a, 2026-12-09\) probe 10 brought the host up through group 105 and bank 69, the route the 5a-smmu round planned dry, read the LUN0 GPT and userdata's first block, and panicked with userdata first=3721a8 last=43721a7 \(3613096 to 70721959\), block0 magic 00000000 00000000, manifest status 1 and no window or object, as no root image is written yet. The LUN0 GPT read byte equal to the 2026-12-08 save right before the preset and again after the return. ext4magic 000a and ext4blocks 1048577 are a reading, not checked: the bytes of Android's f2fs at the ext4 superblock offsets.
- Round unixnu-s5b \(2026-12-09\) wrote the root image of userdata run 48091863083 on 1a1fbd6 \(artifact 16187060210, 17607796791 bytes\) to userdata from MicroOS: 17603493888 bytes, read back with O\_DIRECT as sha256 35b1c581c7074c626b4b3750af93901a988425e42671f1aaeafd7fd6e13de199, the image\_sha256 of its userdata-root.json. The LUN0 GPT read byte equal to the 2026-12-08 save before and after the write.
- With the stage 5c image \(boot image sha256 9abe38ba, round unixnu-s5c, 2026-12-09\) probe 11 read manifest status 0 with three windows and three objects, and each name, offset, size and SHA-256 head equal to that userdata-root.json, each window's first block read. The gpt words, bytes 512 to 519 of a window, where a disk with 512 byte sectors holds its GPT header, read 00000000 00000000 in all three windows. A window is the raw disk of its IPSW disk image, and these three are APFS containers with no partition map: a read from MicroOS \(round unixnu-s5c-read\) found NXSB at byte 32 of each window, a 4096 byte block size whose block count gives the window's size exactly, and no GPT header at byte 512 or 4096. The root path reads no partition map in a window: ShengUfs waits for the IOMedia of the window's signed volume UUID below the window \(NativeUfs.cpp mediaWithUuidExists\), and package/SourceRootBinding.cpp takes the root by that UUID through up to 64 providers. Whether APFS attaches to a window with no partition map on this kernel is not read yet.
- At the stage 5a-hc, 5a-smmu, 5a and 5c rounds the runtime printed SourceStorage: classes registered below IOStorageFamily, base size 144: the loaded IOBlockStorageDevice is the size the archive compiled with the macOS target header.
- ShengUfs's own host checks run with AddressSanitizer and UndefinedBehaviorSanitizer at every build: check\_root\_path\_host.py, SmmuTakeover and TransferPoll. Its RootCommands case does not build at 99d8bcd: RootCommandsBridge.cpp has no IOLockTryLock, which RootCommands.h calls. The build's own cases cover ufsBusRefusal, hostTakeoverCheck and the gate.
- With the stage 6a image \(boot image sha256 6a43d6e5, round unixnu-s6a, 2026-12-09\) ShengUfs published SystemOS, App and OS, and each volume was ready, OS at +0.889 s on the console. The kernel mounted the OS volume as the root \(BSD root: disk7s1\), and the owner check accepted it with no rootvp panic. load\_init\_program mounted the SystemOS and App cryptexes and the Data volume from the seed on NativeRamBlock \(owner Data: 18 firmlinks set, 1 skipped, status 0\), then loaded /sbin/launchd.
- scripts/check-tb321fu-kernel.py also requires \_pmap\_apply\_user\_tcr defined, \_pmap\_user\_va\_bits to return 47, the machdep.virtual\_address\_size handler to report 47 and gT0Sz to hold 17, and refuses a kernel with 38, 38 or 26 there.
- With the stage 6a image \(boot image sha256 6a43d6e5, round unixnu-s6a, 2026-12-09\) every Data write failed from +2.697 s: IOBlockStorageDriver could not start the request, disk1s1 was not ready and APFS's cluster\_push failed with 16, so the watchdogd policy was not written \(error 16\), and APFS tried again every 13 to 16 s. disk1 is the 237 GiB seed, and NativeRamBlock returns kIOReturnNotReady to every write of a disk above 0x80000000 bytes until the store makes it direct \(NativeRamBlock.cpp:471-495 at 737f6da\), which store mode 0 never does. XNU's IOService::errnoFromReturn maps kIOReturnNotReady to EBUSY. patches/ramblock/0001 does not touch that path. Stages 6a and 6b take the 1 GiB seed.

### Completion criteria {#storage-completion}

- The root mounts from userdata and launchd starts.

### Current limits {#storage-limits}

- No boot has run launchd past dyld's cache map.

### Next action {#storage-next_action}

- Boot stage 6a: the root from userdata by the OS volume UUID and Data from the 1 GiB seed in RAM, with no write to userdata.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- NT36523 panel, 1600x2560 portrait, lit by the ABL; splash region 0xd5100000, 0x2b00000 bytes.

### Configuration {#display-configuration}

- SimpleFbDxe on the ABL scanout.

### Procedure {#display-procedure}

- Read the panel at each stage.

### Development findings {#display-findings}

- No display driver runs; the ABL mode stays as lit.
- The kernel console draws as text on the boot framebuffer only with vc-text=1: DarwinBoot passes v\_display 1 \(BootVideo.h\), and PE\_create\_console then starts the console in graphics mode unless vc-text=1 is set \(pexpert/arm/pe\_init.c of the patched xnu-12377 tree\). No source of that tree reads -v, and the stage 2 image carried -v alone. board.toml kernel\_args carry vc-text=1.
- DarwinBoot reads the GOP as video base 0xD5100000, 1600x2560, row 6400 bytes, 32 bpp \(stage 2, 2026-12-07\).
- tb321fu.dsc holds the framebuffer PCDs that SimpleFbDxe reads. DarwinBoot passes the GOP mode to the kernel in its boot arguments.
- With /reserved-memory/splash\_region in the DTB the panel stays lit through the ABL handoff and the a97c57c menu image draws \(stage 1, 2026-12-07\).
- With vc-text=1 the kernel console drew as text over the whole portrait panel, its lines across the short side \(stage 3a, boot image sha256 15eef571, 2026-12-07\).
- With the stage 3 images \(boot image sha256 d22b338c and 0a8ff0a6, 2026-12-07\) the console drew the kernel log to the root device wait and the watchdog lines.

### Completion criteria {#display-completion}

- The menu draws with the right geometry and colors.

### Current limits {#display-limits}

- Portrait under WindowServer is untested on any UniXNU port.

### Next action {#display-next_action}

- Read the panel at a stage 6a round when the USB console gives no line.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Power and volume down on the PMK8550 PON, volume up on PM8550 GPIO6, NT36523N touch on SPI4.

### Configuration {#input-configuration}

- ShengKeyInputDxe from uefi-sheng reads the three keys; the wiring matches sheng.

### Procedure {#input-procedure}

- Move the menu highlight with the keys on a stage 1 or 2 boot.

### Development findings {#input-findings}

- The keys are read through the SPMI observer channel only.

### Completion criteria {#input-completion}

- The keys move the menu and touch moves the pointer in macOS.

### Current limits {#input-limits}

- Touch is not started.

### Next action {#input-next_action}

- Use the keys on a stage 6a boot.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 750 with the Lenovo signed zap shader from the tablet's vendor firmware.

### Configuration {#gpu-configuration}

- None yet.

### Procedure {#gpu-procedure}

- Join the GPU firmware into the payload on the build host, never in CI.

### Development findings {#gpu-findings}

- The Y700 zap differs from the TB710FU zap; its pin changes in the kernel.

### Completion criteria {#gpu-completion}

- A known frame renders through Metal.

### Current limits {#gpu-limits}

- Not started.

### Next action {#gpu-next_action}

- After a desktop.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- WCN7850 on PCIe0.

### Configuration {#network-configuration}

- None yet.

### Procedure {#network-procedure}

- After a desktop.

### Development findings {#network-findings}

- None yet.

### Completion criteria {#network-completion}

- Wi-Fi joins a network.

### Current limits {#network-limits}

- Not started.

### Next action {#network-next_action}

- After a desktop.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`not-applicable`

### Hardware and dependencies {#audio-inputs}

- WCD9390 and two AW88461.

### Configuration {#audio-configuration}

- None.

### Procedure {#audio-procedure}

- None.

### Development findings {#audio-findings}

- Audio is not part of this port.

### Completion criteria {#audio-completion}

- None.

### Current limits {#audio-limits}

- Out of scope.

### Next action {#audio-next_action}

- None.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- The Gunyah watchdog, 32 s at most, the PMIC SDAM reboot reason at SID 0 0x7148, and the TCSR download mode word at 0x1FD9000 through the SCM IO calls.

### Configuration {#power-configuration}

- With uefi-watchdog=1 and autoreset= the kernel pings the armed watchdog once while its tunables load, takes it over at EARLY\_BOOT, pings it every 10 s and stops autoreset= seconds after the takeover, so the bite comes 20 to 30 s later. Without autoreset=, or with one outside 1 to 2400 s, it takes nothing over and the bite comes within 30 s. uefi-watchdog-hang= stops the pings at that second and masks interrupts in the pinging thread a second later.
- SEC writes the reboot reason 0x04, arms the watchdog at 30 s and hands its results to DXE in a HOB. DXE logs them and pings at once, then every 2 s for DEAD\_MAN\_BUDGET seconds.
- DEAD\_MAN\_BITE\_PROBE TRUE masks interrupts after the first DXE ping and spins. With no bite in 120 s it sends PSCI SYSTEM\_RESET.
- The boot shim clears the TCSR download mode bits \(0x1FD9000, mask 0x30\) through the SCM IO calls and turns SDI off, then arms the watchdog at 30 s, before it copies the FD. It hands SEC the word it read and its results, and SEC reads the word back, all for the DXE log.

### Procedure {#power-procedure}

- A short budget build and a bite probe at stage 1.

### Development findings {#power-findings}

- The SDAM write checks the arbiter version, the APID owner and the peripheral type 0x2e and subtype 0x01 first. DXE runs the same checks read only and logs the one that refuses.
- With the a97c57c images \(stage 1, 2026-12-07\) the bite after the 180 s budget, the bite after a 20 s budget and the bite with interrupts masked each landed in fastboot by the preset.
- With the stage 2 image \(boot image sha256 a5b03f08, 2026-12-07\) the bite after ExitBootServices landed in fastboot by the preset 54 s after fastboot boot; the panel went dark about 37 s after the hand-off screen drew.
- With the stage 3a image \(boot image sha256 15eef571, 2026-12-07\) the kernel pinged 333 ms after the firmware's last ping and took the watchdog over 491 ms after its own ping. It panicked before its thread printed ping 1: the panic masks interrupts on cpu0, so no ping follows. The panel went dark 38 s after the first frame of the kernel console \(37 s after the hand-off screen at stage 2\), and the bite landed in fastboot by the preset 55 s after fastboot boot.
- With the stage 3a2 image \(boot image sha256 6bb917d2, 2026-12-07\) the thread drew ping 1 after No POST boot-arg set \(kernel\_do\_post\) and before the BSD copyright, and no ping 2 before the panic; the bite after ping 1 landed in fastboot by the preset 55 s after fastboot boot. That ping 1 printed 0 s: the kernel of that image started its count at 0. tb321fu\_watchdog.c measures the second before the first ping.
- With the stage 3a3 image \(boot image sha256 d22b338c, autoreset=120, 2026-12-07\) the kernel pinged 333 ms after the firmware's last ping and took the watchdog over 492 ms after its own ping. Its thread printed ping 1 at 0 s and a ping every 10 s to ping 7 at 60 s, then the deadline line at 120 s after 12 pings, and the bite landed in fastboot by the preset 163 s after fastboot boot. No bite came between the takeover and the deadline.
- With the stage 3b image \(boot image sha256 0a8ff0a6, autoreset=300 uefi-watchdog-hang=60, 2026-12-07\) the thread printed ping 1 to ping 6 at 0 to 50 s and the hang line at 60 s, and printed no ping after it. The panel went dark about 26 s after the hang line, and the bite landed in fastboot by the preset 104 s after fastboot boot.
- disable-watchdogd=1 disables com.apple.watchdogd in launchd's /private/var/db/com.apple.xpc.launchd/disabled.plist. package/BootWatchdogPolicy.c writes that one job, cut from UniXNU-sheng's \(MIT\), and patches/xnu-12377/tb321fu-boot-watchdog-policy.patch calls it in load\_init\_program after the Data mount, where UniXNU's own call needs BootProgress. A failure prints tb321fu watchdogd: &lt;file&gt; not written, error &lt;n&gt;, naming disabled.plist or the disabled.migrated marker, and the boot goes on; success prints tb321fu watchdogd: launch policy written, error 0. It pings no Gunyah watchdog and starts no kernel thread, so the kernel half of the dead man stays as it is. scripts/check-tb321fu-kernel.py finds the call in load\_init\_program. limingerf/UniXNU-tb710fu also stops watchdogd's critical exit panic \(patches/xnu/core/0015\); this port does not.
- With the stage 4-smp image \(boot image sha256 1bb845b6\) and the stage 4b image \(f6d9e8e7\) the thread printed ping 1 to ping 7 and ping 13 and the deadline line after 18 pings. The bite landed in fastboot by the preset 223 s after fastboot boot for the stage 4-smp image, and for the stage 4b image 224 s after it with slot a active and 222 s with slot b \(2026-12-08\).

### Completion criteria {#power-completion}

- Every reset lands in fastboot or a plain boot of slot b.

### Current limits {#power-limits}

- Battery and charging are not started.

### Next action {#power-next_action}

- Ping the watchdog from the kernel's system sleep path before the first boot to a desktop.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- The stock dtb\_b device tree 006.dtb, the AOSP test key, boot\_a of 100663296 bytes.
- The IPSW of the OS profile: its kernelcache, trust caches and OS image.

### Configuration {#packaging-configuration}

- Header v2, os\_version 14.0.0, patch level 2026-05-05, rollback index 1777939200. The builder pins 006.dtb by sha256 and refuses a kernel and ramdisk past the 87547904 byte ABL budget.
- board.toml \[\[bootimg.dtb\_node\]\] adds /reserved-memory/splash\_region \(0xd5100000, 0x2b00000, label cont\_splash\_region\) to 006.dtb.
- The builder compiles the board's own BootShim, firmware/BootShim/BootShim.S.

### Procedure {#packaging-procedure}

- scripts/build-tb321fu-bootimg.py for stage 1: the menu images with a FAT ramdisk holding only EFI/UniXNU/unixnu.toml, the bite probe with --ramdisk none.
- Actions &gt; package builds the kernel, the Data seed and the trust cache on macos-26 with Xcode 26.6, and packs the kernel as kernel.lzma with scripts/pack-tb321fu-kernel.py. It encrypts each file of the three artifacts with age 1.4.0 to the two recipients of .github/age-recipients, and each artifact carries a SHA256SUMS of the .age files.
- Before a payload build each .age file is decrypted with age -d -i and the identity of one of the two recipients.
- The kernel job runs unixnu fetch ShengUfsPort before unixnu build kernel, so the build links the ShengUfs pin at tree/refer/ShengUfsPort for scripts/build-tb321fu-source-storage.py. The kernel artifact carries the recipe's root-policies.bin and its report as source-storage.json, encrypted like the kernel.
- Before a payload build root-policies.bin goes to build/tb321fu-source-storage of the UniXNU tree, where board.toml \[payload\] root\_policies names it, and the payload carries it as kernel.macho.vroot.
- unixnu build payload with kernel.lzma, the Data seed, the trust cache and UNIXNU\_UNIQUE\_CHIP\_ID, then scripts/check-tb321fu-payload.py --stage on the payload before the boot image is sent.
- From stage 3 the payload takes the kernel of scripts/prepare-tb321fu-kernel.py: UniXNU's entry probe on the plain kernel.macho, then UniXNU's source crypto seal with the payload's kernel arguments, then the LZMA pack of pack-tb321fu-kernel.py.

### Development findings {#packaging-findings}

- The ABL reads the v2 DTB section; the DTB is not appended to the kernel.
- With no ramdisk UniXNU takes its built-in menu: 10 s to Return to firmware, then BDS finds nothing to boot and powers the tablet off 10 s later.
- Without /reserved-memory/splash\_region in the DTB the ABL powers the display and controller down before the jump; the stock 006.dtb has none.
- Each Data seed holds no account and no automatic login, and Setup Assistant runs on first boot. scripts/check-tb321fu-seed.py mounts each seed read only and refuses an account from uid 500, a home, autoLoginUser, kcpassword, .AppleSetupDone or Library/Managed Preferences/com.apple.SetupAssistant.managed.plist, and a users directory without root.plist, a missing or linked Users or a linked loginwindow plist.
- The store's Data seed, data.dbr, is 237 GiB: userdata of 274877906944 bytes less the root image of this OS profile \(17466130432 bytes on limingerf/UniXNU-tb710fu\), the 4 MiB store guard, the 1024 MiB log reserve and the store header and bitmap, rounded down to a GiB and one GiB less, as seed-data-grow.py --auto sizes it.
- The seed job also builds data-ram.dbr for stages 6a and 6b: make-macos-data-seed.py runs a second time with --gib 1 and the same volume UUID, so it is a second copy of the template in its own 1 GiB container. UniXNU's NativeRamBlock keeps a disk of at most 0x80000000 bytes in RAM pages and takes its writes there \(drivers/RamBlock/NativeRamBlock.cpp:379 and 497-506 at 737f6da\), and a larger disk takes writes only through the store \(:471-495\). The job reads each seed's logical\_bytes from its seed check and stops on any size but 237 GiB and 1 GiB. scripts/check-tb321fu-payload.py reads the DBRDISK1 header of the seed each xnu entry's initrd names, and refuses one above 0x40000000 at stages 6a and 6b, and one of 0x80000000 or less at 6c-first, 6c and routine.
- board.toml \[payload.adt\] packed\_data\_ramdisk names the seed's memory-map record PackedRAMDisk, and DarwinBoot hands the DBRDISK1 file of about 20 MiB to the kernel as it is. Under RAMDisk DarwinBoot sizes a dense copy at the seed's logical 237 GiB and refuses the boot with Bad Buffer Size at its window check, before it copies anything.
- scripts/check-tb321fu-payload.py reads unixnu.toml and each xnu entry's own &lt;path&gt;.adt back from the payload FAT and checks the entry against one stage of README.md Stages, its chip id and its memory-map records in that ADT. An entry holds only id, title, type, path, initrd, args and enabled, since UniXNU appends a menu choice's confirm\_args to args at boot. Its arguments are an allowlist: -v, vc-text=1, uefi-watchdog=1 and an autoreset of 1 to 2400 s before the routine image, uefi-watchdog-hang of at most the autoreset less 10 on stage 3 only, usb-console=1 on stages 4 to 6c, smp=1 on stage 4-smp only and never beside native-ufs-probe, native-ufs-root, native-source-storage, sheng-log or sheng-data-persist, native-ufs-probe=2 on stage 5a-hc, 7 on 5a-smmu, 10 on 5a and 11 on 5c and on no other stage, and the storage arguments of the stage. Both numbers are decimals with no leading zero: XNU's boot argument parser reads a leading 0 as octal and copies the whole value as text when a digit is not octal \(pexpert/gen/bootargs.c\), so autoreset=0999 would give a deadline of about 3.75 million seconds. From stage 6a the arguments also carry disable-watchdogd=1, sched\_preemption\_disable\_debug\_mode=0 and interrupt-masked-debug-mode=0. At stages 3 to 6c it takes the report of prepare-tb321fu-kernel.py with --prepared: each xnu entry's arguments must be the line the kernel was sealed with, the carried kernel the prepared one, and the probe options the bars alone \(--no-reset\). /chosen unique-chip-id must equal the value file \(on the ramdisk of boot image sha256 bd24032b, the 6c image of 80f30b9, it reads the chip id equal and the entry's seed as 254476812288 bytes, 2026-12-09\), an initrd needs the memory-map record DarwinBoot takes for it \(PackedRAMDisk for a DBRDISK1 file, RAMDisk for a plain one, none without an initrd\), and a report that holds the chip id is withheld. From stage 6a it takes the root policies with --root-policies and the source storage report with --storage-report, and refuses a carried bundle other than the report's, a header other than the committed manifest.header.bin of its window, an anchor other than the committed trusted-key.bin, a memory-map without the RootPolicies record and a /defaults vmm-present other than 1. A report anchor that is no hex string fails as another anchor.
- board.toml \[adt.defaults.u32\] sets /defaults vmm-present to 1, as UniXNU-sheng does on this SoC with no Apple PMGR or SEP. AMFI then waits for no ApplePMGRNub, and unixnu build payload skips its PMGR check \(check\_native\_root\), which otherwise asks for pmgr=2 and runs llvm-nm on the kernel file, so a native UFS root takes the prepared LZMA kernel as stage 5 does. It also tells userland that it runs in a virtual machine.
- The prelinked kernel is 142737408 bytes, past the 84401632 bytes of ramdisk the ABL budget leaves beside the 3146272 byte kernel image \(the board's 544 byte BootShim and the FD\). kernel.lzma of that kernel \(8dda68d6, package run 47694628218\) is 23635440 bytes \(LZMA, 64 MiB dictionary\). With the Data seed file \(about 20 MiB\) and the trust cache \(451264 bytes\) the payload files come to about 43 MiB by these sizes, in a 56 MiB FAT \(board.toml \[payload\] size\_mib\).
- UniXNU's payload passes for panic\_screen and entry\_probe\_reset\_delay patch the kernel file in place and read it as a Mach-O: on kernel.lzma patch-xnu-entry-probe.py exits 1 with Not a 64-bit Mach-O and unixnu build payload stops there, before the seal. board.toml sets neither key.
- scripts/prepare-tb321fu-kernel.py refuses anything but an arm64e kernel collection, then runs the probe, the seal and the pack in that order, and stops when the seal fails: on a kernel without the source crypto bootstrap it stops with the seal's refusal. Its LZMA kernel expands byte equal to the sealed kernel in DarwinBoot's own C, and sealing that kernel again leaves it unchanged.
- patch-xnu-entry-probe.py at the UniXNU pin reads llvm-nm -n output by lines, and on the prelinked fileset llvm-nm prints a Symbols for &lt;entry&gt;: line per fileset entry, which it parses as an address. prepare-tb321fu-kernel.py gives it scripts/tb321fu\_symbols.py, the probe's own reader \(UniXNU 0c1bac3d, BSD-2-Clause-Patent\) limited to the Symbols for com.apple.kernel: section, and refuses a probe with no reader to replace. With the bars alone the probe changes 129 bytes of the kernel of package run 47750362509: the entry branch, the two caves and the MMU enable site.
- unique-chip-id is a random 64 bit value made for this tablet and kept out of the repository and its CI. The payload ADT carries it; the kernel, the Data seed and the trust cache do not. The keychain key derives from it, so the payload and boot image are not published.
- The kernel, data-seed and trustcache artifacts and the userdata-root image hold Apple's code and data, and CI uploads them only as age files. One recipient's identity is for the tablet and the other for the machine that builds the boot images. Neither identity is in the repository or its CI, and .github/age-recipients holds the public lines only. kernel-logs, userdata-report and userdata-root.json go up in the clear.
- With slot a active the ABL applies entry 36 of the stock dtbo\_a, the entry of msm-id 0x241 0x20000 and board-id 0x3000b 0, to the image's DTB. Applied with libufdt's ufdt\_apply\_overlay to 006.dtb with splash\_region, it returns 0 and gives a tree of 1135007 bytes. The kernel of the stage 4b image \(boot image sha256 f6d9e8e7, 2026-12-08\) ran to its deadline with slot a active \(round unixnu-s4b\) and with slot b \(round unixnu-s4b-b\).
- The ABL's device tree reaches the UniXNU RAM disk driver, which reads /chosen linux,initrd-start and linux,initrd-end, and DarwinBoot, which reads it only when the payload ADT carries /chosen/darwinboot-loader-inputs; board.toml asks for no such record. The kernel's device tree is the payload's kernel.macho.adt, and DarwinBoot's boot arguments carry the window, the image's end and the GOP mode.

### Completion criteria {#packaging-completion}

- unpack\_bootimg shows header v2 and the stock DTB, and the ABL budget check passes.

### Current limits {#packaging-limits}

- With clang 22.1.8 the panic screen of patch-xnu-entry-probe.py is 0xa37 bytes, past the 0xa30 bytes of padding the probe leaves after its two bar caves, and it refuses --panic-screen on this kernel. Stage 3 kernels carry the bars alone.
- scripts/tb321fu\_symbols.py stands in for the reader of patch-xnu-entry-probe.py at the UniXNU pin; at a pin whose reader skips the Symbols for lines, the copy and its override go.
- The kernel manages 2 GiB: at stage 6a it read 476296 free and 47992 wired pages and adopted no memory outside the DarwinBoot window. Every block written to the RAM seed is its own kernel page until the driver stops, and the owner Data mount firmlinks /System/Volumes/VM to /private/var/vm on Data, so swap files land in the same RAM. The 1 GiB seed leaves the kernel half its memory. How much stages 6a and 6b write is not read.

### Next action {#packaging-next_action}

- Build the stage 6a and 6b images on data-ram.dbr and the 6c-first and 6c images on data.dbr, all from one package run.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- The panel and the USB cable to the host, which fastboot uses. There is no UART.
- The DWC3 controller at 0x0a600000 and stream 0x40 on the apps SMMU at 0x15000000 \(Linux sm8650.dtsi usb\_1, apps\_smmu\), its QSCRATCH at 0x0a6f8800 \(dwc3-qcom.c SDM845\_QSCRATCH\_BASE\_OFFSET 0xf8800 in that window\), the USB30\_PRIM GDSC and clocks at GCC 0x139000 \(gcc-sm8650.c\), the USB2 and USB3 clock references at TCSR 0x1ff1118 and 0x1ff1108 \(tcsrcc-sm8650.c\), the eUSB2 PHY with the NXP PTN3222 repeater, and GPIO58, the gpio-usb2-port-mux between the USB 2 lines of the two USB-C connectors \(the MicroOS board device tree\).

### Configuration {#diagnostics-configuration}

- The DEBUG firmware writes its log on the framebuffer.
- vc-text=1 puts the kernel console on the panel as text.
- usb-console=1 also puts it on the USB cable: a CDC ACM port, 1209:0001 serial TB321FUXNU1, high speed, or full speed behind a full speed hub, with tb321fu usb: lines for each step and tb321fu cpus: lines with the running cores.
- Before the log, the shim and SEC paint one 409600 byte band per stage at the top of the panel.
- The stage 3 kernel carries the entry probe's bars below DarwinBoot's green hand-off band: blue at kernel entry with the MMU off, magenta right before the MMU is on.
- The kernel watchdog prints its takeover, the pings of the first minute and one a minute after, and its deadline or hang line on the console.

### Procedure {#diagnostics-procedure}

- Read the panel at each stage.
- From stage 4, scripts/read-tb321fu-console.py --out &lt;dir&gt; on the host, started before fastboot boot: it opens the port read only and writes console.log, console.raw and capture.log.

### Development findings {#diagnostics-findings}

- The dead man lines show the reboot reason and the watchdog state.
- The USB console takes the controller as the firmware left it and turns on no rail, clock, PHY or repeater. It reads the USB30\_PRIM GDSC and the core, NoC and AXI clocks first, a NoC or AXI branch with hardware gating on or its NoC state on counting as on \(Linux clk-branch.c\), and leaves the controller alone when one is off or the GDSC is set to collapse. Under hardware control the GDSC collapses only when the core asks, and the console clears the core's hibernation enable. Then it reads the DWC3 core ID and device mode, the endpoint count, the address width and the DMA buffer's pages through kvtophys, and prints each as a tb321fu usb: line, so a refusal shows on the panel.
- For stream 0x40 the console reads the stream match register \(SMR\) of each of the first 128 groups, where Linux arm-smmu-qcom.c clamps the count, and the stream to context register \(S2CR\) of each valid one. A group that bypasses the stream, or sends it to a context bank with translation off, CBAR type stage 1 with stage 2 bypass and CBA2R VA64, is kept, and so is a stream that matches no group when unmatched streams bypass. Otherwise the stream's exact group, or the highest free group, is pointed at the last context bank. That bank is shared when it already has those settings, and otherwise must be unused with translation off: it gets SCTLR 0, CBA2R VA64 and CBAR 0x10000, read back, its old words restored on a mismatch. Then the S2CR is written and read back, then the SMR, the old route restored on a mismatch. That bank is the bypass bank Linux qcom\_smmu\_cfg\_probe reserves when the hypervisor stores a bypass S2CR as fault, which hannana-26/UniXNU-houji-ios27 ShengUfs and limingerf/UniXNU-tb710fu Tb710fuUsbCdc report on SM8650 and set up with SCTLR 0 and VA64: with VA64 clear an input address above 32 bits faults even with translation off, and the console's DMA buffer is above 4 GiB. Two matching groups, a masked group that translates or faults the stream, extended stream ids and an SMMU without stage 1 refuse. The status lines carry the bank's FSR fault bits beside sGFSR, its FORMAT field \(bits 9 and 10\) masked out. The console halts and soft resets the DWC3 before it writes any SMMU word.
- With the stage 4 image \(boot image sha256 3ad9cda5, 2026-12-08\) the kernel printed the survey: the GDSC and every USB clock on, the DWC\_usb31 core 0x33313130 in device mode and stopped, sCR0 0x002d0406 with unmatched streams faulting, 107 stream match groups and 71 context banks. Then it took a synchronous external abort \(ESR 0x96000010\) in the route scan, on the first S2CR read: the compiler had made it a post-index load, ldr w13, \[x11\], \#4, while the SMR read before it was a plain ldr w12, \[x12\]. The kernel runs at EL1 under the hypervisor, which traps and emulates the SMMU global registers \(Linux arm-smmu.c\). A load with writeback traps with no instruction syndrome \(ISV 0\), so the reading is that the hypervisor could not emulate it and answered with an external abort, as KVM does for a protected guest \(Linux arch/arm64/kvm/mmio.c\). The stage 4 boot with plain loads ran the scan through. From the second stage 4 build every console register access is an inline ldr or str of one register with no writeback, the forms of Linux readl and writel; a store takes its value from a register, never WZR, which arm-smmu.c says some of these hypervisors mishandle.
- The console halts the DWC3 device side, ending its own transfers first on a restart, masks every event buffer and clears its address and count, and soft resets it anyway when it does not halt in 100 ms, as Linux dwc3\_core\_soft\_reset clears run and resets in one write. It takes the UTMI clock as the PIPE clock as dwc3-qcom.c does for qcom,select-utmi-as-pipe-clk, sets the QSCRATCH VBUS and session valid overrides of dwc3-qcom.c's device mode path, clears the USB2 PHY suspend bits as the device tree's snps,dis\_u2\_susphy\_quirk and snps,dis\_enblslpm\_quirk ask, then soft resets the device side, waiting up to 250 ms: DWC\_usb31 1.90a and later can take a little over 50 ms \(Linux dwc3 core.c\). Its waits spin on the counter: in a thread with interrupts and preemption on, XNU's delay blocks unless the wait is under the core's idle latency, which ArmCpu leaves at 0 without armcpu-idle-latency-us \(clock.c, ml\_delay\_should\_spin\), and the service thread holds the controller while it waits. At EARLY\_BOOT it halts, resets and arms the controller without connecting it, so the boot waits for no host; the service thread, a MAXPRI\_KERNEL thread that polls every 1 ms with the event interrupt masked, sets it running, and the host enumerates while that thread answers. A refused console's thread wakes only for its status lines. A zero event word before the event ring wraps is named as event DMA that did not land.
- Linux cdc\_acm sends SET\_LINE\_CODING when the device appears and SET\_CONTROL\_LINE\_STATE on open and close \(drivers/usb/class/cdc-acm.c\). The console answers both, keeps the line coding for GET\_LINE\_CODING and acts on DTR alone: it sends only after DTR has been set for 50 ms, and it arms no bulk OUT transfer. The capture sets the line settings cdc\_acm starts with, 9600 baud 8N1 with HUPCL and CLOCAL, so its open sends no SET\_LINE\_CODING while no other program has changed them.
- UniXNU logs at DEBUG\_INFO, outside the debug mask, so its lines do not draw. The menu's first frame covers the lines before it.
- DarwinBoot's hand-off screen draws in the firmware log after a form feed and stays until the bite; no -v kernel text drew over it at stage 2.
- With the stage 3a3 image \(boot image sha256 d22b338c, 2026-12-07\) the payload menu's last camera frame and the kernel console's first were 3 s apart, and no frame showed DarwinBoot's lines or the entry bars.
- With the stage 4 image of the plain loads \(boot image sha256 038d5e92, round unixnu-s4a2, 2026-12-08\) the console reached the host over the cable, 186 lines up to the deadline line, and the bite landed in fastboot at 222 s. Stream 0x40 took group 106, the highest free one, to context bank 70, unused with translation off. The bank's FSR read 0x00000400 on every status line: FORMAT 2, no fault bit.
- With the stage 4-smp and 4b images of 8177a26 \(boot image sha256 1bb845b6 and f6d9e8e7, 2026-12-08\) the console reached the host, 186 lines up to the deadline line in each round, on slot b with the stage 4-smp image and on both slots with the stage 4b image, through the same route, group 106 to context bank 70. The status lines read bank fsr 0x00000000, FORMAT masked.
- The ABL's DWC3 event buffer and the event count of each status line change from boot to boot on either slot: 0xceccd000 to 0xcecd4000 on five slot b boots and 0xcecd9000 on slot a, and 62, 63 or 65 events at 10 s on slot b and 63 on slot a.
- With the stage 5a-hc, 5a-smmu, 5a and 5c images \(rounds unixnu-s5a-hc and unixnu-s5a-smmu, 2026-12-08, and unixnu-s5a and unixnu-s5c, 2026-12-09\) the probe's panic crossed the USB console whole. The panic came after the host's two bus resets and before the host configured the port; the drain answered the enumeration and sent the whole ring when the reader opened the port, about 16 s after fastboot boot returned, and the port went away about 38 s later. Each boot landed in fastboot 55 s after fastboot boot.
- With sheng-log=1 the root also starts package/BootLog.c \(MIT, cut from UniXNU-sheng's to its header, message buffer and Data row\). It waits for the root layout with one tb321fu log: waiting for the root layout line, and stops on any other refusal of the window with tb321fu log: window refused: &lt;reason&gt;. Before its first write it refuses a window other than 8192 blocks and a GPT check other than 0 \(package/BootLogOpen.h, which brings its own stdint.h, with a host case at every build\). Every 2 s it writes a text slot, the 128 KiB message buffer and then the version 2 SHLOG001 header that MicroOS's microos-unixnu-log reads, through native\_ufs\_log\_write, and synchronizes. The header counts a round's message bytes only when their write succeeded. A slot holds the uptime and the root window reads and, once NativeRamBlock has tried the store, the row D st= hdr= gpt= lba= pres= ld= wr= cm= er= pages=. It reads the GPT back every 30 rounds and stops on a change or after 3 write errors in a row. It has no panic flush, so nothing calls native\_ufs\_log\_panic in this build.

### Completion criteria {#diagnostics-completion}

- Each stage leaves a readable record.

### Current limits {#diagnostics-limits}

- The firmware's and DarwinBoot's lines are not on the USB console, which starts with the kernel's first console line. A panic drains it for 12 s at most at each of its two drains; with no reader they take 24 s, and the watchdog bite 30 s after the last ping can cut the second.
- The console takes the highest free stream group and the last context bank. limingerf/UniXNU-tb710fu keeps the top 8 banks and the top group for UFS, and ShengUfs tries the top bank first and takes the next bank down when another stream holds it. At stage 5a the UFS stream took group 105 and bank 69, below the console's, and the stage 6a root path brings the host up through the same plan.

### Next action {#diagnostics-next_action}

- Read the console on the host at each stage 6a round.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
