# ASUS Zenbook A14 UX3407QA \(Snapdragon X Plus X1P42100, Adreno X1-45\)

[Ozymadias878/UniXNU-Zenbook](https://github.com/Ozymadias878/UniXNU-Zenbook)

<div v-pre>

ASUS Zenbook A14 UX3407QA \(Snapdragon X Plus X1P42100, Adreno X1-45, 16 GB\). macOS 27.3 starts from an external USB drive through the stock UEFI and runs the desktop on the GPU with keyboard, touchpad, Wi-Fi, speakers, headphones, microphones, camera, USB, HDMI, a screen through a USB-C dock, brightness, battery level, fan control and sleep.

Source record: [porting.toml](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/porting.toml), `0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `device-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `device-verified` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `device-verified` |
| [usb-ports](#usb-ports) | `device-verified` |
| [hdmi](#hdmi) | `device-verified` |
| [internal-drive](#internal-drive) | `implemented` |
| [bluetooth](#bluetooth) | `implemented` |
| [camera](#camera) | `device-verified` |
| [video](#video) | `planned` |
| [Power](#power) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [boot-menu](#boot-menu) | `implemented` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Hardware read from the running Windows of a UX3407QA \(UEFI UX3407QA.315\): X1P42100, 8 cores, 16 GB, 1920x1200 OLED.
- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.
- UniXNU at commit 6f346bb4616a5e04e97f7d8fbc5d6a301fb2e7f4 \(ccmd16/UniXNU\), which contains the arm64e macOS 27.3 profile this board selects.

### Configuration {#configuration-configuration}

- board.toml: schema\_version 2, soc\_source sm8750 for the shared Oryon support, os\_profile macos-27.3-26C5035r, defconfig zenbook\_a14\_macos\_defconfig.
- CPU and GPU use 4 KiB pages. The Oryon cores of this chip have no 16 KiB granule.
- feeds.toml pins the SoC and the Sm8550Platform kit. unixnu.lock pins the twelve Git sources that unixnu fetch resolves.
- patches/xnu/purwa-series is applied before the macOS series, patches/xnu/series after it.

### Procedure {#configuration-procedure}

- Run ./unixnu defconfig zenbook\_a14\_macos\_defconfig -D ../UniXNU-zenbook-a14 from the UniXNU checkout.
- Run ./unixnu fetch and ./unixnu status --json. Expected: the commits of unixnu.lock.
- Run scripts/package.sh --check --no-deps in this repository. Expected: "check done: 190 patches".
- Read https://unixnu.com/porting/device-repository before changing board.toml or feeds.toml.

### Development findings {#configuration-findings}

- The components are those of UniXNU-yoga-slim7x, the X1E-78-100 port this repository started from. Results recorded there are not results for this board.
- Setup Assistant asks AppleKeyStore for the volume identity status \(selector 84, command 0x1a\). Every error except "unsupported mode" makes it show "Manually Reformatted Disk Detected", so the software key store returns that error.
- Setup Assistant does not finish without a Secure Enclave. tools/make-account-addon.py therefore writes a local account, the setup marker and automatic login into the runtime addon. The kernel writes these files to the Data volume at the first start.
- a14-new-link-index.patch comes after a14-keep-account.patch in patches/xnu/series, because both add to the code that writes the runtime addon to the Data volume.
- a14-system-volume.patch is the last one in patches/xnu/series. It needs the volumes that native\_owner\_cache\_prepare has mounted.
- The UniXNU device index uses board.description as the title of the device page, so it holds the model and the chips only.
- UI scale is 1. A scale of 2 gives 960x600 points on this 1920x1200 panel.
- macOS loads no driver after the start here: kernel and drivers are linked together at build time from the list in UniXNU's macOS profile. Up to a14-usb-51 smbfs, autofs, webdav, cd9660, udf, tmpfs, the USB network, serial, audio, card reader and game controller drivers were not in it. The log shows it as "kmutil status 0x1d00" and "automount status 0x100" at each start.
- \[kernel.prelink\] extra\_args in board.toml adds them with --root. The closure grows from 87 to 110 drivers without an unresolved reference. The link step takes them from the same kernelcache as the others. It keeps the matching rules of the named drivers only: with com.apple.driver.usb.cdc as a mere dependency a USB network adapter was found in QEMU and never got a driver, so usb.cdc, IOSkywalkFamily and IOSerialFamily are named too. com.apple.filesystems.nfs has 7 unresolved references with this XNU and stays out. com.apple.nke.ppp links, but "kextload" of it did not come back within 500 s in QEMU while the others did, so it stays out and L2TP does not work.

### Completion criteria {#configuration-completion}

- unixnu status shows the profiles, sources and patch order above.
- The resulting image starts macOS on the laptop.

### Current limits {#configuration-limits}

- One laptop has run this configuration.
- The drivers that extra\_args adds are not tested on the laptop, except the ones for USB sound. In QEMU macOS starts with them and automount ends with status 0. A USB network adapter gets AppleUSBECMData and becomes en1, and AppleUSBAudioControlNub attaches to a USB sound device. Both came only after the list of deferred matches was emptied by hand and the device plugged in again: kernelmanagerd, which ends the deferral, does not get that far in the slow emulator. On the laptop it does, about 16 s after the start \("deferred rematching count"\). On the laptop a USB microphone records and plays. No address over a network adapter has been seen.
- Touch ID and other functions that need the Secure Enclave are not available.

### Next action {#configuration-next_action}

- Move to the current UniXNU main branch and compare unixnu status --json before and after.

### Evidence {#configuration-evidence}

- `device`: [The image with 190 patches starts all 8 cores and the desktop.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The image with 185 patches starts all 8 cores and the desktop.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [The image with 183 patches starts all 8 cores and the desktop.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [The image with 181 patches starts all 8 cores and the desktop.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [The image with 181 patches starts all 8 cores and the desktop.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [The image with 180 patches starts all 8 cores and the desktop.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [macOS starts with this configuration, runs for 8.5 minutes and shuts down.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [macOS 27.3 \(26C5035r\) starts with this configuration, runs for 20.5 minutes and shuts down.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.
- `source`: [Source pins written by unixnu fetch at UniXNU 6f346bb4616a5e04e97f7d8fbc5d6a301fb2e7f4.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/unixnu.lock)

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- The laptop's own ARM64 UEFI, version UX3407QA.315. No firmware volume is built or flashed.
- An external USB drive with a GPT, a FAT32 EFI partition and an exFAT data partition.
- Firmware files listed in proprietary-files.txt.

### Configuration {#firmware-configuration}

- board.toml \[payload\]: loader "payload", volume ZENA14, 200 MiB.
- UniXNU.efi reads unixnu.toml from the EFI partition and starts DarwinBoot, which tools/patch-darwinboot-el2.py changes to accept entry at EL2.
- Secure Boot is off.

### Procedure {#firmware-procedure}

- Turn Secure Boot off in the UEFI settings.
- Choose the USB drive in the one-time boot menu. Expected: loader text, then a progress bar.
- When the loader stops, photograph the last line. The log on the drive does not exist yet at that point.

### Development findings {#firmware-findings}

- Secure Boot is enabled as shipped. The loader is not signed, so UEFI refuses it until Secure Boot is off.
- UEFI enters the loader at EL2 and XNU runs at EL1. The patched DarwinBoot makes this transition.
- The APSS watchdog at 0x17410000 belongs to the part of hamoa.dtsi that Purwa keeps.
- A wrong CPU subtype on the kernel entry of the prelinked file makes the loader stop with "Load Error". patches/linux-host/unixnu-linux-arm64e.patch sets the right one for Linux builds.
- The device tree has a bluetooth node for the UART at 0xa98000. The loader passes it on; the driver checks that it is there.
- proprietary-files.txt lists the video decoder's firmware, qcvss8380\_pa.mbn and qcvss8380.mbn of the Windows driver store. The secure firmware of this laptop takes the first of the two \(area video\).

### Completion criteria {#firmware-completion}

- UEFI starts the loader from USB.
- DarwinBoot starts XNU at EL1 with the framebuffer and the memory map.

### Current limits {#firmware-limits}

- One UEFI version \(315\) is tested.
- The images of this repository start macOS from external USB only.

### Next action {#firmware-next_action}

- Record the UEFI version and the result when another UX3407QA starts the drive.

### Evidence {#firmware-evidence}

- `device`: [UEFI starts the loader and the kernel from the USB drive.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [UEFI UX3407QA.315 starts the loader and the kernel from the USB drive.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.
- MPIDR affinities 0x0 to 0x300 and 0x10000 to 0x10300.
- Generic timer at 24 MHz, GICv3, PSCI.
- Linux hamoa.dtsi \(CPUCP mailbox, SCMI shared memory, idle state cluster\_c4\), qcom-cpucp-mbox.c and the SCMI performance protocol.

### Configuration {#cpu-configuration}

- dts/zenbook\_a14.dts lists 8 CPUs in 2 clusters.
- patches/armcpu/purwa-8-cpu.patch sets 8 slots and the online mask 0xff.
- Boot arguments: smp=1, armcpu-self-ipi=1, timebase-hz=24000000.
- a14-cpu-power is a sum: 1 changes the clock speeds, 2 is the deep rest, 4 uses both in sleep, 8 looks at a working core early, 16 rests the whole last cluster in sleep, 32 keeps the highest speeds for work that lasts while the laptop is on battery, 64 is the QEMU test. Without the argument it is 63. 0 turns all off.

### Procedure {#cpu-procedure}

- From the UniXNU checkout, build and pack as in docs/linux-build.md \(Linux\) or run tools/build-on-mac.sh esp \(Mac\).
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "Yoga SMP". Expected: up=0xff timer=0xff ipi=0xff.

### Development findings {#cpu-findings}

- In light use of a14-usb-49 the first cluster was at its highest speed for 55 to 61 percent of the time while its cores rested 85 to 88 percent. On battery a core now has to be busy for 12 ms without a pause before its cluster goes above about 2.6 GHz. With the charger in nothing changes. Only the host test and the emulator have run this.
- No processor or power driver is among the drivers that board.toml adds with \[kernel.prelink\] extra\_args, and the rules that usb.cdc, IOSkywalkFamily and IOSerialFamily bring match USB, network and serial services only.
- The development kernel panics when a device register takes more than 500 us to answer. A release kernel does not. a14-slow-registers.patch removes this panic.
- Purwa has two of the three CPU clusters of Hamoa. purwa.dtsi deletes cluster 2.
- XNU keeps the UniXNU limits of 8 CPUs and 2 clusters, so no larger CPU mask is needed.
- All 8 cores report timer interrupts and IPIs 11.7 s after the kernel starts. PSCI starts them at 0.35 s.
- During a sleep 7 cores are off \(PSCI CPU\_OFF\). All 8 run again after it.
- Up to a14-usb-48 every thread and the kernel ran with PSTATE.SSBS clear, because XNU sets it only when the header of the chip has HAS\_ARM\_FEAT\_SSBS2, and BCM2837.h has not. Then no load may pass an earlier store whose address is not known. In a14-usb-48 a speed test, the same code as in Windows at nearly the same clock, had 0.18 to 0.56 of the speed of Windows where it writes memory and soon reads it, and up to 1.12 where it mostly computes. patches/xnu/a14-store-bypass.patch sets the bit for threads and, with SCTLR\_EL1.DSSBS, for the kernel, as Apple does since the M1. Speculative store bypass \(Spectre variant 4\) is then possible within a process, as on those. In a14-usb-49 a matrix test has 34.7 with the bit and 6.6 when the test clears it, and 96 percent of the speed of Windows.
- The kernel has 4 KB pages, macOS on Apple's processors 16 KB, so a program took four faults for the memory that it gets with one there. In a14-usb-54 new memory came at 1,955 MB/s, in Windows at 4,687. patches/xnu/a14-fault-around.patch: a program that writes new memory in order gets the next three pages in the same fault. Counted in QEMU with 16 MB, a page took 8,580 instructions in the kernel's fault code and now 6,382, with about a quarter of the faults. A first form gave every program the whole 16 KB: macOS's programs then had 30 percent more memory of their own \(439 against 338 MB after 1,600 s in QEMU\), so it is only for writing in order. It is off until sysctl machdep.a14\_fault\_pages=4 or the boot argument a14-fault-pages=4 turns it on: with real macOS in QEMU 3 of 9 starts with it ended in opendirectoryd's panic, 1 of 15 without it, which may be chance. In a14-usb-74 new memory comes at 1,808 MB/s without it and at 2,834 with it.
- Up to a14-usb-51 a core wrote back and emptied its whole L1 data cache by set and way before every WFI \(platform\_cache\_idle\_enter\). XNU does that for every chip that is not from Apple. WFI keeps the caches coherent, Linux does nothing of the kind on this chip, and the deep rest always ran before that flush, without it. A thread that waits for another core goes through it on each wait: in a14-usb-50 the speed test hands over 120,830 times a second, Windows 701,130. patches/xnu/a14-idle-flush.patch leaves it out; sysctl machdep.a14\_idle\_flush=1 or the boot argument a14-idle-flush=1 bring it back. It is in every image since a14-usb-54. The gain alone is not measured.
- Up to a14-usb-40 the log shows 2976 MHz on cluster 0 and 3245 MHz on cluster 1 at all times. A14CpuPower.cpp changes both through CPUCP, starting 75 s after the display. In a14-usb-46 the firmware lists 12 speeds from 710 to 3244 MHz for cluster 0 and 13 from 710 to 3417 MHz for cluster 1. Changes start 84.9 s after the kernel and none is refused.
- A resting core uses PSCI CPU\_SUSPEND state 4, as Linux does, when its timer is at least 600 us away and its last rests were not short. The state keeps the core's registers. The drive gets its mark before the firmware is asked about that state. Without a drive mark, as in QEMU, it is not asked: QEMU without EL3 takes the SMC for an undefined instruction and the kernel panics \(seen about 180 s after the start\). This order is newer than a14-usb-46. In a14-usb-46 the firmware accepts it \(features=3, refused=0\). In the last minute before 550 s cluster 0 rested 87 percent of the time \(31 in the deep state\) and cluster 1 99 percent \(64 in the deep state\).
- In a14-usb-46 the cores of cluster 0 began 8,000 to 13,000 rests a second, which leaves most of them too short for the deep state. a14-cpu-counts.patch counts what ends them. In a14-usb-49 it is mostly the timer: 85 s after the kernel 21547 wakes a second on cluster 0 come from the timer, 5759 from other cores and 43 from devices.
- In a14-usb-48 a program got 43 percent of the full speed in the first 10 ms after a pause of 200 ms, and 98 percent in Windows. The speed was only looked at after an interrupt, and a core that computes gets none until its time slice ends after 10 ms. a14-cpu-look.patch and a14-timer-set.patch let the timer fire 0.5 to 4 ms after work begins, until the highest speed is reached. The model in tests/a14-cpu-power.cpp gives 95 percent. In a14-usb-49 a program gets 80 percent. In a14-usb-54 it gets 83. When another core of the cluster works a little now and then, the cluster never counts as woken, and the average of the last 2 ms hides a core that has only just begun: the model gives 82 percent then. A core that has worked 300 us without a pause now asks for more by itself \(kRunUs\), 95 percent in the model. On battery everything is as before. The new rule has only run in the host test.
- Up to a14-usb-72 a cluster's speed followed its busiest core. Two threads that hand work to each other on two cores each rest half of the time, so the speed fell by a third at every look down to the lowest, 710 MHz \(model in tests/a14-cpu-power.cpp\). That probably explains most of the slow wake-ups in the speed test: 145,320 a second in a14-usb-54, Windows 701,130. GroupRest in A14CpuPower.h now counts for how long nobody worked in a cluster and in both; pauses under 50 us are a handover on its way. Work that leaves no pause keeps its speed and gets the highest, on battery 76 percent of it. Only the host test has run this.
- Bytes 30 \(speeds\) and 31 \(deep rest\) in the header of a14-adsp.bin mark a start that ended within the first 40 s of either. After two such starts that part stays off for one start.
- The Bluetooth driver runs on one thread that is bound to no core. Its UART interrupt is SPI 806.

### Completion criteria {#cpu-completion}

- All 8 cores are online with working timers and IPIs, also after a sleep.

### Current limits {#cpu-limits}

- Against Windows on the same laptop, a14-usb-74 wakes a waiting thread at 23 percent of the rate and gets new memory at 39 percent of the speed \(60 percent with machdep.a14\_fault\_pages=4\). It copies memory at 80 to 91 percent.
- The effect of the clock speeds and the deep rest on battery life is not measured.
- The chip as a whole never enters its deep sleep.

### Next action {#cpu-next_action}

- Compare the battery's rate at rest with a start that has a14-cpu-power=0.

### Evidence {#cpu-evidence}

- `device`: [All 8 cores run \(up=0xff timer=0xff ipi=0xff\). The clock changes have 0 refused.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [A speed test \(not in this repository\) compares with Windows: one core 90 to 96 percent, all cores 101 percent or more. The clock changes have 0 refused, and all 8 cores run again after a sleep of 741 s.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [The clock speeds follow the load and the heat limit with 0 refused changes. All 8 cores run again after a sleep of 775 s.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [The clock speeds of both clusters follow the load \(69660 and 30235 changes, 0 refused\), and the cores use the deep rest. All 8 cores run again after a sleep. 15 minutes without a panic.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [up=0xff timer=0xff ipi=0xff; no core failure after two sleeps.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [up=0xff timer=0xff ipi=0xff; no core failure after a sleep.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- 14 GiB of DRAM at 0x880000000 to 0xbffffffff.
- Fragmented low DRAM between 0x815a0000 and 0xfacfffff.
- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.

### Configuration {#memory-configuration}

- board.toml \[payload.adt\]: owned\_memory\_size 0x380000000, owned\_memory\_excluded\_ranges 512, owned\_memory\_outside\_ranges 64.
- patches/xnu/a14-aperture-below-kernel.patch, a14-installed-memory.patch, a14-gpu-carveout.patch and a14-wifi-memory.patch.

### Procedure {#memory-procedure}

- Run the memory test of docs/linux-build.md in QEMU with 18 GB. Expected: "Yoga pool test: pages=786432 bad=0".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "memory outside the span". Expected: 0 refused.

### Development findings {#memory-findings}

- The drivers that board.toml adds with \[kernel.prelink\] extra\_args take no memory of their own: the linked kernel keeps the whole kernelcache in place, and its file has the same size with and without them \(143310848 bytes on da07a12\). Naming usb.cdc, IOSkywalkFamily and IOSerialFamily as well adds matching rules and no code.
- The kernel owns the 14 GiB bank directly. The physical aperture is placed below the kernel image to make room for it. The bootstrap tables map the first 6 GiB only.
- Free low memory is adopted page by page: 323328 pages, 0 refused. The kernel can therefore not allocate a large contiguous block there. 64 MiB at 0x91800000 are reserved before the VM starts, because the Wi-Fi chip needs contiguous memory below 4 GiB.
- hw.memsize is rounded up to 16 GB, the installed size.
- A 4 KiB process has 512 GiB of address space. XNU reserves 64 to 448 GiB of it for the Apple GPU, so the WebKit web page process finds no 64 GiB block aligned to 64 GiB and stops. a14-gpu-carveout.patch releases the range. The Adreno driver does not use it.
- The Bluetooth driver asks for no contiguous memory and none below 4 GB, because its UART moves bytes through the FIFOs.

### Completion criteria {#memory-completion}

- XNU owns the high bank and adopts the free memory outside it.
- Free memory stays stable during use.

### Current limits {#memory-limits}

- The size and the ranges are those of the 16 GB model.

### Next action {#memory-next_action}

- Record the Yoga memory lines of a run of several hours.

### Evidence {#memory-evidence}

- `device`: [302848 pages adopted, 0 refused.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [306960 pages adopted, 0 refused, 64 MiB reserved for Wi-Fi and 64 MiB for HDMI.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [323328 pages adopted, 0 refused, 64 MiB reserved for Wi-Fi. 5551 MB free after 20 minutes.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- USB-C controllers at 0x0a600000 \(port 0, nearest the hinge\) and 0x0a800000 \(port 1\).
- A USB drive of at least 32 GB.
- Mac-made seeds: an empty ISC container and an empty Data volume \(tools/mac-seeds\).

### Configuration {#storage-configuration}

- Boot argument a14-usb-port=0 or 1 selects the controller. make-usb.ps1 -UsbPort sets it.
- mac-data.bin on the drive holds the saved blocks of the Data volume.
- sysctl kern.a14\_space=1 in Terminal makes macOS count only the space that mac-data.bin has, from the next start on, 0 off again. It is kept on the drive \(byte 41 in the header of a14-adsp.bin\). The default is off. The boot argument a14-space=0 or 1 goes first.
- a14-usb-tune=0 disables the transfer tuning. a14-ephemeral=1 reports the storage as ephemeral.

### Procedure {#storage-procedure}

- Build the host tests and run them: g++ -std=c++20 -pthread -O1 -I package/yoga-usb tests/yoga-data-store.cpp -o /tmp/store &amp;&amp; /tmp/store. Expected: "Data store power loss PASS".
- In an administrator PowerShell run .\\make-usb.ps1 -DiskNumber N. Expected: the script ends with the first 12 digits of the manifest hash.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "Yoga Data". Expected: failed 0, read errors 0.
- Run check-mac-data.ps1 in Windows to check the saved volume. It only reads the drive. It makes a copy on the computer only with -Copy, and keeps one: a copy at every run had filled 85 GB.
- Run backup-mac-data.ps1 -Folder FOLDER in Windows for a copy of the saved volume, and -Restore N to put one back.

### Development findings {#storage-findings}

- The signed System, SystemOS and App volumes are read from a raw image on the exFAT partition. Their signatures and the root hash are checked.
- The Data volume is a seed image plus the changed pages. YogaDataStore.h writes changed pages to free blocks of mac-data.bin and activates them with a new superblock. After a power loss the previous complete state is used.
- A drive whose connection was lost for a moment can lose what it had taken but not yet kept, and no later request says so. A save that sees the connection start again in its course now counts as failed and is written again. Without this the host test with such a drive finds pages of a finished save that are not there.
- The drive used here refuses SYNCHRONIZE CACHE \(sense 5/20/00\). The driver then reports success, as Linux does for such drives, so the last moments before the drive loses power depend on the drive itself. No start so far had to go back to the save before the last one.
- The Data volume is 64 GB and mac-data.bin can be smaller. In the emulator, with a full file, writes of real macOS fail with 'out of memory' while it shows 57 GB free. Files written before stay whole, and after deleting some it goes on. With kern.a14\_space=1 a14-honest-space.patch sets the missing space aside in an empty file before launchd starts. macOS then shows the space that is there and ends with 'no space left'.
- tools/backup-mac-data.ps1 copies the newest save of mac-data.bin in pieces that are stored once, so a further copy takes only what changed. A restore writes to free blocks, reads them back and switches over with one superblock, so the old state counts until the end. Tested with files in place of the drive, with the Data volume of real macOS from the emulator too, and not yet in Windows.
- Time Machine over the network cannot work: com.apple.filesystems.smbfs is not among the kernel's extensions. APFS, disk images and USB mass storage are.
- A page that was written while a save was in progress could keep its old block. Two pages then owned one block. The map is now marked again for the next save, and damaged files are repaired at the start.
- That left one of macOS's own databases damaged for good: the App Intents index of linkd, which runs every Control Center button. linkd crashed at each start, launchd then waited up to 160 s before the next one, and Control Center hung. a14-new-link-index.patch empties the database once, before launchd starts, and linkd fills a new one. A program cannot do it: the sandbox's system policy keeps others out of Daemon Containers.
- Spotlight's search for mail, messages and Siri \(hybridsearchd, a Kuzu database\) crashed in every run that has a report: 44 up to a14-usb-49, always in NodeGroup::append with a table of one column where the row has a second. Its database is empty, and the log beside it \(index.db.wal, 1288 bytes\) makes the first three tables, adds a fourth column to one of them and ends there. Most likely reading that log back gives a table with only the added column. The same patch empties such a log once if it has at most 2048 bytes. On the laptop the log was emptied once \(a14-usb-54\), but the crashes came back with the new database: 3 to 16 in most of the starts from a14-usb-61 to 72. So reading the old log back was not the cause, or not the only one. The same first statements work in Kuzu 0.11.3. report.sh now says where it crashes.
- macOS is told that "/" is the SystemOS volume, a full read-only image without an APFS role. Installer then refused every package for the whole system \("can't be installed on this computer"\). a14-system-volume.patch and A14SystemVolume.cpp give that volume the root volume's role in the registry, and "/" reports the size and the free space of the Data volume, as on a Mac, where both are in one container.
- Compared in QEMU with real macOS and the command installer: without the patch "/" is locked and no system volume \(isROSVSystemVolume 0\), 138 MB free, "Error trying to locate volume at /". With it isROSVSystemVolume is 1, Installer sees 68 GB free, accepts the volume, and installd installs a small test package to the end \(files, its postinstall script, receipt\). PassMark's package has not been tried.
- Saves start at 16 MiB of changed pages and writers wait at 32 MiB. With larger limits one save took 11 s, and Control Center stopped responding while the audio server waited for it.
- Each fallback of the touchpad and each new choice for the right click is a line in the log, and the touchpad's line counts palms. Nothing else of the touchpad's goes to the drive.
- The power button \(package/yoga-usb/A14PowerButton.cpp\) reads one register of a PMIC. It uses no USB transfer and no file on the drive.
- Dropping the controller's receive threshold \(GRXTHRCFG\) raises 64 KiB reads from 93 to 184 MB/s. package/yoga-usb/A14UsbTune.h measures each setting at the start and keeps those that help.
- With hw.ephemeral\_storage=1 usermanagerd aborts at every request and the login takes 20 s longer. a14-kept-data.patch reports 0 when mac-data.bin is present.
- The Yoga Slim 7x starts from the controller at 0x0a000000. On the A14 that controller feeds the HDMI bridge.
- The Bluetooth firmware is read from the Data volume, below /private/var/ngpu/firmware/qca, once that volume is there. Nothing is written.
- The Bluetooth connection lines go to the same boot log on the USB drive, at most 600 in a start, and one more for each pause of the searches and for each LE link that macOS opens.
- tools/deploy-usb-root.ps1 copies the video decoder's two firmware files from Windows into a14-video.bin, a file in one piece like a14-adsp.bin, and writes its first sector into bytes 64 to 71 of the header of a14-adsp.bin \(0 when there is none\). a14\_drive\_file\(\) in YogaUsbTransport.cpp reads such a file for another driver in blocks of 4096 bytes, at most 16 in one read. No boot argument is needed for it.
- The video decoder's stage 2 test reads the first file of a14-video.bin that the secure firmware takes, whole, into memory \(2.3 MB\) with a14\_drive\_file\(\) and checks its CRC before any of it is used. It writes nothing to the drive but its mark \(byte 32\).
- Bit 7 of the video test's mark \(byte 32\) asks for the test where it does not run by itself. tools/deploy-usb-root.ps1 writes 0 there, and the test keeps the bit when it counts its starts.
- The video decoder's test says its lines again in the log \("A14 video: again N:"\) 45 and 90 s after it ended and then every 5 minutes: the saved log of a start keeps its first and last megabyte only, and in a14-usb-54 the test's 20 s fell between them. The lines are kept in 3 KiB of the kernel's memory, not on the drive.
- When the video decoder's program says ready, the test sends it two messages through the shared queues in memory \(A14VideoTalk.h\). Nothing of that is read from or written to the drive.
- The video decoder's test in a14-usb-61 read its firmware file whole from the drive again and its repeated lines \(again 7, again 8\) were in the saved log, so the repeat does what it was made for.
- The video test's mark \(byte 32\) now stops the test after one start that did not complete with it, not two.
- The video test keeps 6 KiB of its own log lines in memory for the repeats \(it was 3 KiB\). Nothing more is read from or written to the drive.
- a14-usb-70v read the video decoder's firmware file whole from the drive and cleared its mark after the test, as before.
- The memory that the video decoder's program shares with this processor grows from 3 MiB and two pages to 4 MiB during the test. It is plain memory of macOS, given back when the test ends; the drive is not involved.

### Completion criteria {#storage-completion}

- The signed volumes mount from USB.
- Files and settings are present after a restart.

### Current limits {#storage-limits}

- The internal NVMe is not used by the kernel in this repository.
- The USB-A port cannot hold the boot drive.
- Free space for macOS is the free space of the USB drive, at most 64 GB. macOS shows 64 GB in any case unless kern.a14\_space is 1.
- What was written after the last save is lost when the power goes, at most about 5 seconds and what macOS itself still held back.

### Next action {#storage-next_action}

- Measure the save time on a USB SSD.

### Evidence {#storage-evidence}

- `device`: [3228 saves to the USB drive with 0 failures and 0 read errors, 40 ms on average.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [2772 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [linkd runs from 25 s until the shutdown after its index was emptied. 3453 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [2435 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [1720 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [2674 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [1342 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [1208 saves to the USB drive with 0 failures and 0 read errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [2194 saves in 8.5 minutes, 0 failed, 24 ms on average, 2.7 s at most.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [Volumes mounted from USB. 3496 saves, 0 failed, 43 ms on average, 2.8 s at most.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer, 1920x1200.
- Panel Samsung ATNA40CT06, 14.0 inch, on DisplayPort controller 3 \(0x0aea0200\).
- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.

### Configuration {#display-configuration}

- GopFramebuffer, built by scripts/build-yoga-display.py.
- board.toml \[adt.product.u32\]: partially-occluded-display, has-round-cornered-mac-display and artwork-device-subtype are 0.
- a14-backlight=1 enables brightness, 2 only reads the panel, 0 disables it.
- a14-shift=0 stops the pixel shift of the panel, 2 moves the picture at every chance for the display test. It is on without the argument.

### Procedure {#display-procedure}

- Run the display test of docs/linux-build.md in QEMU. Expected: "Yoga swap test: pictures PASS".
- Run python3 tests/yoga-picture.py SCREEN.ppm on the QEMU screenshot. Expected: 0 wrong pixels.
- g++ -std=c++20 -I package/yoga-usb tests/a14-surface-lock.cpp -o /tmp/t &amp;&amp; /tmp/t. Expected: "24 checks passed".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "Yoga FB rate".

### Development findings {#display-findings}

- The power button is one more file in scripts/build-yoga-display.py \(area power\). It shares nothing with this area.
- A new wallpaper takes 3 to 5 s per picture, and Settings does not answer meanwhile: macOS decodes the 6016x6016 HEVC pictures on the CPU, because this port has no driver for the chip's video decoder. It works through every picture that was clicked. In a14-usb-45 four pictures took 28 s. Later in the same start a picture appeared in 0.3 s, probably from the cache of macOS.
- The built-in panel and the HDMI screen are two separate displays for WindowServer. YogaDisplay.cpp starts the HDMI driver after the panel \(see the hdmi area\).
- Scanout uses the framebuffer that UEFI set up. YogaPresenter.h copies each WindowServer picture to it with four threads after the GPU has finished. A copy takes 3 ms.
- On a Mac, IOSurfaceLock waits until the GPU has finished the picture: IOSurface::lockSurface asks the device caches that Apple's GPU driver attaches to a surface. The driver here attaches none, so a program could copy a picture that the GPU still drew. QuartzCore's IOSurfaceDataProvider::copy\_data locks and copies at once, and flash photos of Photo Booth in a14-usb-67 were black above a line that has the edges of two triangles drawn one after the other. Now the kernel calls A14SurfaceLock.h before each lock. It waits for the GPU's jobs that write this surface, at most 250 ms \(50 ms if a job does not say what it writes\). "A14 surface lock" lines count the waits and name the programs that waited 1 ms or more. Read from macOS's code. The decision to wait is tested on the host, and the display test finds a surface by a program's number in QEMU \("A14 surface lock test"\). In a14-usb-68 every flash photo was whole. The price there: with the camera running in a browser one thread waited 10 to 25 percent of its time, 10988 of 11263 waits for jobs that did not say in full what they write. In a14-usb-70 all 193 of them were submissions with more than the 40 buffers that a list holds. The Metal driver now lists the written buffers first, and a job whose written ones are all listed is waited for only when the picture is among them. "spared" in the log counts the locks where that left a job out. Tested on the host only.
- Copies start in step with the panel refresh, so moving windows show no tearing. Since the cores change their clocks \(a14-usb-46\), 1 to 4 pictures in 1000 overtook the reader, because A14Beam.h expected copies as slow as the last ones. It now remembers the fastest for longer. A picture of the panel's own size \(the largest text\) is copied in 0.4 to 0.9 ms, which leaves about 0.5 ms per refresh to begin. Kernel sleeps may end 1 ms late, so in a14-usb-70 a third of those pictures missed it, up to four refreshes in a row, and waited 42 ms on average: the desktop dropped frames until another text size was chosen. The sleep is an exact one now, and when sleeps still end late it stops early and the rest is watched. The host test has this case and fails with the old code. In a14-usb-71 no picture of the panel's own size misses its refresh.
- A14Shift.h moves the picture on the panel by one pixel about every three minutes, within two pixels of its place, against uneven wear of the OLED. It waits until half of 1536 points of the picture changed within a quarter of a second \(a quarter of them after two minutes\), or for a picture after a black screen. The pixels are the same as without it, except that up to two rows and columns at an edge are repeated. The display test passes in QEMU with it. In a14-usb-48, with an older rule, the log has two moves in 17 minutes, because the driver waited up to 679 s for a suitable picture. The rule here is in every image since then.
- WindowServer renders in Metal format 550. The Metal bundle stores it as BGRA8, because BGR10A2 has 2 bits of alpha and shows steps in shadows.
- A scaled display mode makes WindowServer render at another size and expects the hardware to scale. A14Scale.h scales in the copy threads with bilinear filtering.
- The OS profile describes a MacBook Pro with a camera housing. All three product values above must be 0 to remove the housing and the area reserved for it.
- The account addon has a display override for vendor 610, product 756e6b6e, which offers 1280x798, 1440x898 and 1600x998 points at two pixels per point.
- Brightness is set in the panel's DPCD registers over the AUX channel. A14Backlight.cpp publishes an AppleARMBacklight. The nits values are the panel specification.
- The Bluetooth driver starts from the display driver, after Wi-Fi. The display test passes in QEMU with it on.
- The video decoder's first test starts from the display driver, after the camera's. It waits 110 s in a thread of its own and draws nothing.

### Completion criteria {#display-completion}

- Kernel text and the desktop show with the right colors.
- Brightness changes with the slider and the keys.
- All text sizes fill the panel.

### Current limits {#display-limits}

- The panel runs at the refresh rate and resolution of UEFI.
- Each picture is copied. Direct scanout is not implemented.

### Next action {#display-next_action}

- Program the display controller so that it reads WindowServer's surface directly.

### Evidence {#display-evidence}

- `device`: [The desktop runs for 14 minutes on the panel, and the pixel shift moves the picture.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The desktop runs for 24 minutes, before and after a sleep of 741 s. The speed test counts 60 pictures a second with 0 late.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [The desktop runs with the pixel shift \(positions -2,0 and -1,0\).](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [macOS starts to the desktop on the built-in panel.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [macOS starts to the desktop on the built-in panel.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [macOS starts to the desktop on the built-in panel, and the brightness changes without errors.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [macOS starts to the desktop on the built-in panel and on an HDMI screen.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [macOS starts to the desktop on the built-in panel and on an HDMI screen.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Desktop on the panel, brightness level set without a fault, up to 55 pictures per second.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Keyboard: HID over I2C on i2c8, address 0x15, GPIO 67.
- Touchpad: PixArt 093A:3011, HID over I2C on i2c0, address 0x15, GPIO 3.
- Lid switch: GPIO 92.
- Keyboard light: feature report 0x5a of the keyboard, d0 8f 01 to start and ba c5 c4 with a level of 0 to 3, always with all 64 bytes of the report, measured under Linux on a UX3407QA by brittosaji19/asus-zenbook-a14-linux \(fixes/fnkeys\).

### Configuration {#input-configuration}

- a14-input=1 enables the driver, 2 runs the simulated devices for QEMU, 0 disables it.
- a14-keyboard-light=0 leaves the keyboard's light alone, and F4 is F4. Without the argument it is on.
- Both buses run at 400 kHz in FIFO mode. A report is read while the interrupt pin is low.

### Procedure {#input-procedure}

- g++ -std=c++20 -I package/yoga-usb tests/a14-input.cpp -o /tmp/a14-input &amp;&amp; /tmp/a14-input. Expected: "A14 touchpad PASS".
- g++ -std=c++20 -I package/yoga-usb tests/a14-key-light.cpp -o /tmp/a14-key-light &amp;&amp; /tmp/a14-key-light. Expected: "A14 key light PASS".
- Run the input test of docs/linux-build.md in QEMU. Expected: "A14 input test: clicks PASS".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- If the pointer does not follow, press Ctrl+Alt+T. The touchpad then works as a mouse.

### Development findings {#input-findings}

- The power button \(area power\) asks for a tap of the left Shift key, because macOS turns the screen on only for an event of an input device. The keyboard's thread sends it between the keyboard's own reports, never while a key is held, and a report of the keyboard ends it early. It does not count as typing for the touchpad.
- The touchpad reports five contacts, 3912 by 2383 units over 124 by 76 mm. Feature report 3 selects the touchpad mode.
- macOS 27.3 has no kernel personality for generic keyboards and mice, because DriverKit serves them. The driver adds a personality that matches IOHIDEventDriver to its two devices.
- The touchpad is published as a Magic Trackpad 2 \(05AC:0281\) with a button. AppleMultitouchTrackpadHIDEventDriver takes it. Its settings are read at run time from the ones Apple has for an external trackpad.
- With HSTouchHIDService set, that driver posts pointer events only from reports with ID 2, while the frames have ID 0x31. A mouse device next to the trackpad therefore sends the button and the motion while it is pressed.
- A press must not look like a tap. The touch continues through the press and lasts at least 0.5 s.
- The driver changes to mouse mode when macOS does not request trackpad frames, or when the pointer does not follow three strokes. It then tries the trackpad again up to five times, after 20 s, 80 s, 5 min, 21 min and 85 min. a14-usb-42 fell back once, and a single second try could have cost the gestures for the rest of a start.
- macOS does not decide which button a press is, because the button does not come from the frames. The driver reads the choices of Settings &gt; Trackpad \(TrackpadRightClick and TrackpadCornerSecondaryClick in TrackpadUserPreferences\) from the trackpad's own service, where the recognizer in hidd \(MultitouchHID\) keeps them, before each press. A thumb more than 25 mm below the other fingers is no second finger, so a press with the thumb while another finger points is a left click.
- Apple's recognizer \(MultitouchHID.plugin of 27.3\) was run on this driver's frames in QEMU with real macOS: a test program in WindowServer's place loads the plug-in and prints its events. Recognized: pointer, scrolling, the start of momentum, two-finger pinch and rotation, the swipe from the right edge, swipes with three and four fingers in all directions, smart zoom, the three-finger tap, tap to click with one finger, a right click for a tap with two, and three-finger drag. The recognizer holds a two-finger tap back for 0.3 s, to see whether a second one makes it a smart zoom. It counts that in 25 ms timers, which take seconds in QEMU, so a test there has to rest between taps.
- The recognizer takes each finger's kind \(thumb, index and so on\) from the trackpad, which the pad does not send. Without a thumb four fingers that pinch were a cancelled swipe, and two fingers beside a resting thumb moved the pointer instead of scrolling. The driver now finds the thumb by its place in the hand \(thumbOf in A14Touchpad.h\). With it the same run passes for pinches with four and five fingers, scrolling and pointing beside the thumb, and for fingers that land one after another.
- The contact size is a constant, because the pad's own is not known. The recognizer accepted taps, scrolling and pointing at every size from 20 to 125, so it stays at 20.
- The pad drops its confidence bit for a contact that it takes for a palm. When it had reported a finger first, the contact ended for macOS after a few frames, which is a tap and so a click. Such a touch now stays down until it is too old for a tap. The log counts them as palms=. How often the pad does that is not known.
- Palms that brush the pad while someone types clicked \(a14-usb-61 and 65 on the laptop\). The pad marked none of them as a palm \(palms=0 in 35 minutes\), and macOS cannot hold back the click, because it comes from this driver's mouse. TypingGuard in A14Touchpad.h ignores contacts that land, and presses that begin, within 0.5 s of a key while someone types \(0.2 s after a single key\). Keys with control, alt or command do not count. It gets the time of the last key and nothing else about it. The log counts them as while typing=contacts/presses.
- The top row sends report 0x5a on usage page 0xff31. A14TopRow.h translates it to volume and brightness keys.
- macOS 27.3 takes a HID device with Apple's vendor ID, Built-In and the usage ff00:0f for its keyboard light \(corebrightnessd, CoreBrightness\). A14KeyLight.h publishes one. macOS then has the slider and the dimming, without a change to macOS. a14-usb-44 on the laptop: the slider and its picture appear, and every level reaches the driver.
- In a14-usb-44 the keyboard took 28 light commands without an error and the light never changed. They had 16 bytes, while its map declares 64 for report 0x5a, and both Linux drivers for this model send 64. With all 64 bytes the light works, with F4 and with the slider \(a14-usb-45\).
- CoreBrightness reports a new brightness to the slider and the keys only when the value for the device changes. With three values, 13 of the 16 steps changed nothing and each press started from the old step. The device now has 1025 values.
- The light has only off and three levels. The controller that runs the fan has a command for it with a value from 0 to 255 \(ACPI, WMNB 0x00050021, ECCW 2, 0x82\), of which the firmware uses 0, 85, 170 and 255. a14-usb-46 sent it the values in between. It took every one and the light did not change, so the driver no longer sends them.
- macOS has a brighter and a dimmer key for that light, usages ff:08 and ff:09, and no key that goes from level to level. F4 therefore presses them until macOS has set the next level, and sets the level itself when macOS does not answer. fn and F4 is F4.
- The light would stay on in a sleep, because the keyboard keeps its power. A14Sleep.cpp has it turned off before and on again after a wake by the lid, a key or a touch.
- Key reports are never logged.
- Bluetooth mice and keyboards do not pass through the built-in input driver. The input test passes in QEMU with the Bluetooth driver on.
- The video decoder's test and the power button \(area power\) are more files in scripts/build-yoga-display.py. They use no key, touch or pointer path.

### Completion criteria {#input-completion}

- The keyboard, the top row, the pointer, clicks, dragging and two-finger scrolling work.

### Current limits {#input-limits}

- The keyboard light has three visible levels.
- Other touchpad models of this laptop \(Linux names an ELAN one\) are not supported.

### Next action {#input-next_action}

- Test the keyboard light after a sleep.

### Evidence {#input-evidence}

- `device`: [Keyboard and touchpad start at the first try with 0 faults.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The keyboard light changes its level with F4, turns off for the sleep and has its level back after it \(level=2, failed=0\). A key ends the sleep.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [The controller takes the exact values of the keyboard light \(failed=0\). The light has three visible levels. The keyboard and the touchpad start at the first try.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [The keyboard light follows F4 and the slider of macOS. The log has its reports taken with failed=0. The keyboard and the touchpad start at the first try.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [The keyboard and the touchpad start at the first try. 28 levels for the keyboard light are sent with failed=0. The light stays off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [The keyboard and the touchpad start at the first try. A key wakes the laptop.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The keyboard and the touchpad start at the first try. After 41 s the driver changed the touchpad to its mouse mode, because the pointer did not follow. The cause is not established.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Touchpad runs as a trackpad with 0 refused frames, 115 strokes followed and 24 presses.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## GPU {#gpu}

`device-verified`

Components: `Adreno740`, `AdrenoMetal`, `ArmSmmu4K`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Adreno X1-45, chip ID 0x43030c00, GMEM 1.5 MiB.
- gen71500\_gmu.bin and gen71500\_sqe.fw from linux-firmware, ZAP shader qcdxkmsucpurwa.mbn from the laptop's Windows \(proprietary-files.txt\).
- Linux a6xx\_catalog.c, a6xx\_gmu.c, gpucc-x1p42100.c and purwa.dtsi. Mesa for the shader compiler.

### Configuration {#gpu-configuration}

- board.toml \[adt.chosen.yoga-gpu.u32\] has the register ranges, interrupts and stream IDs.
- yoga-gpu-live=1, gpu-metal=1 and gpu-addon=1 start the GPU and publish it. a14-gpu-mhz=N limits the clock. a14-gpu-careful=0 brings back the quick way to the highest clock of a14-usb-58 and before. a14-gpu-tiles=0 draws large colour passes straight into memory, as up to a14-usb-49.
- NativeMetal is the Metal driver, built by tools/build-gpu-addon.py. The AdrenoMetal component supplies the kernel interface.

### Procedure {#gpu-procedure}

- Build the Metal bundle as in docs/linux-build.md\#the-metal-bundle-gpu-addon.
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 GPU check". Expected: wrong=0 for each format.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 GPU clock". Expected: failed=0.
- Read https://unixnu.com/porting/gpu and https://github.com/UniXNU/LLM-Docs before changing GPU code.

### Development findings {#gpu-findings}

- No graphics driver is among the drivers that board.toml adds with \[kernel.prelink\] extra\_args, nor in the rules of usb.cdc, IOSkywalkFamily and IOSerialFamily, and the GPU's own drivers link as before.
- X1-45 uses the A7xx gen 2 tables of X1-85 \(a740\_hwcg, a730\_protect\). It differs in firmware, gmu\_chipid 0x70f0000, gmu\_cgc\_mode 0x20222 and GMEM size.
- gpucc-x1p42100.c has no clock at 0x7000 and keeps 0x93a4 and 0x900c always on. The start sequence enables those two first.
- Bandwidth votes must include the BCM port width from the command DB and vote average and peak, as Linux does in a6xx\_gmu\_rpmh\_bw\_votes\_init. With the votes of the base port the GPU was busy in every sample at 20 jobs per second. With the right ones it was busy 14 percent of the time.
- The clock limit is read from the speed bin at 0x221c8119, bits 7 to 15. The driver changes between 550, 825 and 1107 MHz by load and temperature. Adaptive clock distribution is off.
- In a14-usb-54 the GPU ran at 1107 MHz for 54 percent of 100 s in which it was busy 5 percent: after a quiet moment one job of 2.4 ms led to half a second of the highest clock. It now goes there only when 30 percent of 48 ms or a whole 16 ms are busy at 825 MHz. A model of that use \(tests/a14-gpu-clock.cpp\) falls from 53 to 0 percent. It has run on the laptop since, and the effect of this change alone is not measured.
- In a14-usb-46 the GPU ran at 825 MHz for 81 percent of 100 s in which it was busy 1 percent, because any work ended the low clock. It now goes to 550 MHz when it was busy less than 6 percent of half a second, and leaves it at 12 percent. In a14-usb-49 the low clock has 72 to 100 percent of the time in the quiet parts of the run and 0 percent under GPU load.
- In a14-usb-49 the GPU stayed at 1107 MHz for over 200 s with 20 percent of work, because only looks under 12 percent led down. It now goes to 825 MHz when half a second at the top clock had less than 21 percent. The new rule has only run in the host test.
- The GPU temperature sensor is on tsens2. tsens3 is off on this chip.
- Safari's GPU process may map GPU drivers from /System/Library/Extensions only. a14-safari-gpu.patch lets it and replayd map the bundle in /Library/GPUBundles.
- Depth and stencil textures with mip levels are one TILE6\_3 surface per level. The Weather app needs them.
- For OpenGL the viewport must map depths once. The base bundle did it twice, and Chess then read a wrong depth for each click.
- Colour passes over more than 4 tiles went straight into memory, which held see-through layers at 42 percent of Windows. Measured on a14-usb-49 in GPixel/s for 1, 3, 8 and many layers: 6.2, 8.2, 9.2, 9.9, through tile memory 9.9, 16.8, 21.9, 26.2. Depth passes with many vertices lose by it \(triangles 678 to 82 M/s\). So a pass with one colour target, no depth, no load, at most 256 draws and 1024 vertices now uses tile memory. The rule has only run in the driver's test program. a14-gpu-tiles=0 turns it off.
- UBWC on a14-usb-49: see-through layers 9.9 to 17.1 GPixel/s, single objects 896 to 1218 thousand/s, a 3D scene 258 to 225 pictures/s. The pictures were the same.
- Two photos of Photo Booth in a14-usb-65 \(1440x960\) are black above a line that no block of the GPU explains: 406 rows in one, 576 to 608 in the other, with steps inside a row. That is what a copy looks like that the CPU makes row by row, left to right, while the GPU still draws. a14-usb-67 made getBytes: wait for the jobs that use the texture and look again after the copy. Photos without the flash were whole after that, photos with the flash were not, and getBytes: logged nothing. The rest is IOSurfaceLock, which did not wait for the GPU \(area display, A14SurfaceLock.h\). tools/gpu-check takes out 36 white pictures of that size and counts the incomplete ones.
- scripts/build-yoga-adreno.py changes its copy of NativeAdrenoSubmit.cpp: native\_adreno\_surface\_fence says why a job's list of writes is incomplete, and leaves a job out whose written buffers are all listed \(bit 7 of the reasons, set by the Metal driver since tools/build-gpu-addon.py list\_written\_buffers\_first\) when the picture is not one of them. The backend's own tests pass with it.
- Videos of Photo Booth came out green in a14-usb-65 and a14-usb-67. Core Image names the program that writes a 4:2:0 picture after all of its steps \(ci\_ci\_combine\_420\_affine\_colormatrix\_...\), here 397 characters. The driver's list of a library's functions had room for 255, so newFunctionWithName: found nothing, for each picture. The list now keeps names whole. On the host, a library with a name of that length lists it whole and compiles it. In a14-usb-68 the videos of Photo Booth have the right colours. The driver logs functions that a library does not have \("no such function"\), and still logs those that fail \("lost"\). tools/gpu-check renders into 4:2:0 pictures at each start.
- The Metal bundle ran Apple's shader compiler inside each program that brings its shaders as source. That compiler crashes on some sources \(libGPUCompilerImplLazy, address 8\) and took the program along: tools/gpu-check twice in each start, and the speed test on a14-usb-48. With a thread limit in the compile options the bundle always left the work to Apple's compiler service, and the same speed test passed. Now every source goes to the service first. WindowServer and programs that cannot reach the service compile inside as before, NATIVE\_METAL\_COMPILE\_INSIDE=1 brings that back for one program.
- The video decoder's test reads its firmware file with a14\_drive\_file\(\) in YogaUsbTransport.cpp. It uses none of the GPU's memory, clocks or registers.

### Completion criteria {#gpu-completion}

- GMU, SMMU, ZAP and SQE start without a fault.
- WindowServer, Safari and Metal applications render on the GPU.

### Current limits {#gpu-limits}

- UBWC compression is off, although tools/gpu-check passes with it.
- tools/gpu-check stops in Apple's shader compiler before it reaches the depth levels, so these are not checked pixel by pixel.
- Heaps refuse depth textures with mip levels.
- Hardware video decoding is not implemented.

### Next action {#gpu-next_action}

- Run the speed test with the tile rule on the laptop, then decide about UBWC for pictures without depth.

### Evidence {#gpu-evidence}

- `device`: [The GPU clock follows the load with 0 failed changes, from 550 to 1107 MHz.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The GPU tests of the speed test against Windows on the same laptop: calculation 101 percent, a 3D scene 100 percent, transparent layers 42 percent.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [The desktop runs on the GPU for 17 minutes, before and after a sleep of 775 s.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [WindowServer renders on the GPU at up to 1107 MHz with 0 failed clock changes. The temperature comes from the shared sensor code.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [WindowServer renders on the GPU at up to 1107 MHz with 0 failed clock changes in 8 minutes.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `device`: [WindowServer renders on the GPU at 550, 825 and 1107 MHz with 0 failed clock changes. gpu-check finds 0 wrong pixels in 4 formats and Core Image.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- WCN6855 hw2.1 \(17cb:1103\) on PCIe4.
- amss.bin, m3.bin, board-2.bin and regdb.bin of ath11k/WCN6855/hw2.0 from linux-firmware \(proprietary-files.txt\).
- ath11k of Linux 7.0.14 on UniXNU/Ath12kWifi.

### Configuration {#network-configuration}

- wifi=0 disables the driver, 1 only reads the hardware state, 3 runs the QEMU self-test. log-wifi=1 logs the start of the chip. wifi-aj=3 leaves out the messages to macOS that en0 is there and that Wi-Fi is available.
- The addon installs the firmware, wpa\_supplicant and unixnu-absentd.

### Procedure {#network-procedure}

- Build the module and the addon as in docs/linux-build.md\#wi-fi.
- Start QEMU with wifi=3. Expected: "A14 wifi: self-test" and a running system.
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Choose a network in the menu bar. Expected: an address within a few seconds.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 wifi".

### Development findings {#network-findings}

- /Library/Application Support/UniXNU/report.sh, started by hand in Terminal at the end of a test, collects what macOS's own logs say about the graphics driver, Photo Booth, the camera, crashes and sleep. session.sh prints it into the kernel's log, which the USB drive keeps. It works on the laptop \(a14-usb-65 to 68\), but from the second run on it could not delete the marker that session.sh had made as root, and could say Done too early. Now the report makes the marker and session.sh takes it away. Two runs in a row passed on Linux with root and a user, not yet in macOS. It now also says where each program crashed \(names and offsets of the last calls, equal ones once\), what Spotlight's search says about its database, and the sizes of a second screen. session.sh runs its graphics checks and reads macOS's logs only in the first start with a new kernel or graphics driver, no longer in every start and for an hour after it, and switches off com.apple.prngseedd, which launchd started every 10 seconds because it needs a Secure Enclave. tests/a14-session.py passes with simulated macOS programs.
- The power button is one more file in scripts/build-yoga-display.py \(area power\). It shares nothing with this area.
- board-2.bin has the calibration of this laptop under the variant UX3407Q. Linux reads the variant from the device tree. This driver sets it itself.
- The chip needs 64 MiB of contiguous memory below 4 GiB \(see the memory area\).
- Pin 214 switches the 3.3 V supply. The bit that keeps the pin from the sensor processor must stay set, or the PCIe link stays down.
- Firmware 3.6510.45 did not reach mission mode when interrupts were set up after the start. Firmware 3.6510.41 with interrupts set up before the start does. Which change is required was not tested separately.
- en0 and the chip must use one MAC address. With two, the router does not answer DHCP.
- A scan inside a join blocked the only worker thread of ath11k for up to 20 s. The driver now repeats the request later.
- The kernel does not start wifip2pd \(deny-exec\). airportd waits for it, so unixnu-absentd answers in its place and refuses each client.
- The Wi-Fi driver tells the Bluetooth driver when it runs or has given up. The order of its own power steps is unchanged.
- The video decoder's test is built by scripts/build-yoga-display.py next to the Wi-Fi driver and shares nothing with it.
- In a14-usb-48 the chip's firmware crashed in a sleep of 775 s with the radio on \(MHI\_CB\_EE\_RDDM, seen at the wake\). In sleeps of 9 and 46 s it did not. Most likely the frames that nobody took were the cause. The radio now goes off before a sleep and on after it, and macOS joins again.
- After that crash scans worked but no join did. ath11k's reset and mac80211's restart wait for each other. One thread runs both here, so the waits ran out, the restart failed, and the transmit queues stayed stopped. scripts/build-a14-wifi.py now has the restart begin when the new firmware runs, and every start of the radio opens the queues. In a14-usb-49 the new firmware ran 44 s after the wake, and Wi-Fi joined the network 65 s after the wake.
- In a14-usb-49 the radio was not off when the laptop slept, and the firmware crashed again. Leaving a network took 5 s in every version: the work that sends the last frame does not start while mutexes are held, and the caller held them while it waited for that frame. The caller now runs that work itself.
- The restart after that crash worked \(a new join took 0.6 s\), but began 42 s after the wake, because each command to the dead firmware waited 3 s. They now fail at once. Until then macOS could not join the saved network.
- macOS did not join again by itself after a link that was reported as left. The driver now reports it as lost, after the wake and once the radio is on.
- After a start and after a wake macOS did not join the saved network by itself \(a14-usb-41 to 54\), although auto-join was on for it. airportd makes its record of en0 once, at its own start at 17 s, and asks the driver for that. The radio comes at 39 s, so that failed \("BSD driver init failed for en0", later "Null device node: 'en0'"\), and airportd heard no event of the driver until the next start. The "available" event \(55\) that a14-usb-54 sent was therefore lost. The driver now posts KEV\_DL\_IF\_ATTACHED for en0 once the radio is there, then "not available" and "available": airportd acts on a change only. Read in macOS's logs of a14-usb-54 and in airportd of 26C5035r.

### Completion criteria {#network-completion}

- Wi-Fi scans, joins a network and gets an address.
- Safari and the App Store load data.

### Current limits {#network-limits}

- Speed, range and roaming are not measured.
- The restart of the radio right after a crash of its firmware has not been needed since a14-usb-51.

### Next action {#network-next_action}

- Measure the throughput with iperf3 at a fixed distance.

### Evidence {#network-evidence}

- `device`: [The firmware of the Wi-Fi chip runs 39.7 s after the kernel.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [Wi-Fi recovers after a crash of the firmware in a sleep of 741 s: the firmware runs again 44 s after the wake and the chip joins the network 65 s after it.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [Wi-Fi joins a network and works until the sleep. After 775 s of sleep its firmware reports a crash \(MHI\_CB\_EE\_RDDM\), and Wi-Fi stays off until a restart.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [Wi-Fi reaches mission mode and joins a network.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [Wi-Fi reaches mission mode and joins a network.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [Wi-Fi reaches mission mode and joins a network.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [Wi-Fi reaches mission mode and joins a network with Bluetooth running.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [Wi-Fi reaches mission mode and joins a network with the camera, fan and USB changes in the image.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Wi-Fi associates and transfers packets with the HDMI screen connected.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [PCIe link gen 3 x1, firmware in mission mode, 18 networks found, association and packet transfer.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- Linux device trees hamoa.dtsi, purwa.dtsi and x1-asus-zenbook-a14.dtsi.

### Configuration {#cellular-configuration}

- None.

### Procedure {#cellular-procedure}

- None.

### Development findings {#cellular-findings}

- The board device tree has no modem.

### Completion criteria {#cellular-completion}

- Not applicable.

### Current limits {#cellular-limits}

- The UX3407QA has no modem.

### Next action {#cellular-next_action}

- None.

### Evidence {#cellular-evidence}

- `source`: [The board device tree has no modem node.](https://github.com/torvalds/linux/blob/v7.0/arch/arm64/boot/dts/qcom/x1-asus-zenbook-a14.dtsi)

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- Audio processor firmware qcadsp8380.mbn and adsp\_dtbs.elf from the laptop's Windows \(proprietary-files.txt\).
- Two speaker amplifiers on SoundWire swr0.
- WCD9385 headphone codec on swr1 and swr2, reset by GPIO 191.
- Two digital microphones on LPASS pins 6 and 7.

### Configuration {#audio-configuration}

- a14-audio=1 enables sound, 0 disables it.
- tools/silent-output is the AudioServerPlugIn. It passes samples to A14SoundService.cpp.

### Procedure {#audio-procedure}

- Build the plug-in as in docs/linux-build.md\#sound-output.
- for t in speakers headphones sound-player sound-recorder; do g++ -std=c++20 -pthread -I package/yoga-usb -I tests tests/a14-$t.cpp -o /tmp/$t &amp;&amp; /tmp/$t; done. Expected: PASS for each.
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 audio".

### Development findings {#audio-findings}

- session.sh lists the sound outputs in the log \("A14 account: sound"\) only in the first start with a new kernel or graphics driver, not in every start.
- The firmware that UEFI leaves running is a small image. The driver stops it, loads the full one and connects over GLINK. The connection is ready 1.6 s after the kernel starts.
- Without a sound output Safari plays no video, because CMAudioDeviceClockCreate fails with -101.
- The plug-in amplifies by up to 9 dB for the speakers and limits the peaks to the level that Linux allows.
- The driver switches between speakers and headphones when the jack reports a change.
- The microphones recorded digital silence in a14-usb-38. The device tree feeds them from MIC BIAS1 of the headphone codec, which that image left off. With MIC BIAS1 on, a14-usb-39 records.
- A screen at the HDMI socket that takes sound is a third device of the plug-in, there only while the screen is. A14HdmiSound.h has its own way through the audio processor, to DisplayPort controller 2, and sets it up when something plays to it for the first time. The speakers and headphones do not change.
- The addon can carry macOS's changed bluetoothd, which Bluetooth sound needs. It does not touch the sound output of the speakers.

### Completion criteria {#audio-completion}

- Speakers and headphones play, also after a sleep.
- Built-in and headset microphones record.

### Current limits {#audio-limits}

- The headset microphone is detected. Its recording is not tested.
- No sound was heard over HDMI. Sound over Bluetooth ran with a simulated headset in QEMU only.

### Next action {#audio-next_action}

- Record with a headset microphone and compare it with the built-in ones.

### Evidence {#audio-evidence}

- `device`: [The speakers and the microphones run, and the sound link comes up at the first try.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The link to the audio processor comes up and the speakers play in 3 separate runs.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [The link to the audio processor comes up and the speakers play in 4 separate runs.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [The link to the audio processor comes up and macOS gets the speakers.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [The link to the audio processor comes up with the USB-C port messages on it, and macOS gets the speakers.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The built-in microphones record, loudest 7209 of 32768 without a gap. Headphones and speakers play, also after two sleeps.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [Speakers and headphones play with at most 3 gaps and 0 dropped pieces per run. The jack is detected. The microphone test records silence.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## usb-ports {#usb-ports}

`device-verified`

### Hardware and dependencies {#usb-ports-inputs}

- USB-A: controller 0x0a400000 with two USB 2 and two USB 3 ports.
- Second USB-C port: controller 0x0a800000.
- Linux dwc3-qcom.c, phy-snps-eusb2.c, phy-qcom-qmp-usb.c and gcc-x1e80100.c.
- package/a14-ports/usb-xhci-26C5035r.json from UniXNU-sheng, the class layout of Apple's driver.

### Configuration {#usb-ports-configuration}

- a14-ports=0 disables both ports, 2 runs the QEMU test. They start about 20 s after the boot drive.
- sysctl kern.a14\_usb3=1 in Terminal turns USB 3 on for the second USB-C port from the next start on, 0 off again. It is kept on the drive. The default is off.
- a14-usb-power-tree=0 puts USB ports and devices below the root power domain again, as before a14-usb-42.

### Procedure {#usb-ports-procedure}

- g++ -std=c++20 -I package/a14-ports tests/a14-ports.cpp -o /tmp/a14-ports &amp;&amp; /tmp/a14-ports. Expected: "a14-ports: PASS".
- Run the ports test of docs/linux-build.md in QEMU. Expected: "emulator devices=3", each device with "power=2 of port's 3 below AppleUSB20XHCIPort" \(AppleUSB30XHCIPort for the stick\), ports 3, 5 and 6 at e001203, e000e03 and e000e03, and no line with "suspended port".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Connect a device, then decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 ports". Search for "createDevice" as well.

### Development findings {#usb-ports-findings}

- In a14-usb-50 the timer that stands in for the missing interrupts looked about 6200 times a second for the whole run, with a mouse receiver in the USB-A port and nothing else. In a14-usb-49, without a device, it was 95. The likely cause is that macOS has the receiver's keyboard part repeat its report every 24 ms, and each one was followed by 20 ms of looks every 100 us. The time between looks now grows after the first millisecond, to a quarter of the time since the last transfer. That gives about 900 looks a second in the host test. It has run on the laptop since, and the effect of this change alone is not measured.
- The power button is one more file in scripts/build-yoga-display.py \(area power\). It shares nothing with this area.
- AppleUSB20XHCI runs on both controllers. It expects three interrupts and the device tree has one, so a timer serves the other two.
- This compiler returns one code address for every class when the address of a virtual function is taken. XNU's comparisons for an overridden function therefore never detect one. IOServicePM then does not call the driver at a power change, and Apple's driver creates no ports. a14-power-interest.patch corrects this place. The same comparison for systemWillShutdown in IOPMrootDomain is not corrected.
- On the laptop both controllers start \(status 0x18\). In a14-usb-38 and a14-usb-39 a wired and a wireless mouse in USB-A were detected and reset, but every Address Device command ended with a transaction error \(completion code 4\), so neither worked.
- The cause found for that: the divider of the USB 2 PHY was set for a reference of 19.2 MHz. RPMH\_CXO\_CLK of the X1 is 38.4 MHz \(clk-rpmh.c, hamoa.dtsi\). A connection and its speed are seen without the PHY's PLL, packets are not. With the corrected divider, which equals the firmware's values 4b, c8 and 0, Address Device succeeds \(a14-usb-40\).
- After that, reading the device descriptor fails: it is invalid on USB-A and times out after 5 s on the second USB-C port \(a14-usb-40\). In that log each port is in U3 \(PORTSC e000663, e000e63\) within 200 ms of the address and stays there.
- The cause found for that: IOPlatformExpert::PMRegisterDevice makes every driver a child of the root power domain. AppleUSBHostPort lets its power level float once its device is on and relies on the device, as its power child, to hold it on. Without that child the port goes from kPowerStateOn to kPowerStateSuspended while the descriptors are read. QEMU's controller transfers through a suspended port, so the QEMU test did not show the fault. The DWC3 controller transfers nothing and does not complete the Stop Endpoint command either. a14-usb-power-tree.patch makes the port the power parent of its IOUSBHostDevice. In QEMU the ports with a device then stay on \(PORTSC e000e03\). On the laptop the USB-A port then stays in U0 \(e000603\), and a wireless mouse works \(a14-usb-42\). It also works after a sleep, when the port is reset and set up again \(a14-usb-43\).
- In the sleep of a14-usb-43 the controller stopped before its port had suspended the mouse \("host controller error while halting"\), because the port was still a child of the root power domain. The port was powered off and the mouse was found anew after the wake. The patch now makes the controller the power parent of its ports, and a hub's device that of the hub's ports.
- In a sleep A14Xhci takes Apple's state 2, in which it runs on without interrupts and its ports and devices are suspended. Apple's driver turns remote wake on when it configures a device that has it. The sleeping core reads each port ten times per second and wakes the laptop when one is in resume \(PORTSC bits 8:5 = 15\). A device may draw at most 2.5 mA while suspended. In a14-usb-45 a mouse in USB-A ended a sleep of 46.5 s.
- The USB wake test failed in 2 of 13 runs of a14-usb-46 in QEMU \(hardwareException 0x40, every USB device lost on the way to sleep\). A trace of a failed run shows that QEMU restarted the keyboard's endpoint by itself after macOS had stopped it, without a doorbell. The test runs without usb-kbd now. The test without usb-kbd has not been run yet. The fault has not been seen on the laptop, where a USB mouse ended a sleep in a14-usb-45 and a14-usb-46.
- In QEMU a USB stick is reset and found again after every wake: macOS sends GET\_STATUS for an endpoint, QEMU 8.2's usb-storage stalls it, and QEMU then refuses the new address of a port that still has a slot. The power tree of this port is not the cause. A USB stick has not been tested on the laptop.
- In a14-usb-61 a webcam in USB-A \(UVC, isochronous\) was listed by macOS and could be chosen, but its picture never came. The timer called only isochronousInterrupt. AppleUSBXHCI reads the event ring of isochronous transfers in isochronousFilterInterrupt and nowhere else, and the other function only hands on what the filter marked. So no isochronous transfer ever ended. The timer now calls both. In QEMU, 40 requests of 32 packets each to usb-audio end with 32 of 32 packets sent. With the timer as it was, the first one did not end until the test started the controller anew 16.7 s later. On the laptop \(a14-usb-65\) the webcam, a high-speed device, gives a live picture and sound, and a full-speed USB microphone records and plays through its own headphone socket.
- The same microphone \(0xb58e:0x0005\) had no output while the sound extension of its maker's app was allowed. Then ioreg showed its IOUSBHostDevice registered, not matched and busy for 726 s, without any interface. The extension's personalities name IOClass AppleUSBMergeNub and CFBundleIdentifierKernel com.apple.driver.AppleUSBMergeNub. That driver was not linked in, and here macOS loads no driver after the start, so the match never ended. It is linked in now. In QEMU, a simulated device with the microphone's descriptors and a personality like the extension's: without the driver the device stays busy \(state a\), with it matching ends \(state 1e, busy 0\) and AppleUSBAudio makes its input and output. The personality also merges IOAudioEngineIsHidden = true into the device. That is meant to hide it from the list of sound devices, because the app shows one of its own, and that part has not been run here. With a14-usb-68 the real extension is allowed and the microphone gets its drivers at once: sound, recording and the app's voice effects work, reported by the owner. A personality that names any other driver that is not linked in still holds its device this way.
- In the same log the controller stopped answering after each of three tries with the webcam: the Stop Endpoint command for its isochronous endpoint had no answer in 2 s, and macOS started the controller anew. The likely cause, not proven: the ring that nobody read holds 1024 events, one for each packet \(1280 for 1280 packets in QEMU\), which a webcam at 8000 packets a second fills in 0.13 s if macOS has asked for that many, and a controller whose event ring is full stops until it is read. QEMU does not behave so. The log now has a line "stream events=" as a camera or USB sound begins and every ten seconds while it runs, at most 60 in a start.
- If a port is suspended below a device that is on all the same, A14Ports.cpp asks for the port within 200 ms and writes a line with "suspended port".
- Bit 4 of the log settings of ports \(offset 0xb0\) and devices \(0x140\) gives a line for each change of power state. The controller's bit 4 gives two lines for each control transfer and stays off.
- A byte in the header of a14-adsp.bin counts starts that did not complete with the ports on. After two such starts the ports stay off.
- The Bluetooth driver uses none of the USB controllers, PHYs or clocks of the ports.
- A14UsbFast.h starts the 5 Gbit/s part of the second USB-C port: the combined PHY at 0x00fda000 for USB alone, and the PS8833 between it and the plug \(address 8 on i2c7, reset GPIO 176, supplies GPIO 186, 188 and 175\). GPIO 123 tells which way up the plug is. When it changes, both are set up again while the controller runs, as Linux does. If any step fails the port has USB 2, as without it. Byte 40 of the header of a14-adsp.bin keeps the choice, and a start with it that does not last a minute turns it off.
- a14\_drive\_file\(\) in YogaUsbTransport.cpp reads the video decoder's firmware file from the boot drive with the reads that the root disk uses. It changes no controller, PHY or clock of the ports.

### Completion criteria {#usb-ports-completion}

- A storage device, a mouse, a webcam and a microphone work in USB-A, and USB devices work in the second USB-C port.

### Current limits {#usb-ports-limits}

- The second USB-C port has USB 2 only by default. Its USB 3 part is not tested on the laptop.
- A USB keyboard is not tested.

### Next action {#usb-ports-next_action}

- Test a keyboard in both ports and USB 3 in the second USB-C port \(kern.a14\_usb3=1\).

### Evidence {#usb-ports-evidence}

- `device`: [Both controllers start \(start=0\). The dock at the second USB-C port is found.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [A device in USB-A is found after a sleep of 741 s \(devices=1\).](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [A mouse receiver in USB-A works from the start until it is unplugged. Both controllers run.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [A wireless mouse in USB-A wakes the laptop after 8.8 s of sleep \(awake by A14 USB, 0 core failures\).](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [A wireless mouse in USB-A wakes the laptop after 46.5 s of sleep \(awake by A14 USB, 0 core failures\).](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [The receiver of a wireless mouse in USB-A is recognised and the port stays at PORTSC e000603.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [A hub in the second USB-C port with a mouse and a drive behind it is recognised \(PORTSC e000e03\), and the mouse works. The mouse in USB-A works again after a sleep.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [A wireless mouse works in USB-A. Its receiver has three HID interfaces and the port stays at PORTSC e000603.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Address Device completes with code 1 on USB-A. Reading the device descriptor fails on USB-A and on the second USB-C port.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-40.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `624fcd2cfdcfbbbc92c731685cd3846d38eb80fb`.
- `device`: [A mouse in USB-A is detected and reset, but Address Device ends with completion code 4.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `source`: [Controllers, PHYs, repeaters and supplies of both ports.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/package/a14-ports/A14Ports.cpp)
- `device`: [Both controllers start and Apple's driver attaches. Address assignment of a USB-A device fails with 0xe00002bc.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## hdmi {#hdmi}

`device-verified`

### Hardware and dependencies {#hdmi-inputs}

- DisplayPort controller 2 \(0x0ae9a000\), PHY 0x00fdf000 and a PS185 converter. GPIO 126 reports a connected cable.
- Linux phy-qcom-qmp-combo.c, dispcc-x1e80100.c, gcc-x1e80100.c, dpu\_9\_2\_x1e80100.h and drivers/gpu/drm/msm/dp.
- package/a14-hdmi/ShengDpCore.h from UniXNU-sheng, unchanged.

### Configuration {#hdmi-configuration}

- a14-hdmi=0 disables the port, 2 runs the QEMU test.

### Procedure {#hdmi-procedure}

- g++ -std=c++20 -I package/a14-hdmi -I package/yoga-usb tests/a14-hdmi.cpp -o /tmp/a14-hdmi &amp;&amp; /tmp/a14-hdmi. Expected: "a14-hdmi: PASS".
- Run the HDMI test of docs/linux-build.md in QEMU. Expected: "A14 HDMI test: PASS".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Connect a screen, then decode the log and search for "A14 HDMI".

### Development findings {#hdmi-findings}

- The power button is one more file in scripts/build-yoga-display.py \(area power\). It shares nothing with this area.
- The display controller reads physical addresses below 4 GiB, because its SMMU bank is off. WindowServer's pictures are copied into two buffers there. The VM has no contiguous low memory after the start, so patches/xnu/a14-hdmi-memory.patch keeps 64 MB back.
- WindowServer offers other sizes only for a screen whose IOMFBScalingLimits allow scaling. The copy scales the picture.
- A byte in the header of a14-adsp.bin counts starts that did not complete with HDMI on. After two such starts the next one leaves the port off.
- Modes above 300 MHz are offered when the lanes, the converter, the screen's HDMI blocks and the display controller's clock all allow them, up to 600 MHz \(HDMI 2.0\): 2560x1440 at 120 or 144 Hz and 3840x2160 at 60 Hz. 2560x1440 at 165 Hz needs more than that.
- In a14-usb-54 2560x1440 at 120 and 144 Hz and 3840x2160 at 60 Hz each ran for 3 s with the right number of pictures, no lane errors and no missing pixels, and were then refused: the trial counted the pictures of 247 ms more than it counted time. Whether the screen showed them is not known.
- A mode that fails its trial stays in macOS's list and the screen stays connected. A usual mode of the same size runs in its place until the next start, or the largest usual one, to which the pictures are scaled. In a14-usb-54 the screen was reported gone instead, and macOS dropped its scaling and the mode.
- The link sent pictures through the whole sleep of a14-usb-54 \(15590 in 260 s, 200 s of them asleep\). With 32 in sysctl kern.a14\_rest it goes off before a sleep and comes back after the wake, if the screen's EDID is the same; otherwise the screen is taken out and in as with the cable. Off by default. What it saves is not measured.
- Apple's IOMobileFramebufferLegacy sets a swap's deadline with clock\_interval\_to\_deadline and compares it with mach\_continuous\_time \(swap\_wait\_gated, swap\_expiration\_timeout\_gated\). After a sleep longer than the timeout, a swap that is waiting when that timer fires is dropped. Seen in QEMU only; no such error is in the laptop's logs.
- The screen's sound goes over the same link. It stops before the link does \(a14\_hdmi\_sound in A14Audio.cpp\), and only a new screen makes macOS look for its sound output again.
- The second USB-C port can give a picture through a dock or a screen that takes DisplayPort, in place of the HDMI socket: DisplayPort controller 1 \(0x0ae98000\), INTF\_4 and the PHY at 0x00fda000, with the pipes, mixers, buffers and the macOS display of the HDMI socket. So there is one external screen at a time, and the first one stays. The offsets are from Linux's dispcc-x1e80100.c, gcc-x1e80100.c, dpu\_9\_2\_x1e80100.h and hamoa.dtsi, the order of the lanes from phy-qcom-qmp-combo.c, the registers of the PS8833 at the plug from ps883x.c. Pin assignment D leaves two lanes to USB 3, which stays off, so the dock's devices run at USB 2 speed. No sound over this port, and no picture while kern.a14\_usb3=1 has the PHY. A bit in the byte of the HDMI trial is set before the first access and cleared after 12 s with a picture, or when there is none: a start that ends in between has no screen on USB-C the next time. That was also so for a normal restart 1 s after a picture \(a14-usb-71\), so a shutdown or restart by macOS itself now clears the byte \(a14\_hdmi\_farewell\). Host tests cover the messages, the chip at the plug, and the link with the plug both ways up on two and four lanes. In QEMU the HDMI test with a sleep still passes. In a14-usb-70 the first plug-in gave 2560x1440 at 60 Hz without a lost picture.
- On two lanes, through a dock whose converter says 300 MHz at most, 2560x1440 at 60 Hz and 1920x1080 at 120 Hz are the most. The dock offers the same in Windows.
- In a14-usb-70 most later plug-ins gave no picture, with the plug either way up: the dock said that a screen was there and answered on DPCD, but refused each read of the EDID \(AUX status 0x1000, NACK or DEFER\) in three tries within 2 s. Why is not known. Now the EDID is read up to six times per try with rests of 20 to 320 ms, in turns with Linux's way \(no message with the address alone\) and the old one, and once after DP\_SET\_POWER 2 and 1. There are up to 12 tries per plug-in. After two of them a dock that still says that a screen is there gets a picture without an EDID: with the last one that came through this port, or 1920x1080 at 60 Hz. A dock in DisplayPort mode that does not say whether a screen is there \(a14-usb-68\) is asked after 5 s. The log line "A14 HDMI: ask=" has reads= and refusals=. In a14-usb-71 that did not help: 19 of 20 tries failed with the plug either way up, and the picture without an EDID failed at the first write of link training \(link=4\).
- What the 34 tries of a14-usb-70 and 71 have in common: the first message, a read of DPCD 0, always works, and everything from the first write on is refused with AUX status 0x1000. The two tries that gave a picture are the only ones in which a message timed out, and a timeout was the only thing after which the AUX part of the controller was reset. So one refusal seems to leave it stuck. Linux does not reset it there, and why it is needed here is not known. Now each refusal is followed by a reset, and the log says in after= what a harmless read got before it \(1\) and after it \(2\). In a14-usb-72 that was not the cause: the first plug-in gave a picture at once without one refusal, after the next one 5 tries failed, and neither read worked \(after=4\).
- A refused message takes about 14 ms, so the controller itself repeats it that long, and the dock really says "not now" \(DEFER\) all the time. Each try lasted 2.4 s and then switched the PHY off and reset the PS8833, so a dock that needs longer was begun from zero each time. That chip was reset because its first register was left at 0, where Linux leaves 1. Now, as in Linux, the port's part is on as soon as the dock is in DisplayPort mode, before it names a screen, and the chip keeps its 1. The dock is asked gently, twice a second, for 20 s without a restart. After that come this side again, the chip as well, and everything off for 5 and 20 s, about 80 looks in all \(PlugWatch\). The log says which stage gave the picture, has the registers of the PHY and the controller at the first plug-in \("A14 HDMI: part"\), what differs from them at later ones \("not as the first time"\), and the first 16 registers of the PS8833. Host tests cover the stages and a dock that is busy for a while. In a14-usb-74 the dock gives a picture at each of three plug-ins, at the first stage, 8 s after the plug.
- macOS keeps one mode for each screen, known by its identity, in a set with the panel's own mode. A dock lacks the 144 Hz that was kept for the same screen at the HDMI socket, and in a14-usb-70 macOS then showed the panel at its default size, the largest text. That the missing mode is the cause is not confirmed. A screen at the USB-C port now has another serial number \(EDID byte 15, and ProductAttributes\), so its mode is kept apart.
- The audio processor says over the battery's channel \(owner 32780, op 0x16\) which pins a screen or a dock uses and whether it is plugged in. The log has each such message that differs from the port's last one \("A14 battery: at ... bytes from 32780"\), as the first step.
- A dock that takes its power from the second USB-C port was there for 270 s in a14-usb-65 and for 20 s in a14-usb-67. Its USB 2 devices worked. The processor only sent svid 0xff00 with mux 1 \(USB alone\), never 0xff01 \(DisplayPort\), so it never entered DisplayPort mode. The cause, read in the firmware \(qcadsp8380.mbn of qcom/x1e80100/LENOVO/21N1 in linux-firmware\): ppm\_proccess\_immediate\_command lets the ports talk about other modes \(bVDMReady\) only after a SET\_NOTIFICATION\_ENABLE whose bits 18, 27, 28 and 30 are all set. Linux sets them all. We left out bit 27, the change of the partner, and the processor's log says NotifyEn=0x5007 in every start and never DPM: bDpmVDMReady. A14PortTalk.h now sends the command again with bit 27 once a USB device is on that port or something there takes power from the laptop, so that a start is as before. Also, one failed answer about a port ended all questions about it, and neither dock was ever reported as connected. The host test covers both. ASUS's build of the firmware was not read. In a14-usb-68 the same dock enters DisplayPort mode with the plug both ways up: DPStatus 0x1A, DPConfigure 0x806 \(pin assignment D\), and 2.6 s later DPStatus 0x9A, a screen is there. The message then is "2 ff010016, 30001 ff012109 44". Now something that takes power from the laptop starts 12 s in which only the lines about that talk are kept \(A14ChargeLog.h, at most 16 KB each and six times in a start\). In the logs of a14-usb-46 to 67 no charger has the line that starts it. The host test covers it.
- A mode above 300 MHz is on trial for 12 seconds. If the controller runs out of pixels, the frame rate is wrong, the lanes report errors or the link goes twice, the driver takes the mode off the list and the screen comes back with another one. The same byte says that a start ended during a trial, and the next start offers no such mode.
- The Bluetooth driver starts after HDMI and shares no pin or clock with it.
- The video decoder's test starts after HDMI and the camera and shares no pin, clock or voltage with HDMI. It does not vote for MMCX or MM1.

### Completion criteria {#hdmi-completion}

- A screen shows the desktop, can be disconnected and connected again, and changes its resolution in Settings.

### Current limits {#hdmi-limits}

- Tested with one screen, 2560x1440 at 60, 120 and 144 Hz on the HDMI port. 3840x2160 at 60 Hz ran for 3 s only.
- A screen on the second USB-C port is tested with one dock \(Anker A8346\), at 2560x1440 at 60 Hz and 1920x1080 at 120 Hz.
- One external screen at a time.
- No HDR. No sound was heard over HDMI.

### Next action {#hdmi-next_action}

- Find out why no sound comes out of the screen.
- Test a second dock.

### Evidence {#hdmi-evidence}

- `device`: [A dock at the second USB-C port gives a picture of 2560x1440 at 60 Hz at each of three plug-ins, with 0 lost and 0 missed pictures.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74-dock.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The driver starts. No screen was tested in this run.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [The driver starts. No screen was tested in this run.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [The driver starts. No screen was tested in this run.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [The driver starts. The log has no connected screen in this run.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [The driver starts. The log has no connected screen in this run.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [2560x1440 at 60 Hz starts at the first try with errors=0. macOS sees the screen go away 29 s later.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [2560x1440 at 60 Hz with 5397 pictures, 0 underruns and 0 lost links.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [2560x1440 at 60 Hz with 7917 pictures, 0 underruns and 0 lost links. Settings offers other sizes.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-40.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `624fcd2cfdcfbbbc92c731685cd3846d38eb80fb`.
- `device`: [A 2560x1440 screen at 60 Hz shows a second desktop: 13534 pictures, 0 underruns, 0 lost links, also after two sleeps.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `source`: [Display controller, PHY, link and the second display for WindowServer.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/package/a14-hdmi/A14Hdmi.cpp)

## internal-drive {#internal-drive}

`implemented`

### Hardware and dependencies {#internal-drive-inputs}

- Linux 7.0 pcie-qcom.c, pcie-designware\*.c, phy-qcom-qmp-pcie.c, gcc-x1e80100.c, tcsrcc-x1e80100.c, hamoa.dtsi, purwa.dtsi, x1-asus-zenbook-a14.dtsi and drivers/nvme/host/pci.c.
- NVM Express base specification 1.4.
- Apple's DiskArbitration sources, for what macOS does with a disk it cannot read.

### Configuration {#internal-drive-configuration}

- The driver starts 45 s after the display. a14-nvme=0 disables it, 2 runs the QEMU test.

### Procedure {#internal-drive-procedure}

- Build as in docs/linux-build.md, run the internal drive test there, then boot from external USB, wait two minutes and read the lines with A14 NVMe in kernel-boot-log.bin.

### Development findings {#internal-drive-findings}

- A start from the internal drive uses the same volumes as one from USB, so A14SystemVolume.cpp in scripts/build-yoga-usb-storage.py serves both.
- The driver cannot write: the read is the only command its data queue takes, the admin queue takes Identify and the two that make the data queues, and one function in NvmeReadOnly.h checks every command. macOS sees write-protected media.
- The drive is on PCIe6a, four lanes. Linux keeps the PHY settings of the firmware for this chip, and this driver does the same. Without them it stops with link step=3.
- The disk carries autodiskmount=false. DiskArbitration then mounts nothing by itself and never offers to initialise the disk.
- Finder lists mounted volumes only, so this disk shows in Disk Utility with View, Show All Devices. 30 s after it appears the log names each partition, its size, its type and what its first sector says it holds \(BitLocker, NTFS, FAT\).
- With bit 1 of sysctl kern.a14\_rest the drive is told of a normal shutdown after 30 s without a read, then its link, clocks and power domains go off. The next read starts them again in the way of the first start. No command is added. The supply of the drive and the PHY settings stay. Off by default. With it a sleep in a14-usb-72 used as much power as without it.
- A byte \(26\) in the header of a14-adsp.bin counts starts that did not complete with this driver on. After two such starts the next one skips the driver.
- The Bluetooth driver uses its own mark \(byte 28\) in the header of a14-adsp.bin, so a failed Bluetooth start does not switch the drive off.
- The video decoder's test uses its own mark \(byte 32\) in the header of a14-adsp.bin and reads only the USB drive, so it cannot keep the internal drive off.

### Completion criteria {#internal-drive-completion}

- The drive and its partitions show in Disk Utility on the A14, a long read gives the same data as Windows, and Windows starts as before.

### Current limits {#internal-drive-limits}

- Disk Utility lists the drive. Reading of files and a comparison with Windows are not tested.
- This kernel collection has no NTFS driver, so Windows' files may not open even when the disk shows. BitLocker volumes cannot be opened.
- 2.5 or 8 GT/s and no power saving on the link while it is on.

### Next action {#internal-drive-next_action}

- Read a large part of the drive in macOS and in Windows and compare the checksums.

### Evidence {#internal-drive-evidence}

- `device`: [macOS runs for 9 minutes from its own partition, with a kernel that is not in this repository: 3227 saves with 0 failures, one sleep.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-internal-74.txt)
  Command: <code>Start macOS from its partition on the internal drive, then decode its kernel log with tools/read-yoga-boot-log.py</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The controller becomes ready and macOS gets the drive read-only.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The controller of the internal drive becomes ready and macOS gets the drive read-only.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [The controller of the internal drive becomes ready next to the new video test, and macOS gets the drive read-only.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [The controller of the internal drive becomes ready and macOS gets the drive read-only.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [The controller starts and macOS gets the write-protected disk.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [The controller starts and macOS gets the write-protected disk with the changed start marks.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [Disk Utility lists the drive. The log names its 512 GB disk and 16 partitions, all with writable=0.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `device`: [The link runs at speed 3 with 4 lanes, the controller starts, and macOS gets a disk of 512 GB. 28 reads, 0 failures.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-40.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `624fcd2cfdcfbbbc92c731685cd3846d38eb80fb`.
- `source`: [PCIe link, controller start and a write-protected disk for macOS.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/package/a14-nvme/A14Nvme.cpp)

## bluetooth {#bluetooth}

`implemented`

### Hardware and dependencies {#bluetooth-inputs}

- The Bluetooth half of the WCN6855, on UART 14 \(serial engine 6 of QUP 1, 0xa98000, SPI 806\), GPIO 56 to 59, enable pin GPIO 116.
- Linux 7.0 hamoa.dtsi, purwa.dtsi, x1-asus-zenbook-a14.dtsi, gcc-x1e80100.c, pinctrl-x1e80100.c, qcom\_geni\_serial.c and hci\_qca.c.
- UniXNU/QcaBluetooth 2e10ce0 with Linux's btqca.c.
- hpbtfw21.tlv, hpnv21\*, wcnhpbtfw21.tlv and wcnhpnv21\* from linux-firmware \(proprietary-files.txt\).
- /usr/sbin/bluetoothd of macOS 27.3 \(26C5035r\), arm64e, SHA-256 82e244d5dcafbc150e820416ac7037debc9def106eae043ee51ed4e2c84e7721.

### Configuration {#bluetooth-configuration}

- The driver starts after Wi-Fi runs or has given up. a14-bluetooth=0 disables it, 2 runs the QEMU test, 3 logs more.
- The addon installs the firmware, the changed bluetoothd, its library and the replacement for BlueTool.

### Procedure {#bluetooth-procedure}

- Build the module and the addon as in docs/linux-build.md\#bluetooth and run the four host tests and the test of bluetoothd there.
- Start QEMU with a14-bluetooth=2. Expected: "A14 bluetooth: self-test ended" and a running system.
- Boot from external USB, open Bluetooth in System Settings and pair a mouse. Read the lines with A14 bluetooth in kernel-boot-log.bin.

### Development findings {#bluetooth-findings}

- The addon's job lists, firmware and programs for Bluetooth are unchanged by the once-a-version checks of session.sh. A crash of bluetoothd would now show in "A14 report: stack".
- The UART runs from the engine's FIFOs, with 48 MHz for 3 Mbaud. It needs no DMA, no SMMU stream and no contiguous memory.
- Received bytes lie one in each FIFO word, so that a burst never ends in a half-filled word.
- Wi-Fi's failed starts switch the supply off that both halves of the chip share, so Bluetooth waits until Wi-Fi runs or has given up. After that only GPIO 116 changes.
- The four clocks of QUP 1 also feed the keyboard's engine. The driver enables them and never disables them.
- A byte \(28\) in the header of a14-adsp.bin counts starts that did not complete with Bluetooth on. After two such starts the next one skips Bluetooth, and the one after it tries again.
- On the laptop the chip starts at the first try with wcnhpbtfw21.tlv and wcnhpnv21g.b111 at 3 Mbaud, without line errors or timeouts. macOS lists nearby devices.
- Connecting a keyboard \(Logitech G915 TKL, LE\) failed in a14-usb-41. According to macOS's log each of 50 connections ended about 170 ms after it was made, with reason 0x3E and before any data. The probable cause is the keyboard: it was not known to be in pairing mode, and then it answers only the computer that it knows.
- All 50 fell into a classic search, which macOS repeats without a break while its Bluetooth settings are open. Two remote name requests during a search ended with a page timeout.
- A14BtPause.h stops the classic search and the LE scan for 30 seconds when an LE link comes up, and answers macOS in the chip's place. That the searches break the links was an inference from the log above. a14-usb-43 does not support it: the first links after the pause ended in the same way.
- bluetoothd of a14-usb-41 calls an LE link ready only after an event about the packet length or the radio mode, if both sides have longer packets or 2M. It never asks the chip for that change. link-ready.patch makes the link ready after the features reply. Shown with the program's own handlers in Unicorn; whether this chip leaves the event out is not known. It is not what broke the links of a14-usb-41, which ended earlier.
- A14BtTrace.h logs each step of a connection from the HCI, SMP, ATT and L2CAP headers that pass. It leaves out addresses, keys, passkeys and values. In a14-usb-43 it has 52 LE links to the keyboard. The chip ended each one with reason 0x3E after about 170 ms.
- macOS makes 2M the only preferred radio mode and opens LE links for 1M and 2M, where Linux uses 1M. Its Write LE Host Support \(0c6d\) with 1,1 is refused with status 11; Linux sends 1,0. A14BtConnect.h hides 2M from macOS, corrects 0c6d and tries other values after links that broke with 3e. Whether one of these was needed is not known.
- In a14-usb-45 the same keyboard connected at the first try, by plan 0 \(macOS's values with 1M only\), was paired with a passkey and encrypted, and macOS opened it as a keyboard. Before this attempt the owner was asked to put the keyboard into pairing mode, and A14BtConnect.h was new, so it is not known which of the two made the difference. The link stayed up during a sleep of 46 s. In a14-usb-46, after a new start, the keyboard connected again by itself. In a14-usb-49 it did so 23 s after a sleep of 741 s.
- The reading thread of macOS's bluetoothd ends for good when the device answers with an error, and nothing starts Bluetooth again. When the chip is lost while bluetoothd has it open, the driver first sends the HCI event Hardware Error \(10\): bluetoothd then ends, launchd starts it again, and its open starts the chip. At most 20 times in one start of the laptop.
- bluetoothd asks once for a chip that does not start, or several times a second. A failed start is tried once more at once, as Linux does. After three failures in a row the driver waits a minute before the next try, then two, four and so on up to 64, where it gave up before.
- Zero as a deadline means at once in qbt\_core.c and in A14BtPause.h, but a wait without an end for the kernel. The driver's thread then slept until the next interrupt or packet from macOS. In the emulator, which has no interrupts of the UART, macOS waited 50 s for the answer to its command to connect, and bluetoothd ended and started again. No log of the laptop shows it: there the UART's interrupts end the wait.
- bluetoothd reads each packet from the chip in two steps, the first five bytes and the rest, and takes its stack's lock for each. If another thread holds the lock for more than a second between them, a timer says "Timed out while receiving a packet" and resets the chip, which ends all links. In the slow emulator that happened after the pairing with a headset, while the daemon saved the keys. A14BtPause.h gives macOS each packet in one piece since then, which did not cure it, because the daemon divides its reading itself. packet-timer.patch makes the second ten. With it the headset paired there and kept its music and hands-free links for more than 20 minutes of the guest's time. No log of the laptop shows the fault.
- With macOS 27.3 in the emulator, this driver and a simulated chip, bluetoothd pairs with a simulated headset, mouse and game controller at the first try. After a restart the mouse and the controller come back by themselves with the saved key, and the headset does when macOS is asked to connect it. Headset, mouse and controller were connected at the same time. When the chip falls silent, bluetoothd starts itself again and has the chip back after about 30 s.
- Music in the emulator: macOS sent about 8,300 SBC packets in 143 s through this driver to the simulated headset, with no gap in their numbers. The decoded tone has the right pitch, and small jumps where the slow machine's sound system skipped a cycle.
- Calls in the emulator: macOS sends and receives the sound of calls over HCI \(CVSD, 60 bytes a piece\). A recording of the simulated headset's microphone in macOS has 270,880 samples and the tone's exact peak \(0.366\). macOS records silence for the first seconds of each call by itself. A14BtTrace.h logs the commands, the link, and the number of pieces in each direction. Whether the real chip hands call sound to the UART is not known.
- Bluetooth together with Wi-Fi is not tested in the emulator, which has no radio. The chip's own firmware shares the antenna between the two.

### Completion criteria {#bluetooth-completion}

- A Bluetooth mouse and a keyboard pair, work, and come back after a restart and after a sleep.
- Bluetooth headphones play sound while Wi-Fi is in use.

### Current limits {#bluetooth-limits}

- On the laptop one keyboard works. A mouse, a controller and Bluetooth sound ran in QEMU only.
- The UART's clock stays on. No pin wakes a stopped UART on this board.
- Bluetooth does not wake the laptop from sleep.
- Handoff, AirDrop and other functions of Apple's own chips are not available.

### Next action {#bluetooth-next_action}

- Play sound on Bluetooth headphones with Wi-Fi in use, then record with their microphone. The lines with "call sound" show whether the chip hands it over.

### Evidence {#bluetooth-evidence}

- `device`: [The chip starts with its firmware and 0 timeouts.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [After a sleep of 741 s the keyboard connects again and the link is encrypted \(status=00 on=1\).](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [The keyboard paired in an earlier start connects again by itself, and the link is encrypted \(status=00 on=1\).](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [A Bluetooth LE keyboard pairs with a passkey, the link is encrypted \(status=00 on=1\), and the keyboard works. 0 links end with reason 0x3E.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [The chip connects to a keyboard 30 times and ends each link with reason 0x3E, also with Wi-Fi turned off in macOS.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [The chip starts and connects to a keyboard 52 times, also with the searches paused. Each link ends with reason 0x3E.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The chip starts with firmware BTFW.HSP.2.1.0-00660 and macOS finds devices, with 0 line errors and 0 timeouts in 8 minutes. A keyboard did not connect.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `source`: [Power, UART, firmware and the serial device for macOS's bluetoothd.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/package/a14-bluetooth/A14Bluetooth.cpp)

## camera {#camera}

`device-verified`

### Hardware and dependencies {#camera-inputs}

- The colour camera, an OmniVision OV02C10: control bus CCI 1 \(0xac16000\), bus 1, address 0x36; two CSI-2 lanes on CSIPHY 4; clock CAM\_CC\_MCLK4 at 19.2 MHz on GPIO 100; reset GPIO 237, active low; supplies L3M \(1.8 V\) and L7B \(2.8 V\).
- The white light next to the lens: GPIO 110, active high, moved by software only.
- x1-asus-zenbook-a14.dtsi, hamoa.dtsi and purwa.dtsi of github.com/sppidy/linux, branch a14/jg-qcom-7.1-rc-6, whose README reports both cameras working. Mainline Linux 7.0 has only the light for this board.
- Linux camcc-x1e80100.c, gcc-x1e80100.c, gdsc.c, clk-rcg2.c, pinctrl-x1e80100.c, i2c-qcom-cci.c and ov02c10.c.
- Linux phy-qcom-mipi-csi2-3ph-dphy.c \(lanes of CSIPHY 4\), camss-csid-680.c \(CSID 0, RDI 0\) and camss-vfe-680.c \(write master 24 of IFE 0\); the camera's SMMU streams 0x800, 0x820, 0x840 and 0x860 from hamoa.dtsi.

### Configuration {#camera-configuration}

- The self-test runs once, 60 s after the display driver starts. a14-camera=0 disables it, 2 runs the QEMU test.
- Stage 4: tools/make-account-addon.py --camera-extension DIR puts the camera extension and its launchd job on the drive. Without it, or without its CDHash in the trust cache, the kernel's A14CameraService is never opened and the camera stays off after the self-test.
- Stage 2b takes 16 MB below 4 GiB that the kernel keeps back \(a14\_camera\_block\_base and a14\_camera\_block\_size, patches/xnu/a14-camera-memory.patch\). Without that block it asks the VM for contiguous low memory, which the laptop does not have after the start.

### Procedure {#camera-procedure}

- Run the host test: g++ -std=c++20 -fsanitize=address,undefined -I package/a14-camera tests/a14-camera.cpp -o /tmp/a14-camera &amp;&amp; /tmp/a14-camera. Expected: a14-camera PASS.
- Start QEMU with a14-camera=2. Expected: "A14 camera: self-test ended, answered=0" and a running system.
- Boot from external USB and watch the light next to the lens about a minute after the desktop appears. Read the lines with A14 camera in kernel-boot-log.bin.
- Stage 4: build the extension with scripts/build-a14-camera-extension.py, put its CDHash into the trust cache and the directory into the addon. More than a minute after the desktop appears, open Photo Booth. Expected: a picture, the light on while Photo Booth shows it and off within a second after it quits; in the log "A14 camera: for apps=1", "opened by pid=N result=0" and, after quitting, "an app's run ended, answered=1, pictures=N".

### Development findings {#camera-findings}

- The first tables read red and blue the wrong way round. With the flip that they set \(0x3820 = 0xa8\) even lines are green-blue and odd lines red-green, unlike the format that Linux names for this sensor.
- A14CamColour.h balances three colours, takes the exposure mostly from the middle of the picture, leaves blown-out and nearly black blocks out of the balance, and keeps values signed until the finished colour, because noise that is cut off at the black level turns dark parts purple. Stray light is taken off after the balance and only above a level of 8. No measured colour table is known for this sensor, so a usual one is used.
- Part of the warmth of a warm lamp stays in the picture, about as much as in Windows. A balance to exact grey made skin pink.
- The conversion of a picture took 32.8 ms in a14-usb-71 and 19.3 ms in a14-usb-72, of 33 ms for each picture. A14Camera.cpp is built with -fno-slp-vectorize for that. Times on the build machine did not predict those on the laptop.
- Blending each picture with the one before halved the grain in a14-usb-74 and left trails behind movement in a dim room. The driver has it switched off. convert\(\) and its test keep it.
- In a browser the camera gives 1920x1080 at 30 pictures a second. It works again after a sleep.
- report.sh also says where a program such as Photo Booth crashed: the last calls as library and offset \("A14 report: stack"\).
- The camera is not a USB device. The sensor delivers raw Bayer pictures to the chip's CSI-2 receiver. Linux uses no hardware image processor for it.
- Nothing in the hardware ties the light to the sensor. package/a14-camera/A14CamPower.h is the only place that gives the sensor its clock, supplies or reset line. It switches the light on first, reads the pin back, and switches the light off last.
- The control bus and the sensor's clock run from the crystal \(19.2 MHz\). No PLL of the camera clock controller is started. PLL 8 does not lock on this chip \(Linux purwa.dtsi\).
- The control bus is asked for its results. Its interrupt \(SPI 271\) is not used.
- In a14-usb-42 the clock controller answers, but the camera's power domain does not come up without a voltage vote: neither of its "complete" flags is set 300 ms after the request \(0x13a6c = 6822f800, 0x13a70 = 050e0000\). Linux votes for the voltages MXC and MMCX first. The driver asks for MXC low, then MXC nominal, and drops that vote afterwards. In a14-usb-43 the domain comes up with MXC low \(level 64\). The driver leaves MMCX alone: the display runs on it, and a vote would replace the firmware's own.
- The picture path \(stage 2a\) takes PLL 0 \(1200 MHz\) and PLL 3 \(691.2 MHz\) of the camera clock controller, with the rates that Linux's camss and CSI-2 PHY driver ask for at a 400 MHz link: CSID and the receiver 300 MHz, the receiver's timer 266.67 MHz, IFE 0 345.6 MHz, the camera's bus 400 MHz. The receiver's supplies are L2C \(0.88 V\) and L1C \(1.2 V\), which feed nothing else. Every source goes back to the crystal before a PLL stops. In a14-usb-45 stage 2a is complete: both PLLs lock and the receiver, the decoder and the writer answer.
- Stage 2b follows the order of Linux's camss: CSID reset, write master 24 with the buffer's address, CSID RDI 0 \(payload only, data type 0x2b, lanes 0 and 1 of receiver 4\), the receiver's lanes with a settle count of 0x12, then the sensor's tables and its stream bit. A picture is 1928x1092 points of 10 bits in lines of 2416 bytes, 2638272 bytes. The decoder's status registers are read every millisecond in place of its interrupt.
- The writer puts data where its address register points, and its SMMU streams translate nothing, so nothing in the hardware keeps it inside the buffer. The driver gives it the address again after every picture, reads which address it took \(0x2670\), stops when that leaves the first three pictures' room, keeps five pictures' room, and gives no memory back before the power domain of IFE 0 says that it is down. The log then says how many bytes behind the picture changed.
- A14CamSensor.h starts the sensor only while A14CamPower.h has it on and the light's pin reads high. The buffer is filled with zeros before the picture path goes off. The log has counts and register values, never picture data.
- No bandwidth vote \(BCM MM1\) is made for the camera: the display shares it, the firmware's vote is unknown, and a vote from here would replace it.
- Stage 3 lets the camera run for three seconds into three buffers in turn \(A14CamCapture.h camStream\). A finished picture is handed out only when the writer took an address for it and no picture start was found together with its end. A14CamExposure.h sets the sensor's exposure time \(0x3501\) and analogue gain \(0x3508\) from the mean green level; the time grows to its longest before the gain rises. A14CamColour.h removes the black level \(64\), fills in colours bilinearly \(green and red in even lines\), balances red and blue against green, strengthens colour by half and applies a square-root curve; the result is 1920x1080 BGRA. No colour matrix of the sensor is known.
- A byte \(29\) in the header of a14-adsp.bin counts starts that did not complete with the camera driver on. After two such starts the next one skips it.
- The IFE's write master takes 32-bit addresses, and the VM has no low memory in one piece on this laptop. a14-camera-memory.patch keeps 16 MiB below 4 GiB back at the start, behind the blocks for Wi-Fi and HDMI. a14-camera=0 leaves them to the VM. In a14-usb-48 the block is at 0x99800000.
- macOS 27.3 serves USB cameras from UVCAssistant.systemextension, a CoreMediaIO camera extension that launchd starts through com.apple.cmio.registerassistantservice. The system volume has no DAL plug-in folder.
- In a14-usb-50 stage 3 is complete: 102 pictures in 3 s, none late, the exposure settled at picture 16, and a picture's conversion to colour takes 17 ms at -Oz, so the driver's own thread can convert every picture between two polls.
- Stage 4: after a self-test in which the sensor answered, A14CameraService.cpp registers a service. Its user client is given only to a task with the entitlement com.apple.private.cmio.extension.configuration, one at a time. Start runs the self-test's way again without its pauses and keeps the stream until Stop, until the client closes or dies, or until the pictures stop coming. Every picture goes in colour \(1920x1080, blue-green-red-255\) into one of two places of a 16 MB buffer that the client maps read-only; Next waits for a newer one. The light follows A14CamPower.h as before. Raw and colour buffers are zeroed when a run ends. If a run does not end within 10 s, its buffer is never freed.
- The camera extension \(package/a14-camera/extension, built on Linux by scripts/build-a14-camera-extension.py\) is a CoreMediaIO extension like Apple's UVCAssistant: one device, one stream, 30 pictures a second. It is signed ad hoc with the entitlement that com.apple.cmio.registerassistantservice asks of Apple's own extensions, so its CDHash has to be in the trust cache; launchd starts it on that service's event, as user \_cmiodalassistants. Whether the service accepts it is the open question of this stage.
- In a14-usb-54 stage 4 works: macOS accepts the extension, Photo Booth shows the camera and takes photos and video. The pictures were a little dim and green in a room at night.
- In a14-usb-65 the camera ran for 30 s, then the extension got no picture for 3 s and gave up \(e00002d6\), and every later start failed \(e00002d8\) with the light on for a few seconds. The kernel's lines of that are not known yet. The likely cause: camStream compared a count of addresses given with a count of the writer's "taken" events, and one event too many or too few \(a broken picture; crc errors=1 shows in runs of a14-usb-61\) puts the counts apart for good. It now asks whether the last address was taken.
- The failed starts of a14-usb-65 end at "picture clocks failed at=33": the fourth clock source of the picture path, the receiver's timer, does not finish its switch to PLL 0, while the three before it do; sensor, light and supplies are fine. A restart cures it. What left it so is not known; the laptop had slept in that start. A14Sleep.cpp now ends an app's camera run before a sleep \(a14\_camera\_asleep\), so that a sleep never meets running camera clocks.
- The cause, from the saved log of a14-usb-65: this processor has one vote for the MXC voltage, and a new vote replaces the old one. The video decoder's test voted 64 and then 0 at 121.5 s, one second after an app had switched the camera on with its own vote. The camera's clock controller lost its voltage under a running stream \(17 pictures, the sensor's stop not acknowledged, PLL registers 0\), and the receiver timer's clock source then refused to switch until the restart. The sleep had nothing to do with it. Both drivers now ask a14\_mxc\_want \(A14Camera.cpp\), which counts and votes 0 only when neither wants the voltage. In a14-usb-67 the camera also works after a sleep.
- In a14-usb-48 the sensor, the lanes, the decoder and the writer work together: four pictures in 176 ms, 1092 of 1092 lines, 4377 packets without a CRC error, 2635867 bytes of 2638272 changed and none behind the picture.

### Completion criteria {#camera-completion}

- Stage 1: the log has "sensor id=5602" and "answered=1", and the light is on for about three seconds.
- Stage 2a: "picture path ready=1" in the log: PLL 0 and PLL 3 lock, the picture path's clocks and power domain come up, and CSIPHY 4, CSID 0 and IFE 0 answer.
- Stage 2b: raw pictures of the sensor arrive in memory \(CSIPHY 4, CSID, the RDI path of the IFE\).
- Stage 3: the log has late=0, strayed=0, settled=1 and a colour time well under 33000 us. How the colours look is only seen in stage 4.
- Stage 4: FaceTime and Photo Booth show the camera's picture, and the light is on for exactly as long as an app uses the camera.

### Current limits {#camera-limits}

- Faces are dark and slightly pink in warm light, and dark rooms show grain.
- FaceTime and other apps than Photo Booth and a browser are not tested.
- The host test has models of the hardware, written from Linux's sources.
- The infrared camera \(Himax HM1092, for Windows Hello\) is not used.

### Next action {#camera-next_action}

- Compare a picture in a dim room with one from Windows.
- Test FaceTime.

### Evidence {#camera-evidence}

- `device`: [The sensor answers and an app gets pictures in colour.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The test of four raw pictures passes again \(pictures=4, lines=1092 of 1092, crc errors=0\).](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [Four raw pictures of 1928x1092 points reach memory \(pictures=4, lines=1092 of 1092, crc errors=0, strayed=0\). The camera light turns on. macOS has no camera yet.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [Stages 1 and 2a are complete again: sensor id=5602, picture path ready=1. No pictures.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [Stages 1 and 2a are complete: sensor id=5602, picture path ready=1. No pictures.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [Stage 1 is complete a second time: the sensor answers with id=5602.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [Stage 1 is complete: the power domain comes up, the sensor answers with id=5602 and the light is on for 3 s.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [Stage 1 stops at the power domain \(clocks failed at=2, answered=0\). The light does not turn on and the system keeps running.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `source`: [Stage 1: clocks, power domain, control bus, the sensor's power with its light, and a read of the sensor's identity.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/package/a14-camera/A14Camera.cpp)

## video {#video}

`planned`

### Hardware and dependencies {#video-inputs}

- The video decoder is a Qualcomm Iris \(VPU 3.0, one pipe\) at 0xaa00000, interrupt SPI 174, with its clock controller at 0xaaf0000 and 7 MiB for its program at 0x87700000 \(Linux hamoa.dtsi and purwa.dtsi; iris\_platform\_vpu3x.c, x1p42100\_data\).
- The decoder's program is signed for the laptop: qcvss8380\_pa.mbn and qcvss8380.mbn of the Windows driver store \(proprietary-files.txt\). tools/deploy-usb-root.ps1 puts both into a14-video.bin on the drive.
- UniXNU/QcomIris: a driver for the same decoder family on SM8550 with the kernel side of VideoToolbox's paravirtualized decoder, which UniXNU-sheng reports working on macOS 27.3 \(26C5035r\) for H.264 and HEVC.
- github.com/sppidy/zenbook-a14-linux docs/iris-wall.md and the enable-Iris patch of github.com/alexVinarskis/linux-x1e80100-zenbook-a14: reports that the decoder does not start on this laptop under Linux.

### Configuration {#video-configuration}

- The test runs by itself once, 110 s after the display driver starts, while kRunsUnasked in A14Video.cpp is true. With it false the test runs only when bit 7 of the mark byte \(32\) is set or with a14-video=2. a14-video=0 turns it off.
- The header of a14-adsp.bin names a14-video.bin: bytes 64 to 71 are its first sector. No boot argument is added.

### Procedure {#video-procedure}

- Run the host test: g++ -std=c++20 -fsanitize=address,undefined -I package/a14-video tests/a14-video.cpp -o /tmp/a14-video &amp;&amp; /tmp/a14-video. Expected: a14-video PASS.
- Start QEMU. Expected: "A14 video: mark=-1 go=0" and "A14 video: left alone at this start" about 140 s after the display driver, and a running system. QEMU has no drive with the file, no secure firmware and no decoder, so nothing is done.
- Boot from external USB, wait three minutes after the desktop appears, and read the lines with A14 video in kernel-boot-log.bin.

### Development findings {#video-findings}

- The MXC vote goes through a14\_mxc\_want \(A14Camera.cpp\) since a14-usb-65, where this test's vote for 0 took the voltage from a running camera: one vote a processor, and the last one counts.
- macOS 27 has a paravirtualized video decoder for Apple's virtual machines inside VideoToolbox. UniXNU/QcomIris answers it from the kernel under Apple's service name, so macOS needs no other decoder plug-in and no change in userspace.
- Linux's settings for this chip differ from SM8550's in a fourth clock \(VIDEO\_CC\_MVS0\_BSE\_CLK\), the firmware file and one pipe in place of four.
- The wallpapers of macOS 27.3 are grids of 36 HEVC pictures of 1024x1024 \(Main or Main Still Picture, 8 bits, 4:2:0\) that make 6016x6016, 9 to 22 MB a file. Each piece is inside the decoder's limits \(96 to 8192\).
- This kernel runs without a hypervisor. Linux leaves the decoder off in that case \(x1-el2.dtso: "TODO: Add video-firmware iommus to start IRIS from EL2"\): the stream of the decoder's own processor has to be let through the SMMU by the system.
- Stage 1 asks the secure firmware only: whether it knows image 9, and whether it takes the headers and hashes of each file as image 9 \(the first call of a start, which starts nothing\). It reads three clock gates of the main clock controller and the SMMU's match registers. It writes no register of the decoder, of its clock controller or of the SMMU.
- In a14-usb-48 the secure firmware knows image 9 and takes the headers and hashes of qcvss8380\_pa.mbn \(answer=0/0 taken=1\). The decoder has not been started, so this does not show that its program runs.
- The decoder's registers must not be written before the secure firmware has started its program: the Linux notes above report a reset of the whole chip for that.
- A byte \(32\) in the header of a14-adsp.bin counts starts that did not complete with the test. After two such starts the next one skips it. tools/deploy-usb-root.ps1 clears the byte.
- a14-usb-48 on the laptop: the secure firmware took qcvss8380\_pa.mbn as image 9 \(answer 0/0; 2327144 bytes, 20 pieces\) and says that it starts image 9. The decoder's three clock gates in the main clock controller were off, and none of the SMMU's 16 used places was for a stream near the decoder's. The Linux report of a refusal was for the other file, which was not asked about.
- The stage 2 test asks for MXC only \(low, then nominal\), switches on PLL 0 of the video clock controller at 420 MHz, the core's clock at 210 MHz and the bitstream engine's at 105 MHz \(Linux's lowest operating point for this chip\), both power domains and the clocks, in Linux's order. MMCX and the bus MM1 are the display's and are not asked for. Then the secure firmware places the program at 0x87700000, starts it, is told the protected ranges and stops it, and everything is switched off again.
- The program of the decoder's own processor is expected to stop at its first access to memory, because nothing gives its stream a way through the SMMU. The test logs the SMMU's fault registers before and after, which name the stream and the address. Linux's protected ranges leave the first 16 MB of the decoder's addresses to the program, so it probably runs at address 0 and needs a translation to 0x87700000, not a way straight through.
- The stage 2 test writes no register of the decoder itself: Linux's steps for switching off write its WRAPPER\_TZ block, which is left alone here. The power domains are switched off after the secure firmware has stopped the program.
- a14-usb-50 on the laptop: with MXC at its low level the clock controller answers, PLL 0 locks, both power domains come up and all three clocks run \(power on failed at step=0\). The secure firmware places the program \(0/0\), starts it \(0/0\), takes the protected ranges \(0/0\) and stops it \(0/0\); both domains then go down again. The decoder's version register reads 8010000b. In the 500 ms that the program ran, the SMMU refused nothing and the decoder's start register stayed 0: its processor waits for the first word from this side.
- The SMMU has 117 stream places \(16 used\), 74 context banks behind 128 register pages, 40-bit addresses, and refuses streams that have no place \(sCR0 2b0406\). Banks 0 to 4, 72 and 73 are in use; 73 is the port's own for streams that go straight through.
- The second part of stage 2 makes a translation of its own \(A14VideoMmu.h\): a free context bank, tables for the program's 7 MiB at address 0 and at 0x87700000 and for the queues at 0x1000000, and stream 0x1940 through it. Then it writes the queues' table and the decoder's start registers \(A14VideoBoot.h\) and waits up to 100 ms for the answer. A refused stream between 0x1940 and 0x195f gets the same translation and the program another start, at most four times. At the end the streams and the bank are given back. Only the decoder's CPU block and its preset register are written.
- a14-usb-54 on the laptop ran the second part of stage 2 unasked and lived on for 1026 s without a panic, but its result is not known: the saved log has a hole of 189847 bytes from 110.5 to 130.5 s after the start, which took every line of the test. The test now keeps its lines and says them again later \("A14 video: again N:"\).
- If the program says ready, the test goes on in the same start \(A14VideoTalk.h\): it puts Linux's first message into the command queue \(start, with the layout of compressed pictures as for SM8550\), tells the program to look \(CPU\_IC\_SOFTINT\), reads the answer queue for up to 500 ms without an interrupt, and then asks for the program's version. The log line is "A14 video: talk: start=1 ... started=1 ... version=1" with the version text. Checked on the host against a model of the program first. On the laptop the program has not said ready yet.
- a14-usb-61 on the laptop: power on step=0 again, but the test found no free context bank in the SMMU \(picked=2\) and so started nothing. It took a bank for free only if its control word read 0, and no bank from 71 down did. Now a bank is free when no stream goes to it and its on bit \(bit 0\) is clear; the other bits are put back when the test ends, and the log line names what the bank read as found and after switching on, how many banks are on, and what banks 71, 40 and 5 read.
- a14-usb-65, 67, 68, 69 and 70 on the laptop ran the test without the new rule for a free bank and stopped at the same place as 61 \(picked=2\), so they add nothing. With the new rule the program is told to go on for the first time; one start that does not live through the test is now enough for the next starts to skip it \(it was two\), until tools/deploy-usb-root.ps1 clears the mark.
- Each round of the test now also logs what the program left in words: the first 96 characters of its last-word note and of its debug queue, its status and interrupt registers after the messages, and a refusal of our translation that came after the first look \("A14 video: round N: status=.. interrupts=.. note .."\).
- a14-usb-70v on the laptop \(366 s, no freeze\): the new rule finds a bank \(69\), whose control word held chance values \(1ee3e706; banks 71, 40 and 5 likewise\), and only one bank of 74 is on. Switching it on was refused by the test itself: 0x1027 was written and 0x27 came back, so this SMMU does not keep bit 12, which the test demanded. The program was not started. Now the test demands on, the fault bits, the tables' address and a stage 1 bank, clears the bank's own control word \(ACTLR\) first, and logs every word it reads back \("A14 video: translation: read back ..."\).
- a14-usb-71v on the laptop \(473 s, no freeze\): the translation is on in bank 71 \(control 0x27, tables and kind read back as written\) and stream 0x1940 goes through it. The secure firmware started the program, and the program ANSWERED for the first time: status 4, which Linux names "invalid setting for uc\_region". So the program runs behind our translation and read the registers; neither the SMMU nor the bank reported a refused access \(bit 10 of a bank's status is set in every bank and stays\). It refused the address of the shared queues, 0x01000000, which lies inside the ranges that the secure firmware protects. The queues are now at 0x25800000, the first address above them \(where UniXNU/QcomIris starts too\), and all 4 MiB that the program is told are mapped.
- The same shared memory is also mapped at 0xdfc00000, the upper end of what Linux gives the decoder. If the program answers 4 to 0x25800000 too, the next round of the same start tells it that address; the log names the address of each round \("round N: queues at .."\).

### Completion criteria {#video-completion}

- Stage 1: the log has "A14 video: asked about ... taken=1" with the name of the file that the secure firmware takes.
- Stage 2: the decoder has power, the secure firmware starts its program, and the program reports its version.
- Stage 3: the kernel decodes a test picture and compares it with the expected one.
- Stage 4: VideoToolbox decodes H.264 and HEVC on the decoder.
- Stage 5: a new wallpaper appears without a wait, and Safari plays video on the decoder.

### Current limits {#video-limits}

- No video is decoded. In a14-usb-71v to a14-usb-74 the decoder's program starts and answers with an error \(status 4\), and the test stops it again.
- For longer runs Linux also asks for the supply MMCX and for bandwidth on the multimedia bus. Both are shared with the display and are not decided.
- Whether macOS decodes the pieces of a still picture through VideoToolbox's paravirtualized decoder is not known.

### Next action {#video-next_action}

- Tell the secure firmware the protected ranges again after each start of the program, because it compares the queues' address with them. Expected: ready=1.

### Evidence {#video-evidence}

- `device`: [The decoder has power and its program starts and answers with status 4 \(ready=0\). No video is decoded.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [Stage 1 is complete: the secure firmware takes the headers and hashes of qcvss8380\_pa.mbn \(taken=1\). The system keeps running after the question.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `source`: [Stage 2, second part: a translation in the SMMU and the first words to the decoder's program. The first part ran in a14-usb-50: power, start and stop all answered 0/0.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/package/a14-video/A14Video.cpp)

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- PSCI CPU\_OFF, SYSTEM\_OFF and SYSTEM\_RESET of the firmware.
- GPIO 92 \(lid\), 67 \(keyboard\) and 3 \(touchpad\).
- Power button: status register 0x1310 of the PMK8550, device 0 on the first SPMI bus, bit 7 \(Linux pm8941-pwrkey.c and x1e80100-pmics.dtsi\), read through the arbiter's observer at 0x0c440000.
- Temperature sensors TM0 and TM1 for the CPU, tsens2 for the GPU.
- The laptop's controller \(EC\) at I2C address 0x5b on 0x00b94000, GPIO 20 and 21. Its registers are in the ACPI tables, DSDT of BIOS UX3407QA.305 in aarch64-laptops/build, and were measured under Linux on a UX3407QA by brittosaji19/asus-zenbook-a14-linux \(fixes/ec\).
- The battery manager in the audio processor's full image, GLINK channel PMIC\_RTR\_ADSP\_APPS.

### Configuration {#power-configuration}

- IOKit power management is on. active-event-sources=0 disables it and sleep with it.
- The addon sets the display to 10 minutes and the system to 1 minute more, once.
- a14-battery=0 leaves the battery out, 3 leaves only the USB-C ports' part out, 2 runs the QEMU test. Without the argument it is on. It needs a14-audio=1.
- a14-heat=0 disables the temperature control, 2 and 3 run QEMU tests. Without the argument it is on. It needs a14-input=1 for the fan.

### Procedure {#power-procedure}

- g++ -std=c++20 tests/a14-sleep.cpp -o /tmp/a14-sleep &amp;&amp; /tmp/a14-sleep. Expected: "a14-sleep: PASS".
- Run the sleep test of docs/linux-build.md in QEMU. Expected: "unarmed=0 core failures=0".
- Write the drive with tools/make-usb.ps1 and start from it as in docs/first-boot.md. Expected: the desktop.
- Choose Sleep in the Apple menu, press a key, then decode kernel-boot-log.bin with tools/read-yoga-boot-log.py and search for "A14 sleep".

### Development findings {#power-findings}

- In a14-usb-69 the power button put the laptop to sleep, woke it with the screen on 0.4 s later in four of four sleeps, and turned on a screen that macOS had turned off.
- The battery's own rate right after a sleep was 5.98 W in a14-usb-48 \(775 s\) and in a14-usb-49 \(741 s\). The GPU kept the clock that it had before the sleep. Now it goes to 550 MHz. Two more bits of kern.a14\_rest, off by default: 8 lets the last core rest with its whole cluster \(PSCI 0x01000054, cluster\_cl5 in hamoa.dtsi\) and the GPU go to 280 MHz, after which the log has the chip's own sleep counts from 0x0c3f0000. 16 switches the GPU off on the last core and starts its management processor again at the wake \(A14GpuRest.h\), and the driver's own recovery sets up the rest. If it does not come back, the bit is cleared. QEMU has no GPU and refuses the cluster state. In a14-usb-72 bit 8 saved nothing that can be measured. Bit 16 is not tested on the laptop.
- sysctl kern.a14\_nap=N \(10 to 3600\) sends the laptop to sleep and wakes it after N seconds, to measure the steps of kern.a14\_rest with nobody there. A sleep that is asked for otherwise has no such end.
- In sleep 7 cores are off and core 0 waits in WFI. It reads the lid, keyboard and touchpad pins, and the state of the USB ports \(area of the ports\), ten times per second. All devices keep their power, so the USB drive stays connected. Changed data is saved before. The Wi-Fi radio is off \(area network\).
- In a14-usb-48 the laptop fell asleep by itself on battery \(Idle Sleep\) and slept for 775 s until a key was pressed.
- In a14-usb-44 a sleep did not happen: exactly 30 s after the request the power manager stopped waiting for an answer, and by then the laptop was being shut down. No name was logged, so it was most likely a program that had ended by then, because a driver would have been named. Which one is not known. a14-sleep-names.patch names whoever has not answered after 6 s \("A14 sleep: no answer after 6 s", then "PM notification timeout" lines\). In a14-usb-45 the sleep worked and no such line appeared.
- The keyboard light is turned off before the files are saved for a sleep, see the area input.
- A14Rest.h and A14Sleep.cpp can switch more off, each by a bit of sysctl kern.a14\_rest: 1 the internal drive and its link after 30 s without a read \(area internal-drive\), 2 the picture stream to the panel during a sleep, with the link still trained, 4 from the next sleep on the power of the UFS block, which this laptop does not use, and the clocks of two USB controllers without a socket. All are off by default. Bytes 33 to 35 in the header of a14-adsp.bin keep the choice and note a sleep or a step that did not come back, after which the next start sets the choice to 0. Each start logs which power switches of the global clock controller are on \("A14 rest: power on for"\). In a14-usb-54 and a14-usb-72 the bits 1 and 4 saved nothing that can be measured. Bit 2 is not tested on the laptop.
- WindowServer turns the display off with an empty picture. The driver fills the framebuffer with black, which is dark on an OLED panel.
- The battery's level, charging state, voltage, power, temperature and size come from the audio processor in the messages of Linux's qcom\_battmgr for x1e80100. A14BatteryService.cpp passes them to powerd as an IOPMPowerSource, after UniXNU-sheng. The driver only asks. It does not change how the battery is charged. At 3 percent without a charger it puts macOS to sleep, and at 1 percent with less than 10.5 V, still awake, it shuts macOS down. Both are not tested on the laptop. In a14-usb-41 the messages had Linux's layout and the level was right. The firmware does not say the design voltage, and the rate is below 0 while the battery is used.
- In a14-usb-41 the laptop did not charge: with a charger in the second USB-C port the firmware said "discharging, no charger" for the whole run, from 2.3 s on, before the USB ports' code started. A14PortTalk.h registers for the ports' messages and answers them, as Linux's pmic\_glink\_altmode.c and ucsi\_glink.c do. In a14-usb-43 that did not make it charge.
- In a14-usb-43 the firmware said about once a second that the second USB-C port was in use again. Once, for 6 seconds, it named a charger with 3 A by the Type-C resistor and no power delivery contract. The status of the ports missed the boot drive and a hub that worked. A14ChargeLog.h reads the charging part's own log.
- In a14-usb-44 the laptop charged for 51 seconds with the charger in from the start \(external=1 from 1.65 s\). Then the port was empty, and when something was connected again 2.7 s later, the firmware found it anew about once a second and never charged. At the start the link was looked at every 3 ms, later every 100 ms. So the firmware may miss the charger's 30 ms while it waits for the answer of the driver. The link is now looked at every 3 ms for 4 s after each message of a port, for 30 s at most.
- In a14-usb-45 every message of the ports was answered within 4 ms and the laptop still did not charge, so slow answers were not the cause. The charging firmware's own log shows a power delivery hard reset every 1037 ms: the charger's offer comes twice with the same number, the second copy is dropped, the firmware's own message that is being sent is discarded, and 26 ms later the charger resets the port. 125 ms after the port's power is back, before the offer, the firmware asks for a lower power mode. Whether it is too slow in that mode is not known.
- In a14-usb-46 ringing the audio processor's doorbell and a reset of the port did not help: a power source of 60 W was in the second USB-C port from the start \(whether it was the usual charger is not known\), and the talk with it failed about 260 times. Charging began between 257 and 291 s, perhaps after something was plugged in anew, and lasted until the end, over a sleep.
- The charging log of a14-usb-46 has whole rounds: the charger does not hear the receipt for its offer and sends the offer again, 2.0 ms after the first. The firmware's request goes to the transmitter 1.2 to 1.3 ms after the first, so while the second is on the line, is dropped, and is not sent again. Why the first receipt is lost is not known.
- A14PortTalk.h and A14ChargeLog.h now try to move that request in time. The firmware writes about 60 log lines between the offer and the request. Four ways take turns, eight rounds each: no log, no log and doorbell, all of the log, all of the log and constant questions for it. The way that worked is kept for the next charger until the next start. The port is no longer reset. In a14-usb-48 the charger was in from the start. The firmware accepted it 3.2 s after the kernel without starting over \(loops=0\), so none of the four ways was used. It supplied the laptop until it was unplugged at about 745 s. The battery was full, so the log has charging=0 full=1.
- In a14-usb-49 the usual charger \(USB power delivery revision 2.0, 60 W\) was accepted twice and refused about ten times, and a 67 W charger of another make was accepted three times out of three. Every acceptance came in the first talk after the charger was plugged in. Once that first talk had failed, every later round failed the same way, in each of the four ways, so moving the request in time is not the cure. In a failing round the charger's reset comes 26 ms after its second offer, which is its wait for a request: the receipt for the second offer is heard and only the first is lost. Between the two the firmware rewrites the message header register, 0.5 ms after the first offer. Whether that is the cause is not known, because the log has never had a first talk. The firmware now writes its log while the port is empty and for a charger's first two rounds, and the log is read closely from the moment a charger is plugged in, up to eight times in a start. This is for finding the cause and is not a fix.
- The power delivery transmitters of the USB-C ports are fed through ldob2 and ldob14, and those through the converter bob1. The charging firmware asks for the two regulators itself. Linux also asks for bob1, at 3008 to 3960 mV in its forced mode, for as long as one of its regulators is on, and this port never did. A14Audio.cpp now asks for bob1 at 3296 mV in the forced mode before the audio processor is started; a14-battery=4 leaves that out. The thought behind it: in a light-load mode the converter answers a sudden load slowly, so the first receipt for a charger's offer comes out too weak and the one after it does not. That would fit the lost first receipt in a14-usb-45 to 49 and the same charger working under Windows, but it is not confirmed.
- a14-usb-51 has the firmware's log of first talks. The charger that always works speaks power delivery revision 2.0 \(the firmware's SpecRev 1, three retries\), the 60 W charger that mostly fails speaks 3.0 \(SpecRev 2, two retries\) and sends its offer twice, 2.0 ms apart. The firmware does the same steps at the same times for both. The one first talk of the 60 W charger that worked was one in which the firmware's writes to the chip took about twice as long as usual, so its request most likely left after the second offer. For a new charger's first two rounds the battery is now asked for its status without a pause, to keep the firmware's bus to the chip in use.
- a14-usb-54 had both changes, the vote for bob1 and the battery asked without a pause: the 60 W charger was again accepted in one of six tries, so neither is the cause, and the second is taken out again. What the logs of 51 do show: the laptop itself starts over, 26 ms after its request was dropped, and after that the firmware writes the chip's role and revision \(register 0x40 of the SMB2360's power delivery part\) before it turns the receiver on again and never after, and such a round failed every time. In a new plug-in it writes it once more right after the receiver is on. The chip makes the receipt for an offer from that register. So the kernel now reads the registers 0x40, 0x46, 0x4c and 0x4b of each power delivery part through the arbiter's observer, every 3 ms while a port is busy, and logs each change. It writes nothing to them. Also fixed: a plug-in used up all eight close readings of the firmware's log within 20 ms. Host test only.
- a14-usb-61 ran that: the 60 W charger was refused six times of six and the other charger accepted at once, but the chips' registers were printed once and never changed in 1750 s, not even at the acceptance, the chip of device 11 did not answer, and the port that feeds the drive read as a sink. So it is not known which chip is which port, or whether the readings are live. And a charger that was in at the start used fifteen of the sixteen close readings of the firmware's log in one round, so the six tries were not read closely. Now the Type-C part of each chip is read too \(peripheral 0x15: attached, state, which way up, power present\), which has to change with every plug, with the receiver's state and size; the chips are printed at every announcement of a port, changed or not, with the arbiter's reason when a read fails; and only a new plug-in gets a close reading. Host test only.
- The log has the energy left and the rate once a minute, and before and after each sleep, to work out how much power the laptop uses awake and asleep.
- The EC runs the fan, from a CPU temperature that the system has to write to its register c6:00. Windows does so through ACPI. Without that the EC keeps the value of the start, 75 C on the Linux user's laptop, so the fan runs all the time and does not follow the real heat. A14Heat.cpp writes the hottest CPU or GPU sensor every two seconds, also in sleep, and nothing else. When the sensors say nothing it writes 90 C, also after a panic. a14-usb-42 did so for 240 s without a failure: the EC had 75 C and 3286 rpm before, then 3836 rpm at 55 C and about 4400 rpm at 63 to 67 C, with 52 to 57 C on the board. So the speed does not depend on the told temperature alone. In a14-usb-43 its writes in a sleep of 5 s worked \(told=3 missed=0\), and the EC still had the last value of a14-usb-42 after the laptop had been off. So before turning off or restarting it writes back the first value it read, 75 C at least. In a14-usb-45 the EC had 75 C at the start. The writes in a sleep of 46.5 s worked \(told=24 missed=0\), and the owner reports that the fan was off during the sleep.
- The CPU clock limit comes down in steps of 10 percent to 50 from 98 C, and from 85 C while the fan is not known to follow. For the EC's board sensor, which Windows keeps at 62 C, each degree has its level: 96 percent at 58 C, 6 less for each degree more, 68 at 62 C, and a trim of 0.2 percent for each degree away from 60 C and half second, between 4 up and 12 down. From 63 C it goes down fast, and once the board is below 62 C it is back at the level at once. The board is read every half second from 55 C on. The rules before took steps for each change and went too far, because the sensor is some seconds behind the heat. In a minute of full load a14-usb-48 \(fast steps from 62 C\) swung between 45 and 100 percent. a14-usb-49 \(from 60 C\) and a14-usb-54 \(from 59 C\) fell to 44 percent after 8 s, stayed there for ten seconds and settled at 68 and 64, with the board at 66 C at most in 49. a14-usb-50 \(from 57 C\) had 55 percent at the least. In 50 and 54 the limit came within the first two seconds of the planets test, which then ran at half and at 62 percent of its speed in 49. This rule has run in later images, and the speed test has not been compared again. A model fitted to these four starts and their logs expects 54 percent at the least, 69 on average, the planets test at 83 to 88 and the board 1.3 C cooler than with the rule of 54. A14CpuPower.cpp carries out the CPU limit. The GPU goes to 825 MHz at 90 C and to its low clock at 98 C. In that start the board reached 62 C twice in a speed test, with the chip at 82 C, and the limit went down to 1488 and 1622 MHz.
- The hottest CPU sensor in the logs of a14-usb-25 to 40 is 74.2 C, in a14-usb-42 74.6 C, and no busy core was below its usual clock.
- The firmware leaves the critical limits of the CPU and GPU sensors open \(0x7ff, no interrupt on\). When a sensor has 115 C for two seconds, as in Linux and Windows the limit for turning off, A14Heat.cpp shuts the system down, and cuts the power 30 s later if it is still as hot. This has only run in QEMU. The hottest sensor in a14-usb-44 is 76.1 C, in a14-usb-45 78.5 C, in a14-usb-46 79.7 C, in a14-usb-48 88.0 C and in a14-usb-49 96.6 C, both in a speed test.
- XNU does not finish the power notifications at shutdown in this port. a14-power-down.patch calls PSCI SYSTEM\_OFF or SYSTEM\_RESET after the file systems are unmounted.
- A14PowerButton.cpp reads the level of the power button 20 times a second, and 40 times a second in a sleep. A press of up to two seconds sends the laptop to sleep when the button is released, or turns the screen on when macOS has turned it off. A press ends a sleep. Presses in the three seconds after a wake do nothing. A press on the way to a sleep, from half a second after the first, is kept and ends the sleep at its first look, because macOS needs about six seconds until the laptop sleeps and nothing stops it on the way. It never writes to the PMIC, so the firmware's own long hold still turns the laptop off. The same way of reading worked on the laptop for the USB repeater on the second bus \("A14 ports: repeater=8080"\). In a14-usb-54, 65 and 67 the button sent the laptop to sleep, and did not wake it in 67, where a key did 6.2 s into the sleep. The tap in 67 took 67 ms, the sleep looked every 100 ms, and it began 6.6 s after the press, with every press in between dropped. Both are changed, but the log could not show which of them it was, or whether the button can be read in a sleep at all. So each wake now logs "A14 power button: in the sleep looks= failed= down=". In QEMU, with a pretend key in place of the arbiter, a tap of 40 ms in the sleep and a press on the way to it both woke the system. In a14-usb-68 the first press woke the laptop, but the screen stayed off until a key was pressed: the lid's message ends the sleep, and macOS turns the screen on only for an event of a keyboard, mouse or trackpad \(read from what the laptop did, not from macOS itself\). So after a press that wakes, and one with the screen off, the keyboard's device now also sends a tap of the left Shift key, up to four in 6 s until a picture is shown \(ScreenOn and ShiftTap in A14PowerButton.h, log "A14 power button: picture after"\). QEMU: one key down and one up come out of the event driver. It has no WindowServer that turns a screen on.
- The touch that selects Sleep in the menu can wake the laptop again. a14-usb-38 did so after 2.9 s. A touch now counts only after the touchpad was quiet for one second.
- YogaUsbTransport.cpp has a14\_drive\_file\(\), which reads blocks of a file on the USB drive for the video decoder's test. It reads only when called and changes nothing in sleep or wake.
- package/a14-video/A14VideoPower.h is the video decoder's clocks and power domains, not the laptop's power. Its test asks for the voltage MXC for a few seconds, 110 s after the start, and takes the request back. If the camera's test asks for MXC at the same time, the later request replaces the earlier one: the two must not overlap. Nothing of it runs in sleep.

### Completion criteria {#power-completion}

- Sleep from the menu, by the lid, by the power button and by the idle timer, and wake by the lid, a key, a touch, the power button and a USB mouse or keyboard.
- Shut Down turns the laptop off.

### Current limits {#power-limits}

- A sleep uses 5.1 to 5.4 W \(a14-usb-72\), measured in sleeps of 5 and 38 minutes. Wi-Fi is off in it. The GPU and USB stay powered.
- In a14-usb-44 the laptop stayed awake after one request to sleep. The cause is not known.
- Waking by a mouse is confirmed for the USB-A port only. A closed lid ignores the mouse and the power button.
- Charging depends on the charger. A 67 W one is accepted each time. A 60 W one and the main socket of a 100 W one are accepted only some of the times. The second socket of the 100 W one, with 18 W, is accepted each time while the laptop is awake.
- The fan's speed cannot be chosen, the EC decides it.
- The sleep at 3 percent of battery and the shutdown at 1 percent are not tested on the laptop.

### Next action {#power-next_action}

- Find out what keeps the chip out of its deep sleep.
- Compare the first messages of the charger that fails with those of the one that works.

### Evidence {#power-evidence}

- `device`: [A charger is accepted \(external=1 charging=1\). The fan follows the measured temperature.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [Charging starts five times \(external=1\), after many failed rounds in the first minutes. A sleep of 741 s is ended by the touchpad with 0 core failures and takes about 6 W.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [Sleep by the idle timer: 775 s, ended by a key with 0 core failures, and the fan controller gets the temperature in sleep \(told=388 missed=0\). A charger that is in from the start supplies the laptop from 3.2 s on \(external=1\).](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [The laptop charges \(external=1 charging=1 from 291 s on, 97 to 99 percent\). A sleep of 8.8 s from the menu is ended by a USB mouse with 0 core failures, and the fan controller gets the temperature in sleep \(told=5 missed=0\).](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [A sleep of 46.5 s from the menu, ended by a USB mouse with 0 core failures. The fan controller gets the temperature in sleep \(told=24 missed=0\). external=0 throughout, and the battery falls from 97 to 91 percent.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [The battery charges until the charger is unplugged at 53 s, does not charge when it is plugged in again, and falls from 97 to 93 percent. A sleep from the menu is requested and does not happen. The fan controller gets 57 to 75 C with 0 failed transfers.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [One sleep of 5.2 s from the menu, ended by a key with 0 core failures. The fan controller gets the temperature in sleep as well \(told=3 missed=0\). external=0 throughout.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The EC accepts the measured temperature, 55 to 67 C, with 0 failed transfers. The fan runs at 3836 to 4418 rpm in the four readings.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [macOS shows the battery level, which falls from 99 to 96 percent in 6 minutes. The log has external=0 and charging=0 throughout.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `device`: [Two sleeps from the menu, 9.8 s and 31.9 s, each ended by a key with 0 core failures.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [One sleep from the menu, wake by the touchpad with 0 core failures, Shut Down turns the laptop off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.
- `source`: [Sleep and wake by the lid worked in the development build 7242301.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/results.md)

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- kernel-boot-log.bin, a preallocated file of about 4 MiB on the USB drive.
- Python 3 in Windows for the decoder.

### Configuration {#diagnostics-configuration}

- vc-text=1 shows kernel text on the panel. exec-log=1 logs started processes.
- yoga-usb-cdc=1 with yoga-early-usb-debug=1 enables a console over the USB-C port nearest the user. It requires a14-usb-port=0, so that the console and the boot drive use different controllers.

### Procedure {#diagnostics-procedure}

- Run python tools\\read-yoga-boot-log.py E:\\UniXNU\\macos-27.3-26C5035r\\kernel-boot-log.bin &gt; boot.txt. Expected: the log up to the last save.
- When no log is committed, photograph the panel. The kernel then stopped before USB storage started.
- Read https://unixnu.com/porting/log-capture for the common methods.

### Development findings {#diagnostics-findings}

- Drawing one line of text on the panel takes about 10 ms, so the text console is off by default.
- The log continued only until the first picture turned the text console off. a14-log-without-console.patch removes that dependency.
- The saved log holds the first and the last megabyte of a start. In a14-usb-54 \(1026 s\) it was full after 15 minutes and 190 KB in the middle were lost, from 110.5 to 130.6 s, with the video decoder's test in it. A third of the text was the charging firmware's own log, which is wanted. A14LogNoise.h now leaves out about 400 KB of lines that say nothing about a fault \(programs that ended with status 0, the GPU driver's list of targets, launch constraints, unnested ranges\). tools/read-yoga-boot-log.py says "bytes omitted" where text is missing.
- Settings' Lock Screen page was blank because its program crashed: MKBDeviceGetGracePeriod, which reads the key store's configuration \(selector 31\), gave it nothing. The software key store now answers with a grace period of 0 s, which macOS took without an answer too. Setting another delay \(selector 8 is refused\) is not implemented. The page works in a14-usb-48.
- a14-usb-47 \(22620f9\) panicked at 17.4 s, at its first start: "IOGMD: not wired for the IODMACommand". loginwindow asks selector 31 with room for more than 4096 bytes, so IOKit passes the caller's pages as a descriptor, and YogaKeyEvents.cpp wrote to it without prepare\(\). That happens at every start, as soon as loginwindow runs. Both copies there now prepare and complete the descriptor, and a14-usb-48 starts and runs. yoga\_key\_test\(\) in YogaSwapTest.h asks the same way in QEMU, where loginwindow does not run in the display test: with the code of a14-usb-47 it panics from the same caller as on the laptop, with this one it passes \("Yoga key test: ... PASS"\).
- An APFS volume's role is in the registry \(Role and RoleValue of its IOMedia\). The line "A14 system volume" says how many of the two keys the volume at "/" got.
- The file date in Windows does not change when the kernel writes the log. Check the boot-args line to identify the image.

### Completion criteria {#diagnostics-completion}

- A completed run and a panic both leave a readable log on the drive.

### Current limits {#diagnostics-limits}

- There is no log before USB storage starts.
- A full log can contain network names and addresses. Do not publish it.

### Next action {#diagnostics-next_action}

- Record the last console lines of a start that fails before USB storage, in a photo with vc-text=1.

### Evidence {#diagnostics-evidence}

- `device`: [Three logs were decoded from the first kernel line to the end of the run.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The decoded log covers the run from the first kernel line to power off. The lines of the charging firmware are left out.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [The Lock Screen page of Settings and Control Center work, as the owner reports. The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [The decoded log covers the run from the first kernel line to power off. The lines of the charging firmware are left out.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [The decoded log covers the run from the first kernel line to power off. The lines of the charging firmware are left out.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-45.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `c880d93d3b3773e6f70d45a34cad5af68148c1b3`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-44.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `2c9a69cbd6f72aa1bfc4a72f8a59a92ffdf41aed`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-43.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1d53aafecfb5920b8bad93b722e5c673145422ea`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-42.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `08647a4c77ea457ead1c8a965d70d0f7b3cec1a5`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-41.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `cdf3ec143052988ecfeb82ae4ee5450ffe2a63f3`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-40.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `624fcd2cfdcfbbbc92c731685cd3846d38eb80fb`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [The decoded log covers the run from the first kernel line to power off.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- macOS 27.3 \(26C5035r\), downloaded from Apple by tools/usb-root.
- Mac-made seeds \(tools/pack-mac-seeds.py\).
- UniXNU.efi, DarwinBoot.efi and the prelinked kernel.

### Configuration {#packaging-configuration}

- board.toml \[payload\], \[payload.adt\] and \[payload.runtime\].
- tools/pack-stage1-esp.py writes the EFI partition contents and manifest.json with a SHA-256 for each file. This board has no boot.img, because UEFI starts the loader from a file.
- scripts/package.sh is used with --check only.

### Procedure {#packaging-procedure}

- From the UniXNU checkout, build and pack as in docs/linux-build.md \(Linux\) or run tools/build-on-mac.sh esp \(Mac\).
- Start the result in QEMU. Expected: stage 10 and "Yoga USB root extent missing".
- Run .\\make-usb.ps1 -DiskNumber N -Update. Expected: the first 12 digits of the manifest hash.

### Development findings {#packaging-findings}

- The addon's session.sh runs its graphics checks once for each kernel and graphics driver, not in every start, so a log without "A14 GPU check" lines is normal from the second start of a version on. The line "checks in this start" says which it was. It passes with simulated macOS programs \(tests/a14-session.py\).
- make-usb.ps1 refuses a disk that is not USB, or that Windows starts from. It reads the written files back and compares their hashes.
- Kernel \_\_TEXT must fit a gap of 0x1db750 bytes between Apple's kernel extensions. Constant tables and strings are placed in \_\_DATA\_CONST when the prelinker reports "No room". The tables of NativeUfs.cpp \(150 KB\) went there after a14-usb-53, which leaves about 140 KB.
- Two faults of Linux builds are invisible to hash checks: the CPU subtype of the kernel entry, and C++ member function pointers that iig signs wrongly. Starting each image in QEMU detects both.
- tools/gpu-addon-linux/codesign keeps the identifier and entitlements of a program that it signs again. bluetoothd needs its own.
- scripts/build-yoga-usb-storage.py lists each source file of package/yoga-usb by name. A14SystemVolume.cpp is in both of its lists.
- tools/deploy-usb-root.ps1 makes a14-video.bin from the Windows driver store at each deploy and clears the video test's mark. The firmware files stay out of the repository and the release files.
- tools/build-gpu-addon.py leaves shader sources of apps to Apple's compiler service. The Metal bundle's CDHash changes with it, so the trust cache has to be made again.

### Completion criteria {#packaging-completion}

- The written files match the manifest.
- The image starts on the laptop.

### Current limits {#packaging-limits}

- Built images contain Apple's kernel extensions and must not be distributed.
- The workflow stage1-kernel.yml uploads images in private repositories only.

### Next action {#packaging-next_action}

- Run tools/pack-mac-seeds.py and tools/mac-seeds/make-seeds.sh from the current source on a Mac.

### Evidence {#packaging-evidence}

- `device`: [The image a14-usb-74, manifest 6ce266914de3, was written to the USB drive and starts.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-74.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `device`: [The image a14-usb-49, manifest b3841ab139c5, was written to the USB drive and starts.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-49.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `36324dd52450ee537409a3b63769d92a215f7db5`.
- `device`: [The image a14-usb-48, manifest 59cb921be44c, was written with make-usb.ps1 and starts. It includes a14-video.bin.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-48.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `f10ea366cc559f3ffa865350c051a5856f85c40e`.
- `device`: [The image a14-usb-46, manifest c490c8a69342, was written with make-usb.ps1 and starts. It includes patches/armcpu/a14-cpu-power.patch.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-46.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `1078dce973f6dc6aff01b3ec37b3936539ac42a5`.
- `device`: [The image a14-usb-39, manifest 496a8d0394a3, was written with make-usb.ps1 and starts.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-39.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `fce2243ec9361acbb9e87b2ba94b2683f38e849d`.
- `device`: [The image a14-usb-38, manifest b72aad034160, was written with make-usb.ps1 and starts.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-usb-38.txt)
  Command: <code>tools\make-usb.ps1 -DiskNumber N -Update, start from the drive, then python tools\read-yoga-boot-log.py E:\UniXNU\macos-27.3-26C5035r\kernel-boot-log.bin</code>. Revision: `0041640cdb18e06785ea2707d2a65e83270d0c91`.

## boot-menu {#boot-menu}

`implemented`

### Hardware and dependencies {#boot-menu-inputs}

- UniXNU's boot manager at 6f346bb.
- Windows' own boot option in the firmware.

### Configuration {#boot-menu-configuration}

- tools/boot-menu.toml, for an installation on the internal drive only. The USB drive does not use it.

### Procedure {#boot-menu-procedure}

- Build the boot manager with patches/boot-menu/unixnu-boot-menu.patch as in docs/boot-menu.md.
- Run python3 tests/emulator/boot-menu/run.py with the options in docs/boot-menu.md. Expected: "boot menu: PASS, 7 cases".
- Run python3 tests/emulator/boot-menu/install.py with the options in docs/boot-menu.md. Expected: "install: PASS, 8 cases".

### Development findings {#boot-menu-findings}

- On 2026-12-28 the steps of the installer ran on one laptop: C: smaller, two new partitions, the files of macOS, the menu, a trial start, two starts that save files, and the menu first. No partition of the firmware or of Windows other than C: changed. chkdsk /scan found no problems before and after C: got smaller.
- The kernel for that has more patches, which write to macOS's own partition only. They are not in this repository.
- Restore points, the page file and the end of NTFS's table of files \($Mft\) can keep C: from getting smaller. Windows names one file at a time. tools/look-at-c.ps1 lists all of them, and tools/move-table.ps1 moves the end of $Mft with FSCTL\_MOVE\_FILE.
- A file under $Extend\\$Deleted, deleted while a program has it open, can be in the way too. A restart of Windows removes it.
- Set-Partition -GptType gives a partition the unique ID of another one when partition numbers do not follow the places on the drive. The installer does not use it.
- The first starts from the internal drive are a trial: macOS saves nothing but its log until -Do SaveFiles. tools/test-install.ps1 ran all steps in Windows on a virtual drive. tools/read-internal-log.ps1 reads macOS's log from the drive.
- A menu that starts Windows' boot manager itself changes TPM register 4, to which BitLocker binds its key while Secure Boot is off. BootNext and a restart leave registers 0, 2, 4, 7 and 11 as they are without a menu.
- Ubuntu's AAVMF\_CODE.no-secboot.fd does not measure the programs it starts. The test needs AAVMF\_CODE.secboot.fd.
- BitLocker without protection \(manage-bde -status: Protection Off, no key protectors\) binds its key to nothing and never asks for a recovery key. Windows switches protection on when an administrator signs in with a Microsoft account.
- The boot files are larger than Windows' EFI partition of 260 MB, so the menu needs a FAT32 partition of its own.
- A kernel that knows only the 64 GiB disk does not open files saved on a larger one, and starts with an empty disk. An update compares the kernels' A14-STORE-FORMAT numbers for that.
- Versions 47 to 68 of the bundle have the same first disk and the same system policies, so an update between them replaces only files on "A14 boot".
- Windows' list of changed files \(the USN journal\) can lie at the end of C: and keep it from getting smaller. Windows names the file in event 259.
- Windows allows writes to a partition through the drive's handle only while no file system but RAW is mounted there \(WriteFile's documentation\). A partition with a type of its own qualifies.
- -KeepMacFiles compares the saved files with the first disk by the name that the kernel gives a disk above 2 GiB \(seedIdentity in UniXNU's SeedDisk.h\), not by the hash of scratch-data.img. The script used the hash before and refused every real mac-data.bin. For the first disk of versions 47 to 68 the name begins with 029f3d8f.
- tools/make-laptop-scripts.py makes a check that has no part that writes, and a locked script that sets BootNext to Windows' own entry. The test lists every command, method and Windows function that each can call. In QEMU the menu of the USB drive, which each start shows for 3 seconds, stops its countdown at a key, moves with Up and Down and restarts, and the drive's image stays the same.
- On the laptop, tools/test-move-table.ps1 passed on a virtual drive in Windows: the table moved, chkdsk found nothing, Windows made the drive smaller, and all files were right. The installer has steps for restore points, page file and table now, and tools/make-laptop-scripts.py makes shrink-c.ps1, which has these and Shrink and nothing else. They passed with stand-ins for Windows' commands.

### Completion criteria {#boot-menu-completion}

- Windows starts from the menu on the laptop without asking for the recovery key.
- macOS starts from the internal drive through the menu.

### Current limits {#boot-menu-limits}

- This can destroy Windows and every file on the laptop. One laptop has done it, once.
- The kernel in this repository only reads the internal drive.
- The steps of tools/install-internal.ps1 that change something are locked on real drives.
- An update of macOS there and taking an installation back ran on virtual drives and in QEMU only.
- A power cut while the table moves, C: gets smaller or the partitions change is not tested.
- Secure Boot must be off.

### Next action {#boot-menu-next_action}

- Run an update and take an installation back on a real drive.

### Evidence {#boot-menu-evidence}

- `device`: [macOS runs from its partition on the internal drive for 9 minutes after a choice in the menu, with a kernel that is not in this repository.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/docs/logs/a14-internal-74.txt)
  Command: <code>Start macOS from its partition on the internal drive, then decode its kernel log with tools/read-yoga-boot-log.py</code>. Revision: `792818c7ef5a950fe0ed9e29ff5f9dbb788c8202`.
- `source`: [Simulated laptops and images only: PASS, 8 cases. This test does not run in Windows.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/tests/emulator/boot-menu/install.py)
  Command: <code>python3 tests/emulator/boot-menu/install.py --menu UniXNU.efi --loader XnuTest.efi --format FOLDER --work /tmp/install</code>. Revision: `03e16031c88f093d762dd8f4678d3979ba444ec5`.
- `source`: [QEMU only: PASS, 7 cases. A small test program took the place of Windows' boot manager.](https://github.com/Ozymadias878/UniXNU-Zenbook/blob/0bb22a91607adf8c2bebcb38f4b1707c1bfda4ee/tests/emulator/boot-menu/run.py)
  Command: <code>python3 tests/emulator/boot-menu/run.py --menu UniXNU.efi --loader XnuTest.efi --old-menu BOOTAA64.EFI --work /tmp/boot-menu</code>. Revision: `03e16031c88f093d762dd8f4678d3979ba444ec5`.

</div>
