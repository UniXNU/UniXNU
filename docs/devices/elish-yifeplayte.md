# Xiaomi Pad 5 Pro Wi-Fi \(M2105K81AC\) \(YifePlayte\)

[YifePlayte/UniXNU-elish](https://github.com/YifePlayte/UniXNU-elish)

<div v-pre>

Xiaomi Pad 5 Pro Wi-Fi \(elish, SM8250-AC, 6 GiB/128 GiB target\). RAM-only fastboot boot reaches UEFI/UniXNU menu, DarwinBoot EBS, XNU verified root/System/SystemOS/launchd, AppleKeyStore, Setup Assistant Hello, single-finger NT36523 touch + HID, skip-setup SpringBoard home screen with GOP CPU-copy display, persistent SHNGDATA Data overlay across reboot, and 8-core SMP boot. The authorized userdata prefix holds userdata-root.img. GPU/network/audio/power, backlight, quantitative performance and rigorous multi-touch remain pending.

Source record: [porting.toml](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/porting.toml), `2714be73fcc1ec1f048b471f3c0ff32055e9af7f`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `implemented` |
| [cellular](#cellular) | `not-applicable` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- elish Wi-Fi target M2105K81AC, SM8250-AC, iPadOS 17.7.11 21H461 \(iPad7,1 / J120AP\).

### Configuration {#configuration-configuration}

- board.toml, feeds.toml, configs/elish\_defconfig, dts/elish.dts and patches/xnu/series resolve against UniXNU e7bddb9 + SM8250 common 166235ec.

### Procedure {#configuration-procedure}

- Ran unixnu defconfig, status --json, tree and release --check --no-deps; 64 patches resolved.
- Added E/P unixnu,cluster-type to dts/elish.dts, enabled Data mount/AKS/legacy display/touch-HID archive in configs/elish\_defconfig, removed -v from board.toml kernel\_args and replaced the non-ASCII menu title with ASCII after confirming bitmap fonts only cover 0x20-0x7E.

### Development findings {#configuration-findings}

- The build-relevant source files were imported from crystalWinter666/UniXNU-elish@244061c with provenance; this repository has a new history.
- The connected target \(serial 9d42c558\) is a 6 GiB/128 GiB elish on V816.0.2.0.TKYCNXM; live FDT/GPT replaced the 8 GiB/256 GiB reference values in dts/elish.dts and board.toml. Real fastboot reports unlocked; Android props are spoofed.
- package.yml now applies unixnu-build-support.patch, unixnu-fat-initrd.patch, darwinboot-fat-initrd.patch and darwinboot-pages.patch, and pins YifePlayte/uefi-elish@fc40b8b9 \(SEC UFS handoff probe sync + FDT removed\_region reservation\). board.toml enables ELISH\_UFS\_HANDOFF\_PROBE=TRUE.
- CPU E/P cluster-type is required for userspace: missing cluster-type left the Apple logo hanging; adding E cpu0-3 and P cpu4-7 produced 8 ADT cluster-type entries and reached Setup Assistant Hello.
- configs/elish\_defconfig now enables CONFIG\_XNU\_OWNER\_BOOT\_MANIFEST, CONFIG\_XNU\_OWNER\_DATA\_MOUNT, Data UUID 7BC32E75-BFB6-4C74-951A-4CA8E0E60791, root UUID 04769D26-2CA0-4825-B443-E2E5F88300F2, CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY and libElishTouchHid.a in CONFIG\_XNU\_EXTRA\_LD\_ARCHIVES; board.toml removes -v and uses the ASCII title 'elish: 4 KiB XNU to panic screen \(stage 1\)'. The boot menu bitmap fonts have only ASCII 0x20-0x7E glyphs, so the previous Chinese title rendered as question marks.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Target memory/userdata values are measured \(6 GiB/128 GiB\); the authorized userdata prefix currently holds userdata-root.img so Android cannot boot until the local backup is restored; UEFI menu has no physical button input driver yet; menu titles are ASCII-only with the current bitmap fonts.

### Next action {#configuration-next_action}

- Investigate the userspace/display lag, verify rigorous multi-touch and Data persistence, and restore the local userdata prefix before Android.

### Evidence {#configuration-evidence}

- `host`: [defconfig/status/tree passed; release --check resolved 64 patches; porting-record and static preflight passed.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>./unixnu release --check --no-deps --os ipados-17.7.11-21H461 -D /home/yifeplayte/git/UniXNU-elish</code>. Revision: `c438bf835fdcc14b28ef55a9ea6f1d4843aa068e`.
- `host`: [UEFI overlay fc40b8b9 and DarwinBoot pages patch produce clean FD 43ca39ae...; verified-root artifacts are kernel e0302e04..., payload 8b247c9f..., boot 46808c7a....](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>./unixnu build firmware ...; ./unixnu build kernel ...; ./unixnu build payload ...; ./unixnu bootimg ...</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.
- `host`: [ADT contains 8 cluster-type entries; userspace2-boot.img 5182b62e... reached Hello, touch kernel 1c6c7ee6... and skip boot 93410174... built.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>./unixnu defconfig elish_defconfig; ./unixnu build kernel -D /home/yifeplayte/git/UniXNU-elish ...; ./unixnu build payload ...; ./unixnu bootimg ...</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- elishPkg from crystalWinter666/uefi-elish@1ea56040 over uefi-sheng 66421cb7; YifePlayte/uefi-elish@fc40b8b9 adds SEC UFS handoff snapshot/route retention and reserves the FDT removed\_region in MemoryMapLib; public Device-Binaries pipa EnvDxe/SmemDxe; Gic-Spurious patch; patches/darwinboot-pages.patch applied to DarwinBoot.

### Configuration {#firmware-configuration}

- board.toml \[firmware.defines\] keeps ENABLE\_SECUREBOOT=0, ELISH\_MEMORY\_MAP\_PROBE=FALSE, ELISH\_LOADER\_PROBE=FALSE, ELISH\_RAMOOPS\_LOG=TRUE and sets ELISH\_UFS\_HANDOFF\_PROBE=TRUE; elish.dsc selects the 3 MiB DEBUG\_CLANGPDB FD; core UniXNURamDiskDxe and DarwinBoot apply the FAT suffix/child patches, and DarwinBoot ReadFile uses AllocatePages/FreePages for large files.

### Procedure {#firmware-procedure}

- Applied patches/unixnu-build-support.patch and patches/unixnu-fat-initrd.patch to core, and patches/darwinboot-fat-initrd.patch plus patches/darwinboot-pages.patch to drivers/DarwinBoot.
- Built firmware on Linux with UEFI overlay fc40b8b9 and booted firmware-only probe, stage-1 boot.img and verified-root clean-boot.img RAM-only via Windows fastboot from WSL.

### Development findings {#firmware-findings}

- Final clean FD: SILICIUM\_UEFI.fd, 3,145,728 bytes, SHA-256 43ca39ae8b213ab58317efd9f07f8df8291f4fe190322df041855c08d93151da \(supersedes FAT-only e5750944... and temporary debug-instrumented 977b189b...\).
- Device photos show Project Silicium/UEFI log, UniXNU menu \(4 entries, default xnu, timeout 3000 ms\), green/blue/magenta EBS bars, XNU IOKitBSDInit root-mount panic on stage 1, and verified-root System root confirmed / System/SystemOS verified=1 / PID 1 launchd checkpoint.
- UEFI menu volume keys are unresponsive because no physical button input driver is included in the firmware.

### Completion criteria {#firmware-completion}

- Firmware image builds; device entry, framebuffer and memory handoff require real-device verification.

### Current limits {#firmware-limits}

- Device entry/framebuffer/EBS, UFS SMMU route retention and verified-root read-only checkpoint are verified; no UEFI physical button input driver; userspace/display runtime and Data persistence remain unverified.

### Next action {#firmware-next_action}

- Add a UEFI button input driver only if interactive menu selection is needed; continue with userspace/Setup Assistant and Data seed testing when authorized.

### Evidence {#firmware-evidence}

- `host`: [SILICIUM\_UEFI.fd clean rebuild with UEFI fc40b8b9 and DarwinBoot pages/FAT patches: 3,145,728 bytes, SHA-256 43ca39ae8b213ab58317efd9f07f8df8291f4fe190322df041855c08d93151da.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>./unixnu build firmware -D /home/yifeplayte/git/UniXNU-elish --uefi /home/yifeplayte/git/uefi-elish --edk2 /home/yifeplayte/git/uefi-elish/Mu_Basecore -j 8</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.
- `device`: [RAM-only fastboot boot of clean verified-root boot.img \(FD 43ca39ae...\) reaches elish System root confirmed, System/SystemOS verified=1, PID 1 main: launchd checkpoint.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/clean-boot.img</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.

## CPU and interrupts {#cpu}

`planned`

### Hardware and dependencies {#cpu-inputs}

- Identify the cpu and interrupts hardware, resources and existing component interfaces for this board.

### Configuration {#cpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for cpu and interrupts.

### Procedure {#cpu-procedure}

- Added unixnu,cluster-type E/P to dts/elish.dts cpu0-7 after comparing with the Run72 reference; confirmed all 8 cluster-type entries in the generated ADT and booted the Hello image.
- Enabled SMP in board.toml with smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 armcpu-edge=1; added an elish-cpufreq=1 EPSS top-level vote path in ElishUfs.cpp for evaluation.

### Development findings {#cpu-findings}

- dts/elish.dts cpu0-3 are unixnu,cluster-type = "E" and cpu4-7 are "P"; the generated ADT contains all 8 cluster-type properties. Without this, the Apple logo stalled before Setup Assistant; with it, userspace2-boot.img reached Hello.
- Without smp=1 ArmCpu only registered CPU0 and userspace was extremely slow; adding smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 armcpu-edge=1 made the UI noticeably smoother \(user-confirmed\), though rendering remains slow without GPU acceleration.
- ElishUfs.cpp implements elish-cpufreq=1 by voting each of the three SM8250 EPSS domains \(0x18591000/2000/3000\) to its highest LUT row; quantitative frequency/performance comparison is deferred.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- 8-core SMP boot with E/P topology is user-confirmed smoother; per-core ArmCpu step counters and quantitative CPU frequency data were not captured; cpufreq vote is unmeasured.

### Next action {#cpu-next_action}

- Proceed to app/software bring-up; collect quantitative CPU/frequency and rendering metrics later once software runs normally.

### Evidence {#cpu-evidence}

- `device`: [userspace2-boot.img with 8 ADT cluster-type entries reached Setup Assistant Hello; previous image without cluster-type hung at the Apple logo.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/userspace2-boot.img</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.
- `device`: [persist-smp-boot.img with smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 armcpu-edge=1 was noticeably smoother than the single-core boot.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/persist-smp-boot.img</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- Live FDT from target serial 9d42c558 \(943,072 bytes, SHA-256 20be477e...\); UEFI MemoryMapLib and DarwinBoot memory handoff.

### Configuration {#memory-configuration}

- dts/elish.dts and board.toml use the measured 6 GiB banks 0x80000000+0x3cc00000 and 0xc0000000+0x140000000 \(dram\_size 0x180000000\); UEFI MemoryMapLib reserves the live FDT removed\_region 0x80b00000+0x01900000.

### Procedure {#memory-procedure}

- Read live FDT and /proc/iomem over root ADB; updated DTS/board.toml; added FDT removed\_region reservation in UEFI fc40b8b9; verified XNU root handoff via RAM-only boot.

### Development findings {#memory-findings}

- Live FDT on target serial 9d42c558: 943,072 bytes, SHA-256 20be477e5f9b65335c34ad3888199bb600af366f72870c3eedaf8167ad0de889; 6 GiB banks 0x80000000+0x3cc00000 and 0xc0000000+0x140000000 \(span 0x180000000\).
- GPT on 128 GiB /dev/block/sda: 125,501,964,288 bytes, 4 KiB LBAs, userdata LBA 2686976..30640122; primary/backup CRCs pass and entries match.
- The live FDT removed\_region 0x80b00000..0x82400000 overlaps the low DDR allocation range; reserving it prevents DarwinBoot's 9 MiB vroot buffer from landing in no-map memory. XNU verified-root boot now traverses the 6 GiB handoff and reads target UFS windows.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- Memory banks and handoff are measured; full UEFI/XNU ownership across all DMA engines remains unverified.

### Next action {#memory-next_action}

- Capture/compare the accepted ExitBootServices map if further memory work is needed; continue with Data/Setup userspace.

### Evidence {#memory-evidence}

- `device`: [Root ADB read live FDT \(943,072 bytes, SHA-256 20be477e...\) and both GPT copies \(CRC valid, identical entries\); target is 6 GiB/128 GiB.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>adb exec-out su -c 'cat /sys/firmware/fdt'; adb exec-out su -c 'dd if=/dev/block/sda ...'</code>. Revision: `709beb804b26fa5bdbbd5324807382613d01e3cb`.
- `device`: [Verified-root RAM-only boot on 6 GiB target reaches System root confirmed and launchd PID 1 \(System/SystemOS verified=1\) after UEFI removed\_region reservation.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/clean-boot.img</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.

## Storage and root {#storage}

`device-verified`

Components: `RamBlock`, `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- Target serial 9d42c558 128 GiB GPT \(30,640,128 x 4 KiB LBAs; userdata 2686976..30640122\), 6 GiB live FDT, iPadOS 17.7.11 21H461 userdata-root.img \(SHA-256 fd43ee70...\) and root-digests.bin \(d33ea5be...\); UEFI fc40b8b9 retains UFS SMMU routes.

### Configuration {#storage-configuration}

- package/ElishUfs.cpp kLastLba=30640127, kUserdataLba=2686976, kUserdataLast=30640122; primary/backup GPT CRC guards 0xa39ed094/0x4f250f14; OS/SystemOS windows are relative to kUserdataLba; kSmmuControlVariable masks MemAttr\[19:16\] with MTCFG=0; board.toml firmware define ELISH\_UFS\_HANDOFF\_PROBE=TRUE.

### Procedure {#storage-procedure}

- Authorized raw write of userdata-root.img to /dev/block/sda34 through RAM-booted OrangeFox root ADB after unmounting /sdcard, /data and /metadata; full readback and GPT/guard readback verified.
- Applied darwinboot-fat-initrd.patch, darwinboot-pages.patch and UEFI fc40b8b9; built verified-root kernel with UNIXNU\_ELISH\_ROOT\_IMAGE=.../userdata-root.img, payload with --root-policies root/root-digests.bin, and clean boot.img with FD 43ca39ae....
- Booted clean verified-root boot.img RAM-only via Windows fastboot 37.0.0 and observed the System/SystemOS/launchd checkpoint on device.
- Generated a 1 GiB 21H461 APFS RAM Data seed in QEMU \(Arch 7.3.4 kernel, linux-apfs-rw 0.3.22 with APFS\_CONFIG=-DCONFIG\_APFS\_RW\_ALWAYS\) copying OS /private/var; packed it as data-21H461.dbr and built Hello and skip-setup images.
- Ran scripts/elish-skip-setup.py write + read-only verify in a QEMU guest on a Data seed copy \(ELISH\_SKIP\_SETUP\_VERIFIED\) and repacked data-skip.dbr.
- Implemented native\_ufs\_store\_\* in package/ElishUfs.cpp \(WRITE\(10\)+FUA, SYNCHRONIZE CACHE\(10\), GPT check, bounded window LBA 30,115,826..30,377,978\); removed -DRAM\_BLOCK\_VOLATILE\_ONLY=1 from bind-elish-ram-block.py and added a no-op ml\_static\_mfree\_prepare stub.
- Backed up the 262,153-block Data window and guard/GPT blocks via RAM-booted OrangeFox root ADB, then booted data-persist=2 data-fua=1 data-reset=1 and verified SHNGDATA header/bitmap, then booted data-persist=2 data-fua=1 without reset to confirm resume.

### Development findings {#storage-findings}

- Target GPT geometry and CRCs were read over root ADB; package/ElishUfs.cpp was updated from reference 8 GiB/256 GiB LBAs to target 128 GiB LBAs and target GPT/image CRCs.
- Authorized userdata write: userdata-root.img 9,382,658,048 bytes SHA-256 fd43ee70... written to LBA 2686976..30640122; full readback matched, manifest block bc908a6c..., GPT guards unchanged; local prefix backup SHA-256 1f09faf2.... Android /data is currently the root image.
- DarwinBoot 9 MiB vroot read hang was fixed by AllocatePages/FreePages \(patches/darwinboot-pages.patch\) and MemoryMapLib removed\_region reservation 0x80b00000..0x82400000; UEFI fc40b8b9 also retains UFS SMMU routes via SEC qualification when ELISH\_UFS\_HANDOFF\_PROBE=TRUE.
- XNU UFS check on target observed sCR0=0x002f0406 \(MemAttr=0xf, MTCFG=0\); package/ElishUfs.cpp masks MemAttr\[19:16\] and then passed SMMU routes, context banks, UFS capacity and target GPT validation.
- Final clean verified-root artifacts: kernel.macho e0302e04..., payload.img 8b247c9f..., boot.img 46808c7a... \(FD 43ca39ae...\); boot photo shows elish System root confirmed, APFS UUID 04769D26-2CA0-4825-B443-E2E5F88300F2, System=/dev/disk3s1 verified=1, SystemOS=/dev/disk1s1 verified=1, PID 1 main: launchd.
- RAM Data seed: data-init.raw 1 GiB SHA-256 4f9d7c65...; packed data-21H461.dbr 1,011,840 bytes SHA-256 c1a1365a...; APFS UUID 7BC32E75-BFB6-4C74-951A-4CA8E0E60791. XNU mounts it with CONFIG\_XNU\_OWNER\_DATA\_MOUNT and AppleKeyStore publishes with elish-aks=1; userspace2-boot.img \(kernel 1ed832b4..., payload b8965da6..., boot 5182b62e...\) reaches Setup Assistant Hello.
- Skip-setup seed: data-skip.raw SHA-256 06423756...; data-skip.dbr SHA-256 66786b5e...; QEMU guest verified write and read-only remount \(ELISH\_SKIP\_SETUP\_VERIFIED\). skip-build boot 93410174... \(kernel 1c6c7ee6..., payload f88d317c...\) reaches lock screen/SpringBoard home screen on device.
- Persistent Data preflight backup: data-window-before.img 1,073,778,688 bytes SHA-256 91ef3314...; guards 8209636a.../8df87b91..., GPT 1aa7ac8a.../1441a757...; independent /dev/block/sda34 read matched.
- Persistent init boot \(kernel c5f26cd8..., payload fb05a35f..., boot 7b73d5a9..., args data-persist=2 data-fua=1 data-reset=1\): SHNGDATA v1 pages=262144 gen=1 CRC valid, seed hash 06423756... matches, present\_pages=65516 \(\~255.9 MiB\), guards/GPT unchanged.
- Persistent resume boot \(kernel c5f26cd8..., payload 896d345c..., boot bc61ed5e..., args data-persist=2 data-fua=1, no data-reset\): gen stayed 1, present\_pages rose to 77679 \(\~303.4 MiB, +12163 pages\), guards/GPT unchanged.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within userdata.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- Read-only verified root/System/SystemOS/launchd, RAM seed mount, Setup Assistant/home screen and persistent SHNGDATA Data overlay across reboot are device-verified; the persistent Data seed is 1 GiB and the backup remains local; Android bootability \(userdata prefix overwritten with root image\) remains unverified.

### Next action {#storage-next_action}

- Use the persistent Data image for software/app bring-up; restore the local userdata prefix before Android if needed.

### Evidence {#storage-evidence}

- `host`: [Target 128 GiB GPT dumps were validated and package/ElishUfs.cpp geometry/GPT CRCs updated; clean root-build artifacts kernel e0302e04..., payload 8b247c9f..., boot 46808c7a....](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>./unixnu build kernel ...; ./unixnu build payload --kernel .../root-build/kernel.macho --root-policies .../root/root-digests.bin --trust-cache .../trust/original-static-system.bundle --unique-chip-id dc23862e --kernel-arg elish-ufs-root=1 --kernel-arg elish-ram-only=75 --kernel-arg elish-warm-reset=1 --kernel-arg elish-launchd-checkpoint=1; ./unixnu bootimg ...</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.
- `device`: [RAM-only fastboot boot of clean verified-root boot.img on serial 9d42c558 displays elish System root confirmed, APFS UUID 04769D26-2CA0-4825-B443-E2E5F88300F2, System=/dev/disk3s1 verified=1, SystemOS=/dev/disk1s1 verified=1, PID 1 main: launchd.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/clean-boot.img</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.
- `host`: [QEMU generated Data seed data-21H461.dbr \(c1a1365a...\) and skip-setup seed data-skip.dbr \(66786b5e...\); guest reported ELISH\_SKIP\_SETUP\_VERIFIED.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>LD_LIBRARY_PATH=/tmp/opencode/seed-root/usr/lib qemu-system-x86_64 ... -kernel .../vmlinuz -initrd /tmp/opencode/seed-work/skip-initrd ...; python3 /home/yifeplayte/git/UniXNU/drivers/DarwinBoot/Test/packed_ramdisk.py data-skip.raw data-skip.dbr</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.
- `device`: [Hello userspace2-boot.img 5182b62e... reached Setup Assistant Hello with RAM Data seed; skip-boot.img 93410174... skipped Setup and reached lock screen/SpringBoard home screen.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/skip-boot.img</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.
- `device`: [Recovery readback verified persistent Data overlay: first boot present\_pages=65516, resume boot present\_pages=77679 with gen=1 and unchanged guards/GPT.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>adb -s 9d42c558 exec-out dd if=/dev/block/sda bs=4096 skip=30115826 count=9 status=none; python3 parse SHNGDATA header/bitmap</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Firmware SimpleFbDxe/UEFI GraphicsOutput on the 1600x2560 internal panel; GopFramebuffer selected for XNU runtime bring-up with CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY=y.

### Configuration {#display-configuration}

- Firmware DSC/FDF include the elish framebuffer console and UniXNU menu; configs/elish\_defconfig enables CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY and the boot args include offline-mobile-graphics-load=1 offline-legacy-register=1 offline-legacy-phase=4 offline-legacy-gop=1 offline-legacy-pm=1 offline-legacy-validate=1 offline-legacy-transfer=1 offline-legacy-cpu-present=1 vsync=60.

### Procedure {#display-procedure}

- Observed UEFI/UniXNU menu, DarwinBoot EBS bars, XNU root-mount panic and verified-root System checkpoint text on device photos via the internal panel.
- Built and booted Hello, touch and skip-setup images with GOP CPU-copy legacy display; observed Apple logo, Setup Assistant Hello, touch snapshot and SpringBoard home screen on device.

### Development findings {#display-findings}

- Device photos show Project Silicium/UEFI log, UniXNU menu \(4 entries, default xnu, timeout 3000 ms\), green/blue/magenta bars and readable XNU panic/checkpoint text on the internal panel.
- GOP CPU-copy legacy display presents Apple logo, Setup Assistant Hello and SpringBoard home screen; rendering is visibly laggy, suspected CPU-copy cost \(not yet measured\).
- The UniXNU menu bitmap fonts cover only printable ASCII 0x20-0x7E; the previous Chinese title rendered as question marks, so board.toml now uses the ASCII title 'elish: 4 KiB XNU to panic screen \(stage 1\)'.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- GOP CPU-copy userspace presentation reaches Hello and home screen on device; rendering remains slow without GPU acceleration, and hardware display pipeline/backlight control remain unverified.

### Next action {#display-next_action}

- Proceed to software/app bring-up; collect quantitative rendering/frequency metrics later and verify backlight/display pipeline behavior.

### Evidence {#display-evidence}

- `device`: [Device photos show UEFI/UniXNU menu, DarwinBoot EBS bars and verified-root System root confirmed checkpoint screen on the internal panel.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/clean-boot.img</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.
- `device`: [GOP CPU-copy legacy display reached Setup Assistant Hello and skip-setup SpringBoard home screen; rendering is laggy.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/skip-boot.img</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.

## Input {#input}

`device-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- NT36523 on Kona QUP0 SE4 \(GPIO8-11, GPIO39 IRQ\) and factory fw01 from stock boot.img SHA-256 336f36fea4b386af81be542f6573098d493036f1ed9bd3bd7d59f41bef2487df at offset 0x22c2650 \(fw01 SHA-256 33d2e0a9217df7e898a96728631f3b6decd85ddb7d4112b38b9d7d6d162d6938\); 21H461 IOHIDFamily retained in kernel.

### Configuration {#input-configuration}

- board.toml/elish\_defconfig include QcomGeniSpi and libElishTouchHid.a; touch archive built with UNIXNU\_ELISH\_TOUCH\_HID=1 and UNIXNU\_ELISH\_TOUCH\_STOCK\_BOOT; boot args elish-touch=1 \(plus elish-touch-snapshot=1 for diagnostic runs\).

### Procedure {#input-procedure}

- Extracted factory boot.img from OS1.0.2.0.TKYCNXM via payload-extract; verified pinned fw01; built touch/HID archives and kernel 1c6c7ee6... with verified-root digests; booted touch image RAM-only and observed single-finger swipe/touch on Hello plus deadline snapshot counters.
- Booted skip-setup image with elish-touch=1 to the SpringBoard home screen; user reported single-finger touch works and multi-touch seemed normal but rendering lag makes it hard to judge.

### Development findings {#input-findings}

- HID bridge archive ec422020... passed 52-binding/207-slot audit; touch kernel 1c6c7ee6... \(payload 8a36a9b5..., boot 3a28e7ac...\) works with factory fw01.
- Touch deadline snapshot on device: Stage=7 Reads=877 SPI errors=0 Bad=0 IRQ=877 Down=9 Move=692 Up=9 HID=877 lifts=9 match=1 \(HID stage=5\), confirming NT36523 SPI frames, IRQ edges and HID reports.
- HID report descriptor exposes 10 finger collections with stable contact IDs; single-finger touch is device-verified, multi-touch is visually likely but not rigorously verified due to userspace lag; buttons are unverified.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Single-finger touch and HID report delivery are device-verified; rigorous multi-touch/gesture behavior, buttons and touch during high load remain unverified.

### Next action {#input-next_action}

- Re-test multi-touch after reducing display/CPU lag and add button input if needed.

### Evidence {#input-evidence}

- `host`: [Factory boot.img 336f36fe... and pinned fw01 33d2e0a9... verified; HID archive ec422020... passed ABI audit; touch kernel 1c6c7ee6... built with verified-root digests.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>python3 scripts/gen-elish-touch-firmware.py /tmp/opencode/elish-touch-stock/boot.img /tmp/opencode/touch-check; python3 scripts/build-elish-touch-hid.py --verify-linked .../kernel.macho</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.
- `device`: [Touch image 3a28e7ac... showed Stage=7 Reads=877 SPI errors=0 Bad=0 IRQ=877 Down=9 Move=692 Up=9 HID=877 lifts=9 match=1 on the deadline snapshot; user confirmed single-finger touch on Hello and home screen.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/userspace4-touch-boot.img</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Identify the gpu hardware, resources and existing component interfaces for this board.

### Configuration {#gpu-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for gpu.

### Procedure {#gpu-procedure}

- Follow the gpu stage in the porting guide and record the actual commands.

### Development findings {#gpu-findings}

- Collect the first gpu observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- No GPU implementation selected for the initial attempt.

### Next action {#gpu-next_action}

- Defer to P4 after basic bring-up.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- Identify the network hardware, resources and existing component interfaces for this board.

### Configuration {#network-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for network.

### Procedure {#network-procedure}

- Follow the network stage in the porting guide and record the actual commands.

### Development findings {#network-findings}

- Collect the first network observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- No wireless driver selected for the initial attempt.

### Next action {#network-next_action}

- Defer to P3.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Identify the audio hardware, resources and existing component interfaces for this board.

### Configuration {#audio-configuration}

- Record the board.toml fields, DTS properties and defconfig values used for audio.

### Procedure {#audio-procedure}

- Follow the audio stage in the porting guide and record the actual commands.

### Development findings {#audio-findings}

- Collect the first audio observation, its cause when established, and the resulting implementation decision.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- No audio implementation selected for the initial attempt.

### Next action {#audio-next_action}

- Defer to P3.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- Identify the power hardware, resources and existing component interfaces for this board.

### Configuration {#power-configuration}

- No XNU power/battery driver is selected yet; battery was read through RAM-booted OrangeFox recovery sysfs.

### Procedure {#power-procedure}

- Follow the power stage in the porting guide and record the actual commands.
- Booted OrangeFox recovery RAM-only and read /sys/class/power\_supply/battery before the skip-setup test.

### Development findings {#power-findings}

- Recovery battery read: capacity=100, status=Charging, voltage\_now=4395000, charge\_counter=8280000, charge\_full=8280000, charge\_full\_design=8600000, temp=294, health=Good, cycle\_count=61. The red battery icon in iOS userspace is therefore a display/telemetry issue, not a real low battery.
- Userspace performance lag is unlikely to be caused by low battery.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- No XNU battery/charging/power driver or sleep/resume support; only a recovery sysfs battery measurement is recorded.

### Next action {#power-next_action}

- Add battery/power telemetry to XNU userspace after performance/display work if needed.

### Evidence {#power-evidence}

- `device`: [OrangeFox recovery ADB read battery capacity=100%, Charging, 4395000 mV, 8280/8600 mAh, 29.4C, health Good, cycle\_count=61.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/ofrp-extract/OrangeFox-R11.3_250831_A16-Unofficial-elish.img; adb -s 9d42c558 shell 'cat /sys/class/power_supply/battery/*'</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- iPadOS 17.7.11 21H461 IPSW kernelcache and trust caches; local platform seed \(not committed\); target 6 GiB/128 GiB live FDT/GPT and userdata-root.img; host Linux toolchain built with scripts/linux/setup-toolchain.py; UEFI overlay fc40b8b9.

### Configuration {#packaging-configuration}

- board.toml \[payload\]/\[payload.adt\] uses target dram\_size 0x180000000 and userdata LBAs 2686976..30640122; bootimg uses clean 3 MiB SILICIUM\_UEFI.fd \(FD SHA-256 43ca39ae...\) and dts/elish.dts; board.toml enables ELISH\_UFS\_HANDOFF\_PROBE; patches include unixnu-build-support, unixnu-fat-initrd, darwinboot-fat-initrd and darwinboot-pages.

### Procedure {#packaging-procedure}

- Applied unixnu-fat-initrd.patch to UniXNU and darwinboot-fat-initrd.patch plus darwinboot-pages.patch to drivers/DarwinBoot, rebuilt firmware and boot images.
- Built stage-1 payload/boot.img for the target 6 GiB/128 GiB unit with trust cache and local platform seed.
- Booted firmware-only probe, initial pre-patch stage-1 image, and final stage-1 boot.img RAM-only via Windows fastboot 37.0.0.
- Built verified-root root-build artifacts from userdata-root.img, root-digests.bin and target geometry; rebuild after removing temporary DarwinBoot DBG prints; booted clean-boot.img RAM-only to the System/SystemOS/launchd checkpoint.
- Built userspace, touch-HID and skip-setup images with Data seeds, E/P ADT topology, legacy display and AKS args; booted RAM-only to Hello, touch snapshot and SpringBoard home screen.

### Development findings {#packaging-findings}

- Firmware-only probe: elish-uefi-probe.img, 651,264 bytes, SHA-256 53beb97aace59da6f7096aba6d2782d0c96a8e786c9324fdf63cda46566db3dd; device showed UniXNU menu and timed out/powered off \(no payload entries\).
- Stage-1 kernel.macho: 51,204,096 bytes, SHA-256 07e014ad455dd5783e705fa67ff0883e18791414bfb9de50c2df10966447a1fe; final stage-1 payload 5f0c23dc... and boot 70d951a8... reached XNU IOKitBSDInit root-mount panic.
- Clean verified-root kernel.macho: 51,253,248 bytes, SHA-256 e0302e0404b46bef0794ceb6405884496db637f46da0100d13d9a098e435da81; payload.img 8b247c9f77a0308dfe4355b9fa3f80ad46cae60d1aca605a873ef818ccb2479e; boot.img 46808c7af805071fbf73d79dc72aef557e1f895c8a998b66b0b4f8d8ab6133c9; FD 43ca39ae...; root-digests d33ea5be....
- Device photo for clean boot.img shows elish System root confirmed, APFS UUID 04769D26-2CA0-4825-B443-E2E5F88300F2, System=/dev/disk3s1 verified=1, SystemOS=/dev/disk1s1 verified=1, PID 1 main: launchd @ElishUfs.cpp:781.
- Userspace/Hello: userspace2-boot.img 5182b62e0f72284f50442669e85fd83a146833c388f361c11f9b60ee601547ad \(kernel 1ed832b4..., payload b8965da6..., ADT aada4973...\) reached Setup Assistant Hello.
- Touch: touch kernel 1c6c7ee6785f3037acca8d633ed6fecbfa90d7734ae73706aa7c9286299d90ff \(with UNIXNU\_ELISH\_ROOT\_IMAGE\), payload 8a36a9b5..., boot 3a28e7acb6c5c1a3a4ff259fd5ad604fa38ca9578f4d427e93521a4c40b487d3; single-finger touch verified and snapshot shows Stage=7 Reads=877 Bad=0 HID=877 reports.
- Skip-setup: kernel 1c6c7ee6..., payload f88d317c..., boot 9341017425e1dd5d09ef133b8c1190f97805fe53207c2d7a1160cfa7ad09cc32 \(Data seed data-skip.dbr 66786b5e...\) reached lock screen/SpringBoard home screen.
- Persistent/SMP/cpufreq builds: kernel c5f26cd8... \(persistent RamBlock\), init boot 7b73d5a9..., resume boot bc61ed5e..., SMP boot df75a667...; cpufreq test kernel 70b47f60..., boot 1d1751cd....

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Stage-1 and verified-root read-only root/launchd, Hello, single-finger touch, skip-setup home screen, persistent Data overlay across reboot and SMP boot are device-verified via RAM-only boot; kernels are experimental \(loadable=false\); GPU/network/audio/power, backlight, quantitative performance and Android bootability \(userdata prefix overwritten\) remain unverified; no fastboot flash or lock operation performed.

### Next action {#packaging-next_action}

- Proceed to software/app bring-up; collect quantitative performance data after apps run normally; restore the local userdata prefix before Android.

### Evidence {#packaging-evidence}

- `host`: [Firmware-only Android v3 probe built: 651,264 bytes, SHA-256 53beb97aace59da6f7096aba6d2782d0c96a8e786c9324fdf63cda46566db3dd.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>./unixnu bootimg -D /home/yifeplayte/git/UniXNU-elish --uefi /home/yifeplayte/git/uefi-elish --fd .../SILICIUM_UEFI.fd --dtb .../hardware.dtb --output .../elish-uefi-probe.img</code>. Revision: `c438bf835fdcc14b28ef55a9ea6f1d4843aa068e`.
- `host`: [Clean verified-root artifacts: kernel e0302e04..., payload 8b247c9f..., boot 46808c7a...; FD 43ca39ae....](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>./unixnu build firmware ...; ./unixnu build kernel ...; ./unixnu build payload --kernel .../root-build/kernel.macho --root-policies .../root/root-digests.bin --trust-cache .../trust/original-static-system.bundle --unique-chip-id dc23862e ...; ./unixnu bootimg ...</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.
- `device`: [Windows fastboot accepted clean-boot.img \(Sending OKAY, Booting OKAY, no partition write\); photo shows elish System root confirmed, System/SystemOS verified=1, PID 1 main: launchd.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/clean-boot.img</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.
- `device`: [Hello 5182b62e..., touch 3a28e7ac... and skip 93410174... boot images reached Setup Assistant Hello, single-finger touch/HID snapshot and SpringBoard home screen respectively.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/skip-boot.img</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- elish has no exposed USB log channel after UEFI handoff; UEFI ramoops console at 0xB0000000 \(ELISH\_RAMOOPS\_LOG=TRUE\), XNU panic/console framebuffer output and recovery ADB sysfs.

### Configuration {#diagnostics-configuration}

- board.toml ELISH\_RAMOOPS\_LOG=TRUE; kernel args elish-touch-snapshot=1 / elish-ram-only=600 and elish-userspace-snapshot supported by package/ElishUfs.cpp; OrangeFox recovery image for RAM-only ADB battery checks.

### Procedure {#diagnostics-procedure}

- Added read-only probe-elish-device.sh \(FDT magic/GPT signature validation and su fallback\) and boot-elish-safe.sh \(RAM-only fastboot boot wrapper, Windows fastboot path conversion from WSL\); used them for the device sessions and verified-root boot validation.
- Used on-screen touch snapshot and panic counters, user photos/video, and RAM-booted OrangeFox recovery ADB to read battery sysfs; no USB log export exists once UEFI hands off.

### Development findings {#diagnostics-findings}

- Device probe captured live FDT/GPT and target identity; fastboot boot photos captured firmware probe, UniXNU menu, stage-1 XNU entry and verified-root System/SystemOS/launchd checkpoint.
- Diagnostics localized the 9 MiB vroot hang to an allocation inside the FDT removed\_region and confirmed sCR0 MemAttr variation \(0x002f0406\); temporary DBG prints were removed for the final clean build.
- Documented bootloader unlock/re-lock recovery and safety rules in docs/BOOTLOADER\_SAFETY.md and docs/DEVICE\_DAY\_CHECKLIST.md; real fastboot reports unlocked while Android props are spoofed.
- Userspace/touch diagnostics use on-screen snapshot text \(e.g. touch Stage=7 Reads=877 Bad=0 HID=877 reports\) because there is no USB log path; the reference community likewise used camera recordings and the firmware-only ramoops viewer. Panic screens hold until manual power reset; normal elish-ram-only deadlines warm-reset to fastboot.
- RAM-booted OrangeFox recovery ADB measured battery 100% Charging, 4395000 mV, 8280/8600 mAh, 29.4C, health Good, cycle\_count=61; iOS red battery icon is a telemetry/display issue.
- Recovery readback verified persistent SHNGDATA overlay header/bitmap and unchanged guards/GPT after both init and resume boots; pre-write 1 GiB backup is local at /tmp/opencode/elish-data-20261231/.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Device evidence recorded in docs/EVIDENCE.md; probe photos were user-supplied, no repo copy committed; no USB live-log channel exists after UEFI handoff.

### Next action {#diagnostics-next_action}

- Keep scripts aligned with target-unit paths and future storage/Data tests; retain local backups until Android is restored; consider a USB logging path only if needed.

### Evidence {#diagnostics-evidence}

- `host`: [Probe/wrapper scripts syntax checked and used to read FDT/GPT and send RAM-only boot images via Windows fastboot from WSL.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>scripts/probe-elish-device.sh --serial 9d42c558; scripts/boot-elish-safe.sh boot.img</code>. Revision: `709beb804b26fa5bdbbd5324807382613d01e3cb`.
- `device`: [Fastboot boot of clean verified-root boot.img on serial 9d42c558 reached the verified-root launchd checkpoint; no partition write during test boot.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/clean-boot.img</code>. Revision: `0f4a02f5d1be2ef42405d8169bd0d8406f08c69a`.
- `device`: [Touch deadline snapshot and recovery battery sysfs captured on device; touch Stage=7 Reads=877 Bad=0 HID=877 reports; battery 100% Charging 4395 mV.](https://github.com/YifePlayte/UniXNU-elish/blob/2714be73fcc1ec1f048b471f3c0ff32055e9af7f/docs/EVIDENCE.md)
  Command: <code>FASTBOOT=/mnt/d/software/coding/Android/Sdk/platform-tools/fastboot.exe ANDROID_SERIAL=9d42c558 scripts/boot-elish-safe.sh /tmp/opencode/adtcheck/userspace4-touch-boot.img; adb -s 9d42c558 shell 'cat /sys/class/power_supply/battery/*'</code>. Revision: `48bb488d603194fc2b02549d93b9c8a369a8a42c`.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- M2105K81AC is the Xiaomi Pad 5 Pro Wi-Fi SKU.

### Configuration {#cellular-configuration}

- No cellular modem, SIM, baseband firmware or cellular data path is configured.

### Procedure {#cellular-procedure}

- Keep enuma/5G modem support out of scope.

### Development findings {#cellular-findings}

- The 5G enuma tablet is a different target.
- board.toml userdata geometry and DRAM values were updated from the connected Wi-Fi target \(serial 9d42c558, 6 GiB/128 GiB\); board.toml also enables ELISH\_UFS\_HANDOFF\_PROBE=TRUE for verified-root UFS routes; cellular remains out of scope.

### Completion criteria {#cellular-completion}

- Not applicable to the Wi-Fi SKU.

### Current limits {#cellular-limits}

- Cellular/baseband support is out of scope.

### Next action {#cellular-next_action}

- None.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

</div>
