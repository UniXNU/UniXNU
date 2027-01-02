# Xiaomi Redmi Note 14 Pro+ 5G \(BluedMC-Amethyst\) \(IOS4Amethyst\)

[IOS4Amethyst/UniXNU-amethyst](https://github.com/IOS4Amethyst/UniXNU-amethyst)

<div v-pre>

Xiaomi Redmi Note 14 Pro+ 5G on SM7635 running iPadOS 17.7.11 from RAM: home screen without the lock screen, GPU-composited UI on the Adreno 810, touch, buttons, SMP and CPU frequency scaling \(V52\).

Source record: [porting.toml](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/porting.toml), `b3e156b112565f45cebd78af8533a817a2862b55`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `implemented` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `implemented` |
| [Power](#power) | `implemented` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`implemented`

Components: `ArmDTPlatform`.

### Hardware and dependencies {#configuration-inputs}

- SoC SM7635 \(soc\_source sm7635\), OS profile ipados-17.7.11-21H461 \(A10 iPad kernelcache, arm64 without PAC\).
- UniXNU core branch IOS4Amethyst/UniXNU:amethyst-embedded-payload at or after 20437c1.
- UEFI IOS4Amethyst/uefi-amethyst:amethyst at or after 4e6782ba.

### Configuration {#configuration-configuration}

- board.toml \[board\] kit = "amethyst"; \[components\] include ArmDTPlatform, ArmCpu, SoftwareAES, RamBlock, XnuPrelink, DarwinBoot, AppleKeyStoreState, AdrenoFirmware, ShengUfs.
- configs/amethyst\_defconfig with arch, sm7635 and ipados config fragments; patch\_series arch, soc \(xnu-12377\), os and device patches/xnu/series.
- \[payload\] kernel\_args keep sheng-data-persist=0 and sheng-log=0; test images enable the log explicitly.

### Procedure {#configuration-procedure}

- ./unixnu defconfig amethyst\_defconfig -D ../UniXNU-amethyst
- ./unixnu status --json to confirm the resolved overrides and patch order.

### Development findings {#configuration-findings}

- The D94 profile gives /product volume-up-button-location, volume-down-button-location and side-button-location \(6 u32: reference width, height, offset along the edge, length, 0, edge 0 top/1 right/2 bottom/3 left\), which libMobileGestalt turns into the button rects SpringBoard places the volume HUD by. The D94 ADT has none, so the HUD sat on the left; amethyst's buttons are on the right edge, the rocker estimated at 40-63 mm and power at 70-81 mm from the top. scripts/bringup-24A446/adt-product-props.py writes these into an existing kernel.macho.adt.
- The D94 iOS 27 bring-up and V60 iPadOS 17 fallback share the device repository; the D94 kernel, GPU and seed workflows run by manual dispatch. The switch-wait relink uses the qualified GPU archive from run 46059111589 \(slow-job trace: 45880386281; pacing/IPCRTR: 45740068404\).
- Sm7635Platform is not selected: board services are provided by board-package code and test kernels instead.
- The board ADT keeps arm\_io\_base 0x01000000; a zero parent base made pe\_identify\_machine return early and skip clock-frequency initialisation.
- drivers/Adreno740 is fetched from IOS4Amethyst/NativeAdreno \(main = 38227e7, the A810 branch of rootstockos/NativeAdreno\); the add-on and seed workflows run by hand from main.
- The board gives iOS 6 GiB of the phone's memory \(dram\_size 0x2FFE00000, owned\_memory\_size 0x180000000\); the gpu42 D94 images up to kaud64 ran with it.

### Completion criteria {#configuration-completion}

- All source pins resolve; every selected component has a record; status shows the intended overrides and patch order.

### Current limits {#configuration-limits}

- Hardware-tested images are packed from local, partly proprietary inputs by scripts/log/pack-log.py; a clean-checkout reproduction is not available.

### Next action {#configuration-next_action}

- Pin the core and UEFI revisions used by the latest hardware-tested image in this repository.

### Evidence {#configuration-evidence}

- `source`: [Board identity, component selection, payload and ADT settings.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/board.toml)
- `device`: [V52 \(staging amethyst-addon2-v52, SHA-256 b1a1c8ab...; kernel kernel-swapdiag-v49, add-on c8d14d93...\): iPadOS 17.7.11 reaches the home screen without the lock screen; GPU-composited UI renders correctly; swaps every \~15 ms, done in 10-11 ms; 326 s, 162 log rounds, 0 write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `8bd7b0d9f312ac5ade7fcacd1404a6e5b4acb7fa`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium UEFI for amethyst \(uefi-amethyst:amethyst\), stock Amethyst ClockDxe.
- Android boot image header v4, pagesize 4096, kernel\_offset 0x8000; the bootloader exposes the installed vendor ramdisk, so the payload is embedded in the image.

### Configuration {#firmware-configuration}

- \[bootimg.image\] header\_version = 4; \[payload\] loader = "firmware", size\_mib = 80, dram\_size 0x2FFE00000.
- panic\_screen = false: entry/MMU detours are not inserted.

### Procedure {#firmware-procedure}

- ./unixnu build firmware --uefi ../uefi-amethyst -D ../UniXNU-amethyst
- ./unixnu bootimg --uefi ../uefi-amethyst --dtb &lt;amethyst.dtb&gt; -D ../UniXNU-amethyst
- fastboot -s &lt;serial&gt; boot &lt;image&gt;.img \(never flash\).

### Development findings {#firmware-findings}

- Enlarging the FAT32 payload requires rebuilding the BootShim: the ARM64 image length and the embedded payload size passed in x2 must match the actual bytes, otherwise UEFI reports no boot entry.
- GPU images use firmware whose PrePi reserves a GMU\_Pool region \(DXE\_Heap1 entry patched in place\).

### Completion criteria {#firmware-completion}

- Firmware image builds, enters UniXNU, publishes the framebuffer and preserves the documented memory reservations.

### Current limits {#firmware-limits}

- The GMU\_Pool firmware patch is a local tool and not part of uefi-amethyst yet.

### Next action {#firmware-next_action}

- Move the GMU\_Pool reservation into the uefi-amethyst platform configuration.

### Evidence {#firmware-evidence}

- `device`: [Redmi Note 14 Pro+ 5G \(amethyst\), iPadOS 17.7.11 21H461: image amethyst-cpu-present-scale2 \(SHA-256 6913b06f...\) reached the Apple UI on 2026-11-02; kernel UUID E37ABB7B-1B56-31D9-9351-90EDCD61DEDB; 144 log rounds, zero write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `140c844d1118e55e570d2f0ee39113d7635bf211`.
- `device`: [V52 \(staging amethyst-addon2-v52, SHA-256 b1a1c8ab...; kernel kernel-swapdiag-v49, add-on c8d14d93...\): iPadOS 17.7.11 reaches the home screen without the lock screen; GPU-composited UI renders correctly; swaps every \~15 ms, done in 10-11 ms; 326 s, 162 log rounds, 0 write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `8bd7b0d9f312ac5ade7fcacd1404a6e5b4acb7fa`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- 8 CPUs: cpu0 boots running \(Cortex-A520 little core\), cpu1-7 waiting in the ADT.
- EPSS cpufreq domains 0x17d91000/0x17d92000/0x17d93000 with 4/3/1 CPUs \(volcano.dtsi\).

### Configuration {#cpu-configuration}

- sheng-smp=1 armcpu-spi-ipi=1 armcpu-self-ipi=1 bring up and signal the secondaries.
- sheng-cpufreq=4 enables the governor \(16 ms windows, schedutil margin, 4-window step-down\).

### Procedure {#cpu-procedure}

- Add the SMP and cpufreq arguments \(pack-log.py --smp --cpufreq 4\), boot, pull the log, read the AmethystSmp and \[clocks\]/\[cpu gov\] rows.

### Development findings {#cpu-findings}

- The D94 port uses full-frequency tick conversion to avoid the second-boundary microtime discontinuity.
- Without armcpu-self-ipi=1 the secondaries keep SIGPdisabled until their first IPI, so a stackshot \(DebuggerXCallEnter\) could not signal them and the boot hung.
- Booting all 8 cores cut time to the lock screen from about 272 s to about 152 s.
- scripts/log/AmethystSmc.c carries the SMC call helper used by the GPU zap load.
- The CPU ceiling also follows the battery temperature \(package/AmethystThermalPolicy.h\): 90, 75 and 60 per cent at 41, 43 and 45 degrees.

### Completion criteria {#cpu-completion}

- Every enabled CPU reaches its entry checkpoint and timer/IPI handling works on each enabled CPU.

### Current limits {#cpu-limits}

- Idle states beyond the AmethystCpuIdle helper are not implemented.

### Next action {#cpu-next_action}

- Measure idle residency and power with the governor active.

### Evidence {#cpu-evidence}

- `device`: [V25: IPIs taken on all 8 cores, sigpoff=00, no cpu\_signal failures. V23: governor scales d0 441-1804 MHz, d1 1286-2400 MHz, d2 1324-2304 MHz.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `3fae65e8701c70db957c701f0873fa48d9196846`.

## Memory and DMA {#memory}

`implemented`

### Hardware and dependencies {#memory-inputs}

- DRAM size 0x2FFE00000; owned memory 0x180000000.
- GPU SMMU context bank and GMU pool reservations.

### Configuration {#memory-configuration}

- \[payload\] dram\_size = "0x2FFE00000"; \[payload.adt\] owned\_memory\_size = "0x180000000".
- dts/amethyst.dts describes the board memory and peripherals.

### Procedure {#memory-procedure}

- Build the payload and check the ADT with scripts/check-adt-spmi.py ../UniXNU &lt;hardware.dtb&gt;.

### Development findings {#memory-findings}

- PMIC/RTC SPMI-local registers cannot be flattened into MMIO, so the board omits their ADT export markers.
- The GMU pool round trip \(32 MiB, write-combined\) passed with 0 pattern errors once firmware reserved it.
- The board gives iOS 6 GiB \(4.75 before\). More than that is untested.

### Completion criteria {#memory-completion}

- All handoff regions are accounted for and each enabled DMA engine accesses its allocated range with the documented cache policy.

### Current limits {#memory-limits}

- UFS controller DMA/SMMU ownership is not taken over \(native-ufs-root=0 by default\).

### Next action {#memory-next_action}

- Record SMMU stream ownership for UFS before enabling controller takeover.

### Evidence {#memory-evidence}

- `source`: [Board device tree used for the ADT.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/dts/amethyst.dts)

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `VirtioMmioBlock`, `VerifiedRoot`, `RamBlock`, `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#storage-inputs}

- Dedicated unixnu partition holding the signed OS and SystemOS windows; Android userdata \(F2FS\) is never written.
- Root volume UUID 04769D26-2CA0-4825-B443-E2E5F88300F2; pinned 21H461 Static/System trust caches.

### Configuration {#storage-configuration}

- \[payload.adt\] root\_match\_volume\_uuid, packed\_data\_ramdisk = true, persistent\_data = false.
- Board default native-ufs-root=0 \(takeover off\); sheng-data-persist=0.
- Data is a RAM seed packed into the image \(skip-setup-seed branch\).

### Procedure {#storage-procedure}

- Pack the image with a Data seed \(pack-log.py --data-seed\), fastboot boot, confirm launchd and SpringBoard in the pulled log.

### Development findings {#storage-findings}

- D94 boots the verified root with device-matched policy inputs and a volatile Data seed.
- Mounting SystemOS alone did not satisfy the shared-region carrier policy; the owner cache carrier requires read-only root/cache mounts with the exact signed UUIDs.
- On split devices persistent Data and log/export opens stay disabled; the log uses only the last 32 MiB of unixnu.
- The AppleKeyStore stand-in \(sheng-aks=1\) reports no keybag and no passcode, so the lock screen dismisses; it protects nothing.

### Completion criteria {#storage-completion}

- Host: register, clock, link and SMMU facts match the board inventory.
- Reads: SCSI capacity, GPT and known blocks are correct; OS/SystemOS windows stay within the root partition.
- Root: the configured volume mounts and launchd starts. Persistence: writes survive reboot within the allocated Data region.

### Current limits {#storage-limits}

- No persistence: Data is rebuilt from the RAM seed on every boot.
- A validated write plan for a persistent Data region does not exist.

### Next action {#storage-next_action}

- Design and review a persistent Data allocation inside the unixnu partition.

### Evidence {#storage-evidence}

- `device`: [Redmi Note 14 Pro+ 5G \(amethyst\), iPadOS 17.7.11 21H461: image amethyst-cpu-present-scale2 \(SHA-256 6913b06f...\) reached the Apple UI on 2026-11-02; kernel UUID E37ABB7B-1B56-31D9-9351-90EDCD61DEDB; 144 log rounds, zero write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `140c844d1118e55e570d2f0ee39113d7635bf211`.
- `source`: [Root, SystemOS and cache-carrier bring-up record.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/ROOT-BRINGUP.md)
- `device`: [V52 \(staging amethyst-addon2-v52, SHA-256 b1a1c8ab...; kernel kernel-swapdiag-v49, add-on c8d14d93...\): iPadOS 17.7.11 reaches the home screen without the lock screen; GPU-composited UI renders correctly; swaps every \~15 ms, done in 10-11 ms; 326 s, 162 log rounds, 0 write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `8bd7b0d9f312ac5ade7fcacd1404a6e5b4acb7fa`.

## Display {#display}

`device-verified`

### Hardware and dependencies {#display-inputs}

- 1220x2712 panel exposed by UEFI GOP; IOMobileFramebufferLegacy ABI of 21H461.

### Configuration {#display-configuration}

- offline-mobile-graphics-load=1 offline-legacy-register=1 offline-legacy-phase=4 offline-legacy-gop=1 offline-legacy-pm=1 offline-legacy-unit-scale=2 offline-legacy-validate=1 offline-legacy-transfer=1 offline-legacy-cpu-present=1.
- amethyst-panel=3 \(pack-log --panel 3\): the iOS brightness service over DSI0 DCS.

### Procedure {#display-procedure}

- pack-log.py --display-probe --display-pm --display-unit-scale 2 --display-validate --display-cpu-present, then boot.

### Development findings {#display-findings}

- build-gop-legacy-display-27.py, which builds the board objects of the iOS 27 kernel, also builds the audio objects: NativeIOA2Audio with D94 bindings from gen-ioa2-bindings-d94.py, and package/audio \(the audio area\).
- It also builds the vibration motor's objects \(package/audio/AmethystHaptics.c and AmethystHapticsProbe.cpp, the audio area\) into the same archive; the audio driver finds them through the weak amethyst\_haptics\_ops.
- The D94 display reaches the UI with the board backlight and GPU copy presenter; physical cadence remains unverified. The swap timeline reports an unobserved offer as missing rather than substituting retirement time.
- NativeLegacyDisplay rejects pipeline-disabled swaps and keeps accepted requests in its tracking table.
- validateSwap accepts plain BGRA or one-plane &amp;BGA only; Apple-compressed two-plane framebuffers are refused, so the Data seed disables CA framebuffer compression.
- Presenting by CPU copy costs about 170 ms per frame; the GPU hand-off presenter \(sheng-fb-gpu=1, sheng-vsync=120\) brings swaps to about 10 ms.
- The o16u AMOLED has no backlight chip \(bl\_ctrl\_dcs\): brightness is DCS 0x51 hi lo, 8..4095. Commands go through DSI0's TPG command FIFO on the first front-porch line \(ported from UniXNU-asteroids PanelProbe.cpp, same SM7635 DSI0 0x0ae94000\), with no DMA buffer or display SMMU mapping.
- AmethystBacklight conforms to AppleARMBacklight with backlight-control; level 0 turns the panel off \(28, 10\) and the next level on \(11, 120 ms, 29\).
- dpu=8 scans finished frames out directly: 17398 flips, none copied, none late \(kaud62\).

### Completion criteria {#display-completion}

- A known frame appears with correct geometry and colors, then userland presentation and backlight controls work.

### Current limits {#display-limits}

- Brightness is the panel's normal range \(max 4095\); the panel's high-brightness range and nits calibration are not used.

### Next action {#display-next_action}

- Publish nits calibration for iPadOS 27's brightness-nits path.

### Evidence {#display-evidence}

- `device`: [Redmi Note 14 Pro+ 5G \(amethyst\), iPadOS 17.7.11 21H461: image amethyst-cpu-present-scale2 \(SHA-256 6913b06f...\) reached the Apple UI on 2026-11-02; kernel UUID E37ABB7B-1B56-31D9-9351-90EDCD61DEDB; 144 log rounds, zero write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `140c844d1118e55e570d2f0ee39113d7635bf211`.
- `device`: [V52 \(staging amethyst-addon2-v52, SHA-256 b1a1c8ab...; kernel kernel-swapdiag-v49, add-on c8d14d93...\): iPadOS 17.7.11 reaches the home screen without the lock screen; GPU-composited UI renders correctly; swaps every \~15 ms, done in 10-11 ms; 326 s, 162 log rounds, 0 write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `8bd7b0d9f312ac5ade7fcacd1404a6e5b4acb7fa`.
- `device`: [V60 \(staging amethyst-tap-v60, SHA-256 fbfd6f43...\): the Control Center brightness slider changes the panel, and lock and unlock turn it off and on.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `a0c98e8c859b4cb2dcc65f57a9afb367b9e0e0dc`.

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Goodix Berlin touch controller on a GENI SPI bus; 18x40 sensor grid.
- Volume and power keys on the PMIC \(SPMI\).

### Configuration {#input-configuration}

- sheng-touch-hid=1 publishes touches as a HID digitizer; amethyst-touch-ids=N cycles contact identifiers 1..N \(default 8\); amethyst-touch-record-button=1 records frames until a button press.
- Typing tuning \(GoodixBerlinDiff.h GoodixDiffTuning\): amethyst-touch-hold=N frames to start a press \(default 3\), amethyst-touch-release=N weak frames to end a moving press \(3\), amethyst-touch-tap-release=N to end a tap \(2\), amethyst-touch-rollover=0 turns the two-finger rollover off. amethyst-touch-split=0 lets a contact jump to another finger again \(fast typing then slides from key to key\); amethyst-touch-log-presses=1 logs the last six press positions \(they show what was typed\) instead of the contact counts.

### Procedure {#input-procedure}

- pack-log.py --touch-snapshot --touch-goodix --touch-frames --touch-hid --buttons, boot, read the AmethystTouch and AmethystHid rows in the pulled log.

### Development findings {#input-findings}

- The touch snapshot loop also starts the audio probe once \(amethyst\_audio\_probe, weak\): it returns at once without amethyst-audio.
- The D94 Goodix path publishes HID touch and buttons and restores digitizer usages after DriverKit resets them.
- The grid starts 20 bytes after head+attr+log; the 18 axis is screen x \(0 left\), the 40 axis screen y \(0 top\).
- Boot UI animation shifts whole drive lines by +-500 counts; the detector removes each line's shift and needs an adjacent-line neighbour, which removed all false presses.
- backboardd drops digitizer events unless the driver publishes Built-In, DisplayIntegrated and PrimaryUsage 0x0D/4.
- Touch stopped after \~30 presses with contact identifiers 1..200; cycling 1..8 fixed it \(V54\). The corner guard was removed \(V55\).
- Without the In Range usage iOS took a lift for a hover and continued an old touch on the next press with that identifier \(a tap reopened Search\); patches/ShengHidInput/0001 adds it.
- A lifting finger's position jumped to a weak dip on the bottom line, so swipes up stuttered; a press now follows only its finger's neighbourhood \(41 jumps to 0 on V56's recording\).
- Taps wandered 10-47 pt as the finger rolled off; a 17 pt tap slop that ignores roll-off frames and a depth-past-floor centroid cut them from 16 of 29 to 7 of 37 without slowing swipes \(V58 recording\).
- On-screen keyboard: iOS types a key on lift, and with one contact a second thumb landing before the first lifted either pulled the press onto it \(one letter for two keys\) or was ignored until the lift \(a short tap lost\). Taps now end after 2 weak frames, and a second finger at least 4 nodes from a tap, as a separate blob, ends the tap and starts its own press \(host check; not yet on hardware\).
- amethyst-touch-rollover=2 \(default\) reports a second finger as a contact of its own; pinch zoom works in Maps.

### Completion criteria {#input-completion}

- Touches map to the display, simultaneous contacts keep stable IDs, release events arrive, and buttons produce expected HID reports.

### Current limits {#input-limits}

- Single contact only; a second finger on a tap replaces it \(rollover\) rather than being tracked alongside it.
- Some taps still move up to \~20 pt along the 18-row axis.

### Next action {#input-next_action}

- Track a second contact for multi-touch.

### Evidence {#input-evidence}

- `host`: [Tap release after 2 weak frames, swipe after 3; two-finger rollover ends the tap and starts a new contact without repeating the first; no rollover for a close finger, a wide thumb, a swipe or when off. check-goodix-diff.c passes against package/touch.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/touch-typing-check.c)
  Command: <code>python3 scripts/test-touch-typing.py</code>. Revision: `c1b22635b06e7143bd44415bf1b39534064e7348`.
- `device`: [V29: exactly one press for one tap, none during boot. V30: IOHIDEventDriver attached, 3595 touch reports rc=0. V37: replay matches the user's taps; all 64 presses reported.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `3fae65e8701c70db957c701f0873fa48d9196846`.
- `device`: [V52 \(staging amethyst-addon2-v52, SHA-256 b1a1c8ab...; kernel kernel-swapdiag-v49, add-on c8d14d93...\): iPadOS 17.7.11 reaches the home screen without the lock screen; GPU-composited UI renders correctly; swaps every \~15 ms, done in 10-11 ms; 326 s, 162 log rounds, 0 write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `8bd7b0d9f312ac5ade7fcacd1404a6e5b4acb7fa`.
- `device`: [V60 \(staging amethyst-tap-v60, SHA-256 fbfd6f43...\): taps, scrolling, swipes up from the bottom, brightness and lock/unlock confirmed by the user.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `5b9c6ed8b9e7329e12c4da2a338a2ed0295adbe8`.

## GPU {#gpu}

`device-verified`

Components: `AdrenoFirmware`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 810 \(chip 44010000, gen80300\): gen80300\_sqe.fw and gen80300\_gmu.bin match UniXNU-asteroids; gen80300\_zap.mbn is the OEM-signed amethyst copy.
- GMU\_Pool reserved by firmware.
- Video decoder: UniXNU QcomIris aff7b7f with marble's VPU2 changes \(99942eb\), GPL-2.0-only; Linux v7.3.3 iris files are fetched and checked by hash. Firmware vpu20\_2v.mbn from the phone's own ROM, not stored here.

### Configuration {#gpu-configuration}

- sheng-gpu-power=19 sheng-gpu-addon=1 sheng-gpu-irq=0 sheng-fb-gpu=1 sheng-vsync=120.
- GPU add-on \(Metal plugin + Turnip\) and owner trust bundle built by the gpu-addon branch CI.
- AMETHYST\_VIDEO=1 at build time links the video decoder; /chosen amethyst-video=1..8 \(or avid=N\) runs it in steps, off without it. Host-tested only.

### Procedure {#gpu-procedure}

- Build the add-on on the gpu-addon branch, pack with pack-log.py --gpu-power 19 --gpu-addon &lt;addon&gt; --owner-trust &lt;bundle&gt; --fb-gpu, boot.

### Development findings {#gpu-findings}

- D94 b43 reached the home screen using the b33 addon. Fence 879 stalled on b46; its recovery failed and the UI lost its GPU device.
- The host-tested A810 recovery patch skips work from failed process address spaces while retaining their quarantined mappings. ARM Mac object qualification passed \(run 45534196052\); kernel and hardware qualification are pending.
- b49 resumed GPU work after four resets, but the user observed a SpringBoard restart and artifacts. A host-tested follow-up skips replay of the stalled command buffer when recovery has captured an SMMU context fault; progress-only stalls still allow one retry.
- The host-tested gpu-replay=0 control skips the stalled job on first recovery while replaying later jobs. The default remains one retry on a progress-only stall.
- The A810 soft reset now stops if a required register operation fails; the existing successful operation order is unchanged. The checked source passed ARM Mac object qualification in run 45692009139; hardware behavior remains unverified.
- Per-client pacing counters distinguish accepted jobs, observed fences and recovery skips; ARM Mac object qualification passed in run 45740068404. They do not change GPU scheduling or measure panel FPS.
- The D94 Metal addon workflow builds from core 9d1f788 \(e6795bfe plus UniXNU 3f3f711\): Turnip takes GMEM blit events for imported linear attachments whose rows hold the 16-texel block reach \(the 1220x2712 swap surfaces\). Previously every pass used shaded loads and 2D stores. Host-tested predicate only.
- Render-pass reason telemetry: Turnip counts passes and pixels by GMEM or why a pass left GMEM \(autotune, feedback loop, barrier, fit, forced, other, none\) and sends its totals through NativeAdreno note kind 3 every 64 passes; the kernel keeps them per client for \[gpu rp\]. Host-tested; it does not change a render mode.
- A mode-1 table switch in a submission waits at most 50 ms under the lock and then answers kIOReturnBusy, which Turnip retries. b59/b60 lost SpringBoard's device when a 2 s wait ran out during a GPU hang: Turnip treats every other submit error as DeviceLost, and the wait also held off hangcheck. Host-tested.
- Host-tested slow-job telemetry records ring fences that stay 16 ms or more at the head \(client, IB count and dwords, head and submit-to-wait lower bounds, stall stage\) for \[gpu slow\] and \[gpu slow job\]; ARM Mac object qualification passed in run 45880386281. It does not change waits, stall stages, retirement or scheduling.
- CX GDSC, SMMU vote and the GMU pool round trip pass once firmware reserves GMU\_Pool.
- Zap loads through SCM PAS 13 with amethyst's own gen80300\_zap.mbn; CP init, CP\_MEM\_WRITE and the first IB pass.
- The sandbox grant matches exact process names: it must name backboardd for the render server to open the GPU.
- backboardd composited into Apple-compressed two-plane framebuffers until the Data seed set CAEnableFramebufferCompression, CAEnableDeepFramebuffer and CAEnableIOSurfaceCompression false.
- An add-on built against an older UniXNU drew garbled text and hung the GPU; rebuilding it from rootstockos/UniXNU bd4766ae with NativeAdreno 38227e7 fixed both.
- A submission pins only its IBs: freeing a texture a queued job still read left the GPU on a translation fault and the CP stuck \(V56, spamming Spotlight\). NativeAdreno 26c1da7 keeps a freed BO mapped until the client's pending jobs pass it.
- NativeAdreno detects hangs but nothing installs its restart hook, so a hang is counted and never recovered.
- The GPU service needs two classes, AGXAccelerator and its child AGXAcceleratorGAdreno: the shared app sandbox rule asks for the prefix AGXAcceleratorG, SpringBoard's protobox profile for AGXAccelerator itself. With the child alone SpringBoard had no GPU and Safari's tab view lost its background \(kaud48 to kaud63, right again in kaud64\).
- patches/gpu-board/a810-real-clock.patch reads the cycle counter in windows more than 90 per cent busy, to compare the real clock with the requested one. Not in the archive recipe. Ran in kaud67: 1050 MHz is reached, low readings are not usable.

### Completion criteria {#gpu-completion}

- GPU submissions complete, mapping/fence handling is correct, a known image renders, and the selected Metal client presents it.

### Current limits {#gpu-limits}

- Some GPU clients \(mediaserverd, widget and poster renderers\) report Vulkan -3.
- Occasional GPU stalls are recovered by a kick.
- No GPU restart after a hang \(a8xx recovery is a CX GDSC collapse and GMU cold start\).

### Next action {#gpu-next_action}

- Investigate the clients without a Vulkan device and the stall/kick events.

### Evidence {#gpu-evidence}

- `device`: [V42: modes 12-16 pass, first IB and a bar drawn into the console framebuffer \(pixels read back\). V43: user-client test 115/115 steps, 32/32 burst submissions matched.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `3fae65e8701c70db957c701f0873fa48d9196846`.
- `device`: [V52 \(staging amethyst-addon2-v52, SHA-256 b1a1c8ab...; kernel kernel-swapdiag-v49, add-on c8d14d93...\): iPadOS 17.7.11 reaches the home screen without the lock screen; GPU-composited UI renders correctly; swaps every \~15 ms, done in 10-11 ms; 326 s, 162 log rounds, 0 write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `8bd7b0d9f312ac5ade7fcacd1404a6e5b4acb7fa`.
- `device`: [V58: 1638 freed BOs deferred and all reaped, 16 maps waited for one, no SMMU fault and no hang in 7 minutes of use including repeated Spotlight.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `b2a18ee8dd69c2db5781b6af82b2d2b1bd54c063`.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- WCN6750 WPSS on the APPS-WPSS GLINK-SMEM edge \(SMEM 478/479/480, IPCC 0x18:0\); Xiaomi qca6750 WPSS firmware.
- Bluetooth: rootstockos/UniXNU-asteroids a3683b0 drivers/QcaBluetooth and package/BluetoothProbe.cpp \(same SoC and WCN6750\), Linux v6.18.60 btqca.c.
- TKIP group key and the en0 packet taps: TheTechGuy69's w5-safari work \(e3d4667, 77cd8ce\), ported; group IV layout from Linux ath12k wifi7/hal\_qcn9274.c.
- No country \(802.11d\) scan during a join: found while comparing with TheTechGuy69's amethyst-w6-fast b7828d8, whose removal of the 20 s wait this tree already had.

### Configuration {#network-configuration}

- No network component is selected.
- bt=1..5 \(off without it\) runs package/bluetooth in stages behind a settled Wi-Fi: 1 reads and logs, 2 UART loopback, 3 chip version, 4 firmware, 5 transport for bluetoothd. Stage 4 ran on the phone \(kaud103-bt\); stage 5 is host-tested only \(scripts/test-bluetooth.py\).
- bt=5 also needs bluetooth-bin/ and bluetooth-lib/ in the add-on \(scripts/build-bluetooth-userspace.py: a patched, re-signed bluetoothd, never committed\); patches/xnu/native-bluetooth-runtime-mounts.patch shows them over /usr/sbin and /usr/lib. Without them the OS's own programs run. Not run on the phone.
- amethyst-wifi=3 keeps VERSION/ACK only; amethyst-wifi=4 opts into one IPCRTR OPEN/ACK probe.
- amethyst-wifi=7 adds one RX\_INTENT\_REQ grant \(a 1,024-byte intent then RX\_INTENT\_REQ\_ACK\) to the mode 6 receive checkpoint; mode 6 is unchanged.
- amethyst-wifi=9 runs QRTR name-service discovery on the open IPCRTR channel for up to 10 s: Sheng QcomQrtr \(vendored unchanged, node 1\) over a GLINK pump with a remote intent table, TX\_DATA, RX\_DONE, intent requests and READ\_NOTIF.
- amethyst-wifi=10 adds the WLFW QMI client of Linux ath11k for WCN6750 \(fixed firmware memory, hybrid bus\): IND\_REGISTER, HOST\_CAP, CAP, DEVICE\_INFO, then BDF\_DOWNLOAD of addon regdb.bin \(type 4, a refusal is ignored like ath11k\) and the board file \(cnss names: bdwlan.elf for board 0xff, bdwlan.e%02x below, bdwlan.e%03x above, then BIN fallbacks\), then waits for FW\_READY/FW\_INIT\_DONE. It stops before WLAN\_CFG/WLAN\_MODE.
- /chosen amethyst-bt=N does the same as bt=N; the boot argument wins.
- /chosen amethyst-wifi-opts \(u32, off without it\): 1 whole scan elements, 2 TKIP group key. Host-tested only.

### Procedure {#network-procedure}

- Boot WPSS from the firmware addon, negotiate GLINK v1, then in mode 4 acknowledge the peer's IPCRTR OPEN and wait for acknowledgment of the host's OPEN.

### Development findings {#network-findings}

- b43 observed WPSS startup; b49, b50, b51 and b53 recorded GLINK version agreement.
- The IPCRTR candidate handles one early peer OPEN and does not advertise intents or exchange QRTR packets.
- D94 b54 received a peer OPEN after version agreement but rejected it before ACK. The follow-up logs the header and up to seven published name bytes without changing validation.
- D94 b55 identified the first OPEN as an unrelated channel with prefix LOOPBAC. The host-tested filter skips complete, bounded unregistered OPENs without acknowledging them and still opens only IPCRTR.
- D94 b56 skipped one unrelated OPEN and completed bilateral IPCRTR OPEN/ACK. Opt-in mode 5 adds a read-only observation of the first queued peer intent batch without advertising any local buffers.
- D94 b57 observed one peer intent \(ID 0, 128 bytes\). Host-tested mode 6 advertises a single local intent, accepts one unfragmented payload, and publishes RX\_DONE without starting QRTR.
- D94 b58 advertised the local intent; the peer's next frame was RX\_INTENT\_REQ \(command 7\), which mode 6 leaves queued \(rc -2\). Host-tested mode 7 grants one request as Sheng does, logs the requested size and the first two words of a received packet, and still stops before QRTR.
- D94 b61 received a 52-byte GLINK payload with a QRTR v1 HELLO prefix. Opt-in mode 8 validates the full discovery envelope and reports node and service fields without sending a QRTR reply.
- D94 gpu10 \(mode 8\) validated that packet as a HELLO from WPSS node 13 to the broadcast node. Host-tested mode 9 answers it, keeps receiving and records the services WPSS announces \(WLFW is service 0x45\).
- The password box opened only after about a minute because sharingd waited on Bluetooth for ever; the seed preference hasDoneGenuineDeviceCheck ends that wait.

### Completion criteria {#network-completion}

- Scanning, association, address configuration and sustained receive/transmit traffic pass with the selected firmware.

### Current limits {#network-limits}

- IPCRTR OPEN/ACK and a peer intent were verified on hardware. Mode 6 has not been hardware tested; QRTR, WLFW, data path and connectivity are not implemented.

### Next action {#network-next_action}

- Qualify mode 6 and compare the receive checkpoint with the channel result after an authorized RAM boot.

### Evidence {#network-evidence}

Collect evidence using the next action.

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- The device has a modem; firmware, EFS/NV and QRTR/QMI interfaces are not inventoried.

### Configuration {#cellular-configuration}

- No cellular component is selected.
- The modem driver \(package/modem\) is built but does nothing without /chosen amethyst-modem=N; the firmware is read from the phone's own modem partition, read-only. Not started on the phone yet.

### Procedure {#cellular-procedure}

- Inventory the modem firmware and the remoteproc/QRTR path on Android.

### Development findings {#cellular-findings}

- package/modem holds only the shared rail owner; the modem itself is not started. modemst1, modemst2, fsg and fsc must stay read only, with a copy in RAM for the modem.

### Completion criteria {#cellular-completion}

- The modem boots, the SIM is identified, the network registers and a data session carries traffic.

### Current limits {#cellular-limits}

- Not implemented.

### Next action {#cellular-next_action}

- Record the modem firmware files and remoteproc layout from the Android vendor partitions.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`implemented`

### Hardware and dependencies {#audio-inputs}

- The audio DSP started by the WPSS thread \(adsp=2, package/wifi/AmethystWpssRemote.cpp\) and its adsp\_apps packet router channel.
- Speakers: two smart amplifiers on QUPv3 SE12 \(0x894000, gpio55/56\), top 0x34 \(reset gpio54, earpiece switch gpio35\) and bottom 0x35 \(reset gpio146, an eGPIO\), fed by the senary port on the LPASS LPI pins gpio10-13 \(stock dtbo amethyst-audio-amp.dtsi, amethyst-audio-codec.dtsi\). Xiaomi fits Awinic AW882xx or FourSemi FS1945 parts \(aw882xx\_dlkm probes both\).
- FS1945 parts need the phone's /vendor/firmware/fs19xx.fsm in the GPU add-on \(scripts/bringup-24A446/addon-trustcache.py addfiles\).
- breezeczz/NativeIOA2Audio b96ef3d \(BSD-2-Clause-Patent\), vendored in drivers/NativeIOA2Audio.
- Vibration motor: one part on QUPv3 SE7 \(wrapper 1 SE0, 0x880000, gpio32/33\), reset gpio125, interrupt gpio124 \(stock dtbo amethyst-haptics.dtsi\): Awinic AW8697 or AW86927 at 0x5A, or SI SIH6887 at 0x6B. Its waveform library is the phone's /vendor/firmware/aw8697\_haptic.bin, which must be in the GPU add-on \(addon-trustcache.py addfiles\).

### Configuration {#audio-configuration}

- amethyst-audio bits: 1 publishes the NativeIOA2Audio endpoints \(silent alone\), 2 plays the Speaker through the DSP and amplifiers \(needs adsp=2\), 4 plays a 750 Hz tone at boot, 8 \(with 2\) adds the bottom microphone as HPMic \(AmethystMic.c, host-tested only\), 16 \(with 2\) the software speaker limiter \(AmethystGuard.c, guessed constants\). 0 or absent: nothing runs.
- amethyst-haptics: 1 offers the Actuator endpoint to NativeIOA2Audio \(so amethyst-audio must publish: any of 1, 3, 7\), 3 also plays two 600 ms vibrations at the stock full level and three clicks once the motor is up, and again 60 s after boot \(package/audio/AmethystHapticsProbe.cpp\).
- amethyst-audio-rate sets the port rate: 96000 by default with FS19xx parts, 48000 otherwise.
- amethyst-audio-bus picks the port \(0: I2S 2 x 32 bits on data line 0 for AW882xx parts, TDM 4 x 16-bit slots for FS19xx parts\); amethyst-audio-atten \(default and least 6 dB\), amethyst-audio-fs-vol \(default and most 249, stock's speaker volume\), amethyst-audio-lag, amethyst-audio-prm, amethyst-audio-pa, amethyst-audio-tone-ms and -tone-atten tune it \(package/audio/AmethystAudioProbe.cpp\).

### Procedure {#audio-procedure}

- Boot with adsp=2 amethyst-audio=7 and read the \[adsp\], \[audio\], \[amps\] and \[audio-ioa2\] rows: stage 60 is serving, amps= the parts found, \[amps\] family &lt;&lt; 16 \| id per part, \[audio-ioa2\] pub=1 when the endpoints are published.
- For the motor, boot with amethyst-audio=1 amethyst-haptics=3 \(aw8697\_haptic.bin in the add-on\) and read \[haptics\] and \[haptics-diag\] \(f0= near 1700/1700 and loop=07...... show the motor moving, ahs=1 the service iOS waits for, ios= Actuator starts, buckets and peak\): st=70 is ready, part= 1 AW8697, 2 AW86927, 3 SIH6887, ram= the library bytes in the part, plays= and samples= grow when iOS vibrates.
- Run python3 scripts/check-amethyst-haptics-host.py \(and --kernel &lt;android\_kernel\_xiaomi\_sm7635&gt; for the register addresses\) after changing AmethystHaptics.c.
- Run python3 scripts/check-amethyst-audio-host.py \(and --modules &lt;android\_kernel\_xiaomi\_sm7635-modules&gt; for the AW register table\) and python3 scripts/test-ioa2-bindings-d94.py after changing the amplifier code, the AudioReach packets or the bindings generator.

### Development findings {#audio-findings}

- NativeIOA2Audio's thunks \(drivers/NativeIOA2Audio/abi/ios27-24A446/IOAudio2Bindings.S\) are iPad fileset addresses. scripts/gen-ioa2-bindings-d94.py finds the same 46 targets in the iPhone17,2 kernelcache by content during the kernel build: the IOAudio2Device vtable by the compiled vtable's 197 diversities, each method at its slot, D2 at slot 0, C2 as the function that calls IOService's constructor and stores the vtable. The D94 kernelcache has two runs with those diversities \(a subclass that adds no virtual method\); only IOAudio2Device's has a constructor that calls IOService's, and the iPad offsets break any remaining tie. Each kext calls IOService's constructor through its own authenticated stub, so the generator follows stubs to their target, and IOAudio2Device's two identical constructor bodies \(C1, C2\) count as one, the first taken as on the iPad. Checked by hand against the D94 kernelcache: vtable 0xfffffff008272528, C2 0xfffffff009f85bf0, 45 of 46 targets at the iPad offsets.
- The stock machine driver links the amplifiers to the senary back ends, MI2S-LPAIF\_WSA-RX-PRIMARY and TDM-LPAIF\_WSA-RX-PRIMARY \(4 slots, 32-bit or 16-bit for FS19xx; asoc/pineapple.c, msm\_common.c\): in AudioReach that is LPAIF type 2 \(WSA\), interface 0. The PRM bit clocks are CLOCK\_ID\_SEN\_MI2S\_IBIT 0x10b and CLOCK\_ID\_SEN\_TDM\_IBIT 0x20b \(TDM attribute 4, invert couple no\).
- AW882xx parts \(ids 0x1852, 0x2013, 0x2032, 0x2055, 0x2071, 0x2113\) reset to 48 kHz, 64 fs, 32-bit I2S; the probe sets only the channel and runs the stock start order without the vendor's register container \(aw882xx\_acf.bin\), so there is no speaker protection tuning; amethyst-audio-atten keeps 6 dB of headroom by default.
- On the phone \(gpu42-16kaud, adsp=2 amethyst-audio=7\) both amplifiers failed their first transfer and the probe stopped at stage 40 \(\[audio\] i2cfail=2\). Stock retries each amplifier transfer 5 times 5 ms apart, sleeps 3 s and tries again \(aw882xx\_i2c\_read/write, fsm\_i2c.c\), holds reset low 10 ms \(fsm\_ext\_reset\) and reads the FS1945 id even when the Awinic id read fails \(aw882xx\_i2c\_probe\); the probe now does the same.
- Second phone run \(gpu42-16kaud2\): both FS1945 parts answered after the retries and the DSP took the graphs, but no buffer came back \(sent=12 done=0\) and the tone graph's start failed. The stock FourSemi back end \(odm etc/backend\_conf\_fs.xml\) runs TDM-LPAIF\_WSA-RX-PRIMARY at 96 kHz with 4 x 16-bit slots \(6.144 MHz bit clock\), so the port now runs at 96 kHz with FS19xx parts \(amethyst-audio-rate; iOS's 48 kHz frames are sent twice\) and amethyst-audio-prm bit 4 \(on by default\) votes the WSA core clock \(PRM 777 at 19.2 MHz, the stock DT's clock\_audio\_wsa\_1\).
- Third phone run \(gpu42-16kaud3\): the PRM accepted the LPASS core and the 6.144 MHz TDM bit clock and refused clock 777, so that vote is gone. Every first GRAPH\_START failed \(status 1\) and the retry answered success without running \(sent=8 done=0\); the driver now stops both subgraphs after a failed start and names the failing one \(\[audio-diag\] sg=\). The stock calibration \(odm Mise\_acdb\_cal\_fs.acdb, TDM sink instance 0x4b37\) has our interface values \(LPAIF\_WSA 0, 4 x 16-bit slots, mask 3, delay 1\) plus two parameters we did not send, 0x0800106A = 2 \(1 on the TDM source: read as the data line mask\) and 0x0800113C = &\#123;0, 0, 4, 0&\#125;, and puts the sink's container at position 4; the graph now does the same \(amethyst-audio-lanes\). Not yet run on the phone.
- Haptics on gpu42-16kaud3: linked and offered \(\[audio-ioa2\] ep=30001\) but no Actuator endpoint, so its start failed; the \[haptics\] row was hidden because its tag was in no log group. It is in the log-audio group now.
- Phone run gpu42-16kaud7: the DSP plays in real time \(100 periods a second, no errors, all periods returned\) and iOS fills the ring, but there is no sound and both FS1945 parts read status 0 \(register 0x00, no PLL bit\) while playing: the bit clock does not reach them. The port's LPI pins were written before the DSP was up, without the LPASS core vote and without the output enable; the stock pinctrl-lpi.c writes them only under that vote and sets output enable \(bit 9\) and output high for the DT's output-high. AmethystAudioProbe.cpp now sets them after the vote and at every start, reads them back, samples them while playing and logs the FS1945 state in \[amps\]. The fix has not run on the phone yet.
- FS1945 parts answer 0x2900 at register 0x03. Their register tables come only from the vendor preset \(fs19xx.fsm\); the probe validates its CRC-16/ARC and writes the common and music tables for the part's address, as fs19xx\_reg\_init does.
- Haptics on gpu42-16kaud7: the motor played \(plays=1, no bus failure\) and nobody felt it: 200 ms of wave 11, whose peak is 44 of 127, at half gain with the boost bypassed. aw86927\_haptic\_init's register setup \(gain register in use, motor protection, brake and detection settings\), the battery compensation and the f0 trim were missing too; AmethystHaptics.c now has them. iOS sent no samples because audiomxd starts its haptic engine \(AudioToolbox AudioToolboxServerInit, HapticServerManager\) only with DeviceSupportsClosedLoopHaptics \(closed-loop in /product/haptics, which our device tree lacked\), the actuator's virtual device, and a registered service of class AHSFirmwareReadyNotifier \(IOServiceMatching, so a property of that name, as NativeIOA2Audio 7b8692f sets, does not match\). The D94 profile now has Apple's /product/haptics and acoustic-id and AmethystHapticsReady.cpp publishes the class. Not yet run on the phone.
- The haptics bus follows the stock drivers' I2C policy: each transfer tried twice 2 ms apart \(aw\_haptic.h AW\_I2C\_RETRIES\), the part's id read up to 5 times after the reset pulse \(awinic\_parse\_chipid, sih688x\_probe\), since the amplifiers on this board NACK their first transfers after reset.
- The three motor drivers share one library \(aw8697\_haptic.bin: checksum, RAM base, image\) and one effect numbering: vib\_effect\_id\_boundary is 10 on every node, and a timed or constant vibration loops wave 11 in RAM loop mode with the boost bypassed \(aw8697\_haptic\_play\_effect\_seq, aw86927\_haptic\_play\_effect\_seq, si\_haptic haptic.c\). AmethystHaptics.c plays iOS's Actuator envelope that way, its gain \(0..0x80 on all three parts\) following the envelope.
- drivers/NativeIOA2Audio/.gitignore keeps build/, the output of the vendored driver's scripts/run\_host\_tests.sh, out of the tree.
- Stock's FS1945 speaker protection is a FourSemi module inside the ADSP firmware \(fs\_algo\_\* and CAPI\_PARAM\_FSADSP\_\* strings in adsp.b36\), fed by V/I feedback on TDM-LPAIF\_WSA-TX-PRIMARY \(resourcemanager\_volcano\_mtp.xml: 4 channels, 96 kHz, 16-bit\) and the speakers' calibrated Re25. This driver runs neither; AmethystGuard.c only reacts to the parts' own fault bits.
- Not run on hardware: the senary port settings, the amplifier start sequences and the D94 bindings are checked on the host only.

### Completion criteria {#audio-completion}

- Each declared route carries the selected audio format through playback or capture and handles start/stop correctly.

### Current limits {#audio-limits}

- No earpiece \(Receiver\) or headphone route. The microphone, the fault guard and the limiter are host-tested only.
- AW882xx parts run without the vendor's tuning container.
- Haptics: one long wave with a gain envelope, and on the AW86927 the stock click \(wave 1\) at a sharp start; no other short effects, no RTP streaming. The AW8697 and SIH6887 have no f0 calibration and no battery-voltage gain compensation.

### Next action {#audio-next_action}

- Boot adsp=2 amethyst-audio=7 and read the \[audio\], \[amps\] and \[audio-ioa2\] rows; if the tone is silent, try amethyst-audio-bus=0x21 \(I2S on data line 1\) or =2 \(TDM\).
- Boot amethyst-audio=1 amethyst-haptics=3 with aw8697\_haptic.bin in the add-on: the 200 ms buzz and \[haptics\] st=70 show the motor path; then check that iOS vibrations reach it \(plays= grows\).

### Evidence {#audio-evidence}

- `host`: [PASS: AW882xx \(6 variants\), FS19xx preset and power, AudioReach TDM and WSA I2S packets; the AW variant table matches Xiaomi's aw882xx\_pid\_\*\_reg.h \(with --modules\).](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/check-amethyst-audio-host.py)
  Command: <code>python3 scripts/check-amethyst-audio-host.py --modules ../android_kernel_xiaomi_sm7635-modules</code>. Revision: `66b88f07ee8153da3c54388a090170260482e750`.
- `host`: [PASS: AW8697, AW86927 and SIH6887 register model \(identification, DT settings, library upload and read-back, loop play, gain, stop\); 55 register addresses match the stock drivers' headers \(with --kernel\).](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/check-amethyst-haptics-host.py)
  Command: <code>python3 scripts/check-amethyst-haptics-host.py --kernel ../android_kernel_xiaomi_sm7635</code>. Revision: `4b13b80654a51e7cdfeabf04b0629f0ef9f0c3c5`.
- `host`: [PASS: on a synthetic kernel image with a second, subclass vtable of the same layout, the generator finds IOAudio2Device's vtable, C2, D2 and all 46 thunk targets and writes the bindings.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/test-ioa2-bindings-d94.py)
  Command: <code>python3 scripts/test-ioa2-bindings-d94.py</code>. Revision: `f1562e0d4f7f62d303e94b74e023e9f6f1b6776a`.

## Power {#power}

`implemented`

### Hardware and dependencies {#power-inputs}

- ApplePMGR provider required by AMFI; RPMh votes for touch and GPU clocks.

### Configuration {#power-configuration}

- sheng-pmgr=2; package/ShengPlatformPower.cpp built by scripts/build-amethyst-platform-power.py.

### Procedure {#power-procedure}

- Build the kernel; the platform power archive is linked from board.toml archives.

### Development findings {#power-findings}

- The D94 bring-up includes GPU and CPU power probes; sustained thermal/clock behavior remains unqualified.
- package/AmethystThermal.cpp reads both TSENS controllers through read-only mappings and publishes limits that only lower the CPU and GPU maximum; host-tested \(scripts/test-amethyst-thermal.py\), not run on the phone.
- The guarded ApplePMGR provider only publishes what AMFI needs; unimplemented power operations panic rather than touch unqualified registers.
- watchdogd traps without a backend, so the Data seed disables it.
- GPU power-up \(CX GDSC, SMMU vote clock, GMU votes\) runs from GpuPowerProbe modes 1-19; scripts/log/check-gpu-power.c covers the GMU pool round trip on the host.
- The CPU and GPU also slow down at 41, 43 and 45 degrees of battery temperature, since the silicon limits were never reached while the phone went from 39.5 to 44.2 degrees in 17 minutes.

### Completion criteria {#power-completion}

- Declared power controls and battery readings match observations; each claimed sleep/resume transition restores its dependent peripherals.

### Current limits {#power-limits}

- No battery, charging, suspend or watchdog backend.

### Next action {#power-next_action}

- Inventory the battery manager interface and add a watchdog backend.

### Evidence {#power-evidence}

- `source`: [Guarded ApplePMGR provider.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/package/ShengPlatformPower.cpp)

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- XNU xnu-12377 with arch, soc, os and device patch series; iPadOS 17.7.11 21H461 kernelcache for prelink.

### Configuration {#packaging-configuration}

- Payload FAT32, 80 MiB; embedded in the Android v4 boot image.

### Procedure {#packaging-procedure}

- ./unixnu build kernel -D ../UniXNU-amethyst
- ./unixnu build payload --unique-chip-id &lt;hex&gt; --uefi ../uefi-amethyst --edk2 ../uefi-amethyst/Mu\_Basecore -D ../UniXNU-amethyst
- For test images: compile -&gt; link -&gt; prelink -&gt; scripts/log/pack-log.py.

### Development findings {#packaging-findings}

- The iOS 27 board archive \(build-gop-legacy-display-27.py\) carries the audio objects too; the audio endpoints and speaker path stay off unless amethyst-audio is set.
- The same archive carries the vibration motor objects \(AmethystHaptics.c, AmethystHapticsProbe.cpp\); they stay off unless amethyst-haptics is set and amethyst-audio publishes.
- D94 images are packed for RAM-only boot with volatile Data and extracted to verify their actual contents.
- D94 GPU qualification checks pristine source revisions before applying the board recovery patch.
- The qualification recipe applies the no-replay-on-context-fault patch after the original recovery-isolation patch.
- The GPU qualification archive also captures the stalled job's queue, ASID and mapping handles before the reset rewrites the ring.
- The qualification recipe includes an opt-in A810 recovery control that skips the stalled job on the first reset.
- GPU archive staging applies the client pacing patch after the pinned A810 recovery patches; target qualification is pending.
- Object qualification patches only its pinned A810 board-source copy so required reset MMIO failures stop recovery at the failing step; the checked sequence passed host fixtures but has not been built for the target.
- Test kernels use the unchanged original pe\_init.o object; hand-assembled pe\_init flags caused an earlier regression.
- pack-log.py --aks adds sheng-aks=1; --fb-gpu adds sheng-fb-gpu=1 sheng-vsync=120 and requires --gpu-addon.
- The GPU archive pinned in scripts/prepare-d94-gpu-link.py is older than patches/native-adreno: a810-map-here and a810-accelerator-class-family need it built and qualified again.
- patches/gpu-board/a810-real-clock.patch applies after the thermal and rest-level patches; it is a diagnostic and not in scripts/d94-gpu-compile.py.
- patches/gpu-board/a810-bank-bit-lpddr4.patch and a810-packed-scanout.patch are in the tested local GPU archive but not in scripts/d94-gpu-compile.py; a810-submit-retry.patch is in both.

### Completion criteria {#packaging-completion}

- Kernel and prelink succeed, payload contains all declared inputs, and the boot image matches the bootloader format and size limit.

### Current limits {#packaging-limits}

- pack-log.py needs the local owner-union baseline and firmware shim; this is packaging replay, not a portable build.

### Next action {#packaging-next_action}

- Make the hardware-tested image reproducible from a clean checkout plus documented local inputs.

### Evidence {#packaging-evidence}

- `device`: [Redmi Note 14 Pro+ 5G \(amethyst\), iPadOS 17.7.11 21H461: image amethyst-cpu-present-scale2 \(SHA-256 6913b06f...\) reached the Apple UI on 2026-11-02; kernel UUID E37ABB7B-1B56-31D9-9351-90EDCD61DEDB; 144 log rounds, zero write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `140c844d1118e55e570d2f0ee39113d7635bf211`.
- `device`: [V52 \(staging amethyst-addon2-v52, SHA-256 b1a1c8ab...; kernel kernel-swapdiag-v49, add-on c8d14d93...\): iPadOS 17.7.11 reaches the home screen without the lock screen; GPU-composited UI renders correctly; swaps every \~15 ms, done in 10-11 ms; 326 s, 162 log rounds, 0 write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `8bd7b0d9f312ac5ade7fcacd1404a6e5b4acb7fa`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- LineageOS Recovery with adb; the last 32 MiB of the unixnu partition as the log window.

### Configuration {#diagnostics-configuration}

- sheng-log=1 \(test images\) writes the message buffer and periodic snapshot slots to the log window.
- usb=N or /chosen amethyst-usb=N \(off without it\): the kernel log as a USB serial device, in steps \(package/usb/UsbHw.h\). Host-tested only.

### Procedure {#diagnostics-procedure}

- Boot the image, reboot to recovery, run python3 scripts/log/pull-log.py --out &lt;dir&gt; --serial &lt;serial&gt;, read latest.txt, slots.txt and msgbuf.txt.

### Development findings {#diagnostics-findings}

- sheng-lite also disables com.apple.cameracaptured \(BootWatchdogPolicy.c\): there is no camera driver, the D94 kernel has no PE\_builtin\_boot\_args hook so the builtin sheng-disable-jobs never applied, and gpu42-16kaud's cpu-top rows showed it at 80-100 % of a core \(peak 194 %\) from 20 s to 226 s, including while the keyboard froze.
- BootLog.c prints \[audio-ioa2\] beside \[audio\] and \[amps\]: whether the NativeIOA2Audio endpoints were published, which, the Speaker starts and periods taken from its ring, the port and the FS19xx preset size \(audio/AmethystAudioProbe.cpp\).
- BootLog.c prints \[haptics\] when amethyst-haptics is set: the motor bring-up stage, which part answered, the library bytes in its RAM, loops started, envelope samples from iOS, the last gain and bus failures.
- BootLog.c prints \[audio-diag\] once the speaker path picks a port: the first DSP command that failed and its status \(-60 no answer\), the DSP's error results \(count, last opcode and status\), the subgraph whose prepare or start failed first, the port rate and which amplifiers loaded the FS preset; \[audio-ioa2\] ep bit 16 says the haptics code is linked and bit 17 that it offered its operations.
- \[audio\] i2cfail counts every failed amplifier transfer, the stock-style retries included, so a value above zero with st past 40 means the parts answered after retrying.
- addon-trustcache.py addfiles stores fs19xx.fsm and aw8697\_haptic.bin uncompressed, like the Wi-Fi firmware: the kernel's add-on reader \(AmethystWifiAddonFiles.cpp\) returns only stored blocks, so a compressed preset reads as missing \(\[audio-ioa2\] fsm=-1, \[haptics\] ram=-10\).
- addon-trustcache.py add, addfiles and adddir keep the packed bytes of every entry whose mode and data are unchanged: the ADSP firmware \(adsp.\*\) was stored by another tool and is read in place, so recompressing it would break adsp=2 \(battery and the speaker path\). On the gpu42-16kc add-on, addfiles fs19xx.fsm aw8697\_haptic.bin left all 126 existing entries byte-identical.
- scripts/bringup-24A446/adt-product-props.py writes the D94 profile's /product tables \(the button locations\) into an existing kernel.macho.adt, since the RAM images reuse a packed payload's ADT.
- D94 adds current-boot GPU and display logs, prelink checks and host fixtures for the D94 ABI and timing. Swap logs distinguish missing offer timestamps from observed retirements.
- The D94 GPU log places per-client pacing counters alongside global display-copy totals without treating the copies as app-specific.
- scripts/log/analyze-swap-stages.py joins swap timelines across slots by swap number and compares head-of-ring fence durations in slow and fast slot intervals.
- WPSS stage 4 row 40 retains the last OPEN header, bounded name prefix and ignored-OPEN count alongside the row 42 result.
- WPSS stage 5 row 41 reports whether the first queued peer frame advertises receive buffers, without advancing the FIFO.
- WPSS stage 6 row 41 reports one-shot receive status, whether a local intent was sent, payload bytes and the last command observed.
- WPSS mode 8 adds a bounded QRTR version 1 control-packet check to the one-shot receive logs; it does not perform service discovery.
- WPSS mode 10 row 34 reports chip, board, SoC and firmware identity from CAP; row 35 the DEVICE\_INFO register window, the board file used and the WLFW address; row 42 the step reached, any QMI error and the indications received.
- WPSS mode 9 row 40 reports QRTR HELLO state, remote node, packet counters, the service count, the WLFW entry and the received control types; row 41 the GLINK counters; rows 36-39 list announced services as service/instance@node:port.
- WPSS stage 7 row 41 reports receive status, requested intent size and count, grant, receiving intent ID, payload bytes, last command, READ\_NOTIF count and the first two payload words.
- The recovery relink verifies the downloaded qualification digest, all GPU archive members and private-header provenance before linking.
- The context-fault replay relink pins both the encrypted artifact and archive digest from qualification run 45546635968.
- The recovery log retains a pre-reset job snapshot independently of later fence wait timeouts. The switch-wait relink pins both digests from qualification run 46059111589.
- The panic hook does not write UFS; periodic writes continue during normal operation.
- The log is found by partition name in recovery because this device keeps its root image in a split partition.
- Row 48 shows the swap rejection reason \(why=, surface format and planes\) once a swap is refused.
- scripts/log/check-goodix-diff.c held its swipe 600 frames, which reached the iOS 27 header's 600-frame stuck limit; it now holds short of either header's limit and passes against package/touch \(scripts/test-touch-typing.py\).
- boot-ui-trace=2 follows sharingd and WebKit's processes, and \[cpu top\] adds the user stack of one of the four busiest threads per pass.
- \[gpu real MHz\] shows the measured GPU clock per level \(CP cycle counter\), and \[gpu dcvs\] names the A810's own speeds; the older labels were another phone's. In kaud67 the highest reading was 1050 MHz; readings fell to 2 MHz under load, so low values are not the clock.

### Completion criteria {#diagnostics-completion}

- Each claimed milestone has a reproducible command, a matching source/image revision and an accessible result.

### Current limits {#diagnostics-limits}

- Raw boot logs are kept locally and are not published as artifacts.

### Next action {#diagnostics-next_action}

- Publish redacted boot logs for each milestone as release or CI artifacts.

### Evidence {#diagnostics-evidence}

- `device`: [Redmi Note 14 Pro+ 5G \(amethyst\), iPadOS 17.7.11 21H461: image amethyst-cpu-present-scale2 \(SHA-256 6913b06f...\) reached the Apple UI on 2026-11-02; kernel UUID E37ABB7B-1B56-31D9-9351-90EDCD61DEDB; 144 log rounds, zero write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `140c844d1118e55e570d2f0ee39113d7635bf211`.
- `device`: [V52 \(staging amethyst-addon2-v52, SHA-256 b1a1c8ab...; kernel kernel-swapdiag-v49, add-on c8d14d93...\): iPadOS 17.7.11 reaches the home screen without the lock screen; GPU-composited UI renders correctly; swaps every \~15 ms, done in 10-11 ms; 326 s, 162 log rounds, 0 write errors.](https://github.com/IOS4Amethyst/UniXNU-amethyst/blob/b3e156b112565f45cebd78af8533a817a2862b55/scripts/log/WORKING-BOOT.md)
  Command: <code>fastboot -s &lt;serial&gt; boot &lt;image&gt;.img (RAM only); in LineageOS Recovery: python3 scripts/log/pull-log.py --out &lt;result-dir&gt; --serial &lt;serial&gt;</code>. Revision: `8bd7b0d9f312ac5ade7fcacd1404a6e5b4acb7fa`.

</div>
