# Xiaomi Pad 7 Pro \(ottocsb\)

[ottocsb/UniXNU-muyu-macos](https://github.com/ottocsb/UniXNU-muyu-macos)

<div v-pre>

Muyu, iPadOS 27.0.1 \(24A446\) main line: reaches SpringBoard with the Uke GPU/display stack, Novatek touch, native PAC diagnostics, Ath12kWifi and QcomIris/VideoToolbox hardware decode. The memory window is settled at 6 GiB \(0x180000000\); 7/8 GiB fail to reach the kernel. p149/p150 verified 5 VT sessions and 21 firmware frames with out == in and drop 0; continuous playback still stalls after one frame because no audio output device exists \(AudioQueue error -66681, 0 audio devices\). SHLOG lives in the tail 32 MiB of the unixnu partition. Package134 exact source is 8c174fba22ac176777201b8422ae64e2e9f97cc8, 29 commits behind public main; see docs/HANDOFF-2026-12-23.md, BUILD.md and docs/evidence/p134/. The 17-line desktop is archived at tag line-ipados-17.

Source record: [porting.toml](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/porting.toml), `dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `implemented` |
| [usb](#usb) | `implemented` |
| [Network](#network) | `device-verified` |
| [Audio](#audio) | `not-applicable` |
| [Power](#power) | `host-verified` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [video](#video) | `device-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- board.toml is the board \(schema\_version = 2, soc\_source = sm7675, os\_profile = ipados-27.0.1-24A446\). It is the only board file in the repository; the 17 line is the tag line-ipados-17.
- The SoC layer is pinned in feeds.toml \(kind = "soc", name = sm7675\) at 7f857a8, and unixnu.lock records the same commit, so the two cannot drift.
- 24A446 kernelcache sha256 38e6d9fa5f789b82... — the same OS-profile member the uke line prelinks against \(kernel.json inputs.kernelcache\_sha256\).
- Framework: the ../UniXNU checkout \(one framework, upstream main merged plus the 27-line commits\), output under out/muyu/ipados-27.0.1-24A446/muyu-userland/.

### Configuration {#configuration-configuration}

- schema\_version = 2, SM8635 device on the sm7675 24A446 OS profile, muyu kit. Patch series is four layers, the shape UniXNU-uke uses: arch:patches/xnu/series \(64\) + soc:patches/xnu-12377/series \(2: sheng-platform-power, native-smp-secondary\) + os:patches/xnu/series \(4\) + device:patches/xnu-27/series \(4\) = 74. unixnu status --json prints the resolved order, and scripts/audit-27-config.py fails if its own count differs.
- 105-token boot config identical across u150-u157; u158/u159 drop exactly muyu\_usb=1 muyu\_usb\_panic=1.

### Procedure {#configuration-procedure}

- cd UniXNU; ./unixnu build kernel -D ../UniXNU-muyu; ./unixnu build payload -D ../UniXNU-muyu --data-ramdisk fw/data-seed.img --trust-cache fw/trust-24A446/24A446-original-trust.bundle
- python3 UniXNU-muyu/scripts/patch-vendor-boot.py --base /tmp/vendor\_boot\_base\_96m.img --payload &lt;out&gt;/payload/payload.img --output fw/vendor\_boot\_27-uNNN.img

### Development findings {#configuration-findings}

- P47 replay treats the XNU log suffix as a minimum-width microsecond count. The 159.9 to 162.5 s window contains 47 copies and the 159.9 to 163.01 s window contains 70.
- P42 drains the native GPU trace on the log thread, reporting hardware-stamped jobs separately from matched display requests. Host test covers invalid ticks, overlapping frames and missing requests.
- P39 mode 2 accepts the additional loader run only with the expected window geometry, clipping it at the last complete 32 MiB twig. The three original P38 ranges and kept reservations remain in force.
- P38 limits outside adoption to current DarwinBoot offers fully contained within three System RAM ranges below the main window on the 12 GiB board. P37 replay selects 58752 pages at 16 KiB. Per-run counters are checked by summarize-muyu-macos.py.
- The macOS-only P37 patch buffers outside-memory decisions until the early boot adoption report. MuyuLog samples GopFramebuffer CPU copies and VM counters during timed tests.
- The isolated macOS platform build links ArmCpu, ArmDTPlatform, pthread and source corecrypto. The 4 KiB 26C5035r fileset has 91 closure entries, no missing references or stubs, and SHA-256 32ebe8a20c0dbc73ce25b4aac07b8cfc8545dc666a16fca369998180e0958899. Runtime qualification remains pending. PSCI idle and platform sleep are disabled for this configuration.
- The native arm64e reference kernel linked with split-segment records and no undefined symbols. The Linux Clang patch accepts the fourth XNU pointer authentication flag and uses the existing authenticatesNullValues qualifier. The arm64e test compiled to PACDA and AUTDA. The reference build disables the native timer until ArmCpu is linked.
- The independent macOS 26C5035r reference configuration disables archive builds and removes the historical iPadOS boot image nodes. scripts/check-muyu-macos.py generates a temporary Mac17,11 ADT and checks the 182 LF patches against the resolved XNU checkout. The explicit Sm8550Platform feed selects kits/Sm8550Platform at catalog revision 507be685956d29a7e0f256f44547b732618c5375. The iPadOS GPU preflight sees 21 components. This does not validate SM8635 GPU operation.
- The repository builds the 27 line from a clean checkout since 2026-11-08 22:30. Before that the 27-line config lived only in a temp tree, then in a second board file that had to be copied over board.toml; the board was promoted in place and the temp path is no longer a build input.
- u152-u159 kernel version strings all read '\(u151\)': the device source was not bumped after u151; multi-MB image diffs between rounds are consistent with LTO/layout churn plus payload repack, and the u157-&gt;u158 delta is exactly 989 bytes \(FAT timestamps, random-seed, boot-args region\).
- Last build \(16:13\) reports mapping\_complete=false, runtime\_qualified=false, loadable=false, allow\_missing=true, missing AppleARMWatchdogTimer + IOHIDFamily, 26 stub sites, Image4 personality dropped; it was flashed anyway \(u159\) with no recorded decision.
- CLEANUP 2026-11-08 21:20, restructured 22:05, format 2 22:30 \(maintainer: 'the 27 line is many AIs handing over, keep it clean', then 'follow the 17 line structure', then 'the repository is not in the official format'\). The 27 line could not build itself from this repo, and four smaller faults hid behind that. \(1\) The series was declared by the board and here, but had never been committed; patches.py does not glob and does not fall back — it raises 'patch series missing' and stops — so every u-round was built from a temp tree whose copy of the file existed only there. \(2\) That recovered file pasted the framework patches in as 67 absolute paths plus 5 device patches \(72\). It has been replaced by the layered form the framework and uke actually use — arch/soc/os/device, each resolved into its own checkout — so the device layer is now only patches/xnu-27/series and nothing in it can fall out of step with the framework. \(3\) The two lines shared one patch directory, and a schema\_version 1 board globs patches/xnu/\*.patch: the 27 line's 4 patches were being applied to 17-line kernels, and a 17-line patch parked in a backlog/ subdirectory was silently dropped from them. Split now — patches/xnu/ = 17 line \(16 patches, archived with tag line-ipados-17\), patches/xnu-27/ = 27 line \(4 patches, listed\) — and scripts/audit-27-config.py fails if the two overlap or if the series and its directory disagree. \(4\) native-source-storage=1, -bravearkdeferredconsole and muyu-ignition-trace=1 had no parser in any checkout; the first two are uke's names \(-ukedeferredconsole / uke-ignition-trace\) and for ignition u44's sysctl two-liner only ever existed in the temp tree, so IPADOS27-MIGRATION §6.58.2 is not reproducible from here. All three are comments now. \(5\) configs/muyu-27-defconfig never existed; the board names configs/muyu-userland\_defconfig. \(6\) The SoC layer was documented as one patch from a private sm8635 repository while the board actually resolved sm7675 through feeds.toml; the audit now reads soc\_source and the count is 2, not 1.
- FRAMEWORK CONSOLIDATION 2026-11-08 22:40, which resolves the deviation recorded at 21:40: the 16:12 build resolved its compatibility patches through the core UniXNU checkout while this record said UniXNU-27, and the two had drifted \(offline-owner-boot-manifest, offline-owner-systemos-mount, zzz-boot-progress differ\). The fork was unshallowed, merged onto upstream f924843, and the eight 27-line commits that existed only in the old clone were merged in on top, so ../UniXNU is now the one framework for both lines. The old clone is frozen as a reference; the porting audit reports a single checkout and cross-checks its patch count against unixnu status --json.

### Completion criteria {#configuration-completion}

- defconfig/kernel/payload build completes and the prelinked MH\_FILESET kernel.macho is produced; boot config embedded in the payload is machine-readable from the images.

### Current limits {#configuration-limits}

- No manifest/hash verification of the packed image \(uke's release/verify step is not used\). The unqualified-final-build policy is undocumented.

### Next action {#configuration-next_action}

- Record why the 16:13 unqualified build was flashed; decide a policy for loadable=false candidates; keep board.toml the single board file \(the 17 line is a tag, not a second board\).

### Evidence {#configuration-evidence}

- `host`: [u158 = u157 + 989 bytes: FAT timestamps + chosen random-seed + boot-args region removing muyu\_usb/muyu\_usb\_panic; recorded images fw/vendor\_boot\_27-u157.img 27507b1e... / u158 0bf6ba5f... \[§3\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-11-08.md)
  Command: <code>python3 diff-clusters vendor_boot_27-u157.img vendor_boot_27-u158.img</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `host`: [kernelcache\_sha256 38e6d9fa... equals the uke-recorded 24A446 member; candidate 95,764,480 B sha256 7b083c24..., loadable=false; recorded 2026-11-08 16:13 build \[artefact: kernel/kernel.json\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-11-08.md)
  Command: <code>cat out/muyu/ipados-27.0.1-24A446/muyu-userland/kernel/kernel.json</code>. Revision: `0000000000000000000000000000000000000000`.
- `source`: [format 2 board promoted in place: schema\_version = 2, soc\_source = sm7675, os\_profile = ipados-27.0.1-24A446, four-layer patch\_series](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/board.toml)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`, `Mu-Silicium`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium UEFI fd packed into boot.img \(2.1 MB\), built 2026-11-05 and reused since.
- Stock vendor\_boot template \(/tmp/vendor\_boot\_base\_96m.img\) patched with the payload ramdisk.

### Configuration {#firmware-configuration}

- boot partition carries the UEFI fd; vendor\_boot carries the XNU payload via patch-vendor-boot.py; ABL boots the init\_boot ramdisk \(stock Android\) — see diagnostics.

### Procedure {#firmware-procedure}

- tools/muyu-flash-mode.sh xnu fw/vendor\_boot\_27-uNNN.img \(preflight + flash vendor\_boot + fastboot boot boot.img, all ledgered\)

### Development findings {#firmware-findings}

- P47 retains the P46 arguments and marks the single-job timing build in firmware.
- P46 retains the P45 arguments and marks the cadence build in firmware.
- P45 keeps the P44 arguments and language shim, changing the firmware label for the parallel cache test.
- P44 retains P43 boot arguments and adds a phase-2 language preference migration and display mapping diagnostics.
- P43 firmware and board add muyu-half-workers=3 to the P42 timed diagnostic configuration.
- P42 firmware and platform add gpu-trace=1 and sheng-gpu-timeline=1 for a timed boot.
- P41 changes the P40 firmware version label only. Kernel arguments are unchanged.
- P40 uses the P39 kernel arguments and memory layout with a separate P35-based firmware label. The image checker verifies the P40 boot hash.
- P39 applies to P35 and pairs with patches/linux/muyu-p39-board.patch. The DarwinBoot floor and excluded-range table select a fixed 6 GiB window with window-auto=0.
- P38 is an alternative to P37 on top of P35, enabling muyu-high-ram=1 for a 180 s temporary boot.
- P37 applies after P35 for RAM testing only. Firmware and payload add autoreset=180, retaining Data. See MACOS.md for the outside-memory and display diagnostics.
- The P02 RAM probe adds DarwinBoot e27fa7b0708023282b7bc9850e2b913efe96b51c for protocol discovery without calling Boot. Offline inspection found 96 FVMAIN files and none of the remaining 11 excluded modules. On 2026-12-27 fastboot accepted P02 once and Android boot completion was observed on slot A after 62 seconds. The operator read stride 3200, format 1, framebuffer 0xe3940000, loader revision 20000 ready 1, and a 9 GiB free run at 0x8c0000000 from the screen. P03 packs XNU in an Android v0 ramdisk; booted once from RAM on 2026-12-27, it reached XNU on the device and printed kernel log, then panicked at arm\_vm\_init.c:1378 \(contiguous PTE hint mismatch\). P04 adds use\_contiguous\_hint=0; booted once from RAM on 2026-12-27, it passed VM, scheduler and corecrypto integrity initialization, then stopped on a PAC failure in IOService::\_Dispatch because the Linux iig did not re-sign member function pointers. P05 fixes that; booted once from RAM on 2026-12-27, it reached the wait for the root volume \(IOMedia UUID of the macOS system volume\). No storage or user space yet. P06 adds the source UFS driver with a read-only check \(native-ufs-probe=10\); booted once from RAM on 2026-12-27, it panicked in bzero before any partition was read because the device tree declared only the first 2 GiB of DRAM. dts/muyu-macos.dts declares both banks; that image booted once from RAM on 2026-12-27 and read the LUN 0 GPT, with userdata bounds matching Android. P07 switches to the 16 KiB root kernel with authenticated root policies and the Data seed; booted once from RAM on 2026-12-27, DarwinBoot refused it because the firmware did not pass the seed, so XNU did not run. The fixed image booted once from RAM on 2026-12-27: the 16 KiB kernel ran, the root policy signatures verified and the UFS check matched. P08 boots root from unixnu; checked offline only. The 96 GiB unixnu partition was created on 2026-12-27 and Android still boots; the root image was written to it and read back with a matching SHA-256. P08 booted once from RAM on 2026-12-27: root mounted from unixnu and launchd ran as pid 1, then mount-phase-1 failed because the root container is read-only and the Data disk had no store. P09 adds the boot shim and the persistent store; it passed both mount phases and the Data setup, then launchd aborted. P10 adds the Darwin 26 lockdown sysctl and spawn attributes; booted once from RAM on 2026-12-27, user space kept running past pid 758 without a panic. P11 adds the framebuffer display, software AES and a frameless en0; booted once on 2026-12-27, the screen went black and the tablet restarted, cause unknown. P12 keeps the kernel log at the end of unixnu; its device run was reset because sheng-smp=0 is not an argument of this kernel and the secondary cores started with a stale cpu\_ttep. P13 \(smp=0\) and P14 \(smp=1, cpu\_ttep cleaned\) each ran on the device until their planned restart. P15 to P26 \(2026-12-27 UTC\) add the Adreno 735 driver, the NativeMetal plugin and the touch screen as an absolute mouse; P25 showed the macOS desktop and P26 answered two taps injected at the touch driver. All were booted from RAM. A finger on the panel has not been tried.
- The separate macOS P01 screen probe uses Mu-Silicium 30cadfb43a8c2a234117a5503ca5b5c0058116c1 and the ADB-observed DTB 3 / DTBO 0 from OS4.0.4.0.XOYCNXM. Offline extraction found 95 FVMAIN files and none of the 12 excluded drivers or apps. This v4 probe contains no OS payload. On 2026-12-27 the operator saw MUYU UEFI P01 and GOP 3200 x 2136 during a fastboot RAM boot. ADB confirmed Android boot completion on slot A about 65 seconds after dispatch. This verifies the UEFI display path only. Proprietary DXE storage behavior remains unverified.
- The vendor\_boot patch pipeline has been exercised hundreds of times per the ledger \(2651 rows\) without a packaging failure.
- The EDK2/UEFI artifact is a 2026-11-05 build not regenerated by the current flow; UniXNU/out deletion would lose it \(UKE-FULL-WALKTHROUGH §5, unchanged\).

### Completion criteria {#firmware-completion}

- UEFI menu boots the payload entry from vendor\_boot on this device.

### Current limits {#firmware-limits}

- UEFI firmware itself is not rebuilt by the current flow; no verify step; 'firmware' here means the boot path, not a re-qualified FD build.

### Next action {#firmware-next_action}

- Regenerate boot.img from Mu-Silicium sources once, record its sha, and add it to the ledger as a build step rather than a reused artifact.

### Evidence {#firmware-evidence}

- `device`: [hundreds of preflight+flash vendor\_boot+boot rows with rc=0 through 2026-11-08; recorded u159 2026-11-08T08:14:20Z \[artefact: logs/flash-ledger.tsv\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-11-08.md)
  Command: <code>grep -c preflight logs/flash-ledger.tsv</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- The current 27-line menu carries both the legacy sheng-smp=0 and the official smp=1 armcpu-spi-ipi=1. The current ArmCpu \(UniXNU/drivers/ArmCpu/ArmCpu.cpp\) parses only 'smp' \(secondary CPU opt-in\) and 'armcpu-spi-ipi'; sheng-smp has no consumer in the current kernel. Historical u150-u159 images used sheng-smp=0 armcpu-spi-ipi=0 for single-core bisect experiments.

### Configuration {#cpu-configuration}

- Eight-core SMP: \`smp=1 armcpu-spi-ipi=1\` is added to both xnu entries by postprocess-log-boot.py and present in every current cycle image \(gm102 onward; verified in package52-persist gm115-118\). The legacy \`sheng-smp=0\` token remains in the menu but is inert.

### Procedure {#cpu-procedure}

- Boot a current cycle image; decode the SHLOG window with read-board-log.py and check \`cpu\_start\(\) cpu: 0..7\` plus \`arm\_cpu\_init\(\): cpu 1..7 online\`.

### Development findings {#cpu-findings}

- UKE-CODE-AUDIT.md §4 records that uke treats single-CPU as a bisect fallback, not a target, and fixed SMP with the SPI-IPI path; the 27 line now runs the same shape \(smp=1 + armcpu-spi-ipi=1\).
- gm118 cycles/gpu-gm118-persist3/logs/muyu-21c59b54 at 26.22 s logs cpu\_start\(\) cpu 0..7 and arm\_cpu\_init\(\): cpu 1..7 online; the round ran 330 s with no panic and all USB/pairing checks passed. The S0 CPU probe in the kernel report is an early single-core observation fixture and is not the runtime CPU count.

### Completion criteria {#cpu-completion}

- Eight-core boot and sustained multi-core operation are device-verified: 8/8 CPUs online across many 330 s rounds with no CPU-related panic; USB device mode, host pairing and syslog also work in that state.

### Current limits {#cpu-limits}

- No dedicated CPU stress/scheduler benchmark or thermal throttling test has been run on the 27 line; the verification is boot/online plus long idle/USB rounds, not a performance qualification.

### Next action {#cpu-next_action}

- If needed, run a CPU stress/scheduler experiment; the earlier isolation experiment \(smp=1, spi-ipi=0\) is no longer relevant because the current driver uses smp and SPI-IPI.

### Evidence {#cpu-evidence}

- `host`: [args contain sheng-smp=0 armcpu-spi-ipi=0; recorded u159 \[artefact: fw/vendor\_boot\_27-u159.img\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-11-08.md)
  Command: <code>extract boot-config TOML from the payload</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `device`: [cycles/gpu-gm118-persist3/logs/muyu-21c59b54: 26.22 s cpu\_start\(\) cpu 0..7 and arm\_cpu\_init\(\): cpu 1..7 online; 330 s, 166 slots, no panic; USB pairing and syslog worked in the same round](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>grep -E 'cpu_start|arm_cpu_init' cycles/gpu-gm118-persist3/logs/muyu-21c59b54/msgbuf.txt</code>. Revision: `cf966b7fc2ff37be226083060a905213d66bd644`.

## Memory and DMA {#memory}

`planned`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- board.toml \[kernel.prelink\] carries owned\_memory\_size = 0x130000000 \(4.75 GiB\) and dram\_size = 0x80000000, the SMEM RAM table value read from the device.
- Boot arg kt\_fixed\_zones=120 in the active config; no bank map, no jetsam or zone-growth observation has been recorded for either line.

### Configuration {#memory-configuration}

- The kernel is given one owned-memory window; the rest of the physical map is governed by the device tree the payload generator compiles from dts/muyu.dts.

### Procedure {#memory-procedure}

- Build the payload, boot, and read the owned-memory figure the kernel prints next to the page-table setup; compare it with 0x130000000.

### Development findings {#memory-findings}

- Nothing is measured. The 17 line boots with this window, which says the inherited braveark SM8635 layout is not obviously wrong, not that it is qualified.
- The 3 GiB and 2 GiB windows were tried on the 17 line and neither fixed the boot-task timeout \(board.toml comment next to owned\_memory\_size\); the window was returned to 4.75 GiB without a memory-side explanation.

### Completion criteria {#memory-completion}

- The owned-memory window the kernel reports equals the board's value on the 27 line, and one boot records the page-table size it implies.

### Current limits {#memory-limits}

- No owned-memory figure, no bank map check and no jetsam observation on the 27 line: this area is planned, not implemented.

### Next action {#memory-next_action}

- Take the owned-memory line off the first trustworthy screen capture once the screen channel is re-planted \(docs/SCREEN-ONLY.md §4\), then record it here with the commit it was read at.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `RamBlock`, `VirtioMmioBlock`, `VerifiedRoot`, `AppleKeyStoreState`, `SoftwareAES`.

### Hardware and dependencies {#storage-inputs}

- SHNGROOT container on userdata: windows OS + SystemOS \(sparse images fw/userdata-root-preboot\*.sparse, 8.74-15.2 GiB variants, five flashes 2026-11-03..11-06 per ledger\).
- Persistent Data: packed\_data\_ramdisk/persistent\_data/sheng-data-persist=2; data-seed.img \(DBRDISK1, 1.04 MiB\) is only the first-boot seed.
- 24A446 trust cache bundle fw/trust-24A446/24A446-original-trust.bundle.

### Configuration {#storage-configuration}

- native-ufs-allow-unverified=1 native-ufs-diagnostics=1 native-ufs-smmu-takeover=1 muyu-source-storage=1 native-ufs-root=1 \(all rounds u150-u159\). Note: native-source-storage=1 sat in this list by mistake and was dropped 2026-11-08 — that is uke's name, this repo's SourceStorage.cpp gates on muyu-source-storage. See docs/IPADOS27-MIGRATION.md §6.47.

### Procedure {#storage-procedure}

- Flash userdata-root sparse + vendor\_boot; boot; read panel log; for persistence, reboot with sheng-data-persist=2 and compare page counts.

### Development findings {#storage-findings}

- Panel 2026-11-08 14:36 \(u155\): NativeUfs OS volume ready; apfs mounts Rave24A446...SystemCryptex requested by init \(pid 1\), vol-uuid F7914C52..., 4096x1465320 unencrypted; stable checkpoint indices desc 6 data 14 — the cryptex mount path works on hardware.
- Owner-cache enumeration reaches the dyld\_shared\_cache\_arm64e file list under /System/Library/Caches and /System/Cryptexes/OS \(probe/composed 0/0 — files listed, contents not yet composed\).
- Data persistence proven across boots on the 27 line \(HANDOFF-2026-11-07 §17-§25\): u102 d=7 \(Data doomed read-only with default layout\), u103 reset=1 makes Data writable \(Fresh, 91 pages, 0 errors\), u110 store Resumed 91-&gt;147 pages; limits: Data cannot be both the cryptex staging layer and /private/var \(IPADOS27-MIGRATION.md\).
- The 21H461 line used the same SHNGROOT container on device \(fw/userdata-root-preboot.sparse inspected: magic SHNGROOT, version 1, 2 windows\).

### Completion criteria {#storage-completion}

- OS/SystemOS windows authenticate, APFS mounts the SystemCryptex, Data persists across reboots when reset=1 is used.

### Current limits {#storage-limits}

- Cryptex contents not yet composed into the owner cache \(0/0\); Data-only-read-only tension with cryptex staging unresolved.

### Next action {#storage-next_action}

- Compose the owner cache from the enumerated cryptex files; keep the Data layout decision \(reset policy\) explicit per boot.

### Evidence {#storage-evidence}

- `device`: [panel shows NativeUfs OS volume ready + apfs mount of SystemCryptex + owner-cache enumeration; recorded u155, flashed 2026-11-08T06:35:19Z \[artefact: logs/2026-11-08-14-36-26-878.jpg\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-11-08.md)
  Command: <code>photo transcription in docs/HANDOFF-2026-11-08.md §5</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `device`: [u110: store Resumed across boot, 91-&gt;147 pages, boot reached dirs\_cleaner; recorded u110 2026-11-07 \[§25\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-11-07.md)
  Command: <code>flash fw/vendor_boot_27-u110-family image</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer; the panel is the primary readout channel \(no UART, and the USB console was removed 2026-11-08\).

### Configuration {#display-configuration}

- sheng-vsync=60; framebuffer log pages \(u143-u148 line: 28-row and later 56-row full-screen pages, version+command-engine state pinned into the last line\).

### Procedure {#display-procedure}

- Boot a u15x image; photograph the panel; images carry the round tag in their banner line \(MUYU USB\(uNNN\) / MUYU uNNN TABLE\).

### Development findings {#display-findings}

- P47 measured 26.706 ms before submission and 3.017 ms from submission to retirement in 942 qualifying gaps \(85-205 s\). P47 uses submit\_us from GPU retirement to measure the time before submission, submission to retirement and the remaining time to validation for gaps with one retirement.
- P46 counts vsync notifications and compares consecutive accepted swaps with the preceding retirement and global GPU activity.
- P45 measured 2.969 ms cache maintenance and 14.048 ms transfer to retirement over 1114 frames in seconds 85-205. The summary pairs untimestamped trace lines with perf. P45 shares full-frame cache maintenance in 512 KiB bands before color conversion. Seven host ranges cover short, exact, partial, full-panel and maximum lengths.
- P43 shares 32-row bands between the display caller and up to three workers during timed tests. Six host comparisons match the reference scanout\_convert arithmetic, including full-resolution encoded and linear inputs.
- macOS P41 uses aligned pixel pairs and reuses the lookup for groups of four identical RGBA16F pixels. 96 host comparisons match the scalar output, including row guards.
- The framebuffer readout method is established: u143 moved state onto the panel, u148 made the whole screen a 56-row log page so one photo captures full context; u155 photo shows the full boot state including APFS and owner-cache lines.
- The 21H461 line reached the desktop with CPU composition at \~1.4 fps \(STATUS.md\).  On 2026-12-17 the 27 line GPU Metal path reached the lock screen with 0 recoveries \(gm64-67\); after the AKS fix the lock screen is passed and the desktop is reached \(gm77/gm78\).
- Exec-path printf is dropped by the panel: diagnostics must be printed before panic or baked into panic text \(HANDOFF-2026-11-07 §7 note\).
- 2026-12-18 backlight: the KTZ8866 driver was ported from Uke. Hardware is two chips at 0xa80000/0x890000 \(I2C 0x11\), pins 52/53 and 176/177, SPI 353/586. gm153 \(8 GiB Data, 300 s, no USB/buttons, sheng-backlight=1\) logged UKE BL ready st=4 initial=1390/1390, interrupts 385/618 and ENOSPC=0. The service publishes as AppleARMBacklight and sets backlight-control, but CoreBrightness sent 0 brightness requests: vmm-present makes IsVirtualDevice true and selects VMBLControl. This was subsequently fixed by the minimal BacklightMode AppSync injection \(gm155\). The test deliberately omitted USB because the driver and DWC3 both own SE0/WCD; future integration must use uke\_backlight\_with\_wcd\_bus.
- 2026-12-18 AppSync/BacklightMode: a minimal UniXNUAppSync.dylib built only from UniXNU scripts/appsync/BacklightMode.m re-exports Foundation and is injected into the stock 24A446 backboardd \(pin fbba7fd2...\) by renaming its Foundation load command; both are ad-hoc signed and added to owner trust. The dylib is category 0 and backboardd category 5. gm154 with category 0 for both mounted OK but backboardd crash-looped \(\~10 s\) with no logo/UI; gm155 with backboardd category 5 kept backboardd PID 62, reached the lock screen, produced 17 apply requests/21 req records and user-confirmed brightness. XNU patch zzzzzzzz-muyu-appsync-mount.patch mounts appsync/lib and appsync/libexec/backboardd when appsync=1; only BacklightMode is included, not full AppSync installation. gm155 was 163 s before a manual reset, no USB/buttons, menu 997 bytes.
- 2026-12-18 SE0/USB: QcomDwc3 now performs WCD939x initialization through uke\_backlight\_with\_wcd\_bus when the backlight owner is present \(direct SE0 is only the fallback\). gm156 logged wcd\(owner\): CHIP\_ID1=01, owner route written, and wcd: routed via backlight owner; USB enumerated and StartSession/syslog\_relay succeeded while backlight, buttons, and AppSync were active. Backboardd category 5 stayed stable.
- 2026-12-18 display wake: gm156/gm157 power presses produced request\_power\_change powerstate 0 then 1 but no restored UKE BL request. The cause was CoreBrightness selecting frame-synchronous brightness transactions on the virtual display profile. Adding UkeBrightnessTransactions.m \(override useSyncBrightnessTransactionForDisplay: to the ordinary direct transaction path\) to the minimal AppSync dylib fixed it. gm158 logged powerstate 0-&gt;1 then UKE BL apply request goal=8, 51, 810; 30 apply requests total, no panic, ENOSPC=0, and the user confirmed the display lights after the second power press. The gm158 menu was 996 bytes with sheng-disable-jobs retained, no build tag, and no platform-sleep parameter.
- 2026-12-18 desktop apps: /Applications publishes the 52 staged system apps through the owner-staged-apps union before the Data mount; the old fixed-UUID lsd cache drop is replaced by a Data-container search on every boot, and the bindfs vget/file-ID patch lets LaunchServices resolve bundles through the union. gm160 \(owner-staged-apps only; kernel b539483f..., image e97683ce...; 301 s/150 rounds, no panic\) reached the desktop with more apps but no wallpaper. gm159 \(both owner flags without bindfs vget; kernel b539483f..., image 72f1dfce...\) was not manually reset, stopped at 53.47 s before SpringBoard with no panic and returned to fastboot at \~71 s. gm161 adds bindfs vget and boots.
- 2026-12-18 desktop wallpaper: the overlay now mounts the 24A446 1032w Background and Floating layers, and addon c636f26a... carries both; owner-dataprotect emulates class D xattr behavior for the unencrypted Data, and the gm161 boot with owner-staged-apps + owner-dataprotect + bindfs vget \(kernel ad6469a8..., image fec20cad..., 301 s/150 rounds, no panic, data-protection Code72 count zero\) showed the wallpaper as confirmed by the user. sheng-disable-jobs is dropped to fit the 991-byte xnu-console menu; platform-sleep remains absent. The build-backlight-appsync.py script now has --wallpaper/--wallpaper-floating options.

### Completion criteria {#display-completion}

- Boot state is observable end-to-end via panel photographs at 60 Hz vsync, no extra hardware. Manual brightness and display off/on recovery are device-verified with the minimal BacklightMode + UkeBrightnessTransactions adapter \(gm155/gm158\). The desktop publishes the 52 staged system apps and shows the 24A446 wallpaper after the owner-staged/dataprotect/bindfs/wallpaper fix \(gm160/gm161\).

### Current limits {#display-limits}

- CPU composition is the fallback. The 27 line GPU Metal path reaches the desktop; pixel correctness is not qualified; panel drops exec-path prints. Manual brightness and display off/on recovery are verified; full system sleep \(as opposed to display power-off\) is not verified. USB, buttons, and backlight coexist \(gm158\), with QcomDwc3 routing WCD access through the backlight owner. The desktop publishes the 52 staged system apps and shows the 24A446 wallpaper \(gm160/gm161\); DockFolderViewService still crash-loops and the Dock/icon-service path is not fully qualified. Button volume-HID consumption remains deferred to the audio stage.

### Next action {#display-next_action}

- Desktop staged-app and wallpaper fixes are device-verified \(gm160/gm161\). Remaining display work: fix/qualify DockFolderViewService and the Dock/icon-service path; full system sleep/wake. Button HID volume remains deferred to the audio stage.

### Evidence {#display-evidence}

- `device`: [full-screen 56-row readout with round tag u155; recorded u155 \[artefact: logs/2026-11-08-14-36-26-878.jpg\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-11-08.md)
  Command: <code>photograph after flash</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `device`: [gm153: UKE BL ready st=4 initial=1390/1390, interrupts 385/618, ENOSPC=0, 0 brightness requests; BacklightMode/AppSync missing](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/BACKLIGHT-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package72-backlight/cycle-gm153-backlight.img --autoreset 300 --tag gpu-gm153-backlight</code>. Revision: `c7f9aee48113c8a47c7619b7c5ad837b67260b37`.
- `device`: [gm155: AppSync mount 5/0, backboardd stable PID 62, 17 apply requests/21 reqs, brightness manually confirmed at lock screen, ENOSPC=0; manual reset at 163 s](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/BACKLIGHT-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package74-appsync-cat5/cycle-gm155-appsync-cat5.img --autoreset 300 --tag gpu-gm155-appsync-cat5</code>. Revision: `4a1157855f229ba2768a2d7b84193f44d7d19fad`.
- `device`: [gm158: UKE BL brightness restored after powerstate 0-&gt;1 \(goal 8/51/810\), 30 apply requests, backboardd stable, ENOSPC=0, no panic; user confirmed display wake; combined USB/buttons/AppSync](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/BACKLIGHT-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package77-brightness-wake/cycle-gm158-brightness-wake.img --autoreset 300 --tag gpu-gm158-brightness-wake</code>. Revision: `84f16e8e70b2f19524746ff9803d707bd65778a3`.
- `device`: [gm159 \(both owner flags, no bindfs vget; kernel b539483f..., image 72f1dfce...\): not user reset; no SpringBoard, log stopped 53.47 s, fastboot \~71 s, SHLOG 14 rounds/panic none; failed.](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/DESKTOP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package78-staged-apps/cycle-gm159-staged-apps.img --autoreset 300 --tag gpu-gm159-staged-apps</code>. Revision: `64a1cf87d6442ebb43aae8cb2b3a960b35fd08ce`.
- `device`: [gm160 \(owner-staged-apps only; kernel b539483f..., image e97683ce...\): 301 s/150 rounds, no panic; user confirmed desktop and more apps, no wallpaper; PosterBoard system container unavailable in log.](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/DESKTOP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package79-no-dataprotect/cycle-gm160-no-dataprotect.img --autoreset 300 --tag gpu-gm160-no-dataprotect</code>. Revision: `64a1cf87d6442ebb43aae8cb2b3a960b35fd08ce`.
- `device`: [gm161 \(owner-staged-apps + owner-dataprotect + bindfs vget; kernel ad6469a8..., image fec20cad...\): 301 s/150 rounds, no panic; user confirmed wallpaper; PosterBoard/Poster extensions run; data-protection class error count 0.](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/DESKTOP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package80-dataprotect-bindfs/cycle-gm161-dataprotect-bindfs.img --autoreset 300 --tag gpu-gm161-dataprotect-bindfs</code>. Revision: `64a1cf87d6442ebb43aae8cb2b3a960b35fd08ce`.
- `host`: [gm161 live USB syslog: StartSession SessionID 3BFA3A86-A607-4CD5-A3CF-284FDA9C0463, StartService com.apple.syslog\_relay port 49264 TLSv1.2; 20 s -&gt; 349102 bytes filtered, showing SpringBoard/Preferences live.](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/DESKTOP-20261218.md)
  Command: <code>python3 /tmp/muyu-syslog.py 20</code>. Revision: `64a1cf87d6442ebb43aae8cb2b3a960b35fd08ce`.

## Input {#input}

`device-verified`

Components: `ShengNovatekTouch`, `ShengHidInput`, `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Novatek touch controller on GENI SPI 0xa90000 \(NVT-ts-spi\); physical buttons.

### Configuration {#input-configuration}

- 27 line: muyu-touch-drv=1 \(board args\), muyu-buttons=1 \(menu\), sheng-touch-hid=1 sheng-touch-edge=1 \(PE\_builtin\_boot\_args\); no sheng-touch-split. 17-line u15x: muyu-touch-drv=1 muyu-touch-quiet=1 sheng-touch-hid=1 muyu-buttons=1.

### Procedure {#input-procedure}

- Boot with muyu-touch-drv=1; use the touch screen on the 21H461 desktop.

### Development findings {#input-findings}

- macOS P40 restores the accessibility keyboard settings for the locked account in phase 2. Login policy is read-only. Device validation is separate from iPadOS touch results.
- Touch works as native IOServices and buttons work on the 21H461 line \(STATUS.md, verified earlier in October; docs/TOUCH-PORT.md is 94 KB of probe history\).
- The 27 line lock screen touch is device-verified on 2026-12-17 \(gm65-69\): NVT 21k frames, 3.8k contacts published, HID sink=1, user confirms touch works.
- HID warning carried from uke applies: without sheng-touch-split the composite keyboard collection publishes first and backboardd drops digitizer events.
- 2026-12-18 27-line buttons enabled alongside touch: the touch-drv guard was removed and both HID static constructors are initialized on first preModLoad. PON APID 476 reads power/resin; PMXR2230 GPIO6 APID 503 \(PPID 0x18d\) reads volume-up. gm152 events cover all three keys, HID matched at 61.8 s, and 50 submit calls returned 0. The system volume HUD did not respond to either the Telephony/Phone or Keyboard/Consumer profile; HID volume consumption is deferred to the audio stage. Power+volume shutdown combos are PMIC-native.
- 2026-12-19 late: the 27-line Uke HID path is fixed by publishing the Touch Screen collection first in the combined descriptor \(the MuyuButtonsHID arrangement\). The 24A446 arm64e PAC-aware edge hook \(IOHIDFamily-2238.120.5, 220 slots\) installs on AppleUserHIDEventService and adds kIOHIDDigitizerEventFromEdgeTip. gm173/gm174 ran 300 s with no panic; user confirmed ordinary touch and the bottom-edge Home gesture work. The separate sheng-touch-split device blocked the NVT pump and is not used.

### Completion criteria {#input-completion}

- Touch, physical buttons and the bottom-edge Home gesture work on the 27-line desktop; touch and buttons also produce events into IOHIDFamily on the 17-line desktop.

### Current limits {#input-limits}

- System consumption of HID volume events \(volume HUD/audio\) has not been verified and is deferred to the audio stage; power+volume shutdown is native PMIC.

### Next action {#input-next_action}

- Input \(touch, bottom-edge Home gesture, physical buttons\) is device-verified on the 27-line desktop; only system consumption of HID volume events remains deferred to the audio stage.

### Evidence {#input-evidence}

- `device`: [Novatek touch \(muyu-touch-drv=1\) works as native IOService; physical buttons work; recorded 21H461 line](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/STATUS.md)
  Command: <code>on-device use, October sessions</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `device`: [gm152: PON APID 476, GPIO APID 503 \(PPID 0x18d\), all three buttons detected, HID matched, 50 submit rc=0; volume HUD no response](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/BUTTONS27-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package71-buttons2/cycle-gm152-buttons2.img --autoreset 300 --tag gpu-gm152-buttons2</code>. Revision: `4ea15aeef0c73a9987c8743ecaa3134cfe0133ba`.
- `device`: [gm174: MUYU EDGE hook installed=1 class=AppleUserHIDEventService; edge contacts x 28862-33945 y 64815-65367; NVT 18000 frames contacts=3552 hid=3691 sink=1; 300 s no panic; user confirmed touch and Home](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-19.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package91-ukehid-digitizerfirst-edgeon/cycle-gm174-ukehid-digitizerfirst-edgeon.img --autoreset 300 --tag gpu-gm174-ukehid-digitizerfirst-edgeon --no-build</code>. Revision: `064d7a193c3497f9e75e510d84d5a33fe0b4ff67`.

## GPU {#gpu}

`implemented`

Components: `Adreno740`, `AdrenoMetal`, `AdrenoPM4`, `AdrenoFirmware`, `ArmSmmu4K`, `AirNir`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- GMU firmware chip id 0x070b0000 recovered from the CM3 image \(catalog formula gives 0x4303b000, rejected FW\_INIT\_RESULT=0x901\).
- Board OPP/BCM policy generated from the device's own downstream devicetree: 11 GPU levels 1100-&gt;255 MHz, ACV BCM perfmode\_kbps 10687500.
- GPU SMMU identity 24 SMR / 22 CB; GMU stage-1 context bank 2, SID 5; five GMU memory blocks + A735 firmware staged with SHA verified.
- Accepted software: NativeAdreno 22abfe4 driver, AdrenoMetal 854f99a, Sm7675Platform GPU kit \(content identical to the SM8635 kit\), GpuPowerProbe with the b56 fixes; wc=0 is the default.
- 2026-12-19 current pins: Adreno740 06c4c3a6, GopFramebuffer 2848d672, AdrenoMetal 68c292a5, NativeMetal source 6204e70; the working stack uses sheng-gpu-metal=2 \(NativeMetal\) and sheng-gpu-owned-coherent=1.
- 2026-12-19 gm178: the AdrenoMetal/V1 frontend \(sheng-gpu-metal=1\) is retired. publishMetal\(\) always publishes NativeMetal V2 \(sheng-gpu-metal=0 is the only switch, default on\) and the menu no longer carries sheng-gpu-metal=2 \(menu xnu 960 / xnu-console 977 bytes\).
- 2026-12-19 gm179: V1 addon artifacts stripped with scripts/strip-gpu-addon-v1.py: addon 38 -&gt; 31 entries \(25,068,160 -&gt; 12,898,584 bytes, sha256 5d75ce82...; V1 NativeAdrenoMetal.bundle/libvulkan/primelist/publish removed\), owner trust 6 -&gt; 5 modules \(sha256 54993b43...\). V2 does not link or reference libvulkan\_freedreno.dylib \(otool/strings\). AdrenoMetal 68c292a5 stays in board.toml/feeds.toml only as a build input: Adreno740 NativeAdrenoAccelerator.cpp includes ../AdrenoMetal/OriginalAcceleratorABI.h \(archive-15\).

### Configuration {#gpu-configuration}

- 2026-12-19 gm178 working stack: sheng-gpu-power=9 gpu-pool=1 sheng-gpu-owned-coherent=1 sheng-gpu-preempt=2 sheng-gpu-dcvs=1 sheng-fb-gpu=1 sheng-fb-bgra=1 sheng-gpu-addon=1 smp=1 armcpu-spi-ipi=1 usb=1 uke-aks-wrap=1 sheng-backlight=1 appsync=1 muyu-buttons=1 \(menu; sheng-gpu-metal is omitted: the kernel default publishes NativeMetal V2, sheng-gpu-metal=0 disables it\); sheng-gpu-wc=0 is the default.
- History: gm162-177 carried sheng-gpu-metal=2 \(NativeMetal\); the gm64-67 AdrenoMetal/v1 baseline used sheng-gpu-metal=1 sheng-gpu-wc=0. Mode 1 was removed in gm178.
- 2026-12-20 Uke display/scanout configuration: PE\_builtin\_boot\_args adds panel-sync=2 scanout-boost=1 vsync=120 vsync-fixed=1 dpu-scanout=2 fb-gpu=1 plus sheng-vsync=120 sheng-vsync-fixed=1 sheng-dpu-scanout=2; menu sheng-vsync=120; the active GopFramebuffer 2848 reads the non-sheng names; gop-fence-irq defaults on; sheng-gpu-metal=1 and sheng-cpufreq=4 are not adopted.

### Procedure {#gpu-procedure}

- Current 27-line Uke-config stack: use cycles/gpu-metal-package102-uke-config-clean/cycle-gm188-uke-config-clean.img \(300 s\) or cycle-gm188-uke-config-clean-600.img; Uke display/scanout args are in PE\_builtin\_boot\_args and the V1-stripped 31-entry addon is used. Run muyu-cycle.sh --autoreset 300/600 --no-build.
- Current 27-line stack: use cycles/gpu-metal-package96-native-metal-clean/cycle-gm179-native-metal-clean.img \(menu omits sheng-gpu-metal; kernel default NativeMetal V2; V1-stripped addon 31 entries\) and run muyu-cycle.sh --autoreset 300 --no-build. Previous images: cycles/gpu-metal-package95-native-metal-only/cycle-gm178-native-metal-only.img and cycles/gpu-metal-package94-outside-pool-clean/cycle-gm177-outside-pool-clean.img. Historical wc=0 validation: gm64-67.

### Development findings {#gpu-findings}

- GMU cold start + full HFI startup device-verified 2026-10-30: cold=0 ph=7 proto=0 fw=0x00000100 hfi=0x00000001.
- Black-screen cause: backboardd's Metal submissions hung.  A guilty-job diagnostic showed all recovery owners were PID 61 backboardd; disabling hangcheck left 0 recovery but 0 frames, proving a real per-command hang.  Latest uke Adreno740 712b83d + AdrenoMetal 68c292a, ACD/IFPC, ACV BCM and preempt=1 did not fix it.
- Fix: with sheng-gpu-wc=0 \(write-combine disabled\) four consecutive 330 s runs \(gm64-67\) had PF 4386/1516/1256/1326 and ZERO NativeAdreno recoveries; standard wc-enabled runs had 121-146 recoveries.  Lock screen was observed and touch worked.
- gm67 is the default-build validation: no wc argument is present in the menu and NVT reports frames=21000 contacts=3792 published=3792 errors=0.
- The lock screen passcode page was caused by the AKS service being absent: the 27-line build did not link KeyStoreProbe/AppleKeyStoreState.  After adding them to the archive, calling native\_keystore\_probe\(\) from LegacyDisplayProbe27's late probe and passing offline-key-events=1 with sheng-aks-sls=3, the user reached the desktop \(gm77/gm78\).  gm77 still had sls=0; gm78 with sls=3 reached the desktop.  Seed SetupDone=false and purplebuddy deletions alone still asked Enter Passcode.
- Strict per-porting/gpu checklist NOT met \(gm70-75\): sheng-gpu-selftest=1 fails. The fixed selftest IOVA 0x10000000 is the preemption record \(U ok5/7 e00002d5@3\); at 0x40000000 it stops at the second BoMap \(U run m3 n5\); at 0x30010000 it panics after ZAP, caller 0xfffffff007b63037 = IOTrackingAdd \(IOKitDebug.cpp:646\). wc=1 and preempt=0 behave the same. No independent known-image pixel check or mapping/fence failure coverage.
- This SoC is NOT SM8550/SM8650 register compatible; DT GDSC node names are leftovers \(GPU-CLIFFS-MMIO.md\).
- 2026-12-19: GPU private pool/outside memory enabled. The schema-2 packaging path was missing /chosen/darwinboot-memory-outside; board.toml lacked owned\_memory\_outside\_ranges and prepare-muyu-s0-observe.py did not insert the table. With 64 slots plus GMU-pool/llcc\_lpi kept ranges, gm177 logs GPU private pool 0x83c00000+0x8000000, memory outside the span 244640 pages adopted/42752 refused, sheng gpu reserved pool status 0; 300 s, no panic, zero NativeAdreno recovery, GPU published at 39.98 s.
- 2026-12-19 gm178: retired the AdrenoMetal/V1 Metal frontend. publishMetal\(\) always sets MetalPluginName=NativeAdrenoMetalV2 / MetalPluginClassName=NativeAdrenoMetalV2Device; sheng-gpu-metal is an on/off switch \(default on\). Menu no longer carries sheng-gpu-metal=2 \(xnu 960, xnu-console 977 bytes\). 300 s device log: no panic, 0 NativeAdreno recovery, UKE GPU ADDON 38 same, Vulkan coherent on, NVT frames=18000 contacts=6780 errors=0, edge hook installed; timeline equals gm177.
- 2026-12-19 gm179: V1 addon artifacts stripped \(addon 31 entries, trust 5 modules\). 300 s device log: UKE GPU ADDON files=31 same=31 failed=0, outside memory 247712 adopted/42752 refused \(+3072 pages vs gm178\), 0 NativeAdreno recovery, no panic, NVT frames=18000 contacts=3675 errors=0, edge hook installed. AdrenoMetal 68c292a5 remains only as the build-input pin for Adreno740's OriginalAcceleratorABI.h include.
- 2026-12-20: Uke display/scanout configuration applied and DPU direct scanout is active. Missing Uke options were panel-sync=2/scanout-boost=1 \(Adreno740 exact scanout fence path\) and vsync=120/vsync-fixed=1/dpu-scanout=2/fb-gpu=1 \(active GopFramebuffer 2848 names\); the earlier gm182 experiment had dpu-scanout=2 gop-fence-irq=0 without them. gm187 diagnostic: direct flips=2093, bgra=2093, copy=0, mapfail=0, fallback=0, average latch about 5.4 ms, latchmax 9639 us, w250=0, w8=523, 300 s zero recovery, no panic. gm188 clean \(31-entry addon\): dpu window state=80000002, no CPU copies, no panic, one NativeAdreno recovery at 228 s \(dead=2 preemption switch timeout, status=0, replay=79, guilty=0\).
- 2026-12-20: User reports the previous Uke-config 300 s round visually normal \(colours/animation\). A 600 s repeat at 09:58 hit the known intermittent early-boot hang at 27.255 s after \[usb\] probe thread start \(1 slot, uptime 0, no panic\); no 600 s visual result. The clean 300 s log's one preemption recovery at 228 s remains to be assessed.
- 2026-12-20: gm190 sheng-gpu-preempt=1 isolation failed to boot to a UI. User observed USB online then offline, screen stayed at the Apple logo then went black and rebooted. Logs: SpringBoard restarted repeatedly \(11 SpringBoard lines vs 2 in stable; Corpse failure\), devicerecoverytool at 186.1 s, Kext loading disabled, launchd shutdown, no NativeAdreno recovery/panic, 0 CPU copies. preempt=1 is unusable; sheng-gpu-preempt=2 is the stable Uke configuration \(gm188/gm189 reached desktop, user visual normal\). preempt=0 was not tested and is not recommended.

### Completion criteria {#gpu-completion}

- User-visible on 27: Adreno735 Metal renders the desktop; Novatek touch works. Uke display/scanout configuration applied: gm187 diagnostic logs direct flips=2093, bgra=2093, copy=0, mapfail=0, fallback=0, average latch about 5.4 ms, 300 s with zero NativeAdreno recoveries; the clean gm188 image \(31-entry V1-stripped addon\) has 0 CPU copies and no panic, but one preemption recovery at 228 s. Strict porting/gpu acceptance \(selftest, known-image and mapping/fence failure checks\) is still not met. User reports the previous Uke-config 300 s round visually normal; the 600 s attempt hit the existing early-boot hang at 27.255 s with no UI and no panic. A repeat clean 300 s run \(gm189\) again had one reason=2 preemption recovery at 181.6 s \(dead=2, status=0, replay=47\), so the switch timeout is reproducible. A preempt=1 isolation image failed visibly: SpringBoard restarted repeatedly, devicerecoverytool ran at 186.1 s, and the screen stayed at the Apple logo then went black/rebooted; the user observed USB online then offline. No NativeAdreno recovery and no panic; sheng-gpu-preempt=1 is unusable and the stable Uke configuration keeps sheng-gpu-preempt=2.

### Current limits {#gpu-limits}

- Strict GPU checklist incomplete: sheng-gpu-selftest=1 fails/panics \(gm70-75\), no known-image pixel check, no mapping/fence failure coverage, no frame-rate qualification. gm188 clean 300 s had one NativeAdreno recovery at 228 s \(dead=2 preemption switch timeout, status=0, replay=79, no panic\); gm187 diagnostic run had 0; the gm189 repeat at 181.6 s confirms the clean-run recovery is reproducible. The Uke config is delivered through PE\_builtin\_boot\_args; Uke's /chosen/unixnu-driver-args ADT fallback is still unported. sheng-gpu-metal=1 \(V1\) is retired; sheng-cpufreq=4 is not enabled \(Muyu CpuFreqProbe/thermal policy\). GPU private pool/outside memory is enabled \(gm177\): 244640 outside pages adopted, 42752 refused, 128 MiB reserved; the pool is unused under sheng-gpu-owned-coherent=1. Remaining AGXDeviceUserClient sandbox lines are the driver's diagnostic mac\_iokit\_check\_open logs, not blocked opens. User visual confirmation is from the previous Uke-config 300 s round; the 600 s attempt hit the existing early-boot hang at 27.255 s before UI. The gm189 repeat confirms one reason=2 preemption recovery per clean 300 s \(gm188 at 228 s, gm189 at 181 s\). The gm190 sheng-gpu-preempt=1 isolation image failed: SpringBoard crash loop, devicerecoverytool at 186.1 s, screen Apple logo then black/reboot \(user observed USB online then offline\); no NativeAdreno recovery/panic. sheng-gpu-preempt=1 is unusable; preempt=0 was not tested and is not recommended after this failure.

### Next action {#gpu-next_action}

- Keep sheng-gpu-preempt=2 \(stable Uke configuration\); do not use preempt=1 or preempt=0. The gm190 preempt=1 image failed with a SpringBoard crash loop, devicerecoverytool at 186.1 s, screen Apple logo then black/reboot \(user observed USB online then offline\), no panic/GPU recovery. Decide whether the reproducible reason=2 preemption recovery in clean 300 s preempt=2 runs is acceptable as self-healing or needs a driver-level investigation without changing preemption mode. Then investigate the intermittent \~27 s early-boot hang, fix selftest IOVA/BoMap, add known-image/fence-failure and frame-rate qualification, and investigate the 42752 refused outside pages. Port unixnu-driver-args ADT fallback only if needed; treat sheng-cpufreq=4 as a separate thermal-validated change.

### Evidence {#gpu-evidence}

- `device`: [gm64-67: four consecutive 330 s wc=0 runs, PF 4386/1516/1256/1326, zero NativeAdreno recoveries; lock screen displayed; gm65/66/67 NVT touch confirmed](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/GPU-SCANOUT-20261216.md)
  Command: <code>muyu-cycle.sh --autoreset 330 on gm64-67 images</code>. Revision: `0cddcb289bcc19542fe2d1a375e67b982926e6c5`.
- `device`: [gm55 guilty-job log: 141/141 recoveries owner=61 backboardd; gm53 hangcheck disabled: 0 recovery, 0 PF — real command-stream hang](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/GPU-SCANOUT-20261216.md)
  Command: <code>guilty job diagnostic in NativeAdrenoSubmit::recover</code>. Revision: `0cddcb289bcc19542fe2d1a375e67b982926e6c5`.
- `host`: [gm67 menu omits sheng-gpu-wc; GpuPowerProbe default is wc=0; NativeAdrenoUserClient::systemWriteCombined returns native\_adreno\_wc\_enabled &amp;&amp; \!ownedCoherent\(\)](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/GPU-SCANOUT-20261216.md)
  Command: <code>grep extra_boot_args cycle-gm67...json; source review</code>. Revision: `0cddcb289bcc19542fe2d1a375e67b982926e6c5`.
- `device`: [gm70-75: sheng-gpu-selftest=1 fails; IOVA 0x10000000 Busy \(preempt record\), 0x40000000 stops at second BoMap, 0x30010000 panics after ZAP \(caller 0xfffffff007b63037 = IOTrackingAdd IOKitDebug.cpp:646\); wc=1 and preempt=0 same](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/GPU-SCANOUT-20261216.md)
  Command: <code>muyu-cycle.sh --autoreset 330 on gm70-75 images</code>. Revision: `0cddcb289bcc19542fe2d1a375e67b982926e6c5`.
- `device`: [gm77/gm78: KeyStoreProbe+AppleKeyStoreState linked, native\_keystore\_probe called; offline-key-events=1 + sheng-aks-sls=3 -&gt; desktop reached; gm78 PF991/0, 0 recovery, NVT contacts 5700](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/GPU-SCANOUT-20261216.md)
  Command: <code>muyu-cycle.sh --autoreset 330 on gm78 image</code>. Revision: `8805c26d410f28d0fd37237e3d39f43badb44ba9`.
- `device`: [gm79-81: standardized s0\_menu \(AKS sls=3 + offline-key-events=1; drops -v/-bravearktextconsole\) reaches desktop with no screen log; gm80 PF531/0 0 rec, gm81 PF126/0 0 rec \(uptime 162s\)](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/GPU-SCANOUT-20261216.md)
  Command: <code>muyu-cycle.sh --autoreset 330 on gm80/gm81 images</code>. Revision: `bbf18cdd3fc613dabce6e984e5ce1df6d5058bcb`.
- `device`: [cold=0 ph=7 proto=0 fw=0x00000100 hfi=0x00000001, repeated every run; recorded 2026-10-30 \[§11\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/GPU-PROBE-RUNBOOK.md)
  Command: <code>probe modes 7-11 with the GPU probe images</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `device`: [gm177: GPU private pool 0x83c00000+0x8000000; outside memory 244640 pages adopted/42752 refused; sheng gpu reserved pool 0; GPU publication 39.98 s; 300 s no panic, 0 NativeAdreno recovery](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-19.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package94-outside-pool-clean/cycle-gm177-outside-pool-clean.img --autoreset 300 --tag gpu-gm177-outside-pool-clean --no-build</code>. Revision: `a128a89b0815280f0e09b5fa545a8dfdbe72739f`.
- `device`: [gm178: menu omits sheng-gpu-metal \(xnu 960/xnu-console 977\); 300 s, boot\_id 531829040, no panic, 0 NativeAdreno recovery, pool 0x83c00000+0x8000000, outside 244640/42752, addon 38 same, Vulkan coherent on, NVT frames=18000 contacts=6780 errors=0, edge hook installed](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-19.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package95-native-metal-only/cycle-gm178-native-metal-only.img --autoreset 300 --tag gpu-gm178-native-metal-only --no-build</code>. Revision: `2b16ecc3b79bc55b24f8bef86dd4461e9b6940bc`.
- `device`: [gm179: V1-stripped addon \(31 entries, trust 5 modules\); UKE GPU ADDON files=31 same=31 failed=0; outside memory 247712 adopted/42752 refused \(+3072 pages\); 300 s, boot\_id 525249077, no panic, 0 NativeAdreno recovery, Vulkan coherent on, NVT frames=18000 contacts=3675 errors=0, edge hook installed](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-19.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package96-native-metal-clean/cycle-gm179-native-metal-clean.img --autoreset 300 --tag gpu-gm179-native-metal-clean --no-build</code>. Revision: `94cdfb065e15b2b7ab2cd54441f497e5e59949e9`.
- `device`: [gm187 Uke-config diagnostic: dpu window state=80000002; direct flips=2093 bgra=2093 copy=0 mapfail=0 fallback=0; average latch \~5.4 ms, latchmax=9639 us, w250=0, w8=523; 300 s no panic, 0 NativeAdreno recovery](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-19.md)
  Command: <code>muyu-cycle.sh --image cycles/gpu-metal-package101-uke-config/cycle-gm187-uke-config.img --autoreset 300 --tag gpu-gm187-uke-config --no-build</code>. Revision: `02fae495000ad61834d7ee58129a6c28c3044e3f`.
- `device`: [gm188 clean Uke-config: UKE GPU ADDON files=31; dpu window state=80000002; no CPU copies; no panic; one NativeAdreno recovery at 228 s \(dead=2 preemption switch timeout, status=0, replay=79, guilty=0\)](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-19.md)
  Command: <code>muyu-cycle.sh --image cycles/gpu-metal-package102-uke-config-clean/cycle-gm188-uke-config-clean.img --autoreset 300 --tag gpu-gm188-uke-config-clean --no-build</code>. Revision: `02fae495000ad61834d7ee58129a6c28c3044e3f`.
- `device`: [gm188 600s attempt: early-boot hang at 27.255 s after usb probe thread start, 1 slot, uptime 0, no panic, no UI; user reports previous Uke-config 300 s round visually normal](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-19.md)
  Command: <code>muyu-cycle.sh --image cycles/gpu-metal-package102-uke-config-clean/cycle-gm188-uke-config-clean-600.img --autoreset 600 --tag gpu-gm188-uke-config-clean-600 --no-build</code>. Revision: `02fae495000ad61834d7ee58129a6c28c3044e3f`.
- `device`: [gm189 repeat clean Uke-config 300 s: one NativeAdreno recovery at 181.57 s \(reason=2 dead=2 status=0 replay=47 guilty=0 fsr=0\); no panic; 0 CPU copies](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-19.md)
  Command: <code>muyu-cycle.sh --image cycles/gpu-metal-package102-uke-config-clean/cycle-gm188-uke-config-clean.img --autoreset 300 --tag gpu-gm189-uke-config-clean-r2 --no-build</code>. Revision: `02fae495000ad61834d7ee58129a6c28c3044e3f`.
- `device`: [gm190 sheng-gpu-preempt=1 isolation failed: user observed USB online then offline, Apple logo then black/reboot; logs show SpringBoard crash loop, devicerecoverytool at 186.1 s, Kext loading disabled; no panic/GPU recovery; 0 CPU copies](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-19.md)
  Command: <code>muyu-cycle.sh --image cycles/gpu-metal-package103-preempt1/cycle-gm190-preempt1.img --autoreset 300 --tag gpu-gm190-preempt1 --no-build</code>. Revision: `02fae495000ad61834d7ee58129a6c28c3044e3f`.

## usb {#usb}

`implemented`

Components: `QcomDwc3`, `ArmSmmu4K`, `QcomRpmh`, `GeniI2c`.

### Hardware and dependencies {#usb-inputs}

- Live muyu DT \(recovery root adb, 2026-12-18, /proc/device-tree, 1750 phandles\): USB rails are ldob2 \(hsphy vdd 880 mV\), ldob4 \(hsphy vdda12 / ssphy core 1200 mV\), ldob3 \(ssphy vdd 880 mV\), ldob7 \(repeater vdd18 1800 mV\), ldob17 \(repeater vdd3 2700-3300 mV\); the upstream SM8550 names ldoe1/ldoe3 are pmr735a\_l1/l3 on muyu and are not USB rails.
- Live DT clock tree: tcsrcc is clock-controller@1f40000, USB2 clkref gate at 0x1ff1118 and QMP ref gate at 0x1ff1108 \(upstream SM8550 code wrote 0x1fd5118/0x1fd5108\); TLMM is pinctrl@f000000 \(0xf000000-0x1000000, qcom,cliffs-pinctrl\), not 0xf100000.
- Live DT USB-C side: i2c@a80000 \(qupv3\_0\_geni\_se@ac0000\) carries wcd939x\_i2c@e \(WCD939x USBSS switch\), not a PS5169 retimer; usb3phy\_portselect = gpio122 \(usb0\_phy\_ps\), wcd\_usbss\_reset = gpio119; QMP init seq is 167 pairs, 166 identical to uke's kUkeQmpUsb3Init, while the upstream SM8550 kQmpUsb3Init table has 165.
- apps-smmu@15000000 \(0x15000000\): firmware leaves stream SID 0x40 mapped at slot 3 \(SMR 0x80000040, S2CR 0x3\); NativeUfs takes its own firmware slot the same way.
- DWC3 child reg 0xa600000/0xd93c, interrupt GIC 133, iommus stream 0x40, dr\_mode otg; hsphy 0x88e3000/0x154 \(eud 0x88e2000, 0xc278000\), ssphy QMP 0x88e8000/0x3000; pm7550ba@7/eusb2-repeater@fd00 \(SPMI SID 7 PID 0xfd\).
- TLMM pin registers sit at 0x0f100000 + 0x1000\*gpio \(DT window pinctrl@f000000 plus REG\_BASE 0x100000\): WCD reset gpio119 ctl 0xf177000, usb0\_phy\_ps gpio122 ctl 0xf17a000, SE0 gpio52/53 ctl 0xf134000/0xf135000; io = ctl+4 \(bit0 in, bit1 out\), ctl mux\[4:2\] pull\[1:0\] drive\[8:6\] OE bit9.
- QMP combo PHY: 167-pair DT init seq includes the PCS/PCS\_USB tables \(0x1cc4..0x1dec, 0x1f00..0x1f44\); COM TYPEC \(0x10\) = 2 normal / 3 reverse \(mainline SW\_PORTSELECT\_MUX\|SW\_PORTSELECT\_VAL\), COM MODE \(0x00\) = 1 USB3 only; PMIC GLINK UCSI exists in the live DT \(qcom,pmic\_glink/qcom,ucsi\) but this kernel has no owner for it, so the CC-driven gpio122 strap is undriven \(pull-down 0\).

### Configuration {#usb-configuration}

- board.toml \[kernel.prelink\] roots add the 12 USB kext roots plus \!AppleOnboardSerial and \!AppleSMC \(same as uke\); the prelink needs them to retain the AppleUSBXDCI/AppleUSBXHCI bindings \(without them it refuses the USB trampolines\).
- Boot arg usb=1 starts uke\_usb\_probe\(\) from native\_legacy\_display\_late\_probe\(\). The default menu does not pass it yet; diagnostic images also pass log-sys=1.
- Cliffs rails set ldob2 880 / ldob4 1200 / ldob7 1800 / ldob17 3075 / ldob3 880, Cliffs tcsr gate 0x1ff1118, SID 0x40 slot takeover; the Cliffs USB 3 path \(WCD939x route on SE0, QMP combo init with the 167-pair DT table, PIPE clock select, lane re-program\) is enabled; usb-ss-lane=0\|1 forces the QMP lane and usb-ss-probe=1 flips the lane once and re-enters the role \(diagnostic\).

### Procedure {#usb-procedure}

- Build: ./unixnu defconfig muyu-gpu\_defconfig -D ../UniXNU-muyu-gpu, then ./unixnu build -D ../UniXNU-muyu-gpu --local-module driver:GopFramebuffer=... --local-module kit:Sm8550Platform=... --local-module kit:Sm7675Platform=... --local-module driver:Adreno740=... --local-module driver:AdrenoMetal=... kernel; verify with verify-muyu-logo-kernel.py + gen-muyu-owner-identity.py; package with prepare-muyu-s0-observe.py \(--touch-request-trace --adt-gmu-memory --text-fixups --gpu-addon gpuaddon-prime-20261216.bin --owner-trust-cache owner-trust.bundle\); compose UEFI; postprocess-log-boot.py with the gm81 arg set plus --boot-arg usb=1 --boot-arg log-sys=1; run muyu-cycle.sh --image ... --autoreset 330.

### Development findings {#usb-findings}

- Old CDC ACM console was abandoned after 29 rounds \(u128-u159\): DEPCFG queued-never-started, PHY suspended; do not reuse it.  Restart with the official QcomDwc3 path \(https://unixnu.com/zh/porting/usb\).
- QcomDwc3 as shipped targets an SM8550 board; running it verbatim reset the tablet at each SM8550-specific access: ldoe3 vote \(1200 mV into pmr735a\_l3, max 868 mV\), the 0x1fd5xxx tcsr writes / rcg\(0x39044,0\), and the TLMM 0xf100000 reads \(0xf10b004\) in superSpeedInit and followOrientation.
- gm82-85 \(verbatim module\): reset \~32 s after boot with usb=1 \(3/3\), 54 s control without; gm86 \(USB prelink roots kept, USB archive objects removed\) ran the full 330 s healthy, so the roots are not the cause.
- gm89-90: with the Cliffs rails the RPMh TCS votes complete \(status=00000001 control=0, cmd status=00010101 polls=1\); gm91: tcsr gate 0x1ff1118 0-&gt;1, stage 5 reached, SMMU refused SID 0x40 as already mapped \(slot 3\).
- gm92: SID 0x40 takeover of slot 3, repeater mapped/enabled/tuned/forced/status ok, stage 7; gm93: eUSB2 PHY init done, then reset reading TLMM 0xf10b004 \(SM8550 base\).
- gm94: with superSpeedInit guarded off the core reaches stage 9 \(GSNPSID 0x33313130 accepted\), publish \(stage 10\), controller start \(stage 11: IOUSBDeviceController::prepareDefaults/initSpeedOverride\), then reset in followOrientation\(\) \(same 0xf10b004 read\).
- gm95 \(fixed, kernel cc261924..., image 9c93ec05...\): stage=12 id=33313130 smmu=00450003 reset=0 start=1 device=0 host=0; Apple configd provides the Apple Mobile Device / AppleUSBMux configuration, startUSBStack, handleUSBConnectionDone Speed 'Unknown' -&gt; 'High Speed \(480 Mbps\)', host sets address 7 and configuration 1, AppleUSBDeviceMux activated; 330 s, no panic.
- gm96 \(kernel d23053e3...\): WCD939x CHIP\_ID1=01, route written, QMP ready=1 phase=pcs \(gdsc f8222800/04070000, pcs 86868686, pipe 00000001 mux 0\), still High Speed.
- gm97 \(kernel a7635663...\): PIPE clock select \(QSCRATCH+8 mask 0x109 = 0\) and lane 0 re-program \(COM TYPEC 0x02020202\) before the Apple stack starts; still High Speed.
- gm98 \(kernel bc75af32..., usb-ss-probe=1\): lane 0 then lane 1 \(COM TYPEC 0x03030303, status 0x02\) and role cycle; DWC3 GDBGLTSSM 0x9cc20026 LTSSM=3 \(Rx.Detect.Active\) on every sample and DSTS High Speed in both lanes; host GenesysLogic USB3.1 hub port 4 kPortStatConnectCount=0 -&gt; no SuperSpeed terminations seen on either side.
- gm99 \(C-C cable direct to Mac drd2\): gpio122=1, QMP TYPEC status 0x03, lane 1 then lane 0; High Speed. gm100 \(kernel a7b6dba1...\): DCFG.DEVSPD=4 in XDCI\_CONTROLLER\_RESET \(dcfg 0x00200804, LPMCap cleared\), note\(\) sleeps removed; still High Speed. Host ioreg SOP-prime of Port-USB-C@3: cable VDO 0x00082a40 -&gt; bits 2:0 = 0, USB 2.0-only 5 A passive C-C charging cable.
- gm107-110 \(package49 image 7d9da75d..., 330 s each, 166 slots, no panic\): macOS usbmuxd needs the 16-byte header on requests too \(length incl. header, version=1, type=8, tag; bare 4-byte length -&gt; Result 6\); ListDevices shows DeviceID 14/15/16/17, ProductID 4779, ConnectionSpeed 480000000, SerialNumber ffff...ffff \(32 f's\). lockdownd on port 62078: QueryType com.apple.mobile.lockdown; ProductVersion 27.0.1, BuildVersion 24A446, DeviceClass iPad, ProductType iPad17,3, DeviceName iPad, UniqueDeviceID ffff...; SerialNumber GetProhibited pre-session; ReadPairRecord Result 2 \(no record\). Pair with a host record returns Error PasswordProtected: gm110 answered 37 s after the request \(Trust dialog tapped\), later attempts in \~2 s; holding the socket open gives no further reply. Tablet has no passcode; both menu entries carry sheng-aks=1 sheng-aks-sls=3 offline-key-events=1. SelectExtendedFunction\(function 3\) still stalls at 105.6 s; keybagd pid 50 reclaimed by memorystatus at 349 s; backboardd/imagent denied mach-lookup com.apple.mobile.keybagd.UserManager.xpc.
- gm111 \(package50 kernel 1d21644f..., image 3ef7f366...\): \[aks\] trace in KeyStoreProbe.cpp: published sls=3 at 29.5 s; selectors 0,7,14,17,35 rc=0; selector 10 \(wrap\_key\) rc=e00002bc \(device id 0 without uke-aks-wrap=1\); selectors 107,31,57,135,142 rc=e00002c7 unsupported. Pair 09:56:51 -&gt; 09:57:24 PasswordProtected.
- gm112 \(same package + uke-aks-wrap=1, image 34fb31b7...\): selector 10 wrap\_key and 11 unwrap\_key succeed rc=0; 17/35 rc=0 sls=3; Pair 10:07:22 -&gt; 10:07:36 still PasswordProtected \(wrap failure not the cause\).
- gm113 \(package51 kernel 4f073c4d..., image 70c0a736..., watch-list trace\): counts 17x4842, 35x1672, 7x193, opens \~200, 10x20, 11x11, 31x18, 142x41 unsupported, 107/57/135/2 unsupported. ReadPairRecord returns 9365-byte host record HostID 102A2110-7649-4948-A49F-75BF4432BBD5; StartSession OK \(EnableSessionSSL, TLSv1.2\), GetValue DeviceName -&gt; iPad, StartService com.apple.syslog\_relay Port 49232 EnableServiceSSL, relay TLSv1.2 streamed a real syslog line \(audiomxd XPC server error\).
- gm114 \(same image\): after reboot stored record gives StartSession InvalidHostID until macOS pairs again on Trust tap \(10:24:45\); then StartSession SessionID 1397110B-..., StartService Port 49247, relay TLS streamed \~203 MB in \~140 s. Pair with fresh host identity \(C18AECF5...\) answered InvalidPairRecord. lockdownd syslog lines captured were only XPC activity bookkeeping.
- gm115-118 \(package52-persist\): scripts/prepare-muyu-s0-observe.py --persistent-data rewrites sheng-data-persist=0 to 2 and drops /chosen/ephemeral-storage. gm115 \(d4a7ba35...\) with sheng-data-persist=2: NativeRamBlock logged 'persistent store holds no Data of this seed \(header 1\); kept, Data runs from the seed: use Install and boot to start it over'; pairing at 10:39:14 + TLS syslog worked; gm116 reboot still InvalidHostID / Trust dialog. gm117 \(3ed63d221...\) with data-reset=1 \(Install and boot\): Fresh overlay, no Kept line, pairing at 10:52:30 \(SessionID 50EEFB64-...\), 330 s no panic. gm118 \(no data-reset\): StartSession succeeded at 10:57:35 with no Trust dialog and no InvalidHostID \(SessionID 6F289CA7-1874-46E0-AD70-C60696617421\), syslog\_relay Port 49208, 330 s no panic - pair records survive reboot. Syslog clue: profiled\(MobileKeyBag\) calls AKS selector 31 -&gt; e00002c7, logs Unexpected AppleKeyStore error -536870201, with 17/35 state polling. gm119-123 selector31 probes: gm119/120/121 answered selector31 with the 17/35 state DER and all reset at \~130-140 s after boot \(last flush 97.7 s, before 101 s\); gm122 old gm115 control ran 330 s no panic; gm123 log-only/unsupported ran 330 s and recorded MUYU AKS31 inCount=1 in0=0 outCount=0 structOutSize=0 descriptor=1 \(11 calls 100.069-108.062 s\). ABI: MKBGetDeviceConfigurations -&gt; aks\_get\_configuration\(handle=0\) selector31, DER keys gp/bd/mua/cf/uuuid/guuid/ri/rf/rti/ms/mbe/cmpg/cpg etc.; state DER lacks them and hangs the caller. gm124 \(package55, kernel 60d46b66...\) built a full configuration DER \(gp/bd/mua=10/epp/etp/cf/ri/rf/rti/ms/mbe/cmpg/cpg + 16-byte uuuid/guuid\) and still reset \~130-140 s \(last flush 89.7 s\) -&gt; any success response hangs, missing keys are not the cause; submodule reverted to log-only/unsupported. Checked 39 USB device records: 34 sheng iPadOS27 device-verified ones do not implement selector31; they only rely on lock state 3 \(aks-sls=3\) for Trust.
- 2026-12-18 gm149 \(kernel a07284f8..., 8 GiB Data, usb=1 log-sys=1 uke-aks-wrap=1\): the host existing macOS pair record \(ReadPairRecord 9373 bytes\) still worked; StartSession returned SessionID 9F7058C7-A33F-44F4-826A-935AA2F7D864 and syslog\_relay started on port 49267 with TLSv1.2. A fresh custom-host Pair returned PasswordProtected while the tablet was on the lock screen; the known selector31/new-host limitation is unchanged. USB authentication works for the existing Mac.
- 2026-12-18 gm150 probe-clean boot removed log-sys and the console/governor/cpufreq flags; usb=1 uke-aks-wrap=1 remained. StartSession with the existing macOS host record succeeded \(SessionID C29419BA-5360-4FBF-B733-8B6B5B8790FC\) and syslog\_relay port 49246 delivered TLSv1.2. log-sys is therefore not required for the verified USB auth/syslog path.

### Completion criteria {#usb-completion}

- Device: DWC3 bringUp stage 9 and core id; AppleUSBXDCI/XHCI loaded, IOUSBDeviceFamily starts; Mac enumerates the device, Trust is accepted, lockdownd pairing works. On gm149 and the probe-clean gm150 \(8 GiB Data\) the existing macOS host record gave successful StartSession and syslog\_relay TLS streams. Then host-mode/HID/storage checks.

### Current limits {#usb-limits}

- SuperSpeed not established: the USB 3 path completes \(WCD939x route, QMP ready, PCS started, PIPE clock, DCFG.DEVSPD=4, both lanes\) but the link stays High Speed with LTSSM stuck in Rx.Detect.Active; the host e-marker of the C-C cable used reports USB 2.0-only \(cable VDO 0x00082a40 bits 2:0 = 0\), so a USB 3-capable cable has not been tested yet.
- Cable orientation is taken from gpio122 \(usb0\_phy\_ps\), which the PMIC/CC logic drives \(gm99 with the C-C cable read 1, gm101/102 after flipping the plug read 0\); no UCSI/PMIC GLINK owner runs here, so without the CC logic the strap is pulled down and usb-ss-lane can override it.
- Host enumeration, set address and configuration 1 are in the device log; macOS usbmuxd lists the device and lockdownd answers QueryType/GetValue over the mux. Real-time syslog over USB works with the macOS pairing record: ReadPairRecord -&gt; StartSession \(TLS\) -&gt; StartService com.apple.syslog\_relay -&gt; TLS on the relay port. With sheng-data-persist=2 plus one data-reset=1 Install-and-boot, pairing records survive reboot \(gm118 StartSession without Trust\). Pair from a new host identity still fails \(PasswordProtected before macOS pairing, InvalidPairRecord after\); iOS 27 MobileKeyBag calls unsupported AKS selector 31 \(-536870201\) and polls 17/35. Host mode not reached; SelectExtendedFunction\(function 3\) stalled.
- Diagnostic sleeps are gone \(note\(\)/stage\(\) no longer sleep, BootLog LogPeriodMs back to 2000\); gm101 hit the known early-reset lottery at \~114 s, gm102 \(same image, kernel 60eeece2...\) ran 331 s: stage 12 at 33.5 s, High Speed enumeration, address 1, configuration 1, AppleUSBDeviceMux activated; host saw the Apple device appear at 08:44:13.
- usb=1 is not in the default menu; without it the probe returns immediately.

### Next action {#usb-next_action}

- Retest SuperSpeed with a USB 3-capable C-C cable \(e-marker USB highest speed bits 2:0 \!= 0, e.g. 5/10 Gbps or Thunderbolt\) directly on the Mac; if it still stays in Rx.Detect.Active, check the QMP PCS/COM state and the DWC3 GUSB3PIPECTL path.
- Do not chase selector31 next: gm124 full config DER still hangs the caller; 34 sheng iPadOS 27 device-verified USB records do not implement selector31 and only rely on lock state 3 \(we have sheng-aks-sls=3 and gm118 matched their Trust/StartSession result\). Leave the safe log-only diagnostic; only revisit with a way to observe the success path before the hang.
- Root-cause Pair PasswordProtected after selector 31 \(official AppleKeyStoreState upstream 48ec05a adds selector 43 ref-key; check whether a newer pin is needed\).
- Then host-mode/HID/storage checks \(usb-host=&lt;s&gt;/usb-back=&lt;s&gt;\) and a USB 3-capable cable.

### Evidence {#usb-evidence}

- `device`: [cycles/gpu-gm95-usbdiag8/logs/muyu-22a541ad: usb=1: \[usb\] uke stage=12 id=33313130 smmu=00450003 reset=0 start=1 device=0 host=0; AppleUSBXDCI handleUSBConnectionDone High Speed \(480 Mbps\); set address 7; configuration 1; AppleUSBDeviceMux activated; no panic; 330 s](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package44-usbdiag8/cycle-gm95-usbdiag8.img --autoreset 330 --tag gpu-gm95-usbdiag8</code>. Revision: `646ad2f82bbff4b9bbe45b22b4df04a450352e59`.
- `device`: [cycles/gpu-gm91-usbdiag4/logs/muyu-2260caa4: tcsr clkref 00000000 -&gt; 00000001, stage 5; smmu stream 40 already mapped at slot 3 \(smr=80000040 s2cr=3\)](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package40-usbdiag4/cycle-gm91-usbdiag4.img --autoreset 330</code>. Revision: `646ad2f82bbff4b9bbe45b22b4df04a450352e59`.
- `device`: [cycles/gpu-gm93-usbdiag6/logs/muyu-229eb5d8: eUSB2 init done; reset at TLMM 0xf10b004 read in superSpeedInit](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package42-usbdiag6/cycle-gm93-usbdiag6.img --autoreset 330</code>. Revision: `646ad2f82bbff4b9bbe45b22b4df04a450352e59`.
- `device`: [cycles/gpu-gm86-rootsonly/logs/muyu-22644106: USB prelink roots without USB archive objects: 330 s healthy, no panic](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package36-rootsonly/cycle-gm86-rootsonly.img --autoreset 330</code>. Revision: `646ad2f82bbff4b9bbe45b22b4df04a450352e59`.
- `device`: [cycles/gpu-gm98-usbss3/logs/muyu-22ad5da3: usb=1 usb-ss-probe=1: wcd CHIP\_ID1=01 route written, qmp ready=1 phase=pcs lane=-1/0/1, COM TYPEC 0x02 then 0x03, ss: superSpeed ok, phyclock sel=00000004; LTSSM=3 dsts High Speed on both lanes; no panic; 330 s](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package47-usbss3/cycle-gm98-usbss3.img --autoreset 330 --tag gpu-gm98-usbss3</code>. Revision: `8b8af9c2bef6192026dad3fdceb7c1388c06832d`.
- `device`: [cycles/gpu-gm97-usbss2/logs/muyu-227007d5: lane 0 re-program typec=02020202, PIPE clock select mask 0x109=0; still High Speed \(480 Mbps\), no panic, 330 s](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package46-usbss2/cycle-gm97-usbss2.img --autoreset 330 --tag gpu-gm97-usbss2</code>. Revision: `8b8af9c2bef6192026dad3fdceb7c1388c06832d`.
- `device`: [cycles/gpu-gm96-usbss/logs/muyu-22c074bc: WCD route ok CHIP\_ID1=01, QMP ready=1 phase=pcs pcs=86868686 pipe=00000001 mux=00000000, ss: superSpeed ok; High Speed \(480 Mbps\); no panic, 330 s](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package45-usbss/cycle-gm96-usbss.img --autoreset 330 --tag gpu-gm96-usbss</code>. Revision: `8b8af9c2bef6192026dad3fdceb7c1388c06832d`.
- `device`: [cycles/gpu-gm100-dcfg/logs/muyu-2247aa57: dcfg=00200804 \(DEVSPD 4\) after XDCI reset, dctl=80000000, gctl=00102000; gpio122=1 lane 1 typec=03030303; handleUSBConnectionDone High Speed \(480 Mbps\); no panic, 330 s](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package48-dcfg/cycle-gm100-dcfg.img --autoreset 330 --tag gpu-gm100-dcfg</code>. Revision: `a0c17c7071eba7875aa78b40e679a81a47ccd909`.
- `device`: [cycles/gpu-gm99-cc/logs/muyu-22a63d79: C-C cable direct: gpio122=1, TYPEC status=03030303, lane 1 then probe lane 0 typec=02020202, High Speed both lanes, no panic, 330 s](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package47-usbss3/cycle-gm98-usbss3.img --autoreset 330 --tag gpu-gm99-cc</code>. Revision: `a0c17c7071eba7875aa78b40e679a81a47ccd909`.
- `device`: [cycles/gpu-gm102-clean/logs/muyu-222d976b: diagnostics stripped: stage 12 at 33.5 s, gpio122=0 lane 0, handleUSBConnectionDone High Speed \(480 Mbps\), address 1, configuration 1, AppleUSBDeviceMux activated; 331 s, no panic](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package49-clean/cycle-gm101-clean.img --autoreset 330 --tag gpu-gm102-clean</code>. Revision: `61c921ed2f2e236c035e8c74550927510f5d2580`.
- `host`: [gm107 cycles/gpu-gm107-usbmux/logs/muyu-222a64c1: usbmuxd ListDevices DeviceID 14 ProductID 4779 480 Mb/s serial ffff...; lockdownd QueryType com.apple.mobile.lockdown, ProductVersion 27.0.1 BuildVersion 24A446 ProductType iPad17,3 DeviceName iPad; SerialNumber GetProhibited; 330 s, no panic](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>python3 /tmp/usbmux-probe.py 300 during ./muyu-cycle.sh --image cycles/gpu-metal-package49-clean/cycle-gm101-clean.img --autoreset 330 --tag gpu-gm107-usbmux</code>. Revision: `b92e5dbd75b7ee47c58a12767ce87bf8388c57b4`.
- `host`: [gm110 cycles/gpu-gm110-pair/logs/muyu-2290fe51: Pair with host record -&gt; Error PasswordProtected after 37 s \(later attempts \~2 s\); holding socket gives no reply; 330 s, no panic](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>python3 /tmp/usbmux-probe.py 360 during ./muyu-cycle.sh --image cycles/gpu-metal-package49-clean/cycle-gm101-clean.img --autoreset 330 --tag gpu-gm110-pair</code>. Revision: `b92e5dbd75b7ee47c58a12767ce87bf8388c57b4`.
- `device`: [gm111 cycles/gpu-gm111-aksdiag/logs/muyu-21cad1f3: \[aks\] published sls=3; sel 0/7/14/17/35 rc=0; sel 10 rc=e00002bc; sel 107/31/57/135/142 e00002c7; Pair PasswordProtected after 33 s; 330 s no panic](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package50-aksdiag/cycle-gm111-aksdiag.img --autoreset 330 --tag gpu-gm111-aksdiag</code>. Revision: `7f5db129c13fc6d97363ac8d393e146eaf6c59c4`.
- `device`: [gm112 cycles/gpu-gm112-akswrap/logs/muyu-21c3146e: uke-aks-wrap=1: sel 10 wrap and 11 unwrap rc=0; sls=3; Pair still PasswordProtected; 331 s no panic](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package50-aksdiag/cycle-gm112-akswrap.img --autoreset 330 --tag gpu-gm112-akswrap</code>. Revision: `7f5db129c13fc6d97363ac8d393e146eaf6c59c4`.
- `host`: [gm113 cycles/gpu-gm113-akswrap2/logs/muyu-21d70cdb: AKS counts 17x4842 35x1672 7x193; host pair record 9365 bytes; StartSession TLSv1.2, StartService syslog\_relay Port 49232, relay TLS streamed a real syslog line](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>python3 /tmp/muyu-syslog.py during ./muyu-cycle.sh --image cycles/gpu-metal-package51-aksdiag2/cycle-gm113-akswrap2.img --autoreset 330 --tag gpu-gm113-akswrap2</code>. Revision: `7f5db129c13fc6d97363ac8d393e146eaf6c59c4`.
- `host`: [gm114 cycles/gpu-gm114-syslog/logs/muyu-21dc4d62: stored record InvalidHostID after reboot until Trust tap; StartSession SessionID 1397110B-..., syslog\_relay Port 49247 streamed \~203 MB in \~140 s; Pair InvalidPairRecord](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>python3 /tmp/muyu-syslog.py 330 PAIR during ./muyu-cycle.sh --image cycles/gpu-metal-package51-aksdiag2/cycle-gm113-akswrap2.img --autoreset 330 --tag gpu-gm114-syslog</code>. Revision: `7f5db129c13fc6d97363ac8d393e146eaf6c59c4`.
- `device`: [gm115/gm116 cycles/gpu-gm115-persist/logs/muyu-21dce630 + gpu-gm116-persist2/logs/muyu-21e030f6: sheng-data-persist=2 alone keeps 'persistent store holds no Data of this seed \(header 1\); kept'; pairing lost on reboot \(InvalidHostID\); 330 s no panic each](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package52-persist/cycle-gm115-persist.img --autoreset 330 --tag gpu-gm115-persist</code>. Revision: `9f6c00bbf608077626061ef0c0b1a8cba65990de`.
- `device`: [gm117 cycles/gpu-gm117-install/logs/muyu-21c5ca83: data-reset=1 Install-and-boot: Fresh overlay, pairing at 10:52:30 \(SessionID 50EEFB64-...\), 330 s no panic](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package52-persist/cycle-gm117-install.img --autoreset 330 --tag gpu-gm117-install</code>. Revision: `9f6c00bbf608077626061ef0c0b1a8cba65990de`.
- `host`: [gm118 cycles/gpu-gm118-persist3/logs/muyu-21c59b54: no data-reset, StartSession succeeded at 10:57:35 without Trust/InvalidHostID \(SessionID 6F289CA7-1874-46E0-AD70-C60696617421\), syslog\_relay Port 49208; pairing survives reboot; 330 s no panic](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>python3 /tmp/muyu-syslog.py 260 during ./muyu-cycle.sh --image cycles/gpu-metal-package52-persist/cycle-gm115-persist.img --autoreset 330 --tag gpu-gm118-persist3</code>. Revision: `9f6c00bbf608077626061ef0c0b1a8cba65990de`.
- `device`: [gm119-121 package53 \(state DER answer for selector31\) reset \~130-140 s after boot, last flush 97.7 s, no panic; gm122 old gm115 control 330 s; gm123 log-only/unsupported 330 s, MUYU AKS31 inCount=1 in0=0 outCount=0 descriptor=1, 11 calls 100.069-108.062 s](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package54-aks31diag/cycle-gm123-aks31diag-persist.img --autoreset 330 --tag gpu-gm123-aks31diag-persist</code>. Revision: `b2c70040e2b24db280402968b30edc9e00756af1`.
- `device`: [gm124 package55 \(full config DER: gp/bd/mua=10/epp/etp/cf/ri/rf/rti/ms/mbe/cmpg/cpg + uuuid/guuid\) reset \~130-140 s after boot, last flush 89.7 s, no panic; 34 sheng iPadOS27 USB device-verified records implement no selector31 and rely on lock state 3](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package55-aks31config/cycle-gm124-aks31config-persist.img --autoreset 330 --tag gpu-gm124-aks31config-persist</code>. Revision: `e728a7e3509cf40c160c8aa96d1d924ab95467df`.
- `device`: [gm149 \(kernel a07284f8..., 8 GiB Data, usb=1 log-sys=1 uke-aks-wrap=1\): host ReadPairRecord 9373 bytes, StartSession SessionID 9F7058C7-A33F-44F4-826A-935AA2F7D864, syslog\_relay port 49267 TLSv1.2; fresh custom-host Pair returned PasswordProtected at the lock screen](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>python3 /tmp/usbmux-probe.py 110; python3 /tmp/muyu-syslog.py 10</code>. Revision: `a173b2edccec1357d95d43663c0a39d477fb25fd`.
- `device`: [gm150 probe-clean without log-sys: StartSession SessionID C29419BA-5360-4FBF-B733-8B6B5B8790FC and syslog\_relay port 49246 TLSv1.2; 300 s / 150 rounds, ENOSPC=0, Data F914C62A/5.6 GiB](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/USB-BRINGUP-20261218.md)
  Command: <code>python3 /tmp/muyu-syslog.py 10 (after ./muyu-cycle.sh --image ...gm150... --autoreset 300)</code>. Revision: `7b46296facd23c397b92412c31d23777be70fece`.

## Network {#network}

`device-verified`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- WCN7850 PCIe Wi-Fi chip on the board; ath12k/mac80211/cfg80211 stack pinned at b5c542ab11c9341020e7ce4a008fe51d8c6d308c in feeds.toml.

### Configuration {#network-configuration}

- wifi=5 wifi-net-delay=180 in the builtin boot args; the 180 s delay avoids the startup wifid disassociate race. Ath12kWifi is built through scripts/build-ath12k-wifi.py.

### Procedure {#network-procedure}

- Boot a composed image with wifi=5 and wifi-net-delay=180, wait for en0 association and DHCP ACK, then open a web page in MobileSafari.

### Development findings {#network-findings}

- WCN7850 PCIe link, firmware load, association and DHCP ACK work; wifi-webkit-8 ran 300 s with 0 Adreno recovery, 0 PAC, 0 corpse, DHCP 192.168.1.136 and 481755 packets in, with MobileSafari and WebContent launched and a web page opened \(user confirmation recorded in docs/WIFI-PORT.md\).
- The same configuration at 600 s exposes arm64e userland PAC faults starting at 159.2 s \(chronod\); disabling chronod or removing -disable\_aslr does not eliminate PAC, which migrates across userland processes.

### Completion criteria {#network-completion}

- 300 s WiFi + Safari usable window device-verified.

### Current limits {#network-limits}

- Long-term stability beyond 300 s is blocked by arm64e userland PAC; sleep/wake, thermal and sustained throughput are unverified.

### Next action {#network-next_action}

- Resolve the arm64e userland PAC root cause, then repeat 600 s and longer soak with WiFi active.

### Evidence {#network-evidence}

- `device`: [wifi-webkit-8: 300 s, uptime 301 s, 0 Adreno recovery / 0 PAC / 0 corpse, DHCP 192.168.1.136, 481755 packets in, MobileSafari and WebContent launched, user confirmed a web page opened](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/WIFI-PORT.md)
  Command: <code>fastboot boot cycles/wifi-webkit-8/cycle-wifi-webkit-8.img --autoreset 300</code>. Revision: `953fd1c1e83e9baeda91783dbd2cf9466b0587b2`.
- `device`: [wifi-webkit-8-600: same kernel and boot args, autoreset 600 s; chronod PAC starts at 159.2 s \(112 PAC occurrences\) and the device does not reach UI by 505 s](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/WIFI-PORT.md)
  Command: <code>fastboot boot cycles/wifi-webkit-8-600/cycle-wifi-webkit-8-600.img --autoreset 600</code>. Revision: `953fd1c1e83e9baeda91783dbd2cf9466b0587b2`.

## Audio {#audio}

`not-applicable`

### Hardware and dependencies {#audio-inputs}

- No audio component is selected in board.toml \[components\], and the 24A446 profile ships no audio kext for this SoC.

### Configuration {#audio-configuration}

- Nothing to configure: no codec, no I2S/SoundWire controller and no audio firmware in proprietary-files.txt.

### Procedure {#audio-procedure}

- Nothing to run. Enabling audio means a component entry, its firmware and a recorded device result, in that order.

### Development findings {#audio-findings}

- No audio work on either line; uke records the same not-applicable.

### Completion criteria {#audio-completion}

- Not-applicable for this port as published.

### Current limits {#audio-limits}

- Out of scope for the current spike; the limitation is scope, not hardware evidence.

### Next action {#audio-next_action}

- Revisit only after display and storage reach a stable desktop.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`host-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#power-inputs}

- Live DT soc/qcom,cpufreq-hw: compatible qcom,cpufreq-epss, reg 0x17d91000/0x1000 + 0x17d92000/0x1000 + 0x17d93000/0x1000; interrupts 30,31,19; 3 domains.
- ARC votes: gfx.lvl selector from init level 0x10, mxc.lvl from 0x30; single ACTIVE TCS transfer \(probe mode 17\).
- Thermal facts: TSENS survey built \(muyu-thermal=&lt;n&gt;\), not yet run; DT real trips 95 degC GPU, 110 degC CPU, reset-mon 115 degC.
- EPSS layout in package/CpuFreqProbe.cpp; the CPU frequency write is unvalidated on this board.

### Configuration {#power-configuration}

- wdt=-1, sheng-disable-watchdogd=1 \(both present in every u15x round\); no thermal zone, no DVFS in the running system.

### Procedure {#power-procedure}

- docs/THERMAL-PORT.md §5 runbook \(flash fw/vendor\_boot\_thermal1.img, read the THERM row\) — planned, not executed.

### Development findings {#power-findings}

- The RPMh RSC sender passes its host tests and was flashed, but the on-device panic readout has not been collected \(STATUS.md\).
- The system currently cannot protect itself from sustained load: no thermal zone, no DVFS, watchdog disabled — this is the main line per STATUS.md, and long experiments heat the tablet.
- 2026-12-18: the 27-line build now links package/MuyuThermalProbe.c \(compiled via scripts/build-muyu-thermal.py with the BSD kern\_exec compile record\) and calls muyu\_thermal\_probe\(\) in native\_legacy\_display\_late\_probe. gm125/gm126 \(package56, kernel d9920410..., image 3b02824e...\) ran muyu-thermal=0: at 29.6 s t0/t1/t2 ver=2.8.0 ctrl=9d61fff9/9d67fff9/9d6000f9 trdy=0x8 n=14/16/5; summary L=42 B=48 G=28 D=30 hot=48 en=111 inv=0 valid=34. gm126 ran 330 s / 166 slots / no panic; gm125 reset at \~113 s \(early-reset lottery\). The 2026-11-02 survey in docs/THERMAL-PORT.md was an older build; this is the first 27-line device evidence.
- 2026-12-18 gm127 \(package57, kernel bfe92579..., image 88c4640d...\): MuyuThermalProbe sampling no longer panics by default \(muyu-thermal-panic=1 restores the old freeze\); muyu-thermal=120 trend h0=46 h15=58 h30=29 h60=75 h90=39 h120=32 pk=75, sampler done, 330 s / 166 slots / no panic. Peak 75 C is below the DT emergency thresholds 95/110/115 C but shows a real thermal swing; no throttle yet.
- 2026-12-18 CPUFreq: CpuFreqProbe.cpp was not linked in 27; now compiled, archived and called weakly in the late probe with a MUYU CPUFREQ IOLog. gm128 \(package58, kernel 37400146..., image 493c06f9..., sheng-cpufreq=1\): d0:e1 c1593 p10 m14@2016, d1:e1 c2707 p19 m19@2803, d2:e1 c2918 p17 m16@2918; 330 s no panic. gm129 \(sheng-cpufreq=2, pre-readback\) printed SET, 330 s. gm130 \(package59, kernel 08f2eb93..., image 2a3ab2fa..., readback added\): d0 SET-&gt;p14/c2016 confirms 1593-&gt;2016 MHz; 330 s / 166 slots / no panic; thermal trend pk=73 C. Domain0 write only; no governor/throttle/memory-bandwidth vote yet.
- 2026-12-18 gm134 \(package59, kernel 08f2eb93..., image b4d0a94b..., sheng-cpufreq=3\): all three domain writes issued; 330 s / 166 slots / no panic; thermal pk=61 C. gm135 \(package60, kernel a53c8035..., image 78a9c994..., separate AFTER readback line\): MUYU CPUFREQ AFTER d0:p14/c2016 d1:p19/c2707 d2:p16/c2918; d1 was already p19/c2707 before and after \(probe computed its best as m19@2803, so the c discrepancy remains\); early reset at \~108 s but readback captured. d0/d2 readback confirms the target state; the 120-byte row truncates with three readbacks, hence the new separate AFTER log.
- 2026-12-18: Android recovery sysfs gives muyu's real OPP table: scaling\_available\_frequencies ends at 2016000 \(d0\), 2707200 \(d1\), 2918400 \(d2\); d1 2803200 and d2 3014400 are scaling\_boost\_frequencies. LUT dump \(gm136, kernel 8f436fca...\) shows d1 i19=40040092 core=4 is the boost row \(not core=1\), so the old core\_count==1 turbo rule missed it. CpuFreqProbe now clamps best with kMaxNonBoostKHz=&\#123;2016,2707,2918&\#125;k. gm137 with that fix: d1 best m18@2707, MUYU CPUFREQ AFTER d0:p14/c2016 d1:p18/c2707 d2:p16/c2918 \(same kernel 342bc9c3 as gm140\).
- 2026-12-18: gm135/gm136/gm137/gm139 all stalled at \~108 s with old gpuaddon-prime. Cause: 042424f's icon-cache kernel patch mounts /private/var/ngpu/xpc, absent from that 7-file addon. A/B with the old CpuFreqProbe still hung \(gm139\); pre-042424f control gm134 ran 330 s; gm140 with build/gpuaddon-icon-gm131.bin + owner-trust-icon-gm131.bundle completed 310 s / 156 slots / no panic. Cycle duration is 310 s from gm136 onward; gm140 early probe lines are lost to 1 MiB msgbuf roll.
- 2026-12-18 test-validity correction: a full 300 s cycle / panic: none is NOT a pass. gm146 \(kernel 91bf432a..., 4 MiB logs\) mounted disk3s1 with block count 524288 \(2 GiB\) and hit ENOSPC at 30.5 s \(3889 ENOSPC lines, 301 apfs\_setxattr err 28\); backboF1/iconseP0/WidgetP1/SpringP0 never appeared. Earlier gm140/gm142/gm144 runs are not normal-boot evidence. NativeRamBlock only discards the persistent store on data-reset=1; WorkBuddy gm132/133 used sheng-data-reset=1 \(Setup flags only\), so their 4/8 GiB seeds never rebuilt Data. gm147 used build/data-seed-8g.dbr + data-reset=1: block count 2097152 \(8 GiB\), ENOSPC=0, backboF1 34, iconseP0 83, 300 s / 150 rounds, lock screen observed; msg\_blocks=1024, msg\_bytes=452246. Use the 8 GiB seed in all future images and no data-reset in normal cycles; UI/lock screen is the pass criterion.
- 2026-12-18 on-screen console: prepare-muyu-s0-observe.py strips -v/-bravearktextconsole; gm146/147 added them back via postprocess together with muyu-panic-console=1 \(default entry xnu-console\). The 1000-byte menu fit by dropping sheng-disable-jobs and, for gm147 install boot, muyu-touch-drv=1.
- 2026-12-18 gm148 \(kernel a07284f8..., 8 GiB Data, sheng-cpufreq=3, muyu-thermal-governor=45, 300 s\): MUYU THERM summary hot=42; at 27.98 s CAP LATCHED hot=47 threshold=45 d0:p6/c1113 d1:p9/c2707 d2:p8/c1651; periodic state=latched; ENOSPC=0; 149 rounds; labels SpringP0 80, WidgetP1 3, backboF1 16, iconseP0 13. d1 perf\_state changed to 9 but domain\_state stayed 2707; threshold 45 is a test value, the governor is a single latch with no recovery and requires sheng-cpufreq for the LUT indexes. Not a production policy.
- 2026-12-18 gm150 probe-clean normal boot \(no -v/-bravearktextconsole/muyu-panic-console/log-sys/sheng-cpufreq/governor; sheng-disable-jobs restored; usb=1 uke-aks-wrap=1 touch kept\): 300 s / 150 rounds, ENOSPC=0, data volume F914C62A/5.6 GiB, labels WidgetP1 71, iconseP0 41, backboF1 12; USB StartSession with SessionID C29419BA-5360-4FBF-B733-8B6B5B8790FC and syslog\_relay port 49246 TLSv1.2 without log-sys. This validates the cleanup profile.

### Completion criteria {#power-completion}

- TSENS survey and CPUFreq EPSS read-only + all-domain write \(d0-&gt;p14/c2016, d2-&gt;p16/c2918\) are device-observed on the 27 line \(gm126/gm130/gm137\); the d1 non-boost cap fix is read back as p18/c2707. On 8 GiB Data the lock screen is reached \(gm147\); gm148's latched test governor triggers at the 45 C test threshold and runs 300 s with ENOSPC=0 and SpringP0 labels, but is not a production policy. The probe-clean boot gm150 runs 300 s / 150 rounds with USB StartSession and syslog working. RSC transfer encoding is host-verified. No DSP/audio/battery, production CPU-frequency governor, sleep/wake or platform power is implemented/verified yet.

### Current limits {#power-limits}

- Thermal control is only a latched test governor at a 45 C test threshold \(60% cap; requires sheng-cpufreq\). It has no hysteresis, no recovery, no emergency action, no DVFS or sleep/wake. Treat it as bring-up instrumentation, not a production thermal policy; keep sessions short and the charger monitored.

### Next action {#power-next_action}

- Probe-clean normal image validated \(gm150, 300 s, ENOSPC=0, USB StartSession/syslog without log-sys, lock-screen labels\). Next: decide and implement the production thermal policy \(75-80 C trip, hysteresis/filtering, self-contained LUT init, emergency path\) or continue the DSP/audio/battery/platform-power sequence. Keep 8 GiB seed and no data-reset in normal cycles; follow up the F914C62A vs seed UUID difference.

### Evidence {#power-evidence}

- `host`: [RSC sender host-tested; TSENS survey written and built, not run; wdt=-1 in every u15x image; recorded u159 args \[+ docs/THERMAL-PORT.md\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/STATUS.md)
  Command: <code>python3 scripts/check-muyu-rpmh-host.py; extract args from u159</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `device`: [gm126 cycles/gpu-gm126-thermal0-persist/logs/muyu-21dc431c: MUYU THERM at 29.6 s t0/t1/t2 ver=2.8.0 ctrl=9d61fff9/9d67fff9/9d6000f9 trdy=0x8 n=14/16/5; summary L=42 B=48 G=28 D=30 hot=48 en=111 inv=0 valid=34; 330 s / 166 slots / no panic \(muyu-thermal=0\)](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/THERMAL-PORT.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package56-thermal0/cycle-gm125-thermal0-persist.img --autoreset 330 --tag gpu-gm126-thermal0-persist</code>. Revision: `bc70e2befc94e9a833a67355349c0d3c32dfca0c`.
- `device`: [gm127 cycles/gpu-gm127-thermtrend/logs/muyu-21da8aeb: muyu-thermal=120 non-panicking trend h0=46 h15=58 h30=29 h60=75 h90=39 h120=32 pk=75, sampler done; 330 s / 166 slots / no panic](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/THERMAL-PORT.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package57-thermtrend/cycle-gm127-thermtrend.img --autoreset 330 --tag gpu-gm127-thermtrend</code>. Revision: `f504346473e3592856926cc3ceb2dde2d1819e2e`.
- `device`: [gm128 \(sheng-cpufreq=1\): d0:e1 c1593 p10 m14@2016, d1:e1 c2707 p19 m19@2803, d2:e1 c2918 p17 m16@2918; 330 s no panic. gm130 \(sheng-cpufreq=2, readback\): d0 SET-&gt;p14/c2016 \(1593-&gt;2016 MHz\); 330 s / 166 slots / no panic; thermal pk=73 C](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/CPUFREQ-PORT-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package59-cpufreqset/cycle-gm130-cpufreqset.img --autoreset 330 --tag gpu-gm130-cpufreqset</code>. Revision: `69090b05a66548dbfaf32ea2ec7e46688b381763`.
- `device`: [gm134 \(sheng-cpufreq=3\): all domains SET, 330 s / 166 slots / no panic, thermal pk=61 C. gm135 AFTER readback: d0:p14/c2016 d1:p19/c2707 d2:p16/c2918 \(120-byte row truncated; new separate AFTER line\)](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/CPUFREQ-PORT-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package60-cpufreqallafter/cycle-gm135-cpufreqall.img --autoreset 330 --tag gpu-gm135-cpufreqall</code>. Revision: `042424f60b24d0343f167511aa464a00df29896c`.
- `device`: [gm137 \(kernel 342bc9c3..., 310 s cycle\): non-boost cap fix gives d1 m18@2707; AFTER d0:p14/c2016 d1:p18/c2707 d2:p16/c2918; early reset at \~108 s due to old addon](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/CPUFREQ-PORT-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package62-cpufreqcap/cycle-gm137-cpufreqcap.img --autoreset 310 --tag gpu-gm137-cpufreqcap</code>. Revision: `6e7f4cc5f6f94c9b3e226afeb06cf9d175f3f67c`.
- `device`: [gm140 with build/gpuaddon-icon-gm131.bin + owner-trust-icon-gm131.bundle \(kernel 342bc9c3..., sheng-cpufreq=3\): 310 s / 156 slots / no panic; old-addon gm135/136/137/139 all stalled \~108 s \(gm139 A/B old-probe control included\)](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/ICON-ADDON-REQUIREMENT.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package64-iconcpufreq/cycle-gm140-iconcpufreq.img --autoreset 310 --tag gpu-gm140-iconcpufreq</code>. Revision: `6e7f4cc5f6f94c9b3e226afeb06cf9d175f3f67c`.
- `device`: [gm146: disk3s1 block count 524288 \(2 GiB\), ENOSPC at 30.5 s, 3889 ENOSPC lines, 301 apfs\_setxattr err28; no backboF1/iconseP0/WidgetP1/SpringP0; msg\_blocks=1024 msg\_bytes=1728855](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/DATA-ENOSPC-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package67-log4m/cycle-gm146-console4m.img --autoreset 300 --tag gpu-gm146-console4m</code>. Revision: `cf54b8c81894b8041225c426b28f45a09f2bc6e8`.
- `device`: [gm147: data-seed-8g + data-reset=1: disk3s1 block count 2097152 \(8 GiB\), ENOSPC=0, backboF1 34, iconseP0 83, 300 s / 150 rounds, lock screen observed; msg\_blocks=1024 msg\_bytes=452246; early CPUFREQ/THERM retained](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/DATA-ENOSPC-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package68-data8g/cycle-gm147-data8g-install.img --autoreset 300 --tag gpu-gm147-data8g-install</code>. Revision: `cf54b8c81894b8041225c426b28f45a09f2bc6e8`.
- `device`: [gm148 \(kernel a07284f8..., 8 GiB Data, sheng-cpufreq=3, muyu-thermal-governor=45\): CAP LATCHED at 27.98 s, hot=47, threshold=45, d0:p6/c1113 d1:p9/c2707 d2:p8/c1651; periodic state=latched; ENOSPC=0; 300 s / 149 rounds; SpringP0 80, WidgetP1 3, backboF1 16, iconseP0 13](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/THERMAL-GOVERNOR-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package69-governor8g/cycle-gm148-governor8g.img --autoreset 300 --tag gpu-gm148-governor8g</code>. Revision: `a173b2edccec1357d95d43663c0a39d477fb25fd`.
- `device`: [gm150 probe-clean \(no console/log-sys/sheng-cpufreq/governor; sheng-disable-jobs restored; usb=1 uke-aks-wrap=1 touch kept\): 300 s / 150 rounds, ENOSPC=0, WidgetP1 71, iconseP0 41, backboF1 12; USB StartSession SessionID C29419BA-5360-4FBF-B733-8B6B5B8790FC + syslog\_relay port 49246 TLSv1.2](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/PROBE-CLEANUP-20261218.md)
  Command: <code>./muyu-cycle.sh --image cycles/gpu-metal-package69-governor8g/cycle-gm150-cleanprune.img --autoreset 300 --tag gpu-gm150-cleanprune; python3 /tmp/muyu-syslog.py 10</code>. Revision: `7b46296facd23c397b92412c31d23777be70fece`.

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- Payload FAT volume with kernel.macho + ADT + trust cache + optional data seed; stock vendor\_boot template; stock init\_boot header \(used only by the reader images, since removed — docs/ABANDONED-CHANNELS.md\).

### Configuration {#packaging-configuration}

- Manual pipeline replaces uke's release/pack/verify: build kernel -&gt; build payload -&gt; patch-vendor-boot.py -&gt; tools/muyu-flash-mode.sh; every flash/boot/restore is ledgered with sha256 \(2651 rows\).

### Procedure {#packaging-procedure}

- See docs/HANDOFF-2026-11-08.md §2 for the exact per-round commands and ledger rows.

### Development findings {#packaging-findings}

- The ledger discipline is real and complete back to 2026-10; sha256 per image makes any round's bytes recoverable.
- No manifest verification step; the final u159 build was flashed while the pipeline reported loadable=false \(see configuration area\).
- 2026-12-23 publication: replaced the legacy 17-line check-xnu-patch-set.sh step in ci.yml with a 27-line series/defconfig consistency check, and added the reusable UniXNU porting-record workflow; the legacy checker targets xnu-10063 while this board applies patches/xnu-27 over the arch/soc/os layers on xnu-12377.
- 2026-12-23 P0 completion: refreshed README.md, AGENTS.md and KERNEL-BUILD.md to the 27-line workflow, added BUILD.md, pinned the Iris VPU firmware muyu-video/vpu30\_2v.mbn \(sha256 ade31bd36e5079ac59ec62cc7310ed4603d5bb80a4161c758485bec0ae518ee8\) in proprietary-files.txt to match board.toml \[video.firmware\], and added sanitized p134 build metadata under docs/evidence/p134/ with exact vs. later non-exact labels.
- \[abandoned 2026-11-08\] log-reader-muyu.img \(39 MB, self-made boot header\) failed before any own code ran and the ABL fell back to recovery — measured 2026-11-08 14:59; the fix \(init\_boot-reader v4\) reused the stock init\_boot header verbatim, and then the whole channel was dropped without ever being flashed. Packing lesson kept: docs/ABANDONED-CHANNELS.md §3.

### Completion criteria {#packaging-completion}

- Round-trip build-&gt;flash-&gt;ledger works and is auditable after the fact from artifacts alone.

### Current limits {#packaging-limits}

- No hash verification of packed output; two pipelines \(boot=UEFI fd, vendor\_boot=payload\) with the firmware one stale since 11-05.

### Next action {#packaging-next_action}

- Add a post-pack sha256 manifest \(uke's release verify equivalent\) and wire boot.img regeneration into the same flow.

### Evidence {#packaging-evidence}

- `host`: [restore rows at 2026-11-08T08:18:44-49Z with stock shas bf68c1be.../69f1e38c.../c40dcb96...; recorded ledger head 2651 rows \[artefact: logs/flash-ledger.tsv\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-11-08.md)
  Command: <code>grep restore logs/flash-ledger.tsv</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `host`: [14:59 ABL-recovery fallback measured for the self-made header; stock init\_boot header adopted in v4 \(reader since removed\); recorded v4 2026-11-08 15:26; removed 2026-11-08 21:xx \[§3\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/ABANDONED-CHANNELS.md)
  Command: <code>python3 build-initboot-reader.py --template fw/stock/init_boot.img ...</code>. Revision: `3ad15a9c23fbf73224f2ce1a827b22fa6c774028`.
- `host`: [p134 exact kernel.json \(344 B, sha256 161261a55cb5087448a6004fcde51a8d605600c031696fecbac2226917626670\), comparison-extract.json and rebuild-provenance.json for device-tree commit 8c174fba22ac176777201b8422ae64e2e9f97cc8; later 2026-12-23 kernel.map.json and gop-build-report.json explicitly marked non-exact](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/evidence/p134/README.md)
  Command: <code>shasum -a 256 docs/evidence/p134/kernel.json docs/evidence/p134/kernel.map.json docs/evidence/p134/gop-build-report.json</code>. Revision: `953fd1c1e83e9baeda91783dbd2cf9466b0587b2`.

## Diagnostics {#diagnostics}

`device-verified`

Components: `MuyuDebug`.

### Hardware and dependencies {#diagnostics-inputs}

- Stock kernel facts \(measured 2026-11-08\): CONFIG\_DEVTMPFS off, CONFIG\_VT off \(panel unusable from Linux\), CONFIG\_DEVMEM off, CONFIG\_PSTORE\_CONSOLE on -&gt; ramoops at 0xa7000000 readable by the XNU payload.
- DWC3 facts \(u136-u150\): GEVNTADRHI accepts the 37 GB ring \(awidth=64 real\); DEPSTARTCFG completes; DEPCFG accepted but never starts; DCTL.CSFTRST never self-clears \(u141 3000, u147 20000 tries\); reading GCC GDSCR stalls the bus \(u134\) and GDSCR is an absolute address, not base+offset \(u135\).
- ABL concatenates init\_boot ramdisk after the custom one; boot.img ramdisk is ignored \(ramdisk\_size=0\).

### Configuration {#diagnostics-configuration}

- u150-u157: muyu\_usb=1 muyu\_usb\_panic=1; u158/u159: both removed, and the arguments themselves were deleted 2026-11-08. Panel readout needs exec-path prints to be pre-panic.

### Procedure {#diagnostics-procedure}

- Panel only: boot, photograph the page, read the tag and the previous-panic replay. The USB reader \(tools/muyu-usb-log.py\) and the Linux init-boot reader no longer exist; their measured constants are archived in docs/ABANDONED-CHANNELS.md §2-§3.

### Development findings {#diagnostics-findings}

- DECISION 2026-11-08 17:30: USB CDC ACM and the Linux-side log path \(init\_boot-reader v1-v4, pstore/ramoops\) are ABANDONED; the panel is the only output channel. Rationale: USB produced no conclusion in \~29 rounds, the Linux path was never even flashed, while the panel produced a conclusion every round since u143. See docs/SCREEN-ONLY.md.
- \[abandoned\] USB CDC ACM: \~29 rounds \(u128-u159\) without a working enumeration; final failure is DEPCFG queued-never-started with the UTMI/eUSB2 PHY apparently suspended \(ConnectSpeed reads Full-Speed while dcfg DevSpeed=0/High-Speed\); the SUSPHY clears were ordered after endpoint commands, too late for DEPCFG \(§60.3\).
- \[abandoned\] Twelve of the u136-u147 rounds measured a core that our own reset path had wedged — invalid readouts; the two effective turns were u143 \(state onto the framebuffer\) and u148 \(56-row log page\): after the observation method was fixed, three rounds reached 'only DEPCFG left'.
- \[abandoned\] The pstore/init\_boot-reader channel was built \(v3/v4\) and host-verified for header/layout only; it was never flashed or run.
- Panel readout is device-verified as THE working channel: every conclusion since u143 came from photographs of the framebuffer. Engine lives in osfmk/console/video\_console.c \(575 uncommitted lines\) and is now rescued into drivers/MuyuDebug + patches/xnu/wip/muyu-screen-wip-20261108.patch.
- Version tag discipline is broken: the round number is hardcoded per printf \(one image carries both '\(u151\)' and '\(u155\)'\), which made the 11-08 round reconstruction draw a wrong conclusion until corrected in HANDOFF-2026-11-08 §3.5.
- CORRECTION 2026-11-08 17:50 \(maintainer\): the screen capabilities were NOT missing — the iOS 17 line \(21H461\) already implemented single-source build tags \(sheng-build-tag -&gt; BootProgress.c:194,509\), auto page rotation \(BootUiTraceProbe.c page=\(seconds/8\)%pages with a 'STACK64 n/pages' label, present as a string in the flashed 17-line images\), panic replay \(BravearkLastLog.c pram FUNK printed by the next boot + ramoops ring\), crash-report rendering \(MuyuCrashLog.c, muyu-crash-\* in the flashed images\), watchdog autoreset \(sheng-autoreset\), the 48-row diagnostic page, and a dozen check-boot-\*.py validators — all archived verbatim in package/ \(= kits/muyu/ on the 27 tree\). The 27 kernel simply dropped them at link/config time: only \_boot\_progress\_poll/\_tag remain, no STACK64, 25 boot args vs the 17 line's 68. See docs/SCREEN-ONLY.md §3.
- Honest caveat: the flashed 17-line builds also ran the BootProgress layer as weak stubs \(LegacyDisplayStubs.c: 'the first-console configuration disables the BootProgress layer'; every muyu defconfig has CONFIG\_XNU\_BOOT\_PROGRESS unset; the one config that sets it, muyu-full-plus\_defconfig, self-declares 'does not build from a clean tree yet'\). The 17-line panel showed console text + STACK64 + MUYU probe rows, not the 48-row page. Porting = enabling the layer, not writing it.

### Completion criteria {#diagnostics-completion}

- Framebuffer log pages give full boot context from a single photograph; that is the accepted, only channel.

### Current limits {#diagnostics-limits}

- No real-time channel; information is capped by panel area \(\~230x40 chars per page\) and requires a person to photograph; nothing is machine-readable; event ordering relies on tick numbers printed on the page; a dark panel loses everything, so the pram panic page is the lifeline.

### Next action {#diagnostics-next_action}

- Per docs/SCREEN-ONLY.md §4, port back instead of designing new: set CONFIG\_XNU\_BOOT\_PROGRESS=y + CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y on the 27 defconfig, relink BootProgress/BootUiTraceProbe/BravearkLastLog/MuyuCrashLog from kits/muyu via the existing build-native-legacy-display.py and build-boot-log.py, put sheng-build-tag on the vendor\_boot cmdline, then run the check-boot-\*.py suite as the flash gate. \(The files.arm64 USB registration was already dropped with the driver on 2026-11-08 — the wip screen patch now registers only muyu\_debug.c.\)

### Evidence {#diagnostics-evidence}

- `device`: [DEPCFG 16 probes accepted 0 executed \(panel table\); DCTL.CSFTRST never self-clears; framebuffer readout works; recorded u150-u155 \[§60 + logs/2026-11-08-14-36-26-878.jpg\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-11-07.md)
  Command: <code>flash u155, photograph panel</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `host`: [screen API surface enumerated \(block/glyph/bigchar/status/logdump/textdump/pram\_bigpage/bar/protected/bounded lock\) at video\_console.c:1314-1769; recorded ac9718f + working tree 2026-11-08 15:59 \[§2\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/SCREEN-ONLY.md)
  Command: <code>grep -nE '^muyu_vc_[a-z_]+\(' osfmk/console/video_console.c</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.
- `source`: [the entire screen capability \(which lived only in tree/.cache/xnu-work, 126 uncommitted changes\) is now archived in the device repo: 4 source files + 2453-line patch over 7 files; recorded 2026-11-08 17:31 \[+ patches/xnu/wip/muyu-screen-wip-20261108.patch\]](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/drivers/MuyuDebug/muyu_debug.c)
  Command: <code>git diff HEAD -- osfmk/console/video_console.c pexpert/arm/pe_init.c bsd/conf/files.arm64 bsd/dev/arm/muyu_*.c</code>. Revision: `714179fd56cf909e3725e9c6681eb76fa253075b`.

## video {#video}

`device-verified`

Components: `QcomIris`.

### Hardware and dependencies {#video-inputs}

- Iris VPU firmware vpu30\_2v.mbn \(2331336 bytes, sha256 ade31bd36e5079ac59ec62cc7310ed4603d5bb80a4161c758485bec0ae518ee8\) extracted from the device ODM firmware partition.
- QcomIris driver imported from reference/UniXNU-uke and wired into board.toml, feeds.toml, patches/xnu/series and scripts/build-muyu-gop-legacy-27.py.

### Configuration {#video-configuration}

- uke-video=2 log-video=1 in the builtin boot args; owned\_memory\_size = 0x180000000 \(6 GiB\); \_\_UNIXNU\_EXEC/\_\_UNIXNU\_RO/\_\_UNIXNU\_RW segments recognized by XnuPrelink; NativeSandboxGrantProcess = \* on VtParavirt user client.

### Procedure {#video-procedure}

- Boot with uke-video=2 log-video=1, confirm Iris PAS/HFI selftest in msgbuf, then open a video page in Safari and inspect VT session counters and AudioQueue status.

### Development findings {#video-findings}

- Iris PAS and HFI selftest passes at about 30 s; after granting the VT user client to sandboxed WebKit.GPU, videocodecd -&gt; VtParavirt -&gt; VtHost -&gt; IrisMedia decodes AVC and HEVC sessions with out == in and drop 0 \(21 firmware frames in p150\).
- Playback stalls after one frame because the board has no audio output device: AudioQueue start fails with -66681 \(kAudioQueueErr\_CannotStart\), Invalidating all \(0\) audio devices repeats 300k+ times, AudioSessionClock ratio -0.20, so AVPlayer stops requesting frames.

### Completion criteria {#video-completion}

- Iris hardware decode path and VideoToolbox paravirtualization device-verified.

### Current limits {#video-limits}

- End-to-end continuous playback not yet verified; audio HAL \(ShengAudio\) is in local bring-up and not part of this snapshot.

### Next action {#video-next_action}

- Bring up an audio output device so AudioQueue can start, or validate with an audio-free video to isolate the clock dependency.

### Evidence {#video-evidence}

- `device`: [p149: 30.7 s Iris selftest passed; VT session 1 1280x720 hvc1 decoded through VtParavirt-&gt;VtHost-&gt;IrisMedia with 0 MACF deny after the sandbox grant](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-23.md)
  Command: <code>fastboot boot cycles/gpu-metal-package149-vtsandbox-mem6-ar180/cycle-video2-ar180.img --autoreset 180</code>. Revision: `953fd1c1e83e9baeda91783dbd2cf9466b0587b2`.
- `device`: [p150 manual 600 s: 5 VT sessions, 21 firmware frames, all out == in and drop 0; playback stalls after one frame due to AudioQueue error -66681 with 0 audio devices](https://github.com/ottocsb/UniXNU-muyu-macos/blob/dfad31d37d7f82a7d4c5a2487f92ee1f55d145fb/docs/HANDOFF-2026-12-23.md)
  Command: <code>fastboot boot cycles/gpu-metal-package150-manual600-ar600/cycle-video2-ar600.img --autoreset 600</code>. Revision: `953fd1c1e83e9baeda91783dbd2cf9466b0587b2`.

</div>
