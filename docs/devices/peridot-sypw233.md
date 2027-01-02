# Xiaomi Poco F6 / Redmi Turbo 3 \(sypw233\)

[sypw233/UniXNU-peridot](https://github.com/sypw233/UniXNU-peridot)

<div v-pre>

Xiaomi Poco F6 / Redmi Turbo 3 \(peridot, SM8635\) running iOS 27.0.1 24A446. Hardware runs verified 7-core/8-core SMP bring-up and a 600s 8-core run \(7a13ef51, eb52a8b2, 3b651a62\), Setup skip to the Lock Screen with swipe-up unlock \(e489940303, 704b6dfe68\), an operable Home Screen with icons and Settings via CPU-only icon-service cache \(27c82a4264\), direct DPU scanout copy=0 \(ac6b933acd\), single-ring Adreno 735 Metal rendering \(sheng-gpu-preempt=0\), and opt-in EPSS voting \(peridot-cpufreq=2\). Interactive smoothness, signed icon cache, persistent Data and remaining peripherals remain open.

Source record: [porting.toml](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/porting.toml), `82ff2fcbcf1de0656f4ab902c858f5071e5eb32e`.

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
| [video](#video) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `implemented` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `implemented` |

## Configuration {#configuration}

`implemented`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Xiaomi Poco F6 / Redmi Turbo 3 \(peridot\) with Qualcomm SM8635 and the V57AP \(iPhone18,3\) iOS 27.0.1 24A446 arm64e 16 KiB kernel ABI.
- Official iOS 27.0.1 24A446 IPSW inputs, the standalone SM8635 chip support repository referenced by feeds.toml and board.soc\_source, and the component names present in the official UniXNU catalog.

### Configuration {#configuration-configuration}

- board.toml uses schema\_version = 2, board.name = peridot, board.soc = SM8635, board.kit = peridot, board.soc\_source = sm8635 and board.os\_profile = ios-27.0.1-24A446-v57ap.
- configs/peridot\_defconfig selects source CoreCrypto 14, source libpthread, ArmDTPlatform, ArmCpu, source UFS storage diagnostics, volatile RAM Data, Peridot touch, Native Legacy Display and Native Adreno paths.
- The selected catalog components are ArmDTPlatform, ArmCpu, SoftwareAES, GopFramebuffer, QcomGeniSpi, AppleKeyStoreState, XnuPrelink, DarwinBoot, VerifiedRoot, AirNir, ShengUfs, RamBlock, Adreno735, AdrenoMetal, AdrenoFirmware, AdrenoPM4, ArmSmmu4K and Sm8635Platform.
- peridot board operations are board-kit code under package/, linked as kits/peridot in the assembled tree. SM8635 chip-level GMU, SMMU, LLCC, DTS, config and SoC XNU patches live in the standalone sibling repository UniXNU-sm8635-common; its kits/Sm8635Platform is selected by the Sm8635Platform catalog component.

### Procedure {#configuration-procedure}

- Read https://unixnu.com/porting/device-repository and https://unixnu.com/porting/records before changing the board record.
- Run python3 scripts/porting-record.py check --device ../UniXNU-peridot from the paired UniXNU checkout.
- Use the sypw233/UniXNU peridot/ios27-mainline branch at commit aa08dbe50cfdbfb965059b2c9fcb5d433d05a778 for complete builds; official UniXNU/UniXNU main remains the read-only upstream.

### Development findings {#configuration-findings}

- Tables merge in ARM64, SoC, OS and device order. Arrays replace inherited values, so board.toml lists the complete component, fragment, archive and patch-series selections it needs.
- The board keeps the iOS 27.0.1 24A446 profile explicit because it targets the V57AP \(iPhone18,3\) 16 KiB arm64e ABI while the hardware device tree remains peridot SM8635.
- feeds.toml references the standalone SM8635 chip repository as the sibling local source ../UniXNU-sm8635-common and pins ShengUfs at d9cdb02ce0f9a601224612cbbc791dc71c101801. The chip repository is published at https://github.com/sypw233/UniXNU-sm8635-common with main pinned at 54435c971e47e7cd53ca4511a7c4a03cae93d5be; the local feed is kept for offline builds. unixnu.lock records resolved git sources \(local sources are not recorded\) and the resolved XNU snapshot.
- \[adt.chosen.bytes\] system-volume-auth-blob is the 208-byte payload of the official 24A446 SystemVolume root-hash input and is pinned by SHA-256 aee231007968443effb4018000499430ecb1bba9a3f88cf7de6848ccbca5b148.
- V57AP migration \(2026-12-28\): os-profiles/ios-27.0.1-24A446-v57ap provides the iPhone18,3 donor profile and local copies of the D17AP OS patch series/configs because device-local profiles shadow MAIN/profiles/os. board.toml selects it at top level and keeps D17AP-compatible top-level values under \[os\_overrides."ios-27.0.1-24A446-v57ap"\] \(chip\_id=8150, root UUID A2237493-68A2-454A-BC51-E8F295BE13DF, no offline-mobile-graphics-client=1\). The V57AP SystemVolume root\_hash Firmware/043-70219-666.dmg.aea.root\_hash has 229-byte IM4P container and 208-byte payload SHA-256 7e382d9ae6a4ceb4cf20826ec33e1a2ec3863ef30df2c7c9d25792de6cf2a2d4; SystemOS uses Firmware/043-69319-711.dmg.aea.root\_hash payload SHA-256 5862c09657f3ec90cdd633d5609132a76895f3812fc4cde31705750cc1782776. V57AP PMGR layout check \(kernelcache 349c4692...\) reports ApplePMGR=0x738d8 and ApplePMGRNub=0x740, so PeridotPower's ApplePMGR storage size remains valid.
- BNCH is present only as an AppleImage4 structural property. The board does not invent root-snapshot-name, boot-nonce, apfs-preboot-uuid or a static boot-manifest-hash.
- GitHub Actions runs the Porting record validation from the pinned sypw233/UniXNU core fork commit 68def626cf189ad04a605302a2a6e4e2bd6ccbc2 because Sm8635Platform is defined only in the fork components.toml, not yet in official UniXNU/UniXNU main. The repository carries the unixnu topic so the catalog can discover the published commit.
- Component snapshots under drivers/ and kits/XnuPrelink/ override the base submodules. XnuPrelink is synced from UniXNU/XnuPrelink 0ac4483f0ae82dda136c6fb831e43ddeb7924c30 with the peridot D17AP and V57AP 24A446 fixtures retained.
- board.toml \[payload\] pmgr\_arg = sheng-pmgr tells payload.py which PMGR boot argument the board bridge in package/PeridotPower.cpp reads.
- scripts/build-peridot-entry.py now merges the full board ADT, including adt.defaults.u32, into kernel.macho.adt. Extracted ADTs for cb03916513, 137a998af2 and 7646316351 each contain vmm-present=1 and sleep-disabled=1 as 32-bit values.
- 2026-12-29 M0 baseline: board.toml \[payload\] size\_mib increased from 112 to 124 MiB for the V57AP 16 KiB bring-up payload window; temporary diagnostic patches and unverified Phase 3C AMP/Edge patch were excluded from the clean baseline.
- 2026-12-31: .github/workflows/porting-record.yml also runs tests/peridot/test\_iris\_firmware\_addon.py on every push and pull request, so a missing or mismatched pinned Iris firmware constant fails the device documentation job.

### Completion criteria {#configuration-completion}

- Device identity in board.toml and porting.toml matches, the porting record check reports all structured areas, and every source pin resolves against the supported UniXNU base.
- The pinned core branch and device component snapshots reproduce the image, and shared changes are upstreamed before claiming a build from unmodified official main.

### Current limits {#configuration-limits}

- The shared ios-27.0.1-24A446 and ios-27.0.1-24A446-v57ap profiles, shared XNU patches and unixnu hooks live on the paired sypw233/UniXNU peridot/ios27-mainline branch at aa08dbe50cfdbfb965059b2c9fcb5d433d05a778, not in this repository. An unmodified official UniXNU main cannot reproduce the full image on its own.
- The December 26 results apply to the recorded temporary images. Reproduction from a clean checkout requires the matching core and component revisions. The porting record workflow is pinned to core commit 68def62 so the validator catalog knows Sm8635Platform; bump it together with the documented core pin.

### Next action {#configuration-next_action}

- Pair this repository with the pinned core branch commit, run defconfig, fetch, status, tree and the porting record check, then record the resulting build output and hashes.

### Evidence {#configuration-evidence}

- `source`: [Device identity, component selection, ordered kernel archives, root-auth payload pin, payload arguments and boot image format.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/board.toml)
- `source`: [Recorded source revisions from the development build snapshot.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/unixnu.lock)
- `source`: [Board kernel options for source storage, volatile RAM Data, touch, display, GPU and diagnostics.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/configs/peridot_defconfig)
- `source`: [Porting record validation against the pinned sypw233/UniXNU core fork revision that defines Sm8635Platform.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/.github/workflows/porting-record.yml)

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium peridotPkg platform description, Resources/Configs/peridot.toml and the stock peridot firmware DTB.
- A locally supplied vendor DXE archive for complete firmware. The archive is proprietary and is not tracked by this repository.

### Configuration {#firmware-configuration}

- board.toml \[firmware\] selects config peridot, DSC Platforms/Xiaomi/peridotPkg/peridot.dsc and FD Build/peridotPkg/&\#123;target&\#125;\_CLANGPDB/FV/SILICIUM\_UEFI.fd.
- firmware.preflight is scripts/apply-peridot-firmware.py. The script copies the board platform files into Mu-Silicium, patches the SEC entry argument handoff, extracts Binaries/peridot.tar.gz when present and stages Mu-Silicium Resources/DTBs/peridot.dtb as build/peridot/firmware.dtb in the build tree.
- board.toml \[bootimg\] dtb = build/peridot/firmware.dtb. The stock bootloader needs the phone's own firmware tree; the small device-tree/hardware.dtb compiled from dts/peridot.dts is only the input the XNU ADT is generated from and is not a boot image device tree.
- bootimg.image uses header\_version = 0 and pagesize = 4096. sync\_initrd recomputes stale vendor initrd cells and the splash\_region reserved-memory node is appended to the boot DTB.

### Procedure {#firmware-procedure}

- Stage the vendor DXE archive at scripts/firmware/Binaries/peridot.tar.gz with SHA-256 1b461f8ad7fd8058ceb5e0b77ea9bea79e4f10f82f3f82a02da376b890cda982.
- Run scripts/apply-peridot-firmware.py --uefi ../Mu-Silicium before building firmware, or let the UniXNU firmware preflight invoke it with UNIXNU\_UEFI set.

### Development findings {#firmware-findings}

- The peridot platform description is tracked as source. The 2,899,125-byte vendor DXE archive is excluded by .gitignore and listed in proprietary-files.txt.
- apply-peridot-firmware.py tolerates a missing vendor archive and still copies the platform description, but a complete firmware build then lacks those vendor DXE binaries.
- Historical board bring-up recorded that header v0 with 4096-byte pages is the accepted boot image format. That observation is not revalidated by this repository snapshot.
- The device DarwinBoot snapshot carries the arm64e v0 MH\_FILESET member parser fix. This is a source change only; it is not yet tied to a fresh firmware build or device boot.
- The format 2 package used to pack the 3,172-byte device-tree/hardware.dtb as the boot image device tree. Two temporary boots of that image \(out/captures/20261223-204201-c1c164b8be\) stayed black and returned to bootloader fastboot with an unchanged BootLog, while the pre-split repository packed the stock peridot.dtb and showed the UniXNU boot menu.
- apply-peridot-firmware.py now stages Mu-Silicium Resources/DTBs/peridot.dtb \(710,660 bytes, SHA-256 5dd198f8dfeb25883723aba93a22ee6a3b6194b4efec2cff2d04b1bb602c8e09\) as build/peridot/firmware.dtb and rejects any other file. This mirrors the pre-split boot image input; a fresh build and device boot are still required to confirm the boot page returns.
- 2026-12-24 fileset candidate beb9d55d remains loadable=false / mapping\_complete=false with closure\_pointers\_unmapped=235 \(73 distinct missing targets, 243 stubbed\). Top missing target 0xfffffff007c61550 \(11 consumers\) is an unreviewed libkern class-pointer-table slot in new.\_\_DATA\_CONST beside reviewed metaClassE entries; PAC-decoded it points at gMetaClass 0xfffffff00ad75af0 \(0x28 before OSBoolean::gMetaClass\). 0xfffffff007c61558 points at 0xfffffff00ad75dd8 \(0x28 before OSString::gMetaClass\). APFS owns most other missing targets. No reviewed fixture rows were invented and loadable was not forced.
- 2026-12-24 boot-page diagnosis: format-2 black screens packed the 3172-byte hardware.dtb; pre-split and current packaging use stock peridot.dtb \(710660, sha256 5dd198f8\). The diagnostic image embeds FDT size 710660 \(sha256 19fdb17b after splash/initrd patches\). loadable=false does not block the UniXNU boot menu; timeout=0 only skips auto-select. No fastboot boot this session.
- 2026-12-24 incremental: content-stamp caches in build-corecrypto-14.py, build-peridot-touch.py and build-adreno740-kits.py. Warm no-change unixnu kernel 59s \(was \~100s with tree\); candidate sha256 unchanged at beb9d55d.
- 2026-12-24 class-pointer: reviewed OSArray/OSSymbol metaClassE+gMetaClass for 0xfffffff007c61550/558 \(ADRP getMetaClass + chained fixup\). unmapped 235→215, missing 73→69. APFS still 55 BSS-like targets without class IDs. Cache extended to gop/sheng/arm-driver; adreno kits unlink before ar. Warm unixnu kernel 25.1s \(gop/sheng/corecrypto/arm stamps\); candidate sha 784c4890… held on no-change re-run.
- 2026-12-24 IOKit/platform reviewed: IOPMGR::gMetaClass, IOMapper::metaClassE, OSSet::superClassE, IOInterruptController::gMetaClass via getMetaClass ADRP/ADD and MetaClass ctor superclass/layout evidence. missing 14-&gt;10; closure\_pointers\_unmapped 29-&gt;23; candidate sha256 f32205e3e0342096d3ee55afb8532970782cb378e39dcf21d11d2a62e615ea08. 0xfffffff007c2fcb0 left unmapped \(contiguous ZTV conflicts with existing \_\_ZTV5OSSet\). loadable/runtime\_qualified untouched. No device boot.
- 2026-12-24 layout review: IOMapper::metaClassE at 0xfffffff007c26458 confirmed by slot fixup to IOMapper::gMetaClass 0xfffffff00ad76f30 \(MetaClass initializer IOMapper\). Layout-only OSSet::superClassE at 0xfffffff007c2fca8 contradicted \(slot points at IOMemoryMap::gMetaClass, not OSCollection::gMetaClass\) and reverted; slot reviewed as IOMemoryMap::metaClassE. Added reviewed OSSerialize::metaClassE and IOCommandGate/IOMapper/IOSubMemoryDescriptor/IODTPlatformExpert/IOPlatformIO/IOCPU/IOProviderPropertyMerger/IOBufferMemoryDescriptor/IONVRAMController gMetaClass mappings. missing 10-&gt;0; closure\_pointers\_unmapped 23-&gt;0; mapping\_complete true; stubbed 27/242/438; candidate sha256 48d057972408f32f126ddad1ee604ed1f463cdc923e4c0cb22ee716ec2e371e6. loadable/runtime\_qualified remain false. No device boot.

### Completion criteria {#firmware-completion}

- A pinned Mu-Silicium checkout receives the peridot platform description and approved local firmware inputs, builds the intended FD, and the firmware publishes the framebuffer and loads DarwinBoot with documented memory handoff.

### Current limits {#firmware-limits}

- No firmware build result or fresh device boot is recorded for this standalone snapshot.
- The vendor DXE archive is intentionally absent. The DarwinBoot parser fix is carried as a device snapshot; a complete firmware build still needs the prepared Mu-Silicium checkout.

### Next action {#firmware-next_action}

- Pin the reviewed Mu-Silicium revision, stage the licensed vendor archive locally, build the FD with the device DarwinBoot snapshot and record the resulting hashes and boot observations.

### Evidence {#firmware-evidence}

- `source`: [Platform staging, SEC entry patch and optional vendor archive extraction.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/apply-peridot-firmware.py)
- `source`: [Peridot Mu-Silicium platform package description.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/firmware/Platforms/Xiaomi/peridotPkg/peridot.dsc)
- `source`: [Peridot DarwinBoot snapshot containing the arm64e v0 MH\_FILESET member parser fix.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/drivers/DarwinBoot/DarwinBootPkg/DarwinBoot.dsc)

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8635 CPU topology, GIC and timer resources, PSCI method and the peridot device tree.
- ArmDTPlatform and ArmCpu from the official UniXNU component catalog.

### Configuration {#cpu-configuration}

- board.toml sets \[payload\] native\_cpu\_owner = true, selects ArmDTPlatform and ArmCpu, and enables smp=1, armcpu-spi-ipi=1, armcpu-self-ipi=1 and armcpu-edge=1 \(software-pended SPI IPIs 1004+core, self-IPI from initCPU to clear SIGPdisabled, and Edge scheduler completion\).
- The standalone chip repository's dts/sm8635.dtsi supplies the SM8635 SoC nodes included by dts/peridot.dts through soc:dts. scripts/peridot\_cpu.py contains board CPU inventory helpers.

### Procedure {#cpu-procedure}

- Inspect ../UniXNU-sm8635-common/dts/sm8635.dtsi and dts/peridot.dts with the board configuration before changing CPU topology or interrupt settings. Timer builds must pass an explicit cpumask=0xfd to reserve DT CPU1 for peridot-timer.S; 8-core builds use --panic-only without cpumask.
- Use the paired core branch and the device snapshots for full kernel assembly.

### Development findings {#cpu-findings}

- The board uses the generic ArmDTPlatform and ArmCpu implementations with native\_cpu\_owner enabled for Qualcomm CPU nodes.
- 2026-12-26 7-core timer SMP capture \(image 7a13ef51, cpumask=0xfd, sheng-autoreset=80\) logged arm\_cpu\_init\(\): cpu 1..6 online alongside CPU0, reached userland \(41 BootLog slots\) and reset cleanly at elapsed=104.34s.
- 2026-12-26 8-core --panic-only SMP capture 20261226-220726-eb52a8b249 \(image eb52a8b2\) logged cpu\_start\(\) cpu: 0..7 and arm\_cpu\_init\(\): cpu 1..7 online followed by sched\_update\_powered\_cores \(ml\_cpu\_init\_completed/sched\_cpu\_init\_completed\) with zero panics. Follow-up 10-minute 8-core run \(image 3b651a62, sheng-autoreset=600\) completed 300 BootLog slots \(elapsed=648.12s\) with zero panics and zero write errors.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint, timer and IPI handling work on each enabled core, and the observed topology matches the board DTS.

### Current limits {#cpu-limits}

- Timer-watchdog builds still reserve DT CPU1 for peridot-timer.S \(7 online CPUs via cpumask=0xfd\); 8-core operation requires --panic-only. Full multi-core performance, scheduler tuning and power qualification remain in progress.

### Next action {#cpu-next_action}

- Continue profiling multi-core scheduler and userland latency \(including launchd /etc/group hot paths\) while qualifying thermal and power behavior.

### Evidence {#cpu-evidence}

- `source`: [peridot board device tree including SM8635 chip DTSI from UniXNU-sm8635-common.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/dts/peridot.dts)
- `source`: [Board CPU inventory helper.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/peridot_cpu.py)

## Memory and DMA {#memory}

`implemented`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- SM8635 DRAM and reserved-memory layout, GPU and SMMU register resources, LLCC and memory-pool policy.
- ArmSmmu4K from the official catalog and the board SMMU and pool helpers in package/.

### Configuration {#memory-configuration}

- dts/peridot.dts describes board reserved-memory regions and hardware resources. The standalone chip repository's kits/Sm8635Platform/ShengGpuSmmu.c and Sm7675Llcc.h \(linked as kits/Sm8635Platform\) plus package/GpuMemoryPool.cpp and KernelAdapters.cpp implement SM8635 GPU SMMU, cache and memory-pool helpers.
- board.toml \[payload.adt\] sets owned\_memory\_size = 0x180000000 \(6 GiB\), packed\_data\_ramdisk = true and persistent\_data = false; \[payload\] sets size\_mib = 90, dram\_size = "0x380000000" and boot\_partition\_bytes = 100663296, and both payload and system kernel args include vm\_compression\_limit=163840.

### Procedure {#memory-procedure}

- Review dts/peridot.dts together with board.toml \[payload.adt\] and \[bootimg.dtb\_node\] before changing any reserved-memory range.
- Treat GPU SMMU and pool code as experimental until a clean build and device observation identify every owned DMA range.

### Development findings {#memory-findings}

- SM8635-specific GPU SMMU and LLCC helpers moved to the standalone UniXNU-sm8635-common Sm8635Platform kit instead of living in the SM8550 kit; package/ retains memory-pool and board policy helpers.
- The payload minimum is 90 MiB in board.toml \[payload\] size\_mib = 90, and declares no persistent Data. RAM Data used by the diagnostics is volatile. Because build-peridot-entry.py raises size\_mib to 112 MiB plus data-ramdisk sizing when --data-ramdisk is passed \(then adds 4 MiB for the GPU addon\), the 2026-12-31 B2 images were packed with a 120 MiB payload and measured 128,106,496 bytes \(addon\) and 123,912,192 bytes \(no addon\), both larger than boot\_partition\_bytes = 100663296.
- 2026-12-31 B2 integration commit 55c288ed0c44ceab60dc0fcb45f1dd0abb640a20 built a 16 KiB DEVELOPMENT kernel \(kernel.macho 98,779,136 bytes, SHA-256 8354ba64383f13be910ce7a597a1a8da80cdafdbd213d9a4c7b91a149431c326, missing\_modules=0, missing\_references=0, mapping\_complete=true\) and Mu-Silicium firmware SILICIUM\_UEFI.fd \(3,145,728 bytes, SHA-256 4fbccecf094a80ea8f6cf55580f3c79deddc01b9b85365bae2d40b6d573fbd60\); the addon image is 91f481d5f183a3be6a4e82d07ded01dbfe4dbc4b9e551678aadabfadd7cf400f and the no-addon image is ac73acf6df0591ee88b35e71b874dc35ac137ed0ed983469e82630c4af1b3ba9.
- 2026-12-31 temporary fastboot boot of addon image 91f481d5 passed OKAYperidot probes and fresh persistent BootLog attribution: capture 20261231-171109-91f481d5f1 boot\_id 429498340, 79 slots, 156 s, write\_errors=0, cryptex stage=5 status=0, staged apps union stage=5 status=0, DPU flips=136 copy=0 mapfail=0 latch&gt;50ms=0, DFPS st=4 hz 58.7-&gt;117.6 err=0, GPU hangs=0 restarts=0 faults=0, BT stg=6 err=0, sensor stg=6 fail=0, fastrpc smmu flt=0, USB smmu 3/3 err=0, UF reads=70938 failures=0. Capture 20261231-170550-91f481d5f1 repeated the same baseline with boot\_id 430392098, 79 slots, flips=5618 and copy=0 mapfail=0.
- 2026-12-31 no-addon image ac73acf6 temporary boot passed OKAYperidot probes and fresh persistent BootLog attribution: capture 20261231-170009-ac73acf6df boot\_id 430295482, 79 slots, 156 s, write\_errors=0, cryptex stage=5 status=0, staged apps union stage=5 status=0, DPU flips=5338 copy=0 mapfail=0 latch&gt;50ms=0, DFPS st=4 hz 58.7-&gt;117.5 err=0, GPU hangs=0 restarts=0 faults=0, BT stg=6 err=0, sensor stg=6 fail=0, fastrpc smmu flt=0, USB smmu 3/3 err=0, UF reads=70365 failures=0.
- 2026-12-31 CDC 'g' serial capture during addon boot 91f481d5 recorded early kernel printf 'peridot-air-cache: chmod 01777 air\_dirs=1 pso\_dirs=0' and 'peridot-air-cache: bundle=NativeAdrenoMetalV2.bundle stage=4 status=0', plus MEM phys=0x881004000+0x280000000\(10240MiB\) max=10117MiB actual=10117MiB sane=10019MiB excl\_pg=7809 and AIR\_CACHE stage=4 st=0 pin=1 mac=0 ng=1/0. The high-bank window 0x280000000 is confirmed by the kernel MEM output; the DarwinBoot UEFI Print line 'window auto 0x280000000' itself was not captured in the persistent log, CDC output or camera frames, and pso\_dirs=0 means no pso-v1 directory was created in this boot.
- dts/peridot.dts keeps an empty top-level reserved-memory parent so the bootimg DTB patch can append splash\_region under it; this adds no reserved range of its own.
- 2027-01-01 final image 3d0476ac \(56 args/998 bytes\) restored vm\_compression\_limit=163840 with peridot-iris=1 and peridot-sensor-hid=1. The previous image without it \(d9ccb91b\) had no kernel or serial output; this boot wrote a new BootLog header and reached launchd at 28.17 s. The argument is required for this 16 KiB kernel and must not be removed to save cmdline bytes.
- Development notes discuss 43-bit user VA and 4 KiB shared-region patches in the shared iOS profile. Those shared patches are not owned by this repository and are not claimed as verified memory qualification here.
- 2027-01-01 final boot with image 3d0476ac and kernel 3dc7235b restored vm\_compression\_limit=163840 while keeping peridot-iris=1 and peridot-sensor-hid=1. The earlier image that removed this argument stopped before BootLog and USB CDC; this image reached launchd at 28.17 s with 49,246 bytes of CDC output. The parameter is required for this 16 KiB kernel and must not be deleted to save command-line bytes. The desktop was not reached, so the boot is only validated up to that point.

### Completion criteria {#memory-completion}

- All handoff and reserved regions are accounted for, each DMA engine uses an owned translation context, and cache and ownership rules match hardware observations.

### Current limits {#memory-limits}

- Only one boot of the final image was run. The boot still stopped at 28.17 s and no desktop, Cryptex, DFPS, GPU, BT, WPSS or USB metric was observed.
- Memory ownership and SMMU behavior have not been revalidated from this standalone snapshot. No persistent Data guarantee is made.
- The 2026-12-31 B2 images are larger than boot\_partition\_bytes=100663296 because --data-ramdisk forces a 120 MiB payload; only temporary fastboot boot from RAM was tested, not partition write or partition boot. A standalone RELEASE kernel binary was not built \(only DEVELOPMENT kernel plus RELEASE fileset reference\), the DarwinBoot 'window auto' UEFI line was not directly captured, and pso-v1 directory creation was not observed.
- 2027-01-01 vm\_compression\_limit validation is limited to one boot that stopped at 28.17 s; no desktop, no complete persistent BootLog slot and no return-to-Android timing were captured. The parameter removed the early kmem panic, but later memory behavior and long-run stability remain untested.

### Next action {#memory-next_action}

- Keep vm\_compression\_limit=163840 in every 16 KiB image; remove other optional arguments first when the kernel\_args byte limit is tight.
- Audit every peridot reserved-memory range and SMMU stream ID against hardware documentation and device observations using the pinned core branch.
- Repack the B2 image without the data ramdisk or with a smaller payload so it fits within boot\_partition\_bytes=100663296 before any partition-write test, and capture the UEFI console separately if the DarwinBoot window line is required.

### Evidence {#memory-evidence}

- `source`: [Peridot board memory and hardware resource description.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/dts/peridot.dts)
- `source`: [SM8635 GPU SMMU helper implementation.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/GpuMemoryPool.cpp)
- `source`: [Board GPU memory-pool helper implementation.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/GpuMemoryPool.cpp)
- `device`: [Temporary fastboot boot of B2 addon image 91f481d5 completed OKAYperidot probes and returned a fresh persistent BootLog \(capture 20261231-171109-91f481d5f1, boot\_id 429498340, 79 slots, 156 s, write\_errors=0\) with APFS/Cryptex stage 5, DPU flips=136 copy=0 mapfail=0, GPU/DFPS/BT/sensor/fastrpc/USB baselines clean; CDC 'g' captured MEM 0x280000000 \(10240 MiB\) max/actual 10117 MiB sane 10019 MiB excl\_pg=7809, air-cache chmod 01777 air\_dirs=1 pso\_dirs=0 and bundle stage=4 status=0. A second addon boot 20261231-170550-91f481d5f1 \(boot\_id 430392098, flips=5618, copy=0 mapfail=0\) matched. Image size 128,106,496 exceeds boot\_partition\_bytes 100663296, so only RAM boot was tested.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20261231-cm-b2.md)
  Command: <code>PYTHONUTF8=1 python -B scripts/peridot-timed-test.py --boot 91f481d5f183a3be6a4e82d07ded01dbfe4dbc4b9e551678aadabfadd7cf400f --artifact-dir out/captures --source-kernel out/entry.json</code>. Revision: `55c288ed0c44ceab60dc0fcb45f1dd0abb640a20`.
- `device`: [Temporary fastboot boot of B2 no-addon image ac73acf6 completed OKAYperidot probes and returned a fresh persistent BootLog \(capture 20261231-170009-ac73acf6df, boot\_id 430295482, 79 slots, 156 s, write\_errors=0\) with APFS/Cryptex stage 5, DPU flips=5338 copy=0 mapfail=0, GPU/DFPS/BT/sensor/fastrpc/USB baselines clean; image size 123,912,192 exceeds boot\_partition\_bytes 100663296, so only RAM boot was tested.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20261231-cm-b2.md)
  Command: <code>PYTHONUTF8=1 python -B scripts/peridot-timed-test.py --boot ac73acf6df0591ee88b35e71b874dc35ac137ed0ed983469e82630c4af1b3ba9 --artifact-dir out/captures --source-kernel out/entry.json</code>. Revision: `55c288ed0c44ceab60dc0fcb45f1dd0abb640a20`.
- `device`: [Temporary boot of image 3d0476ac with vm\_compression\_limit=163840 restored: fastboot probes passed, boot acknowledged, CDC 49,246 bytes, kernel output reached 28.17 s; the earlier no-output kmem panic did not recur. Desktop was not reached and the persistent BootLog kept the old 79 slots with only a new header boot\_id 438716622.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20270101-defer-r2-fixedargs.md)
  Command: <code>python -B F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/isolation/round_boot.py --serial cbaedb69 --image F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/peridot-xnu-entry-ram-only.img --entry F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/entry.json --outdir F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/capture --label defer-r2-fixedargs --window-seconds 300 --cdc-script F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/capture_cdc_unified.ps1 --cdc-seconds 330 --ignore-ports COM5,COM6</code>. Revision: `d9b5df13f8b05e64703fcbd25b70250d0348a651`.

## Storage and root {#storage}

`implemented`

Components: `ShengUfs`, `VirtioMmioBlock`, `VerifiedRoot`, `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8635 UFS controller, PHY, clocks, resets, power domains and SMMU ownership, plus the peridot unixnu partition geometry.
- Pinned IOStorageFamily, verified-root policy inputs, official 24A446 OS and SystemOS root-hash inputs, and volatile RAM Data.

### Configuration {#storage-configuration}

- configs/peridot\_defconfig enables XNU\_SOURCE\_STORAGE, XNU\_SOURCE\_STORAGE\_DIAG, XNU\_NATIVE\_RAM\_BLOCK, owner cache and data mounts, owner boot manifest and union SystemOS.
- The defconfig sets XNU\_OWNER\_ROOT\_TRUST=y while XNU\_OWNER\_ROOT\_AUDIT=y: Apple FSIOC\_KERNEL\_ROOTAUTH still fails for the source-mounted root, so the kernel accepts the owner verdict only when the root is read-only and native\_verified\_block\_root\_authorized confirms the UFS block provider's OS/SystemOS policy. bsd\_init panics at rootvp not authenticated after mounting with root trust disabled.
- The local RAM Data volume UUID is CB57576B-CA86-4AE9-960C-88E4849B7B9A. board.toml \[payload.adt\] keeps persistent\_data = false.
- scripts/build-sheng-source-storage.py builds the source UFS runtime and policy handoff. Its device copy searches the device package first so board diagnostics can override generic package files.

### Procedure {#storage-procedure}

- Validate the root-auth input with scripts/validate-peridot-root-auth.py and keep SystemOS separate from the OS system-volume-auth-blob.
- Prepare the signed policy headers under scripts/policies/ios-27.0.1-24A446 and keep full Apple images and Data seeds outside Git.
- Only test storage writes on the dedicated unixnu partition. Do not write Android userdata or persist a diagnostic image.

### Development findings {#storage-findings}

- The device package carries peridot-specific BootLog, boot-process trace, diagnostic export and SourceStorage sources. In the assembled tree it is linked as kits/peridot and the storage build script prefers those files over the base package for unchanged files.
- scripts/build-sheng-source-storage.py prefers the exact scripts/policies/&lt;profile&gt; directory named by UNIXNU\_OS\_PROFILE and falls back to the build-ID glob, so the format 2 release resolves the pinned ios-27.0.1-24A446 policy directory from a clean tree.
- The policy directory contains 544-byte signed headers, the 395-byte owner anchor and host verification metadata. OS and SystemOS verification files describe host-only image checks and explicitly record boot\_root\_authenticated = false and hardware\_tested = false.
- A correct 208-byte SystemVolume root-hash payload is an input check. It does not prove sealed-system manifest transport, personalized Image4 validation, OS or SystemOS mount, or desktop startup.
- The board kit includes bounded diagnostic UFS log I/O and snapshot structures. These are diagnostic interfaces and do not establish that persistent Data works.
- 2026-12-24 attributable capture 20261224-230510-0f000189c2-sync0-300 \(image 0f000189c2..., kernel e94cbd2d..., payload kernel 103171df...\): sheng-log-sync=0 reached BootLog writer round=128 / uptime\_s=255 and kernel time 282.467579s before watchdogd\[162\] exit panic. Two sync=1 captures stopped at 137-138s; the same-kernel sync=1 control has not been run, so the storage-stall causality remains qualified.
- 2026-12-27/28 storage and Data seed updates: volatile Data seeding supports Setup-skip images \(scratch-data-skip-setup.img\), 32 GiB Data layouts \(scripts/peridot\_data.py\) and pre-created container parent and system group directories \(scripts/peridot-data-seed.py\). Device patches added peridot-dataprotect-d-compat.patch, peridot-staged-apps-union.patch and peridot-vnodes-scale.patch for iOS 27 userland compatibility; persistent Data and Apple root authentication remain unverified.
- 2026-12-29 M0 baseline \(package/BootWatchdogPolicy.c\): PE\_builtin\_boot\_args includes armcpu-edge=1 and lite\_jobs drops com.apple.dasd \(patched via text\_fixups\) while suppressing com.apple.nearbyd, com.apple.lskdd and com.apple.centaurid; verified on hardware in capture 20261229-151304-3731f750b8. Note for M1: scripts/build-sheng-source-storage.py content-stamp hashing excludes header dependencies \(.d\), so XNU header ABI changes \(such as \_\_ARM\_AMP\_\_=1 in BCM2837.h\) require cleaning build/sheng-source-storage/\*.o before re-archiving libShengSourceStorage.a.
- 2026-12-31 M3 peripheral telemetry: package/BootLog.c exports weak-imported \[bt\], \[iris\] and \[sns-hid\] rows to the persistent BootLog; package/PeridotBoardClock.cpp calls the weak peridot\_bt\_probe entry. Bluetooth coexistence runs on image cf2e0f18014c are recorded in the network area.

### Completion criteria {#storage-completion}

- UFS registers, link, SMMU stream and block capacity match the board, the authenticated OS and SystemOS volumes publish with the expected identities, root authentication succeeds and any claimed persistent Data survives reboot inside its assigned region.

### Current limits {#storage-limits}

- RAM Data is volatile. The UI observations leave OS and SystemOS root authentication and persistent Data writes unverified.
- The policy headers are metadata inputs only. Full signed images, Data seeds and device captures remain local proprietary inputs.

### Next action {#storage-next_action}

- With shared profile and package changes pinned, reproduce a clean source-storage build, then capture an attributable persistent BootLog showing the exact OS and SystemOS publication and root-auth result before raising the status.

### Evidence {#storage-evidence}

- `source`: [Source UFS runtime, policy reader and board package selection.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-sheng-source-storage.py)
- `source`: [Source storage, audited owner root trust with verified block-root binding, RAM Data and cache options.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/configs/peridot_defconfig)
- `source`: [Host-only verification metadata for the OS policy header and owner anchor. It records boot\_root\_authenticated = false and hardware\_tested = false.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/policies/ios-27.0.1-24A446/OS/verification.json)
- `source`: [Persistent BootLog telemetry rows for \[bt\], \[iris\] and \[sns-hid\].](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/BootLog.c)

## Display {#display}

`implemented`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- UEFI GOP framebuffer handoff, peridot panel and backlight resources, and the D17AP 24A446 legacy framebuffer ABI.
- GopFramebuffer from the official component catalog and the board display sources under package/.

### Configuration {#display-configuration}

- configs/peridot\_defconfig selects XNU\_NATIVE\_LEGACY\_DISPLAY and keeps the peridot board kit display sources enabled.
- scripts/legacy-display-d17ap-24A446.json pins the observed D17AP 24A446 class slots, caller diversity and kernelcache digest used by build-gop-legacy-display.py.
- package/LegacyDisplayProbe.cpp and LegacyDisplaySupport27.cpp provide the board display probe and support code.
- Single-layer MMIO scanout uses a second IOTimerEventSource on the display work loop to confirm CTL\_FLUSH after a missing primary callback. Both paths require actual hardware confirmation before retiring the swap.

### Procedure {#display-procedure}

- Run scripts/check-legacy-display-abi.py before rebuilding the display archive after an OS or component update.
- Use the original development checkout and its prepared XNU object metadata to rebuild the archive. Treat display frames as diagnostics, not proof of desktop startup.

### Development findings {#display-findings}

- The board uses the legacy display path for the D17AP 24A446 ABI and a fail-closed original-binding scheme rather than patching original kext instructions.
- The device GopFramebuffer snapshot comes from Allenwdk/GopFramebuffer main 2848d67262707487eabdfc2eca4a84da49348bd2 and overrides the base catalog submodule during tree assembly.
- Camera frames and progress grids are diagnostic outputs. A decoded frame or completed decoder process does not independently prove a kernel fault or a successful iOS boot.
- The 560s image 137a998af2 from 2026-12-26 still drew the progress grid with --no-display-grid. The entry packer now requires a verified show\_grid-to-park branch in the probe log. Both renderers bypass pixel writes while preserving the watchdog event and fatal words. The aligned FAT16 payload module must forward no\_display\_grid to the probe in the build tree.
- 20261230-204526-608360008c reached the Home Screen \(frame 485\) on 16 KiB through CPU copy. For timed UI tests use --progress-grid --no-display-grid to retain the watchdog without painting the screen. 20261230-205213-c0f5c31dc0 verified this with 79 BootLog slots and 2100 copied frames. Widget extensions still crash and backboardd restarted. This does not qualify Metal or native direct scanout.
- 20261230-203031-2af90fa27e produced 46 fresh BootLog slots, SpringBoard 29 and backboardd 58. Adreno stopped at step 1 \(e00002c7\), direct scanout mapped 162306 times with zero flips. Select single-layer GOP copy on 16 KiB hosts while Adreno requires 4 KiB.
- 2026-12-24 capture 20261224-230510-0f000189c2-sync0-300: backboardd exited twice \(197.656s pid 65 and 238.667s pid 151\) after request\_power\_change; live pid 171 stack is CAWindowServer \_detectDisplays -&gt; AppleDisplay::new\_server -&gt; AccelServer::renderer -&gt; CAMetalContextCreate -&gt; CAMetalContextCreate\_block\_invoke. Display state stayed all zero and prepare calls=0, so the active blocker is Metal frontend loading rather than further blind IOMFB registration changes.
- 2026-12-25 capture 20261225-010704-2bc84085d9 \(source\_sha256 1cbef52c0ef407429234a80d3daa5fc76860b81c73fb03e2045320bab187d23d, image 2bc84085d948cf7edc938b9cf7508497ed797dffb95190d3a070d9b87bcfefcb\): native\_legacy\_display\_late\_probe now weak-calls sheng\_gpu\_power\_probe and the build gate requires \_sheng\_gpu\_power\_probe. The GPU probe ran and the addon mounted 6 files \(A files=6 wr=6 same=0 fail=0 err=0 mount=5/0\), but the probe stopped at GMUCTX step 1 running; \[display state\] stayed zero, prepare calls=0, and backboardd still exited four times with EXC\_ARM\_DA\_ALIGN \(169.188s pid 65, 212.881s pid 148, 268.995s pid 172, 303.074s pid 201\). No SpringBoard UI or Metal publication was observed.
- 2026-12-25 capture 20261225-013800-f4adf215f6 \(source\_sha256 20b45a9048dcd40fde62fedcdb6f62f32c408a4f32ff95417eba0a7eb771c83f, image f4adf215f644660e8ba2e6a5af0bfe1ff9056460ad761dbdc39b096e7c95ccd2\): the GMU context allocation no longer blocks at step 1. Persistent rows show X4 GPU m9 io=0 pw11 G1/0/0/0, X5 C s7 f0 l3 u2/1 pe0000005 o1 h505 g303, X6 pe0000005 o1 l44440016 g0303 h0505 b111013 v3 and X7 S skip c7/0 p0 s1 i1. The GMU SMMU context and clock bring-up completed, but ShengGmuBuildStartup returned AdrenoHfiStartupInvalid \(s1\), so cold start was skipped. No publishMetal/IOAcceleratorES was reached; \[display state\] stayed zero, prepare calls=0, and backboardd still exited with EXC\_ARM\_DA\_ALIGN \(169.761s pid 65, 206.405s pid 146, 258.427s pid 172\).
- The operator reported live iOS 27.0.1 Hello/Setup with zero SpringBoard, backboardd or kernel crashes in 20261226-100243-cb03916513. Only the archived image and entry metadata were available for local review.
- In 20261226-133242-137a998af2 the last process sample showed SpringBoard \(30\), backboardd \(50\) and Setup \(159\). The retained log showed no SpringBoard or backboardd crash or kernel panic. Green rails and cells obscure the UI in full250.jpg and full373.jpg.
- Capture 20261226-145609-db7f0ace07 used no\_display\_grid=true. Camera frame full500.jpg shows the live iOS 27.0.1 UI without green debug rails or cells. The operator confirmed touch response on the device.
- Capture 20261226-153442-e489940303 \(skip-setup volatile Data seed f186c2e9..., vsync=60, no\_display\_grid=true\) reached the Lock Screen with \[U\] Setup: absent. RGBA16F \(25936K\) swap offer/done remained 88-92 ms/frame with backboardd at 914/1000 CPU on single A520.
- Capture 20261226-163817-354bd819df \(rebased pairing pin after fixing rebase-pairing-pin.py to mutate merged instead of pin; optimized convertHalfRows with same-pixel cache, shadow diff, and 64-bit stores\) completed 961 swaps at 74-76 ms/frame; fb-half reported flush\_dcache64 f=56.7 ms and convertHalfRows c=13.6 ms.
- Capture 20261226-165052-9570df4607 \(vmm-present=0\) switched surfaces to 13824K BGRA8888 at 35-36 ms/frame \(576 swaps\), but GPU submissions dropped from 962 to 8; vmm-present remains 1 in board.toml until verified visually and on the GPU path.
- Capture 20261226-172657-704b6dfe68 \(after fixing build-gop-legacy-display.py to hash archive object SHA-256 instead of filenames + cpp\_cached&gt;=10\) linked single-barrier dc civac \(fb-flush=1\). fb-half reported m=0.26 ms, f=54.8 ms, c=14.1 ms, proving the 55 ms cost is A520 cache-maintenance bandwidth rather than kvtophys/barrier overhead.
- Capture 20261226-173757-d1f7607efd \(fb-flush=2 dc ivac on kIOMapReadOnly\) stopped at 113.8s on the first swap because ARMv8 dc ivac requires writable PTE permission. Rebuilt with writable mapping for fb-flush=2 and added fb-flush=3 \(no-flush floor test\) for A/B timing.
- Capture 20261226-184824-2b1c3da385 \(fb-flush=2 dc ivac on writable kIOMapCopybackCache\) ran 421s cleanly \(558 swaps, 561 GPU IBs, 73-77 ms/frame\); fb-half reported m=0.26 ms, f=53.6-54.4 ms, c=15.0 ms, saving only \~1 ms over dc civac.
- Capture 20261226-185711-a4a17768fa \(fb-flush=3 no cache maintenance\) regressed: fb-half reported m=0.26 ms, f=0 us, c=74.5-75.4 ms \(offer/done 78-86 ms, only 130 swaps vs 558-708\). The operator reported the device was too laggy to operate and felt slower. Skipping cache maintenance shifts the full cold DRAM read latency into convertHalfRows and is discarded.
- Capture 20261227-015550-27c82a4264 \(uptime 438s, skip-setup volatile Data seed + CPU-only icon-service plist with launchd\_unsecure\_cache=1\) rendered the Lock Screen wallpaper, clock and date, and the operator confirmed an operable Home Screen with visible icons and Settings opening.
- Capture 20261227-070719-ac6b933acd \(fb-bgra=1, sheng-dpu-scanout=2, unstripped NativeAdrenoMetalV2\) verified direct DPU scanout on hardware: \[direct scanout\] flips 10 mapped 18 mapfail 0 max 14338us mean 10130us, \[swap stats\] validated 10 copy 0 flips 10 latches 10 retires 10, and \[metal table\] UkeFramePacing hooks=1.
- 2026-12-28 display updates normalized 60 Hz refresh \(vsync=60\) and sheng- bootarg aliases in GopFramebuffer/LegacyDisplay, and added peridot-wallpaper-ios17-overlay.patch plus wallpaper addon packing scripts.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, userland presentation reaches the panel and backlight control is verified on hardware.

### Current limits {#display-limits}

- Direct DPU scanout has been verified for initial flips \(copy=0\), while sustained UI animation smoothness, backlight control and a properly signed \(non-launchd\_unsecure\_cache=1\) icon-service cache remain open.

### Next action {#display-next_action}

- Measure continuous UI animation frame pacing and touch-to-display latency under SMP + direct DPU scanout, and replace the debug-path icon-service cache with a signed macOS-generated cache.

### Evidence {#display-evidence}

- `source`: [Board legacy display archive builder for the D17AP 24A446 ABI.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-gop-legacy-display.py)
- `source`: [Peridot iOS 27 legacy display support implementation.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/LegacyDisplaySupport27.cpp)
- `source`: [Device source snapshot for the peridot GopFramebuffer override.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/drivers/GopFramebuffer/LICENSE)

## Input {#input}

`implemented`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- FocalTech FT3683G SPI V2 and Goodix Berlin-D fallback, board SPI wiring, reset and interrupt GPIOs, and the D17AP 24A446 HID ABI.
- QcomGeniSpi from the official component catalog and the peridot device patch series.

### Configuration {#input-configuration}

- configs/peridot\_defconfig enables XNU\_PERIDOT\_TOUCH. scripts/build-peridot-touch.py compiles GoodixBerlin.c, QcomGeniSpi and TouchProbe.cpp into libPeridotTouch.a.
- patches/xnu/device/peridot-touch-probe.patch is listed in the device patch series after the arch, SoC and OS series.
- package/TouchBoard.h and package/TouchProbe.cpp select QUPv3 wrapper 0xac0000, SE4 0xa90000, 4 MHz GENI SE\_DMA and apps\_smmu stream 0xa3 with VA64 bypass. FT3683G is probed before Goodix Berlin-D.
- scripts/build-gop-legacy-display.py builds drivers/ShengHidInput/NativeHidInput.cpp and package/HidInputProbe.cpp against scripts/hid-device-24A446-d17ap.json. IOHIDDevice::handleReport uses IOHIDReportType at vtable slot 181 with PAC diversity 0xd548.
- IOCatalogue::addDrivers registers an in-kernel IOHIDEventDriver personality for IOHIDInterface over SPI \(usage page 13, usage 4, probe score 100000\) to bypass DriverKit.
- peridot-sensor-hid=1 is implemented in package/PeridotSensorHid.cpp and hooked from patches/xnu/device/peridot-sensors-probe.patch at the end of bsd\_init; package/BootLog.c emits the \[sns-hid\] row only when peridot\_sns\_hid\_stage reaches 2.

### Procedure {#input-procedure}

- Build the touch archive from an assembled XNU tree that already contains a completed kernel object record.
- Inspect touch behavior through persistent logs or retained camera evidence without claiming a desktop milestone from input packets alone.

### Development findings {#input-findings}

- 2027-01-01: With sensor HID donor authentication metadata, 76 consecutive slots showed acc=10 as=1/0 then 1/1 stg=10 sub=18 call=0. Accelerometer startup recovered; sample delivery remains unverified.
- 2027-01-01: In the follow-up boot, 76 consecutive slots showed acc=6 as=0/0 stg=6 sub=16 call=104. The last marker precedes IOHIDDevice::start; no descriptor or return marker was observed. COM3 continued to 176.486301s.
- 2027-01-01: One instrumented fixedargs boot recorded stg=6 sub=16 call=104 in slots 3-78 \(6-156s\), all six ok/open pairs zero. IOHIDResource matched; the last published site covers the first accelerometer start call and its return interval. COM3 continued to 156.343389s. No desktop confirmed.
- 2027-01-01: COM3 ended at 28.174776s; persistent BootLog continued with SNS-HID stg=6 and no successful device starts recorded. No desktop was confirmed.
- The board kit owns the Goodix Berlin protocol code, TouchBoard mapping and TouchProbe integration. The device patch series contains the peridot touch probe hook.
- Capture 20261226-123509-daa0dabf2f logged tp:smmu a3 s5 b70, tp:dma 8d05e8000 8d05e7000, tp:fts 5672 fw 2b and peridot-hid: IOHIDEventDriver matched touch service.
- Capture 20261226-133242-137a998af2 logged tp:c1 through tp:c5 at 443.91?443.95s and hid:tx 1 through 3 with r=0 e=3. The reports returned success and the edge hook was installed.
- Capture 20261226-145609-db7f0ace07 with log-input=1 recorded tp:c1 through tp:c5 at 538.848–538.885s and hid:tx 1 through 3 with r=0 e=3. The operator confirmed that touch worked on the UI.
- \[hid\] events 0 0 1 0 0 0 195 1 results 0 0 0 0 0 0 0 0
- \[touch edge\] installed=1 contacts=25 from\_edge=1 skipped=0 install=3/220/256
- \[touch multi\] reports=0 max=1 lifts=25
- All 195 HID reports returned kIOReturnSuccess. The edge hook recorded 25 contacts and 25 lifts.
- NativeHidInput.cpp raised kEdgeY from 48 to 200 panel pixels \(1220x2712\) so natural bottom-edge swipe-ups carry FromEdgeTip \(prior swipe started at y=40322, 192 px above bottom 43392\).
- Capture 20261226-172657-704b6dfe68 logged \[touch edge\] installed=1 contacts=9 from\_edge=5 skipped=0 install=3/220/256 with tp:c1 to hid:tx 1 latency \~0.37 ms. The operator confirmed Lock Screen swipe-up unlock and sliding work, though rendering remains very laggy.
- 2026-12-31 round m3bt-20261231-1130-ds1 tested peridot-sensor-hid=1 as a single variable on top of the peridot-bt=1 baseline \(image sha256 4fcb9af3c0fc37d30ee13514aa9e03878b236ccb90933a3173ae8ed829179836, 994-byte cmdline, kernel sha256 2387229814b530ddcccbd6a978df976801b267caa0cb80d7db1f51ef6452b29c, capture F:\\other\_project\\UniXNU-Group\\UniXNU-peridot\\out\\captures\\20261231-150154-4fcb9af3c0\). The device returned to bootloader at 223.88s and recovered Android at 262.48s; the persistent BootLog untagged-19bd292a \(boot\_id 431827242, slots\_written=1, msgbuf 15511 bytes\) ends at \[ 22.496116\]: sheng-log: process stack capture enabled, latest.txt has only \[sensor\] SENSOR-f348: uninit, and summarize\_capture found no \[sns-hid\] row, no HID device enumeration or reports, dfps st=0, flips null, and no panic or SMMU fault. The desktop was never reached, so \[sns-hid\] telemetry, HID enumeration and reporting, and any conflict with QSH/SSC sampling remain unverified.
- peridot-sensor-hid=1 runs v1-v5 and controls ctl/ctl2 showed that the earlier BootLog window unchanged/excluded results came from missing log=1 in the cmdline of v2, v3, v4 and ctl \(the BootLog writer is only enabled by log=1; v1 lacked sheng-lite=1 and returned to fastboot at 58.31s; v5 also lacked sheng-gpu-preempt=0\). ctl2 with log=1 but without peridot-sensor-hid=1 wrote a new persistent log and reached the desktop \(flips=6122, copy=0, dfps st=4, bt stg=6 err=0, GPU hangs=1\), while v7 with log=1, sheng-lite=1, sheng-gpu-preempt=0 and peridot-sensor-hid=1 still hung at \~22.5s. Both the committed synchronous kext-load probe and the threaded probe variant \(archived as stage-c-sensorhid-uncommitted-wip.patch in the round artifacts and reverted\) reproduce the same hang.
- 2026-12-31 unified verification image a8d935e4fad7 \(Iris firmware addon + sensor-hid patch on top of B6, captures 20261231-230803-a8d935e4fa and 20261231-231334-a8d935e4fa\) ran two temporary boots with peridot-sensor-hid=1 and peridot-iris=1 on cbaedb69. Both rounds passed the OKAYperidot probe, downloaded the full 128,106,496-byte image and acknowledged boot, then returned to Android at 234.91s/236.14s \(uptime 29.77s/30.19s, slot \_b\) without returning to fastboot; no fresh persistent BootLog was written \(window unchanged, boot\_id 429498340, 79 slots, 156s from an earlier image\) and no CDC port appeared in round 2 \(0-byte capture\). No \[sns-hid\] row was observed, so telemetry, the 22.5s startup hang and HID enumeration remain unverified on this image.
- 2026-12-31 Round A-D single-variable isolation on cbaedb69: Round A \(B6 image df50445f, 1000-byte cmdline without the two new switches, base addon 20633cc8\) and Round C \(unified kernel 443f3f4c with the same B6 cmdline and addon\) both booted, wrote new persistent BootLog windows \(Round A untagged-19d6bc61 boot\_id 433503329 with CDC 592,512 bytes; Round C untagged-1a0be770 boot\_id 436987760 with CDC 598,727 bytes\) and returned directly to fastboot with cryptex stage=5 status=0, dfps st=4 hz=58.7-&gt;117.5 err=0, bt stg=6 err=0, wpss ath11k stg=5 on ch=102 with link=- bss=0 and zero panic lines in msgbuf; neither log contains an \[iris\] or \[sns-hid\] row. Round B \(unified kernel, 980-byte cmdline with peridot-iris=1 and peridot-sensor-hid=1, base addon\) and Round D \(unified kernel, 998-byte cmdline with both switches plus gpu-delay-ms=9000, Iris addon 8e5bce4d\) both acknowledged boot, then returned to Android at 234.56s and 236.16s with an unchanged BootLog window and 0-byte CDC capture, so the Iris addon and gpu-delay-ms are excluded and the two new boot switches and their probe paths are the remaining difference; no kernel or serial output exists from the failing rounds.
- 2027-01-01 correction: dual-switch BootLog 438716622 has 76 SNS-HID rows at stg=6 ld=0 pers=1 with all six ok flags zero; only CDC ended at 28.174776s. Expose sub and call in BootLog to distinguish matching, device startup and sink registration; exact stall site and USB causality remain unverified.

### Completion criteria {#input-completion}

- Touch contacts and buttons reach the intended iOS input stack with correct coordinates, and interaction on a running desktop is verified on hardware.

### Current limits {#input-limits}

- sensor-hid was observed only to the bring-up thread start. No \[sns-hid\] row, native\_modload\_kext\_waits, watchdog busy/lost, HID enumeration or reports were captured; both switches were on, so the 28.17 s stop cannot be attributed to sensor-hid alone.
- The edge hook accepts IOHIDEventDriver and AppleUserHIDEventService. The later capture lacks a driver match line, and the logs alone cannot establish UI gesture response.
- The operator reported no UI response in 137a998af2. The probe now publishes Built-In, DisplayIntegrated and 32-bit PrimaryUsagePage 0x0d and PrimaryUsage 4 on IOHIDEventDriver and its IOHIDInterface parent.
- peridot-sensor-hid=1 is not verified: the probe freezes the kernel at about 22.5s before the desktop, so HID device enumeration, sensor reports, QSH/SSC coexistence and desktop impact could not be measured.
- 2026-12-31 unified image a8d935e4fad7 produced no fresh persistent BootLog or CDC serial output across two rounds, so it is not known whether the startup hang remains, changed or was masked by an earlier boot failure; no \[sns-hid\] telemetry was observed.
- 2026-12-31 Round A-D isolation: sensor-hid remains unverified. Round A \(B6 image\) and Round C \(unified kernel with the B6 cmdline, no peridot-sensor-hid=1\) both booted to the desktop with new persistent logs and CDC output, while Round B and Round D, the only rounds carrying peridot-sensor-hid=1, produced no kernel or serial output; the failing rounds also carried peridot-iris=1, so they cannot separate the sensor-hid probe from the iris probe.
- 2027-01-01 final round observed sensor-hid only up to the bring-up thread start: no \[sns-hid\] row, no native\_modload\_kext\_waits, no watchdog busy/lost, no HID enumeration or reports, and the stop moved from about 22.5 s to 28.17 s but did not disappear. Both switches were on, so this round cannot attribute the 28.17 s stop to sensor-hid or Iris.

### Next action {#input-next_action}

- Measure gesture response time and verify multi-finger input with log-input=1. The verified run recorded at most one finger per report.
- With the deferred probe the boot now reaches 28.17 s but still has no \[sns-hid\] row; run a single-switch peridot-sensor-hid=1 boot and capture the bring-up thread and HID path before adding more delay.
- Run peridot-sensor-hid=1 alone on image 3d0476ac \(deferred probe, B6 arguments plus vm\_compression\_limit=163840\) and capture the \[sns-hid\] row before testing Iris alone.

### Evidence {#input-evidence}

- `source`: [Goodix Berlin touch protocol implementation.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/GoodixBerlin.c)
- `source`: [Peridot touch board integration and probe.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/TouchProbe.cpp)
- `source`: [peridot-sensor-hid boot-arg probe, IOHIDFamily kext loading and sensor HID device spawn \(currently hangs on hardware\).](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/PeridotSensorHid.cpp)
- `source`: [bsd\_init hook calling peridot\_sensor\_hid\_probe and related weak-import probes.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/patches/xnu/device/peridot-sensors-probe.patch)
- `device`: [Unified verification record: two temporary boots of image a8d935e4fad7 on device cbaedb69 returned to Android without a fresh persistent BootLog or CDC serial output; sensor-hid telemetry and startup hang status remain unverified.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20261231-unified.md)
  Command: <code>PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 python -B scripts/peridot-timed-test.py --serial cbaedb69 --boot a8d935e4fad7335cf09c55a0aa430486f8bb89971bf90c2ccb47deea6ac8ae90 --artifact-dir F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/images --source-kernel F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/evidence/kernel.macho --host-deadline-seconds 600</code>. Revision: `1c406dab70425fe911cc34bbdb14bde4b81f16c4`.
- `device`: [Base plus reviewed sensor ABI patch. Fresh boot\_id 433936883, slots 3-9 acc=10 as=1/0, slots 10-78 acc=10 as=1/1. No kernel panic signature observed. Sampling unverified.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20270101-sensor-abi.md)
  Command: <code>python -B -u F:/other_project/UniXNU-Group/.unixnu-work/scratch/task_af7f16091c26-r1-dc56b353/test.py boot</code>. Revision: `e89f6d39e26009eac1e1f7a6be4dacbf946fb200`.
- `device`: [Base plus reviewed acc instrumentation. Fresh boot\_id 435442549, slots 3-78 acc=6 as=0/0, no confirmed accelerometer start or specific failure code. COM3 311848 bytes.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20270101-acc-start.md)
  Command: <code>python -B -u F:/other_project/UniXNU-Group/.unixnu-work/scratch/task_c35418ccd993-r1-f66247bb/test.py boot</code>. Revision: `806e2f8fdf3ec1ca3c0ccd6665401ad3be328368`.
- `device`: [Base revision plus HID instrumentation. Fresh boot\_id 434429575, 79 slots, 76 stable at 16/104, zero successful starts. COM3 171575 bytes. Exact location inside start unresolved.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20270101-hid-stage6-call.md)
  Command: <code>python -B -u F:/other_project/UniXNU-Group/.unixnu-work/scratch/task_681c3c76a43c-r1-bc4e4cfc/test.py boot</code>. Revision: `4da18c6b801b3cf102c670220abc1187253d346f`.
- `device`: [Temporary boot of image 3d0476ac with peridot-sensor-hid=1 and peridot-iris=1 reached 28.17 s: CDC printed 'peridot-sns-hid: bring-up thread started' at 24.176 s but no \[sns-hid\] row, no HID enumeration or reports, and no \[iris\] row; the run stopped without a desktop.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20270101-defer-r2-fixedargs.md)
  Command: <code>python -B F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/isolation/round_boot.py --serial cbaedb69 --image F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/peridot-xnu-entry-ram-only.img --entry F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/entry.json --outdir F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/capture --label defer-r2-fixedargs --window-seconds 300 --cdc-script F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/capture_cdc_unified.ps1 --cdc-seconds 330 --ignore-ports COM5,COM6</code>. Revision: `d9b5df13f8b05e64703fcbd25b70250d0348a651`.
- `device`: [CDC ended at 28.174776s. Persistent window untagged-1a2648ce heartbeat matches boot\_id 438716622 at 156s; SNS-HID stg=6, USB tx=48532, flips=0 and msgbuf through 178.374402s.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20270101-defer-r2-fixedargs.md)
  Command: <code>python -B F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/isolation/round_boot.py --serial cbaedb69 --image F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/peridot-xnu-entry-ram-only.img --entry F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/entry.json --outdir F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/capture --label defer-r2-fixedargs --window-seconds 300 --cdc-script F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/capture_cdc_unified.ps1 --cdc-seconds 330 --ignore-ports COM5,COM6</code>. Revision: `d9b5df13f8b05e64703fcbd25b70250d0348a651`.

## video {#video}

`implemented`

### Hardware and dependencies {#video-inputs}

- Qualcomm Iris VPU30 \(vpu30\_2v.mbn, ELF32 relocatable, 2.33 MiB\) H.264 encoder on SM8635 cliffs, including its GCC/VideoCC clocks, RPMh video rails, SMMU streams and HFI2 firmware interface.
- libPeridotIris.a built by scripts/build-peridot-iris.py and force-loaded through configs/peridot\_defconfig \(CONFIG\_XNU\_PERIDOT\_IRIS=y\); patches/xnu/device/peridot-iris-probe.patch calls the weak peridot\_iris\_probe from bsd\_init.

### Configuration {#video-configuration}

- peridot-iris=1 enables package/PeridotIris.cpp; peridot\_iris\_probe starts irisWorkerThread, which waits 3s, loads /private/var/ngpu/firmware/vpu30\_2v.mbn, waits for WPSS, sets up SMMU queues and only then publishes the PeridotIris IOService and ARMED state.
- package/BootLog.c emits the \[iris\] persistent row through the weak peridot\_iris\_status\_text symbol and filters out the uninit state.

### Procedure {#video-procedure}

- Build and boot a single-variable image on the peridot-bt=1 baseline with peridot-iris=1; read the \[iris\] row from the persistent BootLog and check SMMU fault, GPU recovery and display swap statistics.

### Development findings {#video-findings}

- 2027-01-01 final image 3d0476ac carried the Iris addon 8e5bce4d \(9 entries, vpu30\_2v.mbn\) and peridot-iris=1. CDC showed \[INIT\] IRIS-f393: uninit, no \[iris\] row; output ended at 28.174 s before the desktop. Firmware load, rails, clocks, SMMU and HFI were not observed.
- 2026-12-31 round m3bt-20261231-1130-ds1 ran peridot-iris=1 as the only new peripheral switch on top of the peridot-bt=1 baseline \(image sha256 7d0a31694cb3223eca3033a8e2ff40f220ece428a16d49a33717f5c4352e883c, 988-byte cmdline, capture F:\\other\_project\\UniXNU-Group\\UniXNU-peridot\\out\\captures\\20261231-151725-7d0a31694c\). The persistent BootLog untagged-1a27ec1c \(boot\_id 438823964, 79 slots, 156s\) reported \[iris\] IRIS-f393: stg=1 err=-1 cst=0x0 hfi=0/0 irq=0 fsr=0/0 uc=0 hw=0 test=0\(yuv=00/00/00\) ver=-, so the worker stopped in stage 1 firmware load before rails, clocks, SMMU mapping or HFI.
- loadFirmwareFile retries vnode\_open of /private/var/ngpu/firmware/vpu30\_2v.mbn for 60s and returns false with lastErr=-1 when the file is unavailable; no vpu30\_2v.mbn exists in the repository, UniXNU-peridot/out, the round artifacts, the WSL pack-root or /home/sypw/.cache/peridot27, so the firmware was not staged for this boot. The msgbuf ring wrapped to 131072 bytes and lost the early S1 logf lines, while the persistent \[iris\] row preserved the stage and error.
- The same capture showed no regression from the iris switch: flips=6626, copy=0, \[dfps\] st=4, summarize\_capture hangs\_faults=0, SMMU\_fault=0, panic=0, \[bt\] stg=6 err=0, \[wpss\] ath11k stg=0; the device returned to bootloader at 178.54s and Android reported boot at 216.79s slot \_b.
- 2026-12-31 Iris firmware staging \(offline\): scripts/pack-iris-firmware-addon.py appends the pinned 2,331,336-byte vpu30\_2v.mbn \(SHA-256 6eea23c7c5e93be08b5b4032c86c5893d4992aabd50143ef7d48d6a169c0ae4a, LineageOS 23.2 peridot ODM dump published by redzrush101/firmware-xiaomi-peridot\) to an existing NGPUADD2 addon as firmware/vpu30\_2v.mbn mode 0644, so native\_gpu\_addon\_install writes /private/var/ngpu/firmware/vpu30\_2v.mbn. The base 8-entry addon of 3,284,480 bytes grows by 840,744 bytes \(840,691 of zlib level 9 payload plus 53 of entry header, name area and padding\) to 4,125,224 bytes with SHA-256 8e5bce4d9db117c730f79b8070f1ba6fd769a59547dbaf7ecb2f98f43f55668f; tests/peridot/test\_iris\_firmware\_addon.py covers the pinned constants, append and replace semantics and the CLI, and runs on every push in .github/workflows/porting-record.yml.
- 2026-12-31 unified verification image a8d935e4fad7 \(Iris addon staged in the GPU addon plus peridot-iris=1 on top of B6, captures 20261231-230803-a8d935e4fa and 20261231-231334-a8d935e4fa\) ran two temporary boots on cbaedb69. Both rounds passed the OKAYperidot probe, downloaded the full 128,106,496-byte image and acknowledged boot, then returned to Android at 234.91s/236.14s \(uptime 29.77s/30.19s, slot \_b\) without returning to fastboot. No fresh persistent BootLog was written \(window unchanged, boot\_id 429498340, 79 slots, 156s from an earlier image\) and no CDC port appeared in round 2 \(0-byte capture\), so no \[iris\] stage row was observed and the firmware load stage remains unknown for this image.
- 2026-12-31 Round A-D single-variable isolation on cbaedb69: Round D \(unified kernel 443f3f4c, 998-byte cmdline with peridot-iris=1 and peridot-sensor-hid=1, Iris addon 8e5bce4d carrying vpu30\_2v.mbn\) acknowledged boot and then returned to Android at 236.16s with an unchanged BootLog window and a 0-byte CDC capture, exactly like Round B \(base addon 20633cc8, 980-byte cmdline with both switches\). Round A \(B6 image df50445f\) and Round C \(unified kernel with the B6 cmdline, no Iris switch\) both booted and wrote new persistent logs, so the Iris addon and its staged firmware are not the cause of the silent boots and the \[iris\] stage row remains unobserved.
- 2027-01-01 final image 3d0476ac carried the Iris addon 8e5bce4d with vpu30\_2v.mbn and peridot-iris=1. CDC printed \[INIT\] IRIS-f393: uninit and no \[iris\] row; kernel output ended at 28.174 s before the desktop. Firmware installation, stage 1 load, rails, clocks, SMMU, HFI and the self-test remain unobserved on this image.

### Completion criteria {#video-completion}

- The VPU30 firmware loads, video rails and clocks power up, SMMU mappings are established without faults, HFI initializes and the H.264 self-test passes without regressing display or GPU metrics.

### Current limits {#video-limits}

- IRIS stayed uninit and no \[iris\] stg/err row was captured. With both switches on, the 28.17 s stop cannot be separated from sensor-hid; the staged addon was not observed being installed by the running kernel.
- peridot-iris=1 is not verified: stage 1 fails with err=-1 because vpu30\_2v.mbn is missing, so firmware load, power state, SMMU SID mapping, HFI and H.264 encode remain untested; only absence of SMMU/IO-PGFAULT and non-regression of the desktop metrics were confirmed.
- The 2026-12-31 unified image a8d935e4fad7 with the staged firmware produced no fresh persistent BootLog or CDC serial output in two temporary boots, so it is not known whether stage 1 passes with the firmware present or an earlier boot fault masked the \[iris\] row.
- Round D staged the firmware in the GPU addon \(gpu\_addon\_sha256 8e5bce4d, 9 entries\) and still produced no kernel or serial output, so whether vpu30\_2v.mbn reaches /private/var/ngpu/firmware/ and moves stage 1 past the firmware load is unverified; the staged addon was never observed being installed by a running kernel.
- 2027-01-01 final image 3d0476ac printed IRIS-f393: uninit and no \[iris\] stg/err row, so the firmware load and all later Iris stages remain unverified. The 28.17 s stop cannot be attributed to Iris or sensor-hid because both switches were on.

### Next action {#video-next_action}

- After the sensor-hid path is separated, boot the unified kernel \(image 3d0476ac\) with peridot-iris=1 alone and read \[iris\] stg/err; the earlier Round B/D silent boots are no longer the current failure mode.
- Once peridot-iris=1 boots, confirm native\_gpu\_addon\_install writes /private/var/ngpu/firmware/vpu30\_2v.mbn and read the \[iris\] stage row to observe S2 rails, S3 clocks, S4 SMMU mapping and the self-test.

### Evidence {#video-evidence}

- `source`: [Iris VPU30 probe, firmware load, power/SMMU setup and HFI implementation.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/PeridotIris.cpp)
- `source`: [Builds libPeridotIris.a for the peridot kernel.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-peridot-iris.py)
- `source`: [bsd\_init hook calling peridot\_iris\_probe.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/patches/xnu/device/peridot-iris-probe.patch)
- `device`: [Unified verification record: two temporary boots of image a8d935e4fad7 with the firmware staged in the GPU addon and peridot-iris=1 returned to Android without a fresh persistent BootLog or CDC serial output, so no \[iris\] stage row was observed.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20261231-unified.md)
  Command: <code>PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 python -B scripts/peridot-timed-test.py --serial cbaedb69 --boot a8d935e4fad7335cf09c55a0aa430486f8bb89971bf90c2ccb47deea6ac8ae90 --artifact-dir F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/images --source-kernel F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/evidence/kernel.macho --host-deadline-seconds 600</code>. Revision: `8c9569a2368d08e0b5c24aa1dcd9ee94430b58cf`.
- `device`: [Temporary boot of image 3d0476ac with the Iris addon 8e5bce4d and peridot-iris=1 printed \[INIT\] IRIS-f393: uninit; no \[iris\] row was observed and the run ended at 28.174 s before the desktop.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20270101-defer-r2-fixedargs.md)
  Command: <code>python -B F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/isolation/round_boot.py --serial cbaedb69 --image F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/peridot-xnu-entry-ram-only.img --entry F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/entry.json --outdir F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/capture --label defer-r2-fixedargs --window-seconds 300 --cdc-script F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/capture_cdc_unified.ps1 --cdc-seconds 330 --ignore-ports COM5,COM6</code>. Revision: `d9b5df13f8b05e64703fcbd25b70250d0348a651`.
- `device`: [Temporary boot of image 3d0476ac with the Iris addon 8e5bce4d and peridot-iris=1: CDC showed \[INIT\] IRIS-f393: uninit and no \[iris\] row; output ended at 28.174 s before the desktop, so firmware load, rails, clocks, SMMU and HFI were not observed.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20270101-defer-r2-fixedargs.md)
  Command: <code>python -B F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/isolation/round_boot.py --serial cbaedb69 --image F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/peridot-xnu-entry-ram-only.img --entry F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/archive/entry.json --outdir F:/other_project/UniXNU-Group/.unixnu-work/artifacts/20261231-unified-verify/isolation/defer-r2-fixedargs/capture --label defer-r2-fixedargs --window-seconds 300 --cdc-script F:/other_project/UniXNU-Group/.unixnu-work/scratch/20261231-unified-verify/capture_cdc_unified.ps1 --cdc-seconds 330 --ignore-ports COM5,COM6</code>. Revision: `d9b5df13f8b05e64703fcbd25b70250d0348a651`.

## GPU {#gpu}

`implemented`

Components: `Adreno735`, `Adreno740`, `AdrenoMetal`, `AdrenoFirmware`, `AdrenoPM4`, `AirNir`, `Sm8635Platform`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 735 / SM8635 Cliffs GPU, GMU, ZAP and SQE firmware, GPU OPP table, SMMU streams and power votes.
- Adreno740, AdrenoMetal, AdrenoFirmware, AdrenoPM4, ArmSmmu4K and AirNir from the official catalog. Sm8635Platform is the SM8635 chip kit selected by board.toml and referenced by Adreno740 after the standalone chip split.

### Configuration {#gpu-configuration}

- board.toml \[gpu\] records the Adreno735 model, register bases, SMMU stream IDs, UBWC parameters, power levels and pinned GMU, SQE and ZAP firmware hashes.
- The chip repository's configs/sm8635.config enables XNU\_NATIVE\_ADRENO. UniXNU-sm8635-common kits/Sm8635Platform implements SM8635 GMU, command database, SMMU and LLCC, while package/ keeps peridot power diagnostics and GPU memory-pool glue.
- scripts/data/peridot-gpu-inputs.json and scripts/prepare-peridot-gmu.py prepare board firmware and generated GPU inputs. scripts/build-adreno740-kits.py and build-adreno740-accelerator.py assemble the board archives.

### Procedure {#gpu-procedure}

- Stage firmware hashes matching board.toml \[gpu.firmware\_pins\] locally. Do not commit vendor firmware blobs.
- Build against the Adreno740 and AdrenoMetal snapshots under drivers/ and the XnuPrelink snapshot under kits/XnuPrelink.

### Development findings {#gpu-findings}

- The Sm8635Platform chip kit supplies SM8635-specific GMU, SMMU, LLCC and command database behavior; peridot package/ supplies board GPU power, memory-pool and diagnostic glue.
- AdrenoMetal is still selected by this development board for legacy GPU experiments. It is a deprecated catalog path and does not establish a working Metal desktop.
- GPU power, GMU, SMMU and memory-pool support remains experimental.
- 2026-12-24 NativeMetal V2 addon built from Allenwdk/NativeMetal feat/a735-bringup d3eaca6c8faf0c87b8176e7aae148ea77a66ee7d and Mesa pin 85fda3b36405bcaea8bffc64aa4f2651dc90770d \(tree b72ff1eb2138026ed6aba524770899faabf7d7c8\), targeting arm64e-apple-ios27.0. Plugin CDHash 41d29180e23829e05e9e51d7cff8ff174278cb6a, AIR worker CDHash a4a243706d7deff80bad4db2fbdb047143c20000. The NGPUADD2 addon has 6 entries, 2,643,032 bytes and SHA-256 6069692a27a340b5b80e765e7e4a6367793497934b2956076b7130c9b2f1ba4d; owner trust preserves both D17AP modules and appends one owner module \(SHA-256 05ab3870b8f2f2d5270cddc3294f08a284608038ea36dc3e205abc1436390889\).
- board.toml requests sheng-gpu-metal=2, sheng-gpu-addon=1 and log-gpu=1. Capture 20261225-010704-2bc84085d9 booted image 2bc84085d948cf7edc938b9cf7508497ed797dffb95190d3a070d9b87bcfefcb with a fresh OKAYperidot probe and a temporary fastboot boot. The GPU probe executed \(X4 GPU m9 gcc=ok cc=ok sm=ok gp=skip io=0 pw11\), the addon mounted 6 files \(A files=6 wr=6 same=0 fail=0 err=0 mount=5/0\), and persistent BootLog attribution passed. The probe then stopped in NativeAdrenoGmuContext::Allocate at GMUCTX step 1 running: NativeAdrenoGmuAllocator::allocate requests the 0xffc000-byte icache as physically contiguous memory, which can stall on fragmented device memory before the GMU SMMU can map scattered pages. No Metal publication, IOAcceleratorES, CAMetalContextCreate success, prepare calls, or desktop UI was observed.
- Capture 20261225-013800-f4adf215f6 booted image f4adf215f644660e8ba2e6a5af0bfe1ff9056460ad761dbdc39b096e7c95ccd2 \(source 20b45a9048dcd40fde62fedcdb6f62f32c408a4f32ff95417eba0a7eb771c83f\) with the same addon. NativeAdrenoGmuAllocator::allocate now requests scattered pages and NativeAdrenoGmuContextPayloads returns the backing descriptors for write-combined CPU mappings. The GMU context reached Ready and the clock sequence completed \(C s7 f0 l3 u2/1, G1/0/0/0\), but the probe skipped cold start because ShengGmuBuildStartup returned AdrenoHfiStartupInvalid \(s1\). No GPU submission, Metal publication, IOAcceleratorES, prepare calls or desktop UI was observed.
- Capture 20261225-021852-3acbe52519 booted image 3acbe52519ed700ea1f2170c56b63636229e0f70de4e0412fe51ead36abc4352 \(source 49ae8fd3df8020c9f5c16d6860cb35c8e3d115cb149141c4ca68917ebaab3160\). The recorded GPU OPP table is now ascending, prepare-peridot-gmu.py rejects non-ascending inputs, and build-adreno740-kits.py builds firmware.o for the arm64e kernel target instead of arm64-apple-ios17.0; llvm-nm confirms \_native\_adreno\_firmware\_image is a strong external symbol in the arm64e slice. The probe transiently reported X7 S running, proving the cold-start call was reached. The final rows were X4 GPU m7 G1/0/0/0&gt;G1/1/0/0, X6 P1 g0 k0 e0 t0 n0 0ms s0 h0 r0 and X7 S6 ph5 h1 f0 H0 r00 a0 c0 v1: the complete firmware hash verified and CM3 reset was released, but ShengGmuLoadAndStartHfi timed out at phase 5 with FW\_INIT\_RESULT=0 and neither firmware nor HFI readiness observed. No publishMetal, IOAcceleratorES, prepare calls or SpringBoard UI was observed.
- Capture 20261225-025841-0b8a12551d booted image 0b8a12551d5bd2c7932ca8b126b12c3113cd7b597de7a3fe26abc409ce381cbc \(source d8cc1aa2fb1e01d1e1b754e1d96e95cc15c2921b118a467c3e3def86ca9dedd6\). The generator now selects the A735 RSC/PDC branch \(HIDDEN\_TCS\_CMD0\_DATA+4=0x80000000 and sequencer memory 0x600..0x610\) and rejects the A740 sequence; the generated header matches the known Adreno 735 startup values. Persistent attribution passed, but the probe still ended at X4 GPU m7 G1/0/0/0&gt;G1/1/0/0, X6 P1 g0 k0 e0 t0 n0 0ms s0 h0 r0 and X7 S6 ph5 h1 f0 H0 r00 a0 c0 v1. This rules out the RSC/PDC branch as the sole blocker; the next hypothesis is that the scattered GMU payload pages are not visible to the GMU through the CPU write-combined views before CM3 release.
- Capture 20261225-024058-cc7af0f8d8 tested an earlier payload cache flush in the GMU barrier. It stalled at X7 S running and the persistent log only reached 10s before an approximately 420s idle watchdog, so that experiment was reverted. The failure is consistent with flushing a full 16 MiB from the first physical address of each scattered payload on every barrier rather than cleaning the actual physical spans.
- Capture 20261225-032633-a7c841d453 booted image a7c841d453d780248f721a380c2e246d2350d65018ae6a7fbff1648f0db156a6 \(source 9518988df017d901e9f15e3c382434bf9bab826e0d66e0083a4a4538287eaba8\) with per-span clean/invalidate in every GMU barrier. The \[wc\] row recorded 77 passes, 6 ms and 128 MiB, so the maintenance did execute, but the probe still stayed at X7 S running; the persistent log stopped at 10s and the device returned to bootloader at 460s through the idle watchdog. That per-barrier maintenance path is removed. NativeAdrenoGmuAllocator::allocate now calls makeWriteCombined\(\) on each payload so the page attribute, not just the caller's mapping option, is non-cacheable and no per-use flush is required.
- Capture 20261225-034310-d6e95ccc1d booted image d6e95ccc1d2ac9cd50dbe77421ab5b8d47e253a1c811145566254bc47ea231da \(source 0e16a683d3b6577af1a61446abbb057278697dcfdd088024a48b26b9f5addefe\) with the write-combined payload allocation. \[maint\] showed alloc 10/32888 and \[wc\] showed 47 passes, 1 ms and 32 MiB, so the extra five allocation maintenance passes completed and no per-barrier flush remained; the probe still stopped at X7 S running, the persistent log ended at 10s, and the device returned to bootloader at 460s through the idle watchdog. Added an optional ShengGmuConfig progress callback so the next image reports the last cold-start phase before a hang.
- Capture 20261225-035803-b95965e8c8 booted image b95965e8c8e2f1180a26cd551cdab1127a8e8739dda1e3c81dcfc279ba5cd691 \(source f0bb560b598c4dd8ab281b8a13efcd39b56c59093350f3fa074d32a289a9b4c3\) with the progress callback. Persistent X7 reported S phase 5, \[maint\] alloc 10/32888 and \[wc\] 47 passes, 1 ms, 32 MiB; the probe never returned from phase 5 and the device returned to bootloader at 460s through the idle watchdog. The GMU context is now moved from bank 1/ASID 1 to the free bank 2/ASID 3 used by the successful Adreno 735 reference, with stream 5 still routed through SMR slot 2.
- Capture 20261225-041236-451813029e booted image 451813029e6c0f0d8b3690c571bbd2415f5fc6b723d8c5211d8ba8ec50b4eeb2 \(source 3d8d70c3a65125d1eb4c9b98aebc935d60020b21a356fa3c8e548f7c2f46b3fd\) with GMU context bank 2/ASID 3. X7 still reported S phase 5 and the device again returned to bootloader at 461s through the idle watchdog, so bank selection is not the phase 5 blocker. Added poll subphases 1..7 \(fault check, register read, barrier, wait\) and reset subphases 1..4 to the progress callback for the next image.
- Capture 20261225-042714-9df485dd5c booted image 9df485dd5cc17057b812cb2a29d454bb815de8e3623ffddfa0485ac9b0cd3d80 \(source f37162235514419f86d869bc07ef81b1b7f0e4b6492c2532c5f4bb787677b2da\) with the poll/reset subphase callbacks. Persistent X7 reported S poll 6, meaning the fault reads, FW\_INIT\_RESULT read and barrier all returned and execution reached the 100 us wait in poll\(\); the probe did not return from phase 5 before the idle watchdog. The 100 us wait now uses a local mach\_absolute\_time bounded spin instead of IODelay, whose timer sleep can be rounded far beyond the poll budget on this single-CPU bring-up configuration.
- Capture 20261225-044333-f9eec6e06c booted image f9eec6e06c8c7221dcb492e224f3664cf5431f1827d4f1e10a5cdb69072170c0 \(source 3271b727b5acd6a39934422c2ef653a647a62e520df9d9803f66d69706842a07\) with the bounded GMU poll wait. Persistent X7 became S0 ph7 h1 f100 H1 r11 a0 c1 v0 and X6 became P0 g8 kc6 e0 t0 n4 0ms, so GMU cold start and the startup HFI exchange succeeded. X4 showed G1/0/0/0&gt;G0/1/0/1. The probe then remained inside gpuOn\(\) until the idle watchdog, where the first blocking HFI vote still used IODelay through hfiWait. That wait, the OOB ack poll, preempt retry and ring fallback now use the same bounded spin, and gpuOn reports vote/oob/start stages on X7.
- Capture 20261225-045757-3e67ef0fd3 booted image 3e67ef0fd3bb4c418c787b1c42cfe83f59a4374dc789768ccb52b19858b427bb \(source df82614536148108be8eda2e50bb276174ee03d2b9abe6528312f43e725a3351\) with the bounded GPU-on waits. X5 showed X v0/0 o3 x3&gt;0 cf8222800 R00000001 H8 P1/1, confirming the initial HFI vote and OOB handshake, and X7 reached S gpuOn start. X6 stopped at Q step 1 running, which is NativeAdrenoGpuContext::bringUp Allocate. That path still requested physically contiguous buffers, including the 2.1 MiB Adreno735 preemption record, which can scan fragmented memory for a very long time. The GPU context buffers now allocate scattered pages, return their descriptors for the full CPU mapping, and report per-buffer progress codes.
- Capture 20261225-051357-f106dc0edd booted image f106dc0eddd1ea38d216f1efc9731e2821790dfbd43f44223ea1d8ce7b3081cb \(source a1a1b95a25be5315f8b1904c74a089e1e73541aca325038743588995585695e3\) with scattered GPU context buffers. Q reached s7 st0 k0/0 p5e1 r4v1 n82, GPU context and ring were programmed, and CP init was submitted at C6sent R800005 I200 F0 r0/11 m0/0 s400. The CP never advanced RPTR from 0 to WPTR 11; the probe timed out and heartbeat rows showed the same R800005 with r0/11. Backboardd and SpringBoard both ran and produced stacks, but without a published Metal service. A follow-up boot with sheng-gpu-llcc=0 still produced R800005 and r0/11, so LLCC configuration is not the CP blocker. The CP wait timeout now logs CP\_INTERRUPT\_STATUS, CP\_PROTECT\_STATUS, CP\_STATUS\_1 and CP RB/SQE register readbacks.
- Capture 20261225-054538-dc97a1eb5c booted image dc97a1eb5c8b58ecb203f4a4f7929d9425c83a4660a639374c58de086db948e2 \(source 4aeebc0b747add881513af45f42bfdf4819e05d5b64d0fd46ef00194efe30ee6\) with CP wait diagnostics. UKE GPU CP wait reported status=1 seen=0 R=800005 I=200 F=0 CI=80 CP=0 S1=80000006 RB=200000 RC=20c SB=100000 SC=1. CP\_INTERRUPT\_STATUS bit 7 is CP\_ILLEGAL\_INSTR\_ERROR, while the RB base/control and SQE base/enable readbacks are correct. The GPU context buffers were still default-cacheable and ring/SQE publication used only DSB, so the CP may have read stale zero memory. Those buffers now use makeWriteCombined\(\), matching their Normal non-cacheable SMMU mappings, and the timeout also records CP\_SQE\_STAT PC/header.
- Capture 20261225-060421-d2dc917a5e booted image d2dc917a5eada83df43c61df44c382b75cb4b29f32ebd72c038f7ade9fe21ab4 \(source f3ec3555bb04a6b53e3c4fdbbf6b24b39abcadfb5de402fe8df53f3d1a3f817d\) with all GPU context buffers made write-combined. msgbuf stopped at the 28.28s launchd shared-region line without UKE GPU LLCC, all persistent X0..X7 rows were empty, \[maint\] reported alloc 0/0, and the idle watchdog returned the device to bootloader at 460s. A repeat of the same image in capture 20261225-061341-d2dc917a5e reproduced the result, so the change is reverted to declareSynchronized while CP\_SQE\_STAT diagnostics are retained. The next test will target only the SQE/ring/memptrs pages actually read by the CP.
- Capture 20261225-062848-4cc2d4f1c7 booted image 4cc2d4f1c70622ed9f41b50e3853c8c9082c2e3b6f9e7bf1173bfd448b34e931 \(source 2652f6e29413aed267a491ee342fef86eab43af501c683392b1e7e1d451035ef\) after restoring declareSynchronized. The system ran for 220s and both backboardd and SpringBoard produced stacks, but CP still timed out with R=800005 I=200 CI=80 and no Metal service was published. The timeout reported PC=0 and HDR=0, but both reads used CP\_SQE\_STAT\_ADDR=0, so HDR was not a header read. The next change reads ADDR=0 for PC and ADDR=1 for header and adds local physical-page clean/invalidate for CPU-written SQE, ring, memptrs and power-up buffers without changing page attributes.
- Capture 20261225-064721-a3bc50d724 booted image a3bc50d724b6bbf07722fce1da632bbe8d01151aa166e5bf9fa1db620cf415ed \(source fecbd8fd8cd397a6a623d154ebcef4fde70994ba88e518972e2fa0ea4f4c9702\) with local physical cache maintenance. The system ran for 202s. X4 showed H2 R1 I100000 F0 r1c/1c, and \[ring\] recorded fence=1 ring 0..11 plus fence=2 ring 11..1c, proving that the CP fetched SQE, completed CP init and completed CP\_MEM\_WRITE without an illegal-instruction error. The probe then read the CPU-mapped scratch page without invalidating its stale cache line and saw 0 instead of 0x5e9a740, so it stopped before zap and Metal publication. The scratch buffer physical pages are now invalidated after its fence completes before the CPU reads the result.
- Capture 20261225-070611-7accd9527a booted image 7accd9527afaa0f14770dbce2ba0672e79af2be5e5764904c9b1ad7bc6804145 \(source 72800460167c5ec7371e05007b978c125af967d8539d1879736644a19c0f93f8\) with the post-fence scratch invalidate. The system ran for 250s and \[ring\] still recorded fence 1 and 2, but X4 remained r1c/1c and the scratch check did not pass. The CPU prewrote scratch\[0\]=0 before submission, leaving a dirty cache line that could be written back by the later invalidate and overwrite the GPU result. The CPU prewrite is now removed; scratch is clean-invalidated before submission and invalidated again after the fence before reading.
- Capture 20261225-072324-6292284f27 booted image 6292284f27ffa7480d7376223f23fc61a123ea348d2483f0777932511062b26b \(source fd871a19351b1aa803289882c69d792b4262d811027d1ac34ce580e30be5fb9c\) with the pre-submit scratch clean-invalidate. msgbuf stopped after UKE GPU ADDON, persistent slots ended at 12s with empty X rows, and the device returned to bootloader at 463s. Capture 20261225-073213-6292284f27 reproduced the result. The pre-submit scratch maintenance and CPU prewrite are removed; scratch remains untouched by the CPU after allocation clean-invalidate and is invalidated only after the GPU fence before reading. cpRow now also logs each stage to msgbuf.
- Capture 20261225-074631-021676b7ca booted image 021676b7cae2a529a413e04185dd0cd8cafb4b9abf8d1dc34519fde9b7db330 \(source 03e363a82f483c2abad92848693944fae03c85630f08cde76677fde831180300\) with cpRow logging. msgbuf recorded C6sent Rc00015 I0 F0 r2/11 and then C10ok R1 I100000 F0 r1c/1c m1c/2 s400, proving CP init, CP\_MEM\_WRITE and the scratch value all succeeded. No probe log followed and the device returned to bootloader at 463s, so the next blocker is inside zapAndSecure rather than CP or cache maintenance. zapRow now logs each zap stage to msgbuf.
- Capture 20261225-080059-561f8c7523 booted image 561f8c7523e85bd5a251933b049fe1ab663ee100643a61817dab60b71310a4da \(source e89bcea6c4db13d61aec0e370854a325c32b0079e4b77f966bf0b0838dbca468\) with zapRow logging. msgbuf recorded Z1 through Z7 and Z9/4 with init 0.17.2, proving the zap image, mem\_setup, auth and secure-mode fence all completed. The probe then reached UKE GPU ADDON but produced no further log before returning to bootloader, placing the blocker in irqAndTimer. That function first performs a diagnostic CP\_MEMCPY into scratch and then attaches the GPU SPI; the diagnostic is now disabled by default behind sheng-gpu-memcpy and entry, IRQ-attach and NOP-fence logs were added.
- Capture 20261225-081613-53fe8083ee booted image 53fe8083ee5820f9f81e6be5f45b7fa04f0f3a3279f6f3e24cacbb60b84b87a9 \(source 88b8cc43ae5ea15e5edc04ccb5a34fb4c2e19e8c74b428d58f9ce19c669c6f06\) with the memcpy diagnostic disabled. msgbuf recorded I0 enter, I1 memcpy=-100 and I2 attach=0 readback=a003 router=0, so SPI 332 attached and enabled, but no I3 followed. The stall is therefore after attach in the 20ms wait or first NOP fence; CP\_CACHE\_FLUSH\_TS was still pending before attach and could cause an interrupt storm immediately. The pending RBBM\_INT\_0\_STATUS bits are now cleared before attach and the interrupt count/status are logged after the 20ms wait.
- Capture 20261225-083042-0cbedcee24 booted image 0cbedcee24cdf874290a90c8b0d0839400509ebfe02eb8818ca66519f1e00ac1 \(source 932d531cf14c889586b0970d07ed4e13f46dbac8245c23252b876a7c72ea7705\) with pending-clear logging. msgbuf recorded I2 preclear=100000 now=0, then I2 attach=0 readback=a003 router=0, but still no I2a after the 20ms wait. Clearing the pending bit does not prevent the stall once SPI 332 is enabled. GPU IRQ is only a fence-acceleration path and the driver already polls; SPI attach is now disabled by default behind sheng-gpu-irq=1 so NOP fence, wrapper publication and Metal can be tested without the interrupt path.
- Capture 20261225-084530-7844d09e62 booted image 7844d09e6226e86d4fe67e1f0e6b10fe3dd99b00ad5f9929fdd3a5fb7c13c34c \(source da4401f3f6272a4c623237b075a6f72ac208b4836bb3400ae44b4cba0daba21d\) with GPU SPI attach disabled by default. msgbuf recorded I2 disabled and I3 fence=1 count=0/0 seen=0, proving the polled NOP fence completed. No UKE GPU Vulkan line followed and the device returned to bootloader, so the next blocker is in the first half of publishAndWrapperTest. Stage logs were added for submit attach, preemption, coherence probe, timer attach, aperture setup and publication.
- Capture 20261225-090034-7615abf1a5 booted image 7615abf1a58f09931528467dd3ac39e021342b07dbe7def944524affafd330c2 \(source b0ea643bbcbbab31d95269f9b4f73f235b1a5c6edd0dfecabf274e7d684ada14\) with publication stage logs. msgbuf reached I3 fence=1 count=0/0 seen=0 but never entered publishAndWrapperTest P0. I3 is logged before a second IOSleep\(20\) in irqAndTimer; that diagnostic wait only gave the IRQ time to fire and is unnecessary after a completed polled fence. The wait is removed and I4 done was added to prove irqAndTimer returns.
- Captures 20261225-091552-5037c46aa6 and 20261225-092445-5037c46aa6 booted image 5037c46aa6a05e4145a0dbe731d7c1f04cf52a35f6ec176f95cc422bea35e5b0 \(source 7f2a446afc394856661af9bb0eb2b90116d3f7e43e2925b21da4cd1af5b0fad1\) after removing the post-I3 sleep. Both runs stopped at Z7/4 with persistent logs ending at 10s and never reached Z9, so the source change in irqAndTimer shifted timing enough to regress the earlier zap secure-mode fence. IOSleep\(20\) is restored but now executes only when sheng-gpu-irq=1; the default polled path skips it while keeping the call site and I4 logging.
- Capture 20261225-094011-fe265f6e31 booted image fe265f6e318aedcf69f04763bcd5b198fcd90baf1bbcda6bdcacab3d6d387f26 \(source 6a95749f0d748c88b0ad303b4315ec2575aff3fa47491e966b518ba1a4ec9893\) with the conditional post-I3 sleep. msgbuf recorded Z7/4 with secure-mode fence result s0 but no Z9. Since Z9 is logged after zapEnd's IOSleep\(2000\), the fence succeeded and the two-second diagnostic sleep used only for free-page statistics did not return. The sleep is removed so the probe records Z9 immediately and continues into irqAndTimer and publication.
- Captures 20261225-095543-943460ebe5 and 20261225-100434-943460ebe5 booted image 943460ebe5e5d5bf0119db41802b1d86e1939b45f8c6ee12f9f9d52d7f845570 \(source 741df4cd1b38ad4d71bf3a8bf9a2ba2c2cd0899d4a5cf37da2647e9ceadef940\) after removing the zapEnd IOSleep call. Both runs stopped after the 27.9-28.4s launchd shared-region lines with no UKE GPU LLCC line and all X0..X7 rows empty, reproducing the previously documented code-layout sensitivity before the GPU probe runs. zapEnd now calls IODelay\(1\), keeping a one-argument delay call to restore the layout while avoiding the post-secure-mode sleep path; free-page statistics are sampled immediately.
- Captures 20261225-102105-a9902da82f and 20261225-104012-a9902da82f booted image a9902da82fa026b146dd815241dd2003d912e3542481726584e7913c3e628c31 \(source b8a9fd7bef110bf584fa7df028365519697677b63adb91ce47012d6311fc4681\) with zapEnd changed to IODelay\(1\). Both stopped after launchd shared-region with no UKE GPU LLCC and empty X0..X7. An exact replay of archived image fe265f6e318aedcf69f04763bcd5b198fcd90baf1bbcda6bdcacab3d6d387f26 in capture 20261225-103023-fe265f6e31 still reached Z7/4 with secure-mode fence result s0. The two kernels differ in only three \_\_TEXT\_EXEC bytes at zapEnd; native function address layout is identical and 48 \_\_PRELINK\_TEXT bytes are build-time digests. The layout-regression explanation is therefore withdrawn; IOSleep\(2000\) is restored and the next diagnostic will bypass zap through a runtime boot argument without changing native kernel bytes.
- After restoring IOSleep\(2000\), the rebuilt kernel candidate returned exactly to source 6a95749f0d748c88b0ad303b4315ec2575aff3fa47491e966b518ba1a4ec9893. board.toml temporarily adds sheng-gpu-zap=0 after sheng-gpu-power=9 so probeThread skips zapAndSecure and its completion sleep without changing native kernel bytes. peridot-timed-test.py accepts this optional argument only when the exact token is present in the boot image and still validates older images without it. This is a diagnostic bypass for reaching I0/I4/P0..P7, not evidence of zap authentication or secure-mode exit.
- Capture 20261225-105728-869577bc83 booted image 869577bc83067a91778050e6bafeb20d6c0f35c963dcd570a6e9eb03a2f79ed3 \(source 6a95749f0d748c88b0ad303b4315ec2575aff3fa47491e966b518ba1a4ec9893\) with sheng-gpu-zap=0. msgbuf recorded C6sent/C10ok, I0 through I4, and P0 through P6 publish with no Z row and no P7. The persistent table/preempt rows show checkCpSwitch createVm/probeBuffer/submit succeeded but waitAll returned e00002d6 and readTtbr0 was not reached, leaving one live probe VM. Linux mainline a6xx\_set\_pagetable\(\) performs the normal switch with CP\_SMMU\_TABLE\_UPDATE in the ring; the memstore TTBR0 write is for debugging/preemption. UniXNU docs/drivers/adreno740.md makes mode 2 the reference, completed uke uses sheng-gpu-preempt=2 without gpu-ttbr, and fuxi only used gpu-ttbr=1 temporarily before removing it and confirming tableMode=2. gpu-ttbr=1 is therefore only a diagnostic fallback that forces CPU TTBR0 writes and bypasses checkCpSwitch\(\), not a required peridot configuration. Removed it from board.toml; keep mode 2 and diagnose the peridot checkCpSwitch waitAll timeout.
- Capture 20261225-135057-e0b6cd3616 booted a priority-boosted probeThread with default zap and mode 2, reached Z7/4 with secure-mode fence result s0, and never logged Z9 after zapEnd's IOSleep\(2000\). Capture 20261225-140738-d44649330e changed zapEnd to IODelay\(1\), returned to bootloader at 461s, and recovered Android; its persistent msgbuf ended at launchd shared-region with no attributable UKE GPU, Z9, or P7 rows. Raising probeThread priority therefore produced no usable progress and is not the fix.
- Completed fuxi port: commit 7bc5f55 replaced the hardcoded 10s GPU probe sleep with optional gpu-delay-ms \(default 0\), exported native\_gpu\_metal\_stage and native\_gpu\_probe\_done, and made the early display path wait for AGXAccelerator publication before launchd/backboardd; commit b638503 removed zapEnd's diagnostic IOSleep\(2000\) outright. Peridot now removes all zapEnd delay, replaces the fixed probe sleep with gpu-delay-ms, and exports the same completion state. Adding fuxi's 8s wait inside peridot's bsd\_autoconf\(\) path produced capture 20261225-142526-9a0cff5f0d, which returned to bootloader at 449.5s without writing a new BootLog boot ID; removing the wait and using gpu-delay-ms default 0 reproduced the missing BootLog in capture 20261225-144404-3231c7da62 at 449.3s. gpu-delay-ms=1000 produced capture 20261225-145543-a8f701f99f, which recovered a fresh BootLog but stopped at bsd\_autoconf: calling kminit at 23.95s with no UKE GPU row. Immediate GPU initialization therefore races with the rest of bsd\_autoconf\(\) on peridot, so board.toml uses the previously proven-safe gpu-delay-ms=10000. At that delay, normal-priority kernel\_thread\_start\(\) in capture 20261225-150715-5460fc3a23 still produced no UKE GPU rows while launchd spun in fcntl at priority 37. MAXPRI\_USER + 1 \(64\) also produced no UKE GPU rows in capture 20261225-152741-4ab974d8fe, so the probe now starts at MINPRI\_KERNEL \(80\), a normal kernel-thread priority above user work but below the BASEPRI\_KERNEL \(81\) logging thread. Keep CP table switching mode 2 and do not use gpu-ttbr=1; next test must show Z9/4, the mode 2 checkCpSwitch result, P7, and Metal publication.
- Capture 20261225-201719-4bb47ba013 \(image 4bb47ba013609e1b3524e0de4c814dbcd584910deaee87f5d669e1498a9a410e\) with the \_\_\_stack\_chk\_fail caller-LR hook captured 0x4a14d994 in full50.jpg, pointing directly to 0xfffffff00a14d990 \(bl \_\_\_stack\_chk\_fail inside com.apple.kec.corecrypto\). build-adreno740-accelerator.py had loaded the J820AP iPadOS 27 ioaccelerator-base-abi-24A446.json \(collection\_slide 0x1f000000000 + 0xfffffe000a14d990 = 0xfffffff00a14d990\) instead of D17AP iOS 27.0.1 addresses. Added scripts/ioaccelerator-base-abi-d17ap-24A446.json \(kernelcache\_sha256 d99b7719..., collection\_slide 0x0, IOAcceleratorES::gMetaClass 0xfffffff00af02018, ctors 0xfffffff009950cf0 / 0xfffffff009950d28, dtor 0xfffffff009950d60, getMetaClass 0xfffffff009950dd0\) and enforced kernelcache\_sha256 cross-check in build-adreno740-accelerator.py.
- Capture 20261225-203311-175f11bff3 booted image 175f11bff30091ee8b20f42973967edaebcbc0d803ca38f51c30d6259aabab73 \(DEVELOPMENT candidate be40383ee2955779aae591dc280fd093fe25462dddce8db3579f963596f91c8e, unresolved 0, stubbed 92, IOAcceleratorES branches owned by com.apple.iokit.IOGPUFamily\). The device ran 80s cleanly to sheng-autoreset=80 with zero crashes \(persistent BootLog untagged-1e4cccae, 41 slots, 37693 bytes msgbuf, 8072 bytes kernel.rings.txt\). GPU bring-up completed in 27ms: LLCC result=0, C6sent/C10ok, Z1..Z9/4 \(i0.17.2, a0.1.0, s0\), I0..I4, P0..P6, NativeAdreno external preflight enabled, UKE GPU P7 publish=0, UKE DCVS 13 levels 500..1114MHz, CP table switching mode 2 \(check 0, live 0, peak 1, fail 0\), coherent on, fence=8 with 0 hangs, 0 timeouts and 0 faults. launchd spent \~68s in cs\_native4k\_prepare before completing 31 early boot tasks through launchd\_cache\_loader and init-exclavekit before the 80s autoreset.
- Phase 3 Metal frontend and backboardd bring-up resolved four sequential blockers on hardware: \(1\) zzy-native-gpu-addon-mount.patch added AGXMetalG14.bundle fallback \(D17AP iOS 27 ships AGXMetalG14.bundle rather than AGXMetalA10.bundle\) and NativeAdrenoMetalV2.bundle/Info.plist stage-5 probe, achieving mount=5/0 and X6 M a5.0/1.2 \(capture 20261225-221959-b772124a88\); \(2\) NativeSandboxGrantProcess='\*' in GpuPowerProbe.cpp + zzw-native-adreno-sandbox-grant.patch granted AGXDeviceUserClient opens; \(3\) O\_CREAT dlerror\(\) exfiltration \(capture 20261226-011011-27fcdcddf8\) identified Linux strip -x misaligning LC\_SYMTAB.stroff to 4 bytes \(mis-aligned LINKEDIT string pool\) — omitting strip -x and enforcing stroff % 8 == 0 enabled full NativeAdrenoMetalV2 dlopen\(\), F\_ADDFILESIGS, F\_CHECK\_LV, mmap\(PROT\_EXEC\) and 0x4147 opens \(capture 20261226-011715-54ce1a8411\); \(4\) PAC violation backtrace capture \(20261226-020110-787cc5b5f4\) pinpointed open-source clang emitting an unsigned bind24 for \_OBJC\_CLASS\_$\_NSConstantIntegerNumber \(@0700 in nm\_v2\_air\_cache\_dir\) failing \_objc\_msgSend autda x16, x10. Recompiling NativeAdrenoMetalV2.mm with -fno-constant-nsnumber-literals -fno-constant-nsarray-literals -fno-constant-nsdictionary-literals eliminated all unsigned NSConstant fixups.
- Capture 20261226-020958-b0a21ccced booted image b0a21ccceda18908497b636d482da018dd9da47119532b8cd2ec21579c5fc710 \(plugin CDHash 08135cb308aa65b93037b8dd10f9fe37f0f0fbd2, stroff=0xdaad18 mod8=0, 0 unsigned NSConstant fixups\). Persistent BootLog untagged-1dde72ad \(91 slots, 180s\) confirmed zero backboardd crashes \(pid 65 alive full boot\), zero SpringBoard crashes \(pid 30 alive full boot\), 4 real backboardd Metal render passes \(6004..6084 byte PM4 IBs, fences 9..12, \[gpu ibs\] submissions=5 ibs=5, \[fence wait\] calls=4 timeouts=0, 0 hangs/faults\), 2 display swapchain IOSurfaces imported \(0xd80000 each\), and live framebuffer presentation \(X5 S backboF1 x125 c124 f0 l6/0 g30 u0: 125 swaps, 124 completed, 0 failures, 30 GPU frames presented\).
- Capture 20261226-133242-137a998af2 reported 1334 submissions and IBs, 1323 validated, copied and retired, and 284 fence waits with zero timeouts. The GPU recorded two hangs and two restarts with zero failed restarts.
- Capture 20261226-145609-db7f0ace07 recorded \[gpu recovery\] hangs 0 restarts 0 failed 0, faults ended 0. \[gpu ibs\] submissions=2367 ibs=2367. \[swap stats\] validated 1661 copy 1661 retires 1661. The run used cpus=1 and CPU-copy framebuffer presentation.
- 2026-12-27 iconservicesagent workaround \(capture 20261227-015550-27c82a4264\): patching FORCE\_SOFTWARE\_RENDERER=1 / CI\_ENABLE\_METAL\_GPU=0 in-place on a macOS-extracted launchd.plist with launchd\_unsecure\_cache=1 reduced iconservicesagent from a 15-crash loop to 1/0/0 \(zero crashes\) and rendered Home Screen icons and wallpaper; a properly signed plist/sig + owner trust remains needed for non-debug builds.
- 2026-12-27 dual-ring preemption root cause \(capture 20261227-032210-bf44b858d0, sheng-gpu-preempt=2\): a single ring0-&gt;ring1 switch took 310 ms and stalled ring1 until the 500 ms hangcheck triggered recovery \(\~1.31 s WaitFence stall\) and marked ring1 dead. board.toml now pins single-ring sheng-gpu-preempt=0, which achieved \[gpu recovery\] hangs 0 restarts 0 failed 0 and max fence wait 5169 us \(20261227-033138\) and zero hangs with direct DPU scanout \(20261227-070719-ac6b933acd\).
- 2026-12-27 NativeAdrenoMetalV2 build confirmation \(capture 20261227-070719-ac6b933acd\): keeping the plugin unstripped \(omitting strip -x\) and disabling ObjC constant literals \(-fno-constant-ns\*-literals\) is required for dyld loading and PAC safety on 24A446.

### Completion criteria {#gpu-completion}

- GPU firmware starts, submissions and fences retire correctly through owned SMMU mappings, a known render completes and userland presentation works on hardware.

### Current limits {#gpu-limits}

- The peridot component revisions are carried as device snapshots. Single-ring sheng-gpu-preempt=0 is active while dual-ring preemption recovery remains unresolved. Smooth interactive performance and cs-lazy=1 boot-time optimization remain open.

### Next action {#gpu-next_action}

- Profile interactive frame pacing under SMP + direct DPU scanout + single-ring GPU, and diagnose dual-ring preemption switch/hangcheck recovery before re-enabling multi-ring preemption.

### Evidence {#gpu-evidence}

- `source`: [D17AP iOS 27.0.1 \(24A446\) com.apple.iokit.IOGPUFamily IOAcceleratorES ABI bindings verified from kernelcache d99b7719.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/ioaccelerator-base-abi-d17ap-24A446.json)
- `source`: [Builds the SM8635Platform ShengGmu sources into the arm64e kernel kit archive.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-adreno740-kits.py)
- `source`: [Board GPU firmware and kit archive builder.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-adreno740-kits.py)
- `source`: [Peridot GPU input metadata and pins.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/data/peridot-gpu-inputs.json)

## Network {#network}

`implemented`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- Peridot Wi-Fi \(WPSS QCA6698 ath11k over QRTR/QMI/IPCRTR\), Bluetooth \(QCA6698 over QUP1 GENI UART with H4 transport, BLE scan and HCI\) and optional cellular hardware, firmware, transport and power resources.
- Apple Bluetooth kernel service interfaces \(AppleBTHci, AppleBTMgmt, AppleBluetoothModule, centauri, AppleOLYHAL\) and the BT power and UART control nodes consumed by bluetoothd.

### Configuration {#network-configuration}

- package/PeridotBt.cpp and package/PeridotBtProbe.cpp are registered as optional kernel modules by scripts/build-peridot-peripherals.py and selected by boot-arg peridot-bt=1. scripts/peridot-timed-test.py passes peridot-bt and peridot-bt-baud through the timed-test argument whitelist.
- package/BootLog.c exports \[bt\], \[iris\] and \[sns-hid\] telemetry rows to the persistent BootLog; package/PeridotBoardClock.cpp calls the weak peridot\_bt\_probe entry during board clock probe.
- peridot-bt=1 keeps /defaults/vmm-present unchanged. Clearing it made sysctl\_vmm\_present\(\) switch MobileGestalt and QuartzCore to the physical-device path with compressed &amp;BGA surfaces \(stride 1280\) that NativeLegacyDisplay rejects with reason=4, causing flips=0 and the SpringBoard BLS CB\_DM watchdog. The driver only maps its 16 KiB pages, brings up QUP1 GENI UART, GPIO power and enable, downloads firmware and runs HCI and BLE initialization. bluetoothd remains suppressed by BootWatchdogPolicy lite\_jobs at this stage.

### Procedure {#network-procedure}

- Build a temporary image with scripts/build-peridot-peripherals.py including PeridotBt and PeridotBtProbe, boot with peridot-bt=1 through scripts/peridot-timed-test.py and compare persistent \[bt\], \[swap stats\], \[dfps\], \[coherence\] and process snapshots.
- Keep Wi-Fi on the peridot-wpss=2 baseline until the single-variable peridot-wpss=3 test passes; never combine untested peripheral switches in one run.

### Development findings {#network-findings}

- 2026-12-31 PeridotBt stage 6 bring-up on the fixed tree: peridot-bt=1 with m3bt-sA-v1 image cf2e0f18014c reaches \[bt\] stg=6 err=0 b=3200000 soc=40140120 fw=bluetooth\_a\(400/26\) tx=105887 rx=6783 ble=14\(38\) and keeps desktop flips healthy.
- Root cause of the earlier display and Bluetooth conflict: btWorker cleared /defaults/vmm-present to 0 at runtime; sysctl\_vmm\_present\(\) reads that property live per call, so user space allocated &amp;BGA compressed surfaces \(stride 1280\) rejected by NativeLegacyDisplay validateSwapMultiLayer with reason=4. Removing the clear restored flips and SpringBoard survival.
- Same-image consecutive green runs: capture 20261231-112928-cf2e0f1801 \(boot\_id 430319154, flips=6517, kicks=6779, copy=0, mapfail=0, dfps st=4, hangs=0, coherence timed out=0\) and capture 20261231-113352-cf2e0f1801 \(boot\_id 432079986, flips=6597, kicks=17942, copy=0, mapfail=0, dfps st=4, hangs=0, coherence timed out=0\), both \[bt\] stg=6 err=0, launchd, backboardd and SpringBoard alive, zero BLS CB\_DM, panic, CS\_KILLED and SMMU fault, 155s autoreset to bootloader with Android boot reported at \~217-219s \(captures 20261231-112928 fastboot 179.19s, 20261231-113352 fastboot 178.55s\). An earlier run 20261231-112106-cf2e0f1801 had flips=262 and coherence timed out=1 with stg=6 err=0 and no kernel panic or SpringBoard crash, but msgbuf shows multiple widget processes crashing with Too many corpses being created at 145.00-145.97s \(Too\_many\_corpses=7; Corpse allowed lines start at 143.98s; green runs and baseline show 5-6 similar widget corpse lines\); run 20261231-111647-cf2e0f1801 \(flips=1223\) plus the two green runs suggest the low-flips run was an occasional system scheduling outlier, an inference not directly proven by the logs, rather than a stable Bluetooth conflict. Record note: commit 0ebf2a3 porting.toml also carried unrelated GPU components \(Adreno740, Sm8550Platform\) and storage record updates; history is not rewritten and later updates are kept separate.
- bluetoothd user space is not enabled yet: \[bt\] reports uc=0/0/0/0/0/0 and mg=0 because BootWatchdogPolicy lite\_jobs still suppresses com.apple.bluetoothd. Wi-Fi data path \(peridot-wpss=3\) and cellular are not implemented or verified.
- 2026-12-31 peridot-wpss=3 single-variable test with m3bt-sC-wpss3-v1 \(sha256 b52632e659b0, capture 20261231-124508-b52632e659, boot\_id 438842646\) kept desktop healthy \(flips=6357, copy=0, mapfail=0, dfps st=4, coherence timed out=0, bt stg=6 err=0, no panic or SMMU fault, 240s test wall time \(fastboot returned at 178.19s, Android boot reported at 217.42s\)\) and reached \[wpss\] glink\(ver=1 rx=51 tx=23\) ipcrtr=1 ath11k\(stg=3 sta=0 irqs=0 ctl=0/0 dma=0KB\). The image links weak stubs \(nw\_wifi\_start at fffffff00b559294, nw\_wifi\_step at fffffff00b55929c, 8-byte spacing\) because libPeridotAth11k.a is absent from the repository, cache and reference checkouts; nw\_wifi\_start returns -1 before DMA allocation, so the Wi-Fi data path is not verified and peridot-wpss=3 stops at stage 3.
- 2026-12-31 bluetoothd user-space enablement was rolled back after three test rounds: removing com.apple.bluetoothd from BootWatchdogPolicy lite\_jobs and adding bluetoothd to native\_vmm\_hide\_default \(image m3bt-sB-v1 sha 301355ca26cc\) made launchd spawn bluetoothd, but the process crashed on the main thread with EXC\_BAD\_ACCESS SIGSEGV at far=0x350 \(bluetoothd offsets 0x4d5fa8, 0x111cc, 0x11134, 0x6bf55c, 0x31af8, 0xafa5c, 0x1f3f5c; crash report text archived in artifacts/m3bt-20261231-1130-ds1/stage-b-serial\_probe2.txt and stage-b-serial\_full2.txt \(stage-b-serial\_diag3\_dump.txt is the diag3 serial dump\), the seven offsets were derived from the crash report stack frames in stage-b-serial\_full2.txt rather than a standalone .ips file\). All three rounds show bluetoothd respawns in msgbuf; two of them accompany coherence timeouts \(captures 20261231-114907-301355ca26 timed out=1503, 20261231-115557-301355ca26 timed out=1423\) while 20261231-120021-301355ca26 had 17 bluetoothd Corpse/respawn lines and timed out=0, so repeated respawns did not always produce coherence timeouts; \[bt\] stayed uc=0/0/0/0/0/0 mg=0 in all three. A diagnostic build m3bt-sB-diag2 \(sha 891bf77d075b, test file test-sB-diag5-20261231-123240.json, capture 20261231-123242-891bf77d07\) reached flips=6311, copy=0, timed out=0 but bluetoothd still did not stay alive. BootWatchdogPolicy.c and native\_vmm\_hide\_default are restored to the stage A state; user-space bluetoothd remains suppressed.
- 2026-12-31 combination regression m3bt-combo-v1 \(image 7d56e3ef883012a231aebf97aa101ba575c602bd9860a0d219789b0d40f8f383, cmdline 973 bytes: peridot-bt=1 on the peridot-wpss=2 baseline with peridot-usb=2/adsp=2/thermal=1/battery=1/audio=1, log-gpu=1 and log-input=1 removed, sensor-hid and iris off\) passed two boots. Capture 20261231-153228-7d56e3ef88 \(persistent untagged-19dfd88d, boot\_id 434100365, 79 slots, 156s\) reported flips=6365, copy=0, \[dfps\] st=4 hz=58.7-&gt;117.6, \[bt\] stg=6 err=0, \[wpss\] ath11k stg=0, hangs\_faults=0, SMMU\_fault=0, panic=0, coherence\_timeout=0 and Too\_many\_corpses=7; the device returned to bootloader at 178.59s and Android reported boot at 217.18s slot \_b. The first boot, capture 20261231-152736-7d56e3ef88 \(persistent untagged-19cb3b2b, boot\_id 432749355\), showed flips=163 with copy=0, \[dfps\] st=4, \[bt\] stg=6 err=0, SMMU\_fault=0 and panic=0 because SpringBoard stopped submitting frames at t=112.7s \(static UI; swap timeline ended at W167 t=112.721s\), so its low flip count reflects UI idle rather than a display or driver fault.
- 2026-12-31 CM B6 ath11k integration \(offline\): feeds.toml pins Ath11kWifi 122631d048186a7a15c18421b6f7ab1e4d4ff11a \(Allenwdk fork, NW\_PLATFORM\_AHB\) and scripts/build-peridot-ath11k.py compiles 104 AHB objects into tree/build/peridot-wpss/libPeridotAth11k.a \(1,803,976 bytes, 105 ar members = 104 .o plus \_\_.SYMDEF, SHA-256 9a13b0cb75ea15ca437c743ad8e350ccbce772e876a46013e3e4447db475cf9c, renamed\_symbol\_count 1649, built 104/104, failed \[\], unresolved\_external\_count 1467\). CM Ath12kWifi 247804b is interface reference only and was not adopted: its nw\_wifi\_events.scan\_done is void \(\*\)\(int success\) while the compiled 122631d is void \(\*\)\(void\), which is what package/WifiNet.cpp:450 on\_scan\_done\(\) matches.
- 2026-12-31 CM B6 strong-symbol check: llvm-nm -g --defined-only on mach.development.bcm2837.unstripped.noctf defines \_nw\_wifi\_start, \_nw\_wifi\_step, \_nw\_wifi\_stop, \_nw\_ahb\_start, \_nw\_wifi\_set\_platform, \_nw\_board\_bar, \_nw\_board\_msi\_iova, \_nw\_wifi\_control\_transport\_set, \_nw\_board\_glink\_xmit, \_nw\_wifi\_poll, \_nw\_wifi\_irq\_mode and \_nw\_wifi\_tx, with 1649 \_nwk-prefixed renamed symbols and no undefined \_nw\_ remnants; the 16 KiB prelink reports page\_size=16384, mapping\_complete=true, missing=&\#123;&\#125; and stubbed=14 kexts.
- 2026-12-31 CM B6 limits: this round ran no fastboot boot, so there is no boot\_id and no persistent BootLog or CDC serial row; ath11k stage 3 crossing and the Wi-Fi data path are unverified on hardware and the peridot-wpss=3 data plane remains unproven.
- 2026-12-31 CM B6 hardware result in the Round A and Round C isolation boots: Round A \(B6 image df50445f, persistent untagged-19d6bc61 boot\_id 433503329\) and Round C \(unified kernel 443f3f4c with the B6 cmdline, persistent untagged-1a0be770 boot\_id 436987760\) both report \[wpss\] WPSS-f219: slave=0x6 glink\(ver=1 rx=102 tx=75\) ipcrtr=1 smmu=1\(b68,s109/108,fsr=0\) dma=35296KB ath11k\(stg=5 sta=1 ch=102 bss=0 irqs=87/88 ctl=0/0 link=-\) plus 'WPSS READY in 32 ms\!' on CDC at 29.07s/29.26s, so ath11k passes stage 3 and reaches stage 5 on hardware, while bss=0 and link=- mean no association was established and the data plane stays unverified. The same two boots show bt stg=6 err=0 and no panic or SMMU fault; peridot-wpss=3 is present in both cmdlines.
- 2027-01-01 wait600rc control-session diagnosis: persistent BootLog latest line 135 reports \[wpss\] WPSS-f219: slave=0x6 glink\(ver=1 rx=347 tx=178\) ipcrtr=1 smmu=1\(b72,s123/122,fsr=0\) dma=113152KB ath11k\(stg=5 sta=1 ch=102 bss=0 irqs=582 ctl=0/0 link=-\) xpc=-1/-1 bin=-1/-1; msgbuf contains 508 lines of \[ath11k:4\] wifi: ui op 267 ... -107 state 1 between 491.256s and 515.296s. In the source, ui op 267 is NW\_CONTROL\_SCAN\_REQUEST \(0x10b\) and nw\_mainline.c:429-443 calls nw\_cfg80211\_prepare\_scan\(\), which returns -ENOTCONN \(-107\) at nw\_cfg80211\_control.c:445-446 while owner/primary are absent; ctl=0/0 is active\_session=0 and connections=0 from nw\_control\_stats\_get. No control client session is ever opened or attached. wait600rc links only weak stub variables native\_wifi\_xpc\_stage/status and native\_wifi\_bin\_stage/status \(scripts/peridot-kernel-stubs.c:124-127\); the peridot patch series has no Wi-Fi mount patch, so xpc=-1/-1 and bin=-1/-1 are weak defaults rather than mount errors. The wait600rc addon has 9 entries and its xpc/launchd.plist still has the original 730 jobs with no org.unixnu.wifi.supplicant job; owner trust e511229b has only cache/plugin/worker hashes with flags 02000000 and no supplicant CDHash. Consequently launchd never starts /usr/libexec/unixnu-wpa\_supplicant, PeridotWpssProbe::controlStart\(\) never runs, and no control session attaches.
- 2027-01-01 isolated offline minimal fix and first review correction: added patches/xnu/peridot-wifi-launchd-cache.patch \(union-mount /private/var/ngpu/wifi-bin onto /usr/libexec at scratch offset 0xe00 after the audio HAL mount; defines native\_wifi\_bin\_stage/status\) and registered it in patches/xnu/series after peridot-audio-hal-kobj.patch; added scripts/build-peridot-wifi-userspace.py, scripts/build-wifi-launchd-cache-macos.py, scripts/sign-wifi-supplicant-macos.sh, scripts/wifi-supplicant-entitlements.plist and scripts/verify-wifi-rebuild.py; extended scripts/build-icon-service-cache.py \(--extra-plist and --apple-cache\) and scripts/pack-icon-service-xpc.py \(--wifi-dir, role 5 owner trust flags 02000500\). The first host-shim offline artifacts were rejected by safety review because they lacked Apple libxpc/codesign provenance; those artifacts remain archived as unvalidated and are superseded by the macOS rebuild below.
- 2027-01-01 r3 safety review correction and macOS Apple-tool rebuild: GitHub Actions macos-26 \(macOS 26.7.3 / 25G342, Python 3.12.10\) run 53096474100 \(head 8cdeebd877b228cb8805f37e2be7b88751631f69\) completed all 11 steps. Supplicant output 873232 bytes SHA-256 ed546566ad59894899ae9924ca0812e4c8a6350c3332cf1cbceb420b7b0ff06a, identifier org.unixnu.wifi.supplicant, ad-hoc flags 0x2, no-container entitlement true, requirements present magic 0xfade0c01 12 bytes with empty internal requirements \(count=0, SHA-256 987920904eab650e75788c054aa0b0524e6a80bfc71aa32df8d237a61743f986\), 207 page hashes verified, Apple codesign --verify --strict rc=0. Launchd cache output 1360731 bytes SHA-256 68d370507c3f1e851d1fc8a5c4edf7a3f766119b6375a8c10263a900498e873e, CDHash dc83556c511375dbcc93f65e4d77f6b57915daff, 731 jobs with /System/Library/LaunchDaemons/org.unixnu.wifi.supplicant.plist added and other entries unchanged, apple-cache-report SHA-256 98d1177a884955102ae716bfb0983999d83677814bc27eb80aaf6cb8783121a2; Apple raw cache and --apple-cache normalized cache are byte-identical \(source original plist a2e507643f7a3d344b4fe4ab8d7bab812f875688caa8d2b8a9ee4393d57109cf / CDHash 817394b91b9043138feeacc2df94dec73f3b9225 was re-serialized and re-signed by Apple plutil/codesign, then normalization preserved bytes\). Addon output 4525792 bytes SHA-256 b63902d54abb936c05fe0fc29a1295ed602ec82c732dd3d634c7e984e713afea 12 entries; owner trust output 95152 bytes SHA-256 071c867a8ddd44f83b0ad5895617c2de66f47711843a64e36df4bf925416c3e0, 3 modules 5 hashes \(supplicant role 5 flags 02000500, cache flags 02000000\). Follow-up r3 P3 fixes: scripts/verify-wifi-rebuild.py directly parses the staged supplicant binary and checks its signature fields; scripts/pack-icon-service-xpc.py directly checks requirements magic 0xfade0c00/0xfade0c01 and writes wifi\_supplicant\_requirements\_magic to report.json; report notes that slot 5 entitlements blob is XML plist with no-container key and assumes Apple codesign preserves it; docs/device-tests/20270101-wifi-launchd.md records hardware evidence. XNU full compile from empty ios-obj in WSL dedicated directory /home/sypw/UniXNU-build/task\_7f5157bcb493-r2-20270101-1456/tree with 151-patch series including peridot-wifi-launchd-cache.patch after peridot-audio-hal-kobj.patch and page-size mode 1 \(XNU\_ARM64\_16K\_PAGES=1\); build\_done at 2027-01-01T07:13:44Z produced Mach-O arm64e mach.development.bcm2837 \(22506144 bytes, SHA-256 647329dd76b5b8d28e996259907a1fcb1a89305d760dd7c579277e375b617bdb\), mach.development.bcm2837.unstripped \(27743904 bytes, SHA-256 3d072102542b52f472927f59ae4593867c4ec346ea1768a83f5c4b4040bbb42a\) and mach.development.bcm2837.unstripped.noctf \(SHA-256 4664dacc4d4a300d08031e1e2583661c7d45c64d07d8c9e8969bbfff74b94b93\); llvm-nm shows native\_wifi\_bin\_stage and native\_wifi\_bin\_status as strong S definitions and native\_wifi\_xpc\_stage and native\_wifi\_xpc\_status as strong D definitions in both kern\_exec.o and the linked kernel; all non-zero Mach-O segment addresses and sizes are integer multiples of 0x4000; no prelink/entry/ADT rebuild or device boot was performed in this round. Hardware evidence \(task\_8b0ae5e70b5f-r1-20270101-1339, boot\_id 424716484, image a5de2c48db0c63e118513ab58d270c1e28dcb93a6f70acb688333c4172011a5e\): mount stage 5 status 0, xpc=5/0 bin=5/0, ctl\_register rc=0, ctrl client connected session=3, wpss ctl=3/3; ui op 267 was not observed, type 483/485 still returned 102, Wi-Fi was not enabled, and supplicant process liveness was not separately observed; WifiNet v3 candidate task\_fa14a9d21dae was not merged.

### Completion criteria {#network-completion}

- A selected network implementation scans, associates, configures addresses and passes sustained traffic with pinned firmware. Cellular additionally requires modem, SIM, registration and data-session evidence.

### Current limits {#network-limits}

- Kernel-side Bluetooth HCI and BLE initialization is device-verified with peridot-bt=1; bluetoothd user space is suppressed after the rolled-back attempt, and Wi-Fi data path and cellular are not implemented or verified here.
- ath11k reaches stage 5 on hardware in the Round A and Round C isolation boots \(sta=1 ch=102\), but bss=0 and link=- mean no scan result, association or traffic was observed, so the peridot-wpss=3 data plane stays unverified.
- The 2027-01-01 Wi-Fi launchd/supplicant patch and pack scripts are verified with macOS Apple tools \(run 53096474100\) and full compile from empty ios-obj in WSL dedicated directory /home/sypw/UniXNU-build/task\_7f5157bcb493-r2-20270101-1456/tree with 151-patch series including peridot-wifi-launchd-cache.patch after peridot-audio-hal-kobj.patch and page-size mode 1 \(XNU\_ARM64\_16K\_PAGES=1\); build\_done at 2027-01-01T07:13:44Z produced Mach-O arm64e mach.development.bcm2837 \(22506144 bytes, SHA-256 647329dd76b5b8d28e996259907a1fcb1a89305d760dd7c579277e375b617bdb\), mach.development.bcm2837.unstripped \(27743904 bytes, SHA-256 3d072102542b52f472927f59ae4593867c4ec346ea1768a83f5c4b4040bbb42a\) and mach.development.bcm2837.unstripped.noctf \(SHA-256 4664dacc4d4a300d08031e1e2583661c7d45c64d07d8c9e8969bbfff74b94b93\); llvm-nm shows native\_wifi\_bin\_stage and native\_wifi\_bin\_status as strong S definitions and native\_wifi\_xpc\_stage and native\_wifi\_xpc\_status as strong D definitions in both kern\_exec.o and the linked kernel; all non-zero Mach-O segment addresses and sizes are integer multiples of 0x4000; no prelink/entry/ADT rebuild or device boot was performed in this round. On hardware \(boot\_id 424716484\) the control session was established \(ctl=3/3, xpc=5/0 bin=5/0\) but ui op 267 was not observed, type 483/485 still returned 102, Wi-Fi was not enabled, and supplicant process liveness was not separately observed; the WifiNet v3 candidate was not merged.

### Next action {#network-next_action}

- Investigate the bluetoothd main-thread startup crash at offset 0x4d5fa8 before enabling com.apple.bluetoothd again; keep the stage A kernel-side peridot-bt=1 baseline until then.
- On an authorized device round, capture COM3 and persistent BootLog while toggling Wi-Fi to observe wifi: ui op 267, type 483/485 state transitions and supplicant process liveness; review the WifiNet v3 candidate separately before any merge.

### Evidence {#network-evidence}

- `source`: [PeridotBt kernel probe: QUP1 GENI UART, GPIO and power, firmware download, HCI and BLE initialization and Apple Bluetooth service registration; keeps /defaults/vmm-present unchanged.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/PeridotBt.cpp)
- `source`: [Kernel module probe entry selected by peridot-bt boot argument.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/PeridotBtProbe.cpp)
- `source`: [Peripheral module build list including PeridotBt and PeridotBtProbe.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-peridot-peripherals.py)
- `source`: [CM B6 offline build record: Ath11kWifi 122631d AHB backend compiled into libPeridotAth11k.a \(1,803,976 bytes, 105 ar members\), 16 KiB prelink missing=0 with stubbed=14 kexts, image sha256 df50445f69d6086041480b27e1f2abedbc64af1d9a7aa7e65ce9836b2913e2b0; no fastboot boot was run, so ath11k stage 3 crossing and the Wi-Fi data path remain unverified on hardware.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20261231-cm-b6.md)
- `source`: [Stages the Apple-codesign-verified owner wpa\_supplicant binary \(identifier org.unixnu.wifi.supplicant, ad-hoc/non-linker-signed, no-container entitlement, requirements and page hashes checked\), wpa\_supplicant.conf and org.unixnu.wifi.supplicant launchd job for the Wi-Fi addon.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-peridot-wifi-userspace.py)
- `source`: [Union-mounts /private/var/ngpu/wifi-bin onto /usr/libexec at scratch offset 0xe00 and exports native\_wifi\_bin\_stage/status for BootLog and PeridotWpssProbe.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/patches/xnu/peridot-wifi-launchd-cache.patch)
- `source`: [Appends xpc/launchd.plist, xpc/launchd.plist.sig and optional wifi-bin/etc/wifi/daemons entries, requires Apple plutil/libxpc/codesign provenance for the cache and Apple codesign verification with no-container entitlement for the supplicant, and updates owner trust with cache role 0 and supplicant role 5 flags.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/pack-icon-service-xpc.py)
- `device`: [Temporary boot of wait600rc image a5de2c48 with rebuilt launchd cache/supplicant addon b63902d5 and owner trust 071c867a: BootLog boot\_id 424716484 and COM3 show native-wifi-bin stage 5 status 0, xpc=5/0 bin=5/0, launchd\_cache\_loader running, AMFI non-fatal supplicant context record, ctl\_register rc=0, ctrl client connected session=3 and wpss ctl=3/3. ui op 267 was not observed, type 483/485 still returned 102, Wi-Fi was not enabled and supplicant process liveness was not separately observed.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20270101-wifi-launchd.md)
  Command: <code>peridot_fastboot.py boot archive-rebuilt/peridot-xnu-entry-ram-only.img (recorded in task_8b0ae5e70b5f-r1-20270101-1339/REPORT.md)</code>. Revision: `95952a47aebd3168285192db36834fc0a31b14e0`.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Peridot audio DSP, speaker, headset and microphone routing, clocks, firmware and amplifier resources have not been inventoried for this repository.

### Configuration {#audio-configuration}

- No audio component or board audio service is selected in board.toml or configs/peridot\_defconfig.

### Procedure {#audio-procedure}

- Defer audio implementation until the kernel and desktop path progress. Inventory codec and DSP resources from attributable board sources first.

### Development findings {#audio-findings}

- Audio is intentionally unimplemented in the current bring-up scope.

### Completion criteria {#audio-completion}

- Each declared playback and capture route carries the selected format through start and stop on hardware.

### Current limits {#audio-limits}

- No audio route is implemented or verified here.

### Next action {#audio-next_action}

- After desktop bring-up, inventory the peridot DSP and codec topology and select a reusable upstream audio component or record the missing driver work.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- SM8635 EPSS frequency domains, PMIC and RPMh resources, GPU power votes and the ApplePMGR family ABI used during diagnostics.

### Configuration {#power-configuration}

- configs/peridot\_defconfig enables XNU\_SHENG\_PMGR. package/PeridotPower.cpp and scripts/build-peridot-power.py build the peridot PMGR bridge archive.
- UniXNU-sm8635-common kits/Sm8635Platform/ShengGmuVotes.c implements the GPU vote operations, while package/GpuPowerBoard.h retains board power probe helpers. scripts/peridot-power-resources.py inspects Android resource observations for comparison.

### Procedure {#power-procedure}

- Treat power resources and EPSS tables as read-only observations unless a separate reviewed change establishes ownership and writes.
- Build the board power archive only from the original development checkout until the shared PMGR profile and component changes are upstreamed.

### Development findings {#power-findings}

- PeridotPower provides the EPSS/PMGR registration bridge and an opt-in peridot-cpufreq boot-arg; it does not implement regulators, battery reporting, thermal policy or sleep/resume.
- EPSS frequency domains and RPMh ownership observed in Android cannot be treated as permission for XNU to write arbitrary power resources without verification.
- Live Android cpufreq policies on peridot report: policy0 \(cpus 0-2 A520\) 364.8-2016 MHz \(cur 1344 MHz\), policy3 \(cpus 3-6 A720\) 480-2803.2 MHz, policy7 \(cpu 7 X4\) 480-3014.4 MHz. package/PeridotPower.cpp implements opt-in peridot-cpufreq \(0=read-only log, 1=domain0 max, 2=all enabled domains + L3 max, 100..4000=domain0 MHz cap\) writing EPSS REG\_PERF\_STATE \(0x320\) with REG\_DOMAIN\_STATE \(0x20\) readback; board.toml currently sets peridot-cpufreq=2.
- package/PeridotPower.cpp previously enforced cpus == 1 and panicked in PERIDOT\_PMGR\_MODE; it now accepts absent or positive cpus= \(panicking only on cpus=0\), unblocking the verified 7-core \(cpumask=0xfd\) and 8-core \(--panic-only\) SMP boots.
- The deprecated automatic smp-skip-cpu=1 fallback was removed from scripts/build-peridot-entry.py because it leaves logical CPU1 unstarted and panics later in processor\_boot\(\); timer SMP builds now require an explicit cpumask= or cpus= argument and fail fast when it is missing.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match hardware observations, and every claimed sleep or resume transition restores dependent peripherals.

### Current limits {#power-limits}

- Only PMGR registration, read-only inspection and opt-in static EPSS frequency voting \(peridot-cpufreq\) are implemented. Regulator control, dynamic DVFS, battery telemetry, thermal policy and sleep/resume are not implemented.

### Next action {#power-next_action}

- Verify EPSS frequency readback and thermal headroom under sustained SMP workloads, then design dynamic DVFS, battery and regulator support with explicit hardware ownership evidence.

### Evidence {#power-evidence}

- `source`: [Peridot read-only EPSS and PMGR registration bridge.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/package/PeridotPower.cpp)
- `source`: [Board power archive builder.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-peridot-power.py)

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- XnuPrelink, XNU source, official 24A446 kernelcache, V57AP and D17AP ABI inputs, peridot device tree and the local prepared WSL or macOS toolchain.
- Board kernel archives, patch series and diagnostic payload options in board.toml.

### Configuration {#packaging-configuration}

- board.toml \[kernel\] lists ordered archives for CoreCrypto, libpthread, ArmDTPlatform, ArmCpu, SoftwareAES, Adreno735 \(via build-adreno740-kits.py and build-adreno740-accelerator.py\), legacy display, source storage, touch, power and the fileset reference kernel.
- The peridot kernel stubs archive supplies weak defaults only for optional providers absent from the pinned component set. File-backed UFS reads fan out through the real single-read implementation, and cached writes use the real forced-write path instead of reporting unsupported persistence as success.
- 2026-12-30: pass XNU\_ARM64\_16K\_PAGES to the device baseline and record page mode. RELEASE inherits JOBS. Pairing scripts resolve their cache from HOME for isolated rebuilds. Verify startup.o.json and ubc\_subr.o.json before boot.
- configs/peridot\_defconfig force-loads the source-storage and peridot stub archives. board.toml \[arch\] declares 16384-byte CPU pages \(native 16 KiB\), so XnuPrelink emits a 16 KiB-page fileset matching the V57AP ABI.
- V57AP 16 KiB camera captures 3cb3234709 and f23e5a0870 identify pmap\_remove\_options\_internal called from ml\_io\_unmap. peridot-io-unmap-pages.patch mirrors io\_map allocation bounds for subpage MMIO.
- kernel.patch\_series applies arch, SoC, OS and device series in that order. patches/xnu/series contains the device series after the shared profiles.
- board.toml \[payload\] defines a 124 MiB PERIDOTES diagnostic volume \(size\_mib = 124\), panic\_screen = false, system-volume-auth inputs and SMP/DPU/GPU/EPSS kernel\_args. \[bootimg\] defines the temporary Android boot image parameters.
- board.toml \[package\] points to the sibling UniXNU fork and maps ios-27.0.1-24A446 to peridot\_defconfig. scripts/package.sh is copied unchanged from the core template.
- scripts/peridot\_build\_gate.py validates candidate\_written, candidate SHA-256 and size, mapping\_complete versus missing references, loadable, runtime\_qualified, allow\_missing, stubbed targets and report statistics before payload or boot image assembly. build-peridot-entry.py requires --allow-unqualified-fileset for a loadable=false diagnostic candidate and copies the true gate state into entry.json; build-peridot-wsl.sh runs the same gate before unixnu payload and bootimg.
- scripts/build-peridot-wsl.sh selects a complete CLANGPDB installation whose clang, lld-link, llvm-ar, llvm-lib and llvm-rc resolve to one directory and matching LLVM major release, honors PERIDOT\_FIRMWARE\_CLANG\_BIN or CLANG\_BIN, and clears RELEASE\_CLANGPDB objects when the SHA-256 toolchain fingerprint changes or is unrecorded.

### Procedure {#packaging-procedure}

- Use the format 2 commands in README with the paired core branch. The legacy scripts/build-peridot-wsl.sh workflow expects a prepared development checkout and cache; scripts/build-peridot-media.sh rebuilds host artifacts without touching the device.
- Use scripts/build-peridot-entry.py to package a temporary diagnostic image and verify the system-volume-auth payload digest before packaging.
- A qualified candidate needs no override. For current experimental fileset bring-up, pass --allow-unqualified-fileset explicitly; this only permits a temporary diagnostic image and never changes loadable, runtime\_qualified or boot\_verified to true.
- Transfer only through the verified live fastboot session and boot temporarily. Do not flash or persist the diagnostic image.

### Development findings {#packaging-findings}

- The board packages temporary fastboot boot images for diagnostics. persistent\_data = false, panic\_screen = false and no flash path are intentional safety constraints.
- The build scripts record image, payload, kernel and input digests so each device attempt can be tied to its build inputs.
- Before scripts/peridot\_build\_gate.py, build-peridot-entry.py checked only candidate SHA-256 and a falsy missing map, and core kernel.py copied emit\_prelink output without inspecting loadable/runtime\_qualified; payload.py and bootimg.py also never read kernel.json. A loadable=false, runtime\_qualified=false candidate could therefore enter payload and bootimg silently. The device gate now rejects stale or forged status and requires explicit diagnostic opt-in while preserving the real unqualified state. Core unixnu payload/bootimg still need their own kernel.json validation for the format 2 release path.
- The Mu-Silicium RELEASE build previously mixed LLVM 21.1.6 clang/lld-link with LLVM 18.1.3 llvm-lib and retained stale LLVM 21 bitcode objects, producing Unknown attribute kind \(102\) and Invalid attribute group entry. scripts/build-peridot-wsl.sh now rejects mixed installations and invalidates the CLANGPDB build cache on toolchain change. A clean LLVM 18.1.3 RELEASE build produced the 3,145,728-byte SILICIUM\_UEFI.fd with SHA-256 8a5cf67ff8f4591cfab3687e5ac9beed003b6cf1d7b0503e56960861f3d4c27b, identical to the preceding successful build; this is a host firmware result only, not a device boot claim.
- The legacy WSL script is preserved for a prepared development checkout and is not a standalone command in this repository. The format 2 commands in README are the documented entry point.
- The kernel root-auth guard reads UNIXNU\_DEVICE/board.toml first, so the target-local XNU build validates the source board instead of searching only the old monorepo ancestry.
- The package workflow fixes the personal core branch and Mu-Silicium commit, stages the licensed vendor archive from a repository secret, and uploads only one-day Actions artifacts with contents: read permission.
- The XnuPrelink snapshot was updated to the page-size-aware 0ac4483 implementation while retaining the peridot D17AP and V57AP 24A446 symbol fixtures.
- An earlier clean RELEASE host package with core b9ce261e28fb696816e49a01a4e57ab3ee2cc415 produced boot.img \(85,450,752 bytes, SHA-256 5718e15e7b5d87d2dcef0b9976d87fcb5eb8bfe288b0c49a4eb10ce3494ea5b5\), payload.img \(83,886,080 bytes, SHA-256 e3dcf47ac93573b7bd2b8e99b1071c09a9007065baea10cb6e3476d622032a38\), kernel.macho \(78,692,352 bytes, SHA-256 d025c72de95b9a4b33ec1cf23dc3e6d125978233ed8c1b002aff1e7296fe98e3\) and package.manifest.json \(14,074 bytes, SHA-256 5cf0b42da1bf5830fc76573a03ef89890e71d1ea87f4ce7b17a047fab0fda865\).
- The recorded build used UNIXNU\_UNIQUE\_CHIP\_ID=00000001 as a reproducible host packaging placeholder. A device-bound image needs the target device's real 8-hex-digit unique chip ID.
- Two 2026-12-23 device attempts with the exact RELEASE boot.img completed live OKAYperidot probes, image downloads and boot requests. Camera exposure -6 and, after setting Android brightness 255 and keeping the screen awake, camera exposure -2 both produced only dark frames and an unchanged BootLog. No XNU execution or desktop result is claimed. Verified non-writing fastboot reboots restored Android slot B.
- The persistent BootLog already present before both 17:xx attempts has boot\_id 400428784 and complete contiguous slot coverage through 213 seconds. It records launchd, backboardd, SpringBoard, AppleImage4/AMFI initialization, OS/SystemOS/Data mounts and the backboardd corpse limit, but predates these image transfers and is not attributable to them. It proves the board path has reached iOS userland, not that the exact 5718e15e7b image executed.
- BootLog.c's boot\_log\_tick\(\) returns unless sheng-log=1 is parsed, and the process-stack worker additionally needs sheng-diag=1 with boot-ui-trace=1. The 5718e15e7b RELEASE kernel\_args carried none of these, so those two attempts could not have written a new persistent BootLog even if the kernel ran; the unchanged window is not evidence that the image failed to execute.
- The earlier attributable log also carries the legacy display rows: \[display state\] d+5808 is all zero, \[scanout prepare\] reports prepare calls=0, and IOMFB reports CurrentPowerState=0 with CapabilityFlags=0. That boot reached userland but never prepared a scanout.
- board.toml now enables the diagnostic set sheng-log=1, sheng-log-sync=0, sheng-diag=1, log-display=1, boot-ui-trace=1, cpus=1 and sheng-autoreset=300 so the next temporary boot writes an attributable BootLog, records \[peridot-ui-exit\] and process stacks, and requests one reset into fastboot at 300 s of log time. cpus=1 matches the earlier userland boot configuration. The reset probe in that earlier log reported the SDAM cell writable \(ok=1\). This is a diagnostic configuration; no new device result is claimed.
- The paired core peridot/ios27 branch merged upstream/main 4a9aab78c1f42c1819ad8e994da7743e4ad1e14a \(8 generic arm64e patches\) at a566132ec52d5c586dd4ef219c3746178a6ed4ee. The RELEASE reference build contains the 8 GiB shared-region size, rootvnode union refcount balance in kern\_exec.c and 34-page bootstrap tables \(BOOTSTRAP\_TABLE\_BYTES=139264\).
- scripts/patch-xnu-entry-probe.py now validates both DEVELOPMENT and RELEASE proc\_prepareexit vararg layouts. The 4a9aab78-based RELEASE fileset candidate 94897c1248c9662254e141772178fb2db855e118de14d3ae77269202480b2fd5 passed mapping\_complete=true with missing 0 and stubbed modules/targets/references 17/92/92; loadable and runtime\_qualified remain false. Device bisection with --reset-symbol proved the RELEASE candidate returned past vm\_set\_page\_size \(014f6595, 56.84s\) and panicked inside arm\_vm\_prot\_init \(e5302342, 150.43s\) because RELEASE activates the \!\(DEVELOPMENT \|\| DEBUG\) TrustCache placement panic when DarwinBoot places TrustCache above segLOWEST.
- Core commit 5b749c712a840b417ff5311be1eb8258d9e92029 restored ios-27.0.1-24A446 prelink.kernel to DEVELOPMENT \(matching ipados-27.0.1-24A446 and other working OS profiles\). The rebuilt 4a9aab78 DEVELOPMENT candidate eccd0492690e1b3bd0f1bbf193c0cea88ad02fc209fdb27df068bc0f8f7d76da \(unresolved 0, stubbed 92\) booted on hardware in capture 20261225-200342-7c7c19f998 \(image 7c7c19f99897f897521c1d3446496a9229a7cb7ae5d5cd078b356a98ed2dcef6\), produced a fresh attributable persistent BootLog \(boot\_id 507436635, msgbuf 27270 bytes\), mounted OS/SystemOS/Data, started launchd \(pid 1 in cs\_native4k\_prepare\), entered GPU probeThread GMUCTX step 6 at t=10s, and then hit \_\_stack\_chk\_fail \(camera fatal grid 0x272d907c = stack\_protector.c\).
- After fixing the D17AP IOAcceleratorES ABI binding in scripts/build-adreno740-accelerator.py and scripts/ioaccelerator-base-abi-d17ap-24A446.json, candidate be40383ee2955779aae591dc280fd093fe25462dddce8db3579f963596f91c8e \(unresolved 0, stubbed 92\) booted cleanly for the full 80s window in capture 20261225-203311-175f11bff3 \(image 175f11bff30091ee8b20f42973967edaebcbc0d803ca38f51c30d6259aabab73\), completing GPU Z9/4 + P7 publish=0 and advancing launchd through launchd\_cache\_loader and init-exclavekit before sheng-autoreset=80.
- The earlier 24A446 native \_\_TEXT\_EXEC layout used old=0xfffffff007310000, new=0xfffffff00a17c000 and size=0xa20000 on a 4 KiB boundary. The touch and HID builds use -Os to stay within this span.
- Of 51 unnamed \_\_TEXT,\_\_cstring mappings checked against the current kernelcache and relocated kernel.macho, 45 matched at both NUL boundaries. Of those, 44 were unique in the relocated span. Six mappings remain unmatched.
- The paired UniXNU scripts/unixnu/payload.py forwards --no-display-grid to scripts/patch-xnu-entry-probe.py, which defines NO\_DISPLAY\_GRID for scripts/peridot-caller.S. scripts/build-peridot-entry.py requires the branch verification in the patch log.
- The 560s repack 76463163518fc7828c594091efd9df44b85462ada9d7cb7e31c56fb9a3bc1bff reused the built kernel. Binary inspection confirmed show\_grid branches to park at 0xfffffff00a3fce60 after saving watchdog state. The fatal path also skips drawing. The later db7f0ace07 image supplied the hardware result.
- 2026-12-29 V57AP 16 KiB M0 baseline \(capture 20261229-151304-3731f750b8\): removing temporary diagnostic patches and deferring peridot-phase3c-vmm-amp-edge.patch produced DEVELOPMENT candidate 59b845a810575224b99ba132ade03d7fef0d6013d6592e6b2419ed52d11ce5c0 \(native 4bb71d7b, page\_size=16384, mapping\_complete=true, missing=0, stubbed=14/46/46, peridot\_build\_gate.py --allow-unqualified passed\) and entry image 3731f750b8bf0d038d8d4ece2ca920335c8b137079435413a162e387ce198929 \(kernel\_sha256 a7f4ccfe, size\_mib=124 in board.toml/build-peridot-entry.py, BootWatchdogPolicy.c armcpu-edge=1 + lite\_jobs updated\). Hardware run completed 320s autoreset and verified persistent BootLog untagged-1cfee01f \(141 slots, 281s, 0 errors, launchd/backboardd/SpringBoard alive, 4948 zero-copy DPU flips, 4965 GPU IBs, 0 GPU hangs/faults, 424 process-probe passes\).

### Completion criteria {#packaging-completion}

- A clean pinned base builds the kernel, payload and boot image, all pinned input digests match, the bootloader accepts only the temporary boot request and attributable logs identify the expected image and source revision.

### Current limits {#packaging-limits}

- The exact RELEASE package hits the RELEASE-only arm\_vm\_prot\_init TrustCache placement panic on DarwinBoot layouts; DEVELOPMENT is required until TrustCache placement or a kernel patch handles RELEASE.
- Long-window DEVELOPMENT boots \(baseline tag peridot-device-baseline-20261228\) have verified backboardd, SpringBoard, Lock Screen, Home Screen, 8-core --panic-only SMP and direct DPU scanout; lazy 4K CS hashing \(cs-lazy=1\) and RELEASE TrustCache placement remain open.
- Only temporary fastboot boot validation is in scope. Flash support and persistent installation are not claimed.

### Next action {#packaging-next_action}

- Keep pairing pins and kernel hooks in sync with the pinned core fork, validate clean format-2 rebuilds against peridot-device-baseline-20261228, and resolve RELEASE TrustCache placement and cs-lazy=1 boot-time optimization.

### Evidence {#packaging-evidence}

- `source`: [Temporary diagnostic image assembly and digest checks.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-peridot-entry.py)
- `source`: [Host tests for candidate hash/size, candidate\_written, mapping completeness, truthful loadable/runtime-qualified propagation, explicit diagnostic opt-in and CLI exit status.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/tests/peridot/test_build_gate.py)
- `source`: [Reviewed vnodeop\_desc \(55\) plus IOPMGR::gMetaClass, IOMapper::metaClassE, OSSet::superClassE, IOInterruptController::gMetaClass; missing 69-&gt;10; closure\_pointers\_unmapped 215-&gt;23; candidate sha256 f32205e3e0342096d3ee55afb8532970782cb378e39dcf21d11d2a62e615ea08; later layout review confirmed IOMapper::metaClassE, reverted OSSet::superClassE \(slot is IOMemoryMap::metaClassE\) and added reviewed gMetaClass/metaClassE rows; missing 10-&gt;0; mapping\_complete true; candidate sha256 48d057972408f32f126ddad1ee604ed1f463cdc923e4c0cb22ee716ec2e371e6; loadable/runtime\_qualified remain hardcoded false in fileset\_emit; stubbed 27/242/438.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/kits/XnuPrelink/fixtures/fileset-d17ap-24A446-symbols.json)
- `host`: [The pinned core commit built the DEVELOPMENT kernel and completed 4 KiB fileset prelink; kernel/kernel.macho SHA-256 was d025c72de95b9a4b33ec1cf23dc3e6d125978233ed8c1b002aff1e7296fe98e3.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/peridot-kernel-stubs.c)
  Command: <code>UNIXNU_OUT=/home/sypw/.cache/peridot27/port/out python3 ../UniXNU-fork/unixnu build kernel -D /mnt/f/other_project/UniXNU-peridot</code>. Revision: `b9ce261e28fb696816e49a01a4e57ab3ee2cc415`.
- `source`: [Validates both DEVELOPMENT and RELEASE proc\_prepareexit vararg layouts, including the RELEASE p\_exit\_reason offset 0x740 and format-pointer positions, while preserving the exact stack ABI checks.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/patch-xnu-entry-probe.py)
- `host`: [Built the 4a9aab78-based RELEASE fileset candidate 94897c1248c9662254e141772178fb2db855e118de14d3ae77269202480b2fd5 and packaged diagnostic image bd05edbb3dcfdb6d8c553f152273492f62f39b8dbe1bafcc7012581429c6e3f2; kernel.json reports mapping\_complete=true, missing 0, stubbed modules/targets/references 17/92/92, loadable/runtime\_qualified false; entry.json records critical exit grid 0xfffffff00a5d1230, wrapper 0xfffffff00a2ff970 and flush 0xfffffff00a8d81a0; peridot-timed-test.py --archive-only verified boot inputs. Host build only; no device boot claim.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-peridot-entry.py)
  Command: <code>/home/sypw/.cache/peridot27/helpers/build-entry-metal.sh</code>. Revision: `a566132ec52d5c586dd4ef219c3746178a6ed4ee`.
- `source`: [Canonical device release entry copied unchanged from the UniXNU template.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/package.sh)
- `host`: [Clean RELEASE host packaging with core b9ce261e28fb696816e49a01a4e57ab3ee2cc415 succeeded in WSL/Linux: boot.img 85,450,752 bytes SHA-256 5718e15e7b5d87d2dcef0b9976d87fcb5eb8bfe288b0c49a4eb10ce3494ea5b5; payload.img 83,886,080 bytes SHA-256 e3dcf47ac93573b7bd2b8e99b1071c09a9007065baea10cb6e3476d622032a38; kernel.macho 78,692,352 bytes SHA-256 d025c72de95b9a4b33ec1cf23dc3e6d125978233ed8c1b002aff1e7296fe98e3; package.manifest.json 14,074 bytes SHA-256 5cf0b42da1bf5830fc76573a03ef89890e71d1ea87f4ce7b17a047fab0fda865. Host build only; no device boot claim.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/package.sh)
  Command: <code>UNIXNU_UNIQUE_CHIP_ID=00000001 scripts/package.sh --os ios-27.0.1-24A446 --page-size 4k --gpu-backend m2v --unixnu ../UniXNU-fork --uefi /mnt/f/other_project/UniXNU/peridot-ios27/refer/Mu-Silicium --data-ramdisk .local-inputs/data/peridot-24A446.dbr --target RELEASE</code>. Revision: `014d12043345994f0026fbeb861fee49dcf4f875`.
- `device`: [The exact RELEASE boot.img completed live OKAYperidot probes, 85,450,752-byte downloads and boot requests with OKAY acknowledgements in two attempts. Camera exposure -6 and a second run at exposure -2 after setting Android brightness to 255 both produced only dark frames, ADB did not return within 120 seconds, and the post-recovery BootLog was unchanged. Verified fastboot reboots restored Android slot B. No XNU execution, root mount or desktop result is claimed.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/docs/device-tests/20261223-format2-release-5718e15e7b.md)
  Command: <code>python -u out/captures/20261223-170925-5718e15e7b-bright/run_test.py</code>. Revision: `014d12043345994f0026fbeb861fee49dcf4f875`.
- `source`: [Development checkout build workflow with single-installation CLANGPDB validation, toolchain fingerprinting and stale LLVM bitcode cache invalidation before kernel, payload and diagnostic image assembly.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/build-peridot-wsl.sh)
- `source`: [Ordered kernel archives, payload configuration, boot image format and root-auth input pin.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/board.toml)

## Diagnostics {#diagnostics}

`implemented`

### Hardware and dependencies {#diagnostics-inputs}

- Persistent unixnu BootLog, optional camera frames, fastboot endpoint state, capture metadata and matching source or image symbols.
- Windows WinUSB or libusb access for the peridot fastboot interface and rooted Android ADB for read-only log recovery.

### Configuration {#diagnostics-configuration}

- scripts/peridot\_fastboot.py claims the standard 255/66/3 interface with endpoints 0x01 and 0x81, sends getvar:product once and requires the exact OKAYperidot response before a session is usable.
- Any timeout, pipe error, short write or response, unexpected product or failed endpoint claim marks the session stale-fastboot. The script does not retry a command after an ambiguous response.
- scripts/peridot-timed-test.py uses the live-session probe and does not fall back to an SDK fastboot client on a stalled interface.
- scripts/peridot\_evidence.py selects an attributable persistent BootLog as primary evidence. If recovery, change detection or attribution fails, it tries complete-frame grid decoding before the legacy crop when metadata supports it and records each attempt separately in evidence.json.

### Procedure {#diagnostics-procedure}

- Use python -m unittest discover -s tests/peridot -p 'test\_\*.py' for the host test suite. These tests mock USB and storage interfaces and do not contact hardware.
- After a temporary boot, recover only the persistent unixnu BootLog through rooted Android ADB and require pre-boot baseline, boot ID, window header and parser checks before attribution.
- Stop all clients and follow the documented hub-port or physical recovery path after a stalled fastboot interface. Record the command, endpoint state, probe result and recovery path in the capture directory.

### Development findings {#diagnostics-findings}

- fastboot devices only proves USB enumeration. A listed serial or successful single write does not prove that bulk and control transfers are usable.
- Too many links, no link, Status read failed, ERROR\_GEN\_FAILURE, ERROR\_SEM\_TIMEOUT and EPIPE on this bootloader interface are treated as device-side transport stalls rather than a connection-count limit.
- Persistent BootLog is the primary source only when attribution checks pass. Camera frames are retained for every configured test and remain available for manual replay. Votes from persistent logs, complete-frame grids and cropped grids are never combined.
- A completed grid decoder process only means decoding finished. It does not independently prove a kernel fault or successful iOS boot.
- Scripts use a caller-supplied serial or PERIDOT\_SERIAL instead of a personal device serial. Recovery helpers stop after a bounded probe and do not loop commands on a stalled endpoint.
- Format 2 keeps board diagnostic sources under package/. The assembled tree links that device package as kits/peridot/, so the archive build sees the existing board headers and implementations without registering a custom catalog component.
- 2026-12-24 capture 20261224-230510-0f000189c2-sync0-300 passed persistent-log attribution: boot baseline 489552841, boot\_id 486873896, header state=5, rounds=129, slots\_written=128, write\_errors=0, msg\_bytes=95843 and diag\_bytes=3454. rounds=slots\_written+1 is the panic flush increment; UFS reported log\_sync=1653/0/0 and zero log I/O failures.
- sheng-autoreset=300 was preempted by the 282.467579s watchdogd panic; the capture returned to fastboot at 627.884s through the host watchdog/grace path and Android returned at 664.919s. build-peridot-entry.py now records gpu\_addon\_sha256 and gpu\_addon\_entries, and peridot-timed-test.py rejects a GPU addon without the exact owner trust metadata.
- Capture 20261226-133242-137a998af2 passed baseline, window and parser checks. Boot ID changed from 500393923 to 508403896 and the window digest changed. The recovered log covers 561s, 273 rounds and contiguous slots 0?272 with zero write errors.
- Capture 20261226-145609-db7f0ace07 used image SHA-256 db7f0ace071f94b00f46f18ca7e60e57b9e9fef7ccbaa3696362218a17aa1dca with no\_display\_grid=true and native\_exec\_layout old=0xfffffff007310000, new=0xfffffff00a17c000, size=0xa18000.
- Persistent BootLog untagged-1da43e8e passed baseline comparison and report parsing. At 561s the log retained all 259 slots and 259 rounds with zero write errors. SpringBoard \(PID 30\), backboardd \(PID 50\) and Setup \(PID 166\) were alive in the final sample.
- The persistent log was the primary evidence. Camera frame full500.jpg was reviewed independently for the absence of a green grid.
- 2026-12-26/28 diagnostic tooling expanded with scripts/peridot-set-boot-args.py \(in-place fixed-length boot-args editing with entry.json refresh\), peridot\_recovery.py / peridot-timed-test.py support for --panic-only 8-core entries relying on sheng-autoreset without a CPU1 timer watchdog, synthetic swipe/tap stress injection, and PID1 open/read/fcntl/spawn tracing patches \(peridot-pid1-io-stats.patch, peridot-pid1-spawn-fcntl-stats.patch\).
- 2026-12-29 capture 20261229-133850-c1cc0b18c6 attribution: the missing persistent/ directory was caused by host peridot-timed-test.py terminating at \~160s \(13:41:52, after full159.jpg\) before the 320s autoreset return; the device did write a full 280s BootLog \(untagged-1d4739dc, boot\_id 491207132, 141 slots, 32692B msgbuf, 0 errors\) recovered live from unixnu after rebooting from bootloader fastboot. Both independent camera grid decodes \(full-frames 144 frames, crop 430 frames\) and untagged-1d4739dc showed the boot stalled at mount\('/private/var'\) \(0xfffffff00b0d0de8, after spaceman\_metazone\_init, A files=-1\) with \[process probe\] attempts=1 busy=1 because peridot-phase3c-vmm-amp-edge.patch enabled \_\_ARM\_AMP\_\_=1 \(CONFIG\_SCHED\_EDGE\) shifting struct thread fields before sched\_lock while build-sheng-source-storage.py reused stale pre-AMP .o objects \(BootProcessProbe.o/BootUiTraceProbe.o\) without header dependency invalidation. peridot-timed-test.py and pull-peridot-log.py now pass CREATE\_NO\_WINDOW on Windows subprocess calls.
- 2026-12-31 M3 peripheral boot-args: scripts/peridot-timed-test.py passes peridot-bt and peridot-bt-baud \(plus wpss, sensor-hid and iris\) through the optional kernel argument whitelist. peridot-bt=1 validation with peridot-timed-test.py on image cf2e0f18014c passed two consecutive temporary boots \(captures 20261231-112928-cf2e0f1801 and 20261231-113352-cf2e0f1801\).
- 2026-12-31 CM B2 validation: scripts/peridot-timed-test.py accepts an optional vm\_compression\_limit=... token from the boot image, and images 91f481d5 and ac73acf6 passed temporary boots with captures 20261231-171109-91f481d5f1, 20261231-170550-91f481d5f1 and 20261231-170009-ac73acf6df. A CDC 'g' command capture \(COM port, peridot-usb=2\) provided early kernel air-cache printf and the MEM/AIR\_CACHE snapshot that are not present in persistent BootLog; camera frames did not contain a readable DarwinBoot console.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible host or device command, matching source and image revision, attributable persistent log or clearly separated fallback report, and an accessible result.

### Current limits {#diagnostics-limits}

- Capture logs remain local under out/. The attributed December 26 window documents this run only. Panic commit and recovery behavior need separate checks.
- Running USB live log output from iOS is not implemented. The main flow still ends the temporary boot, returns to Android and reads the persistent window.

### Next action {#diagnostics-next_action}

- Retain the baseline, recovered log and camera frames for comparison with db7f0ace07 during performance testing.

### Evidence {#diagnostics-evidence}

- `source`: [Bounded WinUSB fastboot claim, exact OKAYperidot probe, stale-session state machine and one-shot temporary boot path.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/peridot_fastboot.py)
- `source`: [Evidence source selection with persistent log primary and separately recorded complete-frame and cropped grid fallbacks.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/peridot_evidence.py)
- `source`: [Host unit tests for live-session probing, stale interface refusal, response parsing and temporary boot behavior.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/tests/peridot/test_fastboot.py)
- `source`: [Timed temporary-boot driver with the optional peripheral boot-arg whitelist and persistent BootLog capture.](https://github.com/sypw233/UniXNU-peridot/blob/82ff2fcbcf1de0656f4ab902c858f5071e5eb32e/scripts/peridot-timed-test.py)

</div>
