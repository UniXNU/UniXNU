# Lenovo Legion Y700 Wuji \(TB324ZC, qcom,canoe, SM8850, 12 GiB\)

[K1ym/UniXNU-wuji](https://github.com/K1ym/UniXNU-wuji)

<div v-pre>

Lenovo Legion Y700 Gen 5 Wuji \(TB324ZC, SM8850 canoe v2, 12 GiB\): iPadOS 27.0.1 \(24A446, arm64e\) usable baseline via fastboot RAM-boot with 120 Hz DPU scanout, Adreno 840v2 Turnip/AdrenoMetal GPU, 125 Hz Goodix DMA touch, WCN7860 Wi-Fi 6, dual AW88480 speakers, dual AW86937 haptics, ADSP/LSM6DSV IMU, and \~86% PSCI C4 deep idle.

Source record: [porting.toml](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/porting.toml), `b17db32611406d944dd7c7b52886fee4b0bd0cf7`.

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
| [Audio](#audio) | `device-verified` |
| [Power](#power) | `device-verified` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `XnuPrelink`, `AppleKeyStoreState`, `SoftwareAES`.

### Hardware and dependencies {#configuration-inputs}

- Live TB324ZC \(ZUXOS 2.0.10.262\): soc\_id 0x294 rev 2.0, machine CANOE, 12+256 GiB, dtb\_idx 8, dtbo\_idx 35.
- UniXNU core 0ae5817064e64896e2bdb1b73ec5bbce6d7d68ff with iPadOS 27.0.1 \(24A446, arm64e\) profile.

### Configuration {#configuration-configuration}

- board.toml schema\_version 2 targets ipados-27.0.1-24A446 on default branch ipados27; main branch preserves ipados-17.7.11-21H461 \(r67\).
- CoreBrightness text\_fixups \(2 entries\) verified against 24A446 dyld shared cache; native 4K XNU patches in patches/xnu-12377/.

### Procedure {#configuration-procedure}

- ./unixnu defconfig wuji\_ipados27\_defconfig -D ../UniXNU-wuji
- python3 scripts/porting-record.py check --device ../UniXNU-wuji

### Development findings {#configuration-findings}

- 24A446 runs stably with SoftwareAES, AppleKeyStoreState, and AppSync dynamic user trust \(appsync=1\).
- Proprietary firmware and personal platform seeds stay strictly outside public repos; macOS 27.3 adaptation is planned in a separate repository.

### Completion criteria {#configuration-completion}

- Device configuration builds via GitHub Actions macos-26 workflows and boots to iPadOS 27.0.1 SpringBoard on hardware.

### Current limits {#configuration-limits}

- Third-party apps require decrypted \(cryptid=0\) arm64 IPAs; FairPlayIOKit is not yet retained in the 24A446 prelink.
- The SM8850 SoC layer currently lives locally under soc/sm8850/ until a shared UniXNU-sm8850-common is published.

### Next action {#configuration-next_action}

- Evaluate retaining com.apple.driver.FairPlayIOKit for encrypted App Store IPAs.
- Keep ipados27 open to community PRs while macOS 27.3 moves to a dedicated repository.

### Evidence {#configuration-evidence}

- `device`: [fix28 boots to SpringBoard on TB324ZC with SoftwareAES IOAESAccelerator, AppleKeyStore \(aks=1 sls=3\), and appsync=1 \(installd=5/0 helper=5/0 SpringBoard=5/0\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/board.toml)
  Command: <code>gh workflow run build-ipados27.yml -f steps=kernel -f defconfig=wuji_ipados27_defconfig &amp;&amp; fastboot boot wuji-ipados27-boot-pe-fix28-fix28-safe6g.img</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Mu-Silicium fork https://github.com/K1ym/uefi-wuji \(branch wuji, base 30cadfb4\) without proprietary Binaries/wuji DXEs.
- Stock xbl\_config UEFI\_FD geometry: base 0xC6900000, size 0x300000.

### Configuration {#firmware-configuration}

- UEFI FD split preserves vendor reserved regions; Android boot header v4 with gzip BootShim + FD + appended DTB.
- Bootloader handoff uses RAM-boot only \(fastboot boot &lt;pe.img&gt;\); Android partitions and userdata are never modified.

### Procedure {#firmware-procedure}

- Build SILICIUM\_UEFI.fd using K1ym/uefi-wuji with locally extracted Binaries/wuji DXEs, pack payload, and run fastboot boot.

### Development findings {#firmware-findings}

- Bootloader unlock on TB324ZC requires a patched fastboot EFI in efisp entered by holding Volume Down \(serial 0000000000000000\); standalone frp flag edits are cleared by the boot chain.
- DarwinBoot hands off cleanly with 6 GiB \(0x180000000\) owned memory window.

### Completion criteria {#firmware-completion}

- UEFI menu, DarwinBoot validation, green-square handoff, and XNU entry succeed reliably via fastboot boot.

### Current limits {#firmware-limits}

- An 8 GiB contiguous window \(0x200000000\) currently stalls right after DarwinBoot's green-square handoff.
- Proprietary Qualcomm DXE blobs remain excluded from K1ym/uefi-wuji.

### Next action {#firmware-next_action}

- Adopt upstream 6 GiB + owned\_memory\_outside\_ranges + window-outside-memory-adoption.patch instead of forcing an 8 GiB contiguous window.

### Evidence {#firmware-evidence}

- `device`: [fastboot boot transfers 98704 KB in \~2.5s; DarwinBoot hands off to XNU and reaches SpringBoard consistently on 6 GiB window.](https://github.com/K1ym/uefi-wuji)
  Command: <code>fastboot boot wuji-ipados27-boot-pe-fix28-fix28-safe6g.img</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8850 6+2 Oryon cores: cluster0 MPIDR 0x0-0x500, cluster1 MPIDR 0x10000-0x10100; GICv3 3-cell interrupts; arch timer 19.2 MHz.

### Configuration {#cpu-configuration}

- smp=1 smp-gic=1 armcpu-self-ipi=1 armcpu-edge=1 cpus=8; SCMI v0x40000 CPUfreq with d0 up to 3.63 GHz and d1 up to 4.74 GHz.

### Procedure {#cpu-procedure}

- Boot with 8 CPUs enabled and inspect CPUF/PSCI telemetry over wuji-diag port 6278 \('f'\).

### Development findings {#cpu-findings}

- All 8 cores come online cleanly with SCMI frequency scaling active.
- PSCI C4 idle \(wuji-psci-idle=1\) achieves \~85.8-86.2% deep idle residency with den=0 err=0.

### Completion criteria {#cpu-completion}

- All 8 cores online, timer/IPI delivery verified, and dynamic CPUfreq + PSCI idle stable.

### Current limits {#cpu-limits}

- OSI \(PSCI OS-initiated mode\) reports osi=0\(-1\); platform-coordinated C4 idle is active.

### Next action {#cpu-next_action}

- Optional tuning of d0/d1 boost thresholds if sustained thermal/power profiling warrants it.

### Evidence {#cpu-evidence}

- `device`: [cpu 0..7 online; CPUF scmi=ok\(v40000\) d0=2362/3629MHz d1=768/4742MHz set=8223/0; PSCI mode=1 rdy=1 c4=3363312 wfi=555331 den=0 err=0 \(\~85.8% C4\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/soc/sm8850/dts/sm8850.dtsi)
  Command: <code>wuji_mux.py f</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Memory and DMA {#memory}

`device-verified`

Components: `ArmSmmu4K`.

### Hardware and dependencies {#memory-inputs}

- 12 GiB physical DRAM: low bank 0x80000000+2 GiB, high bank 0x880000000+10 GiB \(hole-free run 0x8C0000000..0xB00000000\).

### Configuration {#memory-configuration}

- 6 GiB \(0x180000000\) contiguous boot window verified; native 4 KiB pages with ArmSmmu4K 4 KiB GPU/DMA mappings; BOOTSTRAP\_TABLE\_SIZE raised to 24 pages in patch 0028.

### Procedure {#memory-procedure}

- Boot 6 GiB and 8 GiB variants with fastboot boot and inspect DarwinBoot handoff and kernel boot logs.

### Development findings {#memory-findings}

- 6 GiB contiguous window boots reliably with full SMMU isolation for UFS, touch DMA, Wi-Fi PCIe, ADSP, and GPU.
- Contiguous 8 GiB \(0x200000000\) stalls after DarwinBoot's green square even with 24 bootstrap pages.

### Completion criteria {#memory-completion}

- Kernel VM and ArmSmmu4K operate stably on the 6 GiB window with DMA devices verified on hardware.

### Current limits {#memory-limits}

- Only 6 GiB of the 12 GiB physical RAM is currently exposed to iPadOS.
- Stage Manager toggle enables in UI but has no multi-window effect under 6 GiB.

### Next action {#memory-next_action}

- Diagnose the 8 GiB early boot stall or port upstream window-outside-memory-adoption.patch to expose &gt;6 GiB RAM cleanly.

### Evidence {#memory-evidence}

- `device`: [6 GiB window boots to SpringBoard in \~17s; 8 GiB window \(fix28-wifionly\) stalls after DarwinBoot green square \(window 0x200000000 bytes\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/patches/xnu-12377/0028-wuji-bootstrap-8g-and-vmm-hide.patch)
  Command: <code>fastboot boot wuji-ipados27-boot-pe-fix28-fix28-safe6g.img</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Storage and root {#storage}

`device-verified`

Components: `VerifiedRoot`.

### Hardware and dependencies {#storage-inputs}

- 256 GB UFS LUN 0 \(4096 B/LBA, userdata 5661992..61390842\) carrying verified iPadOS 27.0.1 OS + SystemOS windows and persistent Data overlay.

### Configuration {#storage-configuration}

- rd=wujiufs0 wuji\_ufs\_dma=1 offline-apfs-load=1 data-persist=2; postmount VM swap enabled at /private/var/vm.

### Procedure {#storage-procedure}

- Boot with pinned data.dbr and confirm VerifiedRoot SHA verification, APFS mount, and VM swap readiness.

### Development findings {#storage-findings}

- VerifiedRoot authenticates OS \(9168 MiB\) and SystemOS \(5738 MiB\) windows in \~39s with DMA active and zero errors.
- Persistent APFS Data container mounts cleanly across RAM-boots; postmount swap reports cap=32768 MiB swap\_on=1.

### Completion criteria {#storage-completion}

- OS, SystemOS, and persistent Data mount cleanly on hardware with zero Android partition writes.

### Current limits {#storage-limits}

- Initial boot spends \~39s performing full VerifiedRoot scan across both windows.

### Next action {#storage-next_action}

- Keep pinned data.dbr preserved across kernel updates; never enable data-reset=1 or --init-data on live setups.

### Evidence {#storage-evidence}

- `device`: [wuji: vr window 0 ok \(9168 MiB\), vr window 1 ok \(5738 MiB\), vr full scan ok \(38977 ms\); disk1s1 Data mounted; vm: postmount /private/var/vm cap=32768 MiB swap\_on=1.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/patch-wuji-ufs.py)
  Command: <code>wuji_mux.py --secs 15</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Tianma RM693A0 AMOLED 1600x2560 command-mode DSC panel; cont\_splash\_region 0xFC800000+0x2B00000.

### Configuration {#display-configuration}

- vsync=120 vsync-fixed=1 offline-legacy-unit-scale=2 dpu-scanout=2 dpu-vsync-irq=1 backlight=1; 2 CoreBrightness text\_fixups.

### Procedure {#display-procedure}

- Boot with DPU direct scanout and verify 120 Hz vsync event, brightness slider, and IOMobileFramebufferLegacy start.

### Development findings {#display-findings}

- 120 Hz DPU scanout and VSYNC IRQ run reliably with ca-triple-buffer=1.
- CoreBrightness text\_fixups enable smooth hardware backlight control without affecting SDR curve.

### Completion criteria {#display-completion}

- Native 1600x2560 120 Hz scanout and backlight control verified on hardware.

### Current limits {#display-limits}

- Do not modify scripts/wuji\_backlight.cpp SDR curves without hardware re-verification.
- Never read MDSS 0x09800000 before display clocks are enabled.

### Next action {#display-next_action}

- Evaluate upstream dpu-vblank / NativeMetal direct scanout improvements in the macOS repository.

### Evidence {#display-evidence}

- `device`: [IOMobileFramebufferLegacy started; wuji: fb: vsync active hz=120 event=4; backlight and CoreBrightness active on RM693A0.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/build-gop-legacy-display-27.py)
  Command: <code>wuji_mux.py --secs 15</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Input {#input}

`device-verified`

Components: `QcomGeniSpi`.

### Hardware and dependencies {#input-inputs}

- Goodix GT9976N THP4 44x28 touch controller on QUP SE19 GENI-DMA SPI \(20 MHz\); hardware buttons; ST LSM6DSV 6-axis IMU via ADSP.

### Configuration {#input-configuration}

- THP4 DMA polling at 125 Hz with TLMM summary GIC INTID 240 kept masked; edge\_off=16 and kEdgeYTop=14 for accurate Safari top tab taps.
- WujiAccelService, WujiGyroService, and WujiOrientationService registered via binary-verified 24A446 IOHIDEvent bindings.

### Procedure {#input-procedure}

- Run host ASan+UBSan tests \(test\_wuji\_goodix\_hid.c, test\_wuji\_accel.c\) and inspect 't' / 'imu' / 'rot' over wuji-diag port 6278.

### Development findings {#input-findings}

- fix28 reduced Safari FromEdgeTip misclassifications from 28.8% to 9.2% \(278/3014\) with dup=0 torn=0 fail=0.
- All 5 ADSP sensor SUIDs resolve and live accelerometer delivers 25 Hz samples when ADSP comes up \(st=8\).
- Physical auto-rotation is currently blocked in userspace by locationd crash-looping with EXC\_ARM\_PAC\_FAIL at 0xdac11a30.

### Completion criteria {#input-completion}

- 10-point multitouch, anti-ghosting, Safari top tab bar taps, and hardware buttons verified on hardware.

### Current limits {#input-limits}

- Auto-rotation does not rotate SpringBoard yet \(even with manual 'rot 1'\) while locationd PAC-crashes.
- ADSP intermittently times out with st=1 err=-60 on some cold boots.

### Next action {#input-next_action}

- Root-cause locationd EXC\_ARM\_PAC\_FAIL at 0xdac11a30 in libdispatch \_dispatch\_lane\_serial\_drain+192.
- Stabilize ADSP cold-boot handshake to eliminate intermittent err=-60.

### Evidence {#input-evidence}

- `device`: [wuji: tch-cal: bus=dma ok=39503 dup=0 torn=0 fail=0 ent=175/90 palm=398 etip=278/3014\(st=3,220,256\) te\(0x5,125Hz,180us\); WujiOrientationService HIDRM Allowed.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/wuji_goodix_proto.c)
  Command: <code>wuji_mux.py t</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## GPU {#gpu}

`device-verified`

Components: `AdrenoPM4`.

### Hardware and dependencies {#gpu-inputs}

- Adreno 840v2 \(0x44050A01, gen8-2-1, 18 MiB GMEM, UBWC 6.0\); 4 locally extracted gen80200\_\* firmware files listed in proprietary-files.txt.

### Configuration {#gpu-configuration}

- gpu-addon=1 wuji-gpu-auto=1 pagani-gpu-acd=1 pagani-gpu-dcvs-min=222 pagani-gpu-ddr-floor=3; 45 Mesa + 4 AdrenoMetal patches built on free macos-26 CI.

### Procedure {#gpu-procedure}

- Run build-gpu-addon.yml \(target=ios27\), repack NGPUADD2/trustcache with 3 new GPU CDHashes, boot, and inspect 'g' + sandbox logs.

### Development findings {#gpu-findings}

- Patch 0004 \(no-sandbox-mig-spam\) eliminated WebKit.GPU syscall-mig 254/319 denials completely \(69,379 -&gt; 0\).
- Zero freezes or Settings resprings across sustained Safari/system use.
- Upstream UniXNU/NativeMetal now has Gen8 Adreno 830 PRs \(\#93/\#97\), enabling a future zero-Turnip native Metal path for A840v2.

### Completion criteria {#gpu-completion}

- Hardware-accelerated Metal rendering via Turnip + AdrenoMetal active with zero WebKit MIG spam.

### Current limits {#gpu-limits}

- GPU pool intermittently falls back from 1536M to 768M on fragmented 6 GiB boots.
- Built addon binaries stay strictly in private artifacts repo.

### Next action {#gpu-next_action}

- Guarantee 1536M pool allocation or reduce fragmentation; evaluate porting UniXNU/NativeMetal Gen8 to A840v2.

### Evidence {#gpu-evidence}

- `device`: [\[wuji-gpu\] A840v2\(0x44050a01\) prof=1 done=11/11 rc=0x00000000 state=2 stage=S15 MEM pool=1536M used=1110M; WebKit.GPU syscall-mig 254/319 count = 0.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/patches/adreno-metal/0004-wuji-ios27-no-sandbox-mig-spam.patch)
  Command: <code>wuji_mux.py g</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Network {#network}

`device-verified`

Components: `QcaBluetooth`.

### Hardware and dependencies {#network-inputs}

- Qualcomm WCN7860 / Peach \(PCIe Gen3x2, ep 0x110e17cb\) Wi-Fi 6/7 + Bluetooth combo chip.

### Configuration {#network-configuration}

- wuji-wifi=3 \(ath12k Peach + 12 patch groups + unixnu-wpa\_supplicant\) active; wuji-bt=0 default while BT hang is bisected.

### Procedure {#network-procedure}

- Boot with wuji-wifi=3 wuji-bt=0, connect to 5 GHz Wi-Fi 6 AP, and query 'wifi' over wuji-diag port 6278.

### Development findings {#network-findings}

- Wi-Fi 6 connects reliably with IPv4/IPv6 DAD complete and sustains 576-648.5 Mbps PHY rate with zero RX/TX errors.
- Bluetooth userspace and QcaBluetooth component are staged, but wuji-bt=3 currently stalls boot.

### Completion criteria {#network-completion}

- Full Internet connectivity over Wi-Fi 6 verified on hardware with zero packet drops or disconnects.

### Current limits {#network-limits}

- Bluetooth remains disabled by default \(wuji-bt=0\) pending boot-hang bisect.

### Next action {#network-next_action}

- Bisect wuji-bt=3 boot stall using staged btstop images and keep BT opt-in until verified.

### Evidence {#network-evidence}

- `device`: [\[wuji-wifi-net\] up=1 st=6 rssi=-49 f=5765 phy=6 bw=3 mcs=5 nss=2 rate=576.4 rx=42482\(e=0/0,nb=0\) tx=32579\(d=0\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/build-wuji-ath12k.py)
  Command: <code>wuji_mux.py wifi</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- Dual AW88480 SmartPA speakers wired to Primary MI2S SD1 via Hexagon ADSP AudioReach GPR; CoreAudio ShengAudio.driver HAL.

### Configuration {#audio-configuration}

- wuji-audio=2; BTAudioHALPlugin bundle removed cleanly so only ShengAudio.driver loads \(\[wuji-audio\] bta\_clean=2 hal=5/0\).

### Procedure {#audio-procedure}

- Boot with wuji-audio=2 and verify audio playback and CoreAudio HAL registration on device.

### Development findings {#audio-findings}

- Speaker audio plays on hardware with ShengAudio.driver registered in owner-trust.bundle.
- Removing BTAudioHALPlugin bundle eliminates HAL conflicts while keeping stock XPC string refs untouched.

### Completion criteria {#audio-completion}

- Hardware speaker output verified via ShengAudio.driver HAL.

### Current limits {#audio-limits}

- Bluetooth audio \(A2DP/HFP\) awaits wuji-bt=3 bring-up.

### Next action {#audio-next_action}

- Improve ADSP cold-boot reliability and verify microphone capture paths later.

### Evidence {#audio-evidence}

- `device`: [\[wuji-audio\] bta\_clean=2 hal=5/0; speaker playback previously confirmed on hardware.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/build-wuji-audio-hal.py)
  Command: <code>wuji_mux.py --secs 15</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- SM8850 PSCI 1.0 SMC idle, battery fuel gauge, dual AW86937 linear haptic actuators, thermal zones.

### Configuration {#power-configuration}

- battery=1 wuji-psci-idle=1 wuji-haptics=2 wuji-adsp=2; diagnosticd disabled and WebKit MIG spam fixed.

### Procedure {#power-procedure}

- Run idle and Safari browsing workloads while inspecting 'f' \(CPUF/PSCI/temps\) over wuji-diag port 6278.

### Development findings {#power-findings}

- Eliminating idle spin, disabling diagnosticd, and enabling PSCI C4 cooled the tablet dramatically: tcpu=45.9-52.1C, tgpu=45.1-50.5C, tier=0, \~85.8-86.2% C4 residency.
- Dual AW86937 haptics work via 'vib' commands.

### Completion criteria {#power-completion}

- Battery readout, PSCI C4 deep idle, cool thermals, and dual haptics verified on hardware.

### Current limits {#power-limits}

- ADSP cold-boot occasionally returns st=1 err=-60; suspend/resume sleep-to-RAM is not yet implemented.

### Next action {#power-next_action}

- Investigate intermittent ADSP timeout and continue power profiling.

### Evidence {#power-evidence}

- `device`: [tcpu=494/459dC tgpu=451dC tier=0 busy=75/4% PSCI mode=1 c4=3363312 wfi=555331 den=0 err=0 \(\~85.8% C4\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/wuji_battery.cpp)
  Command: <code>wuji_mux.py f</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Image assembly {#packaging}

`host-verified`

### Hardware and dependencies {#packaging-inputs}

- Free macos-26 GitHub Actions runners \(staggered: GPU addon first, kernel second\) publishing only to private artifacts repo.

### Configuration {#packaging-configuration}

- build-ipados27.yml builds kernel.macho with 1536 KiB spare \_\_TEXT\_EXEC+\_\_KLD and 496 KiB spare \_\_DATA; boot-args kept strictly under 1000 B.

### Procedure {#packaging-procedure}

- Run build-gpu-addon.yml then build-ipados27.yml, verify SHA256SUMS, swap NGPUADD2/trustcache, keep pinned data.dbr, pack PE image.

### Development findings {#packaging-findings}

- Staggering the two macos-26 workflows avoids runner capacity cancellations.
- Local repack verifies 0 BTAudioHALPlugin bundle entries, 3 new GPU CDHashes, gpu\_fw\_embedded=true, and pinned data.dbr.

### Completion criteria {#packaging-completion}

- Reproducible CI + local repack pipeline documented step-by-step in docs/AI\_FLASHING\_GUIDE.md.

### Current limits {#packaging-limits}

- macOS 27.3 packaging will live in a separate repository once brought up.

### Next action {#packaging-next_action}

- Automate additional post-build marker checks directly inside CI workflows.

### Evidence {#packaging-evidence}

- `host`: [build-gpu-addon.yml \(8,846,169 B\) and build-ipados27.yml \(30,801,129 B; \_\_TEXT\_EXEC+\_\_KLD=10432/11968 KiB, \_\_DATA=1456/1952 KiB\) both green on macos-26.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/docs/AI_FLASHING_GUIDE.md)
  Command: <code>gh workflow run build-gpu-addon.yml &amp;&amp; gh workflow run build-ipados27.yml</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- In-kernel loopback:6278 console exposed over Apple USB mux \(DLXWUJI00001, 05AC:12AB\).

### Configuration {#diagnostics-configuration}

- wuji-diag-port=6278 provides live dmesg plus interactive commands: ?, h, g, f, t, imu, rot, adsp, wifi, audio, vib, bl, BOOTFB\!, BOOTOS\!.

### Procedure {#diagnostics-procedure}

- Connect over usbmux port 6278 on DLXWUJI00001 and run diagnostic queries.

### Development findings {#diagnostics-findings}

- Live diagnostics isolated the Safari EdgeTip bias, WebKit.GPU syscall-mig 254/319 spam, WeChat set\_code\_unprotect\(\) error 4, and locationd EXC\_ARM\_PAC\_FAIL at 0xdac11a30 without requiring UART.

### Completion criteria {#diagnostics-completion}

- Full headless USB diagnostics, crash retrieval, and software reboot back to fastboot/Android verified on hardware.

### Current limits {#diagnostics-limits}

- No hardware UART wired; early pre-USB boot stalls rely on DarwinBoot screen output and binary bisecting.

### Next action {#diagnostics-next_action}

- Document recurring signatures in docs/AI\_FLASHING\_GUIDE.md as community PRs land.

### Evidence {#diagnostics-evidence}

- `device`: [Live console returns GPU, CPUF/PSCI, touch, IMU, and Wi-Fi telemetry cleanly over usbmux on DLXWUJI00001.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/docs/AI_FLASHING_GUIDE.md)
  Command: <code>wuji_mux.py --port 6278 imu f wifi</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

</div>
