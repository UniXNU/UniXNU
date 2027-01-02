# Microsoft Surface Pro X \(poipu, SQ1/SQ2 SC8180X ARMv8.2-A, Adreno 680.1\) native UEFI bare-metal macOS 27.3

[lhf1a/UniXNU-poipu](https://github.com/lhf1a/UniXNU-poipu)

<div v-pre>

Microsoft Surface Pro X \(poipu, SQ1/SQ2 SC8180X ARMv8.2-A without hardware PAC, Adreno 680.1\) booting native UEFI bare-metal macOS 27.3 \(26C5035r\) with 4 KiB pages, offline arm64e-to-arm64 lowering and EL0 fast-path ISA emulation, NativeMetal-A680 GPU acceleration, DPU51 2880x1920@60Hz direct scanout, native NVMe root and Data volumes, onboard WCN3990 Wi-Fi and WCN3998 Bluetooth, built-in speaker audio, USB 2.0 HS/ECM/HID, SSAM Type Cover input, and Venus 5.2 video decode.

Source record: [porting.toml](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/porting.toml), `4591772b01481ada03ddcbf82afe849c9e566664`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `device-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `device-verified` |
| [Memory and DMA](#memory) | `device-verified` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `device-verified` |
| [Input](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [Network](#network) | `device-verified` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `SoftwareAES`, `AppleKeyStoreState`.

### Hardware and dependencies {#configuration-inputs}

- Qualcomm SC8180X \(Microsoft SQ1 / SQ2, ARMv8.2-A Kryo 495 without hardware PAC\) with 8 GiB or 16 GiB RAM.
- Target OS profile macos-27.3-26C5035r \(Mac17,11 identity base\) with Surface Pro X ADT branding and Base34 serial number.
- Core framework fork lhf1a/UniXNU pinned at dd88a442a79e53af0d7c37a8d3e757ba637365fa \(synced to UniXNU/UniXNU 061e9f2b\) and userspace GPU driver lhf1a/NativeMetal-A680 pinned at 6096ca901bd31a13b0809d507dd0636273c97fc8.
- SoftwareAES and AppleKeyStoreState \(aks=1, aks-sls=3\) for non-Apple hardware security services.

### Configuration {#configuration-configuration}

- Root board.toml \(schema\_version = 2\) selects board name poipu, SoC SC8180X, os\_profile macos-27.3-26C5035r, and defconfig spx\_native\_macos27\_defconfig.
- feeds.toml and unixnu.lock pin lhf1a/UniXNU, lhf1a/NativeMetal-A680, and Apple OSS kernel and library revisions.
- configs/spx-graphics.json records the A680.1 chip\_id \(0x06080001\), 4096-byte page size, UBWC 3, plain arm64 policy, and runtime\_fallback = false.
- configs/spx-a680-rollback.sha256 pins the six verified rollback payload artifacts \(1b8fd19e kernel baseline\).

### Procedure {#configuration-procedure}

- Validate board.toml, feeds.toml, unixnu.lock, and porting.toml with python3 scripts/porting-record.py check --device . from UniXNU.
- Verify rollback hashes with sha256sum -c configs/spx-a680-rollback.sha256 inside the rollback slot.
- Review upstream deltas periodically with python3 scripts/review-upstreams.py.

### Development findings {#configuration-findings}

- SC8180X lacks ARMv8.3 PAC, LRCPC2, FJCVTZS, FRINTTS, and SHA512 instructions; staying on plain arm64 with 4 KiB pages and offline pauth lowering avoids \[UNDEF-PAC\] traps.
- Keeping 4 KiB page-table overhead bounded \(SourceRootPolicies reclamation, cs-lazy=1, bounded kt\_fixed\_zones=120, vm\_compression\_limit=1048576\) preserves compatibility across both 8 GiB and 16 GiB SQ1/SQ2 units.
- Baseline decision keeps macOS 27.3 \(26C5035r\) aligned with upstream UniXNU rather than downgrading to older macOS releases.

### Completion criteria {#configuration-completion}

- All source pins in feeds.toml, unixnu.lock, and configs/upstream.lock.json resolve cleanly.
- Every selected component and catalog dependency is assigned to a structured area in porting.toml.
- Hardware boots macOS 27.3 with zero \[UNDEF-PAC\] traps and verified rollback manifests.

### Current limits {#configuration-limits}

- Persistent Keystore / xART \(IOAESAccelerator + AppleNVMeEAN\) is not yet implemented.
- Automated GitHub Actions full macOS payload packaging is not yet enabled because builds depend on a local macOS 27.3 SDK and IPSW cache.

### Next action {#configuration-next_action}

- Evaluate persistent Keystore / xART support \(IOAESAccelerator + AppleNVMeEAN\) and trim noisy background daemons \(lskdd, fairplayd, mobileactivationd\) via spx-trim-daemons=1.

### Evidence {#configuration-evidence}

- `source`: [Format 2 board configuration for poipu \(SC8180X, macos-27.3-26C5035r\) with pinned component list and kernel arguments.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/board.toml)
- `device`: [Verified 6-file SQ2 rollback baseline \(native.macho 1b8fd19e, DarwinBootN.efi 278a791f, ADT 8fee54ff, gpuaddon 878ea93f, trustcache 50d7c681, unixnu.toml 3dbcc862\).](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/configs/spx-a680-rollback.sha256)
  Command: <code>sha256sum -c configs/spx-a680-rollback.sha256</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Stock Microsoft Surface Pro X Project Mu UEFI firmware.
- TravMurav/slbounce EL2 takeover mechanism via tcblaunch.exe at ExitBootServices.
- UniXNU/DarwinBoot UEFI-to-XNU loader with 128 excluded memory slots and spx-boot.log telemetry.

### Configuration {#firmware-configuration}

- spx-el2-boot.efi runs slbounce to hand off native EL2 before chaining DarwinBootN.efi.
- DarwinBootN.efi configures excluded\_memory\_slots = 128 to protect SC8180X firmware carveouts \(0x85500000 to 0x9ab00000\) and hands off the stock 2880x1920 UEFI GOP framebuffer.
- One-shot test boots on partition SQ2PROBE use a 1024-byte GRUB environment block \(ramonce.env\) with SpxRam BusyBox rescue fallback.

### Procedure {#firmware-procedure}

- Build spx-el2-boot.efi with python3 device/UniXNU-spx-native/scripts/build-spx-el2-launcher.py.
- Build DarwinBootN.efi with python3 device/UniXNU-spx-native/scripts/build-spx-native-darwinboot.py.
- Stage DarwinBootN.efi and unixnu.toml into SQ2PROBE and verify SHA-256 readback before arming ramonce.env.

### Development findings {#firmware-findings}

- Stock Project Mu UEFI boots Windows in EL1 unless slbounce intercepts ExitBootServices via tcblaunch.exe to reclaim EL2 for clean stage-1 SMMU and timer setup.
- Secondary CPUs require an explicit EL2-to-EL1 drop patch \(14-spx-secondary-el2-drop.patch\) during PSCI wakeup.
- 128 excluded memory slots are required to cover all SC8180X TrustZone, MPSS, ADSP, and PIL reserved regions without overlapping XNU DRAM ownership.

### Completion criteria {#firmware-completion}

- Stock UEFI chains spx-el2-boot.efi into DarwinBootN.efi at EL2, hands off GOP and ADT, and preserves all reserved firmware regions.

### Current limits {#firmware-limits}

- Requires stock Surface Pro X UEFI with Secure Boot disabled; stock Windows and Android partitions are left untouched.

### Next action {#firmware-next_action}

- Keep DarwinBootN.efi synced with upstream UniXNU/DarwinBoot improvements while preserving 128-slot exclusion and SpxRam one-shot recovery.

### Evidence {#firmware-evidence}

- `source`: [Native EL2 launcher source integrating slbounce takeover before DarwinBootN.efi handoff.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/package/spx-el2-boot-main.c)
- `device`: [Verified stock Project Mu UEFI -&gt; spx-el2-boot.efi \(EL2\) -&gt; DarwinBootN.efi -&gt; macOS 27.3 boot chain on SQ1/SQ2 hardware.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/docs/SPX-CHECKPOINT-20261219.md)
  Command: <code>python3 device/UniXNU-spx-native/scripts/build-spx-native-darwinboot.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmDTPlatform`, `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- 8-core Qualcomm SC8180X Kryo 495 cluster \(4x Cortex-A55 + 4x Cortex-A76, up to 2.99 GHz on SQ1 and 3.15 GHz on SQ2\).
- ARM GICv3 interrupt controller, 19.2 MHz XO generic timer scaled via timebase-hz=24000000, and PSCI SMC CPU wakeup.
- ARMv8.2-A ISA without hardware PAC, LRCPC2, FJCVTZS, FRINTTS, EOR3, SB, or SHA512.

### Configuration {#cpu-configuration}

- board.toml includes ArmDTPlatform and ArmCpu with kernel\_args timebase-hz=24000000, timebase-user=1, and -no\_slto\_panic.
- XNU patches implement MPIDR masking \(13-spx-smp-mpidr-mask.patch\), secondary EL2 drop \(14-spx-secondary-el2-drop.patch\), SMP cache/SR race fix \(15-spx-smp-cache-and-sr-race.patch\), TLBI errata \(17-spx-smp-tlbi-errata.patch\), and EL0 assembly fast-path emulation for LRCPC2, FJCVTZS, EOR3, SB, FRINTTS, SHA512, JIT-PAC, and USER-PAC.

### Procedure {#cpu-procedure}

- Run host ISA emulation unit tests in device/UniXNU-spx-native/tests/test\_spx\_lrcpc2.c, test\_spx\_sha512.c, and test\_spx\_pac.c.
- Build and verify kernel binary with pauth/prove\_kc27\_code.py --pac-only.
- Boot SQ2 hardware and inspect sysctl and EL0 fast-path telemetry counters.

### Development findings {#cpu-findings}

- Offline arm64e-to-arm64 lowering combined with EL0 assembly fast-path ISA emulation achieves 99.996% LRCPC2 fast-path hit rate and 100% FJCVTZS fast-path hit rate on live SQ2 desktop workloads \(9.08M LRCPC2 and 6.81M FJCVTZS hits in a 5-second window\) with zero \[UNDEF-PAC\] traps.
- Standardizing timebase-hz=24000000 with timebase-user=1 aligns Apple userland Mach absolute time expectations with the 19.2 MHz SC8180X counter.

### Completion criteria {#cpu-completion}

- All 8 CPU cores online with SMP scheduling, GICv3 interrupts, IPIs, CPUFreq/TSENS thermal scaling, and zero \[UNDEF-PAC\] traps.

### Current limits {#cpu-limits}

- Rosetta 2 \(x86\_64 translation\) requires AIDR\_EL1 reporting and FLAGM \(CFINV/RMIF/SETF8/SETF16\) emulation, which are not yet implemented.

### Next action {#cpu-next_action}

- Prototype AIDR\_EL1 spoofing and FLAGM instruction emulation in the EL0 assembly fast path for Rosetta 2.

### Evidence {#cpu-evidence}

- `host`: [Host unit tests covering LRCPC2, FJCVTZS, SHA512, and PAC instruction lowering and emulation.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/test_spx_lrcpc2.c)
  Command: <code>cc -O2 device/UniXNU-spx-native/tests/test_spx_lrcpc2.c -o /tmp/test_spx_lrcpc2 &amp;&amp; /tmp/test_spx_lrcpc2</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.
- `device`: [SQ2 live telemetry: undef\_pac\_count=0, refused\_op26\_count=0, lrcpc2\_fast=9083253/9083651 \(99.996%\), fjcvtzs\_fast=6809030/6809030 \(100%\).](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/qq-isa-fast-20261225/manifest.json)
  Command: <code>python3 -B device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/qq-isa-fast-20261225/build-combined.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.

## Memory and DMA {#memory}

`device-verified`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- 8 GiB or 16 GiB LPDDR4X DRAM starting at 0x80000000 with SC8180X PIL/TZ/MPSS/ADSP reserved carveouts.
- ARM MMU-500 apps\_smmu and gpu\_smmu using 4 KiB Stage-1 page tables via ArmSmmu4K.
- 4 KiB XNU kernel page tables with Jetsam, compressor, and fixed-zone tuning.

### Configuration {#memory-configuration}

- board.toml sets dram\_base = 0x80000000, dram\_size = 0x400000000, owned\_memory\_size = 0x100000000, and excluded\_memory\_slots = 128.
- DTS sc8180x-surface-pro-x.dts encodes reserved-memory regions and SMMU stream IDs for NVMe, USB, GPU, Wi-Fi \(cb=8, smr=12\), and Venus.
- XNU patches 09 through 12 tune 4 KiB memorystatus, pageout balance, and idle compressor behavior.

### Procedure {#memory-procedure}

- Generate the Surface Pro X ADT from sc8180x-surface-pro-x.dts using device/UniXNU-spx-native/scripts/make-spx-native-adt.py.
- Verify ArmSmmu4K context-bank allocation and zero GFSR faults across NVMe, GPU, and Wi-Fi DMA workloads on SQ2.

### Development findings {#memory-findings}

- SC8180X firmware owns specific SMMU context banks; reserving firmware-owned banks prevents hypervisor or PIL faults.
- WCN3990 SNOC Wi-Fi attaches cleanly to apps\_smmu \(cb=8, smr=12, gfsr=0\) alongside NVMe and Venus SMR pre-installation.
- Bounding kt\_fixed\_zones=120 and vm\_compression\_limit=1048576 keeps 4 KiB macOS 27.3 stable on both 8 GiB and 16 GiB units.

### Completion criteria {#memory-completion}

- All reserved firmware carveouts are excluded from XNU ownership, and NVMe, GPU, USB, and Wi-Fi DMA operate over ArmSmmu4K without memory corruption.

### Current limits {#memory-limits}

- Observed intermittent SMMU FSR=0x400 diagnostic counter under heavy OpenGL/QQ testing; root cause remains under investigation.

### Next action {#memory-next_action}

- Isolate the remaining SMMU FSR=0x400 event source observed during QQ and OpenGL diagnostic runs.

### Evidence {#memory-evidence}

- `source`: [SC8180X Surface Pro X DTS defining DRAM layout, reserved-memory carveouts, and SMMU stream mappings.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/dts/sc8180x-surface-pro-x.dts)
- `device`: [SQ2 live verification of 16 GiB RAM, 4 KiB XNU page tables, and ArmSmmu4K Wi-Fi DMA \(cb=8, smr=12, gfsr=0\).](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/TODO.md)
  Command: <code>python3 device/UniXNU-spx-native/scripts/make-spx-native-adt.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.

## Storage and root {#storage}

`device-verified`

Components: `RamBlock`, `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- Internal PCIe NVMe SSD on SC8180X PCIe2 root complex \(plus external USB-NVMe fallback for early bring-up\).
- VerifiedRoot \(VROOTB01\) three-window read-only macOS 27.3 root volume and persistent APFS Data volume.
- RamBlock for early boot and SpxRam rescue.

### Configuration {#storage-configuration}

- board.toml selects RamBlock and VerifiedRoot, root\_match\_volume\_uuid = 84581E99-85BE-4957-AC53-2947E887B3E4, data\_volume\_uuid = 79157BD4-6A8C-45D6-A0EB-11FEA89BDE46.
- Active rollback boot arguments enable staged NVMe DMA and write-back Data mode: spx-nvme-dma=0x079 spx-nvme-late=1 \(fua=false, data-fua=1 removed\).

### Procedure {#storage-procedure}

- Build storage driver objects with python3 device/UniXNU-spx-native/scripts/build-spx-native-storage.py.
- Populate APFS root/Data volumes offline via pauth/write\_apfs\_guest.py and pauth/clone\_macos\_apfs.py without sudo.
- Boot SQ2 from internal NVMe and verify read-only System volume verification and persistent Data writes across reboots.

### Development findings {#storage-findings}

- Disabling forced-unit-access \(fua=false\) on the internal NVMe Data volume in sq2-nvme-data significantly reduced UI stalls while preserving clean sync and reboot persistence.
- Stock Windows and Android GPT partitions remain unmodified; test payloads are confined strictly to SQ2PROBE \(/dev/nvme0n1p4\).

### Completion criteria {#storage-completion}

- Internal NVMe mounts VerifiedRoot and persistent APFS Data volume, boots launchd and WindowServer, and survives write/reboot cycles.

### Current limits {#storage-limits}

- Sleep/resume PCIe link re-training for NVMe is not yet verified because system sleep is deferred.

### Next action {#storage-next_action}

- Validate NVMe link teardown and resume when S3/s2idle power management is brought up.

### Evidence {#storage-evidence}

- `device`: [Hardware-verified internal NVMe staged DMA \(spx-nvme-dma=0x079 spx-nvme-late=1\) and Data volume write-back stability on SQ2.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/window-gpu/stack/nvme/RESULTS.md)
  Command: <code>python3 device/UniXNU-spx-native/scripts/build-spx-native-storage.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.
- `device`: [SQ2 NVMe Data write-back manifest promoted into the verified 1b8fd19e rollback baseline.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/wifi/mpss/pas4/apps428/wlfw30/radio421/sq2-nvme-data/next-nvdata-manifest.json)
  Command: <code>sha256sum -c configs/spx-a680-rollback.sha256</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Surface Pro X 13-inch 2880x1920 eDP panel \(LGD 0x0555, 2.7 Gbps\) handed off by UEFI GOP.
- Qualcomm SC8180X DPU 5.1 display controller and pmc8180c WLED/LPG 9-bit backlight PWM.
- Venus 5.2 \(Iris1\) hardware video decode engine \(no-TZ firmware path\).

### Configuration {#display-configuration}

- GopFramebuffer provides early boot console \(vc-text=1, fb-half=2, fb-bgra=1, offline-legacy-unit-scale=2\).
- DPU51 direct scanout drives 2880x1920@60Hz linear BGRA8 cross-process IOSurfaces with INTF5 vsync pacing.
- Venus 5.2 Stage 1 no-TZ firmware and HFI v4 queue are enabled via spx-venus=1 spx-venus-avc=1 spx-venus-stream=1.

### Procedure {#display-procedure}

- Verify DPU51 async scanout latch cadence using device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/async60/verify.py.
- Verify backlight control and 2880x1920 native HiDPI scaling under WindowServer.

### Development findings {#display-findings}

- DPU51 single-plane direct scanout sustains 59.5 to 60.0 latches/s across drag, frosted glass, and ten-window stress scenes on SQ2.
- A680 is explicitly excluded from A7xx UBWC4 companion scanout paths to keep WindowServer, screenshot, and DPU51 linear contracts consistent.
- Venus 5.2 Stage 1 no-TZ ARM9 startup and HFI v4 stream pipeline initialize cleanly; VideoToolbox provider integration \(Stage 2\) is in progress.

### Completion criteria {#display-completion}

- UEFI GOP console, native DPU51 2880x1920@60Hz scanout, WLED backlight control, and Venus 5.2 Stage 1 HFI pipeline verified on hardware.

### Current limits {#display-limits}

- External Type-C DisplayPort hotplug and dual-display output are not yet wired.
- VideoToolbox H.264/HEVC userspace provider \(Venus Stage 2\) for Safari/QuickTime is still pending.
- Single-plane linear scanout is active; multi-plane direct window promotion remains under development.

### Next action {#display-next_action}

- Complete Venus 5.2 VideoToolbox H.264/HEVC provider \(Stage 2\) and add Type-C DisplayPort hotplug using SC8180X dp\_phy\_intf\_sel=&\#123;1,2&\#125;.

### Evidence {#display-evidence}

- `device`: [Hardware-verified DPU51 2880x1920@60Hz async direct scanout on SQ2.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/async60/RESULTS.md)
  Command: <code>python3 device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/async60/verify.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.
- `source`: [DPU51 plane descriptor and scanout interface shared with NativeMetal-A680.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/package/graphics/SpxDpuPlanes.hpp)

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- Surface System Aggregator Module \(SSAM\) over UART15 for Type Cover keyboard, touchpad, lid switch, and battery.
- SPI-HID touchscreen controller \(SpxTouch, spx-touch=1\).
- Dual USB-C ports \(SC8180X DWC3 / xHCI\) for USB 2.0 HS HID keyboards, mice, and scroll wheels.

### Configuration {#input-configuration}

- SSAM Type Cover keyboard and trackpad plus USB 2.0 HS HID mouse/keyboard/wheel drivers are integrated in the native kernel package.
- SpxTouch is gated by boot argument spx-touch=1.

### Procedure {#input-procedure}

- Build USB and HID input drivers with python3 device/UniXNU-spx-native/scripts/build-spx-native-usb.py.
- Verify USB HID keyboard/mouse/wheel and SSAM Type Cover input on SQ2 hardware.

### Development findings {#input-findings}

- USB 2.0 HS HID keyboards, mice, scroll wheels, and SSAM Type Cover keyboard/trackpad work reliably on SQ2.
- Type Cover touchpad scroll-wheel fix \(sq2-trackpad-cover\) was built separately and needs re-integration onto the 1b8fd19e audio rollback baseline.
- Capacitive touchscreen exhibits ghost touches without palm/noise filtering and needs calibration tables ported from SC8180X touch-calibration.

### Completion criteria {#input-completion}

- USB HID and SSAM Type Cover keyboard and pointer events work cleanly in macOS 27.3 desktop sessions.

### Current limits {#input-limits}

- Type Cover scroll-wheel fix is not yet promoted to the 1b8fd19e rollback baseline.
- Touchscreen palm rejection, noise filtering, and Surface Pen input are pending; USB 3 SuperSpeed 5 Gbit/s is deferred.

### Next action {#input-next_action}

- Re-integrate and hardware-verify sq2-trackpad-cover scroll fix on the 1b8fd19e baseline and add SpxTouch ghost-touch filtering.

### Evidence {#input-evidence}

- `device`: [USB 2.0 HS HID keyboard, mouse, scroll wheel, and ECM network verified on SQ2 hardware.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/usb/TODO.md)
  Command: <code>python3 device/UniXNU-spx-native/scripts/build-spx-native-usb.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.
- `source`: [USB HID input and scroll-wheel integration source.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/package/usb/SpxUsbInput.inc)

## GPU {#gpu}

`device-verified`

Components: `Adreno740`, `NativeMetal`, `AdrenoPM4`, `AdrenoFirmware`, `Sm8550Platform`.

### Hardware and dependencies {#gpu-inputs}

- Qualcomm Adreno 680.1 \(chip\_id 0x06080001, Gen6, 661 MHz\) with a680\_sqe.fw and a680\_gmu.bin firmware.
- NativeMetal-A680 \(https://github.com/lhf1a/NativeMetal-A680, commit 6096ca901bd31a13b0809d507dd0636273c97fc8\) merging upstream UniXNU/NativeMetal 2ff51c48 with consolidated SPX A680 display/graphics overlays and self-contained display headers.
- Adreno740 kernel accelerator \(NativeAdrenoABI\), AdrenoPM4, AdrenoFirmware, and static Mesa compiler libraries \(no Vulkan, Turnip runtime, or metal2vulkan\).

### Configuration {#gpu-configuration}

- NativeMetal-A680 builds plain arm64 \(Cortex-A76, no PAC\) NativeAdrenoMetal.bundle with -DNM\_SPX\_GEN6=1 -DNM\_SPX\_SPARSE\_RA=1 and Rust feature native-metal-v2-ffi/spx-a680.
- lhf1a/UniXNU \(dd88a442\) points submodule drivers/NativeMetal and components.toml directly to lhf1a/NativeMetal-A680@6096ca90.
- Active rollback kernel uses spx-gfx=15 with NativeAdrenoMetal.bundle packaged in native.macho.gpuaddon \(878ea93f\).

### Procedure {#gpu-procedure}

- Build and audit host C++ and Rust suites in lhf1a/NativeMetal-A680: python3 tools/run\_cpp\_tests.py and cargo test --lib --locked --offline --workspace --features native-metal-v2-ffi/spx-a680.
- Run Gen6 VFD and rotation packet verification via device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/gen6-four/host.sh.
- Build arm64 NativeAdrenoMetal.bundle on Apple Silicon via NFS and audit binary dependencies with python3 -B scripts/spx-graphics.py audit.

### Development findings {#gpu-findings}

- Adreno 680.1 GMU requires routing GMU\_SP\_RF\_CONTROL through gmu-&gt;mmio and respecting the SC8180X MMCX LOW\_SVS floor.
- NativeMetal-A680 consolidates GMEM scissor tile pruning, consecutive framebuffer-fetch reuse, parallel AIR compilation \(PR \#96\), air\_cache stat optimization \(PR \#114\), Gen6 mip/R8 blit fixes, global SYSMEM UCHE invalidation, typed VFD integer-to-float conversion \(PR \#105/\#110\), YCbCr CSC/rotation \(\#137\), and upstream PR \#140/\#144/\#145/\#138/\#153/\#155 adaptations.
- Native Metal vertex conversion passed 6/6 \(4096/4096 pixels\) on SQ2 hardware with zero GPU hangs and zero \[UNDEF-PAC\] traps.

### Completion criteria {#gpu-completion}

- WindowServer, Finder, Safari, Chrome GPU, and QQ map plain arm64 NativeAdrenoMetal.bundle over Adreno 680.1 with zero runtime fallback to Turnip or metal2vulkan.

### Current limits {#gpu-limits}

- desktop\_qualified remains false in gpu-build.json pending full 6-gate qualification sign-off.
- QQ 7.0.6 layered compositor misalignment and AppleMetalOpenGLRenderer hardware pipeline rejections remain open.
- Occasional 50 to 86 ms window-drag long intervals under EDR/background daemon load are still under investigation.

### Next action {#gpu-next_action}

- Resolve QQ 7.0.6 layered compositor origin/scissor misalignment, audit Safari sandbox bundle access, and close all six configs/spx-graphics.json qualification gates.

### Evidence {#gpu-evidence}

- `host`: [Merged NativeMetal-A680 passed tools/run\_cpp\_tests.py \(ASan/UBSan clean\), cargo test workspace \(spx-a680 and default\), gen6-four host packet tests \(6/6 typed VFD, 3/3 rotation\), and macOS 27.3 SDK syntax checks.](https://github.com/lhf1a/NativeMetal-A680/commit/6096ca901bd31a13b0809d507dd0636273c97fc8)
  Command: <code>python3 tools/run_cpp_tests.py &amp;&amp; cargo test --lib --locked --offline --workspace --features native-metal-v2-ffi/spx-a680</code>. Revision: `6096ca901bd31a13b0809d507dd0636273c97fc8`.
- `device`: [Hardware-verified Adreno 680.1 NativeMetal-A680 desktop compositing, 4x MSAA render/resolve \(32768/32768 pixels\), and rollback baseline on SQ2.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/docs/SPX-A680-DESKTOP.md)
  Command: <code>python3 -B scripts/spx-graphics.py status</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.
- `device`: [SQ2 live pixel readback: native Metal vertex conversion improved from 3/6 to 6/6 \(4096/4096 pixels per case\) with zero GPU hangs.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/gen6-four/HARDWARE.md)
  Command: <code>python3 -B device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/gen6-four/receipt.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.

## Network {#network}

`device-verified`

### Hardware and dependencies {#network-inputs}

- Onboard Qualcomm WCN3990 SNOC Wi-Fi \(wifi@18800000\) driven via MPSS qcmpss8180.mbn, RMTFS, GLINK/QRTR, and WLFW QMI 0x45.
- Onboard Qualcomm WCN3998 Bluetooth over GENI UART13 \(crbtfw21.tlv / crnv21.bin\) with H4 transport.
- USB-ECM wired network adapter \(en0\) for deterministic SSH and diagnostics.

### Configuration {#network-configuration}

- WCN3990 SNOC Wi-Fi publishes native macOS interface en1 \(Hardware Port: Wi-Fi\) using CE/HTC/WMI/HTT 3.96 over apps\_smmu cb=8, smr=12.
- WCN3998 physical Bluetooth initializes UART13 and H4 transport without interfering with SSAM UART15.

### Procedure {#network-procedure}

- Build wireless and radio kernel modules with python3 device/UniXNU-spx-native/scripts/build-spx-radio-live.py.
- Run host crypto and security unit tests covering Open, WEP, TKIP, CCMP, GCMP, PMF, WPA1, WPA2, WPA3-SAE, and 802.1X.
- Boot SQ2 and verify 5 GHz and 2.4 GHz WPA2 association, DHCPv4/IPv6, ping, background scanning, and Bluetooth controller online state.

### Development findings {#network-findings}

- MPSS requires valid PAS4 handoff and RMTFS backing before WLFW service 0x45 announces FW\_READY; without RMTFS, MPSS enters fatal state \~30 s after startup.
- On SQ2 Boot \#13, onboard Wi-Fi en1 associated on 5 GHz in 120 ms and switched to 2.4 GHz in 112 ms with 4/4 ICMP replies \(0% loss\) and live background scanning while physical Bluetooth stayed online \(stage=5, online=1, fault=0\).

### Completion criteria {#network-completion}

- Onboard Wi-Fi en1 \(2.4 GHz and 5 GHz WPA2\), physical Bluetooth controller online state, and USB-ECM en0 are verified on SQ2 hardware.

### Current limits {#network-limits}

- Live over-the-air WPA3-SAE, 802.1X, BLE peripheral pairing, and Bluetooth A2DP/HFP audio still need live device verification.
- Band switching occasionally probes adjacent channels before settling and can be optimized.

### Next action {#network-next_action}

- Run live SQ2 tests for BLE HID pairing, Bluetooth A2DP/HFP headsets, WPA3-SAE / 802.1X networks, and long-duration Wi-Fi stability.

### Evidence {#network-evidence}

- `device`: [Hardware-verified onboard WCN3990 Wi-Fi \(en1 2.4/5 GHz WPA2, 0% packet loss\) and WCN3998 physical Bluetooth \(State: On, online=1\) promoted to 1b8fd19e rollback.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/wifi/mpss/pas4/apps428/wlfw30/radio421/sq2-wifi-dp/next-dp-manifest.json)
  Command: <code>python3 device/UniXNU-spx-native/scripts/build-spx-radio-live.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.
- `source`: [WCN3990 SNOC Wi-Fi CE/HTC/WMI/HTT kernel driver implementation.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/package/wireless/SpxWifiSnoc.c)

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- Qualcomm Snapdragon X24 LTE modem on LTE-equipped Surface Pro X SQ1/SQ2 SKUs \(absent on Model 2010 Wi-Fi-only SKU\).
- MPSS qcmpss8180.mbn, QRTR/QMI WWAN services, and SC8180X IPA v4.1 data path.

### Configuration {#cellular-configuration}

- Not enabled in board.toml; MPSS is currently scoped exclusively to WCN3990 Wi-Fi support.

### Procedure {#cellular-procedure}

- Inventory QMI WMS/WDS/NAS service endpoints and IPA v4.1 SMMU mappings after Wi-Fi/Bluetooth and power management stabilize.

### Development findings {#cellular-findings}

- MPSS PAS4 and RMTFS bring-up for Wi-Fi provides the foundational IPC transport needed before any future WWAN work.

### Completion criteria {#cellular-completion}

- Deferred behind desktop graphics qualification, VideoToolbox decode, and power management.

### Current limits {#cellular-limits}

- WWAN/LTE modem data sessions and SIM handling are not implemented.

### Next action {#cellular-next_action}

- Keep cellular deferred in P3 until core laptop desktop milestones are complete.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- SC8180X ADSP \(qcadsp8180.mbn\), Q6Audio APR/GLINK IPC, SLIMbus BAM, WCD9340 codec, and WSA8815 smart speaker amplifiers.
- CoreAudio AudioServerPlugIn HAL bundle \(SpxAudio.driver\).

### Configuration {#audio-configuration}

- Enabled via boot argument spx-audio=1 with kernel modules SpxAdspIpc, SpxQ6Audio, SpxSlimBam, and SpxWcdWsa paired with userspace SpxAudio.driver.

### Procedure {#audio-procedure}

- Build kernel audio modules and SpxAudio.driver with python3 device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/wifi/mpss/pas4/apps428/wlfw30/radio421/sq2-audio-speaker/build-spx-audio.py.
- Boot SQ2 with spx-audio=1 and verify built-in speaker playback through CoreAudio.

### Development findings {#audio-findings}

- Built-in speaker playback \(sq2-audio-speaker-20261225\) was verified on SQ2 hardware and promoted into the 1b8fd19e rollback baseline alongside onboard Wi-Fi and Bluetooth.
- WCD9340 SoundWire/SLIMbus FIFO serialization matches the SC8180X hardware constraints identified in the Linux 6.18 reference.

### Completion criteria {#audio-completion}

- Built-in stereo speakers play CoreAudio PCM streams reliably on SQ2 hardware.

### Current limits {#audio-limits}

- Built-in microphone capture path and USB-C isochronous audio hotplug recovery are still pending.

### Next action {#audio-next_action}

- Add built-in microphone recording support and complete USB-C isochronous audio output/hotplug verification.

### Evidence {#audio-evidence}

- `device`: [Hardware-verified built-in speaker audio \(SpxAdspIpc/SpxQ6Audio/SpxSlimBam/SpxWcdWsa + SpxAudio.driver\) promoted to 1b8fd19e rollback.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/wifi/mpss/pas4/apps428/wlfw30/radio421/sq2-audio-speaker/next-audio-manifest.json)
  Command: <code>python3 device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/wifi/mpss/pas4/apps428/wlfw30/radio421/sq2-audio-speaker/build-spx-audio.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.
- `source`: [CoreAudio HAL bundle \(SpxAudio.driver\) signing and packaging metadata.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/window-gpu/stack/composition/ordinary/flow60/wifi/mpss/pas4/apps428/wlfw30/radio421/sq2-audio-speaker/hal-meta.json)

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- Qualcomm RPMh power domains, SC8180X Kryo 495 CPUFreq / TSENS thermal sensors, and SSAM battery/AC/RTC telemetry.
- SC8180X hardware constraint: MMCX minimum operating level must stay at or above 0x40 LOW\_SVS \(never enter 0x10 RETENTION\).

### Configuration {#power-configuration}

- CPUFreq, TSENS thermal management, SSAM battery/RTC reporting, and USB-C PD telemetry are enabled in the SQ2 native kernel.
- Clean shutdown and reboot use sync &amp;&amp; sync &amp;&amp; /sbin/reboot -q on macOS 27.3 and sync &amp;&amp; reboot -f in SpxRam.

### Procedure {#power-procedure}

- Build power-domain and PD integration with python3 device/UniXNU-spx-native/scripts/build-spx-sq2-pd.py.
- Verify battery telemetry, CPU frequency scaling, thermal readings, and clean reboot transitions on SQ2 hardware.

### Development findings {#power-findings}

- Allowing RPMh MMCX to drop into 0x10 RETENTION permanently locks the SC8180X GDSC; enforcing mmcx.mol = 0x40 LOW\_SVS prevents hard hangs.
- PSCI reboot and SSAM power/battery/RTC reporting operate reliably on SQ1 and SQ2 units.

### Completion criteria {#power-completion}

- Battery/AC telemetry, RTC, CPUFreq/TSENS thermal control, and clean PSCI reboot verified on hardware.

### Current limits {#power-limits}

- System sleep \(S3 / s2idle\), hibernate, and wake resume across NVMe, GPU, Wi-Fi, and USB are not yet implemented.

### Next action {#power-next_action}

- Implement coordinated suspend/resume while strictly enforcing the SC8180X MMCX LOW\_SVS floor.

### Evidence {#power-evidence}

- `device`: [Hardware-verified CPUFreq/TSENS thermal scaling, SSAM battery/RTC reporting, and clean reboot on Surface Pro X.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/docs/SPX-CHECKPOINT-20261219.md)
  Command: <code>python3 device/UniXNU-spx-native/scripts/build-spx-sq2-pd.py</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.
- `source`: [SC8180X SQ2 power-domain and USB-C PD integration build script.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/scripts/build-spx-sq2-pd.py)

## Image assembly {#packaging}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#packaging-inputs}

- Apple xnu-12377.121.6 kernel source, macOS 27.3 \(26C5035r\) IPSW kernelcache.release.mac17j \(SHA-256 d1003b51...db9fe9\), and dyld\_shared\_cache.
- UniXNU/XnuPrelink prelinking tool and pauth/ offline arm64e-to-arm64 lowering, proving, FIPS HMAC resealing, and 4 KiB DSC rewriting pipeline.
- Shared NFS build tree between WSL and Apple Silicon MacBook Pro with bounded incremental compile cache.

### Configuration {#packaging-configuration}

- Two-slot artifact management maintains only rollback/ \(last verified 6-file set\) and next/ \(single candidate\).
- Every plain arm64 kernel build must pass offline pauth/prove\_kc27\_code.py --pac-only \(0 unproven PAC shapes\) and TianoCompress --uefi round-trip verification before flashing SQ2PROBE.

### Procedure {#packaging-procedure}

- Build and prelink the plain arm64 kernel via device/UniXNU-spx-native/scripts/build-spx-native-kernel.py and pauth/lower\_kc27\_arm64.py.
- Run offline PAC proof: python3 pauth/prove\_kc27\_code.py --pac-only &lt;kernel&gt;.
- Verify TianoCompress --uefi round-trip identity and deploy six files to SQ2PROBE via SpxRam with SHA-256 readback before arming ramonce.env.

### Development findings {#packaging-findings}

- QEMU virt regression gating was retired in favor of deterministic offline PAC instruction proof \(prove\_kc27\_code.py --pac-only\), TianoCompress --uefi round-trip checks, and SpxRam one-shot hardware testing.
- macOS NFS builds occasionally leave AppleDouble \(.\_\*\) sidecars inside bundles; stripping AppleDouble files before codesign --verify --strict and make-gpu-addon.py prevents signature and payload failures.

### Completion criteria {#packaging-completion}

- Reproducible 6-file payload \(DarwinBootN.efi, native.macho, native.macho.adt, native.macho.gpuaddon, native.macho.trustcache, unixnu.toml\) passes offline PAC proof, UEFI round-trip, and live SQ2 boot.

### Current limits {#packaging-limits}

- Full kernel and Metal bundle compilation requires an Apple Silicon macOS host with the macOS 27.3 SDK.

### Next action {#packaging-next_action}

- Integrate unified NativeMetal-A680@6096ca90 bundle packaging directly into the next candidate build without external patch overlays.

### Evidence {#packaging-evidence}

- `source`: [Offline arm64e-to-arm64 PAC lowering prover enforcing zero unproven PAC shapes.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/pauth/prove_kc27_code.py)
- `device`: [Six-file SQ2 rollback payload verified via offline PAC proof, TianoCompress round-trip, and live hardware boot.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/configs/spx-a680-rollback.sha256)
  Command: <code>python3 -B pauth/prove_kc27_code.py --help</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- SpxRam BusyBox rescue environment \(SSH port 2222\) with 300-second automatic rollback watchdog cancelled by touch /run/operator.
- macOS 27.3 SSH access over USB-ECM \(en0\) or onboard Wi-Fi \(en1\), plus DarwinBoot spx-boot.log telemetry.
- Host verification scripts for PAC lowering, Metal PM4 packet encoding, and upstream repository tracking \(scripts/review-upstreams.py\).

### Configuration {#diagnostics-configuration}

- Every SQ2PROBE update mounts /dev/nvme0n1p4 read-only first, verifies PARTNAME=SQ2PROBE and PARTUUID=1f7ee59f-ca9f-4909-bfd1-34957243c0cf \(start 8529920, length 2097152 sectors\), writes updated files, remounts read-only to verify SHA-256, and only then arms 1024-byte ramonce.env.
- configs/upstream-watch.json tracks 28 reference repositories including UniXNU core, NativeMetal, Adreno740, ProjectMalum, and pectin.

### Procedure {#diagnostics-procedure}

- Run python3 scripts/review-upstreams.py to compare tracked upstream HEAD commits against reviewed baselines.
- Run host test suites under pauth/tests/ and device/UniXNU-spx-native/tests/ before promoting candidates to hardware.

### Development findings {#diagnostics-findings}

- One-shot ramonce.env combined with the 300-second SpxRam watchdog enables unattended remote hardware iteration over LAN or EasyTier jump host without risking bricked boot partitions.
- Recording exact six-file SHA-256 manifests and macOS boot session UUIDs for every trial prevents drift between host builds and on-device state.

### Completion criteria {#diagnostics-completion}

- Reproducible host tests, one-shot SpxRam recovery, and verified hardware boot telemetry are active for every subsystem.

### Current limits {#diagnostics-limits}

- Large raw diagnostic logs \(VERIFICATION.txt, \*.log\) are excluded from Git via .gitignore while concise Markdown reports and JSON manifests remain tracked.

### Next action {#diagnostics-next_action}

- Maintain porting.toml alongside each future candidate promotion so the UniXNU device catalog stays synchronized.

### Evidence {#diagnostics-evidence}

- `host`: [Read-only upstream tracking script auditing 28 reference repositories against configs/upstream-watch.json.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/scripts/review-upstreams.py)
  Command: <code>python3 scripts/review-upstreams.py --category local_spx_kernel</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.
- `device`: [Live SQ2 hardware diagnostic state log tracking WindowServer sessions, latch rates, and SpxRam recovery receipts.](https://github.com/lhf1a/UniXNU-poipu/blob/4591772b01481ada03ddcbf82afe849c9e566664/device/UniXNU-spx-native/tests/window-gpu/stack/STATE.md)
  Command: <code>sha256sum -c configs/spx-a680-rollback.sha256</code>. Revision: `0d09f02eb2447383237aa379e31bd5427ad87ce9`.

</div>
