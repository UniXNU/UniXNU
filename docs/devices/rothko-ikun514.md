# Redmi K70 Ultra / Dimensity 9300+ \| iPhone iOS 27.2.1 candidate \(ikun514\)

[ikun514/K70U-UniXNU-Port](https://github.com/ikun514/K70U-UniXNU-Port)

<div v-pre>

K70U iPhone iOS 27.2.1 candidate. F17 observed an IOAESAccelerator wait after boot CPU registration. No verified root mount or iOS user space.

Source record: [porting.toml](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/porting.toml), `55e382241bf1676ee89390069bc7352edaf9d658`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `host-verified` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- 24B156 iPhone18,2 profile and MT6989 SoC pin

### Configuration {#configuration-configuration}

- board.toml selects the external ios-27.2.1-24B156 profile for rothko.

### Procedure {#configuration-procedure}

- Compare IPSW identity, phone ADT and source revision using scripts/verify-rothko.py --profile.

### Development findings {#configuration-findings}

- F20: CHOSEN RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback marker. The requested UUID is a reference value. No IOMedia selection or mount.
- F20 alone requests the pinned iPhone OS volume UUID. The 14260-byte ADT passed readback, three invalid selector cases were rejected, and 21 diagnostic sites were emulated. UFS stays disabled.
- F19 omits root-matching and rd. XNU has a default HFS matching path.
- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- The shared F15-F17 fileset includes IOCryptoAcceleratorFamily. Board includes lack SoftwareAES, and the 988d8af catalog does not list the 24B156 iPhone ABI for that component.
- F17 observed an IOAESAccelerator wait after boot CPU registration.
- F16 reached an unbounded IOKit matching wait during top-level publication.
- F15 completed typed notification delivery and boot CPU registration. Eight probes do not imply eight running cores.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- 283db29 resolves the 4 KiB iPhone18,2 profile and applies 103 common patches, then the stack and notification handler device patches.
- The memory\_revision field identifies the post-build source correction for the 12 GiB layout. The independent shim\_revision pins the one-page K70U handoff and emulator. The RELEASE build at db63110 used the firmware\_lab entry, which records the isolated UEFI branch and its sibling core and DarwinBoot revisions. The main resolver selects arm64e and 104 patches for the external iPhone profile. The isolated Linux build uses five archive commands and checks the device ArmCpu path before compilation. The board check compiles the DTS with the pinned MT6989 include. The optional local Android DT comparison resolves named SPI and DSI fragments. The offline ADT test reads back 20 nodes including 8 CPUs and an empty chosen memory-map.

### Completion criteria {#configuration-completion}

- Resolve a complete arm64e source tree with no legacy device patches.

### Current limits {#configuration-limits}

- Strict prelink covers only the selected closure. Runtime ABI compatibility is unverified.

### Next action {#configuration-next_action}

- Keep F20 matching and default scheduling. Qualify the IOBlockStorageDevice interface, DMA handoff, isolated read-only media and actual OS UUID before expecting a root match.

### Evidence {#configuration-evidence}

- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `host`: [31 executable kexts and 7 KPIs, zero missing and zero stubs.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Run strict_fileset.py for F01 with the 24B156 manifest and matched reference</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `host`: [UniXNU selected the arm64e phone profile and applied 103 patches to ac9718fb. The resulting tree matched fe0381d9. No compilation or hardware run.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/iphone-check.md)
  Command: <code>python scripts/resolve-iphone.py ../deps</code>. Revision: `8eacda86ebe26dd71f618b04f737f75842777617`.
- `host`: [Clean native-only arm64e link passed with 103 patches. SHA-256 104791f0e8298391a9d78870b59aa843572167153f606b190a8c35f3a1993347.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Silicium-Rothko, DarwinBoot and MT6989 memory map

### Configuration {#firmware-configuration}

- board.toml retains the external Silicium-Rothko platform reference.

### Procedure {#firmware-procedure}

- Establish a recoverable non-LK boot path and reconcile the firmware reservations.

### Development findings {#firmware-findings}

- F22 observes UFS power and queue state at cold entry only if earlier clock, power, CAP and HCE conditions allow it. No MMIO writes. The 11 emulation cases reached TCR.
- F21 adds pre-MMU TOPCKGEN and conditional UFSCFG\_AO status reads to the F20 selector experiment. Six emulated entry cases. UFS controller and DMA stay disabled.
- F20 alone requests the pinned iPhone OS volume UUID. The 14260-byte ADT passed readback, three invalid selector cases were rejected, and 21 diagnostic sites were emulated. UFS stays disabled.
- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- The iPhone 24B156 fileset declares whole-disk APFS matching. Removed size-based media mutation, forced client termination and legacy synthetic GPT code from the disabled UFS driver.
- F19 keeps default registration and drops high-rate worker and fault records. The 33 emulated sites include calls inside vfsinit, IOKitBSDInit and IOFindBSDRoot.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- F18 with kernel 283db29 retains default platform registration for the first time since the typed notification fix. Host emulation verified argument zero and 41 markers including configuration worker and BSD calls.
- F17 models bounded matching labels after TOPLST on 24 emulated sites. The F15 drivers and hardware policy remain unchanged.
- F16 host check passed 40 top-level publication and wait markers with the F15 kernel. No peripheral or storage changes.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F09 reached machine\_lockdown after OSKextRemoveKextBootstrap.
- F08 completed PE\_init\_iokit and initialize\_screen after adding AAPL,phandle.
- F07 reached IRQMAP 16. The GIC node has phandle but lacks AAPL,phandle.
- F06 completed IOLibInit and reached IODeviceTreeAlloc.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- F01 ran DarwinBoot from UniXNU and printed the window and video parameters after placing the fileset. Earlier results follow.
- The owner saw UEFI after selecting B with the 68e275f RELEASE. RELEASE 68e275f rebuilt with 54 modules, emulated to the first GIC read and checked against the current live FDT. UniXNU has an internal fallback menu. The synthetic ADT provided eight logical CPUs in two clusters and boot CPU 0. b1720b host run returns from rtclock\_early\_init and checks the bootstrap thread instead of returning at PE\_init\_platform. The iPhone18,2 24B156 V54AP customer erase identity and 15 configured fileset roots were checked against the Apple restore manifest and actual decompressed kernelcache. b1720a returned after PE\_init\_platform and used the inherited N12 36 command-mode display pipeline. b1720a retains the XNU checkpoint and the single DSI request, then observes the controller BUSY bit. b17209 returned after PE\_init\_platform and used the inherited N12 36 command-mode display pipeline. b17209 uses the K70U RothkoDisplayDxe register layout after XNU platform init. The UniXNU UEFI menu is not in this boot path. d02 retains the b17208 boot carrier and observes its actual kernel message instead of the unmodified UTS version. d01 retains the b17208 XNU probe and requires its completed marker before requesting display modules. b17208 passes the boot layer layout in Boot\_Video and calls a RAM renderer only on a successful PE\_init\_platform return. K70U-b17207/boot.lab.bin returned P:087bc001. Native arm\_init returned from PE\_init\_platform\(FALSE, BootArgs\). b17207 host run reaches PE\_init\_platform\(FALSE, BootArgs\) and returns after SecureDTInit. K70U-b17206/boot.lab.bin returned N:07e53ff1. Native startup set VBAR and SCTLR, then reached the first 19 arm\_init instructions. b17206 host trace executes the native VBAR, SCTLR and arm\_init prologue before a bounded synchronous exception. K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered. The diagnostic b17205 trial uses a private high EL1h synchronous vector at 0xfffffff007000a00 before the native VBAR switch. K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA. b17204 reaches the XNU VBAR handoff site and uses a separate stackless MMU trial with temporary vectors before returning to Linux. The b17203 lab shim saves EL1 stack and thread registers and stops before programming translation registers. The independent B carrier reached the native XNU entry and returned to Linux. Hardware Fastboot confirmed B after reset and A remained recoverable. b17202 instruments the lab Linux banner instead of the initrd and retains the same c94ea72 entry and return. Its boot key matches the live engineering B chain. B reached the lab Linux PID 1 with the b17201 signed set. The loader logged a rejected engineering root and continued on this unlocked device. Hardware fastboot did not enumerate on the requested reboot. A recovered automatically. b17201 has three independently built engineering images. The boot-only parent stays internal to the build. A was active and marked successful before the experiment. The b17201 probe uses the live 32-bit initrd bounds and a literal LZ4 mailbox. It returns to the reference Linux entry after the XNU argument loads. The optional 68e275f FAT12 driver accepted M01 under mocked boot services on the phone. Core 988d8af can also show its built-in menu with no external config. After set\_active b the first Fastboot session still reported a. A fresh session reported b and two remaining retries. After explicitly selecting a, a new bootloader session confirmed a and Android completed. B has a recovery fragment but its existing boot key field differs from the new lab key. A remains active. After recovery, six retained boot\_a metadata header errors were found with a boot header assertion. No matching XNU marker was found. Restoring the reference boot\_a returned Android A with Root. This is not a result for the UEFI FD. The isolated entry diagnostic is independent of the UEFI FD. Its exit returns to the reference Linux Image without installing XNU translation tables. Do not deploy db63110. The Android live FDT showed three overlapping allocations and firmware 4dffe3f trims those regions. The isolated Linux kernel build excludes UEFI and passes --skip-prelink. The CPU-only ADT omits root-matching. The RAM-only transfer succeeded but the bootloader rejected the boot command. No probe executed. A is marked successful and B unbootable with zero retries. Fastbootd reports no snapshot update, zero bytes for system\_b and vendor\_b, and no usable vendor\_boot readback size. The upstream loader parsers accepted the native kernel and test ADT inside an Android process. The checker builds only parser and placement code. No UEFI allocation or kernel entry occurred. The earlier BROM incident remains unresolved. A separate firmware\_lab pin selects the read-only K70UTEST slice driver. Its entry and Block I/O ran with synthetic services in Android userspace. The RELEASE FD linked and passed build image validation for 54 modules. Its decompressed volume contains the new slice driver, DarwinBoot and UniXNU at the reported file offsets. Arm64 emulation with the separate shim reached ArmGicDxe and stopped before a physical register read. No hardware firmware dispatch was observed.

### Completion criteria {#firmware-completion}

- Verify handoff and storage ownership before any hardware run.

### Current limits {#firmware-limits}

- F19 has no system volume. No confirmation of XNU panel output or iOS user space.

### Next action {#firmware-next_action}

- Retain default registration and preserve the verified CPU and firmware handoff through storage bring-up.

### Evidence {#firmware-evidence}

- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. The synthetic ADT provided eight logical CPUs in two clusters and boot CPU 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. b1720a returned after PE\_init\_platform and used the inherited N12 36 command-mode display pipeline.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. b17209 returned after PE\_init\_platform and used the inherited N12 36 command-mode display pipeline.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. Native arm\_init returned from PE\_init\_platform\(FALSE, BootArgs\).](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. Native startup set VBAR and SCTLR, then reached the first 19 arm\_init instructions.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra boot\_b b17202 recorded X:425b7001 at EL1 through the XNU entry and boot\_args loads. Intentional return before MMU. Automatic fallback to A succeeded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/entry-b17202.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' | python scripts/entry/banner_evidence.py /local/K70U-b17202/boot.lab.bin /local/clean-native.macho</code>. Revision: `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.
- `source`: [RothkoRamDiskDxe publishes a bounded read-only volume. See docs/rothko-lab.md for the simulated Android harness.](https://github.com/ikun514/Silicium-Rothko/tree/db6311053464bbd1dbbfe313ce7b8d14eb68eed7/Platforms/Xiaomi/rothkoPkg)
- `host`: [Silicium-Rothko produced a 2097152-byte FD with 54 modules. No Android boot image or device execution.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>python3 Platforms/Xiaomi/rothkoPkg/DeviceBuild.py TARGET=RELEASE ENABLE_SECUREBOOT=0 FD_BASE=0x40400000 FD_SIZE=0x200000 FD_BLOCKS=0x200 DEVICE_MODEL=0 DISABLE_DEBUG_MACRO_CHECK=TRUE</code>. Revision: `db6311053464bbd1dbbfe313ce7b8d14eb68eed7`.
- `host`: [The db63110 FD dispatched ArmGicDxe under Unicorn 2.1.4 and stopped on GICD\_TYPER.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>python check_handoff.py shim.bin SILICIUM_UEFI.fd vendor_boot.img</code>. Revision: `48c5c0c8e14e55abd0dd564f724ab4ef44ee3163`.

## CPU and interrupts {#cpu}

`host-verified`

Components: `ArmCpu`, `MtkCpuFreq`.

### Hardware and dependencies {#cpu-inputs}

- MT6989 GICv3, PSCI and 13 MHz timer

### Configuration {#cpu-configuration}

- rothko\_defconfig requests ArmCpu and architectural timer support.

### Procedure {#cpu-procedure}

- Compare the SoC DTSI with the generated ADT and ArmCpu startup code.

### Development findings {#cpu-findings}

- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- F18 with kernel 283db29 retains default platform registration for the first time since the typed notification fix. Host emulation verified argument zero and 41 markers including configuration worker and BSD calls.
- F17 observed an IOAESAccelerator wait after boot CPU registration.
- F16 reached an unbounded IOKit matching wait during top-level publication.
- F15 completed typed notification delivery and boot CPU registration. Eight probes do not imply eight running cores.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F14 observed a kernel exception after PLATPM in platform expert startup.
- F13 reached the candidate start call during synchronous matching.
- F12 entered the CPU registration wait in kperf\_init\_early.
- F11 reached VMLIM\! after initiating IOKit service matching.
- F10 reached the \_\_PRELINK\_TEXT mapping update in arm\_vm\_prot\_finalize.
- F09 reached machine\_lockdown after OSKextRemoveKextBootstrap.
- F08 completed PE\_init\_iokit and initialize\_screen after adding AAPL,phandle.
- F07 reached IRQMAP 16. The GIC node has phandle but lacks AAPL,phandle.
- F06 completed IOLibInit and reached IODeviceTreeAlloc.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- BootCpuData, first thread and the configured 13 MHz time base were checked immediately after rtclock\_early\_init. b1720b host readback from topology\_info and the early clock reports eight configured CPUs, two clusters, boot CPU zero and a 13 MHz platform timebase. Android reports arch\_timer on GICv3 INTID 27. K70U ArmCpu uses ArmCpuStartupPolicy.h and omits obsolete framebuffer markers. The shared ArmDTPlatform is linked. The host test checks the device CPU affinities, GICv3, PSCI and 13 MHz timer settings. Android measured advancing 13 MHz counters on all eight CPUs across two runs. CPU 7 required a targeted sample while awake. The matching vendor base DTB maps node names to the same eight reg values used by the generated ADT.

### Completion criteria {#cpu-completion}

- Capture eight CPU starts and timer interrupts on the candidate.

### Current limits {#cpu-limits}

- No evidence of interrupt delivery, timer operation, multi-core startup or CPU frequency control on this target.

### Next action {#cpu-next_action}

- Retain default registration and preserve the verified CPU and firmware handoff through storage bring-up.

### Evidence {#cpu-evidence}

- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `device`: [K70U-F18/boot.lab.bin reached BSD initialization and the call to vfsinit. Android A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `7083ad36cf1debe671590d8d18b1d68151904832`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `device`: [K70U-F14/boot.lab.bin. 14 markers through PLATPM. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F14 boot_b and pmsg following recovery</code>. Revision: `4ba2aea92046db319326aeb556fca29a248ce1ef`.
- `device`: [K70U-F13/boot.lab.bin. 8 markers through STARTD. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F13 boot_b and pmsg following recovery</code>. Revision: `6ffd8982f892d0f9b0bc0d4dd20f9640bcb67107`.
- `device`: [K70U-F12/boot.lab.bin. 11 markers through CPUSLP. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F12 boot_b and pmsg following recovery</code>. Revision: `fd93b12a53842ece37ed0156a9f86edc50d071de`.
- `device`: [K70U-F11/boot.lab.bin. 25 markers through VMLIM\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F11 boot_b and pmsg following recovery</code>. Revision: `3029c4975e4b45090a674621cffaf4f20adfbe65`.
- `device`: [K70U-F10/boot.lab.bin. 8 markers through PLKTXT. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F10 boot_b and pmsg following recovery</code>. Revision: `9bd1d072d8d0c69a5dad4a6119ce0a6af43d2596`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. BootCpuData, first thread and the configured 13 MHz time base were checked immediately after rtclock\_early\_init.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `host`: [The local ArmCpu and shared ArmDTPlatform passed the arm64e object audit and linked without undefined symbols.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.
- `host`: [All eight affinities matched only their own reset target and produced distinct SGI targets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/linux-build.md)
  Command: <code>python3 scripts/check-rothko-dts.py ../deps/soc</code>. Revision: `6610484ec5dc1ba4863ca32f55fb5d034b18b083`.

## Memory and DMA {#memory}

`implemented`

Components: `RamBlock`.

### Hardware and dependencies {#memory-inputs}

- Reserved memory, kernel page size and DMA mappings

### Configuration {#memory-configuration}

- The historical 4 KiB bootstrap assumptions are unqualified for arm64e.

### Procedure {#memory-procedure}

- Compare live memory ranges with the UEFI exclusion list and kernel page tables.

### Development findings {#memory-findings}

- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- F17 observed an IOAESAccelerator wait after boot CPU registration.
- F16 reached an unbounded IOKit matching wait during top-level publication.
- F15 completed typed notification delivery and boot CPU registration. Eight probes do not imply eight running cores.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F14 observed a kernel exception after PLATPM in platform expert startup.
- F13 reached the candidate start call during synchronous matching.
- F12 entered the CPU registration wait in kperf\_init\_early.
- F11 reached VMLIM\! after initiating IOKit service matching.
- F10 reached the \_\_PRELINK\_TEXT mapping update in arm\_vm\_prot\_finalize.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 host emulation resolved both startup mappings through the generated L1 and L2 tables. The physical pmsg address has no bootstrap identity mapping.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- The separate return probe used a 24 MiB bootstrap mapping. The b1720b return checks the virtual CPU entry and initial thread pointers, and restores the incoming CONTEXTIDR\_EL1 before Linux. XnuPrelink 0ac4483 layout.validate accepted a 0x592c000 fileset layout at 4 KiB. This exceeds the 24 MiB native-only carrier window. K70U-b17207/boot.lab.bin returned P:087bc001. The full 0x480-byte BootArgs copy and both PE and SecureDT bounds agree. The c94ea72 threaded starts adapter lets XNU perform its own early rebases and structor setup. The boot\_args copy and SecureDT bounds match on host. K70U-b17206/boot.lab.bin returned N:07e53ff1. x29 and SCTLR.M match the EL1t frame. The exception pair returned on the expected SP\_EL1. b17206 host trace reaches the arm\_init frame with native SCTLR.M/C enabled and the EL1t vector prefix. K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered. K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA. Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered. The original input held just 11 whole blocks. The b17203 host probe now checks 34 pages and two 12-block maps before TCR\_EL1. The 12 GiB live FDT pstore reservation and ramoops boot arguments match the reserved firmware range. The inferred pmsg range is 0x480f0000 through 0x4816ffff. The rooted Android A boot reports 12 GiB. The revised system ranges do not intersect the 57 fixed reservations. Dynamic allocations remain unverified. The native build uses 4 KiB CPU pages. Android reports 4 KiB pages. The device exposes reservation names but not their ranges to the shell. Static RAM ranges span 1 GiB in the vendor DTB and 7 GiB in the public DTS. Neither qualifies the upstream 24 GB layout. PlaceImage used 23.75 MiB in a synthetic 256 MiB window. Two static low memory ranges have sufficient space before firmware allocations.

### Completion criteria {#memory-completion}

- Reconcile all CPU and DMA mappings without overlap.

### Current limits {#memory-limits}

- The 256 MiB window is insufficient to infer full RAM availability. The inherited 24 GiB ranges conflict with the 12 GiB target.

### Next action {#memory-next_action}

- Retain default registration and preserve the verified CPU and firmware handoff through storage bring-up.

### Evidence {#memory-evidence}

- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `device`: [K70U-F14/boot.lab.bin. 14 markers through PLATPM. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F14 boot_b and pmsg following recovery</code>. Revision: `4ba2aea92046db319326aeb556fca29a248ce1ef`.
- `device`: [K70U-F13/boot.lab.bin. 8 markers through STARTD. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F13 boot_b and pmsg following recovery</code>. Revision: `6ffd8982f892d0f9b0bc0d4dd20f9640bcb67107`.
- `device`: [K70U-F12/boot.lab.bin. 11 markers through CPUSLP. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F12 boot_b and pmsg following recovery</code>. Revision: `fd93b12a53842ece37ed0156a9f86edc50d071de`.
- `device`: [K70U-F11/boot.lab.bin. 25 markers through VMLIM\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F11 boot_b and pmsg following recovery</code>. Revision: `3029c4975e4b45090a674621cffaf4f20adfbe65`.
- `device`: [K70U-F10/boot.lab.bin. 8 markers through PLKTXT. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F10 boot_b and pmsg following recovery</code>. Revision: `9bd1d072d8d0c69a5dad4a6119ce0a6af43d2596`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `host`: [F02 bootstrap roots map the expected startup code, stack and inputs. No physical pmsg mapping.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Run check_f02.py with the F01 fileset and matched native kernel</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. The separate return probe used a 24 MiB bootstrap mapping.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. The full 0x480-byte BootArgs copy and both PE and SecureDT bounds agree.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. x29 and SCTLR.M match the EL1t frame. The exception pair returned on the expected SP\_EL1.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `622293df7b1751afc1961a3370450947baf517bd`.
- `host`: [Page stamp 0 and both startup compilation records agree with the 4096-byte profile.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Storage and root {#storage}

`implemented`

Components: `SoftwareAES`, `RamBlock`, `AppleKeyStoreState`, `VerifiedRoot`, `NativeMtkUfs`, `NativeAES`, `NativeRamBlock`, `RothkoRamMedia`.

### Hardware and dependencies {#storage-inputs}

- UFS4 controller, root volume and read-only policy

### Configuration {#storage-configuration}

- UFS remains disabled and no GPT range is selected. DEVELOPMENT --appos-media accepts only the matching 24B156 AppOS in RAM. The root selector remains OS.

### Procedure {#storage-procedure}

- Run drivers/NativeMtkUfs/Test/publish-pair.py with a C++ compiler to test the mock service plane.
- Use the iPhone Linux build with --appos-media, strict prelink and fileset\_volume.py --f26. Read the F26 pmsg records after slot A recovers.
- Build and run drivers/NativeMtkUfs/Test/read-window.cpp. Pass only the primary GPT array to read-window --lab-gpt and inspect both header locations separately. Do not enable the controller or run the upstream resize on this layout.

### Development findings {#storage-findings}

- Read-only LU2 inspection found no gap between the 92 partitions. misc starts at LBA 8 before the declared first usable 34. The advertised alternate header reads as zero. flashinfo follows userdata. This phone fails the upstream dual-system prerequisites.
- A K70U Android A simulation of pair submission with mock IOKit submitted SystemOS before OS and submitted neither service on six injected failures. Reference sizes require about 15.74 GiB with the manifest. The entire Android super partition is 9 GiB. No UFS activation or mount.
- A file-backed Android A replay of the NativeMtkUfs callback completed 33 matching requests to the stock v54ap restore disk. The host APFS reader found launchd and dyld and confirmed iPhone OS 24B156 ReleaseType Restore. Neither binary executed.
- F26 phone evidence confirms runtime IOBlockStorageDevice size 144, registered hierarchy, read-only whole media publication, a completed read and descendant IOMedia UUID matching AppCryptex. No UFS, OS mount or user space evidence.
- 356faa9 full DEVELOPMENT build includes the source transport and 12 lab markers. Strict prelink produced a 93503488-byte MH\_FILESET without missing closure references or stubs.
- F26 uses a C linkage entry shared with IOKitBSDInit and native pmsg stages for the read-only provider. Only descendant IOMedia properties can generate the whole-media and AppCryptex UUID observations.
- F26 optional RothkoRamMedia compiled as an arm64e archive. A host replay of the actual read callback consumed the complete 16 MiB AppOS and rejected out-of-range and write requests. Runtime publication and root mount are unverified.
- The 24B156 original and development IOStorageFamily allocation sizes agree at 144, 344, 208 and 176 bytes for IOBlockStorageDevice, IOBlockStorageDriver, IOMedia and IOMediaBSDClient. NativeMtkUfs now requires a 144-byte base at compile time. Runtime metaclass and media registration remain open.
- F25 observed all four IOStorageFamily and four APFS class names in postModLoad along with both modules and both control pairs. BSD mdevadd reached MDGOOD. No evidence of media publication or root mount.
- F25 passively observes postModLoad for selected storage modules and classes. No change to the requested OS volume or to device storage.
- F24 hardware: XNU registered the AppOS RAM disk and the success observer read the NXSB and geometry from its mapped address. Still waiting for OS, no mount.
- F24 transports full 24B156 AppOS on sparse FAT with firmware 966c370 and a separate OS root selector. Emulated mdevadd markers and tested EFI Block IO in an Android process.
- AppCryptex volume recognized by the reference reader through the host callback. All 19 requested ranges matched the file. Directory traversal failed at block 21.
- Add a file-backed APFS reader through the driver callback for the pinned 24B156 volume identities. AppOS does not replace either root window.
- 22f40b7 passed the 24B156 partial link check after clock changes. F23 measured the original handoff only.
- Require F23 raw MT6989 IP, XOUFS and inherited reference clock before reset. No gate writes, RTFF power cycling or reference clock requests. Driver remains disabled.
- Host partial link resolved the seven IOBlockStorageDevice imports against public source. Runtime ABI and driver registration remain unverified.
- F23 on device: reference clock request and ACK already high, HCE off, XOUFS bit 7 clear and MT6989 IP 01450000. No root device.
- Add an optional arm64e ld64 partial link test with public IOBlockStorageDevice.cpp. Host only, never a source for a boot payload.
- F23 observes REFCLK, XOUFS and MTK IP only on the exact disabled F22 host. Twelve emulated cases verified read boundaries and no MMIO writes.
- Replay F22 CAP 55c7051f, VER 400, HCE 0 and power samples at compile time. Require a disabled matching host twice in the cold path. Even idle enabled controllers are refused before reset.
- At XNU handoff F22 read UFS and PHY power acknowledgements, no gated clocks, CAP 0x55c7051f, version 0x400 and HCE 0. Hardware is powered but the controller is disabled. No live queues observed or adopted.
- The UFS driver checks current power acknowledgements, gates, controller identity and queue state before any clock or power mutation. Early return ordering covered by AArch64 compile-time cases.
- F22 observes UFS power and queue state at cold entry only if earlier clock, power, CAP and HCE conditions allow it. No MMIO writes. The 11 emulation cases reached TCR.
- K70U-F21 at XNU cold entry: TOP 0x07050202 and AO 0. Mux inputs 7 and 5. No clock writes. RDWAIT without ROOTOK.
- MT6989 has eight UFS mux inputs and six FDE mux inputs. Refuse unknown sources before programming gates. Preserve open gates and only update changed clock fields.
- F21 adds pre-MMU TOPCKGEN and conditional UFSCFG\_AO status reads to the F20 selector experiment. Six emulated entry cases. UFS controller and DMA stay disabled.
- Live SoC dma-ranges describes a 36-bit identity aperture. Intersect it with controller width and the 7 GiB XNU board window. Refuse aliased buffers and dramc-rk0. Handoff translation remains unproven.
- One DMA read per chunk under the shared UTP lock. Exercised the actual block callback with simulated primary and secondary reads, partial failures, offline media and write rejection.
- Wait for the selected doorbell to clear before OCS, reject incomplete UPIUs, and retain DMA memory on uncertain teardown. No controller access or on-device recovery tested.
- Android A CAP 0x55c7051f advertises 32 single-doorbell slots, 8 task slots and 64-bit addressing. Android currently uses MCQ with 8 queues. Reject live or incompatible queues before reset and DMA list setup. Firmware mode remains unknown.
- Both iPhone 24B156 Apple OS components are AEA1 containers, not mounted volumes. The full arm64e UFS object has 197 imports matched by name to 190 native XNU definitions and 7 public block storage definitions. Binary compatibility, DMA and real media remain unverified.
- Use IOKit IOLog directly in NativeMtkUfs to avoid depending on a private k70u\_pmsg callback in the iPhone XNU tree.
- Removed the old expdb logger and persistent Data provider. Direct IOLock calls still serialize reads. The arm64e object no longer imports yunluo\_log\_position.
- The UFS object builder uses the iPhone IOPlatformExpert compile record and public IOStorageFamily headers. The first object still imports a legacy log position callback.
- F20: CHOSEN RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback marker. The requested UUID is a reference value. No IOMedia selection or mount.
- NativeMtkUfs now derives from IOBlockStorageDevice. A limited AArch64 check accepted 22 method overrides against the pinned public header with surrounding types modeled. No complete driver build or runtime ABI claim.
- F20 alone requests the pinned iPhone OS volume UUID. The 14260-byte ADT passed readback, three invalid selector cases were rejected, and 21 diagnostic sites were emulated. UFS stays disabled.
- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- The iPhone 24B156 fileset declares whole-disk APFS matching. Removed size-based media mutation, forced client termination and legacy synthetic GPT code from the disabled UFS driver.
- Live Android DT confirms separate 4 KiB TOPCKGEN and UFS gate resources. Direct DMA after UEFI remains unverified. A second start guard refuses MMIO independently of the partition policy.
- The host read-window test rejected the historical interval using the live 92-entry Android GPT layout. The media policy is disabled with no dedicated partition and no XNU UFS access.
- The 4 KiB LU2 has 92 partitions and no unixnu partition. The legacy interval is entirely inside userdata on this unit.
- The 24B156 manifest lists AEA containers for OS and SystemOS. Neither root nor cryptex volumes have been mounted. The source-only build omits storage archives and does not fetch an IPSW. Android binds the host at 0x112b0000. XNU UFS is disabled and no GPT range is selected. All ten B logical partitions lack extents in the inspected Virtual A/B metadata. The board removes the inherited ADT root selector without discarding the OS build metadata.

### Completion criteria {#storage-completion}

- Establish a verified read-only path and identify the matching root volume.

### Current limits {#storage-limits}

- The new pair submission method has only run with mock IOKit. No XNU UFS controller or DMA validation, dedicated partition, verified OS and SystemOS media or APFS mount.

### Next action {#storage-next_action}

- Confirm authorized mountable iPhone 24B156 OS and SystemOS volume UUIDs and geometry before providing separate read-only media. Keep UFS disabled pending a dedicated storage area and a verified DMA path.

### Evidence {#storage-evidence}

- `device`: [Android A mock service plane only. SystemOS submitted before OS. No partial submissions for six injected failures.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>python drivers/NativeMtkUfs/Test/publish-pair.py --android SERIAL zig cc -x c++</code>. Revision: `321dea4b99636cfed5af5cb685c4918f9a06a6a5`.
- `device`: [Android A file replay of 141-10399-248.dmg, 33 block requests and 20 root entries. Restore launchd and dyld read only. No mount.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>python drivers/NativeMtkUfs/Test/replay-apfs.py --android SERIAL --directory --boot-files DITING RestoreRamDisk IMAGE zig cc -x c++</code>. Revision: `19ee342267ab4f2ee478cdd32bb1135bc6dd52b2`.
- `device`: [K70U-F26/boot.lab.bin 12 markers in 288 bytes. BASEOK CLASOK LISTEN SUBMIT WHOLER READOK WHOLER APPUUI. The descendant IOMedia UUID matched AppCryptex. Android A booted at 251 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `356faa9d1799e1870215eca70a07c1500f51c7eb`.
- `device`: [K70U-F25/boot.lab.bin observed 23 markers in 464 bytes. STORAG BLOCKD BLOCKR IMEDIA MEDBSD before PLATOK, APFSLD APCONT APVOLM VOLBSD SCHEME between ROOTIN and MDGOOD, then RDWAIT. No ROOTOK or MOUNT\!. Android A booted at 250 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `e99d90ab3f92bce1416a2027bde175364f2ce253`.
- `device`: [K70U-F24/boot.lab.bin MDADD\! MDNXSB RDWAIT. XNU registered a memory device with the expected 16 MiB APFS header. No root mount. Android A returned at 253 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `425700832c9835cdd3ca47f4348a28fa4b7fd085`.
- `host`: [AppCryptex UUID and XID 15 through the block callback. Directory parser rejected block 21 after 19 byte-matched reads. No mount.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>python drivers/NativeMtkUfs/Test/replay-apfs.py --directory DITING AppOS IMAGE zig cc -x c++</code>. Revision: `e19e0ef31ce7cc3831ae49d64cedaacb82871830`.
- `host`: [F23-derived arm64e driver built at 374288 bytes. Partial link 73752 bytes, all 202 remaining import names found in standalone XNU. No device driver activation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>python3 drivers/NativeMtkUfs/Test/build-object.py TREE STORAGE OUT --test-ld64 LD64</code>. Revision: `22f40b70cfa8d91741c12c35f03ad1ab1aa85705`.
- `host`: [Linux 24B156 arm64e partial link resolved 7 base names. All 202 remaining imports named by standalone XNU and the fileset kernel. No loading or hardware tests.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>python3 drivers/NativeMtkUfs/Test/build-object.py TREE STORAGE OUT --test-ld64 LD64</code>. Revision: `65159987a19e4db499b194d92a26b2fe4665f28c`.
- `device`: [K70U-F23/boot.lab.bin pmsg REF=3 XOU=102 IPV=01450000 with HCE=0. RDWAIT without ROOTOK or MOUNT. Android A returned at 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `cbd2572fcf7783af8cfa88bb789f8139fb89b2fb`.
- `device`: [K70U-F22/boot.lab.bin PWR and PHY e2f3000d PDN 0 CAP 55c7051f VER 400 HCE 0 then RDWAIT. No register writes. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `ad14ae795d862b4ccef46222512e9f9b3d8a87c7`.
- `device`: [K70U-F21/boot.lab.bin TOP 07050202 AO 00000000 then RDWAIT. No root or UFS access. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `a530be010bf694746aaf3044a67c503979e3dd2f`.
- `host`: [NativeMtkUfs.o arm64e MH\_OBJECT 376608 bytes. Symbol name comparison only. No hardware access or link test.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>python3 drivers/NativeMtkUfs/Test/build-object.py $TREE $STORAGE $OUT followed by llvm-nm comparisons in docs/rothko-lab.md</code>. Revision: `e46e37467dc856ffb7a48f0d035418350120833c`.
- `device`: [F20 boot.lab.bin reached RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback observed. A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `10a94c94c5192703779c57169b150182e558082e`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `source`: [The direct-DMA guard precedes register mapping. The 32-bit and 64-bit span calculations use subtraction.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/drivers/NativeMtkUfs/NativeMtkUfs.cpp)
- `host`: [Synthetic partition, manifest and APFS bounds passed. A separate stdin run rejected the old range on this unit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>c++ -std=c++17 -Wall -Wextra -Werror drivers/NativeMtkUfs/Test/read-window.cpp -o read-window &amp;&amp; ./read-window</code>. Revision: `7244a2d34932e7f89c6429f7e5d61947aca67fba`.
- `source`: [An empty approval denies access. Two v1 read-only image entries must fit the partition and contain their APFS regions.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/drivers/NativeMtkUfs/RothkoMedia.h)
- `device`: [LU2 uses 4096-byte blocks. The reference unixnu range overlaps userdata. No storage selected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read sysfs SCSI addresses, queue geometry and sdc partition start and size after F02</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.

## Display {#display}

`planned`

Components: `GopFramebuffer`, `NativeMobileDisplay`.

### Hardware and dependencies {#display-inputs}

- 1220x2712 panel and GOP framebuffer

### Configuration {#display-configuration}

- The previous framebuffer ABI is version-specific.

### Procedure {#display-procedure}

- Validate stride, format, flush and the iPhone compositor interface.

### Development findings {#display-findings}

- F17 models bounded matching labels after TOPLST on 24 emulated sites. The F15 drivers and hardware policy remain unchanged.
- F16 host check passed 40 top-level publication and wait markers with the F15 kernel. No peripheral or storage changes.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F09 reached machine\_lockdown after OSKextRemoveKextBootstrap.
- F08 completed PE\_init\_iokit and initialize\_screen after adding AAPL,phandle.
- F07 reached IRQMAP 16. The GIC node has phandle but lacks AAPL,phandle.
- F06 completed IOLibInit and reached IODeviceTreeAlloc.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- F01 ran DarwinBoot from UniXNU and printed the window and video parameters after placing the fileset. Earlier results follow.
- The owner saw UEFI after selecting B with the 68e275f RELEASE. boot\_logo.c and Linux test images are historical diagnostics only. The iOS display driver remains unverified. The L:a6712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The DSI controller toggled from idle to busy and back to idle after submission. b1720a samples INTSTA.BUSY without clearing any status bits. Host simulation distinguishes a new pulse from an already high level. The L:80712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The panel appearance is not established by register writes alone. d02 ended in kernel panic. b17209 uses the live N12 36 display path with one validated DSI start pulse after platform init. d01 gated off before module loading. d02 tests the live banner via an independent nonblocking kmsg reader. d01 adds a RAM-only Linux KMS handoff for the observed DSI panel. A successful commit still requires visual confirmation. K70U-b17208/boot.lab.bin returned L:00002d02. Owner observed no visible Apple logo. Two boot RAM layers yielded 11522 nonblack samples. b17208 host run with live FDT produced matching XNU boot artwork on both simulated layers. Panel refresh remains unverified. The phone profile carries display identity only. The test ADT contains only the interrupt controller under arm-io. Android binds n12\_36\_02\_0b\_dsc\_cmd on this unit. No display initialization is in this kernel target.

### Completion criteria {#display-completion}

- Demonstrate sustained updates at native resolution.

### Current limits {#display-limits}

- F19 has no system volume. No confirmation of XNU panel output or iOS user space.

### Next action {#display-next_action}

- Verify an XNU-originated frame is submitted on the command-mode panel after screen acquisition.

### Evidence {#display-evidence}

- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. The L:a6712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The DSI controller toggled from idle to busy and back to idle after submission.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. The L:80712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The panel appearance is not established by register writes alone.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17208/boot.lab.bin returned L:00002d02. Owner observed no visible Apple logo. Two boot RAM layers yielded 11522 nonblack samples.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.
- `host`: [Both boot layers match expected pixels on the host. Invalid SecureDT bounds prevent any display writes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>python scripts/entry/table_probe.py b17208.offline.bin clean-native.macho &lt; live.dtb</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.

## Input {#input}

`planned`

Components: `NativeHidInput`, `GoodixBerlin9916K`.

### Hardware and dependencies {#input-inputs}

- FocalTech SPI6 on the test phone and physical keys

### Configuration {#input-configuration}

- Input is disabled pending ABI validation.

### Procedure {#input-procedure}

- Check HID descriptors and coordinate mapping against phone orientation.

### Development findings {#input-findings}

- Android reports SPI6 on GICv3 INTID 303 and FocalTech on mtk-eint 4. Android binds focaltech\_ts on spi6.0 with ten slots. DTBO specifies 100 units per pixel and a 15 MHz SPI ceiling. The legacy Goodix initialization is unsuitable for this unit. Input remains disabled.

### Completion criteria {#input-completion}

- Verify UI hit targets and key wake across lock cycles.

### Current limits {#input-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#input-next_action}

- Identify the FocalTech controller and packet format before enabling a transport.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Immortalis-G720 resources and memory ownership

### Configuration {#gpu-configuration}

- No native GPU driver selected.

### Procedure {#gpu-procedure}

- Document GPU firmware, address translation and driver requirements.

### Development findings {#gpu-findings}

- F17 models bounded matching labels after TOPLST on 24 emulated sites. The F15 drivers and hardware policy remain unchanged.
- F16 host check passed 40 top-level publication and wait markers with the F15 kernel. No peripheral or storage changes.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- The b1720a controller observation adds no MMIO stores and submits no GPU commands. b17209 preserves display routing and uses no GPU work. Only the existing display mutex and DSI START can be written. d02 only changes the DRM handoff condition. No GPU work is submitted. d01 uses DRM dumb buffers without GPU command submission. b17208 boot\_logo.c uses CPU stores to boot display RAM only. It does not start the GPU or use the compositor. No native GPU driver selected.

### Completion criteria {#gpu-completion}

- Verify a rendered frame with independent completion evidence.

### Current limits {#gpu-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#gpu-next_action}

- Document GPU firmware, address translation and driver requirements.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- MT6639 Wi-Fi and Bluetooth controller

### Configuration {#network-configuration}

- No radio service selected.

### Procedure {#network-procedure}

- Inventory bus, clocks and firmware transport.

### Development findings {#network-findings}

- No radio service selected.

### Completion criteria {#network-completion}

- Demonstrate stable Wi-Fi association and Bluetooth discovery independently.

### Current limits {#network-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#network-next_action}

- Inventory bus, clocks and firmware transport.

### Evidence {#network-evidence}

Collect evidence using the next action.

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- MT6989 modem and IPC inventory

### Configuration {#cellular-configuration}

- No cellular integration selected.

### Procedure {#cellular-procedure}

- Identify the modem transport and service boundary.

### Development findings {#cellular-findings}

- No cellular integration selected.

### Completion criteria {#cellular-completion}

- Document transport availability before any service claim.

### Current limits {#cellular-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#cellular-next_action}

- Identify the modem transport and service boundary.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Board codec, DSP and speaker routing

### Configuration {#audio-configuration}

- No audio driver selected.

### Procedure {#audio-procedure}

- Trace the playback path and required power sequencing.

### Development findings {#audio-findings}

- No audio driver selected.

### Completion criteria {#audio-completion}

- Demonstrate controlled output and stream teardown.

### Current limits {#audio-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#audio-next_action}

- Trace the playback path and required power sequencing.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

Components: `MtkCpuFreq`.

### Hardware and dependencies {#power-inputs}

- Battery gauge, charger, thermal and CPU clocks

### Configuration {#power-configuration}

- Old fixed frequency requests are disabled.

### Procedure {#power-procedure}

- Map power domains and sensor interfaces before enabling policy.

### Development findings {#power-findings}

- Old fixed frequency requests are disabled.

### Completion criteria {#power-completion}

- Verify telemetry, thermal response and resume separately.

### Current limits {#power-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#power-next_action}

- Map power domains and sensor interfaces before enabling policy.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`host-verified`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- External iPhone profile and K70U firmware adapter

### Configuration {#packaging-configuration}

- scripts/package.sh --check runs only the source configuration check.

### Procedure {#packaging-procedure}

- Check the candidate configuration and ensure the old package entry fails closed.

### Development findings {#packaging-findings}

- F22 observes UFS power and queue state at cold entry only if earlier clock, power, CAP and HCE conditions allow it. No MMIO writes. The 11 emulation cases reached TCR.
- F21 adds pre-MMU TOPCKGEN and conditional UFSCFG\_AO status reads to the F20 selector experiment. Six emulated entry cases. UFS controller and DMA stay disabled.
- F20: CHOSEN RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback marker. The requested UUID is a reference value. No IOMedia selection or mount.
- F20 alone requests the pinned iPhone OS volume UUID. The 14260-byte ADT passed readback, three invalid selector cases were rejected, and 21 diagnostic sites were emulated. UFS stays disabled.
- F19 omits root-matching and rd. XNU has a default HFS matching path.
- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- The iPhone 24B156 fileset declares whole-disk APFS matching. Removed size-based media mutation, forced client termination and legacy synthetic GPT code from the disabled UFS driver.
- F19 keeps default registration and drops high-rate worker and fault records. The 33 emulated sites include calls inside vfsinit, IOKitBSDInit and IOFindBSDRoot.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- F18 with kernel 283db29 retains default platform registration for the first time since the typed notification fix. Host emulation verified argument zero and 41 markers including configuration worker and BSD calls.
- The shared F15-F17 fileset includes IOCryptoAcceleratorFamily. Board includes lack SoftwareAES, and the 988d8af catalog does not list the 24B156 iPhone ABI for that component.
- F17 models bounded matching labels after TOPLST on 24 emulated sites. The F15 drivers and hardware policy remain unchanged.
- F16 host check passed 40 top-level publication and wait markers with the F15 kernel. No peripheral or storage changes.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- The 105-patch arm64e series applies with the typed IOService notification callback. Only the source and standalone C++ model were tested for this revision.
- F09 reached machine\_lockdown after OSKextRemoveKextBootstrap.
- F08 completed PE\_init\_iokit and initialize\_screen after adding AAPL,phandle.
- F07 reached IRQMAP 16. The GIC node has phandle but lacks AAPL,phandle.
- F06 completed IOLibInit and reached IODeviceTreeAlloc.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- F01 ran DarwinBoot from UniXNU and printed the window and video parameters after placing the fileset. Earlier results follow.
- The owner saw UEFI after selecting B with the 68e275f RELEASE. The dedicated UEFI v4 body contains only BootShim and the 2 MiB RELEASE FD. It has no embedded initrd. B used the b17201 parent and init image and recovered to a successful A with root. b1720b uses the native diagnostic carrier with a later arm\_init exit, without display work. The fileset input check identifies 31 executable members and 7 KPIs for the configured 15 roots. No linked fileset or bootable OS yet. Only boot\_b changed. b17201 init\_boot\_b and vbmeta\_b were retained. A recovered with root. b1720a is a boot-only update paired with the b17201 lab parent and init. The known b17201 init\_boot and lab parent replaced d02. Only boot\_b, init\_boot\_b and vbmeta\_b changed. A recovered with root. b17209 pairs the existing b17201 RAM init and parent with an updated independently signed boot image. d02 RAM PID 1 changes the marker reader and retains the original boot chain. lab\_set.py can replace the RAM PID 1 on the b17201 parent while retaining all 35 unrelated descriptors and the boot chain. K70U-b17208/boot.lab.bin returned L:00002d02. Only boot\_b changed. The display helper ran after XNU platform init and A recovered. b17208 embeds a freestanding RAM renderer and locally supplied XNU AppleBoot picture in the reserved image tail. K70U-b17207/boot.lab.bin returned P:087bc001. Read back the adapted Mach-O and 369 chain starts from boot\_b. Six loader length records match. A restored with root. b17207 stores a 1480-byte thread-start table in the reserved page between boot\_args and scratch, with native arm\_init consuming it. K70U-b17206/boot.lab.bin returned N:07e53ff1. Only boot\_b changed. The matching B loader length occurred six times. A recovered with root. b17206 K70U-b17206/boot.lab.bin stages c94ea72 with diagnostic returns at the arm\_init flags test and EL1t vector stack switch. K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered. The b17205 boot kernel contains 32009651 compressed bytes and an SVC1 shim in the 24 MiB test window. K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA. b17204 uses the same 24 MiB padded window and B parent, with a 32009554 byte kernel. b17203 pads the bootstrap memory span to 24 MiB so both 2 MiB block loops cover the last segment and ADT. K70U-b17202/boot.lab.bin booted with the existing b17201 init\_boot and vbmeta engineering set. The b17202 signed boot uses a 32007866-byte compressed kernel with the b17201 init\_boot and parent. Only boot differs. Boot 32008282 bytes compressed, initrd 55691811 bytes before bootconfig. Real entry logs show both components. Linux also logged an initramfs decoding warning. lab\_set.py generated boot, init\_boot and vbmeta with distinct lab identities and preserved 35 descriptors for other components. All metadata flags are zero. lab\_ramdisk.py builds a newc archive containing only the static PID 1 and a tagged mailbox, outside the source checkout. K70U-M01-v1.menu.fat is a 1 MiB menu-only FAT12 fixture without a kernel or Android container. The K70U notes branch uses a separate 1 MiB FAT12 init\_boot for early UEFI. The 40 MiB FAT32 lab volume is unsuitable for that partition. No experimental container was flashed for the slot test. B has its own boot v4 and recovery ramdisk. A 40 MiB raw test volume cannot fit init\_boot. lab\_sign.py built the offline 0a4875 boot fixture with two local certificates, a 64 MiB footer layout and a separate boot-only parent. This omits the other partitions. The first entry carrier omitted the 16 KiB GKI certificate area and boot AVB metadata. boot\_layout.py checks the v4 body, certificate coverage, footer and public key fields without authenticating the payload. Restrict the reproducer to offline output. The entry diagnostic preserves the reference Android kernel body and adds a private return shim plus the staged native kernel. It changes the Linux header branch and Image length and inserts a diagnostic branch after the initial XNU boot argument loads. The Android init\_boot change affects initrd length. Measure it on each handoff. The offline v4 LZ4 sample combines a 4096-byte shim, 2 MiB RELEASE FD and 40 MiB test volume. Its 42287104 bytes exclude the vendor DT, actual vendor and init ramdisks and external OS files. The Windows cloud artifact downloader streams disjoint byte ranges into their final offsets in one file, using eight SSH connections by default. The Linux target selects chained fixups because the toolchain lacks ld-classic. The local CPU driver no longer calls the historical screen marker. The script verifies the native arm64e executable against its receipt. The Android loader check stages ten nonempty segments in process memory and accepts a length-prefixed input pair. The CPU sampler runs as a standalone Android process. The reset probe is a separate RAM-only v4 container, never a persistent boot image. The comparison reads DT entries without unpacking the ramdisk. A byte-granular host scan located a unique FAT32 slice at a 288-byte residue modulo 512 in a simulated unpadded concatenation. Actual firmware handoff remains unknown. The offline FAT32 fixture contains the kernel, synthetic ADT and menu in 40 MiB. The page-rounded vendor, test and init ramdisks total 100425728 bytes before bootconfig. The ADT test uses a synthetic identity and limits output to external test files.

### Completion criteria {#packaging-completion}

- Reproduce a complete iPhone package with tracked inputs.

### Current limits {#packaging-limits}

- F19 has no system volume. No confirmation of XNU panel output or iOS user space.

### Next action {#packaging-next_action}

- Keep F20 matching and default scheduling. Qualify the IOBlockStorageDevice interface, DMA handoff, isolated read-only media and actual OS UUID before expecting a root match.

### Evidence {#packaging-evidence}

- `host`: [105 patches applied to pinned 4 KiB target.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py ../../work</code>. Revision: `283db29457000c331854b73c26fc0ac37ca938c0`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. B used the b17201 parent and init image and recovered to a successful A with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. Only boot\_b changed. b17201 init\_boot\_b and vbmeta\_b were retained. A recovered with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. The known b17201 init\_boot and lab parent replaced d02. Only boot\_b, init\_boot\_b and vbmeta\_b changed. A recovered with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17208/boot.lab.bin returned L:00002d02. Only boot\_b changed. The display helper ran after XNU platform init and A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. Read back the adapted Mach-O and 369 chain starts from boot\_b. Six loader length records match. A restored with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. Only boot\_b changed. The matching B loader length occurred six times. A recovered with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra boot\_b b17202 recorded X:425b7001 at EL1 through the XNU entry and boot\_args loads. Intentional return before MMU. Automatic fallback to A succeeded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/entry-b17202.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' | python scripts/entry/banner_evidence.py /local/K70U-b17202/boot.lab.bin /local/clean-native.macho</code>. Revision: `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.
- `host`: [Native-only MH\_EXECUTE, 23760648 bytes, 18 segments and 27 load commands. No boot image.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- UEFI handoff and kernel progress markers

### Configuration {#diagnostics-configuration}

- The previous 18-patch replay is historical evidence only.

### Procedure {#diagnostics-procedure}

- Assign a source revision and artifact name to every captured boot stage.

### Development findings {#diagnostics-findings}

- F23 on device: reference clock request and ACK already high, HCE off, XOUFS bit 7 clear and MT6989 IP 01450000. No root device.
- F23 observes REFCLK, XOUFS and MTK IP only on the exact disabled F22 host. Twelve emulated cases verified read boundaries and no MMIO writes.
- F22 stopped hardware sampling at disabled HCE and continued to RDWAIT. No ROOTOK or MOUNT\!.
- F22 observes UFS power and queue state at cold entry only if earlier clock, power, CAP and HCE conditions allow it. No MMIO writes. The 11 emulation cases reached TCR.
- K70U-F21 at XNU cold entry: TOP 0x07050202 and AO 0. Mux inputs 7 and 5. No clock writes. RDWAIT without ROOTOK.
- F21 adds pre-MMU TOPCKGEN and conditional UFSCFG\_AO status reads to the F20 selector experiment. Six emulated entry cases. UFS controller and DMA stay disabled.
- Use IOKit IOLog directly in NativeMtkUfs to avoid depending on a private k70u\_pmsg callback in the iPhone XNU tree.
- Removed the old expdb logger and persistent Data provider. Direct IOLock calls still serialize reads. The arm64e object no longer imports yunluo\_log\_position.
- The UFS object builder uses the iPhone IOPlatformExpert compile record and public IOStorageFamily headers. The first object still imports a legacy log position callback.
- F20: CHOSEN RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback marker. The requested UUID is a reference value. No IOMedia selection or mount.
- NativeMtkUfs now derives from IOBlockStorageDevice. A limited AArch64 check accepted 22 method overrides against the pinned public header with surrounding types modeled. No complete driver build or runtime ABI claim.
- F20 alone requests the pinned iPhone OS volume UUID. The 14260-byte ADT passed readback, three invalid selector cases were rejected, and 21 diagnostic sites were emulated. UFS stays disabled.
- F19 omits root-matching and rd. XNU has a default HFS matching path.
- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- The iPhone 24B156 fileset declares whole-disk APFS matching. Removed size-based media mutation, forced client termination and legacy synthetic GPT code from the disabled UFS driver.
- F19 keeps default registration and drops high-rate worker and fault records. The 33 emulated sites include calls inside vfsinit, IOKitBSDInit and IOFindBSDRoot.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- F18 with kernel 283db29 retains default platform registration for the first time since the typed notification fix. Host emulation verified argument zero and 41 markers including configuration worker and BSD calls.
- Live Android DT confirms separate 4 KiB TOPCKGEN and UFS gate resources. Direct DMA after UEFI remains unverified. A second start guard refuses MMIO independently of the partition policy.
- The host read-window test rejected the historical interval using the live 92-entry Android GPT layout. The media policy is disabled with no dedicated partition and no XNU UFS access.
- The shared F15-F17 fileset includes IOCryptoAcceleratorFamily. Board includes lack SoftwareAES, and the 988d8af catalog does not list the 24B156 iPhone ABI for that component.
- F17 observed an IOAESAccelerator wait after boot CPU registration.
- F17 models bounded matching labels after TOPLST on 24 emulated sites. The F15 drivers and hardware policy remain unchanged.
- F16 reached an unbounded IOKit matching wait during top-level publication.
- F16 host check passed 40 top-level publication and wait markers with the F15 kernel. No peripheral or storage changes.
- F15 completed typed notification delivery and boot CPU registration. Eight probes do not imply eight running cores.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F14 offset 0x4316f10 maps to the StateNotificationItemCreate branch of IOService::\_Dispatch during setPlatform. Exception class is still unknown.
- F14 observed a kernel exception after PLATPM in platform expert startup.
- F14 checks 41 sites and limits fault locations to relative offsets in the local development kernel.
- F13 reached the candidate start call during synchronous matching.
- F13 compares synchronous platform matching against F12 and checks 51 call sites.
- F12 entered the CPU registration wait in kperf\_init\_early.
- F12 checks 46 sites and shares the validated log mapping with IOKit worker threads.
- F11 reached VMLIM\! after initiating IOKit service matching.
- F11 sets use\_contiguous\_hint=0 to avoid differing hints on overlapping text mappings.
- F10 reached the \_\_PRELINK\_TEXT mapping update in arm\_vm\_prot\_finalize.
- F10 host checks cover 38 call sites including boot stack replacement and deferred release.
- F09 reached machine\_lockdown after OSKextRemoveKextBootstrap.
- F09 host checks cover 49 sites through IOKit matching, BSD and root discovery.
- F08 completed PE\_init\_iokit and initialize\_screen after adding AAPL,phandle.
- F08 publishes the self-referenced GIC handle under AAPL,phandle and rejects conflicting handles.
- F07 reached IRQMAP 16. The GIC node has phandle but lacks AAPL,phandle.
- F07 host checks cover 50 sites across device tree setup and extension registration.
- F06 completed IOLibInit and reached IODeviceTreeAlloc.
- F06 host checks cover 40 IOKit trace sites including nested frames and the interrupt state check after PE\_init\_iokit.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F05 host checks cover 50 bootstrap calls, separate thread context IO mappings and unchanged cold tables.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F04 host checks cover 24 VM and console trace sites, including the transition from one temporary page to a modeled XNU IO mapping.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F03 maps only the first pmsg page in the bootstrap TTBR0. The host checked the table contents, 14 isolated marker paths and removal before arm\_vm\_init.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- F02 uses two guarded pmsg checkpoints in the project-built cold path. Unicorn reached TCR with both records and rejected four unsafe headers.
- F01 ran DarwinBoot from UniXNU and printed the window and video parameters after placing the fileset. Earlier results follow.
- The static pending banner changed to a checked early clock result in ramoops. Host clock probe returns K:0802000d, or R:08020018 after substituting a 24 MHz platform clock. scripts/entry/fileset\_inputs.py checks the restore identity, dependency closure and planned layout without writing an image. The boot\_b readback and previous kernel banner agree. All three negative refresh markers were rejected. The b1720a checker requires a fresh BUSY rise and fall as well as matching pixel counts, banks and layers. The boot\_b readback and previous kernel banner agree. All three negative refresh markers were rejected. b17209 checks layer mask, group and sample count. The host fixture rejects duplicate groups without register writes. K70U-b17208-d01/init\_boot.img and vbmeta.img ran. XNU L:00002d02, PID 1 gate 0, no module request, black panel. A restored. d01 emulated Linux syscalls enter the module list only for b17208:L:00002d02. Missing completion starts no driver. K70U-b17208/boot.lab.bin returned L:00002d02. The display helper counted both boot layers. The panel did not show the logo. b17208 host returned L:00002d02 with matching pixels on two layers. Bad SecureDT bounds left both layers untouched. K70U-b17207/boot.lab.bin returned P:087bc001. The marker joins the observed SecureDT root and initialized flag. Negative cases rejected. b17207 host returns P:087bc001 and reports D:087bc000 when the SecureDT end pointer is cleared. K70U-b17206/boot.lab.bin returned N:07e53ff1. The EL1t vector handled the SVC prefix. The diagnostic handler checked ELR and SPSR and executed ERET. b17206 host model yields N:07e53ff1 and rejects a wrong SVC syndrome as F:56007207. K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered. Host simulation supplied exception entry for SVC and executed the diagnostic vector, ELR and SPSR checks and ERET in the high mapping. K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA. The b17204 host trace observed five instructions at 0xfffffff007000680 with SCTLR.M set and both XNU TTBRs selected. Damaged tables skipped the alias. Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered. The host ARM64 run produced 12 matching block pairs. A damaged high mapping produced only stage B. The physical boot\_b body, the original native instructions and the previous console agree on b17202:X:425b7001. The independent Linux EL1 line matches the low bits. LAB\_BANNER writes a stage and computed x25 plus CurrentEL in the in-memory build timestamp. Emulated EL1 and EL2 reached X. An altered placeholder skipped XNU. b17201 produced pending\! in pmsg and console. Linux PID 1 ran, but no XNU PC is attributable yet. Instrument the path before the first guard. The b17201 init archive contains one pending mailbox. Neither of the current pstore files contained this tag before deployment. Emulation reached 14 XNU PCs with one mailbox. The PID 1 emulator relayed only the supplied build marker to both logs. No hardware conclusion from these runs. The M01 volume tests external configuration discovery separately from the core built-in menu. Actual firmware has not displayed either one on this device. The live map audit rejects a different pmsg size and a missing pstore reservation. The original K1 through K4 assembly needs register adaptation for this iPhone build. The retained console after the B selection contained an init exit 127 panic without a build tag. The optional Linux log reader ran under emulated syscalls only. The 0a4875 lab fixture was checked for structure and key fields only. Neither device slot uses this boot key. The reference boot image layout matched the chain in the running vbmeta\_a. The withdrawn image, padding-only case and old UEFI sample were rejected. 842a7f6 on boot\_a did not enumerate ADB or fastboot during the observation window. Host USB history later showed a MediaTek USB port for 4-5 seconds every 57-58 seconds. This alone cannot identify the failed stage. No XNU execution claim. Under Unicorn, the c94ea7 marker path executed the native initial branch and 12 original startup instructions before the instrumented return. Zero or duplicate tokens bypassed the probe. check-live-map.py accepts a binary FDT via stdin and checks active AddMem descriptors without writing the device tree to disk. The simulator verified the DTB HOB, EL1 MMU enable and the driver behind the first unmapped read at 0x0c400004. A real eight-way WLAN download recovered the 457117-byte build report. Local tests covered out-of-order writes, incomplete reads and interval arithmetic beyond 4 GiB. Administrator route changes were not exercised. The independent compiler probe checks four-argument pointer qualifiers. The target rejects a fallback to a different ArmCpu path. The board test rejects unexpected timer frequencies and CPU IDs. ADT readback verifies relocated GIC addresses and the 256-byte random seed. The standalone DarwinBoot parser and layout program ran successfully on Android using the c94ea72 kernel and synthetic test ADT. The check excludes calls to firmware boot services. The simulated volume reader opens the kernel header and ADT through the discovered slice. The volume test checks menu paths and directory sizes separately from the carrier capacity estimate. The Android image comparison reports static memory discrepancies independently of CPU matches. Targeted CPU checks report the allowed CPU mask and actual placement. Android counter results and the rejected boot command are recorded in docs/rothko-lab.md. Neither qualifies XNU boot.

### Completion criteria {#diagnostics-completion}

- Reproduce early kernel checkpoints with redacted evidence.

### Current limits {#diagnostics-limits}

- F19 has no system volume. No confirmation of XNU panel output or iOS user space.

### Next action {#diagnostics-next_action}

- Keep F20 matching and default scheduling. Qualify the IOBlockStorageDevice interface, DMA handoff, isolated read-only media and actual OS UUID before expecting a root match.

### Evidence {#diagnostics-evidence}

- `device`: [K70U-F26/boot.lab.bin 12 markers in 288 bytes. BASEOK CLASOK LISTEN SUBMIT WHOLER READOK WHOLER APPUUI. The descendant IOMedia UUID matched AppCryptex. Android A booted at 251 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `356faa9d1799e1870215eca70a07c1500f51c7eb`.
- `device`: [K70U-F25/boot.lab.bin observed 23 markers in 464 bytes. STORAG BLOCKD BLOCKR IMEDIA MEDBSD before PLATOK, APFSLD APCONT APVOLM VOLBSD SCHEME between ROOTIN and MDGOOD, then RDWAIT. No ROOTOK or MOUNT\!. Android A booted at 250 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `e99d90ab3f92bce1416a2027bde175364f2ce253`.
- `device`: [K70U-F24/boot.lab.bin MDADD\! MDNXSB RDWAIT. XNU registered a memory device with the expected 16 MiB APFS header. No root mount. Android A returned at 253 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `425700832c9835cdd3ca47f4348a28fa4b7fd085`.
- `device`: [K70U-F23/boot.lab.bin pmsg REF=3 XOU=102 IPV=01450000 with HCE=0. RDWAIT without ROOTOK or MOUNT. Android A returned at 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `cbd2572fcf7783af8cfa88bb789f8139fb89b2fb`.
- `device`: [K70U-F22/boot.lab.bin PWR and PHY e2f3000d PDN 0 CAP 55c7051f VER 400 HCE 0 then RDWAIT. No register writes. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `ad14ae795d862b4ccef46222512e9f9b3d8a87c7`.
- `device`: [K70U-F21/boot.lab.bin TOP 07050202 AO 00000000 then RDWAIT. No root or UFS access. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `a530be010bf694746aaf3044a67c503979e3dd2f`.
- `device`: [F20 boot.lab.bin reached RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback observed. A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `10a94c94c5192703779c57169b150182e558082e`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `device`: [K70U-F18/boot.lab.bin reached BSD initialization and the call to vfsinit. Android A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `7083ad36cf1debe671590d8d18b1d68151904832`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `device`: [K70U-F14/boot.lab.bin. 14 markers through PLATPM. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F14 boot_b and pmsg following recovery</code>. Revision: `4ba2aea92046db319326aeb556fca29a248ce1ef`.
- `device`: [K70U-F13/boot.lab.bin. 8 markers through STARTD. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F13 boot_b and pmsg following recovery</code>. Revision: `6ffd8982f892d0f9b0bc0d4dd20f9640bcb67107`.
- `device`: [K70U-F12/boot.lab.bin. 11 markers through CPUSLP. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F12 boot_b and pmsg following recovery</code>. Revision: `fd93b12a53842ece37ed0156a9f86edc50d071de`.
- `device`: [K70U-F11/boot.lab.bin. 25 markers through VMLIM\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F11 boot_b and pmsg following recovery</code>. Revision: `3029c4975e4b45090a674621cffaf4f20adfbe65`.
- `device`: [K70U-F10/boot.lab.bin. 8 markers through PLKTXT. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F10 boot_b and pmsg following recovery</code>. Revision: `9bd1d072d8d0c69a5dad4a6119ce0a6af43d2596`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. The static pending banner changed to a checked early clock result in ramoops.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. The boot\_b readback and previous kernel banner agree. All three negative refresh markers were rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. The boot\_b readback and previous kernel banner agree. All three negative refresh markers were rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17208-d01/init\_boot.img and vbmeta.img ran. XNU L:00002d02, PID 1 gate 0, no module request, black panel. A restored.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `2721d92f5466f7ef875ff758e516b07ea991cb25`.
- `device`: [K70U-b17208/boot.lab.bin returned L:00002d02. The display helper counted both boot layers. The panel did not show the logo.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. The marker joins the observed SecureDT root and initialized flag. Negative cases rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. The EL1t vector handled the SVC prefix. The diagnostic handler checked ELR and SPSR and executed ERET.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/rothko-lab.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `622293df7b1751afc1961a3370450947baf517bd`.
- `device`: [Redmi K70 Ultra boot\_b b17202 recorded X:425b7001 at EL1 through the XNU entry and boot\_args loads. Intentional return before MMU. Automatic fallback to A succeeded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/entry-b17202.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' | python scripts/entry/banner_evidence.py /local/K70U-b17202/boot.lab.bin /local/clean-native.macho</code>. Revision: `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.
- `host`: [Compiler checks passed for runtime authenticated null operations. Static authenticated null initialization and hardware PAC remain unqualified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/55e382241bf1676ee89390069bc7352edaf9d658/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

</div>
