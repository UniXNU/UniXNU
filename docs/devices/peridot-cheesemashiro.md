# Xiaomi Poco F6 / Redmi Turbo 3 \(CheeseMashiro\)

[CheeseMashiro/UniXNU-peridot](https://github.com/CheeseMashiro/UniXNU-peridot)

<div v-pre>

Unified Xiaomi Poco F6 / Redmi Turbo 3 \(peridot, SM8635\) UniXNU repository supporting iOS 27.0.1 \(24A446\) V57AP native 16 KiB mainline plus D17AP 16 KiB and 4 KiB legacy targets.

Source record: [porting.toml](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/porting.toml), `472c3b2654f66b0a37a407b04f23e97c1077f61e`.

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
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `device-verified` |
| [cellular](#cellular) | `host-verified` |
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

### Hardware and dependencies {#configuration-inputs}

- Schema v2 board.toml with default os\_profile = ios-27.0.1-24A446-v57ap and \[arch\].page\_size = 16384.
- SoC feed UniXNU-sm8550-common pinned in feeds.toml and external Apple OSS references.
- Three target defconfigs on a single main branch: V57AP 16 KiB, D17AP 16 KiB, and D17AP 4 KiB.

### Configuration {#configuration-configuration}

- board.toml sets \[package\].unixnu = '.' and \[package\].boot\_partition\_bytes = 100663296 \(96 MiB\).
- board.toml \[payload\].kernel\_args stays within 904/1000 bytes with peridot-island-top=0, peridot-corner-r=0, sheng-vsync=120, peridot-panel-hz=120, peridot-audio=1, and peridot-bt-hal=0.
- CONFIG\_XNU\_ARM64\_16K\_PAGES and CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE are declared explicitly in each target defconfig.

### Procedure {#configuration-procedure}

- Copy local.toml.example to gitignored local.toml and set local Mu-Silicium and IPSW paths.
- Run python3 -B scripts/pre-push-check.py to validate TOML profiles, defconfigs, patch series, DTS, hygiene, and porting.toml.
- Select targets via scripts/package.sh --os &lt;profile&gt; --page-size &lt;16k\|4k&gt; --dry-run.

### Development findings {#configuration-findings}

- ios-27.0.1-24A446 uses configs/ipados.config while ios-27.0.1-24A446-v57ap uses configs/ios.config with differing CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE settings; removing os:configs/ipados.config from shared config\_fragments and declaring flags per defconfig avoids cross-profile conflicts.
- scripts/unixnu/config.py honors UNIXNU\_DEFCONFIG so scripts/package.sh can cleanly select peridot\_d17ap\_4k\_defconfig under ios-27.0.1-24A446.

### Completion criteria {#configuration-completion}

- All TOML manifests, both OS profiles, and all three target defconfigs parse cleanly under pre-push-check.py.
- Zero proprietary binaries, build\_f\*.py scripts, or .f\*bak files exist in git history.

### Current limits {#configuration-limits}

- External Apple IPSW and Qualcomm firmware inputs remain out-of-tree and are listed in proprietary-files.txt.
- Full end-to-end release packaging requires a local Mu-Silicium checkout and decrypted IPSW images.

### Next action {#configuration-next_action}

- Keep board.toml, configs/\*, and profiles/os/\* synchronized as Phase 3B-3D fixes land.

### Evidence {#configuration-evidence}

- `host`: [board.toml \(904/1000 B, 14 text\_fixups\), 2 OS profiles, 3 defconfigs, and hygiene passed.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>python3 -B scripts/pre-push-check.py</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- External Project-Silicium/Mu-Silicium checkout \(30cadfb\) for SM8635 peridot UEFI firmware.
- DarwinBootPkg payload loader aligned to 16 KiB boundaries with BLOCK\_SIZE = SIZE\_32MB.

### Configuration {#firmware-configuration}

- boot\_a/boot\_b hardware partition limit is 96.00 MiB \(100663296 bytes\); &gt;96 MiB bring-up images are restricted to fastboot boot.
- bootimg.image uses header\_version=0, pagesize=4096, base=0x80000000, ramdisk\_offset=0x28000000, initrd 0xA8000000-0xAF000000.

### Procedure {#firmware-procedure}

- Build or supply Mu-Silicium UEFI FD and pack FAT payload image containing kernel.macho, ADT, trustcache, VROOT, and GPU addon.
- Boot bring-up images temporarily via fastboot boot after sliding to power off inside iOS.

### Development findings {#firmware-findings}

- Aligning DarwinBoot TreeAddress/RamdiskAddress/RamdiskBytes to SIZE\_16KB and raising BLOCK\_SIZE to SIZE\_32MB supports both native 4 KiB and native 16 KiB kernels cleanly.
- Precompiled UEFI DXE archives \(peridot.tar.gz\) were removed from Git and documented in proprietary-files.txt to keep the repository binary-free.

### Completion criteria {#firmware-completion}

- DarwinBoot loads and hands off the V57AP 16 KiB kernel, ADT, trustcache, VROOT, and NGPU addon into XNU on real hardware.

### Current limits {#firmware-limits}

- Current V57AP bring-up image \(114.25 MiB\) exceeds the 96 MiB boot\_a limit and is temporary fastboot boot only.

### Next action {#firmware-next_action}

- Shrink and validate a &lt;=96 MiB flashable V57AP boot\_a image once Phase 3B-3D hardware checks pass.

### Evidence {#firmware-evidence}

- `device`: [V57AP 16 KiB kernel, ADT, trustcache, VROOT, and NGPU handed off cleanly on peridot hardware.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>fastboot boot f531-16k-v57ap-bringup.img (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Qualcomm SM8635 \(Cliffs\) 8-core ARMv9 CPU topology via ArmDTPlatform and ArmCpu.
- SM8550/SM8635 shared device tree include sm8550.dtsi from UniXNU-sm8550-common.

### Configuration {#cpu-configuration}

- kernel\_args enables sheng-smp=1, armcpu-spi-ipi=1, and armcpu-self-ipi=1.
- patches/xnu/peridot-arm64-16k-pages.patch toggles pexpert/pexpert/arm64/BCM2837.h between 16 KiB \(\_\_ARM\_16K\_PG\_\_=1\) and 4 KiB \(\_\_ARM64\_PMAP\_SUBPAGE\_L1\_\_=1\) via XNU\_ARM64\_16K\_PAGES.

### Procedure {#cpu-procedure}

- Compile dts/peridot.dts with dtc -@ -i &lt;sm8550/dts&gt;.
- Apply arch + soc + os + device XNU patch series on xnu-12377.121.6 \(ac9718fb1af6\).
- Verify all 8 cores and translation granule via PROBE16K-f528 over USB serial.

### Development findings {#cpu-findings}

- 47-bit VA \(T0SZ=17, T1SZ=17\) with \_\_ARM\_16K\_PG\_\_=1 avoids arm64e PAC bit collisions and brings up 8/8 cores natively at 16 KiB.
- Capture 181037-812 observed psciOff=0 with CPU cores remaining at elevated frequencies alongside background daemon crash loops.

### Completion criteria {#cpu-completion}

- All 8 cores online with curTG0=16K curTG1=16K and zero SMP panics.

### Current limits {#cpu-limits}

- Idle PSCI CPU-off \(psciOff=0\) and sustained CPU frequency/temperature tuning remain open for Phase 3C.

### Next action {#cpu-next_action}

- After stopping bluetoothd/widget crash storms in Phase 3C, re-measure idle power and evaluate UniXNU-fuxi fuxi-psci-idle.patch.

### Evidence {#cpu-evidence}

- `device`: [PROBE16K-f528: cores=8/8 curTG0=16K curTG1=16K PASS.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>PROBE16K-f528 USB serial probe (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.
- `host`: [dts/peridot.dts compiled cleanly with UniXNU-sm8550-common sm8550.dtsi.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>dtc -@ -I dts -O dtb dts/peridot.dts</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Memory and DMA {#memory}

`device-verified`

Components: `SoftwareAES`.

### Hardware and dependencies {#memory-inputs}

- V57AP \(24A446\) dyld shared cache requiring an 8 GiB ARM64 shared region window.
- 14 /chosen/text-fixups entries declared in board.toml \[payload\].text\_fixups.

### Configuration {#memory-configuration}

- patches/xnu/peridot-v57ap-shared-region-8g.patch sets SHARED\_REGION\_SIZE\_ARM64 = 0x200000000ULL inside ios-27.0.1-24A446-v57ap only \(D17AP stays 6 GiB\).
- board.toml sets owned\_memory\_size = '0x180000000' and use\_contiguous\_hint=0.

### Procedure {#memory-procedure}

- Apply peridot-v57ap-shared-region-8g.patch from the V57AP OS profile series.
- Apply peridot-v57ap-vm-fault-text-fixup.patch after peridot-f225-f528-bringup.patch in patches/xnu/series.

### Development findings {#memory-findings}

- In Phase 2H, calling cs\_text\_fixup\_page\(\) on the f75 vm\_fault CS-bypass early-return path enabled all 14 /chosen/text-fixups \(tf\_parsed=14, total=11 applied\), eliminating the SpringBoard CASecureIndicatorLayerInvalidName crash with 0 CS\_KILLED.
- Clean-clone XNU patch round-trip reproduced 14 key V57AP files byte-for-byte identically to the live V57AP tree.

### Completion criteria {#memory-completion}

- V57AP dyld shared cache maps without overlap, SpringBoard runs with 0 CS\_KILLED crashes, and 0 panics occur.

### Current limits {#memory-limits}

- Shared region expansion is scoped strictly to ios-27.0.1-24A446-v57ap; D17AP retains the original 6 GiB window.

### Next action {#memory-next_action}

- Evaluate fuxi-dataprotect-create.patch and fuxi-ios27-bringup.patch for widget sig=5 traps in Phase 3C.

### Evidence {#memory-evidence}

- `device`: [tf\_parsed=14 total=11 fixups applied; SpringBoard crashes=0, CS\_KILLED=0, panic=0.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 2H boot &amp; serial log (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.
- `host`: [85/85 patches applied cleanly; 14 key XNU files match live V57AP tree byte-for-byte.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>git apply &lt;85 V57AP patches&gt; on xnu-12377.121.6</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `VirtioMmioBlock`, `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- Signed OS \(043-70219-666.dmg\) and SystemOS \(043-69319-711.dmg\) root policy metadata for 24A446 V57AP and D17AP.
- 128 GiB persistent OwnerData store backed by SM8635 UFS userdata via ShengUfs.

### Configuration {#storage-configuration}

- kernel\_args enables native-source-storage=1, native-ufs-root=1, sheng-data-persist=2, sheng-staged-apps=1, owner-staged-apps=1, and -apfs\_shared\_datavolume.
- build-fileset-release-reference.py resolves XNU\_OWNER\_ROOT\_VOLUME\_UUID and XNU\_OWNER\_CACHE\_VOLUME\_UUID per active OS profile.

### Procedure {#storage-procedure}

- Authenticate Rave24A446.V57OS and V57SystemCryptex via VerifiedRoot using scripts/policies/ios-27.0.1-24A446-v57ap/.
- Mount persistent 128 GiB Data partition without re-flashing userdata across kernel iterations.

### Development findings {#storage-findings}

- Only tiny manifest.header.bin \(544 B\) and trusted-key.bin \(395 B\) policy metadata files are tracked in scripts/policies/\*; no DMG or userdata images are stored in Git.
- Peridot userdata holds initialized V57AP OwnerData and must not be overwritten during routine boot iterations.

### Completion criteria {#storage-completion}

- V57AP OS + SystemOS cryptex authenticate cleanly and mount persistent Data to reach SpringBoard.

### Current limits {#storage-limits}

- Automated clean-checkout userdata image generation still requires external decrypted IPSW DMGs.

### Next action {#storage-next_action}

- Preserve initialized V57AP userdata throughout Phase 3B-3D testing.

### Evidence {#storage-evidence}

- `device`: [Rave24A446.V57OS + V57SystemCryptex authenticated; 128 GiB OwnerData mounted to desktop.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 1-3A persistent boot (captures 172011-959, 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Xiaomi N16T 1220x2712 AMOLED DSC video-mode panel with hardware DFPS support.
- NativeLegacyDisplay GOP framebuffer bridge with triple-buffer / 3-core copy path.

### Configuration {#display-configuration}

- kernel\_args configures offline-legacy-register=1, offline-legacy-gop=1, offline-legacy-unit-scale=3, sheng-vsync=120, sheng-vsync-fixed=1, peridot-panel-hz=120, peridot-island-top=0, peridot-corner-r=0, and peridot-fb-wc=1.

### Procedure {#display-procedure}

- Boot with V57AP native Dynamic Island ADT \(artwork-device-subtype=2622, no D17AP notch property\).
- Confirm hardware DFPS lock and copy latency in display telemetry.

### Development findings {#display-findings}

- Hardware DFPS locks cleanly at 120 Hz on V57AP \(vt=5568-&gt;2784, hz=59.9-&gt;117.5, err=0x0\).
- class NativeLegacyDisplay layout/vtable and non-zero static initializers must not be altered to prevent prelink DATA overlap errors.

### Completion criteria {#display-completion}

- Stable 120 Hz output with zero black-screen regressions and native Dynamic Island layout.

### Current limits {#display-limits}

- Screen rotation briefly renders half-screen before completing, and web video shows a grey first frame before playing normally \(Phase 3D\).

### Next action {#display-next_action}

- Diagnose rotation half-frame timing and web video grey first frame in Phase 3D without altering NativeLegacyDisplay ABI layout.

### Evidence {#display-evidence}

- `device`: [DISP\_DFPS: st=4 panel=1 vt=5568-&gt;2784 hz=59.9-&gt;117.5 err=0x0.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 2H/3A display telemetry (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Input {#input}

`device-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Goodix Berlin SPI touch controller behind QcomGeniSpi and HID input bridge.

### Configuration {#input-configuration}

- kernel\_args sets peridot-touch=4, offline-hid-input=1, offline-hid-home=1, and offline-key-events=1.

### Procedure {#input-procedure}

- Build GoodixBerlin touch probe and PeridotHidInput driver into the kernel archive.
- Verify touch gestures, home gesture, Settings navigation, and keyboard input on hardware.

### Development findings {#input-findings}

- Multi-touch, home bar, keyboard typing \(with click audio in Phase 3A\), and Settings navigation all operate normally on V57AP 16 KiB.

### Completion criteria {#input-completion}

- Responsive touch and hardware key input across SpringBoard, Settings, and Safari.

### Current limits {#input-limits}

- None blocking bring-up.

### Next action {#input-next_action}

- Keep touch input regression-checked after Phase 3C power/thermal changes.

### Evidence {#input-evidence}

- `device`: [Touch navigation, Settings open, and keyboard key clicks verified on device.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3A interactive touch/keyboard test (capture 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## GPU {#gpu}

`device-verified`

Components: `AirNir`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 735 \(SM8635 Cliffs, 0x43030B00, gen7\_11\_0\) with 4 KiB SMMU mappings under 16 KiB CPU kernel.
- NativeAdrenoMetal userland plugin delivered via runtime NGPU addon.

### Configuration {#gpu-configuration}

- kernel\_args sets peridot-gpu=8, peridot-gpu-agx=1, sheng-gpu-addon=1, sheng-fb-bgra=1, and offline-mobile-graphics-load=1.
- NativeAdrenoCpu accepts both native 4 KiB \(TG0=0, TG1=2\) and native 16 KiB \(TG0=2, TG1=1\) page granules.

### Procedure {#gpu-procedure}

- Stage V57AP NGPU addon with f530 NativeAdrenoMetal \(36/36\) and native 16 KiB PeridotAudio.driver \(excluding legacy D17AP xpc/launchd.plist\*\).
- Run Metal 36-case validation suite on hardware.

### Development findings {#gpu-findings}

- V57AP NGPU must stay free of legacy D17AP xpc/launchd.plist\* entries so Settings opens without a white screen.
- Future V57AP NGPU iterations must rebase on the f530 Metal payload rather than older D17AP f528 addons.

### Completion criteria {#gpu-completion}

- 36/36 Metal suite passes on real Adreno 735 hardware under native 16 KiB XNU.

### Current limits {#gpu-limits}

- HEVC \(H.265\) hardware decode, grey first web video frame, and GMEM tile rendering A/B tuning remain open \(Phase 3C/3D\).

### Next action {#gpu-next_action}

- Evaluate Adreno 735 GMEM A/B performance after Phase 3C crash/thermal fixes, then complete HEVC decode in Phase 3D.

### Evidence {#gpu-evidence}

- `device`: [Metal suite 36/36 PASS on V57AP native 16 KiB kernel.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>ruanyoutech.com Metal 36/36 suite (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- SM8635 WPSS Wi-Fi and Bluetooth subsystem.

### Configuration {#network-configuration}

- kernel\_args sets peridot-wpss=3 and peridot-bt-hal=0; legacy D17AP bt-transport-override=7/6 flags are removed.

### Procedure {#network-procedure}

- Boot V57AP 16 KiB with clean NGPU \(no legacy D17AP xpc/launchd.plist\*\) and test Wi-Fi web browsing.
- Monitor bluetoothd crash frequency during 60s captures.

### Development findings {#network-findings}

- Wi-Fi connects and browses websites reliably on V57AP 16 KiB \(captures 172011-959 and 181037-812\).
- Bluetooth daemon currently crash-loops \(bluetoothd sig=11, far=0x350, 7 crashes in 60s\) with peridot-bt-hal=0.

### Completion criteria {#network-completion}

- Wi-Fi web access verified; Bluetooth pairing and zero bluetoothd crash loops required to close Phase 3C.

### Current limits {#network-limits}

- Bluetooth is not yet functional on V57AP pending QcaBluetooth/runtime adaptation from UniXNU-fuxi.

### Next action {#network-next_action}

- Adapt UniXNU-fuxi QcaBluetooth / fuxi-bluetooth-runtime.patch to resolve bluetoothd sig=11 and enable Bluetooth in Phase 3C.

### Evidence {#network-evidence}

- `device`: [Wi-Fi connects and browses normally on V57AP 16 KiB.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 1-3A Wi-Fi browsing test (captures 172011-959, 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## cellular {#cellular}

`host-verified`

### Hardware and dependencies {#cellular-inputs}

- V57AP \(24A446\) mav25 dual-SIM modem contract \(chip-id=2044129, imeisv=13, num-sim-slots=2, /chosen/coachz-baseband=1\).
- D17AP \(24A446\) mav21 fallback for legacy 16 KiB/4 KiB targets.

### Configuration {#cellular-configuration}

- PeridotBaseband.cpp detects /product/unique-model at runtime to publish mav25 properties on V57AP and mav21 properties on D17AP.
- PeridotBaseband.o must keep \(\_\_DATA, \_\_data\) == 0 B.

### Procedure {#cellular-procedure}

- Capture earlyCcPid when armCommCenterFakeBootForTask\(\) runs before F429 latePublished==1.
- After F429 publishes ApplePPM + AppleBasebandPCIControl + qmux1/qmux2, verify process name 'CommCenter' and send SIGTERM so launchd respawns it with F427/F444 armed.
- Cross-compile PeridotBaseband.cpp and verify \_\_DATA,\_\_data == 0 B.

### Development findings {#cellular-findings}

- Capture 181037-812 showed V57AP CommCenter\[89\] attaches before F429 and does not auto-restart like D17AP, leaving F455 SIM present=0 and qmux=0/0/0/0.
- Static inspection of V57AP libTelephonyCapabilities.dylib confirmed needsBoot\(\) and getAutoSyncInterval\(\) match F427/F444 byte-for-byte.
- Unified runtime mav25/mav21 PeridotBaseband.cpp compiles cleanly with \(\_\_DATA, \_\_data\) == 0 B.

### Completion criteria {#cellular-completion}

- Phase 3B hardware capture confirms F429 SIGTERM nudge, F427/F444 armed, qmux1/2 open, F455 SIM present=3, F467 SYSINFO, and dual-SIM signal bars.

### Current limits {#cellular-limits}

- Phase 3B build is verified on host only; on-device dual-SIM registration capture is pending.

### Next action {#cellular-next_action}

- Boot Phase 3B image and capture 95s serial + os\_log window to verify dual-SIM registration and VoNR/IMS.

### Evidence {#cellular-evidence}

- `host`: [PASS: 718,864 B, \(\_\_DATA, \_\_data\) == 0 B, runtime V57AP mav25 + D17AP mav21 + F429 SIGTERM nudge.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>cross-clang PeridotBaseband.cpp &amp;&amp; size -m PeridotBaseband.o</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- SM8635 ADSP AudioReach stack with AW88261 speaker amplifiers and V57AP AID8023 AcousticID.
- Native 16 KiB PeridotAudio.driver built from kits/peridot/hal/PeridotAudioPlugIn.c \(no compiled Mach-O committed\).

### Configuration {#audio-configuration}

- kernel\_args sets peridot-adsp=2 and peridot-audio=1.
- PeridotAudio.cpp computes sharedPageBytes / vm\_map\_page\_size dynamically to support both 4 KiB and 16 KiB page sizes.

### Procedure {#audio-procedure}

- Bundle freshly compiled native 16 KiB PeridotAudio.driver into the clean V57AP NGPU addon.
- Verify speaker playback and keyboard click audio on hardware.

### Development findings {#audio-findings}

- Phase 3A capture 181037-812 confirmed working speaker audio and keyboard clicks \(PeridotAudio:HAL-f282\).
- 194 historical Mach-O binaries and extracted BTAudioHALPlugin.driver were removed from kits/peridot/hal/, retaining only source files.

### Completion criteria {#audio-completion}

- Speaker output and keyboard click sounds operate cleanly on V57AP native 16 KiB.

### Current limits {#audio-limits}

- Microphone capture and Bluetooth audio routing depend on upcoming Phase 3C Bluetooth bring-up.

### Next action {#audio-next_action}

- Verify audio stability after Phase 3C crash/thermal fixes.

### Evidence {#audio-evidence}

- `device`: [Speaker and keyboard click audio PASS \(PeridotAudio:HAL-f282\).](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3A audio test (capture 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Power {#power}

`device-verified`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#power-inputs}

- SM8635 battery manager, TSENS thermal sensors \(35/35\), backlight, QSH sensors, and AppleKeyStoreState.

### Configuration {#power-configuration}

- kernel\_args sets peridot-battery=1, peridot-backlight=1, sheng-aks=1, sheng-no-lc=1, and sheng-disable-watchdogd=1.

### Procedure {#power-procedure}

- Verify battery/power/thermal telemetry during V57AP boot captures and keybag persistence via AppleKeyStoreState.

### Development findings {#power-findings}

- TSENS 35/35, BATT\_PWR, backlight, and AKS state all operate on V57AP 16 KiB.
- Capture 181037-812 recorded elevated thermals and power draw \(pk=87.6C@cpuss-1, soc=73.2C, -5600mW\) alongside bluetoothd/nearbyd/widget crash storms.

### Completion criteria {#power-completion}

- Battery reporting, backlight control, sensors, and AKS persistence active on device.

### Current limits {#power-limits}

- Idle power/thermal convergence and animation smoothness remain open for Phase 3C.

### Next action {#power-next_action}

- Eliminate bluetoothd/nearbyd/widget crash loops and re-benchmark idle thermals before evaluating fuxi-psci-idle.patch.

### Evidence {#power-evidence}

- `device`: [TSENS 35/35, BATT\_PWR, backlight, and AKS active; elevated thermal draw documented for Phase 3C.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3A power &amp; thermal snapshot (capture 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Image assembly {#packaging}

`host-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Self-contained UniXNU CLI \(unixnu + scripts/unixnu/\*\) and XnuPrelink with both V57AP and D17AP symbol fixtures.
- Official reusable GitHub Actions workflow UniXNU/UniXNU/.github/workflows/porting-record.yml@main.

### Configuration {#packaging-configuration}

- scripts/package.sh resolves V57AP 16K -&gt; peridot\_defconfig, D17AP 16K -&gt; peridot\_d17ap\_16k\_defconfig, D17AP 4K -&gt; peridot\_d17ap\_4k\_defconfig, and rejects V57AP 4K.
- scripts/pre-push-check.py enforces config/defconfig checks, patch syntax, script compilation, 3-target dry-run, DTC, LF endings, magic-byte zero-binary hygiene, and porting-record validation.

### Procedure {#packaging-procedure}

- Run python3 -B scripts/pre-push-check.py before every commit/push.
- Run scripts/package.sh --os &lt;profile&gt; --page-size &lt;16k\|4k&gt; \[--dry-run\] to invoke unixnu release.

### Development findings {#packaging-findings}

- Official reusable workflow UniXNU/UniXNU/.github/workflows/porting-record.yml@main validates porting.toml and changed-area ownership on every push and PR.
- Zero compiled/precompiled executable binaries, images, or archives remain in the working tree or Git object store.

### Completion criteria {#packaging-completion}

- pre-push-check.py, all 3 package.sh dry-run targets, and GitHub Actions Porting record workflow pass cleanly.

### Current limits {#packaging-limits}

- CI runs validation/preflight only because Apple IPSW and proprietary firmware cannot be redistributed in GitHub.

### Next action {#packaging-next_action}

- Confirm GitHub Actions Device documentation and CI workflows pass on main, and wait for UniXNU catalog sync \(00:00 / 12:00 UTC\).

### Evidence {#packaging-evidence}

- `host`: [ALL PRE-PUSH CHECKS PASSED including 3-target package.sh dry-run and magic-byte zero-binary scan.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>python3 -B scripts/pre-push-check.py</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- PeridotUsbSerial USB CDC console with status, power, audio, BLE, sensor, os\_log, and PROBE16K-f528 commands.
- Structured milestone and host verification evidence under evidence/.

### Configuration {#diagnostics-configuration}

- kernel\_args sets peridot-usb=2 and boot-progress=2; PeridotUsbSerial.o must keep \(\_\_DATA, \_\_data\) &lt;= 8 B.

### Procedure {#diagnostics-procedure}

- Capture serial diagnostics and os\_log windows over USB CDC during bring-up boots.
- Record concise summaries in evidence/ without committing multi-megabyte raw logs.

### Development findings {#diagnostics-findings}

- USB serial diagnostics reliably capture PROBE16K-f528, DISP\_DFPS, AUDIO, TSENS, BATT\_PWR, and cellular counters on V57AP 16 KiB.
- scripts/porting-record.py is synchronized directly with upstream UniXNU/UniXNU.

### Completion criteria {#diagnostics-completion}

- Reproducible serial telemetry and structured evidence files committed under evidence/.

### Current limits {#diagnostics-limits}

- Raw os\_log dumps remain local and are decoded against the decrypted V57AP SystemOS DMG.

### Next action {#diagnostics-next_action}

- Record Phase 3B dual-SIM capture summary into evidence/peridot-milestones.json once hardware testing completes.

### Evidence {#diagnostics-evidence}

- `device`: [PROBE16K-f528, DISP\_DFPS, AUDIO, TSENS, BATT\_PWR, and cellular status captured reliably.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>USB CDC serial capture (172011-959, 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

</div>
