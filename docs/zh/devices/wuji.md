# Lenovo Legion Y700 Wuji \(TB324ZC, qcom,canoe, SM8850, 12 GiB\)

[K1ym/UniXNU-wuji](https://github.com/K1ym/UniXNU-wuji)

<div v-pre>

Lenovo Legion Y700 Gen 5 Wuji \(TB324ZC, SM8850 canoe v2, 12 GiB\): iPadOS 27.0.1 \(24A446, arm64e\) usable baseline via fastboot RAM-boot with 120 Hz DPU scanout, Adreno 840v2 Turnip/AdrenoMetal GPU, 125 Hz Goodix DMA touch, WCN7860 Wi-Fi 6, dual AW88480 speakers, dual AW86937 haptics, ADSP/LSM6DSV IMU, and \~86% PSCI C4 deep idle.

源记录: [porting.toml](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/porting.toml), `b17db32611406d944dd7c7b52886fee4b0bd0cf7`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `device-verified` |
| [固件与启动](#firmware) | `device-verified` |
| [CPU 与中断](#cpu) | `device-verified` |
| [内存与 DMA](#memory) | `device-verified` |
| [存储与根卷](#storage) | `device-verified` |
| [显示](#display) | `device-verified` |
| [输入](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [网络](#network) | `device-verified` |
| [音频](#audio) | `device-verified` |
| [电源](#power) | `device-verified` |
| [镜像组装](#packaging) | `host-verified` |
| [诊断](#diagnostics) | `device-verified` |

## 配置 {#configuration}

`device-verified`

组件: `ArmDTPlatform`, `XnuPrelink`, `AppleKeyStoreState`, `SoftwareAES`.

### 硬件与依赖 {#configuration-inputs}

- Live TB324ZC \(ZUXOS 2.0.10.262\): soc\_id 0x294 rev 2.0, machine CANOE, 12+256 GiB, dtb\_idx 8, dtbo\_idx 35.
- UniXNU core 0ae5817064e64896e2bdb1b73ec5bbce6d7d68ff with iPadOS 27.0.1 \(24A446, arm64e\) profile.

### 配置 {#configuration-configuration}

- board.toml schema\_version 2 targets ipados-27.0.1-24A446 on default branch ipados27; main branch preserves ipados-17.7.11-21H461 \(r67\).
- CoreBrightness text\_fixups \(2 entries\) verified against 24A446 dyld shared cache; native 4K XNU patches in patches/xnu-12377/.

### 操作步骤 {#configuration-procedure}

- ./unixnu defconfig wuji\_ipados27\_defconfig -D ../UniXNU-wuji
- python3 scripts/porting-record.py check --device ../UniXNU-wuji

### 开发经验 {#configuration-findings}

- 24A446 runs stably with SoftwareAES, AppleKeyStoreState, and AppSync dynamic user trust \(appsync=1\).
- Proprietary firmware and personal platform seeds stay strictly outside public repos; macOS 27.3 adaptation is planned in a separate repository.

### 完成条件 {#configuration-completion}

- Device configuration builds via GitHub Actions macos-26 workflows and boots to iPadOS 27.0.1 SpringBoard on hardware.

### 当前范围 {#configuration-limits}

- Third-party apps require decrypted \(cryptid=0\) arm64 IPAs; FairPlayIOKit is not yet retained in the 24A446 prelink.
- The SM8850 SoC layer currently lives locally under soc/sm8850/ until a shared UniXNU-sm8850-common is published.

### 下一步 {#configuration-next_action}

- Evaluate retaining com.apple.driver.FairPlayIOKit for encrypted App Store IPAs.
- Keep ipados27 open to community PRs while macOS 27.3 moves to a dedicated repository.

### 证据 {#configuration-evidence}

- `device`: [fix28 boots to SpringBoard on TB324ZC with SoftwareAES IOAESAccelerator, AppleKeyStore \(aks=1 sls=3\), and appsync=1 \(installd=5/0 helper=5/0 SpringBoard=5/0\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/board.toml)
  Command: <code>gh workflow run build-ipados27.yml -f steps=kernel -f defconfig=wuji_ipados27_defconfig &amp;&amp; fastboot boot wuji-ipados27-boot-pe-fix28-fix28-safe6g.img</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 固件与启动 {#firmware}

`device-verified`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- Mu-Silicium fork https://github.com/K1ym/uefi-wuji \(branch wuji, base 30cadfb4\) without proprietary Binaries/wuji DXEs.
- Stock xbl\_config UEFI\_FD geometry: base 0xC6900000, size 0x300000.

### 配置 {#firmware-configuration}

- UEFI FD split preserves vendor reserved regions; Android boot header v4 with gzip BootShim + FD + appended DTB.
- Bootloader handoff uses RAM-boot only \(fastboot boot &lt;pe.img&gt;\); Android partitions and userdata are never modified.

### 操作步骤 {#firmware-procedure}

- Build SILICIUM\_UEFI.fd using K1ym/uefi-wuji with locally extracted Binaries/wuji DXEs, pack payload, and run fastboot boot.

### 开发经验 {#firmware-findings}

- Bootloader unlock on TB324ZC requires a patched fastboot EFI in efisp entered by holding Volume Down \(serial 0000000000000000\); standalone frp flag edits are cleared by the boot chain.
- DarwinBoot hands off cleanly with 6 GiB \(0x180000000\) owned memory window.

### 完成条件 {#firmware-completion}

- UEFI menu, DarwinBoot validation, green-square handoff, and XNU entry succeed reliably via fastboot boot.

### 当前范围 {#firmware-limits}

- An 8 GiB contiguous window \(0x200000000\) currently stalls right after DarwinBoot's green-square handoff.
- Proprietary Qualcomm DXE blobs remain excluded from K1ym/uefi-wuji.

### 下一步 {#firmware-next_action}

- Adopt upstream 6 GiB + owned\_memory\_outside\_ranges + window-outside-memory-adoption.patch instead of forcing an 8 GiB contiguous window.

### 证据 {#firmware-evidence}

- `device`: [fastboot boot transfers 98704 KB in \~2.5s; DarwinBoot hands off to XNU and reaches SpringBoard consistently on 6 GiB window.](https://github.com/K1ym/uefi-wuji)
  Command: <code>fastboot boot wuji-ipados27-boot-pe-fix28-fix28-safe6g.img</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## CPU 与中断 {#cpu}

`device-verified`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- SM8850 6+2 Oryon cores: cluster0 MPIDR 0x0-0x500, cluster1 MPIDR 0x10000-0x10100; GICv3 3-cell interrupts; arch timer 19.2 MHz.

### 配置 {#cpu-configuration}

- smp=1 smp-gic=1 armcpu-self-ipi=1 armcpu-edge=1 cpus=8; SCMI v0x40000 CPUfreq with d0 up to 3.63 GHz and d1 up to 4.74 GHz.

### 操作步骤 {#cpu-procedure}

- Boot with 8 CPUs enabled and inspect CPUF/PSCI telemetry over wuji-diag port 6278 \('f'\).

### 开发经验 {#cpu-findings}

- All 8 cores come online cleanly with SCMI frequency scaling active.
- PSCI C4 idle \(wuji-psci-idle=1\) achieves \~85.8-86.2% deep idle residency with den=0 err=0.

### 完成条件 {#cpu-completion}

- All 8 cores online, timer/IPI delivery verified, and dynamic CPUfreq + PSCI idle stable.

### 当前范围 {#cpu-limits}

- OSI \(PSCI OS-initiated mode\) reports osi=0\(-1\); platform-coordinated C4 idle is active.

### 下一步 {#cpu-next_action}

- Optional tuning of d0/d1 boost thresholds if sustained thermal/power profiling warrants it.

### 证据 {#cpu-evidence}

- `device`: [cpu 0..7 online; CPUF scmi=ok\(v40000\) d0=2362/3629MHz d1=768/4742MHz set=8223/0; PSCI mode=1 rdy=1 c4=3363312 wfi=555331 den=0 err=0 \(\~85.8% C4\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/soc/sm8850/dts/sm8850.dtsi)
  Command: <code>wuji_mux.py f</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 内存与 DMA {#memory}

`device-verified`

组件: `ArmSmmu4K`.

### 硬件与依赖 {#memory-inputs}

- 12 GiB physical DRAM: low bank 0x80000000+2 GiB, high bank 0x880000000+10 GiB \(hole-free run 0x8C0000000..0xB00000000\).

### 配置 {#memory-configuration}

- 6 GiB \(0x180000000\) contiguous boot window verified; native 4 KiB pages with ArmSmmu4K 4 KiB GPU/DMA mappings; BOOTSTRAP\_TABLE\_SIZE raised to 24 pages in patch 0028.

### 操作步骤 {#memory-procedure}

- Boot 6 GiB and 8 GiB variants with fastboot boot and inspect DarwinBoot handoff and kernel boot logs.

### 开发经验 {#memory-findings}

- 6 GiB contiguous window boots reliably with full SMMU isolation for UFS, touch DMA, Wi-Fi PCIe, ADSP, and GPU.
- Contiguous 8 GiB \(0x200000000\) stalls after DarwinBoot's green square even with 24 bootstrap pages.

### 完成条件 {#memory-completion}

- Kernel VM and ArmSmmu4K operate stably on the 6 GiB window with DMA devices verified on hardware.

### 当前范围 {#memory-limits}

- Only 6 GiB of the 12 GiB physical RAM is currently exposed to iPadOS.
- Stage Manager toggle enables in UI but has no multi-window effect under 6 GiB.

### 下一步 {#memory-next_action}

- Diagnose the 8 GiB early boot stall or port upstream window-outside-memory-adoption.patch to expose &gt;6 GiB RAM cleanly.

### 证据 {#memory-evidence}

- `device`: [6 GiB window boots to SpringBoard in \~17s; 8 GiB window \(fix28-wifionly\) stalls after DarwinBoot green square \(window 0x200000000 bytes\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/patches/xnu-12377/0028-wuji-bootstrap-8g-and-vmm-hide.patch)
  Command: <code>fastboot boot wuji-ipados27-boot-pe-fix28-fix28-safe6g.img</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 存储与根卷 {#storage}

`device-verified`

组件: `VerifiedRoot`.

### 硬件与依赖 {#storage-inputs}

- 256 GB UFS LUN 0 \(4096 B/LBA, userdata 5661992..61390842\) carrying verified iPadOS 27.0.1 OS + SystemOS windows and persistent Data overlay.

### 配置 {#storage-configuration}

- rd=wujiufs0 wuji\_ufs\_dma=1 offline-apfs-load=1 data-persist=2; postmount VM swap enabled at /private/var/vm.

### 操作步骤 {#storage-procedure}

- Boot with pinned data.dbr and confirm VerifiedRoot SHA verification, APFS mount, and VM swap readiness.

### 开发经验 {#storage-findings}

- VerifiedRoot authenticates OS \(9168 MiB\) and SystemOS \(5738 MiB\) windows in \~39s with DMA active and zero errors.
- Persistent APFS Data container mounts cleanly across RAM-boots; postmount swap reports cap=32768 MiB swap\_on=1.

### 完成条件 {#storage-completion}

- OS, SystemOS, and persistent Data mount cleanly on hardware with zero Android partition writes.

### 当前范围 {#storage-limits}

- Initial boot spends \~39s performing full VerifiedRoot scan across both windows.

### 下一步 {#storage-next_action}

- Keep pinned data.dbr preserved across kernel updates; never enable data-reset=1 or --init-data on live setups.

### 证据 {#storage-evidence}

- `device`: [wuji: vr window 0 ok \(9168 MiB\), vr window 1 ok \(5738 MiB\), vr full scan ok \(38977 ms\); disk1s1 Data mounted; vm: postmount /private/var/vm cap=32768 MiB swap\_on=1.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/patch-wuji-ufs.py)
  Command: <code>wuji_mux.py --secs 15</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 显示 {#display}

`device-verified`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- Tianma RM693A0 AMOLED 1600x2560 command-mode DSC panel; cont\_splash\_region 0xFC800000+0x2B00000.

### 配置 {#display-configuration}

- vsync=120 vsync-fixed=1 offline-legacy-unit-scale=2 dpu-scanout=2 dpu-vsync-irq=1 backlight=1; 2 CoreBrightness text\_fixups.

### 操作步骤 {#display-procedure}

- Boot with DPU direct scanout and verify 120 Hz vsync event, brightness slider, and IOMobileFramebufferLegacy start.

### 开发经验 {#display-findings}

- 120 Hz DPU scanout and VSYNC IRQ run reliably with ca-triple-buffer=1.
- CoreBrightness text\_fixups enable smooth hardware backlight control without affecting SDR curve.

### 完成条件 {#display-completion}

- Native 1600x2560 120 Hz scanout and backlight control verified on hardware.

### 当前范围 {#display-limits}

- Do not modify scripts/wuji\_backlight.cpp SDR curves without hardware re-verification.
- Never read MDSS 0x09800000 before display clocks are enabled.

### 下一步 {#display-next_action}

- Evaluate upstream dpu-vblank / NativeMetal direct scanout improvements in the macOS repository.

### 证据 {#display-evidence}

- `device`: [IOMobileFramebufferLegacy started; wuji: fb: vsync active hz=120 event=4; backlight and CoreBrightness active on RM693A0.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/build-gop-legacy-display-27.py)
  Command: <code>wuji_mux.py --secs 15</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 输入 {#input}

`device-verified`

组件: `QcomGeniSpi`.

### 硬件与依赖 {#input-inputs}

- Goodix GT9976N THP4 44x28 touch controller on QUP SE19 GENI-DMA SPI \(20 MHz\); hardware buttons; ST LSM6DSV 6-axis IMU via ADSP.

### 配置 {#input-configuration}

- THP4 DMA polling at 125 Hz with TLMM summary GIC INTID 240 kept masked; edge\_off=16 and kEdgeYTop=14 for accurate Safari top tab taps.
- WujiAccelService, WujiGyroService, and WujiOrientationService registered via binary-verified 24A446 IOHIDEvent bindings.

### 操作步骤 {#input-procedure}

- Run host ASan+UBSan tests \(test\_wuji\_goodix\_hid.c, test\_wuji\_accel.c\) and inspect 't' / 'imu' / 'rot' over wuji-diag port 6278.

### 开发经验 {#input-findings}

- fix28 reduced Safari FromEdgeTip misclassifications from 28.8% to 9.2% \(278/3014\) with dup=0 torn=0 fail=0.
- All 5 ADSP sensor SUIDs resolve and live accelerometer delivers 25 Hz samples when ADSP comes up \(st=8\).
- Physical auto-rotation is currently blocked in userspace by locationd crash-looping with EXC\_ARM\_PAC\_FAIL at 0xdac11a30.

### 完成条件 {#input-completion}

- 10-point multitouch, anti-ghosting, Safari top tab bar taps, and hardware buttons verified on hardware.

### 当前范围 {#input-limits}

- Auto-rotation does not rotate SpringBoard yet \(even with manual 'rot 1'\) while locationd PAC-crashes.
- ADSP intermittently times out with st=1 err=-60 on some cold boots.

### 下一步 {#input-next_action}

- Root-cause locationd EXC\_ARM\_PAC\_FAIL at 0xdac11a30 in libdispatch \_dispatch\_lane\_serial\_drain+192.
- Stabilize ADSP cold-boot handshake to eliminate intermittent err=-60.

### 证据 {#input-evidence}

- `device`: [wuji: tch-cal: bus=dma ok=39503 dup=0 torn=0 fail=0 ent=175/90 palm=398 etip=278/3014\(st=3,220,256\) te\(0x5,125Hz,180us\); WujiOrientationService HIDRM Allowed.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/wuji_goodix_proto.c)
  Command: <code>wuji_mux.py t</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## GPU {#gpu}

`device-verified`

组件: `AdrenoPM4`.

### 硬件与依赖 {#gpu-inputs}

- Adreno 840v2 \(0x44050A01, gen8-2-1, 18 MiB GMEM, UBWC 6.0\); 4 locally extracted gen80200\_\* firmware files listed in proprietary-files.txt.

### 配置 {#gpu-configuration}

- gpu-addon=1 wuji-gpu-auto=1 pagani-gpu-acd=1 pagani-gpu-dcvs-min=222 pagani-gpu-ddr-floor=3; 45 Mesa + 4 AdrenoMetal patches built on free macos-26 CI.

### 操作步骤 {#gpu-procedure}

- Run build-gpu-addon.yml \(target=ios27\), repack NGPUADD2/trustcache with 3 new GPU CDHashes, boot, and inspect 'g' + sandbox logs.

### 开发经验 {#gpu-findings}

- Patch 0004 \(no-sandbox-mig-spam\) eliminated WebKit.GPU syscall-mig 254/319 denials completely \(69,379 -&gt; 0\).
- Zero freezes or Settings resprings across sustained Safari/system use.
- Upstream UniXNU/NativeMetal now has Gen8 Adreno 830 PRs \(\#93/\#97\), enabling a future zero-Turnip native Metal path for A840v2.

### 完成条件 {#gpu-completion}

- Hardware-accelerated Metal rendering via Turnip + AdrenoMetal active with zero WebKit MIG spam.

### 当前范围 {#gpu-limits}

- GPU pool intermittently falls back from 1536M to 768M on fragmented 6 GiB boots.
- Built addon binaries stay strictly in private artifacts repo.

### 下一步 {#gpu-next_action}

- Guarantee 1536M pool allocation or reduce fragmentation; evaluate porting UniXNU/NativeMetal Gen8 to A840v2.

### 证据 {#gpu-evidence}

- `device`: [\[wuji-gpu\] A840v2\(0x44050a01\) prof=1 done=11/11 rc=0x00000000 state=2 stage=S15 MEM pool=1536M used=1110M; WebKit.GPU syscall-mig 254/319 count = 0.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/patches/adreno-metal/0004-wuji-ios27-no-sandbox-mig-spam.patch)
  Command: <code>wuji_mux.py g</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 网络 {#network}

`device-verified`

组件: `QcaBluetooth`.

### 硬件与依赖 {#network-inputs}

- Qualcomm WCN7860 / Peach \(PCIe Gen3x2, ep 0x110e17cb\) Wi-Fi 6/7 + Bluetooth combo chip.

### 配置 {#network-configuration}

- wuji-wifi=3 \(ath12k Peach + 12 patch groups + unixnu-wpa\_supplicant\) active; wuji-bt=0 default while BT hang is bisected.

### 操作步骤 {#network-procedure}

- Boot with wuji-wifi=3 wuji-bt=0, connect to 5 GHz Wi-Fi 6 AP, and query 'wifi' over wuji-diag port 6278.

### 开发经验 {#network-findings}

- Wi-Fi 6 connects reliably with IPv4/IPv6 DAD complete and sustains 576-648.5 Mbps PHY rate with zero RX/TX errors.
- Bluetooth userspace and QcaBluetooth component are staged, but wuji-bt=3 currently stalls boot.

### 完成条件 {#network-completion}

- Full Internet connectivity over Wi-Fi 6 verified on hardware with zero packet drops or disconnects.

### 当前范围 {#network-limits}

- Bluetooth remains disabled by default \(wuji-bt=0\) pending boot-hang bisect.

### 下一步 {#network-next_action}

- Bisect wuji-bt=3 boot stall using staged btstop images and keep BT opt-in until verified.

### 证据 {#network-evidence}

- `device`: [\[wuji-wifi-net\] up=1 st=6 rssi=-49 f=5765 phy=6 bw=3 mcs=5 nss=2 rate=576.4 rx=42482\(e=0/0,nb=0\) tx=32579\(d=0\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/build-wuji-ath12k.py)
  Command: <code>wuji_mux.py wifi</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 音频 {#audio}

`device-verified`

### 硬件与依赖 {#audio-inputs}

- Dual AW88480 SmartPA speakers wired to Primary MI2S SD1 via Hexagon ADSP AudioReach GPR; CoreAudio ShengAudio.driver HAL.

### 配置 {#audio-configuration}

- wuji-audio=2; BTAudioHALPlugin bundle removed cleanly so only ShengAudio.driver loads \(\[wuji-audio\] bta\_clean=2 hal=5/0\).

### 操作步骤 {#audio-procedure}

- Boot with wuji-audio=2 and verify audio playback and CoreAudio HAL registration on device.

### 开发经验 {#audio-findings}

- Speaker audio plays on hardware with ShengAudio.driver registered in owner-trust.bundle.
- Removing BTAudioHALPlugin bundle eliminates HAL conflicts while keeping stock XPC string refs untouched.

### 完成条件 {#audio-completion}

- Hardware speaker output verified via ShengAudio.driver HAL.

### 当前范围 {#audio-limits}

- Bluetooth audio \(A2DP/HFP\) awaits wuji-bt=3 bring-up.

### 下一步 {#audio-next_action}

- Improve ADSP cold-boot reliability and verify microphone capture paths later.

### 证据 {#audio-evidence}

- `device`: [\[wuji-audio\] bta\_clean=2 hal=5/0; speaker playback previously confirmed on hardware.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/build-wuji-audio-hal.py)
  Command: <code>wuji_mux.py --secs 15</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 电源 {#power}

`device-verified`

### 硬件与依赖 {#power-inputs}

- SM8850 PSCI 1.0 SMC idle, battery fuel gauge, dual AW86937 linear haptic actuators, thermal zones.

### 配置 {#power-configuration}

- battery=1 wuji-psci-idle=1 wuji-haptics=2 wuji-adsp=2; diagnosticd disabled and WebKit MIG spam fixed.

### 操作步骤 {#power-procedure}

- Run idle and Safari browsing workloads while inspecting 'f' \(CPUF/PSCI/temps\) over wuji-diag port 6278.

### 开发经验 {#power-findings}

- Eliminating idle spin, disabling diagnosticd, and enabling PSCI C4 cooled the tablet dramatically: tcpu=45.9-52.1C, tgpu=45.1-50.5C, tier=0, \~85.8-86.2% C4 residency.
- Dual AW86937 haptics work via 'vib' commands.

### 完成条件 {#power-completion}

- Battery readout, PSCI C4 deep idle, cool thermals, and dual haptics verified on hardware.

### 当前范围 {#power-limits}

- ADSP cold-boot occasionally returns st=1 err=-60; suspend/resume sleep-to-RAM is not yet implemented.

### 下一步 {#power-next_action}

- Investigate intermittent ADSP timeout and continue power profiling.

### 证据 {#power-evidence}

- `device`: [tcpu=494/459dC tgpu=451dC tier=0 busy=75/4% PSCI mode=1 c4=3363312 wfi=555331 den=0 err=0 \(\~85.8% C4\).](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/scripts/wuji_battery.cpp)
  Command: <code>wuji_mux.py f</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 镜像组装 {#packaging}

`host-verified`

### 硬件与依赖 {#packaging-inputs}

- Free macos-26 GitHub Actions runners \(staggered: GPU addon first, kernel second\) publishing only to private artifacts repo.

### 配置 {#packaging-configuration}

- build-ipados27.yml builds kernel.macho with 1536 KiB spare \_\_TEXT\_EXEC+\_\_KLD and 496 KiB spare \_\_DATA; boot-args kept strictly under 1000 B.

### 操作步骤 {#packaging-procedure}

- Run build-gpu-addon.yml then build-ipados27.yml, verify SHA256SUMS, swap NGPUADD2/trustcache, keep pinned data.dbr, pack PE image.

### 开发经验 {#packaging-findings}

- Staggering the two macos-26 workflows avoids runner capacity cancellations.
- Local repack verifies 0 BTAudioHALPlugin bundle entries, 3 new GPU CDHashes, gpu\_fw\_embedded=true, and pinned data.dbr.

### 完成条件 {#packaging-completion}

- Reproducible CI + local repack pipeline documented step-by-step in docs/AI\_FLASHING\_GUIDE.md.

### 当前范围 {#packaging-limits}

- macOS 27.3 packaging will live in a separate repository once brought up.

### 下一步 {#packaging-next_action}

- Automate additional post-build marker checks directly inside CI workflows.

### 证据 {#packaging-evidence}

- `host`: [build-gpu-addon.yml \(8,846,169 B\) and build-ipados27.yml \(30,801,129 B; \_\_TEXT\_EXEC+\_\_KLD=10432/11968 KiB, \_\_DATA=1456/1952 KiB\) both green on macos-26.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/docs/AI_FLASHING_GUIDE.md)
  Command: <code>gh workflow run build-gpu-addon.yml &amp;&amp; gh workflow run build-ipados27.yml</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

## 诊断 {#diagnostics}

`device-verified`

### 硬件与依赖 {#diagnostics-inputs}

- In-kernel loopback:6278 console exposed over Apple USB mux \(DLXWUJI00001, 05AC:12AB\).

### 配置 {#diagnostics-configuration}

- wuji-diag-port=6278 provides live dmesg plus interactive commands: ?, h, g, f, t, imu, rot, adsp, wifi, audio, vib, bl, BOOTFB\!, BOOTOS\!.

### 操作步骤 {#diagnostics-procedure}

- Connect over usbmux port 6278 on DLXWUJI00001 and run diagnostic queries.

### 开发经验 {#diagnostics-findings}

- Live diagnostics isolated the Safari EdgeTip bias, WebKit.GPU syscall-mig 254/319 spam, WeChat set\_code\_unprotect\(\) error 4, and locationd EXC\_ARM\_PAC\_FAIL at 0xdac11a30 without requiring UART.

### 完成条件 {#diagnostics-completion}

- Full headless USB diagnostics, crash retrieval, and software reboot back to fastboot/Android verified on hardware.

### 当前范围 {#diagnostics-limits}

- No hardware UART wired; early pre-USB boot stalls rely on DarwinBoot screen output and binary bisecting.

### 下一步 {#diagnostics-next_action}

- Document recurring signatures in docs/AI\_FLASHING\_GUIDE.md as community PRs land.

### 证据 {#diagnostics-evidence}

- `device`: [Live console returns GPU, CPUF/PSCI, touch, IMU, and Wi-Fi telemetry cleanly over usbmux on DLXWUJI00001.](https://github.com/K1ym/UniXNU-wuji/blob/b17db32611406d944dd7c7b52886fee4b0bd0cf7/docs/AI_FLASHING_GUIDE.md)
  Command: <code>wuji_mux.py --port 6278 imu f wifi</code>. Revision: `d3bea0e765e3094eda5690ee426459f9b5d8f2f8`.

</div>
