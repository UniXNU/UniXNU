# Samsung Galaxy Tab A7 10.4 \(2020\) \(gta4lunix\)

[gta4lunix/UniXNU-gta4l](https://github.com/gta4lunix/UniXNU-gta4l)

<div v-pre>

Samsung Galaxy Tab A7 10.4 \(2020, SM-T505N\). Two OS profiles are built from the same board: iPadOS 17.7.11 \(21H461, default\) and iPadOS 18.7.12 \(22H390\). Both reach a live touch-operated SpringBoard from the tablet's eMMC with 8 cores at the top cpufreq rows, verified root, GOP framebuffer, backlight/panel power and Himax touch. Native Apple USB pairing and EnterRecovery/button recovery reboot are device-verified on 18.7.12 and statically built only on 17.7.11; the battery/charging service and B3a keeper are device-verified on 18.7.12 and statically built only on 17.7.11. Persistent Data remains opt-in and slow; no GPU, Wi-Fi, Bluetooth, audio or cellular.

Source record: [porting.toml](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/porting.toml), `669fcb255ca7b5e412d9010b1f3bf9387b16b9d2`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [usb](#usb) | `host-verified` |
| [Power](#power) | `host-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `SoftwareAES`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- Format 2 profiles: UniXNU arm64, gta4lunix/UniXNU-sm6115-common pinned in feeds.toml, iPadOS 17.7.11 21H461 and this board.toml.
- gta4lunix/UniXNU persistence/userdata-store at 46dfb8c pins the gta4l component revisions: ArmCpu 7912f68, DarwinBoot 3f2f304, GopFramebuffer 5d28aff and RamBlock 33ed000 from gta4lunix; the other components from UniXNU.
- Second OS profile: iPadOS 18.7.12 \(22H390, iPad7,11 identity with chip\_id 0x8010\) uses the same board.toml archives and configs/gta4l\_18\_defconfig, configs/gta4l\_18\_bootargs and 18-only override blocks; the default profile remains iPadOS 17.7.11 \(21H461, iPad7,1 chip\_id 0x8011\).

### Configuration {#configuration-configuration}

- board.toml schema\_version=2, soc\_source=sm6115, os\_profile=ipados-17.7.11-21H461, kernel.defconfig=gta4l\_defconfig.
- configs/gta4l\_defconfig: CONFIG\_XNU\_NATIVE\_PAN=n, CONFIG\_XNU\_ARMCPU=y, CONFIG\_XNU\_NATIVE\_ARCH\_TIMER=y, CONFIG\_XNU\_OWNER\_DATA\_VOLUME\_UUID bound to the Data seed, XNU\_EXTRA\_LD\_ARCHIVES force-loads the board archives.
- patches/xnu/series applies 47 board patches after the arch, SoC and OS series.
- 18.7.12: explicit 88 B command line \(serial=0 gta4l-boot-logo=1 cpus=8 gta4l-data-persist=3 debug=0x14e keepsym=1 -no\_corpses\) plus 40 compiled defaults/824 B in configs/gta4l\_18\_bootargs \(board+defaults 913 B; full U4 diagnostic line 1,008 B, 1,009 with NUL\); gta4l-boot-logo=1 stays explicit because the UniXNU menu and DarwinBoot scan only explicit arguments.
- 17.7.11: 51 explicit tokens/972 B including gta4l-chg-persist=1, gta4l-usb=31, gta4l-r1=1, gta4l-usb-stack=1, gta4l-usb-delay=150 and gta4l-usb-return=600 \(984 B with diagnostic gta4l-log=1, 985 with NUL\). Base gta4l\_defconfig force-loads boot-splash, battery, reset, USB and USB-device; gta4l\_18\_defconfig adds boot-args, battery, reboot-probe, reset, USB, USB-device and legacy-display-22. 17 series appends 17-context battery, reset and USB patches under patches/xnu-10063; 18 series applies built-in bootargs, union-statfs-fsid, options-nvram, battery, reboot-probe, reset, USB and boot-splash patches.

### Procedure {#configuration-procedure}

- From UniXNU: ./unixnu defconfig gta4l\_defconfig -D ../UniXNU-gta4l; ./unixnu fetch -D ../UniXNU-gta4l; ./unixnu status --json -D ../UniXNU-gta4l; ./unixnu tree -D ../UniXNU-gta4l; ./unixnu build kernel -D ../UniXNU-gta4l \(docs/building.md\).
- ./unixnu build kernel/payload/bootimg --os ipados-18.7.12-22H390 -D ../UniXNU-gta4l with GTA4L\_BOOT\_SPLASH\_DIR, GTA4L\_STORAGE\_ABI\_DIR and GTA4L\_POLICY\_DIR set for 18; build the 17 diagnostic with gta4l-log=1 and the 17 baseline firmware FD. Run scripts/porting-record.py check --device ../UniXNU-gta4l --base org/main before publication.

### Development findings {#configuration-findings}

- \[payload\] entry\_probe\_script selects the board-owned probe and panic-screen patcher in this repository; the release payload keeps panic\_screen enabled.
- A fresh public clone could not fetch the ArmCpu and DarwinBoot gitlinks because 7912f68 and 3f2f304 existed only in the local submodule checkouts; both commits are now published on the gta4lunix forks branches gta4l. The GopFramebuffer 3b7b9d7 and RamBlock 33ed000 pins were already reachable.
- \[payload\] size\_mib=80, owned\_memory\_size=0x7c000000 and the p8 daily arguments \(49 tokens, 878 bytes\) make the release payload the p8 image; the diagnostic builder strips board store and personality keys before applying a requested diagnostic. The release pin is UniXNU 46dfb8c, which carries the display-audit D GopFramebuffer pin 5d28aff.
- unixnu fetch checks out the superproject gitlinks, not the catalog revisions, so the gitlinks decide what is built; the catalog pins of ArmDTPlatform and SoftwareAES were stale and now match the gitlinks.
- A gitlink must be fetchable from its submodule URL. GopFramebuffer f035c47 was not fetchable from upstream; cb959c9 is now published on the gta4lunix fork branch gta4l-s5z20.
- A separate checkout assembled a tree matching the 19,539 shared files in the previous build tree. The three unpublished component checkouts were resolved through local mirrors.
- 2026-12-06: board.toml carries the display release args \(52 tokens/936 bytes\) and \[adt.defaults.u32\] sleep-disabled = 1; the diagnostic build still adds gta4l-deadline=480. 2026-12-07: board.toml \[userdata\] is documented as the SM-T505N host-build reference only; the driver discovers the live partition by GPT name, so no per-model image is needed \(storage evidence\).
- 2026-12-18: the board now builds two profiles. 18.7.12 adds gta4l\_18\_defconfig/gta4l\_18\_bootargs plus explicit 88 B payload args \(effective 913 B; diagnostic 1,008 B/1,009 with NUL\), with gta4l-boot-logo=1 explicit for the firmware splash and the 1,024-byte kernel CommandLine limit preserved by trimming redundant defaults \(gta4l-touch-spimode=3, offline-legacy-register=1\). 17.7.11 carries 972 B of explicit arguments \(984 B with gta4l-log=1\) including gta4l-chg-persist=1, aks-sls=3 and the U4/EnterRecovery switches; its series applies 17-context battery, reset and USB patches; battery and U4/usb-device archives are force-loaded on both profiles.

### Completion criteria {#configuration-completion}

- All sources resolve from public repositories; status shows no local overrides; the assembled tree and the kernel build reproduce from a fresh clone.

### Current limits {#configuration-limits}

- gta4lunix/UniXNU is 19 commits behind upstream UniXNU main; syncing it needs a kernel rebuild and a device boot.
- The kernel archive builders need inputs no repository carries: the Himax firmware blob, the signed VerifiedRoot windows, the storage-ABI audit and the Legacy display reference \(docs/building.md\).
- 17.7.11 remains the default profile and does not have hardware-qualified U4 USB or battery/charging yet; the 18.7.12 release manifest has not been regenerated after the logo/args and boot-arg trim changes.

### Next action {#configuration-next_action}

- Merge upstream UniXNU main into gta4lunix/UniXNU, rebuild, re-run the host tests and boot one image.
- Keep both profile gates green; after the 17.7.11 Gen140 build boots on hardware, decide whether 17.7.11 or 18.7.12 becomes the released default and regenerate the release manifest.

### Evidence {#configuration-evidence}

- `host`: [PASS: kernel e08e9c17, payload 3fb1d284, BOOT 9703bb6a; verify and the boot-image check pass. The image was later flashed and booted; see the packaging evidence.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>release build and 34/34 preflight on release/boot-fit (UniXNU 24593a9, RamBlock 33ed000, Mu-Silicium 4a6084d)</code>. Revision: `24ae022a678f00229d12f55a297874a523e080c8`.
- `host`: [PASS with local component mirrors and staged build inputs: all 19,539 shared tree files match; the rebuilt kernel matches 336d6ae7 in the names and sizes of 26,818 text symbols. It is not byte-identical; a public-only clone has not been verified.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>./unixnu defconfig, fetch, tree and build kernel in relocated local clones; compare the build tree and Mach-O against kernel 336d6ae7</code>. Revision: `2b7b9fc19eb01a9501d3e267e656ff53232244a7`.
- `host`: [PASS: 17 kernel 85603d95 \(two passes\), payload 8efdefc1, BOOT e0d2e852, all 17 gates pass; 18 kernel 78654d75, payload db1ad293, BOOT b89798bc, 40 defaults/824 B and diagnostic line 1,008 B; neither rebuilt 17 image was flashed or booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/ipados-18.7.12-migration-plan.md)
  Command: <code>17 kernel/payload/BOOT build and gates17.sh after the static battery backport; 18 Gen 136 build and boot-args gate</code>. Revision: `a00b5cfa54b2857c92a42955ac173e44a9d4c66d`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- gta4lunix/Mu-Silicium main \(Platforms/Samsung/gta4lPkg\) with UniXNURamDiskDxe, DiskIoDxe and FAT; Resources/DTBs/gta4l.dtb as the boot DTB source.
- Samsung ABL loads an Android boot image v1: base 0x40000000, kernel 0x40008000, tags 0x40000100, page 4096; BOOT is 100,663,296 bytes.

### Configuration {#firmware-configuration}

- board.toml \[firmware\] config=gta4l, dsc=Platforms/Samsung/gta4lPkg/gta4l.dsc, preflight scripts/check-gta4l.py and scripts/prepare-gta4l-boot-dtb.py; \[bootimg\] dtb=build/gta4l/boot.dtb.

### Procedure {#firmware-procedure}

- ./unixnu build firmware --uefi ../Mu-Silicium -D ../UniXNU-gta4l; diagnostic images reuse the firmware, BootShim and DTB of a baseline boot image byte for byte \(scripts/package-gta4l-diagnostic.py\).

### Development findings {#firmware-findings}

- The diagnostic and qualified images carry an 80 MiB packed FAT16 payload, which keeps boot.img inside BOOT; the board sets no \[payload\] compress. DarwinBoot can inflate a UEFI-compressed kernel \(fork commit 9a4b705\), but this port does not use it.
- The 2026-12-05 release FD has the same 86 modules as the booted 1e8a3132 volume. SdccDxe, PmicDxe and SPMI are PE-identical; 41 modules are identical and 45 differ in PE hash \(fresh build\), with UniXNU and UniXNURamDiskDxe the only size changes \(RamDiskDxe +2,048 bytes\).
- Firmware PE debug data embeds the build path; build the volume under a neutral path such as /src before sharing it.
- DarwinBoot marks the GOP base with bit 0 \(0x5c000001\); the kernel console path must mask it \(gta4l-s5z25-console-base.patch\).
- The UniXNU firmware step builds the DSC directly and does not use Mu-Silicium build\_uefi.py flags, so the hero2lte-only Mu-Silicium changes are not firmware inputs for gta4l.

### Completion criteria {#firmware-completion}

- The firmware enters UniXNU, publishes the framebuffer, loads DarwinBoot and hands off to XNU with the documented memory map.

### Current limits {#firmware-limits}

- The booted firmware 1e8a3132 predates the gta4lunix/Mu-Silicium import. The 2026-12-05 release built a fresh FD from 4a6084d with the same 86 modules \(outer FV fb438778, inner FV e462bbe3\); SdccDxe, PmicDxe and SPMI are PE-identical to 1e8a3132, 41 modules are identical and 45 differ in PE hash, and only UniXNU and UniXNURamDiskDxe changed size \(RamDiskDxe +2,048 bytes\). The owner booted it; the FD handoff worked and iPadOS was usable.
- The firmware volume has little headroom; firmware outputs can embed build paths. The legacy test volume is no longer tracked. Test it only from a private local file verified against proprietary-files.txt.

### Next action {#firmware-next_action}

- None: the release FD is booted and its board modules match 1e8a3132.

### Evidence {#firmware-evidence}

- `host`: [PASS \(host only\): outer FV fb438778, inner FV e462bbe3, 86 modules; SdccDxe, PmicDxe and SPMI PE-identical to 1e8a3132; 41 identical, 45 fresh; RamDiskDxe +2,048 bytes. Flashed, not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>release firmware build from gta4lunix/Mu-Silicium 4a6084d and module diff against 1e8a3132</code>. Revision: `39777bc8fda2249db955a1c0c285a3b5e01be2f2`.
- `device`: [PASS: UEFI, menu, DarwinBoot and XNU handoff worked; iPadOS was usable. The read-only Data audit record SHA-256 94a99019 found 375,967 pages \(+2,620\), 992,366 advances \(+26,756\), 0 regressions; protected regions matched.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>owner boot of the release image 9703bb6a (fresh FD) and normal iPadOS use</code>. Revision: `6fa36b86b39fa1573cd3d80f059325294b3d5afb`.
- `host`: [PASS \(host only\): firmware outer FV bf7ae403, inner b2335dfd, 86 modules; kernel 336d6ae7 unchanged; BOOT d2244c2c; 29/29 gates. Not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/history.md)
  Command: <code>unixnu build firmware, payload, package and preflight from the upstream-synced tree</code>. Revision: `c0c84e1284783742c7ca5b6be2b7c1e57649bedb`.
- `device`: [PASS: UEFI, the UniXNU menu and DarwinBoot hand off to XNU, which reaches SpringBoard; full p69 ca78c6f5 after the write, protected partitions unchanged.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/flashing.md)
  Command: <code>owner boot of the T3a BOOT image 12983f9f (firmware 1e8a3132, DTB dc4c719d) after a verified BOOT-only write</code>. Revision: `d6eb9a76ee71dccf3fac7f8eaadf23a9518f3683`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM6115: four Cortex-A53 and four Cortex-A73, PSCI 1.0 SMC, GICv3 distributor 0xf200000 and redistributors 0xf300000 with a 0x20000 stride, 19.2 MHz timer.
- qcom,cpufreq-hw domains for both clusters \(offsets from Linux qcom\_soc\_data\).

### Configuration {#cpu-configuration}

- armcpu-timer-intid=19, sheng-smp=1, cpus=8, armcpu-self-ipi=1, armcpu-spi-ipi=1, armcpu-spi-ipi-base=536, armcpu-clock-probe=1, gta4l-cpufreq=1.
- XNU BCM2837 MAX\_CPUS=8 and an MPIDR\_EL1 mask of 0xFFFF \(gta4l-s5z32-smp-secondary.patch\).
- sleep-disabled = 1 in \[adt.defaults.u32\]; gta4l-pcore-preference.patch sets the preferred mask to 0xF0 before launchd.

### Procedure {#cpu-procedure}

- Boot the boot CPU with the timer counters, select the timer PPI, enable SMP on four then eight cores, then measure the per-core clock before and after the cpufreq write.

### Development findings {#cpu-findings}

- The EL1 virtual timer is PPI 3 \(INTID 19\); the ArmCpu default INTID 27 produced about 500,000 interrupts per second.
- SGIs generate nothing on this board; IPIs are software-pended SPIs 536-543, above the highest real SPI and clamped to GICD\_TYPER.
- The bootloader leaves the A73 cluster at 300 MHz. Writing the highest non-turbo rows gives 1804 MHz on the A53s and 2015-2016 MHz on the A73s at about 38 C, and moved the first frame from 453 to 348 s.
- The Mach-O assembler treats ';' in an asm template as a comment, so multi-instruction templates use newlines.
- Rung 1 \(2026-12-06\): the button poll thread is released, the dead Gta4lBacklight timer is gone, and \[adt.defaults.u32\] sleep-disabled = 1. The 480 s boot read up=510 ready=130 and c=67839/36711/28159/21475/17223/14059/13828, matching H7 within run-to-run noise.
- The early gta4l\_cpufreq\_init\(\) move first hit a false eMMC counter-stall panic because the guard counted iterations; fixing the guard to watch the counter let it boot, but the pre-autoconf placement left the A73 EPSS domain disabled \(cf=-3, 300 MHz, ready=250\). The final call after bsd\_autoconf enables both domains \(cf=7/2995,8/2995\), gives mhz2 1804/2015 and ready=107 on image 4693fd07.
- sched\_perfcontrol\_edge\_cpu\_rotation\_bitmasks\_set\(\) is a no-op stub in the non-Edge build; gta4l-pcore-preference.patch makes the stub real and sets 0xF0 before launchd. Hardware: image 8446635b moved the timer-interrupt majority to the A73s; the owner reports the UI feel and temperature unchanged.
- Rung 3 \(2026-12-06\): the pcore-preference image 8446635b \(kernel f5b6aca4, code 0176c57\) moved the timer-interrupt majority to the A73s: c=15701/13185/11425/49627/51315/44638/53299 and ready=111 \(within the 111-130 noise\). The slider worked; lock/wake was not exercised on this boot; the owner later reported the UI and temperature unchanged.
- Owner report \(2026-12-07\) on release 2387f50d: the UI feels the same and the temperature is unchanged. The 0xF0 mask is applied with no regression, but it is not a user-visible win; the GPU-less renderer/CPU copy is the remaining UI bottleneck.
- Rung 2 \(2026-12-06\): the button poll is 20 ms/50 Hz instead of 10 ms/100 Hz, cutting the combined idle poll rate from 225 Hz to 175 Hz; the touch rate is unchanged.
- Rung 2 button result \(2026-12-07\): image 4475a193 booted with up=508 ready=126, c=26391/14239/11560/46253/42257/43915/44368, pp=2/3/1/1/4/1 and 34.5 C; slider, touch and chords worked. The 50 Hz poll is a no-regression idle-rate change, not a UI-speed win.

### Completion criteria {#cpu-completion}

- All eight cores start, take timer interrupts and IPIs, and run at the requested frequency rows.

### Current limits {#cpu-limits}

- No idle states, DCVS, thermal mitigation or CPU hotplug; the cores stay at the top rows.

### Next action {#cpu-next_action}

- Keep the early clock, pcore preference and 50 Hz button poll. The remaining CPU item is the eMMC spin, which needs a separate storage branch. Edge is deferred because core placement made no UI difference; the UI bottleneck is the GPU-less renderer/CPU copy.

### Evidence {#cpu-evidence}

- `device`: [PASS: eight cores running; mhz2=1804 x4 / 2015-2016 x4 after the frequency write; three TSENS sensors near 37.6 C.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/hardware.md)
  Command: <code>owner boot of the S5z36 measurement image with armcpu-clock-probe=1 and gta4l-cpufreq=1</code>. Revision: `0ae96f7fd6e06625eed12bb66f081c074df7901c`.
- `device`: [PASS: c=15701/13185/11425/49627/51315/44638/53299 shows the A73 majority, ready=111 vs 130 on v3; no early panic and the slider worked. Lock/wake was not exercised on this boot.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/cpu-scheduling-audit.md)
  Command: <code>owner boot of the pcore-preference image 8446635b (kernel f5b6aca4, payload 436d9f0c) with gta4l-deadline=480</code>. Revision: `0176c570ba080a9b1cb9ffbbf1a20242a266e6e6`.
- `device`: [PASS: up=508 ready=126, c=26391/14239/11560/46253/42257/43915/44368, pp=2/3/1/1/4/1 and 34.5 C; slider, touch and chords worked. No UI-speed change claimed.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/cpu-scheduling-audit.md)
  Command: <code>owner boot of the 50 Hz button-poll image 4475a193 (kernel 5157c4e9, payload 01d8fc16) with gta4l-deadline=480</code>. Revision: `351d216660e0eee906439e091a91a990498d7054`.
- `device`: [PASS: cf=7/2995,8/2995, mhz2=1804/1804/1804/1804/2015/2015/2015/2015, ready=107; the pre-autoconf attempt was ready=250 with cf=-3.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/cpu-scheduling-audit.md)
  Command: <code>owner boot of the after-autoconf image 4693fd07 (kernel fbfec805, payload 5b577005) with gta4l-deadline=480</code>. Revision: `c8974b2a1aeec324c84b11d4a38fcb9dd04f18ba`.

## Memory and DMA {#memory}

`device-verified`

### Hardware and dependencies {#memory-inputs}

- Stock FDT memory map \(read in TWRP\): banks 0x40000000+0x3e580000, 0x80000000+0x20000000 and 0xa0000000+0x60000000; firmware reserved-memory nodes.

### Configuration {#memory-configuration}

- dts/gta4l.dts memory@40000000 reg = &lt;0 0x40000000 0 0xc0000000&gt;; board.toml payload dram\_size=0xC0000000 and payload.adt owned\_memory\_size=0x80000000 \(2 GiB DarwinBoot window at 0x80000000\).

### Procedure {#memory-procedure}

- Compare the live banks, the ADT span and the firmware reservations \(docs/memory-map.md\) before changing the window.

### Development findings {#memory-findings}

- The ADT generator needs one memory range, so the ADT spans 0x40000000+0xC0000000 while DarwinBoot allocates its 2 GiB window from the free banks.
- 32-bit ADMA2 for eMMC reads works from the kernel allocation with an SMMU bypass check.

### Completion criteria {#memory-completion}

- Every handoff region is accounted for and each enabled DMA engine accesses its allocated range.

### Current limits {#memory-limits}

- The runtime UEFI memory map has not been captured on the tablet; the window is derived statically.

### Next action {#memory-next_action}

- Capture DarwinBoot's memory rows on the next diagnostic image that changes memory use.

### Evidence {#memory-evidence}

- `device`: [PASS: the kernel, payload, RAM Data seed and eMMC DMA run inside the documented map through SpringBoard.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/memory-map.md)
  Command: <code>owner boot of the T3a BOOT image 12983f9f</code>. Revision: `d6eb9a76ee71dccf3fac7f8eaadf23a9518f3683`.

## Storage and root {#storage}

`device-verified`

Components: `RamBlock`, `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- eMMC on SDHC1 \(sdhci at 0x4744000\), SDHCI v5, GCC SDCC1 clocks, rails retained from the bootloader \(PM6125 L11/L24\).
- Userdata LBA 0xe7fc00-0x3a3dfde \(512-byte sectors\) holds a SHNGROOT version-2 image: OS and Cryptex1,SystemOS windows plus OS.vroot and SystemOS.vroot VerifiedRoot tables signed with the owner key.

### Configuration {#storage-configuration}

- board.toml \[userdata\] windows and objects; diagnostic personality emmc-block-3-root-data: gta4l-emmc-block=3 gta4l-emmc-windows=1 gta4l-emmc-verify=1 gta4l-emmc-dma=1 gta4l-emmc-root=1; gta4l-emmc-runcache=0.
- The block adapter's 190-slot IOBlockStorageDevice vtable is bound from a QEMU storage-ABI audit of the previous kernel \(GTA4L\_STORAGE\_ABI\_DIR\).

### Procedure {#storage-procedure}

- Build the userdata image \(./unixnu build userdata\) and the window policies \(scripts/build-gta4l-window-policies.py\), install userdata once, then boot BOOT images that verify every window block \(docs/storage.md, docs/flashing.md\).

### Development findings {#storage-findings}

- A scratch-only path saves, writes, verifies, restores and re-verifies one 4 KiB page at absolute LBA 0x03000000 plus its neighbours; it refuses unless both GPT copies and the card cache state pass, and it does not mount Data. The first hardware run stopped in the pattern-write loop \(rc=1 st=10, no sectors confirmed\). The read-only close-out found sector 0 exactly equal to the intended pattern \(128/128 words\), with sectors 1-7 and both guard runs zero and BOOT/RECOVERY/EFS/sec\_efs/vroots unchanged: the CMD24 data phase committed and the failure was in completion, not transfer. An owner-approved one-sector restore returned LBA 0x03000000 to zeros and re-verified the page, guards and protected hashes. A second run with the R1/live-FIFO ordering completed the first five sectors exactly \(sok=5\) and timed out on the sixth \(data timeout, BWR latched, no TC, no SDHCI error\); the failed sector read back all zero, so it never reached media. An approved 4 KiB restore returned the page to zeros and re-verified the page, guards and protected hashes. A third run reached the card-status phase with all 128 words fed on the fourth sector, then CMD13 timed out \(-7\); the close-out found four sectors exactly patterned, including that fourth sector, so the write committed and only the status command was lost. The scratch path now retries up to three consecutive CMD13 command timeouts inside the existing poll budget, reports attempts/timeouts, and never retries CMD24 or accepts a stale response. The failing phase \(command/feed/completion/status\) and the number of buffer words queued are reported. The scratch round trip then passed on hardware: rc=0, sok=16, pw/pr/rw/rr/gd=1, t13a=19 and t13t=3. All eight pattern and eight restore sector writes were confirmed, three CMD13 timeouts were recovered without replaying CMD24, and the independent TWRP close-out found the page and both guard pages zero with BOOT/RECOVERY/EFS/sec\_efs/vroots unchanged. This qualifies one 4 KiB page round trip, not persistent Data or power-loss durability. A host simulation of the v1 PersistOverlay contract confirmed that a torn overwrite of an already-present page was not detectable: the bitmap bit stayed set and resume loaded a half-old/half-new page. The v2 double-buffer is implemented on the public gta4lunix/RamBlock fork branch persist/v2-double-buffer at 63f56f5 \(no PR to UniXNU\): two commit records per page in separate halves and two page slots; host tests pass torn page, torn record and cross-page cases. It is now hardware-qualified for the tested 1 GiB extent; the larger extent still needs its own migration and approval, so persistent Data remains off by default.
- The opt-in persistent Data store is hardware-qualified for the tested 1 GiB seed: initialization \(mode 2\) and resume \(mode 3\) worked; a 4 KiB APFS canary survived across boots; a single missing record copy was repaired; deterministic cuts after a page-slot write and after a record write for an existing page recovered; and after one owner forced reset the verifier reported cn=2/0, with the final read-only audit finding epoch 1 unchanged, 143,168 committed pages all with two valid copies and no ties, all 140,648 baseline pages retained, the original canary matching, and BOOT plus tail, both GPT copies, RECOVERY, EFS, sec\_efs, the manifest and the full padded SHNGROOT intact. The stress page advanced and its content no longer matched the stress pattern; the verifier checked the original canary, not the stress file. Record sequences are not a count of completed fsync calls. This does not qualify physical power-loss durability, torn 4 KiB media writes, repeated interruption, stale-slot fallback, or an interruption between both records for a first-ever page.
- The CMD24 path now checks R1 before the first buffer word and waits for live SDHCI Buffer Write Enable before every word, matching the Linux PIO order; the CMD19 bus-test path keeps its prior timeout behaviour.
- Both modes read EXT\_CSD and log the cache-control bit and size; write mode refuses unless the control bit is clear.
- The store refuses to open unless both GPT copies validate and exactly one userdata entry matches the board range; the survey and write modes share that gate.
- The store policy object is compiled into libGta4lEmmcBlock.a and links into the prelinked kernel; the six callbacks, the CMD24 transport and the policy symbols are present in host-built kernel 367b61e3 \(not booted\); the GPT gate and the survey cache report are included.
- The window-size inversion is a pure policy function with its own host cases; the store logs mode, block count and first LBA, and the root summary carries the armed mode as st=.
- RamBlock persistence callbacks are implemented behind gta4l-data-persist: 1 surveys read-only, 2 explicitly initializes only a fully zero 4 KiB header block \(valid, damaged, other-seed and foreign metadata are refused\), 3 resumes only a header valid for the exact seed digest and page count; both write modes require EXT\_CSD cache disabled and read and classify the 4 KiB header before arming, and resume refuses sheng-data-reset. 0 is the default; the scratch transport and modes 2 and 3 for the tested 1 GiB extent are hardware-qualified.
- A dedicated single-sector CMD24/PIO media write exists with an R1 check and a CMD13 TRAN + READY\_FOR\_DATA confirmation; it is not reachable until the RamBlock callbacks and cache check are enabled.
- The v2 writable Data interval is fixed below a 1024 MiB tail reserve and a 4 MiB guard: 526,337 4 KiB blocks for the 1 GiB seed, two page slots plus two commit records per page, LBA 54,763,472-58,974,167 on the reference geometry \(about 2.008 GiB\). The scratch page at 0x03000000 stays below it. UniXNU commit f7c2a16 \(local, not pushed\) pins both components.toml and the submodule gitlink to the public gta4lunix/RamBlock fork branch persist/v2-double-buffer at 63f56f5dd467e16eed92019fad67b7d7bb48e03e, so a clean build in this workspace resolves the v2 overlay. No PR to UniXNU was opened; an external clean build needs the owner to publish that UniXNU pin and keep the fork branch. The first initialization image \(e16f3035, kernel 54d0e512\) panicked before any store write with an invalid kernel stack pointer: attachStore held 8,336 bytes, storeOpen 4,848 and storeVerifyGpt 1,168 of the 16 KiB kernel stack. The pre-flight stack gate had misparsed an lsl \#12 frame adjustment; it now applies the shift and bounds the whole Data mount chain. The read-only close-out hashed the complete 2.008 GiB extent as zero, with BOOT and its tail, both GPT copies, RECOVERY, EFS, sec\_efs, the manifest, both vroots and the scratch page and guards unchanged. RamBlock 614b4ff keeps the page buffers off the stack and makes attach fail closed by leaving Data unpublished on refusal; mode 3 now resumes direct. The v2 kernel 42687547a9b3320e929eecaf8230eefaaead89d3b4eb6988af97825cc18b28a3 \(RamBlock 614b4ff\) passes the stack gate and the storage-ABI audit in out/gta4l/storage-abi-v2-stackfix and is not booted. Host gates for the stack fix: store policy pass, core 237 scenarios/142 mutations and block 47 scenarios/35 mutation controls. The approved initialization image 0d25c914296a009fa61ac1157e012f1c6cd1d17e782c1277ef4bbe1fc876e865 \(payload 633a52c9\) was written once to BOOT; full p69 45be512f3bbddb57d63e9adc075aaeb999d07f1b2927b45a6aa69875541ecaa9 matched the image plus unchanged tail, and RECOVERY, EFS, sec\_efs, the manifest and both vroots matched. The initialization boot left 56,049 committed pages at epoch 1; the expanded seed is unchanged and the persisted APFS container and volume superblock pages are among the committed set, so a resume must read persisted metadata. The separate resume-only image 819fa6591c84abe0083edbb893c531c44aa74fee1b2eac28a61c045f25edb901 \(payload 76ce66f26282a3b5, mode 3\) was written once to BOOT; full p69 06e11606cc782db808aefd96b57349cd1378a82155b984cd5ce21d4d6c5b8de2 matched the image plus unchanged tail, and the same protected regions matched. It is not booted; the owner starts the single boot. The private pre-canary baseline holds all 89,563 committed pages and 94,640 nonzero slot blocks with no nonzero slot for an uncommitted page. An opt-in APFS canary patch writes one fixed 4 KiB file under /private/var/db after the Data mount and before launchd \(gta4l-data-canary=1\) or reads it \(2\), appending cn=state/errno only when armed. Kernel 12d2f58317540113240f99484667170eb2dfd9af8b passes the stack gate and the storage-ABI audit out/gta4l/storage-abi-v2-canary. The canary-write image 7ab3f840ccf5ddec326e0b6f57fa633c41967e9fdfa8c6aff8c9f5abd7a3d43d \(payload a6e37605, mode 3\) was written once to BOOT; full p69 18569d0bf879dac6fc94ec543b67042c44d6e2181bfd524b84744b4b249a428b matched the image plus unchanged tail, and the same protected regions matched. The canary-write boot reported cn=1/0. The read-only close-out found the exact 4 KiB canary content \(SHA-256 0ce247882fe9dcd77aaeebd33e1014a066e10b3b12acde302acf913db5369d10\) in page slot 19, kept all 89,563 baseline pages, grew to 136,481 committed pages with 0 missing, and matched the full padded SHNGROOT. The read-only verifier hashes all 4,096 bytes, uses a 300 s fallback and cannot create the file. Kernel cc8a5ce41678032914e3ba78f26d634845f345c199bacf767fb9b49e17d20c28 passes the stack gate and the storage-ABI audit out/gta4l/storage-abi-v2-canary-check. The verifier image c4356257e175872ad01be3c69db902d1784d1ddd831bed0709c09740b1f15fdd \(payload 95227448, mode 3 plus gta4l-data-canary=2\) was written once to BOOT; full p69 d90e60fa8f555dc318ba164eb07c36726fa33cc2edcea7621dd271d389edb952 matched the image plus unchanged tail, and the same protected regions matched. The verifier boot reported cn=2/0. The final read-only audit matched the previously located canary page \(SHA-256 0ce247882fe9dcd77aaeebd33e1014a066e10b3b12acde302acf913db5369d10\) in its selected slot, kept all 89,563 pre-canary pages, and found 140,578 committed pages: one page \(145,742\) held only record copy 0 \(sequence 1, slot 0\), the other 140,577 held both copies, and no invalid records or conflicting ties were found. A fresh private backup of the 2.008 GiB extent holds 140,578 pages and has hash 819a896b84dd5b3b5bd1df2e757ef7d01b0c63730e806b98f27ca53da93ef2c6. BOOT and tail, both GPT copies, RECOVERY, EFS, sec\_efs, the manifest and both vroots, the scratch guards and the full padded SHNGROOT all matched. RamBlock 8235d2c restores the in-memory record when its media write fails so a live open cannot serve an uncommitted page, with host cases for a failed overwrite record and a new page whose second record write fails. RamBlock f0ac855 repairs a single valid record copy on a read-write open before serving reads, failing the open if the repair write fails; read-only opens make no writes. Host cases cover the repair and the read-only no-write rule. Kernel 6bf11cf9b0d8dca97c4e606e84c96b912744d4cab121ee6e5b733755a9484570 passes the stack gate and the storage-ABI audit out/gta4l/storage-abi-v2-repair. Page 145,742 still had one record copy before the repair boot. The fresh repair image da3e9502802eb86b925c646c6ae09dc0bf087d5c3e0a5714486c1de6dce4b481 \(payload 00e1f617, mode 3 plus gta4l-data-canary=2, kernel 6bf11cf9\) was written once to BOOT; full p69 91019e338a3f875b73586c6ef58cf81638c20e08f2f93acfa2e8977cabcce800 matched the image plus unchanged tail, and the same protected regions matched. The boot reported cn=2/0. Close-out found 140,648 committed pages, both copies for all 140,648 including page 145,742, and 0 missing or rolled back among the 140,578 pre-repair pages; the canary, BOOT and tail, protected partitions, scratch guards and full padded SHNGROOT matched. A fresh private post-repair backup holds 140,648 pages with hash 7bcf1fb08d1e071b0539eee9b72edd42e7e37a8709b0e1f569f0e3cd6651646a. No physical power-loss test has run. The deterministic first cut image e0df6952b87503a7ed8cad90ef969fd52780785d1daada4f0e2eef4fe93afade \(payload a57dfa13, kernel a13f42d4, mode 3, canary write, gta4l-store-cut=1\) was written once to BOOT; full p69 acae25f6dcfea920f2710ce5f44f46e477fbeeb838516ed50c6886257d4561a8 matched the image plus unchanged tail, and the same protected regions matched. The first boot of that image aborted with a data abort, not the intended marker: the hook dereferenced an uninitialized StoreOps owner after the page-slot write. The read-only audit found page 9 record unchanged \(sequence 4, slot 1\), selected slot 1 matched the 140,648-page backup, inactive slot 0 held exactly the canary content \(SHA-256 0ce247882fe9dcd77aaeebd33e1014a066e10b3b12acde302acf913db5369d10\), all 140,648 pages were retained, and the header, canary, BOOT and tail, protected regions, scratch guards and padded SHNGROOT matched. This is the intended page-boundary state but not a clean planned test. RamBlock 63f56f5 makes the StoreOps owner mandatory; kernel e68dd0ce passes the stack gate and the storage-ABI audit out/gta4l/storage-abi-v2-cutfix. The fixed page-boundary image 053ee168fdcd20fd9ddc0f76f517f7a41f5f4767a0ee7a98673945af419f1dd6 \(payload 956c4e63, kernel e68dd0ce\) was written once to BOOT; full p69 61b2a6733463fad21dd78335f5ccd9e8e3f806a35970141014fddba84c81e136 matched the image plus unchanged tail, and the same protected regions matched. The boot produced GTA4L-STORE-CUT mode=1 block=2067, the intended page-slot boundary. The read-only audit found page 9 record unchanged \(4,1\), selected slot 1 matching the 140,648-page backup, inactive slot 0 holding exactly the canary content, all 140,648 pages retained with no rollback, and the header, canary, BOOT and tail, protected regions, scratch guards and padded SHNGROOT matching. This qualifies the page-slot-before-record boundary for this test, not physical power-loss durability. The second cut image 5e8f2e97be52b775efdc7f39b5a51e740dee2f17ba76827ea2c838cbcb96f823 \(payload 31504012, kernel e68dd0ce, gta4l-store-cut=2\) was written once to BOOT; full p69 740993f123e19153cc5cfa3c948401c74594df64b06bcd06213c7dbf7ab01525 matched the image plus unchanged tail, and the same protected regions matched. The boot produced GTA4L-STORE-CUT mode=2 block=1. The audit found page 9 advanced from \(4,1\) to \(5,0\): copy 0 current, copy 1 still valid and old, slot 0 holding the canary, slot 1 the old page; page 0 also advanced from an earlier boot and kept both copies. No record copy was missing, all 140,648 pages remained, and the header, BOOT and tail, protected regions, scratch guards and padded SHNGROOT matched. This qualifies the record-copy boundary with one current and one old valid copy, not physical power-loss durability. A fresh private backup holds 140,648 pages with hash 9b8303d33f7b527001359d8d0d9d2ba183fde09505ba61fd8236d6f1bdeddb53. The stress image 4e602d0593eada5f2b94fdf9a2510cc8e4d3a79bb12598b3c404765e7f8d2275 \(payload d0c458c1, kernel bf85fd13, mode 3\) was written once; full p69 2be69f9ec85429d61237e03043128fbc1e6702965549fd39a97c6ae5c24f93e8 matched the image plus unchanged tail. The owner force-reset during the continuous stress loop. The read-only audit found 140,648 committed pages with no missing or rolled-back page: only page 380 changed, with both record copies valid \(sequences 21,893 and 21,892\), and its selected slot held the canary content. The original canary, epoch 1, BOOT and tail, protected regions, scratch guards and padded SHNGROOT matched. This qualifies forced-reset recovery during about 21,893 write+fsync cycles, not physical power loss or a torn 4 KiB block. The plain post-reset verifier 2bb9e370c30b38e6e969e572cc1fc20f4b830faea9e29ac71a08dbd36c704aa8 \(payload d355d2bd, kernel bf85fd13, mode 3 plus gta4l-data-canary=2\) was written once to BOOT; full p69 4aa05fb46a695477f5f380cae03254fc2f1b9734412c9d6dcf443d9f16e74292 matched the image plus unchanged tail, and the same protected regions matched. It was booted once and reported cn=2/0 with the expected diagnostic stop; the final read-only audit is recorded in the opt-in qualification finding. package/Gta4lEmmcStore.c authorizes only complete relative block ranges and the audit report never authorizes a media write; the single-sector CMD24 primitive is reachable only through the scratch diagnostic or the opt-in store.
- The userdata partition is 23,484,415,488 bytes; 31,268,536,320 bytes is the whole eMMC user area, not the partition.
- The default block device is read-only and returns kIOReturnNotWritable; CMD24 exists only behind the scratch diagnostic or the opt-in store, CMD25 is not implemented, and the CMD19 bus-test pattern is the only other data the core sends.
- JEDEC EXT\_CSD BUS\_WIDTH \(byte 183\) is write-only and value 4 is reserved, so a zero readback is not a refusal; width switches are verified with the bus test and restored on failure.
- The verified window read moves about 5.6 GB in 207 s \(27 MB/s\) through about 425,000 requests; the cost is per request \(0.49 ms per call\), not CPU or hashing.
- A four-slot verified-read run cache measured slower on hardware \(first frame 349 to 372 s\) and is off by default.
- The Data volume starts from a packed RAM seed whose UUID is bound in the defconfig; without gta4l-data-persist the volume is volatile, and modes 2 and 3 bind a persistent store to that exact seed and page count.
- The Phase 1 latency and fail-closed changes are in board 5848495 and RamBlock c6b7b69 \(fork\) and shipped in BOOT 518e8bc6 \(kernel 52263db3, payload 98e3a92e, p69 40aa6a8b\). The owner booted it once: iPadOS reached SpringBoard in 7 min 35 s, the UI stayed as slow as before until about 8 min after boot, then became noticeably faster but still below the volatile seed. A read-only TWRP audit found 264,786 committed pages each with two valid records, 496 new and 30,756 advanced since the previous audit, 0 regressed, 0 missing, the page 9 canary intact at its selected slot, and BOOT, RECOVERY, EFS, sec\_efs, both GPT copies, the manifest, both vroots, the full padded SHNGROOT and the epoch 1 header unchanged. The boot made 45,040 commits to 31,252 pages. The guard gap, the tail reserve and the other partitions were not checked, and the session lengths are unknown, so the two boots' commit counts are not a rate comparison. package/Gta4lEmmc.c tracks the programmed card clock in host.clock\_hz and runs the 40 us low-clock settle only at 400 kHz, so the operational HS data path no longer pays it on every CMD17/CMD18/CMD24. gta4l\_emmc\_wait\_tran polls with a 32 us to 32 ms backoff under an elapsed-time budget \(GTA4L\_EMMC\_CMD\_TIMEOUT\_US\) instead of ten fixed 1 ms attempts, which is what turned a nominal 1 s status budget into about 10 ms. A failed CMD24/CMD17/CMD18 sends CMD12 when DAT is inhibited, resets the CMD and DAT circuits with the existing bounded reset wait and polls CMD13 back to TRAN without replaying the transfer; a failed store write still latches closed. The per-word Buffer Write Enable check is deliberately retained because the host FIFO-stall scenario models a mid-block BWR latch. package/Gta4lEmmcBlock.cpp releases the controller gate between 4 KiB store blocks so verified-root reads can interleave with a Data write, and the legacy scratch diagnostic is retired unconditionally: its LBA 0x03000000 is inside the 6 GiB store, the old native\_ram\_block\_bytes guard could read 0 before RamBlock started, and the boot argument is now logged and ignored instead of returning before the windows are published. RamBlock refuses mode 1 on a &gt;2 GiB seed instead of dereferencing the null sparse page array, and PersistOverlay::writeRun no longer re-reads the 4 KiB record block already held in records, removing eight single-sector CMD17s per committed page.
- Phase 0 boot instrumentation and two transport tests are implemented, host-tested and booted; results are in the Phase 0 finding below. package/Gta4lEmmcBlock.cpp accumulates store read/write calls and blocks, per-sector CMD24 count/total/max, controller-gate wait and hold total/max and store-open time; RamBlock adds gate wait/hold total/max and request bytes. The report thread, after publishing the windows, samples every gta4l-emmc-stats-interval=SECONDS \(default 30\) into a 16-line ring when gta4l-emmc-stats=SECONDS is present, then panics with it, so one photographed screen shows the boot over time instead of a single end state. The test images use 60 s and 1000 s. The first build put the sampler in a separate kernel thread; that thread never fired on hardware \(kernel 85b48c84, mode-0 BOOT c8ed02ee\), so the sampler moved onto the report thread, the same path the scratch and deadline images already panic from. The transport harness adds write-sector-cmd13-slow-ready, where the card is ready only after 20 polls \(the old ten-attempt bound failed it\), and write-sector-recover-crc, where a failed CMD24 latches CMD and DAT inhibit and recovery must reset both before a following read succeeds; the suite is 239 scenarios/142 mutation controls. The block suite is 47 scenarios/35 mutation controls. The block archive import check exempts the five new RamBlock counter symbols because RamBlock is linked into the kernel being built, after the archive. The rebuilt images come from kernel b2967216: 1 GiB volatile mode 0 \(BOOT 2f8fb25d, payload 335277d8\) and 6 GiB persistent mode 3 \(BOOT c7ea39d0, payload 8777b5a2\), both 29/29 at rung t2-touch.
- L5 sector-granular record writes are implemented, host-tested and booted; the hardware result is in the L5 and Display Zoom finding below. PersistOverlay::writeRun writes only the 512-byte sector holding the changed 16-byte commit record through a new Ops::writeSector; the page slot is still written first and every media write remains a single-sector CMD24, so the on-disk format is unchanged. The adapter's native\_ufs\_store\_write\_sector checks the 4 KiB block extent, then the documented second bound check gta4l\_emmc\_store\_sector immediately before the command, times the CMD24 for the stats ring and latches the store closed on failure; the store-cut hook still fires after a record-sector write. An overwrite commit drops from 16 to 9 CMD24 and a first-ever page from 24 to 10. Host: persist and direct pass, including a torn 512-byte record-sector case that must serve a whole old or new page; block is 47 scenarios/35 mutation controls; the transport suite is unchanged.
- The installed 6 GiB v2 store booted once into iPadOS: BOOT 7b02ca8d, payload 6f138bfc, kernel 52ad5d60, owned\_memory\_size 0x7c000000. Settings reported about 7 GB total and 3.18 GB free, which is the 6,442,450,944-byte APFS container the seed presents, not the 23.5 GB userdata partition; the partition holds the 9.5 GB padded root image and the 12.05 GiB store, and a 22 GB Data volume would need about 44 GB of page slots at two 4 KiB slots per page. The read-only post-boot audit with userdata unmounted found the header unchanged at epoch 1 \(e2a11fdd\), 264,290 committed pages each with two valid record copies, 38,909 low pages advanced, 2,146 new pages at 1376256..1508489, 0 regressed, 0 missing and 0 invalid records, the migrated canary 0ce24788, both GPT copies, BOOT p69 b9267576, RECOVERY 14e11370, EFS 51fa824c, sec\_efs 3a265d58 and the full padded SHNGROOT ae6e18e7 unchanged. One boot committed 78,044 writes to 41,055 distinct pages. This qualifies the 6 GiB extent for layout and durability, not for performance: iPadOS is unusably slow because every 4 KiB update writes a page slot, re-reads and rewrites a whole 4 KiB record block, and issues single-sector CMD24/PIO with a fixed 1 ms CMD13 poll per sector, all under one RamBlock lock and the shared controller gate. The slowdown began with the first 1 GiB write-enabled boot and is not caused by the 6 GiB expansion.
- The Phase 0 stats ring \(BOOT 00686e20, kernel b2967216, p69 77a875e1\) and the L5 record-sector image \(9c8d28cb, kernel cd68c34c, p69 74ac7aab\) measured the persistent store on hardware. The mode-0 1 GiB baseline 2f8fb25d reached the lock screen at 5 min 30 s with the store untouched. Mode 3 at 6 GiB reached it at 6-7 min; at t=900 it had 81,602 page-slot writes and 652,808 CMD24 at 0.544 ms each, a 20.2 s longest RamBlock lock hold, about 18 s of store-open controller time, 46,438 commits and 191 new pages. L5 cut an overwrite from 16 to 9 CMD24 and a new page from 24 to 10: at t=900 exactly 341,304 = 8 x 37,043 + 44,960, 5.08 ms of write-call time per commit, 8.5 s longest hold; the audit found 275,300 pages, 37,686 commits and 7,917 new pages, all records valid and protected regions unchanged. A 12-row 90 s ring is clipped on screen; later stats boots use at most 10 rows.
- Neither L5 boot reached the UI, and an old-kernel A/B \(00686e20, kernel b2967216\) on the same Data state also failed \(34,304 commits, 11,359 new pages\). A read-only 2.35 GB slot pull reconstructed the 6 GiB image; fsck\_apfs -n passed clean, and the mounted launchd log showed SpringBoard and backboardd alive. A gta4l-deadline=600 boot \(761d41b0, kernel cd68c34c, p69 4bc8f978\) reported SpringBoard and backboardd idle in port-set receive and 14,895 swap validations with 0 accepted and 0 frames. The cause was Display Zoom saved as canvas\_width=1536, canvas\_height=2048 in mobile/Library/Preferences/com.apple.iokit.IOMobileGraphicsFamily.plist \(power log canvasRatio 1.31072\); NativeLegacyDisplay::validateSwap accepts only full-screen 1200x2000 frames. A 58-page, 10-record-sector store patch deleted the plist; its first slot pass omitted skip= and was caught in readback before any boot, then corrected. The same image then reached the lock screen in 5 min 50 s; the post-boot audit found 299,585 pages, 28,691 commits \(7,288 new\), all records valid, canary and protected regions unchanged.
- The daily L5 BOOT image e2ee0473 \(payload 53fd7f08, kernel cd68c34c, p69 62439e09\) carries gta4l-data-persist=3 only, with no deadline, stats ring or sample argument. It passed the 29-gate preflight at rung t2-touch against the exact-kernel storage-ABI audit storage-abi-l5 and was written once to BOOT with full readback; the tail and the protected regions are unchanged. Not booted.
- The follow-up L5 fix image 60d515b4 \(payload 3f662849, kernel 7334f61e, p69 a178c431\) adds R1/ADMA error recovery, scopes the 10 s write-busy budget to media writes only, re-reads NORMAL\_INT\_STATUS before the transfer-complete check in both data paths, adds the sector bound check to 4 KiB page-slot writes, logs EXT\_CSD\[196,166,167,222\] at store open, and requires native\_ufs\_store\_write\_sector before a store attaches \(RamBlock a9d2df0\). It passed the 29-gate preflight against storage-abi-fix1 and was written once to BOOT with full readback; the tail and protected regions are unchanged. The owner booted it: lock screen in 5 min 16 s. Its read-only audit found 304,900 pages with 25,940 commits and 5,315 new pages from that boot, all records valid, no regressed or missing pages, and BOOT, GPT, RECOVERY, EFS, sec\_efs, the manifest, both vroots and the padded SHNGROOT unchanged.
- The L5 host crash model cuts the store medium after every 512-byte sector write of an overwrite \(9 cuts\), a first-ever page \(10\) and a three-page run \(28\); every reopen served each touched page wholly old or wholly new, and a first-ever page was either absent or complete. On hardware, mode 2 covered the record boundary \(one new and one old valid copy\) and the 1 GiB open-time repair of a single-copy page. The first-ever-page copy-0-only cut was not produced because the canary rewrite lands on an existing page and the cut is armed only during that write; the mode-3 hook is present and inert unless armed.
- L3 batches store reads: RamBlock c44bc65 reads the 12,288-block record area in 8-block runs at open \(1,536 calls instead of 12,288\) and merges adjacent selected slots in readRun, and the board storeRead uses CMD18 in 32 KiB batches. The measurement image c384d64d \(payload 46452029, kernel d7160e13, p69 91e6005f\) reached the lock screen; at t=90 sr=1,669 calls for sb=12,421 blocks, 10,752 calls below blocks, exactly the open reads now served in batches. At t=900 c24=329,270 averaged 0.554 ms with a 107 ms maximum, so writes were unchanged. The stats op field times only the controller storeOpen \(10,685 us\), not the record scan, so this image does not measure store-open duration. The post-boot audit found 312,723 pages, all with two valid record copies, no bad CRCs and no regressed or missing pages; 123,074 sequence advances since the post-patch snapshot, +68,443 and +7,823 pages across the two boots since the 304,900-page audit. The store-cut boot rewrote the canary page to sequence 2 slot 1 with exactly the deterministic fill for the 6 GiB seed hash b4a50481, replacing the 1 GiB hash 6533d83e, so the earlier fixed canary hash no longer applies.
- P3 releases the RamBlock lock between Data page commits \(RamBlock 5981335\): a write holds it for one page, a read for eight pages, and each window revalidates the volume and the write latch. The measurement image ecd3c80c \(payload 7f52f216, kernel 1f616c5c, p69 b3544d24\) reached the lock screen. At t=900 the longest single lock hold fell from 10.22 s to 442 ms while cumulative wait rose from 228 s to 431 s; the mean media write command stayed 0.553 ms \(326,206 commands, 109 ms maximum\), and at t=90 store read calls were 1,691 for 12,443 blocks, the same 10,752-call saving as L3. The owner reported a smoother UI with intermittent hangs; their duration and frequency are unrecorded. The read-only audit found 312,924 pages, all with two valid record copies, no bad CRCs and no regressed or missing pages; 210,128 sequence advances since the post-patch snapshot, +87,054 across the two P3 boots, and the canary page 9 sequence 2 slot 1 still matches the deterministic fill for the 6 GiB seed hash. BOOT, GPT, RECOVERY, EFS, sec\_efs, the manifest, both vroots, the padded SHNGROOT and the store header are unchanged.
- P4 writes a 4 KiB page slot with one CMD23 SET\_BLOCK\_COUNT and one CMD25 WRITE\_MULTIPLE\_BLOCK data phase; record commits stay single-sector CMD24, and a CMD23 refusal sends no data and falls back to CMD24. The first image 6fdad9ad \(payload 4493d4fd, kernel 9a235b89, p69 b28bf09a\) also enabled gta4l-store-verify=1, which reads every slot back and compares it before its record commits. At t=900 with 36,138 slot writes \(P3: 36,242\), media commands fell from 326,206 to 77,026 and command time from 180.5 s to 87.2 s; the maximum command rose from 109 ms to 124 ms and the longest RamBlock hold fell from 442 ms to 247 ms. 77,026 = 36,138 CMD25 slots + 40,888 record-sector CMD24s; CMD23 is not counted separately and the readback is not in cus, so this is not an end-to-end 2x claim. Writes continued through the last sample, meaning every readback compare passed. The audit found 319,488 pages all with two valid records, 0 bad CRCs and 0 regressed or missing; 285,644 sequence advances since the post-patch snapshot, +75,516 for this boot; the canary page and protected regions matched. The host suite covers CMD23/CMD25 success, refusal and data CRC \(242 scenarios, 142 mutation controls\).
- P2a \(image 266954c5, payload 5f640229, kernel 803ed9f4, p69 f4d54da0\) drops gta4l-store-verify and adds EXT\_CSD plus verified-root counters to the stats header. The owner measured 4 min 27 s to the lock screen, 30 s faster than the P4 verify boot, with 36,240 slot writes vs 36,138. At t=900 cw=75,044, cus=86.4 s, cmx=129 ms, lmx=233 ms; cumulative controller-gate hold fell from 173.5 s to 124.2 s. The header reported dt=0x57 \(DDR52 capability bit set\), wrp=0x20, wrs=0x31, rws=1, vr=303,549 verified-root calls, vs=1,151,288 4 KiB spans and vi=321,059 ms of verified-root I/O. Auto-CMD12 and cache trimming were not enabled, so this is their baseline. Audit: 322,078 pages all with two valid records, 0 bad CRCs and 0 regressed or missing; 322,096 sequence advances since the post-patch snapshot \(+36,452 this boot\); canary and protected regions unchanged. Auto-CMD12 on the ADMA path is implemented and host-tested but not yet built or booted.
- Auto-CMD12 on ADMA reads \(board fb3fa9a; image 1f8da172, payload c44b54ad, kernel 893250de, p69 a17af74f\) reached the lock screen in 4 min 30 s versus P2a's 4 min 27 s, not a meaningful boot-time change. The header kept similar request counts \(vr=305,120 vs 303,549; vs=1,147,158 vs 1,151,288\) but vi fell from 321,059 ms to 297,041 ms, 7.5% less verified-root I/O; one pair of boots with different workloads does not prove causation. At t=900 cw=69,160, cus=78.9 s, cmx=52 ms and lmx=87 ms. Audit: 325,566 pages all with two valid records, 0 bad CRCs and 0 regressed or missing; 355,239 sequence advances since the post-patch snapshot \(+33,143 this boot\); canary and protected regions unchanged. Board 83361ac trims production DMA cache maintenance to the transferred bytes; the comparison diagnostic still covers the canary. Image 725080bb \(payload 39ba3594, kernel c9c8e1fd, p69 6791c737\) reached the lock screen at 4:20 and the wallpaper at 4:40, 10 s earlier than Auto-CMD12 but within one-run noise; the stats screen was not captured. The audit found 330,028 pages all with two valid records, 0 bad CRCs and 0 regressed or missing; 391,980 sequence advances since the post-patch snapshot \(+36,741 this boot\); canary and protected regions unchanged.
- The latch and timing-header image 72a5cfb2 \(payload 3fdb1d9b, kernel d4a943b5, p69 9bc88d24\) reached the lock screen at 4 min 25 s and the wallpaper at 4 min 40 s, matching the cache-trim boot. The t=900 header read dt=87 wrp=20 wrs=31 rws=1 hs=1 clk=50000000 vr=301278 vs=1138019 vi=281823: verified-root I/O fell 12.2% below P2a and 5.1% below Auto-CMD12 with the same read path. Production timing is HS 8-bit 50 MHz SDR, not legacy 400 kHz: the diagnostic packaging appends gta4l-emmc-block=3, windows=1, verify=1, dma=1 and root=1, so the persistent-root boot takes the verified-windows start path, which runs the HS and 8-bit switches before storeOpen. DDR52 is therefore a delta on a qualified mode, not a missing init sequence. Board 1545766 adds it: CMD6 BUS\_WIDTH=6 at 50 MHz SDR, then HOST\_CONTROL2 UHS\_DDR50 and the 100 MHz RCG, then the EXT\_CSD readback as the first DDR data; any failure reverts to 50 MHz SDR 8-bit and a failed revert panics. The header prints bw= and ddr=. Image p3a \(b5fff8ba, payload e9326f99, kernel cc00ed0d, p69 028f3970\) panicked during startup with online=0 and the store never opened: EXT\_CSD byte 183 is write-only and its readback comparison failed before any switch. The audit found 351,540 pages all with two valid copies, 0 bad CRCs and 545,483 advances, identical to p2f, so that boot wrote nothing to Data. The fix removes the byte-183 comparison, proves the switch by a DDR EXT\_CSD transfer with matching read-only properties plus the HOST\_CONTROL2 and RCG readbacks, reports bw= from the driver state, makes DDR52 opt-in with gta4l-emmc-ddr52=1, and puts the stage results in the revert panic. Image p3b \(152f92ed, payload f3ce360a, kernel 9350f612, p69 6b488d69\) reached the stats panic at t=900 but every store field was zero \(dt=0 wrp=0 wrs=0 rws=0 hs=0 bw=0 ddr=0 clk=0\), sr/sw/cw=0 and wb=1.09 GB of RAM writes: the store never opened. Its verified-root counters show about 94.7 s for 265K calls, so the root path was not crawling; the large RAM write count is the refused Data-write path. Its audit found 545,483 advances, identical to p2f, so it wrote nothing to Data. p3d adds the sdhci-msm DDR config \(CORE\_DDR\_CONFIG POR 0x80040873, CORE\_DDR\_CAL\_EN\), a 128 KiB CMD18 DDR test with revert and SDR compare, and a mode capture before storeOpen; image p3d \(5fced8da, payload f7140b38, kernel 3c7217be, p69 b0e1e026\) panicked in the test cleanup: it freed the 128 KiB test buffer with IOFree instead of IOFreeAligned, and the kmem guard panicked after all three test steps had returned. Its audit found 545,483 advances, identical to p2f, so it wrote nothing to Data. p3e frees with IOFreeAligned, reports the first mismatched byte before panicking, and sets ddrt=1 in the header on a pass. Image p3e \(e08c1bc4, payload a5f36eb5, kernel ecb0c15a, p69 00d46b22\) was booted: lock screen 4:18, wallpaper about 35 s later. The t=900 header read hs=1 bw=2 ddr=0 ddrt=1 clk=50000000 vr=311861 vs=1161473 vi=333267, t=900 sw=58901 wbk=27254 cw=58901 cus=67974048 us. ddrt=1 confirms the 128 KiB DDR read matched SDR and the revert was clean; the store ran at SDR with verify on. The audit found 355,933 pages \(+4,393\), all with two valid copies, 0 bad CRCs, 0 regressed or missing, and +27,254 sequence advances, exactly wbk at t=900, so the latch held; canary and protected regions matched. This qualifies DDR reads and the switch, not the store at DDR. Image p3f \(d5a43600, payload 82d1e9b4, kernel ecb0c15a, p69 38c9b12b\) kept DDR active with verify on and was flashed with full readback and 94% battery. Its boot reached the t=900 stats panic with hs=1 bw=6 ddr=1 ddrt=0 clk=100000000; ddrt=0 is expected because =2 skips the bounded test. vr=261672 and vi about 96.5 s \(0.37 ms per call\) show DDR verified-root reads about 2.9x faster than p3e's 1.07 ms; no lock screen was reported. Every store field was zero \(sr/sw/cw/cus=op=0, dt=wrp=wrs=0\); rb=14962176 and wb=843186176 are RamBlock byte counters, not verified-root bytes or persistent writes. The read-only audit found record SHA-256 3c02906b, 355,933 pages all with two valid copies, 0 bad CRCs, 0 regressed or missing, and 572,737 sequence advances, identical to p3e, so this boot wrote nothing to Data; canary and protected regions matched. p3f and p3b shared a startup race, not a DDR data fault: native\_ufs\_store\_mode returned 0 until runWindows registered gta4l\_store\_owner after publishing the windows, so RamBlock skipped attachPublishes and published Data without the store, and a direct disk of this size refused every write with kIOReturnNotReady. DDR moved the Data mount ahead of the owner registration; at SDR the owner had been winning the race. The mode RamBlock saw was not sampled, so this is the leading explanation, not a direct observation. The fix reports the requested mode from the gta4l-data-persist argument before the owner exists and waits up to 60 s for the owner; a timeout refuses the open with owner timeout and leaves Data unpublished. The stats header now carries pm= \(requested mode\), ps= \(RamBlock persist state\), ow= \(owner registration ms\), at= \(first open ms\) and aw= \(owner wait ms\). This also closes the same fail-open path at SDR. The next image keeps DDR with gta4l-emmc-ddr52=2 and gta4l-store-verify=1.
- The read-only TWRP audit after 72a5cfb2 found 339,008 pages, all with two valid record copies, 0 bad CRCs and 0 regressed or missing; 450,179 sequence advances since the post-patch snapshot, +58,199 for this boot; canary page 9 sequence 2 slot 1 and every protected region matched. The latch is not yet proven: the increment is close to the t=900 store counters \(55,812 calls\) but the counter and record-sequence models are not 1:1, and the dwell time between the panic and power-off is unknown. A controlled dwell boot decides it.
- GopFramebuffer cb959c9 \(fork branch gta4l-s5z20\) stops the legacy display from presenting once the panic screen writes 0xC0FFEE11 0x5CEEDA7A into the scanout last row: kickOnce retires swaps without copying, so the compositor keeps running and the panic text stays on screen. Image p2e \(8654da4a, payload 0ce8f166, kernel 6946c405, p69 fb2efa06\) showed no panic screen after more than 15 minutes and the UI clock kept advancing; the audit found 347,969 pages \(+8,961\), all with two valid copies, 0 bad CRCs, 0 regressed or missing, +62,253 sequence advances, canary and protected regions intact. The marker lives inside the scanout, so a swap copy that started just before the marker write can wipe both it and the text; presenting then resumes. GopFramebuffer 3b7b9d7 \(UniXNU local pin b8d7cb0\) exports gta4l\_panic\_display\_request outside the scanout; the panic screen raises it before drawing and waits 500 ms for an in-flight copy, and the presenter checks it before starting a copy. The patcher requires the symbol, the added code leaves 33 bytes of the panic cave, and the formatter pin and fit check were updated. Image p2f \(52ab7121, payload ca0a5c2b, kernel 56c8291b, p69 8fb595f3\) was flashed with full readback and 95% battery. Its boot kept the stats screen up at t=900 \(header dt=87 hs=1 clk=50000000 vr=305529 vs=1147304 vi=306905; t=900 sw=69673 wbk=33051 wb=135376896\). After a 3-minute dwell the audit found 351,540 pages, all with two valid copies, 0 bad CRCs, 0 regressed or missing, and +33,051 sequence advances; the delta equals wbk exactly, where unlatched writes would have added about 6,600. The write latch and the display freeze are both verified. p2d's larger delta remains unexplained and is not used as latch evidence.
- The eMMC platform delay guard now detects a non-changing 19.2 MHz counter instead of a fixed iteration budget; the old cap false-fired on the faster early-clock cores. Poll timing is unchanged.
- The opt-in gta4l-log=1 window keeps the full XNU msgbuf on media in the last 4096 4 KiB blocks of userdata, inside the store's 1024 MiB tail reserve and above every block the Data store can name. Two alternating header slots carry a generation and a CRC32; data blocks carry the generation, a sequence number, the msgbuf offset of their first byte, the payload length and a payload CRC32. The writer refuses a window that leaves the reserve, reaches the padded root image or crosses the partition, requires both GPT copies and a cache-disabled card, flushes only new bytes every second through the gate-protected ADMA2 4 KiB slot path, keeps the newest bytes ending at msg\_bufx when msgbuf wraps, and latches itself closed on a write failure without touching the Data store. The flush thread ticks once a second, so a gta4l-deadline boot is complete up to the last second before the panic; the panic line itself stays screen-only because panic-context media I/O is not qualified. Host gates: the plan/ring/codec suite passes and detects five source mutations, and the synthetic 16 MiB window decodes to the expected text with one hole and one torn block reported. The release boot arguments do not enable the window. The first hardware boot wrote generation 1: 212 blocks, 233,528 bytes of real dmesg from 25.9 s to 513.0 s, 0 missing, 0 torn and 0 truncated blocks, with the start marker and deadline line; the decoder, manifest, both vroots, RECOVERY, EFS, sec\_efs and BOOT matched afterwards. The captured text starts at XNU's first line; the first timestamp counts UEFI and DarwinBoot time, not lost kernel log. XNU's 128 KiB msgbuf still bounds what the window can hold between reads, which is why the writer ticks every second. The store, its reserve and the log window no longer use a compiled-in userdata LBA: discoverUserdata\(\) validates both GPT copies, takes the single entry named userdata and requires it to end on the last usable sector, so one kernel serves the SM-T505N \(0xe7fc00\) and the SM-T500 \(0xe74000\) and any larger eMMC. The SM-T500 layout is confirmed from its read-only GPT; a 64 GB part and a 4 GB RAM unit remain unverified.
- 2026-12-18: scripts/check-gta4l-log-window.py was extended to gate both profiles: it requires gta4l-log=1 absent from the 17 release board command line and the 18 compiled defaults, accepts per-payload diagnostic arguments, and checks the 17 and 18 effective limits. 18.7.12 A/B and final boots \(Gen 137-141\) decoded generations 135-138 \(389/380/380/455 blocks, 220,773/224,087/222,295/236,854 B\) with 0 missing and 0 torn blocks.

### Completion criteria {#storage-completion}

- Read: GPT, windows and verified blocks are correct \(met\).
- Root: the verified OS volume mounts and launchd starts \(met\).
- Persistence: writes survive a reboot within the Data region \(met at 1 GiB and 6 GiB; APFS Data mounted, a 4 KiB canary survived multiple boots and one forced reset, and one real 6 GiB iPadOS boot committed 78,044 writes to 41,055 distinct pages with every page keeping two valid records\). Performance: the same L5 image booted in 5 min 50 s after the Display Zoom setting was removed, and the later fix image in 5 min 16 s, versus 5 min 30 s with volatile Data; these are different Data states, not a controlled comparison, and interactive smoothness has not been measured, so the performance target remains open pending the read-locking, CMD23/CMD25 and larger-request work.

### Current limits {#storage-limits}

- The persistent Data store is off by default. It is hardware-qualified for durability at 1 GiB and 6 GiB, but its performance is not qualified and is currently unusable for interactive use; physical power-loss durability, torn 4 KiB media writes, repeated interruption, stale-slot fallback and an interruption between both record writes for a first-ever page remain unqualified. No multi-block write, flush, TRIM, RPMB, CQE, ICE or HS200 tuning; HS200 needs the DLL/CDR setup and CMD21 tuning, not the CMD19 bus test.
- The kernel embeds the owner's window policies, so a userdata image signed with another key needs a matching kernel.
- The installed layout uses 9.5 GB for the padded root image and 12.05 GiB for the 6 GiB Data store inside the 23.5 GB userdata partition. Two 4 KiB slots per page make the store about twice the logical volume, so growing Data much beyond 6 GiB needs a different slot geometry or journal. The old 1 GiB store and the scratch LBA both lie inside the 6 GiB store and must not be used.
- Display Zoom must not be enabled while the persistence store holds Data: a saved canvas\_width=1536, canvas\_height=2048 made NativeLegacyDisplay::validateSwap reject every frame \(14,895 validations, 0 accepted\) until the setting was removed. Until the display driver scales non-native canvases or the port blocks the setting, the lock screen will not draw. L5 passes its host crash model at every sector boundary and the 1 GiB hardware record-boundary and repair cuts; the first-ever-page copy-0-only cut has not been produced on hardware, so the write path is not power-loss qualified.
- ADMA2 writes for the 4 KiB page slots are implemented in board 7a6fb19. The core adds a CMD23-bounded CMD25 ADMA2 write that validates the descriptor table and 32-bit range, captures the first fault, restores the PIO DMA select, and recovers without replay; a CMD23 refusal sends no data and returns NO\_CMD23 for the CMD24 fallback. The block adapter reuses its existing descriptor table and bounce buffer when gta4l-emmc-dma=1, cleans both before the kick, keeps record sectors on CMD24, and latches the store closed on any later failure so the record is not written. The stats header adds dw/dx attempt/failure counters. Host: core suite 250 scenarios/141 mutation controls covering success, descriptor fault, missing TC, length, CRC, R1 error and CMD23 refusal; the store integration scenario checks the captured slot and that a failed transfer blocks the record and all later writes. Image p4 \(BOOT 373d0450, payload 1b23655f, kernel 032e6e89, p69 903600cf\) runs SDR with DMA and verify on; it reached the lock screen at 4:35 with the wallpaper at the same time. The t=900 header read hs=1 bw=2 ddr=0 clk=50000000 pm=3 ps=2 aw=0 dw=27829 dx=0; every slot used ADMA2 and none failed, and cus fell from 68.0 s on p3e to 32.3 s. The read-only audit found 364,564 pages all with two valid records, +27,829 advances exactly wbk and dw, 633,351 cumulative, with the canary and protected regions unchanged. This qualifies ADMA2 writes at SDR with verify on, not power-loss durability or a boot-time gain.

### Next action {#storage-next_action}

- Next: make the canonical release produce the p8 image \(80 MiB payload, persistent-store arguments in board.toml, two-pass kernel, see the release boot-fit plan\); the q7 L6 decision is deferred until eMMC work resumes. The 64 KiB request change stays parked on p2-read64-wip. Each hardware step is a separate BOOT-only write with an owner-started boot.

### Evidence {#storage-evidence}

- `device`: [PASS: root published and the log window recorded GTA4L-EMMC GPT: userdata=15203328+45867999 slots=84 used=80; generation 2, 183 blocks, 0 missing, 0 torn; EFS, sec\_efs, RECOVERY, userdata manifest and both vroots unchanged.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/t500-audit.md)
  Command: <code>BOOT-only write of the userdata-by-GPT diagnostic (BOOT 4865027f, kernel 7ba54237) with full p69 readback, then owner boot and a read-only TWRP log pull</code>. Revision: `80080e66c4dc376f057f051b6b16171531ee6f1c`.
- `device`: [PASS: userdata 23,484,415,488 B, blocks 5,729,403..5,733,498 hash 9ca3e1e6 bit-for-bit with out/logs/2026-12-07-first-boot/log.bin \(212 blocks, 233,528 B, 0 missing, 0 torn\). ramoops attaches at 0x71300000 but console-ramoops-0 shows DRAM bit-rot after a cold power-cycle, so it is not a log store.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP re-audit of the first log window from a separate host</code>. Revision: `a30c31f174fdde22f4b484d1c3f67f8bbbc6edd1`.
- `device`: [PASS: generation 1 slot 1 first\_lba 61038552, 212 blocks, 233,528 bytes, 0 missing, 0 torn, 0 truncated, start marker and deadline=480; dmesg 25.969150..513.032914; window sha256 9ca3e1e6. BOOT p69 4e1543bd, manifest 3ddf4d4f, both vroots, RECOVERY, EFS and sec\_efs matched.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of the gta4l-log diagnostic (BOOT 1a34e7e6, kernel 6584abf1) and a read-only TWRP pull/decode</code>. Revision: `63d9d7788ee35be8c3e6f4e084d82ae2f710a38a`.
- `device`: [PASS: userdata 5,733,499 4 KiB blocks, store plan ends at block 5,471,355, window is blocks 5,729,403..5,733,498 \(258,048 blocks clear\); the 16 MiB window sha256 080acf35 and 0 nonzero bytes; manifest 3ddf4d4f, both vroots, EFS and sec\_efs matched.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP step 0 of the log window before any write</code>. Revision: `c343b0a9a79d363bbe12f4c683d9d1269a9aadf5`.
- `device`: [PASS: p69 9ceca7e7, protected regions and vroots matched. Audit record SHA-256 94a99019: 375,967 pages \(+2,620\) all two-copy, 0 single-copy/CRC/regressions, 992,366 cumulative advances \(+26,756\); chunked SHNGROOT and canary matched. No rk on this image. First boot of the one-command release image.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of the canonical release image 9703bb6a (package.sh, UniXNU 24593a9), then read-only TWRP audit</code>. Revision: `6fa36b86b39fa1573cd3d80f059325294b3d5afb`.
- `device`: [PASS: verified root mounted from the eMMC windows; vr=425648/1040119/206682/11051/4379 \(calls/lock/io/hash/copy ms\); storage errors 0.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of the S5z36 image with the emmc-block-3-root-data personality and the verified-read phase counters</code>. Revision: `0ae96f7fd6e06625eed12bb66f081c074df7901c`.
- `device`: [PASS: SpringBoard from the verified eMMC root; userdata manifest 3ddf4d4f and both vroot objects unchanged before and after the write.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/flashing.md)
  Command: <code>owner boot of the T3a BOOT image 12983f9f with the same personality</code>. Revision: `d6eb9a76ee71dccf3fac7f8eaadf23a9518f3683`.
- `device`: [PASS: cn=2/0, launchd reached, expected 300 s diagnostic stop; Data mounted and the original 4 KiB APFS canary matched after a forced reset.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of the post-reset verifier 2bb9e370 (mode 3, gta4l-data-canary=2)</code>. Revision: `f750ba7a846dea050ad368ef8f3b52513709563c`.
- `device`: [PASS: epoch 1 unchanged; 143,168 committed pages all with two valid records, 0 ties; all 140,648 baseline pages retained \(7,113 advanced, 2,520 new\); original canary matched; stress page advanced and differed; BOOT plus tail, both GPT copies, RECOVERY, EFS, sec\_efs, scratch guards and full padded SHNGROOT matched.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP close-out of the 2.008 GiB store extent with userdata unmounted</code>. Revision: `f426f7a07213a1703279fdd3c12b4dea6911d64b`.
- `host`: [PASS: 143,168 pages, 129,008 nonzero selected slots, 0 stray slots, extent SHA-256 e06fdf46 matched twice; reconstructed 1 GiB Data mounts read-only and the canary matches 0ce24788.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only store capture plus a second full device read; reconstruct seed+selected slots and mount on macOS</code>. Revision: `177909067bda2940d2f13fa84dfcd102cb81d98c`.
- `host`: [PASS: current Data grew to 6,442,450,944 bytes with fsck clean; 262,144 overlay records, 0 high-page records and 0 mismatches; BOOT 8eab7690, payload 6163ccd3, kernel 52ad5d60, audit 190 slots/181 bindings; complete 2.05 GiB install destination read back all zero. No device write performed.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>host grow of reconstructed Data, prepared v2 overlay, exact-kernel storage-ABI audit and 29-gate preflight</code>. Revision: `3b71e8dec71e3117bb1c0b179793edfd8fee98d7`.
- `device`: [PASS: header e2a11fdd, records 48187cf0, first-1 GiB slots 4f0d03ba, migrated canary 0ce24788, old store extent e06fdf46, both GPT copies, BOOT 4aa05fb4, RECOVERY/EFS/sec\_efs and full padded SHNGROOT ae6e18e7 unchanged.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>approved TWRP install of the prepared 6 GiB v2 store below the old store, header last, full readback and post-install audit</code>. Revision: `fdd8162a5c6810c6dc0053f2c8bec3b66704b153`.
- `device`: [PASS: full p69 1ccaff9d matched image plus unchanged tail; protected partitions and vroots unchanged; not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>one approved BOOT-only write of 8eab7690 with full p69, tail and protected readback</code>. Revision: `fdd8162a5c6810c6dc0053f2c8bec3b66704b153`.
- `device`: [FAIL before XNU: Out of Resources; the image used the board default owned\_memory\_size 0x7fe00000.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>first start of the 6 GiB BOOT image 8eab7690 at the UEFI boot menu</code>. Revision: `7d147a900d3b6cac53fe3c19280472bd82ff80a1`.
- `device`: [PASS: full p69 b9267576 matched image plus unchanged tail; protected partitions and vroots unchanged; not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>corrected BOOT-only write 7b02ca8d (owned_memory_size 0x7c000000) with full p69, tail and protected readback</code>. Revision: `7d147a900d3b6cac53fe3c19280472bd82ff80a1`.
- `device`: [PASS for layout and durability: iPadOS reached SpringBoard, Data mounted at the 6 GiB container \(about 7 GB total, 3.18 GB free\) and Settings reported the volume; the UI was unusably slow.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of 7b02ca8d with gta4l-data-persist=3</code>. Revision: `c9518fa1796e410d09308f62d1d761d89467f532`.
- `device`: [PASS: epoch 1 header e2a11fdd; 264,290 committed pages each with two valid records; 38,909 advanced, 2,146 new, 0 regressed/missing/invalid; canary 0ce24788; BOOT b9267576, RECOVERY, EFS, sec\_efs and full padded SHNGROOT ae6e18e7 unchanged; 78,044 commits to 41,055 distinct pages from one boot.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only post-boot TWRP audit of header, records, canary, GPT, BOOT and protected regions</code>. Revision: `c9518fa1796e410d09308f62d1d761d89467f532`.
- `host`: [PASS: kernel 52263db3, audit out/gta4l/storage-abi-phase1 \(190 slots, 181 bindings\), payload 98e3a92e, BOOT 518e8bc6 \(85,688,320 bytes, only the ramdisk differs from baseline b395e477\); preflight 29/29, not yet booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>Phase 1 kernel build, exact-kernel storage-ABI audit and 29-gate preflight at rung t2-touch</code>. Revision: `5848495660d1fb9e27ab1c462015c8c8bce4b503`.
- `device`: [PASS: pre p69 b9267576; post full p69 40aa6a8b matched the image plus unchanged tail; image 518e8bc6, kernel 52263db3; RECOVERY, EFS, sec\_efs, the manifest and both vroots unchanged; staging removed; not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>approved BOOT-only write of 518e8bc6 with full p69, tail and protected readback</code>. Revision: `5848495660d1fb9e27ab1c462015c8c8bce4b503`.
- `device`: [PASS boot, performance not met: iPadOS reached SpringBoard in 7 min 35 s; the UI was as slow as the previous boot until about 8 min after boot, then faster but still below the volatile seed.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of the Phase 1 image 518e8bc6 (mode 3, 6 GiB seed) with a stopwatch</code>. Revision: `e950422fc048aa66c30ed4c68b5c999477ca9c3f`.
- `device`: [PASS for the checked regions: 264,786 committed pages each with two valid records; 496 new, 30,756 advanced, 0 regressed/missing/invalid; page 9 canary intact; header, BOOT 40aa6a8b, RECOVERY, EFS, sec\_efs, manifest, both vroots and full padded SHNGROOT ae6e18e7 unchanged. The boot made 45,040 commits to 31,252 pages. Guard gap, tail reserve and other partitions not checked.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only post-boot TWRP audit of the 6 GiB store, canary, GPT, BOOT and protected regions</code>. Revision: `e950422fc048aa66c30ed4c68b5c999477ca9c3f`.
- `device`: [PASS: lock screen in 5 min 50 s; the old-kernel A/B reproduced no-UI \(34,304 commits, 11,359 new pages\); the reconstructed image passed fsck\_apfs -n; the deadline panic showed 14,895 rejected swaps and 0 frames; the post-patch audit advanced exactly 58 pages and the post-boot audit found 299,585 pages, 28,691 commits and 7,288 new pages with canary and protected regions intact.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of the deadline image 761d41b0 after a 58-page Data patch removed the Display Zoom canvas setting</code>. Revision: `b8130651f8b522387fe3c84a5a0bf22b82ef96fb`.
- `device`: [PASS: full p69 62439e09 matched the image plus unchanged tail; RECOVERY, EFS, sec\_efs, manifest and both vroots unchanged; not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>approved BOOT-only write of the daily L5 image e2ee0473</code>. Revision: `b8130651f8b522387fe3c84a5a0bf22b82ef96fb`.
- `device`: [PASS: full p69 a178c431 matched the image plus unchanged tail; RECOVERY, EFS, sec\_efs, manifest and both vroots unchanged. Owner boot: lock screen in 5 min 16 s; the read-only audit found 304,900 pages, 25,940 commits, 5,315 new pages, all records valid and no regressions.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>approved BOOT-only write of the fix image 60d515b4 (kernel 7334f61e) and its owner boot</code>. Revision: `cea6cd98c480a6d61a42c8aa5d3fb411309d8c4c`.
- `device`: [PASS: lock screen; at t=90 sr=1,669 calls and sb=12,421 blocks \(10,752 fewer calls than blocks\); at t=900 c24=329,270 at 0.554 ms mean and 107 ms max; op=10,685 us covers only the controller storeOpen.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>L3 measurement boot c384d64d with a 10x90 s stats ring</code>. Revision: `3989f46f0a94f0c5196267ed623312f35942713c`.
- `device`: [PASS: BOOT p69 91e6005f, GPT, RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT ae6e18e7 and header e2a11fdd unchanged; 312,723 pages all with two valid records, 0 bad CRCs, 0 regressed or missing; 123,074 sequence advances since the post-patch snapshot; canary page at sequence 2 slot 1 holds exactly the fill for the 6 GiB seed hash b4a50481.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit of the 6 GiB store after the store-cut and L3 boots</code>. Revision: `3989f46f0a94f0c5196267ed623312f35942713c`.
- `device`: [PASS: lock screen; at t=900 lmx=442,195 us \(was 10,220,763\), lw=431,315,437 us, media writes 326,206 at 0.553 ms mean and 109 ms max; at t=90 sr=1,691 calls for sb=12,443 blocks. UI reported smoother with intermittent hangs.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>P3 measurement boot ecd3c80c with a 10x90 s stats ring</code>. Revision: `42e63ea8c4ec6cf6fa280ced42b054d03a429331`.
- `device`: [PASS: BOOT p69 b3544d24, GPT, RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT ae6e18e7 and header e2a11fdd unchanged; 312,924 pages all with two valid records, 0 bad CRCs, 0 regressed or missing; 210,128 sequence advances since the post-patch snapshot; canary page 9 sequence 2 slot 1 matches the 6 GiB seed fill.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the two P3 boots</code>. Revision: `42e63ea8c4ec6cf6fa280ced42b054d03a429331`.
- `device`: [PASS: lock screen; at t=900 wbk=36,138, cw=77,026, cus=87.2 s, cmx=124,202 us, lmx=247,486 us; writes continued through the last sample.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>P4 CMD25 measurement boot 6fdad9ad with gta4l-store-verify=1 and a 10x90 s stats ring</code>. Revision: `8c6a707abdd063783d5efea47b362522f6924dbe`.
- `device`: [PASS: BOOT p69 b28bf09a, GPT, RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT ae6e18e7 and header e2a11fdd unchanged; 319,488 pages all with two valid records, 0 bad CRCs, 0 regressed or missing; 285,644 sequence advances since the post-patch snapshot; canary page 9 sequence 2 slot 1 matches the 6 GiB seed fill.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the P4 boot</code>. Revision: `8c6a707abdd063783d5efea47b362522f6924dbe`.
- `device`: [PASS: lock screen in 4 min 27 s \(P4 verify boot 4 min 57 s\); at t=900 cw=75,044, cus=86.4 s, lmx=233,292 us; header dt=0x57 wrp=0x20 wrs=0x31 rws=1 vr=303,549 vs=1,151,288 vi=321,059 ms.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>P2a verify-off measurement boot 266954c5 with the EXT_CSD and verified-root header</code>. Revision: `7a248878e0246e32fbb6394c3cee416c7d30b5a7`.
- `device`: [PASS: BOOT p69 f4d54da0, GPT, RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT ae6e18e7 and header e2a11fdd unchanged; 322,078 pages all with two valid records, 0 bad CRCs, 0 regressed or missing; 322,096 sequence advances since the post-patch snapshot; canary page 9 sequence 2 slot 1 matches the 6 GiB seed fill.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the P2a boot</code>. Revision: `7a248878e0246e32fbb6394c3cee416c7d30b5a7`.
- `device`: [PASS: lock screen in 4 min 30 s \(P2a 4 min 27 s\); header vr=305,120 vs=1,147,158 vi=297,041 ms vs P2a 303,549/1,151,288/321,059; at t=900 cw=69,160, cus=78.9 s, lmx=87,259 us.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>Auto-CMD12 measurement boot 1f8da172 with a 10x90 s stats ring</code>. Revision: `fb3fa9ac2b441aa461f391f1dc08de38f679e68e`.
- `device`: [PASS: BOOT p69 a17af74f, GPT, RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT ae6e18e7 and header e2a11fdd unchanged; 325,566 pages all with two valid records, 0 bad CRCs, 0 regressed or missing; 355,239 sequence advances since the post-patch snapshot; canary page 9 sequence 2 slot 1 matches the 6 GiB seed fill.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the Auto-CMD12 boot</code>. Revision: `fb3fa9ac2b441aa461f391f1dc08de38f679e68e`.
- `device`: [PASS: lock screen 4 min 25 s, wallpaper 4 min 40 s; header dt=87 wrp=20 wrs=31 rws=1 hs=1 clk=50000000 vr=301278 vs=1138019 vi=281823 \(12.2% below P2a, 5.1% below Auto-CMD12\); t=900 cw=sw=55812, cus=65099738 us, cmx=103872 us, lmx=308876 us; production timing confirmed HS 8-bit 50 MHz SDR.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>latch and timing-header boot 72a5cfb2 with a 10x90 s stats ring</code>. Revision: `8d6cf7d5ea73498463544e74568f2aa53b3c896e`.
- `device`: [PASS: 339,008 pages all with two valid record copies, 0 bad CRCs, 0 regressed or missing; 450,179 sequence advances since the post-patch snapshot, +58,199 for this boot; canary page 9 sequence 2 slot 1 and all protected regions matched. The write latch is not yet proven; a controlled dwell boot decides it.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the latch boot 72a5cfb2</code>. Revision: `8d6cf7d5ea73498463544e74568f2aa53b3c896e`.
- `device`: [PASS: 347,969 pages all with two valid record copies, 0 bad CRCs, 0 regressed or missing; 512,432 sequence advances since the post-patch snapshot, +62,253 for this boot; canary and protected regions matched. No panic screen appeared after 15+ minutes and the UI clock kept advancing.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the panic-freeze boot p2e</code>. Revision: `d6a613ae51c6e731a399c2ca6694287b33dc006e`.
- `device`: [PASS: BOOT 52ab7121, kernel 56c8291b, 95% battery, full readback; p69 8fb595f3 matches the image plus unchanged device tail; RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT and store header unchanged; owner boot pending.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>flash p2f (panic flag outside the scanout) once to BOOT</code>. Revision: `6048c9ab82bb6e6109c24bde0db2ba08dc155345`.
- `device`: [PASS: 351,540 pages all with two valid record copies, 0 bad CRCs, 0 regressed or missing; 545,483 sequence advances since the post-patch snapshot, +33,051 for this boot, exactly the t=900 wbk; canary and protected regions matched. The stats screen appeared at t=900 and stayed up for the 3-minute dwell, so the write latch and display freeze are verified.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the p2f latch dwell boot</code>. Revision: `6048c9ab82bb6e6109c24bde0db2ba08dc155345`.
- `device`: [PASS: BOOT b5fff8ba, kernel cc00ed0d, 100% battery, full readback; p69 028f3970 matches the image plus unchanged device tail; RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT and store header unchanged; owner boot pending.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>flash p3a (DDR52, first boot with store verify) once to BOOT</code>. Revision: `1545766aab429bf702e5339c584ad207ffe7c7ee`.
- `device`: [PASS: 351,540 pages all with two valid record copies, 0 bad CRCs, 0 regressed or missing; 545,483 sequence advances since the post-patch snapshot, identical to the p2f value, so this boot wrote nothing to Data; canary and protected regions matched. The store never opened because the DDR entry failed before any switch.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the p3a startup panic</code>. Revision: `adb43220817fb7a701797eda8373d0b86b2a91bb`.
- `device`: [PASS: BOOT 152f92ed, kernel 9350f612, 100% battery, full readback; p69 6b488d69 matches the image plus unchanged device tail; RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT and store header unchanged; owner boot pending.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>flash p3b (fixed DDR52, opt-in, store verify) once to BOOT</code>. Revision: `ed32a75532bcce0c63b9c469c89c5468934784d7`.
- `device`: [PASS: 351,540 pages all with two valid record copies, 0 bad CRCs, 0 regressed or missing; 545,483 sequence advances since the post-patch snapshot, identical to p2f, so this boot wrote nothing to Data; canary and protected regions matched. The store never opened; its verified-root counters show fast reads, so the earlier root-path-crawled reading was wrong and the failure matches the later store-owner race.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the p3b DDR boot</code>. Revision: `69bb50e118b5db294ba0dafd8c0298ddc06b225d`.
- `device`: [PASS: BOOT 5fced8da, kernel 3c7217be, 100% battery, full readback; p69 b0e1e026 matches the image plus unchanged device tail; RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT and store header unchanged; owner boot pending.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>flash p3d (DDR config + 128 KiB test/revert) once to BOOT</code>. Revision: `1edfd3f4f089c436ac13cf688cee560029cb3f36`.
- `device`: [PASS: 351,540 pages all with two valid record copies, 0 bad CRCs, 0 regressed or missing; 545,483 sequence advances since the post-patch snapshot, identical to p2f, so this boot wrote nothing to Data; canary and protected regions matched. The test reached its cleanup before the bad free panicked.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the p3d DDR test panic</code>. Revision: `1edfd3f4f089c436ac13cf688cee560029cb3f36`.
- `device`: [PASS: BOOT e08c1bc4, kernel ecb0c15a, 100% battery, full readback; p69 00d46b22 matches the image plus unchanged device tail; RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT and store header unchanged; owner boot pending.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>flash p3e (aligned-free fix, mismatch details, ddrt field) once to BOOT</code>. Revision: `fdf61eb4a5e3f3e4c2681adf72a35032c5ec06f5`.
- `device`: [PASS: 355,933 pages all with two valid record copies, 0 bad CRCs, 0 regressed or missing; 572,737 sequence advances since the post-patch snapshot, +27,254 for this boot, exactly wbk at t=900; canary and protected regions matched. ddrt=1 qualified the 128 KiB DDR read and the SDR revert; the store ran at SDR.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the p3e DDR test pass</code>. Revision: `81ff19acd18bc535275e920e5ca7c1d04c463506`.
- `device`: [PASS: BOOT d5a43600, kernel ecb0c15a, 94% battery, full readback; p69 38c9b12b matches the image plus unchanged device tail; RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT and store header unchanged; owner boot pending.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>flash p3f (keep DDR with store verify) once to BOOT</code>. Revision: `81ff19acd18bc535275e920e5ca7c1d04c463506`.
- `device`: [PASS: record SHA-256 3c02906b, 355,933 pages all with two valid record copies, 0 bad CRCs, 0 regressed or missing; 572,737 sequence advances since the post-patch snapshot, identical to p3e, so this boot wrote nothing to Data; canary and protected regions matched. The boot stayed at DDR \(hs=1 bw=6 ddr=1 clk=100000000\), made about 261,672 verified-root calls at 0.37 ms each, and never opened the store \(sr/sw/cw/cus=op=0\); the leading explanation is the RamBlock store-owner race, not a DDR data fault.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>read-only TWRP audit after the p3f keep-DDR boot</code>. Revision: `81ff19acd18bc535275e920e5ca7c1d04c463506`.
- `host`: [PASS: mode 3 reaches RamBlock as read-write before the owner exists; an owner appearing mid-wait is used; a missing owner is bounded at 60 s and refuses with owner timeout instead of publishing Data; the store suite, panic formatter and store-backend compile pass. The 12 block-adapter fixture failures reproduce at the parent commit with only the host link fixes and are not caused by this change.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/scripts/test-gta4l-emmc-store.py)
  Command: <code>store policy, owner handshake and layout audit on the host</code>. Revision: `44aa7f7fe0b6fe69d08681bad805b104f915da96`.
- `device`: [PASS: BOOT 43fbc5fd, payload 24121aca, kernel eaf2d356, 100% battery, 29/29 preflight, exact-kernel audit storage-abi-p3g 190/181, stack gate pass; p69 fb337ef7 matches the image plus unchanged device tail; RECOVERY, EFS, sec\_efs, manifest and both vroots unchanged.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>flash p3g (owner-race fix, keep DDR, store verify) once to BOOT</code>. Revision: `44aa7f7fe0b6fe69d08681bad805b104f915da96`.
- `device`: [PASS: lock screen about 4.5 min; header hs=1 bw=6 ddr=1 clk=100000000 pm=3 ps=2 ow=26117 at=26112 aw=51, so the open started 5 ms before owner registration and the 51 ms wait kept the persistent resume; sr/sw non-zero, sw=cw=70913, wbk=32785. Audit: record SHA-256 4452f396, 361,276 pages all with two valid records, 0 bad CRCs, 0 regressed or missing, +32,785 advances exactly wbk \(605,522 cumulative\); canary page 9 sequence 2 slot 1 matched its seed content; store header, GPT, BOOT and tail, RECOVERY, EFS, sec\_efs, manifest, both vroots and full padded SHNGROOT unchanged. The run qualifies the store at DDR, not power-loss durability or a speed gain.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of p3g with gta4l-emmc-ddr52=2 and gta4l-store-verify=1, then read-only TWRP audit</code>. Revision: `44aa7f7fe0b6fe69d08681bad805b104f915da96`.
- `host`: [PASS: core suite 250 scenarios/141 mutation controls; success copies the 4 KiB slot byte-for-byte, each fault reports its first failure, CMD23 refusal sends no CMD25 and returns NO\_CMD23, and no failed transfer claims completed blocks. Store suite passes, including the integration scenario where a failed ADMA transfer latches the store and blocks the record and all later writes.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/scripts/test-gta4l-emmc.py)
  Command: <code>ADMA2 CMD25 write success, fault, timeout, length, CRC, R1 and CMD23 refusal on the host</code>. Revision: `7a6fb19fb1402c8599f30f39db8b962c0ab5a322`.
- `device`: [PASS: lock screen 4:35, wallpaper same time; header hs=1 bw=2 ddr=0 clk=50000000 pm=3 ps=2 aw=0 dw=27829 dx=0; every slot used ADMA2 and none failed; cw=58946, cus=32289152 us vs p3e 67974048 us. Audit: record SHA-256 2ec63edb, 364,564 pages all with two valid records, 0 bad CRCs, 0 regressed or missing, +27,829 advances exactly wbk and dw \(633,351 cumulative\); canary, store header, GPT, BOOT and tail, RECOVERY, EFS, sec\_efs, manifest, both vroots and full padded SHNGROOT unchanged. Qualifies ADMA2 writes at SDR with verify on; no boot-time gain shown.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of p4 at SDR with ADMA writes and store verify, then read-only TWRP audit</code>. Revision: `7a6fb19fb1402c8599f30f39db8b962c0ab5a322`.
- `device`: [PASS: lock screen 4:05, wallpaper 4:09; the stats screen was skipped and the tablet hard-powered off, so there is no wbk/dw/dx/cus. Read-only TWRP audit at 97% battery: record SHA-256 077821e3, 364,625 pages all with two valid records, 0 single-copy, 0 bad CRCs, 0 regressed or missing, +30,222 advances \(663,573 cumulative\); canary, store header, GPT, BOOT and tail, RECOVERY, EFS, sec\_efs, manifest, both vroots and full padded SHNGROOT unchanged. Timing image with verify off; it does not qualify silent slot corruption.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of p5 (SDR, ADMA writes, store verify off), then read-only TWRP audit</code>. Revision: `509f73a36a952626574ade73f5550af7b38a6b31`.
- `device`: [PASS: lock screen 3:42, wallpaper 4:01; header hs=1 bw=6 ddr=1 clk=100000000 pm=3 ps=2 at=27460 ow=27462 aw=51 dw=30210 dx=0 rk=30222 lk=1; wbk rose from 23,822 at t=240 to 30,210 at t=300; cw=60,432, cw-wbk=30,222=rk and rk-wbk=12. Read-only TWRP audit at 95% battery: record SHA-256 68cb7d38, 364,637 pages all with two valid records, 0 single-copy, 0 bad CRCs, 0 regressed or missing, +30,210 advances \(693,783 cumulative\), record check 30,210+12=30,222=rk; canary, store header, GPT, BOOT and tail, RECOVERY, EFS, sec\_efs, manifest, both vroots and padded SHNGROOT unchanged. Qualifies DDR52 reads with ADMA2 writes and verify on, and validates the stats freeze; one boot, not a failure-rate or power-loss qualification.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of p6 (DDR52, ADMA writes, store verify on, 5x60 s stats ring), then read-only TWRP audit</code>. Revision: `57b359f5b8ccd6ec86009dd42b2eed21088e3ce7`.
- `device`: [PASS: lock screen 3:24, wallpaper 3:29; read-only TWRP audit at 98% battery: record SHA-256 db470b77, 365,034 pages all with two valid records, 0 single-copy, 0 bad CRCs, 0 regressed or missing, +45,940 advances \(739,723 cumulative\); canary, store header, GPT, BOOT and tail, RECOVERY, EFS, sec\_efs, manifest, both vroots and padded SHNGROOT unchanged. Daily-image candidate; verify off, so it confirms the record stream, not every slot, and p6 remains the DDR+ADMA verified baseline.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of p7 (DDR52, ADMA writes, store verify off, no stats), then read-only TWRP audit</code>. Revision: `8c9ca7365d34f07a2ef22254fc377b1fffd436c3`.
- `device`: [PASS: BOOT a622a952, payload 9de9b3f3, kernel 7dc702be, p69 dd5deb28, 98% battery, 29/29 preflight against the exact-kernel storage-abi-q1-final audit \(190/181\); the full BOOT readback, device tail, RECOVERY, EFS, sec\_efs, manifest and both vroots matched; not booted. Measurement image; the stats panic lands at t=300.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>build and flash q1 (read/write Data-lock-wait counters, 10x30 s ring) once to BOOT</code>. Revision: `6dfe38945ee90c3bf3be91700245359b3c2f0020`.
- `device`: [PASS \(store\) / FAIL \(panic text\): the boot froze on the home screen with the clock stopped and no stats text. Audit at 98% battery: record SHA-256 e1766a3d, 365,057 pages all with two valid records, 0 single-copy, 0 bad CRCs, 0 regressed or missing, +30,432 advances \(770,155 cumulative\); canary and protected regions unchanged. The freeze fired at t=300; the panic text failed to draw, an intermittent display fault.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>first q1 boot (freeze without text), then read-only TWRP audit</code>. Revision: `996b05fd4923bc905aa6ffee4560adabb44b0220`.
- `device`: [MEASURED: header ddr=1 bw=6 clk=100M aw=51 dw=23349 dx=0 rk=23361 lk=1 q1=1. Reads waited 38.2 s total vs 7.8 s for writes; 73 reads waited &gt;=100 ms, 297 waited 10-100 ms, the longest read wait was 1.763 s and the longest write wait 489 ms. Almost all read waiting fell in t=120..240 during the write burst \(wbk 1,217 to 22,493\); t=240..300 added 15 ms. Confirms that Data reads queue behind the write burst on the RamBlock lock. Audit: 365,069 pages \(+12\), +23,349 advances \(793,504 cumulative\), 23,349+12=23,361=rk exactly; record SHA 4c816894; all two-copy, no regressions.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>second q1 boot with the stats screen</code>. Revision: `996b05fd4923bc905aa6ffee4560adabb44b0220`.
- `device`: [PASS: BOOT 66eed437, payload 70388847, kernel 11f8d26a, p69 6204ca2b, 100% battery, 29/29 preflight against the exact-kernel storage-abi-q2-final audit \(190/181\); the full BOOT readback, device tail, RECOVERY, EFS, sec\_efs, manifest and both vroots matched; not booted. Measurement image; q1 baseline 793,504 advances / 365,069 pages.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>build and flash q2 (fair read handoff, 10x30 s q1 ring) once to BOOT</code>. Revision: `299e2f049e9990223759eccdb8cdde28541cad76`.
- `device`: [PASS: header ddr=1 bw=6 clk=100M at=28493 ow=28496 aw=51 dw=24688 dx=0 rk=24700 lk=1 q1=1; reads waited 31.8 s vs q1 38.2 s, writes 13.9 s vs 7.8 s, longest read wait 936 ms vs 1.763 s, reads &gt;=100 ms 80 vs 73 and 10-100 ms 262 vs 297. Read-only TWRP audit at 100% battery: record SHA-256 6a989d03, 365,081 pages all with two valid records, 0 single-copy, 0 bad CRCs, 0 regressed or missing, +24,688 advances \(818,192 cumulative\), record check 24,688+12=24,700=rk; canary and protected regions unchanged. The 1 ms yield reduced the worst read wait but not the &gt;=100 ms tail and doubled the write wait.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of q2 (fair read handoff), then read-only TWRP audit</code>. Revision: `299e2f049e9990223759eccdb8cdde28541cad76`.
- `device`: [PASS: BOOT c04d30cb, payload b65aba9b, kernel e4f27877, p69 c66f2578, 100% battery, 29/29 preflight against the exact-kernel storage-abi-q3-final audit \(190/181\); the full p69, tail, protected regions and manifest matched on recheck after a transient empty tail-block read; not booted. Measurement image; q2 baseline 818,192 advances / 365,081 pages.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>build and flash q3 (lock hold/handoff trace) once to BOOT</code>. Revision: `c33793741ecfb0c2e5131ba3ad30385677878900`.
- `device`: [PASS: header ddr=1 bw=6 clk=100M at=27502 ow=27504 aw=51 dw=30230 dx=0 rk=30244 lk=1 q1=1 rmx=20436 wmx=95138 rhm=528; reads waited 23.1 s vs writes 15.5 s, lmr 1.214 s vs longest hold 95.1 ms \(write\) / 20.4 ms \(read\), one read wait spanned 528 handoffs. Audit: record SHA-256 2463a3dd, 365,095 pages all two-copy, 0 single-copy/CRC/regressions, +30,230 advances \(848,422 cumulative\), record check 30,230+14=30,244=rk; canary and protected regions unchanged. The first run SHNGROOT mismatch was a large-read truncation; 141 64 MiB chunks all matched the local image.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of q3 (lock hold/handoff trace), then read-only TWRP audit</code>. Revision: `c33793741ecfb0c2e5131ba3ad30385677878900`.
- `device`: [PASS: BOOT d87d37fc, payload 3914012b, kernel 126ab462, p69 8d29e934, 100% battery, 29/29 preflight against the exact-kernel storage-abi-q4-final audit \(190/181\); full readback, tail, RECOVERY, EFS, sec\_efs, manifest and both vroots matched; not booted. Measurement image; q3 baseline 848,422 advances / 365,095 pages.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>build and flash q4 (reader-priority write admission, 10x30 s ring) once to BOOT</code>. Revision: `75bfb2ad71770277b870e716f18c23a6f63c2d13`.
- `device`: [PASS: header ddr=1 bw=6 clk=100M at=28695 ow=28696 aw=51 dw=29898 dx=0 rk=29910 lk=1 q1=1 rmx=30039 wmx=100452 rhm=139 wdf=1180 wdt=124; reads waited 25.75 s vs writes 16.62 s, lmr 858 ms, h100 58. Audit: record SHA-256 3ddd4f6d, 365,107 pages all two-copy, 0 single-copy/CRC/regressions, +29,898 advances \(878,320 cumulative\), 29,898+12=29,910=rk; chunked SHNGROOT, canary and protected regions matched. The polling cut rhm 528-&gt;139 and lmr 1.214-&gt;0.858 s but not the &gt;=100 ms tail; 124/1180 deferrals timed out.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of q4 (reader-priority write admission), then read-only TWRP audit</code>. Revision: `75bfb2ad71770277b870e716f18c23a6f63c2d13`.
- `device`: [PASS: BOOT 662951c0, payload 91ccfee0, kernel c48b4640, p69 2a5832dd, 97% battery, 29/29 preflight against the exact-kernel storage-abi-q5-final audit \(190/181\); full readback, tail, RECOVERY, EFS, sec\_efs, manifest and both vroots matched; not booted. Measurement image; q4 baseline 878,320 advances / 365,107 pages.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>build and flash q5 (reader-drain admission, 10x30 s ring) once to BOOT</code>. Revision: `8347a70d48becb08f20cc8886b71ddd1f69ddb60`.
- `device`: [PASS: header ddr=1 bw=6 clk=100M at=29738 ow=29740 aw=51 dw=30568 dx=0 rk=32246 lk=1 q1=1 rmx=24402 wmx=234188 rhm=47 wdf=1767 wdt=15; reads waited 18.69 s vs writes 29.47 s, lmr 1.085 s, h100 31. Audit: record SHA-256 a01a4769, 366,785 pages all two-copy, 0 single-copy/CRC/regressions, +30,568 advances \(908,888 cumulative\), 30,568+1,678=32,246=rk; chunked SHNGROOT, canary and protected regions matched. The admission sleep cut h100 58-&gt;31 and rhm 139-&gt;47 but raised lmr 858-&gt;1085 ms and the write max 580-&gt;1683 ms.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of q5 (reader-drain admission), then read-only TWRP audit</code>. Revision: `8347a70d48becb08f20cc8886b71ddd1f69ddb60`.
- `device`: [PASS: BOOT 3b3d2d94, kernel e08e9c17, p69 e43283a5, 94% battery, 29/29 preflight against the exact-kernel storage-abi-q6-final audit \(190/181\); full readback, tail, RECOVERY, EFS, sec\_efs, manifest and both vroots matched; not booted. Measurement image; q5 baseline 908,888 advances / 366,785 pages.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>build and flash q6 (fair gate, 10x30 s ring) once to BOOT</code>. Revision: `c9e0d21e044cb3edf16de731805a250a1b9a998f`.
- `device`: [PASS: header ddr=1 bw=6 clk=100M dw=wbk=25648 dx=0 rk=29684 lk=1 rmx=23800 wmx=349500 rhm=5 wh100=6 rsc=118 glw=0 qrm=5 qwm=6; reads waited 13.0 s \(mean 0.79 ms\) vs writes 17.6 s, lmr 206 ms, h100 6, h10 49, lmw 210 ms. Audit: record SHA-256 50bcade5, 370,821 pages all two-copy, 0 single-copy/CRC/regressions, +25,648 advances \(934,536 cumulative\), 25,648+4,036=29,684=rk; chunked SHNGROOT, canary and protected regions matched. The fair gate met every lock target \(lmr 1,085-&gt;206 ms, h100 31-&gt;6, rhm 47-&gt;5, lmw 1,683-&gt;210 ms, glw 0\); the owner still saw distinct freezes and reported 'a little better'.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of q6 (fair gate), then read-only TWRP audit</code>. Revision: `c9e0d21e044cb3edf16de731805a250a1b9a998f`.
- `device`: [PASS: BOOT c35fad96, kernel e08e9c17, pre p69 e43283a5 -&gt; post p69 cee06047, 100% battery, Data unmounted, full readback, tail, RECOVERY, EFS, sec\_efs, manifest and both vroots matched; not booted. Finalized image; build recipe in docs/building.md section 6a.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>flash p8 (finalized persistent store, no stats) once to BOOT</code>. Revision: `33ed000b3a445ff6943bb4e414f4e358787068fe`.
- `device`: [PASS: p69 cee06047, protected regions and vroots matched. Audit record SHA-256 bd7c0f72: 373,347 pages \(+2,526\) all two-copy, 0 single-copy/CRC/regressions, 965,610 cumulative advances \(+31,074\); chunked SHNGROOT and canary matched. No rk on this image. First audit of the finalized p8 build.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>owner boot of p8, then read-only TWRP audit</code>. Revision: `33ed000b3a445ff6943bb4e414f4e358787068fe`.
- `host`: [PASS build: UniXNU e4d50ca, RamBlock 33ed000 \(tests-only re-pin; kernel reproduced as e08e9c17\); payload a932be7d \(83,886,080 bytes\), BOOT c35fad96, 29/29 preflight against the exact-kernel storage-abi-q6-final audit \(190/181\). Not flashed or booted; the q6 boot used the same kernel and audited exactly at 370,821 pages / 934,536 advances. Recipe: docs/building.md section 6a.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>build and package the finalized persistent-store image p8 (fair gate, DDR52+ADMA, verify off, no stats)</code>. Revision: `33ed000b3a445ff6943bb4e414f4e358787068fe`.
- `device`: [PASS: BOOT 373d0450, payload 1b23655f, kernel 032e6e89, 100% battery, 29/29 preflight, exact-kernel audit storage-abi-p4 190/181, stack gate pass; p69 903600cf matches the image plus unchanged device tail; RECOVERY, EFS, sec\_efs, manifest and both vroots unchanged; not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>flash p4 (SDR, ADMA writes, store verify) once to BOOT</code>. Revision: `7a6fb19fb1402c8599f30f39db8b962c0ab5a322`.
- `device`: [PASS: lock screen 4:20, wallpaper 4:40; BOOT p69 6791c737, GPT, RECOVERY, EFS, sec\_efs, manifest, both vroots, padded SHNGROOT ae6e18e7 and header e2a11fdd unchanged; 330,028 pages all with two valid records, 0 bad CRCs, 0 regressed or missing; 391,980 sequence advances since the post-patch snapshot; canary matches.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/storage.md)
  Command: <code>cache-trim boot 725080bb with owner timings and a read-only TWRP audit</code>. Revision: `b18ce39a15b7ceb25f81bc350e393369abb26b8d`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Bootloader-lit simple framebuffer at 0x5c000000, 1200x2000, stride 4800, a8r8g8b8; no MDSS, DSI, panel or backlight driver.
- A Legacy display reference \(board kernel and QEMU metaclass stop\) qualifies the original IOMobileGraphicsFamily addresses.

### Configuration {#display-configuration}

- board.toml fb-base=0x5c000000, fb-width=1200, fb-height=2000, fb-stride=4800, panel-rot=270; CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY with libNativeLegacyDisplay.late.a.

### Procedure {#display-procedure}

- Build the Legacy display archive against the reference, check the final kernel with scripts/check-gta4l-legacy-display.py, then boot.

### Development findings {#display-findings}

- The optional iPadOS splash is drawn by the picker and restored during the first graphics-console acquisition. Empty startup swaps preserve it until a surface is presented. The lock-screen transition needs hardware validation.
- Apple's original IOMobileFramebufferLegacy lifecycle with the GopFramebuffer backend lets QuartzCore's CPU renderer draw SpringBoard on the GOP memory.
- PE\_current\_console must hand out the aligned base 0x5c000000; the tagged 0x5c000001 kept every framebuffer comparison failing until S5z25.
- Without a GPU the first frame appears about 348 s after power-on and the UI is slow.
- The display audit fixed five host-side defects in GopFramebuffer 144e7c3: PE\_current\_console reports success with 0, but the panic last-row marker test treated 0 as failure \(BUG-1, dead unless the out-of-band request was raised\); an accepted-swap table with all eight slots pending overwrote slot 0 and could wedge the queue \(BUG-4, the ninth swap is now refused with validation reason 6\); the differential-copy shadow leaked in stop\(\)/free\(\) \(BUG-5\); the CPU path prepared the scanout twice per frame \(BUG-8a\); and the per-frame boot arguments were reparsed per swap \(OPT-4, now parsed once before the base start\). The probe releases its phase-4 ranges/memory references on success \(BUG-6a\). No intended behaviour change on the normal path.
- Build hazard: unixnu fetch checks out the superproject gitlink, so a GopFramebuffer worktree change that is not in the UniXNU gitlink is silently replaced by the pinned revision during package. The first A1 attempt changed only the worktree and built the old driver; after moving both components.toml and the gitlink \(UniXNU 1a23931, 9169a55\), the built archive hash b0cf2002 matched the host-built A1 archive.
- A1 is host-qualified, not booted: kernel 6b840340 \(archive b0cf2002\), QEMU audit storage-abi-display-a1b \(190 slots/181 bindings\) and the p8 command line \(49 tokens, 878 bytes\). The host build with a placeholder chip seed produced payload 422006af and BOOT 9a9cc7db; the flash candidate with the private device seed produced payload 78e93428 and BOOT 7c691998 \(85,696,512 bytes\). Both passed 34/34 preflight and the boot-image check. The private seed is present in the payload ADT. The image was written BOOT-only at 100% battery under the owner's new test recovery \(3.7.1\_12-gta4l\): p69 9ceca7e7 became 2a506bfd, the image region reads 7c691998, and the tail, EFS, sec\_efs, manifest and both vroots are unchanged; the owner's new RECOVERY hash f759656c was pinned for the run and is unchanged. The owner booted the image once into SpringBoard with no observed display defects. A read-only audit found record 7b870597, 379,303 pages all two-copy with 0 bad CRCs and 0 regressed or missing \(+3,336 over the previous audit\), 1,017,756 advances against the pre-release records snapshot, and matched the canary, store header, full padded SHNGROOT, GPT, BOOT and protected regions; the session length is unknown, so the advance count is not a rate.
- A2: the first-frame pixel scans default off and gta4l-fb-scan=&lt;n&gt; opts in; the probe publishes its accepted-client table under an IOLock, dedups by object, refuses to overwrite a live slot and readers take acquire loads; the Legacy display builder checks that the 256-slot vtable copy covers the compiler-qualified 186-slot IOUserClient base and the wrapped slots 168/175. Host gates passed \(driver -Werror, archive ef5b1f36, request-state/transfer/console/diagnostics, tree display check\). Kernel a7cb01ac, payload 9f2ccd3e and BOOT 50381dfd \(85,696,512 bytes\) passed the exact-kernel audit storage-abi-display-a2 \(190 slots/181 bindings\), 34/34 preflight and the boot-image check. The image was written BOOT-only at 100% battery: p69 2a506bfd became e3f83f9c, the image region reads 50381dfd, and the tail, RECOVERY, EFS, sec\_efs, manifest and both vroots are unchanged. The owner booted A2 and reported the test finished with no display defect; the post-boot store audit was skipped at the owner's request. The owner then changed RECOVERY again; RECOVERY is owner-managed and is not pinned across boots.
- B \(host\): the GOP scanout uses kIOMapWriteCombineCache \(Normal-NC; gta4l-fb-wc=0 escapes\) and up to four Copyback-cached IOSurface maps are held across frames with one PoC D-cache invalidate per frame before reading \(gta4l-fb-cached=0 escapes the cache\). The 64-byte non-volatile copy/fill path uses explicit GPR ldp/stp pairs with scalar volatile tails \(no FP/SIMD\), and the cached maps/descriptors are released in stop\(\)/free\(\). Host gates passed \(driver -Werror, archive c3accb24, request-state under clang/gcc/ASan+UBSan, transfer/console/diagnostics, tree display check\). Kernel d30f8356, payload 270e56e5 and BOOT dabab686 \(85,696,512 bytes\) passed the exact-kernel audit storage-abi-display-b \(190 slots/181 bindings\), 34/34 preflight and the boot-image check. The image was written BOOT-only at 100% battery: p69 e3f83f9c became c493a0f4, the image region reads dabab686, and the tail, EFS, sec\_efs, manifest and both vroots are unchanged; the owner-managed RECOVERY was unchanged by the write. Not booted. The release image does not print the copy counters, so the A/B copy-time numbers need a diagnostic image.
- The panic display line now prints the CPU copy timing as cp=frames/last/max/mean in microseconds, converted from cntpct\_el0 with cntfrq\_el0 at panic time; this is the measurement hook for the B copy path.
- The B measurement image 34c42668 \(kernel 09f663a2, archive bd343d15, payload f42b0461\) adds gta4l-deadline=900 and the cp= panic field. It passed the exact-kernel audit storage-abi-display-measure \(190/181\) and 34/34 preflight, and was written BOOT-only at 92% battery: p69 c493a0f4 became 3a41a832, the image region reads 34c42668, and the protected regions are unchanged; the owner-managed RECOVERY was unchanged by the write. The owner booted it; at up=926 the panic printed cp=670/4325/12798/4619 \(670 frames, last 4.325 ms, max 12.798 ms, mean 4.619 ms\), about 31-62x faster than the 143-285 ms baseline. The live GOP scanout remains unsynchronized to the panel, so the same tearing as before remains.
- C \(host\): validateSwap accepts a full-frame canvas different from the display \(rect0 covers the canvas, rect1 the display\) and the CPU path scales it nearest-neighbour \(for example 1536x2048 -&gt; 1200x2000\) with repeated-row reuse; 1:1 frames take the existing fast path and the GPU offer/differential copy stay 1:1. The refresh gate publishes 15..240 Hz and fixed 60 Hz when sheng-vsync-fixed=1. Host gates passed \(driver -Werror, archive 56db182a, request-state scaler/refresh cases under clang/gcc/ASan+UBSan, transfer/console/diagnostics, tree display check\). Kernel e6a4933f, payload a363ae5a and BOOT d4ba8259 \(85,696,512 bytes\) passed the exact-kernel audit storage-abi-display-c \(190 slots/181 bindings\), 34/34 preflight and the boot-image check. The image was written BOOT-only at 97% battery: p69 3a41a832 became fb4f8c37, the image region reads d4ba8259, and the tail, EFS, sec\_efs, manifest and both vroots are unchanged; the owner-managed RECOVERY was unchanged by the write. The owner enabled Display Zoom and rebooted; C did not reach SpringBoard \(no SpringBoard after more than five minutes\). The audit found that request fields 816/820 are destination dimensions written by the original family \(+5808/+5812\); C compared the 1536x2048 source rectangle against 1200x2000 and rejected it. D corrects the geometry.
- D \(host\): one native\_legacy\_request\_geometry decoder reads the source full-frame rectangle from +17 and the destination from +81; 816/820 are destination-only. Any bounded full-frame source \(1..16384 per axis\) is accepted and scaled to 1200x2000, with native frames on the B fast path. Packed 1200x2000, 1536x2048, 800x600, 2160x1620 and 2048x1536 requests, rejection cases and a full-size 1536x2048 -&gt; 1200x2000 scaler with sampled markers pass under clang/gcc/ASan+UBSan; archive 6a5dcada, transfer/console/diagnostics and tree checks pass. Kernel 000756c3, payload fd61346e and BOOT b0f4151b \(85,696,512 bytes\) passed the exact-kernel audit storage-abi-display-d \(190 slots/181 bindings\), 34/34 preflight and the boot-image check. The image was written BOOT-only at 100% battery: p69 fb4f8c37 became 2c210205, the image region reads b0f4151b, and the tail, EFS, sec\_efs, manifest and both vroots are unchanged; the owner-managed RECOVERY was unchanged by the write. The owner booted D with the saved Display Zoom preference: it reaches SpringBoard, so the C geometry rejection is fixed, but the zoomed UI is stretched vertically. The audit traced the canvas to the inherited iPad Pro ADT \(artwork-device-subtype=2732, scale 2\): Apple's MobileGestalt AvailableDisplayZoomSizes provider offers 2048x2732 \(Standard\) and 1536x2048 \(Zoomed\), both 3:4, while the GOP panel is 1200x2000 \(3:5\), so the full-panel copy scales each axis differently. Phase E patches the 2732 table pair in dyld\_shared\_cache\_arm64.11 to 1200x2000 and 900x1500 through the existing signed-text fixup mechanism; it is host-qualified and not built yet.
- E \(payload-only\): two signed-text fixups in dyld\_shared\_cache\_arm64.11 replace the subtype-2732 Zoom table pair so Standard is 1200x2000 and Zoomed is 900x1500 \(4/3, both 3:5\). Offsets 0x587944 and 0x587954; the checker now expects seven entries and asserts the post-swap geometry \(13/13 with the extracted 21H461 caches, including the built payload\). Kernel and driver are unchanged from D \(000756c3\); payload a5d378b7, BOOT 8d9264a8 \(85,696,512 bytes\), 34/34 preflight against the D kernel audit, boot-image check pass, command line 49 tokens/878 bytes. Written BOOT-only at 99% battery: p69 2c210205 became 0ed2505a, image region 8d9264a8, after-image block/EFS/sec\_efs/manifest/vroots unchanged. The owner was flashing RECOVERY in the same TWRP session, so RECOVERY changed d5268b74 -&gt; 5741d3df by owner action, not by the write; the write covered p69 blocks 0..20921 and the full readback matches image+tail. The script stopped at the recovery check; post manifest/vroots checked separately and matched. Staging removed. The owner booted it with the saved preference after a full reboot: Settings shows Zoomed selected and the zoomed UI is now horizontally stretched \(D was vertically stretched\); widgets and icons measure about 1.37x wider than tall while the screen keeps the panel shape. The tick is the client-reported selection, not proof of the saved canvas; E4 later measured the accepted frame as 900x2048, so the visible canvas was not the patched 900x1500. Static trace: the kernel applies a canvas only through a hardware scaler at +5656, which this port does not provide, so the canvas is a userland value and the mismatch is between QuartzCore's rendered frame and the canvas. E4 records rect0/rect1/surface geometry. Touch was observed to land correctly with the stretched canvas; the patched Standard mode is native 1200x2000 and is the undistorted resting choice.
- E4 \(host\): the probe records the last accepted swap's scaled/native counts, rect0, rect1, destination 816/820 and surface width/height/stride; the shipped panic field is z=scaled/native:rect0/rect1/dest/stride4 \(the surface width/height are captured but not printed\). Diagnostic build with the E fixups plus a temporary gta4l-deadline=900: archive 835db792, kernel d29d4d3d, payload 31c107db, BOOT 957d10c7 \(85,696,512 bytes\), args 50/897; exact-kernel audit storage-abi-display-e4 \(190 slots/181 bindings\), 34/34 preflight, boot-image check and text-fixup check \(13/13\) pass. Written BOOT-only at 99% battery: p69 0ed2505a -&gt; e08c1e20, image region 957d10c7, after-image block/EFS/sec\_efs/RECOVERY/manifest/vroots unchanged; full p69 readback matched image+tail and staging was removed. The owner booted it; at up=929 the deadline panic read z=16/0:900x2048/1200x2000/1200x2000/960: 16 scaled/0 native, source 900x2048, destination and request 1200x2000, stride 3840 B \(960 px\). The mixed source predicts \(1200/900\)/\(2000/2048\) = 1.365x horizontal stretch, matching E and ruling out the earlier 900x1500-source hypothesis. The 900 width is the patched Zoomed width; 2048 is the stock pre-patch Zoomed height and is not in the patched table, so the height came from a source E did not update. The read-only E5 audit found the saved preference is already 900x2048, so the E4 frame is the saved canvas rather than a reused surface; the 2048 source is the kernel/device-tree canvas-size list that libMobileGestalt reads, not the patched table. The kernel canvas fields \(+6280/+6284, flag +6294\) and the surface extent remain unmeasured. Geometry diagnostics default to 480 s; 900 s is reserved for frame/time-series measurements.
- E5 \(read-only\): with the tablet in TWRP and Data unmounted, the 6 GiB Data store was reconstructed on the host attached to the device: epoch-1 header e2a11fdd, 48 MB record area with 405,717 committed pages all two-copy and 0 bad CRCs, selected slots overlaid on the known 6G seed, and the APFS image read with the apfs-fuse library. The saved mobile/Library/Preferences/com.apple.iokit.IOMobileGraphicsFamily.plist is an 83-byte binary plist in a data stream: canvas\_width=900, canvas\_height=2048. Create and last-write APFS times are equal \(device clock 2026-11-25T16:17:29Z, about nine minutes before the MobileGestalt cache\). The IOMobileFramebuffer user-client setter writes the keys with CFPreferencesSetAppValue against com.apple.iokit.IOMobileGraphicsFamily and sends selector 53, so the caller passed exactly 900x2048. The MobileGestalt cache holds only ArtworkDeviceSubType=2732, ArtworkDeviceScaleFactor=2 and the iPad Pro 12.9-inch 2nd generation description; it does not cache the zoom sizes. libMobileGestalt copyAvailableDisplayZoomSizes also calls IOMobileFramebufferGetCanvasSizes, so the stock 2048 height is attributed to the kernel/device-tree canvas-size source E did not patch, not to the preference alone. No Data or preference write was made; the preference must not be edited or deleted.
- E6 \(payload-only\): the userland IOMobileFramebuffer setter at 0x1b63d3c7c in dyld\_shared\_cache\_arm64.17 \(file 0x2b5fc7c, original fcvtzu w8,d1\) now branches to a 20-byte cave at 0x1b63cf840 \(file 0x2b5b840, Mach-O \_\_TEXT header padding\) that computes the canvas height from the width with the 3:5 panel aspect \(w8=w9\*5/3; 900-&gt;1500, 1200-&gt;2000\) and returns to stp. The saved 900x2048 preference is not edited; the next setter call rewrites it to 900x1500 in the client state and the preference. The text-fixup checker expects ten entries and passes 10/10 with the extracted caches and the built payload. Kernel d29d4d3d \(E4 probe, no deadline\), payload 76430c33, BOOT 41ec85fc \(85,696,512 bytes\), args 49/878; exact-kernel audit storage-abi-display-e4 \(d29d4d3d\), 34/34 preflight, boot-image and text-fixup checks pass. Written BOOT-only at 99% battery: p69 e08c1e20 -&gt; b14322c6, image 41ec85fc, after-image/EFS/sec\_efs/RECOVERY/manifest/vroots unchanged, full readback image+tail, staging removed. RECOVERY owner-managed and unchanged. The owner booted it and reports the zoomed UI is uniform \(no horizontal stretch\) but pixelated; that is the expected 4/3 nearest-neighbour upscale of the 900x1500 canvas to 1200x2000, so the geometry goal is met. E6b read the saved preference back as 900x1500; the owner's quick touch test found taps landing correctly.
- E6b \(read-only, 2026-12-06\): with Data unmounted, the current 6 GiB store was read and its selected slots overlaid on the E5 image on the attached host; header v2 epoch 1 seed b4a50481 crc ok; 411,146 committed pages all CRC-valid \(+5,429 over E5, 14,331 slot changes\); canary matched before and after; the saved plist is 83 bytes, SHA-256 25abb8d259750f49d88c26b39621eceebf7c1a671b75725005f1480ac91eed10, with canvas\_width=900 and canvas\_height=1500, so E6 rewrote the old 900x2048 pair. No device write; the 6.4 GiB image stayed on the attached host.
- E6a \(read-only, gta4lunix TWRP only\): the APFS OS and SystemOS mounts are exclusive to our gta4lunix TWRP image, not stock or upstream TWRP; Android /data support stays in the same image. With userdata starting with SHNGROOT, OS is at -s 0x104400 -v 0 and SystemOS at -s 0x16a600000 -v 0, both read-only; SHNGDATA is not exposed. ro.twrp.version should read 3.7.1\_12-gta4lunix; 3.7.1\_12-gta4l means the ID-only rebuild was not flashed and the APFS support is already in the running image. Both OS \(0x104400\) and SystemOS \(0x16a600000\) mounted cleanly read-only, listed private-dir/ and root/ and unmounted cleanly. SystemOS: dyld\_shared\_cache\_arm64.17 \(115,261,440 bytes, SHA-256 327888d1dffcb0041c836b533f295ceb8c87b70f4698d009636d11b88ef7c7d3\) and .11 \(111,951,872 bytes, 52a53135221ec94a15404877d57de51031e08451fc7daf0bc94bc19fe22a7ce6\) match the host 21H461 extraction byte for byte. The direct manifest read found SHNGROOT version 2, root-image size 0x2339e5000 \(9,455,947,776 bytes\), entries at 0x18 of 0x80 bytes, OS at 0x100000 and SystemOS at 0x16a600000 followed by both vroot records. OS is UUID 04769D26-2CA0-4825-B443-E2E5F88300F2, role System, label DawnUpdate21H461.J120J121J207J208OS, no FileVault, unsealed; SystemOS is UUID 8846FE78-2910-4297-AF97-D59BB6F8FC16, no specific role, label DawnUpdate21H461.J120J121J207J208SystemCryptex, no FileVault, sealed. These match board.toml, the window-policy constants and the probe's expected identities; no offset, UUID, label or state changed. The 16 bytes at 0x2b5fc7c are 2800791e e8270029 ... in .17 \(setter fcvtzu w8,d1, then the stp w8,w9,\[sp\] return target\) and 200020d4 ... in .11 \(not the setter\). Whole-file equality also covers the 20 zero cave bytes at 0x2b5b840 and the E-table originals at 0x587944 in .11. The mounts are for stock-file verification only: logs, crash reports and the IOMobileGraphicsFamily preference live on Data; E6b reconstructed the preference. No write, wipe or format; this check alone does not show whether the E6 setter fired, but the E6 boot does.
- H1 \(read-only, 2026-12-06\): the gta4l-handoff-audit=1 probe ran on kernel 0965ab7d, payload bdbc2367 and BOOT 071812d7 \(50 tokens/900 bytes\) and captured the first eight words of DSI0, DSI PHY, MDSS and DISP\_CC at XNU entry, before the 20 s PMIC poll. No display register was written. The raw values are in the boot panic photo; console wrapping makes the block grouping hard to read, so decoding against the DSI register header is the next step. The new kernel passed the 190/181 storage-ABI audit in QEMU.
- H2 \(2026-12-06\): the gta4l-buttons-hid=1 image dc6ad41c booted to SpringBoard. A Power press blanked the screen instead of powering the panel down, confirming the missing panel-power/backlight path; this is a display gap, not an input fault. The DSI0/PHY/MDSS/DISP\_CC snapshot is captured, but the reversible DCS 0x51 test has not run.
- H3 \(read-only, 2026-12-06\): the clean gta4l-dsi-dump=1 image 10e7aadc \(kernel 320b9236\) resolved the controller state. DSI0 is active and DSI1 is unused; DSI0 0x000 is the DSI6G hardware version 0x20040001, so the 6G +4 register shift applies. CTRL at 0x004 is 0x1f7 \(enable, video, command, four lanes, clock\); VID\_CFG0 at 0x010 is 0x9130 \(RGB888, non-burst sync event, BLLP power stop\); PHY 0xff; MDSS 0x60330000; DISP\_CC 0x00000007 0x00000028 0 1. Command mode is enabled, so the reversible DCS 0x51 write is feasible; the command DMA registers are the next read.
- H4 \(2026-12-06\): the reversible DCS 0x51 test passed on hardware. The DSI6G command DMA sent 39 51 03 FF, held it for 3 s, then sent 39 51 07 FF; the panel visibly dimmed and returned and both commands reported done=1/1. Image BOOT 0b694e96, kernel c198c473, payload 252565b1. No panel reset, rail or Data write; the OS-facing AppleARMBacklight service is the remaining step.
- H5 \(2026-12-06\): the Gta4lBacklight service passed the OS test. It publishes backlight-control and IODisplayParameters.brightness, answers the AppleARMBacklight metaclass, and moving the Settings/Control Center slider changes the panel through gta4l\_dsi\_set\_brightness. Image BOOT 8eb1c8f5, kernel 140c51ff, payload 5d519d7d. The sleep/wake DCS sequence and the OS lock path were later covered by H6 and H7.
- H6 \(2026-12-06\): the combined image 2527f174 \(kernel fb499755, payload fb2cefa9\) proves the DCS sleep/wake sequence \(0x28, 20 ms, 0x10, 70 ms; 0x11, 120 ms, 0x29, 20 ms, then 0x51\), the slider and the buttons. A later report read slp=0/0/0/0 after a Power lock, so the OS lock path is not brightness 0; H7 covers the selector-12 path. The image still carries a 480 s diagnostic deadline.
- H7 \(2026-12-06\): the selector-12 image 5aaedc6b \(kernel 98b9cccb, payload 9c1eba71, code 4d5697d\) turns the panel off and back on through the IOMobileFramebuffer RequestPowerChange path over two lock/wake cycles. The deadline line read slp=0/0/0/0 pp=2/3/1/1/4/1: two sleep requests, three wake requests \(one initial idempotent on\), four completed transitions, both DCS results and the brightness restore succeeded. The H8 release image folds gta4l-backlight=1, gta4l-buttons-hid=1 and gta4l-panel-power=1 into the p8 args and drops the deadline.
- H8 \(2026-12-06\): the normal release image a5afa428 \(kernel c19ff54d, payload c75c5b4a, code 86dcc35, 52 tokens/936 bytes\) carries gta4l-backlight=1, gta4l-buttons-hid=1 and gta4l-panel-power=1 with no diagnostic deadline. The final-kernel audit storage-abi-final-h7 matched c19ff54d \(190 slots, 181 bindings\) and the 34/34 release preflight bound the boot, kernel and payload hashes. BOOT p69 7b4e04a5 -&gt; 6fe309fa; protected regions unchanged. The owner booted it and reports it works fine: slider, lock/wake, buttons and no deadline panic. Display audit closed.
- Rung 1 \(2026-12-06\): the dead Gta4lBacklight work-loop timer is removed and the one-shot stage OSNumber is released; the direct setProperties path and all H7/H8 behavior are unchanged.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors \(met\); userland presentation works \(met\); backlight control works \(met: DCS 0x51 through Gta4lBacklight, OS slider verified 2026-12-06\); panel sleep/wake works \(met: OS lock path is framebuffer selector 12 RequestPowerChange; 0x28/0x10 off, 0x11/0x29 plus 0x51 restore, verified 2026-12-06\).

### Current limits {#display-limits}

- No GPU acceleration, vsync, system sleep or brightness fade; DCS 0x51 brightness, the OS slider, panel sleep/wake and the button HID path work.
- The CPU copy writes the live GOP scanout, so tearing remains even at a 4.6 ms mean; removing it needs panel/vblank-synchronized presentation.

### Next action {#display-next_action}

- Optional brightness fade, GPU and vsync work. The brightness, panel-power and button rungs are complete in the release image.

### Evidence {#display-evidence}

- `device`: [PASS: p69 0ed2505a -&gt; e08c1e20, image region 957d10c7, after-image block/EFS/sec\_efs/RECOVERY/manifest/vroots unchanged; full readback matched image+tail; staging removed; not booted. The deadline panic and the z= accepted-geometry line are pending.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the E4 diagnostic image 957d10c7 at 99% battery with full readback</code>. Revision: `6573808abec397eda7a15bb784b3780d1ec7f1c4`.
- `host`: [PASS: text-fixup check 10/10 including the built payload; kernel d29d4d3d, payload 76430c33, BOOT 41ec85fc \(85,696,512 bytes\), command line 49 tokens/878 bytes; exact-kernel audit storage-abi-display-e4 \(d29d4d3d\), 34/34 preflight and boot-image check pass.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>unixnu release with the ten text fixups (E table + E6 setter) and no deadline, then check-gta4l-preflight.py --release</code>. Revision: `385d60594a32be525fca5592734ff5c767213fef`.
- `device`: [PASS: p69 e08c1e20 -&gt; b14322c6, image region 41ec85fc, after-image block/EFS/sec\_efs/RECOVERY/manifest/vroots unchanged; full readback matched image+tail; staging removed; not booted at write time. The owner-managed RECOVERY was unchanged by the write; the owner boot is recorded separately.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the E6 canvas-aspect image 41ec85fc at 99% battery with full readback</code>. Revision: `385d60594a32be525fca5592734ff5c767213fef`.
- `device`: [PASS \(owner report\): the zoomed UI is uniform with no horizontal stretch; it is pixelated, consistent with the 900x1500 canvas upscaled 4/3 to 1200x2000 by the nearest-neighbour CPU scaler. The E6 canvas correction took effect. The saved preference was later read back as 900x1500 \(E6b\); the owner's quick touch test found taps landing correctly.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>owner boot of the E6 image 41ec85fc and visual check of the zoomed UI</code>. Revision: `067d27d24b9cfda9955af9fac01d4069531c4139`.
- `device`: [PASS: header v2 epoch 1 seed b4a50481 crc ok; 411,146 committed pages all CRC-valid \(+5,429 over E5, 14,331 selected-slot changes\); canary matched before and after; image SHA-256 719850c59d0d5f3e0985b0896b531cb36be92ff6ef64fc57a3fccca79ea6f750. The saved com.apple.iokit.IOMobileGraphicsFamily.plist is 83 bytes, SHA-256 25abb8d2...eed10, with canvas\_width=900 and canvas\_height=1500, so the E6 setter replaced the old 900x2048 pair. The device was only read; the 6.4 GiB image stayed on the attached host.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>read-only reconstruction of the current 6 GiB store after the E6 boot and extraction of the saved Display Zoom preference on the attached host</code>. Revision: `067d27d24b9cfda9955af9fac01d4069531c4139`.
- `device`: [PASS: the owner reports slider, lock/wake and buttons work, with no deadline panic. The image carries gta4l-backlight=1, gta4l-buttons-hid=1 and gta4l-panel-power=1, has no diagnostic deadline, and passed the final-kernel audit storage-abi-final-h7 \(190 slots/181 bindings\) and the 34/34 release preflight.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/brightness-audit.md)
  Command: <code>owner boot of the display release image a5afa428 (kernel c19ff54d, payload c75c5b4a)</code>. Revision: `86dcc359798d0591190c7e0515130b5348356c45`.
- `device`: [PASS: the OS lock path is IOMobileFramebuffer selector 12 RequestPowerChange. The deadline line read slp=0/0/0/0 pp=2/3/1/1/4/1: two sleep requests, three wake requests \(one initial idempotent on\), four completed transitions, both DCS results and the brightness restore succeeded. The image still has the 480 s diagnostic deadline; the release should carry gta4l-backlight=1, gta4l-buttons-hid=1 and gta4l-panel-power=1 without it.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/brightness-audit.md)
  Command: <code>owner boot of the selector-12 gta4l-panel-power=1 image 5aaedc6b (kernel 98b9cccb, payload 9c1eba71) and two lock/wake cycles</code>. Revision: `4d5697dd1e8e82e6cbe6bdfe6db7e1c25bb1c6f1`.
- `device`: [PASS: brightness slider, buttons and the DCS sleep/wake sequence work in one image. The brightness-0 path sends 0x28/0x10 and 0x11/0x29 plus 0x51, but a later report read slp=0/0/0/0 after a Power lock; the OS lock path is selector 12 \(H7\). The image still has the 480 s diagnostic deadline.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/brightness-audit.md)
  Command: <code>owner boot of the combined gta4l-backlight=1 gta4l-buttons-hid=1 image 2527f174 (kernel fb499755, payload fb2cefa9) and lock/wake test</code>. Revision: `7a45779a6bdadda475d13f88892af6e2e7569973`.
- `device`: [PASS: the Gta4lBacklight service is published as AppleARMBacklight and moving the Settings/Control Center slider changes the panel through the DCS 0x51 setter. The earlier deadline report had shown req=59, set=0; the direct setProperties call fixed the path. Sleep/wake backlight off and panel power remain open.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/brightness-audit.md)
  Command: <code>owner boot of the gta4l-backlight=1 image 8eb1c8f5 (kernel 140c51ff, payload 5d519d7d) and OS brightness-slider test</code>. Revision: `6de67205e6449a240629db31b03f86c647852d39`.
- `device`: [PASS: DCS 0x51 long write 39 51 03 FF dimmed the panel for 3 s, then 39 51 07 FF restored the boot level; both command-DMA transfers reported done=1/1. No panel reset, rail or Data write. The OS-facing AppleARMBacklight service is next.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/brightness-audit.md)
  Command: <code>owner boot of the reversible gta4l-dsi-brightness=1 image 0b694e96 (kernel c198c473, payload 252565b1)</code>. Revision: `bf7e93b2eec3eb93192b2a1fde55823479ccc64e`.
- `device`: [PASS \(read-only\): DSI0 active, DSI1 unused; 0x000 is the DSI6G version 0x20040001, CTRL 0x1f7, VID\_CFG0 0x9130, PHY 0xff, MDSS 0x60330000, DISP\_CC live. All five maps succeeded. No register written; the command DMA registers are the next read.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/brightness-audit.md)
  Command: <code>owner boot of the clean gta4l-dsi-dump=1 image 10e7aadc (kernel 320b9236, payload a829de93)</code>. Revision: `a12d3e00e210bfdbb4b0f08e856cfd7f0c2cd077`.
- `device`: [PASS: DSI0, DSI PHY, MDSS and DISP\_CC first eight words captured at XNU entry before the PMIC poll; no display register written. Raw values are in the panic photo; decode pending. The image was written BOOT-only with full readback and unchanged protected regions.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/brightness-audit.md)
  Command: <code>owner boot of the gta4l-handoff-audit=1 diagnostic image 071812d7 (kernel 0965ab7d, payload bdbc2367)</code>. Revision: `d1c7d4da9f463cb472c685642facf79563c51bd3`.
- `device`: [PASS: OS \(-s 0x104400 -v 0\) and SystemOS \(-s 0x16a600000 -v 0\) mounted cleanly read-only, listed private-dir/ and root/, and unmounted cleanly. .17 is 115,261,440 bytes with SHA-256 327888d1...c7d3 and .11 is 111,951,872 bytes with 52a53135...7ce6, both matching the host 21H461 extraction; 0x2b5fc7c reads 2800791e e8270029 in .17 \(the setter fcvtzu and its stp return target\) and 200020d4 in .11. Whole-file equality covers the cave padding and E-table originals. The manifest read found SHNGROOT version 2, root-image size 0x2339e5000 \(9,455,947,776 bytes\), entries at 0x18 of 0x80 bytes, OS at 0x100000 and SystemOS at 0x16a600000 followed by both vroot records; OS UUID 04769D26-2CA0-4825-B443-E2E5F88300F2 role System, label DawnUpdate21H461.J120J121J207J208OS, no FileVault, unsealed, and SystemOS UUID 8846FE78-2910-4297-AF97-D59BB6F8FC16 no specific role, label DawnUpdate21H461.J120J121J207J208SystemCryptex, no FileVault, sealed, all matching board.toml, the window-policy constants and the probe's expected identities with no layout change. No write was made. Data logs and the saved preference are not exposed; the E6 boot shows the canvas correction took effect, and E6b read the saved preference back as 900x1500.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>read-only OS/SystemOS APFS mounts through the gta4lunix TWRP image, SHA-256 of dyld_shared_cache_arm64.17/.11 with the setter bytes, and a direct SHNGROOT manifest read</code>. Revision: `067d27d24b9cfda9955af9fac01d4069531c4139`.
- `device`: [PASS: 405,717 committed pages all two-copy with 0 bad CRCs, epoch-1 header e2a11fdd, selected slots overlaid on the known 6G seed. The saved com.apple.iokit.IOMobileGraphicsFamily.plist is canvas\_width=900, canvas\_height=2048; the MobileGestalt cache has subtype 2732 and scale 2 but no zoom sizes. The E4 frame is the saved canvas; the stock 2048 height is attributed to the kernel/device-tree canvas-size source, not the patched table. Read-only; no Data or preference write.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>read-only TWRP reconstruction of the 6 GiB Data store and APFS read of the saved canvas and MobileGestalt cache</code>. Revision: `85a1b2bed6c98bacec7d1a885b1d3fa39dc5bd55`.
- `device`: [PASS: the panic printed z=16/0:900x2048/1200x2000/1200x2000/960, so the accepted source was 900x2048 scaled to 1200x2000 with a 960-pixel stride. The 1.365x mixed-source stretch matches the owner photo and rules out the 900x1500-source hypothesis. The 900 width is the patched Zoomed width; the 2048 height is the stock pre-patch Zoomed height and is not in the patched table, so its source is still unidentified. The surface width/height and the kernel canvas fields were not printed.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>owner boot of the E4 diagnostic image 957d10c7; the gta4l-deadline=900 panic at up=929</code>. Revision: `f4845285597a02dce7365d6efc4fe716e2594474`.
- `host`: [PASS: archive 835db792, kernel d29d4d3d, payload 31c107db, BOOT 957d10c7 \(85,696,512 bytes\), command line 50 tokens/897 bytes, audit storage-abi-display-e4 \(190 slots/181 bindings\), 34/34 gates, boot-image check, text-fixup check 13/13; the z= accepted-geometry field is present in the kernel. Not flashed or booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>unixnu release with the E-only Zoom table fixups and the temporary gta4l-deadline=900, then check-gta4l-preflight.py --release</code>. Revision: `c30d8526b743f3609e55e8f143f11f17cfb05097`.
- `host`: [PASS: kernel 6b840340, 34/34 gates, boot-image check, p8 command line 49 tokens/878 bytes, audit storage-abi-display-a1b 190 slots/181 bindings. Placeholder-seed build payload 422006af / BOOT 9a9cc7db; private-seed flash candidate payload 78e93428 / BOOT 7c691998 \(85,696,512 bytes\). Not flashed or booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>unixnu release with UniXNU 9169a55 and GopFramebuffer 144e7c3, then check-gta4l-preflight.py --release</code>. Revision: `9169a55bf3010d12f009459945a8bb6df893b93c`.
- `host`: [PASS: validated-slot saturation, 1131 transfer-reason checks, console base, display diagnostics and the Legacy display ABI builder.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>clang, gcc and ASan/UBSan Test/request-state.c plus the gta4l display host gates</code>. Revision: `144e7c349e11407810321737544ff10869019594`.
- `device`: [PASS: p69 9ceca7e7 -&gt; 2a506bfd, image region 7c691998, tail and all protected regions unchanged; the owner's new RECOVERY f759656c was pinned and unchanged; staging removed.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the A1 image 7c691998 at 100% battery with full readback</code>. Revision: `bb14bafd9a3b7e60b560445c366a581de15fc824`.
- `device`: [PASS: p69 2c210205 -&gt; 0ed2505a, image region 8d9264a8, after-image block/EFS/sec\_efs/manifest/vroots unchanged. The owner was flashing RECOVERY in the same TWRP session, so RECOVERY changed d5268b74 -&gt; 5741d3df by owner action, not by the write; the write covered p69 blocks 0..20921 and the full readback matches image+tail. The script stopped at the recovery check; post manifest/vroots checked separately and matched. Staging removed; not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the E image 8d9264a8 at 99% battery with full readback</code>. Revision: `cebee95364e9b64e0559219c3292748144457203`.
- `device`: [PASS: p69 fb4f8c37 -&gt; 2c210205, image region b0f4151b, tail/EFS/sec\_efs/manifest/vroots unchanged; owner-managed RECOVERY unchanged during the write; staging removed; not booted; the saved Display Zoom preference makes the first boot the scaled-path test.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the D image b0f4151b at 100% battery with full readback</code>. Revision: `59ac6a9c5df99ef8d87e2e385966f9d20a0455af`.
- `device`: [PASS: p69 3a41a832 -&gt; fb4f8c37, image region d4ba8259, tail/EFS/sec\_efs/manifest/vroots unchanged; owner-managed RECOVERY unchanged during the write; staging removed; not booted; the Display Zoom test is pending.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the C image d4ba8259 at 97% battery with full readback</code>. Revision: `5ad69526fd4a9e3f5549fab591c73e84b0055ad0`.
- `device`: [PASS: the panic at up=926 printed cp=670/4325/12798/4619 \(670 frames, last 4.325 ms, max 12.798 ms, mean 4.619 ms\), about 31-62x faster than the 143-285 ms baseline; tearing unchanged, the live-scanout limit.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>owner boot of the B measurement image 34c42668 with gta4l-deadline=900</code>. Revision: `87e558f267027091a4b77a0cba85051608b55027`.
- `device`: [PASS: p69 c493a0f4 -&gt; 3a41a832, image region 34c42668, protected regions unchanged; owner-managed RECOVERY unchanged during the write; staging removed; not booted; the gta4l-deadline=900 measurement boot is pending.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the B measurement image 34c42668 at 92% battery with full readback</code>. Revision: `ee0eee387041496730e0fb58074ee28539a88034`.
- `device`: [PASS: p69 e3f83f9c -&gt; c493a0f4, image region dabab686, tail and EFS/sec\_efs/manifest/vroots unchanged; owner-managed RECOVERY unchanged during the write; staging removed; not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the B image dabab686 at 100% battery with full readback</code>. Revision: `f719a15f1b02e18b0666eae53f628b4a9b7b866a`.
- `device`: [PASS \(owner report\): the A2 boot test finished with no display defect; the post-boot store audit was skipped at the owner's request.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>owner boot of A2 50381dfd</code>. Revision: `25a30c04a5f5cd28b5d2818ea5b7f37f30954b38`.
- `device`: [PASS: p69 2a506bfd -&gt; e3f83f9c, image region 50381dfd, tail and all protected regions unchanged; staging removed; not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the A2 image 50381dfd at 100% battery with full readback</code>. Revision: `358108bf137a9e013bbd25a9d34d3537d9df7aae`.
- `device`: [PASS: SpringBoard rendered with no observed display defects; record SHA-256 7b870597, 379,303 pages all two-copy, 0 bad CRCs, 0 regressed or missing \(+3,336 pages\), 1,017,756 advances against the pre-release snapshot; canary, store header, SHNGROOT, GPT, BOOT and protected regions matched.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>owner boot of A1 7c691998 to SpringBoard and a read-only store audit</code>. Revision: `06eec2947bd810ffb2cb0240124896fa0744a178`.
- `device`: [PASS: live SpringBoard on the GOP framebuffer; the status-bar clock advanced.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/hardware.md)
  Command: <code>owner boot of the S5z25 image with the console-base mask</code>. Revision: `fe644051d5bc92d1b5d71abddc06190a68257a53`.
- `device`: [PASS: SpringBoard renders and responds to touch; the UI is slow without a GPU.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/hardware.md)
  Command: <code>owner boot of the T3a BOOT image 12983f9f</code>. Revision: `d6eb9a76ee71dccf3fac7f8eaadf23a9518f3683`.

## Input {#input}

`device-verified`

Components: `QcomGeniSpi`, `ShengHidInput`.

### Hardware and dependencies {#input-inputs}

- Himax HX83102E \(DJ-JDI, CID 0x3307, panel 0x34, firmware 0x8403\) on QUP SE0 SPI 0x04a80000, 10 MHz, mode 3; IRQ TLMM GPIO 80; reset GPIO 31.
- Zero-flash firmware Himax\_firmware\_djn\_jdi.bin from the stock vendor partition: 131,072 bytes, SHA-256 bb4ae5973d32dfffa26506aac0f415e457a4daa3a21eb49da7f6339e9975d286, kept outside every repository.
- ShengHidInput 71a40e76 NativeHidInput \(vendored unchanged\) and IOHIDFamily-2031.120.4 \(207 slots, 56 original methods\).

### Configuration {#input-configuration}

- gta4l-touch=1, gta4l-touch-spimode=3, gta4l-touch-poll=1, gta4l-touch-reset=1, gta4l-touch-hid=1, sheng-touch-hid=1, dk=0; board.toml keeps gta4l-touch-hid=0 in the release arguments.

### Procedure {#input-procedure}

- Vote the QUP clocks, configure the pins, initialize GENI SPI, identify the chip \(no reset, software reset, then GPIO 31\), parse and upload the firmware with the hardware CRC, read the firmware back, poll events and publish them through the HID digitizer \(docs/touch.md\).

### Development findings {#input-findings}

- The daily p8 configuration enables gta4l-touch-hid=1 and sheng-touch-hid=1; the T1 wiring gate now pins HID on, while the T1 bring-up stage had kept it off.
- With gta4l-touch-nt=1 the Novatek probe runs before the Himax gate, so the same payload can report either controller.
- The NT36523 probe can download the ILM/DLM partitions and arm the bootloader CRC \(gta4l-touch-nt-dl=1\) but does not start the firmware; untested, and frames are not decoded.
- Eight shipped Himax blobs split into two layouts: three carry the HX83102E descriptor and five begin with 16-bit words; the classifier pins the split and the driver refuses the unmapped five.
- A default-off NT36523 probe brings up the shared SE0 SPI block, resets the controller, reads its chip ID and panics with one line; firmware download and events are not implemented. Scripts/check-gta4l-novatek-firmware.py validates a blob on the host, and the GPL-2.0-only Arch driver is a behavioural reference only.
- The board embeds every Himax HX83102/02E panel blob present in out/gta4l/firmware-hx83102e and selects one from the bootloader panel name, in vendor order; djn\_jdi is the only panel read on hardware and the only pinned identity.
- Each controller write must be a single chip-select window, and a CONTI dummy read wakes the interface; SPI mode 1 never drove MISO, mode 3 works.
- The interrupt level is read from the TLMM pad input bit and latched; the GIC route stays masked and the board thread polls.
- The producer publishes a dense list of valid physical slots with the slot as the contact ID, scales to 30479x20319 and notifies the consumer outside the hardware lock.
- dk=0 is required so that DriverKit HID matching does not take the digitizer.
- unixnu-nabu ShengNovatekTouch \(156163f\) drives NT36532 maps at 0x1FBxxx, but its own probes found nabu answering only in 0x3F000..0x3F3FF and the nabu device tree uses swrst 0x3f0fe and rd-fast 0x3f310, the same NT36523-family addresses as package/Gta4lNovatekTouch.c; nabu's working touch driver is unpublished. Its download diagnostics are recorded as a reference in docs/nabu-novatek-touch-reference.md; no code is reused.
- H1 \(read-only, 2026-12-06\): the gta4l-handoff-audit=1 probe read PM6125 PON 0x0810 and GPIO5 0xc410 through the SPMI v5 observer \(0x50010000, 256 APIDs, err=0\). The owner pressed Power, Volume Down and Volume Up in that order; each produced exactly one press and one release \(pwr=1/1, vdn=1/1, vup=1/1\). The final status bytes were PON=0x00 and GPIO5=0x01, i.e. all released. Bounce was not separately recorded. HID report 2, wake/long-press and touch coexistence remain open.
- H2 \(2026-12-06\): the HID test image dc6ad41c \(kernel d6d3b6c4, payload c0cfe508, gta4l-buttons-hid=1\) booted to SpringBoard. A Power press blanked/locked the system, so the SPMI poll -&gt; NativeHidInput report-2 sink path works. Volume Up was verified through the screenshot chord and Volume Down through the Power+Volume Down shutdown prompt; there is no volume-only HUD without an audio service. The black screen instead of a powered-off panel is the missing panel power/backlight, not the button path. Touch/gesture unlock was not separately reported.
- Rung 1 \(2026-12-06\): the button poll thread is released with thread\_deallocate\(\); the report-2 path is unchanged.
- Rung 2 \(2026-12-06\): the button poll period is 20 ms; the power/volume chords still use the same report-2 path.
- Rung 2 button result \(2026-12-07\): image 4475a193 did two lock/wake cycles \(pp=2/3/1/1/4/1\) with the 20 ms poll; the chords and slider worked. 2026-12-08: the Himax glue starts its probe thread for the Novatek tokens and exports the HID sink notification; the Novatek diagnostic now downloads and boots in one step, and the HID path publishes through the same ring.

### Completion criteria {#input-completion}

- Touches map to the display \(met\), gestures work \(met\), simultaneous contacts keep stable IDs and release \(plausible, not judged\), read-only PMIC key status verified; Power, Volume Up and Volume Down HID reports verified; the volume HUD is unavailable because audio is absent; long-press power not verified.

### Current limits {#input-limits}

- Only the DJ-JDI panel firmware is embedded; the other panel variants need their blobs and a detection table.
- Multi-touch was not judged because the GPU-less UI is slow. The read-only PMIC key status and the Power/Volume HID path for all three keys are verified; the volume HUD has no audio backend, and long-press power is not verified.

### Next action {#input-next_action}

- Fold gta4l-buttons-hid=1 into the release args with the backlight service; then wake/long-press and touch coexistence. Panel detection and multi-touch remain separate.

### Evidence {#input-evidence}

- `device`: [PASS: Power+Volume Up produced a screenshot and Power+Volume Down opened the shutdown prompt, so both volume report-2 bits are delivered and consumed; Power lock/wake is verified in the same image.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/buttons-audit.md)
  Command: <code>owner boot of the combined image 2527f174 and screenshot/shutdown-chord tests</code>. Revision: `7a45779a6bdadda475d13f88892af6e2e7569973`.
- `device`: [PASS for Power: the system blanked/locked, proving the SPMI poll, NativeHidInput sink and report-2 path. Volume Up/Down show no HUD because there is no audio/volume service; their bits are not independently observed. The black screen is the missing panel power/backlight, not input. Touch/gesture unlock not separately reported.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/buttons-audit.md)
  Command: <code>owner boot of the gta4l-buttons-hid=1 image dc6ad41c (kernel d6d3b6c4, payload c0cfe508)</code>. Revision: `b969d32739b51f1998184e7546d4f045d3ad15a4`.
- `device`: [PASS \(owner report + panic counts\): SPMI v5, 256 APIDs, err=0; Power, Volume Down and Volume Up each produced one press and one release \(1/1 each\); final PON=0x00, GPIO5=0x01 \(released\). HID report 2, wake/long-press and touch coexistence remain open.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/buttons-audit.md)
  Command: <code>owner boot of the gta4l-handoff-audit=1 diagnostic image 071812d7 and 20 s key poll</code>. Revision: `d1c7d4da9f463cb472c685642facf79563c51bd3`.
- `host`: [PASS: protocol simulator with the real blob, T1 wiring and controls, T2 HID wiring and the IOHIDDevice ABI \(207 slots, 56 methods, three pinned code points\).](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/touch.md)
  Command: <code>scripts/test-gta4l-himax-touch.py; scripts/test-gta4l-himax-t1.py --require; scripts/test-gta4l-himax-t2.py --require; scripts/check-gta4l-hid-abi.py against kernel 336d6ae7</code>. Revision: `28e618fde138c33f9271bac3a9e9a3722bef9931`.
- `device`: [PASS: taps land at the touched position; drags and system gestures work in SpringBoard.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/touch.md)
  Command: <code>owner boot of the T2 BOOT image 67a7d6d5 (kernel 336d6ae7)</code>. Revision: `ae89054b6f6f43c7425238191f424196254518e1`.
- `device`: [PASS \(owner reported\): no regression in the requested boot and touch check. Multi-touch was not separately confirmed.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/history.md)
  Command: <code>one owner boot of the T3b handoff regression image (BOOT ead7a8a9, kernel 3b02ce37)</code>. Revision: `3756dd2c7f19ba0a921731c42bddc4560b5ed090`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 610 with its GMU-less firmware set from the stock vendor partition; SMMU stream and power votes not yet inventoried.

### Configuration {#gpu-configuration}

- None yet; the display uses QuartzCore's CPU renderer.

### Procedure {#gpu-procedure}

- Inventory the Adreno 610 inputs, compare with the UniXNU Adreno components, then follow the GPU guide.

### Development findings {#gpu-findings}

- Without a GPU the UI is slow and the first frame takes about six minutes; this is the main usability limit.

### Completion criteria {#gpu-completion}

- GPU submissions complete, fences work, a known image renders and the Metal client presents it.

### Current limits {#gpu-limits}

- No GPU driver.

### Next action {#gpu-next_action}

- Inventory the Adreno 610 firmware, SMMU and power inputs.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Stock device tree: qcom,icnss@C800000 \(WCN3990 family; membase 0x0c800000 size 0x800000, smmu\_iova\_ipa 0xb0000000\), 12 copy-engine SPIs 0x166..0x171, apps-smmu@0xc600000 stream 0x1a0 mask 1 with IOVA pool 0xa0000000+0x10000000, wlan\_msa\_region@51900000 \(1 MiB\), modem qcom,mss@6080000 pas-id 4 with region 0x4ab00000+0x6900000, GLINK edge mpss \(IPCRTR\), RPM over rpm-glink; supplies vdd-cx-mx, vdd-1.8-xo, vdd-1.3-rfa, vdd-3.3-ch0. Bluetooth: bt\_wcn3990 \(qca,wcn3990\). Firmware files and RPM resources not yet inventoried.

### Configuration {#network-configuration}

- None yet.

### Procedure {#network-procedure}

- Inventory the Wi-Fi chip, bus, firmware and interrupts from the stock device tree, then follow the Wi-Fi guide.

### Development findings {#network-findings}

- No network driver work has started. docs/ios-26-hot-wifi-reference.md records the IOS-26-Hot WCN3990 userland bring-up \(modem PAS boot, GLINK/QRTR, WLFW QMI, copy engines, WMI-TLV, a /dev/wlan station boundary\) as a behavioral reference; its /dev/pmem design, SMMU bypass and SM8150 constants must not be copied, and its Linux ath10k provenance is unsettled.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained traffic pass.

### Current limits {#network-limits}

- No network driver.

### Next action {#network-next_action}

- Inventory the Wi-Fi inputs.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Audio DSP, codec and amplifier not yet inventoried.

### Configuration {#audio-configuration}

- None yet.

### Procedure {#audio-procedure}

- Inventory the audio path from the stock device tree, then follow the DSP and audio guide.

### Development findings {#audio-findings}

- No audio work has started.

### Completion criteria {#audio-completion}

- Playback and capture work on each declared route.

### Current limits {#audio-limits}

- No audio driver.

### Next action {#audio-next_action}

- Inventory the audio inputs.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## usb {#usb}

`host-verified`

### Hardware and dependencies {#usb-inputs}

- Apple IOUSBDeviceController, IOUSBDeviceFamily and AppleUSBDeviceMux from the 22H390 kernelcache; derived 21H461 ABI fixture scripts/usb-device-21H461.json \(234 slots, vtable 0xfffffff006e81da0, 0x228-byte instance, shifted named slots/offsets\).
- QSCRATCH/DWC3 USB2 device controller, QUSB2 TUNE2 efuse, PMI632 USBIN/APSD charger status and the apps\_smmu stream 0x120 state; the U2 CDC-ACM fallback enumerates 1209:0001 with serial gta4l-u2.

### Configuration {#usb-configuration}

- 17.7.11: gta4l-usb=31, gta4l-usb-stack=1, gta4l-usb-delay=150, gta4l-usb-return=600, gta4l-r1=1 on the explicit board command line; base prelink roots include IOUSBDeviceFamily and AppleUSBDeviceMux; gta4l\_defconfig force-loads libGta4lUsb.a and libGta4lUsbDevice.a; patches/xnu-10063/gta4l-usb.patch is applied after reset.
- 18.7.12: gta4l-log=1 gta4l-usb=31 gta4l-r1=1 gta4l-usb-return=600 gta4l-usb-stack=1 gta4l-usb-delay=150; configs/gta4l\_18\_defconfig force-loads libGta4lUsb.a and libGta4lUsbDevice.a; 18 prelink roots include IOUSBDeviceFamily and AppleUSBDeviceMux; aks-sls=3 plus union-statfs-fsid and options-nvram patches answer lockdownd pairing checks.

### Procedure {#usb-procedure}

- Run the build-gta4l-usb\* and pairing gates \(test-gta4l-usb.py, test-gta4l-usb-core.c, test-gta4l-pairing.py\), boot with U4 enabled and pair from a host, then verify EnterRecovery -&gt; TWRP and the U2 CDC-ACM ping/reboot.recovery fallback on /dev/ttyACM0 only when the gta4l-u2 device is enumerated.

### Development findings {#usb-findings}

- 18.7.12 hardware verification \(Gen 128-131\): the native U4 controller and AppleUSBDeviceMux enumerate as 05ac:12ab, host usbmuxd connects, lockdownd pairing validates \(including Trust persistence across Gen 132-134 boots without a code change\), and EnterRecovery reaches TWRP through PON/IMEM/PSCI reset. The U2 CDC-ACM path \(1209:0001, serial gta4l-u2\) supports ping and reboot.recovery from /dev/ttyACM0 and is the trust-free fallback.
- 17.7.11 static port: scripts/build-gta4l-usb-device.py selects scripts/usb-device-21H461.json and defines GTA4L\_USB\_ABI\_21H461=1; slot names shift by one virtual \(handleControlRequestState 216-&gt;215, handlePlatformInterest 225-&gt;224, startStack 222-&gt;221\) and instance offsets move 0x1b8-&gt;0x1b0, 0xe0-&gt;0xd8, 0xe8-&gt;0xe0 and 0x1c0-&gt;0x1b8. Gen 140 built the 17 kernel with U4/USB symbols present and all 17 gates passing; no 17 hardware boot was performed, so 17 runtime ABI/pairing remains unqualified.
- 18.7.12 A/B boot timing \(Gen 137-139, same Gen 136 kernel\): first frames were 256.56 s \(U4 on\), 249.36 s \(U4 off mask=1\) and 262.97 s \(U4 delayed past reset\), a 13.6 s spread with U4 inactive; no U4-caused 17 s boot regression was observed. Gen 134's 307.4 s outlier occurred with U4 on the older Gen 131 image.

### Completion criteria {#usb-completion}

- 18.7.12: host enumerates 05ac:12ab, usbmuxd/lockdownd pairing validates, Trust persists, EnterRecovery returns to TWRP, and the U2 CDC-ACM fallback ping/reboot.recovery works.
- 17.7.11: USB archive builds and all static gates pass; hardware enumeration/pairing/recovery still requires a 17 boot.

### Current limits {#usb-limits}

- 17.7.11 USB/U4 runtime is host-verified only and has not been booted; its ABI fixture is derived from the 21H461 kernelcache. 18.7.12 host mode, NCM/Ethernet and sustained transfers are not implemented or qualified.

### Next action {#usb-next_action}

- Flash the 17.7.11 Gen 140 image and verify U2/U4 enumeration, pairing and EnterRecovery on hardware; keep U2 as the trust-free autonomous fallback.

### Evidence {#usb-evidence}

- `source`: [Native IOUSBDeviceController subclass with 21H461/22H390 ABI selection, workloop timer polling and AppleUSBDeviceMux integration.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/package/Gta4lUsbDevice.cpp)
- `host`: [PASS: 17 kernel 85603d95, payload 8efdefc1, BOOT e0d2e852 with USB symbols present and pairing/USB/HID/boot-image gates passing; 18 A/B first frames 256.56/249.36/262.97 s; neither 17 image flashed or booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/ipados-18.7.12-migration-plan.md)
  Command: <code>17 kernel/payload/BOOT build and gates17.sh after static U4/battery backport; 18 A/B images Gen 137-139</code>. Revision: `a00b5cfa54b2857c92a42955ac173e44a9d4c66d`.
- `device`: [PASS: 05ac:12ab enumeration, usbmuxd connection, idevicepair validate, Trust persistence across Gen 132-134, and EnterRecovery -&gt; TWRP.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/usb-native-u4-notes.md)
  Command: <code>owner hardware boots of native U4 images (Gen 128-131, 18.7.12) with host pairing and EnterRecovery</code>. Revision: `a00b5cfa54b2857c92a42955ac173e44a9d4c66d`.
- `device`: [PASS: Gen 141 U4 device config at 187.38 s, host Apple USB at 189.4 s wall, auto-return to TWRP; Gen 97 U2 console enumerated 1209:0001 and reboot.recovery returned to TWRP.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/ipados-18.7.12-migration-plan.md)
  Command: <code>final Gen 141 18.7.12 boot and U2 CDC-ACM ping/reboot.recovery loop</code>. Revision: `a9ca0144521b47303e8692e53ad0f948e8ab8f5e`.

## Power {#power}

`host-verified`

### Hardware and dependencies {#power-inputs}

- Original ApplePMGR consumer in the prelinked kernel; TB128FU original-PMGR bridge \(xVanTuring/UniXNU-tb128fu a9c3863, BSD-2-Clause-Patent\).
- PM6125 over SPMI; L11/L24 eMMC rails and the other bootloader-enabled rails are retained \(docs/pmic-audit.md, docs/power-retention-evidence.md\).
- PMI632 QGauge over SPMI USID 2 \(observer command only; QGauge voltage/current model and PStock P85943 OCV table\), PMI632 charger watchdog/charge-enable APIDs 142/147 \(B3a writes 0x1643 pet and 0x1042 stage-7 recovery only\), PM6125 PON spare 0x088f, IMEM 0x0c12565c and PSCI SYSTEM\_RESET for the R1 recovery reset path.

### Configuration {#power-configuration}

- CONFIG\_XNU\_SHENG\_PMGR=y; sheng-pmgr=2; board.toml archives include build-platform-power.py.
- 18.7.12: gta4l-battery defaults on in Gta4lBattery.c \(gta4l-battery=0 opts out\), gta4l-chg-persist=1 in configs/gta4l\_18\_bootargs, gta4l-r1=1 and gta4l-reboot-probe in diagnostic payloads; patches/xnu/gta4l-battery.patch starts Gta4lBattery and patches/xnu/gta4l-reset.patch adds the R1 start/RB\_QUICK path. 17.7.11: shared sources are built by base board.toml and gta4l\_defconfig, gta4l-chg-persist=1 and gta4l-r1=1 on the explicit command line, and patches/xnu-10063/gta4l-&\#123;battery,reset&\#125;.patch hook bsd\_init in the order battery -&gt; reset -&gt; USB \(lines 815/819/823\).

### Procedure {#power-procedure}

- Run the bridge contract audit against the original kernelcache and the prelinked kernel at every kernel build; boot with sheng-pmgr=2.
- Read GTA4L-BATT p=/u8/service lines and check charging/plug transitions; exercise the R1 tap sequence or EnterRecovery/U2 reboot.recovery and confirm GTA4L-R1 reset recovery=1 reaches TWRP; keep IOPMPowerSource reads and B3a writes on their allowlisted APIDs only.

### Development findings {#power-findings}

- Every boot since the RAM-root fixture runs through the PMGR bridge with no AMFI bypass.
- The Mu-Silicium PMIC exit path cannot reach the LDO control registers, so rails depend on the bootloader's state \(docs/spmi-0x28-analysis.md\).
- 2026-12-18: 18.7.12 hardware verification \(Gen 68-77\) covers the read-only QGauge IOPMPowerSource service \(percentage, voltage/current, charging state\) and the B3a watchdog keeper \(pet every 15 s; stage-7 recovery rate-limited; C-to-C PD not detected\). R1 recovery reboot is hardware-verified on 18.7.12 \(Gen 85 button sequence; Gen 131 EnterRecovery auto-boot -&gt; PON/IMEM/PSCI reset -&gt; TWRP\). The shared battery and reset sources were statically backported to 17.7.11 with a 17-context bsd\_init patch; Gen 140 built kernel 85603d95, payload 8efdefc1 and BOOT e0d2e852 with battery/reset symbols present and all 17 gates passing, but no 17 flash or boot was performed. Static 21H461 IOPMPowerSource API check matches 22H390; 17 runtime registration/powerd behavior remains unverified.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; sleep and resume restore their dependents.
- 18.7.12 battery/charging and R1 recovery are device-verified; the 17.7.11 battery/reset build is host-verified only and still needs hardware qualification.

### Current limits {#power-limits}

- No general clock, regulator, thermal or sleep/resume backend; battery/charging and R1 recovery reset are verified on 18.7.12 and statically built only on 17.7.11 \(17 runtime unqualified\).
- B3a keeper writes only watchdog pet \(0x1643\) and stage-7 charge-enable recovery \(0x1042\); ICL writes remain unapproved and the USB-C to USB-C PD charger is not detected.

### Next action {#power-next_action}

- Boot the 17.7.11 Gen140 image on hardware to qualify its battery/powerd and R1 reset runtime, then add a thermal limit.
- Validate 18.7.12 charging behavior across plug/unplug cycles and C-to-C adapters if supported.

### Evidence {#power-evidence}

- `source`: [Original-PMGR bridge adapted with credit from TB128FU a9c3863; linked into every kernel with sheng-pmgr=2.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/package/ShengPlatformPower.cpp)
- `host`: [PASS: 17 kernel 85603d95 \(two passes\), payload kernel 6776b1a0, payload 8efdefc1, BOOT e0d2e852 \(85,696,512 B\); battery/reset/USB symbols present and all 17 gates pass. Not flashed or booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/ipados-18.7.12-migration-plan.md)
  Command: <code>17 kernel/payload/BOOT build and gates17.sh after static battery/B3a backport (Gen 140)</code>. Revision: `a00b5cfa54b2857c92a42955ac173e44a9d4c66d`.
- `device`: [PASS: GTA4L-BATT service published with percentage/voltage/current/charging state; B3a keeper pet verified every 15 s with rate-limited stage-7 recovery; no panic or ENOSPC.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/battery-charging-audit.md)
  Command: <code>owner hardware boots of battery/charging rungs with gta4l-log=1 (Gen 68-77, 18.7.12)</code>. Revision: `a00b5cfa54b2857c92a42955ac173e44a9d4c66d`.
- `device`: [PASS: R1 button sequence and EnterRecovery auto-boot off reached PON/IMEM readback and reset recovery=1 into TWRP with no panic; final Gen 141 boot auto-returned to TWRP after 636.98 s.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/ipados-18.7.12-migration-plan.md)
  Command: <code>owner R1/EnterRecovery runs on Gen 85 and Gen 131 (18.7.12) and final Gen 141 boot</code>. Revision: `a9ca0144521b47303e8692e53ad0f948e8ab8f5e`.

## Image assembly {#packaging}

`device-verified`

### Hardware and dependencies {#packaging-inputs}

- iPad7,1 17.7.11 21H461 kernelcache f18b4df8; trust cache 7416ca4f from the public IPSW; 6 GiB packed Data seed pristine-6g.dbr \(sha256 3b959b57, 2,601,248 bytes\) bound by its volume UUID; unique chip ID from the tablet; baseline boot image with firmware 1e8a3132 and DTB dc4c719d.

### Configuration {#packaging-configuration}

- board.toml \[package\] unixnu=../UniXNU, boot\_partition\_bytes=100663296, \[package.defconfig\] ipados-17.7.11-21H461=gta4l\_defconfig; \[payload\] size\_mib=80 and \[payload.adt\] packed\_data\_ramdisk=true with owned\_memory\_size=0x7c000000; \[payload\] kernel\_args carries the p8 daily list \(49 tokens, 878 bytes\).
- .github/workflows/package.yml runs scripts/package.sh on macOS with UniXNU 46dfb8c and gta4lunix/Mu-Silicium 4a6084d; publication is disabled.

### Procedure {#packaging-procedure}

- scripts/package.sh --os ipados-17.7.11-21H461 --no-deps with --data-ramdisk, --owner-trust-cache and --unique-chip-id; on a fresh checkout audit pass 1 and rebuild with GTA4L\_STORAGE\_ABI\_DIR; then scripts/check-gta4l-preflight.py --release --package-manifest and one BOOT-only write \(docs/building.md, docs/flashing.md\). The diagnostic builder remains for diagnostic personalities.

### Development findings {#packaging-findings}

- The 2026-12-05 display D pin moves UniXNU to 46dfb8c, which carries GopFramebuffer 5d28aff in both the catalog revision and the submodule gitlink.
- The 2026-12-05 display C pin moves UniXNU to 619c50d, which carries GopFramebuffer 37d6b8d in both the catalog revision and the submodule gitlink.
- The 2026-12-05 display B pin moves UniXNU to a45c3ac, which carries GopFramebuffer 2cab548 in both the catalog revision and the submodule gitlink.
- The 2026-12-05 display A2 pin moves UniXNU to 753ab5e, which carries GopFramebuffer 48874db in both the catalog revision and the submodule gitlink.
- The 2026-12-05 display A1 pin moves UniXNU to 9169a55, which carries GopFramebuffer 144e7c3 in both the catalog revision and the submodule gitlink. The workflow ref, docs and the display area were updated together; the unixnu gitlink-reset build hazard is recorded in the display area.
- The diagnostic builder has an owned-memory override and a scratch personality; the failed 0x7fe00000 survey and the 0x7c000000 candidate are recorded.
- A fresh-clone release under /tmp/release-neutral \(UniXNU f250dae, device b67bb4e, Mu-Silicium 4a6084d\) passed verify with kernel cd588e7c, payload 64c2fec3 and BOOT a825c37c; the boot-image check passed. The kernel hash is path-dependent \(XNU embeds source paths\), so e08e9c17 reproduces only from the same checkout path. The run used the qualified e08e9c17 kernel and audit as the staged previous-kernel input; the pass-1 bootstrap archives still need a previous kernel.
- The clean rebuild fixed public-checkout gaps: ArmCpu 7912f68 and DarwinBoot 3f2f304 are published on the forks gta4l branches, the toolchain builds unifdef 2.12, \[firmware\] submodules includes Binaries, and the archive link checks accept bootstrap reports.
- The release fits BOOT: board.toml sets an 80 MiB payload, so boot.img is 85,696,512 bytes and verify passed. The diagnostic builder still produces the same payload contents \(the p8 argument set is equal\), and it strips board store and diagnostic arguments before applying a requested personality.
- The Mu-Silicium gta4l DTB now already carries the three touch nodes, so fdtput -c failed in the pack step; bootimg now accepts an existing node and sets its properties \(UniXNU 24593a9\).
- check-gta4l-preflight.py --release reads payload.json and package.manifest.json and binds the package outputs and the exact Data seed DBR; the 2026-12-05 release run passed 34/34 gates.
- The payload step takes \[payload\] entry\_probe\_script, so this repository owns the probe and panic-screen patcher; scripts/test-gta4l-probe-output.py pins its output, and the workflow pins UniXNU 9169a55 for the hook and the display A1 driver.
- The preflight binds the BOOT and kernel hashes and has no override; the flash procedure refuses any image without a passing report.
- The workflow host gate now pins UniXNU 46dfb8ce, matching .github/workflows/package.yml.
- 2026-12-18: 18.7.12 uses explicit 88 B command line + 40 compiled defaults/824 B \(effective 913 B; diagnostic 1,008 B/1,009 with NUL\) with gta4l-boot-logo=1 explicit. Final 18 Gen 141 BOOT b89798bc \(payload db1ad293, kernel 78654d75\) was flashed BOOT-only with full readback and booted \(first frame 250.86 s, log generation 138, 0 missing/torn\), then auto-returned to TWRP. 17.7.11 after the static battery/B3a backport rebuild is kernel 85603d95, payload 8efdefc1, BOOT e0d2e852 \(not flashed\).

### Completion criteria {#packaging-completion}

- Kernel, payload and boot image build, pass the preflight and fit BOOT \(met\); the release flow produces a flashable image \(met on the host with 34/34 gates; the release boot chain is flashed to BOOT with full readback and booted once\).

### Current limits {#packaging-limits}

- The release boot chain is booted and audited \(375,967 pages, 992,366 advances\); p8 remains the previous qualification image.
- The CI runner lacks the private inputs \(Data seed, trust cache, storage-ABI audit, staged board inputs\), so package.yml still stops at build.
- The Data seed is built with macOS tools and shared between maintainers; a new seed needs a new UUID and a kernel rebuild.
- The 2026-12-05 image was built from a checkout under a private home path; a publishable artifact needs the neutral /src rebuild because firmware PE debug data embeds the build path.

### Next action {#packaging-next_action}

- Owner boots the release image once; then compare it with p8 and decide whether it replaces the T5 baseline in docs/building.md.

### Evidence {#packaging-evidence}

- `host`: [PASS: kernel d608d7c9, payload ddaafe20, BOOT 8a83e00c \(85,696,512 B, 936-byte command line, no gta4l-log or deadline\), exact-kernel audit d608d7c9 \(190 slots, 181 bindings\), 37/37 preflight. Host-qualified, not flashed.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>scripts/package.sh --os ipados-17.7.11-21H461 --no-deps from merged main, then check-gta4l-preflight.py --release</code>. Revision: `d721afcb5020dcd5b8811ff3547dcd59d85f0469`.
- `host`: [PASS: kernel 6b840340, exact-kernel audit storage-abi-display-a1b \(190/181\) and 34/34 preflight. Placeholder-seed payload 422006af / BOOT 9a9cc7db; private-seed flash candidate payload 78e93428 / BOOT 7c691998. Host-qualified; not flashed.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>unixnu release with the A1 display pin (UniXNU 9169a55, GopFramebuffer 144e7c3)</code>. Revision: `5540d25dfb6dfab11814b3586cfaf746878e939f`.
- `host`: [PASS: verify; kernel cd588e7c, payload 64c2fec3, BOOT a825c37c \(85,696,512 bytes\); boot-image check pass. The kernel hash differs from e08e9c17 because XNU embeds source paths. Host-qualified, not flashable.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>fresh-clone release under /tmp/release-neutral (UniXNU f250dae, device b67bb4e, Mu-Silicium 4a6084d)</code>. Revision: `b67bb4eb54e1a8f73c44412648cb88a72247b26a`.
- `host`: [PASS: verify; kernel e08e9c17 \(the p8 kernel\), payload 3fb1d284 \(83,886,080 bytes\), BOOT 9703bb6a \(85,696,512 bytes\); boot-image check pass; exact-kernel QEMU storage audit e08e9c17 \(190 slots, 181 bindings\) in out/gta4l/storage-abi-release-24593a9; preflight 34/34. Not booted.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>scripts/package.sh --os ipados-17.7.11-21H461 --no-deps (UniXNU 24593a9, RamBlock 33ed000, gta4lunix/Mu-Silicium 4a6084d) and check-gta4l-preflight.py --release</code>. Revision: `24ae022a678f00229d12f55a297874a523e080c8`.
- `device`: [PASS: 20,922 blocks written; post p69 9ceca7e7; image region 9703bb6a; tail, RECOVERY, EFS, sec\_efs, manifest and both vroots unchanged. The owner booted it and used iPadOS; the read-only audit record SHA-256 94a99019 found 375,967 pages \(+2,620\), all two-copy, 0 anomalies and 992,366 cumulative advances \(+26,756\); p69, SHNGROOT, canary and protected regions matched.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>BOOT-only write of the release image 9703bb6a with full readback at 100% battery (pre p69 cee06047)</code>. Revision: `39777bc8fda2249db955a1c0c285a3b5e01be2f2`.
- `host`: [PASS: payload fda8aa75, BOOT 12983f9f \(85,688,320 bytes, first 4 KiB 76299cd8\), preflight 29/29.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/building.md)
  Command: <code>payload, packaging and preflight for T3a (kernel 336d6ae7)</code>. Revision: `d3eb3c64bb41c1221d502b581971aba29844a7b3`.
- `device`: [PASS: 20,920 blocks written and read back, full p69 ca78c6f5, protected partitions and userdata objects unchanged; the image boots to SpringBoard.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/flashing.md)
  Command: <code>verified BOOT-only write of 12983f9f and one owner boot</code>. Revision: `d6eb9a76ee71dccf3fac7f8eaadf23a9518f3683`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- Owner photographs of the compact panic screen; no serial transport \(QEMU has no Apple-compatible serial\).

### Configuration {#diagnostics-configuration}

- gta4l-deadline=SECONDS panics with the diagnostic lines; gta4l-sample=SECONDS sets the early sample; the panic lines carry storage, display, timer, cpufreq and touch summaries.

### Procedure {#diagnostics-procedure}

- Build one rung per question, preflight it, write it once, boot it once and read the panic lines; host tests in scripts/test-\*.py run without a device.

### Development findings {#diagnostics-findings}

- The Legacy display builder now requires the previous kernel to export FlushPoC\_DcacheRegion and the cached-source object to reference it, so the Copyback path cannot bind silently; the copy/fill path stays GPR-only.
- The display probe now publishes its client table under an IOLock with acquire/release ordering, dedups repeated objects and refuses to overwrite a live slot; the Legacy display builder checks the 256-slot vtable copy against the compiler-qualified 186-slot IOUserClient base. The first-frame pixel scans default off and gta4l-fb-scan=&lt;n&gt; restores them.
- The diagnostic payload builder strips every key a diagnostic personality or the store owns from the temporary board.toml before UniXNU reads it, so a diagnostic build never inherits the board p8 store and personality arguments; the builder self-test and test suite cover the strip. The T1 wiring gate now expects gta4l-touch-hid=1, matching the daily image.
- The diagnostic payload builder accepts an owned-memory override; the 0x7fe00000 survey failed at DarwinBoot with a 1,996.6 MiB run, and the next read-only candidate uses 0x7c000000.
- The block-adapter host check compiles the RamBlock-enabled configuration and requires all six store callbacks and the CMD24 reference.
- The eMMC host harness models single-sector CMD24 success, data CRC, timeout, withheld completion, an R1 error and a card that never reports ready; the write path has its own mutation control.
- The Data-store policy has a host harness and a read-only layout audit; both refuse without a complete plan, and the audit never authorizes a media write.
- The T1 wiring test follows the split main-CRC check and the generated panel header, so a refactor that moves either is caught.
- scripts/build-gta4l-himax-touch.py embeds every Himax panel blob it finds and generates Gta4lHimaxPanels.h; scripts/test-gta4l-himax-panels.py checks the vendor list, order and generated table.
- The panic screen and entry bars are produced by this repository's scripts/patch-gta4l-entry-probe.py and gta4l-panic-screen.c; their output is pinned per booted kernel.
- One image per boot made every result attributable; the full rung records are in the maintainer-local, unpublished tag archive/bringup-history-20261129.
- Printing raw hardware values \(timer INTID, console base, TLMM pad bits\) found faults that assumed defaults hid.
- Preflight passes the selected kernel to the storage ABI test and rejects missing inputs when an explicit audit is requested.
- Rung 3 added gta4l-pcore-preference.patch: the non-Edge perfcontrol stub now writes the pset masks and the call sets 0xF0; the 8446635b panic line shows the intended A73 shift.
- The Rung 3 gate scripts/test-gta4l-pcore-preference.py checks the non-Edge stub body, the 0xF0 call and its placement between the frequency write and the scratch allocation; check-gta4l-preflash.py runs it as pcore-preference.
- The opt-in gta4l-log=1 writer gives the panic and hang diagnostics a persistent msgbuf for the first time: a 16 MiB window in userdata's unused tail reserve, two alternating header slots, data blocks with generation/sequence/offset/CRC32, a one-second flush through the qualified ADMA2 slot path, an independent failure latch, a TWRP read-only pull script and a host decoder. The plan, ring, codecs, decoder and five source mutations are host-tested; the release arguments leave the window off. The first diagnostic boot captured 233,528 bytes of real dmesg in 212 blocks with no holes or torn blocks; the panic line stays screen-only by design. The storage stack-frame check now bounds storeOpen -&gt; storeVerifyGpt -&gt; discoverUserdata; the qualified chain sums 2560 B, and discoverUserdata stays under 1536 B.
- 2026-12-18: 18.7.12 explicit boot arguments must carry gta4l-boot-logo=1 because the UniXNU boot menu \(BootSplashRequested\) and DarwinBoot \(DrawBootLogo\) scan only the explicit command line; compiled defaults are 40 args/824 B and the full U4 diagnostic line is 1,008 B \(1,009 with NUL\). 17.7.11 carries 51 explicit args/972 B \(984 B with gta4l-log=1\) and uses entry\_probe\_panic\_cave 0xfffffff0074365a8 for the 0xa47-byte panic screen \(0x14 spare\), while 18 keeps 0xfffffff0074be04c. scripts/test-gta4l-boot-args.py enforces both limits and trailing defaults; scripts/check-gta4l-log-window.py requires gta4l-log=1 off release arguments/defaults. The 17-context battery/reset/USB patch chain and preflight gates were updated for both profiles; Gen 137-141 log generations 135-138 decoded with 0 missing/torn blocks.

### Completion criteria {#diagnostics-completion}

- Each milestone has a reproducible command, a matching source and image revision, and a readable result.

### Current limits {#diagnostics-limits}

- Panic transcriptions are owner photographs, not serial captures.

### Next action {#diagnostics-next_action}

- Decide whether the release arguments keep the gta4l-log=1 window off; add a panic-context flush only if the screen-only panic line proves insufficient.

### Evidence {#diagnostics-evidence}

- `device`: [PASS: the gta4l t1 line reported st=8/0, fw=8403/3307/34, dn=10 up=10 max=2 and no errors.](https://github.com/gta4lunix/UniXNU-gta4l/blob/669fcb255ca7b5e412d9010b1f3bf9387b16b9d2/docs/touch.md)
  Command: <code>owner boot of the T1h BOOT image 8219f7fd with gta4l-deadline</code>. Revision: `a23abd91a75c3ffd15782f0008ea9c64c0cad19e`.

</div>
