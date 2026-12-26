# XREAL Android XR Puck \(Aura\), Qualcomm SXR2330P

[shinyquagsire23/UniXNU-axrpuck](https://github.com/shinyquagsire23/UniXNU-axrpuck)

<div v-pre>

XREAL Android XR Puck \(Aura\), Qualcomm SXR2330P. visionOS 27.2.1 \(24N124\) reaches the Home View over DisplayPort, tethered: RAM-booted with fastboot boot, root and Data served by a host over USB. Android stays the default boot.

Source record: [porting.toml](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/porting.toml), `c643e034116ae499cec31c916c6712a4b44ba562`.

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
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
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

- `source`: [With apps=1 the program of an app from the Mac is not marked as a part of the system. On 2026-12-25 visionOS asked the wearer whether a test app may track hands, and took the answer; Apple's own programs keep the mark.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/patches/xnu-12377/niobe-outside-apps.patch)
- `source`: [launchd starts com.apple.arkitd only when the image's add-on brings a program of its own for it. Apple's needs hardware the puck lacks and keeps backboardd waiting. Seen on 2026-12-25 with images with and without one.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/patches/xnu-12377/niobe-arkitd.patch)
- `source`: [Component, archive, prelink and identity selection.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/board.toml)
- `source`: [Replaces the sandbox profile collections with 24N124's.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/scripts/patch-sandbox-collections.py)
- `source`: [A kernel build from an empty output tree passed under visionos-27.2.1-24N124 on 2026-12-22, without warnings in the kernel passes' output.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/configs/axrpuck_defconfig)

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

- Publish the firmware platform packages.

### Evidence {#firmware-evidence}

- `source`: [First firmware boots, payload discovery and the Android chainload.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/reports/bringup-2026-12-16.md)
- `source`: [Names the optional radio files a user takes from their own puck; none is pinned or included.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/proprietary-files.txt)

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

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and handles timer interrupts and IPIs.

### Current limits {#cpu-limits}

- The sixth core is not used by XNU.

### Next action {#cpu-next_action}

- Find why visionOS's start keeps all cores so busy that its watchdog kills some system apps.

### Evidence {#cpu-evidence}

- `source`: [CPU topology and PSCI enable method.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/dts/axrpuck.dts)
- `source`: [CPU, L3 and memory votes with a temperature limit.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckCpuFreq.cpp)
- `source`: [System cache slices, set up as the vendor's driver does.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckLlcc.cpp)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- 16 GiB DRAM; low window at 0x80000000 with firmware carve-outs; UEFI map generated from xbl\_config and ABL's FDT.

### Configuration {#memory-configuration}

- owned\_memory\_size 0x280000000 \(10 GiB\), placed by DarwinBoot in the largest conventional run.
- The GPU's buffer pool comes from the largest free run outside that window \(owned\_memory\_outside\_ranges; gpu-pool-outside=0 turns it off\).
- Private apps SMMU domains for the display and USB masters.

### Procedure {#memory-procedure}

- Compare DarwinBoot's memory map with the UEFI map before the first kernel entry.

### Development findings {#memory-findings}

- Reading some no-map carve-outs resets the SoC, so XNU must not touch unlisted regions.
- 4 GiB ran out while backboardd compiled its shaders again after a Turnip change; with 5.75 GiB a second environment did not load; with 10 GiB 2.7 GiB are free at the Home View.
- A larger window shrinks the kernel's three equal address ranges, and every GPU buffer is mapped in the shared data range; niobe-kmem-shared-range.patch gives that range 5 GiB.
- The bootstrap tables were sized for 6 GiB; niobe-memory-window.patch makes room for 10.
- The wlan and bluetooth nodes of the device tree reserve no memory; the radios take their buffers from the kernel.

### Completion criteria {#memory-completion}

- All hand-off regions are accounted for and XNU allocates only from usable ranges.

### Current limits {#memory-limits}

- Memory outside the 10 GiB window serves only the GPU, 1 GiB of it: mapping 2 GiB is refused.

### Next action {#memory-next_action}

- Let XNU adopt the rest of the memory outside its window.

### Evidence {#memory-evidence}

- `source`: [Board SMMU domains.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckSmmu.cpp)
- `source`: [Kernel map split that leaves room for GPU buffers.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/patches/xnu-12377/niobe-kmem-shared-range.patch)
- `source`: [Bootstrap tables and address space for a 10 GiB window.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/patches/xnu-12377/niobe-memory-window.patch)

## Storage and root {#storage}

`implemented`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- UFS holds Android, which must stay the default boot; there is no EDL recovery.

### Configuration {#storage-configuration}

- No UFS node in the DTS. qcom-usb-block=1 attaches a block device served by a host over USB: the unmodified visionOS System image read-only, and a writable Data container.
- apps=1 \(default off\) lets a root program with the entitlement com.unixnu.puck.apps fetch a file the host has waiting on that link and add code hashes to the trust cache until the next start \(package/AxrpuckApps.cpp\).

### Procedure {#storage-procedure}

- Start the block server on the host, then boot; root matches the partition UUID in \[payload.adt\].

### Development findings {#storage-findings}

- Any flash write path is a brick risk without EDL, so UniXNU never touches UFS.
- APFS mounts the sealed 24N124 System volume unmodified.
- Display pictures share the bridge's USB link; at 3840x1200 they come from a buffer allocated when the display mode changes, not from the bridge's memory.
- macOS's ioreg writes control characters of other USB devices' strings into its XML; the log collector removes them before parsing.
- The USB disk works unchanged beside the smaller log backlog \(224 KiB\) of the same module: visionOS boots from it with both radios on.
- AMFI of 24A446 takes raw version-2 trust modules of the legacy type at run time once the runtime is initialized to allow them.

### Completion criteria {#storage-completion}

- XNU mounts the visionOS root and Data without touching UFS.

### Current limits {#storage-limits}

- Needs a tethered host; loading the shared cache dominates boot time.
- No on-device storage.

### Next action {#storage-next_action}

- Speed up the block bridge.

### Evidence {#storage-evidence}

- `source`: [Starts the USB block bridge before root matching.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/patches/xnu-12377/niobe-usb-block-start.patch)
- `source`: [Trust modules at run time with apps=1. On 2026-12-25 an ad-hoc signed app sent over the link was installed and ran, also after a restart.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/patches/xnu-12377/niobe-apps-trust.patch)
- `source`: [2026-12-25: with an outside app installed, visionOS 27 adds a network rule that has a signing identifier and no program UUID. XNU read the identifier only beside a UUID, so the rule cut every program off the local network, the glasses' USB network link too. Fixed: the app stays refused, other programs get through \(seen on the device with 111 rules loaded\).](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/patches/xnu-12377/niobe-necp-signing-identifier.patch)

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

- `source`: [DisplayPort bring-up, bandwidth votes and DPU scanout.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckDp.cpp)
- `source`: [Composite that follows the head's place. Measured 2026-12-25 with a made-up head swinging 5 cm either way at 1.5 Hz: Settings, 2 m away, goes 41.3 px either way, as when it is drawn there \(41.4\), and is right 52 ms after its pose, when it is lit. The GPU needs about 2 ms for it. Geometry checked by test\_layer\_move, test\_places and test\_light in xr/tests.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/xr/AxrpuckMove.h)
- `source`: [The hand menu on an open palm and its back, through visionOS's own input handler, placed as Apple's input session does; a pinch presses it wherever the fingers are. The gesture came up with a real hand on 2026-12-25; the placement and the press were worn and confirmed on 2026-12-26.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/xr/AxrpuckHandMenu.h)
- `source`: [The joints the hand menu hangs on, from the program that feeds the poses.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/xr/AxrpuckKnuckles.h)
- `source`: [Reads where visionOS puts an app's space, for the service that gives apps their hands; joints were in place with the head more than a metre away and turned by 40 degrees, and on real hands on 2026-12-26.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/xr/AxrpuckOrigin.h)
- `source`: [The memory those places are shared in.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/xr/AxrpuckOrigins.h)
- `source`: [Compositor frames counted from the panel's refreshes; checked on the host by test\_frames in xr/tests, and worn on 2026-12-24 at 90 Hz: 90 composites a second in the Home View.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/xr/AxrpuckFrames.h)

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- Azoteq IQS9150 trackpad on I2C \(address 0x56\) and three buttons read through the PMICs: home/power, volume up, volume down.
- The glasses' motion sensor, two tracking cameras and buttons, over their USB connection.

### Configuration {#input-configuration}

- touch \(default 3\) publishes a pointer with scrolling; buttons \(default 2\) maps home to a Digital Crown press and the volume pair to Crown turns.
- kern.axrpuck\_camera hands the tracking pictures and motion samples to a tracker in userspace; kern.axrpuck\_place takes the head's place back.

### Procedure {#input-procedure}

- Move the pointer and open an app from the Home View; press home to return.

### Development findings {#input-findings}

- visionOS takes the board for a virtual device and drops pointer events until its trackpad support flag is set.
- The Crown service needs an inner physical HID collection, or no event leaves the kernel.
- Scrolling has no momentum unless the pointer's HID service gives the pad's size \(SurfaceDimensions\).
- The head's place has to be carried on with the accelerometer and foretold for when the picture is on the panel. Without the accelerometer's history every result overshot when the head slowed down; with it 0.7 cm of error are left at 60 ms, in a replay of recorded turns.

### Completion criteria {#input-completion}

- The pointer, scrolling, home and Crown turns work in visionOS.

### Current limits {#input-limits}

- No eye tracking.
- The hand tracker and the head tracker are not in this repository.
- The pointer can stay hidden after it was idle, until a restart.

### Next action {#input-next_action}

- Find why the pointer stays hidden.

### Evidence {#input-evidence}

- `source`: [HID pointer service.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckTouchHid.cpp)
- `source`: [Pointer moves and keys from the Mac over the USB console, for tests; the keyboard is published with the first key.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckTouch.cpp)
- `source`: [Button polling and Crown mapping.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckButtons.cpp)
- `source`: [The glasses' motion sensor over USB; kern.axrpuck\_head and kern.axrpuck\_refresh give userspace the head's pose, place and speed and the panel's refresh.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckGlassesUsb.cpp)
- `source`: [Head position between the tracker's results; worn with 6DoF on 2026-12-23, without visible overshoot.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckHeadPlace.h)
- `source`: [Not input: the host test of area wireless, kept with the other tests.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/tests/wireless_host.c)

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

- `source`: [Board glue of the Adreno830 driver.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckGpuBoard.cpp)
- `source`: [The mad timing rule, with the measurement it comes from.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/scripts/data/mesa/ir3-mad-mixed-size-delay.patch)
- `source`: [Not GPU: called by build-axrpuck-gpu.py, which fills the kernel archive, for area wireless.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/scripts/axrpuck_wireless.py)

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

- `source`: [USB host bring-up on port 0, and attaching the glasses again when they went and do not come back.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckUsbHost.cpp)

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

- `source`: [Wiring with sources, steps, review list and plan of the first boots.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/WIFI_BLUETOOTH.md)
- `source`: [Host tests of the computations: DMA tables, allocator, resource-manager registers, UART rates, file names.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/tests/wireless_host.c)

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

- `source`: [Null-sink CoreAudio driver.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/hal/AxrpuckAudio/README.md)
- `source`: [DisplayPort playback through the ADSP: 48000 frames/s for nine minutes, no stall; the test tone was heard on the monitor and visionOS's own sound was recorded from the port.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckDpAudio.cpp)

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Battery and charging under PMIC and ADSP firmware; Gunyah owns reset and the watchdog.

### Configuration {#power-configuration}

- thermal=2 reads the temperature sensors and drives the fan; reset goes through PSCI.

### Procedure {#power-procedure}

- Boot with thermal=2 and watch the temperature and fan log.

### Development findings {#power-findings}

- The fan follows the hottest sensor. Its controller was left looking for two fans and ran the one there is at full speed; it now gets the vendor's setup.
- The SPMI arbiter drops commands while it is busy, which left the fan off on about half of the boots until the start retried them.
- The display and the CPUs share one RPMh vote for memory speed, so the driver sends the larger of the two needs.
- Long runs drain the battery even on wall power.
- The DSP thread's RPMh window also serves the Wi-Fi and Bluetooth rails \(area wireless\); those votes are off until wcn-allow permits them.

### Completion criteria {#power-completion}

- Charging, thermal control, reset and shutdown work under visionOS.

### Current limits {#power-limits}

- No battery reporting, charge control or sleep.

### Next action {#power-next_action}

- Find why the battery drains on wall power.

### Evidence {#power-evidence}

- `source`: [Temperature sensors and fan control.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckThermal.cpp)
- `source`: [ADSP start and the RPMh votes for rails, bandwidth and memory speed.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/package/AxrpuckAdsp.cpp)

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

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- No UART. USB port 1 and a RAM mailbox at 0xc1500000.

### Configuration {#diagnostics-configuration}

- niobe-top=8 reports the busiest threads, free memory and the largest processes every 30 s.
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

### Completion criteria {#diagnostics-completion}

- Kernel and unified logs are readable from the host for the whole boot.

### Current limits {#diagnostics-limits}

- The mailbox is readable only when firmware chainloads Android without a reset.

### Next action {#diagnostics-next_action}

- Keep the USB link alive across host reconnects.

### Evidence {#diagnostics-evidence}

- `source`: [Log drain and PSCI reset after a panic.](https://github.com/shinyquagsire23/UniXNU-axrpuck/blob/c643e034116ae499cec31c916c6712a4b44ba562/patches/xnu-12377/niobe-panic-psci-reset.patch)

</div>
