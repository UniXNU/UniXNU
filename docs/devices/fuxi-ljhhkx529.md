# Xiaomi 13 \(ljhhkx529\)

[ljhhkx529/unixnu-fuxi](https://github.com/ljhhkx529/unixnu-fuxi)

<div v-pre>

Xiaomi 13 \(fuxi\). Board files from the UniXNU device template, the FTM5 touch driver and its staged kernel probe; CI builds the kernel, the payload, the DEBUG firmware and the fastboot boot image. On 2026-11-02 the image boots on the device to bsd\_init \(e901139\), and the touch probe's stage 3 reads the controller's chip id 36 40 there. With the PMGR bridge \(484a650\) the kernel runs on to the root device wait, and stage 4 reports real touches, with polling and with the interrupt.

Source record: [porting.toml](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/porting.toml), `0645bfd3da2725fe734d49577645f67f049fd1c5`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `host-verified` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `planned` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `host-verified` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- UniXNU examples/device template \(SM8550, iPadOS 17.7.11 profile\).
- UniXNU-sm8550-common at 23b2049fcd9e30356161def84231334fb55ecca9.

### Configuration {#configuration-configuration}

- board.toml: name fuxi, kit fuxi, soc\_source sm8550, os\_profile ipados-17.7.11-21H461, device\_tree.source device:dts/fuxi.dts.
- configs/fuxi\_defconfig: the template options, CONFIG\_XNU\_NATIVE\_ADRENO off \(the SoC fragment turns it on\), and CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES for the touch archive and the force-loaded HID archive. The arch fragment sets CONFIG\_XNU\_BUILD\_ARCHIVES, CONFIG\_XNU\_NATIVE\_AES, CONFIG\_XNU\_NATIVE\_ARCH\_TIMER and CONFIG\_XNU\_NATIVE\_PAN; the OS fragment sets CONFIG\_XNU\_SOURCE\_MOCKFS.
- \[kernel\] archives in build order: corecrypto \(plain and namespaced\), ArmDTPlatform, ArmCpu, SoftwareAES and its bindings, libpthread, the mockfs fixture, build-fuxi-platform-power.py, build-fuxi-hid-input.py, build-fuxi-touch.py.

### Procedure {#configuration-procedure}

- ./unixnu defconfig fuxi\_defconfig -D ../unixnu-fuxi
- ./unixnu status --json
- ./unixnu build kernel

### Development findings {#configuration-findings}

- CI \(.github/workflows/build.yml\) pins OddlyLabs/UniXNU and OddlyLabs/uefi-fuxi at full revisions; after merging upstream into either fork, update UNIXNU\_REF or UEFI\_REF and let the image job run again.
- The image job installs Homebrew's openssl@3 itself rather than relying on the runner image: the encryption step uses OpenSSL 3 \(PBKDF2 for the image, RSA-OAEP with SHA-256 for its key\).
- configs/fuxi\_defconfig sets CONFIG\_XNU\_DT\_PANIC\_REGION. The template and the arch, SoC and OS fragments leave it off, and then the BCM2837 target uses its fixed panic log address \(see memory\); every other SM8550 defconfig in reach \(UniXNU-sheng, Kerfand, MinecraftVM\) sets it. On the device the kernel with it passes PE\_create\_console and reaches bsd\_init \(evidence/2026-11-02-first-boot.md\). The kernel check of the image job fails if PE\_create\_console mentions 0x3c0f.
- CI pins uefi-fuxi c5793bc2 since the memory map fix for this 12 GB unit \(see firmware and memory\).
- configs/fuxi\_defconfig sets CONFIG\_XNU\_SHENG\_PMGR and board.toml adds build-fuxi-platform-power.py to the archives and sheng-pmgr=2 to the boot arguments, as UniXNU-sheng and the community fuxi ports do: AMFI needs an ApplePMGRNub \(see power\).
- The image job also uploads the unpatched prelinked kernel \(gzip\) and payload.json, the kernel encrypted with the image key, so payload variants such as entry-probe images are built without macOS.
- The host tests byte-compile scripts/\*.py and ci/\*.py and parse ci/decrypt-boot-image.sh with bash -n, so the image tools are checked on every push.
- The merged configuration is the arch, SoC and OS fragments followed by the defconfig; the archive list has to cover every archive the merged options require, not only those of the template defconfig.
- CONFIG\_XNU\_SOURCE\_MOCKFS \(OS fragment\) makes vfs\_conf.o reference mockfs, so the link needs build/mockfs-fixture/libmockfs\_fixture.a: the first CI kernel build at 450f518 applied all 62 patches and built every listed archive, then stopped at that missing archive.
- ArmCpu needs the source corecrypto provider, so corecrypto is built before the components, as in UniXNU-sheng.
- board.toml's kernel\_args start the secondary cores \(sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1, the arguments of image s3-selfipi\) and run the touch probe to stage 4 with the HID digitizer \(fuxi-touch=4 fuxi-touch-hid=1 fuxi-touch-panic=2\), so the CI image waits for a touch and otherwise ends in the root device wait.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- unixnu.lock is not committed yet.

### Next action {#configuration-next_action}

- Run ./unixnu fetch and commit unixnu.lock.

### Evidence {#configuration-evidence}

- `source`: [Board selection and archive order](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/board.toml)
- `host`: [All sources resolved, 62 patches applied, nine archives built, kernel linked and prelinked](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41261795785)
  Command: <code>./unixnu defconfig fuxi_defconfig; ./unixnu build kernel</code>. Revision: `8b4c03f69fc15878d7ee92c0f157215fa235d78d`.

## Firmware and boot {#firmware}

`host-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- OddlyLabs/uefi-fuxi, branch fuxi: a fork of UniXNU/uefi-sheng \(the official Mu-Silicium fork for UniXNU\) with the nine fuxi bring-up commits of matejkoo217/uefi-fuxi cherry-picked \(authors kept, cherry-pick -x\); its fuxiPkg derives from Silicium's SM8550 nuwa \(Xiaomi 13 Pro\).
- fastboot boot of the image \(temporary, nothing is written to the device\).

### Configuration {#firmware-configuration}

- board.toml \[firmware\]: config fuxi, dsc Platforms/Xiaomi/fuxiPkg/fuxi.dsc, fd Build/fuxiPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd, and the submodules, edk2 patch and package path list of UniXNU-sheng's \[firmware\].
- fuxi.dsc: FUXI\_VENDOR\_HW = 0 \(Mu drivers only; the previous stage keeps the panel scanning out\), framebuffer 1080x2400x32, DDR base 0x80000000, the UniXNU menu, UniXNUDxe, DarwinBoot, DiskIo, Partition and FAT; FuxiBootMemoryDxe publishes the payload volume the shim hands over.

### Procedure {#firmware-procedure}

- ./unixnu build firmware --uefi ../uefi-fuxi --target DEBUG \(CI: the image job of .github/workflows/build.yml\).

### Development findings {#firmware-findings}

- UniXNU provides the boot menu \(UniXNUPkg\) and the XNU loader \(DarwinBoot\) as UEFI modules; the board firmware that runs them on the phone is a Mu-Silicium platform, and upstream Mu-Silicium has no fuxi platform.
- Measured on hardware in matejkoo217/uefi-fuxi: with text offset 0 in the shim's ARM64 header the ABL loads the image and the firmware's DEBUG console prints on the panel; with the firmware address there the ABL answers Load Error.
- The firmware's FdtBlob \(sm8550-xiaomi-fuxi.dtb, model 8550 fuxi, msm-id 0x207, board-id 0x10008\) carries the root properties the ABL selects an appended DTB by; the DTB merged from OS3.0.309 keeps the base DTB's board-id 0 and is not used for the boot image.
- fuxiPkg Include/RAW.inc listed the vendor raw files SecParti.cfg, uefipil.cfg and QcomChargerCfg.cfg outside the FUXI\_VENDOR\_HW gate, so the first firmware build in CI \(run 41268231266 at 72300f2\) stopped at the missing Binaries/nuwa/RawFiles/SecParti.cfg; uefi-fuxi 87554bf9 gates them with their drivers.
- With FUXI\_VENDOR\_HW = 0 the volume holds UniXNU, UniXNUDxe, DarwinBoot, FuxiBootMemoryDxe, SimpleFbDxe, FAT, PartitionDxe and DiskIoDxe. FuxiGopLogDxe and FuxiDisplayDepexDxe are compiled but enter the volume only with USE\_CUSTOM\_DISPLAY\_DRIVER = 1.
- On the device \(2026-11-02, image 931ac958 of run 41273003819\): the ABL accepts the v0 image \(fastboot boot answers OKAY\), the DEBUG firmware log appears on the panel, the UniXNU entry starts DarwinBoot, and DarwinBoot exits boot services and paints its green band. The log ends with SecurityLock LockCapsuleInterface, the normal exit-boot-services message; the DARWINBOOT lines above it are covered by the bands.
- DarwinBoot's hand-off page \(photographed on 2026-11-02\): kernel va 0xFFFFFFF00427C000 at pa 0x8C007C000 \(the start of the 0x8C0000000 run, 2 MiB aligned, plus the kernel's offset in its 2 MiB block\), window 0x130000000, video 0xB8000000 1080x2400 with 4320-byte rows at 32 bpp, EL1, PARange 2 \(40-bit\).
- uefi-fuxi c5793bc2 narrows the high DRAM rows of fuxiPkg to RAM on both the 8 GB unit the map came from and this 12 GB unit: 0x880000000 + 0x39D00000 and 0x8C0000000 + 0x140000000. Nothing from 0x8B9D00000 to 0x8C0000000 is listed, not even the 28 MiB that is RAM on both, because it borders holes that move with the DDR size. The rows stay static: clipping them against the ABL's /memory node would take an FDT parser in the shared SiliciumPkg SEC path. The change reaches 46 of the 54 FVMAIN modules, because SerialPortLib \(FrameBufferSerialPortLib\) finds its region through MemoryMapHelperLib and so links the table: exactly those 46 differ, and all 5859 changed .text instructions differ in immediates only. Booted on the device \(run 41401828450, image m1-touch\): no change in behavior.
- The firmware of run 41378843724 \(the same code as 627fe52a\) hands over a kernel that reaches bsd\_init and draws its panic screen on the framebuffer DarwinBoot passes \(e901139\).
- util.py's clang\_bin\(\) links CLANGPDB's clang from tool\('clang'\), and tool\(\) asks PATH before the keg-only Homebrew directories, so clang resolves to Apple's /usr/bin/clang while lld-link, llvm-lib and llvm-rc come from Homebrew LLVM: a mixed tool chain, and the same sources then produce a volume that does not boot. The current tree reproduces fd 7e6965a5784ef44348d87a255411c4db7bd20bb856561ab4b452c3ed7e18b487 byte for byte, and an image carrying it gives no kernel output and no CDC for 60 s after the flash, while an image carrying 248582f058b0c1853cd0a2b1f3864ecf7ca996beb7fef756ef546997bca48849 boots with the same kernel, device tree and payload. With /opt/homebrew/opt/llvm/bin ahead of /usr/bin the link becomes Homebrew clang 23 and the volume changes to 6c306cb10e323c2f03d5670f56147008076e1fe1fa08160e0f37e188ce4b6a72, but its SEC file is still 499,640 bytes against the 69,560 of the booting volume, so that size difference is the DEBUG target and MdePkg's DEBUG strings and not the compiler. A RELEASE build of the same tree does not link at all: lld-link reports undefined symbol BaseDebugLibSerialPortConstructor for SiliciumPkg/Sec/Sec.inf.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- The high DRAM rows cover the two measured units \(8 GB and 12 GB\); another unit has to be compared with its /proc/iomem. Reservations after the hand-off are not checked.
- The volume that boots cannot be reproduced from the current tree with ./unixnu build firmware: it is only carried inside the images that already have it. Until that is resolved, pack with --fd naming a saved copy rather than letting bootimg take Build/fuxiPkg/DEBUG\_CLANGPDB/FV/SILICIUM\_UEFI.fd.

### Next action {#firmware-next_action}

- Check the reservations after the hand-off \(see memory\).

### Evidence {#firmware-evidence}

- `source`: [Firmware fork with the fuxi platform](https://github.com/OddlyLabs/uefi-fuxi/tree/fuxi)
- `device`: [ABL Sending OKAY, Booting OKAY \(product fuxi, unlocked, slot a\); panel: DEBUG firmware log, then the DarwinBoot green band](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>fastboot boot boot.img</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `host`: [DEBUG SILICIUM\_UEFI.fd built at 0x300000 bytes with the UniXNU menu, UniXNUDxe, DarwinBoot and FuxiBootMemoryDxe in the volume](https://github.com/OddlyLabs/uefi-fuxi/commit/87554bf90a6f5707ceeb3720b3dc507de914db94)
  Command: <code>./unixnu build firmware --uefi ../uefi-fuxi --target DEBUG (Ubuntu 26.04, clang 21.1.8, uefi-fuxi 87554bf90a6f5707ceeb3720b3dc507de914db94, UniXNU 6ae4c252937ae1920ab68eaded10fc78447e0194)</code>. Revision: `72300f2b07ccee230e07caa7b31f5af269b4f942`.
- `host`: [DEBUG firmware from uefi-fuxi 87554bf9 built on macOS 26 at 0x300000 bytes \(fd\_sha256 627fe52af360...\) and packed into the boot image](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>./unixnu build firmware --uefi ../uefi-fuxi --target DEBUG</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `device`: [Firmware log, UniXNU entry, DarwinBoot hand-off \(kernel pa 0x8C007C000, window 0x130000000, video 0xB8000000 1080x2400\); the kernel reaches bsd\_init and its panic screen draws on that framebuffer](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [Firmware with the corrected map: DarwinBoot hands over, the kernel reaches its touch report; no reset](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image m1-touch (SHA-256 be38300f17d03ca1): uefi-fuxi c5793bc2, fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- CPU layout and GIC ranges of SM8550 v2 \(soc\_id 519\) from the stock device tree.

### Configuration {#cpu-configuration}

- The template ArmCpu and ArmDTPlatform selection.

### Procedure {#cpu-procedure}

- Boot to the XNU entry checkpoint and record the enabled CPUs.
- Boot with sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 and fuxi-touch=4 fuxi-touch-panic=2, then read the two SMP rows of the touch report \(package/FuxiTouchProbe.cpp smpText\): per secondary core the ArmCpu step \(7 = running\), failure code and CPU\_ON result, the scheduler's processor count, and the timer interrupts and IPIs each core took.

### Development findings {#cpu-findings}

- On the device the boot CPU runs the XNU entry with the MMU off \(blue band\) and reaches the instruction before the MMU enable \(magenta band\). The image has no reset probe, so nothing marks later progress; no XNU console text and no panic screen appear, and the phone stays off USB. The stop therefore lies between the MMU enable and PE\_init\_printf in arm\_init, the first point that can draw \(xnu d8b80295 arm\_init order: Apple register setup, DT init, ml\_parse\_cpu\_topology, thread and CPU bootstrap, arm\_vm\_init, serial\_init, PE\_create\_console, PE\_init\_printf\).
- Entry-probe resets located the stop \(2026-11-02\): the kernel reaches the MMU enable, arm\_init, cpu\_data\_init, PE\_init\_platform and configure\_misc\_apple\_regs, and never returns from ml\_parse\_cpu\_topology. The ADT gives cpu0-2 cluster-type E and cpu3-7 P \(dts/fuxi.dts, copied from sheng\), so the parser builds two clusters, while BCM2837 keeps MAX\_CPU\_CLUSTERS 1 \(sm8550-common raises only MAX\_CPUS to 8\); the DEVELOPMENT kernel asserts cluster\_id &lt; MAX\_CPU\_CLUSTERS and panics before any console exists. UniXNU-sheng carries the fix as its board patch zzyf-sheng-amp.patch \(\_\_ARM\_AMP\_\_, MAX\_CPU\_CLUSTERS 2, Edge scheduler defaults without a performance controller\); fuxi now carries it unchanged.
- With the AMP patch \(65c4f4e\) the reset probes after ml\_parse\_cpu\_topology, thread\_bootstrap, cpu\_bootstrap, rtclock\_early\_init, kernel\_startup\_bootstrap, timer\_call\_init, cpu\_init, processor\_bootstrap, arm\_vm\_init, serial\_init, kernel\_startup\_initialize\_upto and PE\_create\_console all rebooted the phone. The probe after PE\_init\_printf, the next call, did not \(one run\), and the official image stayed on the bands with no kernel text and no panic screen. The cause was PE\_create\_console's access to the Raspberry Pi panic log address \(see memory\): with CONFIG\_XNU\_DT\_PANIC\_REGION and no other kernel change \(e901139\) the boot reaches bsd\_init. Why the probe after PE\_create\_console still reset is not explained; an asynchronous fault would fit.
- On e901139 the boot CPU runs arm\_init to machine\_startup and on to bsd\_init. Kernel threads, IOSleep, IOMalloc and IODeviceMemory mappings work: the touch probe uses them, and its panic frames are touchThread and Call\_continuation. Only the boot CPU runs: sheng-smp is not set, so ArmCpu does not start the other seven cores.
- With the PMGR bridge \(484a650\) the boot CPU keeps running past bsd\_init: image p1-pmgr ends in the root device wait, and in p3-poll the touch thread's sleeps and SPI transfers ran 3531 times before the tap.
- Two community fuxi kernels get past this point on the same SoC with the same dram-size and window size: mouse233 \(iPadOS 17.7.11, own firmware with a USB RAM receiver\) and Kerfand \(iOS 16.7.16, the same payload-in-image layout\). Both build the sheng kit; this board builds the template components ArmDTPlatform and ArmCpu.
- The payload's ADT \(image m1-touch\) has what CPU\_ON needs: eight cpu nodes with reg 0x000 to 0x700 \(MPIDR affinity\), cpu0 running and cpu1-7 waiting, three cortex-a510 in cluster E and two cortex-a715, two cortex-a710 and one cortex-x3 in cluster P; /psci has method smc. UniXNU-sheng boots the same SoC with sheng-smp=1 armcpu-spi-ipi=1. No screen showed ArmCpu's secondary-core variables until the SMP rows of the touch report, so an image with only the arguments changed shows whether the boot survives, not which cores run.
- Device \(680a818, images s2-smp and s3-selfipi\): with sheng-smp=1 armcpu-spi-ipi=1 all seven secondary cores start. CPU\_ON over smc returns 0 for each, each core enters initCPU with its own MPIDR, finds its redistributor and runs \(step 7\), the scheduler counts eight processors \(processor\_avail\_count 8\), and the probe's thread reported from core 3 and from core 4.
- Without armcpu-self-ipi=1 the kernel sends no IPI at all \(s2-smp: 0 sent, 0 taken\): xnu-10063 starts every core with SIGPdisabled in cpu\_signal, cpu\_signal\_internal skips a core while it is set, and only a handled IPI clears it. With armcpu-self-ipi=1 each core sends itself one IPI from initCPU, the self-IPI XNU expects from PE\_cpu\_machine\_init \(comment in osfmk/kern/machine.c\), and IPIs go through \(s3-selfipi: 85 sent, every core took its own, cores 3 and 4 took 28 and 51\). Cores 1 and 2 \(cluster E\) took no timer interrupt in either boot, and core 6 none in s3-selfipi.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Hardware inputs are not recorded in dts/fuxi.dts beyond the SoC DTSI.
- Cores 1 and 2 have not been seen taking a timer interrupt. The SMP boots end in the probe's panic within about a minute, so longer SMP runs are not tested, and the SGI path \(without armcpu-spi-ipi\) is not tested on fuxi.

### Next action {#cpu-next_action}

- Find out whether cores 1 and 2 ever run work \(board.toml passes sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 since the HID change\); armcpu-edge=1 makes ArmCpu call ml\_cpu\_init\_completed, so the Edge scheduler sets up its cluster matrix.

### Evidence {#cpu-evidence}

- `device`: [Blue band \(XNU entry, MMU off\) and magenta band \(before the MMU enable\) appear; nothing after them](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>fastboot boot boot.img</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `device`: [Reset 6 s after the MMU enable and after arm\_set\_kernel\_tbi, cpu\_data\_init, PE\_init\_platform and configure\_misc\_apple\_regs in arm\_init \(the phone rebooted to the system each time\); no reset after ml\_parse\_cpu\_topology, processor\_bootstrap, set\_mmu\_ttb or arm\_vm\_init](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41363175206)
  Command: <code>fastboot boot of entry-probe reset images (local payloads from the run 41363175206 kernel, firmware 627fe52a)</code>. Revision: `12f9f38d63e4642d335583e159603cfcea2c3744`.
- `device`: [Reset after ml\_parse\_cpu\_topology through PE\_create\_console \(12 images\); no reset after PE\_init\_printf \(one run\); official image: panel photograph shows the three bands and the end of the firmware log, no kernel text, no panic screen, no USB device for 5 min](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41372182658)
  Command: <code>fastboot boot of entry-probe reset images and of the official image (run 41372182658, AMP patch)</code>. Revision: `65c4f4e4c59f08e81b6790fe75d4c3eaaf04e794`.
- `device`: [The boot CPU reaches bsd\_init; the touch probe's kernel thread runs and panics with its report \(frames touchThread, Call\_continuation\)](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [The boot survives with the secondary cores started: touch report as before \(rows 1 to 3 and frames as in m1-touch\), no reset in 240 s; free pages 383 below m1-touch](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s1-smp (SHA-256 281e450dddc9dea5): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.
- `device`: [SMP run7 c1 b0 cpu3 av8 st7777777 f0000000 psci0,0,0,0,0,0,0 ipi0/0; timer interrupts per core 76/0/0/677/679/226/200/228, no IPI on any core](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s2-smp (SHA-256 6ca28d294bb2b318): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `device`: [SMP run7 c1 b0 cpu4 av8 st7777777 f0000000 psci0,0,0,0,0,0,0 ipi85/84; timer interrupts per core 76/0/0/2006/6/5/0/2, IPIs per core 1/1/1/28/51/1/1/1](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s3-selfipi (SHA-256 ff832779a415c262): sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- DRAM and reserved-memory nodes of the stock device tree; the apps SMMU at 0x15000000.

### Configuration {#memory-configuration}

- dts/fuxi.dts includes sm8550.dtsi and sets model and compatible; package/SmmuBypass.h is the UniXNU-sheng pass-through stream helper the touch probe uses for stream 0xa3.

### Procedure {#memory-procedure}

- Fill the memory map from the stock device tree and the firmware's memory map.

### Development findings {#memory-findings}

- fuxi and sheng share the touch engine's SMMU stream \(0xa3\).
- The kernel at 65c4f4e had no CONFIG\_XNU\_DT\_PANIC\_REGION, so PE\_create\_console \(check\_for\_panic\_log, xnu d8b80295 pexpert/arm/pe\_init.c\) mapped BCM2837's PLATFORM\_PANIC\_LOG\_PADDR 0x3C0FC000 write-combined, read a word there and called bzero for 16 KiB, before initialize\_screen \(disassembly of the CI kernel\). No RAM range in /proc/iomem and no node of the live device tree covers that address; the nearest nodes are the NSP interconnect at 0x320C0000 and the CDSP at 0x32300000. Three boots ran this code on 2026-11-02 \(probes a2-console and b11-createcons, and the official image\); after each of them the phone booted Android normally \(checked after the third: boot completed, /data mounted\). With CONFIG\_XNU\_DT\_PANIC\_REGION, the only kernel change, the boot reaches bsd\_init \(e901139\), so this access stopped the earlier boots. Whether it faults, hangs or is ignored was not measured.
- At the touch probe's panic the kernel manages 0x127068 pages \(4.61 GiB\) with 0x125ccd free \(vm\_page\_pages, vm\_page\_free\_count\): the 4.75 GiB window minus the kernel image and boot data.
- This unit has 12 GB and its /memory node differs from the firmware map \(from an 8 GB unit\): in the map 0x8B9D00000 + 2 MiB and 0x8BBD00000 up to 0x8BD300000 are conventional memory, but on this phone they are not RAM. UniXNU-sheng records a synchronous external abort from touching such a range at 0x8BB300000, so these holes differ per unit. uefi-fuxi c5793bc2 removes them from the map \(see firmware\). The window DarwinBoot takes \(0x8C007C000 + 0x130000000\) is inside the /memory node of this phone. Live data: /proc/iomem and /sys/firmware/fdt read with root on OS4.0.0.32.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- The DTS memory map is the SoC default.

### Next action {#memory-next_action}

- Account for the hand-off regions XNU maps against the firmware's reservations.

### Evidence {#memory-evidence}

- `device`: [With CONFIG\_XNU\_DT\_PANIC\_REGION the kernel passes PE\_create\_console and reaches bsd\_init; vm\_page\_pages 0x127068 and vm\_page\_free\_count 0x125ccd at the panic](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [Kernel on the corrected map: vm\_page\_pages 0x12705b and vm\_page\_free\_count 0x125c40, the same as the third t4b-touch boot \(old map, same arguments\); no reset](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image m1-touch (SHA-256 be38300f17d03ca1): uefi-fuxi c5793bc2, fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.

## Storage and root {#storage}

`implemented`

Components: `VirtioMmioBlock`, `VerifiedRoot`, `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS host 0x1d84000/0x3000; PHY 0x1d80000/0x2000; GCC 0x100000.
- Apps SMMU 0x15000000, UFS stream 0x60.
- LUN 0 userdata spans LBAs 0x2f7840..0x3afc3fa \(3110976..61880618\), 4096-byte blocks.
- Root volume UUID 04769D26-2CA0-4825-B443-E2E5F88300F2.

### Configuration {#storage-configuration}

- drivers/NativeUfs is a submodule of ljhhkx529/NativeUFS-fuxi; CONFIG\_XNU\_NATIVE\_UFS=y links build/sheng-ufs/libShengUfs.a.
- IOBlockStorageDevice imports are pinned by scripts/data/native-storage-original-bindings.S \(no live interface-audit.json\), appended to the VirtioMmioBlock verified-bundle archive by build-fuxi-virtio-bindings.py.
- boot-log \(BootLog.c + BootLogStubs.c + BootLogExtraStubs.c\) supplies the boot\_log\_\* symbols NativeUFS-fuxi keeps; the startup call site is patches/xnu/zzzc-boot-log.patch.

### Procedure {#storage-procedure}

- Build with ./unixnu defconfig fuxi\_defconfig then ./unixnu build kernel.
- Validate the read chain on device with native-ufs-probe=10 \(GPT geometry\) then =12 \(published=2 reads&gt;0 failures=0 media=6\).
- Then enable native-ufs-root=1 and the owner/VerifiedRoot/RamBlock/boot-progress chain for the APFS root mount.

### Development findings {#storage-findings}

- sheng's build-virtio-mmio-bindings.py needs the offline binary audit build/storage-abi/interface-audit.json; fuxi has no such capture, so it reuses unixnu-fuxi-old's pinned .S instead.
- build-xnu-4k-baseline.sh gates BOOT\_PROGRESS=1 on XNU\_OWNER\_ROOT\_AUDIT=1, so boot-progress is deferred with VerifiedRoot/RamBlock.
- NativeUFS-fuxi keeps the old fuxi boot\_log\_\* strong references; ShengUfs dropped them.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: kernel links with NativeUfs, VirtioMmioBlock bindings and boot-log; device probe=10/12 still pending.

### Current limits {#storage-limits}

- VerifiedRoot, RamBlock and boot-progress are deferred until the APFS root mount step.
- The pinned .S binds the slide=-0x1000000 21H461 kernelcache; a different pin requires re-auditing.

### Next action {#storage-next_action}

- Rebuild after the latest patch series and run native-ufs-probe=10 then =12 on the device.

### Evidence {#storage-evidence}

- `device`: [The read chain works end to end on the device: the boot arguments carry native-ufs-root=1, the root volume disk1s1 is mounted by APFS \(the log shows the purgeable-record fixup on the Data volume, the dir-stats pass and the class-2 open rejections\), disk1's own tx\_flush statistics run, and launchd reports 'Early boot complete'. The dedicated native-ufs-probe=10 and =12 geometry and read counters are still pending.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-18-baseband-first-boot.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-baseband.img (kernel.macho sha256 fc04506a22c539daee40c0006d794223454e16c77cb9e6698453781de074bdd0) followed by reboot</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Panel xiaomi m3 38 0c 0a \(Samsung DDIC by its command set\), 1080x2400, DSI0 command mode with DSC 8 bpp, slices 540x40, 1.1 GHz.
- Splash framebuffer 0xb8000000 \(0x2b00000\), 32 bpp, stride 1080 pixels, the same region as sheng.

### Configuration {#display-configuration}

- package/FuxiPanelBoard.h holds the panel and controller constants with their sources; no display component is selected.

### Procedure {#display-procedure}

- First stage: keep the firmware framebuffer \(GopFramebuffer route\), as sheng does.

### Development findings {#display-findings}

- 73 DSI command sequences of the panel are decoded in facts/panel\_cmds\_\*.txt.
- The PPS in the on-command gives pic\_height 2520 while the timing and page address give 2400; unresolved.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- No device evidence for display.

### Next action {#display-next_action}

- Read the framebuffer the firmware publishes on fuxi \(address, stride, format\).

### Evidence {#display-evidence}

- `source`: [Panel facts with sources \(section 3\)](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/fuxi_touch_panel_porting.md)

## Input {#input}

`implemented`

Components: `QcomGeniSpi`, `FuxiFtsTouch`.

### Hardware and dependencies {#input-inputs}

- Stock device tree \(OS3.0.309 vendor\_boot DTB\[2\] with dtbo\[4\], merged with fdtoverlay\): /soc/qcom,qupv3\_1\_geni\_se@ac0000/spi@a90000/fts@0, compatible st,spi, 12 MHz, SPI mode 0.
- Controller ST FingerTip FTM5, chip id 36 40, firmware 53.42 kept in its own flash \(/proc/tp\_fw\_version on Android\), tp-vendor 0x38.
- Bus QUP1 SE4 at 0xa90000, wrapper 0xac0000, SMMU stream 0xa3; pins 44-47 \(qup1\_se4\); interrupt GPIO 25 \(active low, TLMM summary SPI 208\); reset GPIO 24.
- Rails vdd ldob12 1.8 V \(RPMh 0x40900\) and avdd ldom6 3.2 V \(RPMh 0x41b00\), measured with root on Android; their only consumer is spi0.0.

### Configuration {#input-configuration}

- board.toml \[components\] selects QcomGeniSpi and FuxiFtsTouch; \[kernel\] archives runs scripts/build-fuxi-touch.py.
- configs/fuxi\_defconfig links build/fuxi-touch/libFuxiTouch.a through CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES; patches/xnu/fuxi-touch-probe.patch calls native\_touch\_probe\(\) from bsd\_init after IOKitInitializeTime\(\).
- Boot arguments: fuxi-touch=1..4, fuxi-touch-panic=1 or 2, fuxi-touch-hid=1, fuxi-touch-hz, fuxi-touch-power, fuxi-touch-tcs, fuxi-touch-poll, fuxi-touch-map. board.toml sets fuxi-touch=4 fuxi-touch-hid=1 fuxi-touch-panic=2.
- The HID digitizer: package/NativeHidInput.cpp, an unchanged copy of UniXNU ShengHidInput 71a40e7, built by scripts/build-fuxi-hid-input.py with the kernelcache addresses of scripts/fuxi\_hid\_abi.py and force-loaded by fuxi\_defconfig. package/FuxiHidProbe.cpp, in the touch archive, loads IOHIDFamily and IOHIDEventDriver, waits for IOHIDResource, registers NativeHidInput's metaclass and starts the touch-only device; the touch probe calls it once sensing runs.

### Procedure {#input-procedure}

- Stage 1: snapshot of the QUP clocks, the pins and the two rails in the command database.
- Stage 2: RPMh votes vdd then avdd in active TCS 2 of apps RSC DRV2 \(tcs-offset 0xd00\), wait 3 ms, vote the QUP clocks, configure the pins.
- Stage 3: GENI SPI at 12 MHz; reset low 10 ms; wait for event 03 \(2 ms polls, 100 ms, three tries, then the ICR 4-wire fallback and the chip id\); read the chip id.
- Stage 4: A0 00 00, 50 ms, A0 00 01; falling-edge interrupt; drain the FIFO; publish contacts in the ShengHidInput ABI.
- Host: run the FuxiFtsTouch tests and tests/board\_test.c \(README\).

### Development findings {#input-findings}

- The fts\_spi driver dispatches events on the high nibble of byte 0, whose bits 2-3 carry the top of the major axis, so 0x13 to 0x1F are all enter events.
- Coordinates are ten times the panel pixels \(fts,support-super-resolution\): 0..10800 x 0..24000; the probe maps them to the 30480 x 20320 range that ShengHidInput scales from.
- Both touch rails stay on while Android runs, also with the screen off, and carry no boot-on property, so the probe votes them before it touches the controller.
- Stage 3 on the device \(e901139, evidence/2026-11-02-first-boot.md\): the command database gives ldob12 0x40900 and ldom6 0x41b00, the RPMh request in TCS 2 returns 0 \(done bit not seen within 10 ms\), the QUP branches run, pins 44-47 read 0x85 0x85 0x85 0x87 \(function 1, 6 mA, CS pulled up\), the reset pin is driven high, GENI is QUP 3.9 at exactly 12 MHz, the controller answers the first reset with CONTROLLER\_READY \(03 00 00\) and reads chip id 36 40, and no SPI transfer failed.
- Stage 4 in polling mode on the device \(484a650, image p3-poll, fuxi-touch-poll=1\): sensing starts \(status 0\), 3531 FIFO reads bring 12 events, one tap gives 1 enter, 8 moves and 1 leave, with no error event, no re-arm and no failed transfer. The last position is 2885,18595 in the raw range 0..10800 x 0..24000 \(pixel 288,1859\). The owner was asked to tap the lower left: y is above the short-axis range, so the axes are not swapped, and small x with large y means neither is mirrored; the two interrupt-mode taps read there too \(not a calibration\).
- Stage 4 with the interrupt armed works on the device \(484a650\): image t4c-diag \(with armcpu-diagnostics=1\) reads in1 mv9 up1 at 1295,16685 with irq11/0 and rd12, and the second run of t4b-touch reads in1 mv8 up1 at 1635,19935 with irq10/0 and rd11: one interrupt per touch event, none spurious, against 3531 FIFO reads in polling mode. The path is sheng's except for the edge \(fuxi falling, sheng rising\).
- Two contacts on the device \(484a650, third run of t4b-touch\): pressing with two fingers and lifting one reads in2 mv539 up1 c1, with the remaining contact at 3095,15215, irq290/0 and rd291: an interrupt brings about two events, because the probe drains the FIFO in one read.
- Unexplained reset: the first run of t4b-touch reset the phone by itself within seconds of the kernel starting \(the owner saw the bands, then a restart; Android up 65 s after the boot command, no panic screen\). The same bytes ran to the touch report twice afterwards, one of those started from running Android through adb reboot bootloader, and armcpu-diagnostics=1 reported nothing in t4c-diag. So it is intermittent, one of eight boots with the bridge and the interrupt armed, and the cause is unknown. That first run is the only one that entered fastboot by hand after Android: one sample, not a cause.
- On a boot with sheng-smp=1 the touch interrupt stays on the boot CPU \(armcpu\_spi\_attach routes an SPI to the boot affinity\) while the probe's thread may run on any core, so its wakeup can cross cores through an IPI. The report then ends with two SMP rows after the four FTS rows \(see cpu and diagnostics\).
- With all eight cores running \(s1-smp, s2-smp, s3-selfipi\) the touch path works unchanged: irq43/0, irq86/0 and irq8/0, no spurious interrupt, no error event and no failed transfer, while the interrupt stays routed to core 0 and the probe's thread ran on core 3 or 4.
- The RPMh votes are needed \(680a818, image p4-power0, fastboot entered by hand from a panic screen\): with fuxi-touch-power=0 only the two rail votes are skipped, and the controller never answers. No ready event after three resets and the 4-wire fallback \(FTS\_ERR\_CHIP\), chip id 00 00, while no transfer failed; with the votes every boot reads 36 40.
- ShengHidInput is not selected as a catalog component: that would pull in its catalog dependency ShengNovatekTouch, and UniXNU's build-sheng-hid-input.py reads a prelinked reference candidate that only an earlier sheng build leaves. fuxi builds the unchanged source with its own script, as it does the PMGR bridge. IOHIDFamily sits at the same addresses in the fuxi kernel as in UniXNU's reference: the pinned constructor, handleStart and handleReport instructions match, getMetaClass returns the bound metaclass, and IOHIDDevice overrides the same 18 IOService slots, with its 56 own slots in the kext.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- One boot of stage 4 reset the phone for an unknown reason \(see findings\). Unverified: whether the done bit latches without the TCS interrupt, stable contact IDs over longer gestures, and the HID orientation on a portrait panel. The HID layer is linked but not yet seen on the device.
- GENI has no setting for the 10 us chip-select hold the vendor driver uses \(SPI\_DELAY\_CS\).

### Next action {#input-next_action}

- Boot an image with fuxi-touch-hid=1 and read the HID row: the device should start, an event driver attach, and the hid counter rise with each touch. If a reset happens again, record how the phone reached fastboot and what ran before it.

### Evidence {#input-evidence}

- `source`: [FTM5 protocol and contact tracking with host tests](https://github.com/OddlyLabs/FuxiFtsTouch)
- `source`: [Staged board probe](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/FuxiTouchProbe.cpp)
- `source`: [Touch facts with sources and the Android measurements \(sections 2 and 6\)](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/fuxi_touch_panel_porting.md)
- `device`: [Stage 3 report on the panic screen: reset status 0 after 1 attempt, last event 03 00 00 \(ready\), chip id 36 40, SPI at 12000000 Hz, no transfer error](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [Stage 4 report on the panic screen: in1 mv8 up1, position 2885,18595, no error, no failed transfer](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image p3-poll (SHA-256 d17cc5498a404abd): fuxi-touch=4 fuxi-touch-poll=1 fuxi-touch-panic=2</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [The phone reset by itself after the bands; Android up 65 s after the boot command; no report](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image t4b-touch (SHA-256 ca080270f58e179c): fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [Stage 4 report with the interrupt: in1 mv9 up1, position 1295,16685, irq11/0, rd12, no error, no failed transfer](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image t4c-diag (SHA-256 dd04ebd82e680c5f): fuxi-touch=4 fuxi-touch-panic=2 armcpu-diagnostics=1</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [Stage 4 report with the interrupt: in1 mv8 up1, position 1635,19935, irq10/0, rd11, no error, no failed transfer; no reset this time](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>second fastboot boot of image t4b-touch (SHA-256 ca080270f58e179c): fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [Two fingers, one lifted: in2 mv539 up1 c1 at 3095,15215, irq290/0, rd291, no error, no failed transfer; no reset](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>third fastboot boot of image t4b-touch (SHA-256 ca080270f58e179c), from running Android through adb reboot bootloader</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.
- `device`: [Two fingers, one lifted: in2 mv221 up1 c1 at 3575,13965, irq113/0, rd114, no error, no failed transfer; no reset](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image m1-touch (SHA-256 be38300f17d03ca1): uefi-fuxi c5793bc2, fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.
- `device`: [Two fingers, one lifted: in2 mv80 up1 c1 at 4095,17295, irq43/0, rd44, no error, no failed transfer; no reset](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s1-smp (SHA-256 281e450dddc9dea5): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `740711055534bd48f056f25d7bbc2673b1f57044`.
- `device`: [Two fingers, one lifted, all cores running: in2 mv167 up1 c1 at 7495,11165, irq86/0, rd87, no error; the probe reported from core 3](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s2-smp (SHA-256 6ca28d294bb2b318): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `device`: [One tap, all cores running with IPIs: in1 mv6 up1 at 3665,16785, irq8/0, rd9, no error; the probe reported from core 4](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s3-selfipi (SHA-256 ff832779a415c262): sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `device`: [Stage 2 of 4, error -19 at step 7: reset -19 after 3 tries and the 4-wire fallback, chip id 00 00, no ready event, no failed transfer](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image p4-power0 (SHA-256 a2c0581f2ea1cacb): fuxi-touch=4 fuxi-touch-panic=2 fuxi-touch-power=0</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `host`: [IOHIDFamily contract: instructions, metaclass, 207-slot vtable and IOService bindings as pinned](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/ci/check-hid-bindings.py)
  Command: <code>python3 ci/check-hid-bindings.py &lt;prelinked kernel of run 41419783238&gt; --contract-only</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `host`: [The HID archive, its bindings and FuxiHidProbe.cpp link; the only undefined symbol is \_native\_buttons\_set\_sink, NativeHidInput's weak import for the combined device's buttons, which a static kernel link still needs defined. FuxiHidProbe.cpp now defines it and never calls the sink.](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41437861526)
  Command: <code>CI build of the kernel (run 41437861526)</code>. Revision: `9a04dd78c087b9a7e5a3a87452e9149603e99107`.

## GPU {#gpu}

`planned`

Components: `Adreno740`, `AdrenoMetal`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 740 of SM8550, the same GPU as sheng.

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO is not set.

### Procedure {#gpu-procedure}

- Reuse the sheng GPU components after display and storage work.

### Development findings {#gpu-findings}

- No fuxi GPU observation yet.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Not started.

### Next action {#gpu-next_action}

- None before the first boot.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

Components: `QcomBaseband`.

### Hardware and dependencies {#network-inputs}

- The Wi-Fi chip of the board, from the stock device tree.
- The fuxi Qualcomm MPSS modem: the CAF running device tree \(/soc/remoteproc-mss@04080000, qcom,ipa@3e00000, qcom,smp2p-modem, the GLINK IPCRTR and DS channels\) and the UEFI stock DTB sm8550-xiaomi-fuxi.dtb.

### Configuration {#network-configuration}

- No network component is selected.
- The baseband design inputs are in docs/fuxi-baseband-plan.md: eleven difficult items \(D1 upstream merge, D2 IPA v5.5, D3 board adapter rewrite, D4 QRTR/IPCC/rmtfs, D5 SCM glue, D6 low DRAM, D7 SMEM item 497, D8 SIM and RF facts, D9 iPadOS integration, D10 build chain, D11 missing fact sources\) and stages S0 to S10.
- The QcomBaseband component is selected and its archive is linked: unixnu-fuxi/board.toml names component:QcomBaseband in the kernel archives, and configs/fuxi\_defconfig force-loads build/qcom-baseband/libQcomBaseband.a.

### Procedure {#network-procedure}

- Identify the Wi-Fi chip and its bus.
- S0 merge UniXNU origin/main without the baseband and keep the build green.
- S1 freeze the fuxi baseband facts into facts/baseband/.
- S2 add the upstream QcomBaseband component without the board adapter.
- S3 write the fuxi board adapter and regenerate the IPA v5.5 tables.
- S4 start the MPSS over PAS and keep RF off.
- S5 open the GLINK IPCRTR and DS channels and bring up QRTR.
- S6 bring up the read-only QMI control plane.
- S7 read SIM slot 1 and collect its signal metrics, RF still controlled.

### Development findings {#network-findings}

- The modem's published service list is exactly two entries: SERVREG\_NOTIF \(0x42\) and SSCTL \(0x2b\). Neither can lead to UIM, and the one service that could - the locator, 0x40 - was asked for in upstream's own form and was not answered.
- The modem's name service answers nothing. Over the 15351 seconds of run-20261121-113715 the port sent 84 service lookups in all - the counter reads 'the service lookups sent 84' and stops moving at t=69 s - and the modem answered 2 of them; the figure '3042' an earlier version of this finding quoted was a timestamp in the log, not a counter. The two NEW\_SERVERs the modem sent came after every lookup had already gone out, so they are its own announcement and not an answer. Upstream Linux's name service refuses a lookup that does not come from the node it bound to \(ctrl\_cmd\_new\_lookup: \`if \(from-&gt;sq\_node \!= qrtr\_ns.local\_node\) return -EINVAL;\`\), and the modem runs that same code.
- Service 0x42 is SERVREG\_NOTIF, a state notifier for one named service path, and it has no list message: its whole set is register-listener \(0x0020\), query-state \(0x0021\), state-updated \(0x0022\) and restart-protection-domain \(0x0024\). The last of those is a hazard of the same kind as SSCTL's restart and is never sent. The service that does list is SERVREG\_LOC, 0x40, whose GET\_DOMAIN\_LIST message answers with the domain list; upstream's protection-domain mapper registers for it by name with version 1 and instance 1.
- The modem's own SMP2P holds two entries and no more: 'smp2p' \(0x0\) and 'slave-kernel' \(0x6\). The value 0x6 is the ready bit \(0x2\) and the handover bit \(0x4\). There is no entry the port does not know, and in particular none that names a service the modem is waiting for. The AP's own outbound 'master-kernel' entry is created and never written, which is also what Linux does: upstream uses that entry for the stop state \(qcom,smem-states = &lt;&amp;smp2p\_modem\_out 0&gt;\) and not for bringing the modem's services up.
- The modem's own service registry table is on the device and has been read: /image/modemr.jsn is 710 bytes and names one protection domain, msm/modem/root\_pd with qmi\_instance\_id 180, and inside it two services, tms/servreg and gps/gps\_service, both with service\_data\_valid 0 and service\_data 0. The reference locator \(hakios.mpss.c servreg\_load\) reads exactly this shape and builds one entry per provider/service pair, so the table answers 'tms/servreg at msm/modem/root\_pd, instance 180'. The instance 180 is the instance of the services the table maps, not the instance of the locator itself, which the reference publishes as 257. The other six tables \(adspr, adsps, adspua, battmgr, cdspr\) carry their own domains and have not been read yet, so the full table is their union and not this file alone.
- The metadata the secure world authenticates is taken out of the .mdt file, not out of the joined image of the .bNN pieces. Linux drivers/soc/qcom/mdt\_loader.c, qcom\_mdt\_read\_metadata: the ELF header is copied out of the .mdt, and the hash segment is copied from fw-&gt;data + ehdr\_size when ehdr\_size + hash\_size == fw-&gt;size \(the packed branch\), which is the .mdt of 4044 bytes for modem\_dtb \(148 byte header part plus a 3896 byte hash segment\) and 6364 for modem.mdt. The port read the metadata out of the joined image instead, where the hash segment sits at the program header's p\_offset \(4096 for modem\_dtb, the .b02 piece\). Upstream takes the hash segment of the split segments from the .bNN piece when it loads them \(mdt\_load\_split\_segment\), so both files are needed and the two must not be mixed. How much this changes the bytes is not established: the .mdt file of a split image is normally the header part followed by the hash segment, which for modem\_dtb is exactly b00 followed by b02, so on this board the two sources may well be byte-identical and the change a no-op in the bytes while still being the upstream-correct source. The mode 11 probe now counts the differing bytes between the two forms and the runtime log says which source was used, so the next device run measures it instead of assuming it.
- No fuxi network observation yet.
- The fuxi modem is an integrated Qualcomm MPSS reached over GLINK/QRTR and QMI, not an Apple PCIe baseband: the stock device tree has modem\_pas enabled and no baseband node. The upstream QcomBaseband component's protocol direction therefore fits, and its Apple class names are a deliberate facade for an unmodified CommCenter.
- The upstream QcomBaseband component is not in this fork. The fork is 611 commits behind and 161 ahead of origin/main, and a merge-tree dry run reports 98 conflicts: 73 in docs/, 11 other scripts and data files, 6 in scripts/unixnu/, 5 in the repository root \(components.toml, .gitmodules, README.md, README.zh-CN.md, devices.toml\) and three submodule pointers.
- The device repository already carries the low-level substrate: SMEM by item id, SMP2P, generic GLINK-SMEM, MDT parsing with PAS metadata, and a FAT reader that already mounts the device's own modem\_a/modem\_b partitions read-only. The missing pieces are the SCM call glue \(an equivalent sequence already runs for ADSP in package/FuxiAdspProbe.cpp\), QRTR itself, IPCC, the modem PAS sequence and IPA v5.5.
- The IPA register and endpoint tables of the upstream component target SC7180 IPA v4.2, while the fuxi stock device tree reports qcom,ipa-hw-ver = 0x18 and the mainline fuxi kernel uses ipa\_data-v5.5.c with the AP\_MODEM\_RX and MODEM\_AP\_RX endpoint ids moved from 23 and 21 to 24 and 22. The tables must be regenerated, not transcribed.
- The mainline fuxi kernel records six baseband pitfalls that also apply here: the modem-tables mapping is 0x146a8000 rather than 0x14688000, the INIT\_MODEM\_DRIVER request needs the hw\_filter\_stats\_info, smem\_info and per\_stats\_smem\_info TLVs, SMEM item 497 belongs to the modem so the AP must map the whole SMEM region instead of allocating the item, the GSI modem channels must be halted after the modem goes offline, the QRTR HELLO race must not drop the remote NEW\_SERVER announcements, and coherent allocations must come from low DRAM.
- Only the hw\_filter\_stats\_info TLV \(0x23\) is filled on fuxi. The smem\_info \(0x24\) and per\_stats\_smem\_info \(0x25\) TLVs are guarded by \!ipa-&gt;smem\_modem\_owned, and the fuxi whole-SMEM-map path sets that flag, so those two must stay unset.
- The upstream component needs no rmtfs for firmware: the existing FAT reader over modem\_a/modem\_b covers it. Whether the modem asks the AP for NV or calibration files at runtime is still open and is a S1 question.
- The card 1 goal was already reached once on this same fuxi under mainline Linux: UIM reports both physical slots ACTIVE, card 1 registered on CHN-UNICOM 460-01 with LTE RSRP -82 dBm and SNR 21.8 dB and later on 5G NR with signal 50. The hardware and modem side therefore have no open question; the work on this side is replacing the Linux userland stack with an in-kernel QMUX/QMI bridge.
- The mainline ModemManager 1.25.95 treats the last ACTIVE slot as the active one, which reprobes forever when both slots are ACTIVE, and its --set-primary-sim-slot is a no-op in that state. The single radio state owner of S7 must not reproduce either behaviour.
- The audio chain already solved the low DRAM problem on the device: a fixed 0xd0000000 64 KiB mapping with kIOMapAnywhere, after a runtime allocation that landed at 0x8CFF84000 and failed. The modem PAS reuse of that path is new work because the modem segments are far larger than 64 KiB.
- The modem PAS ids are confirmed. Linux's drivers/remoteproc/qcom\_q6v5\_pas.c, the sm8550\_mpss\_resource entry, states the modem image's pas\_id as 4 and the modem device tree blob's dtb\_pas\_id as 0x26 \(38\), with proxy\_pd\_names &\#123;cx, mss&\#125;, load\_state modem and the firmware names modem.mdt and modem\_dtb.mdt. The same source gives the crash-reason SMEM item 421, the minidump item 3 and the ssctl id 0x12.
- The modem's transport is now traced from primary sources. Linux reaches it as remoteproc\_mpss \(sm8550.dtsi: compatible qcom,sm8550-mpss-pas, reg 0x04080000/0x10000\) with a glink-edge child carrying qcom,remote-pid = &lt;1&gt;, which drivers/rpmsg/qcom\_glink\_smem.c maps onto SMEM items 478 \(the 32-byte descriptor: transmit tail, transmit head, receive tail, receive head\), 479 \(FIFO\_0\) and 480 \(FIFO\_1\). The modem opens the rpmsg channel named IPCRTR, which net/qrtr/smd.c matches, and the QRTR packets travel on it whole.
- XNU has no QRTR at all: no af\_qrtr.c, no bsd/soc/. The Trogdor reference port keeps its QRTR transport in bsd/dev/coachz\_wifi.c, a file the fuxi tree does not have. The fuxi therefore needs its own QRTR protocol layer, which is what the component's platform/fuxi/qcom\_qrtr.c is.
- The QRTR wire format is taken from Linux net/qrtr/af\_qrtr.c and include/uapi/linux/qrtr.h: a 32-byte little-endian header \(version, type, src\_node, src\_port, confirm\_rx, size, dst\_node, dst\_port\), version 1, the payload padded to four bytes, and the header and payload in one contiguous buffer because skb\_push\(\) puts the header in front of the payload the skb already holds.
- The fuxi HELLO race in the mainline patch set is a real hazard for this port: the modem's name service ignores a DATA packet that arrives before our own HELLO went out, so the layer drops such a packet rather than sending it \(hello\_dropped counter\).
- The GLINK, SMEM and SCM plumbing is reused from the device repository \(package/QcomGlink.c, package/QcomSmem.c\) and only the QRTR framing and the IPCRTR channel binding are new, so no Linux-specific mechanism is copied into XNU.
- The component builds and links into the fuxi kernel: the archive is built from the tree's own compile records, the prelinked kernel carries \_fuxi\_modem\_start, \_fuxi\_modem\_poll, \_fuxi\_modem\_report and the \_qrtr\_\* protocol entry points alongside the AppleBaseband classes.
- The IPA data path \(coachz\_modem\_data\_send and coachz\_modem\_data\_receiver\) is not implemented for the fuxi and returns ENETDOWN. It is not on the critical path of the card 1 goal: SIM status and signal information ride the QRTR control channel, not the IPA raw-IP path.
- The modem's binding is now frozen in facts/baseband/: binding.toml carries every value a build would use with its state \(confirmed, inferred, chosen or unverified\) and the source it rests on, and manifest.toml states what each source proves and what it cannot. The PAS ids, the GLINK item ids, the IPCC client, the SMP2P items, the ready and fatal bits and the QRTR framing are confirmed from first-hand sources; the SMEM, IPCC, AOP and RPMh windows are inferred from the shared SM8550 platform.
- The component carried two real defects, both found by driving the real adapter in a host integration test rather than by reading it. The first: the adapter sent its HELLO the moment it started, before the GLINK channel was up, so the packet had nowhere to go and was lost; the HELLO is now owed and sent from the owner's poll once the channel is up. The second: the answer to the modem's own HELLO was a one-shot send, and it was always refused because the remote's receive intent was still held by the very packet that carried its HELLO; the answer is now owed and flushed on the next event. The integration test fails against both old behaviours and passes against the new one.
- The modem's PAS sequence now lives in one place, package/FuxiModemPas.h, and the probe drives it: the device tree blob first, then the modem image; INIT\_IMAGE, then MEM\_SETUP only for a relocatable image, then AUTH\_AND\_RESET; and success is x0 == 0 and x1 == 0 with nothing else. The host check scripts/check-fuxi-modem-pas-host.py checks that header directly, and it fails if the order is swapped or the success test is loosened.
- The modem probe is wired into the boot path: patches/xnu/fuxi-modem-probe.patch calls native\_fuxi\_modem\_probe from bsd\_init under DEVELOPMENT \|\| DEBUG, and the probe does nothing unless the fuxi-modem boot argument is set. The kernel links with it, and the prelinked kernel.macho carries \_native\_fuxi\_modem\_probe, \_fuxi\_modem\_start, \_fuxi\_modem\_poll, \_fuxi\_modem\_report and \_qrtr\_flush\_hello\_reply.
- The baseband facts now have a checker of their own, scripts/check-fuxi-baseband-facts.py, the counterpart of the audio one. Writing it found three real defects in the binding, all of which the record checker does not look at: a dangling evidence key \(the DTB carveout cited linux.sm8550.dtsi.mpss\_dtb\_region, which the manifest never defined\), an entry with no evidence at all \(rails.mss\_in\_cmd\_db\), and a wrong statement in the manifest about the modem's interrupts-extended. That last one matters: the CAF tree lists six modem interrupts as wdog, fatal, handover, ready, stop-ack, shutdown-ack, so 0x77 0x00 is fatal and 0x77 0x01 is handover, while the manifest had called 0x77 0x02 fatal and 0x77 0x01 ready. The code was already right \(package/FuxiModemProbe.cpp uses Linux's numbering, fatal 0x1 and ready 0x2, because Linux's sm8550.dtsi has no handover and so numbers the rest one lower\), but the record of it was wrong and would have led the next person to the wrong bit. The checker verifies every evidence key resolves, that no confirmed value rests on a design decision, and that the board's own device tree still declares the SMP2P pair, the IPCRTR channel, the mss.lvl rail, the remote pid and the interrupt order. It was proved to fail by breaking each of those in turn.
- The modem's runtime path ran on the device for the first time on 2026-11-19 and reached stage 3, the rails vote. That is the first stage that needs the vote to complete, and it completed on the forced major-3 RSC layout: before the fix the probe took the version 2\_7 offsets for a DRV2 id register that reads zero, wrote the request to registers that are not the request registers, and the done bit never came. The ADSP's runtime being off is what let the modem through the interrupt lines: the ADSP's bring-up runs first in bsd\_init and takes the IPCC line 261 and the RSC line 37, and an interrupt line can be attached only once per boot, so while the ADSP held them the modem's stepIpcc would have failed with kIOReturnExclusiveAccess. The modem was not started: the secure world refused the DTB's metadata on the first PAS call, INIT\_IMAGE, with 0xFFCFFFBB. The modem firmware is on the board, and the device says so. The kernel's read-only inventory \(fuxi-modem=1\) mounts the firmware partition's FAT volume and lists its /image directory: 448 entries, among them modem.mdt \(6364 bytes\), modem\_dtb.mdt \(4044 bytes\) and the split segments modem.b00 to modem.b31 with b14, b21 and b30 absent, 29 segments in all. The two names the secure world asks for are the two names the board carries, so the PAS sequence's file lookup has nothing left to guess. The partition is a shared image partition: it also holds adsp.mdt, cdsp.mdt, cpusys\_vm.mdt, ipa\_fws.mdt and the per-feature images, so a lookup of modem.mdt must not be confused with the partition being the modem's alone.
- Which slot the modem's firmware comes from was an assumption until the fuxi-modem=12 survey measured it on the device. The two slots are two distinct partitions and both carry the modem's firmware, and they are different builds: their modem\_dtb blobs differ in 95 bytes inside the hash segment. The fuxi-modem=13 probe then offered each slot's own blob to the secure world and both were refused with the same 0xFFCFFFBB, so the slot is not the reason for the refusal and neither build is accepted. What the two refused blobs share and the accepted ADSP blob does not is that the modem's device tree blob is a fixed image \(its segment names 0x9b000000\) while the ADSP's is relocatable; that difference is now the first thing left to check, and it is a fact about the board's reserved-memory layout rather than about the modem's code.
- The four address checks are done and they close the address width as a cause. The metadata address is a physical address, taken from getPhysicalSegment\(0, nullptr, kIOMemoryMapperNone\), which returns the descriptor's physical address and not a virtual one and not an IOMMU DMA address. Upstream allocates the same buffer on the SCM platform device, whose masks default to 32 bits: setup\_pdev\_dma\_masks gives it coherent\_dma\_mask = DMA\_BIT\_MASK\(32\) and a DMA\_BIT\_MASK\(32\) dma\_mask, and qcom\_scm\_probe sets neither itself, so upstream's dma\_alloc\_coherent of the 4044 bytes lands below 4 GiB or fails. The address itself travels as a 64-bit value \(desc.args\[1\] is u64\), so the SMC encoding does not truncate it: the width constraint is in the allocation, not in the call. Upstream's mechanism is dma\_alloc\_coherent, the coherent DMA API; it is not CMA and not reserved-memory, because the reserved-memory regions are the firmware's own carveouts and hold the segments rather than the metadata. The use\_tzmem branch, which would use the TrustZone memory pool instead, is off on this board: needs\_tzmem is unset and remoteproc\_mpss carries no iommus property, so upstream uses dma\_alloc\_coherent here too. The board has no DRAM below 0x80000000 at all, the lowest AddMem DRAM row in the UEFI map being 0x811d0000 of 0x30000 bytes with everything else below 4 GiB reserved, so upstream's 32-bit coherent mask cannot be satisfied by an ordinary allocation here; that is exactly what the mainline fuxi port hit, its modem\_dtb PAS init returning -12, fixed by CONFIG\_ZONE\_DMA and CONFIG\_ZONE\_DMA32. But the width does not explain the refusal: in the PAS matrix the ADSP's metadata at 0x8d0b1f000 was accepted with 0/0 while the modem's at the neighbouring 0x8d0b1e000 was refused, and both are above 4 GiB, so a secure world limited to 32-bit addresses would have refused both. The port's mask \(0xfffffffffffff000\) is unconstrained where upstream's is 32-bit: a real difference, but not the cause, so the allocation is not changed in this round. One earlier claim is withdrawn: the metadata address was recorded as being outside this board's DRAM, and the UEFI memory map disproves it, since the row DRAM 0x8c0000000 of 0x140000000 covers 0x8C0000000..0xA00000000 and every measured metadata address is inside it.
- The device run found two real defects in the inventory path, both of which the host test could not see because the test builds its own image and mounts it itself. The first: the probe checked for the firmware partition and gave up before waiting for it, so on the device the check ran in bsd\_init, long before the UFS driver was up, and the probe printed 'the firmware partition is not there yet' and stopped. The wait for the partition came after the check, where it could never be reached, so it was dead code; the wait now comes first. The second: the listing stopped at 64 entries per directory, so the run reported 65 entries and the modem's own directory /image/modem\_pr was never walked. The cap is now 1024 and the modem's directory is listed too. Both were caught by the device run and not by the host test, which is the case for having both.
- The RPMh corner the modem's rails are voted to is settled from Linux's own source. Linux's sm8550\_mpss\_resource carries no proxy\_pd\_performance\_states, so qcom\_pas\_pds\_enable asks for INT\_MAX; rpmhpd\_set\_performance\_state walks the level list for the first entry at least as large and steps back one entry when the request is above every level, so the request lands on the highest corner. rpmhpd\_power\_on votes max\(pd-&gt;corner, pd-&gt;enable\_corner\), and the enable corner, the first corner with a non-zero level, never exceeds the highest one. Whether the RPMh state has been synchronised makes no difference: the unsynced branch of rpmhpd\_aggregate\_corner uses level\_count - 1 and the synced branch is handed the same corner. Only the active vote reaches the wire at modem start, because \_\_rpmh\_write sends only the ACTIVE\_ONLY state and the wake and sleep votes stay in rpmh.c's cache until the processor suspends. The port's vote was therefore already correct; what changed is that the rule now lives in one place, package/FuxiRpmhCorner.c, and is pinned by a host test.
- The porting hook's fourth rule was described but never implemented: the state carried an empty defects dict that was written to and cleared but never populated, so nothing was ever blocked. It is implemented now. The defects come from a dedicated section of PORTING\_BLOCKERS.md \(已发现的缺陷\), because the other entries of that document are open questions waiting on a device measurement and must not block the work. A defect listed there blocks the next write of an unrelated file and releases when the defect's own file is written. The notes are the source of truth, so an empty state file cannot release the block and a defect taken out of the document stops blocking at once. scripts/check-porting-rules-host.py exercises the rule in both directions, and the hook was seen blocking a real write of mine while it was still treating every entry of the blockers document as a defect, which is how the over-triggering was found.
- The region assignment is done and the secure world accepts it, and the refusal does not change. Linux drivers/remoteproc/qcom\_q6v5\_pas.c, sm8550\_mpss\_resource, carries region\_assign\_idx 2, region\_assign\_count 1 and region\_assign\_vmid QCOM\_SCM\_VMID\_MSS\_MSA, and the ADSP's entry carries no region\_assign\_idx, so this is the one structural difference between the two paths. The port now does it, in package/FuxiModemAssign.h and stepAssign\(\), at upstream's position in the sequence: before any PAS call. The call is the memory-protection service, not the peripheral authentication service: service 0x0c, command 0x16, seven arguments, argument-type word 0x1117. Seven arguments do not fit in SMC64's registers the way the PAS calls do, so the transport is upstream's: the arguments past the fourth go into a separate block of seven 64-bit little-endian values whose physical address is what x5 carries, because the quirk's session register is x6. The block itself has the source owners at 0, the memory to map at 64 and the new owners at 128, 192 bytes in all. Upstream's block does not need secure memory: the TrustZone pool it is taken from is backed by an ordinary coherent DMA allocation unless CONFIG\_QCOM\_TZMEM\_MODE\_SHMBRIDGE is on, and that option is off by default and is off in this port's reference kernel config. On the device on 2026-11-20 the call answered scm 0/0: the DSM region was handed from the hypervisor's own owner to the modem's MSA with read and write. The modem's device tree blob's INIT\_IMAGE was still refused with the same code as before, 0xFFCFFFBB. The region assignment is therefore not the reason for the refusal, and the analysis document's hypothesis that it was is measured to be false.
- The port's PAS sequence is upstream's sequence on this board, and that was checked item by item against the upstream source on 2026-11-20 rather than assumed. The region assignment is done and accepted \(scm 0/0\) and it is not the reason for the refusal. The three steps' argument-type words match byte for byte \(INIT\_IMAGE 0x82, MEM\_SETUP 0x03, AUTH\_AND\_RESET 0x01\). The metadata comes out of the .mdt file, as upstream's packed branch does. The order matches: upstream's blob INIT\_IMAGE is in the start phase, after the rails vote, because upstream's qcom\_pas\_load is the remoteproc load callback and the remoteproc core calls it from rproc\_start, so the port's assignment then rails then PAS is upstream's order. A fixed image gets no MEM\_SETUP and its segments are placed from the carveout's physical base, which is what the port does. The carveout addresses match the board's own device tree \(mpss\_region 0x8a800000 of 0x10800000 and q6\_mpss\_dtb\_region 0x9b000000 of 0x80000\). The one item left was the SCM's own clocks and bandwidth, and reading upstream showed the clock half is a no-op here: the sm8550 device tree's scm node carries no clocks property, so upstream's devm\_clk\_get\_optional returns NULL and clk\_prepare\_enable\(NULL\) returns 0. So the refusal is not a missing upstream step.
- The always-on processor's window is at 0xc300000, not 0xc30000. The port's kAossBase had one hex digit missing, so the QMP mailbox was mapped an MiB below the real one and reading the descriptor killed the kernel. Upstream's sm8550.dtsi gives the aoss\_qmp node reg = &lt;0 0x0c300000 0 0x400&gt;, the CAF live device tree gives the same, facts/audio/binding.toml's aoss\_base is the same value, and the ADSP probe already maps that value. Measured on the device on 2026-11-20: with the address corrected the QMP descriptor reads out as upstream expects \(word 0 is QMP\_MAGIC 0x4d41494c, word 1 is QMP\_VERSION 1, words 13 and 14 are the mailbox size 728 and offset 296\), the handshake opens, the load state message is answered, and the modem comes up.
- The bring-up order that worked is upstream's qcom\_pas\_start order: the blob's INIT\_IMAGE and segment copy, the mailbox handshake, the load state message to the always-on processor, the blob's AUTH\_AND\_RESET, the image's INIT\_IMAGE and MEM\_SETUP and segment copy, and the image's AUTH\_AND\_RESET. The load state message goes before the blob's reset, which is where upstream puts it and where the reference port for the same modem \(hakios.mpss.c, step\_start\) puts it too. The earlier round that reordered it and saw a regression was measuring the wrong thing: that run was already stopped at the mailbox, so the difference it showed was not about the order.
- Two defects in the bring-up path were found and fixed: qcom\_qmp\_step was only called from the interrupt handler, so the handshake was never started \(the doorbell that asks the always-on processor was never rung\), and waitEvents ignored the result of assert\_wait\_timeout, so every bounded wait was in fact unbounded \(the same defect was in package/FuxiAdspProbe.cpp\).
- The owner thread was stranded after the first seconds, for a reason that was in the port's own wait: waitEvents could return with the pending bits already taken by another path, and it then blocked with no timeout \(package/FuxiModemProbe.cpp, the thread\_block\(THREAD\_CONTINUE\_NULL\) after the woken-but-empty case\). The doorbell that woke it had already been accounted for and nothing would wake it again, so the link's service loop stopped. A stopped thread looked exactly like a quiet link, which is why the link looked silent. The wait now returns instead of blocking, and the report says every second whether or not anything moved, so a silent link and a dead thread are told apart.
- The name service answered us only after the control packets were given a body. Upstream's QRTR name service does not read the header's type field: it reads the command word at the start of the body \(Linux net/qrtr/ns.c, the qrtr\_ns\_worker switch on pkt-&gt;cmd\), and the body is a whole qrtr\_ctrl\_pkt, the command word and a 16-byte union \(Linux include/uapi/linux/qrtr.h\). The port sent its HELLO with no body at all, so the modem had no command word to read, and upstream's own receive path refuses such a packet outright \(af\_qrtr.c: if \(\!size \|\| size &gt; len ...\) goto err\). Our HELLO was invisible to the modem, and that is why it announced no service. The convention was established from the device, not from reading: the trace hook \(qrtr\_set\_trace\) shows the modem's own HELLO is a 52-byte packet whose header says type 2 and size 20 and whose 20-byte body's first word is the command. Every control packet now carries the body, built inside qrtr\_send\_from so no caller can forget it, and the reply to the peer's HELLO carries our own node id where the peer looks for it. After the change the modem sent a NEW\_SERVER \(type 4\): service 66 \(0x42\), instance 0xb401, node 0, port 1, and the heartbeat's server count went from 0 to 2.
- The modem's open for a channel nobody here serves was answered, and it was not what stopped the modem. The modem opened SSM\_RTR\_MODEM\_APPS, the edge it uses to ask for a subsystem restart, which this port does not serve. Upstream answers such an open: Linux drivers/rpmsg/qcom\_glink\_native.c allocates a channel for the name in qcom\_glink\_rx\_open and sends the OPEN\_ACK, and qcom\_glink\_create\_remote then sends its own OPEN and waits for the acknowledgement. The port only counted it. It now allocates the channel and answers it \(package/QcomGlink.c\), with no intents on it, because nobody here serves it. The device proved this change was not the reason the modem was silent: the transmit count went up by two, the open was acknowledged, and the modem still announced nothing until the control packet's body was fixed.
- Mainline Linux got this same modem running on this same board with this same firmware, which rules the firmware out as the thing the secure world refuses. The mainline port's handover note \(/tmp/x13/docs/交接-新会话-20261030-2110.md\) records modem12 as the first run where the baseband stayed up for 4584 s and registered on CHN-UNICOM 460-01, and its device tree names the same files from this board's own partition, modem.mdt and modem\_dtb.mdt, with the same remoteproc\_mpss. So the blobs the port offers are blobs the secure world accepts on this board. What mainline actually had to fix was the metadata's address width: upstream's qcom\_scm\_pas\_init\_image allocates the metadata with dma\_alloc\_coherent, the SCM platform device's mask defaults to 32 bits, this board has no usable coherent region below 4 GiB, dma\_alloc\_coherent returned NULL and the modem\_dtb PAS init answered -12. Mainline's fix was CONFIG\_ZONE\_DMA and CONFIG\_ZONE\_DMA32, whose only effect is to let the metadata land below 4 GiB. The port's metadata lands at 0x8d39ab000, above 4 GiB, because the port's mask is 0xfffffffffffff000 and does not constrain the address width at all. The address width alone does not explain the difference between the two blobs, since the ADSP's blob was accepted from 0x8d0b1f000, also above 4 GiB; but it is the one lead that is backed by a working bring-up of this exact firmware on this exact board.
- The modem asks the application processor where its own services are, through a locator on QRTR service 64, and it asked: the port published the locator with a NEW\_SERVER to the modem's node 0 control port, the body &\#123;4, 0x40, 0x0101, 1, 0x4001&\#125;, and the modem's very next packet was a DATA packet to port 0x4001 carrying QMI 0x0021 GET\_DOMAIN\_LIST with the wanted name in TLV 1 as a plain string. The port is the host service the modem asks, so the request and not the modem's own name service is the way the modem's stack finds out what it offers. The answer's shape came from two references that agree: Linux's protection-domain mapper \(hakios.mpss.c:4608-4684\) and the reference port's own umi3\_servreg\_domains \(umi\_modem\_qmi.h:198\). Three things in it are easy to get wrong and the device run settles all three. The wanted name is the request's TLV 1, a plain string and not an element of a list. The table's revision in TLV 0x11 is the constant 1 and not the table's own version, which the dumped modemr.jsn gives as 1.1.1. And the domain record in TLV 0x12 is a length byte, the name without a trailing NUL, the instance as four little-endian bytes, the validity byte and the service data as four more little-endian bytes; the answer for tms/servreg held one domain, msm/modem/root\_pd at instance 180. The locator is served in the adapter's own data hook and not by the bridge, because the bridge accepts only its own client ports and would refuse this one. The code is at UniXNU commit c2ae87b992f7ad23c66383f5deab5532ea50088f and the probe at unixnu-fuxi commit 9bde260f8666dfa2c98b8e602216155caee17db2. The modem asked a second name, tms/pddump\_disabled, which is not in the modemr.jsn table, and it was answered with success, zero domains and no list; that name is what decides which .jsn to read next. The modem still published only its two services and UIM was still not published, so the locator is necessary but not sufficient: the modem asked and was answered, and did not bring its stack up over it.
- The modem reads its four files through a buffer the application processor shares with it, over QRTR service 14, and the port now serves it: the modem asks OPEN with the path as the TLV 1 value itself and no length in front of it, and it asked for /boot/modem\_fs1 and /boot/modem\_fs2. The four files are the GPT partitions modemst1, modemst2, fsc and fsg, read into memory of ours with the read-only partition reader, which exposes no write counterpart at all, so not one byte of them is ever written; a write request from the modem changes the memory copy and nothing else. The buffer is the first 2.5 MB of the compute DSP's reserved memory at 0x9c900000, mapped write-combine, and its size is the modem's own: the ALLOC\_BUFF request asks for 0x00280000 bytes, which is exactly this window. The address is below 4 GiB because the modem's requests carry 32-bit addresses. The one thing that took three runs to settle is the assign: the secure world refused the reference's three owners with -2 and the answer word 86, and the refusal said nothing about its cause, so a sweep of the four possible shapes settled it in one run. The third owner was the navigation processor, VMID 0x2b, and this board does not have one: the device tree declares 0x03, 0x2d, 0x31 and 0x32 and there is no 0x2b anywhere in it, and its own rmtfs node carries no qcom,vm-nav-path. The reference has the same choice to make and makes it a boot option \(hakios.mpss.c, rmtfs\_share: option\("modem\_no\_nav"\) ? 2 : 3\). With the two owners the assign is accepted at once and the modem reads 5120 sectors and writes 5120 back, which is the whole buffer. The causal result is the important one: with the assign refused the modem published two services and no UIM, and with it accepted it published forty-eight, UIM \(0x0b\) among them, so RMTFS was the gate on the modem's stack and not IPA or TFTP. The code is at UniXNU commit 6d506519e61d09ed0a32448d95175197b29abb1c and the board adapter at unixnu-fuxi commit 2ad8fe8ec7f4958839dbe90a7551198b0218fc8a; the evidence is evidence/2026-11-22-modem-rmtfs.md.
- The QRTR flow table was one destination too small, and the answer it dropped was the modem's write. The flow control of upstream's net/qrtr/af\_qrtr.c is keyed on the destination's node and port, and the modem opens a source port for every stream it starts: the seven remote-file-system requests of 2026-11-22 came from seven ports and nine were in use over the run, while the table held eight. The ninth destination was the port 110, which carried the write request, so its answer had no slot and was refused. Nothing on the log said so, because the request was not refused by the file system: the counter read seven requests and six answers, and the sectors themselves were moved, so the fault was invisible from the file system's side. The table is now wider, a slot whose credit is all back is reusable, and the report says how many destinations are in use, so a table that is filling up shows up in the log instead of showing up as a missing answer. The fix is at UniXNU commit 0826e1074950137514faf27250deb5710b47214c and has not been run on the device, because the phone was not on USB when it was made.
- The card is asked for, not waited for. The eSIM control in this tree only speaks when a client asks it to, and a physical card is not that: an eUICC is a client that wants an eUICC. So the read of card slot one is one request, the UIM message 0x0047 Get Slot Status, with no TLVs, sent once after the modem publishes UIM. It asks for the state and nothing else: it does not switch the slot, it does not authenticate, and it writes nothing to the card, so it is safe to send. The answer is not decoded, because the TLV layout of the slot status is not in this tree; the bytes are what settles it, so the whole answer is on the log together with the list of TLVs it carried and the result the modem reported. The result is the one thing that is decoded, and the test caught the reader taking it from the first two bytes of the result TLV instead of the last two, which would have turned a modem that reports an error into one that reports none. The code is at UniXNU commit b4870e72a1405a7986979b6d3c60928c376e88a6 and has not been run on the device, because the phone was not on USB.
- The card is read and the radio is not. On 2026-11-22 the read-only radio probes ran on the device and all three questions were answered: DMS Get Operating Mode \(0x2d\) answered error 0 with the mode 5, PERSIST; NAS Get Serving System \(0x24\) and NAS Get Signal Info \(0x4f\) both answered error 74, INFORMATION\_UNAVAILABLE, the first with the registration state 0, not registered, and neither with the TLV that would carry the signal. Error 74 is the modem saying it has no such information yet, not a refusal; the cause is upstream of it, in the mode. The mode is the whole story: the reference's own bring-up order is UIM then DMS online then NAS registration \(hakios-umi-baseband-档案.md:911\), and this port has never made the DMS online step, so the radio sits in persist, which is registered-for-LTE but not online for the user plane, and there is no network to report. The QMI error enum is libqmi's qmi-errors.h, where 52 is DEVICE\_NOT\_READY, 53 NETWORK\_NOT\_READY, 74 INFORMATION\_UNAVAILABLE and 94 NOT\_SUPPORTED; that also settles the modem's long-running failure reason 94, which is the modem declining to implement SSCTL Get Failure Reason \(0x0022\), and not the port being refused.
- The next gate is TFTP, and it is not a variation on the RMTFS work. EXCLUDED.md separates the two: RMTFS decides whether the modem announces its stack, and TFTP decides whether the modem goes from offline to online. RMTFS is done and the modem publishes forty-eight services; the modem is still not online because nothing serves the carrier configuration it reads over TFTP. The reference says why in one line \(umi\_modem\_mhi.inc:685-687\): the modem reads its carrier configuration \(modem\_pr/mcfg\) over TFTP and stays offline without it. The observed PERSIST mode is what a modem looks like when the carrier configuration is missing, so the two facts agree. This board has no TFTP code at all, so this is written from scratch rather than adapted, and it must stay read-only: the reference acknowledges and discards writes.
- The TFTP server answers a read on the wrong port, so no file ever moved. The read's OACK goes out from the service port \(0x4003\) instead of the transfer port \(0x4010+slot\) that the reference sends it from \(umi\_modem\_mhi.inc:784, the same src for the write and the read\), so the modem sends its ACK and its ERROR back to a port that holds no transfer, where the service-port branch accepts only RRQ and WRQ \(fuxi\_tftp.h:482-537\) and refuses both. The two refusals are visible on the device as 'the tftp was sent 20 bytes it cannot answer' and ''the tftp was sent 4 bytes it cannot answer' \(evidence/2026-11-22-modem-tftp-diagnosis.md:797 and :816\); the 20-byte one is a well-formed RFC 1350 ERROR, code 9, TFTP\_END\_OF\_TRANSFER, and the 4-byte one is a well-formed ACK\(0\) - the 'first word is 0x400' of the question is the little-endian reading of those same bytes. Because the ACK and the ERROR never reached the transfer, the slots the reads took were never released: the only release points are the writer's last short block \(fuxi\_tftp.h:466\) and an ERROR on a transfer port \(fuxi\_tftp.h:475\), and the read path has none. All four slots were therefore busy when the modem asked for its carrier configuration, mcfg\_sw.mbn, and it got ERROR code 2, busy, instead of the file \(evidence/2026-11-22-modem-tftp-diagnosis.md:907\). Not one DATA block was sent in the whole run, so the 89296-byte carrier configuration was never a byte along. The write path is sound: the write's OACK does go out from the transfer port, the modem's data is acknowledged there, and the write-then-read round trip works - the modem read back the byte it had written \(evidence/2026-11-22-modem-tftp-diagnosis.md:883\).

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.
- SIM slot 1 is read repeatably \(card status, ICCID, IMSI\), its registration state and signal metrics are read and refreshed, RF off/on and register/deregister survive 50 cycles each, and airplane mode always takes RF offline.

### Current limits {#network-limits}

- The modem's name service does not answer the port's lookups, so the modem's list of services cannot be asked for over the name service. Only the announcement the modem makes on its own initiative reaches the port. That was two services until the remote file system was served; it is forty-eight now, UIM among them, and they still arrive on the modem's own initiative rather than as an answer to a lookup.
- Serving the locator is necessary but not sufficient: on 2026-11-21 the modem asked the locator for tms/servreg and for tms/pddump\_disabled and was answered both times, and it still published only its two services and did not publish UIM. What was still missing then turned out to be the remote file system, not another service: on 2026-11-22, with the buffer shared with two owners, the modem published forty-eight services and UIM among them, and the difference between the two runs is the assign alone.
- The modem was started on the device on 2026-11-20: its stage reached 9 \(up\), all 31 segments were loaded, and the SMP2P ready bit is set. The data plane came up on 2026-11-20: glink\_up is 1 and the first HELLO went out, and the name service came up too: the modem announced its services on 2026-11-20 and the heartbeat's server count is 2. What is not established is the rest: no QMI request has gone out to a service yet, so the card 1 SIM has not been read and no signal has been collected, and the RF is still off. The runtime path ran once and stopped at the DTB's first PAS call, which the secure world refused with 0xFFCFFFBB; The pas matrix then showed the refusal follows the modem's own blob and not the call: the ADSP's blob is accepted by the same code, and every one of the 21 pas ids the secure world knows refuses the modem's blob with the same code. Why the secure world refuses that firmware is still not known.
- The mss.lvl rail is not in this board's command database copy: the copy carries gfx.lvl, mx.lvl, cx.lvl and gmxc.lvl, so the modem's second proxy domain has no level to vote and the probe reports its absence rather than assuming it.
- The cellular plan is documented in docs/fuxi-baseband-plan.md; nothing of it has been implemented or run on the device.
- The LineageOS fuxi board devicetree overlay, which the audio facts use as the board wiring dictionary, is not on this machine, so the board-level RF and SIM wiring is still unknown.
- The modem's SMP2P items and the GLINK item ids come from the board's own CAF device tree and from Linux, but no modem has yet run on this board, so the item ids are unverified at run time.
- No local Linux tree with the IPA v5.5 sources exists yet, so the regenerated endpoint and register tables cannot be produced.
- Whether the modem requests NV or calibration files from the AP at runtime is answered: it does, and it asked for them by name. The remote file system on QRTR service 14 is that mechanism, the modem asked for /boot/modem\_fs1, /boot/modem\_fs2 and the calibration partitions behind /boot/modem\_fsc and /boot/modem\_fsg, and the port serves them read-only.
- No upstream step is missing from the modem's PAS sequence any more, and that is now measured, not assumed. Every item of upstream's sequence was checked against the upstream source on 2026-11-20 and the port already matches all of them: the region assignment \(upstream sm8550\_mpss\_resource carries region\_assign\_idx 2, region\_assign\_count 1 and region\_assign\_vmid QCOM\_SCM\_VMID\_MSS\_MSA 0xF; the port hands the board's third reserved-memory region, mpss\_dsm\_mem at 0xd4d00000 of 0x3300000 bytes, to the modem before any PAS call, and the secure world accepted it with scm 0/0 on the device; the refusal did not change, so that step is not the reason\), the three steps' argument-type words \(0x82, 0x03 and 0x01, byte for byte\), the metadata taken out of the .mdt file, the order \(the region assignment in the probe, the rails vote, then the blob's INIT\_IMAGE and segment load, then the blob's AUTH\_AND\_RESET, then the modem image the same way; upstream's blob INIT\_IMAGE is in the start phase too, after the rails vote, because upstream's qcom\_pas\_load is the remoteproc load callback and the remoteproc core calls it from rproc\_start\), the fixed image's placement \(no MEM\_SETUP, segments placed from the carveout's physical base\), and the carveout addresses, which match the board's own device tree. The one item left was the SCM's own clocks and bandwidth, qcom\_scm\_clk\_enable and qcom\_scm\_bw\_enable around every PAS call; reading the upstream source on 2026-11-20 showed the clock part is a no-op on this board, because the sm8550 device tree's scm node carries no clocks property, so upstream's devm\_clk\_get\_optional returns NULL and clk\_prepare\_enable\(NULL\) returns 0. The bandwidth part votes the interconnect path that the same node's interconnects property names, and the port's rails vote already happens before the PAS calls. So the port's sequence is upstream's sequence on this board, and the refusal is not a missing step: it follows the modem's own blob, since the ADSP's blob is accepted by the same call shape and every one of the 21 pas ids the secure world knows refuses the modem's blob with the same code 0xFFCFFFBB.
- The IPA raw-IP data path is not implemented for the fuxi; only the QRTR control plane is.
- The four address checks are done and the address width is not the reason for the refusal. \(1\) 0x8d5acf000 is a physical address: the probe takes it from getPhysicalSegment\(0, nullptr, kIOMemoryMapperNone\), which returns the descriptor's physical address, not a virtual and not an IOMMU DMA address. \(2\) The allocating device upstream is the SCM platform device, whose masks default to 32 bits: setup\_pdev\_dma\_masks sets coherent\_dma\_mask to DMA\_BIT\_MASK\(32\) and dma\_mask to a DMA\_BIT\_MASK\(32\) platform\_dma\_mask, and qcom\_scm\_probe sets neither itself. \(3\) The address travels as a 64-bit value \(desc.args\[1\] is u64\), so the SMC encoding does not truncate it; the width constraint upstream is in the allocation, not in the call. \(4\) Upstream allocates the metadata with dma\_alloc\_coherent, the coherent DMA API, not CMA and not reserved-memory: the reserved-memory regions are the firmware's own carveouts and hold the segments, not the metadata. The use\_tzmem branch, which would use the TrustZone memory pool instead, is off on this board because needs\_tzmem is unset and remoteproc\_mpss has no iommus property. The board has no DRAM below 0x80000000 at all \(../uefi-fuxi's MemoryMapLib.c: the lowest AddMem DRAM row is 0x811d0000 of 0x30000 bytes, and everything else below 4 GiB is reserved\), so upstream's 32-bit coherent mask cannot be satisfied by an ordinary allocation here; that is what the mainline fuxi port hit, its modem\_dtb PAS init returning -12, fixed by CONFIG\_ZONE\_DMA and CONFIG\_ZONE\_DMA32 \(docs/交接-新会话-20261030-2110.md in the mainline port\). But the width does not explain the refusal: in the PAS matrix the ADSP's metadata at 0x8d0b1f000 was accepted with 0/0 while the modem's at the neighbouring 0x8d0b1e000 was refused, and both are above 4 GiB, so a secure world limited to 32-bit addresses would have refused both. The port's mask \(0xfffffffffffff000\) is unconstrained where upstream's is 32-bit; that is a real difference but not the cause, so the allocation is not changed this round. If it ever is, the correct mechanism is XNU's mask argument \(the NativeAdrenoMemory.cpp idiom, constraining the mask below 4 GiB and letting the allocator choose\), not a hardcoded low address over the existing allocation, and it needs its own low DRAM window because the port's 64 KiB one at 0xd0000000 is reserved for the audio path.
- The metadata buffer is cacheable, while upstream allocates it with dma\_alloc\_coherent, which is non-cacheable \(Linux drivers/firmware/qcom/qcom\_scm.c, qcom\_scm\_pas\_init\_image: the metadata must be physically contiguous, 4K aligned and non-cachable to avoid XPU violations\). The port allocates it with IOBufferMemoryDescriptor::inTaskWithPhysicalMask and cleans it to the point of coherency \(dc civac\) before the SCM call, so the bytes the secure world reads are current, but the mapping is cacheable rather than uncached. The uncached option is not reachable from the IOBufferMemoryDescriptor constructor, so closing this needs an API this round did not look for. The ADSP blob is accepted by the same allocation, so this is not the reason the modem blob is refused, but it is upstream's rule.
- The radio's power state is not the port's to change yet. The modem is in PERSIST and the port has no authority over it: the reference reaches online through the carrier configuration it reads over TFTP, and the port has no TFTP, so the state it can reach is the one it can serve. Asking the modem to change its operating mode is a different thing from serving it the file it is missing, and the reference does not treat it as a substitute. The RF is still the modem's \(blocker B6 is open\), and this round asked three read-only questions and changed nothing.

### Next action {#network-next_action}

- Find what makes the modem's name service answer, and get the port's source node id to be the one the modem's name service bound to. The one thing that is not yet settled by the evidence is which node the modem's name service is on: the port asks on both 0 and 7907 and neither answers.
- The locator is served and the modem asks it: DONE on 2026-11-21. QRTR service 64 is published on the local port 0x4001 and answers 0x0021 GET\_DOMAIN\_LIST out of the table read off the device; see evidence/2026-11-21-modem-servreg-locator.md. The next question is the one the run raised: the modem asked for a name that is not in modemr.jsn, tms/pddump\_disabled, so the next .jsn to read is the one that holds it, and not the other five. That name decides which file it is.
- S6: bring up the read-only QMI control plane. The name service is up and the modem announced service 66 \(0x42\) on node 0 port 1; the next step is to identify that service from the port's own records, bind a local port, and send a read-only request. The trace hook prints only the first two packets, so the second announced service has not been dumped and its bytes are not known.
- S4: start the MPSS over PAS and keep RF off. The PAS ids are confirmed; what remains is the device run.
- Put the modem firmware on the device: DONE. The firmware partition's /image directory holds modem.mdt and modem\_dtb.mdt and the split segments modem.b00 to modem.b31; see the device evidence of 2026-11-19. Which of the two slots carries it was measured on the device with the fuxi-modem=12 survey, not assumed.
- Wire the adapter into the boot path: the modem's PAS boot, the IPCC doorbell for the GLINK edge, and the owner thread that calls fuxi\_modem\_poll. This is done in the probe and the patch; it has not run on the device.
- The remote file system is served and the modem reads its files: DONE on 2026-11-22. QRTR service 14 is published on the local port 0x4002 and answers OPEN, CLOSE, RW\_IOVEC, ALLOC\_BUFF and GET\_DEV\_ERROR; the modem asked for /boot/modem\_fs1 and /boot/modem\_fs2 and read and wrote 5120 sectors through the buffer. The assign of that buffer is the thing to remember: two owners, not three, because this board has no navigation processor; see evidence/2026-11-22-modem-rmtfs.md.
- The modem publishes forty-eight services now, UIM \(0x0b\) among them, and UIM is the one that can read a SIM card. The read-only request is written and built: the bridge asks the modem for the state of the card slots, the UIM message 0x0047 Get Slot Status, with no TLVs, and prints the whole answer. It has not run on the device, because the phone was not on USB when the image was built, so the next thing is to flash boot and read the answer. The other question is unchanged: what the modem's failure reason 94 means, which it has been reporting since the start.
- S7 read SIM slot 1 and collect its signal metrics, RF still controlled. This is now reachable: the modem's stack is up far enough to publish UIM, which it did not do before the remote file system was served. The card status, ICCID and IMSI come out of UIM, and the registration state and the signal metrics out of the NAS service, which is one of the forty-eight.
- The radio is answered and it is not online: DONE on 2026-11-22. The three read-only probes ran on the device and the modem answered all three. DMS says the operating mode is 5, PERSIST; NAS says error 74, INFORMATION\_UNAVAILABLE, with the registration state 0 and no signal TLV. The card answer is unchanged: slot one present and active. The next gate is TFTP, the second of the two gates EXCLUDED.md separates: the modem reads its carrier configuration \(modem\_pr/mcfg\) over QRTR service 4096 and stays offline without it, which is exactly the PERSIST mode observed. This board has no TFTP code at all, so it is written from scratch and stays read-only. The criterion for the round after that is that the signal TLV 0x14 appears in the Get Signal Info answer, not that the error becomes zero.

### Evidence {#network-evidence}

- `host`: [The QRTR model test passes: the header layout, the single-buffer framing with four-byte padding, the HELLO gating of DATA packets, the server table with a hole after DEL\_SERVER, and the malformed-packet counter. It found one real bug, the server lookup that stopped at the first \`servers\` entries and missed a removed server.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/FuxiModemProbe.cpp)
  Command: <code>python3 scripts/check.py (in the UniXNU checkout, drivers/QcomBaseband)</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [The kernel links with the baseband archive force-loaded: the prelinked kernel.macho carries \_fuxi\_modem\_start, \_fuxi\_modem\_poll, \_fuxi\_modem\_report, the \_qrtr\_\* entry points and the AppleBaseband classes. The IPA data path symbols resolved once coachz\_modem\_data\_send and coachz\_modem\_data\_receiver were defined for the fuxi.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/board.toml)
  Command: <code>./unixnu defconfig fuxi_defconfig; ./unixnu build kernel</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `device`: [The kernel with libQcomBaseband.a force-loaded boots to launchd: launchd reports 'Early boot complete', no panic, the graphics driver runs its period loop. The baseband bridge itself stays silent, as it must: it publishes nothing until /chosen/coachz-baseband is set.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-18-baseband-first-boot.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-baseband.img (kernel.macho sha256 fc04506a22c539daee40c0006d794223454e16c77cb9e6698453781de074bdd0) followed by reboot</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [The integration test drives the real fuxi\_modem.c against a fake SMEM region and a fake modem peer: the fake modem opens the IPCRTR channel, grants an intent and sends its own QRTR HELLO. The test checks that the AP's HELLO reaches it as a QRTR\_TYPE\_HELLO to the broadcast node and the control port with the local node id and an empty body, that the link comes up, that the reply HELLO to the modem's node id is sent, and that the remote node is learned. It fails against the old one-shot HELLO and against the old one-shot reply, and passes against the current code.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/FuxiModemPas.h)
  Command: <code>python3 scripts/check.py (in the UniXNU checkout, drivers/QcomBaseband)</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [The PAS order check passes: the blob before the modem image, INIT\_IMAGE then MEM\_SETUP then AUTH\_AND\_RESET, MEM\_SETUP only for a relocatable image, the PAS ids 4 and 0x26, and success being x0 == 0 and x1 == 0 with nothing else. It fails if the step order is swapped or the success test is loosened.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/tests/fuxi_modem_pas_host.c)
  Command: <code>python3 scripts/check-fuxi-modem-pas-host.py</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [The kernel links with the modem probe wired into bsd\_init: the prelinked kernel.macho carries \_native\_fuxi\_modem\_probe, \_fuxi\_modem\_start, \_fuxi\_modem\_poll, \_fuxi\_modem\_report and \_qrtr\_flush\_hello\_reply..](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/patches/xnu/fuxi-modem-probe.patch)
  Command: <code>./unixnu build kernel</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [The baseband binding has a checker of its own. It confirms that all 45 values bind, every evidence key resolves in the manifest, no confirmed value rests on a design decision, and the board's own device tree still declares the SMP2P pair, the IPCRTR channel, the mss.lvl rail, the remote pid and the modem's interrupt order. Writing it found and fixed three real defects: a dangling evidence key, an entry with no evidence, and a manifest statement that mislabelled the modem's fatal interrupt as 0x77 0x02 when the tree says 0x77 0x00. Each was proved to fail the check when put back.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/scripts/check-fuxi-baseband-facts.py)
  Command: <code>python3 scripts/check-fuxi-baseband-facts.py</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [The RPMh corner rule is pinned by a host test with 14 checks: the highest corner is the last index of the level list \(9 for cx.lvl, 6 for mss.lvl\), the enable corner is the first non-zero level past Retention \(1 for both\), the enable corner never exceeds the highest one, a rail without Retention enables at index 0, a Retention-only rail falls back to index 0, a rail without levels has no corner, and the port's own level-index lookup for a request above every level returns the highest corner. It fails if the highest corner or the Retention skip is broken.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/tests/fuxi_rpmh_corner_host.c)
  Command: <code>python3 scripts/check-fuxi-rpmh-corner-host.py</code>. Revision: `106daf61ffc0c083e729d0ee90713b6e5d864bf4`.
- `host`: [The RSC layout choice is pinned by a host test with 20 checks: a readable id register is believed whatever it says, a zero one becomes the major version 3 this board has, the two layouts really differ, and the board's layout is the version 3\_0 one with its offsets spelled out \(stride 24, wait 0x20, control 0x24, status 0x28, enable 0x2c, msgid 0x34, addr 0x38, data 0x3c\). It was proved to fail: with the fallback removed it reports 13 failures.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/tests/fuxi_rsc_layout_host.c)
  Command: <code>python3 scripts/check-fuxi-rsc-layout-host.py</code>. Revision: `0b46452665cea31f11b882d1d2a07c8a20b17f00`.
- `host`: [The PAS check now also pins the split between the header's steps and the reset step: the header asks for INIT\_IMAGE and, only for a relocatable image, MEM\_SETUP, and never the reset; the reset is a step of its own and the last one of the full sequence. This is what stops the defect the device path had, where the processor was reset before its segments were in the carveout.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/tests/fuxi_modem_pas_host.c)
  Command: <code>python3 scripts/check-fuxi-modem-pas-host.py</code>. Revision: `0b46452665cea31f11b882d1d2a07c8a20b17f00`.
- `device`: [The RSC layout fix works on the device: the bring-up reached stage 3 \(rails-voted\), which is the first stage that needs the vote to complete, and the vote went out on the forced major-3 layout and finished. The ADSP's runtime really is out of the way: the modem's stepIpcc attached the IPCC line 261 and the RSC line 37 without an exclusive-access failure, which the ADSP's bring-up would otherwise have taken first. The modem was not started: the secure world refused the modem device tree blob's metadata with scm 4291821499/0 \(0xFFCFFFBB\) on the first PAS call, INIT\_IMAGE. No RF was touched, no segment was written, and the SMP2P ready and fatal bits are both clear.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-19-modem-runtime-first-boot.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-modem4.img (kernel.macho sha256 d924b64d0c6e66d61811a98e8bca5622045fd5b559990ca1fc5bbb0a9957e31b, boot image sha256 149aa9bbfd8a182c8a740e836e2c474c7b2882e1a48572f6d472d0d07b25784e, kernel args fuxi-adsp=1 fuxi-modem=4) followed by reboot; the modem's state read over the USB control channel</code>. Revision: `0b46452665cea31f11b882d1d2a07c8a20b17f00`.
- `device`: [The modem firmware is on the board and found. The partition's FAT volume mounts read-only and its /image directory holds 448 entries, among them modem.mdt \(6364 bytes\) and modem\_dtb.mdt \(4044 bytes\) and the split segments modem.b00 to modem.b31 with b14 and b30 absent \(29 segments in all\). The same partition carries the other remote processors' firmware \(adsp.mdt, cdsp.mdt, cpusys\_vm.mdt, ipa\_fws.mdt\), so it is a shared image partition and not the modem's alone. /image/modem\_pr holds the directories mcfg and so. The probe started no modem and touched no register. The slot this listing read was not stated by the run: the reader takes the first of modem\_b and modem\_a that carries a FAT volume, so the record's earlier naming of modem\_a was an assumption, not an observation.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-19-modem-firmware-inventory.log)
  Command: <code>fastboot flash boot of the fuxi-modem=1 image followed by reboot; the kernel's read-only inventory listed the partition over the USB control channel</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `device`: [The refusal is in the modem's blob, not in the call. The same INIT\_IMAGE call was made four ways: the ADSP's device tree blob against the ADSP's pas id 36 was accepted 0/0, while the modem's blob against pas 38 and pas 36 and the ADSP's blob against pas 38 were all refused with 0xFFCFFFBB. The instrument was checked before its answers were used: the support query answers 0/0 for the ids it knows and 0xFFCFFFC0 for ids it does not, and INIT\_IMAGE answers 0xFFCFFFE5 for an unknown id. The secure world accepts 21 pas ids and every one of them refuses the modem's blob with the same code. The blob's segment written into its own hole first and the metadata in the packed form were both tried and both still refused. Nothing was reset and no processor was released.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-19-modem-pas-matrix.md)
  Command: <code>fastboot flash boot of the fuxi-modem=5 image followed by reboot; the pas matrix ran over the USB control channel</code>. Revision: `ce1437fc854a7ab6ea3221937af1d2db252d0be7`.
- `device`: [The ADSP ran on its own, with the modem off, because the two contend for the same IPCC and RSC interrupt lines. Its audio graph opened, prepared, started and streamed \(500 periods sent, 496 done, status 0\), so the ADSP PAS boot completed and the ADSP own metadata, now built out of the .mdt file by the same changed code path, was accepted by the secure world. This is the regression check for the ADSP side of the change; the modem was not running in this boot.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-19-modem-mdt-metadata.md)
  Command: <code>fastboot flash boot of the fuxi-adsp=2 fuxi-modem=0 image followed by reboot; the ADSP bring-up was read over the USB control channel</code>. Revision: `7b54c26c63b96109ee3287b262d26231dea67e74`.
- `device`: [The packed and the split forms differ in 0 of 4044 bytes, for both the modem\_dtb and the adsp\_dtb. So on this board the metadata taken out of the mdt file and the metadata taken out of the joined blob are the same bytes: the change to the mdt source is the right shape against upstream and a byte-wise no-op here, and it is not why the modem blob is refused. The comparison counts the differing bytes and can fail; the earlier claim that the two forms are the same was written with two identical branches and proved nothing, so it was withdrawn. The packed metadata against the pas id 38 gave scm 4291821499/0 and against the pas id 36 gave scm 0/0, the same as the split form.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-19-modem-mdt-metadata.md)
  Command: <code>fastboot flash boot of the fuxi-modem=11 image followed by reboot; the packed form was compared with the split form byte for byte over the USB control channel</code>. Revision: `7b54c26c63b96109ee3287b262d26231dea67e74`.
- `device`: [Both slots read their own mdt file: 4044 bytes each, next to a 7992 byte joined blob. The two slots mdt files differ in 95 bytes, the first at 585; the same 95 differences appear in the joined blobs at 4533. The same difference seen in two file layouts is the byte-level proof that the two slots hold two different builds, now on the file the metadata is taken from.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-19-modem-mdt-metadata.md)
  Command: <code>fastboot flash boot of the fuxi-modem=12 image followed by reboot; the slot survey was read over the USB control channel</code>. Revision: `7b54c26c63b96109ee3287b262d26231dea67e74`.
- `device`: [Each slot blob was handed to the secure world with its metadata built out of that slot own mdt file. Both gave scm 4291821499/0 \(refused\), the same code as before. The changed slot path works; the refusal is unchanged.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-19-modem-mdt-metadata.md)
  Command: <code>fastboot flash boot of the fuxi-modem=13 image followed by reboot; the slot pas was read over the USB control channel</code>. Revision: `7b54c26c63b96109ee3287b262d26231dea67e74`.
- `device`: [The metadata source is now the mdt file and the refusal is unchanged. The log says the metadata is 4044 bytes at 8d3a3b000, hash 2, fixed, from the mdt file, and the secure world still answers 0xFFCFFFBB \(4291821499\). The two pas ids are both known to the secure world: the support query answers 0/0 for 38 and for 4. The address the metadata landed at, 0x8d3a3b000, is 35.3 GiB and is ordinary RAM on this board \(the UEFI map has DRAM 0x8c0000000 of 0x140000000, covering 0x8C0000000..0xA00000000\); what is true is that the board has no DRAM below 4 GiB to fall back to. Nothing was reset, no segment was written, no RF was touched and no partition other than boot was written.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-19-modem-mdt-metadata.md)
  Command: <code>fastboot flash boot of the fuxi-modem=4 image followed by reboot; the runtime bring-up was read over the USB control channel</code>. Revision: `7b54c26c63b96109ee3287b262d26231dea67e74`.
- `host`: [The metadata source is pinned by a host test with 108 checks. It builds the modem\_dtb shape the device reported \(an ELF32 with three program headers, the .mdt file 4044 bytes with the hash segment packed behind the 148 byte header part, the joined blob 7992 bytes with the hash segment at 4096\) and checks that the metadata built from the .mdt file is the .mdt file byte for byte, that an .mdt whose size does not match the header part plus the hash is refused, and that without an .mdt the joined blob is still used unchanged. The test runs the two cases that a single fixture cannot separate: one in which the .mdt and the joined blob hold the same hash bytes \(the two metadata forms then agree, so the change is a no-op byte-wise on such a board\) and one in which they hold different hash bytes \(the .mdt's hash must win, and the joined form must take its hash out of the .b02 piece, so a read from the wrong file cannot pass\).](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/tests/qcom_mdt_host.c)
  Command: <code>python3 scripts/check-qcom-mdt-host.py</code>. Revision: `0b46452665cea31f11b882d1d2a07c8a20b17f00`.
- `device`: [The slot question is closed. The two slots are two distinct partitions on LUN 4 \(modem\_a at block 5126, modem\_b at block 283283, 114688 blocks each\) and both carry the modem's firmware, each /image directory holding 443 entries with modem.mdt at 6364 bytes and modem\_dtb.mdt at 4044 bytes. The two slots are different builds: their modem\_dtb blobs are the same 7992 bytes long and differ in 95 bytes, the first at offset 4533, inside the hash segment. Each slot's own blob was then offered to the secure world with the modem's pas id 38, and both were refused with 0xFFCFFFBB. So neither build is accepted and the refusal belongs to something the two builds share. Nothing was reset, no processor was released, no RF was touched, and no partition other than boot was written.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-19-modem-slot-survey.md)
  Command: <code>fastboot flash boot of the fuxi-modem=12 image followed by reboot; the slot survey and then the fuxi-modem=13 image, each slot's own blob offered to the secure world, read over the USB control channel</code>. Revision: `ce1437fc854a7ab6ea3221937af1d2db252d0be7`.
- `host`: [The region's shape is pinned by a host test that reads the real header, so it changes with it. The check confirms the memory-protection service 0x0c and its assign command 0x16 \(and that the call does not go to the PAS service 0x02\), the argument-type word 0x1117 with seven arguments read-only and plain in the upstream order, the block's three offsets 0, 64 and 128 and its 192-byte size, the block's bytes \(the source owner VMID 3, the region's address 0xd4d00000 and size 0x3300000, the new owner VMID 0xf with permission 0x6, and a zero context and context size\), the board's values, and the external block's seven little-endian values \(the source list's size 4, the new owners' address, their records' size 24, and four zeros\). It fails if the service, the command, the argument word, an offset or a byte is wrong.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/tests/fuxi_modem_assign_host.c)
  Command: <code>python3 scripts/check-fuxi-modem-assign-host.py</code>. Revision: `12172412615ba0cb6490c0891f4f8d111d4e8595`.
- `host`: [The kernel links with the region's assignment in it and with the metadata's whole-page allocation.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/FuxiModemAssign.h)
  Command: <code>./unixnu build kernel</code>. Revision: `12172412615ba0cb6490c0891f4f8d111d4e8595`.
- `device`: [The modem came up. The always-on processor's window was at 0xc300000 \(the port had 0xc30000, one hex digit missing\), so the QMP descriptor now reads out as upstream expects \(QMP\_MAGIC, QMP\_VERSION, mailbox size 728 and offset 296\), the handshake opens, the load state message is answered, the blob's and the modem image's AUTH\_AND\_RESET are both accepted, all 31 segments are loaded, and the probe's stage reaches 9 \(up\) with smp2p\_ready=4. glink\_up is still 0, so the data plane is not up and no SIM was read.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-20-modem-up.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-probe.img (kernel.macho sha256 b7b2586e68591370872e5e56ac2d1c8e945d85d5b249e6c163eaa55874f489c2, boot image sha256 f38a7000faee199b58d505cbe479661d1eb8488938ec93aac1a578601c23d175) followed by reboot; the modem's bring-up was read from the device log and the diagnostic pages over the USB control channel</code>. Revision: `cb01134d7b793c9a889859a513f987413bc8b92b`.
- `device`: [The bring-up stopped with the last line being FUXI\_MODEM: the mailbox descriptor before the handshake, and the kernel panicked; the bootloader marked the slot unbootable and the device landed in fastboot. The stop was the read of the QMP descriptor, which is how the wrong address of the always-on processor's window was found.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-20-modem-up.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-instr.img (kernel.macho sha256 a28154450bee0dfa0312fc2a4a3effa4fe91fe09c634ddb1cdaf1f28f2faaace) followed by reboot; the step markers named the stop</code>. Revision: `cb01134d7b793c9a889859a513f987413bc8b92b`.
- `device`: [The metadata's address was the reason for the 0xFFCFFFBB refusal. With the metadata in a fixed window below 4 GiB \(0x81480000\) the blob's INIT\_IMAGE and AUTH\_AND\_RESET and the modem image's INIT\_IMAGE and MEM\_SETUP are all accepted and all 31 segments are copied, and the bring-up stops at the modem image's AUTH\_AND\_RESET.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-20-modem-low-metadata.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-lowmeta.img (kernel.macho sha256 61f320a1eba3032c7ae0ef57ed52bda6861fb40a62cf6215bf6e1bf6daca319b) followed by reboot; the modem's diagnostic pages were read over the USB control channel</code>. Revision: `cb01134d7b793c9a889859a513f987413bc8b92b`.
- `host`: [PASS fuxi\_modem\_low\_meta\_test: the window is below 4 GiB and page aligned, the two slots are inside it and do not overlap, the blob's 4044 bytes fit in one page and the image's 6364 in two, and the window overlaps none of the ten regions it must not touch.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/tests/fuxi_modem_low_meta_host.c)
  Command: <code>python3 scripts/check-fuxi-modem-low-meta-host.py</code>. Revision: `cb01134d7b793c9a889859a513f987413bc8b92b`.
- `device`: [The memory ownership assignment is accepted by the secure world, and the refusal does not change. The DSM region \(0xd4d00000 of 0x3300000 bytes\) was handed from the hypervisor's own owner \(VMID 3\) to the modem's MSA \(VMID 0xf\) with read and write, exactly as upstream's sm8550\_mpss\_resource asks, and the call answered scm 0/0. The modem's device tree blob's INIT\_IMAGE is still refused with the same code as before, 0xFFCFFFBB, with the metadata taken out of the .mdt file. So the region assignment is not the reason for the refusal. This round also found one real defect: the metadata's uncacheable mapping \(kIOMapInhibitCache, which becomes MAP\_MEM\_IO\) hangs the modem's thread inside the allocation, before its first print, so the mapping is no longer forced to be uncacheable while the whole-page, page-aligned, zeroed and cleaned allocation is kept.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-20-modem-region-assign.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-assign2.img (kernel.macho sha256 673e255df76cabbd902ab9432aed630866e2e7f6444f4b1359045ad3be27f176) followed by reboot; the modem's bring-up log read over the USB control channel</code>. Revision: `12172412615ba0cb6490c0891f4f8d111d4e8595`.
- `host`: [The three steps' argument-type words are now pinned by number, not only by construction, and the pinning caught a mistake in this repository's own notes: the notes said upstream's INIT\_IMAGE sends 0x92, but upstream's QCOM\_SCM\_ARGS\(2, QCOM\_SCM\_VAL, QCOM\_SCM\_RW\) is 2 \| VAL&lt;&lt;4 \| RW&lt;&lt;6 = 0x82, and the port's encoder already produced 0x82, so the code was right and the note was wrong. The note is corrected. The host check now asserts 0x82, 0x03 and 0x01, so a change to the encoder or to the type words cannot pass unnoticed. The check passes.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/tests/fuxi_modem_pas_host.c)
  Command: <code>python3 scripts/check-fuxi-modem-pas-host.py</code>. Revision: `14fa158df91a881da4e3a8275e57824b89dbf650`.
- `device`: [The link is up. The GLINK items are there \(the descriptor 32 bytes, the two FIFOs 16 KiB each\), the adapter took the link, the modem opened the IPCRTR channel, the first HELLO went out, and glink\_up is 1 on the diagnostic page with the bring-up at stage 9. The modem's own HELLO came back and the answer to it went out. The card 1 SIM was not read: the modem announced no service \(servers 0\) and the RF is still off.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-20-modem-link-up.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-link2.img (kernel.macho sha256 ea2bf0e75b4d340a78717f87665b2f27ed2e8cc0b924228d88dfe5ddd9cca0de) followed by reboot; the modem's bring-up log and the diagnostic pages read over the USB control channel</code>. Revision: `4b9aae3b3ad8957223b9a8758801fa144980df7d`.
- `device`: [The name service answers us. The modem sent a NEW\_SERVER \(type 4\): service 66 \(0x42\), instance 0xb401, node 0, port 1, and the heartbeat's server count went from 0 to 2 \(qrtr rx 3 against 1 before, glink rx data 3 against 1 before\). The diagnostic pages still say glink\_up 1, stage 9, last\_error 0, smp2p\_ready 1. The card 1 SIM was not read: no QMI request has gone out yet, and the RF is still off.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-20-modem-name-service.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-hello.img (kernel.macho sha256 14f44986a4b95a4bcb85023aac3ecbe65540fd3125f4321970d80f14989723a1) followed by reboot; the modem's bring-up log read over the USB control channel</code>. Revision: `d177730a1b7bb9f9a16354d81061bee04fc0892c`.
- `device`: [The modem publishes exactly two services and answers no lookup at all. In 3110 seconds of runtime the modem sent four packets: a HELLO, a NEW\_SERVER for SERVREG\_NOTIF \(0x42, instance 0xb401, node 0, port 1\), a NEW\_SERVER for SSCTL \(0x2b, instance 0x1202, node 0, port 4\), and the answer to the failure-reason request. The two NEW\_SERVERs arrived after all fourteen of the port's named lookups had already gone out, so they are the modem's own announcement \(upstream's announce\_servers, in answer to a HELLO\) and not an answer to anything. The wildcard lookup was re-asked every two seconds on both of the nodes the peer named, for 3110 seconds, and was never answered: the count of lookups answered stayed at 2, which are the two announced services, and the empty NEW\_SERVER that ends a listing never came. The locator, service 0x40, was asked for in the exact form upstream's protection-domain mapper uses \(version 1, instance 1\) and got no answer either. The modem's own SMP2P holds two entries and no more: smp2p \(value 0x0\) and slave-kernel \(value 0x6, the ready bit and the handover bit\). UIM \(0x0b\), NAS \(0x03\), WDS \(0x01\) and DMS \(0x02\) are not published, so the card 1 SIM was not read.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-21-modem-service-lookup.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-loc2.img (kernel.macho sha256 9d4620ebfab2017c9545f92595fb9b28e33bb5210a550bbd6ae1c956d94a6c01) followed by reboot; the modem's log read over the USB control channel</code>. Revision: `e847885a9da9f730066fe3417acc0f1ffa36af7f`.
- `host`: [The QRTR model test passes. A service the modem published counts as an answer, not only the empty NEW\_SERVER that ends a listing: the counter moved only for the empty one before, so it stayed at zero on a modem that answers with services. The test now expects two answers for a listing of one service plus the terminator. The host model gains the clock the adapter needs \(scripts/xnu-stubs/kern/clock.h\), so the adapter's millisecond count is built and run on the host.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-21-modem-service-lookup.md)
  Command: <code>python3 drivers/QcomBaseband/scripts/check.py (in the UniXNU checkout)</code>. Revision: `c190777715eeadc989d127634128c6838ce7cba6`.
- `device`: [The safe request keeps the modem up. The earlier sweep asked the SSCTL service for each of its message ids one id a second, and two of those ids \(0x0020 restart, 0x0021 shutdown\) stop the modem, which is why the modem went quiet. The request that is sent now is 0x0022, the failure reason, which takes no TLVs and only reads: the modem stayed alive for the whole run, answered with error 94 \(QMI\_SERVICE\_ERR\_NOT\_SUPPORTED, the modem has not failed, which is the answer the request was built to get\), carried one TLV of type 0x02, and the QRTR flow stayed at one packet pending instead of freezing at ten.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-21-modem-service-lookup.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-loc2.img followed by reboot; the modem's log read over the USB control channel</code>. Revision: `c7f6c2bcbe8f6a975398d8efb4e7a4876194da79`.
- `device`: [The dump succeeded: image/modemr.jsn is 710 bytes and every byte of it was recovered from the capture, the hex column and the ASCII column agreeing. The table names one domain, msm/modem/root\_pd with qmi\_instance\_id 180, and two services in it, tms/servreg and gps/gps\_service, both with service\_data\_valid 0. The mode is read only: the capture holds no FUXI\_MODEM: step: line, so no rail was voted, no window mapped and no register written. Kernel sha256 7251ddb0fb7a35f093775a0083136a8632643b1e181c72c32fef06a1c453eba6, boot image sha256 768386b4f178c7f42e27d4f3da1a47e21792b16abd350ca02a59b199e5a17bbc, run-20261121-155640.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-21-modem-registry-table.md)
  Command: <code>fastboot -s b4c62a1e flash boot /tmp/fuxi-jsn-dump.img followed by reboot; the fuxi-modem=14 probe read the file over the USB control channel</code>. Revision: `eefc5ba4902ac8fa4e119156d44fe153f1706323`.
- `device`: [The modem asked the locator. The NEW\_SERVER went out to node 0's control port as a type 4 with the body &\#123;4, 0x40, 0x0101, 1, 0x4001&\#125;, and the modem then sent a DATA packet to port 0x4001 carrying QMI 0x0021 GET\_DOMAIN\_LIST with the wanted name in TLV 1 as a plain string. The answer was a QMI response with the result in TLV 0x02, the domain count in TLV 0x10, the table's revision 1 in TLV 0x11 and the list in TLV 0x12: one domain, msm/modem/root\_pd, instance 180, the name without a trailing NUL. The modem asked a second name, tms/pddump\_disabled, which is not in the table, and was answered with success and no domain and no list. The modem still publishes only its two services and UIM is still not published. Kernel sha256 7f42ee98799e35fcce947bd0e841e5a5614da97153f678ac0d6ca105708e129d, boot image sha256 da980cc4cdd73ac5a2fa8e7c96180c593b550d6e9fe2deca8f822f8552a19844, run-20261121-205840, 685 s.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-21-modem-servreg-locator.md)
  Command: <code>fastboot -s b4c62a1e flash boot /tmp/fuxi-servreg-locator.img followed by reboot; the fuxi-modem=14 probe announced the locator and served it, and the modem's log was read over the USB control channel</code>. Revision: `9bde260f8666dfa2c98b8e602216155caee17db2`.
- `host`: [The locator's model passes: the wanted name comes out of TLV 1 as a plain string, the answer's TLV 0x11 carries the constant 1 and not the table's own version 1.1.1, the domain record is a length byte, the name without a trailing NUL, the instance as four little-endian bytes, the validity byte and the service data as four more little-endian bytes, and a message id the locator does not know is answered with a failure and error 57 and with nothing else, never with a success.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-21-modem-servreg-locator.md)
  Command: <code>python3 drivers/QcomBaseband/scripts/check.py (in the UniXNU checkout)</code>. Revision: `c2ae87b992f7ad23c66383f5deab5532ea50088f`.
- `device`: [The criterion held: the modem asked OPEN with /boot/modem\_fs1 in TLV 1 as the value itself, and then /boot/modem\_fs2. The first run refused the assign of the buffer, so the modem never sent a RW\_IOVEC and published only two services with no UIM. The second run swept four assign shapes and the secure world accepted the two-owner shape at once while refusing the three-owner shape, so the third owner was the navigation processor, which this board's device tree does not have. The third run used that shape and the modem read 5120 sectors and wrote 5120 back through the buffer and published forty-eight services, UIM \(0x0b\) among them. The buffer is 0x9c900000 of 0x280000 bytes, write-combine, and the modem's own ALLOC\_BUFF asked for exactly 0x00280000 bytes. Kernel sha256 30c630a413545c30344f3b1eb40c018e991eb6da66d7eb61ed947d5b5f0cfbc5, boot image sha256 873d3f0cb2f80994b1e4b71a81091ae5318d11e56bfd69844c812847a5514bed, run-20261122-044925 and run-20261122-045750.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-22-modem-rmtfs.md)
  Command: <code>fastboot -s b4c62a1e flash boot /tmp/fuxi-marker.img followed by reboot, three times over the round; the fuxi-modem=15 probe served the remote file system on QRTR service 14 over the link the modem came up on, and the modem's requests were read from the USB capture</code>. Revision: `2ad8fe8ec7f4958839dbe90a7551198b0218fc8a`.
- `host`: [The remote file system's model passes: OPEN's path comes out of TLV 1 as the value itself with no length in front of it, the answer's result TLV comes first and the file's number follows at byte 14, ALLOC\_BUFF hands the address back as a 64-bit little-endian value in TLV 0x10, and a request for more than the buffer holds is refused. RW\_IOVEC's entries come out of TLV 3 with the count byte in front of them, and an address outside the buffer or a sector past the end of the file is refused with the malformed-message error, so a success is never answered to a request that was not understood.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-22-modem-rmtfs.md)
  Command: <code>python3 drivers/QcomBaseband/scripts/check.py (in the UniXNU checkout)</code>. Revision: `6d506519e61d09ed0a32448d95175197b29abb1c`.
- `host`: [The flow table's model passes: a destination the modem may pick gets its own flow, and the table holds thirty-two of them; when it is full, a destination whose credit is all back has its slot taken over and the next answer still goes out; and a table that is full of destinations which still owe credit is not taken over, because taking a slot over would forget a credit that is owed, so the packet is refused instead. The model also covers the case that made the defect: the peer that never sends a RESUME\_TX leaves every slot owing credit, and the table then refuses the answer, which is what happened on the device on 2026-11-22.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-22-modem-rmtfs.md)
  Command: <code>python3 drivers/QcomBaseband/scripts/check.py (in the UniXNU checkout)</code>. Revision: `0826e1074950137514faf27250deb5710b47214c`.
- `host`: [The card-status probe's model passes and the kernel builds with it. The request is a QMI request SDU with no TLVs and the message id 0x0047, Get Slot Status, the same one the eSIM control sends when it does not know the slots; the reader takes the result code from the last two bytes of the result TLV, which the test caught it not doing at first: it read the first two, so a modem that reported an error would have reported none. The reader refuses an answer whose TLV area runs past the end of the buffer, and a TLV whose length runs past the end of the answer ends the walk rather than failing the whole answer. The probe has not been run on the device: the phone was not on USB when the image was built.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-22-modem-rmtfs.md)
  Command: <code>python3 drivers/QcomBaseband/scripts/check.py (in the UniXNU checkout) and ./unixnu build kernel (in the UniXNU checkout)</code>. Revision: `b4870e72a1405a7986979b6d3c60928c376e88a6`.
- `device`: [The radio probes ran on the device and all three were answered. DMS Get Operating Mode answered error 0 with the mode 5, PERSIST. NAS Get Serving System answered error 74, INFORMATION\_UNAVAILABLE, with the registration state 0, not registered, and no PLMN. NAS Get Signal Info answered error 74 with only the result TLV and no signal TLV, so there is no RSSI, RSRQ, RSRP or SNR. The card answer is byte-identical to the previous run: UIM Get Slot Status error 0, slot one present and active, slot two absent, the ATR of twenty-two bytes with a valid ISO 7816-3 checksum. The remote file system still answered all seven of seven requests. The QRTR flow used twelve destinations this run, against the eight-slot table that dropped an answer before, and the table is now thirty-two.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-22-modem-radio-probe.md)
  Command: <code>fastboot flash boot of /tmp/fuxi-marker.img (kernel.macho sha256 20aa9e86a5484095c40276378be74cb7babdbdd150a2eb3a55304f9f7d109dd6) followed by reboot, then the run captured at /private/tmp/fuxi-usb/run-20261122-090006/xnu-usb.log</code>. Revision: `ce1669770a9ef3fcafe0fb29933a961ed5fcb40e`.
- `device`: [The modem asked for fourteen files and every request arrived, and not one byte of any file went back. The locator answered four times \(tms/servreg twice, tms/pddump\_disabled and avs/audio once each\), and each answer echoed the transaction and the message id and carried the domain count in TLV 0x10 and the list in TLV 0x12, with the answer going back to the node the request came from. The TFTP server opened the files it was asked for - modem\_pr/so/834\_0\_0.mbn at 473528 bytes and mcfg\_sw.mbn at 89296 bytes are both in the volume - and then answered the read on the service port instead of the transfer port, so the modem's ERROR and its ACK\(0\) came back to a port with no transfer waiting and were refused: 'the tftp was sent 20 bytes it cannot answer' \(a well-formed RFC 1350 ERROR, code 9, TFTP\_END\_OF\_TRANSFER\) and 'the tftp was sent 4 bytes it cannot answer' \(a well-formed ACK\(0\)\). Not one DATA block was sent in the whole run. The slots the reads took were never released, and the fourth was the carrier configuration's own request: mcfg\_sw.mbn got ERROR code 2, busy. The write path worked - the write's OACK went out from the transfer port, the modem's data was acknowledged there, and the modem read back the byte it had written, so the memory store and the write-then-read round trip are sound. The radio was OFFLINE \(mode 0\) with the DMS answer error 74, where the previous run had it PERSIST \(mode 5\) with error 0; the signal answer was error 74 with no signal TLV 0x14. Kernel sha256 9797c1f46d857f4f642362df2fb75fb251011d73c51a258f92f44a9a9e0fba37, boot image sha256 1d7bc084f8cc6f12aa238f4fe13de61dccdcd0fd53a4c5dadedb022d232555c7, run-20261122-123021.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-22-modem-tftp-diagnosis.md)
  Command: <code>fastboot -s b4c62a1e flash boot /tmp/fuxi-tftp4.img followed by reboot; the TFTP service answered the modem's read requests over the USB control channel</code>. Revision: `662448a9d05b8965f8e1f7b6e5b44f4b5265a956`.

## Audio {#audio}

`host-verified`

### Hardware and dependencies {#audio-inputs}

- The fuxi ADSP firmware and its board-specific memory/interrupt inputs.
- Two CS35L41 amplifiers and the WCD938x codec described by the fixed fuxi device-tree source.

### Configuration {#audio-configuration}

- board.toml builds an independent libFuxiAudioRuntime.a and fuxi\_defconfig force-loads it. bsd\_init reaches native\_audio\_probe, which is inert unless fuxi-adsp is supplied; mode 1 publishes only the generated board binding and mode 2 is reserved for the complete Sheng-derived hardware hook set.

### Procedure {#audio-procedure}

- Run scripts/prepare-fuxi-audio-firmware.py &lt;fuxi-firmware checkout&gt; to pin the CS35L41 inputs and inventory the two required PAS images; use --require-adsp for a runtime image.
- Run scripts/check-fuxi-audio-runtime-binding.py after changing binding generation or the runtime ABI.
- Run scripts/check-fuxi-audio-binding-selftest.py whenever the binding gate changes: a gate that is never tested can quietly stop gating.
- Run scripts/check-qcom-smem-alloc-host.py for H6 - the exact byte diff an allocation may make, and the proof that it leaves the payload alone.
- Run scripts/check-qcom-tcsr-hwlock-host.py for the TCSR mutex encoding taken from the mainline driver, not from guesswork.
- Run scripts/check-qcom-mapping-host.py for the mapping helper contract - alignment, length, offset and unmap symmetry \(debug runbook H8\).
- Run scripts/check-qcom-hwspinlock-host.py for the bounded hardware spinlock policy \(debug runbook H7\).
- Run scripts/check-fuxi-audio-probe-h5.py for the SMEM parser corpus \(debug runbook H5\).
- Run scripts/check-fuxi-audio-probe-h0.py to prove the default boot path reaches only the fuxi-adsp-gated entry \(debug runbook H0\).
- Run scripts/check-cirrus-cs35l41-host.py after changing the amplifier programs or the safety gate.
- Run scripts/check-fuxi-cs35l41-host.py after changing the fuxi CS35L41 program tables \(package/FuxiCs35l41.c\).
- Run scripts/check-fuxi-amp-bringup-host.py after changing the amplifier bring-up plan \(package/FuxiAmpBringup.c\): the QUP2 votes, the branch state rule and the pin and clock words.
- Run scripts/check-fuxi-graph-reply-host.py after changing the bounded APM graph reply matcher.
- Run scripts/check-fuxi-audio-binding.py after changing any audio configuration field; a consuming build must pass --require-verified.
- Run scripts/check-fuxi-audio-sheng-refs.py &lt;sheng checkout&gt; after changing any value the binding takes from the reference implementation.
- Run scripts/check-fuxi-audio-facts.py after changing the board facts.
- Run scripts/fuxi-audio-device.sh before any device work: it reports fastboot, serial or absent with an exit code that matches, because the owner decides which state the phone is in.
- Run scripts/fuxi-audio-s0.sh once per stable boot; three records in facts/audio/s0-boots.txt are S0's gate.
- Run scripts/check-fuxi-audio-records.py after changing moving, renaming or deleting a file this area declares.
- Run scripts/check-geni-i2c-host.py after changing the GENI I2C core \(sheng's, copied unchanged\).
- Run scripts/check-gpr-host.py after changing the packet codec or the framework readiness query.
- Run scripts/check-qcom-a0-host.py after changing SMEM, SMP2P or GLINK.
- Run scripts/check-qcom-adsp-client-host.py after changing the DSP client registry or its queue.
- Run scripts/check-qcom-adsp-host.py after changing the ADSP bring-up order or its stage ladder.
- Run scripts/check-qcom-audio-abi-host.py after changing the shared page, its layout or its timeline.
- Run scripts/check-qcom-audio-capture-host.py after changing the capture accounting.
- Run scripts/check-qcom-audio-fuzz-host.py after changing any parser that reads bytes it did not produce.
- Run scripts/check-qcom-audio-graph-host.py after changing any AudioReach command.
- Run scripts/check-qcom-audio-path-host.py after changing the silent data path, its transactions or its period window.
- Run scripts/check-qcom-audio-ring-host.py after changing the shared output ring or its period accounting.
- Run scripts/check-qcom-audio-service-host.py after changing the service's IO cycle, page publishing or restart order.
- Run scripts/check-qcom-audio-topology-host.py after changing the speaker topology builder.
- Run scripts/check-qcom-loader-host.py after changing the AOSS QMP handshake or the RPMh vote.
- Run scripts/check-qcom-mdt-host.py after changing the signed firmware container parser.
- Run scripts/report-fuxi-audio-status.py to regenerate the plan's status table from the suites themselves.
- Run scripts/report-fuxi-audio-probe-reads.py to list what a device session has to read to settle the fields that have no source yet.
- Run scripts/report-fuxi-hal-audit.py to list what the plug-in tells the audio server and what the 21H461 audit must confirm.
- Run scripts/build-fuxi-audio-hal.py to build and ad-hoc sign the plug-in \(needs Xcode's iPhoneOS and macOS SDKs\).

### Development findings {#audio-findings}

- Fixed fuxi source revision 43b5ada5654ed84c25f74789bc8f6326b7bacd20 describes two CS35L41 amplifiers on QUP2 SE0 I2C: B at 0x40 with reset GPIO183 and IRQ GPIO99, and T at 0x42 with reset GPIO182 and IRQ GPIO98. This is source evidence, not a device observation.
- The same source describes secondary TDM/MI2S on GPIO121/123/122/124 with at most four slots, and a WCD938x codec on the SM8550 audio complex. Stream format, slot masks and the primary microphone route remain unverified.
- Linux mainline commit fa4ad798f6f681031775266044ba1b0cf3c670bd shows that safe CS35L41 bring-up requires OTP boot/error handling, device/revision validation, revision errata and OTP trim, boost validation, power completion handshakes and critical-fault recovery. Its GPL implementation is a semantic reference and is not copied here.
- QcomHalAbi is the block the kernel audio service and the user-space HAL share: magic, version, the producer's own structure size and the output ring's description, with the field offsets asserted at compile time so a rearrangement breaks the build instead of the other side. qcom\_hal\_abi\_validate\(\) refuses a block before any field is interpreted - wrong magic, a version this side does not read, a producer that compiled a different size, an input ring while the version publishes output only - and the validator also refuses the plan's own suggested pair of a 65536-frame ring with a 480-frame period, because 480 does not divide 65536.
- QcomAudioSession is the recovery order: the ADSP comes up, the data path follows, and a restart mutes the amplifiers first, moves to a new generation and then rebuilds both layers, emptying the ring on the way. A restart whose mute fails does not happen at all - the session is marked failed and the generation stays where it was - so nothing can be unmuted across a restart. Its host model runs the whole stack \(Mdt, Qmp, Smp2p, Glink, Gpr, AudioReach, Adsp, Path\) with the AOP and the DSP simulated, and checks that an answer carrying the previous generation's token is ignored.
- QcomAudioRing is the shared output ring and its period bookkeeping: two indices over one buffer, one frame always left free so a full ring is distinguishable from an empty one, and the counters the acceptance record asks for - periods completed, periods that finished after their deadline \(late, with the worst delay kept\), periods the consumer could not fill \(underrun, with the shortfall\), periods deliberately filled with silence, and overruns where a producer tried to write into a full ring. The ring's size, period, format and host clock are all configuration; the 19.2 MHz timeline and the 65536-frame ring the plan mentions are therefore values, not constants.
- QcomAudioTopology assembles the speaker graph, endpoint and format from explicit inputs - module instances and ids, the interface, the sample format, the frame length and which slots each amplifier carries - and refuses a mapping that cannot be right: overlapping slots, slots outside the frame, a channel count that disagrees with the masks, a width the endpoint cannot take, a zero rate, two modules on one instance. The caller owns the assembled structure, so the graph points into it rather than at anything static.
- facts/audio/binding.toml is the board binding field by field: every configuration field of QcomAdsp, QcomAudioPath and CirrusCs35l41 appears with a value, a state and the fact it rests on. scripts/check-fuxi-audio-binding.py refuses the three ways an unverified value could reach a build - a verified entry whose evidence is missing or still unverified, and a layer field the binding leaves out - and with --require-verified it refuses every unverified entry, which is what a consuming build must do. All 78 entries are unverified today and the build does not consume the binding yet.
- CirrusCs35l41 is the amplifier bring-up as a safety sequence rather than a register dump: the binding supplies the register map and the values to program, the hooks supply the two wires and the reset line, and the state machine only guarantees the order - identity before configuration, faults cleared before configuration, every configuration write read back, PLL locked and the amplifier muted before MUTED\_READY, and unmuting refused unless verified, configured, locked and fault free. Its host model drives a register-level device and checks each refusal, including a hundred reset/identify/configure/mute cycles.
- The audio line has its first device evidence: the read-only SMEM probe ran on 2026-11-09 \(fuxi-audio-probe=1, kernel afb4edb6\) and reported the APPS/ADSP partition at offset 0x19f000 with size 0x60000 and cacheline 32, the GLINK descriptor allocated at 0x19f030 \(32 bytes\) and the GLINK transmit FIFO at 0x19f060 \(16384 bytes, the 0x4000 the platform documents\), while the SMP2P out and in items, the crash item and the GLINK receive FIFO are not allocated yet - which is what a read-only probe sees before the APPS side creates them. It also exercised package/QcomSmem.c against this board's table, which had only run against the host model.
- Two of the plan's acceptance shapes now run in the host model: a hundred start/stop cycles, each opening the graph, handing one period over and taking it down again, and twenty restarts, each muting the amplifiers once, moving the generation and rebuilding both layers. Both loops assert their invariants once at the end rather than per iteration - no timeout, nothing left mapped, no period in flight, every period handed over either completed or still owed - so a failure is a failure of the shape, not of one iteration.
- The data path had no teardown: it opened a graph, mapped a buffer and never stopped the graph, closed it or unmapped the buffer. qcom\_audio\_path\_stop\(\) now walks that teardown one step at a time - stop, close, unmap - with the same single-transaction machinery as the bring-up, so a stop requested early is completed rather than skipped and the buffer cannot stay mapped across a start/stop cycle. The service drives it from stop\_output and keeps stepping until the path reports idle.
- QcomAudioPath keeps up to four periods in the DSP's hands at once and matches each answer by the buffer address the period was written to, so completions, late answers and cancelled periods are counted separately. The address also advances a cursor through the mapped buffer: two periods never carry the same address, which is what makes the match unambiguous.
- QcomAudioPath is the silent AudioReach data path: framework readiness, graph open, endpoint and stream configuration, buffer map and graph start, then periods written into the mapped buffer. One transaction is outstanding at a time and carries a token whose upper byte is the restart generation, so a reply from before an ADSP restart can never be applied to the new bring-up. Its host model runs the real GLINK, GPR and AudioReach layers with a simulated DSP that answers each command, so every failure mode - a framework that never reports ready, a refused configuration, an unanswered command, a reply for nothing outstanding, a restart generation - is a test rather than a claim.
- QcomAdsp is the bring-up order as a state machine that never waits: placement of every loadable segment into the carveout, the owner's authentication and memory hooks, the mailbox request, the DSP's ready bits, then the link. Every board value - carveout, entry names, ready and fatal bits, the load-state text, the three timeouts - arrives in QcomAdspConfig, and the two steps that need hardware are hooks, so the host model runs the real layers underneath it and injects each failure.
- QcomQmp is the AOSS mailbox handshake as a state machine that never waits: the descriptor checks, the four link/channel steps with their kicks, one text message at a time, and the already-open case a boot stage can leave behind. QcomRpmh looks a resource up in a copy of the AOP command database and describes the register writes of one active-only request in an RSC TCS for both register layouts \(the RSC's major version 3 moved them\). Neither carries a board address; the plan omits QcomScm from the host tests because it only declares the secure-call shapes.
- QcomMdt parses the container the peripheral authentication service takes: the ELF and program headers handed to the secure world, the hash segment it authenticates, the loadable extent and where each segment goes in a carveout, and the split .bNN form read as one image. Its host model builds a real ELF64 image and checks every refusal. QcomSmem, QcomSmp2p and QcomGlink are the board-independent A0 transport layers taken from UniXNU-sheng's common line: the SMEM table and partitioned item allocator, the SMP2P outbound/inbound item bookkeeping, and the native GLINK protocol \(version handshake, channel open, intents, data, done\) over a pair of SMEM FIFOs. scripts/check-qcom-a0-host.py drives them under ASan/UBSan, including two GLINK instances against each other over shared FIFOs so the handshake and the data path are exercised by the protocol itself.
- QcomAudioReach builds the APM command payloads \(graph open, start/stop/close, endpoint and stream configuration, clock vote, shared-memory map\) and interprets the answers, with every graph id, module instance, interface index, clock id and slot mask supplied by the caller. Its host model runs under ASan/UBSan and checks that two topologies produce two packets and that no sheng board value appears in the output.
- QcomGpr implements only board-independent GPR packet encoding/decoding and the APM SPF-readiness transaction model. It contains no firmware path, MMIO address, graph topology or fuxi runtime claim; those remain inputs of later evidence-backed layers.
- The audio line follows sheng's mechanism: GeniI2c, ShengGpr and the Cs35Run step runner are sheng's files copied byte for byte with the sha256 compared, QcomAudioGraph is sheng's command surface with the board taken out, and QcomAdspClient, QcomAudioAbi and the CoreAudio plug-in follow sheng's shapes with fuxi's identity. Three layers of my own were deleted rather than kept beside them: QcomGeniI2c, QcomGpr and QcomAudioReach.
- The DSP's module and interface identifiers were invented at first \(PCM\_DEC 0x0700100C, I2S\_SINK 0x0700101A, and an interface type enum that does not exist\). sheng's protocol constants are the real ones: PCM\_DEC 0x07001005, PCM\_CNV 0x07001003, I2S\_SINK 0x0700100A, CODEC\_DMA\_SOURCE 0x07001024, with LPAIF and LPAIF\_RXTX as the interface words.
- hal/FuxiAudioPlugIn.c builds and ad-hoc signs under -Wall -Wextra -Werror against Xcode's iPhoneOS sysroot with the macOS CoreAudio headers \(CDHash 8c96f3ca here\). That is a build, not a run; the 21H461 ABI audit - twenty-four items listed by scripts/report-fuxi-hal-audit.py - and every device check are still ahead.
- The plan's suggested 65536-frame ring with a 480-frame period cannot both hold, because 480 does not divide 65536. The page validator refuses the pair, the test states it, and the board configuration uses whole periods.
- The binding's fields now each say where they came from: eight cite a recorded source-confirmed fact \(the two amplifiers' I2C addresses, reset and IRQ lines and boost values\), eight are predictions from sheng checked against its source, and ninety-one have no source yet. The gate also refuses a field whose value disagrees with its cited fact, which found six fields carrying zero while their evidence said 0x40, 183, 99, 0x42, 182, 98.
- Eight of the binding's fields no longer read zero: the ADSP carveout \(0x9ea00000 + 0x4680000\), the SMP2P entries master-kernel and slave-kernel, their ready and fatal bits \(0x2 and 0x1\) and the load-state request now carry sheng's SM8550 values, marked unverified and evidenced as cross-board predictions. scripts/check-fuxi-audio-sheng-refs.py reads them back out of sheng's AdspProbe.cpp so a mistyped prediction fails instead of being discovered on the device; without a reference checkout it reports that it skipped.
- Host-side verification is complete and cannot go further alone: sixteen suites, about twenty thousand checks, all board-independent, while every value in facts/audio/binding.toml stays unverified. What remains for A0 to A6 is the ADSP firmware, the device authorisation, and the measurements that follow from them.
- P4 read the two CS35L41 amplifiers on the device. The clock votes, the pins, the serial engine and the identity all passed, one stage at a time, with the amplifier left powered down: the QUP2 SE0 engine answered 0x35a40 on both addresses 0x42 \(T\) and 0x40 \(B\), revision 0xb2, and the OTP boot done bit was set. This is a device observation of identity only - no sound was produced, the amplifier was never unmuted, and the secondary TDM link is still untested.
- The QUP2 clock vote is five bits of the second vote register \(0x52010, 0x1f\), not the ten halt registers the first version watched: gcc-sm8550.c puts every QUP wrapper 2 branch there and leaves the wrapper 1 branches, which the touch driver owns, in the first. The first vote register is not written at all.
- The branch state rule is Linux's, not a stricter one: clk-branch.c skips the halt check entirely for a branch in hardware clock gating mode, and gcc-sm8550.c puts the two QUP2 AHB branches in that mode. Reading their halt bit as if the clock were off reports a working clock as broken - which is exactly what the first level 2 run did.
- The amplifier program tables and the GENI I2C core are Kerfand's UniXNU-Fuxi-Arm64e-iOS17 \(BSD-2-Clause-Patent\), reused byte for byte with the board facts taken from this board's own device tree. The clock values are not Kerfand's: its GeniI2c.c never touches the clock controller and assumes the boot loader left the serial engine configured, so the votes and the DFS level came from Linux's gcc-sm8550.c for this SoC instead.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- The device graph OPEN, endpoint SET\_CFG and CLOSE completed with status 0; PCM buffers, graph start, amplifier transactions, speaker output, microphone capture and CoreAudio routing remain untested on the device.
- The earlier GRAPH\_OPEN trial lost CDC; the corrected trial and endpoint trial retained CDC, but future graph actions must be bounded and explicitly enabled.

### Next action {#audio-next_action}

- Bring up the playback stream graph and silent PCM period completions, then identify and configure both CS35L41 amplifiers while muted. The full speaker acceptance still requires an audible short tone and fault-free shutdown.

### Evidence {#audio-evidence}

- `device`: [APM device GRAPH\_OPEN, endpoint SET\_CFG \(48 kHz/16-bit/stereo\) and GRAPH\_CLOSE each returned status 0; CDC session 578e5c7e65d5ad3e stayed responsive; Metal 74/74 and GOP 25/25; no speaker sound](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/tests/fuxi-audio/runs/R-GRAPH-02/run.json)
  Command: <code>fastboot boot graph endpoint trial</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `source`: [Pinned fuxi board wiring with runtime-only fields explicitly unverified](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/facts/audio/manifest.toml)
- `source`: [Eleven Fuxi CS35L41 protection, calibration and profile inputs are hash-pinned; the repository explicitly omits adsp and adsp\_dtb PAS images](https://github.com/ljhhkx529/fuxi-firmware/tree/8a97136d96df7f7baadcb83dcf9e30495ea61a17)
- `host`: [PASS 11 amplifier inputs; PARTIAL ADSP inputs because both PAS images are absent from the repository](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/scripts/prepare-fuxi-audio-firmware.py)
  Command: <code>python3 scripts/prepare-fuxi-audio-firmware.py .cache/fuxi-firmware</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [The checked-in board facts reject CS35L43/shared-reset substitutions and preserve the runtime evidence boundary](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/scripts/check-fuxi-audio-facts.py)
  Command: <code>python3 scripts/check-fuxi-audio-facts.py</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [PASS FuxiAudioBinding: 13 checks, 131 fields \(73 unverified, 58 chosen, 0 verified\)](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/scripts/check-fuxi-audio-runtime-binding.py)
  Command: <code>python3 scripts/check-fuxi-audio-runtime-binding.py</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [Kernel, generated binding and independently force-loaded Fuxi audio runtime archive compile and link](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/FuxiAdspProbe.cpp)
  Command: <code>./unixnu defconfig fuxi_defconfig -D ../unixnu-fuxi &amp;&amp; ./unixnu build kernel -D ../unixnu-fuxi</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `device`: [After moving NativeUfs GPT scratch storage out of the kernel stack, the device reaches launchd and CDC remains responsive; GPU fences retire 18/18 and GOP offers complete 3/3. DIAGSTATUS resources=0x300 proves bsd\_init entered native\_audio\_probe and PE\_parse\_boot\_argn found fuxi-adsp, but did not distinguish the parsed value or runtime return. Added persistent bits for parsed mode, runtime call/return, stats ABI/result/error, and both parsed MDT images for the next one-shot boot.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/docs/fuxi-audio-porting-log.md)
  Command: <code>boot with fuxi-adsp=1</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `device`: [DIAGSTATUS resources=0x1b1f00 proves mode 1 entered and returned, the asynchronous inventory completed with stats ABI/result set and no error, and both adsp\_dtb and adsp split containers parsed successfully from the device-local modem\_a/modem\_b FAT image. NativeUfs published both roots and launchd reported Early boot complete; the inventory no longer blocks bsd\_init or CDC.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/docs/fuxi-audio-porting-log.md)
  Command: <code>fastboot boot boot.img (fuxi-adsp=1, deferred inventory)</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [PASS GPR: 37 checks under AddressSanitizer and UndefinedBehaviorSanitizer](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/scripts/check-gpr-host.py)
  Command: <code>python3 scripts/check-gpr-host.py</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `source`: [CS35L41 and AudioReach implementation gates derived without copying GPL source](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/docs/fuxi-audio-mainline-audit.md)
- `device`: [QUP2 level 2 passed: GPLL0 locked \(mode 0xe0000005, bit 31\), the second vote register took 0x00010000 -&gt; 0x0001001f, and all five wrapper 2 branches read running \(core 0x4000, core\_2x 0x4000, s0 0x4000; the two AHB branches are hardware gated, which Linux never waits for\). No reset.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/docs/fuxi-audio-porting-log.md)
  Command: <code>fastboot flash boot + reboot with fuxi-amp=2</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `device`: [QUP2 level 3 passed: the I2C pins GPIO0/1 moved from 0x00000001 to 0x0000000b \(pull-up, function 2 = qup2\_se0, 2 mA\) and the two reset pins GPIO182/183 from 0x00000801 to 0x00001bc0 \(GPIO function, 16 mA, output enabled, eGPIO claimed\) with their I/O registers reading 0x03 \(input high, output high\), so both resets were released. No reset.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/docs/fuxi-audio-porting-log.md)
  Command: <code>fastboot flash boot + reboot with fuxi-amp=3</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `device`: [QUP2 level 4 passed: the SE0 RCG reports DFS enabled at level 0 \(dfsr 0x21\), GENI\_FW\_REVISION reads 0x303 so the protocol field is 3 \(I2C\) instead of the all-zero block seen before the clocks were voted, the engine clock divider is 0x21 and the SCL counters are 0x00502c16 \(5/11/22 for 400 kHz from 19.2 MHz\), and geni\_i2c\_prepare returned 0. No reset.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/docs/fuxi-audio-porting-log.md)
  Command: <code>fastboot flash boot + reboot with fuxi-amp=4</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `device`: [QUP2 level 5 passed: both amplifiers answered over I2C with device id 0x00035a40 \(CS35L41\), revision 0x000000b2, IRQ1\_STATUS4 = 0x03 and IRQ1\_STATUS3 = 0x20000000; found mask 3 means both the 0x42 \(T\) and the 0x40 \(B\) part were identified. The init program leaves them powered down, so no sound was produced.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/docs/fuxi-audio-porting-log.md)
  Command: <code>fastboot flash boot + reboot with fuxi-amp=5</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [PASS fuxi\_amp\_bringup\_host: 42 checks, including the hardware-gating rule that the first device run got wrong](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/scripts/check-fuxi-amp-bringup-host.py)
  Command: <code>python3 scripts/check-fuxi-amp-bringup-host.py</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.
- `host`: [PASS fuxi\_cs35l41\_host: 416 checks, including that the init program identifies the part before configuring it and leaves the amplifier powered down](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/scripts/check-fuxi-cs35l41-host.py)
  Command: <code>python3 scripts/check-fuxi-cs35l41-host.py</code>. Revision: `fec918520c0a9211f055d41832ccff58e88a98a4`.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- RPMh command database \(/sys/kernel/debug/cmd-db on Android\) and the regulator summary with the screen on and off.

### Configuration {#power-configuration}

- package/QcomRpmh.c and QcomRpmh.h are the UniXNU-sheng RPMh helpers; the touch probe uses them for its two rails.
- PMGR bridge for AMFI: package/ShengPlatformPower.cpp is an unchanged copy of UniXNU-sheng's \(08cde20\); scripts/build-fuxi-platform-power.py builds it into build/sheng-platform-power/libShengPlatformPower.a, which build-xnu-4k-baseline.sh force-loads with CONFIG\_XNU\_SHENG\_PMGR=y; the SoC patch sheng-platform-power.patch calls sheng\_pmgr\_run\(\) in bsd\_init after bsd\_bufferinit, and the boot argument sheng-pmgr=2 makes it publish the original ApplePMGRNub with a ShengPlatformPower provider.

### Procedure {#power-procedure}

- Record each rail a driver needs from the command database and the regulator summary.
- PMGR bridge: ci/check-pmgr-bridge.py checks the linked kernel \(the image job runs it after the prelink\).

### Development findings {#power-findings}

- Panel rails vci 3.0 V, vddio 1.8 V and vddd 1.5 V are off while the screen is off; the touch rails stay on.
- Without a PMGR the boot panics with 'AMFI: No PMGR?' at ConfigurationSettings.cpp:235 \(2026-11-02, the first stage 4 image\): AMFI, prelinked unchanged, waits for an ApplePMGRNub service from a thread call. Stage 3 images never showed it because the touch probe panics first, within a second of bsd\_init.
- What AMFI does with the nub \(UniXNU scripts/audit-amfi-pmgr-contract.py, checked in this kernel by ci/check-pmgr-bridge.py\): it reads through the nub, ORs in bit 2 and writes the value back; the nub dispatches to the provider at nub+0x88, slots 320 and 321, and ApplePMGR's own implementations return 0xffffffff and do nothing, as the iPad's AppleT8011PMGR does. No power hardware is involved.
- UniXNU-sheng's build script checks the provider table against a prelinked candidate left by an earlier local build, which a fresh CI tree lacks \(Kerfand published such a kernel as a release asset, which this repository does not do: it holds Apple's kernelcache\). scripts/build-fuxi-platform-power.py keeps every object check and binds slots 320 and 321 to the audited addresses; ci/check-pmgr-bridge.py checks the provider table, the instruction contract and the bsd\_init call in the kernel that ships.
- On the device the bridge satisfies AMFI \(484a650, image p1-pmgr, no touch probe\): the boot passes the old panic and ends in the root device wait \(60 s in the source, not measured\) with Failed to mount root device, the expected end for a payload without a root volume. No unimplemented-operation panic appeared on the way.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- Only the touch rails are used.
- The PMGR bridge is not power management: every power operation of ShengPlatformPower panics \(ShengPlatformPower: unimplemented operation N\), so anything that asks the PMGR for CPU, clock or sleep control stops the boot with that message.

### Next action {#power-next_action}

- None for the bridge. Record the operation number if a ShengPlatformPower panic ever appears; the next power work is the panel rails, when a display driver needs them.

### Evidence {#power-evidence}

- `device`: [Panic screen: AMFI: No PMGR? at ConfigurationSettings.cpp:235, from a thread call; no touch report](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the stage 4 image t4-touch (SHA-256 a43145873cbdfd7e): the run 41378843724 kernel with fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `d7aaf7d94f7ef6ec44abab4f60f61013a969e374`.
- `source`: [UniXNU-sheng PMGR bridge, unchanged](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/ShengPlatformPower.cpp)
- `device`: [Panel: Failed to mount root device at IOKitBSDInit.cpp:984 \(frames IOFindBSDRoot, bsd\_init, kernel\_bootstrap\_thread\); no reset](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image p1-pmgr (SHA-256 cba346b63087500c): sheng-pmgr=2 without the touch probe</code>. Revision: `484a6508b6b37c780500a9742f2e2b4cee3cd4a7`.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- The iPadOS 17.7.11 restore image of the OS profile \(members fetched with range requests\), a platform seed, the firmware volume, the firmware's FdtBlob.

### Configuration {#packaging-configuration}

- patches/xnu/series applies zzyf-sheng-amp.patch \(unchanged from UniXNU-sheng 08cde20\) and fuxi-touch-probe.patch after the arch, SoC and OS series.
- \[payload\] kernel\_args set the touch probe stage and its panic report; panic\_screen = true; \[payload.adt\] owned\_memory\_size 0x130000000.
- \[bootimg\] payload = "image" and \[bootimg.image\]: header v0 \(fuxi-legacy.toml's container\), text\_offset 0. The options are in OddlyLabs/UniXNU branch fuxi \(scripts/unixnu/bootimg.py\).

### Procedure {#packaging-procedure}

- ./unixnu build kernel; ./unixnu build payload --uefi ../uefi-fuxi --unique-chip-id &lt;seed&gt;; ./unixnu build firmware --uefi ../uefi-fuxi --target DEBUG; ./unixnu bootimg --uefi ../uefi-fuxi --target DEBUG --dtb &lt;FdtBlob&gt;.
- CI encrypts boot.img to ci/boot-image-recipient.pem; ci/decrypt-boot-image.sh decrypts it with the owner's private key.
- Probe variants: probe keys in \[payload\] of a scratch copy of board.toml, ./unixnu build payload --kernel &lt;decrypted kernel.macho&gt;, ./unixnu bootimg --fd &lt;firmware volume from check-boot-image.py --fd-out&gt; \(README, probe images\).

### Development findings {#packaging-findings}

- fuxi-touch-probe.patch keeps only original XNU lines as context, so changes to the shared series around it do not break it.
- Measured on hardware in matejkoo217/uefi-fuxi: the ABL's fastboot boot refuses a header v4 image \(Invalid Parameter\), so the fastboot image uses the v0 container; and the ABL keeps the boot image ramdisk in vendor\_boot, so the payload follows the firmware volume and the image size at header offset 0x10 covers it \(Kerfand: 0x0C300200 for a 192 MiB payload\).
- The first kernel build in CI at 8b4c03f linked and prelinked; bsd\_init calls native\_touch\_probe in the linked kernel.
- The CI image at 2bbd399 advertises image size 0x0C300200 \(shim 0x200, firmware 0x300000, payload 0xC000000\), the value Kerfand measured for a booting 192 MiB payload. gzip brings the whole image to 11.1 MiB because the payload volume is mostly free space.
- The payload's ADT has dram-size 0x80000000 and darwinboot-memory-size 0x130000000, the values of UniXNU-sheng and of both community fuxi ports.
- zzyf-sheng-amp.patch belongs with the E/P cluster types of dts/fuxi.dts: without it the kernel panics in ml\_parse\_cpu\_topology \(see cpu\). Both boards pin sm8550-common 23b2049, so the patch context is the same.
- On the device \(e901139\) the ABL accepts the v0 image, the firmware finds the payload after its volume, the UniXNU menu reads EFI/UniXNU/unixnu.toml from it, and DarwinBoot loads kernel.macho and its ADT: the kernel reaches bsd\_init.
- Probe variants reuse the tested firmware: ci/check-boot-image.py --fd-out writes the firmware volume of a checked image \(627fe52a for run 41273003819\), and ci/decrypt-boot-image.sh writes the unpatched kernel next to the image when the artifact carries it.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- The platform seed in CI is a fixed bring-up value, not the phone's own; replace it before booting to userland.
- Only the path to bsd\_init is exercised: the payload carries no root volume and no Data seed yet.

### Next action {#packaging-next_action}

- Before a payload carries user data, replace the bring-up platform seed with the phone's own \(--unique-chip-id\).

### Evidence {#packaging-evidence}

- `host`: [Kernel linked and prelinked; bsd\_init calls \_native\_touch\_probe](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41261795785)
  Command: <code>./unixnu build kernel --device fuxi</code>. Revision: `8b4c03f69fc15878d7ee92c0f157215fa235d78d`.
- `host`: [boot.img v0, 11677696 bytes \(sha256 931ac9582632...\), uploaded encrypted; decrypted with ci/decrypt-boot-image.sh, ci/check-boot-image.py passes: text offset 0, firmware and 192 MiB FUXIESP payload in the kernel image, FdtBlob appended, kernel.macho with the touch probe, its ADT and the boot arguments of board.toml](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>./unixnu build payload --uefi ../uefi-fuxi --unique-chip-id 0x0123456789abcdef; ./unixnu bootimg --uefi ../uefi-fuxi --target DEBUG --dtb &lt;FdtBlob&gt;</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `device`: [The image boots: ABL OKAY, firmware and UniXNU menu, DarwinBoot loads kernel.macho and kernel.macho.adt from the payload, the kernel reaches bsd\_init and shows the touch probe report](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of the run 41378843724 image (SHA-256 e360c41aa4057d27)</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- The panic screen of the payload \(panic\_screen = true\) while no display driver runs.

### Configuration {#diagnostics-configuration}

- fuxi-touch-panic=1 ends the boot with a panic whose message is the probe's four diagnostic rows; the rows are also printed to the kernel log at each stage.

### Procedure {#diagnostics-procedure}

- Photograph the panic screen and compare the FTS rows with fuxi\_touch\_panel\_porting.md section 7.2.
- On a boot with sheng-smp=1 also transcribe the two SMP rows \(fuxi\_touch\_panel\_porting.md section 7.2\).
- Several images per sitting: after photographing a report the owner holds power and volume down, and the next image is booted from fastboot; the photographs are sent together.

### Development findings {#diagnostics-findings}

- The other fuxi ports read their results from panic screen photographs as well.
- The DEBUG firmware prints its log on the panel before the handoff \(matejkoo217/uefi-fuxi\), the only console before the touch report.
- The earlier ci/ scripts compiled the probe inside a UniXNU-sheng build; the fuxi kernel build replaces them.
- ci/check-boot-image.py checks a decrypted image before fastboot boot against boot.json, board.toml and the firmware checkout: container and load addresses, the shim header, the firmware volume, the payload files, the ADT root and /chosen values, and the boot arguments.
- The panic screen draws through the kernel's frame buffer mapping in vinfo, which initialize\_screen sets at the end of PE\_create\_console, so a panic before that leaves the panel as it was. A reset probe cannot tell its own reset from one caused by the code it wraps.
- The entry probe bands work on this panel: DarwinBoot's green band and the probe's blue and magenta bands appear in order, each 1/16 of the screen height, so the probe's use of the boot-args video geometry is right for fuxi.
- ci/decrypt-boot-image.sh also decrypts the kernel \(kernel.macho.gz.enc\) when the artifact carries it.
- ci/check-pmgr-bridge.py reads the prelinked kernel without tools \(Mach-O segments and symbol table in Python\); with --contract-only it checks only the AMFI -&gt; PMGR contract, which passes on the e901139 kernel.
- The panic screen draws the touch report on fuxi: the probe's four rows, the panic frames and the page counters, below the green and blue bands \(it paints over the magenta band\).
- With sheng-smp=1 the touch report ends with two SMP rows \(package/FuxiTouchProbe.cpp smpText\) built from ArmCpu's secondary-core variables, which the probe references weakly as it does armcpu\_spi\_attach \(no rows without ArmCpu\); without sheng-smp the message is as before. Locally the rows compile without warnings under the probe's -Wall -Wextra -Werror \(clang 21, arm64-apple-ios17\), and every ArmCpu symbol is a weak reference; the CI kernel build is the check that counts.
- The SMP rows read on the panel \(s2-smp, s3-selfipi\). ArmCpu increments its shared IPI totals from several cores without atomics: in s3-selfipi the per-core counts add up to 85 while the total taken reads 84, so the per-core counts are the ones to use.
- ci/check-hid-bindings.py checks the HID bindings in the prelinked kernel: the IOHIDFamily instructions UniXNU pins, getMetaClass's metaclass, IOHIDDevice's 207-slot vtable with its 56 own slots at the bound addresses, and NativeHidInput's vtable, of which only its ten own slots may differ; --contract-only checks the family alone. With fuxi-touch-hid=1 the touch report ends with a HID row \(FuxiHidProbe.cpp fuxi\_hid\_row\), and the run ends only at a lift after the HID start has settled \(device and event driver up, a step failed, or 20 s\), so an early tap needs a second one.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Device records are panel photographs, transcribed in evidence/2026-11-02-first-boot.md; the photographs stay with the owner. No kernel log is kept: there is no serial console, and the ADT has no /pram node, so no panic region survives the reset.

### Next action {#diagnostics-next_action}

- Photograph the on-screen USB fault rows \(phase/error/core/io/poll/dwc/event\) before rebooting; correlate with the host collector timestamps and repair the identified DWC3 failure branch.

### Evidence {#diagnostics-evidence}

- `host`: [DWC3 failure latch returns -8 and its last event without post-fault MMIO; kernel builds. Device fault photograph pending.](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/FuxiUsbCompat.c)
  Command: <code>clang -std=c11 -Wall -Wextra -Werror -I. tests/test_dwc3.c usb/Dwc3.c; ./unixnu build kernel -D ../unixnu-fuxi</code>. Revision: `14fc5dd8e95fb50f9f0833526cd2e5a04382c753`.
- `source`: [Panic report and kernel log rows](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/package/FuxiTouchProbe.cpp)
- `device`: [Panel photograph: green, blue and magenta bands, then the end of the firmware log; no kernel text or panic screen; no USB device for 2.5 min](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>fastboot boot boot.img</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `host`: [The image artifact decrypts with the owner's key \(sha256 matches boot.img.sha256\) and every check passes; a tampered boot.json fails two checks](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41273003819)
  Command: <code>bash ci/decrypt-boot-image.sh &lt;key&gt; &lt;artifact&gt;; python3 ci/check-boot-image.py boot.img boot.json ../uefi-fuxi</code>. Revision: `2bbd3993e97081db16d8ecc00c58c78f53200b8e`.
- `device`: [Reset probes located the two stops \(table in the evidence file\); the panic screen shows the touch report](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of 22 reset-probe images and the run 41372182658 and 41378843724 images</code>. Revision: `e90113974b1186120e4eb4c3f77bfb8d909934bf`.
- `device`: [The panic screen shows the two SMP rows after the four FTS rows, followed by the source line, the frames and the page counters](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/evidence/2026-11-02-first-boot.md)
  Command: <code>fastboot boot of image s2-smp (SHA-256 6ca28d294bb2b318): sheng-smp=1 armcpu-spi-ipi=1 armcpu-diagnostics=1 fuxi-touch=4 fuxi-touch-panic=2</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `host`: [IOHIDFamily contract: instructions, metaclass, 207-slot vtable and IOService bindings as pinned](https://github.com/ljhhkx529/unixnu-fuxi/blob/0645bfd3da2725fe734d49577645f67f049fd1c5/ci/check-hid-bindings.py)
  Command: <code>python3 ci/check-hid-bindings.py &lt;prelinked kernel of run 41419783238&gt; --contract-only</code>. Revision: `680a818ff5efbd920d03dbedd87963d5c6116fbc`.
- `host`: [The HID archive, its bindings and FuxiHidProbe.cpp link; the only undefined symbol is \_native\_buttons\_set\_sink, NativeHidInput's weak import for the combined device's buttons, which a static kernel link still needs defined. FuxiHidProbe.cpp now defines it and never calls the sink.](https://github.com/OddlyLabs/unixnu-fuxi/actions/runs/41437861526)
  Command: <code>CI build of the kernel (run 41437861526)</code>. Revision: `9a04dd78c087b9a7e5a3a87452e9149603e99107`.

</div>
