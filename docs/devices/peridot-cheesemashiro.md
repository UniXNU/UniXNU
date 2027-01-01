# Xiaomi Poco F6 / Redmi Turbo 3 \(CheeseMashiro\)

[CheeseMashiro/UniXNU-peridot](https://github.com/CheeseMashiro/UniXNU-peridot)

<div v-pre>

Unified Xiaomi Poco F6 / Redmi Turbo 3 \(peridot, SM8635\) UniXNU repository supporting iOS 27.0.1 \(24A446\) V57AP native 16 KiB mainline \(Phase 1-3C-16 verified: BT/spatial audio, full 10 GiB RAM, 4K60 H.264/HEVC/VP9 &amp; AV1 8/10-bit HW decode, 512-frame speaker, 92.26 MiB boot\_a verified\) plus D17AP 16 KiB and 4 KiB legacy targets.

Source record: [porting.toml](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/porting.toml), `64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9`.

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
| [cellular](#cellular) | `device-verified` |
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

- board.toml sets \[package\].unixnu = '.' and \[package\].boot\_partition\_bytes = 100663296 \(96 MiB\), with \[payload\].size\_mib = 136 and initrd 0xA8000000-0xB0800000 for temporary fastboot boot bring-up \(addon-free boot\_a image uses size\_mib = 90 / 0xADA00000\).
- board.toml \[payload\].kernel\_args stays at 980/1000 bytes including peridot-island-top=0, peridot-corner-r=0, sheng-vsync=120, peridot-panel-hz=120, bt-transport-override=7 before 6, vm\_compression\_limit=163840, peridot-audio=1, and peridot-bt-hal=1 \(armcpu-edge=1 lives in BootWatchdogPolicy.c PE\_builtin\_boot\_args\).
- profiles/os/ios-27.0.1-24A446-v57ap/profile.toml and proprietary-files.txt pin Cryptex1,AppOS \(043-69297-793.dmg\) and Cryptex1,AppTrustCache SHA-256 digests without storing proprietary blobs in Git.

### Procedure {#configuration-procedure}

- Copy local.toml.example to gitignored local.toml and set local Mu-Silicium and IPSW paths.
- Run python3 -B scripts/pre-push-check.py to validate TOML profiles, defconfigs, patch series, DTS, hygiene, and porting.toml.
- Select targets via scripts/package.sh --os &lt;profile&gt; --page-size &lt;16k\|4k&gt; --dry-run.

### Development findings {#configuration-findings}

- ios-27.0.1-24A446 uses configs/ipados.config while ios-27.0.1-24A446-v57ap uses configs/ios.config with differing CONFIG\_XNU\_NATIVE\_CS\_HASH\_CACHE settings; declaring flags per defconfig avoids cross-profile conflicts.
- Expanding the temporary fastboot initrd window to 124 MiB \(0xA8000000-0xAFC00000\) fits the 32.02 MiB Cryptex1,AppOS NGPU addon cleanly inside peridot's 256 MiB 0xA8000000-0xB8000000 RAM region.

### Completion criteria {#configuration-completion}

- All TOML manifests, both OS profiles, and all three target defconfigs parse cleanly under pre-push-check.py.
- Zero proprietary binaries, locally compiled objects, build\_f\*.py scripts, or .f\*bak files exist in the repository.

### Current limits {#configuration-limits}

- External Apple IPSW and Qualcomm firmware inputs remain out-of-tree and are listed declaratively in proprietary-files.txt.
- Full end-to-end release image generation requires a local Mu-Silicium checkout and decrypted IPSW images.

### Next action {#configuration-next_action}

- Keep board.toml, configs/\*, and profiles/os/\* synchronized across future Phase 3D changes.

### Evidence {#configuration-evidence}

- `host`: [board.toml \(980/1000 B, 14 text\_fixups\), 2 OS profiles, 3 defconfigs, and zero-binary hygiene passed.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/host-verification.json)
  Command: <code>python3 -B scripts/pre-push-check.py</code>. Revision: `d940b536aeb6ecb3d437fa292c1ff2e6996d0346`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- External Project-Silicium/Mu-Silicium checkout \(30cadfb\) for SM8635 peridot UEFI firmware.
- DarwinBootPkg payload loader aligned to 16 KiB boundaries with BLOCK\_SIZE = SIZE\_32MB.

### Configuration {#firmware-configuration}

- boot\_a/boot\_b hardware partition limit is 96.00 MiB \(100663296 bytes\); &gt;96 MiB bring-up images are restricted strictly to fastboot boot.
- package/BootWatchdogPolicy.c enables com.apple.dasd, appends armcpu-edge=1 to PE\_builtin\_boot\_args, removes siriactionsd/bluetoothd from lite\_jobs \(widgets &amp; Type-0 BT enabled\), and suppresses nearbyd/lskdd/centaurid/nfcd/gamed without suppressing aonsensed.

### Procedure {#firmware-procedure}

- Build or supply Mu-Silicium UEFI FD and pack FAT payload image containing kernel.macho, ADT, trustcache, VROOT, and NGPU addon.
- Boot bring-up images temporarily via fastboot boot after sliding to power off inside iOS.

### Development findings {#firmware-findings}

- Suppressing com.apple.aonsensed caused wifid to spin 115,076 XPC retry log lines in 95s; keeping aonsensed active while suppressing nearbyd/lskdd/centaurid/bluetoothd dropped wifid logs to 782 lines.
- DarwinBoot stages 1,206 NGPU entries \(including 1,155 Cryptex1,AppOS files and 34 AppTrustCache records in mod\[1\]\) with zero verification failures \(ADDON: stg=3 st=2 f=1206 wr=1155 sm=202 fl=0\).

### Completion criteria {#firmware-completion}

- DarwinBoot loads and hands off the V57AP 16 KiB kernel, ADT, 170-entry mod\[1\] trustcache, VROOT, and 1,206-entry NGPU addon cleanly on real hardware.

### Current limits {#firmware-limits}

- The 138.26 MiB bring-up image \(with gpuaddon\) is temporary fastboot boot only; the addon-free 92.26 MiB p3c16 boot\_a image passed pre-flash FULL \(20261231-112600-583\), first boot, AV1 playback, slide-to-power-off, and unplugged cold boot \(with 2 pre-UEFI-menu boot-log resets before the 3rd boot succeeded; Image.gz-dtb byte-identical to Phase 3C-15\).

### Next action {#firmware-next_action}

- Observe intermittent pre-UEFI-menu boot-log reset frequency across additional unplugged cold-boot cycles.

### Evidence {#firmware-evidence}

- `device`: [ADDON\(stg=3 st=2 f=-1 wr=0 sm=202 fl=0 er=442\), PERIDOT\_F339\_SLOT\_OK: boot\_a rc=2, peridot-wk-gpu all 0, and 175-entry mod\[1\] trustcache verified on hardware.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>fastboot boot f531-16k-v57ap-p3c16-flashable-boot-92m.img (capture 20261231-112600-583)</code>. Revision: `d940b536aeb6ecb3d437fa292c1ff2e6996d0346`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- Qualcomm SM8635 \(Cliffs\) 8-core ARMv9 topology \(3x Cortex-A520 E-cores + 4x Cortex-A720 + 1x Cortex-X4 P-cores\) via ArmDTPlatform and ArmCpu.
- SM8550/SM8635 shared device tree include sm8550.dtsi from UniXNU-sm8550-common.

### Configuration {#cpu-configuration}

- dts/peridot.dts tags cpu0..2 with unixnu,cluster-type = 'E' and cpu3..7 with unixnu,cluster-type = 'P'.
- patches/xnu/peridot-phase3c-vfs-vmm-amp-edge.patch enables \_\_ARM\_AMP\_\_=1 in BCM2837.h \(preserving XNU\_ARM64\_16K\_PAGES\) and activates Edge clutch P-cluster preference under armcpu-edge=1.

### Procedure {#cpu-procedure}

- Compile dts/peridot.dts with dtc -@ -i &lt;sm8550/dts&gt; and emit ADT /cpus/cpuN/cluster-type properties.
- Apply all 86 V57AP or 84 D17AP XNU patches on xnu-12377.121.6 \(ac9718fb1af6\).
- Verify 8/8 cores, AMP Edge scheduling, and 16 KiB translation granule via PROBE16K-f528 over USB serial.

### Development findings {#cpu-findings}

- Without unixnu,cluster-type in dts/peridot.dts, enabling \_\_ARM\_AMP\_\_=1 stalls early boot at the yellow progress bar because topology clusters lack E/P classification.
- With \_\_ARM\_AMP\_\_=1, armcpu-edge=1, and E/P cluster tags active, interactive threads schedule onto A720/X4 P-cores while background buckets remain on A520 E-cores.

### Completion criteria {#cpu-completion}

- All 8 cores run online at native 16 KiB \(curTG0=16K curTG1=16K\) with AMP Edge scheduling active and zero SMP panics.

### Current limits {#cpu-limits}

- Deep idle PSCI CPU-off \(psciOff=0\) remains disabled while sleep-disabled=1 is set during bring-up.

### Next action {#cpu-next_action}

- Evaluate UniXNU-fuxi fuxi-psci-idle.patch for deep idle CPU power states once userspace Bluetooth and widget fixes land.

### Evidence {#cpu-evidence}

- `device`: [PROBE16K-f528: cores=8/8 curTG0=16K curTG1=16K PASS with \_\_ARM\_AMP\_\_=1 and armcpu-edge=1.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>PROBE16K-f528 AMP Edge verification (capture 20261229-075838-065)</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.
- `host`: [86/86 V57AP and 84/84 D17AP patches apply cleanly; dts/peridot.dts compiles cleanly.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/host-verification.json)
  Command: <code>git apply &lt;86 V57AP / 84 D17AP patches&gt; &amp;&amp; dtc dts/peridot.dts</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.

## Memory and DMA {#memory}

`device-verified`

Components: `SoftwareAES`.

### Hardware and dependencies {#memory-inputs}

- V57AP \(24A446\) dyld shared cache requiring an 8 GiB ARM64 shared region window.
- 14 /chosen/text-fixups entries declared in board.toml \[payload\].text\_fixups.

### Configuration {#memory-configuration}

- patches/xnu/peridot-v57ap-shared-region-8g.patch sets SHARED\_REGION\_SIZE\_ARM64 = 0x200000000ULL inside ios-27.0.1-24A446-v57ap only \(D17AP stays 6 GiB\).
- patches/xnu/peridot-phase3c-vfs-vmm-amp-edge.patch adds Preferences to native\_vmm\_hide\_default; patches/xnu/fuxi-window-memory-excluded-ranges.patch plus vm\_compression\_limit=163840 expose full 10 GiB physical RAM \(sane=9994..10030 MiB\).

### Procedure {#memory-procedure}

- Apply peridot-v57ap-shared-region-8g.patch from the V57AP OS profile series.
- Apply peridot-v57ap-vm-fault-text-fixup.patch and peridot-phase3c-vfs-vmm-amp-edge.patch in patches/xnu/series.

### Development findings {#memory-findings}

- Calling cs\_text\_fixup\_page\(\) on the f75 vm\_fault CS-bypass early-return path enables all 14 /chosen/text-fixups \(tf\_parsed=14, total=11 applied\), eliminating SpringBoard crashes with 0 CS\_KILLED.
- Hiding kern.hv\_vmm\_present for Preferences and fixing dasd VMM gating allows Settings to resume repeatedly from background without blank white screens.

### Completion criteria {#memory-completion}

- V57AP dyld shared cache maps cleanly, SpringBoard and Settings run with 0 CS\_KILLED crashes, and 0 panics occur.

### Current limits {#memory-limits}

- Home screen widgets were resolved by removing com.apple.siriactionsd from lite\_jobs in Phase 3C-7; full 10 GiB physical RAM is active with vm\_compression\_limit=163840.

### Next action {#memory-next_action}

- Monitor memory pressure and compressor headroom under sustained 4K60 video and multitasking workloads.

### Evidence {#memory-evidence}

- `device`: [SpringBoard and Settings run cleanly with 0 CS\_KILLED and 0 panics.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3C-6 runtime verification (capture 20261229-075838-065)</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.
- `host`: [88/88 V57AP and 86/86 D17AP patches applied cleanly with 0 B diff on all 6 modified V57AP XNU files.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/host-verification.json)
  Command: <code>git apply &lt;86 V57AP patches&gt; on xnu-12377.121.6</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `VirtioMmioBlock`, `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- Signed OS \(043-70219-666.dmg\), SystemOS \(043-69319-711.dmg\), and Cryptex1,AppOS \(043-69297-793.dmg\) inputs for 24A446 V57AP.
- 128 GiB persistent OwnerData store backed by SM8635 UFS userdata via ShengUfs.

### Configuration {#storage-configuration}

- kernel\_args enables native-source-storage=1, native-ufs-root=1, sheng-data-persist=2, sheng-staged-apps=1, owner-staged-apps=1, and -apfs\_shared\_datavolume.
- bsd/vfs/kpi\_vfs.c VNOP\_CREATE emulates va\_dataprotect\_class via native\_dataprotect\_setattr so APFS apfs\_vnop\_create never rejects class 32 with EINVAL.

### Procedure {#storage-procedure}

- Authenticate Rave24A446.V57OS and V57SystemCryptex via VerifiedRoot and union-mount /private/var/ngpu/preboot onto /private/preboot.
- Stage Cryptex1,AppOS files under preboot/Cryptexes/App/\* so /System/Cryptexes/App symlinks \(such as MobileSafariSettings.bundle\) resolve cleanly.

### Development findings {#storage-findings}

- APFS apfs\_is\_valid\_class rejects protection class 32 during VNOP\_CREATE when hardware AKS SEP wrapping is absent, breaking cfprefsd preference writes for Settings and Safari until VNOP\_CREATE clears and emulates va\_dataprotect\_class.
- Staging all 1,155 V57AP Cryptex1,AppOS files under preboot/Cryptexes/App/\* + 34 AppTrustCache CDHashes resolves /System/Library/PreferenceBundles/MobileSafariSettings.bundle and fixes Settings -&gt; Apps -&gt; Safari.

### Completion criteria {#storage-completion}

- V57AP OS, SystemOS, and Cryptex1,AppOS views mount cleanly with persistent 128 GiB OwnerData and working cfprefsd preference writes.

### Current limits {#storage-limits}

- Automated clean-checkout userdata and NGPU generation requires local decrypted IPSW DMGs.

### Next action {#storage-next_action}

- Evaluate mounting Cryptex1,AppOS directly as a read-only UFS/APFS window so boot initrd shrinks below 96 MiB.

### Evidence {#storage-evidence}

- `device`: [ADDON wr=1155 fl=0; Settings -&gt; Apps -&gt; Safari loads and saves 120 Hz preference cleanly.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3C-6 Cryptex1,App &amp; APFS dataprotect verification (capture 20261229-075838-065)</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Xiaomi N16T 1220x2712 AMOLED DSC video-mode panel with hardware DFPS support.
- NativeLegacyDisplay GOP framebuffer bridge with 3-buffer DPU\_DB async early-retire copy path.

### Configuration {#display-configuration}

- kernel\_args configures offline-legacy-register=1, offline-legacy-gop=1, offline-legacy-unit-scale=3, sheng-vsync=120, sheng-vsync-fixed=1, peridot-panel-hz=120, peridot-island-top=0, peridot-corner-r=0, and peridot-fb-wc=1.
- NativeLegacyDisplay.cpp enables peridot-async-early-retire by default when 3-buffer DPU\_DB double-buffering is active, preserving \(\_\_DATA, \_\_data\) &lt;= 16 B.

### Procedure {#display-procedure}

- Boot with V57AP native Dynamic Island ADT \(artwork-device-subtype=2622\) and verify DISP\_DFPS and DISP\_ASYNC counters.
- Enable Safari 120 Hz in Settings -&gt; Apps -&gt; Safari and confirm high-frame-rate rendering.

### Development findings {#display-findings}

- Retiring swap submissions asynchronously once the 3-buffer DPU\_DB slot is latched \(DISP\_ASYNC: early=1147/1147\) unblocks CoreAnimation commit pacing at 120 Hz.
- Hardware DFPS locks at 120 Hz \(vt=5568-&gt;2784, hz=59.9-&gt;117.5, err=0x0\) and Safari 120 Hz enables cleanly once MobileSafariSettings.bundle is present.

### Completion criteria {#display-completion}

- Stable 120 Hz display output with async 3-buffer swap retirement, native Dynamic Island layout, and Safari 120 Hz enabled.

### Current limits {#display-limits}

- Screen rotation still exhibits a brief half-screen transition frame before settling \(Phase 3D\).

### Next action {#display-next_action}

- Diagnose orientation-change half-frame swap timing in Phase 3D without changing class NativeLegacyDisplay ABI layout.

### Evidence {#display-evidence}

- `device`: [DISP\_DFPS hz=59.9-&gt;117.5 err=0x0, DISP\_ASYNC early=1147/1147, and Safari 120 Hz enabled.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3C-6 display &amp; Safari 120 Hz test (capture 20261229-075838-065)</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.

## Input {#input}

`device-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Goodix Berlin SPI touch controller behind QcomGeniSpi and HID input bridge.

### Configuration {#input-configuration}

- kernel\_args sets peridot-touch=4, offline-hid-input=1, offline-hid-home=1, and offline-key-events=1.

### Procedure {#input-procedure}

- Build GoodixBerlin touch probe and PeridotHidInput driver into the kernel archive.
- Verify touch gestures, home gesture, Settings navigation, and Safari scrolling on hardware.

### Development findings {#input-findings}

- Multi-touch, home bar, keyboard typing with click audio, Settings navigation, and 120 Hz Safari scrolling operate normally on V57AP 16 KiB.

### Completion criteria {#input-completion}

- Responsive touch and hardware key input across SpringBoard, Settings, and Safari.

### Current limits {#input-limits}

- None blocking bring-up.

### Next action {#input-next_action}

- Keep touch input regression-checked across Phase 3D updates.

### Evidence {#input-evidence}

- `device`: [Touch navigation, Settings -&gt; Apps -&gt; Safari toggles, and keyboard clicks verified on device.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3A-3C-6 interactive touch test (captures 181037-812, 20261229-075838-065)</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.

## GPU {#gpu}

`device-verified`

Components: `AirNir`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 735 \(SM8635 Cliffs, 0x43030B00, gen7\_11\_0\) and Qualcomm Iris VPU33 hardware video decoder under 16 KiB CPU XNU.
- NativeAdrenoMetal userland plugin with persistent /private/var/ngpu/air-cache shader cache.

### Configuration {#gpu-configuration}

- NativeAdrenoPublish.cpp and PeridotGpuProbe.cpp close the IRQ sleep lost-wakeup race via peridot\_gpu\_irq\_seq\_snap\(\) + peridot\_gpu\_idle\_wait\(\).
- PeridotIris.cpp and PeridotIrisAbi.h support H.264/HEVC/VP9/AV1 8/10-bit 4K decode \(3 GiB SMMU, pageable DMA, pixel-stride P010, DECODE\_ORDER\_OUTPUT, NO\_OUTPUT, DROP\_RESEED fix, 3-tier PLL0 1656 MHz / MVS0 552 MHz clock ladder, no per-frame dc civac; AV1 kHfiBufHostCbNonSecurePixel=0x2000, OP\_POINT=0, DRAP\_CONFIG=0, persist=0x1c7800, initComvCap 15/16 -&gt; reusedInt=1\). kits/peridot/tools/PeridotVideoFixEarly.c provides a libSystem-only tail-branch VTCopyAV1DecoderCapabilitiesDictionary &amp; VTIsHardwareDecodeSupported early hook; external NativeMetal \(peridot-a735\) carries the PeridotVideoFix.mm AV1/VP9 shells and GPU XR10 fast path.

### Procedure {#gpu-procedure}

- Verify GPU\_IRQ sleep/timeout counters, AIR\_CACHE persistent pipeline hits, and YouTube VP9/AV1 hardware video playback on device.
- Cross-compile PeridotIris.cpp, PeridotGpuProbe.cpp, and NativeAdrenoPublish.cpp and verify \(\_\_DATA, \_\_data\) ABI gates.

### Development findings {#gpu-findings}

- Snapshotting GPU IRQ sequence before releasing the ring lock eliminated 2-10 ms polling timeouts \(GPU\_IRQ: sleep=1879 tmo=0\), and enabling /private/var/ngpu/air-cache on iOS persisted 235/420 compiled pipelines across reboots \(AIR\_CACHE: stage=4 st=0 pin=1 ng=235/420\).
- Calling flushSfrAndDebug inside Iris ISR triggered a serial\_console.c:175 interrupt-disabled panic; deferring SFR logging to thread context and reseeding the cached IDR NALU after HFI\_CMD\_DRAIN eliminated both the panic and the multi-second grey startup flash in Safari H.264 video.
- Phase 3C-16 Build \#6 verified YouTube 1080p/1440p/4K AV1 &amp; VP9 smooth \(VP9 1440p sub=1055/1055 reusedInt=1, AV1 1080p sub=339/339 reusedInt=1, AV1 720p reusedInt=1, IRIS-f393 stg=10 err=0 fsr=0/0 hw=1878, HALS\_Overload=0, AMFI\_reject=0\). UniXNU Bench AV1 SW was traced to upstream PiPiGaui/UniXNU-Bench frontend/js/detector.js requesting av01.0.08M.08 \(Level 4.0, maxFramerate=30.0\) at 60 fps and falling back to hardcoded 'sw'.

### Completion criteria {#gpu-completion}

- Metal 36/36 suite, persistent shader cache, zero-timeout GPU IRQ wakeup \(FULL\), and H.264/HEVC/VP9/AV1 hardware video decode verified on hardware.

### Current limits {#gpu-limits}

- Long-running LIVE GPU\_IRQ tmo observations, optional dedicated 10-bit AV1 and 3840x2160 AV1 UC open OK captures, and committing PeridotVideoFix.mm locally in external NativeMetal remain open.

### Next action {#gpu-next_action}

- Capture optional 10-bit AV1 / 3840x2160 AV1 UC open OK logs and investigate long-running LIVE GPU\_IRQ tmo.

### Evidence {#gpu-evidence}

- `device`: [Metal 36/36, H.264/HEVC/VP9 HW, AV1 HW verified on YouTube \(reusedInt=1, VP9 1440p 1055/1055, AV1 1080p 339/339, IRIS-f393 stg=10 err=0 fsr=0/0 hw=1878\).](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3C-16 Build #6 YouTube AV1/VP9 &amp; Bench test (captures 20261231-090226-211, 090557-227, 090727-187)</code>. Revision: `d940b536aeb6ecb3d437fa292c1ff2e6996d0346`.
- `host`: [PeridotIris.o \(\_\_DATA,\_\_data\)==0 B; source parity 0 B diff across PeridotIris.cpp, PeridotIrisAbi.h, PeridotVideoFixEarly.c.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/host-verification.json)
  Command: <code>otool -l __DATA,__data audit on PeridotIris.o</code>. Revision: `d940b536aeb6ecb3d437fa292c1ff2e6996d0346`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- SM8635 WPSS Wi-Fi and Bluetooth subsystem.

### Configuration {#network-configuration}

- kernel\_args sets peridot-wpss=3, bt-transport-override=7 before 6, and peridot-bt-hal=1 \(bt\_pcie\_srs=1 removed\); kern\_exec.c mounts external QcaBTType0.dylib and patched V57AP Type-0 bluetoothd \(supportsFeature\(1\) 4-byte nop for spatial audio\) via MNT\_UNION overlays.

### Procedure {#network-procedure}

- Boot V57AP 16 KiB and verify Wi-Fi browsing, Safari video streaming, and wifid log stability.

### Development findings {#network-findings}

- Wi-Fi connects and streams Safari web video reliably on V57AP 16 KiB while wifid log volume dropped from 115,076 lines to 782 lines after keeping aonsensed active and suppressing nearbyd/bluetoothd crash loops.

### Completion criteria {#network-completion}

- Stable Wi-Fi connectivity and low background daemon overhead verified on V57AP 16 KiB.

### Current limits {#network-limits}

- AirPods Pro 3 pairing, ACL, A2DP audio, ANC/Transparency, spatial audio, and head tracking are device-verified; HFP stereo/spatial features \(8/11\) remain intentionally disabled.

### Next action {#network-next_action}

- Keep Wi-Fi scan cancellation and Type-0 Bluetooth/spatial audio regression-tested across Phase 3C-16 changes.

### Evidence {#network-evidence}

- `device`: [Wi-Fi scan-cancel speedup active; BT-f334 stg=6 err=0, AirPods Pro 3 spatial audio &amp; head tracking verified \(captures 20261229-200456-447, 20261230-233606-349\).](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3C-6 Wi-Fi &amp; daemon stability capture (20261229-075838-065)</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.

## cellular {#cellular}

`device-verified`

### Hardware and dependencies {#cellular-inputs}

- V57AP \(24A446\) mav25 dual-SIM modem contract \(chip-id=2044129, imeisv=13, num-sim-slots=2, /chosen/coachz-baseband=1\) and SM8635 MPSS QRTR/IPA data path.
- D17AP \(24A446\) mav21 runtime fallback for legacy 16 KiB and 4 KiB targets.

### Configuration {#cellular-configuration}

- PeridotBaseband.cpp detects /product/unique-model at runtime \(V57AP -&gt; mav25, D17AP -&gt; mav21\), defers AppleBaseband::registerService\(\) to peridot\_baseband\_publish\_pci\(\) for atomic F429 publication, and selects +0x8 struct thread offsets under \_\_ARM\_AMP\_\_.
- PeridotMpss.cpp lowers the ICCID cache readiness threshold from agxOp &gt;= 5 to agxOp &gt;= 2 while keeping \(\_\_DATA, \_\_data\) == 0 B.

### Procedure {#cellular-procedure}

- Publish AppleBaseband, ApplePPM, AppleBasebandPCIControl, and qmux1/qmux2 atomically at F429 and nudge any early CommCenter or abm-helper via SIGTERM.
- Verify China Telecom SIM registration, cellular IP assignment, mobile web browsing, and absence of boot Cellular Issue alerts on hardware.

### Development findings {#cellular-findings}

- Deferring AppleBaseband::registerService\(\) until PCIControl and qmux1/2 are ready \(with earlyCcPid/earlyAbmPid SIGTERM nudges\) and checking cached ICCID at agxOp &gt;= 2 eliminated the boot Cellular Issue notification banner.
- Hardware capture 20261229-075838-065 and user SIM testing confirmed China Telecom mobile data online \(MPSS-f459: stg=14 plmn=460-11 ip=10.22.32.45 dds=1\) with 0 baseband panics under \_\_ARM\_AMP\_\_=1.

### Completion criteria {#cellular-completion}

- SIM detection, China Telecom network registration \(460-11\), cellular internet data, and clean boot without Cellular Issue alerts verified on V57AP 16 KiB hardware.

### Current limits {#cellular-limits}

- VoNR / IMS voice call path verification remains open for future cellular testing.

### Next action {#cellular-next_action}

- Keep dual-SIM data stable and evaluate VoNR/IMS audio path once Phase 3D UI items complete.

### Evidence {#cellular-evidence}

- `device`: [MPSS-f459: stg=14 plmn=460-11 ip=10.22.32.45 dds=1; cellular browsing verified and boot alert gone.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3B-3C-6 China Telecom cellular capture (20261229-075838-065)</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.
- `host`: [PASS: \(\_\_DATA, \_\_data\) == 0 B and AMP/non-AMP thread offsets verified in disassembly.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/host-verification.json)
  Command: <code>cross-clang PeridotBaseband.cpp PeridotMpss.cpp (-D__ARM_AMP__=1 &amp; -U__ARM_AMP__)</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- SM8635 ADSP AudioReach stack with AW88261 speaker amplifiers and V57AP AID8023 AcousticID.
- Native 16 KiB PeridotAudio.driver built from kits/peridot/hal/PeridotAudioPlugIn.c \(no compiled Mach-O committed\).

### Configuration {#audio-configuration}

- kernel\_args sets peridot-adsp=2 and peridot-audio=1.
- PeridotAudio.cpp computes sharedPageBytes / vm\_map\_page\_size dynamically to support both 4 KiB and 16 KiB page sizes.
- PeridotAudioPlugIn.c raises BuiltIn Speaker \(kObjDevice\) minimum BufferFrameSize from 256 to 512 frames \(10.67 ms\), leaving Receiver and Mic at 256 frames to eliminate HALS\_OverloadMessage pops during 4K60 VP9 playback.

### Procedure {#audio-procedure}

- Bundle freshly compiled native 16 KiB PeridotAudio.driver into the clean V57AP NGPU addon.
- Verify speaker playback, web video audio, and keyboard click audio on hardware.

### Development findings {#audio-findings}

- Phase 3C-12/3C-13 verified AirPods Pro 3 A2DP, ANC/Transparency, spatial audio, and head tracking via out-of-tree BTAudioHALPlugin.driver; Phase 3C-15 Build \#13 raised BuiltIn Speaker buffer to 512 frames \(DO\_IO\#0..4 frames=512, HALS\_Overload=0 at TSENS soc=69.6C, AUDDSP er=0\).
- All historical Mach-O binaries and extracted BTAudioHALPlugin.driver remain excluded from kits/peridot/hal/, retaining only pure C/plist source files.

### Completion criteria {#audio-completion}

- Speaker output and keyboard click sounds operate cleanly on V57AP native 16 KiB.

### Current limits {#audio-limits}

- AirPods Pro 3 Bluetooth audio and spatial audio work; HFP stereo/spatial features \(8/11\) remain intentionally disabled and Receiver/Mic stay at 256 frames.

### Next action {#audio-next_action}

- Keep 512-frame BuiltIn Speaker buffer and AirPods Pro 3 BTAudioHALPlugin regression-tested across Phase 3D changes.

### Evidence {#audio-evidence}

- `device`: [DO\_IO\#0..4 frames=512, HALS\_Overload=0, AUDDSP er=0, clean AV1/VP9 speaker audio.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3C-16 92.26 MiB pre-flash audio verification (20261231-112600-583)</code>. Revision: `d940b536aeb6ecb3d437fa292c1ff2e6996d0346`.

## Power {#power}

`device-verified`

Components: `AppleKeyStoreState`.

### Hardware and dependencies {#power-inputs}

- SM8635 battery manager, TSENS thermal sensors \(35/35\), EPSS CPU/L3 DVFS domains, backlight, QSH sensors, and AppleKeyStoreState.

### Configuration {#power-configuration}

- kernel\_args sets peridot-battery=1, peridot-backlight=1, sheng-aks=1, sheng-no-lc=1, and sheng-disable-watchdogd=1.
- PeridotGpuProbe.cpp applies a thermal-capped 450 ms input boost across A520/A720/X4 clusters + L3 \(1.21 GHz\) with 50 ms active burst polling.

### Procedure {#power-procedure}

- Verify battery/power/thermal telemetry during V57AP captures after daemon storm suppression and AMP Edge scheduling.

### Development findings {#power-findings}

- Eliminating the wifid/bluetoothd/nearbyd XPC storm and enabling AMP Edge dropped post-boot SoC temperature from 73.2C \(-5600 mW\) in Phase 3A down to 39.8C \(BATT\_PWR = -794 mW\) in Phase 3C-6 capture 20261229-075838-065.
- Thermal-capped 3-cluster + L3 touch boost raises responsiveness during unlock and app launches while respecting PeridotThermal caps.

### Completion criteria {#power-completion}

- Cool steady-state thermals \(soc=39.8C, -794 mW\), battery reporting, backlight control, sensors, and AKS persistence verified on device.

### Current limits {#power-limits}

- System standby / deep PSCI CPU-off remains disabled \(sleep-disabled=1\) during bring-up.

### Next action {#power-next_action}

- Evaluate deep idle PSCI CPU-off once Phase 3D userspace items settle.

### Evidence {#power-evidence}

- `device`: [TSENS soc=39.8C and BATT\_PWR=-794mW steady state verified on device.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>V57AP Phase 3C-6 thermal &amp; power telemetry (capture 20261229-075838-065)</code>. Revision: `26d9f0093bad0cdbeb2189decf2df43cc0b8bf12`.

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

- Run python3 -B scripts/pre-push-check.py and porting-record.py check --device . --base &lt;base&gt; before pushing.
- Run two independent deep zero-binary audits across working tree, git index, and git object store.

### Development findings {#packaging-findings}

- All Phase 3B-3C-6 kernel, driver, kit, DTS, and declarative config updates package cleanly as pure source with zero compiled or precompiled binaries.

### Completion criteria {#packaging-completion}

- pre-push-check.py, all 3 package.sh dry-run targets, porting-record diff coverage, and double deep zero-binary audits pass cleanly.

### Current limits {#packaging-limits}

- CI runs validation/preflight only because Apple IPSW and proprietary firmware cannot be redistributed in GitHub.

### Next action {#packaging-next_action}

- Keep pre-push-check.py and double zero-binary audits mandatory before every GitHub push.

### Evidence {#packaging-evidence}

- `host`: [ALL PRE-PUSH CHECKS PASSED \(980/1000 B args, 26 patch entries, 3-target package.sh dry-run, DTC, and magic-byte zero-binary scan\).](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/host-verification.json)
  Command: <code>python3 -B scripts/pre-push-check.py</code>. Revision: `d940b536aeb6ecb3d437fa292c1ff2e6996d0346`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- PeridotUsbSerial USB CDC console with status, power, audio, BLE, sensor, GPU\_IRQ, DISP\_ASYNC, AIR\_CACHE, MPSS, and PROBE16K-f528 telemetry.
- Structured milestone and host verification evidence under evidence/.

### Configuration {#diagnostics-configuration}

- kernel\_args sets peridot-usb=2 and boot-progress=2; PeridotUsbSerial.o keeps \(\_\_DATA, \_\_data\) &lt;= 8 B.

### Procedure {#diagnostics-procedure}

- Capture serial diagnostics and os\_log windows over USB CDC during bring-up boots.
- Record concise structured summaries in evidence/ without committing raw multi-megabyte logs or local binaries.

### Development findings {#diagnostics-findings}

- Capture 20261229-075838-065 verified ADDON \(1,206 files\), PROBE16K-f528 \(8/8 16K\), GPU\_IRQ \(tmo=0\), AIR\_CACHE \(ng=235/420\), DISP\_ASYNC \(1147/1147\), DISP\_DFPS \(117.5 Hz\), MPSS-f459 \(460-11, 10.22.32.45\), and quiet Iris HFI logging over USB CDC.

### Completion criteria {#diagnostics-completion}

- Reproducible serial telemetry and Phase 1 through Phase 3C-6 structured evidence committed under evidence/.

### Current limits {#diagnostics-limits}

- Raw os\_log dumps remain local and are decoded out-of-tree against the decrypted V57AP SystemOS DMG.

### Next action {#diagnostics-next_action}

- Capture optional 10-bit AV1 / 3840x2160 AV1 UC open OK logs and monitor cold-boot UEFI stability.

### Evidence {#diagnostics-evidence}

- `device`: [ADDON f=-1 wr=0 \(92m\) / f=1217 \(138m\), PROBE16K 8/8, MEM sane=10030MiB, DO\_IO frames=512, HALS\_Overload=0, IRIS-f393 AV1/VP9 hw=1878 fsr=0/0 reusedInt=1, DISP\_DFPS 117.5 Hz, MPSS 460-11 verified.](https://github.com/CheeseMashiro/UniXNU-peridot/blob/64a7c25b0e10c1e2ebfc40cf98a714e42b40dba9/evidence/peridot-milestones.json)
  Command: <code>USB CDC serial capture (20261231-090727-187, 20261231-112600-583)</code>. Revision: `d940b536aeb6ecb3d437fa292c1ff2e6996d0346`.

</div>
