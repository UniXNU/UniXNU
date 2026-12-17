# Xiaomi Mi 10T / Mi 10T Pro / Redmi K30S Ultra \(apollo\), SM8250

[Pistachio-Project/UniXNU-apollo](https://github.com/Pistachio-Project/UniXNU-apollo)

<div v-pre>

Migrated from HakiOS, where iOS 16.5 reaches the home screen with touch, GPU, audio, Wi-Fi and battery. Format 2 configuration and hardware description in place; no UniXNU build and no UniXNU device boot yet.

Source record: [porting.toml](https://github.com/Pistachio-Project/UniXNU-apollo/blob/a7efc0c292d341772ee8d30072ce11b3fe2dafb4/porting.toml), `a7efc0c292d341772ee8d30072ce11b3fe2dafb4`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `planned` |
| [Firmware and boot](#firmware) | `implemented` |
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

Components: `ArmDTPlatform`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- Pistachio-Project/UniXNU-sm8250-common at 90fa1fd; xnu-8796.121.2 \(c54f35c\); the iOS 16.5 20F66 iPhone10,3 IPSW.

### Configuration {#configuration-configuration}

- board.toml selects SoC sm8250, OS profile ios-16.5-20F66 \(os-profiles/, linked by scripts/install-os-profile.sh\) and apollo\_defconfig.

### Procedure {#configuration-procedure}

- scripts/install-os-profile.sh; then from UniXNU: ./unixnu defconfig apollo\_defconfig -D ../UniXNU-apollo; ./unixnu fetch; ./unixnu status --json.

### Development findings {#configuration-findings}

- UniXNU reads OS profiles only from its own profiles/os/, so the iOS 16.5 profile is linked in until it is contributed upstream.
- The OS cryptex hash 2279bf44... was measured on the HakiOS image and matches UniXNU-nio's published pin for the same IPSW.
- The OS profile now carries its own 51-patch kernel series for xnu-8796, so board.toml no longer selects the xnu-10063 ARM64 series.
- unixnu fetch resolves every source and unixnu status resolves without local overrides \(unixnu.lock committed 2026-11-12\).
- board.toml \[payload.adt\] chip\_id is the Qualcomm SoC ID, 0x164 \(356\) as /sys/devices/soc0/soc\_id reports on the phone; the ADT generator requires it.
- TOML keys with a dot \(kern.maxvnodes\) must be quoted in the profile's \[adt\] tables, or they become nested tables and the ADT generator fails.
- The root image \(64354ba3...\) matches its pin too; its APFS volume UUID is 97A3EB1A-5218-4936-BC85-9574EC2C8CC9. Both images are seeded in UniXNU's out/ipsw/20F66 cache.

### Completion criteria {#configuration-completion}

- defconfig, fetch and status resolve; status shows arm64, sm8250, ios-16.5-20F66 and device profiles in order with the intended patch order.

### Current limits {#configuration-limits}

- The firmware and boot image values have not been through unixnu firmware/bootimg yet.

### Next action {#configuration-next_action}

- Rebase the arch series onto xnu-8796 so ./unixnu kernel can run \(area packaging\).

### Evidence {#configuration-evidence}

Collect evidence using the next action.

## Firmware and boot {#firmware}

`implemented`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Pistachio-Project/uefi-apollo: Mu-Silicium apolloPkg from HakiOS \(KonaPkg, XBL BOOT.XF.3.2-00304-SM8250-2 drivers\).
- The phone's firmware, pulled by scripts/pull-firmware.sh into .cache/firmware \(42 files in proprietary-files.txt\).

### Configuration {#firmware-configuration}

- \[firmware\] config apollo, apollo.dsc, FD at 0x9FC00000 size 0x300000.

### Procedure {#firmware-procedure}

- scripts/pull-firmware.sh with the phone in LineageOS, rooted adb; ./unixnu firmware -D ../UniXNU-apollo --uefi ../uefi-apollo.

### Development findings {#firmware-findings}

- On the phone \(2026-11-12, fastboot boot from RAM\): the RELEASE firmware reaches the UniXNU menu. Bisected on hardware: with the MdeModulePkg DiskIoDxe/PartitionDxe the firmware hangs on a blank screen, with the phone's prebuilt pair it reaches the menu \(uefi-apollo ab70992\).
- UniXNU's default boot image header \(base 0, 4096-byte pages, tags at 0x1e00000\) makes apollo's ABL boot Android instead; Mu-Silicium's mkbootimg values in \[bootimg.image\] work. A firmware-only image also needs a non-empty ramdisk \(uefi-apollo Resources/ramdisk\).
- A DEBUG build stops on ASSERT\_EFI\_ERROR \(Out of Resources\) in a prebuilt Qualcomm driver's uncached allocation; seen with the MdeModulePkg disk drivers, not retested with the prebuilt pair.
- Under HakiOS the same apolloPkg boots via fastboot boot and hands off to HakiOS's own XNU loader; UniXNU replaces that loader with UniXNU.efi and DarwinBoot.
- uefi-apollo needed sheng's SEC device-tree handoff \(entry-argument HOB\) and BootShim for UniXNURamDiskDxe and bootimg.py; DiskIo/Partition now come from MdeModulePkg instead of the XBL binaries.

### Completion criteria {#firmware-completion}

- Firmware image builds, enters the UniXNU menu, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- Only the firmware is verified: no payload, DarwinBoot handoff or XNU yet.
- uefi-apollo bc8f586 builds \(RELEASE and DEBUG, 0x300000-byte FD\) but has not been booted. The payload must stay inside ABL's reserved Kernel window at 0xA0000000 \(256 MiB\); check the UNIXNURAMDISK initrd address on first boot.

### Next action {#firmware-next_action}

- Retest the DEBUG build with the prebuilt disk drivers, then boot a payload through DarwinBoot once the kernel builds.

### Evidence {#firmware-evidence}

- `device`: [Xiaomi Mi 10T M2007J3SY, LineageOS ABL: the UniXNU menu appears \(no boot entries, no payload\).](https://github.com/Pistachio-Project/uefi-apollo/commit/ab70992cdf353d7531df77649740bcce405365f4)
  Command: <code>./unixnu firmware --target RELEASE; ./unixnu bootimg --ramdisk ../uefi-apollo/Resources/ramdisk; fastboot boot</code>. Revision: `ab70992cdf353d7531df77649740bcce405365f4`.

## CPU and interrupts {#cpu}

`planned`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- GICv3 at 0x17a00000 / 0x17a60000; eight cores, Affinity1 ids 0x0-0x700; 4 Cortex-A55 + 4 Cortex-A77; EPSS cpufreq domains.

### Configuration {#cpu-configuration}

- All eight cpu nodes enabled; E/P cluster types from the SoC DTSI.

### Procedure {#cpu-procedure}

- Follow https://unixnu.com/porting/bring-up for CPU entry checkpoints.

### Development findings {#cpu-findings}

- HakiOS runs all eight cores and the big cores at full speed \(apollo\_cpufreq=1\) on xnu-8796 with its own SMP patch.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- The SMP numbering and cluster patches for xnu-8796 are not in the SoC series yet.

### Next action {#cpu-next_action}

- Split HakiOS's SMP changes into UniXNU-sm8250-common/patches/xnu.

### Evidence {#cpu-evidence}

Collect evidence using the next action.

## Memory and DMA {#memory}

`planned`

### Hardware and dependencies {#memory-inputs}

- XBL memory map from uefi-apollo MemoryMapLib.c: HYP, AOP CMD DB, SMEM, TZApps, PIL, display regions.

### Configuration {#memory-configuration}

- dts/apollo.dts: DRAM 0x80000000 + 6 GiB, reserved-memory nodes for each firmware region.

### Procedure {#memory-procedure}

- Compile with dtc -i ../UniXNU-sm8250-common/dts and inspect the generated ADT.

### Development findings {#memory-findings}

- dtc compiles dts/apollo.dts with the SoC DTSI without warnings; scripts/make-adt.py produces a 14 KiB ADT with dram-base 0x80000000, dram-size 0x200000000, cpu0-3 E and cpu4-7 P, iPhone10,3 identity, sRGB, chip-id 0x164, and only intc under arm-io \(2026-11-12\).
- Measured on an 8 GiB M2007J3SY: the bootloader reports three DRAM banks with a 69 MiB hole at 0xbbb00000-0xc0000000; the DTS describes 8 GiB from 0x80000000 and reserves the hole.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- 6 GiB units need their own memory node. Reserved regions reach XNU through the firmware memory map, not the ADT; not checked on hardware.

### Next action {#memory-next_action}

- On the first DarwinBoot handoff, compare the memory map XNU reports with the reserved-memory nodes.

### Evidence {#memory-evidence}

Collect evidence using the next action.

## Storage and root {#storage}

`planned`

Components: `RamBlock`.

### Hardware and dependencies {#storage-inputs}

- UFS on SM8250 at 0x1d84000; HakiOS's Darwin partition carved from userdata \(entry 34 of LUN 0\).

### Configuration {#storage-configuration}

- RamBlock root for bring-up, as HakiOS runs from RAM; \[userdata\] points at the darwin partition, LBAs 25691904-30935034 \(4096-byte\).

### Procedure {#storage-procedure}

- Follow https://unixnu.com/porting/dual-system-partition with scripts/gpt-carve-darwin.py.

### Development findings {#storage-findings}

- HakiOS keeps the system in RAM for a session; persistent /private/var is still in progress on apollo.

### Completion criteria {#storage-completion}

- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- No UFS driver for SM8250 in the catalog; ShengUfs is SM8550-only.

### Next action {#storage-next_action}

- Check unixnu userdata against the darwin partition, then the UFS path.

### Evidence {#storage-evidence}

Collect evidence using the next action.

## Display {#display}

`planned`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Video-mode DSC panel mdss\_dsi\_j3s\_37\_02\_0a\_dsc\_video, 1080x2400 at 0x9c000000, DPU INTF\_1 at 0xae6b800, PM8150L WLED backlight.

### Configuration {#display-configuration}

- GopFramebuffer on the firmware's framebuffer; board ADT artwork-display-gamut sRGB, oled-display 0.

### Procedure {#display-procedure}

- Boot to the UniXNU menu, then XNU; check the framebuffer geometry and colors.

### Development findings {#display-findings}

- Under HakiOS, iOS draws black with the iPhone's P3 gamut on this sRGB panel; sRGB fixes it.
- HakiOS drives the refresh rate \(60-144 Hz\) and WLED brightness from patches/xnu/0001.

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Backlight and refresh control are in the unapplied HakiOS patches.

### Next action {#display-next_action}

- Verify the GOP framebuffer path, then move the WLED driver to a board service.

### Evidence {#display-evidence}

Collect evidence using the next action.

## Input {#input}

`planned`

### Hardware and dependencies {#input-inputs}

- Novatek NT36675 \(j3s\) on QUPv3 SE4 SPI; PM8150 power-on block and GPIO6 for the keys.

### Configuration {#input-configuration}

- Touch firmware from .cache/firmware/touch \(proprietary-files.txt\).

### Procedure {#input-procedure}

- Apply patches/xnu/0001-0002 once their base is available; boot with apollo\_touch=1 apollo\_buttons=1.

### Development findings {#input-findings}

- HakiOS has working multitouch and power/volume keys on apollo through /dev/hakios-touch.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- ShengNovatekTouch targets NT36532 over a different transport; the HakiOS driver is not a catalog component.

### Next action {#input-next_action}

- Port hakios.apollo\_touch.c onto QcomGeniSpi and an IOHIDDevice source.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Adreno 650 with GMU at 0x3d6a000; a650\_gmu.bin, a650\_sqe.fw, a650\_zap.\* from .cache/firmware/gpu.

### Configuration {#gpu-configuration}

- No catalog component; HakiOS's A650 driver is in patches/xnu/0001 \(apollo\_adreno, ApolloGPU\).

### Procedure {#gpu-procedure}

- Boot with apollo\_gpu=21 apollo\_gpu\_use=1 once the driver patches apply.

### Development findings {#gpu-findings}

- HakiOS renders the iOS UI on the A650 through Mesa freedreno \(OpenGL ES\); Metal is not available.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Adreno740 and AdrenoMetal are A740/SM8550-only.

### Next action {#gpu-next_action}

- Move the A650 driver into an Adreno650 component.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- QCA6390 on PCIe0; amss.bin \(WLAN.HST.1.0.1.r1-01134\), m3.bin, bd\_j3s.elf, regdb.bin, board-2.bin.
- QCA6390 Bluetooth on QUPv3 SE6 UART \(0x998000, GPIO 16-19\), BT\_EN GPIO 21, SW\_CTRL GPIO 124, rails shared with Wi-Fi; htbtfw20.tlv and htnv20.bin from the bluetooth partition.

### Configuration {#network-configuration}

- Linux ath11k built by scripts/mk-ath11k.sh over HakiOS's lx layer with package/ath11k-lx.

### Procedure {#network-procedure}

- git clone -b apollo https://github.com/enesuzun2002/hakios-apollo \(archived\); HAKIOS=&lt;that clone&gt; scripts/mk-ath11k.sh; boot with apollo\_wifi=5 wifi\_station=1.

### Development findings {#network-findings}

- HakiOS lists and joins Wi-Fi networks from Settings on apollo.
- The HakiOS checkout was removed from the porting host; mk-ath11k.sh now takes a clone of the archived hakios-apollo.
- aTechGeekDev/ios-apollo \(MIT\) runs Bluetooth on apollo under iOS 16.7.16: on/off, scan, pairing kept across reboots, A2DP, HFP and AVRCP. Kernel: xnu 0136/0137/0141-0143/0145 \(UART at 921600, HCI H4 endpoint, answers to bluetoothd's Broadcom vendor commands and 0x204a to keep legacy LE\). Userland: libsweet-bt replaces BlueTool and sets bluetoothd's H4 transport.
- UniXNU's QcaBluetooth does the same btqca bring-up over GENI UART but is verified only on WCN7850 with iPadOS 27's bluetoothd.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Ath12kWifi does not cover the QCA6390; the build still needs a HakiOS checkout for its shared lx layer.

### Next action {#network-next_action}

- Make an Ath11kWifi component from the lx layer and package/ath11k-lx.
- Bluetooth: extend QcaBluetooth to the QCA6390 with the apollo inputs above, and carry the iOS 16 bluetoothd shims from ios-apollo as a board service \(firmware hashes recorded 2026-11-12\).

### Evidence {#network-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- ADSP firmware \(adsp.mdt/.bNN\), two CS35L41 B2 on QUPv3 SE3, the WCD938x/bolero microphones, Tutu ACDB calibration.

### Configuration {#audio-configuration}

- Firmware from .cache/firmware/audio; mic topology generated by scripts/acdb-mic.py.

### Procedure {#audio-procedure}

- Boot with apollo\_audio=5 apollo\_mic=4 once the driver patches apply.

### Development findings {#audio-findings}

- HakiOS plays through the speakers and records from both microphones \(Voice Memos\).

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- Cirrus speaker-protection firmware does not run; HakiOS limits levels in software \(apollo\_guard\).

### Next action {#audio-next_action}

- Split the ADSP/APR transport into the SoC repository and the codec/amplifier setup into board services.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

### Hardware and dependencies {#power-inputs}

- PM8150B fuel gauge \(fg-gen4\) through the SPMI observer; AW8697 haptics on QUPv3 SE11; EPSS cpufreq.

### Configuration {#power-configuration}

- Haptics waveforms from .cache/firmware/haptic.

### Procedure {#power-procedure}

- Boot with apollo\_battery=1 apollo\_charger=3 apollo\_haptic=5 apollo\_cpufreq=1 once the driver patches apply.

### Development findings {#power-findings}

- HakiOS shows battery level and charging, and vibrates through the AW8697, on apollo.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- No sleep/resume under HakiOS.

### Next action {#power-next_action}

- Move the SPMI fuel-gauge reader to a board service.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`planned`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#packaging-inputs}

- patches/xnu/0001-0002 from HakiOS \(against xnu-8796.121.2 plus HakiOS's core patch\); UniXNU's arch series \(written for xnu-10063\).

### Configuration {#packaging-configuration}

- board.toml selects soc, os and device series; the OS series os-profiles/ios-16.5-20F66/patches/xnu/series replaces arch:patches/xnu/series. Device patch series lists the HakiOS patches commented out.

### Procedure {#packaging-procedure}

- scripts/package.sh --check --os ios-16.5-20F66, then scripts/package.sh --os ios-16.5-20F66 --uefi ../uefi-apollo.

### Development findings {#packaging-findings}

- UniXNU's 56 ARM64 patches against xnu-8796.121.2 \(2026-11-12\): 44 apply unchanged and are referenced from UniXNU \(arch:\); 5 are ported in os-profiles/ios-16.5-20F66/patches/xnu-8796 \(apple-only-cpu-tunables, external-archive-dependencies, native-aes-personality, source-machine-layer, zzx-pmap-sync-64bit-pa\); 3 do not apply to xnu-8796 \(pgz-aligned-validation, public-entitlements-header, published-freezer-condition\); 4 iPadOS 17 owner/addon/cryptex patches are left out. Both XnuPrelink patches apply unchanged. The resolved 51-patch order applies cleanly to a fresh xnu-8796.121.2 tree.
- zzx-pmap-sync-64bit-pa matters on apollo: 4 GiB of DRAM lies above 4 GiB.
- With UniXNU's Linux toolchain \(2026-11-12\) xnu-8796.121.2 compiles and links \(mach.development.bcm2837\) after seven more OS-profile patches: clang-drop-auto-var-init-acknowledgement and clang-uio-stackbuf \(current clang\), iorpc-kernel-content \(the toolchain's iig emits xnu-10063 DriverKit glue\), kalloc-pointee-type \(os\_get\_pointee\_type backport for C++ void pointers\), arm64-kpc-from-xnu-10063 \(the 8796 source release omits osfmk/arm64/kpc.c; non-Apple stubs\), compile-records \(clang -MJ, which the archive builders read\) and pthread-jit-entitled-callback \(UniXNU's libpthread 519.120.4\). ArmDTPlatform, ArmCpu, SoftwareAES, RamBlock, AppleKeyStoreState, corecrypto and libpthread then build against xnu-8796.
- Prelink stops on the iOS 16.5 kernelcache \(sha256 e6fa7559...\): emit\_prelink finds external PC-relative encodings in inline data. With its existing catalogue applied \(SHA-256 K, Adler-32 vectors and the Libm pools all match iOS 16.5 too\), only 8 words remain, all in com.apple.kec.Libm \_\_TEXT\_EXEC \(va 0xfffffff005b8d000\): 0x11cc, 0x11dc, 0x11ec, 0x11fc and 0x1490, 0x14a0, 0x14d4, 0x14ec. They lie in one block of double-precision constants that starts after the RET at 0x1050 and is read through ADR \(targets 0x1068, 0x107c, 0x1088, 0x109c, 0x10c4, 0x14cc\). Libm has no symbols, LC\_FUNCTION\_STARTS or ADRP data references, and no BL target delimits the block end yet.
- The Libm block ends at 0x1520 \(2026-11-13\): 0x1054-0x1520, 1228 bytes, after the RET at 0x1050 and before the next function's stp x29, x30, \[sp, \#-0x10\]\!; 0x151c is zero padding. Libm reads it only through ADR and LDR \(literal\) from 0xc90-0x1024, and no direct branch lands in it \(the boundary rule of UniXNU's scripts/audit-target-libm-inline-data.py\). It is the iOS 16.5 counterpart of the iPadOS pool at 0xf60-0x1440. package/prelink/emit\_prelink\_ios16\_5.py adds it \(prefix 0000807f0000004100008040db0f493f, sha256 73df5b75...c385f\) to emit\_prelink.MATH\_LITERAL\_POOLS, and the OS profile's \[kernel.prelink\] tool points to it. Prelink then emits kernel.macho \(55599104 bytes, sha256 545a58d6...3ee3\): 235530 PC-relative encodings preserved, executable bytes unchanged, runtime\_qualified and loadable false.
- UniXNU build caching: patches that change exported headers do not reach .cache/fakeroot until its .xnu-&lt;version&gt;-headers stamp and the startup.o.json record are removed.
- The HakiOS apollo drivers depend on HakiOS's shared core patch \(input, QMI, lx, audio plug-in layers\), which is not in this repository.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- kernel.macho is an experimental prelink candidate: emit\_prelink does not qualify register dataflow or runtime behaviour. The block belongs to the iOS 16.5 kernelcache, not to apollo, and should move into UniXNU's catalogue. Payload and boot image not built yet. Nothing has run on hardware.

### Next action {#packaging-next_action}

- Build the payload and boot image \(./unixnu payload, ./unixnu bootimg with the uefi-apollo firmware\) and boot it through DarwinBoot on the phone; offer the iOS 16.5 Libm pool to UniXNU's kits/XnuPrelink.

### Evidence {#packaging-evidence}

- `host`: [CachyOS, /opt/unixnu-linux toolchain, kernelcache e6fa7559...: xnu-8796.121.2 builds and prelink emits kernel.macho sha256 545a58d6c39379daa36c4e4d66f4c2274c8a33bb4845ef09f4c6fc162c853ee3 with the Libm block catalogued \(UniXNU-apollo commit carrying package/prelink\).](https://github.com/UniXNU/UniXNU/commit/7d85ede80092050f4d87f72ac7229bb605ce07fb)
  Command: <code>./unixnu prelink -D ../UniXNU-apollo</code>. Revision: `7d85ede80092050f4d87f72ac7229bb605ce07fb`.

## Diagnostics {#diagnostics}

`planned`

### Hardware and dependencies {#diagnostics-inputs}

- HakiOS's driver traces \(frame pacing, hitch tracer\) and the firmware log exporter.

### Configuration {#diagnostics-configuration}

- apollo\_frames=1 apollo\_hitch=1 in the HakiOS patches.

### Procedure {#diagnostics-procedure}

- Follow https://unixnu.com/porting/log-capture.

### Development findings {#diagnostics-findings}

- HakiOS traced animation hitches of 65-235 ms to frames arriving late from CoreAnimation, not to the display or GPU path.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- No UniXNU log capture yet.

### Next action {#diagnostics-next_action}

- Enable the firmware log exporter in uefi-apollo and capture the first boot.

### Evidence {#diagnostics-evidence}

Collect evidence using the next action.

</div>
