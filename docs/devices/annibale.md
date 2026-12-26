# REDMI K90 \(annibale, SM8750, Adreno 830\) UniXNU bring-up targeting iOS 27.2.1 \(24B156\); repository scaffold, not bootable yet

[AnnibaleK90-RunIOS/UniXNU-annibale](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale)

<div v-pre>

REDMI K90 \(annibale, SM8750, Adreno 830\) UniXNU port. Default profile is iOS 27.2.1 \(24B156, iPhone18,2/V54AP\), 4 KiB CPU page tables. Kernel reaches arm\_init; early-boot panic work and driver bring-up are in progress.

Source record: [porting.toml](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/425c68930035a45b4ee455e0911afb224fc49115/porting.toml), `425c68930035a45b4ee455e0911afb224fc49115`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `planned` |
| [CPU and interrupts](#cpu) | `planned` |
| [Memory and DMA](#memory) | `planned` |
| [Storage and root](#storage) | `planned` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `planned` |
| [Diagnostics](#diagnostics) | `planned` |

## Configuration {#configuration}

`planned`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Use iOS 27.2.1 \(24B156\) iPhone18,2/V54AP as the OS target \(profile in os-profiles/\).
- K90 EL2 restricts EL1 to 4 KiB stage-1 tables; keep CONFIG\_XNU\_ARM64\_16K\_PAGES=n and CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE=y.
- Carry the XnuPrelink 24B156 reviewed fileset map and strict prelink roots from the OS profile.

### Configuration {#configuration-configuration}

- board.toml now names annibale/SM8750, pins soc\_source sm8750, selects the baseline components, and reserves a device patch series.
- configs/annibale\_defconfig and configs/annibale\_4k\_defconfig are template copies pending board review.

### Procedure {#configuration-procedure}

- Run ./unixnu defconfig annibale\_defconfig -D ../UniXNU-annibale, then ./unixnu fetch and ./unixnu status --json from a UniXNU checkout.

### Development findings {#configuration-findings}

- Repository created from the UniXNU example device template; no K90 hardware values have been verified against the UniXNU profile yet.
- Host: ./unixnu defconfig/fetch/status/tree succeed with UniXNU 6a8a363; unixnu.lock pins sm8750 feaa135d and the shared sources; porting-record check passes \(13 areas\).
- board.toml \[firmware\] now lists the Mu-Silicium submodules needed for the firmware build.
- Host: firmware.defines \(DEVICE\_MODEL=0, ENABLE\_SECUREBOOT=0\) and the Binaries/annibale preflight were added; ./unixnu build firmware now produces the 3 MiB SILICIUM\_UEFI.fd.
- Organization renamed to AnnibaleK90-RunIOS; repository URLs were updated in board.toml, README and AGENTS.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.
- 2026-12-23: kernel config now includes soc:configs/sm8750.config and disables CONFIG\_XNU\_NATIVE\_ADRENO and CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY until their components are selected.
- 2026-12-23: K90 board patches: patches/xnu/annibale-smp.patch keeps the SM8750 MPIDR Aff1/Aff2 mapping, HAS\_CLUSTER/NO\_CPU\_OVRD and single-pset Clutch; patches/xnu/soc-series applies only sheng-platform-power.patch because sm8750-smp.patch conflicts with the current arm64 Aff2 patch; the Linux host clang needs patches/toolchain/clang-ptrauth-auth-null.patch \(four-argument \_\_ptrauth\) and unifdef 2.12+ \(2.10 rejects bsd/net/pfvar.h\).
- 2026-12-23: host build reaches a flashable-trial image: kernel.macho 95,092,736 B sha256 aa1e8588..., package UniXNU.efi, payload.img 92 MiB sha256 db9dc6f9..., boot.img 31,612,928 B sha256 f62a3972... with UEFI FD 4ad875e2... and DTB b30f254e...; runtime layer disabled \(no Data seed/trust cache\), prelink is allow-missing \(481 unresolved, 2378 stubbed sites in policies/bringup-prelink-policy.json\), hardware\_tested=false.
- 2026-12-23: payload.adt owned\_memory\_size lowered from 0x340000000 \(13 GiB\) to 0x300000000 \(12 GiB\) after DarwinBoot returned EFI\_OUT\_OF\_RESOURCES in AllocateWindow; the 32 MiB kernel-base alignment offset left the 13 GiB window short of the measured free run. Boot image rebuilt with sha256 5b7c4902...
- 2026-12-23: with payload.adt owned\_memory\_size=0x80000000 \(2 GiB\) DarwinBoot reaches 'Exiting boot services' and hands off to XNU; the firmware also carries the SPMI PMIC keypad \(PWR=Enter, VOL+=Up, VOL-=Down\) so the UniXNU menu and Tools are operable.
- 2026-12-23: payload.screen enabled via payload.panic\_screen=true \(entry probe patched with patch-xnu-entry-probe.py --panic-screen --no-reset\); boot.img sha256 312fa4f3... built with LLVM 19 llvm-nm and the fixed seal-source-crypto-kernel kernel-args argument.
- 2026-12-24: switched the CPU page size to 4 KiB after 16 KiB kernels stalled immediately after SCTLR\_EL1.M; the working HackiOS K90 kernel builds 4K TCR granules \(T0SZ=T1SZ=26, TG0=TG1=4K\). 4K UniXNU reaches arm\_init and then panics at the prelinked corecrypto kmod\_info.start PAC check \(PAC failure from kernel with IA key branching to x8 at \_source\_corecrypto14\_bootstrap+0x84\). The 4K prelink adds four allowed stub sites to policies/bringup-prelink-policy.json.
- 2026-12-24: target switched from iPadOS 27.0.1 \(24A446\) to iOS 27.2.1 \(24B156, iPhone18,2/V54AP\). os-profiles/ios-27.2.1-24B156 is carried in this device repository; board.toml uses os:configs/ios.config, payload.adt.chip\_id=0x8150 and payload.runtime.build=24B156. XnuPrelink now carries the reviewed 24B156 fileset fixture and conservative matcher \(strict, no --allow-missing\); the 24A446 regression policy is no longer applied to this target.
- 2026-12-24: iOS 27.2.1 kernel builds after fixing the bootstrap pass for source-corecrypto \(prng\_random.o omits the source provider in XNU\_BOOTSTRAP=1 and is rebuilt in the real pass\); XnuPrelink 24B156 gained --page-size support. Prelink still reports 668 unresolved kext-facing references, so the device board overrides the profile extra\_args with --allow-missing for the bring-up image: boot.img 31,141,888 bytes sha256 d948e8d3bc7365a0d4d91fb9d4918c91823317d0534bd7db935f5ff9d73fcb6c.
- 2026-12-24: iOS 27.2.1 bring-up runs with 4 KiB CPU pages; XnuPrelink's 24B156 fixture now carries reviewed identities for \_PE\_parse\_boot\_argn, \_IOMalloc, \_IOFree and \_lck\_mtx\_alloc\_init, leaving no stubbed kernel imports in com.apple.kec.corecrypto. Prelink is still allow-missing \(559 unresolved kext-facing references\); device runs reach early-boot fileset panics while the reviewed map is extended.
- 2026-12-24: board.toml payload.kernel\_args now passes use\_contiguous\_hint=0. With 4 KiB CPU pages and native-4k-block-split.patch, arm\_vm\_prot\_finalize\(\) asserts at arm\_vm\_init.c:1109 because the kernel \_\_TEXT mapping sits inside \_\_PRELINK\_TEXT and carried the contiguous hint bit; disabling the hint path fixes it without a kernel rebuild. Boot image rebuilt sha256 5b42c1728c9b2f33ac0b32fc5d2d1c19010de9b33f6832218a53ad5255d4db66.

### Completion criteria {#configuration-completion}

- All source pins resolve, every selected component and dependency has an area, status shows the intended overrides and patch order, and the defconfig choice is justified by board evidence.

### Current limits {#configuration-limits}

- Scaffold only: REQUIRED\_ firmware values are unset and unixnu.lock has not been generated.

### Next action {#configuration-next_action}

- Fetch the pinned SM8750 source, run the resolver, and record the resolved profiles.

### Evidence {#configuration-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`planned`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- K90 boot\_b is 96 MiB; the UEFI + payload boot image must fit that limit.
- Reuse the K90 Mu-Silicium work as the base for uefi-annibale and add UniXNUDxe, DarwinBoot, UniXNURamDiskDxe, DiskIoDxe and FAT support.
- List the K90 stock firmware inputs and SHA-256 hashes in proprietary-files.txt.

### Configuration {#firmware-configuration}

- \[firmware\] now points at the uefi-annibale checkout \(config annibale, Platforms/Xiaomi/annibalePkg/annibale.dsc, Build/annibalePkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd\); UniXNU modules are not yet added to the DSC/FDF.
- bootimg max\_image\_bytes is fixed to 100663296 \(96 MiB\).

### Procedure {#firmware-procedure}

- Build uefi-annibale and test-boot the image with fastboot before any partition write; keep the original boot-ios.img as rollback.

### Development findings {#firmware-findings}

- The existing K90 HackiOS loader is LK -&gt; Mu-Silicium UEFI + xnuloader on boot\_b; UniXNU replaces the loader payload with its own DXE/DarwinBoot chain.
- annibale.dsc/annibale.fdf now list UniXNU, UniXNUDxe, UniXNURamDiskDxe and DarwinBoot, with UniXNULib, FdtLib and HobLib mapped and PcdUniXNUDeviceModel set to annibale.
- Host: after submodule init EDK2 meta-data passes; the build stops at Binaries/annibale/QcomPkg/Drivers/EnvDxe/EnvDxeEnhanced.inf because the K90 vendor DXE binaries are not in the tree yet.
- The K90 UEFI build links Binaries/annibale to the upstream dodge DXE set; scripts/stage-uefi-binaries.py creates that link in preflight, and firmware.defines carries DEVICE\_MODEL=0 and ENABLE\_SECUREBOOT=0 from the HackiOS build.
- Host: ./unixnu build firmware -D ../UniXNU-annibale --uefi ../uefi-annibale builds Build/annibalePkg/DEBUG\_CLANGPDB/FV/SILICIUM\_UEFI.fd \(3,145,728 bytes, sha256 4ad875e24400ca8f4d6522d78cbe963e602693f8f81098b26cff289b066349d3\); not yet booted on device.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.
- 2026-12-23: kernel config now includes soc:configs/sm8750.config and disables CONFIG\_XNU\_NATIVE\_ADRENO and CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY until their components are selected.
- 2026-12-23: K90 board patches: patches/xnu/annibale-smp.patch keeps the SM8750 MPIDR Aff1/Aff2 mapping, HAS\_CLUSTER/NO\_CPU\_OVRD and single-pset Clutch; patches/xnu/soc-series applies only sheng-platform-power.patch because sm8750-smp.patch conflicts with the current arm64 Aff2 patch; the Linux host clang needs patches/toolchain/clang-ptrauth-auth-null.patch \(four-argument \_\_ptrauth\) and unifdef 2.12+ \(2.10 rejects bsd/net/pfvar.h\).
- 2026-12-23: host build reaches a flashable-trial image: kernel.macho 95,092,736 B sha256 aa1e8588..., package UniXNU.efi, payload.img 92 MiB sha256 db9dc6f9..., boot.img 31,612,928 B sha256 f62a3972... with UEFI FD 4ad875e2... and DTB b30f254e...; runtime layer disabled \(no Data seed/trust cache\), prelink is allow-missing \(481 unresolved, 2378 stubbed sites in policies/bringup-prelink-policy.json\), hardware\_tested=false.
- 2026-12-23: payload.adt owned\_memory\_size lowered from 0x340000000 \(13 GiB\) to 0x300000000 \(12 GiB\) after DarwinBoot returned EFI\_OUT\_OF\_RESOURCES in AllocateWindow; the 32 MiB kernel-base alignment offset left the 13 GiB window short of the measured free run. Boot image rebuilt with sha256 5b7c4902...
- 2026-12-23: with payload.adt owned\_memory\_size=0x80000000 \(2 GiB\) DarwinBoot reaches 'Exiting boot services' and hands off to XNU; the firmware also carries the SPMI PMIC keypad \(PWR=Enter, VOL+=Up, VOL-=Down\) so the UniXNU menu and Tools are operable.
- 2026-12-23: payload.screen enabled via payload.panic\_screen=true \(entry probe patched with patch-xnu-entry-probe.py --panic-screen --no-reset\); boot.img sha256 312fa4f3... built with LLVM 19 llvm-nm and the fixed seal-source-crypto-kernel kernel-args argument.
- 2026-12-24: board.toml payload.kernel\_args now passes use\_contiguous\_hint=0. With 4 KiB CPU pages and native-4k-block-split.patch, arm\_vm\_prot\_finalize\(\) asserts at arm\_vm\_init.c:1109 because the kernel \_\_TEXT mapping sits inside \_\_PRELINK\_TEXT and carried the contiguous hint bit; disabling the hint path fixes it without a kernel rebuild. Boot image rebuilt sha256 5b42c1728c9b2f33ac0b32fc5d2d1c19010de9b33f6832218a53ad5255d4db66.

### Completion criteria {#firmware-completion}

- UEFI boots, shows the UniXNU menu, DarwinBoot hands off, and the boot image fits the 96 MiB slot.

### Current limits {#firmware-limits}

- uefi-annibale repo exists as a fork of the K90 Mu-Silicium tree; UniXNU module integration \(DSC/FDF\), firmware package and build verification are pending.

### Next action {#firmware-next_action}

- Integrate UniXNU modules into uefi-annibale DSC/FDF and run the firmware build.

### Evidence {#firmware-evidence}

Collect evidence using the next action.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- CPU topology, MPIDR affinities, GICv3 ranges and timer frequency for K90 \(SM8750\) from the stock device tree and the shared SM8750 SoC DTSI.
- PSCI method and CPU frequency tables.

### Configuration {#cpu-configuration}

- dts/annibale.dts includes sm8750.dtsi and is currently a placeholder.
- configs/annibale\_defconfig enables CONFIG\_XNU\_ARM\_DT\_PLATFORM and CONFIG\_XNU\_ARMCPU.

### Procedure {#cpu-procedure}

- Compile the board DTS, then verify every enabled CPU reaches its entry checkpoint under QEMU and on device.

### Development findings {#cpu-findings}

- K90 uses eight ARMv8.7-class Oryon cores; the shared SM8750 DTSI is the starting point.
- annibale.dts enables cpu0-cpu7, sets cluster-type E on cpu0-5 and P on cpu6-7, and compiles with dtc against the pinned SM8750 DTSI.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.
- 2026-12-23: kernel config now includes soc:configs/sm8750.config and disables CONFIG\_XNU\_NATIVE\_ADRENO and CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY until their components are selected.
- 2026-12-23: host build reaches a flashable-trial image: kernel.macho 95,092,736 B sha256 aa1e8588..., package UniXNU.efi, payload.img 92 MiB sha256 db9dc6f9..., boot.img 31,612,928 B sha256 f62a3972... with UEFI FD 4ad875e2... and DTB b30f254e...; runtime layer disabled \(no Data seed/trust cache\), prelink is allow-missing \(481 unresolved, 2378 stubbed sites in policies/bringup-prelink-policy.json\), hardware\_tested=false.
- 2026-12-23: with payload.adt owned\_memory\_size=0x80000000 \(2 GiB\) DarwinBoot reaches 'Exiting boot services' and hands off to XNU; the firmware also carries the SPMI PMIC keypad \(PWR=Enter, VOL+=Up, VOL-=Down\) so the UniXNU menu and Tools are operable.

### Completion criteria {#cpu-completion}

- All enabled CPUs enter, timer/IPI handling works, and the DT matches board evidence.

### Current limits {#cpu-limits}

- CPU and interrupt values are not yet filled in annibale.dts.

### Next action {#cpu-next_action}

- Extract the K90 stock DTS and reconcile CPU/GIC nodes with the shared SM8750 DTSI.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- DRAM memory map and reserved regions from K90 \(SM8750\) stock evidence.
- SMMU stream IDs and the impact of 16 KiB CPU + 4 KiB GPU SMMU page tables on the existing K90 DMA/IOMMU drivers.

### Configuration {#memory-configuration}

- \[arch\] page\_size = 4096 with CONFIG\_XNU\_ARM64\_16K\_PAGES=n and CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE=y: K90 EL2 admits only 4 KiB EL1 stage-1 page tables.

### Procedure {#memory-procedure}

- Compile the DTS, check the memory reservations against the UEFI memory map, then verify DMA ranges on device.

### Development findings {#memory-findings}

- annibale.dts keeps the memory node as a placeholder; the 16 GB sample reports a 13 GiB contiguous free window \[0x8c0000000, 0xc00000000\) from the UEFI map and the 12 GB SKU 9 GiB.
- annibale.dts adds reserved splash@fc800000 \(0x2b00000\); SMMU nodes stay disabled.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.
- 2026-12-23: kernel config now includes soc:configs/sm8750.config and disables CONFIG\_XNU\_NATIVE\_ADRENO and CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY until their components are selected.
- 2026-12-23: host build reaches a flashable-trial image: kernel.macho 95,092,736 B sha256 aa1e8588..., package UniXNU.efi, payload.img 92 MiB sha256 db9dc6f9..., boot.img 31,612,928 B sha256 f62a3972... with UEFI FD 4ad875e2... and DTB b30f254e...; runtime layer disabled \(no Data seed/trust cache\), prelink is allow-missing \(481 unresolved, 2378 stubbed sites in policies/bringup-prelink-policy.json\), hardware\_tested=false.
- 2026-12-23: with payload.adt owned\_memory\_size=0x80000000 \(2 GiB\) DarwinBoot reaches 'Exiting boot services' and hands off to XNU; the firmware also carries the SPMI PMIC keypad \(PWR=Enter, VOL+=Up, VOL-=Down\) so the UniXNU menu and Tools are operable.

### Completion criteria {#memory-completion}

- Handoff regions are accounted for, hybrid translation operates cleanly, and each DMA engine accesses its range with the documented cache policy.

### Current limits {#memory-limits}

- Pending hardware input collection.

### Next action {#memory-next_action}

- Collect the K90 memory map and SMMU topology, then fill dts/annibale.dts.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

Components: `RamBlock`, `VirtioMmioBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- K90 storage controller, UFS LUN layout and the existing darwin/darwin\_var/darwin\_nvram partition geometry.
- Target UniXNU unixnu partition layout \(SHNGROOT OS/SystemOS windows and Data seed\) and how to reclaim the HackiOS partitions without touching the Android slot.

### Configuration {#storage-configuration}

- No \[userdata\] geometry or storage component is selected yet.

### Procedure {#storage-procedure}

- Back up the current partition table and darwin\_var data before any repartition; test with the QEMU virtio block path first.

### Development findings {#storage-findings}

- UniXNU does not recognize the HackiOS darwin\_\* partitions; existing iOS data cannot be carried over in place.
- board.toml \[firmware\] now points at the K90Hackios-Dev/uefi-annibale fork and lists its submodules; storage partition geometry is still undecided.
- annibale.dts keeps the memory node as a placeholder pending the UEFI map data.
- board.toml firmware preflight and define changes do not alter the storage plan.
- Organization renamed to AnnibaleK90-RunIOS; repository URLs were updated in board.toml, README and AGENTS.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.
- 2026-12-23: kernel config now includes soc:configs/sm8750.config and disables CONFIG\_XNU\_NATIVE\_ADRENO and CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY until their components are selected.
- 2026-12-23: K90 board patches: patches/xnu/annibale-smp.patch keeps the SM8750 MPIDR Aff1/Aff2 mapping, HAS\_CLUSTER/NO\_CPU\_OVRD and single-pset Clutch; patches/xnu/soc-series applies only sheng-platform-power.patch because sm8750-smp.patch conflicts with the current arm64 Aff2 patch; the Linux host clang needs patches/toolchain/clang-ptrauth-auth-null.patch \(four-argument \_\_ptrauth\) and unifdef 2.12+ \(2.10 rejects bsd/net/pfvar.h\).
- 2026-12-23: host build reaches a flashable-trial image: kernel.macho 95,092,736 B sha256 aa1e8588..., package UniXNU.efi, payload.img 92 MiB sha256 db9dc6f9..., boot.img 31,612,928 B sha256 f62a3972... with UEFI FD 4ad875e2... and DTB b30f254e...; runtime layer disabled \(no Data seed/trust cache\), prelink is allow-missing \(481 unresolved, 2378 stubbed sites in policies/bringup-prelink-policy.json\), hardware\_tested=false.
- 2026-12-23: payload.adt owned\_memory\_size lowered from 0x340000000 \(13 GiB\) to 0x300000000 \(12 GiB\) after DarwinBoot returned EFI\_OUT\_OF\_RESOURCES in AllocateWindow; the 32 MiB kernel-base alignment offset left the 13 GiB window short of the measured free run. Boot image rebuilt with sha256 5b7c4902...
- 2026-12-23: with payload.adt owned\_memory\_size=0x80000000 \(2 GiB\) DarwinBoot reaches 'Exiting boot services' and hands off to XNU; the firmware also carries the SPMI PMIC keypad \(PWR=Enter, VOL+=Up, VOL-=Down\) so the UniXNU menu and Tools are operable.
- 2026-12-23: payload.screen enabled via payload.panic\_screen=true \(entry probe patched with patch-xnu-entry-probe.py --panic-screen --no-reset\); boot.img sha256 312fa4f3... built with LLVM 19 llvm-nm and the fixed seal-source-crypto-kernel kernel-args argument.
- 2026-12-24: board.toml payload.kernel\_args now passes use\_contiguous\_hint=0. With 4 KiB CPU pages and native-4k-block-split.patch, arm\_vm\_prot\_finalize\(\) asserts at arm\_vm\_init.c:1109 because the kernel \_\_TEXT mapping sits inside \_\_PRELINK\_TEXT and carried the contiguous hint bit; disabling the hint path fixes it without a kernel rebuild. Boot image rebuilt sha256 5b42c1728c9b2f33ac0b32fc5d2d1c19010de9b33f6832218a53ad5255d4db66.

### Completion criteria {#storage-completion}

- Storage host facts match the board, OS/SystemOS windows stay inside the unixnu partition, the volume mounts and writes survive a reboot.

### Current limits {#storage-limits}

- Partition geometry and storage driver choice are pending.

### Next action {#storage-next_action}

- Inventory the K90 UFS layout and design the unixnu partition plan alongside the dual-boot constraints.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

### Hardware and dependencies {#display-inputs}

- K90 panel resolution, timing, backlight control and the UEFI GOP handoff from the existing Mu-Silicium port.
- Target display component selection \(for example GopFramebuffer or a board-specific implementation\).

### Configuration {#display-configuration}

- No display component is selected yet.

### Procedure {#display-procedure}

- Verify the UEFI framebuffer first, then userland presentation and backlight.

### Development findings {#display-findings}

- K90 HackiOS already has working display/backlight drivers; they need to be mapped onto UniXNU's display interfaces.
- annibale.dts now describes mdss\_mdp@ae00000 \(qcom,sde-kms\) without exporting an ADT node yet.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colours, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Pending component selection and board inputs.

### Next action {#display-next_action}

- Map the K90 display driver onto a catalog display component or plan a board component.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- K90 touch controller, bus wiring \(SPI/I2C\), GPIO interrupts, and button mappings from the existing HackiOS port and stock DTS.

### Configuration {#input-configuration}

- No input component is selected yet.

### Procedure {#input-procedure}

- Verify touch coordinates, multitouch IDs and button reports after the display path works.

### Development findings {#input-findings}

- K90 HackiOS has working touch/buttons; interface mapping is pending.
- annibale.dts now describes QUP\_1 SE2 SPI at 0xa88000 with the Goodix touch child \(15 MHz, 1156x2510\), without an ADT export.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.

### Completion criteria {#input-completion}

- Touches map to the display, contact IDs stay stable, releases arrive, and buttons emit the expected HID reports.

### Current limits {#input-limits}

- Pending component selection and board inputs.

### Next action {#input-next_action}

- Inventory the touch and button hardware, then map it to a UniXNU input component.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 830 GPU, GMU, ZAP and SQE firmware paths from the K90 HackiOS work.
- NativeMetal currently targets Adreno 740/750; an A830 kernel GPU driver and NativeMetal A830 support are the main open gap.
- Keep the deprecated AdrenoMetal/m2v fallback out of the mainline selection.

### Configuration {#gpu-configuration}

- \[payload.runtime\] gpu\_backend = "native"; no GPU component is included until A830 support is available.

### Procedure {#gpu-procedure}

- Keep the platform migration independent of GPU bring-up; validate with a known Metal render test once a component exists.

### Development findings {#gpu-findings}

- K90 HackiOS has its own AIR/AnnibaleMetal GPU path; community SM8750/A830 ports \(OnePlus 13T, OnePlus 13\) are the reference, not official catalog components.
- annibale.dts leaves the SoC GPU/GMU/SMMU nodes disabled until an A830 component exists.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.

### Completion criteria {#gpu-completion}

- GPU submissions complete, fences/shared events work, a known image renders, and NativeMetal presents it cleanly.

### Current limits {#gpu-limits}

- A830 is not in the mainline component catalog; GPU bring-up is deferred.

### Next action {#gpu-next_action}

- Track NativeMetal/Adreno830 support and decide whether to adapt the existing K90 AIR driver or contribute an A830 backend.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- K90 Wi-Fi/Bluetooth hardware and firmware, plus the cellular baseband path \(CommCenter/dual-SIM\) already exercised on HackiOS.
- Candidate catalog components for SM8750 Wi-Fi, Bluetooth and modem.

### Configuration {#network-configuration}

- No network component is selected yet.

### Procedure {#network-procedure}

- Bring up Wi-Fi/Bluetooth and baseband after core boot and storage work.

### Development findings {#network-findings}

- K90 HackiOS v0.3.4 already supports Wi-Fi, 5G data/calls and dual-SIM; the work is mapping those drivers onto UniXNU components.
- annibale.dts records WCN7850/kiwi and modem resources only as comments; no network ADT node yet.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.

### Completion criteria {#network-completion}

- Scanning, association and traffic pass; Bluetooth pairing/audio and cellular attach/data/call paths meet the parity checklist.

### Current limits {#network-limits}

- Pending component selection and hardware inventory.

### Next action {#network-next_action}

- Map the K90 wireless and baseband hardware to UniXNU components, using community SM8750 ports as reference.

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- K90 ADSP/audio routing, speaker/earpiece/microphone paths and the existing HackiOS audio implementation.

### Configuration {#audio-configuration}

- No audio component is selected yet.

### Procedure {#audio-procedure}

- Verify playback and capture routes after core boot.

### Development findings {#audio-findings}

- K90 HackiOS has speaker, microphone and haptics; interface mapping is pending.
- annibale.dts has no audio node yet; QUP hub and ADSP ranges stay in the hardware map.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.

### Completion criteria {#audio-completion}

- Each declared route carries audio through playback or capture and handles start/stop cleanly.

### Current limits {#audio-limits}

- Pending component selection and board inputs.

### Next action {#audio-next_action}

- Inventory ADSP firmware and codec routing, then map to a UniXNU audio component.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- K90 PMIC, RPMh rails, battery gauge, charging and thermal policy from the existing HackiOS port and stock DTS.

### Configuration {#power-configuration}

- No power component is selected yet.

### Procedure {#power-procedure}

- Verify battery readings and power rails after core boot; add thermal and sleep policies later.

### Development findings {#power-findings}

- K90 HackiOS has working battery, charging and thermal policy; the values need remapping to UniXNU interfaces.
- annibale.dts has no PMIC/power node yet; SPMI haptics and charger bus entries stay in the hardware map.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations, and each claimed sleep/resume transition restores dependent peripherals.

### Current limits {#power-limits}

- Pending component selection and board inputs.

### Next action {#power-next_action}

- Inventory K90 PMIC/RPMh/battery hardware and map to UniXNU power components.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Kernel prelink closure, payload volume budget \(boot\_b 96 MiB\), Data seed size and boot image format.
- The existing K90 HackiOS release pipeline \(tools/release/assemble.py\) as the reference for firmware inputs.

### Configuration {#packaging-configuration}

- scripts/package.sh is the unmodified UniXNU device script; board.toml sets header v4, embedded ramdisk and uefi-chunks compression.

### Procedure {#packaging-procedure}

- Run scripts/package.sh --dry-run --os 27, then --check, and fix reported errors as inputs are completed.

### Development findings {#packaging-findings}

- Scaffold uses the template package script verbatim as required.
- Host: package.sh --dry-run --os 27 resolves to ./unixnu release with the annibale board; firmware inputs point at uefi-annibale.
- board.toml \[firmware\] submodule list was added for the firmware build; a full firmware build still needs the K90 Binaries/annibale vendor DXE files.
- Host: the firmware step now succeeds with the dodge DXE link in preflight, producing the 3 MiB FD; the payload and boot image steps remain pending.
- Organization renamed to AnnibaleK90-RunIOS; repository URLs were updated in board.toml, README and AGENTS.
- 2026-12-23: dts/annibale.dts memory@8c0000000 now records the 16 GB sample UEFI window \[0x8c0000000, 0xc00000000\) as 13 GiB, and board.toml sets payload.adt.owned\_memory\_size=0x340000000; the 12 GB SKU window is still unmeasured.
- 2026-12-23: kernel config now includes soc:configs/sm8750.config and disables CONFIG\_XNU\_NATIVE\_ADRENO and CONFIG\_XNU\_NATIVE\_LEGACY\_DISPLAY until their components are selected.
- 2026-12-23: K90 board patches: patches/xnu/annibale-smp.patch keeps the SM8750 MPIDR Aff1/Aff2 mapping, HAS\_CLUSTER/NO\_CPU\_OVRD and single-pset Clutch; patches/xnu/soc-series applies only sheng-platform-power.patch because sm8750-smp.patch conflicts with the current arm64 Aff2 patch; the Linux host clang needs patches/toolchain/clang-ptrauth-auth-null.patch \(four-argument \_\_ptrauth\) and unifdef 2.12+ \(2.10 rejects bsd/net/pfvar.h\).
- 2026-12-23: host build reaches a flashable-trial image: kernel.macho 95,092,736 B sha256 aa1e8588..., package UniXNU.efi, payload.img 92 MiB sha256 db9dc6f9..., boot.img 31,612,928 B sha256 f62a3972... with UEFI FD 4ad875e2... and DTB b30f254e...; runtime layer disabled \(no Data seed/trust cache\), prelink is allow-missing \(481 unresolved, 2378 stubbed sites in policies/bringup-prelink-policy.json\), hardware\_tested=false.
- 2026-12-23: payload.adt owned\_memory\_size lowered from 0x340000000 \(13 GiB\) to 0x300000000 \(12 GiB\) after DarwinBoot returned EFI\_OUT\_OF\_RESOURCES in AllocateWindow; the 32 MiB kernel-base alignment offset left the 13 GiB window short of the measured free run. Boot image rebuilt with sha256 5b7c4902...
- 2026-12-23: with payload.adt owned\_memory\_size=0x80000000 \(2 GiB\) DarwinBoot reaches 'Exiting boot services' and hands off to XNU; the firmware also carries the SPMI PMIC keypad \(PWR=Enter, VOL+=Up, VOL-=Down\) so the UniXNU menu and Tools are operable.
- 2026-12-23: payload.screen enabled via payload.panic\_screen=true \(entry probe patched with patch-xnu-entry-probe.py --panic-screen --no-reset\); boot.img sha256 312fa4f3... built with LLVM 19 llvm-nm and the fixed seal-source-crypto-kernel kernel-args argument.
- 2026-12-24: board.toml payload.kernel\_args now passes use\_contiguous\_hint=0. With 4 KiB CPU pages and native-4k-block-split.patch, arm\_vm\_prot\_finalize\(\) asserts at arm\_vm\_init.c:1109 because the kernel \_\_TEXT mapping sits inside \_\_PRELINK\_TEXT and carried the contiguous hint bit; disabling the hint path fixes it without a kernel rebuild. Boot image rebuilt sha256 5b42c1728c9b2f33ac0b32fc5d2d1c19010de9b33f6832218a53ad5255d4db66.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, the payload contains all declared inputs, and the boot image fits the 96 MiB slot.

### Current limits {#packaging-limits}

- No unixnu.lock or built image yet.

### Next action {#packaging-next_action}

- Generate unixnu.lock after the first successful fetch and review package.sh --dry-run output.

### Evidence {#packaging-evidence}

Collect evidence using the next action.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- Log export path \(UEFI serial, framebuffer console, loader logs\) and host/device verification scripts.
- The K90 HackiOS device-test playbook and boot-slot recovery constraints.

### Configuration {#diagnostics-configuration}

- No board diagnostics scripts yet.

### Procedure {#diagnostics-procedure}

- Record each bring-up checkpoint command, revision and result; keep device safety rules from the HackiOS workspace.

### Development findings {#diagnostics-findings}

- K90 device control uses fastboot/xnuloader today; UniXNU replaces the loader and menu, so recovery paths must be re-verified before flashing.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Pending bring-up.

### Next action {#diagnostics-next_action}

- Define the UniXNU log capture and recovery checklist for K90 before the first flash.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
