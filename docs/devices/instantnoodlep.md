# OnePlus 8 Pro \(instantnoodlep\)

[zhangp996/UniXNU-instantnoodlep](https://github.com/zhangp996/UniXNU-instantnoodlep)

<div v-pre>

OnePlus 8 Pro \(IN2020, instantnoodlep\): SM8250/kona with 8 GiB DRAM and a 1440x3168 AMS678UW01 panel that the firmware scans out at 1080x2376. iOS 16.5 build 20F66 source xnu-8796.121.2 \(Darwin 22.5.0\) is prelinked against the shipped 8796.122.4 kernelcache and installed from an 8 GiB APFS Data seed.

Source record: [porting.toml](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/porting.toml), `a234b1c237dcbd916a4bcecbeb9475473ea612ab`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `implemented` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `implemented` |
| [Display](#display) | `implemented` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |
| [usb-debug](#usb-debug) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`, `SoftwareAES`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- Qualcomm SM8250 \(kona\) SoC; the shared sm8250 source is resolved from the sibling UniXNU-sm8250-common checkout because feeds.toml has no published commit yet.
- iOS 16.5 build 20F66 \(iPhone10,3 / d22ap\) profile: it fixes the boot image format, the trust caches, the APFS root volume and the arm64 patch ordering.
- Selected components: ArmDTPlatform, ArmCpu, SoftwareAES, XnuPrelink and DarwinBoot. None of them declares a dependency, so the selection is closed.

### Configuration {#configuration-configuration}

- board.name = instantnoodlep, board.soc = SM8250, board.soc\_source = sm8250, board.os\_profile = ios-16.5-20F66 and board.kit = instantnoodlep.
- kernel.config\_fragments applies arch:configs/common.config, soc:configs/sm8250.config and os:configs/ios.config in that order, then configs/instantnoodlep\_defconfig.
- kernel.patch\_series names all four series explicitly; \[os\_overrides.ios-16.5-20F66.kernel\] replaces the arch entry with arch:patches/xnu-8796/series, and the parallel ios-16.5-20F66-8796 profile does the same.
- configs/instantnoodlep\_defconfig sets CONFIG\_XNU\_SOURCE\_CORECRYPTO14, CONFIG\_XNU\_SOURCE\_PTHREAD, CONFIG\_XNU\_ARM\_DT\_PLATFORM and CONFIG\_XNU\_ARMCPU to y, sets CONFIG\_XNU\_CRYPTO\_BOOTSTRAP to prelinked, enables CONFIG\_XNU\_NATIVE\_UFS and leaves CONFIG\_XNU\_NATIVE\_ADRENO unset.

### Procedure {#configuration-procedure}

- python3 scripts/porting-record.py check --device /opt/in2020/UniXNU-instantnoodlep \(from the UniXNU checkout\).
- scripts/package.sh --check --os ios-16.5-20F66 \(from the device repository, with UniXNU at ../UniXNU\).

### Development findings {#configuration-findings}

- The port compiles xnu-8796.121.2 \(Darwin 22.5.0\) and uses the shipped xnu-8796.122.4 kernelcache only as the prelink target, so the arch patch series must come from the 8796 arm64 set while the soc, os and device series keep their own pins.
- The 8796 series was triaged once for this board: 44 clean, 6 rebased, 2 extra, 3 dropped and 3 deferred. os-profiles/ios-16.5-20F66/PATCH-TRIAGE.md holds the per-patch verdict and the dropped and deferred list.
- The memory node keeps the phone's three windows \(0x80000000+0x3bb00000, 0x180000000+0x100000000, 0xc0000000+0xc0000000\) instead of one flattened range; the holes are how the stock DT describes the same 8 GiB.
- userdata geometry from the device /dev/block/sda GPT: first\_lba 4133800, last\_lba 30513146, lba\_bytes 4096, about 100.6 GiB; the first seed therefore stays at or below data\_gib 100 and the delivered one uses 8 GiB.
- The platform seed a6cefefc is owner-held state: it is read only from the repository secret UNIXNU\_UNIQUE\_CHIP\_ID. package.yml no longer accepts it as a workflow\_dispatch input, so the value cannot be typed into, or shown by, the Actions UI.
- Device documentation failed on the four pushes from 72a3f38 to dfb4e0b because porting.toml still carried the template identity \(example, SM8550, ipados-17.7.11-21H461\). The checker compares device identity with board.toml before it looks at changed paths, so identity had to be fixed before ownership could be judged.
- board.toml carries the formal boot line only: -v debug=0x14e boot-progress=1 -no\_slto\_panic kextlog=0xfff native-ufs-root=1 pmgr=2 qcom-usb-debug=1 kona-publish-reverse=1 build-tag=in2020 \(10 arguments\). The diagnostic switches \(boot-progress=2, build-tag=diag, amfi\_get\_out\_of\_my\_way=1, kona-allow-unverified=1, kona-cs-attach-nocheck=1, cs\_debug=1\) live in configs/diagnostic.toml and are applied only with --config. boot-progress has no parser on this line \(zzz-boot-progress stays on the UFS bring-up branch\), so it is inert here; the rootauth and CS-attach bypass patches are likewise absent from this line.
- board.toml \[payload.adt\] owned\_memory\_size is 0x100000000 \(4 GiB, reference window\), packed\_data\_ramdisk is true \(the delivered Data seed is DBRDISK1 packed, 1,032,320 B, logical 8 GiB\), panic\_log\_region is 0x9F400000:0x800000 \(ADT pram node for CONFIG\_XNU\_DT\_PANIC\_REGION\), and the firmware MemoryMapLib is the 10-27 sheng reference source verbatim \(46 entries = 33 DDR + 13 MMIO\). configs/instantnoodlep\_defconfig sets \# CONFIG\_XNU\_NATIVE\_AES is not set \(SoftwareAES NativeAES calls IOAESAccelerator::IOAESAccelerator through a prelink branch that stays at 0x4A80038\). The prelink now supports \[kernel.prelink\] exclude end to end, but excluding com.apple.driver.AppleMobileFileIntegrity is refused by the pointer check \(sandbox 11, IOMobileGraphics 2, IOGPU 2 pointers into AMFI; 650 internal\); the list is therefore empty and the next step is a PMGR nub or an AMFI stub, see appendix Q. refpre13 keeps the Image4 policy, a55/a77 CPU compatibles, reference intc and panic screen, with build-tag=refpre13 kextlog=0xfff.
- board.toml \[bootimg.image\] now relocates the ramdisk: ramdisk\_offset = 0x2400000 while dtb\_offset stays 0x01f00000, because the payload FAT volume \(128 MiB\) otherwise covers the DTB in the stock 15 MiB window between 0x01000000 and 0x01f00000; the mkbootimg defaults do not help \(the reference 10-27 board only avoids it by appending the DTB to the kernel\), and bootimg verify\(\) rejects an overlapping range. \[payload.adt\] unique\_chip\_id\_source records that the fixed platform seed 0xa6cefefc was drawn at random and is supplied as a local build input.
- The parallel ios-16.5-20F66-8796 profile and its \[os\_overrides\] entry are EXPERIMENTAL / NON-PRODUCTION: the main ios-16.5-20F66 profile now uses the same xnu-8796.121.2 source, the same 8796 series and the same kernelcache pin, so the variant's TODO slide/roots must not be selected for CI or production builds.
- The Device documentation workflow runs the checker from the port core fork \(zhangp996/UniXNU\) because its components.toml carries this board's QcomXnuUsbDebug and KonaUfs; the upstream UniXNU/UniXNU catalog cannot be changed from this repository. docs/process.md records the exit condition, and the workflow verifies every selected component revision exists in its GitHub repository so the catalog cannot pin an invented commit.
- Security posture is recorded in docs/security-bringup.md. On this clean line the AMFI ConfigurationSettings skip is diagnostic only: the OS profile lists it under \[kernel.prelink\] diagnostic\_patches and scripts/unixnu/kernel.py applies it only with UNIXNU\_DIAGNOSTIC\_AMFI=1, so a formal prelink keeps the original AMFI init and relies on the prelinked PMGR nub. UFS reads remain unauthenticated through drivers/KonaUfs/UfsVrStub.c and the ADT carries placeholder Image4 manifest bytes; those stay security\_bypass=true. The rootauth and CS-attach bypass patches are not part of this line: they live on the UFS bring-up branch and are gated there by kona-allow-unverified=1 and kona-cs-attach-nocheck=1.
- AMFI route A \(a real SM8250 PMGR provider: CONFIG\_XNU\_SHENG\_PMGR, the sheng\_pmgr\_run hook after bsd\_bufferinit, a board platform-power provider and the pre-AMFI ordering\) is selected and in progress; route B \(the one-word skip\) is the transitional mechanism only, with the exit condition recorded in docs/security-bringup.md. If the specification audit concludes that AMFI requires the real ApplePMGR-class ABI, the work stops at the specification conclusion for the owner to confirm whether a provider-level stand-in downgrade is acceptable; a downgrade is never recorded as passing AMFI and security\_bypass=true stays. \[kernel.prelink\] patches is a fork extension: upstream UniXNU/UniXNU kernel.py and its configuration reference do not read it, so this profile builds only with the zhangp996/UniXNU fork.
- Main is not protected: the 92a7acb..0fb1d36 window pushed nine consecutive Device documentation failures straight to main and only 2ad0e98 was green. docs/process.md declares branch, pull request and green checks before merge as the temporary process, with branch protection as the end condition.

### Completion criteria {#configuration-completion}

- The checker reports the device identity, 14 areas, the nine selected components and the ordered patch series without errors.
- A code change to any path owned here updates this area or cites published verification that covers the change.

### Current limits {#configuration-limits}

- Only the baseline components are selected; display, input, GPU, Wi-Fi and audio drivers are not part of this revision.
- UniXNU-sm8250-common is still a sibling checkout in feeds.toml, so a fresh clone cannot resolve the SoC source until it is published at a reviewed commit.
- Temporary process: commits go through a branch and pull request with green checks \(docs/process.md\); branch protection on main is not enabled yet, so this is a declaration, not an enforced control.
- Record-only round for the AMFI, VerifiedRoot and Image4 items: the PMGR provider, the real VerifiedRoot probe and the signed Image4 manifest are not implemented, and the production build is unchanged.

### Next action {#configuration-next_action}

- Publish UniXNU-sm8250-common at a reviewed 40-character commit and replace the local feed entry with its git URL.
- AMFI route A milestones \(selected, in progress\): \(1\) CONFIG\_XNU\_SHENG\_PMGR=y in configs/instantnoodlep\_defconfig, \(2\) bsd\_init calls sheng\_pmgr\_run after bsd\_bufferinit, \(3\) a strong sheng\_pmgr\_run plus an effective Apple PMGR provider are published before AMFI's configuration-settings call, \(4\) delete scripts/patch-amfi-skip-init.py, rebuild and record the route A verification list. security\_bypass=true stays until step 4; add it to boot.json and payload.json meanwhile.
- Enable branch protection and required status checks on main, then mark the interim process paragraph in docs/process.md as replaced.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board: SM8250 and sm8250 source, iOS 16.5-20F66, nine selected components and the four-series patch order.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/board.toml)
- `source`: [Board defconfig: arm64 DT platform and CPU drivers on, corecrypto and pthread sources on, prelinked bootstrap, native UFS on and Adreno off.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/configs/instantnoodlep_defconfig)
- `source`: [Per-patch triage of the 8796 arch series for xnu-10063: 44 clean, 6 rebased, 2 extra, 3 dropped and 3 deferred.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/os-profiles/ios-16.5-20F66/PATCH-TRIAGE.md)
- `source`: [Formal boot settings \(2026-12-11\): size\_mib 128; kernel\_args -v debug=0x14e boot-progress=1 -no\_slto\_panic kextlog=0xfff native-ufs-root=1 pmgr=2 qcom-usb-debug=1 kona-publish-reverse=1 build-tag=in2020; diagnostic overlay configs/diagnostic.toml adds boot-progress=2 build-tag=diag amfi\_get\_out\_of\_my\_way=1 kona-allow-unverified=1 kona-cs-attach-nocheck=1 cs\_debug=1; \[bootimg.image\] ramdisk\_offset 0x2400000 and dtb\_offset 0x01f00000; \[payload.adt\] unique\_chip\_id\_source for the fixed 0xa6cefefc seed and owned\_memory\_size 0x100000000 \(the reference 4 GiB window\); the -8796 override carries the EXPERIMENTAL / NON-PRODUCTION warning.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/board.toml)
- `source`: [Adopted/kept list for the reference image: the 10-27 sheng MemoryMapLib source \(46 entries, DXE Heap 0x9E800000..0x9F000000 executable, RAM Bank 3 4 GiB window\), 4 GiB owned memory, dense RAMDisk placeholder, payload-side trust-cache fileset conversion, and the 10-27 sheng DarwinBoot rebuild \(PE 20,480 B / d41e71ad; the reference PE 22,016 B adds the unused RootPolicies sidecar\).](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/os-profiles/ios-16.5-20F66/REFERENCE-ADOPTION.md)

## Firmware and boot {#firmware}

`implemented`

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium OnePlus platform package built as the firmware volume; the FD base and size come from Resources/Configs/instantnoodlep.toml \(0x9E400000, 4 MiB\).
- Official iOS 16.5 \(20F66\) IPSW trust caches and the OS and SystemOS APFS volume identities.

### Configuration {#firmware-configuration}

- firmware.dsc and firmware.fd point at the instantnoodlepPkg paths; firmware.packages lists the Mu-Silicium OnePlus roots and the Silicium-ACPI OnePlus entries.
- bootimg.image uses header version 2 with dtb\_in\_header = true, dtb\_offset 0x1f00000, pagesize 4096 and cmdline console=ttyMSM0,115200n8 androidboot.hardware=qcom, because this ABL only starts a v2 image whose DT sits in the dtb field.
- profile.toml pins trust\_cache\_sha256 to the 096-04088-077 OS cache and the 096-04666-078 SystemOS cryptex cache.

### Procedure {#firmware-procedure}

- ./unixnu build firmware --uefi ../uefi-instantnoodlep
- ./unixnu bootimg --uefi ../uefi-instantnoodlep --dtb /tmp/board.dtb

### Development findings {#firmware-findings}

- The board needs no vendor DXE driver: SimpleFbDxe draws into the ABL framebuffer and the ported key driver reads the PMIC keys, so the firmware volume is built from the Mu-Silicium platform package only.
- The trust caches are IMG4 containers; the payload takes the raw trst bytes. The OS cache hashes to df0f60fd... and the SystemOS cache to 501fa23c... after the IMG4 wrapper is stripped.
- The splash reservation cont\_splash\_region is 0x9c000000+0x2300000; the firmware must preserve it or the panel loses the ABL splash before DarwinBoot draws.

### Completion criteria {#firmware-completion}

- The firmware volume builds at FD base 0x9E400000 with the documented reservations intact.
- boot.img carries the device tree in the header dtb field and is accepted by fastboot boot.

### Current limits {#firmware-limits}

- The firmware is assembled from the external Mu-Silicium checkout; this repository only pins the paths and the boot image layout.
- The current 8 GiB seed path has not been booted again since the seed was rebuilt.

### Next action {#firmware-next_action}

- Rebuild the firmware volume from a clean Mu-Silicium checkout and record the FD hash in this area.

### Evidence {#firmware-evidence}

- `source`: [Extracted firmware inputs, versions and hashes; extracted files live outside the repository.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/proprietary-files.txt)
- `source`: [Profile pins the OS root volume UUID, the prelink kernelcache hash and the two trust-cache hashes.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/os-profiles/ios-16.5-20F66/profile.toml)

## CPU and interrupts {#cpu}

`implemented`

### Hardware and dependencies {#cpu-inputs}

- Eight SM8250 cores from the shared sm8250.dtsi: four Kryo Silver and four Kryo Gold, with the 19.2 MHz architected timer.
- PSCI conduit smc, declared once for the SoC and used for secondary-core startup.

### Configuration {#cpu-configuration}

- dts/instantnoodlep.dts includes sm8250.dtsi and keeps the SM8250 CPU nodes; the board adds no CPU overrides.
- \[payload.adt\] psci\_method = smc and chip\_id = 164 \(0x164, SM8250 SoC ID read from /sys/devices/soc0/soc\_id\).

### Procedure {#cpu-procedure}

- dtc -I dts -O dtb dts/instantnoodlep.dts -o /tmp/board.dtb

### Development findings {#cpu-findings}

- The stock DT reports eight CPUs; the first UniXNU bring-up ran on the same numbering, so the payload keeps the SoC numbering instead of renumbering.
- The timer runs at 19.2 MHz on kona; a wrong frequency shows up as a timer calibration failure before userland starts.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and the timer and IPI path handles interrupts on each core.

### Current limits {#cpu-limits}

- CPU frequency scaling and idle states are not implemented; all cores run at their boot frequency.

### Next action {#cpu-next_action}

- Select a CpuFreq component for kona and record the OPP table before enabling scaling.

### Evidence {#cpu-evidence}

- `source`: [Board DT includes sm8250.dtsi, keeps the eight CPU nodes and sets the SM8250 PSCI and SMEM descriptions.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/dts/instantnoodlep.dts)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- 8 GiB DRAM described by the phone's own DT as three windows.
- Reserved-memory carveouts measured from the live device tree: hyp, xbl\_aop, kboot\_uboot\_logmem, smem, removed\_region, the camera, wlan, ipa, gpu, npu, video, cvp, cdsp, slpi, adsp and spss PIL regions, cdsp\_secure\_heap, cont\_splash\_region, disp\_rdump\_region, dfps\_data\_region and ramoops.

### Configuration {#memory-configuration}

- memory@80000000 keeps reg = &lt;0x0 0x80000000 0x0 0x3bb00000&gt;, &lt;0x1 0x80000000 0x1 0x00000000&gt;, &lt;0x0 0xc0000000 0x0 0xc0000000&gt;.
- \[payload.adt\] owned\_memory\_size = 0x100000000 gives DarwinBoot the reference 4 GiB contiguous window at RAM bank 3 \(0x180000000..0x280000000, the second memory node 0x180000000+0x100000000\); the old 0x10000000 \(256 MiB\) window inside 0xA0000000..0xB0000000 is gone, and without a window DarwinBoot refuses the handoff with Out of Resources.

### Procedure {#memory-procedure}

- dtc -I dts -O dtb dts/instantnoodlep.dts -o /tmp/board.dtb

### Development findings {#memory-findings}

- The three memory windows are deliberate: the phone's DT leaves holes at 0x80000000 and 0xc0000000, and flattening them makes DarwinBoot map memory it must not touch.
- ramoops at 0xb0000000+0x400000 lies outside the 4 GiB handoff window \(0x180000000..0x280000000\), so growing owned\_memory\_size to the reference 4 GiB no longer collides with the panic log; only the old 256 MiB window sat next to it.
- The dynamic shared-dma-pool regions \(adsp, sdsp, cdsp, mem\_dump, sp, user\_contig, qseecom, qseecom\_ta, secure\_display, cnss\_wlan, mailbox\) carry size and alignment only, so the loader must allocate them inside the remaining memory.

### Completion criteria {#memory-completion}

- Every reserved region is accounted for and each DMA-capable block receives memory with the documented cache policy.

### Current limits {#memory-limits}

- apps\_smmu is not owned by XNU: no SMMU node is ported and the payload relies on the firmware identity mappings. UFS needs no stream translation \(physical DMA, no mapping for stream 0x60\); only the optional native-ufs-smmu=1 takeover writes a bypass context, and display SMMU ownership is not implemented.

### Next action {#memory-next_action}

- Port the kona SMMU nodes only if display or another translating master needs one, and record the stream IDs; UFS keeps physical DMA unless native-ufs-smmu=1 is measured.

### Evidence {#memory-evidence}

- `source`: [Memory windows, reserved regions, splash and ramoops reservations and the dynamic dma-pool definitions.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/dts/instantnoodlep.dts)

## Storage and root {#storage}

`implemented`

Components: `KonaUfs`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8250 UFS host controller and PHY \(ufshc, ufsphy\) behind the kona GCC clocks, with the device's own GPT as the root layout. The 2026-10-17 hardware read found apps\_smmu sCR0 faulting unmatched streams and no stream-match entry for UFS stream ID 0x60, so the default path uses physical DMA.
- First-install APFS Data seed built from the 20F66 OS image; it binds the APFS volume UUID into the kernel configuration.

### Configuration {#storage-configuration}

- dts/instantnoodlep.dts enables &amp;ufshc and &amp;ufsphy and keeps the stock kona UFS description.
- \[userdata\] first\_lba = 4133800, last\_lba = 30513146, lba\_bytes = 4096 from the device main GPT; \[payload.adt\] root\_match\_volume\_uuid = 97a3eb1a-5218-4936-bc85-9574ec2c8cc9 is the 20F66 OS volume.

### Procedure {#storage-procedure}

- sudo python3 scripts/prepare-data-seed-ci.py --unixnu ../UniXNU --gib 8 --output data.dbr
- scripts/package.sh --os ios-16.5-20F66 --uefi ../uefi-instantnoodlep --data-ramdisk /opt/in2020/payload/data.dbr

### Development findings {#storage-findings}

- The delivered seed is an 8 GiB APFS container \(container\_bytes 8589934592\) packed into 1,032,320 bytes; its APFS volume UUID is EBCC2299-B76F-4E2A-ADE4-0A4D30D5180F, so a kernel built for another seed volume refuses it.
- Persistence is tied to the seed content identity, not the UUID alone: keep the original data.dbr and pass it to every payload build. Regenerating it with init-data or from the same IPSW produces a different volume and does not replace the installation.
- The earlier 100 GiB seed stays local as /opt/in2020/payload/data.dbr.100g.bak \(1,060,992 bytes\) and is not delivered; only the 8 GiB seed is installation state for this milestone.
- Offsite copy: release tag seed-ios-16.5-20F66-8gib in zhangp996/UniXNU-instantnoodlep keeps data.dbr \(sha256 58456fb4fa80aacc64234a26f26d7608f8e6e3efa6961d181ef0ac3c1ddb1663\), data.dbr.json and seed.log as draft release assets, unpublished so the platform seed does not become public; a fresh download re-hashes to the same sha256.
- The local copy is /opt/in2020/payload/data.dbr \(1,032,320 bytes, sha256 58456fb4fa80aacc64234a26f26d7608f8e6e3efa6961d181ef0ac3c1ddb1663\) next to data.dbr.json, which records volume\_uuid, data\_gib 8, os\_image\_sha256 and the preserved watchdogd disable.
- UFS reads on this image are NOT authenticated: drivers/KonaUfs/UfsVrStub.c:24 vr\_open, :32 vr\_open\_header and :40 vr\_verify\_block return 0 without checking the image, key or block, and scripts/build-ufs-vr-stub.py builds that file into build/ufs-vr-stub/libUfsVrStub.a, which scripts/build-xnu-4k-baseline.sh:748-751 force-loads whenever XNU\_NATIVE\_UFS=1. The 10-27 reference links the real VerifiedRoot probe instead; this board has no signed owner-root policy, so the stub is bring-up only and must not ship for an owner-root build.
- VerifiedRoot is selected in board.toml but contributes no code here: its archive build/verified-root-xnu/libVerifiedRootProbe.a links only with XNU\_VERIFIED\_ROOT\_PROBE=1 \(build-xnu-4k-baseline.sh:866-869\) and configs/instantnoodlep\_defconfig does not set it, so the stub is the sole definition of the vr\_\* symbols. Enabling the real probe while the stub is still force-loaded gives duplicate strong definitions; the stub and its weak helpers must be removed or gated on the opposite switch first.
- The weak boot\_progress\_poll in drivers/KonaUfs/UfsVrStub.c:49 masks a missing provider: NativeUfs.cpp:49 declares it weak and :2799 calls it behind a NULL guard, but a force-loaded weak definition is always non-NULL, so dropping zzz-boot-progress.patch \(which supplies the strong boot\_progress\_poll\) still links and silently polls nothing; the external archive branch at build-xnu-4k-baseline.sh:890-893 is also skipped silently. Delete the weak definition so the link fails instead.
- UFS SMMU ownership: the default path is not translated. The 2026-10-17 hardware read found apps\_smmu sCR0 with unmatched streams faulting and no stream-match entry for the UFS host \(ID 0x60\), and the ufshc node carries no iommus property, so DMA addresses are physical. The optional native-ufs-smmu=1 takeover in NativeUfs.cpp:406-448 plans a bypass context for stream 0x60 in SmmuTakeover.h \(stage 1 off, CBAR S1\_TRANS\_S2\_BYPASS, VA64=1, top reserved bank first\) but is off by default, so the firmware keeps SMMU ownership. NativeUfs.cpp:301-303 still carries an earlier comment that claims iommus = &lt;&amp;apps\_smmu 0x60 0x0&gt; in the board DT; it predates the 2026-10-17 read and contradicts :406-410, which is the operative one \(neither dts/instantnoodlep.dts nor the SM8250 dtsi in this repository has an iommus property\).

### Completion criteria {#storage-completion}

- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot inside the allocated Data region.
- The seed used for a build matches the kernel's bound UUID, and the offsite copy still hashes to the recorded sha256.

### Current limits {#storage-limits}

- The UFS driver and its optional SMMU takeover live in the KonaUfs component of this repository \(plus the external sm8250 feed\), not in the upstream catalog.
- UFS reads are unauthenticated \(UfsVrStub.c\) and the Image4 manifest inputs are placeholders; do not ship this image to an owner-root device.
- The UFS SMMU takeover is off by default and the firmware SMMU state is not owned or restored.

### Next action {#storage-next_action}

- Boot the current 8 GiB seed once and record the Data mount and a reboot-persistence check on the device.
- Push the local KonaUfs bring-up commits, then re-pin components.toml KonaUfs to a published 40-character commit that contains UfsVrStub.c.
- Enable XNU\_VERIFIED\_ROOT\_PROBE with a signed owner-root policy, remove UfsVrStub.c and the weak helper definitions, and record a corrupted-block rejection.

### Evidence {#storage-evidence}

- `source`: [Seed provenance: 8 GiB APFS container from the 20F66 OS image, volume UUID, GPT geometry and the rule to keep the delivered file.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/os-profiles/ios-16.5-20F66/PAYLOAD-INPUTS.md)
- `source`: [UFS host and PHY enabled with the stock kona description.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/dts/instantnoodlep.dts)
- `source`: [Security posture for the AMFI, VerifiedRoot and Image4 items: route A/B for the AMFI PMGR panic, the unauthenticated UFS stub and its symbol/weak-symbol analysis, and the placeholder manifest inputs with the owner-root replacement path.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/docs/security-bringup.md)
- `source`: [Bring-up stub: vr\_open, vr\_open\_header and vr\_verify\_block return 0 without verifying, and it defines weak boot\_progress\_poll and sheng\_pmgr\_run.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/drivers/KonaUfs/UfsVrStub.c)
- `source`: [Offsite draft release asset data.dbr: 1,032,320 bytes, API digest sha256:58456fb4fa80aacc64234a26f26d7608f8e6e3efa6961d181ef0ac3c1ddb1663.](https://github.com/zhangp996/UniXNU-instantnoodlep/releases/tag/seed-ios-16.5-20F66-8gib)

## Display {#display}

`implemented`

### Hardware and dependencies {#display-inputs}

- Samsung AMS678UW01 panel, 1440x3168 native, driven through DSI0; the firmware scans out at 1080x2376 and scales.
- ABL splash reserved at cont\_splash\_region 0x9c000000+0x2300000.

### Configuration {#display-configuration}

- dts/instantnoodlep.dts enables &amp;mdss, &amp;dsi\_ctrl0, &amp;dsi\_phy0 and &amp;tlmm.
- board.description records the 1440x3168 panel and the 1080x2376 firmware scanout.

### Procedure {#display-procedure}

- ./unixnu bootimg --dtb /tmp/board.dtb and boot the resulting boot.img

### Development findings {#display-findings}

- The framebuffer the firmware publishes is 1080x2376, not the native 1440x3168, because the ABL configures the panel at that mode; software must not assume the native size.
- The splash region must stay no-map so the firmware can hand the splash buffer to the OS without the kernel reusing it.

### Completion criteria {#display-completion}

- A known frame appears at the correct geometry and colors, then userland presentation and backlight control work.

### Current limits {#display-limits}

- No board display driver is selected; presentation is limited to the firmware framebuffer.

### Next action {#display-next_action}

- Select the display component and port the AMS678UW01 DSI panel power and timing.

### Evidence {#display-evidence}

- `source`: [mdss, DSI0 and DSI PHY enabled, tlmm enabled and the splash reservation kept no-map.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/dts/instantnoodlep.dts)
- `source`: [Board description fixes the panel model and the 1080x2376 firmware scanout.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/board.toml)

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Samsung S6SY791 touch controller on i2c\_touch at 0x48, IRQ TLMM 39, reset TLMM 38 active low.
- PMIC rails 2.8 V and 1.8 V are still referenced by phandle in the phone DT.

### Configuration {#input-configuration}

- dts/instantnoodlep.dts enables &amp;i2c\_touch and describes touchpanel@48 with the S6SY791 compatible and 17x38 TX/RX.

### Procedure {#input-procedure}

- Select an input component, add the driver package and rebuild the payload.

### Development findings {#input-findings}

- The touch node is ready in the DT, but no input component is selected, so nothing consumes it yet.
- The panel coordinates are 0x59f x 0xc60 \(1439x3168\), matching the native panel; the firmware framebuffer is 1080x2376, so the touch map must scale.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive and buttons produce HID reports.

### Current limits {#input-limits}

- No input driver is built; the touch controller and the key driver are pending.

### Next action {#input-next_action}

- Select the touch component, port S6SY791 init and record a touch log.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 650 GPU and GMU on SM8250; firmware blobs come from the OS and device image.

### Configuration {#gpu-configuration}

- dts/instantnoodlep.dts enables &amp;kgsl and &amp;gmu.

### Procedure {#gpu-procedure}

- Select the GPU component and build the Adreno firmware addon.

### Development findings {#gpu-findings}

- kgsl and gmu are enabled in the DT, but CONFIG\_XNU\_NATIVE\_ADRENO is unset and no GPU component is selected, so the node is unused.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping and fences are correct, a known image renders and Metal presents it.

### Current limits {#gpu-limits}

- No GPU driver or firmware addon is built in this revision.

### Next action {#gpu-next_action}

- Select the GPU component and record the GMU firmware version before enabling the addon.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- QCA6390 Wi-Fi half over PCIe0 \(cnss\) with wlan-en on TLMM 20 and the cnss\_wlan\_region dma pool.
- Bluetooth half of the same QCA6390 on UART with reset TLMM 21 and sw-ctrl TLMM 124.

### Configuration {#network-configuration}

- dts/instantnoodlep.dts enables &amp;pcie0, &amp;pcie2 and &amp;cnss and keeps the bt\_qca6390 node disabled.

### Procedure {#network-procedure}

- Select the network component, add the firmware and build the payload.

### Development findings {#network-findings}

- cnss is enabled and the WLAN firmware region is reserved, but no network component is selected, so no driver binds the PCIe device.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained traffic pass with the selected firmware.

### Current limits {#network-limits}

- No network driver or firmware is built; Bluetooth stays disabled.

### Next action {#network-next_action}

- Select the network component and record the QCA6390 firmware and board file inputs.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- SM8250 ADSP and the shared adsp, cdsp and sdsp dma pools from the phone DT.

### Configuration {#audio-configuration}

- dts/instantnoodlep.dts keeps the reserved-memory pools the DSP firmware needs.

### Procedure {#audio-procedure}

- Select the audio component and build the DSP firmware.

### Development findings {#audio-findings}

- The DSP carveouts are described, but no audio component is selected and no firmware service runs yet.

### Completion criteria {#audio-completion}

- Each declared route carries the selected format through playback or capture and handles start and stop.

### Current limits {#audio-limits}

- No audio driver, DSP firmware or codec route is built.

### Next action {#audio-next_action}

- Select the audio component and inventory the codec and speaker amplifiers.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PMIC rails for touch, UFS and panel are still described by phandles in the phone DT.
- Battery and charger are not ported.

### Configuration {#power-configuration}

- board.toml leaves power management to the firmware; the board DT carries no PMIC nodes yet.

### Procedure {#power-procedure}

- Port the PMIC nodes and select the power component.

### Development findings {#power-findings}

- The touch node cannot reference its 2.8 V and 1.8 V rails by name until the PMIC nodes are ported, which is the current blocker for input.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations and sleep and resume restore dependent peripherals.

### Current limits {#power-limits}

- No PMIC, battery or charger driver is built.

### Next action {#power-next_action}

- Port the kona PMIC nodes needed by touch and UFS and record the regulator names.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`implemented`

### Hardware and dependencies {#packaging-inputs}

- UniXNU checkout beside the device repository \(\[package\] unixnu = ../UniXNU\), the Mu-Silicium firmware checkout and the iOS 16.5 IPSW.
- The preserved 8 GiB Data seed as --data-ramdisk; the platform seed only through the UNIXNU\_UNIQUE\_CHIP\_ID repository secret.

### Configuration {#packaging-configuration}

- \[package.defconfig\] maps ios-16.5-20F66 to instantnoodlep\_defconfig; scripts/package.sh is the unmodified template that execs unixnu release.
- \[payload\] volume = IN2020, size\_mib = 128, tools = true, loader = firmware and the formal kernel\_args list in board.toml \(-v debug=0x14e boot-progress=1 -no\_slto\_panic kextlog=0xfff native-ufs-root=1 pmgr=2 qcom-usb-debug=1 kona-publish-reverse=1 build-tag=in2020\); configs/diagnostic.toml is the opt-in diagnostic overlay and is applied with --config, never by the formal packaging script; \[bootimg.image\] writes a v2 header with the DT in the dtb field, ramdisk\_offset 0x2400000 and dtb\_offset 0x1f00000.
- package.yml removes the seed dispatch input and maps both the validation step and the build step to secrets.UNIXNU\_UNIQUE\_CHIP\_ID only.

### Procedure {#packaging-procedure}

- Set the repository secret in Settings, Secrets and variables, Actions, New repository secret: UNIXNU\_UNIQUE\_CHIP\_ID = a6cefefc.
- Run the package workflow \(workflow\_dispatch, os = ios-16.5-20F66\), download the run's artifacts, then delete the run.
- scripts/package.sh --os ios-16.5-20F66 --uefi ../uefi-instantnoodlep --data-ramdisk /opt/in2020/payload/data.dbr

### Development findings {#packaging-findings}

- The delivered Data seed is the 8 GiB one: 1,032,320 bytes, sha256 58456fb4fa80aacc64234a26f26d7608f8e6e3efa6961d181ef0ac3c1ddb1663, APFS volume UUID EBCC2299-B76F-4E2A-ADE4-0A4D30D5180F. Pass it as --data-ramdisk on every build of this installation.
- Actions artifacts keep the images for one day and the data-seed workflow artifact for one day; neither is a backup. The seed is kept locally at /opt/in2020/payload/data.dbr and offsite under the seed-ios-16.5-20F66-8gib release in zhangp996/UniXNU-instantnoodlep.
- The platform seed must never be a workflow input: a workflow\_dispatch input is visible in the Actions UI and the run metadata, so package.yml now reads it only from secrets.UNIXNU\_UNIQUE\_CHIP\_ID and fails with a secret-setup message when it is missing or not 8 hex digits.
- A payload-only build must use a seed whose APFS volume UUID matches the kernel configuration; a mismatch fails the build and asks for a kernel rebuild.
- boot-refpre15.img \(2026-12-10, AMFI ConfigurationSettings branch patch\) skips the real AMFI No PMGR path: /opt/in2020/boot/boot-refpre15.img, 139,321,344 bytes, md5 c0a6fe0399c9f34a0cecd110c77b1d93, sha256 717657737715e6340285bb08c813bc892fa07fb01b845efbcae367238a4e774b. refpre14 patched the kmod-start trampoline \(0x4942784\) but the panic frames \(0x494e67c/0x4935918/0x49356fc\) show that trampoline is not on the executed path; the real fatal tail is 0x4935914 bl 0x494e640, which panics at ConfigurationSettings.cpp:152. The patch rewrites that word 0x9400634b to 0x17ffffd6 \(b 0x493586c, the enclosing function epilogue\), so the init returns and the panic branch never runs. The script is scripts/patch-amfi-skip-init.py \(verifies 0x9400634b, idempotent, prints the file offset\) and is wired through \[kernel.prelink\] patches in scripts/unixnu/kernel.py; in this round the prelink step kept reusing the previous candidate, so the shipped image applied the same one-word change to the final kernel.macho directly and the payload kernel was verified: kmod 0x19e7784=0xd61f0040 \(unchanged\), branch 0x19da914=0x17ffffd6. Patched kernel md5 2e0d83c4d4fb4b1431560f260c18d7b2, sha256 c19c55204b0a3c04073577a5666b20814c966606291ce40be54c6daff0d9fd66; components stay 30 and the string AMFI: No PMGR? is still present \(only the branch changed\).
- boot-refpre16.img \(2026-12-10, pure pipeline\) is the reproducibility fix: /opt/in2020/boot/boot-refpre16.img, 139,321,344 bytes, md5 0da125654ce9614fbada06e88177b06b, sha256 e9f78c45547c7b4ca74161881815a472b71f7ed849fe629b8dc3b82bc346f4b8. The earlier repeated e5f2c253 came from kernel.py resolving \[kernel.prelink\] patches against the assembled ctx.tree snapshot, whose copy of scripts/patch-amfi-skip-init.py was the old kmod-start version; prelink\_patch\_path now prefers ctx.device, and the prelink\_key records native/kernelcache/tool and patch-script sha256s in kernel.json. Two consecutive builds report prelink up to date, changing the script sha forces a rebuild with a different kernel, and a deleted output rebuilds the patched kernel \(payload kernel 0x19da914=0x17ffffd6\) through prelink, payload and bootimg only.
- boot-audit.img \(2026-12-10\) is marked reproducible=false. Artifact: /opt/in2020/boot/boot-audit.img, 139,321,344 bytes, sha256 2a7a5f42dfb6f392e413a4e826f8edc0548eab659f360599ae1902b1c6377057, md5 81fb2201b44db43cee470aa5c17bd846. It was packed while drivers/DarwinBoot still had unpushed local changes \(+199/-18 in DarwinBootPkg/Driver/DarwinBoot.c\); boot.json now records reproducible=false with reason "uncommitted changes in the build checkout: M drivers/DarwinBoot". The field is written by scripts/unixnu/bootimg.py source\_state\(\) \(UniXNU commit 97d413e2b8c5d91da226a13d0401c53616e7f4b0\), so a dirty checkout no longer produces an image that looks reproducible. Rebuild the image after the DarwinBoot window work lands and those changes are pushed, then let boot.json report reproducible=true.
- board.toml \[payload\] is the authoritative command line and the packaging area quotes its current 11 items verbatim; when the board adds or removes an argument, this area and the board.toml comment move together. The old 7-item list and the usbdbg1 build tag in this area were stale.
- While the AMFI init patch and the unauthenticated UFS reads are in the image, the boot/payload report must carry security\_bypass=true and every artifact record must say so. boot.json and payload.json do not emit the field yet, so adding it is a build-script change tracked in next\_action, not part of this record-only round.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, the payload carries the declared inputs, and boot.img matches the v2 bootloader format.

### Current limits {#packaging-limits}

- The full package build needs the macOS toolchain \(Xcode, ldid, aea, ipsw\); this Linux review machine cannot run it.
- boot.json and payload.json have no security\_bypass field yet; until they do, this record and docs/security-bringup.md are the only places that state the bypass.

### Next action {#packaging-next_action}

- Run the package workflow once with the secret set and record the manifest and artifact hashes.
- Add security\_bypass=true to boot.json and payload.json \(sourced from the AMFI patch, UfsVrStub and the placeholder Image4 manifest\) and copy it into the manifest.

### Evidence {#packaging-evidence}

- `source`: [Unmodified template: resolves UniXNU from board.toml and execs unixnu release with the fixed deps, preflight, patches, build, pack and verify steps.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/scripts/package.sh)
- `source`: [macOS packaging workflow: seed read only from the repository secret, one-day artifact retention, SoC source checked out beside the device repository.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/.github/workflows/package.yml)
- `source`: [Seed-only workflow that rebuilds the first-install Data seed without a kernel and uploads it with one-day retention.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/.github/workflows/data-seed.yml)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- macOS runner with hdiutil and lzfse, the iOS 16.5 IPSW and the UniXNU checkout; Linux review host with Python 3.11 or newer.

### Configuration {#diagnostics-configuration}

- Formal boot arguments \(board.toml \[payload\] kernel\_args, the only set a formal payload carries\): -v debug=0x14e boot-progress=1 -no\_slto\_panic kextlog=0xfff native-ufs-root=1 pmgr=2 qcom-usb-debug=1 kona-publish-reverse=1 build-tag=in2020. pmgr=2 is required by the payload guard for a native UFS root \(scripts/unixnu/payload.py check\_native\_root\), which also checks that the kernel exports \_sheng\_pmgr\_run. boot-progress is inert on this line because zzz-boot-progress is not part of the device series here.
- Diagnostic boot arguments \(configs/diagnostic.toml \[build\] kernel\_args, applied only with --config\): boot-progress=2 build-tag=diag amfi\_get\_out\_of\_my\_way=1 kona-allow-unverified=1 kona-cs-attach-nocheck=1 cs\_debug=1. Diagnostic build switch: UNIXNU\_DIAGNOSTIC\_AMFI=1 adds \[kernel.prelink\] diagnostic\_patches \(the AMFI ConfigurationSettings one-word epilogue patch\) to the prelink. The rootauth and CS-attach bypass patches are not on this line and stay on the UFS bring-up branch.
- data-seed.yml mounts the IPSW OS volume, copies its initial private/var with ownership, applies the CoreAnimation preferences, grows the container to the requested GiB and packs data.dbr with a JSON sidecar.

### Procedure {#diagnostics-procedure}

- sudo python3 scripts/prepare-data-seed-ci.py --unixnu ../UniXNU --gib 8 --output data.dbr
- python3 scripts/porting-record.py check --device . --base origin/main

### Development findings {#diagnostics-findings}

- Diagnostic/production boundary \(2026-12-11\): the formal payload has no safety-policy switch. amfi\_get\_out\_of\_my\_way=1 and cs\_debug=1 are AMFI/code-signing diagnostics in configs/diagnostic.toml; the AMFI ConfigurationSettings skip is a build switch \(UNIXNU\_DIAGNOSTIC\_AMFI=1\) and is not applied to a formal prelink. On this clean line there is no rootauth or CS-attach bypass to gate: those patches \(zzz-rootauth-bypass, zzz-map-track\) belong to the UFS bring-up branch, where they are gated by kona-allow-unverified=1 and kona-cs-attach-nocheck=1 and must land through a PR once the UFS mainline settles.
- 4 KiB PGZ alignment item: pgz-aligned-validation is not applicable to xnu-8796.121.2. The pristine 8796 tree has the PGZ machinery \(pgz\_slots TUNABLE at osfmk/kern/zalloc.c:717, \_\_pgz\_decode at :5296\) but the free path already unprotects the guard address before the page-mask check \(\_\_zcache\_mark\_invalid calls pgz\_unprotect, then computes offs at osfmk/kern/zalloc.c:5809-5829\); the 10063 zone\_id\_require\_aligned entry point does not exist in 8796. The opt-in XNU\_ZONE\_PGZ\_ALIGNMENT\_PROBE block references that 10063 helper, so it is dead code by default and would need the helper backported before it could be enabled.
- Output layout deviation: this port keeps the boot images in /opt/in2020/boot/ and builds the EDK II package in /opt/in2020/uefi-build/, so out/&lt;device&gt;/&lt;os&gt;/&lt;config&gt;/boot/ and package/ are absent. The out tree still holds .config, tree/, logs/, kernel/, payload/, userdata/, runtime/ and device-tree/ as documented; evidence entries must name the real boot/package paths instead of assuming the documented layout.
- prepare-data-seed-ci.py writes data.dbr and data.dbr.json; the JSON records bytes, sha256, volume\_uuid, data\_gib, os\_image\_sha256 and launchd\_disabled so two copies can be compared without unpacking the seed.
- The seed build disables com.apple.watchdogd in the seed launchd database; without it the first boot resets before the bring-up shell can run.
- The delivered JSON shows encoded\_bytes 1032320 and encoded\_sha256 58456fb4fa80aacc64234a26f26d7608f8e6e3efa6961d181ef0ac3c1ddb1663 for container\_bytes 8589934592, so the 8 GiB seed is the packed form and its uncompressed container is 8 GiB.
- The offsite draft release in zhangp996/UniXNU-instantnoodlep was downloaded again after upload and re-hashed to 58456fb4fa80aacc64234a26f26d7608f8e6e3efa6961d181ef0ac3c1ddb1663; the release API also reports digest sha256:58456fb4fa80aacc64234a26f26d7608f8e6e3efa6961d181ef0ac3c1ddb1663, so the backup is intact.
- The Device documentation failure was reproduced locally with the checker and an explicit base: the template identity failed before any ownership check, which is why all four pushes reported the same error.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source and image revision and an accessible result.

### Current limits {#diagnostics-limits}

- The seed workflow runs only on macOS because it calls hdiutil; it cannot be reproduced on this Linux host.

### Next action {#diagnostics-next_action}

- Re-verify the offsite digest after the release is published and add the download command to the release notes.

### Evidence {#diagnostics-evidence}

- `source`: [Seed builder: mounts the OS image, copies private/var with owners, grows the APFS container, disables watchdogd and writes data.dbr plus JSON.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/scripts/prepare-data-seed-ci.py)
- `source`: [Documents the delivered 8 GiB seed, its JSON metadata fields and the rule that an artifact or cache is not a backup.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/os-profiles/ios-16.5-20F66/PAYLOAD-INPUTS.md)
- `source`: [Offsite draft release with data.dbr, data.dbr.json and seed.log; asset digest sha256:58456fb4fa80aacc64234a26f26d7608f8e6e3efa6961d181ef0ac3c1ddb1663.](https://github.com/zhangp996/UniXNU-instantnoodlep/releases/tag/seed-ios-16.5-20F66-8gib)

## usb-debug {#usb-debug}

`implemented`

Components: `QcomXnuUsbDebug`.

### Hardware and dependencies {#usb-debug-inputs}

- QcomXnuUsbDebug \(https://github.com/FFT-infra/QcomXnuUsbDebug\) vendored into the UniXNU checkout as drivers/QcomXnuUsbDebug at commit ab6e3635c4b915c248e04fc042ffaea28026b207; the upstream repository is not published as a lockable module yet.
- This board device tree \(data/dt\), extracted from the running Android: ssusb@a600000 reg 0xa600000+0x100000 with dwc3@a600000 reg 0xd93c, apps-smmu@15000000 reg 0x15000000+0x100000 and TCU 0x15182000, qcom,gcc@100000 reg 0x100000+0x1f0000, iommus &lt;&amp;apps\_smmu 0x0 0x0&gt;, qcom,iommu-dma-addr-pool 0x90000000+0x60000000, hsphy@88e3000 \(QUSB2 femto\), ssphy@88e8000 \(QMP\), core\_reset = GCC reset 34.
- The running kernel reports /sys/class/udc/a600000.dwc3 configured high-speed, so the controller already runs in DEVICE mode before the ported kernel boots.
- XNU source xnu-8796.121.2 \(c54f35ca\); the module patches were written for 8796.141.3 \(1b191cb5\) and apply unchanged.

### Configuration {#usb-debug-configuration}

- board.toml \[components\] include adds QcomXnuUsbDebug, and \[os\_overrides."ios-16.5-20F66".kernel\] archives repeats the arch list with component:QcomXnuUsbDebug because a profile archives list replaces, not extends, the arch one.
- configs/instantnoodlep\_defconfig sets CONFIG\_XNU\_QCOM\_USB\_DEBUG=y; CONFIG\_XNU\_&lt;NAME&gt; becomes XNU\_&lt;NAME&gt; for scripts/build-xnu-4k-baseline.sh, which adds -DXNU\_QCOM\_USB\_DEBUG and the module include directory to each of the six patched units' .o\_CFLAGS\_ADD \(the kernel make reads per-file flags, not the global CFLAGS\_EXTRA\), force\_loads the archive, and drops the six patched objects plus the unstripped kernel when the selection changes.
- patches/xnu/series selects component:QcomXnuUsbDebug/patches/darwin22/0001-qcom-usb-debug-console.patch and 0002-qcom-usb-debug-worker.patch so the patches live once, with the module, and stay last in the series.
- board.toml \[payload\] kernel\_args adds qcom-usb-debug=1; build-tag is in2020 in the formal line and diag in configs/diagnostic.toml, and qcom-usb-ctl=1 stays out of the first image so one flash answers one question.

### Procedure {#usb-debug-procedure}

- scripts/package.sh --os ios-16.5-20F66 --uefi ../uefi-instantnoodlep --data-ramdisk &lt;seed&gt; --unique-chip-id &lt;seed-8-hex&gt;
- python3 -B drivers/QcomXnuUsbDebug/scripts/collect-xnu-usb.py --serial QcomXnuUsbDebug --output &lt;new dir&gt; --wait 120 --seconds 0 --no-marker --control-socket
- fastboot boot boot-usbdbg.img, then read the collector log and the panic screen line.

### Development findings {#usb-debug-findings}

- The six patched XNU units compile with XNU\_QCOM\_USB\_DEBUG=1 and =0 against this tree's own compile records, and both patches pass git apply --check on the patched 8796.121.2 tree with no rebase edit; the 8796.121.2 and 8796.141.3 contexts of those six files are identical.
- The module archive imports two consumer symbols that do not exist on a board without the BootProgress/BootReset components: boot\_progress\_persist and boot\_reset\_bootloader. weak\_import does not satisfy this kernel link, so the vendored copy gains XNU\_QCOM\_USB\_DEBUG\_BOOT\_PROGRESS \(default 0\) around the panel rows and the IMEM reset path, and scripts/build-qcom-usb-debug.py passes it from XNU\_BOOT\_PROGRESS.
- The upstream SM8250 profile had never been compiled by tests/check.py: its matrix only had SM8550 and a relocated variant, and tests/test\_inspect.c hard-codes CFG\_GDSCR bit 16, which the kona GDSC does not use. The vendored copy adds the sm8250 profile to the matrix and makes the fixture model the profile's power bit; 38 host checks pass, including the sm8250 inspect, the native control handler and the C-reply -&gt; Unix socket -&gt; PNG CLI test.
- The module needs firmware USB state: power, five USB clocks, HS PHY and DEVICE role. This FD keeps every vendor USB DXE commented out \(DXE.inc\), so the first image asks whether the ABL fastboot gadget survives into XNU; the module answers with one status line on the panic screen.
- The archive is built with llvm-ar -D over the same object set, so a rebuild from unchanged sources keeps the same sha256; the Apple ar shim of the Linux toolchain does not accept -D and is only a fallback.

### Completion criteria {#usb-debug-completion}

- A host collector run with a real USB enumeration, the first console bytes and the QCOM USB WORKER active line, recorded with the image md5 and the module archive sha256.

### Current limits {#usb-debug-limits}

- Nothing was flashed in this change: enumeration, CDC throughput, log completeness, panic drain and the two-way control channel are unverified.
- The five GCC CBCR offsets and the QSCRATCH HS PHY CTRL offset come from the upstream kona clock and dwc3-qcom drivers, not from a board read; no hardware value is recorded for them.
- The module does not implement SM8250 cold-start \(GDSC/clock/BCR/QUSB2 PHY PLL programming\); if the ABL tears USB down before handoff, the next step is the vendor USB DXE set or an in-kernel cold start, not a parameter change.

### Next action {#usb-debug-next_action}

- Flash boot-usbdbg.img over fastboot boot, run the collector, and record whether the device enumerates as 1209:316d / QcomXnuUsbDebug and whether QCOM USB WORKER active appears.
- If the status line reports REFUSED, enable the minimal vendor USB DXE set on a separate branch and record the 900E result before changing the kernel side.

### Evidence {#usb-debug-evidence}

- `source`: [Port plan: SM8250 resource table from data/dt, SM8250-vs-SM8550 difference table, patch status, firmware a/b decision and risks, image composition.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/docs/usb-debug.md)
- `source`: [SM8250 kona profile with a source for every value and the legacy-GDSC difference recorded.](https://github.com/zhangp996/UniXNU/blob/c1116b9b43e7239fdbfa17ae30d144a33905d80b/drivers/QcomXnuUsbDebug/soc/Sm8250.h)
- `source`: [38 module host checks pass: generic DWC3, SMMUv2 domain, buffers, control, screenshot, sm8250/sm8550/relocated matrix, freestanding ELF/COFF crossings.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/docs/evidence/usb-debug/check-report.json)
- `source`: [Module archive: five objects, source sha256, exports qcom\_usb\_debug\_\*, no consumer BootProgress imports.](https://github.com/zhangp996/UniXNU-instantnoodlep/blob/a234b1c237dcbd916a4bcecbeb9475473ea612ab/docs/evidence/usb-debug/build-report.json)

</div>
