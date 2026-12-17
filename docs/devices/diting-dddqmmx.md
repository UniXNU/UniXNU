# Redmi K50 Ultra \(diting/SM8475\): UniXNU bring-up from the Pong baseline \(dddqmmx\)

[dddqmmx/UniXNU-diting](https://github.com/dddqmmx/UniXNU-diting)

<div v-pre>

Redmi K50 Ultra \(diting / Qualcomm SM8475\) running UniXNU iOS 27.2.1 \(24B156, arm64e, iPhone18,2 / V54AP\) on an eight-core XNU 12377.121.6 source kernel with strict zero-stub 24B156 MH\_FILESET prelinking: verified cold boot from persistent boot\_b to the iOS 27 lockscreen and home screen with SM8475 UFS/APFS three-volume boot, 1220x2712 120 Hz display and DCS backlight, Adreno 730 Turnip/Metal GPU rendering, ST61Y SPI touch and SPMI hardware buttons, software IOAESAccelerator, ADSP/battery reporting, QCA6490 Wi-Fi hardware scan, and cold-boot USB console/fastboot recovery. Legacy iPadOS 18.7.10 \(22H374, Darwin 24\) remains selectable via --os ipados-18.7.10-22H374.

Source record: [porting.toml](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/porting.toml), `54b7cd546edd1124323e92cfff363812d05beaa9`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `host-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `implemented` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `host-verified` |
| [crypto](#crypto) | `device-verified` |
| [usb](#usb) | `device-verified` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#configuration-inputs}

- SoC: Qualcomm SM8475 \(Cape\), 4x Cortex-A510 + 3x Cortex-A710 + 1x Cortex-X2, GICv3, 19.2 MHz generic timer, PSCI over SMC.
- Default OS restore: iPhone18,2 \(V54AP\) iOS 27.2.1 \(24B156\), Customer Erase Install \(IPSW\), ApChipID 0x8150, ApBoardID 0x0e, arm64e MH\_FILESET kernelcache \(Darwin 27.2.0 / XNU 13432.42.3\).
- Public source baseline: UniXNU 519d80242a5028ee123447b01bc3b809baed565f, XNU 12377.121.6 \(Darwin 25.5.0, commit ac9718fb1af618d5ce8678d0dc6e8a58f252216f\), libplatform-375.120.2, libdispatch-1542.100.32, AvailabilityVersions-157.2, libpthread-539.100.4, IOStorageFamily-337.100.1, IOHIDFamily-2238.120.5.
- Legacy OS override: iPad7,11 \(J171AP\) iPadOS 18.7.10 \(22H374\) / Darwin 24.6.0 / XNU 11417.140.69.

### Configuration {#configuration-configuration}

- board.toml uses schema\_version = 2 with soc\_source = "sm8475" and default os\_profile = "ios-27.2.1-24B156".
- Default \[components\] selects ArmDTPlatform, ArmCpu, XnuPrelink and DarwinBoot; \[kernel\] selects diting\_ios27\_defconfig, arch/os/device patch series and build-diting-ios27-drivers.py.
- feeds.toml pins only the shared sm8475 SoC seed so OS-specific Apple OSS \[\[source\]\] pins in os-profiles/\*/profile.toml are never shadowed.
- Legacy iPadOS 18.7.10 \(DitingPlatform24, diting\_ipados18\_defconfig, 22H374 restore, 96 MiB payload, chip\_id 0x8010\) is retained under \[os\_overrides."ipados-18.7.10-22H374"\] with remove = \["ipsw.variant", "kernel.prelink.early\_security\_init", "kernel.prelink.extra\_args"\].

### Procedure {#configuration-procedure}

- Install repository OS profiles and component definitions into the pinned UniXNU checkout with python3 scripts/install-unixnu-inputs.py --unixnu &lt;UniXNU&gt;.
- Prepare the isolated iOS 27.2.1 tree with python3 scripts/build-diting-ios27.py --unixnu &lt;UniXNU&gt; --out &lt;build-dir&gt; --stage prepare --jobs 8.
- Validate the board configuration and porting record with python3 -m unittest discover -s tests -p test\_diting\_ios27.py -v and python3 &lt;UniXNU&gt;/scripts/porting-record.py check --device .

### Development findings {#configuration-findings}

- Default target switched from ipados-18.7.10-22H374 to ios-27.2.1-24B156 in board.toml, feeds.toml, unixnu.lock and porting.toml while keeping --os ipados-18.7.10-22H374 resolvable.
- 24B156 ships both Recovery Customer Install and Customer Erase Install \(IPSW\) Erase BuildIdentities; diting\_ios27.restore\_identity\(\) and \[ipsw\] variant enforce exact Customer Erase Install selection.
- Because Apple has not published xnu-13432.42.3 source, the port builds xnu-12377.121.6 with arm64e compatibility patches and tracks restore kernel and source kernel versions separately.

### Completion criteria {#configuration-completion}

- UniXNU resolves the four format 2 layers \(arm64e, sm8475, ios-27.2.1-24B156, diting\) without --os and resolves ipados-18.7.10-22H374 cleanly when --os ipados-18.7.10-22H374 is supplied.
- Host identity, DTB and porting-record checks pass with zero errors.

### Current limits {#configuration-limits}

- Apple IPSW members, private device firmware and local build trees stay outside Git.
- tests/test\_diting\_platform\_identity.py C++ subtest expects drivers/ArmDTPlatform/DitingPlatformIdentity.h which is absent from the current vendored ArmDTPlatform tree.

### Next action {#configuration-next_action}

- Keep configs/diting-ios27-inputs.toml, os-profiles/ios-27.2.1-24B156/profile.toml and unixnu.lock synchronized whenever upstream UniXNU or component pins advance.

### Evidence {#configuration-evidence}

- `host`: [12/12 iOS 27 identity/strict-prelink/override checks and 2/2 hardware DTB tests PASS; default board.toml resolves ios-27.2.1-24B156 and --os ipados-18.7.10-22H374 resolves legacy Darwin 24.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/tests/test_diting_ios27.py)
  Command: <code>python3 -m unittest discover -s tests -p test_diting_ios27.py -v &amp;&amp; python3 -m unittest discover -s tests -p test_diting_dtb.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.
- `source`: [Documents exact 24B156 restore selection, arm64e source baseline, isolated build entry points and hardware bring-up record.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/README.zh.md)

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium UEFI firmware \(Platforms/Xiaomi/ditingPkg\) built as SILICIUM\_UEFI.fd with 112-byte BootShim and Android boot v4 packaging.
- Upstream DarwinBoot \(commit 3c75734014cdab0acd9541e88057b7606ee7ae08\) plus patches/components-ios27/darwinboot-replace-in-ram.patch.
- DitingBootMemoryDxe PONGFAT1 initrd envelope \(128 MiB scan limit; 112 MiB FAT payload used for iOS 27.2.1\).

### Configuration {#firmware-configuration}

- board.toml \[firmware\] selects Platforms/Xiaomi/ditingPkg/diting.dsc with DITING\_INITRD\_DISK\_ENABLED=1 and scripts/build-diting-hardware-dtb.py preflight.
- board.toml \[payload\] sets dram\_size = 0x200000000, size\_mib = 112, title = "Diting iOS 27.2.1" and \[payload.adt\] owned\_memory\_size = "0x100000000", chip\_id = "0x8150".
- EFI/UniXNU/unixnu.toml loads DarwinBoot.efi and boots kernel.macho with kernel.macho.adt, kernel.macho.trustcache and kernel.macho.gpuaddon.

### Procedure {#firmware-procedure}

- Build DarwinBoot.efi for iOS 27 with scripts/build-diting-ios27-loader.py and check it with scripts/check-diting-ios27-loader.py.
- Pack the 112 MiB FAT volume into a PONGFAT1 ramdisk and Android boot v4 image with scripts/build-diting-ios27-bootimg.py.
- Test via fastboot boot &lt;image&gt; or convert with img2simg &lt;raw&gt; &lt;sparse&gt; 4096 and flash boot\_b for persistent cold boot.

### Development findings {#firmware-findings}

- DitingBootMemoryDxe validates the 4096-byte PONGFAT1 header and accepts up to 128 MiB; 112 MiB fits the \~94 MiB 24B156 fileset kernel, DarwinBoot.efi, ADT, trustcache bundle and GPU addon.
- darwinboot-replace-in-ram.patch lets DarwinBoot place the arm64e MH\_FILESET kernel cleanly within the owned 4 GiB bootstrap window on Diting's discontiguous DRAM layout.
- Firmware passes the 1220x2712 GOP framebuffer at 0xb8000000 and PSCI over SMC without modifying Android boot\_a.

### Completion criteria {#firmware-completion}

- Cold boot from boot\_b enters UniXNU UEFI, loads DarwinBoot.efi, validates the 112 MiB PONGFAT1 volume and hands off the 24B156 fileset kernel and ADT to XNU.

### Current limits {#firmware-limits}

- Mu-Silicium UEFI checkout is external; the device repository carries ditingPkg, patches and FDT inputs.
- Active persistent slot testing targets boot\_b; stock Android boot\_a is kept untouched.

### Next action {#firmware-next_action}

- Keep the verified 112 MiB PONGFAT1 v4 image layout and update boot\_b only after full regression checks.

### Evidence {#firmware-evidence}

- `device`: [Repeated pure cold boots on device 1d4eb066 from boot\_b hand off 94,076,928-byte 24B156 kernel.macho to iOS 27.2.1 userspace with zero loader errors.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/README.zh.md)
  Command: <code>fastboot -s 1d4eb066 -S 32M flash boot_b boot-ios27-gpu-btnbl120-3-112/diting-ios27-boot.sparse.img &amp;&amp; fastboot -s 1d4eb066 reboot</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`, `ArmDTPlatform`.

### Hardware and dependencies {#cpu-inputs}

- SM8475 Kryo 8-core topology: cpu0-3 Cortex-A510 \(E, MPIDR 0x000..0x300\), cpu4-6 Cortex-A710 \(P, 0x400..0x600\), cpu7 Cortex-X2 \(P, 0x700\).
- GICv3 distributor at 0x17100000 \(0x10000\), redistributor at 0x17180000 \(0x200000, stride 0x40000\); 19.2 MHz ARM generic timer; PSCI 1.0 over SMC.
- Upstream ArmCpu \(5f3702697ed80fd2e98594de1af7e32b4b77b08b\) and ArmDTPlatform \(417ff95d6a6e8607ddea9309ec45c3bfd4a67c60\).

### Configuration {#cpu-configuration}

- configs/diting\_ios27\_defconfig enables CONFIG\_XNU\_ARM\_DT\_PLATFORM=y, CONFIG\_XNU\_ARMCPU=y, CONFIG\_XNU\_NATIVE\_ARCH\_TIMER=y, CONFIG\_XNU\_NATIVE\_PAN=y.
- board.toml \[payload\] kernel\_args sets cpus=8, smp=1, armcpu-self-ipi=1, armcpu-edge=1, use\_contiguous\_hint=0.
- patches/xnu-ios27/ adds secondary-affinity, secondary-cpu-bringup, no-cntp-ctl, no-iortc-wait, arm64e IOWorkLoop active-eventsource fix, and CPU idle/EPSS hooks.

### Procedure {#cpu-procedure}

- Compile ArmDTPlatform and ArmCpu through \[kernel\] archives and link them into the arm64e XNU 12377 kernel.
- Boot with cpus=8 smp=1 armcpu-self-ipi=1 and verify all 7 secondary cores come online and handle IPIs and interrupts without panics.

### Development findings {#cpu-findings}

- Secondary arm64e CPU bring-up on SM8475 requires PoC cache cleaning of ResetHandlerData, CpuDataEntries, cpu\_data\_ptr, cpu\_ttep, native\_pac\_keys and reachable L1/L2/L3 page tables before PSCI CPU\_ON, keeping LowExceptionVectorBase until TPIDR\_EL1 is set, and issuing isb sy after CPACR\_EL1 and VBAR\_EL1 updates.
- armcpu-self-ipi=1 restores cpu\_signal\(\) inter-processor interrupts across all 8 cores; sm8475-no-iortc-wait.patch eliminates the 30 s bsd\_init\(\) IORTC wait.
- With arm64e -fptrauth-function-pointer-type-discrimination, OSMetaClassBase::\_ptmf2ptf returns a shared \_vfpthunk\_ causing IOWorkLoop::eventSourcePerformsWork\(\) to misclassify active IOInterruptEventSource instances as passive; ios27-ioworkloop-arm64e-active-eventsource.patch fixes this and unblocks ADSP/battery interrupt delivery.
- DitingCpuPolicy27.cpp and ios27-diting-cpu-idle.patch implement iOS 27 CPU idle and EPSS frequency governance.

### Completion criteria {#cpu-completion}

- All 8 SM8475 cores \(CPU 0..7\) come online cleanly with zero SMP failures and sustain full iOS 27.2.1 userspace.

### Current limits {#cpu-limits}

- Native PAC feature bits are present on all 8 cores, while full EL0/EL1 PAC key-access roundtrip qualification and measured EPSS frequency readbacks under load remain ongoing.
- Deep CPU cluster power-collapse / full system suspend-resume is not yet qualified.

### Next action {#cpu-next_action}

- Validate iOS 27 CPU idle and EPSS power reductions on device alongside the charging/power governance build.

### Evidence {#cpu-evidence}

- `device`: [Device 1d4eb066 verified all 7 secondary cores online \(SMP\_STATE: run=7 step=0,7,7,7,7,7,7,7 fail=0,0,0,0,0,0,0,0 rc=0\) with zero panics; sustained across 261 iOS 27.2.1 processes on persistent boot\_b.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/%E4%BA%A4%E6%8E%A5-2026-11-23-ios27-24B156-%E4%B8%A5%E6%A0%BC%E9%A2%84%E9%93%BE%E6%8E%A5%E6%B8%85%E9%9B%B6%E4%B8%8E8%E6%A0%B8%E5%AD%98%E5%82%A8APFS%E5%AE%9E%E6%9C%BA%E9%AA%8C%E8%AF%81.md)
  Command: <code>fastboot -s 1d4eb066 boot boot-diag-31a/diting-ios27-boot.img</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

## Memory and DMA {#memory}

`host-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#memory-inputs}

- Measured 8 GiB Diting live Recovery memory/reg: 5 discontiguous DRAM banks \(0x80000000+0x6a000000, 0xf4600000+0xba00000, 0x800000000+0x39700000, 0x839d00000+0x1e00000, 0x840000000+0x140000000; sum 8,337,227,776 bytes\) plus 38 no-map reserved regions including GOP splash \(0xb8000000, 43 MiB\) and ramoops \(0xa7000000, 4 MiB\).
- Apps SMMU-500 at 0x15000000 \(0x100000; 75 HW context banks and 113 SMR match groups observed on this SM8475 unit\).
- SM8475 DDR/LLCC BCM voting units \(DitingMemoryPolicy.h, DitingMemoryBandwidth.cpp\).

### Configuration {#memory-configuration}

- dts/diting.dts carries the 5 measured DRAM banks and no-map reservations; board.toml \[payload\] sets dram\_size = 0x200000000 and \[payload.adt\] owned\_memory\_size = "0x100000000".
- scripts/build-diting-ios27-bootimg.py encodes diting-dram-ranges and diting-allocatable-ram in /chosen from configs/diting-memory-sm8475.json.
- ArmSmmu4K provides shared 4 KiB page-table programming serialized via DitingPlatformResources for UFS \(SID 0xe0, bank 74\), Adreno GPU, and QCA6490 PCIe0 \(SID 0x1c01\).

### Procedure {#memory-procedure}

- Run host memory-policy and bandwidth-probe checks with python3 -m unittest tests/test\_diting\_memory.py tests/test\_diting\_bandwidth\_probe.py -v.
- Check firmware memory map consistency against dts/diting.dts with scripts/check-firmware-memory.py.

### Development findings {#memory-findings}

- Keeping nominal physical capacity \(8 GiB\) distinct from the reported bank sum \(8,337,227,776 bytes\) prevents allocating across physical DRAM holes.
- DitingMemoryBandwidth.cpp and DitingMemoryPolicy.h add dynamic DDR/LLCC bandwidth profile voting instead of locking DDR at maximum frequency.
- SMMU context-bank and SMR updates across UFS, GPU and Wi-Fi must be serialized under shared platform locks.

### Completion criteria {#memory-completion}

- All 5 DRAM banks and reservations pass host validation, SMMU mappings operate cleanly for UFS/GPU/Wi-Fi, and dynamic DDR/LLCC profiles pass unit tests.

### Current limits {#memory-limits}

- Real-time DDR/LLCC frequency readback and sustained power savings of the dynamic bandwidth profiles remain to be measured on device.
- Legacy 12 GiB memory profile \(configs/diting-memory-sm8475-12g-services57a.json\) is preserved for reference only.

### Next action {#memory-next_action}

- Measure active vs idle power impact of the dynamic DDR/LLCC bandwidth profiles on device 1d4eb066.

### Evidence {#memory-evidence}

- `host`: [Memory BCM unit / shared LLCC slice ownership and bandwidth-monitor contract tests PASS.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/tests/test_diting_memory.py)
  Command: <code>python3 -m unittest tests/test_diting_memory.py tests/test_diting_bandwidth_probe.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.
- `source`: [Records measured 5-bank DRAM layout and reserved regions verified on device 1d4eb066.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/configs/diting-memory-sm8475.json)

## Storage and root {#storage}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#storage-inputs}

- SM8475 UFS host controller at 0x01d84000 \(size 0x3000\), SMMU stream ID 0xe0 \(bank 74\), SPI 265, LUN 0 \(4096-byte logical blocks\).
- Measured userdata partition \(/dev/block/sda37\): 4 KiB LBA 0x2F8A00..0x3ADF3FA \(58,616,315 blocks, 223.6 GiB\).
- Decrypted 24B156 OS \(10,580,131,840 bytes, UUID 2913A3C9-CACD-44DB-A47E-90F19C3610A5\), SystemOS \(6,322,913,280 bytes, UUID C78313FC-73C7-461D-A8A7-D3273E1B2B7B\), 8 GiB writable Data volume, and 47 MiB PWF2 firmware package at 64 GiB offset in sda37.

### Configuration {#storage-configuration}

- board.toml \[userdata\] pins first\_lba = 0x2F8A00, last\_lba = 0x3ADF3FA, lba\_bytes = 4096; os-profiles/ios-27.2.1-24B156/profile.toml pins OS and SystemOS volume UUIDs.
- board.toml \[payload\] kernel\_args sets native-source-storage=1, diting\_ufs\_readwrite=1, diting\_fast\_cs=1, no-lc=1, owner-dataprotect=1, lcks=0x10.
- board.toml \[kernel.prelink\] roots include com.apple.filesystems.apfs, com.apple.iokit.IOStorageFamily and com.apple.AppleFSCompression.AppleFSCompressionTypeZlib.

### Procedure {#storage-procedure}

- Publish OS, SystemOS and Data windows via DitingUfsTransport.cpp \(UniXNUBlockStorageDevice\) behind the SHNGROOT directory on sda37.
- Mount 24B156 OS root, union-mount SystemOS over /, and mount writable Data on /private/var; on first boot or migration, ios27-data-init-from-os.patch copies the 52 removable apps from OS /private/var/staged\_system\_apps \(501:501 ownership\) into writable Data and seeds migration/preference plists.
- Serve signed adsp.mbn and QCA6490 Wi-Fi firmware on demand from the 4K-aligned PWF2 package at 64 GiB offset.

### Development findings {#storage-findings}

- DitingUfsTransport.cpp handles both direct IOBlockStorageDevice binding \(iPadOS 18\) and deferred UniXNUBlockStorageDevice subclassing \(iOS 27\).
- lcks=0x10 eliminates RWLock debug-tracking false positives between RELEASE APFS 3288.42.1 and DEVELOPMENT XNU; diting\_fast\_cs=1 cuts time to Early boot complete from \~130 s to \~9 s.
- Copying /private/var/staged\_system\_apps directly into writable Data replaces the read-only /Applications MNT\_UNION workaround and triggers clean DataMigration/SystemAppMigrator/LaunchServices registration.
- Under Wi-Fi bring-up \(wifi27-5\), wifid th\#1 was observed blocked inside VNOP\_WRITE during SCPreferencesLock write\(fd=15\); APFS write-path/vnode locking on that path is under investigation.

### Completion criteria {#storage-completion}

- SM8475 UFS + SMMU + APFS 3288.42.1 reliably mounts 24B156 OS, SystemOS and writable Data across cold boots and boots /sbin/launchd into full iOS 27.2.1 userspace.

### Current limits {#storage-limits}

- The VNOP\_WRITE stall observed in wifid SCPreferencesLock \(wifi27-5\) is not yet root-caused.
- Image hashing and whole-image readback are skipped by local policy; SHNGROOT header checksum validation is retained.

### Next action {#storage-next_action}

- Inspect the full kernel stack beneath VNOP\_WRITE for wifid's SCPreferencesLock file write to unblock Wi-Fi preferences persistence.

### Evidence {#storage-evidence}

- `device`: [Device 1d4eb066 cold boots 24B156 OS \(2913A3C9-...\), SystemOS \(C78313FC-...\) and writable Data over SM8475 UFS/SMMU with APFS 3288.42.1, loading external TrustCaches and launching 261 iOS 27.2.1 processes in \~9 s to Early boot complete.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/README.zh.md)
  Command: <code>fastboot -s 1d4eb066 reboot</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

## Display {#display}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#display-inputs}

- Visionox AMOLED command-mode DSI0 panel \(1220x2712, 60/90/120 Hz, 24-bit RGB888, sRGB gamut, inverted DBV 1..4095 via DCS 0x51 write / 0x52 4x readback\).
- SM8475 MDSS MDP \(0x0ae00000\), DISPCC \(0x0af00000\), DSI0 \(0x0ae94000\) and UEFI GOP framebuffer at 0xb8000000.
- 24B156 IOMobileFramebufferLegacy and CoreBrightness ABI \(configs/legacy-display-24B156.json\).

### Configuration {#display-configuration}

- board.toml \[payload\] kernel\_args enables offline-mobile-graphics-load=1, offline-mobile-graphics-client=1, offline-legacy-register=1, offline-legacy-gop=1, offline-legacy-unit-scale=3, offline-legacy-pm=1, offline-legacy-validate=1, offline-legacy-transfer=1, offline-legacy-cpu-present=1, offline-legacy-phase=4, vsync=120, vsync-fixed=1, sheng-fb-half=2, diting\_panel\_hz=120, diting\_backlight=1.
- scripts/build-diting-ios27-bootimg.py injects /chosen/diting-dsi-backlight, /chosen/diting-dpu-timing and /chosen/diting-dsi-panel.

### Procedure {#display-procedure}

- Bring up IOMobileFramebufferLegacy with NativeLegacyDisplay announcing requested=1 and powered=1, switch the panel to 120 Hz via DSI0, and register DitingBacklight using AppleARMBacklight's existing metaclass.
- Install the PAC-safe -\[BrightnessSystemInternal initBLControl:\] hook in DitingMetalPlugin.mm to switch CoreBrightness from mode=3 \(VMBLControl\) to mode=1 \(physical BLControl\).
- Verify panel mode, colour order, DCS readback and framebuffer output via USB console display commands and scripts/diting-screen-capture.py.

### Development findings {#display-findings}

- Announcing OriginalLegacyStateRequest&\#123;0, 1, 0, 1, 1, &\#123;&\#125;&\#125; unblocks IOMobileFramebufferLegacy swaps on 24B156 \(100/100 swaps accepted, Apple boot logo transitioning to the iOS 27 lockscreen\).
- sheng-fb-half=2 fixes 16-bit half-float framebuffer overexposure on the iOS 27 home screen.
- Panel mode switching achieves 120 Hz \(panel stage=6 error=0 target\_hz=120, 19.2 MHz PANEL\_TS hardware scan cadence measured at 121.79 Hz; address\_mode=00 RGB, pixel\_format=07 RGB888, colour\_error=0\).
- DitingBacklight DCS 0x51/0x52 readback passes \(level=307 raw=1228 err=none\) and CoreBrightness opens IOMobileFramebuffer clients \#5/\#6/\#7 with zero sandbox denials.

### Completion criteria {#display-completion}

- 1220x2712 display renders iOS 27.2.1 UI at 120 Hz TE cadence with accurate RGB colours and working DCS backlight control.

### Current limits {#display-limits}

- Physical 120 fps sustained UI frame pacing and display sleep/wake full power-off recovery remain to be certified.

### Next action {#display-next_action}

- Verify user-facing brightness slider, Night Shift/True Tone colour behaviour and screen-off/on display resume on device.

### Evidence {#display-evidence}

- `host`: [Backlight, display, refresh-clock and panel-selection host tests PASS.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/tests/test_diting_backlight.py)
  Command: <code>python3 -m unittest tests/test_diting_backlight.py tests/test_diting_display.py tests/test_diting_display_refresh.py tests/test_diting_display_solid.py tests/test_diting_panel.py tests/test_diting_panel_selection.py tests/test_diting_refresh_clock.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.
- `device`: [Cold boot on device 1d4eb066 \(boot-ios27-gpu-btnbl120-3-112\): panel target\_hz=120 PASS \(121.79 Hz measured TE\), display color PASS, DitingBacklight DCS readback PASS, CoreBrightness mode=3-&gt;1 ok=1.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/README.zh.md)
  Command: <code>python3 scripts/diting-usb-libusb.py cmd 'display panel' &amp;&amp; python3 scripts/diting-usb-libusb.py cmd 'display color'</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

## Input {#input}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#input-inputs}

- ST61Y SPI touchscreen on QUP0 SE4 \(0x00990000\): GPIO 20 reset, GPIO 21 IRQ, GPIO 71 AVDD, pm8350c\_l2 VDD \(1.8 V\), GPIO 119 panel ID \(high selects ST61Y; low retains GT9916S path\).
- Hardware buttons over SM8475 SPMI arbiter v7 \(core 0xc400000, cnfg 0xc42d000, obsrvr 0xc440000\): PMK8350 PON \(PPID 0x013 bit 7 Power, bit 6 Vol-\) and PM8350 GPIO6 \(PPID 0x18d active-low Vol+\).
- 24B156 IOHIDFamily ABI \(configs/hid-device-24B156.json\).

### Configuration {#input-configuration}

- board.toml \[payload\] kernel\_args sets offline-key-events=1, offline-hid-input=1, offline-hid-home=1, touch-hid=1, diting\_touch=1, diting\_buttons=1.
- scripts/build-diting-ios27-bootimg.py publishes /arm-io/diting-buttons and /buttons \(home-button-type = 2, opposed-power-vol-buttons = 1\).

### Procedure {#input-procedure}

- Build DitingTouch27.cpp, DitingButtons27.cpp and NativeHidInput27.cpp into libDitingUfs27.a.
- Map normalized 0..65535 ST61Y coordinates linearly to 0..32767 HID digitizer coordinates and set kIOHIDDigitizerEventFromEdgeTip \(0x800\) on edge contacts in backboardd via DitingMetalPlugin.mm.
- Test touch and buttons physically and via USB console hid tap / hid swipe and cmd buttons.

### Development findings {#input-findings}

- Fixing double-scaling in NativeHidInput27.cpp \(mapping 0..65535 directly to 0..32767\) restored full-screen touch coverage across 1220x2712.
- Installing a PAC-safe ObjC swizzle on -\[BKHIDDirectTouchEventProcessor processEvent:sender:dispatcher:\] sets kIOHIDDigitizerEventFromEdgeTip \(0x800\) for bottom Home Bar contacts \(y &gt; 0.921\), enabling swipe-up lockscreen unlock.
- DitingButtons27.cpp uses 10 ms normal / 5 ms debounce read-only SPMI observer polling to avoid PDC v2.7 \(0x20700\) shared interrupt storms and reports Power \(0x30\), Vol+ \(0xe9\) and Vol- \(0xea\) on Consumer Report 2.
- DitingTouch27.cpp exposes USB remote hid tap and hid swipe commands for automated UI testing.

### Completion criteria {#input-completion}

- ST61Y touch, edge-swipe lockscreen unlock, USB HID injection and SPMI Power/Vol+/Vol- hardware keys operate reliably in iOS 27.2.1.

### Current limits {#input-limits}

- Multi-finger gestures \(pinch/zoom\) and long-term sleep/wake touch and button recovery require further interactive confirmation on iOS 27.2.1.

### Next action {#input-next_action}

- Confirm physical button feel, lock/wake cycle recovery and multi-touch gestures on the latest iOS 27.2.1 boot\_b build.

### Evidence {#input-evidence}

- `host`: [7/7 ST61Y/GENI-SPI/GCC-vote/ADT touch tests and keyboard host test PASS.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/tests/test_diting_touch.py)
  Command: <code>python3 -m unittest tests/test_diting_touch.py tests/test_diting_keyboard.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.
- `device`: [Cold boot on device 1d4eb066: BUTTONS stage=3 irq\_mode=0 pon=407 gpio6=434 pdc=0x20700 err=0 usable=1/1/1 sink=1; edge-touch swipe down \(x=0.595 y=0.962 edge=1\) unlocked lockscreen to iOS 27 home screen.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/README.zh.md)
  Command: <code>python3 scripts/diting-usb-libusb.py cmd buttons</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

## GPU {#gpu}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#gpu-inputs}

- Qualcomm Adreno 730 \(SM8475 / Cape GPUCC\) with device-extracted a730\_sqe.fw, gmu\_gen70000.bin and a730\_zap.&\#123;mdt,b01,b02&\#125; firmware.
- arm64e Mesa Turnip \(libvulkan\_freedreno.dylib\), metal2vulkan Rust translator, and DitingMetalPlugin.mm packaged as kernel.macho.gpuaddon with matching trustcache-24B156-gpu.bundle.
- 24B156 IOGPUFamily \(162.16.1\), IOSurface \(403.1\) and MTLCompiler.framework/Versions/32023 ABI \(configs/diting-iogpu-24B156.json\).

### Configuration {#gpu-configuration}

- board.toml \[payload\] kernel\_args sets diting\_adreno\_start=1, gpu-metal=1, diting\_metal=1, sheng-fb-gpu=1, gpu-addon=1.
- board.toml \[kernel.prelink\] roots include com.apple.iokit.IOGPUFamily, com.apple.iokit.IOSurface and com.apple.iokit.IOMobileGraphicsFamily.

### Procedure {#gpu-procedure}

- Compile Adreno 730 kernel driver \(GMU/CP/HFI/ZAP/SMMU/DCVS\) into libDitingUfs27.a and stage the arm64e Turnip/Metal userspace bundle as kernel.macho.gpuaddon.
- Boot with gpu-addon=1 and inspect GPU initialization, Metal client attachment, swap completion counts and framebuffer RGB values via USB console.

### Development findings {#gpu-findings}

- Bypassing the iPadOS-18-only IOCoreSurfaceRoot selector 0x504f4701 under DITING\_GUEST\_24B156 while keeping syncActiveImports enabled stable iOS 27 surface handoff.
- Upgrading NativeBridgeMetalFrontend.mm to MTLCompiler.framework/Versions/32023 and adding sandbox-safe propertyFalse / METAL2VULKAN\_SHADER\_CACHE\_OPTIONAL=1 enabled backboardd, SpringBoard, MercuryPosterExtension and WidgetRenderer\_Default to acquire real Adreno 730 Metal devices \(status=0x0\).
- Porting the linear BGRA GMEM load/store fix into arm64e libvulkan\_freedreno.dylib eliminated red/blue channel inversion on the iOS 27 framebuffer.
- GPU runtime DCVS was added to DitingAdrenoPlatform.cpp and DitingAdrenoGmu.c so the GPU scales down instead of remaining locked at 900 MHz.

### Completion criteria {#gpu-completion}

- Adreno 730 GMU/CP boots cleanly, system UI compositors render via real Turnip/Metal acceleration with zero failed copies and accurate colours.

### Current limits {#gpu-limits}

- Sustained 120 fps physical UI frame pacing and GPU power/frequency measurements under runtime DCVS are not yet certified.
- Legacy iPadOS 18 GPU automation scripts and services198-213 diagnostics remain preserved in the repository.

### Next action {#gpu-next_action}

- Qualify GPU runtime DCVS stability and power savings on device 1d4eb066 under idle and active UI workloads.

### Evidence {#gpu-evidence}

- `host`: [Adreno startup, GPU clock, stream and wait host unit tests PASS.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/tests/test_adreno_startup.py)
  Command: <code>python3 -m unittest tests/test_adreno_startup.py tests/test_diting_gpu_clock.py tests/test_diting_gpu_stream.py tests/test_diting_gpu_wait.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.
- `device`: [Device 1d4eb066 verified sustained Adreno 730 Metal rendering and scanout\_convert \(offers=26185 comp=26185 fail=0 acc=26187 rej=0 lit=1024/1024\) and corrected warm RGB pixel output.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/README.zh.md)
  Command: <code>python3 scripts/diting-usb-libusb.py cmd 'display pixels'</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

## Network {#network}

`implemented`

Components: `XnuPrelink`.

### Hardware and dependencies {#network-inputs}

- Qualcomm QCA6490 WLAN over PCIe0 \(0x01c00000, SMMU SID 0x1c01\) with 82-entry PHY sequence, GPIO 80/94/95/96/204 and RPMh rails.
- Device-extracted QCA6490 firmware \(222 files: amss20.bin, m3.bin, regdb.bin, bdwlan.\*\) loaded from the UFS PWF2 package.
- Linux 7.0.14 ath11k / MHI / QMI sources compiled as arm64e-apple-ios27.2 with -fptrauth-function-pointer-type-discrimination.

### Configuration {#network-configuration}

- board.toml \[payload\] kernel\_args sets diting\_wifi=1; scripts/build-diting-ios27-bootimg.py publishes /arm-io/wlan \(qcom,qca6490-wlan\) to satisfy com.apple.wifid \_LimitLoadToDeviceTree.
- DitingWifiPlatform.cpp publishes /chosen/mac-address-wifi0 and /arm-io/wlan/local-mac-address early and updates them with the hardware MAC.

### Procedure {#network-procedure}

- Compile the 37 ath11k/MHI/QMI units into arm64e DitingAth11k-linked.o and link DitingWifiNet.cpp / DitingWifiPlatform.cpp into libDitingUfs27.a.
- Run host protocol/slab checks with python3 -m unittest tests/test\_diting\_wifi\_ios27.py -v and on-device automated checks with scripts/test-diting-ios27-wifi.py.

### Development findings {#network-findings}

- On device 1d4eb066 \(wifi27-5\), QCA6490 initializes over PCIe0/MHI/QMI, mounts en0 at \~17.4 s, and consistently scans 21-48 real access points \(WIFI\_STATUS ready=1, WIFI\_RADIO stage=6 bss=48\) with zero wifid/configd sandbox denials.
- kCardCaps was extended to 32 bytes and association events aligned to iOS 27's 540-byte wire layout \(DitingWifiProtocol27.h, ios27-wifi-association-event.patch\); PF\_SYSTEM events wake wifid and wifip2pd immediately.
- Settings -&gt; Wi-Fi list and toggle remain blocked inside userspace wifid: th\#1 sleeps permanently in VNOP\_WRITE during SCPreferencesLock write\(fd=15\), and th\#3 blocks on a full 5/5 Mach port queue \(msg ID 11601\) inside libsystem\_trace while holding a lock that stalls th\#4..th\#6.
- kSupportedChannels / kHwSupportedChannels currently encodes 6 GHz frequencies \(&gt;= 5955 MHz\) with the 5 GHz formula and needs filtering to 2.4/5 GHz.

### Completion criteria {#network-completion}

- wifid completes WiFiDeviceOpen without stalled threads, Settings -&gt; Wi-Fi displays live networks and toggles power, and en0 associates, obtains IPv4 via DHCP and passes packets.

### Current limits {#network-limits}

- Hardware scanning, CoreWiFi read queries and PF\_SYSTEM wakeups work on device, but Settings UI Wi-Fi list, toggle, association and IP data transfer are not yet working on iOS 27.2.1.

### Next action {#network-next_action}

- Root-cause and fix wifid th\#1 VNOP\_WRITE lock-file stall and th\#3 libsystem\_trace Mach port 11601 deadlock, filter supported channels to 2.4/5 GHz, and run end-to-end Wi-Fi association tests.

### Evidence {#network-evidence}

- `host`: [4/4 iOS 27 Wi-Fi protocol layout, DMA slab allocator, BDF/regdb/MSI invariants and ath11k fallback tests PASS.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/tests/test_diting_wifi_ios27.py)
  Command: <code>python3 -m unittest tests/test_diting_wifi_ios27.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.
- `source`: [Records wifi27-5 device observations \(48 scanned APs, CoreWiFi queries, zero sandbox denials\) and exact wifid thread stack root causes.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/%E4%BA%A4%E6%8E%A5-2026-11-24-ios27-24B156-WiFi%E8%AF%8A%E6%96%AD%E4%B8%8E%E8%87%AA%E5%8A%A8%E6%B5%8B%E8%AF%95%E8%BF%9B%E5%BA%A6.md)

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- No cellular baseband / modem driver is enabled in the iOS 27.2.1 configuration; modem\_a is read offline solely for ADSP and QCA6490 Wi-Fi firmware extraction.

### Configuration {#cellular-configuration}

- board.toml \[components\] omits QcomBaseband; no QRTR/IPA/QMAP modem driver is built or linked.

### Procedure {#cellular-procedure}

- Keep cellular baseband disabled while completing Wi-Fi, audio and power bring-up on iOS 27.2.1.

### Development findings {#cellular-findings}

- iPhone18,2 \(V54AP\) iOS 27.2.1 userspace boots and runs stably without an active baseband driver.

### Completion criteria {#cellular-completion}

- Explicitly excluded from current board scope; re-evaluate only if SM8475 modem/QRTR/IPA bring-up is initiated.

### Current limits {#cellular-limits}

- Cellular voice, SMS, SIM and mobile data are out of scope for this Wi-Fi-only bring-up milestone.

### Next action {#cellular-next_action}

- None until cellular baseband bring-up is explicitly scoped.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`implemented`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#audio-inputs}

- SM8475 ADSP PAS1 subsystem \(signed adsp.mbn loaded from the UFS PWF2 package\).
- Dual TFA9873 speaker amplifiers \(requires device tfa98xx.cnt container\) and WCD938x audio codec over MI2S/SoundWire.
- 24B156 IOAudio2Family prelinked in kernel.macho.

### Configuration {#audio-configuration}

- board.toml \[payload\] kernel\_args sets diting\_adsp=2; \[kernel.prelink\] roots include com.apple.iokit.IOAudio2Family.
- DitingFirmware.c reads adsp.mbn on demand from the 64 GiB UFS PWF2 firmware package under DITING\_GUEST\_24B156.

### Procedure {#audio-procedure}

- Boot ADSP PAS1 via DitingAdsp.cpp and verify ADSP stage=13 and GLINK readiness over USB console.
- Run ADSP ELF/PAS parser tests with python3 -m unittest tests/test\_diting\_adsp\_firmware.py -v.

### Development findings {#audio-findings}

- DitingAdsp boots signed adsp.mbn cleanly on iOS 27.2.1 cold boots \(ADSP stage=13\), hosting PMIC\_RTR\_ADSP\_APPS GLINK for battery and UCSI.
- Legacy iPadOS 18 audio playback/volume history is recorded under migration/ipados18/, but native iOS 27.2.1 AudioReach/IOAudio2 PCM playback and capture have not yet been adapted or verified.

### Completion criteria {#audio-completion}

- ADSP AudioReach routes, TFA9873/WCD938x codecs and IOAudio2Family deliver audible PCM playback, volume control and capture on iOS 27.2.1.

### Current limits {#audio-limits}

- ADSP subsystem bring-up is verified on device, while iOS 27.2.1 PCM audio output and microphone capture remain unadapted.

### Next action {#audio-next_action}

- Port and qualify the SM8475 AudioReach / TFA9873 / IOAudio2Family audio path on iOS 27.2.1 once Wi-Fi and charging governance stabilize.

### Evidence {#audio-evidence}

- `host`: [8/8 ADSP PAS ELF32/ELF64 and compressed firmware parser tests PASS.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/tests/test_diting_adsp_firmware.py)
  Command: <code>python3 -m unittest tests/test_diting_adsp_firmware.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.
- `source`: [Confirms ADSP stage=13 online on iOS 27.2.1 cold boots via UFS PWF2 adsp.mbn.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/README.zh.md)

## Power {#power}

`host-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#power-inputs}

- PM8350B main charger and dual SMB1394 charge pumps managed by ADSP msm/adsp/charger\_pd over GLINK channel PMIC\_RTR\_ADSP\_APPS \(owner 32778 battery-charger, owner 32779 ucsi-glink\).
- SM8475 RPMh RSC \(0x17a00000\) and shared voltage/clock rails managed via DitingRpmhAggregator.h and DitingPlatformResources.

### Configuration {#power-configuration}

- board.toml \[payload\] kernel\_args sets diting\_adsp=2; DitingPmicGlink multiplexes PMIC\_RTR\_ADSP\_APPS across owner 32778 \(DitingBattery / DitingBattmgr\) and owner 32779 \(DitingUcsi\).
- DitingBattery implements whitelisted Battmgr writes with thermal hysteresis and exposes diting\_battery\_usb\_data\_online\(\) and diting\_battery\_snapshot\_text\(\) for USB role gating and diagnostics.

### Procedure {#power-procedure}

- Run battery protocol, safe-write thermal hysteresis and RPMh consumer max-aggregation tests with python3 -m unittest tests/test\_diting\_battery.py tests/test\_diting\_rpmh\_aggregator.py -v.
- Inspect live battery/charger state on device via USB console battery command and ramoops transition logs.

### Development findings {#power-findings}

- After fixing arm64e IOWorkLoop active event sources, DitingBattery reaches stage=4 on iOS 27.2.1 cold boots and reports live SOC, cell voltage, VBUS, external supply and charging status.
- Baseline testing \(boot-ios27-gpu-freshdata5-112\) showed PC USB SDP \(500 mA / 2.25 W\) net drain under unlocked clocks and DitingUsb D+ pull-up interfering with wall-charger BC1.2/PD detection.
- Commit 44d25d4 implemented PMIC GLINK multi-owner routing, UCSI client, safe whitelisted Battmgr writes with thermal hysteresis, RPMh consumer aggregation, USB data-role gating, dynamic DDR/LLCC bandwidth profiles, GPU DCVS and CPU idle/EPSS policy.

### Completion criteria {#power-completion}

- Wall chargers \(5V/2A+ DCP / USB-PD\) achieve sustained net-positive charging in iOS 27.2.1, PC USB drain is minimized, and battery percentage/charging UI updates accurately.

### Current limits {#power-limits}

- Battery telemetry is verified on device, while the new charging/power governance stack \(PMIC GLINK mux, UCSI, whitelisted Battmgr writes, USB role gating, RPMh/DDR/GPU/CPU scaling\) is host-verified and pending full wall-charger and USB-PD device qualification.
- Full system suspend/resume and clean low-battery shutdown are not yet qualified.

### Next action {#power-next_action}

- Measure net battery current on device 1d4eb066 across PC SDP, 5V/2A DCP wall charger and USB-PD adapters using the battery diagnostic snapshot and ramoops logs.

### Evidence {#power-evidence}

- `host`: [Battery protocol, safe whitelisted Battmgr writes, thermal hysteresis and RPMh consumer max-aggregation/rollback host tests PASS.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/tests/test_diting_battery.py)
  Command: <code>python3 -m unittest tests/test_diting_battery.py tests/test_diting_rpmh_aggregator.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.
- `source`: [Documents measured charging baseline, PM8350B/SMB1394/UCSI hardware topology and phased power governance implementation.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/diting-charging-plan.md)

## crypto {#crypto}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#crypto-inputs}

- 24B156 com.apple.iokit.IOCryptoAcceleratorFamily ABI \(configs/software-aes-24B156.json\).

### Configuration {#crypto-configuration}

- board.toml \[kernel.prelink\] roots include com.apple.iokit.IOCryptoAcceleratorFamily.
- DitingSoftwareAes27.cpp and NativeAES27.cpp are compiled into libDitingUfs27.a and register IOAESAccelerator on boot.

### Procedure {#crypto-procedure}

- Prelink com.apple.iokit.IOCryptoAcceleratorFamily in strict mode \(0 unresolved, 0 stubbed\) and verify IOAESAccelerator registration and KAT pass on device.

### Development findings {#crypto-findings}

- Adding software IOAESAccelerator resolved IOKit matching stalls waiting for a crypto accelerator on iOS 27.2.1.
- On device 1d4eb066 \(wifi27-5\), DitingSoftwareAES registers at \~12.9 s with WIFI\_AES state=1 kat=1 reg=1 done=3 and WIFI\_IOKIT busy=0 leaves=none.

### Completion criteria {#crypto-completion}

- IOAESAccelerator passes self-test \(KAT\), registers cleanly under 24B156 IOCryptoAcceleratorFamily, and leaves IOKit matching quiescent \(busy=0\).

### Current limits {#crypto-limits}

- Software AES implementation only; Qualcomm hardware crypto engine \(ICE/CE\) acceleration is not implemented.

### Next action {#crypto-next_action}

- Keep IOCryptoAcceleratorFamily in strict prelink roots and retain KAT verification in bring-up diagnostics.

### Evidence {#crypto-evidence}

- `device`: [Device 1d4eb066 \(wifi27-5\) verified DitingSoftwareAES registration \(\~12.9 s\), WIFI\_AES state=1 kat=1 reg=1 done=3, and WIFI\_IOKIT busy=0 leaves=none.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/%E4%BA%A4%E6%8E%A5-2026-11-24-ios27-24B156-WiFi%E8%AF%8A%E6%96%AD%E4%B8%8E%E8%87%AA%E5%8A%A8%E6%B5%8B%E8%AF%95%E8%BF%9B%E5%BA%A6.md)
  Command: <code>python3 scripts/test-diting-ios27-wifi.py</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

## usb {#usb}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#usb-inputs}

- SM8475 Synopsys DWC3 controller \(0x0a600000\), eUSB2 PHY \(0x088e3000\), QUP5 I2C NXP eUSB2 repeater \(0x4f\) and PM8350c GPIO7.
- USB device-mode CDC console identity 05ac:1881 and bMaxPower = 500 mA.

### Configuration {#usb-configuration}

- board.toml \[payload\] kernel\_args sets diting\_usb=1; optional diting\_usb\_force=1 overrides ADSP data-role gating for bring-up.
- DitingUsbDevice.h sets GCTL.DSBLCLKGTNG, clears USB2/USB3 SUSPHY/ENBLSLPM and switches QSCRATCH+0x08 to PIPE\_UTMI\_CLK\_SEL \| PIPE3\_PHYSTATUS\_SW before DWC3\_DCTL\_CSFTRST.

### Procedure {#usb-procedure}

- Run USB protocol/DMA retirement unit tests with python3 -m unittest tests/test\_diting\_usb.py -v.
- Cold-boot device 1d4eb066 connected to a host PC, verify 05ac:1881 enumeration, run scripts/diting-usb-libusb.py commands and verify clean return to fastboot.

### Development findings {#usb-findings}

- Cold-boot DWC3\_DCTL\_CSFTRST timeouts were caused by QSCRATCH remaining out of UTMI-as-PIPE mode with PHY SUSPHY/ENBLSLPM set; forcing QGEN 0x4 -&gt; 0xd before soft reset fixed pure cold-boot USB enumeration \(10-19 s after power-on\).
- Commit 44d25d4 updated bMaxPower from 100 mA to 500 mA, gated DWC3 RUN\_STOP on SDP/CDP data-host detection \(preventing wall-charger BC1.2/PD interference\), and added hot-replug recovery.
- scripts/diting-usb-libusb.py fastboot cleanly syncs filesystems and reboots device 1d4eb066 into fastboot in \~23-24 s.

### Completion criteria {#usb-completion}

- Cold-boot USB console enumerates reliably as 05ac:1881, supports live commands and fastboot recovery, and does not interfere with wall-charger protocol detection.

### Current limits {#usb-limits}

- USB hot-replug recovery and DCP/PD wall-charger non-interference gating from commit 44d25d4 still need repeated hardware confirmation.
- Native Apple usbmuxd / lockdownd / Finder pairing is not yet ported to iOS 27.2.1.

### Next action {#usb-next_action}

- Verify hot-replug and wall-charger role gating on device 1d4eb066.

### Evidence {#usb-evidence}

- `host`: [5/5 USB protocol, DMA retirement and overflow-bounds host tests PASS.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/tests/test_diting_usb.py)
  Command: <code>python3 -m unittest tests/test_diting_usb.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.
- `device`: [Device 1d4eb066 enumerated 05ac:1881 in 10-19 s across consecutive pure cold boots from boot\_b and returned cleanly to fastboot in 23-24 s.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/README.zh.md)
  Command: <code>python3 scripts/diting-usb-libusb.py fastboot</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

## Image assembly {#packaging}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- Pinned UniXNU 519d80242a5028ee123447b01bc3b809baed565f with patches/tooling/\*.patch for Linux arm64e cross-compilation and RELEASE-LTO linking.
- Patched LLVM compiler \(patches/toolchain/clang-ptrauth-auth-null.patch\) and LTO-capable cctools kernel linker \(patches/toolchain/ld64-null-weak-auth-pointer.patch\).
- Decompressed 24B156 kernelcache.release.v54 \(78,512,128 bytes, 301 fileset entries\), merged 24B156 Static+System+GPU TrustCache bundle, and XnuPrelink \(440589b0c31625f17edf363e24b3c82c51c70bb9 + xnuprelink-conservative-reference.patch\).

### Configuration {#packaging-configuration}

- board.toml \[kernel.prelink\] enforces strict fileset prelinking \(--fileset-reference, --fileset-no-reference-order, no --allow-missing\) with early\_security\_init = "com.apple.driver.AppleMobileFileIntegrity=0xfffffe000927b430" and 15 prelink roots.
- board.toml \[package.defconfig\] maps ios-27.2.1-24B156 -&gt; diting\_ios27\_defconfig and ipados-18.7.10-22H374 -&gt; diting\_ipados18\_defconfig.

### Procedure {#packaging-procedure}

- Build the Linux arm64e toolchain and LTO linker with scripts/build-diting-ios27-toolchain.py and scripts/build-diting-ios27-linker.py.
- Run scripts/build-diting-ios27.py --unixnu &lt;UniXNU&gt; --out &lt;build-dir&gt; --stage prelink --kernelcache &lt;24B156-kc&gt; --jobs 8 with UNIXNU\_TOOLCHAIN and UNIXNU\_KERNEL\_LD set.
- Pack the 112 MiB PONGFAT1 Android boot v4 image with scripts/build-diting-ios27-bootimg.py --fat-mib 112 --skip-image-verification.

### Development findings {#packaging-findings}

- Strict 24B156 MH\_FILESET prelinking \(MATCHER\_VERSION=14, 420 audited function anchors and 18 data anchors\) produces \~94 MB kernel.macho with 0 unresolved references, 0 stubbed functions and allow\_missing=false.
- Binding AMFI GOT slot 0xfffffe0008143ee0 to \_unixnu\_kernel\_stack\_shift eliminated the OSEntitlements.cpp:863 panic.
- Legacy GitHub Actions workflows \(.github/workflows/package.yml, diting-userdata.yml, runtime-helper.yml\) remain retained for the ipados-18.7.10-22H374 override while iOS 27.2.1 builds run on the Linux cross-toolchain.

### Completion criteria {#packaging-completion}

- End-to-end Linux build compiles arm64e XNU, board drivers, RELEASE-LTO reference, strict 0-stub 24B156 kernel.macho and a bootable 112 MiB Android boot v4 image.

### Current limits {#packaging-limits}

- Hosted GitHub Actions workflow for the new iOS 27.2.1 Linux build pipeline has not yet been added; builds are currently executed locally.

### Next action {#packaging-next_action}

- Maintain zero-stub strict prelink invariants across kernel/driver updates and consider adding a Linux CI build workflow for ios-27.2.1-24B156.

### Evidence {#packaging-evidence}

- `host`: [12/12 iOS 27 build/prelink gate tests PASS; strict prelink produces \~94 MB 24B156 kernel.macho with 0 unresolved references, 0 stubbed functions and 91/91 XnuPrelink unit tests PASS.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/README.zh.md)
  Command: <code>python3 -m unittest discover -s tests -p test_diting_ios27.py -v</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

## Diagnostics {#diagnostics}

`device-verified`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#diagnostics-inputs}

- Measured Diting ramoops reservation at 0xa7000000 \(4 MiB total: 2 MiB console + 2 MiB pmsg, ECC=0\).
- PMK8350 SID0 SDAM7100 reset capture and USB 05ac:1881 live diagnostic console.

### Configuration {#diagnostics-configuration}

- board.toml \[payload\] kernel\_args sets -v, keepsyms=1, debug=0x14e, serial=0, diting\_usb=1, diting\_panic\_fastboot=1, -no\_slto\_panic.
- configs/diting\_ios27\_defconfig enables CONFIG\_XNU\_DT\_PANIC\_REGION=y.

### Procedure {#diagnostics-procedure}

- Use scripts/diting-usb-libusb.py for live status, battery, display, buttons, wifi, hid and fastboot commands over 05ac:1881.
- Capture live 305x678 PNG screenshots in \~2 s with scripts/diting-screen-capture.py.
- Collect early boot logs from the 12-phase D27L ramoops buffer or automatic panic-to-fastboot capture.

### Development findings {#diagnostics-findings}

- diting-ramoops-console.patch records 12 phase-indexed D27L early-boot logs without depending on USB enumeration.
- diting\_panic\_fastboot=1 returns the device directly to fastboot after a kernel panic for unattended iteration.
- scripts/diting-screen-capture.py and USB hid tap / hid swipe allow automated UI inspection and Wi-Fi testing without manual screen interaction.

### Completion criteria {#diagnostics-completion}

- Early boot, runtime subsystem state, framebuffer screenshots and panic recovery are observable over ramoops and 05ac:1881 USB console.

### Current limits {#diagnostics-limits}

- Full host-side kernel symbolication still relies on the local unstripped mach.development.bcm2837.unstripped.noctf artifact.

### Next action {#diagnostics-next_action}

- Use USB console stack dumping and ramoops logs to isolate the remaining wifid VNOP\_WRITE and libsystem\_trace stalls.

### Evidence {#diagnostics-evidence}

- `device`: [Device 1d4eb066 verified 05ac:1881 live console status/wifi/display/battery commands, \~2 s PNG screen capture and automatic panic-to-fastboot recovery.](https://github.com/dddqmmx/UniXNU-diting/blob/54b7cd546edd1124323e92cfff363812d05beaa9/migration/ios27/%E4%BA%A4%E6%8E%A5-2026-11-24-ios27-24B156-WiFi%E8%AF%8A%E6%96%AD%E4%B8%8E%E8%87%AA%E5%8A%A8%E6%B5%8B%E8%AF%95%E8%BF%9B%E5%BA%A6.md)
  Command: <code>python3 scripts/diting-screen-capture.py --out /tmp/screen.png &amp;&amp; python3 scripts/diting-usb-libusb.py cmd status</code>. Revision: `44d25d4cbb2bafd093f2a71eb9d1d05f8c40bd65`.

</div>
