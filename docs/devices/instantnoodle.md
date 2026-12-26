# OnePlus 8 \(instantnoodle / IN2010, SM8250 kona, Adreno 650, QCA6390 Wi-Fi/BT, 1080x2400 panel, A/B slots\): UniXNU with the self-built Kebab kernel patch stack o

[HansLake18/oneplus8-ios16](https://github.com/HansLake18/oneplus8-ios16)

<div v-pre>

OnePlus 8 \(instantnoodle / IN2010, SM8250 kona, Adreno 650, QCA6390, 1080x2400, A/B slots\) running UniXNU with the self-built Kebab kernel patch stack and iOS 16.7.16 \(20H392, iPhone10,3 donor\). Metadata converted to UniXNU format 2 on 2026-12-27; the build still uses this repository's own flow \(scripts/build-inst.sh\) until the stock unixnu CLI profile and SoC feed are wired in.

Source record: [porting.toml](https://github.com/HansLake18/oneplus8-ios16/blob/7ca30c9d22b3d52b7aca204bcdf06bf67c1ee61d/porting.toml), `7ca30c9d22b3d52b7aca204bcdf06bf67c1ee61d`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `implemented` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [Network](#network) | `device-verified` |
| [cellular](#cellular) | `not-applicable` |
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `implemented` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#configuration-inputs}

- SoC SM8250 \(kona\), OS profile ios-16.7.16-20H392 in this repository's naming, iPhone10,3 \(d22ap\) donor identity, 8+128 GB A/B unit.

### Configuration {#configuration-configuration}

- board.toml schema\_version 2 with board.name instantnoodle, soc SM8250, soc\_source sm8250, os\_profile ios-16.7.16-20H392, kit instantnoodle.
- feeds.toml pins the shared SM8250 SoC feed FFT-infra/UniXNU-sm8250-common commit 166235ec2480ff0992627b7aafa15c65ce6b4efa.
- configs/instantnoodle\_defconfig is a functional mapping only; runtime boot arguments live in ios16/out/unixnu.toml \(documented in docs/STATUS-2026-12-27.md\).

### Procedure {#configuration-procedure}

- python3 scripts/porting-record.py check --device &lt;this repo&gt;
- Local builds: BUILD\_JOBS=4 sh tools/build-inst.sh &lt;N&gt;

### Development findings {#configuration-findings}

- Stock UniXNU OS profiles cover iPadOS 17.7.11/26.5.2/27.0.1 and macOS 27.3 only; iOS 16.7.16 \(iPhone10,3\) is a board-local profile on this line.
- The working kernel is xnu-8796.141.3 at ios16/xnu with the Kebab patch stack, not the stock UniXNU tree, so patch\_series is a placeholder pending migration.

### Completion criteria {#configuration-completion}

- porting-record.py check reports all structured areas for instantnoodle.
- unixnu defconfig/status resolves the device once the iOS 16.7.16 profile and local overrides are provided.

### Current limits {#configuration-limits}

- unixnu.lock is not generated yet \(requires a full unixnu fetch against the stock tree\).
- board.toml omits \[ipsw\] url/chip\_id/board\_id and \[firmware\] until verified from BuildManifest.plist and the UEFI checkout.

### Next action {#configuration-next_action}

- Run unixnu fetch/status with local overrides for ios16/xnu and generate unixnu.lock, or record the decision to keep the standalone build.

### Evidence {#configuration-evidence}

- `source`: [Current status, fixes and 900E bisection for the iOS 16.7.16 line.](https://github.com/HansLake18/oneplus8-ios16/blob/7ca30c9d22b3d52b7aca204bcdf06bf67c1ee61d/docs/STATUS-2026-12-27.md)
- `source`: [Build/packaging/diagnostic script inventory for this repository.](https://github.com/HansLake18/oneplus8-ios16/blob/7ca30c9d22b3d52b7aca204bcdf06bf67c1ee61d/scripts/README.md)

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- ColorOS 13.1.0.190CN01F.74 bootloader chain \(A/B slots\), Mu-Silicium style UEFI FV built by scripts/build-kebab-fv.sh, 20H392 donor kernelcache in donor20H392/.

### Configuration {#firmware-configuration}

- Boot chain: ABL loads boot\_a/boot\_b images built by scripts/build-inst.sh; UEFI hands off to UniXNU via the FAT32 payload containing prelink kernel, ios16/out/adt-instantnoodle.dtb and unixnu.toml.
- vbmeta verification disabled by tools/restore-ios-20261221.sh; ADT chip-id and unique-chip-id kept all zero.

### Procedure {#firmware-procedure}

- sh tools/restore-ios-20261221.sh \(one-click restore, A/B/C stages\)
- BUILD\_JOBS=4 sh tools/build-inst.sh &lt;N&gt;
- fastboot flash boot\_a ios16/out/boot-instantnoodle-inst&lt;N&gt;.img &amp;&amp; fastboot flash boot\_b ios16/out/boot-instantnoodle-inst&lt;N&gt;.img &amp;&amp; fastboot reboot

### Development findings {#firmware-findings}

- ABL executes self-built boot images on OnePlus A/B devices only with VB meta verification off; boot image size and DTB append format must match the OnePlus ABL expectations \(see working-experience records\).
- Writing a non-zero chip-id back into the ADT makes CoreAnimation surface creation fail.

### Completion criteria {#firmware-completion}

- UEFI boots UniXNU and the kernel reaches the iOS 16.7.16 desktop with the documented memory reservations.

### Current limits {#firmware-limits}

- Stock UniXNU firmware configuration \(DSC/FD, submodules, patches\) is not consumed yet; UEFI is built by this repository's own scripts.
- NativeUfs write path \(/private/var rw\) still pending.

### Next action {#firmware-next_action}

- Keep flashing inst1058 \(kebab\_swap\_nocopy=1, kebab\_gpu\_nohangcheck=1\) and capture a single 600 s serial log while pulling down Notification Center.

### Evidence {#firmware-evidence}

- `device`: [inst1008-inst1057 boot through UEFI to the iOS 16.7.16 desktop; inst1057 froze into 900E after Notification Center pull-down.](https://github.com/HansLake18/oneplus8-ios16-port/blob/main/docs/STATUS-2026-12-27.md)
  Command: <code>BUILD_JOBS=4 sh tools/build-inst.sh 1048 &amp;&amp; fastboot flash boot_a/boot_b &amp;&amp; fastboot reboot</code>. Revision: `f159366f34be9cf1dc27a994a6e34257af0357d0`.

## CPU and interrupts {#cpu}

`implemented`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8250 kona: 1x Cortex-A77 prime, 3x Cortex-A77 performance, 4x Cortex-A55 efficiency; GICv3; ARM generic timer; PSCI via SMC.

### Configuration {#cpu-configuration}

- dts/instantnoodle.dts declares cpu@0..700 \(MPIDR 0x0, 0x100..0x700\).
- CONFIG\_XNU\_ARM\_DT\_PLATFORM=y and CONFIG\_XNU\_ARMCPU=y in configs/instantnoodle\_defconfig.

### Procedure {#cpu-procedure}

- Serial boot log review from logs/serial-inst\*-boot\*.log; KSUB/KWAIT logs show userland threads running on the boot CPU.

### Development findings {#cpu-findings}

- Secondary CPU bring-up with the self-built Kebab path is sufficient for userspace and backboardd to run; per-core timer/IPI verification is not recorded yet.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Per-core bring-up evidence not collected; CPU affinity and frequency control not implemented.

### Next action {#cpu-next_action}

- Add a per-CPU online checkpoint to the serial log and record results for all 8 CPUs.

### Evidence {#cpu-evidence}

- `source`: [Boot/desktop verified on inst1008-inst1057.](https://github.com/HansLake18/oneplus8-ios16/blob/7ca30c9d22b3d52b7aca204bcdf06bf67c1ee61d/docs/STATUS-2026-12-27.md)

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- DRAM map from ios16/out/instantnoodle-live.dtb: 0x80000000+0x3bb00000, 0x180000000+0x100000000, 0xc0000000+0xc0000000; 4 KiB CPU pages on the arm64 iOS 16 line; SMMU streams for display, GPU, UFS.

### Configuration {#memory-configuration}

- dts/instantnoodle.dts memory@80000000 records the observed ranges.
- Kebab SMMU/IOMMU handling is compiled into ios16/xnu \(kebab\_\* drivers\); defconfig only maps ARM\_DT\_PLATFORM.

### Procedure {#memory-procedure}

- Review logs/serial-\*.log KEBAB MAP lines and boot memory handoff from UEFI.

### Development findings {#memory-findings}

- Memory handoff from UEFI works for display, GPU, UFS and USB DMA; SMMU mapping/unmapping during heavy GPU presentation remains a suspect in the 900E freeze \(docs/STATUS-2026-12-27.md\).

### Completion criteria {#memory-completion}

- All handoff regions are accounted for, translation operates cleanly and each DMA engine accesses its range with the documented cache policy.

### Current limits {#memory-limits}

- No shared ArmSmmu4K kit is used; SMMU ownership is inside the Kebab patch stack and not yet documented register by register.

### Next action {#memory-next_action}

- Record the reserved-memory carveouts and SMMU stream IDs in dts/instantnoodle.dts and test the 900E freeze with the SMMU map/unmap path isolated.

### Evidence {#memory-evidence}

- `source`: [900E bisection notes list SMMU map/unmap and CPU copy paths as current suspects.](https://github.com/HansLake18/oneplus8-ios16/blob/7ca30c9d22b3d52b7aca204bcdf06bf67c1ee61d/docs/STATUS-2026-12-27.md)

## Storage and root {#storage}

`device-verified`

### Hardware and dependencies {#storage-inputs}

- UFS 3.0 LUN 0 \(userdata on /dev/disk1s2\), GPT window first\_lba 0x3f13a8 last\_lba 0x1d197fa with 4096-byte LBAs; iOS 16.7.16 root image \(651f-root.img\) and flashable sparse userdata \(651f-wififix3.simg\).

### Configuration {#storage-configuration}

- \[userdata\] geometry in board.toml; ufsroot0/ufsrw=1/ufslimit=32/ufsmedia=1 boot arguments documented in docs/STATUS-2026-12-27.md.
- Runtime /usr/lib and /Applications remain EROFS; /private/var becomes the writable Data mount.

### Procedure {#storage-procedure}

- python3 scripts/mk\_sparse\_stream.py &lt;root.raw&gt; &lt;out.simg&gt; &lt;mount\_dir&gt;
- fastboot flash userdata ios16/rootfs/651f-wififix3.simg

### Development findings {#storage-findings}

- NativeUfs read path boots userdata into iOS 16.7.16 desktop; every /usr/lib and /Applications write from userland fails with EROFS \(expected\).
- NativeUfs write path is the last unfinished piece for a fully persistent /private/var rw.

### Completion criteria {#storage-completion}

- Reads: capacity, GPT and known blocks are correct; Root: the configured volume mounts and launchd starts; Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- NativeUfs write path \(/private/var rw\) pending.
- Stock ShengUfs/VirtioMmioBlock kits are not used.

### Next action {#storage-next_action}

- Finish NativeUfs write path and validate persistence across reboot.

### Evidence {#storage-evidence}

- `device`: [iOS 16.7.16 desktop boots from userdata on LUN 0; system time, torch, Wi-Fi and NTP verified.](https://github.com/HansLake18/oneplus8-ios16-port/blob/main/docs/STATUS-2026-12-27.md)
  Command: <code>fastboot flash userdata ios16/rootfs/651f-wififix3.simg &amp;&amp; fastboot flash boot_a/boot_b boot-instantnoodle-inst1048.img</code>. Revision: `f159366f34be9cf1dc27a994a6e34257af0357d0`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- 6.55-inch 1080x2400 AMOLED panel \(physical 1080x2400, logical 1125x2436@3x = 375x812 pt\), DSI0, MIPI DCS 0x51 11-bit dimming \(0..2047\), backlight via CoreBrightness AppleARMBacklight metaclass.

### Configuration {#display-configuration}

- kebab\_display\_method\_post selector 8 overrides logical size only for MobileGestaltHelper; kebab\_swap\_present scales to the 1080x2400 target framebuffer; kebab\_iomfb\_scale=3, kebab\_ui\_1125=1, offline-legacy-gop=1 boot arguments.

### Procedure {#display-procedure}

- Boot inst1048+ and inspect logs/serial-inst\*.log SWAPIN/SWAPT lines; toggle brightness in Control Center.

### Development findings {#display-findings}

- Logical 1125x2436@3x avoids UIKit status bar fallback \(rdar:45025538\); green flicker and stale frames fixed in inst958.
- Backlight must not go fully black when unlocked; after lock it must turn completely off.
- Pull down Notification Center or lock screen still freezes the whole SoC into 900E; inst1054-1057 ruled out GPU IRQ, GPROBE heartbeat and noteStall; inst1058 tests kebab\_swap\_nocopy=1.

### Completion criteria {#display-completion}

- Known frames appear with correct geometry and colors, userland presentation and backlight control work.

### Current limits {#display-limits}

- Notification Center / lock screen black screen 900E is open and is the top priority.

### Next action {#display-next_action}

- Flash inst1058 and capture one 600 s serial log while pulling down Notification Center repeatedly.

### Evidence {#display-evidence}

- `device`: [Frame SWAPT n=286 stable during animation then freeze into 900E with no panic.](https://github.com/HansLake18/oneplus8-ios16-port/blob/main/docs/STATUS-2026-12-27.md)
  Command: <code>serial-stamp.py 600 logs/serial-inst1054-lockfreeze600.log (pull down Notification Center)</code>. Revision: `f159366f34be9cf1dc27a994a6e34257af0357d0`.
- `device`: [Green flicker and previous-frame ghosting gone; wallpaper change works.](https://github.com/HansLake18/oneplus8-ios16-port/blob/main/docs/STATUS-2026-12-27.md)
  Command: <code>UI check after inst958</code>. Revision: `f159366f34be9cf1dc27a994a6e34257af0357d0`.

## Input {#input}

`implemented`

### Hardware and dependencies {#input-inputs}

- Touch controller on QUPv3 GENI SE \(kebab\_touch / kebab\_touch\_tcm\), GPIO keys \(power, volume down, volume up on GPIO6\).

### Configuration {#input-configuration}

- kebab\_touch=2 boot argument selects the TCM touch path; buttons handled by Kebab PMIC GPIO driver.

### Procedure {#input-procedure}

- Pull-down/touch tests on inst1008+; serial log KEBAB TOUCH lines.

### Development findings {#input-findings}

- Touch, power and both volume keys work after the GPIO6 pull fix; residual touch lag/frame drops remain.

### Completion criteria {#input-completion}

- Touches map to the display, contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Touch latency/frame drops unresolved; multi-touch report format not documented.

### Next action {#input-next_action}

- Profile the 5 ms GENI polling loop and reduce touch latency after the 900E fix.

### Evidence {#input-evidence}

- `source`: [Input status and boot argument kebab\_touch=2 recorded.](https://github.com/HansLake18/oneplus8-ios16/blob/7ca30c9d22b3d52b7aca204bcdf06bf67c1ee61d/docs/STATUS-2026-12-27.md)

## GPU {#gpu}

`implemented`

### Hardware and dependencies {#gpu-inputs}

- Adreno 650 \(a650\) + GMU, firmware from ColorOS 13.1 package \(firmware-a650/\), libkebabmetal\_facade.dylib injected into backboardd/SpringBoard.

### Configuration {#gpu-configuration}

- Boot arguments kebab\_gpu\_on=1 metal\_ip=1; diagnostics kebab\_gpu\_noirq=1, kebab\_gpu\_nostall=1, kebab\_gpu\_nohangcheck=1, kebab\_swap\_nocopy=1, kebab\_gpu\_noheartbeat=1 for bisection.
- Kernel stack lives in ios16/xnu/iokit/Kernel/arm/adreno650/.

### Procedure {#gpu-procedure}

- serial-stamp.py 600 logs/serial-inst1058-lockfreeze600.log while pulling down Notification Center.

### Development findings {#gpu-findings}

- Hardware composition works \(KEBAB SWAPT stable, fence wait completes\); GPU SPI 300 IRQ, GPROBE 2 s heartbeat and noteStall actions ruled out for the 900E freeze.
- WebKit.GPU has no usable MTLDevice \(is\_wk\_gpu=0 since inst1040\), so Safari pages stay black; Metal facade injection into WebKit.GPU hung in inst1036-1039.

### Completion criteria {#gpu-completion}

- Submissions complete cleanly, a known image renders and NativeMetal presents it without freezing.

### Current limits {#gpu-limits}

- Metal acceleration not complete; WebKit.GPU Metal device absent; 900E freeze open.
- Stock NativeMetal/AdrenoPM4/ArmSmmu4K components not used.

### Next action {#gpu-next_action}

- Use inst1058 to split CPU copy vs GPU submit/wait paths; afterwards evaluate UniXNU/NativeMetal or a slimmer facade for WebKit.GPU.

### Evidence {#gpu-evidence}

- `source`: [GPU bisection table inst1055-1058 and WebKit.GPU snapshot.](https://github.com/HansLake18/oneplus8-ios16/blob/7ca30c9d22b3d52b7aca204bcdf06bf67c1ee61d/docs/STATUS-2026-12-27.md)

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- QCA6390 Wi-Fi \(ath11k, LinuxKPI port linked into XNU\), firmware and board files extracted from the local ColorOS 13.1 package \(firmware/qca6390\), WPA2 hotspot.

### Configuration {#network-configuration}

- lmi\_wifi=1, net\_trace=120, net\_names=1, net\_diag=1 boot arguments; kernel MAC allowlist releases torch.dylib/timefix.dylib/wfprobe.dylib mmap prot=5.

### Procedure {#network-procedure}

- Settings -&gt; Wi-Fi: open page, toggle on, scan, join WPA2 AP; wait for NTP sync and verify no 'No Internet Connection' banner.

### Development findings {#network-findings}

- The earlier 'No Internet Connection / hollow signal icon' was caused by the system date/time stuck at fixed kebab\_qsee\_utc failing TLS; after NTP fix \(timefix.dylib in configd, time.apple.com set\_rc=0\) the banner disappeared.
- Safari still fails to render pages due to WebKit.GPU lacking MTLDevice, not due to connectivity.

### Completion criteria {#network-completion}

- Scan, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- Bluetooth \(QCA6390 BT\) not started; WPA3/enterprise untested.

### Next action {#network-next_action}

- Keep Wi-Fi as a regression check; start QCA6390 Bluetooth after Safari and microphone.

### Evidence {#network-evidence}

- `device`: [inst1048: NTP synced automatically \(time.apple.com set\_rc=0\); no 'No Internet Connection' banner; signal icon solid.](https://github.com/HansLake18/oneplus8-ios16-port/blob/main/docs/STATUS-2026-12-27.md)
  Command: <code>connect H&amp;G_5G in Settings -&gt; Wi-Fi; observe system time sync and status bar</code>. Revision: `f159366f34be9cf1dc27a994a6e34257af0357d0`.

## cellular {#cellular}

`not-applicable`

### Hardware and dependencies {#cellular-inputs}

- No cellular/baseband support is in scope for this iOS 16.7.16 line; modem stays on vendor firmware.

### Configuration {#cellular-configuration}

- None.

### Procedure {#cellular-procedure}

- None.

### Development findings {#cellular-findings}

- The port intentionally does not implement QRTR/QMI, SIM identity or data sessions.

### Completion criteria {#cellular-completion}

- Marked not-applicable.

### Current limits {#cellular-limits}

- Cellular modem, calls and mobile data are out of scope.

### Next action {#cellular-next_action}

- None unless modem bring-up is requested.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- ADSP \(AudioReach\), 2x TFA9874 smart amps, MI2S; userland HKAudio.driver + HKAudioHAL.bundle \(Apple AudioServerPlugIn\).

### Configuration {#audio-configuration}

- Kebab ADSP/amp/audio kernel drivers \(/dev/hk-audio\), boot audio self-test disabled in inst934; HKAudio HAL installed in the root image.

### Procedure {#audio-procedure}

- Play system sound / media after boot; serial log shows ADSP audio path active.

### Development findings {#audio-findings}

- Speaker playback works through the HKAudio HAL; microphone \(DMIC/TX macro/ASR capture, /dev/hk-mic\) is not implemented yet.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop cleanly.

### Current limits {#audio-limits}

- Microphone capture not implemented; headset route untested.

### Next action {#audio-next_action}

- Implement /dev/hk-mic and the DMIC/TX macro capture path after Safari is fixed.

### Evidence {#audio-evidence}

- `device`: [Speaker playback verified earlier on this line \(inst948+\); self-test disabled in inst934.](https://github.com/HansLake18/oneplus8-ios16-port/blob/main/docs/STATUS-2026-12-27.md)
  Command: <code>boot current inst and play system audio</code>. Revision: `f159366f34be9cf1dc27a994a6e34257af0357d0`.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- PM8150B fuel gauge, PM8150L flash LED, PMIC GPIO keys, RPMh/RSC regulators, HMRC/core rail fixes.

### Configuration {#power-configuration}

- kebab\_battery=1 boot argument enables PM8150B FG + LMIPowerSource battery reporting; torch.dylib injected into mediaserverd drives the flash LED.

### Procedure {#power-procedure}

- Charge the device and read Settings -&gt; Battery; toggle torch in Control Center.

### Development findings {#power-findings}

- Battery percentage rises while charging \(80% -&gt; 81% observed 2026-12-27\); torch toggles normally in Control Center \(inst1048\).
- System does not sleep; lock only turns off backlight.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations.

### Current limits {#power-limits}

- System sleep/resume not supported; charging-bolt overlap refresh glitch is cosmetic and open.

### Next action {#power-next_action}

- Re-test charging icon refresh after the 900E fix; keep sleep out of scope.

### Evidence {#power-evidence}

- `device`: [Battery rose 80% -&gt; 81% while charging; torch toggled \(inst1048\).](https://github.com/HansLake18/oneplus8-ios16-port/blob/main/docs/STATUS-2026-12-27.md)
  Command: <code>charge the phone and check Battery percentage; toggle Control Center torch</code>. Revision: `f159366f34be9cf1dc27a994a6e34257af0357d0`.

## Image assembly {#packaging}

`implemented`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- xnu-8796.141.3 source with Kebab patches \(ios16/xnu\), 20H392 donor kernelcache, Xcode iOS SDK, mkbootimage; FAT32 payload with prelink kernel + ADT + unixnu.toml.

### Configuration {#packaging-configuration}

- scripts/build-inst.sh is the entry point \(BUILD\_JOBS=4 sh tools/build-inst.sh &lt;N&gt;\); scripts/package.sh is the stock UniXNU template copied unchanged and is not yet the build entry for this line.

### Procedure {#packaging-procedure}

- BUILD\_JOBS=4 sh tools/build-inst.sh 1058
- python3 scripts/verify-payload-fat.py &lt;payload.bin&gt; ...

### Development findings {#packaging-findings}

- Build script can return 0 even on link failure; always check logs/build/kb\_inst&lt;N&gt;.log for 'Undefined symbols\|error:' and verify image sha16/mtime.
- Torch/timefix/wfprobe dylibs are embedded as C headers generated by scripts/build-\*.sh; sources stay local \(not distributed\).

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- Stock unixnu build/bootimg header v4 pipeline and release packaging are not wired; scripts/package.sh will not build this board yet.
- Kebab patch stack is not exported as patches/xnu/\*.patch.

### Next action {#packaging-next_action}

- Generate unixnu.lock or document the standalone build; export Kebab board patches to patches/xnu/series once the 900E fix lands.

### Evidence {#packaging-evidence}

- `host`: [boot-instantnoodle-inst1058.img 71,041,024 bytes sha16 77d27889d3d88cd8; args 397 bytes present in image.](https://github.com/HansLake18/oneplus8-ios16-port/blob/main/docs/STATUS-2026-12-27.md)
  Command: <code>BUILD_JOBS=4 sh tools/build-inst.sh 1058</code>. Revision: `f159366f34be9cf1dc27a994a6e34257af0357d0`.
- `source`: [Script inventory and inputs/outputs.](https://github.com/HansLake18/oneplus8-ios16/blob/7ca30c9d22b3d52b7aca204bcdf06bf67c1ee61d/scripts/README.md)

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- CDC-ACM USB serial console from Kebab USB stack \(UniXNU kebab console, VID 0x1209 PID 0x0001\), serial-stamp.py host timestamps, usb-cmd.py command channel \(FASTBOOT/REBOOT/REPORT commands\), screen heartbeat square at the bottom-left.

### Configuration {#diagnostics-configuration}

- Serial console enabled with serial=3 and kebabusb=1/kebabusb\_early=1; logs are prefixed with host elapsed seconds.

### Procedure {#diagnostics-procedure}

- python3 scripts/serial-stamp.py &lt;seconds&gt; &lt;log&gt; \(only one instance per device\)
- python3 scripts/usb-cmd.py '&lt;CMD&gt;' \[seconds\] \[log\]

### Development findings {#diagnostics-findings}

- Running two serial-stamp.py instances at once splits bytes across logs and corrupts the timeline \(seen with inst1055/inst1056\).
- 900E re-enumerates as 05C6:900E with QUSB\_BULK\_SN:52D9D85C; long-press power 10-12 s enters fastboot.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- panic/SError text is not available for the 900E freezes \(all threads stop\); the diagnostic channel only captures what was printed.

### Next action {#diagnostics-next_action}

- Keep single-process capture discipline; add per-boot boot-argument marker line for bisection runs.

### Evidence {#diagnostics-evidence}

- `device`: [Captured stable 30 fps frames then total freeze into 900E; no panic/SError.](https://github.com/HansLake18/oneplus8-ios16-port/blob/main/docs/STATUS-2026-12-27.md)
  Command: <code>python3 logs/serial-stamp.py 600 logs/serial-inst1054-lockfreeze600.log</code>. Revision: `f159366f34be9cf1dc27a994a6e34257af0357d0`.

</div>
