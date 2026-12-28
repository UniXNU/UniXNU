# Xiaomi Poco F6 / Redmi Turbo 3 \(CheeseMashiro\)

[CheeseMashiro/UniXNU-peridot](https://github.com/CheeseMashiro/UniXNU-peridot)

<div v-pre>

Unified Xiaomi Poco F6 / Redmi Turbo 3 \(peridot, SM8635\) UniXNU repository supporting iOS 27.0.1 \(24A446\) V57AP native 16 KiB mainline plus D17AP 16 KiB and 4 KiB legacy targets.

源记录: [porting.toml](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/porting.toml), `472c3b2654f66b0a37a407b04f23e97c1077f61e`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `host-verified` |
| [固件与启动](#firmware) | `device-verified` |
| [CPU 与中断](#cpu) | `device-verified` |
| [内存与 DMA](#memory) | `device-verified` |
| [存储与根卷](#storage) | `device-verified` |
| [显示](#display) | `device-verified` |
| [输入](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [网络](#network) | `device-verified` |
| [cellular](#cellular) | `host-verified` |
| [音频](#audio) | `device-verified` |
| [电源](#power) | `device-verified` |
| [镜像组装](#packaging) | `host-verified` |
| [诊断](#diagnostics) | `device-verified` |

## 配置 {#configuration}

`host-verified`

### 硬件与依赖 {#configuration-inputs}

- Schema v2 board.toml with default os\_profile = ios-27.0.1-24A446-v57ap and \[arch\].page\_size = 16384.
- SoC feed UniXNU-sm8550-common pinned in feeds.toml and external Apple OSS references.
- Three target defconfigs on a single main branch: V57AP 16 KiB, D17AP 16 KiB, and D17AP 4 KiB.

### 配置 {#configuration-configuration}

- board.toml sets \[package\].unixnu = '.' and \[package\].boot\_partition\_bytes = 100663296 \(96 MiB\).
- board.toml \[payload\].kernel\_args stays within 904/1000 bytes with peridot-island-top=0, peridot-corner-r=0, sheng-vsync=120, peridot-panel-hz=120, peridot-audio=1, and peridot-bt-hal=0.
- CONFIG\_XNU\_ARM64\_16K\_PAGES and CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE are declared explicitly in each target defconfig.

### 操作步骤 {#configuration-procedure}

- Copy local.toml.example to gitignored local.toml and set local Mu-Silicium and IPSW paths.
- Run python3 -B scripts/pre-push-check.py to validate TOML profiles, defconfigs, patch series, DTS, hygiene, and porting.toml.
- Select targets via scripts/package.sh --os &lt;profile&gt; --page-size &lt;16k\|4k&gt; --dry-run.

### 开发经验 {#configuration-findings}

- ios-27.0.1-24A446 uses configs/ipados.config while ios-27.0.1-24A446-v57ap uses configs/ios.config with differing CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE settings; removing os:configs/ipados.config from shared config\_fragments and declaring flags per defconfig avoids cross-profile conflicts.
- scripts/unixnu/config.py honors UNIXNU\_DEFCONFIG so scripts/package.sh can cleanly select peridot\_d17ap\_4k\_defconfig under ios-27.0.1-24A446.

### 完成条件 {#configuration-completion}

- All TOML manifests, both OS profiles, and all three target defconfigs parse cleanly under pre-push-check.py.
- Zero proprietary binaries, build\_f\*.py scripts, or .f\*bak files exist in git history.

### 当前范围 {#configuration-limits}

- External Apple IPSW and Qualcomm firmware inputs remain out-of-tree and are listed in proprietary-files.txt.
- Full end-to-end release packaging requires a local Mu-Silicium checkout and decrypted IPSW images.

### 下一步 {#configuration-next_action}

- Keep board.toml, configs/\*, and profiles/os/\* synchronized as Phase 3B-3D fixes land.

### 证据 {#configuration-evidence}

- `host`: [board.toml \(904/1000 B, 14 text\_fixups\), 2 OS profiles, 3 defconfigs, and hygiene passed.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>python3 -B scripts/pre-push-check.py</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 固件与启动 {#firmware}

`device-verified`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- External Project-Silicium/Mu-Silicium checkout \(30cadfb\) for SM8635 peridot UEFI firmware.
- DarwinBootPkg payload loader aligned to 16 KiB boundaries with BLOCK\_SIZE = SIZE\_32MB.

### 配置 {#firmware-configuration}

- boot\_a/boot\_b hardware partition limit is 96.00 MiB \(100663296 bytes\); &gt;96 MiB bring-up images are restricted to fastboot boot.
- bootimg.image uses header\_version=0, pagesize=4096, base=0x80000000, ramdisk\_offset=0x28000000, initrd 0xA8000000-0xAF000000.

### 操作步骤 {#firmware-procedure}

- Build or supply Mu-Silicium UEFI FD and pack FAT payload image containing kernel.macho, ADT, trustcache, VROOT, and GPU addon.
- Boot bring-up images temporarily via fastboot boot after sliding to power off inside iOS.

### 开发经验 {#firmware-findings}

- Aligning DarwinBoot TreeAddress/RamdiskAddress/RamdiskBytes to SIZE\_16KB and raising BLOCK\_SIZE to SIZE\_32MB supports both native 4 KiB and native 16 KiB kernels cleanly.
- Precompiled UEFI DXE archives \(peridot.tar.gz\) were removed from Git and documented in proprietary-files.txt to keep the repository binary-free.

### 完成条件 {#firmware-completion}

- DarwinBoot loads and hands off the V57AP 16 KiB kernel, ADT, trustcache, VROOT, and NGPU addon into XNU on real hardware.

### 当前范围 {#firmware-limits}

- Current V57AP bring-up image \(114.25 MiB\) exceeds the 96 MiB boot\_a limit and is temporary fastboot boot only.

### 下一步 {#firmware-next_action}

- Shrink and validate a &lt;=96 MiB flashable V57AP boot\_a image once Phase 3B-3D hardware checks pass.

### 证据 {#firmware-evidence}

- `device`: [V57AP 16 KiB kernel, ADT, trustcache, VROOT, and NGPU handed off cleanly on peridot hardware.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>fastboot boot f531-16k-v57ap-bringup.img (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## CPU 与中断 {#cpu}

`device-verified`

组件: `ArmDTPlatform`, `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- Qualcomm SM8635 \(Cliffs\) 8-core ARMv9 CPU topology via ArmDTPlatform and ArmCpu.
- SM8550/SM8635 shared device tree include sm8550.dtsi from UniXNU-sm8550-common.

### 配置 {#cpu-configuration}

- kernel\_args enables sheng-smp=1, armcpu-spi-ipi=1, and armcpu-self-ipi=1.
- patches/xnu/peridot-arm64-16k-pages.patch toggles pexpert/pexpert/arm64/BCM2837.h between 16 KiB \(\_\_ARM\_16K\_PG\_\_=1\) and 4 KiB \(\_\_ARM64\_PMAP\_SUBPAGE\_L1\_\_=1\) via XNU\_ARM64\_16K\_PAGES.

### 操作步骤 {#cpu-procedure}

- Compile dts/peridot.dts with dtc -@ -i &lt;sm8550/dts&gt;.
- Apply arch + soc + os + device XNU patch series on xnu-12377.121.6 \(ac9718fb1af6\).
- Verify all 8 cores and translation granule via PROBE16K-f528 over USB serial.

### 开发经验 {#cpu-findings}

- 47-bit VA \(T0SZ=17, T1SZ=17\) with \_\_ARM\_16K\_PG\_\_=1 avoids arm64e PAC bit collisions and brings up 8/8 cores natively at 16 KiB.
- Capture 181037-812 observed psciOff=0 with CPU cores remaining at elevated frequencies alongside background daemon crash loops.

### 完成条件 {#cpu-completion}

- All 8 cores online with curTG0=16K curTG1=16K and zero SMP panics.

### 当前范围 {#cpu-limits}

- Idle PSCI CPU-off \(psciOff=0\) and sustained CPU frequency/temperature tuning remain open for Phase 3C.

### 下一步 {#cpu-next_action}

- After stopping bluetoothd/widget crash storms in Phase 3C, re-measure idle power and evaluate UniXNU-fuxi fuxi-psci-idle.patch.

### 证据 {#cpu-evidence}

- `device`: [PROBE16K-f528: cores=8/8 curTG0=16K curTG1=16K PASS.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>PROBE16K-f528 USB serial probe (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.
- `host`: [dts/peridot.dts compiled cleanly with UniXNU-sm8550-common sm8550.dtsi.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>dtc -@ -I dts -O dtb dts/peridot.dts</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 内存与 DMA {#memory}

`device-verified`

组件: `SoftwareAES`.

### 硬件与依赖 {#memory-inputs}

- V57AP \(24A446\) dyld shared cache requiring an 8 GiB ARM64 shared region window.
- 14 /chosen/text-fixups entries declared in board.toml \[payload\].text\_fixups.

### 配置 {#memory-configuration}

- patches/xnu/peridot-v57ap-shared-region-8g.patch sets SHARED\_REGION\_SIZE\_ARM64 = 0x200000000ULL inside ios-27.0.1-24A446-v57ap only \(D17AP stays 6 GiB\).
- board.toml sets owned\_memory\_size = '0x180000000' and use\_contiguous\_hint=0.

### 操作步骤 {#memory-procedure}

- Apply peridot-v57ap-shared-region-8g.patch from the V57AP OS profile series.
- Apply peridot-v57ap-vm-fault-text-fixup.patch after peridot-f225-f528-bringup.patch in patches/xnu/series.

### 开发经验 {#memory-findings}

- In Phase 2H, calling cs\_text\_fixup\_page\(\) on the f75 vm\_fault CS-bypass early-return path enabled all 14 /chosen/text-fixups \(tf\_parsed=14, total=11 applied\), eliminating the SpringBoard CASecureIndicatorLayerInvalidName crash with 0 CS\_KILLED.
- Clean-clone XNU patch round-trip reproduced 14 key V57AP files byte-for-byte identically to the live V57AP tree.

### 完成条件 {#memory-completion}

- V57AP dyld shared cache maps without overlap, SpringBoard runs with 0 CS\_KILLED crashes, and 0 panics occur.

### 当前范围 {#memory-limits}

- Shared region expansion is scoped strictly to ios-27.0.1-24A446-v57ap; D17AP retains the original 6 GiB window.

### 下一步 {#memory-next_action}

- Evaluate fuxi-dataprotect-create.patch and fuxi-ios27-bringup.patch for widget sig=5 traps in Phase 3C.

### 证据 {#memory-evidence}

- `device`: [tf\_parsed=14 total=11 fixups applied; SpringBoard crashes=0, CS\_KILLED=0, panic=0.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 2H boot &amp; serial log (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.
- `host`: [85/85 patches applied cleanly; 14 key XNU files match live V57AP tree byte-for-byte.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>git apply &lt;85 V57AP patches&gt; on xnu-12377.121.6</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 存储与根卷 {#storage}

`device-verified`

组件: `ShengUfs`, `VirtioMmioBlock`, `RamBlock`, `VerifiedRoot`.

### 硬件与依赖 {#storage-inputs}

- Signed OS \(043-70219-666.dmg\) and SystemOS \(043-69319-711.dmg\) root policy metadata for 24A446 V57AP and D17AP.
- 128 GiB persistent OwnerData store backed by SM8635 UFS userdata via ShengUfs.

### 配置 {#storage-configuration}

- kernel\_args enables native-source-storage=1, native-ufs-root=1, sheng-data-persist=2, sheng-staged-apps=1, owner-staged-apps=1, and -apfs\_shared\_datavolume.
- build-fileset-release-reference.py resolves XNU\_OWNER\_ROOT\_VOLUME\_UUID and XNU\_OWNER\_CACHE\_VOLUME\_UUID per active OS profile.

### 操作步骤 {#storage-procedure}

- Authenticate Rave24A446.V57OS and V57SystemCryptex via VerifiedRoot using scripts/policies/ios-27.0.1-24A446-v57ap/.
- Mount persistent 128 GiB Data partition without re-flashing userdata across kernel iterations.

### 开发经验 {#storage-findings}

- Only tiny manifest.header.bin \(544 B\) and trusted-key.bin \(395 B\) policy metadata files are tracked in scripts/policies/\*; no DMG or userdata images are stored in Git.
- Peridot userdata holds initialized V57AP OwnerData and must not be overwritten during routine boot iterations.

### 完成条件 {#storage-completion}

- V57AP OS + SystemOS cryptex authenticate cleanly and mount persistent Data to reach SpringBoard.

### 当前范围 {#storage-limits}

- Automated clean-checkout userdata image generation still requires external decrypted IPSW DMGs.

### 下一步 {#storage-next_action}

- Preserve initialized V57AP userdata throughout Phase 3B-3D testing.

### 证据 {#storage-evidence}

- `device`: [Rave24A446.V57OS + V57SystemCryptex authenticated; 128 GiB OwnerData mounted to desktop.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 1-3A persistent boot (captures 172011-959, 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 显示 {#display}

`device-verified`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- Xiaomi N16T 1220x2712 AMOLED DSC video-mode panel with hardware DFPS support.
- NativeLegacyDisplay GOP framebuffer bridge with triple-buffer / 3-core copy path.

### 配置 {#display-configuration}

- kernel\_args configures offline-legacy-register=1, offline-legacy-gop=1, offline-legacy-unit-scale=3, sheng-vsync=120, sheng-vsync-fixed=1, peridot-panel-hz=120, peridot-island-top=0, peridot-corner-r=0, and peridot-fb-wc=1.

### 操作步骤 {#display-procedure}

- Boot with V57AP native Dynamic Island ADT \(artwork-device-subtype=2622, no D17AP notch property\).
- Confirm hardware DFPS lock and copy latency in display telemetry.

### 开发经验 {#display-findings}

- Hardware DFPS locks cleanly at 120 Hz on V57AP \(vt=5568-&gt;2784, hz=59.9-&gt;117.5, err=0x0\).
- class NativeLegacyDisplay layout/vtable and non-zero static initializers must not be altered to prevent prelink DATA overlap errors.

### 完成条件 {#display-completion}

- Stable 120 Hz output with zero black-screen regressions and native Dynamic Island layout.

### 当前范围 {#display-limits}

- Screen rotation briefly renders half-screen before completing, and web video shows a grey first frame before playing normally \(Phase 3D\).

### 下一步 {#display-next_action}

- Diagnose rotation half-frame timing and web video grey first frame in Phase 3D without altering NativeLegacyDisplay ABI layout.

### 证据 {#display-evidence}

- `device`: [DISP\_DFPS: st=4 panel=1 vt=5568-&gt;2784 hz=59.9-&gt;117.5 err=0x0.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 2H/3A display telemetry (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 输入 {#input}

`device-verified`

组件: `QcomGeniSpi`.

### 硬件与依赖 {#input-inputs}

- Goodix Berlin SPI touch controller behind QcomGeniSpi and HID input bridge.

### 配置 {#input-configuration}

- kernel\_args sets peridot-touch=4, offline-hid-input=1, offline-hid-home=1, and offline-key-events=1.

### 操作步骤 {#input-procedure}

- Build GoodixBerlin touch probe and PeridotHidInput driver into the kernel archive.
- Verify touch gestures, home gesture, Settings navigation, and keyboard input on hardware.

### 开发经验 {#input-findings}

- Multi-touch, home bar, keyboard typing \(with click audio in Phase 3A\), and Settings navigation all operate normally on V57AP 16 KiB.

### 完成条件 {#input-completion}

- Responsive touch and hardware key input across SpringBoard, Settings, and Safari.

### 当前范围 {#input-limits}

- None blocking bring-up.

### 下一步 {#input-next_action}

- Keep touch input regression-checked after Phase 3C power/thermal changes.

### 证据 {#input-evidence}

- `device`: [Touch navigation, Settings open, and keyboard key clicks verified on device.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3A interactive touch/keyboard test (capture 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## GPU {#gpu}

`device-verified`

组件: `AirNir`.

### 硬件与依赖 {#gpu-inputs}

- Adreno 735 \(SM8635 Cliffs, 0x43030B00, gen7\_11\_0\) with 4 KiB SMMU mappings under 16 KiB CPU kernel.
- NativeAdrenoMetal userland plugin delivered via runtime NGPU addon.

### 配置 {#gpu-configuration}

- kernel\_args sets peridot-gpu=8, peridot-gpu-agx=1, sheng-gpu-addon=1, sheng-fb-bgra=1, and offline-mobile-graphics-load=1.
- NativeAdrenoCpu accepts both native 4 KiB \(TG0=0, TG1=2\) and native 16 KiB \(TG0=2, TG1=1\) page granules.

### 操作步骤 {#gpu-procedure}

- Stage V57AP NGPU addon with f530 NativeAdrenoMetal \(36/36\) and native 16 KiB PeridotAudio.driver \(excluding legacy D17AP xpc/launchd.plist\*\).
- Run Metal 36-case validation suite on hardware.

### 开发经验 {#gpu-findings}

- V57AP NGPU must stay free of legacy D17AP xpc/launchd.plist\* entries so Settings opens without a white screen.
- Future V57AP NGPU iterations must rebase on the f530 Metal payload rather than older D17AP f528 addons.

### 完成条件 {#gpu-completion}

- 36/36 Metal suite passes on real Adreno 735 hardware under native 16 KiB XNU.

### 当前范围 {#gpu-limits}

- HEVC \(H.265\) hardware decode, grey first web video frame, and GMEM tile rendering A/B tuning remain open \(Phase 3C/3D\).

### 下一步 {#gpu-next_action}

- Evaluate Adreno 735 GMEM A/B performance after Phase 3C crash/thermal fixes, then complete HEVC decode in Phase 3D.

### 证据 {#gpu-evidence}

- `device`: [Metal suite 36/36 PASS on V57AP native 16 KiB kernel.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>ruanyoutech.com Metal 36/36 suite (capture 172011-959)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 网络 {#network}

`device-verified`

### 硬件与依赖 {#network-inputs}

- SM8635 WPSS Wi-Fi and Bluetooth subsystem.

### 配置 {#network-configuration}

- kernel\_args sets peridot-wpss=3 and peridot-bt-hal=0; legacy D17AP bt-transport-override=7/6 flags are removed.

### 操作步骤 {#network-procedure}

- Boot V57AP 16 KiB with clean NGPU \(no legacy D17AP xpc/launchd.plist\*\) and test Wi-Fi web browsing.
- Monitor bluetoothd crash frequency during 60s captures.

### 开发经验 {#network-findings}

- Wi-Fi connects and browses websites reliably on V57AP 16 KiB \(captures 172011-959 and 181037-812\).
- Bluetooth daemon currently crash-loops \(bluetoothd sig=11, far=0x350, 7 crashes in 60s\) with peridot-bt-hal=0.

### 完成条件 {#network-completion}

- Wi-Fi web access verified; Bluetooth pairing and zero bluetoothd crash loops required to close Phase 3C.

### 当前范围 {#network-limits}

- Bluetooth is not yet functional on V57AP pending QcaBluetooth/runtime adaptation from UniXNU-fuxi.

### 下一步 {#network-next_action}

- Adapt UniXNU-fuxi QcaBluetooth / fuxi-bluetooth-runtime.patch to resolve bluetoothd sig=11 and enable Bluetooth in Phase 3C.

### 证据 {#network-evidence}

- `device`: [Wi-Fi connects and browses normally on V57AP 16 KiB.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 1-3A Wi-Fi browsing test (captures 172011-959, 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## cellular {#cellular}

`host-verified`

### 硬件与依赖 {#cellular-inputs}

- V57AP \(24A446\) mav25 dual-SIM modem contract \(chip-id=2044129, imeisv=13, num-sim-slots=2, /chosen/coachz-baseband=1\).
- D17AP \(24A446\) mav21 fallback for legacy 16 KiB/4 KiB targets.

### 配置 {#cellular-configuration}

- PeridotBaseband.cpp detects /product/unique-model at runtime to publish mav25 properties on V57AP and mav21 properties on D17AP.
- PeridotBaseband.o must keep \(\_\_DATA, \_\_data\) == 0 B.

### 操作步骤 {#cellular-procedure}

- Capture earlyCcPid when armCommCenterFakeBootForTask\(\) runs before F429 latePublished==1.
- After F429 publishes ApplePPM + AppleBasebandPCIControl + qmux1/qmux2, verify process name 'CommCenter' and send SIGTERM so launchd respawns it with F427/F444 armed.
- Cross-compile PeridotBaseband.cpp and verify \_\_DATA,\_\_data == 0 B.

### 开发经验 {#cellular-findings}

- Capture 181037-812 showed V57AP CommCenter\[89\] attaches before F429 and does not auto-restart like D17AP, leaving F455 SIM present=0 and qmux=0/0/0/0.
- Static inspection of V57AP libTelephonyCapabilities.dylib confirmed needsBoot\(\) and getAutoSyncInterval\(\) match F427/F444 byte-for-byte.
- Unified runtime mav25/mav21 PeridotBaseband.cpp compiles cleanly with \(\_\_DATA, \_\_data\) == 0 B.

### 完成条件 {#cellular-completion}

- Phase 3B hardware capture confirms F429 SIGTERM nudge, F427/F444 armed, qmux1/2 open, F455 SIM present=3, F467 SYSINFO, and dual-SIM signal bars.

### 当前范围 {#cellular-limits}

- Phase 3B build is verified on host only; on-device dual-SIM registration capture is pending.

### 下一步 {#cellular-next_action}

- Boot Phase 3B image and capture 95s serial + os\_log window to verify dual-SIM registration and VoNR/IMS.

### 证据 {#cellular-evidence}

- `host`: [PASS: 718,864 B, \(\_\_DATA, \_\_data\) == 0 B, runtime V57AP mav25 + D17AP mav21 + F429 SIGTERM nudge.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>cross-clang PeridotBaseband.cpp &amp;&amp; size -m PeridotBaseband.o</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 音频 {#audio}

`device-verified`

### 硬件与依赖 {#audio-inputs}

- SM8635 ADSP AudioReach stack with AW88261 speaker amplifiers and V57AP AID8023 AcousticID.
- Native 16 KiB PeridotAudio.driver built from kits/peridot/hal/PeridotAudioPlugIn.c \(no compiled Mach-O committed\).

### 配置 {#audio-configuration}

- kernel\_args sets peridot-adsp=2 and peridot-audio=1.
- PeridotAudio.cpp computes sharedPageBytes / vm\_map\_page\_size dynamically to support both 4 KiB and 16 KiB page sizes.

### 操作步骤 {#audio-procedure}

- Bundle freshly compiled native 16 KiB PeridotAudio.driver into the clean V57AP NGPU addon.
- Verify speaker playback and keyboard click audio on hardware.

### 开发经验 {#audio-findings}

- Phase 3A capture 181037-812 confirmed working speaker audio and keyboard clicks \(PeridotAudio:HAL-f282\).
- 194 historical Mach-O binaries and extracted BTAudioHALPlugin.driver were removed from kits/peridot/hal/, retaining only source files.

### 完成条件 {#audio-completion}

- Speaker output and keyboard click sounds operate cleanly on V57AP native 16 KiB.

### 当前范围 {#audio-limits}

- Microphone capture and Bluetooth audio routing depend on upcoming Phase 3C Bluetooth bring-up.

### 下一步 {#audio-next_action}

- Verify audio stability after Phase 3C crash/thermal fixes.

### 证据 {#audio-evidence}

- `device`: [Speaker and keyboard click audio PASS \(PeridotAudio:HAL-f282\).](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3A audio test (capture 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 电源 {#power}

`device-verified`

组件: `AppleKeyStoreState`.

### 硬件与依赖 {#power-inputs}

- SM8635 battery manager, TSENS thermal sensors \(35/35\), backlight, QSH sensors, and AppleKeyStoreState.

### 配置 {#power-configuration}

- kernel\_args sets peridot-battery=1, peridot-backlight=1, sheng-aks=1, sheng-no-lc=1, and sheng-disable-watchdogd=1.

### 操作步骤 {#power-procedure}

- Verify battery/power/thermal telemetry during V57AP boot captures and keybag persistence via AppleKeyStoreState.

### 开发经验 {#power-findings}

- TSENS 35/35, BATT\_PWR, backlight, and AKS state all operate on V57AP 16 KiB.
- Capture 181037-812 recorded elevated thermals and power draw \(pk=87.6C@cpuss-1, soc=73.2C, -5600mW\) alongside bluetoothd/nearbyd/widget crash storms.

### 完成条件 {#power-completion}

- Battery reporting, backlight control, sensors, and AKS persistence active on device.

### 当前范围 {#power-limits}

- Idle power/thermal convergence and animation smoothness remain open for Phase 3C.

### 下一步 {#power-next_action}

- Eliminate bluetoothd/nearbyd/widget crash loops and re-benchmark idle thermals before evaluating fuxi-psci-idle.patch.

### 证据 {#power-evidence}

- `device`: [TSENS 35/35, BATT\_PWR, backlight, and AKS active; elevated thermal draw documented for Phase 3C.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3A power &amp; thermal snapshot (capture 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 镜像组装 {#packaging}

`host-verified`

组件: `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- Self-contained UniXNU CLI \(unixnu + scripts/unixnu/\*\) and XnuPrelink with both V57AP and D17AP symbol fixtures.
- Official reusable GitHub Actions workflow UniXNU/UniXNU/.github/workflows/porting-record.yml@main.

### 配置 {#packaging-configuration}

- scripts/package.sh resolves V57AP 16K -&gt; peridot\_defconfig, D17AP 16K -&gt; peridot\_d17ap\_16k\_defconfig, D17AP 4K -&gt; peridot\_d17ap\_4k\_defconfig, and rejects V57AP 4K.
- scripts/pre-push-check.py enforces config/defconfig checks, patch syntax, script compilation, 3-target dry-run, DTC, LF endings, magic-byte zero-binary hygiene, and porting-record validation.

### 操作步骤 {#packaging-procedure}

- Run python3 -B scripts/pre-push-check.py before every commit/push.
- Run scripts/package.sh --os &lt;profile&gt; --page-size &lt;16k\|4k&gt; \[--dry-run\] to invoke unixnu release.

### 开发经验 {#packaging-findings}

- Official reusable workflow UniXNU/UniXNU/.github/workflows/porting-record.yml@main validates porting.toml and changed-area ownership on every push and PR.
- Zero compiled/precompiled executable binaries, images, or archives remain in the working tree or Git object store.

### 完成条件 {#packaging-completion}

- pre-push-check.py, all 3 package.sh dry-run targets, and GitHub Actions Porting record workflow pass cleanly.

### 当前范围 {#packaging-limits}

- CI runs validation/preflight only because Apple IPSW and proprietary firmware cannot be redistributed in GitHub.

### 下一步 {#packaging-next_action}

- Confirm GitHub Actions Device documentation and CI workflows pass on main, and wait for UniXNU catalog sync \(00:00 / 12:00 UTC\).

### 证据 {#packaging-evidence}

- `host`: [ALL PRE-PUSH CHECKS PASSED including 3-target package.sh dry-run and magic-byte zero-binary scan.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/host-verification.json)
  Command: <code>python3 -B scripts/pre-push-check.py</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

## 诊断 {#diagnostics}

`device-verified`

### 硬件与依赖 {#diagnostics-inputs}

- PeridotUsbSerial USB CDC console with status, power, audio, BLE, sensor, os\_log, and PROBE16K-f528 commands.
- Structured milestone and host verification evidence under evidence/.

### 配置 {#diagnostics-configuration}

- kernel\_args sets peridot-usb=2 and boot-progress=2; PeridotUsbSerial.o must keep \(\_\_DATA, \_\_data\) &lt;= 8 B.

### 操作步骤 {#diagnostics-procedure}

- Capture serial diagnostics and os\_log windows over USB CDC during bring-up boots.
- Record concise summaries in evidence/ without committing multi-megabyte raw logs.

### 开发经验 {#diagnostics-findings}

- USB serial diagnostics reliably capture PROBE16K-f528, DISP\_DFPS, AUDIO, TSENS, BATT\_PWR, and cellular counters on V57AP 16 KiB.
- scripts/porting-record.py is synchronized directly with upstream UniXNU/UniXNU.

### 完成条件 {#diagnostics-completion}

- Reproducible serial telemetry and structured evidence files committed under evidence/.

### 当前范围 {#diagnostics-limits}

- Raw os\_log dumps remain local and are decoded against the decrypted V57AP SystemOS DMG.

### 下一步 {#diagnostics-next_action}

- Record Phase 3B dual-SIM capture summary into evidence/peridot-milestones.json once hardware testing completes.

### 证据 {#diagnostics-evidence}

- `device`: [PROBE16K-f528, DISP\_DFPS, AUDIO, TSENS, BATT\_PWR, and cellular status captured reliably.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/472c3b2654f66b0a37a407b04f23e97c1077f61e/evidence/peridot-milestones.json)
  Command: <code>USB CDC serial capture (172011-959, 181037-812)</code>. Revision: `b1abd5b1165c5e2a13aba9e4d6282dec00ccf6d3`.

</div>
