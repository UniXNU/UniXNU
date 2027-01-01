# OnePlus 11 5G CPH2451

[justinthebergejr/UniXNU-salami](https://github.com/justinthebergejr/UniXNU-salami)

<div v-pre>

OnePlus 11 5G CPH2451 \(salami\), SM8550-AB, 16 GiB / 256 GiB, iOS 27.0.1 \(24A446\) with the iPhone17,2 identity. Boots to the Home Screen from the unixnu partition with touch, GPU, Wi-Fi, Bluetooth audio, speakers, microphone, vibration and USB working on one phone \(docs/known-issues.md\). Motion and light sensors, cellular and cameras do not work. Findings that start with Salami are this phone's; the other text and evidence is inherited from aston and sheng.

Source record: [porting.toml](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/porting.toml), `a524edc77e6ec044dc9c99c2df86da143a4e6039`.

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
| [bluetooth](#bluetooth) | `implemented` |
| [usb](#usb) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [arm64e-os](#arm64e-os) | `implemented` |

## Configuration {#configuration}

`implemented`

### Hardware and dependencies {#configuration-inputs}

- UniXNU 5dc00d201496a1e7a72d1f5db23f041eb94ace1c, SM8550 97665e28578483082b674e8375a8fa65f4cf49cf, XNU ac9718fb1af618d5ce8678d0dc6e8a58f252216f.

### Configuration {#configuration-configuration}

- board.name=salami, os\_profile=ios-27.0.1-24A446, kernel.defconfig=salami\_ios27\_defconfig.
- The first archive stages the pinned RamBlock publication patch before either source-storage or RamBlock compilation.

### Procedure {#configuration-procedure}

- Run the package workflow with the original installation seed, then inspect effective source pins and patch order.

### Development findings {#configuration-findings}

- Salami \(2026-12-30\): board.name=salami, os\_profile=ios-27.0.1-24A446, salami\_ios27\_defconfig, UniXNU pin 00f47f6 with the patches in unixnu-patches/. tools/build-local.sh builds it on a Mac. New features sit behind built-in boot arguments \(package/BootWatchdogPolicy.c\) and boot menu entries \(tools/deploy.sh\).
- ArmCpu 93a5030 defaults armcpu-edge to zero, skipping ml\_cpu\_init\_completed. Aston now selects armcpu-edge=1 after fixing the board Edge matrix.
- The RamBlock fix is applied to an isolated build-tree copy; revision and normalized source SHA-256 are checked and source.json records the patched input. Shared checkouts and source pins are unchanged.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- No local.toml or unixnu.lock was present during this change. Full macOS kernel compilation and device results remain pending.

### Next action {#configuration-next_action}

- Keep the pin; take single upstream changes as patches after checking them on the phone.

### Evidence {#configuration-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [Implementation and configuration described in this section](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/board.toml)
- `source`: [The sheng-lite=2 profile disables com.apple.iconservices.iconservicesagent in addition to the sheng-lite=1 jobs. Salami sheng-store=1 starts the stock fairplayd.H2 and adid jobs under either light mode. Explicit disabled-job labels still take precedence. The production policy host fixture covers the default and test entries.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/scripts/check-boot-watchdog-policy.py)
- `device`: [Reference sheng observation, not aston verification: Boot 50d4021e7 with sheng-lite=2 recorded no iconservicesagent PID or associated main-thread wait. Settings opened. All app icon artwork was missing from the photographed Home Screen and Dock. The continuous-HID flip median changed from 15.358 to 9.631 ms and P99 from 43.232 to 46.384 ms.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch4.img</code>. Revision: `fe636ce2c24b5f5ef406e2dc70504d2573f00092`.
- `source`: [On 24A446, iconservicesagent runs on demand with FORCE\_SOFTWARE\_RENDERER=0 and CI\_ENABLE\_METAL\_GPU=0. The stock J820 Jetsam profile sets a 15 MiB inactive hard limit and a 1,224 MiB active soft limit.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/board.toml)
- `device`: [Reference sheng observation, not aston verification: On 24A446 boot 41dcdcce, iconservicesagent PID 168 obtained the Adreno 740 Metal device and created a command queue. Eight completed command buffers contained 149 draws. The kernel recorded 495 paired submissions and retirements with zero replays. No fault or exit of that agent was recorded through the 240-second export.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot ico4.img</code>. Revision: `1c0d9770f6b3cf8de565ba793146c8d5427b979f`.
- `device`: [Reference sheng observation, not aston verification: On cold-cache boot 41ee75ce, the Home Screen displayed complete Settings and App Store icons. The 56 px Wi-Fi, Battery and About cache variants were transparent. All 488 GPU submissions from iconservicesagent PID 139 retired. Launchd recorded a per-process Jetsam termination after 173.752 s.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot ico4-lock-fix.img</code>. Revision: `571fcc972a4ea3e8c402183ba98a0a8f67a4750a`.
- `source`: [Aston CPU and storage candidate fix; host checks and remaining device checkpoints are described in reports/cpu-storage-fix.md.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `ShengPreflight`.

### Hardware and dependencies {#firmware-inputs}

- uefi-sheng firmware, stock firmware DTB, GOP handoff, PSCI SMC interface and vendor firmware inventory.

### Configuration {#firmware-configuration}

- firmware.dsc = Platforms/Xiaomi/shengPkg/sheng.dsc; firmware.config = sheng.
- proprietary-files.txt records input paths and provenance.
- The firmware DSC and FDF embed UniXNU, UniXNUDxe, DarwinBoot, UniXNURamDiskDxe, DiskIoDxe and FAT support.

### Procedure {#firmware-procedure}

- Run ./unixnu build firmware -D ../UniXNU-sheng --uefi ../uefi-sheng.
- Record the firmware commit, output FD and handoff memory map before a boot attempt.
- Build the payload, then run ./unixnu bootimg with the firmware DTB. Inspect boot.json ramdisk\_bytes and the required firmware modules.

### Development findings {#firmware-findings}

- Salami \(2026-12-30\): Mu-Silicium salamiPkg with salamiPkg patch boots the payload through fastboot boot; framebuffer 1080x2412. 8, 12 and 14 GiB payload settings have started on the phone.
- The firmware DTB is an input to boot-image assembly. XNU consumes the separately generated ADT.
- The sheng preflight component belongs with board integration and its firmware requirements.
- The shared UniXNURamDiskDxe reads the Mu-Silicium entry-argument HOB and FDT initrd range to publish the payload block device. ShengBootMemoryDxe owns memory expansion.
- Configured menu entries require a payload FAT filesystem containing EFI/UniXNU/unixnu.toml. Check the UNIXNURAMDISK initrd block-device status when entries are absent.
- fetch-sheng-dts.py writes the firmware device tree at build/sheng/sheng.dtb and the copy the GPU generators bind to at build/adreno-firmware/sheng.dtb.
- firmware/novatek/novatek\_nt36532\_n81a\_fw\_csot.bin is the pinned touch firmware of proprietary-files.txt; the build reads the extracting machine cache first and this copy on a clean checkout.
- board.toml \[firmware.image\] pins the official fastboot archive \(url, SHA-256, MD5, bytes\); the firmware preflight downloads it, streams out only the porting inputs, deletes the archive and generates Binaries/sheng in the firmware checkout from them. No extracted binaries live in any repository.
- A completed extraction skips both scripts: porting-inputs.json records the archive as deleted with the pinned source url and SHA-256, so a rerun rebuilds Binaries/sheng without downloading again.
- The extraction skip sits after the board.toml \[firmware.image\] load: it compares against the pinned table, which the first lines of the script have not read yet.
- import-sheng-uefi.py regenerates Binaries/sheng only when its manifest differs from the cache: a matching tree is left in place.
- Wi-Fi firmware files are pinned by firmware/wcn7850/manifest.json and packaged under the shared Data directory; VFS loading waits for addon installation.
- Bluetooth firmware and NVM files are pinned by firmware/bluetooth/manifest.json and staged by scripts/stage-bluetooth-firmware.py under firmware/qca in the Data addon.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Inherited sheng implementation notes below are reference material, not an aston hardware qualification.
- Boot-image assembly requires the selected firmware DTB and proprietary input files.

### Next action {#firmware-next_action}

- Start without a computer \(docs/known-issues.md \#12\).

### Evidence {#firmware-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [Implementation and configuration described in this section](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/proprietary-files.txt)
- `source`: [Shared FDT initrd block-device publication; board memory policy remains in uefi-sheng.](https://github.com/UniXNU/UniXNU/blob/8d157ee18ae9c4d518aba28cb3040a84e860dcd1/package/UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.c)
- `host`: [Reference sheng observation, not aston verification: 2026-10-26: DEBUG firmware and a 219283456-byte boot image built for the minimal arm64e kernel. DarwinBoot accepts arm64e capability bits. The kernel was relinked with legacy threaded starts, all 103192 fixups were walked, and the source corecrypto HMAC was regenerated after the entry and panic probes. Prior notes report fastboot download and boot returned OKAY; kernel and userspace execution remain unobserved. This handoff only rechecked the existing image SHA-256 against the archived manifest; it did not boot this image. The recorded base revision has uncommitted build changes.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados26-boot-build.json)
  Command: <code>shasum -a 256 ../UniXNU/out/sheng/ipados-26.5.2-23F84/sheng_ipados26/boot/boot.img</code>. Revision: `2ab05c11ae80e8b59dac2d312f627e78cacc0fca`.

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- Eight SM8550 CPUs: cpu0-2 A510, cpu3-6 A715/A710, cpu7 X3. EPSS frequency domains contain 3, 4 and 1 CPUs.

### Configuration {#cpu-configuration}

- dts/salami.dts exports E/P cluster types. armcpu-edge=1 enables cross-cluster scheduler initialization. sheng-cpufreq=4 uses the governor.

### Procedure {#cpu-procedure}

- Apply the complete selected patch series and run scripts/check-aston-cpu-storage.py against the patched XNU and pinned RamBlock.
- On the phone, record per-CPU startup, idle counts, busy share, frequency votes, frame latency and battery current.

### Development findings {#cpu-findings}

- Salami \(2026-12-30\): all eight CPUs run; E/P cluster types come from dts/salami.dts and sheng-cpufreq=4 governs. A recording showed the render server's encoding thread on CPUs 3 to 6 while CPU 7 \(X3\) was mostly idle. sheng-prime-core=1 makes the scheduler prefer CPU 7; built, not measured on the phone.
- The former policy forbids P-to-E migration for high QoS but allows it for lower QoS, violating the XNU non-decreasing-strictness invariant used by early-exit searches.
- The replacement preserves P preference for foreground work, permits weighted P-to-E spill at all QoS levels, and since iOS boot 7 the mirrored weighted E-to-P spill. The XNU matrix assertion is restored.
- Missing or offline processors return UINT64\_MAX. The governor rebases those samples and regressing counters instead of treating a parked CPU as 100 percent busy.
- iOS boot 7 \(diag, 390 s\): with E-to-P closed, utility and background work \(their buckets prefer the boot cluster\) kept the three A510 cores at 100 % and 2016 MHz from 140 s to 350 s while the A715/A710 and X3 domains stayed under 20 % busy. No performance controller recommends thread groups to P here. E-to-P is now weighted\_spill; scripts/check-aston-cpu-storage.py runs XNU's monotonicity and transitivity validators over the E, P, P psets.
- iOS boot 8 \(default entry, 370 s\): the A715/A710 domain averaged 2043 MHz with its busiest CPU 42 % busy at 300 s, the E domain stayed at 2016 MHz from 108 to 220 s, the L3 at its top vote throughout. The governor now has no P-domain floor outside a touch boost \(sheng: half the top level\), jumps to 60 % of the top on a 90 % busy window instead of to the top \(as Android's uag hispeed\), and votes the L3 at the highest domain share of its maximum \(sheng-cpufreq-pfloor-pct, -hispeed-pct, -l3 restore sheng's behavior\).
- Idle cores only executed WFI. The kernel runs under Gunyah, which traps WFI and blocks the vCPU, so a physical core and its cluster stay at the shallowest level unless the guest asks PSCI for a power-down state; Android does \(kalama.dtsi: CPU rail-pc 0x40000004, cluster l3-off 0x41000044, APSS llcc-off 0x4100c344\).
- unixnu-patches/ArmCpu/0001-psci-cpu-suspend-idle.patch registers a processor\_idle hook: XNU calls it before its WFI and again from cpu\_idle\_exit. With armcpu-idle=2 \(all but the boot core\) or 3 \(all, plus the cluster state for long idle\) it asks CPU\_SUSPEND with the kernel reset vector as entry when the virtual timer is at least 10 ms away, with the timer armcpu-idle-early-us \(2 ms\) early. A powered-down core returns through resume\_idle\_cpu and arm\_init\_idle\_cpu \(XNU sets every booted core's reset handler to it\); the hook then restores the GIC CPU interface and the timer's compare value. Three wake-ups more than 50 ms late, or a refused CPU state, turn it off. The default \(armcpu-idle=1\) only reads PSCI\_VERSION and PSCI\_FEATURES\(CPU\_SUSPEND\). BootLog \[idle\].
- iOS boot 9 \(armcpu-idle=3, 318 s\): PSCI\_VERSION 1.1 \(0x10001\) and PSCI\_FEATURES\(CPU\_SUSPEND\) 3 \(extended state IDs, OS-initiated mode supported\), stop=0, but no core made a single request. The kernel's idle loop ran 0.7 to 1.7 million times per core \(2,300 to 5,400 entries per second\), the cores were 49 to 87 % busy and Preferences alone woke the CPU 7354 times per second for 6 s. Either XNU never called the hook or every wake-up was nearer than 10 ms. Android's idle states \(live devicetree\): silver-c4 entry 550 us, exit 750 us, min residency 6700 us; gold-c4 600/1300/8136; gold-plus-c4 500/1350/7480; cluster-d4 0x41000044 750/2350/9144; cluster-e3 0x4100c344 2800/4400/10150. The hook now counts its entries, entries with the timer off or masked, and entries whose deadline was under 1 ms, 1 to 4 ms and 4 ms to the threshold away, and the farthest deadline; BootLog prints them as n&lt;entries&gt;/&lt;off&gt;/&lt;1ms&gt;/&lt;4ms&gt;/&lt;threshold&gt; f&lt;ms&gt;.

### Completion criteria {#cpu-completion}

- The ordered patch series applies, native policy fixtures pass, all enabled CPUs start, and measured UI latency and power improve without scheduler warnings.

### Current limits {#cpu-limits}

- The E-to-P spill has no device result yet. Boot 7 drew up to 2.7 A from the 2S pack with every domain at its top level; the mid domain was throttled in 1799 of 16113 busy windows \(lowest 499 MHz\). L3 remains at the inherited maximum vote; deep idle and thermal feedback are not implemented by this change.

### Next action {#cpu-next_action}

- Compare Run all in Salami Test with sheng-prime-core on and off.

### Evidence {#cpu-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [Implementation and configuration described in this section](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/dts/sheng.dts)
- `device`: [Reference sheng observation, not aston verification: Boot da1dbd496 recorded 6,680 exact SpringBoard samples with CPU IDs, 6,679 ready Arm PMU readings, 8,485 DVFS windows and main-thread Mach wait durations. The five busy long flips had maximum votes in all 82 governor windows. A synchronous XPC wait involving iconservicesagent overlapped 4.444 seconds of a flip gap.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch3.img</code>. Revision: `948a8b8696e56c0ab74a4a1ee22753744ea462e3`.
- `source`: [Aston CPU and storage candidate fix; host checks and remaining device checkpoints are described in reports/cpu-storage-fix.md.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/patches/xnu-12377/aston-edge-policy.patch)
- `host`: [Windows native policy, publication and capacity fixtures passed. API stand-ins do not qualify XNU, APFS or phone hardware; area remains implemented.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/reports/cpu-storage-fix.md)
  Command: <code>python scripts/check-aston-cpu-storage.py --xnu .cache/xnu-verify --ramblock .cache/RamBlock --cc .cache/toolchain/ziglang/zig.exe cc</code>. Revision: `c72ab4e2aa75727569162823cac20100b4c36703`.

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Handoff DRAM at 0x80000000 with size 0x80000000; splash reservation at 0xb8000000 with size 0x2b00000.
- Payload owned-memory request is 0x130000000. Device DMA requires controller stream IDs, address widths and ownership.

### Configuration {#memory-configuration}

- device\_tree.source = device:dts/sheng.dts; include\_dirs = \[soc:dts\].
- payload.adt.owned\_memory\_size and firmware reservations describe separate allocations.

### Procedure {#memory-procedure}

- Compare firmware RAM ranges, reserved regions, DTS ranges and ADT memory-map entries.
- Check DMA buffers against controller address width, cache policy and SMMU mapping before submitting work.

### Development findings {#memory-findings}

- Salami \(2026-12-30\): owned memory is set in the payload by tools/salami-mem.py \(14 GiB by default\). The port asked for no DRAM bandwidth; sheng-membw=1 now votes the MC0 and SH0 bus clock managers from the CPU load, never below 17.2 GB/s. Host tested \(scripts/check-memory-vote-host.py\), not measured on the phone.
- The sheng WLAN node exports the wlan ADT name used by wifid matching. It adds service-discovery metadata to the shared DTS; DRAM reservations and DMA resource ownership continue to use the existing board and controller descriptions.
- Physical register translation and CPU virtual mappings have different purposes. Preserve physical resource ranges in hardware descriptions.
- GPU and UFS use different SMMU instances and stream assignments.
- The DTS carries each CPU's cluster type for the ADT \(see the cpu area\).
- The GPU memory host fixture uses the current trace and task-role interfaces. Image backing reuse and deferred physical release are bounded by the Metal runtime; foreground placement and room-worker allocations can still overlap.
- The exported Bluetooth node carries transport encoding and baud as little-endian u32 properties; its runtime MAC address is derived from the chosen platform identity.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- Inherited sheng implementation notes below are reference material, not an aston hardware qualification.
- The DTS declares the current handoff window and splash region; memory sizing requires the selected firmware map.

### Next action {#memory-next_action}

- Read the \[memory vote\] row and compare Run all with sheng-membw on and off.

### Evidence {#memory-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [Implementation and configuration described in this section](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/dts/sheng.dts)

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `VirtioMmioBlock`, `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- The unixnu GPT partition spans LBA 115424000..123812607 at 4096 bytes per block. The Data seed is 8 GiB.
- RamBlock 4be2d7eb05ef5a98126c91e0302c149140c0e3e1 and the existing installation seed.

### Configuration {#storage-configuration}

- native-source-storage=1 native-ufs-root=1 sheng-data-persist=2. Android userdata is not the root partition.

### Procedure {#storage-procedure}

- Preserve the existing Data seed. Stage the RamBlock patch before compiling either storage archive.
- Record the data persistence row, the Data mount capacity checkpoint and Files crash reason; verify a file survives reboot.

### Development findings {#storage-findings}

- Salami \(2026-12-29\): the root image and Data live in the unixnu partition \(sda15\) and persist over restarts. Android userdata \(sda14\) is never written.
- The pinned RamBlock publishes its seed before selectVolumeSeed attaches persistent pages. APFS can cache seed checkpoint metadata before the block backend changes.
- Aston starts UFS before RamBlock, so the persistent window is available before RamBlock registerService. The patch attaches it before publication and removes late attachment from volume lookup.
- A refused, mismatched or unavailable writable store is not published as an apparently writable seed-only disk. Reset remains explicit; no automatic reformat, seed replacement or GPT change is added.
- This ordering defect is established from source. Its contribution to the reported zero-capacity UI and Files crashes needs an aston boot log.
- Device 2026-11-09 \(boot 5, root 158d94bc, diag\): the Data mount reports status 0, total 8589934592, free 6893985792 bytes, and the store row D st=2 er=0, so the kernel capacity and persistence are sound; Settings' 0 KB is a userland symptom.
- The Data store read back with scripts/pull-aston-data.py and opened with scripts/apfs-read.py has no /containers/Data/Application and no /containers/Shared/AppGroup. The seed carries com.apple.migration.plist \(buildVersion 24A446\), so datamigrator skipped the first-boot migration that registers the system apps. Files and DockFolderViewService crash in +\[FILocalStorageNode sharedNodeWithDomain:\] on a nil local-storage URL \(10 and 78 reports\) and dasd aborts in -\[NSURL initFileURLWithPath:\] \(50 reports\).
- patches/xnu-12377/aston-migration-rerun.patch removes the marker before launchd starts when sheng-rerun-migration=1 \(menu entry Rebuild app data\), so that boot runs the migration once; the BootLog capacity row reports migration=&lt;status&gt;.
- iOS boot 8: Settings &gt; iPhone Storage read Zero KB of Zero KB. SpaceAttribution \(SAVolumeSizer, 24A446\) sizes a volume only when its block storage device has Protocol Characteristics with Physical Interconnect Location = Internal, and none of the root windows or the Data store had one. AstonStorageTraits.cpp gives every block storage device that publishes without it &\#123;Physical Interconnect = Apple Fabric, Location = Internal&\#125;, as on an iPhone. libMobileGestalt reads TotalDiskCapacity from disk0 \(the OS window\).
- RootLayout.h gScratch \(kDataMax, 128 KiB\) is allocated by the first findRootLayout in the kernel instead of being static \_\_DATA; host tests keep the static buffer. native\_ufs\_object\_read reads any root image object for other kernel code \(the Wi-Fi firmware object\).
- iOS boot 9: AstonStorageTraits marked 3 block storage devices \(storage st=1 marked=3 had=0\) and the kernel reports the Data mount at 15032385536 bytes total, 13830021120 free, yet Settings still read Zero KB of Zero KB. No Preferences crash report was written. The unified log \(Persist, Special, Signpost tracev3 and uuidtext/dsc 1892D244\) is in the Data store; its chunksets are LZBITMAP \(ZBM\) compressed.
- Boot 9 root cause of Zero KB: /var/log/com.apple.xpc.launchd/launchd.log has 'Failed to bootstrap path: path = /System/Library/LaunchDaemons/com.apple.spaceattributiond.plist, error = 138: Service cannot be loaded on this hardware', and every lookup of com.apple.spaceattributiond \(Preferences, fileproviderd, fileindexerd, managedassetsd, milod, mobileassetd\) failed with error 3. The job carries \_LimitLoadToDeviceTree \[filesystems:e-apfs\]. The APFS kext reads the same /filesystems e-apfs property in enhanced\_apfs\_enabled\_helper \(callers: -apfs\_newvf\_enabled, apfs\_volume\_fixup, apfs\_meta\_crypto\_state\_unwrap\), so the board does not set it. unixnu-patches/0004 adds \[payload.runtime\] launchd\_job\_device\_tree; board.toml names com.apple.spaceattributiond, and the merged launchd cache drops that one key \(checked against the cache read from the phone: only that job changes\). Of the cache's other device-tree gates only wifid \(wlan\) concerns this board; iomfb\_bics\_daemon \(hilo\), biometrickitd.pearl, threadradiod, chassisplatformhostd, securityresearchdeviceinit and CommCenter stay off.
- The unified log can be read off the Data store: its tracev3 chunksets are LZBITMAP with version byte 0x0c \(bit 3 always set, bit 2: one 4-bit token per 8 bytes without run-length escapes and token 15 a table entry, bit 0: 32 KiB blocks\); inline string arguments are then readable without the uuidtext format strings.
- Boot 10/11 \(root 67282aed\): launchd now loads spaceattributiond \(the merged cache has no device-tree gate for it\), but it exits at once, 38 times a boot \(exit\(0\) after 20 ms to 1.5 s\). Its executable \(SpaceAttribution.framework/spaceattributiond, decmpfs type 4, read with tools/logtools/apfs-decmpfs.py\) logs 'Space Attribution Framework is NOT supported' when +\[SAHelper isSAFSupported\] fails, which asks every path of a list \(/private/var/mobile, /private/var\) for VOL\_CAP\_FMT\_CLONE\_MAPPING \('full clone tracking', bsd/sys/attr.h\) and logs "%s: Volume \(%@\) doesn't support clone mapping". The Data volume \(the CI-made seed\) has role 0, features 0x2, incompatible features 0x1 \(case insensitive\); the APFS kext keeps clone mapping, dir-stats for SAF and attribution tags with its Enhanced APFS mode \(/filesystems e-apfs, '=== enhanced apfs is enabled ==='\) and refuses attribution tags for some volume roles.

### Completion criteria {#storage-completion}

- The first APFS probe reads the persisted checkpoint, Data reports nonzero capacity, Files opens and can save a file, and the same file survives reboot without persistence errors.

### Current limits {#storage-limits}

- Native fixtures use API stand-ins. They do not mount APFS or establish that existing on-device Data is undamaged. The reported storage symptoms are not yet confirmed resolved.

### Next action {#storage-next_action}

- Try sheng-keep-os at power off \(docs/known-issues.md \#9\).

### Evidence {#storage-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [Implementation and configuration described in this section](https://github.com/UniXNU/ShengUfs/blob/e2b32cc429e8cf1501161c1d8c517f8994ceb9b2/NativeUfs.cpp)
- `host`: [Reference sheng observation, not aston verification: Source-interface compile audit with uncommitted workspace changes; source and object hashes are recorded. Link/runtime/edge qualification remain false. Historical device results in this area apply to iOS 17.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados26-source-drivers.json)
  Command: <code>cd ../UniXNU &amp;&amp; python3 scripts/build-sheng-source-drivers.py --tree out/sheng/ipados-26.5.2-23F84/sheng_ipados26/tree --device ../UniXNU-sheng --storage-source out/driver-sources/IOStorageFamily --hid-source out/driver-sources/IOHIDFamily --with-storage-family</code>. Revision: `2ab05c11ae80e8b59dac2d312f627e78cacc0fca`.
- `source`: [Aston CPU and storage candidate fix; host checks and remaining device checkpoints are described in reports/cpu-storage-fix.md.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/scripts/patches/ramblock-publish-after-store.patch)
- `host`: [Windows native policy, publication and capacity fixtures passed. API stand-ins do not qualify XNU, APFS or phone hardware; area remains implemented.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/reports/cpu-storage-fix.md)
  Command: <code>python scripts/check-aston-cpu-storage.py --xnu .cache/xnu-verify --ramblock .cache/RamBlock --cc .cache/toolchain/ziglang/zig.exe cc</code>. Revision: `c72ab4e2aa75727569162823cac20100b4c36703`.

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer, stride, pixel format, splash reservation and board panel/backlight controls.

### Configuration {#display-configuration}

- Select GopFramebuffer; CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y; artwork-display-gamut = sRGB.
- sheng-vsync=120 requests board display timing.
- sheng-dpu-scanout=2 lets the display pipes fetch the compositor surface through a stage 1 window of the display bank \(TCR2 SEP 7\); off by default. The flip waits for the GPU fence of the frame \(always on\).
- sheng-backlight=1 starts the backlight driver; sheng-backlight-control=0 leaves out backlight-control and the AppleARMBacklight metaclass answer.

### Procedure {#display-procedure}

- Verify GOP address, dimensions, stride and pixel layout before enabling presentation.
- Build the late display archive with the selected OS ABI records, then check display publication and frame presentation.

### Development findings {#display-findings}

- Salami \(2026-12-30\): iOS draws 1320x2868 \(440x956 points\); the GPU resamples each frame to the 1080x2412 firmware framebuffer. The panel is a Samsung AMB670YF07, 1440x3216, which also has 1080x2412 modes at 60, 90 and 120 Hz in the live device tree; which one the firmware leaves running is not read yet. Refresh timing is a 60 Hz timer, not the panel's signal.
- iPadOS 27 reads the nits range from IODisplayParameters.BrightnessMilliNits and sets brightness-nits as signed 16.16. CoreBrightness needs backlight-marketing-table and backlight-calibration-parameters to create the display. BrightnessControl reads LmaxProduct as 4 bytes of 16.16 and LmidProduct and LminProduct as numbers; a zero LmaxProduct makes every slider position the maximum. iPadOS 17 uses brightness and FadePeriod; the service accepts both.
- ADT vmm-present makes MobileGestalt answer IsVirtualDevice, and iPadOS 27 CoreBrightness then selects VMBLControl, which drops every brightness request. AMFI and many frameworks need the answer, so UniXNU scripts/appsync/BacklightMode.m changes only backboardd: initBLControl: gets mode 1 instead of 3.
- The board archive records SmmuBypass.h and AppsSmmuLock.h from the resolved board package directory as Bluetooth build dependencies.
- The 24A446 display adapter declares fixed original targets. XnuPrelink relocates BTI/B stubs after native segment placement; a cached native-slide value is no longer used. The 2026-11-02 device log showed the unrelocated constructor branch jumping to 0xfffffff00dbb4c74 instead of 0xfffffff00a288c74, an excess of 0x392c000.
- The display source and ABI binding are selected independently from the physical panel configuration.
- The board configuration declares sRGB for the current 8-bit framebuffer path.
- scripts/build-gop-legacy-display.py also builds the board driver objects in the display archive, including the ADSP, IPC router, FAT reader and battery manager.
- With sheng-dpu=2 DisplayTimingProbe reads the VIG 0 and 1 pipes, CTL 0 and the tear checks; sheng-dpu=3 also rewrites the pipe addresses and times the flush latch \(5.4 ms, no start needed: the panel refreshes by itself\).
- Direct scanout: the compositor submits a swap when the command buffer is scheduled, so the flip waits until the GPU wrote the frame; the wait removes the flicker \(content changes of the shown surface fell from 808 to 2 per run\). Direct scanout needs the 8-bit BGRA framebuffer.
- The GENI I2C core also moves 1 to 8 byte writes and 1 to 4 byte reads \(the audio amplifiers use 32-bit registers\); the backlight keeps its 8-bit transfers.
- The legacy display builder now refuses arm64e/iOS 26 before reading original ABI addresses. Its existing use of kernel\_target.TRIPLE does not qualify the iOS 17 class layout for 23F84. Source input transport compilation is independent of this builder.
- The 24A446 adapter creates a BGRA IOSurface through the original IOSurfaceRoot factory, checks allocation and geometry, and transfers its reference to the family default-surface field. The void create\_default\_fb\_surface slot is invoked by the original start method.
- build-gop-legacy-display-27.py reads the device checkout from UNIXNU\_DEVICE \(set by the release\) before the sibling directory name, so a checkout under any name works., and the HID source is the tree pin \(refer/IOHIDFamily of the feed\) instead of a hand-placed driver-sources copy.
- The 24A446 board archive resolves QcaBluetooth from the assembled tree before the device fallback, matching the selected runtime component.
- The late probe starts USB through the weak sheng\_usb\_probe, and the board package build compiles QcomDwc3.
- package/AstonBootScreen.cpp draws a boot screen into the firmware framebuffer from the board probes \(bsd\_init\) until iOS draws: title, a moving bar, elapsed time, the stage \(Data mounted, data migration asked for\) and the newest kernel message buffer lines \(18x42 pixel cells, 70 columns\). It stops without clearing once the legacy display accepts a swap or its sentinel pixel changes; aston-boot-screen=0 turns it off. Host run on a 1264x2780 buffer with the boot 5 message buffer, ASan and UBSan clean; not yet on the device.
- Screen class \(iOS boot 7\): the panel is 1264 x 2780 pixels, 421 x 927 points at scale 3, while iPhone17,2 is 440 x 956 \(artwork-device-subtype 2868\); ProgressUI found no screen class for it \(stackshot "unsupported screen class" during the first-boot migration\). The largest iPhone size at 3x that fits the panel is 402 x 874 \(1206 x 2622\), the iPhone 16 Pro and the 16 Pro Max's zoomed size. aston-display=1 \(menu entry "iOS 402x874", patches/xnu-12377/aston-display-window.patch\) narrows PE\_state.video to that window at \(16, 81\), the 16 KiB-aligned origin nearest the centre, with the panel's row stride; every framebuffer consumer maps from PE\_current\_console. package/AstonDisplayWindow.cpp paints the borders black and TouchProbe maps contacts into the window \(TouchBoard.h tb\_window\_axis, border contacts clamp to the edge\). scripts/check-aston-display-window.py checks the origin and the touch mapping. No device result yet.
- The panel is the AA551 P 3 A0004 DSC command mode AMOLED on DSI0 \(Android cmdline, OnePlus display-devicetree 4498f99\): DCS 0x51 high byte first on page 0 \(FF 08 38 00\), levels 1..4094 with 1..3349 the normal range. sheng-backlight=2 runs sheng's iOS brightness service with that DCS write \(AstonPanel.cpp, the TPG FIFO command path of UniXNU-asteroids 6370e66\) in place of sheng's I2C backlight chips.
- iOS boot 9: L st=4 req=0 and \[aston\] panel sent=0 although the unified log has 86 'setDisplayBrightness \(permanent\)' calls: CoreBrightness answers 'No container for handle Display\(id: 1\)' \(com.apple.CoreBrightness.DisplayError 1, 17 times\), so on iPhone17,2 it never builds a display container over the board's backlight service. CoreBrightness' code is not in the extracted subcaches; its own messages use static format strings, which need the uuidtext/dsc file to read.
- Own display driver, stage 0: the panel stays lit by Qualcomm's boot chain \(XBL continuous splash; Mu-Silicium's GOP and iOS only reuse its buffer at 0xb8000000\), whose DPU sends that buffer by autorefresh. The phone's devicetree \(qcom,mdss\_mdp@ae00000, read 2026-11-14\) gives the SDE catalog relative to MDSS 0xae00000: MDP 0x1000, CTL 0x16000 + 0x1000 n \(CTL 0 preferred for the primary display\), VIG pipes 0x5000/0x7000/0x9000/0xb000, DMA 0x25000..0x2f000, mixers 0x45000.. \(0 and 1 primary\), merge 3D 0x4f000.., DSC 0x81000 and 0x82000 \(encoders +0x100/+0x200, controls +0xf00/+0xf80, DSC 1.2\), INTF 0x35000.. \(INTF\_1 0x36000 = DSI0, its tear interrupt block 0x36800\), interrupt SPI 83; DSI0 0xae94000, its PHY 0xae95000 and PLL 0xae95500; the display clock controller 0xaf00000 \(dispcc-sm8550.c: MDSS GDSC 0x9000, INT2 0xb000, MDP branch 0x800c, pclk0 0x8004, byte0 0x8028, vsync 0x8024\). The panel timing \(1264x2780, porches 26/26/2 and 42/22/2, 1113.6 MHz, 10 bpc, DSC 632x20 slices at 8 bpp, two encoders, TE pin, 120/90/60 Hz\) is in aston-android/panel.
- UniXNU-Pagani's DpuProbe hung the OnePlus 13T reading display blocks off the boot loader's path and the apps SMMU; sheng's DisplayTimingProbe \(sheng-dpu\) reads CTL 0..3, all ten pipes and INTF\_2, fine on sheng's dual-DSI panel but off this board's path. AstonDisplaySurvey.cpp \(aston-dpu=1, menu entry "iOS display survey"\) reads once only what the running path uses: the clock controller, then, with the MDSS GDSC and the MDP, AHB, pclk0 and byte0 branches on, the MDSS and MDP tops and CTL 0; with CTL 0 driving INTF\_1 the pipes, mixers, DSC and merge blocks CTL 0 marks active, INTF\_1 and its tear block, DSI0 and its PHY, and INTF\_1's frame and tear counts over a second. Nothing is written. BootLog \[dpu\] and \[dpu-dump\] rows.
- iOS boot 10 \("iOS display survey", all reads at once\): the boot log stopped after its first write at 26.9 s, before any board probe ran, with no panic and a black screen: the survey stopped the phone, as UniXNU-Pagani's probe did the 13T. The survey now waits 15 s and takes paced steps 3 s apart \(stage 100 + n in \[dpu\] st=\): the two GDSCR words first, then the five branches, the rest of the clock controller, the MDSS top, the MDP top, CTL 0, INTF\_1, the pipes, mixers, DSC and merge blocks CTL 0 names, DSI0, its PHY and the refresh.
- Android's view \(2026-11-14, root, debugfs mounted at /data/local/tmp/dbg and unmounted after, aston-android/display-regs\): the SDE resource manager gives the primary display one CTL, two mixers, two DSPPs, two pingpongs, two DSC encoders and one interface, no merge 3D; 1264x2780 at 120 Hz, DSC 10 bpc 8 bpp. The Iris7P is in analog bypass \(abyp mode 1, display mode SLEEP-ABYPASS\): DSI0 reaches the panel through the bypass switches and the bridge sleeps. The SDE debug window for MDSS \(sde\_off/sde\_reg\) takes offsets below 0x100 only \(MDSS\_HW\_VERSION 0x90000001\); DSI0's controller and PHY windows take 0x1000, and both were read \(dsi-android.txt; DSI\_CTRL 0x1f5, as iOS sees it\).

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Inherited sheng implementation notes below are reference material, not an aston hardware qualification.
- The late display builder needs qualified prelink candidates and ABI records. A timing request requires a measured presentation result. The 24A446 default-surface adapter still requires a hardware boot result.
- On iPadOS 27 backlight off on sleep is not verified. The range of 2, 140 and 500 nits is not measured and only sets the slider's scale.

### Next action {#display-next_action}

- Read the display pipes with sheng-dpu=2, then plan scaling and refresh timing from this phone's own registers.

### Evidence {#display-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [Implementation and configuration described in this section](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/LegacyDisplayProbe.cpp)
- `source`: [The diagnostic ring timestamps VSync timer arms, sends, idle stops, late ticks, starts and refresh-rate reports.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/LegacyDisplayProbe.cpp)
- `source`: [Salami device collection checks the running Android command line and the live device tree chosen boot arguments for the selected panel. OnePlus publishes AMB670YF07 and AMB670YF08 variants. Confirm the installed panel before using its Iris timing tables.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/tools/salami-collect.sh)

## Input {#input}

`implemented`

Components: `ShengHidInput`, `ShengNovatekTouch`, `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Novatek NT36532 sensor, GENI SPI controller, pin configuration, reset/interrupt lines, firmware and touch coordinate geometry.

### Configuration {#input-configuration}

- Select ShengHidInput, ShengNovatekTouch and QcomGeniSpi; sheng-touch=4 and sheng-touch-hid=1 select board integration.

### Procedure {#input-procedure}

- Read TouchBoard.h and verify the SPI clock and mode against the controller setup.
- Validate protocol reports, contact tracking and coordinate orientation before publishing HID events.

### Development findings {#input-findings}

- Salami \(2026-12-30\): the S3908 touch controller works over a GPIO I2C bus, read on its interrupt: 6889 reports, 1.8 ms each, none dropped, no bus errors. The alert slider works. The GENI bus \(sheng-touch-geni=1\) has not been compared.
- backboardd caches the event service's usage pair when it first sees the service, and drops every touch if that pair is not 0x0d/4. The DriverKit driver writes 1/6 and registers the service, so HidInputProbe checks every 2 ms until the service has been registered for 10 s.
- The shared SMMU fixture adds UART14 stream 0x423 beside touch without modifying its route and accepts a 64-bit DMA buffer address.
- The arm64e HID adapter uses the same fixed-target stub contract as the display adapter. Host verification checks all 51 IOHIDFamily stub destinations after fileset placement.
- Controller transfer logic, sensor protocol and board sensor geometry are separate inputs.
- Track contact IDs across movement and lift events; a register read alone covers only transport access.
- sheng\_buttons\_press\(\) holds a button mask for a given time through the HID sink, for unattended tests \(the audio lock sound test uses it\).
- iPadOS 26 source-interface build: IOHIDDevice reports and independent touch/button, GENI SPI, Novatek and firmware archives compile. Four host model suites pass ASan/UBSan. The source path does not patch a foreign vtable.
- On arm64e the event driver's vtable is copied and every slot is re-signed with the 220 discriminators read from the 24A446 kernelcache; each slot is checked against the original table first, and AppleUserHIDEventService, this device's event driver, takes the copy as well. A search over 16-bit values can accept a second discriminator with the same 24-bit signature and stops touch events.
- With latency capture enabled, the HID input path records the time of each touch report handed to the event driver; these times bound the analysed touch windows. Contact IDs and coordinates are not recorded.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Inherited sheng implementation notes below are reference material, not an aston hardware qualification.
- Sensor firmware and board dimensions remain sheng inputs.
- 23F84 HID linking/startup and edge gestures remain unqualified. Apple IOHIDFamily 2238.120.5 omits event-type/struct headers and the complete device build needs private reporting/analytics dependencies.

### Next action {#input-next_action}

- Compare the old and new touch, then the GENI bus.

### Evidence {#input-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [Salami's opt-in S3908 transport uses the stock QUP1 SE4 I2C engine on GPIO 44 and 45. FIFO reads and writes carry complete TouchComm messages. Missing engine configuration or a transfer failure selects GPIO and records the result in the input log. The default transport is GPIO.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/TouchProbe.cpp)
- `source`: [The GENI I2C fixture covers a 131-byte write, a 63-byte read across watermark and completion events, a short completion, and timeout cancellation. Device CPU cost and report timing await qualification.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/tests/geni_i2c_host.c)
- `source`: [The joint latency capture exports vsync tick events and CPU frequency windows alongside HID report times. Exact user-stack samples are marked with peer -2.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/BootDiagExport.c)
- `host`: [Reference sheng observation, not aston verification: Host replays cover adjacent-key taps, bottom-edge tip-down coordinates and four- and five-finger pinches with stable IDs.](https://github.com/UniXNU/ShengNovatekTouch/blob/3b44b1b7603eaadae942ea44ddc51bdcc48ad060/Test/touch-core.c)
  Command: <code>python3 scripts/check-touch-host.py</code>. Revision: `3b44b1b7603eaadae942ea44ddc51bdcc48ad060`.
- `source`: [Implementation and configuration described in this section](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/TouchBoard.h)
- `host`: [Reference sheng observation, not aston verification: Source-interface compile audit with uncommitted workspace changes; source and object hashes are recorded. Link/runtime/edge qualification remain false. Historical device results in this area apply to iOS 17.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados26-source-drivers.json)
  Command: <code>cd ../UniXNU &amp;&amp; python3 scripts/build-sheng-source-drivers.py --tree out/sheng/ipados-26.5.2-23F84/sheng_ipados26/tree --device ../UniXNU-sheng --storage-source out/driver-sources/IOStorageFamily --hid-source out/driver-sources/IOHIDFamily --with-storage-family</code>. Revision: `2ab05c11ae80e8b59dac2d312f627e78cacc0fca`.
- `device`: [Reference sheng observation, not aston verification: Boot 532856a9 retained 6,195 HID report timestamps. The median interval between reports was 8.334 ms.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/package/TouchProbe.cpp)
  Command: <code>fastboot boot sch1.img</code>. Revision: `8fcf9a4e0f3c5a23a820f85fd25189e2c7e83f87`.
- `device`: [Reference sheng observation, not aston verification: Five fingers retained distinct IDs through a 250 ms pause. All 57 rapid typing contacts released. Both App Switcher gestures failed and rapid taps sometimes selected alternate characters.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch2.img</code>. Revision: `8ec842f38c21ef1d73e12000fae16df7442e0c73`.

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoMetal`, `AirNir`, `Sm8550Platform`, `AdrenoPM4`, `AdrenoFirmware`, `ArmSmmu4K`.

### Hardware and dependencies {#gpu-inputs}

- A740 GPU/GMU registers, GPU SMMU streams 0/1 and GMU stream 5, signed ZAP firmware and board power votes.
- Turnip, metal2vulkan, AIR translation and the selected OS GPU/Metal ABI.

### Configuration {#gpu-configuration}

- Select Adreno740, AdrenoMetal and AirNir; shared SM8550 operations arrive through component dependencies.
- Board scripts combine shared GMU code with package/ShengGmuVotes.c.
- sheng-gpu-preempt defaults to 2: requested high priorities use ring 0, normal/low work uses ring 1. Mode 1 sends only low/background to ring 1; mode 0 selects one ring.

### Procedure {#gpu-procedure}

- Qualify power, firmware, SMMU and GMU startup before command submission.
- Check memory mapping, command completion and a known rendered image before staging the Metal plugin.

### Development findings {#gpu-findings}

- Salami \(2026-12-30\): AdrenoMetal \(metal2vulkan and Turnip\) with nine patches runs iOS and third-party apps. Run all: 45 to 60 frames per second on eight pages, 18 on Everything before the freed block cache \(block-pool=1\), 20.0 after it. NativeMetal 2ff51c4 builds for iOS and speaks the same driver ABI, but has no scaled presentation; it has not run on this phone.
- Each ring restores its executed page-table snapshot, saves GMEM and runs the SRAM postamble. GMU keepalive covers restore-register writes through the incoming WPTR update; board writes retry AHB-fence drops.
- The shared process queue keeps FIFO across priority changes. Current live Metal requests determine priority, with task GPU role selecting foreground or background.
- All AdrenoMetal clients use one sample by default; NATIVE\_METAL\_SINGLE\_SAMPLE=0 preserves a process's requested sample counts. The frontend implements heap aliasing, swizzles, mip/slice copies, function constants and callbacks, specialized link names, backing-allocation statistics, queue capacity and full viewport/scissor arrays.
- Writable same-user caches cover frontend, runtime and Turnip IR3 artifacts; restricted clients use private caches. Normal builds enable Mesa disk caching and apply the recorded vendor patches.
- The optional sheng-wallpaper-freeze=1 mode retains a Poster renderer's first completed large IOSurface draw and parks later runtime commits. PosterBoard and compositor clients keep running. Event 60 identifies the completion boundary and parked commands.
- The current sheng iPadOS 27 image boots and accepts touch interaction, and shader priming covers 280 of 280 selected libraries. Foreground and room-worker 64 MiB allocations still overlap. Focused latency capture retains full-width runtime memory phases, command and pass timings, paired callbacks and allocation roles. GPU pixel collection and per-frame content scans are disabled.
- The kernel GPU ring keeps submission, retirement, display arrival, fence, latch, build identity and the render server's render, encode and completion thread identities; client processes forward nothing else. The decoders read only these records and write touch-window subsets.
- check-gpu-trace.py checks that Turnip's GMEM swap trace \(passes, transfers, attachments\) leaves only the render server, and the kernel store keeps events 36, 37 and 44.
- AdrenoMetal carries 25 patches over metal2vulkan 963f0e64. The lowering thread, commit submission and pipeline warm pass are off by default and sheng-metal-flow=1 enables them for testing. They showed no measured frame rate gain, and one of four boots with them stopped presenting at the logo. pipeline\_waits stays Exact because the upstream default drops draws of a pipeline not made in time.
- iOS 27 \(iPhone17,2\), stage B: the GPU arguments of iPadOS b5bb234 under the names their readers use since UniXNU 47ec6a5 \(sheng-gpu-power=9, sheng-gpu-metal=1, sheng-gpu-dcvs=1 and sheng-fb-gpu=1 for this board; fb-gpu=1 for GopFramebuffer, fb-bgra=1 for the Metal plugin, gpu-addon=1 for the addon mount\) and the Metal addon built \(\[payload.runtime\] gpu\_addon\). The GMU, SQE and ZAP images \(151 KiB\) are in the native \_\_TEXT: the iPhone17,2 collection has 125 KiB left for \_\_DATA\_CONST and 432 KiB for \_\_TEXT.
- The Metal plugin writes QuartzCore options at fixed addresses of the iPad 24A446 shared cache \(CE33B2BA\). The iPhone17,2 cache \(1892D244\) has the same QuartzCore code at the same addresses, and its \_\_DATA\_DIRTY, \_\_AUTH and \_\_AUTH\_CONST 0x4000 higher. Every ADRP reference of QuartzCore's \_\_text into those segments \(7978 and 6450\) differs by exactly 0x4000 at the same instruction, those into \_\_DATA \(7027\) by 0. unixnu-patches/AdrenoMetal keys the addresses by the cache UUID read from the mapped cache header, after UniXNU-asteroids 5650eda. An unknown cache gets only the environment \(marker 0x6EF0\). The caches were read from the IPSWs' sealed SystemOS images with scripts/apfs-read.py, which now follows sealed trees \(hashed nodes, child ids relative to the tree root, fext extents\).
- iOS boot 8: the GPU spent 72-88 % of each 10 s at 680 MHz while 27-32 % busy \(a touch held the top level 1 s\); Android idles the A740 at 220 MHz \(kgsl min\_pwrlevel 7\). The DCVS floor default is now level 1 \(220 MHz\) and the touch boost 300 ms.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Inherited sheng implementation notes below are reference material, not an aston hardware qualification.
- A740 coverage depends on the selected firmware and OS ABI; board qualification requires its own memory and power evidence.

### Next action {#gpu-next_action}

- NativeMetal draws the lock screen \(2026-12-30\): its GPU scaling ran 5,400 frames without a failure. Check apps, icons and video with it, then let the display hardware read its frames directly. AdrenoMetal stays the default.

### Evidence {#gpu-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `host`: [Reference sheng observation, not aston verification: Address/undefined-behavior checks pass for ring packets, preemption power sequencing, per-ring tables, queue FIFO, fence-history rollover and CPU-table fallback. Kernel, board, Turnip and Metal bridge builds target arm64e iPadOS 27. Hardware qualification of these changes is pending.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-gpu.md)
  Command: <code>python3 scripts/check-native-adreno-scheduling.py</code>. Revision: `509bd695c4f58dab8d2d005d1b92f5ba85312595`.
- `device`: [Reference sheng observation, not aston verification: iPadOS 27 build 24A446, capture 532856a9, panicked while idle on the home screen. The interrupted stack reached lck\_mtx\_unlock\_contended from native\_adreno\_preempt\_irq via gpuIrq. The board now queues preemption completion on a serialized thread call.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/package/GpuPowerProbe.cpp)
  Command: <code>fastboot boot sch1.img</code>. Revision: `8fcf9a4e0f3c5a23a820f85fd25189e2c7e83f87`.
- `device`: [Reference sheng observation, not aston verification: Boot 5cfa7b18a recorded a responsive desktop through 360 s with deferred CP preemption and cross-core stack sampling disabled.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-touch-frame-gaps.md)
  Command: <code>fastboot boot sch2.img</code>. Revision: `8ec842f38c21ef1d73e12000fae16df7442e0c73`.
- `host`: [Reference sheng observation, not aston verification: The patch series check passes for 25 patches over metal2vulkan 963f0e64. The frontend host check passes through the scanout presenter on Apple M1 through MoltenVK with the lowering thread, commit submission and warm pass enabled. The Turnip host simulation does not link, so its driver cache and plugin bridge phases did not run.](https://github.com/UniXNU/AdrenoMetal/tree/c333f988df1196a19abbe756f6e199984300a487/bridge/patches)
  Command: <code>python3 scripts/check-metal2vulkan-pin.py --latest; python3 scripts/check-native-metal-frontend-host.py</code>. Revision: `642c4fef77c28c5f9f32a3eb862fe8bea9ed0339`.
- `device`: [Reference sheng observation, not aston verification: iPadOS 27 build 24A446, same manual sequence in each boot. sheng-metal-flow=0: fps average 72.1 and 68.2, low 41.5 and 35.2. sheng-metal-flow=1: fps average 67.4 and 73.2, low 30.5 and 32.3. No swap-to-GPU delay data. A further sheng-metal-flow=1 boot did not reach the desktop: backboardd stopped at 4 commits about 81 s after the boot marker, with the warm pass at 1271 records and no panic. No stacks were captured, so its cause is unknown. In all sheng-metal-flow=1 boots the warm pass added no driver data.](https://github.com/UniXNU/AdrenoMetal/blob/6d7f73437087c57ee54a41adceb1735daaea405e/bridge/NativeMetalObjects.rs)
  Command: <code>fastboot boot m2v-flow-off.img; fastboot boot m2v-flow-on.img</code>. Revision: `8d96e320996cdf33aa739ad8bf336cff0459a268`.

## bluetooth {#bluetooth}

`implemented`

Components: `QcaBluetooth`.

### Hardware and dependencies {#bluetooth-inputs}

- WCN7850 firmware and NVM pinned by firmware/bluetooth/manifest.json.
- Linux reference https://github.com/ianchb/sm8550-mainline at 1fb56e66091e71160d7c7f8e13b065d5b6ab8b8c and https://github.com/ianchb/debian-sheng.
- Original iPadOS 27 build 24A446 bluetoothd and BlueTool for native ABI adaptation.

### Configuration {#bluetooth-configuration}

- UART14 is QUP2 SE6 at 0x898000, GIC INTID 493, wrapper 0x8c0000 and apps-SMMU stream 0x423; CTS/RTS/TX/RX use GPIO 76/77/78/79 and BT\_EN uses GPIO 81.
- The board's 3.2 Mbaud operating rate uses a 51.2 MHz serial source and 16x oversampling.
- package/BluetoothFirmware.h and stage-bluetooth-firmware.py share firmware/qca under the Data addon.
- sheng-bluetooth=1 starts the bound UART14 worker after Data addon installation; log-bluetooth=1 enables initialization messages. The drivers/QcaBluetooth submodule or an explicit --local-module checkout supplies kernel and runtime sources.

### Procedure {#bluetooth-procedure}

- Stage firmware with scripts/stage-bluetooth-firmware.py OUTPUT --source FIRMWARE\_QCA\_DIRECTORY.
- Run scripts/check-wcn-power.py and scripts/check-bluetooth-board.py ASSEMBLED\_TREE after changing shared power.
- Build the protocol, GENI DMA and Skywalk sources with the selected arm64e kernel command, then package BlueTool and the native controller adapter.
- Boot the integrated image with log-bluetooth=1, then check pairing, reconnection, audio, sleep and recovery.

### Development findings {#bluetooth-findings}

- Salami \(2026-12-29\): AirPods play, take volume and switch noise control modes. The pairing card does not appear \(docs/known-issues.md \#26\); calls and AirDrop are not tested.
- On iPadOS 27.0.1 \(24A446\) the device pairs AirPods Pro, reconnects after reboot without pairing again, toggles power, plays A2DP at normal volume and quality, and shows noise control and battery. Music over Bluetooth during 2.4 and 5 GHz speed tests stays normal.
- WcnPower records independent WLAN and Bluetooth ownership of the six shared supplies; the last owner releases them. Bluetooth-only startup omits the PCIe NoC vote. Wi-Fi startup uses this ownership interface.
- The firmware VFS reader waits for Data addon installation, accepts controller firmware names, bounds file size and rejects short reads.
- The protocol core uses the byte-identical Linux btqca.c initialization through namespaced host services. H4 backpressure retains input, and IBS control bytes enter only between TX packets.
- The GENI engine provides bounded DMA buffers, deferred IRQ work, wire drain checks, quiesce/resume and error reporting. UART.SK and BlueTool sources compile for the 27 target.
- BluetoothProbe binds UART14 clocks, 32 KiB of DMA buffers through the firmware-managed bypass bank, IRQ 493 and GPIO79 wake. The 64-bit physical DMA addresses use the same shared mapping planner as touch and audio; Bluetooth uses no private page tables. Shared configuration locks preserve touch and audio resources; GIC routes dispatch directly to registered handlers. Hardware faults abort command waiters immediately.
- The version-locked 27 adapter selects type zero, clears vendor hooks, preserves generic callbacks and skips the empty H4 pre-stop hook. Real HCI reports supply eleven capabilities, including coded and 2M PHY; an asynchronous 0x203b query supplies up to six native advertising sets. Model, cache, lower flags and broadcaster mode agree.
- The board publishes a bluetooth IOService before userland starts, with H4 encoding, 3.2 Mbaud and a private stable MAC. Public addresses use network order and convert to Linux bdaddr\_t at initialization. The runtime signs three arm64e binaries, preserves bluetoothd entitlements and uses read-only system-path overlays; BlueTool runs as root with transactions enabled.
- The kernel archive and runtime builder accept the same resolved QcaBluetooth checkout. UART clock-restore failures end the transport, preserve the hardware error and stop command waits and wake retries. The board startup entry uses C linkage to match the late platform probe. The archive record hashes the Bluetooth board, core, shim and SoC inputs before kernel linkage.
- Controller shutdown and faults clear the UART.SK queues, wake both rings and return the controller error from sync callbacks before data movement. In-flight notifications retain both rings until disconnect can release them.
- BlueTool starts the controller by reading kern.qbt\_power\_on because its sandbox denies sysctl writes; connecting to UART.SK also starts a stopped controller. Closing state belongs to the nexus that owns the session, so a channel torn down after its control socket closed cannot block the next connection.
- Extended scanning uses 0x2041 and 0x2042, because the controller rejects legacy scan commands once extended advertising commands have been used. Apple's scan extension stays off because it has no type zero backend.
- A random address \(0x2005\) is queued before a scan can be enabled, and starting an advertising set always sends its address \(0x2035\). When no resolvable address can be generated, the refresh uses a non-resolvable address and completes, so the daemon does not restart on the busy flag.
- Pairing keys need the keychain, which needs AppleKeyStoreState software key wrapping. The board returns /chosen/unique-chip-id through native\_aks\_device\_id.

### Completion criteria {#bluetooth-completion}

- The integrated kernel and payload boot with independent Bluetooth power and live UART DMA/IRQ.
- The native stack scans, pairs, reconnects, stores keys, supports BLE and plays Bluetooth audio.
- Idle power, audio continuity, recovery and Wi-Fi coexistence have device measurements tied to the image revision.

### Current limits {#bluetooth-limits}

- Inherited sheng implementation notes below are reference material, not an aston hardware qualification.
- Calls and microphone \(HFP/SCO\), sleep and wake, idle power and recovery are not tested.
- The kern.qbt\_\* sysctl names compile but have not run on the device; the device results use the earlier names. A build that resolves the driver from the submodule has not been run.
- Features that need Apple vendor commands are unavailable. Non-connectable advertising uses a non-resolvable address because the secondary IRK is zero.

### Next action {#bluetooth-next_action}

- Read the distance limit sharingd sets for the pairing card.

### Evidence {#bluetooth-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `host`: [Reference sheng observation, not aston verification: Production ownership code passes ASan/UBSan for both startup orders, idempotent votes, independent release, Bluetooth-only PCIe exclusion and failed transitions. The power operations are simulated.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/check-wcn-power.py)
  Command: <code>python3 scripts/check-wcn-power.py</code>. Revision: `bea420e4520654670b95549fb4d3ecb6511ae8e1`.
- `host`: [Reference sheng observation, not aston verification: WifiProbe, BluetoothProbe, ArmCpu, touch, audio and boot-log sources compile using the selected iPadOS 27 arm64e kernel commands. The Bluetooth builder compiles eight protocol and SM8550 objects.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/check-bluetooth-board.py)
  Command: <code>python3 scripts/check-bluetooth-board.py ASSEMBLED_TREE --extra-source ../UniXNU/drivers/ArmCpu/ArmCpu.cpp --extra-source package/TouchProbe.cpp --extra-source package/AudioProbe.cpp --extra-source package/BootLog.c</code>. Revision: `d846103b491c082ebf3f7928e5d8de12f7f1c343`.
- `source`: [Data firmware prefix shared by the VFS reader and staging tool; firmware/bluetooth/manifest.json pins both WCN7850 firmware inputs.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/BluetoothFirmware.h)
- `host`: [Reference sheng observation, not aston verification: ASan/UBSan register models pass exact rate ratios, DFS handoff, native DMA page translation, ASID conflicts, bounded timeouts and preserved storage/touch routes.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/check-bluetooth-platform.py)
  Command: <code>python3 scripts/check-bluetooth-platform.py</code>. Revision: `d846103b491c082ebf3f7928e5d8de12f7f1c343`.
- `host`: [Reference sheng observation, not aston verification: Production GIC/GCC code passes ASan/UBSan for shared level IRQs, edge/exclusive checks, direct dispatch, masking, concurrent registration and shared clock lifetime.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/check-bluetooth-shared.py)
  Command: <code>python3 scripts/check-bluetooth-shared.py</code>. Revision: `d846103b491c082ebf3f7928e5d8de12f7f1c343`.
- `host`: [Reference sheng observation, not aston verification: The QcaBluetooth native adapter passes 144 AArch64 instruction cases at two ASLR slides and 58 ASan/UBSan HCI/policy cases. The arm64e library builds and passes signature verification. PAC operations are modeled without device keys; runtime installation and device checks are pending.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-bluetooth-native.md)
  Command: <code>cd drivers/QcaBluetooth &amp;&amp; out/native-venv/bin/python tools/test-native.py ORIGINAL_BLUETOOTHD &amp;&amp; python3 tools/test-type0.py ORIGINAL_BLUETOOTHD</code>. Revision: `97f48bf20bd47f233681668d50e5f5638e72384b`.
- `host`: [Reference sheng observation, not aston verification: The combined runtime verifies 45 files, three signed arm64e Bluetooth binaries, 716 launchd jobs, preserved native entitlements, 12 unchanged input trust modules and the original Data seed. Host libxpc accepts the cache. Bluetooth UART properties encode as little-endian values; platform sources and the executable/library mount patch compile for the target. Protocol simulation covers the Linux address conversion. Device execution and a complete image rebuild are pending.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-bluetooth-native.md)
  Command: <code>python3 scripts/check-bluetooth-runtime.py --runtime RUNTIME --os-root ORIGINAL_OS --seed-record ORIGINAL_RUNTIME_INPUTS</code>. Revision: `1258c87da0cdbb0a25f59b030cd48997c2793548`.
- `host`: [Reference sheng observation, not aston verification: The complete kernel and fileset link; the 176 MiB FAT payload and temporary boot image build. Actual payload extraction verifies nine Bluetooth exports, six packed files, runtime/trust hashes, H4/3.2 Mbaud ADT, preserved Data seed and no automatic reset. Device operation is pending.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-bluetooth-native.md)
  Command: <code>python3 drivers/QcaBluetooth/out/recovery-image/resume.py; python3 drivers/QcaBluetooth/out/recovery-image/verify-payload.py</code>. Revision: `b2c0146caafe7d23d57479ed401c7f4790e6c154`.
- `device`: [Reference sheng observation, not aston verification: Device log untagged-55f92f8343 records successful cache and Bluetooth overlays, an AMFI cache-hash query, PID 1 No service cache and Bluetooth DMA allocation ENOSPC before UART startup. The log writer reports zero write errors; device Bluetooth operation is not verified.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-bluetooth-startup.md)
  Command: <code>fastboot boot UniXNU/out/sheng/inputs/sheng-linux-log.img; python3 UniXNU-sheng/scripts/read-sheng-log.py --wait 50 --out CAPTURE</code>. Revision: `8f2af527c7204b07535b9e015a53c05d8029c0ee`.
- `device`: [Reference sheng observation, not aston verification: AirPods Pro pair, reconnect after reboot and play A2DP at normal volume and quality; noise control and battery work; one bluetoothd process for the whole run with no panic and no UART errors. The images predate the kern.qbt\_\* rename and the board and driver were local checkouts.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (sheng-bluetooth=1 log-bluetooth=2); pair and play AirPods Pro; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `cc895db196751e155831d58e23a6e33984360367`.

## usb {#usb}

`implemented`

Components: `QcomDwc3`.

### Hardware and dependencies {#usb-inputs}

- AppleUSBXDCI, AppleUSBXHCI, IOUSBDeviceFamily, IOUSBHostFamily and AppleUSBDeviceMux from the 24A446 kernelcache.
- Linux reference https://github.com/ianchb/sm8550-mainline for the SoC sequences and sm8550-xiaomi-sheng.dts for the board.

### Configuration {#usb-configuration}

- drivers/QcomDwc3 is a submodule of https://github.com/UniXNU/QcomDwc3.
- sheng-usb=1 runs the driver; 2 adds register sampling; 3 also takes the controller off the bus and back once.
- sheng-usb-host=&lt;s&gt; forces host mode after a delay; sheng-usb-back=&lt;s&gt; then returns to the cable's role.
- sheng-aks-sls=3 reports no passcode.
- board.toml adds the USB device and host stacks to the prelink roots for iPadOS 27 and leaves out AppleOnboardSerial and AppleSMC.
- chip\_id 0x8142 comes from board.toml; board-id 0xc and security-domain 1 come from the OS profile.
- The provider's configuration-string is standardMuxOnly.

### Procedure {#usb-procedure}

- Generate the class layouts again after the kernelcache changes.
- Boot and connect to a Mac: the device lists as 05ac:12ab and lockdownd answers QueryType.
- Unlock the tablet and tap Trust: the Mac reports the device as paired and starts a lockdown session.

### Development findings {#usb-findings}

- Salami \(2026-12-30\): the USB device role works: syslog, file transfer, app installation and log archives went over the cable. Host mode is not tested.
- This CPU/storage change does not enable USB on aston. Existing sheng USB observations below are retained only as reference.
- payload.runtime.appsync and appsync=1 in board.toml do not change the USB stacks.
- AppleUSBXDCI programs the DWC3 itself; a subclass supplies the register window at base + 0xc000, one interrupter, power and PHYs. AppleUSBXDCI has no personality, so it needs an explicit kext load before the subclass registers.
- The driver does no cache maintenance. Stream 0x40 needs a stage 1 identity context with write-back inner shareable blocks; through the shared bypass bank the CPU reads stale event words.
- The eUSB2 reference is 38.4 MHz \(xo\_board 76.8 MHz, RPMH\_CXO\_CLK divides by 2\). With the 19.2 MHz table chirp passes and high-speed data fails.
- Slot 179 of the class keeps the family's configuration list when true, which leaves bNumConfigurations 0; it must stay false without an IOPort transport object.
- lockdownd starts on the IOResources property AppleUSBCableType=USBHost, one of its launch events; configd's USBDeviceConfiguration plug-in then sets the description and the family goes on the bus.
- UCSI reports the cable partner and selects the role. Until it answers, the charger's online value stands in for a host.
- In host mode the family's desired power is 0 once ports are idle, so the xHCI subclass answers on. The device stack answers 0 while the host role owns the core.
- A Mac looks up chip-id, board-id and security-domain in MobileDevice's device map. A pair that is missing makes it ask for a software update.
- SpringBoard accepts a CFUserNotification from a process on the system partition: it compares statfs f\_fsid of the executable with /System. The SystemOS union layer has its own number, so native-union-statfs-fsid reports the root volume's number for that layer.
- lockdownd completes Trust directly only in lock state 3. Any other state asks for a passcode.

### Completion criteria {#usb-completion}

- A Mac enumerates the device, usbmuxd lists it and lockdownd answers, at 10 Gbps on a USB 3 cable and 480 Mbps on a USB 2 cable.
- A physical reconnect re-enumerates.
- Trust appears on the panel, the Mac pairs and starts a session, and lockdownd starts installation\_proxy, afc, atc and diagnostics\_relay.

### Current limits {#usb-limits}

- Inherited sheng implementation notes below are reference material, not an aston hardware qualification.
- Sustained transfers and app installation have not run.
- One cable orientation has run on USB 3.
- Host mode runs Apple's xHCI stack and completes commands; enumerating a peripheral is not verified.
- MobileDeviceMinimumVersion has no answer; a Mac treats that as no update needed.
- fairplayd.A2 and adid stay disabled: with both enabled, SpringBoard does not finish starting.

### Next action {#usb-next_action}

- Test host mode and faster charger detection.

### Evidence {#usb-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [The salami GENI touch and PMIC test boots retain log-sys for USB enumeration and pairing evidence alongside the hardware test rows.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/tools/deploy.sh)
- `device`: [Reference sheng observation, not aston verification: 05ac:12ab at Device Speed 4 with a USB 3 cable; Trust accepted on the panel; a Mac reported Device Paired, then AMDeviceValidatePairing and AMDeviceStartSession succeeded.](https://github.com/UniXNU/QcomDwc3/blob/e4efe95c903a737e0f5955e5b50a8fb4d2a7d718/README.md)
  Command: <code>fastboot boot boot.img</code>. Revision: `1edc1ca7fc87defa8b2231254667ad4085320706`.

## Network {#network}

`implemented`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- WCN7850 PCIe endpoint, MSI routing, DMA callbacks and hash-pinned amss.bin, m3.bin and board-2.bin.

### Configuration {#network-configuration}

- sheng-wifi=5 selects the mainline cfg80211/mac80211/ath12k runtime; wpa\_supplicant 2.12 owns userspace authentication.
- WifiProbe supplies power/PCIe/MSI and the 128 MiB DMA window; WifiNet exposes en0/Apple80211. The DTS exports /arm-io/wlan for wifid.
- The signed service runs at /usr/libexec/unixnu-wpa\_supplicant. package/WifiFirmware.h defines the shared loader/packer directory /private/var/ngpu/firmware/ath12k/WCN7850/hw2.0/.

### Procedure {#network-procedure}

- Run host checks affected by source changes, build the kernel/payload/boot image and verify packed inputs.
- Check scanning, association, DHCP, traffic, cancellation and signal display on the device; measure throughput, jitter and heat.

### Development findings {#network-findings}

- Salami \(2026-12-28\): Wi-Fi scans, joins WPA2 networks, carries traffic and joins again after a restart. Enterprise networks \(docs/known-issues.md \#13\) do not work.
- Device verification covers Wi-Fi toggling, SSID scanning, WPA2 association, DHCP, traffic and join-result delivery.
- Accepted joins complete after port authorization, cancel once and time out after 30 seconds. Association and cached peer RSSI supply signal updates.
- TX/RX use direct copies, shared DMA storage, bounded reuse and batching; mac80211 supplies aggregation, reordering, FQ and AQL.
- Data firmware reads wait for addon installation. Packaging validates file hashes, service/cache signatures, stock jobs, trust modules and the preserved Data seed.
- The shared runtime cache retains the native Wi-Fi jobs and adds the supplicant alongside the Bluetooth service configuration; the original Data seed and existing trust modules are preserved.
- Aston WLAN facts \(live devicetree, OnePlus cnss2 qmi.c\): WCN7850 17cb:1107 on PCIe0, WLAN\_EN 80, BT\_EN 81, SW\_CTRL 82, PERST\# 94, WAKE\# 96, as on the reference board; firmware WLAN.HMT.1.0-03639 \(kiwi/amss.bin\), board\_id 0xff, board data /odm/etc/wifi/kiwi/bdwlan.elf \(cnss\_get\_oplus\_bdf\_file\_name: bdwlan.elf for a CN unit\). The Wi-Fi stack is not in the iOS kernel: the iPadOS build with it needed 1920 KiB of \_\_DATA, the iPhone17,2 collection has 1872 \(32 KiB spare without it\), and its code would fill the 11872 KiB \_\_TEXT\_EXEC room.
- iOS build with Wi-Fi \(ASTON\_WIFI=1, sheng-wifi=5\): ShengUfs' 128 KiB scratch buffer \(RootLayout.h gScratch\) is allocated at run time, so the kernel's \_\_DATA has room for the stack. XnuPrelink's Layout run offline against the iPhone17,2 collection with CI 43018454672's segments plus the stack \(893 KiB code, 75 KiB data, about 45 KiB constants\) and minus the buffer leaves 192 KiB of code, 77 KiB of constants and 80 KiB of \_\_DATA.
- Firmware: linux-firmware 20261019 ath12k/WCN7850/hw2.0 amss.bin, m3.bin and board-2.bin are the reference board's files \(same SHA-256\). The Android kiwi files for hw2.0 are amss20.bin and phy\_ucode20.elf, cnss builds; they are not used. ath12k looks a WCN7850 up in board-2.bin by bus, PCI IDs, subsystem IDs, chip ID 2 and board ID 255 and only then takes board.bin; it requires a regulatory database \(board-2.bin element 'bus=pci', or regdb.bin\) before the board data.
- The kernel reads the firmware from the root image object "Wifi" \(scripts/make-aston-wifi-object.py: amss.bin, m3.bin, a board-2.bin holding only linux-firmware's regulatory element, and this phone's /odm/etc/wifi/kiwi/bdwlan.elf as board.bin\), so neither the firmware nor the board data is in the public build. NativeUfs exports native\_ufs\_object\_read; WifiFirmware.c checks each file against the object's digests and falls back to the Data addon only without a valid object. BootLog: \[aston\] wifi object st= files= served= bad= err=.
- WCN7850 PMU rails \(phone devicetree chip\_cfg@1, OnePlus kalama-cnss.dtsi\): the reference board's six rails S5G, L15B, S2G, S4E, S4G, S6G, set to Android's 1.0, 1.8, 0.98, 0.95, 1.35 and 1.9 V. OPLUS' antenna switch \(salami\_overlay\_common.dtsi oplus,wlan-wsa, GPIO 98, default state output high\) is driven high with WLAN\_EN. The sleep clock is PMK8550 gpio3 as on the reference board \(the overlay adds only the Iris clock on gpio5\).
- iOS boot 9 \(root 75bf9f05, deep idle 3 entry, 318 s\): the Wifi object was valid \(st=1, 4 files, 3 served\). The card powered up, linked, took amss.bin over BHI and BHIe and reached mission mode; QMI answered \(chip\_id 2, board\_id 0xff, soc\_id 0x40170200, firmware 0x1103006c of 2026-03-06\). The regulatory element downloaded, then the board data \(bdwlan.elf, 88768 bytes\) started at 783 ms; at 974 ms MHI reported a system error and the download timed out \(qmi failed to load board data file: -110\). ath12k\_core\_reset refused recovery before firmware ready \(dev flags 0x12\).
- Android reports the card as 17cb:1107 with subsystem 17cb:1107 \(/sys/bus/pci\). linux-firmware's board-2.bin has a board element under exactly this card's name \(bus=pci,vendor=17cb,device=1107,subsystem-vendor=17cb,subsystem-device=1107,qmi-chip-id=2,qmi-board-id=255, 88760 bytes, sha256 d4f92e9f...\). The phone's bdwlan.elf has the same layout \(one 87040-byte segment at 0x1000\) but is built for OnePlus' cnss firmware. make-aston-wifi-object.py now keeps that board element in board-2.bin, so ath12k sends the board data linux-firmware's amss.bin was released with; bdwlan.elf stays as board.bin, used only without a match.
- The RAM dump reader in WifiProbe.cpp \(rddmScan: firmware error texts, crash record, export to the boot log's export area\) was keyed to the MHI\_CB\_EE\_RDDM status line, which ath12k prints only at debug level; with ath12k\_debug\_mask 0 it never ran in boot 9. It now also starts on ath12k's 'ignore reset dev flags' and 'firmware crashed' warnings.
- iOS boot 11 \(root 67282aed, iOS diag\): with linux-firmware's board element for this card the board data downloaded, m3.bin followed and the firmware came up; ath12k then failed in core start: 'dma window full: want 69632 free 439424 largest 61440', 'failed to setup reo\_dst\_ring', 'failed to start core: -12'. The firmware's target memory took about 22 MiB in seven segments and the arena peaked at 49.9 MB of ShengUfs' 48 MiB window. The window is now 32 blocks of 2 MiB \(64 MiB, kExtraBlocks in drivers/ShengUfs/NativeUfs.cpp\).

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained bidirectional traffic pass with the selected firmware.

### Current limits {#network-limits}

- Inherited sheng implementation notes below are reference material, not an aston hardware qualification.
- Current-image device checks pending: cancellation/timeout completion, runtime signal display, Data firmware startup, throughput, jitter and heat.

### Next action {#network-next_action}

- Measure throughput and power.

### Evidence {#network-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `host`: [Reference sheng observation, not aston verification: ASan/UBSan fixtures pass with simulated radio operations; the lifecycle releases 287 tracked allocations. Production audit: 125 objects, 13 XNU imports, zero missing imports and zero duplicate definitions. Kernel, payload and packed-image checks pass.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-wifi-mainline-migration.md)
  Command: <code>python3 scripts/check-wifi-association.py</code>. Revision: `fa9af675a5c56e27e1aaf0693c77939a4641a3ef`.
- `device`: [Reference sheng observation, not aston verification: Wi-Fi toggling, SSID scanning, WPA2 association, DHCP, traffic and join-result delivery are verified. The current image has been accepted for temporary boot.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-wifi-association.md)
  Command: <code>fastboot boot build/wifi-mainline/fix9/boot.img</code>. Revision: `fa9af675a5c56e27e1aaf0693c77939a4641a3ef`.
- `source`: [The launchd cache fixture checks that the Wi-Fi job and other stock jobs retain their settings when the icon service environment is applied.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/scripts/check-wifi-launchd.py)

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- ADSP firmware from modem\_a, SMEM, SMP2P, GLINK, the GPR channel adsp\_apps.
- Speakers: six CS35L43 amplifiers on QUP1 SE5 and QUP2 SE0 \(I2C 0x40 to 0x42\), shared reset gpio90, secondary MI2S \(gpio121 to 124\).
- Microphones: WCD938x codec on the TX SoundWire master \(0x6d30000\), reset gpio108, supply ldob15; TX and VA macros.

### Configuration {#audio-configuration}

- sheng-audio takes bits \(sheng-adsp=2 is required\): any nonzero value serves the audio service, 2 plays a 1.5 s 750 Hz test tone at boot, 4 brings up the microphone path and reads two seconds of capture, 8 runs the lock sound test.
- sheng-audio-pa moves the DSP period buffer \(default 0xd0000000\); sheng-audio-tone-ms and sheng-audio-atten set the tone.
- The payload addon carries hal/ShengAudio.driver under audio/; patches/xnu/zzyd-sheng-audio-addon-mount.patch mounts it over /System/Library/Audio/Plug-Ins/HAL. Its CDHash joins the owner trust cache.

### Procedure {#audio-procedure}

- Read the \[audio\], \[amps\], \[audio-glink\], \[audio-buffer\], \[mic\], \[mic regs\] and \[mic capture\] log lines with scripts/read-sheng-log.py.
- Read \[audio-props\], \[audio-service\], \[audio-io\], \[audio-thread\], \[audio-clock\], \[audio-requests\] and \[audio-sync\] for the iOS path: the plug-in's volume and peak, late and silent periods, write-ahead and read-behind, IO cycle intervals, clock skew, the audio server's IO thread scheduling and host clock, and the plug-in's last start and stop requests.
- Run scripts/check-audioreach-host.py, scripts/check-cs35l43-host.py and scripts/check-geni-i2c-host.py after changing the codecs.

### Development findings {#audio-findings}

- Salami \(2026-12-29\): speakers through the TFA98xx amplifiers, video sound and a microphone recording \(AMIC1\) are confirmed by ear. VirtualAudio needs acoustic-id 8017. The second microphone and calls are missing.
- The ADSP image loads in place from the split adsp and adsp\_dtb files in /image of the modem\_a FAT volume.
- The DSP offers 24 intents of 128 bytes on adsp\_apps and grants a 4 KiB one on request; the GLINK remote intent table keeps it.
- The amplifiers play ASP RX1 directly \(DSP bypassed, no amplifier firmware\): top three slot 0, bottom three slot 1, gain 18 dB, 16-bit I2S at 48 kHz from the SoC as clock master.
- The DSP takes buffers as a 32-bit address with the stream index \(0x1001 &amp; 0xf\) in the upper word. The period buffer is low DRAM outside the kernel's window, mapped write-combined; the audio streams stay in SMMU pass-through.
- Programming a translating SMMU context for the audio streams resets the board; the hypervisor keeps those context banks.
- PRM commands go from the PRM port \(2\) and use PRM clock ids: the TX core clock is 0x30c. The macro and digital codec votes make the LPASS registers accessible.
- The VA macro gates the TX SoundWire master's clock on SM8550; with its gate and the TX macro's on, the link comes up and the codec enumerates as device 1.
- The primary microphone is AMIC3 on micbias 3 into ADC2, codec data port 1 channel 2, master port 2, TX decimator 0 from SWR\_MIC1 and codec DMA TX3, mono 48 kHz.
- iOS sees the plug-in device only with the Thunderbolt transport type: VirtualAudio makes it a driver device with one output and one input port. Built-in devices need Apple port descriptions, and a USB device needs a location the audio server does not take from a plug-in.
- The plug-in and the service share one timeline anchored at boot on the 19.2 MHz host timer \(400 ticks per frame, computed in 128-bit\). Playback and capture rings hold 65536 frames; the service takes 480-frame periods and keeps four in flight.
- The DSP answers a playback buffer once it has copied it, so the steady lead is measured per run \(about 1600 to 2000 frames\) and the published lead is at least 300 ms.
- Capture answers carry a byte count and an offset; only those bytes are taken, and a short period is normal.
- CoreAudio takes the host clock to be 24 MHz \(one constant behind AudioGetHostClockFrequency\). The plug-in finds that constant and the service sets it to 19.2 MHz on its shared page; without it the audio server's IO cycles ran 25 percent long and playback and recording stuttered.
- The zero time stamps start at the frame IO starts on, every 65536 frames, with the raw clock algorithm. A period under the safety offset stops the audio server's IO.
- The audio server's IO thread runs with a time constraint \(priority 97, period 409600 ticks, computation 204800\).
- The audio server is arm64e on iPadOS 27: dlsym signs the pointer it returns, so the plug-in strips the signature to read the two instructions behind AudioGetHostClockFrequency and calls through the signed pointer. The VirtualAudio image-added rebind is built for arm64 only, because the slot pointers there are authenticated with their slot address and a plain rebind faults.
- The audio overlay hides the system HAL plug-in directory from audiomxd. board.toml audio\_system\_plugins lists BTAudioHALPlugin.driver, and the runtime builder copies its unchanged bundle from the OS image. Other system plug-ins stay hidden.
- Audio takes AppsSmmuLock and uses sm8550\_gcc\_update32 for its GCC clock vote when present, so the vote and shared SMMU setup do not race Bluetooth and touch.
- The microphone rail request holds AppsSmmuLock because TCS 2 is shared with the USB rails. ADSP messages reach 560 bytes to fit UCSI.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Inherited sheng implementation notes below are reference material, not an aston hardware qualification.
- Playback sounds harsh in places; no speaker equalization or protection runs.

### Next action {#audio-next_action}

- Add the second microphone \(AMIC4\).

### Evidence {#audio-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [The shared FIFO fixture exercises the existing addressed 8-byte write and 4-byte read used by audio alongside the new standalone touch transactions.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/tests/geni_i2c_host.c)
- `source`: [Implementation and configuration described in this section](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/AudioProbe.cpp)
- `host`: [Reference sheng observation, not aston verification: PASS audioreach: 182 checks; PASS cs35l43: 225 checks; PASS GENI I2C: 2169 checks](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/check-audioreach-host.py)
  Command: <code>python3 scripts/check-audioreach-host.py; python3 scripts/check-cs35l43-host.py; python3 scripts/check-geni-i2c-host.py</code>. Revision: `9e9971883be72b2fd76b8fb552367a9e4940aa63`.
- `device`: [Reference sheng observation, not aston verification: Speaker test tone: DSP mapped the buffer, 155 periods sent and 151 returned, all six amplifiers PLL-locked with no error interrupts. WCD938x enumerated \(manufacturer 0x0217, part 0x010d\). Capture: 200 of 200 periods returned, 191328 bytes, 97 percent non-zero samples, peak 128 in a quiet room.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (sheng-adsp=2 sheng-audio=6); python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `9e2e6de1e63d9493e841d51c6b41108e75c7d537`.
- `device`: [Reference sheng observation, not aston verification: Playback and recording smooth from the start. Host clock set to 19200000 Hz, IO thread period 409600 ticks. 4822 of 4843 IO cycles 15 to 25 ms apart. Write-ahead 16501 to 19638 frames, skew -474 to 1 frames, 0 late periods.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (sheng-adsp=2 sheng-audio=14); play music and record in Voice Memos; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `dea464ef093349dd746582691b0eaa3807fe1441`.

## Power {#power}

`implemented`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#power-inputs}

- The existing EPSS governor and bq28z610 read-only battery telemetry.

### Configuration {#power-configuration}

- sheng-cpufreq-boost-ms=80; sheng-cpufreq-frame-ms=0; sheng-battery=2.

### Procedure {#power-procedure}

- Compare idle, touch scrolling and sustained work with battery current and per-domain frequency logs.

### Development findings {#power-findings}

- Salami \(2026-12-29\): battery level, the flashlight, long vibrations and screen off and on with the power button work. iOS shows plugging in and unplugging more slowly than Android; deep idle is not measured.
- Aston previously inherited a 1000 ms maximum-frequency touch hold and a 300 ms GPU frame floor. The phone now requests an 80 ms hold and disables the frame floor.
- These are board policy choices, not measured energy savings. The load governor and its existing downscale hysteresis remain active.
- Device 2026-11-09 \(boot 5, diag\): the pack current stayed negative for the whole run and every \[charger\] and \[usb\] row was zero. Charging on this SoC is the battery manager in the audio DSP, which was never started.
- sheng-adsp=2 now starts the DSP with the firmware of modem\_a \(read in place\). The board's adspslpi region is 0x9ea00000 + 0x4880000 \(devicetree and adsp.mdt span\); sheng's 0x4680000 leaves one of the 57 load segments outside, so package/AdspProbe.cpp uses the aston size.
- No driver of the fileset sets PE\_halt\_restart, so restart and power off spun until PEHaltRestart's 30 s timer panicked "Halt/Restart Timed Out" \(boots 6 and 7; shutdown notifications finished in under 1 s\). package/AstonHaltRestart.c issues PSCI SYSTEM\_RESET or SYSTEM\_OFF \(the firmware reports PSCI 1.1 with both\); a panic's own restart still stops on the panic screen. Charging \(sheng-adsp=2\) has no \[adsp\] row yet: that row is in the audio log group, now in the diag menu entry.
- iOS showed 20 %, Android then 33 %: OPLUS restores the level it last showed from PMK8550 register 0x8250 \(SDAM 0x82 + 0x50; observed under Android to follow the shown level\) when it is within 20 of the gauge \(oplus\_chg\_comm.c shutdown\_soc\). The iOS level was the gauge's own \(bq28z610 RelativeStateOfCharge, the register Android reads as chip\_soc\). AstonSocBackup.c writes each change of the iOS level to that byte when the SPMI arbiter gives the apps EE write ownership and the byte already reads 0..100.

### Completion criteria {#power-completion}

- Measured idle current and temperature stabilize, with no new frame stalls under the same workload.

### Current limits {#power-limits}

- No thermal sensor feedback or deep idle implementation is added. L3 still uses the inherited maximum vote.

### Next action {#power-next_action}

- Measure temperature and current during Run all.

### Evidence {#power-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [The salami PMIC boot probe reads the PMK8550 counter on SID 0 peripheral 0x61 with rollover handling. It reads the type and subtype of the PM8550B haptics peripherals on SID 7 at 0xf0, 0xf1 and 0xf2. Results appear in the power log. Wall time and haptic playback await device evidence.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/BootReset.c)
- `source`: [Implementation and configuration described in this section](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/ShengBattery.cpp)
- `host`: [Reference sheng observation, not aston verification: PASS battery manager: 4074 checks](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/check-battery-host.py)
  Command: <code>python3 scripts/check-battery-host.py</code>. Revision: `8719a19294bc79eed72366a19070acfd8e131737`.
- `device`: [Reference sheng observation, not aston verification: PPS adapter: 8.72 V at 1.3 A in, battery +1.99 A, 1 to 3 percent in 3 minutes. Mac: PD 5 V at 1.1 A in \(1.2 A limit\), battery +0.25 to +0.4 A on the desktop, 20 to 21 percent. Temperature 31.4 to 32.9 C; full 9353 mAh, design 9800 mAh, 172 cycles.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img; python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `8f5d921d7a3b71a20a97f551cad546dc8e2f3700`.
- `device`: [Reference sheng observation, not aston verification: CPU: domain 1 between 499 and 2803 MHz, domain 2 between 595 and 2956 MHz, about 1.2 GHz and 620 MHz mean when idle. GPU: every vote accepted, 61 percent of the time at 680 MHz at 7 percent mean busy.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/read-sheng-log.py)
  Command: <code>fastboot boot boot.img (sheng-cpufreq=4 sheng-gpu-dcvs=1); python3 scripts/read-sheng-log.py --wait 240</code>. Revision: `a338c71a6f83809c84686b4996478f1c4cd3f3ab`.
- `source`: [The GPU hard interrupt schedules CP preemption completion on a high-priority thread call that can take the submission mutex.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/GpuPowerProbe.cpp)
- `source`: [Aston CPU and storage candidate fix; host checks and remaining device checkpoints are described in reports/cpu-storage-fix.md.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/board.toml)

## Image assembly {#packaging}

`implemented`

Components: `DarwinBoot`, `XnuPrelink`, `SoftwareAES`.

### Hardware and dependencies {#packaging-inputs}

- Prelinked kernel, hardware DTB, generated ADT, trust cache, Data seed, platform identity and firmware DTB.

### Configuration {#packaging-configuration}

- Use salami\_ios27\_defconfig and tools/build-local.sh; Mu-Silicium salamiPkg makes the boot image.

### Procedure {#packaging-procedure}

- Build kernel and package, then payload with --unique-chip-id and the selected trust-cache/Data inputs.
- Run ./unixnu bootimg -D ../UniXNU-sheng --uefi ../uefi-sheng --dtb &lt;firmware.dtb&gt; and inspect the assembly report.

### Development findings {#packaging-findings}

- Salami \(2026-12-30\): tools/deploy.sh adds the boot menu, packs the root image, writes sda15 from recovery and compares it afterwards. The kernel and payload build on a Mac with Xcode 27.
- The build stages a hash-checked RamBlock copy before all consumers. source.json records its source revision and patch digest.
- Existing Data seed identity is preserved; a normal rebuild must not request init\_data or choose an erase action.
- XnuPrelink keeps retained kexts at their collection addresses, so each native segment must fit before the first retained kext segment of its root. The iPhone17,2 24A446 collection, with this board's roots, leaves 11872 KiB for \_\_TEXT\_EXEC and \_\_KLD, 1165 KiB for \_\_DATA\_CONST and \_\_LASTDATA\_CONST \(to AppleARMPlatform\), and 1872 KiB for \_\_DATA \(to Libm, which IOAVFamily needs\). The iPad17,3 collection leaves 11968, 1571 and 1952 KiB.
- The iPadOS build b5bb234 needs 11888, 1392 and 1920 KiB there. The iOS build leaves out the WiFi stack \(893 KiB code, 75 KiB data\), the embedded GPU firmware \(151 KiB of constants, ASTON\_GPU\_FIRMWARE=1 restores it\) and the sparse IOUserServer dispatch table \(160 KiB of constants\). An offline run of XnuPrelink's Layout with those sizes leaves 864, 93 and 16 KiB.
- CI 42832522940's native kernel needed 1904 KiB of \_\_DATA: BootLog's weak WiFi rings \(native\_wifi\_text, \_note, \_pmic, \_dump\) still got zero defaults of their declared sizes \(72 KiB\) from the source storage build. package/WifiAbsent.c defines them with one element; a ld64.lld check shows the strong definitions drop the weak ones. Recomputed with section alignments, \_\_DATA is 1840 KiB of 1872.
- Prelink of that kernel against the iPhone17,2 kernelcache, run offline with emit\_prelink.py: without reviewed pins 206 kext calls bind to the unmapped-call stub and 30 kext pointers stay unmapped. With UniXNU-ishtar's ported iPad17,3 pins, 23 and 25 remain. scripts/derive-fileset-pins.py adds 11 function and 9 data pins \(e.g. task\_is\_privileged, csm\_resolve\_os\_entitlements\_from\_proc, IOService::Start\_Invoke, OSObject::metaClass, gIOParentMatchKey\). It reads each unmapped target's kext slots at the same place in the iPad17,3 collection and takes the iPad pairing. With scripts/fileset-24A446-d94ap-symbols.json, 10 stubbed calls and 2 unmapped pointers remain. Each of those is unpaired on iPad17,3 too, where the b5bb234 build left 19 and 2 and booted.
- iOS boot 7: Settings blocked at launch in SCNetworkInterfaceCopyAll, waiting in SCDynamicStoreNotifyWait for Plugin:InterfaceNamer. The kernel has no IONetworkingFamily, so configd's InterfaceNamer published only at its 300 s WaitStackTimeout \(configd started at 55 s\). \[payload.runtime\] overlay\_tool \(unixnu-patches/0003\) writes the plugin's Info.plist with 5 s and 10 s timeouts into the GPU addon, and aston-interface-namer-overlay.patch mounts it over InterfaceNamer.bundle; BootLog's A row reports ifnamer=stage/status.
- fairplayd.H2, the iPhone17,2 name of fairplayd.A2, relaunched every 10 s and blocked Freeform on com.apple.fairplayd.versioned; sheng-lite now disables it next to the A2 label.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Windows host checks do not compile the arm64e kernel. The pinned macOS/Xcode build and phone boot are pending.

### Next action {#packaging-next_action}

- Keep the last working payload before each installation.

### Evidence {#packaging-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [Salami's payload menu offers separate GENI touch, read-only PMIC and stock App Store service test entries. Their options fit within the boot argument limit.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/tools/deploy.sh)
- `source`: [Implementation and configuration described in this section](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/patches/xnu/series)
- `source`: [The 27 archive recipe explicitly selects --lto for the fileset reference. The common builder invalidates stale references and handles LTO link objects; XnuPrelink records the recovered 24A446 ABI identities.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/board.toml)
- `source`: [Historical working-tree observation: sheng b714917c, iPadOS 27.0.1 24A446, boot-prelink-fixed.img: instruction fetch abort at 0xfffffff00dbb4c74 with LR 0xfffffff00b5a3340 in native\_legacy\_display\_allocate. Corecrypto and SourceStorage initialization had completed.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: 62 prelink regressions pass. The packed kernel has 266 fixed original-function branches \(205 mobile graphics, 51 HID, eight IOSurface, two GPU\), preserved absolute GOT values and no additional native external branch instructions. This is host evidence, not a desktop boot result.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: sheng b714917c, 24A446: NativeLegacyDisplay and NativeHidInput initialized, APFS mounted the root OS and SystemCryptex, then load\_init\_program stopped with offline scratch Data mount failed: 2. The payload lacked initrd and PackedRAMDisk.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: Recovered runtime inputs match boot-framepath.img: seed 1bde7901df3acd0e8a14cd89928bedc12c07ef2128c6bce18ffccf3611a666a3 equals the existing data-seed-215g-skipca/data.dbr. The payload includes the original owner trust cache and GPU addon, required ADT placeholders and 870-byte normal arguments without autoreset or data-reset. Checks cover 266 branches, five absolute data symbols and 189 vnode descriptor pointer sites. Local inputs are stored in the ignored UniXNU unixnu.local.toml.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [Historical working-tree observation: The repaired v4 kernel and restored runtime inputs ran to the 120-second auto-reset deadline: log state 2, 61 rounds, zero write errors and no panic. SpringBoard PID 30, backboardd PID 61 and wifid PID 49 are present. The diagnostic image differs from the normal payload only by sheng-autoreset=120. Visual presentation was not verified. Two unresolved data imports and 24 trap references remain outside this boot qualification.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-startup-repair-2026-11-02.md)
- `source`: [The iPadOS 27 payload runtime prepares IPSW trust modules, source-built GPU/audio addons and explicit first-install Data before kernel compilation. Existing installations reuse the original seed; its content hash and UUID are recorded. The normal board arguments now include the validated persistence, GPU, display and log switches without relying on unixnu.local.toml.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/board.toml)
- `source`: [The package workflow selects the repair UniXNU revision, restores or imports the original Data seed, and preserves a seed backup. Cache loss fails unless first-install generation is explicitly selected. Rebuilding the full reference exposed lost order matches for IOCircularDataQueueCopyLatest and get\_aiotask; the fixture now fixes both identities and the profile rejects new unresolved references.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/.github/workflows/package.yml)
- `source`: [The iPadOS 27 payload sets two environment variables for iconservicesagent in the launchd service cache.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/board.toml)
- `source`: [Global AppSync scope, on-device signature repair, dynamic kernel trust, native ABI observations and successful host/kernel/payload/boot-image builds with the concurrent backlight sources. Original Data is preserved. The combined image was accepted by fastboot boot on b714917c; desktop and application behavior remain to be observed.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/reports/ipados27-appsync.md)
- `source`: [Aston CPU and storage candidate fix; host checks and remaining device checkpoints are described in reports/cpu-storage-fix.md.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/board.toml)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Serial or framebuffer diagnostics, panic region, boot checkpoints and a recovery path.

### Configuration {#diagnostics-configuration}

- boot-progress=2 enables checkpoints; source and image revisions accompany every log.
- On the iPadOS 27 native source path, sheng-log=1 plus boot-ui-trace=1 starts a separate process-capture worker. boot-ui-focus3=chronod adds the display-query client to backboardd and SpringBoard. Arm64e return-address PAC is stripped for diagnostic stacks.

### Procedure {#diagnostics-procedure}

- Run the existing check for the changed area and keep its command, output and input revision.
- Record the last completed checkpoint and the first failing operation; link the captured output.

### Development findings {#diagnostics-findings}

- Salami \(2026-12-30\): the last 8192 blocks of sda15 hold the kernel log and skip=8314880 the diagnostic export. The record performance entry stores frame and touch traces; scripts/sheng-latency-report.py reads both presentation paths. Salami Test \(testapp/\) checks features and smoothness on the phone.
- The boot log records APFS Data capacity at mount separately from persistence state, with a status code for missing attributes or invalid geometry. It never substitutes invented capacity.
- Files, fileproviderd and diskspaced exit reasons join the existing exit diagnostics. A successful block read does not prove that the storage UI or application containers work.
- Windows native fixtures cover publication order, failure gates, CPU samples and XNU QoS rules; no WSL or QEMU is used.
- Every restart panicked in vnode\_rele\_ext \(usecount -ve, v\_type VBAD\) during vfs\_unmountall's system pass on the sealed OS volume under the SystemOS union \(dounmount, vflush, vclean, vnode\_update\_identity\); sheng records the same panic on low-battery shutdown. patches/xnu-12377/aston-reboot-readonly-unmount.patch leaves read-only mounts mounted in that last pass; Data is unmounted and synced in the first pass as before.
- scripts/pull-aston-data.py copies the changed Data pages from TWRP read only \(hashes compared on the phone\), scripts/build-aston-data-image.py lays them over the seed and scripts/apfs-read.py lists and extracts files \(unencrypted APFS, stdlib\), so iPadOS's own crash reports can be read after a test.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- A Data mount capacity row is a boot-time snapshot, not live free-space accounting. No new device log is available.

### Next action {#diagnostics-next_action}

- Record a new performance trace after each measured change.

### Evidence {#diagnostics-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [The input log records the selected S3908 transport and GENI errors. The power log records RTC count and haptics peripheral identification when the salami PMIC probe is selected.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/BootLog.c)
- `source`: [Implementation and configuration described in this section](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/scripts/read-sheng-log.py)
- `source`: [CLI1 header flag 1 identifies exact user-mode samples with the interrupting CPU ID in the wait field. The target CPU records its own timestamp, PC, LR and FP. CPF1 records the policy vote and EPSS domain state per governor window.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/BootUiTraceProbe.c)
- `host`: [Reference sheng observation, not aston verification: The shared sampler retains the three expected return addresses for a blocked thread. The regression covers the TH\_WAIT \| TH\_RUN transition observed in boot 6ba5a54e, terminating threads, missing or out-of-stack saved state and a wrapping frame address.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/scripts/check-boot-ui-trace.py)
  Command: <code>python3 scripts/check-boot-ui-trace.py</code>. Revision: `571fcc972a4ea3e8c402183ba98a0a8f67a4750a`.
- `source`: [With cs-profile=1, exact cross-calls target the SpringBoard main thread. The trace includes Mach wait durations and destinations, per-core PMU availability, EL0 instructions and cycles, and sampler time.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/scripts/sheng-springboard-profile.py)
- `source`: [Aston CPU and storage candidate fix; host checks and remaining device checkpoints are described in reports/cpu-storage-fix.md.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/patches/xnu-12377/aston-data-diagnostics.patch)
- `host`: [Windows native policy, publication and capacity fixtures passed. API stand-ins do not qualify XNU, APFS or phone hardware; area remains implemented.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/reports/cpu-storage-fix.md)
  Command: <code>python scripts/check-aston-cpu-storage.py --xnu .cache/xnu-verify --ramblock .cache/RamBlock --cc .cache/toolchain/ziglang/zig.exe cc</code>. Revision: `c72ab4e2aa75727569162823cac20100b4c36703`.
- `device`: [Boot 5: 240 rounds, 0 write errors; reboot panic vnode\_rele\_ext symbolized against the CI 42596717622 kernel; 152 CrashReporter and 142 DiagnosticReports files read from Data.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/reports/aston-boot5-20261109.md)
  Command: <code>python3 scripts/read-sheng-log.py --decode log.bin; python scripts/pull-aston-data.py; python3 scripts/apfs-read.py data.img find .ips</code>. Revision: `1ed895b0299f38274ca15657b9d9eca3c3ad6c39`.

## arm64e-os {#arm64e-os}

`implemented`

### Hardware and dependencies {#arm64e-os-inputs}

- iPadOS 26.5.2 build 23F84 IPSW for iPad17,1 to iPad17,4; target identity iPad17,3 J820AP.
- Public XNU source xnu-12377.121.6; arm64e profile requirements in https://unixnu.com/porting/arm64e.

### Configuration {#arm64e-os-configuration}

- iPadOS 27.0.1 \(24A446\) on XNU 12377.121.6 with the selected ordered compatibility patches.

### Procedure {#arm64e-os-procedure}

- Check FEAT\_PAuth, EL1 key register writes and PAC instruction behavior on all eight CPUs.
- Build the arm64e kernel from xnu-12377.121.6 with the ported 4 KiB patches, then prelink the 23F84 kexts.
- Follow the bring-up order: arm\_init, bsd\_init, root mount, launchd, SpringBoard.

### Development findings {#arm64e-os-findings}

- Salami \(2026-12-30\): iOS 27.0.1 \(24A446\) runs on XNU 12377.121.6. This phone's 19.2 MHz timer broke Swift's Task.sleep, which assumes 24 MHz; text-fixup1 corrects it \(confirmed on the phone\).
- The CPU and Data diagnostic patches apply after the existing device series. They do not change the XNU source pin or claim a new OS ABI qualification.

### Completion criteria {#arm64e-os-completion}

- The arm64e kernel reaches launchd on sheng from the 23F84 root volume, then SpringBoard.

### Current limits {#arm64e-os-limits}

- Full kernel link and device ABI qualification remain pending for this branch.

### Next action {#arm64e-os-next_action}

- Look for other uses of a fixed 24 MHz clock.

### Evidence {#arm64e-os-evidence}

- `source`: [Salami's own state per issue number, with what was seen on the phone and what was only built or tested on a Mac](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/docs/known-issues.md)
- `source`: [App Store service test restores Apple fairplayd.H2 and adid as stock launchd jobs. The 24A446 daemon imports IOKit, Security, AuthKit and MobileGestalt. On the baseline boot, the stock App Store reported no network route. After Wi-Fi and time synchronized, Safari loaded apple.com and App Store still reported that it could not obtain the hardware platform. The test payload built with matching OS and SystemOS windows. Stock service start, authorized download and app launch await the test boot.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/package/BootWatchdogPolicy.c)
- `source`: [The CoreFP probe wraps a local Android AArch64 library in Mach-O with Darwin linker fixups and a limited Android ABI shim. The supplied Apple Music 7.1.0 beta library returned JNI 1.6 on Apple silicon macOS. Salami accepted and registered the probe IPA over USB with its application-identifier entitlement. The arm64 app faulted in dyld startup on pointer authentication. The rebuilt arm64e app loaded both dylibs in the iOS 27.0.1 device log and the operator observed JNI\_OnLoad returning 0x00010006. FairPlay service integration remains pending.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/tools/corefp-darwin/README.md)
- `host`: [Reference sheng observation, not aston verification: IPSW SHA-256 f7f55fa36097a0c8f8784eefcd9eabfce3a1c55ecd470f6885f4862a9446f9c3; kernel Darwin 25.5.0, xnu-12377.122.8\~1/RELEASE\_ARM64\_T8142; 317 kexts.](https://updates.cdn-apple.com/2026SpringFCS/fullrestores/140-25976/000BB0A6-045B-47FF-AE4E-D8BF722E24FD/iPad17%2C1%2CiPad17%2C2%2CiPad17%2C3%2CiPad17%2C4_26.5.2_23F84_Restore.ipsw)
  Command: <code>shasum -a 256 &lt;ipsw&gt;; ipsw extract --kernel &lt;ipsw&gt;; ipsw kernel version &lt;kernelcache&gt;</code>. Revision: `759eb61b6b8d475de5b3d1b39e1de1f5294e8d9a`.
- `host`: [Reference sheng observation, not aston verification: dyld cache iOS 26.5, 4261 images, 83 subcaches; 1208 SMSTART SM and 1287 SMSTART ZA in 11 subcaches. Sampled functions with names include \_sme\_sgemm, \_sme\_strsm and \*\_SME2.](https://updates.cdn-apple.com/2026SpringFCS/fullrestores/140-25976/000BB0A6-045B-47FF-AE4E-D8BF722E24FD/iPad17%2C1%2CiPad17%2C2%2CiPad17%2C3%2CiPad17%2C4_26.5.2_23F84_Restore.ipsw)
  Command: <code>ipsw extract --dyld -a arm64e &lt;ipsw&gt;; scan 4-byte aligned words for SMSTART SM (0xd503437f) and SMSTART ZA (0xd503457f)</code>. Revision: `759eb61b6b8d475de5b3d1b39e1de1f5294e8d9a`.
- `host`: [Reference sheng observation, not aston verification: 27 patches on xnu-12377.121.6; mach.development.bcm2837 links, 19789128 bytes, arm64e MH\_EXECUTE with LC\_DYLD\_CHAINED\_FIXUPS \(pointer format 7\). The prelink step stops: the input is MH\_FILESET.](https://github.com/UniXNU/UniXNU-sheng/blob/689400177f93219a38bd7cf5ae2e9f5782adc594/configs/sheng_ipados26_defconfig)
  Command: <code>./unixnu defconfig sheng_ipados26_defconfig -D ../UniXNU-sheng; ./unixnu kernel -D ../UniXNU-sheng</code>. Revision: `4ed86f68213ed7dc83726987c2d3a78b7c16114a`.
- `host`: [Reference sheng observation, not aston verification: 298 entries, base 0xfffffe0007004000, 585131 fixups in pointer format 8, 0 symbols in every entry. For the 31 prelink roots \(30 with code, 7 kernel resources\): 1864 kernel targets, 47807 pointer sites, 42027 branch sites.](https://updates.cdn-apple.com/2026SpringFCS/fullrestores/140-25976/000BB0A6-045B-47FF-AE4E-D8BF722E24FD/iPad17%2C1%2CiPad17%2C2%2CiPad17%2C3%2CiPad17%2C4_26.5.2_23F84_Restore.ipsw)
  Command: <code>parse LC_FILESET_ENTRY, LC_DYLD_CHAINED_FIXUPS and kext __TEXT_EXEC branches of the decompressed kernelcache</code>. Revision: `4ed86f68213ed7dc83726987c2d3a78b7c16114a`.
- `source`: [The XNU patch records Mach receive waits for the selected thread and handles trapped PMU reads during profiling.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/patches/xnu-12377/sheng-main-thread-profile.patch)
- `source`: [Aston CPU and storage candidate fix; host checks and remaining device checkpoints are described in reports/cpu-storage-fix.md.](https://github.com/justinthebergejr/UniXNU-salami/blob/a524edc77e6ec044dc9c99c2df86da143a4e6039/board.toml)

</div>
