# Xiaomi 13 Pro \(nuwa\)

[wh1stl3/UniXNU-nuwa](https://github.com/wh1stl3/UniXNU-nuwa)

<div v-pre>

Xiaomi 13 Pro \(nuwa, SM8550\) running iOS 18.6.2 \(22G100 / D64AP / iPhone14,3\) on slot b with true 120 Hz DPU scanout, arm64e Adreno 740 Metal, UFS 4.0 zero-copy, Wi-Fi/BT, DSP-bypass audio, haptics, BC1.2/UCSI charging, and PSCI deep sleep.

Source record: [porting.toml](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/porting.toml), `b1387793731dcbf9e36469621404fd196003d389`.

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
| [Image assembly](#packaging) | `device-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |
| [cellular](#cellular) | `host-verified` |
| [power-freq-bootargs-m6](#power-freq-bootargs-m6) | `device-verified` |

## Configuration {#configuration}

`device-verified`

Components: `ArmDTPlatform`, `Sm8550Platform`.

### Hardware and dependencies {#configuration-inputs}

- board.toml
- configs/\*\*
- dts/nuwa.dts
- profiles/nuwa-ios18/\*\*

### Configuration {#configuration-configuration}

- os\_profile = ios-18.6.2-22G100
- defconfig = nuwa\_ios18\_defconfig
- boot\_partition\_bytes = 100663296

### Procedure {#configuration-procedure}

- Validate porting.toml with porting-record.py check
- Build and pack via scripts/package.sh or buildkit

### Development findings {#configuration-findings}

- Aligned device.os\_profile and \[package.defconfig\] to ios-18.6.2-22G100; added D14 llms.txt, build/flash guide \(including 6 bk build preflight/proxy/patch rules\), and Layer 1/2 GitHub Actions workflows. 2026-12-30: fixed \#58 \(16K defaults memory-outside=0 with 2x consecutive clean boots\), completed shared Metal cache suffixes \(.idx.lock/.mtlb\), verified cool 4-track NUWABIN1 REPEAT \(APP\_LIBRARY 72.09 -&gt; 92.60 fps, ca\_cpu\_late=0; TODAY\_VIEW 95.54 fps\), and documented \#44 Neon High root-cause audit. 2026-12-31: slimmed BOOT\_ARGS 593B -&gt; 92B via PE\_builtin\_boot\_args\[\] \(\#61, keeping board.toml \[adt.defaults.u32\] strictly for PE\_get\_default\(\) keys\), landed \#62 7 freq/thermal fixes + \#60 M6 latch pacing + E6 2s EM-cycle debounce, and verified 4-track A/B \(total slow frames 143 -&gt; 105, -26.6%; IFPC gx-off 72.5%\). 2026-12-31b: landed \#60 D6 \(EL1 FEAT\_SSBS, start.o+cswitch.o verified\), \#60 D2/M7 \(1024 MiB LRU pruner + YCbCr 540/543, CDHash=b614e9928f94c85325120112916b62b3ebd19dd2\), and stage\_xnu\_objects.py offline xnu-restored-headers-cache fast path \(see docs/2026-12-31-16k-d2-m7-d6-power-observation.md\).

### Completion criteria {#configuration-completion}

- iOS 18.6.2 22G100 boots cleanly on slot b with zero panics and crashes=0.

### Current limits {#configuration-limits}

- Proprietary IPSW and vendor firmware remain out of tree per proprietary-files.txt.

### Next action {#configuration-next_action}

- Keep porting.toml updated on each milestone commit.

### Evidence {#configuration-evidence}

- `device`: [Native 16 KiB CPU + 4 KiB SMMU ubwc5 on slot b \(vendor\_boot\_ios18\_16k\_ubwc5.img, SHA-256 ac5adbe32fb696e4db707ca60d8d4b93881ce419dfaf60cf73847fccadbbb760\): 2x consecutive clean cold boots \(SIGP assert fix\), crisp webcam-verified iOS 18.6.2 home screen, SPACEATTRIBUTION\_KLOG\_HITS=0, WifiNet HW checksum offload WIFI st=17 err=0, DPU9 reg=1 hbb=16 uerr=0 mix=0x102 \(mapLayersToPanel fix, safe default dpu-ubwc=1\), PROF\_UBWC mode=1 ready=1 flips=0 err=0 reg=0 hbb=16, ADDN files=40 same=40 fail=0, DATA st=2 er=0, BT st=2, AUDIO st=60, ACM st=1 kb=1/2 pw=0, IOKIT busy=0, BAT 100%/4480mV/ma=646, THERM 48.3/46.7/47.7C, LAST\_HANG none, crashes=0. Cool 4-track NUWABIN1 REPEAT: HOME\_SWIPE10X 114.25 fps \(1x=95.3%, slow=37\), CC\_SWIPE 114.46 fps \(1x=96.2%, p99=16.56ms\), TODAY\_VIEW 95.54 fps \(1x=81.7%\), APP\_LIBRARY 92.60 fps \(1x=71.3%, ca\_cpu\_late=0\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/2026-12-30-16k-ubwc-wifi-offload-opt-observation.md)
  Command: <code>COM5 status &amp;&amp; COM5 prof</code>. Revision: `74a45f22ff31d6e54d04dc378716e6dd83094f32`.
- `device`: [Native 16 KiB CPU + 4 KiB SMMU ubwc1 on slot b \(vendor\_boot\_ios18\_16k\_ubwc1.img, SHA-256 0cf3fa0934be4c6006873739d57b85362e86b0b7c9dd7d3aa6d073fb0a09e6d3\): DPU9 reg=1 hbb=16 uerr=0 mix=0x102, PROF\_UBWC mode=1 ready=1 flips=0 err=0 reg=0 hbb=16, PROF\_RECLAIM calls=0 trig=0 throt=0 last=0, GPUL=1315/0/0/0, ADDN files=40 same=40 fail=0, DATA st=2 er=0, WIFI st=17, BT st=2, AUDIO st=60, ACM st=1 kb=1/2 pw=0, IOKIT busy=0, IFPC fail=0, BAT 100%/4483mV/ma=550, THERM 47.9/47.5/47.7C, LAST\_HANG none, crashes=0. Cool 4-track NUWABIN1 REPEAT: HOME\_SWIPE10X 115.33 fps \(1x=95.5%\), CC\_SWIPE 104.85 fps \(1x=96.8%\), TODAY\_VIEW 94.82 fps \(1x=80.7%\), APP\_LIBRARY 92.88 fps \(1x=71.7%, max=24.83ms, ca\_cpu\_late=0\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/2026-12-30-16k-dpu-ubwc-gpu-opt-observation.md)
  Command: <code>COM5 status &amp;&amp; COM5 prof</code>. Revision: `9213b11588a2a685963a17d0e56a89d154e4b6be`.
- `device`: [Native 16 KiB CPU + 4 KiB SMMU rc6 with gpu-owned-coherent=1 on slot b \(vendor\_boot\_ios18\_16k\_rc6.img, SHA-256 a5300a877b5447b06418946f9b8a63d1c9ad9191079683d7db65ea448eaccdaa, assym.s KERNEL\_STACK\_SIZE=32768\): COH H d64/64 a1 r1024/0 w1024/1024 s0 k6 -&gt; on, MEM max=10154MB pg=16384/16384/16384 comp=2 kf=0x11060, ADDN files=40 same=40 fail=0, DATA st=2 er=0, WIFI st=17, BT st=2, AUDIO st=60, IFPC req=1 st=2, BB st=4 step=8 err=0 smp=6 glk=1 seen=7 m=5 om=134/3 tr=13/6/3 rw=6/0 rm=0/3 d=7 u=3, ACM pw=0, IOKIT busy=0, BAT 100%/4465mV/ma=0, THERM 46.3/46.3/46.5C, LAST\_HANG none, crashes=0. HOME\_SWIPE10X 116.22 fps \(1x=96.2%\), CC\_SWIPE 118.44 fps \(1x=98.1%\), TODAY\_VIEW 93.48 fps \(+5.50% vs coh=0, 1x=80.6% matching 4K 80.7%\), APP\_LIBRARY 72.09 fps.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/2026-12-30-native-16k-observation.md)
  Command: <code>COM5 status</code>. Revision: `d067efe6289784377e19361c78b32dde6d6040dc`.
- `device`: [Booted vendor\_boot\_ios18\_wave3.img \(SHA-256 0babfb770f23be4c5ce199b98862c1a3480f8d5f2a42d0e3a65ec93883eaccd9\) on slot b with 32 MiB boot\_b \(DarwinBoot 65b337aa6\) and true 32 KiB kernel stacks: ADDN files=40 same=40 fail=0 err=0, DATA st=2 er=0, UFS aq=48930/48930/11/1 poison=0/0/0, SLEEP st=1 phase=1 entries=2 pwr\_wakes=2 asleep\_ms=107033 spur=0 rc=0, PANEL slp=0/2/2/0, BT st=2 rc=0, AUDIO st=60 amps=3/0/0, WIFI st=17, IFPC off=990 on=3743 fail=0, Weather live UI zero reset, libNuwaAppleID CDHash=ce57848cfb6d714831fd666653ac1cb531c03076 deployed, BB rm=0/3 d=7 u=3 m=5 om=134/3, ACM pw=0, BAT 100%/4466mV/ma=+176, crashes=0, LAST\_HANG none.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/2026-12-30-wave1-3-observation.md)
  Command: <code>COM5 status</code>. Revision: `831c4c09b11678e875c34f028dba4ef5b31a0bea`.
- `device`: [Booted vendor\_boot\_ios18\_final\_clean.img \(SHA-256 7a78977f622b523c8b10161580a49c1f181fe43f9baeaa31186ed85f3a401344\) on slot b: ADDN files=39 wr=0 same=39 fail=0, SLEEP st=1 phase=1 entries=1 pwr\_wakes=1 wifi\_m3=0 usb\_inh=1 asleep\_ms=77206 spur=0 rc=0, GPUL=645/0/0/0, UFS aq=46779/46779 aq\_e=0x0 poison=0/0/0, DATA st=2 er=0, BAT 100%/4467mV/ma=0, THERM 48.3/47.5/47.3C, crashes=0, LAST\_HANG none.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>python3 ../UniXNU-upstream/scripts/porting-record.py check --device . &amp;&amp; COM5 status</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- proprietary-files.txt
- uefi-nuwa \(nuwaPkg\)

### Configuration {#firmware-configuration}

- ENABLE\_SECUREBOOT = 0
- MEMORY\_PROTECTION = TRUE
- SHIP\_MODE = FALSE

### Procedure {#firmware-procedure}

- Checkout Project-Silicium Device-Binaries locally and build nuwaPkg via Mu-Silicium

### Development findings {#firmware-findings}

- Clean black Apple logo handoff without boot text flash; splash\_region reserved at 0xb8000000.

### Completion criteria {#firmware-completion}

- Stable boot handoff from UEFI to XNU on slot b with automatic panic-text-to-ramoops fallback to fastboot.

### Current limits {#firmware-limits}

- Binaries/nuwa/\*\* stays out of git and is referenced via SHA-256 manifest in proprietary-files.txt.

### Next action {#firmware-next_action}

- Maintain manifest verification for new UEFI firmware updates.

### Evidence {#firmware-evidence}

- `device`: [Flashed slot b safely; COM5 enumerated in \~24.1s and reached iOS 18.6.2 lockscreen/home with LAST\_HANG none.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>powershell -File scripts/flash_nuwa_slotb.ps1 -Image .cache/vendor_boot_ios18_w3_bb_p1.img -WaitPort</code>. Revision: `67ea24ea49fbabbdca29b1bf68fe351aa86a7581`.

## CPU and interrupts {#cpu}

`device-verified`

Components: `ArmCpu`.

### Hardware and dependencies {#cpu-inputs}

- SM8550 3+4+1 EPSS DVFS tables
- PSCI v1.1 suspend states

### Configuration {#cpu-configuration}

- PSCI mode=1 active / mode=2 screen-off deep sleep
- X3 dual-gate + AST\_QUANTUM up-migrate + lsb\_next rotation
- connectivity TG E-steering
- WI/quantum perfcontrol v7 boost
- ThermalPolicy slew-rate clamping

### Procedure {#cpu-procedure}

- Run host policy tests and verify 8-core online + 4-track NUWABIN1 + 120s screen-off deep sleep on device

### Development findings {#cpu-findings}

- All 8 CPUs online; added tcp\_log.o/udp\_log.o leaf-object replacement \(net\_log\_objects.py\) silencing XNU 11417 DEVELOPMENT network log spam \(3x live COM5 klog dumps: tcp/udp=0\) and ThermalProbe.h TSENS \[-40C, +150C\] range bounds guard. 2026-12-31: \#62 fixes ACV=8 Tier&gt;=2, NuwaPowerOptPolicy wiring, Prime 100% overwrite, 1.50x/700pm ramp, d0 75% HID, UFS cold-start boost, pubglite55 thermal alignment, and gold\_shed multi-core release \(see docs/2026-12-31-16k-freq-policy-and-bootargs-observation.md\). 2026-12-31b: \#62 WI 50ms run-gap filter + nuwa\_wi\_should\_boost\_overrun + dynamic Prime parking \(NuwaPrimeParkPolicy.h, HOST\_C\_TESTS 49/49 PASS\) lowered idle home THERM to 43.2-44.0/43.2-43.6/43.8-44.2C, Prime lowest band 60.1%, idle GPU IFPC gx-off 94.1% \(busy 0.028%\), BAT +532..+584 mA with 3-track slow frames 103-&gt;102 \(see docs/2026-12-31-16k-d2-m7-d6-power-observation.md\).

### Completion criteria {#cpu-completion}

- HOME\_SWIPE10X\_post\_w12 REPEAT avg=108.69fps p50=8.27ms p95=16.58ms p99=16.63ms 1%low=60.11fps &gt;=3x=0.0%; SLEEP st=1 phase=1 entries=2 pwr\_wakes=2 asleep\_ms=155308 spur=0 rc=0; THERM cpu=38.1C gpu=38.5C ddr=38.2C cap=100%/L8.

### Current limits {#cpu-limits}

- Unplugged battery mA drain measurement remains open in ISSUES.md \(\#28/\#20\).

### Next action {#cpu-next_action}

- Measure unplugged screen-off standby drain and tune background CPUMON \(\#32\).

### Evidence {#cpu-evidence}

- `device`: [All 8 CPUs online, PSCI mode=1/2 err=0, asleep\_ms=79375 spur=0 rc=0, zero hangs.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 status</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_REST\_POLICY PASS.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_rest_policy_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_rest_policy_host.c -o /tmp/t &amp;&amp; /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_PERF\_THERMAL\_POLICY PASS \(slew clamping + DCVS span\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_perf_thermal_policy_host.c)
  Command: <code>clang -O0 -g -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_perf_thermal_policy_host.c -o /tmp/t &amp;&amp; setarch x86_64 -R /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_SCHED\_POLICY PASS \(dual-gate, panel-dark invariant, up-migrate, rotation, WI, TG match, 100k fuzz\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_sched_policy_host.c)
  Command: <code>clang -O0 -g -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_sched_policy_host.c -o /tmp/t &amp;&amp; setarch x86_64 -R /tmp/t</code>. Revision: `67ea24ea49fbabbdca29b1bf68fe351aa86a7581`.

## Memory and DMA {#memory}

`device-verified`

Components: `XnuPrelink`.

### Hardware and dependencies {#memory-inputs}

- SM8550 12 GiB RAM map
- xnu-11417 4 KiB kernel page size

### Configuration {#memory-configuration}

- validation\_disables=0x11060 \(KF\_COMPRSV\_OVRD\)
- vm\_compressor=2

### Procedure {#memory-procedure}

- Verify MEM telemetry line and crash-free stability on device

### Development findings {#memory-findings}

- Closed \#32 with 4K-safe kIOMemoryLedgerTagGraphics accounting \(GPUL=679/0/0/0\), wired headroom guard, 2-strike BG CPUMON, and critical daemon Jetsam protection. 2026-12-31: moved 26 PE\_parse\_boot\_argn\(\) integer switches into BootWatchdogPolicy.c PE\_builtin\_boot\_args\[\] \(\#61, BOOT\_ARGS 593B -&gt; 92B\).

### Completion criteria {#memory-completion}

- MEM max=10170MB out=15MB ref=0 tier=12G bo\_cap=256MB pg=4096/4096/4096 comp=2 kf=0x11060 cwp=0 GPUL=679/0/0/0.

### Current limits {#memory-limits}

- Observe Photos video playback compatibility with gpu-llcc \(\#24\); camera rear IMX989 deferred \(\#16\); ADSP sensors default off \(\#11\).

### Next action {#memory-next_action}

- Evaluate Wave 4B.2 DPU 9.0 multi-layer scanout after upstream GopFramebuffer ABI v2 lands \(\#31\).

### Evidence {#memory-evidence}

- `device`: [Confirmed pg=4096/4096/4096 comp=2 kf=0x11060 cwp=0 with crashes=0.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 status</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.

## Storage and root {#storage}

`device-verified`

Components: `ShengUfs`, `RamBlock`, `VerifiedRoot`, `VirtioMmioBlock`.

### Hardware and dependencies {#storage-inputs}

- SM8550 UFS 4.0 LUNs
- RetainedPersist Data store

### Configuration {#storage-configuration}

- kUcdStride=4096
- kMaxPrds=192
- kPipe=16
- 31-slot cross-thread async R/W pool \(16-write cap, thread-agnostic WriteFlushGate\)

### Procedure {#storage-procedure}

- Run host ASan+UBSan+TSan async/telemetry/window tests and verify ufs-bench, ufs-wbench, aq\_r/aq\_w counters, poison=0/0/0, and DATA mount across reboots

### Development findings {#storage-findings}

- Closed \#33: fixed runBatch\(\) index-0 zombie-slot HoL inversion with out-of-order sliding-window harvesting \(seq1=1296-&gt;seq16=3142MB/s, r4k1=13730-&gt;r4k16=164782IOPS avg=6us, err=0\); replaced thread-owned IORWLock flushRw with thread-agnostic WriteFlushGate and preCb commitRun/endWrite ordering to enable true cross-thread async writes \(sync\_seq=798-&gt;async\_seq=1736MB/s 2.18x, async\_w4k16=295910IOPS, verr=0, aq\_w=23645/23645, aq\_e=0x0, DATA st=2 er=0\); fixed DME\_GET return-value inversion \(HS-Gear5x2: tx:HG5x2/rx:HG5x2/hs:A\).

### Completion criteria {#storage-completion}

- UFS2 link=pm:0x11/tx:HG5x2/rx:HG5x2/hs:A wb=st:2/en:1/fl:0x7-&gt;0x7/life:6/av:10/cur:6144 iacr=0x81010401; UFS\_BENCH rc=0 st=0 seq1=1296MB/s seq16=3142MB/s r4k1=13730IOPS\(avg=72us,p99=82us\) r4k16=164782IOPS\(avg=6us\) err=0; UFS\_WBENCH rc=0 sync\_seq=798MB/s async\_seq=1736MB/s sync\_w4k16=288898IOPS async\_w4k1=111255IOPS async\_w4k16=295910IOPS verr=0 aqw\_dt=127; aq=45666/45666/1/5 aq\_r=22021/22021 aq\_w=23645/23645 aq\_e=0x0; DATA st=2 er=0.

### Current limits {#storage-limits}

- LaunchServices .csstore persistence remains disabled to preserve all 50+ system apps \(native\_ls\_store\_drop retained\).

### Next action {#storage-next_action}

- Maintain UFS 4.0 async R/W and HS-Gear5x2 baseline; monitor poison/aq\_e counters on future kernel updates.

### Evidence {#storage-evidence}

- `device`: [UFS zc=21072/28240 poison=0/0/0 coh=1/1 and DATA st=2 er=0 verified.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 status</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_UFS\_ASYNC PASS \(concurrent claim, out-of-order harvest, timeout CAS, cb ring\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_ufs_async_host.c)
  Command: <code>clang -O0 -g -Wall -Wextra -Werror -fsanitize=address,undefined -pthread -Ipackage/nuwa-ufs tests/test_nuwa_ufs_async_host.c -o /tmp/t &amp;&amp; setarch x86_64 -R /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.

## Display {#display}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#display-inputs}

- Samsung E6 LTPO AMOLED DCS timings
- 22G100 UIKitCore/TelephonyUI geometry fixups

### Configuration {#display-configuration}

- 1284x2856 logical 20:9 \(428x952 pt @3x\)
- PANEL mode=120 peak=120Hz
- nuwa-panel-sleep=1
- 200ms Q16 ease-out wake ramp

### Procedure {#display-procedure}

- Run 4-track NUWABIN1 benchmark and verify &lt;3s/&gt;5s panel sleep/wake smooth ramp + backlight slider on device

### Development findings {#display-findings}

- True 120 Hz zero-copy scanout, slp\_err=0 across repeated sleep/wake cycles, exact 20:9 UI geometry, and fixed \#41 \(&gt;=3s wake instant brightness jump\) via pre-wake trigger, explicit DBV=0 before DISPON, and 200ms Q16 ease-out ramp. 2026-12-31: added \#60 M6 120 Hz VBlank latch pacing \(8ms fence timer, gop-fence-missed-global=1, stopVsync cleanup\) and E6 2s EM-cycle debounce \(NuwaEmCycleDebounce.h\).

### Completion criteria {#display-completion}

- HOME\_SWIPE10X\_post\_w3 REPEAT avg=107.91fps p50=8.27ms p95=16.55ms p99=16.82ms 1%low=59.46fps &gt;=3x=0.0%; PANEL slp=0/6/6/0 slp\_err=0 cpy=0.

### Current limits {#display-limits}

- DPU 9.0 4-layer direct scanout \(\#31\) awaits exact 22G100 IOMFBSwapIORequest offset derivation.

### Next action {#display-next_action}

- Derive 22G100 IOMFBSwapIORequest ABI offsets before attempting 4-layer direct scanout \(\#31\).

### Evidence {#display-evidence}

- `device`: [PANEL mode=120 peak=120Hz slp\_err=0, DISP cpy=0, SWP2 rej=0, settings 116.64fps \(p50=8.26ms\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 trace-start / 10x swipes / trace-stop / trace-dump</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_WAKE\_RAMP PASS \(Q16 ease-out ramp, timeout, sleep/dim interrupts\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_wake_ramp_host.c)
  Command: <code>clang -O0 -g -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_wake_ramp_host.c -o /tmp/t &amp;&amp; setarch x86_64 -R /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_BACKLIGHT\_CURVE PASS \(33-pt Q16 LUT gamma=2.2, zero-float, monotonicity, wake-ramp compat\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_backlight_curve_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_backlight_curve_host.c -o /tmp/t &amp;&amp; setarch x86_64 -R /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `source`: [Documented 20:9 1284x2856 geometry specification and 8 surgical text\_fixups.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/nuwa-ios18-20x9-display-ui-geometry.md)

## Input {#input}

`device-verified`

### Hardware and dependencies {#input-inputs}

- ST FTM5 touch controller \(GPIO 25\)
- PM8550B HAP525\_HV linear motor

### Configuration {#input-configuration}

- 0 Hz IRQ mode + double-tap wake
- 10-finger NuwaEdgeFilter + FTS\_TOUCH\_PALM
- UIKitCore 10.0 pt keyboard inset \(0a90641e\)
- 4 ms min haptic click + VMAX 3600 mV

### Procedure {#input-procedure}

- Run host ASan+UBSan tests and verify touch, keyboard snap, and haptics status on device

### Development findings {#input-findings}

- Closed \#35 \(edge palm rejection + 10.0 pt portrait keyboard inset\) and \#33 \(layered haptic waveforms, AUTORES\_EN=0\) with zero regression to 0 Hz IRQ or double-tap wake.

### Completion criteria {#input-completion}

- HID st=5 dp=1 poll=0 irq=1 cid=3640 ttw=2/0/6; HAPTICS st=3 id=277/278 rev=404 err=0 flt=0.

### Current limits {#input-limits}

- Minor keyboard corner radius and hardware button HUD alignment deferred \(\#6\).

### Next action {#input-next_action}

- Maintain zero-poll IRQ behavior when re-enabling ADSP sensors \(\#11/\#30\).

### Evidence {#input-evidence}

- `device`: [Verified 10.0 pt symmetric keyboard inset in snap\_final\_keyboard\_10pt.png, HID poll=0 irq=1 ttw=2, HAPTICS st=3 err=0 flt=0.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 snap preview + COM5 status</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_HAPTICS PASS.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_haptics_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_haptics_host.c -o /tmp/t &amp;&amp; /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_TOUCH\_EDGE PASS.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_touch_edge_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage -Ipackage/nuwa-touch tests/test_nuwa_touch_edge_host.c -o /tmp/t &amp;&amp; /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.

## GPU {#gpu}

`device-verified`

Components: `Adreno740`, `AdrenoFirmware`, `AdrenoPM4`, `ArmSmmu4K`, `NativeMetal`, `AppleKeyStoreState`.

### Hardware and dependencies {#gpu-inputs}

- wh1stl3/NativeMetal arm64e
- air-cache.nmpack
- vpu30\_4v.mbn \(local OTA\)

### Configuration {#gpu-configuration}

- LLCC GPU SCID 9 + HTW SCID 11 \(cpuss-llcc=0\)
- IFPC enabled
- NEON BT.709 YCbCr for read-only 420v/420f
- PR \#138 a740\_vsc\_promote\_enabled

### Procedure {#gpu-procedure}

- Build arm64e NativeAdrenoMetal, assemble overlay, flash slot b, verify 4-track benchmark and GPU counters

### Development findings {#gpu-findings}

- Enabled NativeMetal PR \#138 \(a740\_vsc\_promote\_enabled\) while keeping \#38 NEON BT.709 YCbCr-&gt;BGRA8Unorm and \#32 kIOMemoryLedgerTagGraphics accounting; home swipe repeat avg rose 99.94 -&gt; 107.91 fps \(+8.0%\) and p99 halved 33.11 -&gt; 16.82 ms. 2026-12-31: \#62 removed 1.2s IFPC blocker \(gx-off 72.5%, GPU busy 3.30%\), enabled demand-gated display\_wake, lowered top jump to 65%, raised thermal trips to 80/84/88C, and wired real sheng\_gpu\_note\_display\_wait\(\).

### Completion criteria {#gpu-completion}

- CDHash=29b6be6b9e9d404d3682e1b44a6433cca0cbe2f6; OVERLAY\_OK entries=39; GPUL=644/0/0/0; LLCC en=1 fail=0; VPU st=6 state=2 err=0.

### Current limits {#gpu-limits}

- Observe Photos video playback compatibility with gpu-llcc \(\#24\); camera rear IMX989 deferred \(\#16\); ADSP sensors default off \(\#11\).

### Next action {#gpu-next_action}

- Add kIOMemoryLedgerTagGraphics accounting with 4K-safe Jetsam limits \(\#32\).

### Evidence {#gpu-evidence}

- `device`: [PR \#138 NativeAdrenoMetal CDHash=29b6be6b9e9d404d3682e1b44a6433cca0cbe2f6: HOME\_SWIPE10X\_post\_w3 avg=107.91fps p99=16.82ms &gt;=3x=0.0%, GPUL=644/0/0/0, crashes=0.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 double-home + snap preview + COM5 status</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `source`: [Camera DTBO/GPIO/regulator specs preserved for Phase 4 rear camera bringup.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/nuwa-ios18-camera-bringup-plan.md)
- `source`: [ADSP Sensors FastRPC layout and screen-off reset investigation preserved.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/nuwa-ios18-sensors-fastrpc-progress.md)

## Network {#network}

`device-verified`

Components: `Ath12kWifi`.

### Hardware and dependencies {#network-inputs}

- QCN/WCN7850 Wi-Fi &amp; BT firmware \(local extraction\)

### Configuration {#network-configuration}

- 16-slot per-PID LRU scan cursor
- kChannelsInfo \(207\) native 26-ch table
- sparse WPS rescan
- BT -EBUSY sleep retry

### Procedure {#network-procedure}

- Verify Wi-Fi association, locationd shim injection, scan cursor/channels, BT telemetry, and sleep/wake recovery

### Development findings {#network-findings}

- Wi-Fi stays associated; BT survives deep sleep without drops; closed \#36 Wi-Fi Location via NuwaLocationdShim, kChannelsInfo \(207\), \(pid, req\_key\) 16-slot LRU cursor, bounded 26-ch scan, 20s periodic WPS rescan, IE 1/50 rates\[\], and ioctl 470/471/473/481/483 acceptance.

### Completion criteria {#network-completion}

- WIFI bss=11 air=4 r11=72 rx=13677 err=0; Maps blue dot &amp; live weather badge converged; BT st=2 drop=0 ibs=13/13.

### Current limits {#network-limits}

- Apple ID/iCloud login flow \(\#15\) remains open in ISSUES.md.

### Next action {#network-next_action}

- User live test for Apple ID login, iCloud, App Store, and sign-out \(\#15\); device-side redwood\_nacd and standalone APNs identity are ready.

### Evidence {#network-evidence}

- `device`: [WIFI st=17 sta=6 err=0 and BT st=2 drop=0 verified.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 status</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_BT\_SLEEP\_POLICY PASS.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_bt_sleep_policy_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined tests/test_nuwa_bt_sleep_policy_host.c -o /tmp/t &amp;&amp; /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_WIFI\_SCAN\_CURSOR PASS \(16-slot LRU per-PID cursor\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_wifi_scan_cursor_host.c)
  Command: <code>clang -O0 -g -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_wifi_scan_cursor_host.c -o /tmp/t &amp;&amp; setarch x86_64 -R /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.

## Audio {#audio}

`device-verified`

### Hardware and dependencies {#audio-inputs}

- Dual CS35L41 smart amplifiers
- 22G100 MediaExperience/VirtualAudio text\_fixups

### Configuration {#audio-configuration}

- Pure DSP-bypass \(nuwa-halo=1 opt-in\)
- HPF + -7/-2 dBFS DRC/limiter
- MediaExperience 1d2ea88 -&gt; mov w0, \#0

### Procedure {#audio-procedure}

- Run host audio guard/shutdown tests and verify cold-boot Control Center volume snaps at high and low memory levels

### Development findings {#audio-findings}

- Closed \#2 by suppressing ButtonsCanChangeRingerVolume in MediaExperience so cold-boot Control Center shows remembered media volume with 0 px jump on brightness drag.

### Completion criteria {#audio-completion}

- AUDIO st=60 rc=0 mic=1 ioa2=1/2 vol=100 pk=713; SPK amps=3 pll=0 err=0.

### Current limits {#audio-limits}

- Subjective ear-test review of DSP-bypass speaker distortion/ringtone onset remains open \(\#1\).

### Next action {#audio-next_action}

- Tune CS35\_GAIN\_DB / DRC ceiling if needed after user listening review \(\#1\).

### Evidence {#audio-evidence}

- `device`: [Cold-boot brightness drag produced 0 px volume bar jump at both \~78% and \~12%; AUDIO st=60 rc=0, SPK amps=3 err=0.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 snap preview (high &amp; low cold boots) + COM5 status</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_AUDIO\_GUARD PASS.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_audio_guard_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_audio_guard_host.c package/NuwaCs35l41.c -lm -o /tmp/t &amp;&amp; /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_AUDIO\_SHUTDOWN PASS.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_audio_shutdown_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_audio_shutdown_host.c -o /tmp/t &amp;&amp; /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.

## Power {#power}

`device-verified`

### Hardware and dependencies {#power-inputs}

- SM8550 ADSP PMIC battmgr
- UCSI type-C controller

### Configuration {#power-configuration}

- XM\_PROP\_MTBF\_CURRENT = 0x62
- event-driven UCSI backoff
- chg-limit bypass control

### Procedure {#power-procedure}

- Run host battery/charge policy tests and verify net charging + UCSI status on device

### Development findings {#power-findings}

- BC1.2 DCP 1.5A net charging, bypass charge limiting, and native AppleSmartBattery/PerfPowerServices statistics verified with 0 Hz powerd notification gating.

### Completion criteria {#power-completion}

- UCSI st=9 ready=1 err=0; BAT pct=100% mv=4460 upd=5/42; Settings &gt; Battery UI verified.

### Current limits {#power-limits}

- Physical PD/PPS and Xiaomi proprietary fast-charger testing remains open \(\#20\).

### Next action {#power-next_action}

- Verify physical PD/PPS and Xiaomi proprietary fast-charger power curves \(\#20\).

### Evidence {#power-evidence}

- `device`: [UCSI st=9 ready=1 err=0, BAT pct=100% mv=4467 ma=18.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 status</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_BATTERY\_AND\_UCSI\_POLICY PASS.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_battery_wake_policy_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_battery_wake_policy_host.c -o /tmp/t &amp;&amp; /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_CHARGE\_POLICY PASS.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_charge_policy_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_charge_policy_host.c package/ShengBattmgr.c -o /tmp/t &amp;&amp; /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.
- `host`: [TEST\_NUWA\_POWER\_OPT PASS \(idle tail step-down, IFPC quiet guard, USB backoff\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_power_opt_host.c)
  Command: <code>clang -O2 -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage tests/test_nuwa_power_opt_host.c -o /tmp/t &amp;&amp; setarch x86_64 -R /tmp/t</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.

## Image assembly {#packaging}

`device-verified`

### Hardware and dependencies {#packaging-inputs}

- UniXNU/templates/package.sh
- board.toml \[package\]
- profiles/nuwa-ios18/overlay-manifest.json

### Configuration {#packaging-configuration}

- boot\_partition\_bytes = 100663296
- Layer 1 ci.yml + Layer 2 package.yml

### Procedure {#packaging-procedure}

- Validate scripts/package.sh syntax, run CI checks, and flash slot b via flash\_nuwa\_slotb.ps1

### Development findings {#packaging-findings}

- Copied canonical UniXNU/templates/package.sh untouched, added boot\_partition\_bytes = 100663296, and added Layer 1/2 GitHub Actions workflows. 2026-12-31: registered test\_nuwa\_em\_cycle\_debounce\_host and expanded \#62 host ASan+UBSan tests \(HOST\_C\_TESTS\_OK 48/48\).

### Completion criteria {#packaging-completion}

- flash\_nuwa\_slotb.ps1 verified slot b size, product, bootable state, and USB serial enumeration.

### Current limits {#packaging-limits}

- Full vendor\_boot packaging requires out-of-tree IPSW and ROM firmware listed in proprietary-files.txt.

### Next action {#packaging-next_action}

- Keep Layer 1 ci.yml green on every push to main.

### Evidence {#packaging-evidence}

- `device`: [96 MiB vendor\_boot\_b image \(SHA-256 7ef749e869cea16dcb1316acfd55c8710e3ef81752ea6b4a1464cdeed08f776c\) flashed, slot b verified bootable, COM5 online in 23.5s.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/llm-build-and-flash.md)
  Command: <code>powershell -File scripts/flash_nuwa_slotb.ps1 -Image .cache/vendor_boot_ios18_w3_perf.img -WaitPort</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- DWC3 HS CDC-ACM \(COM5\)
- ramoops panic text buffer

### Configuration {#diagnostics-configuration}

- NUWABIN1 binary preview/trace protocol
- automatic panic reboot to fastboot

### Procedure {#diagnostics-procedure}

- Verify status, snap preview, trace-dump, crash, and last-hang commands over COM5

### Development findings {#diagnostics-findings}

- Automated single-handle COM5 verification supports screenshots, 4-track NUWABIN1 traces, and post-panic diagnostics without holding panic screens.

### Completion criteria {#diagnostics-completion}

- All COM5 diagnostic commands verified; crashes=0 and LAST\_HANG none.

### Current limits {#diagnostics-limits}

- No on-device screen-recording encoder yet \(\#34\).

### Next action {#diagnostics-next_action}

- Keep diagnostic output free of private identifiers.

### Evidence {#diagnostics-evidence}

- `device`: [crashes=0, LAST\_HANG none, IOKIT busy=0 \(quiet\), 4-track NUWABIN1 traces decoded cleanly.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/verification-ios18.md)
  Command: <code>COM5 status / crash / last-hang</code>. Revision: `fe4a08421e31a97cb37cb81749147f9e7c447561`.

## cellular {#cellular}

`host-verified`

### Hardware and dependencies {#cellular-inputs}

- SM8550 SDX70 modem read-only FAT16 &amp; reserved-memory map

### Configuration {#cellular-configuration}

- baseband=0 default off \(opt-in baseband=1\)
- RAM-only RMTFS write sink
- strict IMEI/ICCID/IMSI redaction

### Procedure {#cellular-procedure}

- Run host ASan+UBSan baseband phase 1 test; verify baseband=0 BB off on device

### Development findings {#cellular-findings}

- Phase 1 read-only transport, QMI DMS/UIM/NAS decoders, and PII redaction landed with baseband=0 default verified \(BB off, crashes=0, zero regression\). 2026-12-31 Phase 2: added redacted DMS operating-mode history \(dmsh\), UIM card/app telemetry, and pure-C11 on-demand QMI LOC GNSS lease FSM \(NuwaBasebandLoc.h\) with COM5 gnss start/stop/status \(ZERO coordinates printed\). On device, BB reaches st=4 step=8 err=0 smp=6 glk=1 srv=47 seen=7 ok; GNSS start returns rc=-19 because SDX70 in m=5 \(PERSISTENT\_LPM\) does not advertise QMI service 0x10 \(LOC\) on QRTR \(l=0/0/0, dmsh=5,ff,ff,ff, uim=255/255/0\).

### Completion criteria {#cellular-completion}

- TEST\_NUWA\_BASEBAND\_PHASE1 PASS; TEST\_NUWA\_BASEBAND\_PHASE2 PASS; TEST\_NUWA\_GNSS\_LOC PASS; device BB st=4 step=8 err=0 srv=47 ok \(redacted\).

### Current limits {#cellular-limits}

- SDX70 remains in PERSISTENT\_LPM \(m=5\) and does not advertise QMI LOC \(0x10\) until exiting LPM \(\#22\).

### Next action {#cellular-next_action}

- Trace SDX70 QMI\_ERR 0x34 exit-from-LPM prerequisites \(MCFG/EFS/UIM\) before re-testing QMI LOC \(\#22\).

### Evidence {#cellular-evidence}

- `host`: [TEST\_NUWA\_BASEBAND\_PHASE1 PASS \(gate, non-overlap, TFTP sanitize, QMI DMS/UIM/NAS, zero PII slice leak\).](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/tests/test_nuwa_baseband_phase1_host.c)
  Command: <code>clang -O0 -g -Wall -Wextra -Werror -fsanitize=address,undefined -Ipackage -Ipackage/baseband tests/test_nuwa_baseband_phase1_host.c package/baseband/NuwaBasebandGate.c package/baseband/NuwaModemQrtr.c package/baseband/NuwaModemRmtfs.c package/baseband/NuwaModemTftp.c -o /tmp/t &amp;&amp; setarch x86_64 -R /tmp/t</code>. Revision: `67ea24ea49fbabbdca29b1bf68fe351aa86a7581`.

## power-freq-bootargs-m6 {#power-freq-bootargs-m6}

`device-verified`

Components: `GopFramebuffer`.

### Hardware and dependencies {#power-freq-bootargs-m6-inputs}

- profiles/nuwa-ios18/profile.json
- board.toml

### Configuration {#power-freq-bootargs-m6-configuration}

- BOOT\_ARGS=92B \(command line\) + PE\_builtin\_boot\_args\[\]
- dpu-ubwc=1
- 1284x2856

### Procedure {#power-freq-bootargs-m6-procedure}

- Build vendor\_boot via buildkit, flash nuwa slot b, verify all peripherals and 4-track NUWABIN1 REPEAT A/B vs a740\_vsc\_nom1, run WSL gates

### Development findings {#power-freq-bootargs-m6-findings}

- PE\_parse\_boot\_argn\(\) only checks CommandLine and PE\_builtin\_boot\_args\[\], not ADT /defaults; moving 26 integer switches to PE\_builtin\_boot\_args\[\] shrank BOOT\_ARGS from 593B to 92B with zero peripheral regression.
- Fixing all 7 \#62 frequency/thermal bugs and landing \#60 M6 latch pacing + E6 2s EM-cycle debounce improved all 4 tracks \(total slow frames 143 -&gt; 105, -26.6%\) and drove GPU IFPC gx-off to 72.5% \(3.30% GPU busy\).
- 2026-12-31 sleep/M9/BB/GNSS/CAM run \(vendor\_boot sha256=8fd54bacc33c5b134e47fcba501be48ecfdd09a009b9f00f63346c27d9f59aea\): \#28 USB sleep poll fix \(150ms-&gt;4ms\) + early watchdog clear passed 2 consecutive standalone 125s SLEEP tests; cool 4-track NUWABIN1 REPEAT reached 88 total slow frames \(HOME 116.20/slow=35, CC 121.02/1x=100%/slow=0, TODAY 117.01/slow=16, APP\_LIB 106.71/slow=37\).
- 2026-12-31b \#28 root-cause fix \(vendor\_boot\_ios18\_fix\_zerobw.img sha256=75d170a531b83486a0fbdc051c127a5519add44c7c76d22a54437aa38d32aa7b\): bisect + PMK8550 PON \(wr=c4\) + real-time \[WT\] proved gpuVoteZeroBw\(\) dropping CN0/SH0/MC0=0 during screen-off caused AHB/NoC hang when ringMmioIfpc/preempt touched GX on CPU0 while CPUs 1..7 were in PSCI mode=2. Added NuwaGpuDarkPolicy.h \(default gpu-zero-bw=0\) + ButtonProbe/UsbDebug read-only PON telemetry. Passed 10/10 mixed sleep-wake \(asleep\_ms=350401\) + standalone 213.7s sleep wake \(entries=20 pwr\_wakes=20 asleep\_ms=564136 spur=0 rc=0, LAST\_HANG none, crashes=0\).

### Completion criteria {#power-freq-bootargs-m6-completion}

- HOST\_C\_TESTS\_OK 53/53, Python unittest 11/11, bk check inputs --deny-history 291/0 pass, vendor\_boot 100663296B verified on slot b, 10/10 mixed + 213.7s standalone SLEEP pass, cool 4-track slow=88.

### Current limits {#power-freq-bootargs-m6-limits}

- IFPC fail=9..11 \(non-fatal 0x0b09 CP\_LPAC\_PROTECT\_CNTL in 91cafed 61-reg list\) noted for future cleanup; CpuFreqProbe reclaimMemBcmInFlight\(\) 200ms lock timeout also noted.

### Next action {#power-freq-bootargs-m6-next_action}

- Clean up non-fatal IFPC 0x0b09 reg entry \(\#62\); derive SDX70 LPM exit \(\#22\); enable opt-in camera sensor probe \(\#16\).

### Evidence {#power-freq-bootargs-m6-evidence}

- `device`: [vendor\_boot-0.bin sha256=3de7e92127477de28d51ef4bff264009ee4a3b51ca318c45213d4c2a50c8d3d2; HOME 116.68/slow=33, CC 120.88/slow=2, TODAY 109.24/slow=31, APP\_LIB 106.75/slow=39 \(total slow=105 vs 143\); ADDN fail=0, IFPC reg=61, idle latency us=12, crashes=0, LAST\_HANG none.](https://github.com/wh1stl3/UniXNU-nuwa/blob/b1387793731dcbf9e36469621404fd196003d389/docs/2026-12-31-16k-freq-policy-and-bootargs-observation.md)
  Command: <code>scripts/flash_nuwa_slotb.ps1 + scripts/nuwa_perf_4track.py (COM5)</code>. Revision: `1f9e2985208e6f6b7e065618dcdf4164643921ec`.

</div>
