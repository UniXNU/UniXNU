# XREAL Android XR Puck \(Aura\), Qualcomm SXR2330P

[shinyquagsire23/UniXNU-axrpuck](https://github.com/shinyquagsire23/UniXNU-axrpuck)

<div v-pre>

XREAL Android XR Puck \(Aura\), Qualcomm SXR2330P. visionOS 27.2.1 \(24N124\) reaches the Home View over DisplayPort, tethered: RAM-booted with fastboot boot, root and Data served by a host over USB. Android stays the default boot.

Source record: [porting.toml](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/porting.toml), `57f1654e728eacb464ef521b09ce9e937ae2deac`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [wireless](#wireless) | `planned` |
| [video](#video) | `implemented` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [userspace](#userspace) | `implemented` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `SoftwareAES`.

### Hardware and dependencies {#configuration-inputs}

- niobe SoC from UniXNU-niobe-common \(sibling checkout\).
- OS profile visionos-27.2.1-24N124: visionOS 27.2.1 userspace; the kernel links Apple's kexts from the iPadOS 27.0.1 \(24A446\) kernel collection.
- The visionOS IPSW for RealityDevice14,1, supplied by the builder.

### Configuration {#configuration-configuration}

- board.toml selects the components, kernel archives, prelink roots, the xnu-12377 patch series and the N301 identity in the ADT; axrpuck\_defconfig sets the kernel options.

### Procedure {#configuration-procedure}

- ./unixnu defconfig axrpuck\_defconfig -D ../UniXNU-axrpuck; ./unixnu status --json -D ../UniXNU-axrpuck

### Development findings {#configuration-findings}

- visionOS 27 installs network rules \(NECP\) with a signing identifier and no program UUID, one for each app that is not Apple's; XNU 12377 needs patches/xnu-12377/niobe-necp-signing-identifier.patch, or each of them applies to every program.
- No prelink bindings exist for a RealityDevice kernelcache, so the kernel side stays on 24A446 while userspace is 24N124.
- visionOS daemons need visionOS's own sandbox collections: scripts/patch-sandbox-collections.py puts them in the payload's kernel.
- visionOS offers environments on a board it takes for a virtual device only with the feature flag RealityEnvironment/ShowEnvironmentsOnSimulator; niobe-feature-flags.patch writes it into Data before launchd starts \(niobe-feature-flags=0 leaves it out\).
- locationd crash-looped until the feature flag CoreLocation/CLAutoCohort was switched off; the same patch writes it.
- Kernel flags in axrpuck\_defconfig may not point at files an archive builder stages: the first pass of a new output tree compiles before those builders run.
- The kernel command line holds 1000 bytes; settings every run uses belong in the code as defaults, not in board.toml.
- Trust modules can be added at run time only with apps=1 \(niobe-apps-trust.patch\); without it the runtime is initialized as Apple does for this kind of kernel.
- launchd and MobileGestalt look for device tree nodes named wlan and bluetooth. niobe-bluetooth-addon.patch puts the adapted bluetoothd over /usr/sbin only after its library is over /usr/lib, and only when both match their SHA-256.
- The result of a Wi-Fi join is longer than kev\_post\_msg takes; sheng-wifi-association-event.patch raises the limit for Apple's 802.11 events only.
- The Cortex-A78C has no FJCVTZS, which Apple's JavaScriptCore uses without asking; niobe-emulate-fjcvtzs.patch emulates it for user processes. Before that Safari's pages ended in a crash loop.
- niobe-prof=2 and 3 follow one of the Home View's threads with all its stacks \(niobe-thread-top-profile.patch\).

### Completion criteria {#configuration-completion}

- Sources resolve, every selected component has an area, and status shows the intended patch order.

### Current limits {#configuration-limits}

- The visionOS profile is not in upstream UniXNU yet.
- feeds.toml resolves the SoC repository from a sibling checkout, not a pinned commit.

### Next action {#configuration-next_action}

- Submit the visionOS profile upstream and pin UniXNU-niobe-common by commit.

### Evidence {#configuration-evidence}

- `source`: [The programs laid over /usr/libexec have their sources in userspace/ of this repository since 2026-12-27; the patches changed in their descriptions only.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-tools-addon.patch)
- `source`: [Changes words of a signed file after a page passed its check \(CLOCK.md\); booted and measured on 2026-12-26. On 2026-12-27 57689 library pages were dropped at run time: before the change to the validation bitmap all clocks were wrong afterwards, with it all are right.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-clock-fixups.patch)
- `source`: [Mounts a recorder made from the system's own and a delta over the original. On 2026-12-26 the log said ready and mounted, and screenshots whose first picture came after 2 s were not black.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-royad-addon.patch)
- `source`: [With apps=1 the program of an app from the Mac is not marked as a part of the system. On 2026-12-25 visionOS asked the wearer whether a test app may track hands, and took the answer; Apple's own programs keep the mark.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-outside-apps.patch)
- `source`: [Interrupts off for over 0.625 ms stopped the system twice on 2026-12-27. Now noted with a backtrace and printed: 18 stretches of 0.31 to 0.41 ms in the first boot, all in the scheduler's scan of the waiting threads, about a minute after the start.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-interrupt-report.patch)
- `source`: [launchd starts com.apple.arkitd only when the image's add-on brings a program of its own for it. Apple's needs hardware the puck lacks and keeps backboardd waiting. Seen on 2026-12-25 with images with and without one.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-arkitd.patch)
- `source`: [Component, archive, prelink and identity selection.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/board.toml)
- `source`: [Replaces the sandbox profile collections with 24N124's.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/patch-sandbox-collections.py)
- `source`: [A kernel build from an empty output tree passed under visionos-27.2.1-24N124 on 2026-12-22, without warnings in the kernel passes' output.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/configs/axrpuck_defconfig)
- `source`: [com.apple.fairplayd.H2 is switched off beside arkitd: it cannot start here, and callers waited for it without end. On 2026-12-28 Freeform and the App Store opened with it off \(v577\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-arkitd.patch)
- `source`: [tmp/v597-sway.img stopped with an empty panic log, a panic within a panic. The patch is built and linked in both kernels and boots \(v598\); no panic has used it yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-panic-told.patch)
- `source`: [v600: a pinch draws in Freeform. text\_fixups lets its isVirtualDevice say yes; before, its own debug lines said the pen refuses a finger touch, and the canvas moved.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/board.toml)
- `source`: [AppleGameControllerPersonality is in the kernel collection: without it a paired DualSense had no driver \(AppleUserHIDEventDriver start fail\) and gamecontrollerd saw no gamepad.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/board.toml)
- `source`: [Our drivers' code, constants and data lie in segments of their own in the holes of left-out kexts; v682 boots with 1.8 MB instead of 2.5 KB left for kernel code](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-driver-segments.patch)
- `source`: [Runs DarwinBoot's ParseKernel on the host; names the line that refused the first v682 kernel](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/check-loader.py)
- `source`: [A device register that answers after more than 0.625 ms is reported instead of a panic; v685 stopped once on a 900 us doorbell write. Booted since v686.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-slow-registers.patch)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium fork with NiobePkg and axrpuckPkg; the stock ABL loads it with fastboot boot; no stock Qualcomm DXEs.

### Configuration {#firmware-configuration}

- FD\_BASE 0xA7100000, FD\_SIZE 0x300000; boot shim at 0xa8000000; RAM-emulated variables; DEBUG log in the RAM mailbox at 0xc1500000.

### Procedure {#firmware-procedure}

- Pack boot shim, firmware volume, Linux fallback and FAT payload into one kernel image; boot it with fastboot boot only.

### Development findings {#firmware-findings}

- The stock ABL rejects a boot.img ramdisk, so the payload travels in the kernel blob and an FDT copy hands it to UniXNURamDiskDxe.
- The UEFI memory map needs the HLOS RAM regions from ABL's FDT; without them DarwinBoot has no room for its window.

### Completion criteria {#firmware-completion}

- The firmware enters the UniXNU menu from the payload and DarwinBoot hands off to XNU.

### Current limits {#firmware-limits}

- Tethered only: nothing is installed to flash.

### Next action {#firmware-next_action}

- Give the firmware packages and the drivers in sources/ repositories of their own.

### Evidence {#firmware-evidence}

- `source`: [First firmware boots, payload discovery and the Android chainload.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/reports/bringup-2026-12-16.md)
- `source`: [Names the optional radio and video processor files a user takes from their own puck; none is pinned or included.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/proprietary-files.txt)
- `source`: [The firmware packages, the GPU driver, the older Metal driver, hardware video and the visionOS bluetoothd tools as patches on public revisions; fetch.py rebuilt the four that are commits from GitHub with the same trees as ours; the firmware packages came out the same files, its build from there has not been tried.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/README.md)
- `source`: [Now with 64 GiB of GPU addresses: windows of 1 GiB for 55 apps. Dusklight, which stopped at its first buffers with 384 MiB, draws its title scene in tmp/v598-sway.img \(2026-12-28\). fetch.py makes the same tree.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/Adreno830.patch)
- `source`: [v601's driver patch: the GPU's temperature sensors on niobe and the governor's window. fetch.py builds the same tree from the public base.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/Adreno830.patch)
- `source`: [Adreno830.patch and QcomIris.patch renewed on 2026-12-30; fetch.py rebuilds both from their public bases to the same trees.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/sources.toml)
- `source`: [VtHost keeps the device session open after a dfin: the host test scrubs through 24 pictures without a new session, where the 18th was dropped before.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/QcomIris.patch)
- `source`: [Renewed for the change to VtHost.cpp; fetch.py builds the same tree.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/QcomIris.patch)
- `source`: [Places \_\_DRV\_EXEC, \_\_DRV\_CONST and \_\_DRV\_DATA in the largest free run; fetch.py makes the recorded tree](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/XnuPrelink.patch)
- `source`: [Renewed for the lower clock at rest; the recorded tree is the one of the commit.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/Adreno830.patch)
- `source`: [Renewed: no trace lines for the planned power cycles; the recorded tree is the one of the commit.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/Adreno830.patch)

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- Six Cortex-A78C r0p2 \(MPIDR 0x000-0x500\), PSCI over SMC through Gunyah, arch timer at 19.2 MHz.

### Configuration {#cpu-configuration}

- smp=1 cpus=5: five cores run XNU, the sixth is kept for the RAM-log escape; cpu0-1 are tagged E, cpu2-5 P.
- cf=2 raises the CPU clocks \(up to 2707 MHz\) and ddr=4224 votes for the memory speed Android pairs with them; both are the defaults.
- llcc=3 \(the default\) turns on the system cache as Android does, for the CPUs, the SMMUs' walks, writes and the GPU; llcc=2 leaves the GPU out, llcc=1 only reads it.

### Procedure {#cpu-procedure}

- Boot with smp=1 cpus=5 and check that work is scheduled on all five cores.

### Development findings {#cpu-findings}

- PAC \(APA=3, GPA=1\) works at EL1 under Gunyah, which meets the arm64e requirement.
- Secondary start needed an MPIDR mask, cache cleaning of what the cores read uncached, and recovery of a lost start-up IPI \(UniXNU-niobe-common\).
- Without a memory vote from the CPUs, DDR stays at the display's request, about 750 MHz. With windows open on the glasses, 4224 MHz gives 42 to 44 pictures a second instead of 29 to 30.
- The wlan and bluetooth nodes of the device tree describe no processor or clock; the processor nodes are unchanged.
- The firmware leaves the system cache behind the 4 MiB L3 inactive. With the CPUs' 4 MiB slice on, a dependent load over 8 MiB takes 38.5 ns instead of 63.4, and the home menu over a window is drawn at the full 72 Hz about 65 percent of the time under a turning head instead of 16.
- visionOS's Swift runtime and audio libraries have the 24 MHz clock of Apple's chips compiled in. At 19.2 MHz one second of Task.sleep took a second plus a quarter of the uptime, and films ran at 80 percent. With the words changed as pages are loaded, Task.sleep takes 1.03 s and a 60 Hz film gets its 60 pictures a second.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and handles timer interrupts and IPIs.

### Current limits {#cpu-limits}

- The sixth core is not used by XNU.

### Next action {#cpu-next_action}

- Find why visionOS's start keeps all cores so busy that its watchdog kills some system apps.

### Evidence {#cpu-evidence}

- `source`: [CPU topology and PSCI enable method.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/dts/axrpuck.dts)
- `source`: [CPU, L3 and memory votes with a temperature limit.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckCpuFreq.cpp)
- `source`: [System cache slices, set up as the vendor's driver does.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckLlcc.cpp)
- `source`: [The libraries with a 24 MHz clock, the table of changed words and the kernel patch that applies it.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/CLOCK.md)
- `source`: [The table also takes single words that are not about the clock. The first lets a recentre go on without ARKit's tracking service: on 2026-12-28 holding the Crown left an empty picture on v577 and brought the windows back on v578.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/add-clock-fixups.py)
- `source`: [While the display is black for want of use, the cores stay at 1.1 GHz and the memory votes are given back; on 2026-12-28 they went from 2707 to 1094 MHz and came back at the first movement.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckCpuFreq.cpp)
- `source`: [--earlier takes the clock table of an earlier add-on for a Mac without the volume of visionOS at hand; the table is byte for byte the one it had, and the Clock app shows a second as a second on images built so \(v645 to v655\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/add-clock-fixups.py)
- `source`: [Another single word: a step backwards in a film with uneven picture times \(every recording of the puck's own\) never returned, and mediaplaybackd ended itself after 10 s; Photos showed a crossed-out play sign. On v670 100 steps take 66 ms, seeks 70 to 150 ms, and dragging in Photos keeps playing \(VIDEO\_CODEC.md\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/add-clock-fixups.py)
- `source`: [At a long rest the cores run at 652 MHz and the L3 at 556 \(v693, 2027-01-01\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckCpuFreq.cpp)
- `source`: [v703, 2027-01-02: six more words \(the hands at a time\) are found at their place and applied; the app that asks that way gets its hands](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/add-clock-fixups.py)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- 16 GiB DRAM; low window at 0x80000000 with firmware carve-outs; UEFI map generated from xbl\_config and ABL's FDT.

### Configuration {#memory-configuration}

- owned\_memory\_size 0x300000000 \(12 GiB\), placed by DarwinBoot in the largest conventional run.
- The GPU's buffer pool comes from the free runs outside that window \(owned\_memory\_outside\_ranges\): the largest and up to three more of at least 256 MiB, 2080 MiB in all \(gpu-pool-outside=1 takes only the largest, 0 none\).
- Private apps SMMU domains for the display and USB masters.

### Procedure {#memory-procedure}

- Compare DarwinBoot's memory map with the UEFI map before the first kernel entry.

### Development findings {#memory-findings}

- Reading some no-map carve-outs resets the SoC, so XNU must not touch unlisted regions.
- 4 GiB ran out while backboardd compiled its shaders again after a Turnip change; with 5.75 GiB a second environment did not load; with 10 GiB 2.7 GiB are free at the Home View, and one YouTube page and one video page in Safari left 0.1 to 1.3 GiB. With 12 GiB the same pages leave 1.7.
- A larger window shrinks the kernel's three equal address ranges, and every GPU buffer is mapped in the shared data range; niobe-kmem-shared-range.patch gives that range 5 GiB.
- The bootstrap tables were sized for 6 GiB; niobe-memory-window.patch makes room for 12, with the addresses taken from the zone map \(8 GiB; the zones use about 0.2\).
- The wlan and bluetooth nodes of the device tree reserve no memory; the radios take their buffers from the kernel.
- The Cortex-A78C has no ranged TLB invalidation, and XNU then waited for one invalidation per page when a program handed memory back, and once more when it was touched again. A wait takes 2.7 us, or 10 with many programs open. niobe-fewer-tlb-waits.patch waits once per call and not at all for entries whose access flag was clear: 16 pages in 22 instead of 41 us, taken again in 16 instead of 34.
- A new write-combined surface changed the cache mode of its pages one by one, with a wait for each: 4500 for an 18 MB picture. niobe-batched-cache-modes.patch lets 64 pages share a wait.
- The hypervisor ignores writes to the SMMUs' sCR0, so the IOMMUs cannot be taken out of the processors' broadcast invalidations \(tried on both on 2026-12-26\).

### Completion criteria {#memory-completion}

- All hand-off regions are accounted for and XNU allocates only from usable ranges.

### Current limits {#memory-limits}

- Memory outside the 12 GiB window serves only the GPU, 2 GiB of it.

### Next action {#memory-next_action}

- Let XNU adopt the rest of the memory outside its window.

### Evidence {#memory-evidence}

- `source`: [A bank can serve several streams of one master, over tables that change while it runs. Both streams of the video processor share one since 2026-12-26, beside the display's and USB's; 4000 random states gave the same registers as before for the others.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckSmmu.cpp)
- `source`: [Board SMMU domains.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckSmmu.cpp)
- `source`: [Kernel map split that leaves room for GPU buffers.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-kmem-shared-range.patch)
- `source`: [One wait for TLB invalidations per call; booted and measured with 40 programs open on 2026-12-26.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-fewer-tlb-waits.patch)
- `source`: [Cache modes of a memory object's pages in batches; booted and used on 2026-12-26.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-batched-cache-modes.patch)
- `source`: [Bootstrap tables and address space for a 12 GiB window; booted and used on 2026-12-26.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-memory-window.patch)
- `source`: [axrpuck\_smmu\_fault\_clear writes a private bank's own fault status back to clear it, as Linux's arm\_smmu\_context\_fault does; nothing global. In v638.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckSmmu.cpp)

## Storage and root {#storage}

`implemented`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- UFS holds Android, which must stay the default boot; there is no EDL recovery.

### Configuration {#storage-configuration}

- No UFS node in the DTS; ufs=1 \(default off\) only reads the power, clock, controller and IOMMU state the boot firmware left; ufs=2 then reads the partition table and pieces of rawdump and testparti; ufs=3 then writes a pattern into 64 MiB in the middle of testparti and reads it back; ufs=4 answers reads of the USB disk's system partition from a packed copy in rawdump, ufs=5 also keeps Data in 64 GiB behind Android's shrunken filesystem \(package/AxrpuckUfs.cpp, drivers/QcomXnuUsbDebug/include/QcomUsbBlockLocal.h\). qcom-usb-block=1 attaches a block device served by a host over USB: the unmodified visionOS System image read-only, and a writable Data container.
- apps=1 \(default off\) lets a root program with the entitlement com.unixnu.puck.apps fetch a file the host has waiting on that link and add code hashes to the trust cache until the next start \(package/AxrpuckApps.cpp\).

### Procedure {#storage-procedure}

- Start the block server on the host, then boot; root matches the partition UUID in \[payload.adt\].

### Development findings {#storage-findings}

- Any flash write path is a brick risk without EDL: the UFS driver under test can build seven requests and reads each one back before it rings the doorbell. The one that changes stored data is refused outside 64 MiB of testparti, and everywhere without ufs=3.
- The boot firmware hands UFS over powered, clocked and idle, with the link in hibernate \(last link command 0x17\) and the chip in power-down \(0x33\). A request before the link command 0x18 is never answered; START STOP UNIT \(active\) wakes the chip.
- The UFS bus clock branch of niobe is at GCC 0x770e8, not at the SM8550's 0x770e4; the other UFS branches are where the SM8550 has them.
- APFS mounts the sealed 24N124 System volume unmodified.
- Display pictures share the bridge's USB link; at 3840x1200 they come from a buffer allocated when the display mode changes, not from the bridge's memory.
- macOS's ioreg writes control characters of other USB devices' strings into its XML; the log collector removes them before parsing.
- The USB disk works unchanged beside the smaller log backlog \(224 KiB\) of the same module: visionOS boots from it with both radios on.
- AMFI of 24A446 takes raw version-2 trust modules of the legacy type at run time once the runtime is initialized to allow them.

### Completion criteria {#storage-completion}

- XNU mounts the visionOS root and Data without touching UFS.

### Current limits {#storage-limits}

- Needs a tethered host; loading the shared cache dominates boot time.
- System and Data can come from the internal storage \(ufs=5, the default, once a packed system and Data have been put there\); after one start with the host the partition table is kept there, too, and no host is needed for the disk.

### Next action {#storage-next_action}

- Speed up the block bridge.

### Evidence {#storage-evidence}

- `source`: [How Android's filesystem was made smaller, step by step, and what happens without it. Copying Data \(ufs=6\) needs a release that scripts/storage/area.cpp writes from Android: before, ufs=6 would have overwritten live files on a puck that was not shrunk.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/SHRINK.md)
- `source`: [Starts as on an unshrunk puck \(ufs=7\) and with the driver off \(ufs=0\), 2026-12-27: Home View with the disk from the host. After ufs=7 the first 64 MiB of the area, the record and the area's end were unchanged.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckUfs.cpp)
- `source`: [The disk without a host \(2026-12-27\): its edges and a record behind Data, three starts with the disk server stopped, first pictures after 46 s; a photo unchanged after a hard reset.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckUfs.cpp)
- `source`: [ufs=5 by default, together with Wi-Fi, Bluetooth and the video unit \(2026-12-27\): two starts, a web page over Wi-Fi, a screen recording of 15 s; both files unchanged after a hard reset.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckUfs.cpp)
- `source`: [A board can also hold the only current copy of a part, writes and flushes included. ufs=6 then ufs=5 on 2026-12-27: Data copied \(16 GiB, 89 s, read back with the same checksum\), three starts from it, files written before hard resets came back byte for byte; Android and the blocks beside the area unchanged.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/include/QcomUsbBlockLocal.h)
- `source`: [A board can answer reads of part of the host's disk; what it gives back is asked of the host. ufs=4 on 2026-12-27: visionOS reached the Home View with its system from rawdump, 65183 reads \(2159 MiB, 177 us each\), none given back.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/iokit/QcomUsbBlock.cpp)
- `source`: [ufs=3 on 2026-12-27: 64 MiB written with FUA and read back without a wrong word. Android then read the same bytes; of the 104 partitions other than userdata only testparti and three that an Android restart alone also changes \(persist, metadata, logfs\) had another checksum.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckUfs.cpp)
- `source`: [The requests and their limits. On 2026-12-27 the driver read the partition table with the same checksum Android reads, and 384 MiB of rawdump and testparti. Afterwards Android started normally; both copies of all six partition tables were unchanged and the two partitions still empty.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/NiobeUfs.h)
- `source`: [A read-only look at the UFS controller's state, off by default. scripts/check-ufs-host.py compares the addresses with the device tree and gcc-niobe.c, and fails when the source writes.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckUfs.cpp)
- `source`: [The program that asks the bridge for apps \(apps=1\) is here since 2026-12-27; AxrpuckApps.cpp changed in a comment only.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/apps/installer.m)
- `source`: [A file for the host goes in pieces of up to 32 KiB. With 508 bytes each, a film of 94 MB came at 360 KB/s and took over four minutes \(2026-12-26\). tests/test\_block.c and the host's test\_uxbk.py check the sizes.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckApps.cpp)
- `source`: [The buffer for pictures sent to the host is sized anew for each request. It was kept from the first one, and a larger picture later stopped the kernel \(2026-12-26\); fetched since at several sizes.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/iokit/QcomUsbBlock.cpp)
- `source`: [The response buffer is a whole number of 1024-byte packets, for SuperSpeed. On 2026-12-27 1 MiB took 10 ms and a 4 KiB read 223 microseconds.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/include/UxbkProtocol.h)
- `source`: [Starts the USB block bridge before root matching.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-usb-block-start.patch)
- `source`: [Trust modules at run time with apps=1. On 2026-12-25 an ad-hoc signed app sent over the link was installed and ran, also after a restart.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-apps-trust.patch)
- `source`: [2026-12-25: with an outside app installed, visionOS 27 adds a network rule that has a signing identifier and no program UUID. XNU read the identifier only beside a UUID, so the rule cut every program off the local network, the glasses' USB network link too. Fixed: the app stays refused, other programs get through \(seen on the device with 111 rules loaded\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-necp-signing-identifier.patch)
- `source`: [Data made larger, 16 to 64 GiB \(2026-12-28\): resized in a copy on a Mac by macOS itself, the 932 changed blocks written from Android with area grow and read back. v587 starts from it, 5760 MiB written and read by a program without a wrong word, where 3.2 GB were free before; the partition table and the blocks beside the area unchanged.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/storage/grow.py)
- `source`: [qcom\_usb\_debug\_lanes\_back: after the DisplayPort input gave the fast lanes back, the link was reconnected once and ran at 10 Gbit/s again 8 s after the app had closed \(v624\). A boot that fell back to high speed by itself, about one in ten, stays there.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/kernel/QcomXnuUsbDebug.c)
- `source`: [The controller halts only when every event is acknowledged; the register model does so now, too, and the old stop routine fails in it as on the puck: in four of the last 40 logs before v628 the first plain reconnect of a boot was followed by off -3 at every attempt, down to USB 2.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/tests/test_superspeed.c)
- `source`: [The block bridge's descriptors and transfers are unchanged by the optional mouse and keyboard: tests/test\_block.c passes as before.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)
- `source`: [v643: the block bridge installs apps before and after connections with the mouse and keyboard.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)
- `source`: [The block bridge's device is back unchanged after the port was a game controller \(tests/test\_pad.c\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)
- `source`: [The microphone's transfers and sound lie in buffers that the block and vendor endpoints never use; test\_block and test\_superspeed pass, and files went over the cable on v677 while it was there.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)
- `source`: [The headset's ring and sound lie behind the short answers in the buffer of endpoint 5, only while the port is a controller; the block tests pass.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)
- `source`: [The headset's sound lies behind short messages of endpoints 1, 3, 4 and 5, only while the port is a controller; block tests pass.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- No panel. DisplayPort alt mode on USB-C port 0 \(MDSS0, 2 lanes\), HPD and pin assignment from the ADSP.

### Configuration {#display-configuration}

- adsp=2 ucsi=1 dp=4: the DPU scans out over DisplayPort, 1920x1080 for a monitor or 3840x1200 side by side for the glasses \(chosen from the EDID at start-up\).
- The glasses run at 72 Hz; dp-hz=60 or 90 changes that. 72 and 90 Hz go out as YCbCr 4:2:2.
- On the glasses the DPU reads the compositor's surfaces itself \(dp-direct=0 copies\); on a monitor the CPU copies them.

### Procedure {#display-procedure}

- Boot with adsp=2 ucsi=1 dp=4 and a DisplayPort sink on port 0.

### Development findings {#display-findings}

- A surface that a program fills and the GPU reads needs its lines written out of the processor's caches, and a texture without the render target usage: NativeMetal may keep a drawn one compressed elsewhere.
- Full-frame scanout needs RPMh bandwidth votes; without them the DPU underflows and CPU memory throughput collapses.
- The bootloader leaves UBWC and CDP state in DMA0 that must be cleared for a linear framebuffer.
- The compositor starts only with stand-ins for the headset's display services and the virtual RealityDevice product ID.
- RealityKit fills the second eye's slice only through vertex amplification.
- backboardd's sandbox maps no library from /usr/libexec, so the stereo library lives in the Metal driver's bundle.
- The glasses turn each picture for the head's motion since it was drawn, from the pose in its header; they correct turns only, not a change of place. For that the compositor looks every layer up from where the eyes will be when its picture is lit \(view-move=1, the default\): the same picture shown twice, at half rate, still stands still while the head moves sideways.
- That needs the distance of every pixel. Without it a window 2 m away, taken for 1.2 m, moved 1.7 times too far. The depth unit has no linear mode, so a shared depth texture reaches no other process: xr/AxrpuckDepth.h copies it, a quarter as wide and high, into the texture's own surface.
- A picture is drawn with the pose first asked for at its time. The render loop asks again after encoding, but nothing is drawn with that answer; stamping it puts the picture 14 ms off.
- The USB grab reads the buffer on screen for 27 ms: only its top 350 rows or so belong to the picture stamped in the first row. Measure there.
- For a display that is not a headset's own, wakeboardd composites on its own 60 Hz timer whatever the panel does. xr/AxrpuckXr.c replaces that timer with frames counted from the panel's refreshes \(kern.axrpuck\_refresh\), so at 90 Hz it composites up to 90 times a second.
- wakeboardd's deadline \(wb-early\) is 7.5 ms before the refresh at 72 Hz and 5 ms at higher rates, and the flush is taken until 1.7 ms before it \(dp-cut\); with 0.5 ms or less the picture misses the refresh and the rate locks at 45.
- backboardd chooses between the full and half rate itself \(RealitySimulation's automatic frame rate\): it goes back to the full rate only when a picture's expected time fits in one refresh and its drawing thread is idle for more than one refresh in two. In the Home View that thread needs about 10 ms of 11.1; streaming the system's log to the host costs enough to hold it at half rate \(measured 2026-12-24, xr/AxrpuckXr.c reports both numbers\).
- RealityKit simulates and draws one after the other on one thread, which does not fit into a refresh here. RealitySimulation's MultithreadedRenderingEnabled gives drawing its own thread, but visionOS 27.2.1 leaves it off and incomplete: the library joins that thread to the render loop's workgroup, and NativeMetal lets it commit past a place the simulation has reserved in the GPU queue \(NATIVE\_METAL\_RESERVATIONS\_PER\_THREAD\). Without the first backboardd is killed, without the second it freezes for 10 s at a time. re-mt=0 turns it off.
- At 72 Hz with the Home View over a window, 5 ms before the refresh gave 66 to 67 pictures a second and 7 ms or more gives 72, with the same 83 ms from pose to light \(measured 2026-12-25 with the log stream off; dp rate in the kernel log\).
- dp rate counts the compositor's pictures. How often the Home View itself is drawn is in the plug-in's line 'pace of 6 minutes'.
- 72 Hz is the built-in rate for the glasses: every image used it, and the kernel command line has no room left for it.

### Completion criteria {#display-completion}

- The visionOS Home View is visible on a DisplayPort sink.

### Current limits {#display-limits}

- With an environment open the GPU sets the rate: at 72 Hz Settings alone runs at the full rate, Settings and Joshua Tree take about 20 ms a picture \(half rate, GPU 63 % busy at 576 MHz\), and with the Home View on top about 40 ms \(GPU 84 %\).
- At 90 Hz wakeboardd composites 75 to 90 times a second, but backboardd draws at 90 only in light scenes with the log stream off \(logs=0\), and otherwise at 45; the glasses' reprojection covers turns between its pictures.
- What is plugged in at start-up decides the mode; changing it needs a restart.
- On the first start at 72 Hz the glasses restart twice.

### Next action {#display-next_action}

- Make backboardd's pictures cheaper, so that it keeps the full rate at 90 Hz.

### Evidence {#display-evidence}

- `source`: [The late probe also starts the storage driver \(axrpuck\_ufs\_start\), which does nothing without ufs=1 or 2. The display is unchanged; visionOS drew its first pictures with it on 2026-12-27.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDisplayProbe.cpp)
- `source`: [The pose header takes the field of view of each eye from the calibration \(axrpuck\_dp\_fov\); check-dpmode-host.py compares the packed header for the built-in one. xr/AxrpuckRoom.h takes the colour camera from the shared page; its place was fitted again on 2026-12-27 to 1580 points seen by all three cameras, 1.6 and 0.9 pixels of 2016 left.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDp.cpp)
- `source`: [The program that writes the poses the compositor library reads is here since 2026-12-27; xr/ changed in comments only.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/headfeed.c)
- `source`: [DisplayPort bring-up, bandwidth votes and DPU scanout.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDp.cpp)
- `source`: [Composite that follows the head's place. Measured 2026-12-25 with a made-up head swinging 5 cm either way at 1.5 Hz: Settings, 2 m away, goes 41.3 px either way, as when it is drawn there \(41.4\), and is right 52 ms after its pose, when it is lit. The GPU needs about 2 ms for it. Geometry checked by test\_layer\_move, test\_places and test\_light in xr/tests.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckMove.h)
- `source`: [The hand menu on an open palm and its back, through visionOS's own input handler, placed as Apple's input session does; a pinch presses it wherever the fingers are. The gesture came up with a real hand on 2026-12-25; the placement and the press were worn and confirmed on 2026-12-26.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckHandMenu.h)
- `source`: [One eye as a picture of its own for visionOS's recorders. On 2026-12-26 screenshots showed the whole view, transparent where nothing is drawn, and a screen recording of 15.7 s had 464 pictures, evenly apart, with sound. Judged by their contents, those recordings were a few old pictures over and over: replayd and videocodecd copied them with the metal2vulkan driver; with NativeMetal for both, a pointer driven in circles of 2 s takes 2.00 s in the film. A ring of four pictures \(56 ms\) let 2 of 250 be drawn over before royad read them; with eight, four films had no step back.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckCapture.h)
- `source`: [The room behind those pictures: where the glasses' colour camera sees what a pixel of the right eye shows, from the factory's calibration and the head's turn since. test\_room in xr/tests checks it against the calibration's own numbers, to the picture's corners. What visionOS drew is drawn again as seen from the camera's place, 36 mm ahead of the eyes, so that both fit at every distance: from the right eye a hand at 0.36 m was 150 pixels off. test\_room\_near checks that to 0.36 m.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckRoom.h)
- `source`: [Composes the layers for where the eyes will be, by their depth, and once more from the camera's place for recorded pictures \(vp\_move\_again\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckMove.h)
- `source`: [seat\_fragment follows each pixel's line of sight for the camera's place. The display's three tries, used for it until 2026-12-26, lost most of a hand's joints in the user's screenshot and left scraps of the window beside them. On a Mac What something near hides from the right eye is taken from the left one's picture; before, the clock beside a hand left a black patch. The depth is used there even when the head's place came late: without it, in half of a film's pictures the joints were 100 pixels beside the hand. Such pictures have square pixels, unlike the display \(7 % wider than high\). Joints put at 26 known places \(HANDS\_BOARD in glassesd\) were found in a screenshot within a pixel of where the camera sees that place. The colour camera's place is measured, not the factory's: 838 places of a room and 118 on two hands, seen by both tracking cameras and by it, were 13 and 11 pixels off, near and far; turned by 0.62, -0.39 and -0.04 degrees and moved by 2 mm it is 1.5 \(one pair of glasses, one wearing\). xr/tests/SeatPicture.m compares a made-up scene \(joints of 1 cm at 0.3 to 0.42 m before a window at 1.2 m\): most of the joints' pixels are lost with the three tries, fewer than 1 in 200 now. It needs a finer depth and a map of the nearest things, which backboardd writes while somebody records \(xr/AxrpuckDepth.h\): without the map the composite took 19 ms on the puck, up to 51.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckMove.metal)
- `source`: [Draws it, and holds the recorders until the camera has its exposure. On 2026-12-26 screenshots showed the menu in front of the room 0.7 s after they were asked for, and three recordings of 15 to 23 s in a row had the room live and sound to their end.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckRoomDraw.h)
- `source`: [visionOS's recorder puts in black pictures when none came within a second; here it waits for 4.2 s, which the camera's first start needs. The kernel makes the program from the system's own and a delta of 456 bytes.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/build-axrpuck-royad.py)
- `source`: [The wearer's hands as models before what is farther away, from the joints of the program that feeds the poses; view-hands=0 leaves them out. Apple's own \(CoreComposite, for the dark\) are drawn in a pass that this library replaces. On 2026-12-27, with a made-up hand in v557, it covered the system keyboard and a window; about 0.2 ms more for each picture \(2.5 ms before\). Since then drawn as capsule hands over a black shape of the hand, which is clear on the glasses; that has run on the Mac only. xr/tests/HandsPicture.m checks shape and order of depth on a Mac.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckHands.h)
- `source`: [The hand is read from memory, not as shader constants: as constants, squares of 8 x 8 pixels took a wrong value now and then \(v558: 14 to 21 small red specks a picture; v559: none in 20 pictures of the same scene\). Why the constants went wrong is not known.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckMove.metal)
- `source`: [The joints the hand menu hangs on, from the program that feeds the poses.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckKnuckles.h)
- `source`: [Reads where visionOS puts an app's space, for the service that gives apps their hands; joints were in place with the head more than a metre away and turned by 40 degrees, and on real hands on 2026-12-26.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckOrigin.h)
- `source`: [The memory those places are shared in.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckOrigins.h)
- `source`: [Compositor frames counted from the panel's refreshes; checked on the host by test\_frames in xr/tests, and worn on 2026-12-24 at 90 Hz: 90 composites a second in the Home View.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckFrames.h)
- `source`: [The gaze's and the pointer's rings in half transparent white. Seen on the puck on 2026-12-28 \(v578\): both light, the window shows through; they were black before, for want of a light source.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckCursor.h)
- `source`: [Black for want of use, visionOS is told a sixth of the refreshes, 12 a second.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDp.cpp)
- `source`: [Says every ten seconds how many pictures of a layer had no known head pose, if there were any.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckXr.c)
- `source`: [Screenshots and recordings have the drawn hands too, and what is black in them lets the room's picture through. Seen on 2026-12-28 with a made-up hand in a screenshot, in the same shape as on the display; xr/tests/HandsPicture.m checks it on the Mac.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckMove.h)
- `source`: [wb-sweep=1 tries 5 to 13 ms. On 2026-12-28 a film in full screen with an environment around it reached 57 of 72 pictures a second at 8 to 12 ms alike, the same film in its window up to 72: the compositor waits for the long passes of backboardd, which drew about 21 pictures a second.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDp.cpp)
- `source`: [v597, film in full screen: 48 to 89 of 720 refreshes had no place of the head, because the poses came over 0.1 s late. v598, poses from a thread with a time constraint: 0 of 720 with film and environment, also while seven apps started. Their windows were up to 2 s old then, and 78 of 720 pictures were older than the one second of kept places; two seconds are kept since. The wearer has not judged it yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckPlaces.h)
- `source`: [A pinch from a distance carries as far as with Apple's own code for real hands \(24N124: distance, speed, 1.25 to the side and in depth\), which simulated hands go past: until now a metre was a metre. The wearer found resizing windows much better on 2026-12-28 \(v608\), moving them not: a moved window lies on the line from the head or shoulder through the hand and is amplified already. Since then its pinch is left alone and smoothed instead: 12 ms late at 20 cm a second, a tremble of 1.2 mm becomes 0.4 \(test\_reach in xr/tests, on a Mac\). Not yet worn.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckReach.h)
- `source`: [Drag and drop with a pinch: druid asks backboardd for the touch, and the simulated hands' source \(24N124, AttentionEventProvider\) may only hand one over when its byte 0x11 is set, which nothing found in visionOS does. On 2026-12-28 without it: could not detach touches; with it an icon of the Home View followed the hand and was dropped in a new place.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckHandOver.h)
- `source`: [Window moves are left to visionOS's own scaling and only smoothed: seen through the two begin methods of RSPlacementServer, which are sent as messages. The method both share is called directly, so replacing it did nothing. On 2026-12-28 the made-up hand moved a window out and back, and the library said so.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckReach.h)
- `source`: [The head's newest pose is one of four, so a reader never finds it half written. Before, a read gave up after eight tries, about once a minute, and visionOS drew one picture for a head that looks straight ahead: 5 to 7 lost poses in each log up to v611, a stray Home View in 1 of 30 films of a head that looks down. On 2026-12-29 none in two boots and 44 films \(v613, v615\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGlassesUsb.cpp)
- `source`: [The gaze's marks are always in the middle of the display. Where there is nothing to point at visionOS shows a disc: it is not drawn any more \(v617, 2026-12-29: a black picture and an environment without it\). The ring is a faint grey.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckCursor.h)
- `source`: [DisplayPort input, first half \(v618 to v620, switched on by the test argument dpin-test only\): a Mac on the data port trains two lanes at 5.4 Gbit/s and lists the puck as a display, twice in a row; off again, it is gone. The attention message must name port 1, not port 1 with bit 7 as the acknowledgements do. The debug link survives at USB 2.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpIn.cpp)
- `source`: [The camera block's domain, PLLs, clocks and CCI0 came up at the first try \(v620\), and the LT7911UXC reported 1920x1080 of 2200x1125 at 178200 kHz, 72.00 Hz, YCbCr 4:2:2 with 8 bits.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/NiobeCamera.h)
- `source`: [v622 on 2026-12-29: the bridge's four lanes into CSIPHY0 and CSID lite 9, 1920x1080 at 72 Hz, 1607 pictures in a row into a private ring without a fault of the SMMU. The write engine takes addresses in bytes; v621 shifted them by 8 as boards with expanded memory do, and the SMMU stopped every write at 0x100000.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/NiobeCameraReceiver.h)
- `source`: [kern.axrpuck\_dpin: an app with the entitlement com.unixnu.puck.dpin maps the ring for reading, and the input is on for as long as it asks: opening the app made the puck a display of the Mac \(v621, v622\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpInView.h)
- `source`: [v626: six openings with 1 to 15 s between them all brought pictures. Before the enforced pause of 10 s, two openings in a row in v624 had lanes and no picture; the cause is not known. The repeat without a picture was not needed yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpIn.cpp)
- `source`: [A fault in the picture ring's IOMMU bank is cleared before each start and every 100 ms: with HUPCF off the bank refuses all later writes, which left four old pictures in turn on v637 after a cable was pulled. v639: a pulled Switch 2 left the same fault, it was cleared, and the Mac's receiver started after it.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpInCamera.cpp)
- `source`: [The DSP's choice of lanes is acknowledged at once on its own thread: with a Switch 2 9 and 13 ms gave a picture, 120 to 230 ms did not \(six tries\). v638 works with a Mac; not tried with the console yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpIn.cpp)
- `source`: [No question to the bridge for 5 s after the hot plug unless its interrupt pin moves: a question holds its processor for 0.2 s while a Switch 2 trains the link, and of five tries with a finished handshake \(v637, v638\) the three with a question gave no picture, the two without did. The late acknowledgement named above was not the cause. A pulled cable makes the port a computer's display again. v639, 2026-12-29: a Switch 2 on the first try, and a Steam Deck at once \(user\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpIn.cpp)
- `source`: [Writing kern.axrpuck\_dpin sends a report of a mouse or keyboard to the machine whose screen is shown, over the same port's USB 2 lines; offered with the reconnect that switches the input on. Host checks pass; built for v640, not run yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpIn.cpp)
- `source`: [v643: pointer, both buttons, dragging, wheel and keys from Display Input arrive in a window on the Mac. A receiver that runs without a picture \(seen once on v642; asking the bridge again 12 times did not help\) is now started again as well; that restart has not been needed since.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpIn.cpp)
- `source`: [v643: the receiver started without a picture, asking the bridge again did not help, and starting the receiver again brought 72 pictures a second.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpInCamera.cpp)
- `source`: [visionOS's recorder is told of a picture only while it owes at most one, by the kernel's count of its GPU jobs. Before, films under load ran ahead of their sound by up to 1.5 s in 26 s \(20 s in 103 on v643\); on v655 five films in a row are within 0.06 s, with 36 pictures a second in a plain scene and 33 beside a video page. The simulation in VisionOSXRTests has the same behaviour.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckPace.h)
- `source`: [depth\_tiles reads the small depth picture instead of 1156 places of the large one: 0.03 instead of 2.7 ms per picture while recording, and the picture of the seat test is the same to the pixel.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckMove.metal)
- `source`: [The recorder's view is drawn for every second of the display's pictures only. With an environment and one window, while recording: GPU 77 instead of 96 percent busy, windows 36 instead of 25 times a second new, films with 36 pictures a second \(v655 against v643\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckCapture.h)
- `source`: [Display Input asks from a clock of its own, not only from the display's ticks: at three drops of 2026-12-30 the interface had stood still for 3.4 to 7.9 s, longer than the 3 s after which the driver switches off. On v655 with a Mac: a made-up standstill of 6 s keeps the picture; closing with the X switches off after 25 s, opening again before that keeps it; ending the app switches off.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/main.swift)
- `source`: [Reports of type 3 make the port a controller while a console shows its picture, until three seconds after the last.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpIn.cpp)
- `source`: [A press of the hand menu takes its course, 6 pictures of gaze and 8 of pinch, and only counts for an open palm at rest in view \(xr/tests\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckHandMenu.h)
- `source`: [A gaze resting on the hand menu waits just above it until a press, and with the palm open visionOS is told of the fingers half a metre lower. Before, the button turned away from whoever looked at it, and Home took the fingertips beside it for a touch and cancelled the pinch. With a simulated hand and the buttons in the line of sight: none of 8 presses of Control Center on v665, all 7 of it and all 6 of Home on v671.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckHandMenu.h)
- `source`: [Real fingers open before a press of the hand menu is over \(133 to 166 ms against 194\), and their tips go some centimetres then; until its end visionOS now sees them where they touched. In the picture that brings up Home the fingers are told lower already: one picture beside it was a touch that visionOS held on to \(no press of Home counted in one boot of v674\). The gaze's ring is not drawn while it waits beside the menu. Made-up hand on v675: 6 of 6 presses of Home, 5 of 5 of Control Center.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckHandMenu.h)
- `source`: [With the back of the hand up the fingertips are told lower too. A wearer's index fingertip was 1 to 4 cm beside and 1 to 5 cm behind Control Center's button before every press \(recorded joints, v675\), a finger pushed through it for visionOS. Made-up hand with its fingertips there, same presses: Control Center 0 of 6 on the code before \(v676-before\), 6 of 6 with this \(v676-test\). A pinch counts for the button only with the head pointed at it, and is dropped when it points at the hand, as a wearer describes Vision Pro. The menu goes when the hand leaves the place where it came to rest by 12 cm. Not yet tried by the wearer.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckHandMenu.h)
- `source`: [Writes of type 4 to kern.axrpuck\_dpin are sound for the USB microphone at the other end; the view says whether it is there and whether it is recorded.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpIn.cpp)
- `source`: [What a console plays on the emulated headset goes into the ring of the display's sound, so the app plays it the same way.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpInSound.cpp)
- `source`: [dpin-console=1 gives a computer the controller, for tests without a console; off by default.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpIn.cpp)
- `source`: [Replugging the glasses: with dp-replug=20 they were connected anew 21 times by software on 2027-01-01 \(v693\). 22 of 24 starts gave a picture, 10 of 10 with the USB3 PHY started again gave picture and USB. The AUX channel hangs at the first write after the training pattern in most starts; it is reset after 20 ms. In 2 of 24 starts the glasses left DisplayPort mode 1.3 s after the plug although the link had trained; why is not known, the port is then connected anew.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDp.cpp)
- `source`: [The frame counter shared with the compositor goes on over a display that left \(v685\); checked on the host.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/check-frames-host.py)
- `source`: [The glasses sleep after 15 minutes without use \(dp-sleep\). Asleep they leave USB and DisplayPort. Tested on v697, 2027-01-01: put on they came back by themselves in about 10 s \(user\), for the first use of the puck after a new connection of the port in 7.5 s.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDp.cpp)

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- Azoteq IQS9150 trackpad on I2C \(address 0x56\) and three buttons read through the PMICs: home/power, volume up, volume down.
- The glasses' motion sensor, two tracking cameras, colour camera and buttons, over their USB connection.

### Configuration {#input-configuration}

- touch \(default 3\) publishes a pointer with scrolling; buttons \(default 2\) maps home to a Digital Crown press and the volume pair to Crown turns.
- kern.axrpuck\_camera hands the tracking pictures and motion samples to a tracker in userspace; kern.axrpuck\_place takes the head's place back.
- kern.axrpuck\_color hands out the colour camera's compressed pictures, to root only; the camera is on for as long as somebody reads them. kern.axrpuck\_room takes them decoded, for wakeboardd alone, and forgets them afterwards.

### Procedure {#input-procedure}

- Move the pointer and open an app from the Home View; press home to return.

### Development findings {#input-findings}

- Every picture of the colour camera stands alone and ends in 128 bytes with the time and length of its exposure; the first three after it was switched on have nothing else. At its first start it needs 37 pictures to open up to a dark room.
- visionOS takes the board for a virtual device and drops pointer events until its trackpad support flag is set.
- The Crown service needs an inner physical HID collection, or no event leaves the kernel.
- Scrolling has no momentum unless the pointer's HID service gives the pad's size \(SurfaceDimensions\).
- The head's place has to be carried on with the accelerometer and foretold for when the picture is on the panel. Without the accelerometer's history every result overshot when the head slowed down; with it 0.7 cm of error are left at 60 ms, in a replay of recorded turns.

### Completion criteria {#input-completion}

- The pointer, scrolling, home and Crown turns work in visionOS.

### Current limits {#input-limits}

- No eye tracking.
- The pointer can stay hidden after it was idle, until a restart.

### Next action {#input-next_action}

- Find why the pointer stays hidden.

### Evidence {#input-evidence}

- `source`: [The calibration all parts share. glassesd reads it from the glasses at start and gives it to the kernel \(kern.axrpuck\_calibration, root only, range-checked\); until then, and when it cannot be read, the built-in values of one pair hold. Host tests of the head place and pose pass with it. Booted on 2026-12-27: 892201 bytes were there 0.5 to 4.6 s after the session opened, and head and hand tracker took them; with a file the glasses refuse, both ran on the built-in values.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckCalibration.h)
- `source`: [The program that reads the glasses buttons and feeds the head tracker is here since 2026-12-27; the drivers changed in comments only.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/glassesd.mm)
- `source`: [HID pointer service.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckTouchHid.cpp)
- `source`: [Pointer moves and keys from the Mac over the USB console, for tests; the keyboard is published with the first key.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckTouch.cpp)
- `source`: [Button polling and Crown mapping.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckButtons.cpp)
- `source`: [The glasses' motion sensor over USB; kern.axrpuck\_head and kern.axrpuck\_refresh give userspace the head's pose, place and speed and the panel's refresh.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGlassesUsb.cpp)
- `source`: [Puts the cameras' pictures together from USB payloads: the tracking cameras' raw ones and the colour camera's compressed ones, with their times. Checked on the host by package/tests/camera\_host.c; on 2026-12-26 the colour camera gave 30 HEVC pictures a second of 2016 x 1512, none broken.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckCameraFrames.h)
- `source`: [Head position between the tracker's results; worn with 6DoF on 2026-12-23, without visible overshoot.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckHeadPlace.h)
- `source`: [Not input: the host test of area video, kept with the other tests.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/tests/video_host.c)
- `source`: [Not input: the host test of the translation bank of area video.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/tests/smmu_host.cpp)
- `source`: [Not input: the host test of area wireless, kept with the other tests.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/tests/wireless_host.c)
- `source`: [While the camera tracker holds the upright, the accelerometer no longer tilts the head; the tracker's own lean is corrected by at most 1.5 degrees a second. Checked on the host by headtrack\_host.c and headplace\_host.c and by a replay of recorded turns; not yet judged by a wearer.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckHeadTrack.h)
- `source`: [The keyboard for keys from the Mac is unplugged ten seconds after the last key: while it is attached visionOS shows a bar without keys. Plugged and unplugged three times in one run, and the full keyboard came up afterwards](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckTouch.cpp)
- `source`: [The palm menu: a second press within half a second of the first is not counted, since it closed what had just opened, and a pinch right after the menu came is an ordinary pinch. Tested on 2026-12-29 \(v614\) with a made-up hand whose fingers bounce: four presses, four second ones ignored.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/xr/AxrpuckHandMenu.h)
- `source`: [The date comes from the power chip's running counter \(pmk8550 rtc, read only: four bytes with one command, twice, and only when both agree\) and an offset kept on the Data volume. Without a network the puck was days behind, and new pictures sorted under old dates; on v651 without a network a film got the real time.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckButtons.cpp)
- `source`: [kern.axrpuck\_recorder: how many GPU jobs visionOS's recorder has handed in, for the compositor's pacing \(xr/AxrpuckPace.h\); read 72 times a second on v655.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGlassesUsb.cpp)
- `source`: [The glasses' microphones \(interface 11, 16 kHz, four channels\): two microphones on each side, as they are. In a quiet room channels 1 and 2 correlated by 0.80, 3 and 4 by 0.89, the pairs by 0 to 0.3 \(2026-12-31\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGlassesUsb.cpp)
- `source`: [The microphones' USB periods are 4 ms long: 663344 frames in 40 s on v680, none late, none odd.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGlassesUsb.cpp)
- `source`: [Glasses on a desk count as used only after 60 ms of turning, no longer after one sample: on v695 the rest ended three times with nobody using it, most likely from knocks at the desk.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGlassesUsb.cpp)

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- Adreno 831 \(gen8\_4\_0, chip ID 0x44050100\) with the device's own gen80000 SQE, GMU, AQE and zap firmware.

### Configuration {#gpu-configuration}

- Adreno830 kernel driver from UniXNU-niobe-common with this board's glue; AdrenoMetal and Turnip in userspace, loaded from the GPU add-on.

### Procedure {#gpu-procedure}

- Build with scripts/build-axrpuck-gpu.py and scripts/build-axrpuck-gpu-userspace.py, then boot with the GPU add-on.

### Development findings {#gpu-findings}

- Pages returned to the default cacheable attribute left stale command words in memory; write-combine is re-asserted before each submission.
- visionOS's sandbox refuses the driver's user client to apps unless the grant also covers mapping its memory.
- RealityKit builds materials with argument buffers only if the Metal device answers supportsArgumentBuffers.
- The White Sands environment draws completely since 2026-12-22. It needed a 1 GiB GPU window for RealityEnvironment, VK\_KHR\_fragment\_shader\_barycentric in Turnip, and constant samplers merged by branches in the shader translator.
- Mesa's ir3 let a mad read its last source too early when that is half of a full register, and looked at one word only of a 128-wide wave's vote. scripts/data/mesa corrects both; measured on the device before and after.
- NativeMetal, ported to this GPU outside this repository, has drawn the boot logo, the Home View and environments since 2026-12-23. Apps still use AdrenoMetal and Turnip.
- The GPU's system cache slices \(llcc=3\) do not shorten any pass: switched every 80 s, the Home View's took 7.59 and 7.63 ms, an environment's 5.29 and 5.28 ms.
- The board's other kernel objects \(trackpad, sensors, AxrpuckApps.cpp and more\) are compiled and linked by build-axrpuck-gpu.py too.

### Completion criteria {#gpu-completion}

- RealityKit renders the Home View and apps through Metal.

### Current limits {#gpu-limits}

- Occasional command-processor hangs are recovered, not eliminated.
- AdrenoMetal is deprecated upstream, and the NativeMetal port is not published.
- The GPU runs at a fixed level of 607 MHz or less, because its driver has no temperature readings.

### Next action {#gpu-next_action}

- Move the apps to NativeMetal and try it on the glasses.

### Evidence {#gpu-evidence}

- `source`: [The board archive this script builds also holds the storage driver \(package/AxrpuckUfs.cpp\), off by default. Nothing of the GPU changed \(2026-12-27\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/build-axrpuck-gpu.py)
- `source`: [Board glue of the Adreno830 driver; says every 30 s why the GPU did not start \(axrpuck\_gpu\_say\), since the driver's own lines come before the USB log. 64 clients in a 32 GiB address space ran on the puck \(v534, 2026-12-26\): 41 at once, no fault. With 1 GiB the pool was full there \(973 MiB\), and every further buffer was made of the kernel's memory and unmapped again: up to 1.3 processors of kernel time in backboardd. With the pool of 2080 MiB \(v545, 1728 used\) it is 0.4, and a screenshot takes 13 instead of 17 s.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGpuBoard.cpp)
- `source`: [The mad timing rule, with the measurement it comes from.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/data/mesa/ir3-mad-mixed-size-delay.patch)
- `source`: [Not GPU: called by build-axrpuck-gpu.py, which fills the kernel archive, for area video.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/axrpuck_video.py)
- `source`: [Not GPU: called by build-axrpuck-gpu.py, which fills the kernel archive, for area wireless.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/axrpuck_wireless.py)
- `source`: [The compositor has its own GPU ring and interrupts other jobs \(gpu-preempt, on by default\): a film in full screen with an environment draws 72 of 72 pictures a second instead of 57 \(v595, 2026-12-28\), and reaches the GPU after 0.2 to 0.7 ms instead of 3.5 to 4.2. Needs a NativeMetal that forbids the switch inside tiled passes; without that the GPU hung within a minute. Two new lines every 10 s: gpu switch, gpu wait.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGpuBoard.cpp)
- `source`: [v601: the driver reads gpuss-0..7 \(tsens1 sensors 5..12\) and its governor runs the GPU at 576 to 753 MHz instead of a fixed 576. Film in full screen with an environment: 35 instead of 29 new window pictures a second, 17 instead of 38 ms old; six windows with an environment: 20 instead of 16. GPU at 65 C, no hang.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGpuBoard.cpp)
- `source`: [The DisplayPort input's two files are built into the board archive with the rest of the port's drivers; warnings are errors \(v618 to v623\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/build-axrpuck-gpu.py)
- `source`: [native\_adreno\_recorder\_jobs counts the recorder's submissions \(test\_userclient\). Its jobs on the interrupting ring were tried on v653: right times as well, but 2740 instead of 2080 switches in 10 s and the GPU 90 instead of 77 percent busy.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/Adreno830.patch)
- `source`: [Renames the sections of libAdreno830.a; 72 pictures a second, Wi-Fi, Bluetooth and the codec test ran from there on v682](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/axrpuck_segments.py)
- `source`: [At a long rest the GPU runs at 318 instead of 576 MHz \(v693, 2027-01-01\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckGpuBoard.cpp)
- `source`: [With pagani-screenoff=2 the GPU is switched off between the pictures of a long rest: 738 cycles of 9 ms in one boot of v694 on 2027-01-01, no fault, 72 pictures a second again after the first movement. Not the default: whether it saves power is not measured.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/Adreno830.patch)
- `source`: [v701, 2027-01-01: every program draws with NativeMetal; OpenVRLink with a full GPU kept the display at 72 pictures a second, with the old driver 54; Settings, Files, Freeform, Calendar, Safari, the keyboard, an environment with Dusklight seen](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/host/tools/puck_nativemetal/visionos.txt)

## Network {#network}

`implemented`

### Hardware and dependencies {#network-inputs}

- USB host on port 0 \(DWC3 at 0xa600000\); Wi-Fi and Bluetooth on the puck.

### Configuration {#network-configuration}

- usbh=1 runs Apple's xHCI driver on port 0 with its own SMMU domain; USB Ethernet uses Apple's CDC NCM and ECM drivers.

### Procedure {#network-procedure}

- Boot with usbh=1 and a USB Ethernet adapter on port 0; check en0 for a DHCP address.

### Development findings {#network-findings}

- Only event ring 0 has an interrupt line, so rings 1 and 2 are polled.
- With two DisplayPort lanes the PHY runs in combined mode, so the glasses have SuperSpeed next to the picture \(dp-usb3=0: DisplayPort only\). They attach before the host controller runs, so their connector is reset once it does.
- The glasses restart themselves about a minute after a start at 72 Hz, and sometimes their USB link does not train again until the connector is reset.

### Completion criteria {#network-completion}

- visionOS is online over USB Ethernet.

### Current limits {#network-limits}

- Ethernet was only tested at high speed.
- Wi-Fi and Bluetooth: see area wireless.

### Next action {#network-next_action}

- Bring SuperSpeed back when the glasses restart.

### Evidence {#network-evidence}

- `source`: [USB host bring-up on port 0, and attaching the glasses again when they went and do not come back.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckUsbHost.cpp)
- `source`: [Time without glasses no longer counts as a failed USB start, so a replug does not cost a controller reset \(v685\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckUsbHost.cpp)
- `source`: [After some plugs the SuperSpeed link never finishes its training. In 29 software replugs on v699 \(2027-01-01\) every picture that came after the USB3 PHY was started again had USB, 12 of 12; with the PHY left running 12 of 16. Warm resets of the port did not help, four of four. The connector is now reset after about 5 instead of 10 s, four times at most; sent to sleep and woken four times on v700 without needing it.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckUsbHost.cpp)

## wireless {#wireless}

`planned`

### Hardware and dependencies {#wireless-inputs}

- WCN7850 hw2.0 on PCIe root complex 0 \(Wi-Fi\) and QUP 3 serial engine 2 \(Bluetooth\), with six rails shared with the rest of the board.
- The puck's own firmware and board files, copied from Android by the user.

### Configuration {#wireless-configuration}

- Off by default. wifi=1..6 and bt=1..5 each go one step further, with adsp=2; wcn-allow=1 permits the rail votes, 2 the PCIe resource manager's.
- AXRPUCK\_ATH12K and AXRPUCK\_QCABT name the checkouts of Ath12kWifi and QcaBluetooth to link; AXRPUCK\_IONETWORKING names Apple's IONetworkingFamily, needed with the first.

### Procedure {#wireless-procedure}

- Run scripts/check-wireless-host.py and scripts/axrpuck\_wireless.py, then the boots of WIFI\_BLUETOOTH.md section 7 in their order.

### Development findings {#wireless-findings}

- PCIe 0's clocks, core power domain and supplies belong to a hardware resource manager here, not to software as on SM8550.
- Its MSIs are message SPIs 768 to 799 of the interrupt controller; SM8550's interrupt number does not carry over.
- Upstream's bluetoothd adapter is made for iPadOS 24A446's userspace.
- visionOS's wifid starts only with a device tree node wlan and speaks iPadOS 27's Apple80211 layouts.
- Settings offers Bluetooth only with a device tree node bluetooth, and bluetoothd wants local-mac-address in it.
- Aborting the UART engine leaves its DMA with the old buffer; without a reset the controller's first answer after a restart is lost.
- wifid aborts after a join unless MobileGestalt knows the Wi-Fi address \(/chosen mac-address-wifi0\), and waits for ever on a scan of held results that gets no end event.
- On 2026-12-25 the puck joined a WPA2 network from Settings and loaded pages in Safari, and headphones paired and played sound.
- wifid asks for the bounds of the signal \(request 106\). Left unanswered, its threshold is +7 dBm and it joins nothing by itself; with -90, -40 and -75 dBm it joined the known network after a boot \(2026-12-25\).

### Completion criteria {#wireless-completion}

- visionOS joins a Wi-Fi network and pairs a Bluetooth device.

### Current limits {#wireless-limits}

- An iPhone does not pair, in either direction.
- The driver polls instead of taking interrupts.

### Next action {#wireless-next_action}

- Find why an iPhone does not pair.

### Evidence {#wireless-evidence}

- `source`: [axrpuck\_dma\_create can take over the entry the boot firmware left for a stream whose master the caller has stopped; the storage driver uses it. Both radios call it as before; not run with them since \(2026-12-27\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckWcnPower.cpp)
- `source`: [Wiring with sources, steps, review list and plan of the first boots.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/WIFI_BLUETOOTH.md)
- `source`: [Host tests of the computations: DMA tables, allocator, resource-manager registers, UART rates, file names.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/tests/wireless_host.c)

## video {#video}

`implemented`

### Hardware and dependencies {#video-inputs}

- The video processor at 0x0aa00000 \(Qualcomm iris3, four pipes\), its clock controller at 0x0aaf0000, streams 0x1980 and 0x1987, SPI 174.
- vpu33\_4v.mbn of the user's own puck.

### Configuration {#video-configuration}

- Off by default. vpu=N: the last digit is the step, the digits before it what is allowed \(1 rails, 2 clocks, 4 firmware\); with adsp=2.
- AXRPUCK\_IRIS names the checkout of QcomIris \(GPL-2.0-only parts\) to link, AXRPUCK\_IRIS\_ENCODER=1 adds its encoder.

### Procedure {#video-procedure}

- Run scripts/check-video-host.py and scripts/axrpuck\_video.py, then the boots of VIDEO\_CODEC.md section 7 in their order.

### Development findings {#video-findings}

- The block is SM8550's generation; its sleep clock register moved to 0x8150, and SM8550's offset is not a listed register here.
- visionOS's VideoToolbox uses the paravirtualized codecs whenever the kernel offers AppleVideoToolboxParavirtualizationDriver; it checks nothing else.
- An encoded picture of the room is 200 KB and more: the queue to VideoToolbox has to hold several, and a piece it refuses must be sent again, or the recorder gives up.

### Completion criteria {#video-completion}

- Safari plays a video and a screen recording is written with the video processor.

### Current limits {#video-limits}

- No protected content, no 10-bit encoding.
- The encoder takes 420v and 420f only, and the CPU copies each picture.
- Needs changes to QcomIris that are not upstream yet; a kernel linked with it contains GPL-2.0 code.

### Next action {#video-next_action}

- Offer the QcomIris changes upstream; find out why the end of a session waits a second.

### Evidence {#video-evidence}

- `source`: [Hardware with sources, review list, path through visionOS and plan of the first boots.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/VIDEO_CODEC.md)
- `source`: [Host tests of the clock and power sequences against a register model.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/tests/video_host.c)
- `source`: [Votes for both rails are never below nominal \(256\). All seven steps of VIDEO\_CODEC.md passed on 2026-12-26.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckVideo.cpp)
- `source`: [On 2026-12-26 five test films \(H.264, HEVC, HEVC with 10 bits, VP9, AV1\) decoded to the same bytes as in software, and H.264 and HEVC encoded 90 of 90 pictures \(47.7 and 51.5 dB at least\). The fault register's table format bits are no fault.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckVideoIris.cpp)
- `source`: [Takes a QcomIris checkout with changes on top of the pinned revision, and says how many.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/axrpuck_video.py)
- `source`: [An encoder's refusal of a picture \(-12902\) made visionOS's recorder delete its film and begin anew. Two programs sending at once shared a record of vt\_paravirt\_log and read each other's surfaces; they come from the call now. About every second recording was short before; none of 39 has been refused since.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/QcomIris.patch)
- `source`: [VtHost keeps the device session open after a dfin: the host test scrubs through 24 pictures without a new session, where the 18th was dropped before.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/QcomIris.patch)
- `source`: [A single picture in decode order is waited for up to 250 ms before the firmware's decoder is drained. Before, every one was drained, and seeks in a row brought system error 0x5000003 and no hardware video until the next start; on v665 to v670 none in dozens of seeks. The host test decodes 24 frames one at a time.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/sources/QcomIris.patch)

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- No speaker on the puck; audio goes to the DisplayPort sink or the glasses.

### Configuration {#audio-configuration}

- aud=1 loads a CoreAudio driver with one 48 kHz output that measures the mix and discards it.
- dpaud=1 \(with adsp=2 ucsi=1 dp=4\) plays it over DisplayPort through the audio DSP, dpaud=2 a 30 s test tone first.

### Procedure {#audio-procedure}

- Boot with aud=1 and the audio add-on; trigger an interface sound and read the driver's peak meter.

### Development findings {#audio-findings}

- A union mount lists a replaced bundle twice, so VirtualAudio is mounted over its bundle, not its folder.

### Completion criteria {#audio-completion}

- Interface sounds are audible on the DisplayPort sink.

### Current limits {#audio-limits}

- About 80 ms behind the picture, not reported to CoreAudio.
- Sound does not come back after the display is replugged.

### Next action {#audio-next_action}

- Play media in an app; report the output latency.

### Evidence {#audio-evidence}

- `source`: [Null-sink CoreAudio driver.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/hal/AxrpuckAudio/README.md)
- `source`: [DisplayPort playback through the ADSP: 48000 frames/s for nine minutes, no stall; the test tone was heard on the monitor and visionOS's own sound was recorded from the port.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpAudio.cpp)
- `source`: [12 dB of make-up gain instead of 18, which was a little loud in the glasses \(the user's wish\)](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/hal/AxrpuckAudio/AxrpuckAudioPlugin.m)
- `source`: [The microphones are on only while the ring is wanted: v678 booted with the stream running and the microphones off.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckMicRing.h)
- `source`: [A second device, Digital Mic: audiomxd takes it and starts it with the speaker, as visionOS's one route plays and records \(v677\). MediaExperience is asked who records, and only then are the glasses' microphones on \(v678: off after the boot\). Not yet recorded by an app.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/hal/AxrpuckAudio/AxrpuckAudioPlugin.m)
- `source`: [12 ms of reserve for the microphones instead of 30, and more only after a gap; USB periods of 4 ms instead of 10 \(v680\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/hal/AxrpuckAudio/AxrpuckMicReader.h)

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Battery and charging under PMIC and ADSP firmware; Gunyah owns reset and the watchdog.

### Configuration {#power-configuration}

- thermal=2 reads the temperature sensors and drives the fan; reset goes through PSCI.

### Procedure {#power-procedure}

- Boot with thermal=2 and watch the temperature and fan log.

### Development findings {#power-findings}

- The audio DSP's charger firmware answers questions about the battery on the channel of the USB-C ports \(owner 32778\). Its USB answer covers one port only and stays 0 while the battery charges from the other, so charging counts as plugged in.
- The fan follows the hottest sensor. Its controller was left looking for two fans and ran the one there is at full speed; it now gets the vendor's setup.
- The SPMI arbiter drops commands while it is busy, which left the fan off on about half of the boots until the start retried them.
- The display and the CPUs share one RPMh vote for memory speed, so the driver sends the larger of the two needs.
- Long runs drain the battery even on wall power.
- The DSP thread's RPMh window also serves the Wi-Fi and Bluetooth rails \(area wireless\); those votes are off until wcn-allow permits them.

### Completion criteria {#power-completion}

- Charging, thermal control, reset and shutdown work under visionOS.

### Current limits {#power-limits}

- The battery is only read: no charge control, no sleep.

### Next action {#power-next_action}

- Find why the battery drains on wall power; the log now has the current.

### Evidence {#power-evidence}

- `source`: [Level, state, voltage, current, temperature and capacity as an IOPMPowerSource. On 2026-12-26 IOPSCopyPowerSourcesInfo gave visionOS programs 100 of 100, charging, AC Power.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckBattery.cpp)
- `source`: [Temperature sensors and fan control; its 30 s line also carries the GPU's start failure.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckThermal.cpp)
- `source`: [ADSP start and the RPMh votes for rails, bandwidth and memory speed. Also loads the video processor's firmware \(PAS 9\) and makes its memory votes; one SCM call at a time. In use together with the ADSP, the display and USB on 2026-12-26.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckAdsp.cpp)
- `source`: [Starts at 42 C and reaches full speed at 66 C \(was 48 and 78\), at the user's wish: the case got very warm. Curve checked on the host by package/tests/fan\_host.c; on the puck on 2026-12-28 it ran at full speed at 66 C and at 188 of 255 at 57 C.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckFanCurve.h)
- `source`: [The DisplayPort input starts with the audio DSP's reports \(v618 to v622\). Nothing is switched before a program or the test argument asks for it; then the camera block's rails, clocks and its domain go on once, with Android's values, and stay on until the reset.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckAdsp.cpp)
- `source`: [A log line gives the average discharge in use, at rest, at a long rest and without glasses; built, no figures yet because it only counts without a charger.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckBattery.cpp)
- `source`: [From the battery, cable out, 2027-01-01: 8.6 W in use, 5.5 at rest, 4.8 at a long rest, 2.9 with the glasses asleep, 2.8 without glasses \(v694 and v697, one run of 10 to 15 minutes for each long rest\). The GPU switched off between pictures saves 0.06 to 0.1 W of that.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckBattery.cpp)

## userspace {#userspace}

`implemented`

### Hardware and dependencies {#userspace-inputs}

- Xcode with the visionOS SDK; installd from the 24N124 system volume.
- Not here: a Basalt fork \(BASALT\_SRC\), UmeFrame's hand tracker \(HANDS\_SOURCE\) and the Quest 3 hand models \(HANDS\_MODELS\), which hold Meta's weights.

### Configuration {#userspace-configuration}

- The add-on image lays the programs over /usr/libexec under the names of launchd jobs that visionOS has and the puck does not need. apps=1 lets apps in, over the USB cable only; view-hands=0 leaves the hand models out.

### Procedure {#userspace-procedure}

- userspace/README.md: the build.sh of each folder, which runs its tests on the Mac first.

### Development findings {#userspace-findings}

- glassesd, the head tracker, the hand tracker, the ARKit stand-in, the app installer and the log console ran together on the puck with image v561 on 2026-12-27. They came from the bring-up workspace on that day.

### Completion criteria {#userspace-completion}

- Every build.sh passes from this repository, and an image with the results reaches the Home View with head and hand tracking.

### Current limits {#userspace-limits}

- The tracking cameras see a whole hand down to about 50 degrees below straight ahead and half of one at 60.
- ARKit gives apps hands, but no world tracking, planes or meshes.

### Next action {#userspace-next_action}

- Track 30 pictures a second without a hand in view, by moving the networks to the Hexagon DSP.

### Evidence {#userspace-evidence}

- `source`: [Without a host \(ENOTCONN\) the installer keeps its rounds of two seconds: recording rate, Control Center and battery no longer wait for one.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/apps/installer.m)
- `source`: [The formula of distortion\_fisheye\_spline3, checked on 2026-12-27 against a point that the factory file gives for each of two cameras \(within 0.005 pixels\), and the four Kannala-Brandt terms closest to it \(0.12 pixels at most, 0.03 within 60 degrees\). The four used before were up to 1.6 pixels off at the edge. tests/calibration\_test.cpp checks lens, file reader and broken files.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/lens.h)
- `source`: [Taps on an arc stay taps, a 60 mm drag arrives as 58 mm, pinches with room between the fingers count.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/tests/handworld_test.c)
- `source`: [Copies files both ways: on 2026-12-28 200 MB went to Downloads and back unchanged at 35 MB/s, names with spaces and accents too; an existing file is refused, and an app's Documents folder is reached with the entitlement for app containers.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/apps/installer.m)
- `source`: [A pushed file is moved from its end and cut off the received copy as it goes, so that it needs its room only once: 200 MB came back unchanged on 2026-12-28, at 58 MB/s.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/apps/installer.m)
- `source`: [The lean between the tracker's upright and the kernel's, for the kernel to follow; tests/align\_test.c. The tracker rests after 30 s off the head: on 2026-12-28 the load without a wearer fell from 39 to 14 percent, together with the lower clocks.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/slamalign.h)
- `source`: [The four threads of the hand tracker have a fixed priority above ordinary programs, and a hand that is missed for up to 150 ms stays \(handworld.h, tests/handworld\_test.c\). The log says 4 of 4 threads; the rate under load is not measured yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/hands/main.cpp)
- `source`: [Sends to the newest control socket: the bridge starts a new folder each time it finds the puck again \(2026-12-28\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/apps/keys.py)
- `source`: [The poses come from a thread with a time constraint since 2026-12-28: on a busy processor they were over 0.1 s late, and windows stuck to the head for that long \(xr/AxrpuckPlaces.h\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/headfeed.c)
- `source`: [DRAW=300 sh build.sh madeup: a made-up hand that pinches and moves; with it Freeform drew a marker stroke on v600 and moved the canvas on v599. logs PROGRAM.debug passes debug lines on, PROGRAM.off undoes it.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/hands/tests/hands_madeup.cpp)
- `source`: [2026-12-28: a made-up head comes down onto the lower rows of the keyboard in half degrees \(head-sway=3\) while a made-up hand pinches \(KEYS=1\) or touches along the line of sight \(KEYS=2\). In web search and text layouts every letter was the key at the line of sight: m up to 22.0 degrees down, period or return from 22.5, whether the pinch came 0, 200 or 800 ms after the head stopped. The wearer's taps that land one row too high are not reproduced yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/headsway.h)
- `source`: [RealityKit waits for shaders it has to build \(com.apple.re.compilePipelinesSynchronously\); before, the first finger near a keyboard made all keys vanish for about 0.1 s after each start](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/glassesd.mm)
- `source`: [Test pattern with the made-up head also 10 cm lower, higher and further back. In place and 10 cm lower, pinch and finger typed the key looked at in the lowest two rows of the keyboard](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/headsway.h)
- `source`: [A made-up build sets the real app aside only when it is complete, and puts it back](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/hands/build.sh)
- `source`: [Pinches of fingers that stay far apart: how much closer they must come grows with the gap that is left. Replayed on the finger gaps of six real sessions with 753 pinches: 48 that never closed are gone, none of the 610 in which the fingers touched](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/hands/pinch.h)
- `source`: [ARKit's world tracking for installed apps: WorldTrackingProvider runs and queryDeviceAnchor answers from glassesd's head pose. On 2026-12-29 the probe app read the head 1.60 m above its floor with 657 of 657 questions answered, and Dusklight's portal 525 of 525. Anchors, planes and maps are still missing.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/arkit/headspace.h)
- `source`: [Display Input on 2026-12-29 \(v624\): a Mac's desktop in a window at 71.6 of 72 pictures a second, 0.6 ms of CPU time each; flat and curved; a tap shows and hides the controls. The pointer and taps need a layer in front that is drawn, if faintly.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/main.swift)
- `source`: [Display Input turns pinches, the pointer, the wheel and keyboards into HID reports. Builds; not tried yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/remote.swift)
- `source`: [v643 with a Mac: places correct to a few pixels on the curved screen, with the side bars of a mirrored 1512x982 screen taken out. Pinches and the visionOS keyboard not tried.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/remote.swift)
- `source`: [v643 with a Mac, by hand \(2026-12-30\): clicks land where one looks, scrolling, right click and visionOS's keyboard work. The signal dropped once during that session; not explained yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/README.md)
- `source`: [keepClock sets the date forward at most once per boot from the counter and the kept offset; afterwards whoever sets it, usually the network, wins and the offset is kept anew.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/apps/installer.m)
- `source`: [Display Input asks the driver every half second from a timer, besides its display link, and keeps the input for 25 s in the background. Tried on v655 with a Mac: a standstill of 6 s made on purpose, closing with the X, opening again, ending the app.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/main.swift)
- `source`: [Display Input plays a Switch 2 controller for a console: the mapping of hands, keys and a gamepad. The buttons work on a Switch 2 \(2026-12-30\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/console.swift)
- `source`: [A button saves the picture as it was sent to Photos.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/picture.swift)
- `source`: [RealityKeyboard shows a password as it is typed \(ShouldRedactSecureCharacters off\): only the wearer sees it.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/glassesd.mm)
- `source`: [On v660 a Switch 2 took the mouse from the trackpad and from pinches, and asked for no update \(user, 2026-12-30\). A DualSense pairs and reaches apps; this app now claims it from visionOS.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/console.swift)
- `source`: [On v662 the trackpad of a DualSense moves the Joy-Con's pointer, but its face buttons still went to visionOS; the view on top of the picture claims the gamepad now, and Info.plist says that the app takes one. Not confirmed yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/remote.swift)
- `source`: [On v662 a DualSense plays the Joy-Con, the Pro Controller and the GameCube controller on a Switch 2: buttons, sticks, trackpad as the mouse, analog triggers \(user, 2026-12-31\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/console.swift)
- `source`: [On v662 \(user, 2026-12-31\): the app's screenshot of the DisplayPort input works, and passwords are shown while typed; the bar has only Home, screenshot and C for a console now.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/main.swift)
- `source`: [HandUIStatusButtonTapGestureDuration is 0.5 s. RealityHUD's own 0.1 s made nearly every pinch of Control Center's button a hold, for the volume; dropped pictures made some short enough. On v671 pinches of 0.13 and 0.3 s both open and close it.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/glassesd.mm)
- `source`: [GAZED=1 with MENU=3 holds the hand menu's buttons where the head looks, as a wearer does. Without it the fault did not show.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/hands/tests/hands_madeup.cpp)
- `source`: [The view that takes a keyboard's keys says it is a text field being edited. Full Keyboard Access keeps Space and Tab from any other view: in a test app with three kinds of view \(v672\) both were missing in a plain one and in one with UIKeyInput alone, and all keys came with the traits. Not yet tried with a computer on the port.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/remote.swift)
- `source`: [HandUITapGestureTranslationLimit is 99999.5 points. With RealityHUD's own 80 a pinch that moves further is one for the volume at once. A wearer had the volume reliably and Control Center never, with pinches of 100 to 266 ms \(v672\); whether this was the cause is not proven.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/glassesd.mm)
- `source`: [Control Center's program is started again if visionOS ended it in the busy time after the start \(0x8BADF00D after 10 s, seen in 1 of 3 boots on 2026-12-31\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/apps/installer.m)
- `source`: [RECORD=1 keeps the joints of the last four minutes in a file, for doing a wearer's movements again. TILT and CURL make the made-up hand more like a real one; it no longer pinches before the menu is up, which opened an app.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/hands/main.cpp)
- `source`: [RECORD=1 writes the joints as lines of the USB log: the sandbox refused every folder tried on v675. Encoded and read back on the Mac; no wearer yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/hands/main.cpp)
- `source`: [BEHIND=1 puts the made-up fingertips where a wearer's were measured: the first made-up hand that brought the fault of Control Center back.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/hands/tests/hands_madeup.cpp)
- `source`: [Parts of the computer's picture: 4:3, 21:9, 32:9 and side-by-side 3D with an eye each, looked at on v676 with the cycle build. The microphone button and the pointer in a cropped picture are not yet tried by hand.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/shape.swift)
- `source`: [Sound goes to the kernel as it comes, no longer every 10 ms; build.sh listen measures its age.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/mic.swift)
- `source`: [build.sh listen writes its lines into the app's Documents, because the log has no cable while a controller has it.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/dpin/app/main.swift)
- `source`: [glassesd starts again in place when the glasses go away, so launchd does not hold it back; the user confirmed on v687 that the hands come back after a replug.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/glassesd.mm)
- `source`: [Sends the glasses to sleep with their own power request when the kernel says nobody has used anything for long \(v697, 2027-01-01\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/glassesd/glassesd.mm)
- `source`: [v703, 2027-01-02: an app that asks for the hands at a time \(handAnchors\(at:\), OpenVRLink\) got the made-up hand in 721 of 721 pictures, before in none; its host received 31 bones](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/add-clock-fixups.py)

## Image assembly {#packaging}

`planned`

### Hardware and dependencies {#packaging-inputs}

- Boot image: shim, firmware volume, Linux fallback and the compressed FAT payload.

### Configuration {#packaging-configuration}

- The upstream bootimg path is not used: the ABL rejects boot.img ramdisks and vendor\_boot must stay stock.

### Procedure {#packaging-procedure}

- ./unixnu build kernel payload -D ../UniXNU-axrpuck, then pack the payload into the kernel image.

### Development findings {#packaging-findings}

- fastboot accepts images up to 768 MiB, which is enough for kernel, add-on and trust cache.
- The Wi-Fi supplicant runs under the name of wifiFirmwareLoader, so patch-sandbox-collections.py takes that name from its Protobox profile as well.

### Completion criteria {#packaging-completion}

- scripts/package.sh produces an image that boots with fastboot boot.

### Current limits {#packaging-limits}

- The boot image packer and the USB block server live outside this repository, so it cannot be built from here alone.
- The CI packaging workflow is still the template.

### Next action {#packaging-next_action}

- Move the packer into this repository.

### Evidence {#packaging-evidence}

- `source`: [Which programs the add-on carries, and how each is built; patch-sandbox-collections.py changed in a comment only.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/userspace/README.md)
- `source`: [The scripts on the Mac that pack, start and drive an image, copied from the private workspace in which they built tmp/v599.img. No image has been built from a fresh clone of this repository.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/host/README.md)
- `source`: [v601 is packed without gpu-level: the driver picks the GPU clock itself \(576 to 753 MHz\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/host/tools/puck_dev/image.sh)
- `source`: [Whether somebody wears the glasses is read from the whole log and from the tracker's line too; try.sh with FORCE=1 ignores hands but never a sensor that says worn](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/host/tools/puck_dev/worn.py)
- `source`: [puck.sh collects the log through any number of cable reconnects, as the DisplayPort input causes them; worn.py reads all logs of a start; abscene.sh compares two images in the same scene; visionos.txt lists the Display Input app for the Metal driver. All four used on 2026-12-28 and 2026-12-29 with v617 to v637.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/host/puck.sh)
- `source`: [--earlier takes the table of an earlier add-on, and the build scripts of xr and userspace/apps keep the programs they patched before, so an image can be built without the volume of visionOS at hand; the table is byte for byte the one it had.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/scripts/add-clock-fixups.py)
- `source`: [The Mac tools as of v655: image.sh without the volume of visionOS and with variables for single programs, recscene.sh for the cost of a recording, a2s.py for names from the index alone.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/host/tools/puck_dev/image.sh)
- `source`: [Mac tools copied: the room of every segment, names in the drivers' segments](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/host/tools/puck_dev/checkkernel.py)
- `source`: [Lists every start of the glasses after a plug with its times; used for the replug figures of 2027-01-01.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/host/tools/puck_dev/plugtest.py)
- `source`: [v701, 2027-01-01: the packed list gives every program the new driver; v701 starts and its programs draw](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/host/tools/puck_nativemetal/visionos.txt)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- No UART. USB port 1 and a RAM mailbox at 0xc1500000.

### Configuration {#diagnostics-configuration}

- niobe-top=8 reports the busiest threads, free memory, the largest processes, what is paged in or compressed and who holds the wired memory every 30 s; idle CPUs do not count as busy. It also interrupts the processors 200 times in a second and prints the 24 most frequent places in the kernel with their process and eight callers, relative to niobe\_top\_report.
- The debug link offers 10 Gbit/s. qcom-usb-ss=0 keeps it at 480 Mbit/s, 1 at 5 Gbit/s; qcom-usb-link-test=N drops it twice for a test.
- qcom-usb-debug=1 streams the kernel log over a USB serial port; qcom-usb-ctl=1 accepts control commands from the host, including screenshots and reset.

### Procedure {#diagnostics-procedure}

- Attach a host to port 1 and read the serial device from boot.

### Development findings {#diagnostics-findings}

- DRAM does not survive a reset, so a log must leave the device before one.
- niobe-panic-reset=1 drains the log and resets after a panic.
- Screenshots follow the display mode: the USB side takes a new framebuffer when the glasses' 3840x1200 one replaces the firmware's.
- The USB log collector reads ioreg's XML; control characters in other devices' strings made it invalid, so they are removed first.
- The kernel keeps 224 KiB of log for the host instead of 256: with both radio drivers linked in, the kernel's data segment was 7.6 KB too large.
- The link's vendor interface also carries files to the device and its answers \(UXBK PACKAGE and REPORT\). The device asks; a host without them does not answer, which costs the disk half a second, so the device then asks only every 30 seconds.
- The boot firmware leaves port 1's USB3 PHY, clocks and multiplexer running, so SuperSpeed needs no PHY code. The audio DSP resets the port when it starts; every endpoint has to be initialised again at SET\_CONFIGURATION, or its sequence numbers go on from the connection before and the disk gets no data.

### Completion criteria {#diagnostics-completion}

- Kernel and unified logs are readable from the host for the whole boot.

### Current limits {#diagnostics-limits}

- The mailbox is readable only when firmware chainloads Android without a reset.

### Next action {#diagnostics-next_action}

- Keep the USB link alive across host reconnects.

### Evidence {#diagnostics-evidence}

- `source`: [A board that has the whole disk publishes it without a host; one that comes later serves files and pictures. The driver's 42 checks pass.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/iokit/QcomUsbBlock.cpp)
- `source`: [Without a host the installer's sysctl returns ENOTCONN: EAGAIN made XNU repeat the call for ever in the kernel \(kern\_newsysctl.c, userland\_sysctl\), one core at full load.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckApps.cpp)
- `source`: [The USB disk can let the board answer for part of it: reads, writes and flushes. Without a board that does, nothing changes; the driver's 42 checks pass.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/include/QcomUsbBlockLocal.h)
- `source`: [Kernel places per process; on 2026-12-26 they showed that backboardd's time went into buffers outside the GPU's full pool.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-top-kernel-places.patch)
- `source`: [Log drain and PSCI reset after a panic.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/patches/xnu-12377/niobe-panic-psci-reset.patch)
- `source`: [The buffer for the display's pictures grows with the display: on 2026-12-26 the glasses' 3840x1200 pictures came over the cable after the firmware's smaller ones.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/iokit/QcomUsbBlock.cpp)
- `source`: [SuperSpeed: on 2026-12-27 the puck linked at 10 Gbit/s, kept its disk over the DSP's start and a forced drop, and fell back to 480 Mbit/s when told to. The host tests cover descriptors, requests, sequence numbers and the fallback.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)
- `source`: [qcom\_usb\_debug\_lanes\_back tells the debug link that the DisplayPort input no longer has its fast lanes.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/include/QcomXnuUsbDebug.h)
- `source`: [SET\_SOURCEONLY with type 2 makes the DSP firmware introduce the data port as a Switch 2 dock; sent to a host that is fed by the puck \(dpin\_source\). v629: a Switch 2 takes the dock and turns its screen off, but no picture came; a Mac works.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpInLink.h)
- `source`: [Losses while the data port lent its fast lanes limited the debug link to high speed until the next boot \(seen on v629\); the limit now ends when the lanes are back. Model: test\_superspeed.c, 42 checks. Not yet seen on the puck.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/kernel/QcomXnuUsbDebug.c)
- `source`: [v631 reads the port manager's log over PMIC\_LOGS\_ADSP\_APPS \(request 0x18 only\): 8204 bytes a reply, dock messages found. A Mac gets its picture in 2 of 2 openings. USB 3 did not come back after closing on v630 and v631: open.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckAltmode.c)
- `source`: [The input's reports are acknowledged with the port's number \(1\); port \| 0x80 was refused by the DSP \(number over 3\), read from its firmware and seen in its log: PAN ACK, Port\[1\] since v632. Mac on v632: pictures after 9.7 and 9.2 s, no repeat, USB 3 back 9 s after closing, 2 of 2.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpInLink.h)
- `source`: [The firmware recognises a Switch 2 by itself on the first plug \(log of v632: NS auto-switch, NS2 UVDM done, lane choice 0xFF01A111\); our own SET\_SOURCEONLY with its reconnect interrupted that, so since v633 it is sent only after 8 s without a picture. Checked by scripts/check-dpin-host.py; the console has not been tried on v633 or later yet.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpInLink.h)
- `source`: [Sound of the DisplayPort input \(v637, 2026-12-29\): the bridge drives I2S clocks and data on lpi\_i2s1 \(audio pins 6 to 8; clock and word select high in half of all looks, data in a quarter during a tone: 16 bits in words of 32\). The DSP records it as slave from interface type 3 \(VA\), number 0, line SD0, with clock 0x109, 100 periods of 10 ms a second without errors. A tone of -20 dBFS from a Mac arrived with peak 3277 of 32768, and a visionOS recording of the app has 500 Hz mostly left and 1 kHz right.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckDpInSound.cpp)
- `source`: [v634 to v636 recorded nothing because the driver cut the DSP's 80 byte answer to a read at 64 bytes and dropped it; package/tests/dpaudio\_host.c now parses one of full length.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/package/AxrpuckAudioReach.h)
- `source`: [A fourth interface, mouse and keyboard, is part of the gadget while the DisplayPort input is on \(tests/test\_hid.c\). The adapter is built for size on this board \(QUD\_SMALL\_CODE\): room for kernel code went from 1148 to 30008 bytes with it.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/kernel/QcomXnuUsbDebug.c)
- `source`: [At high speed already, lending the lanes makes no new connection, so the adapter reconnects once for the mouse and keyboard \(v642\). A plain reconnect enumerated but moved no bulk data and needed a hard reset \(v641\); with the core programmed again it held each time the app was opened again on v642.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/kernel/QcomXnuUsbDebug.c)
- `source`: [The Switch 2 controller's protocol passes its tests \(tests/test\_pad2.c, tests/test\_pad.c\), and a Switch 2 on 23.6.0 paired with it and took its buttons on 2026-12-30.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Pad2.h)
- `source`: [The GameCube controller's descriptors, calibration and triggers pass tests/test\_pad2.c. Not tried on a console.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Pad2.h)
- `source`: [A Switch 2 on 23.6.0 takes the GameCube controller with its analog triggers \(user, 2026-12-31, v662\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Pad2.h)
- `source`: [A USB microphone next to the mouse and keyboard \(isochronous EP 0x85\): a Mac listed it, and recorded a 440 Hz tone for 60 s at the sent level without a break \(v677, 2026-12-31\). The same sound in the Pro Controller 2's headset socket has host tests only.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)
- `source`: [v679: a Switch 2 takes the emulated Pro Controller's microphone and moves its own sound to that headset, even with the ears bit off. EP3 OUT now receives it, with the console's volume; host tests only so far.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)
- `source`: [20 ms between the app and the USB microphone instead of 50: 25 s to a Mac on v680 without a gap; the app has the sound at most 12 ms after it was taken.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/MicRing.h)
- `source`: [DCFG speed 3 brought the controller up at high speed on the DWC\_usb31; a Switch 2 then split the headset's sound into microframes and v680 heard an eighth. With 1 it is 12 Mbit/s: a Mac as the console sent 30044 packets in 30 s, 48 frames each, none empty, played without a gap \(v681\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)
- `source`: [A Switch 2 plays its sound on the emulated headset of v681 while the microphone is on, and the Joy-Con's mouse is as before at full speed \(user, 2026-12-31\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/57f1654e728eacb464ef521b09ce9e937ae2deac/drivers/QcomXnuUsbDebug/usb/Dwc3.c)

</div>
