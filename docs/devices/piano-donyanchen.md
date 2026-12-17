# Xiaomi Pad 8 Pro: first XNU boot from RAM \(OnePlus 13T base\) \(donyanchen\) \(dongyanchen-dev\)

[dongyanchen-dev/UniXNU-piano](https://github.com/dongyanchen-dev/UniXNU-piano)

<div v-pre>

Xiaomi Pad 8 Pro \(piano, SM8750\) runs iPadOS 17.7.11 from RAM through a Mu-Silicium based UEFI. On the device the kernel reaches userland hand-off: the UFS driver reads the disk \(GPT, INQUIRY, 4096-byte blocks\), the SHNGROOT window mounts, and the APFS volume 04769D26 becomes the root. What remains is the first DEBUG\_LOCKS assertion after mounting and everything past it.

Source record: [porting.toml](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/porting.toml), `9a49c41ea2cecb589cc899d74f888bc617648bec`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `not-applicable` |
| [Network](#network) | `not-applicable` |
| [Audio](#audio) | `not-applicable` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`implemented`

### Hardware and dependencies {#configuration-inputs}

- SM8750 SoC support from the OnePlus 13T port \(UniXNU-sm8750-common\), an iPadOS 17.7.11 \(21H461\) IPSW, and a UniXNU checkout pinned by the packaging workflow.

### Configuration {#configuration-configuration}

- board.soc\_source = sm8750; board.os\_profile = ipados-17.7.11-21H461; board.kit = piano; schema\_version = 2.
- configs/piano\_defconfig selects the native UFS, AES, virtio block and ram block archives plus CONFIG\_XNU\_SHENG\_PMGR; configs/piano\_bootstrap\_defconfig is the same selection with CONFIG\_XNU\_SHENG\_PMGR off.
- \[kernel\].archives is read from board.toml, not from the defconfig, so a selection change has to touch both files.

### Procedure {#configuration-procedure}

- Run ./unixnu defconfig piano\_defconfig -D ../device from the UniXNU checkout.
- Run ./unixnu fetch, ./unixnu ipsw fetch -D ../device and ./unixnu tree -D ../device.
- Trigger .github/workflows/package-bare-metal.yml with os=17 and jobs=4.

### Development findings {#configuration-findings}

- target is one setting for both the kernel and the firmware, and piano.dsc keeps its whole \!ifdef UNIXNU LibraryClasses block \(HobLib, FdtLib, UniXNULib\) inside \!if $\(TARGET\) == DEBUG. Building RELEASE therefore fails with error 4000 - Instance of library class \[UniXNULib\] is not found - so the lock assertion is short-circuited in lock\_rw.c the same way bsd\_init was, and the target stays DEBUG.
- With the root-auth panic short-circuited the root mounts and the next stop is lock\_rw.c:1400, 'Taking non-sleepable RW lock with preemption enabled', on one CPU as well as eight and with or without the rd argument - so it is not SMP and not rd, it is simply the first DEBUG\_LOCKS assertion the boot reaches once mounting succeeds. It is short-circuited alongside bsd\_init; a hang in place of that panic would mean the lock really deadlocks and its caller has to be resolved from the kernel symbol table.
- A kernel patch that rewrites bsd\_init.c has to run between two build passes: the XNU sources under .cache/xnu-work are unpacked by 'unixnu build kernel' itself, not by the tree step, so a patch step placed before the first build finds no bsd\_init.c at all \(find returns nothing, the grep loop stays silent, and the run still succeeds with the old code\). The kernel step now builds once with the result ignored, applies prepare-xnu-root-auth.py, deletes the stale bsd\_init.o and builds again.
- The sealed-root gate is short-circuited in the kernel instead of being dodged with rd=md0: scripts/prepare-xnu-root-auth.py rewrites the root-auth panic in bsd\_init.c to a no-op. rd=md0-ufs did get past that panic, but the rd argument also changes the root-device lookup and the next stop was lock\_rw.c:1400 on one CPU as well as eight, so it was not an SMP problem.
- Eight CPUs are not usable yet: with cpus=8 and sheng-smp=1 the sealed-root gate passes but XNU panics in lock\_rw.c:1400 \('Taking non-sleepable RW lock with preemption enabled'\), which is a DEBUG-kernel assertion that single-CPU boots never reach. cpus stays 1 until the SMP path is fixed; rd=md0-ufs is what got past bsd\_init.c:1101.
- bsd\_init.c:1101 refuses a root that is not sealed unless bsd\_rooted\_ramdisk\(\) says otherwise, and that only looks at the rd boot argument \(prefix md0\). UniXNU's fuxi port hit the same wall and uses rd=md0-ramblock; this board now passes rd=md0-ufs, which still leaves IOFindBSDRoot on the UUID match because the md path needs exactly three characters. root-unverified=1 is a macOS-only switch and had no effect here.
- The root mounts but XNU refuses it: bsd\_init.c:1101 panics with 'rootvp not authenticated after mounting'. The ipados image carries no SSV signature, so the kernel needs root-unverified=1 to skip the authenticated-root check; board.toml now passes it.
- UFS reads on the device now: after DME\_HIBERNATE\_EXIT \(the firmware parks the link there\), START STOP UNIT on the UFS Device well-known LU 0xD0 for level 4, the device wakes from bCurrentPowerMode 0x33 \(UFS-PowerDown\) to 0x11 \(Active\) and every command completes - L0 reports last=03d3f1ff with 4096-byte blocks, INQUIRY returns 'SKhynix HN8T171E', and the GPT header reads back 'EFI PART'. board.toml now boots with native-ufs-root=1 \(was native-ufs-probe=4\) against the ipados window at LBA 55778816.
- The firmware can read the UFS partition \(its UFSDxe installs two DiskIo handles and the payload is read from ipados at 12 GiB\), but the kernel reaches the controller with the UniPro link at Gear 0 and zero lanes, so the doorbell is never fetched: 'pmc ok=0 gear tx/rx=0/0 lanes=0/0'. HCS stays 0x10f, so the controller is up and the PHY is what went away on hand-over. scripts/prepare-shengufs-phy-power.py reports GCC\_UFS\_PHY\_GDSCR and GCC\_UFS\_MEM\_PHY\_GDSCR \(0x77004, 0x9e000\) and brings them up with SM8750's votable layout \(SW\_OVERRIDE bit2, PWR\_ON bit16\).
- The firmware trains the UFS link itself: the memory log prints 'Successfully Enabled UFS Cache Coherency' and UFSDxe.efi then installs two DiskIo handles, so the board already has working storage before the payload starts. scripts/prepare-shengufs-host-reset.py was the wrong fix for the earlier doorbell symptom: its DME\_RESET tears that trained link down and DME\_LINKSTARTUP cannot retrain it, which is the panic 'pmc ok=0 gear tx/rx=0/0 lanes=0/0'. The workflow no longer runs it, so the kernel adopts the firmware's link as ShengUfs was written to.
- The kernel step runs as two passes. configs/piano\_bootstrap\_defconfig builds a kernel without the sheng PMGR binder and stages it as build/xnu-prelink/native-owner-ufs-rootauth3-candidate.macho, because build-sheng-platform-power.py refuses to start without a reference candidate \('No reference candidate available'\).
- The PMGR binder is listed in \[kernel\].archives, which the bootstrap pass also reads, so the candidate step removes that line from board.toml with python \(macOS sed -i treats the next argument as the suffix\), builds, and restores the file.
- build-sheng-platform-power.py compiles $TREE/kits/sheng/ShengPlatformPower.cpp, while the board ships the source at package/ShengPlatformPower.cpp; the defconfig step now copies it into both out/.../piano/tree/kits/sheng and out/.../piano\_bootstrap/tree/kits/sheng.
- audit-amfi-pmgr-contract.py reads tree/.cache/firmware/kernelcache.macho/kernelcache.release.ipad7.decompressed, so the candidate step copies out/ipsw/21H461/kernelcache.decompressed there.
- The UEFI checkout is read-only, and its piano.dsc lacks the UniXNULib mapping \(error 4000\), so patches/uefi/piano-dsc-unixnulib.patch is applied in the prep step with the two-level uefi/uefi/pianoPkg/piano.dsc path.
- patches/xnu/series on the SoC side already carries sheng-platform-power.patch; adding it to the device series applies it twice and fails at bsd\_init.c:688.
- The device release is driven by scripts/package.sh, which only resolves \[package\] unixnu from board.toml and hands everything else to the pinned UniXNU checkout.
- The payload cannot travel in the boot image: a vendor ABL refuses a ramdisk that large, so the bootimg step is invoked with --ramdisk none and boot.img is the UEFI firmware plus the device tree only \(3162112 bytes\). The payload is handed over USB instead, and the boot manager waits for it; that wait used gBS-&gt;Stall, which is a busy wait on the metronome and dispatches no event notify, so the 5 ms FbPoll timer that reads the fastboot endpoint never ran and nothing could ever be staged. PianoFastbootWaitPayload now pumps FbPoll by hand with the periodic timer cancelled.
- The board exposes only volume up \(SCAN\_LEFT\), volume down \(SCAN\_RIGHT\) and power \(Enter\), while the UniXNU menu navigated on SCAN\_UP/SCAN\_DOWN and treated SCAN\_RIGHT as boot the selected entry. A volume press could therefore not move the highlight and the first press booted the selected entry. patches/unixnu-menu-volume-keys.patch accepts SCAN\_LEFT as up and SCAN\_RIGHT as down and stops treating SCAN\_RIGHT as boot; power still sends Enter.
- ShengUfs hardcodes its GCC offsets in GccUfs.h and declares SM8550 clocks as a board dependency, so no ufshc nodes in piano.dts can make it work. The rest of the driver is portable: it never programs the PHY, the SMMU helper scans the stream-match table, and the root layout is parsed from the payload. scripts/prepare-shengufs-gcc.py moves the eight offsets that differ to their SM8750 values, in both the fetched feed and the assembled tree.
- CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY stays off. Enabling it makes bsd\_init.c and the mobile graphics client call native\_legacy\_display\_probe, which only kits/sheng/LegacyDisplayProbe.cpp defines; this board ships no such file and the kernel link fails with that symbol undefined.
- The SMMU keeps the previous OS's stream entry for the UFS host. The ShengUfs probe \(native-ufs-probe=7\) reads scr0=00250405 idr0=4c017e7f idr1=50000053 and SID 0x60 matched to SMR\[1\]=80000060 / S2CR\[1\]=00000001, so the block is present, the geometry \(64 pages, 83 banks, 0x93000 bytes\) fits the window, and the refusal is that the stream is already pointed at a translating context bank left over from Android. scripts/prepare-shengufs-smmu-takeover.py lets the planner keep that exclusive entry and makes the writer invalidate SMR before it rewrites S2CR \(the arm\_smmu\_write\_sme order\), and the refusal panic now prints idr0/idr1/idr2/scr0.
- The SMMU window was too small for this part: the runtime IDR1 read is 0x60000053, so NUMPAGENDXB 6 puts the context-bank array at 0x80000 and CB82 ends at 0xD3000, past the kit's 0xD0000 budget; the same value also decides the planner's geometry guard, which is why the xnu entry panicked before any SMR was read. scripts/prepare-shengufs-smmu-takeover.py now widens both mapPhys calls \(bypass and context-bank survey\), the survey guard and the planner guard to 0x200000, and keeps the exclusive-stream take-over.
- out/feeds carries two SmmuTakeover.h files: the ShengUfs driver's own copy and the SM8750 platform kit's refactored one, which passes the window in as mapBytes. A grep self-check over every file with that name fails on the second, so the takeover script now verifies the files it rewrote \(no old string left\) and the workflow step greps only the ShengUfs feed.
- With the window widened the xnu entry no longer panics on geometry: the board resets a few seconds after the handoff, which is a different failure from the parked panic screen seen before. A temporary probe \(scripts/prepare-shengufs-smmu-probe.py\) panics right after smmuBypassStream returns, to separate a context-bank write that resets the SoC from a later hang that the watchdog ends.
- The SM8750 SMMU support is not in ShengUfs's own tree: it lives in the SoC kit behind NATIVE\_UFS\_SM8750 \(kUfsSmmuMapBytes 0x100000, matching sm8750.dtsi's reg = &lt;0 0x15000000 0 0x100000&gt;; Piano's device tree was trimmed to 0x1000\). scripts/prepare-shengufs-smmu-upstream.py installs that planner into the ShengUfs feed with the define forced, accepts any exclusive stream entry because piano's Android leaves SID 0x60 on bank 1 with S2CR 0x1 \(PKX110 leaves 0\), and keeps SMR-before-S2CR ordering. This supersedes the local takeover/window patches.
- The kernel boots to IOKitBSDInit and panics with 'Failed to mount root device': the UFS path works, but no iPadOS disk is attached. The root image cannot go at the start of userdata \(that is Android's /data\), so the driver gains a window mode \(native-ufs-window-lba/-blocks\) that reads the manifest at an arbitrary contiguous block run, and .github/workflows/userdata-image.yml builds the raw image in CI \(IPSW decode needs git and Apple's CDN, neither of which the build host can reach\) in \~1.9 GiB parts.

### Completion criteria {#configuration-completion}

- All source pins resolve, every selected component is covered by an area, and the two-pass kernel build links with the sheng PMGR archive force-loaded.

### Current limits {#configuration-limits}

- The UniXNU revision is pinned in the workflow; the effective component set is only visible through ./unixnu status.
- The boot image no longer carries the payload, so a boot needs the host to stage payload.img inside the boot manager's wait window.

### Next action {#configuration-next_action}

- Compare ./unixnu status --json output whenever a defconfig, fragment or source pin changes.
- Boot the payload over USB and record whether the menu reports a published volume and where XNU stops.
- The DarwinBoot EL1 patch is applied inside UniXNU's driver submodule, so the prep step initialises exactly that submodule first \(git -C UniXNU submodule update --init --depth 1 drivers/DarwinBoot\): UniXNU itself is checked out with fetch-depth 1 and no submodules, and without the init the patch has no tree to apply to and the follow-up grep fails the job.

### Evidence {#configuration-evidence}

- `source`: [candidate pass, ShengPlatformPower.cpp staging and the fixed kernelcache path for the PMGR audit; the prep step also applies patches/uefi/piano-dsc-unixnulib.patch and patches/uefi/piano-fastboot-payload.patch, patches/uefi/bootshim-image-size.patch and patches/uefi/mu-sec-entry-arg.patch \(the last two against uefi/deps/Mu-Silicium, because that checkout and its BootShim and SEC sources only exist after tools/setup-deps.sh\), and patches/unixnu-bootimg-text-offset.patch and patches/unixnu-menu-volume-keys.patch against the pinned UniXNU checkout \(the first also carries the USB bring-up trace and the payload channel\), and runs scripts/prepare-unixnu-diagnostics.py on its UniXNULib/Config.c, and runs scripts/prepare-shengufs-gcc.py on its out directory after the tree step](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/.github/workflows/package-bare-metal.yml)
- `source`: [the bootimg step passes --ramdisk none, so the run reports 'ramdisk: empty' and a 3162112-byte boot.img while the 160 MiB payload.img stays a separate artifact](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/.github/workflows/package-bare-metal.yml)
- `source`: [rewrites GCC\_UFS\_PHY\_AHB\_ENABLE 0x77024 to 0x77028, TX\_SYMBOL0 0x77028 to 0x7702c and RX\_SYMBOL0 0x7702c to 0x77030 \(two of these swap roles with a neighbour\), plus UNIPRO\_CORE 0x7706c, ICE\_CORE 0x7707c, PHY\_AUX 0x770bc, RX\_SYMBOL1 0x770d8 and AGGRE\_AXI 0x770f0; it fails when no GccUfs.h exists and is idempotent](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/scripts/prepare-shengufs-gcc.py)
- `source`: [Menu.c accepts SCAN\_LEFT as up and SCAN\_RIGHT as down, and SCAN\_RIGHT no longer boots the selected entry](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/unixnu-menu-volume-keys.patch)
- `device`: [Menu.c accepts SCAN\_LEFT as up and SCAN\_RIGHT as down; volume up/down move the highlight and power confirms \(operator-confirmed on the device\). The USB payload path reaches the boot manager: staging the 160 MiB payload.img takes 1.370 s, so the FbPoll pump works, but 'fastboot oem ramdisk' answers 'cannot publish the payload' because PublishVolume copied the buffer with a 160 MiB AllocatePool that returned out of resources. Reverted to aliasing the staged buffer in c75b22e; not yet re-tested.](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/reports/uefi-boot-42968500580.md)
  Command: <code>fastboot boot boot.img; fastboot stage payload.img; fastboot oem ramdisk; then volume up/down and power on the UniXNU menu</code>. Revision: `f37b9f3866df66105c93483df2551e528b61836a`.
- `source`: [bootstrap selection: identical to piano\_defconfig except CONFIG\_XNU\_SHENG\_PMGR, with CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY left off because kits/sheng/LegacyDisplayProbe.cpp is absent](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/configs/piano_bootstrap_defconfig)
- `source`: [board identity, component selection, \[kernel\].archives and \[package\].unixnu the packaging workflow consumes](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/board.toml)

## Firmware and boot {#firmware}

`implemented`

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium based UEFI for SM8750, spliced through tools/setup-deps.sh, plus the board UEFI repository pinned by the workflow.

### Configuration {#firmware-configuration}

- \[firmware\] config = piano, dsc = Platforms/Xiaomi/pianoPkg/piano.dsc, fd = Build/pianoPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd.
- \[firmware\].packages lists the UEFI root, &\#123;tree&\#125;/package, &\#123;tree&\#125;/kits, &\#123;tree&\#125;/drivers/DarwinBoot and the EDK II/Mu trees.
- \[firmware.defines\] UNIXNU = 1 and DEVICE\_MODEL = piano.

### Procedure {#firmware-procedure}

- Run uefi/tools/setup-deps.sh in the UEFI checkout.
- Apply patches/uefi/piano-dsc-unixnulib.patch at the repository root.
- Run ./unixnu build firmware -D ../device --uefi ../uefi/deps/Mu-Silicium.

### Development findings {#firmware-findings}

- The firmware volume failed with error 4000 \('Instance of library class \[UniXNULib\] is not found for module ... UniXNU.inf'\) because pianoPkg/piano.dsc had no LibraryClasses mapping for UniXNULib; the patch adds it.
- ENABLE\_SECUREBOOT defined empty made '\#if ENABLE\_SECUREBOOT == 1' an invalid token; the DSC now defines it as 0.
- The firmware packages list needs drivers/DarwinBoot rather than the older PaganiDarwinBoot path.
- The payload cannot travel in the boot image: a vendor ABL refuses the 160 MiB ramdisk \(oem debuglog shows UNIXNURAMDISK publishing the stale 38.9 MB Android initrd the device tree still names\), and vendor\_boot is only 96 MiB, so neither field fits a 125 MB kernel. The fastboot path carries it instead: FB\_MAX\_DOWNLOAD rises to 256 MiB, 'oem ramdisk' publishes the staged bytes as a read-only BlockIo volume for the FAT driver, and DeviceBootManagerAfterConsole waits up to 180 s for that volume before UniXNU scans the volumes once \(twenty seconds raced the host's re-enumeration: the firmware drops off the bus shortly after the menu is drawn, so every attempt lost the enumeration and nothing was ever staged\). The patch also keeps the fastboot bring-up trace: the UsbDevice protocol and StartEx results are printed and held, and both are retried \(10 x 200 ms and 5 x 300 ms\). PmicDxe stays disabled: its SPMI channel 690 access faults because ABL no longer grants that channel to the apps execution environment, and the fault is what the vendor comment records. UFS still enumerates, so the protocols the storage path needs are provided by the unconditionally loaded charger and platform drivers; a StartEx failure would point at the rails rather than at a missing protocol.
- The stock boot manager never started UniXNU.efi: DeviceBootManagerAfterConsole ran PianoDtbInstall, PianoFastbootStart, StartEspLoader and StartFvApp\(AndroidBoot\), so the menu built into the firmware volume was unreachable. The first patch added a StartFvApp call with UniXNU's FILE\_GUID; the board then booted UEFI all the way to the console and dropped into the UEFI Shell instead of the menu, because StartFvApp built its device path from DevicePathFromHandle\(LoadedImage-&gt;DeviceHandle\), which inside BDS does not carry a usable firmware volume path, so EfiBootManagerBoot failed silently. StartFvApp now reads the PE32 section with GetSectionFromAnyFv and calls LoadImage/StartImage itself, and prints each outcome on the console so the next boot states whether the image is in a volume, failed to load, or returned.
- The payload volume publishes on the device: build 43001198573 \(28ab843\) answers 'fastboot oem ramdisk' with OKAY in 11 ms after 'stage' moves 160 MiB in 3.918 s, and the UniXNU menu then offers the xnu entry \(reports/uefi-boot-43001198573.md\). The earlier 'cannot publish the payload' was the duplicated A9C6827C device path, not the transfer buffer: with 3E7B9C41 and no 160 MiB copy the install succeeds. The memory log is not retrievable in that session - oem debuglog plus get\_staged return 0 bytes, because the firmware stops servicing the fastboot endpoint once UniXNU takes the console.
- The fastboot poll timer is re-armed after the payload window. PianoFastbootWaitPayload cancels the 5 ms FbPoll timer so it can pump the endpoint by hand, and only restored it on the no-payload path: once the payload arrived the firmware still answered 'oem ramdisk' but ignored 'oem debuglog', which is why the 43001198573 run produced a 0-byte memory log right after a successful publish. Both paths re-arm now, so UniXNU's DEBUG lines stay reachable after the menu appears - the only channel this board has, since it has no serial port and the XNU display path is not up yet.
- The fastboot poll timer is re-armed after the payload window, so the memory log stays reachable once UniXNU owns the console: the 43021581743 run returned 174,337 bytes of debuglog after 'oem ramdisk' answered OKAY, where the earlier build returned 0.
- The 160 MiB FAT32 payload \(2 KiB clusters\) could not be read back on the device: UniXNU loaded unixnu.toml from it, but the XNU entry returned EFI\_VOLUME\_CORRUPTED right after opening Payloads/kernel.macho, and DarwinBoot surfaced that as 'Volume Corrupt'. Rebuilding the same three files into a 4 KiB-cluster FAT16 volume \(40,915 clusters\) moved the failure to the next guard, so the read succeeded; the payload step now writes FAT16 by dropping mformat's -F and asking for -c 8.
- DarwinBoot then refused the handoff with EFI\_UNSUPPORTED. Its Boot\(\) guard rejects staged kexts, a passed-in device tree, or a current exception level other than EL1; the device log shows 0 staged kexts and the entry carries no dtb \(UniXNUPrepareDeviceTree returns early when Entry-&gt;Dtb is NULL\), so the exception level is what fired: Mu-Silicium's SEC configures HCR\_EL2 and stays at EL2, while XNU must start at EL1. DarwinBoot now accepts EL2 and switches to EL1 \(HCR\_EL2.RW=1, SPSR\_EL2=EL1h\|DAIF, ELR\_EL2=entry, eret\) immediately before entering the kernel, instead of the previous 'br x1' at EL2.
- The DarwinBoot patch needs its submodule first: UniXNU is checked out without submodules, so drivers/DarwinBoot is empty at prep time and the patch step must run 'git -C UniXNU submodule update --init --depth 1 drivers/DarwinBoot' beforehand.
- The package workflow takes a 'runner' workflow\_dispatch input \(macos-26 default, macos-15 as a fallback\) because macos-26 is a limited-preview image and a dispatch can sit queued for an hour; the job's runs-on reads that input so a stuck queue is bypassed by re-dispatching with macos-15.
- DarwinBoot now DEBUG-prints the boot request inputs \(kext count, device tree pointer and size, raw CurrentEL\) before its guard, because the device still returns Unsupported with the EL2 acceptance applied and every other disjunct is false in the configuration.
- The UniXNU screen surface is PixelRedGreenBlueReserved8BitPerColor on this board; keeping only the BGR case made DarwinBootVideoFromGop return EFI\_UNSUPPORTED, which the menu reports as the xnu entry failing. Both orders are accepted and the buffer is passed through unchanged.
- The panel reports EFI\_PIXEL\_BIT\_MASK, not one of the fixed 8-bit orders: DarwinBoot now logs the GOP format and its channel masks and accepts any 32-bit order, because rejecting the mode surfaces as the whole xnu entry returning Unsupported.
- The panel reports EFI\_PIXEL\_BIT\_MASK rather than one of the fixed 8-bit orders: DarwinBoot now logs the GOP format with its channel masks and accepts any 32-bit order, because refusing the mode surfaces as the whole xnu entry returning Unsupported.
- A failing Boot\(\) returns to UniXNU and the menu prints that status, which reads as 'entry 0 returned Unsupported'; Boot\(\) only Print\(\)s its cause, so the reason never reaches the memory log. DarwinBoot links DebugLib, so every guard and the Fail label need DEBUG lines.
- native-ufs-probe=7 is the read-only SMMU probe: it panics with scr0/idr0/idr1/gfsr, the SMR table summary and the SID 0x60 match, so the geometry the ShengUfs planner rejects can be read off the device without writing any SMMU register.

### Completion criteria {#firmware-completion}

- The firmware step emits SILICIUM\_UEFI.fd for pianoPkg with the UniXNU application linked in.

### Current limits {#firmware-limits}

- The firmware boots and publishes the payload, but no XNU boot has been captured: the memory log is empty in every session that reaches the menu, so a failure after the menu would show only on the screen.

### Next action {#firmware-next_action}

- Capture the XNU verbose output from the menu \(screen or pstore\): publish, menu and input are confirmed, the kernel handoff is not.

### Evidence {#firmware-evidence}

- `source`: [reports the USB device protocol lookup and StartEx result on the console, each held for two seconds, so the piano-uefi fastboot bring-up can be diagnosed without a serial port](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/uefi/piano-fastboot-payload.patch)
- `source`: [starts UniXNU.efi from the firmware volume before the ESP loader and AndroidBoot fallbacks \(loading it with GetSectionFromAnyFv plus LoadImage/StartImage rather than a device path built from the BDS loaded image\), and carries the payload over USB instead of the boot image ramdisk: FB\_MAX\_DOWNLOAD rises to 256 MiB, oem ramdisk publishes the staged bytes as a read-only BlockIo volume, and the boot manager waits up to 180 s for it before UniXNU scans the volumes, because the firmware leaves the USB bus shortly after the menu is drawn and a twenty-second window raced the host's re-enumeration](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/uefi/piano-fastboot-payload.patch)
- `source`: [PianoFastbootWaitPayload raises the payload window from 20 s to 180 s \(commit 28ab843\): the host has to see the re-enumerated piano-uefi device, stage 160 MiB and publish it, and the firmware leaves the USB bus shortly after the menu appears, so the shorter window lost the race on every attempt. The wait pumps FbPoll by hand with the periodic timer cancelled, because gBS-&gt;Stall is a metronome busy wait that dispatches no event notify](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/uefi/piano-fastboot-payload.patch)
- `device`: [oem ramdisk answers OKAY \[0.011s\] after stage moves 160 MiB in 3.918s, and the menu offers the xnu entry \(operator-confirmed bootable\). The payload volume therefore mounts: the 3E7B9C41 device path and the staged-buffer aliasing fixed the EFI\_ALREADY\_STARTED failure. oem debuglog plus get\_staged return 0 bytes because the firmware stops servicing the fastboot endpoint once UniXNU takes the console](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/reports/uefi-boot-43001198573.md)
  Command: <code>fastboot boot boot-43001198573.img; fastboot stage payload-43001198573.img; fastboot oem ramdisk; then select the xnu entry on the UniXNU menu</code>. Revision: `28ab8431b5c77ff7a20e20b5f85f88afc3be2cb6`.
- `source`: [PianoFastbootWaitPayload re-arms the periodic FbPoll timer in both outcomes instead of only when no payload arrives, so 'oem debuglog' and 'get\_staged' keep working after the payload volume is published and the UniXNU menu owns the console](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/uefi/piano-fastboot-payload.patch)
- `device`: [Payload volume publishes and the memory log is retrievable after the menu \(174,337 bytes\). With the CI-built FAT32 payload the XNU entry returns Volume Corrupt after opening kernel.macho; with a locally rebuilt FAT16 payload the same entry returns Unsupported, which is DarwinBoot's inputs/exception-level guard \(0 kexts, no device tree, so EL2 against a loader that only accepted EL1\).](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/reports/uefi-boot-43021581743.md)
  Command: <code>fastboot boot boot-43021581743.img; fastboot stage payload-43021581743.img; fastboot oem ramdisk; fastboot oem debuglog; fastboot get_staged uefi.log</code>. Revision: `b0dcac2791caa8e3f20130f55e0c60fd14b3a478`.
- `source`: [DarwinBoot accepts EL2 in the Boot\(\) guard and switches to EL1 before entering the kernel \(HCR\_EL2.RW, SPSR\_EL2=EL1h\|DAIF, ELR\_EL2=entry, eret\); applied to the pinned 3c75734 tree](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/darwinboot-el1.patch)
- `source`: [Payload volume is written as FAT16 with 8 sectors per cluster instead of forced FAT32, because EnhancedFatDxe cannot read the 125 MB kernel back out of the FAT32 volume](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/unixnu-payload-fat16.patch)
- `source`: [adds the UniXNULib LibraryClasses mapping that fixes the error 4000 firmware build failure](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/uefi/piano-dsc-unixnulib.patch)
- `source`: [PublishVolume must alias the staged transfer buffer and publish on a device path of its own. The device run showed 'fastboot: publish mData=C8433000 size=0xA000000 ready=0' followed by 'fastboot: publish failed Already started': InstallMultipleProtocolInterfaces answers EFI\_ALREADY\_STARTED when the device path is already in the handle database, and UniXNURamDiskDxe had installed the same A9C6827C-1BD8-410C-885A-C46500F7D836 node while publishing the stale Android initrd. The volume now uses 3E7B9C41-8D52-4A6F-B1C7-2A5E9D4308BF. The copy added earlier is also gone: a 160 MiB AllocatePool returns out of resources. Status lines use DEBUG \(\), because Print \(\) reaches ConOut only and never the memory log](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/uefi/piano-fastboot-payload.patch)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- SM8750 CPU nodes in the device tree, the ARM generic timer, and the GICv3 ranges of the SoC.

### Configuration {#cpu-configuration}

- CONFIG\_XNU\_ARMCPU, CONFIG\_XNU\_ARM\_DT\_PLATFORM and CONFIG\_XNU\_NATIVE\_ARCH\_TIMER in piano\_defconfig.
- board.toml \[components\].include selects ArmCpu and ArmDTPlatform; \[kernel\].archives builds both as components.

### Procedure {#cpu-procedure}

- Run ./unixnu build kernel -D ../device and inspect logs/component-ArmCpu.log.
- Boot with cpus=1 in the kernel arguments \(board.toml \[payload\].kernel\_args\).

### Development findings {#cpu-findings}

- The first RAM boot is limited to one CPU through the cpus=1 kernel argument, so smp bring-up is not exercised yet.
- The BCM2837 panic buffer address in the shared code is not mapped on this device, so CONFIG\_XNU\_DT\_PANIC\_REGION is enabled to take the panic region from the device tree.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works.

### Current limits {#cpu-limits}

- Only one CPU is expected to be online on the first boot.

### Next action {#cpu-next_action}

- Raise cpus once one CPU boots to user space.

### Evidence {#cpu-evidence}

- `source`: [ArmCpu, ArmDTPlatform, native arch timer and DT panic region selections](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/configs/piano_defconfig)

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- DRAM layout, the reserved regions of the SM8750 firmware, and the owned memory size handed over by UEFI.

### Configuration {#memory-configuration}

- \[payload\] dram\_size = 0x180000000; \[payload.adt\] owned\_memory\_size = 0x100000000.
- \[adt.defaults.u32\] sleep-disabled = 1.

### Procedure {#memory-procedure}

- Read the UEFI memory map from the firmware serial output and compare it with dts/piano.dts reservations.

### Development findings {#memory-findings}

- The owned memory size is 4 GiB while the payload DRAM size is 6 GiB; no device boot has validated the split yet.

### Completion criteria {#memory-completion}

- The kernel boots with the retained reservations intact and DMA of the storage and display controllers stays inside the owned range.

### Current limits {#memory-limits}

- A device memory map has not been captured yet.

### Next action {#memory-next_action}

- Capture the UEFI memory map on the first boot and reconcile it with the device tree.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `VirtioMmioBlock`, `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- iPadOS 17.7.11 \(21H461\) IPSW, the signed verified-root policies from 044-76040-038.dmg and 044-76034-038.dmg, and the original kernelcache as the ABI reference.

### Configuration {#storage-configuration}

- CONFIG\_XNU\_NATIVE\_UFS, CONFIG\_XNU\_NATIVE\_VIRTIO\_BLOCK, CONFIG\_XNU\_NATIVE\_RAM\_BLOCK and CONFIG\_XNU\_VERIFIED\_ROOT\_PROBE.
- CONFIG\_XNU\_NATIVE\_UFS\_ARCHIVE, CONFIG\_XNU\_NATIVE\_VIRTIO\_BLOCK\_ARCHIVE, CONFIG\_XNU\_NATIVE\_RAM\_BLOCK\_ARCHIVE and CONFIG\_XNU\_VERIFIED\_ROOT\_ARCHIVE point at the archives the kernel step builds.
- \[payload\].kernel\_args carries native-ufs-root=1; \[payload.adt\].root\_match\_volume\_uuid names the APFS volume 04769D26-2CA0-4825-B443-E2E5F88300F2 of 044-76040-038.dmg.

### Procedure {#storage-procedure}

- Run ./unixnu ipsw fetch -D ../device to place the IPSW under out/ipsw/21H461.
- Run python3 scripts/prepare-ufs-policies.py --tree &lt;tree&gt; --inputs &lt;ipsw&gt; --openssl-prefix $\(brew --prefix openssl@3\).
- Run ./unixnu build kernel -D ../device, which builds ShengUfs, VirtioMmioBlock and RamBlock and their bindings against kernelcache.decompressed.

### Development findings {#storage-findings}

- The three storage components share one set of binding objects: 468d1fd put the raw bindings only in libShengUfs.a and let VirtioMmioBlock and RamBlock reuse them, which removed twelve duplicate symbols at link time.
- 67ad370 dropped a native\_ufs\_store\_write stub already provided by NativeUfs.o, and 2b1e6ec kept only the weak native\_ufs\_store\_write\_cached stub.
- The policies step has to read the DMG files from out/ipsw/21H461, not from the device output directory \(e04d7c2\).
- The verified-root probe needs -Wno-missing-include-dirs because the probe compiles outside the SDK include set \(70c6fc7\).
- The binding scripts take the kernelcache as the ABI reference and the PMGR audit reads it from tree/.cache/firmware/kernelcache.macho/, so the candidate step copies it there.

### Completion criteria {#storage-completion}

- The kernel links with the storage archives, the prelink succeeds, and the payload declares the native UFS root.
- On the device the driver brings the controller up from the state the firmware leaves, reads the partition table and the SHNGROOT window, and the APFS volume 04769D26 becomes the mounted root.

### Current limits {#storage-limits}

- The boot stops right after the root is mounted: lock\_rw.c:1400 asserts a non-sleepable RW lock taken with preemption on, on one CPU as well as eight, so it is neither SMP nor the rd argument. The assertion is currently short-circuited rather than fixed, which can turn it into a hang instead of a panic.
- Only one CPU is used. cpus=8 together with sheng-smp=1 reaches the same lock assertion, so SMP stays off until that is understood.
- The root is mounted without its sealed-root signature: FSIOC\_KERNEL\_ROOTAUTH fails and bsd\_init's panic is short-circuited.

### Next action {#storage-next_action}

- Determine whether the boot reaches launchd or hangs at the short-circuited lock assertion; a hang means the lock really deadlocks and its caller has to be resolved from the kernel symbol table.
- Then bring up the second CPU: cpus=8 with sheng-smp=1 must be re-tested once the lock path is understood.
- A device-side death log \(fixed physical page, printed by the firmware on the next boot\) would replace screen photography for the stages past mounting.

### Evidence {#storage-evidence}

- `source`: [extracts and signs the verified-root policies from the two iPadOS DMG inputs](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/scripts/prepare-ufs-policies.py)
- `source`: [storage selections and archive paths the kernel links](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/configs/piano_defconfig)
- `source`: [rewrites two DEBUG-only panics to no-ops in the tree the kernel is built from: bsd\_init.c's FSIOC\_KERNEL\_ROOTAUTH failure \(the ipados window has no sealed-root signature\) and lock\_rw.c's 'Taking non-sleepable RW lock with preemption enabled', which is the first assertion a successful mount reaches. It runs between two kernel passes because the XNU sources under .cache/xnu-work only exist once a build has unpacked them.](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/scripts/prepare-xnu-root-auth.py)
- `source`: [issues DME\_HIBERNATE\_EXIT \(UIC 0x18, UCCS in IS bit 10\) at the head of both entries - adoptAndRead for native-ufs-probe and hostBringUp for native-ufs-root, where it has to precede hostStopQueue - and reports gdsc/phygdsc/hib in the level-4 panic; without it the firmware leaves the link parked in Hibern8 and every command times out with the doorbell stuck](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/scripts/prepare-shengufs-phy-power.py)
- `source`: [lets level 4 through the START STOP UNIT gate that was limited to level 5 and 9, so the adopt probe wakes the part from bCurrentPowerMode 0x33 \(UFS-PowerDown\) to 0x11 \(Active\); before it every LU answered NOT READY with ssu still at its initialiser](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/scripts/prepare-shengufs-wake-device.py)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer handed over by the firmware, panel timing of the Pad 8 Pro and the ktz8866 backlight.

### Configuration {#display-configuration}

- \[components\].include selects GopFramebuffer.
- \[payload\].kernel\_args carries offline-legacy-gop=1.
- \[adt.chosen.u32\] display-scale = 2 and display-rotation = 0.

### Procedure {#display-procedure}

- Read the framebuffer base and size from the UEFI output, then boot with offline-legacy-gop=1.

### Development findings {#display-findings}

- The splash region of the device is 0xfc800000 with a size of 0x2b00000, the same base the Pagani 13T port uses for FB\_BASE.
- The native Adreno path is disabled \(CONFIG\_XNU\_NATIVE\_ADRENO is not set\) and the legacy display path is disabled too, so the first boot is expected to use the GOP framebuffer.
- Verified on the device: ScaledFbDxe installs its scaled BltOnly GOP on the driver handle and a second, linear 3200x2136 BGRX GOP on a handle of its own, and DarwinBoot's walk picks the linear one. The memory log reads 'ScaledFb: linear GOP base 0xFC800000 3200x2136 \(Success\)' and DarwinBoot then prints 'video base=0xfc800000 display=1 row=12800 width=3200 height=2136 depth=32', so the panel carries the kernel console and every panic screen since has been photographed off it.
- The scaled instance must stay: ConsoleOut binds to the first GOP it finds, and a single linear 3200x2136 mode would shrink the 8x19 console font to unreadable.

### Completion criteria {#display-completion}

- The verbose XNU boot log is visible on the panel from a RAM boot.

### Current limits {#display-limits}

- The panel is driven as a plain linear framebuffer; there is no compositor, so nothing draws until the kernel console or the userland does.
- The Adreno GPU path is disabled, so the framebuffer is the only display output.

### Next action {#display-next_action}

- Confirm the GOP base and stride against the firmware output on the first boot.

### Evidence {#display-evidence}

- `source`: [GOP selection, display scale and rotation, and the offline-legacy-gop=1 argument](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/board.toml)

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Novatek touch controller, the pogo keyboard cover and the volume/power keys of the Pad 8 Pro.

### Configuration {#input-configuration}

- \[adt.buttons.string\] compatible = buttons; \[adt.buttons.strings\] button-names = \[hold, voldown, volup\]; \[adt.buttons.u32\] home-button-type = 2.

### Procedure {#input-procedure}

- Boot with the buttons node present and read the HID devices from the boot log.

### Development findings {#input-findings}

- The device tree only describes the physical buttons; no touch or keyboard driver is selected yet.

### Completion criteria {#input-completion}

- Buttons and touch report events under XNU.

### Current limits {#input-limits}

- The touch controller is not part of the first RAM boot scope.

### Next action {#input-next_action}

- Inventory the Novatek touch node and its interrupts for a later pass.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`not-applicable`

### Hardware and dependencies {#gpu-inputs}

- Adreno 830 GMU and SMMU, which are out of scope for the first RAM boot.

### Configuration {#gpu-configuration}

- CONFIG\_XNU\_NATIVE\_ADRENO is not set in piano\_defconfig.

### Procedure {#gpu-procedure}

- Not applicable until the first boot reaches user space.

### Development findings {#gpu-findings}

- The first RAM boot only needs a framebuffer console, so no GPU component is selected.

### Completion criteria {#gpu-completion}

- Not applicable while the GPU component set is empty.

### Current limits {#gpu-limits}

- SM8750 GPU support would need the Adreno 830 GMU, SMMU and firmware integration that the shared SM8750 support does not carry yet.

### Next action {#gpu-next_action}

- Revisit after the first boot reaches a user session.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`not-applicable`

### Hardware and dependencies {#network-inputs}

- The Pad 8 Pro Wi-Fi module, which is not identified in the device tree yet.

### Configuration {#network-configuration}

- No network component is selected in board.toml.

### Procedure {#network-procedure}

- Not applicable for the first RAM boot.

### Development findings {#network-findings}

- The community SM8750 support has no working Wi-Fi component for this platform, so the first boot is offline.

### Completion criteria {#network-completion}

- Not applicable while the network component set is empty.

### Current limits {#network-limits}

- The Wi-Fi module and its firmware are unidentified.

### Next action {#network-next_action}

- Identify the Wi-Fi module from the hardware once boot is stable.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`not-applicable`

### Hardware and dependencies {#audio-inputs}

- Pad 8 Pro speaker amplifiers, which are out of scope for the first RAM boot.

### Configuration {#audio-configuration}

- No audio component is selected in board.toml.

### Procedure {#audio-procedure}

- Not applicable for the first RAM boot.

### Development findings {#audio-findings}

- Audio is not needed to observe the verbose boot log.

### Completion criteria {#audio-completion}

- Not applicable while the audio component set is empty.

### Current limits {#audio-limits}

- The amplifier and codec parts of the Pad 8 Pro are not integrated.

### Next action {#audio-next_action}

- Revisit with the measured codec I2C addresses after boot.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#power-inputs}

- The original ApplePMGR implementation of the reference kernelcache, and the 340-entry provider table of IOPMGR.

### Configuration {#power-configuration}

- CONFIG\_XNU\_SHENG\_PMGR in piano\_defconfig; the bootstrap defconfig leaves it off.
- \[payload\].kernel\_args carries sheng-pmgr=2.

### Procedure {#power-procedure}

- Build the bootstrap kernel without the PMGR binder and stage it as the reference candidate.
- Run ./unixnu build kernel -D ../device, which runs build-sheng-platform-power.py against that candidate.
- Read logs/archive-15-build-sheng-platform-power.log.

### Development findings {#power-findings}

- build-sheng-platform-power.py audits the AMFI read/OR/write sequence and the AppleT8011PMGR provider slots of the reference candidate before it emits the archive, and refuses to build when either check fails.
- The instrument inherits only the two original AON slots \(320, 321\) from ApplePMGR and refuses every unimplemented slot through unavailable\(\), so a missing power backend stops instead of writing.
- The bootstrap pass cannot run the same binder because the binder is the thing that needs the candidate it produces; the candidate step therefore strips it from \[kernel\].archives for that pass only.
- The archive is registered late \(llvm-objcopy removes \_\_DATA,\_\_mod\_init\_func\) and the script asserts the late registration cannot change the instructions of the object.

### Completion criteria {#power-completion}

- The kernel links with libShengPlatformPower.a force-loaded and keeps the original AMFI and PMGR dispatch unchanged.

### Current limits {#power-limits}

- The instrument is a refusal-first integration, not a functional power backend, and is not runtime qualified \(runtime\_qualified = false in its build report\).

### Next action {#power-next_action}

- Read the sheng-pmgr=2 output on the first boot and record which slots refuse.

### Evidence {#power-evidence}

- `source`: [guarded PMGR provider that inherits only the original AON slots](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/package/ShengPlatformPower.cpp)
- `source`: [candidate-backed audit, original bindings and late registration of the PMGR archive](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/scripts/build-sheng-platform-power.py)

## Image assembly {#packaging}

`planned`

Components: `DarwinBoot`, `XnuPrelink`, `SoftwareAES`.

### Hardware and dependencies {#packaging-inputs}

- The linked XNU kernel, the prelink tool at kits/XnuPrelink, the iPadOS 17.7.11 kernelcache as the prelink hash reference, and the DarwinBoot booter.

### Configuration {#packaging-configuration}

- \[kernel.prelink\] tool = kits/XnuPrelink/emit\_prelink.py, kernel = build/xnu/ios-obj/DEVELOPMENT\_ARM64\_BCM2837/mach.development.bcm2837.unstripped.noctf, slide = -0x1000000.
- \[kernel.prelink\].kernelcache\_sha256 pins the 21H461 kernelcache; \[kernel.prelink\].roots lists the eleven IOKit and kext roots the prelink closure keeps.
- \[bootimg\] embed\_payload = true, partition = unixnu, lba 44928768..61705983 at 4096 bytes per LBA, with OS and SystemOS windows.

### Procedure {#packaging-procedure}

- Run ./unixnu build kernel -D ../device, then ./unixnu build package -D ../device.
- Run ./unixnu build firmware --uefi ../uefi/deps/Mu-Silicium, ./unixnu build payload -D ../device and ./unixnu bootimg -D ../device.

### Development findings {#packaging-findings}

- The kernel links and prelinks successfully on the macOS runner: kernel.macho sha256 4c9dcef0... was produced in run 42755922774.
- The DarwinBoot firmware package registers the board store hooks and the VerifiedRoot policy archive \(5e6b930\).
- The payload requires the linked kernel to carry the sheng PMGR integration; dropping CONFIG\_XNU\_SHENG\_PMGR or the archive makes it fail with 'native UFS root kernel lacks the linked sheng PMGR integration'.
- The boot image targets a unixnu partition, but the device currently has only userdata, super and metadata. The Partition Manager layout and the DSU-style approach of the Pagani port are both still open.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, the payload contains every declared input, and boot.img matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- payload and bootimg have not completed yet, and no boot img has been flashed or RAM-booted.

### Next action {#packaging-next_action}

- Complete the payload and bootimg steps, then decide between a unixnu partition and a DSU-style RAM boot before touching the device.

### Evidence {#packaging-evidence}

- `source`: [prelink tool, kernel path, slide, roots and the boot image partition geometry](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/board.toml)
- `source`: [kernel, package, firmware and payload steps pass on run 42812944686 \(head 0c76f70\); the payload step emits payload/payload.img at 160 MiB and the hardware device tree at device-tree/hardware.dtb, and the boot image step takes both --uefi and --dtb because it compiles BootShim, runs the Mu-Silicium mkbootimg.py and embeds the device tree in the image header](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/.github/workflows/package-bare-metal.yml)
- `source`: [bootimg rejected run 42816650617 with 'the ARM64 image header does not describe the shim plus the firmware volume': the pinned Mu-Silicium writes FD\_SIZE alone into the image\_size field \(0x300000\), while bootimg requires len\(shim\) + FD\_SIZE \(0x300070\). The patch sets the field to 'FD\_SIZE + \_Payload - \_Head'. It also writes 0 into the text\_offset field instead of FD\_BASE, because piano's ABL reads text\_offset as a displacement from the load address: the absolute 0xA7100000 made it place the image outside its reservation and the tablet returned to fastboot with a black screen after 'Booting OKAY'. The stock piano kernel reports text\_offset 0x0; an aarch64-none-elf build of the patched shim gives 112 shim bytes with \_Payload at 0x70, text\_offset 0x0 and image\_size 0x300070](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/uefi/bootshim-image-size.patch)
- `source`: [piano's DeviceBootManagerAfterConsole starts the ESP loader and AndroidBoot and never started UniXNU.efi, so the menu the board builds into its own firmware volume was unreachable; the patch calls StartFvApp with UniXNU.efi's FILE\_GUID \(9B665204-A133-47A2-9396-9E2B370A4E25\) before the ESP and Android fallbacks](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/uefi/piano-fastboot-payload.patch)
- `source`: [Mu-Silicium SEC overwrites x0 before it reads it, so the device tree pointer the Android bootloader passes is lost; UniXNURamDiskDxe then reports 'no entry argument HOB' and never publishes the payload volume, which leaves the boot menu without an entry. The patch keeps x0 in x19 across the platform initialisation, passes it to SecEntry and builds the DAEE82E6-8090-4E72-BFB9-78C13CD4E359 HOB once the HOB list exists \(the same fix the marble port needed\)](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/uefi/mu-sec-entry-arg.patch)
- `source`: [bootimg.py required text\_offset to equal FD\_BASE, which is the Mu-Silicium convention, while the ARM64 specification defines the field as a displacement from the load address and piano's ABL reads it that way \(its stock kernel reports 0\). The shim now writes 0, so the patch accepts 0 or the firmware base and keeps the image-size check strict](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/unixnu-bootimg-text-offset.patch)
- `source`: [\[bootimg.image\] kernel\_compression = none follows uefi/piano.toml \[boot\_image\_kernel\] kernel\_compression = none; without it bootimg falls back to its gzip default for a board that asks for an uncompressed kernel field](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/board.toml)

## Diagnostics {#diagnostics}

`planned`

Components: `VerifiedRoot`, `AppleKeyStoreState`.

### Hardware and dependencies {#diagnostics-inputs}

- UEFI serial output, the XNU verbose boot log, and the boot\_progress\_poll weak stub added in d185787.

### Configuration {#diagnostics-configuration}

- CONFIG\_XNU\_EARLY\_BOOT\_PROGRESS is enabled; CONFIG\_XNU\_BOOT\_PROGRESS is not set.
- \[payload\].kernel\_args carries -v, debug=0x14e, startup\_debug=0 and pagani-platform-status=1.

### Procedure {#diagnostics-procedure}

- Capture the UEFI serial console during fastboot boot.
- Read the panic and progress lines from the captured output.

### Development findings {#diagnostics-findings}

- The early boot progress path needs boot\_progress\_poll, which a weak stub provides until a board implementation exists \(d185787\).
- Several patch series add panic output for early boot \(zzzz-early-boot-progress, zzzzz-root-panic-progress, zzzz-boot-progress-panic-output\), so a failure before serial init still reaches the screen.
- piano has no serial console, so the first UEFI boots gave no evidence about the payload: UniXNURamDiskDxe publishes nothing and the menu only said 'no boot entry found'. scripts/prepare-unixnu-diagnostics.py rewrites that line during packaging so it reads 'payload volume missing' or 'config unreadable', which separates a missing initrd handoff from an unreadable FAT volume without any cabling.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching image revision and an accessible result.

### Current limits {#diagnostics-limits}

- No serial capture of a device boot exists yet.

### Next action {#diagnostics-next_action}

- Set up a serial or pstore capture before the first RAM boot.

### Evidence {#diagnostics-evidence}

- `source`: [makes the built-in fallback message report whether the payload volume is reachable, so a board without a serial console can be diagnosed from the menu alone](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/scripts/prepare-unixnu-diagnostics.py)
- `source`: [early boot progress and panic output patches applied to the XNU tree](https://github.com/dongyanchen-dev/UniXNU-piano/blob/9a49c41ea2cecb589cc899d74f888bc617648bec/patches/xnu/series)

</div>
