# Power, thermal and sleep

Complete [platform memory, interrupts and DMA](/porting/platform) first. This page covers battery reporting, charging (including `smart_chg` bypass and PD/PPS/MiPPS), CPU/L3/GPU DVFS, thermal management and anti-LMh handling, PSCI idle and deep sleep, and standby behavior.

For ADSP audio streams, `NativeIOA2Audio`, CS35L43 amplifiers, and microphone capture, see [Audio adaptation](/porting/audio).

## 1. Identify the target interfaces

Collect these inputs from the target DTS, firmware source, and vendor driver:

| Function | Inputs | Implementation output |
| --- | --- | --- |
| DSP transport | Firmware/PAS IDs, memory reservations, mailbox interrupts, shared-memory layout, clock and power ownership | Firmware loader and GLINK message transport for battery/charging/audio |
| Battery and charging | Gauge or PMIC GLINK protocol, property IDs, units, current sign, `smart_chg` limits, PD/PPS/MiPPS authentication | Measurement decoder, charging policy, and `IOPMPowerSource` service |
| CPU / L3 / GPU DVFS | EPSS LUTs, GMU OPP tables, RPMh memory-bandwidth votes (MC0/SH0), regulators | Frequency governors and performance-domain control |
| Thermal and sleep | TSENS sensors, LMh mitigation interrupts, PSCI `CPU_OFF` / `SYSTEM_SUSPEND`, wake sources | Thermal pressure reporting, anti-LMh handling, PSCI idle/deep sleep, and standby |

Use [firmware inventory](/porting/device-repository) to record each binary's source
and version. A board with a direct I2C gauge implements that gauge's register
protocol; a board using a DSP battery manager implements its message protocol.
Choose the transport before selecting the reference code.

## 2. Implement the DSP transport {#dsp}

| Source | Implementation to inspect |
| --- | --- |
| [AdspProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/AdspProbe.cpp) | Firmware loading, SMEM, SMP2P, GLINK, mailbox, and resource setup |
| [ShengAdsp.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengAdsp.h) | `ShengAdspClient`, channel registration, and queued sends |
| [LegacyDisplayProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/LegacyDisplayProbe.cpp) | Initialization order for DSP and its consumers |

The linked files illustrate a Qualcomm GLINK integration. For that interface:

1. Adapt firmware authentication, reserved memory and power votes to the target.
   Establish the mailbox and ready/crash notification paths before opening a channel.
2. Implement the channel state and receive callbacks from `ShengAdspClient`.
   They run on the DSP thread: copy received bytes into a bounded queue and wake
   the consumer's work loop. Keep request processing and waits on the consumer.
3. Register the target channel with `sheng_adsp_channel(name, intent_size,
   intent_count, initiator, callbacks, context)`. Get the name, receive-buffer
   sizes and opening direction from the target service protocol.
4. Handle `sheng_adsp_send` results: `0` queues the message, `-1` reports a full
   queue or oversized message, and `-2` reports invalid arguments. The reference
   API accepts messages up to `SHENG_ADSP_MAX_MESSAGE` (560 bytes). A service with
   larger packets needs corresponding transport and receive-buffer support.
5. On disconnect, cancel requests and invalidate remote handles. On reconnect,
   negotiate the channel and restore subscriptions before resuming consumers.

**Result:** a channel opens, exchanges a bounded request/response, reports a
failure and reconnects. Record the channel name and response bytes with
[log capture](/porting/log-capture).

## 3. Audio streams {#audio}

Audio stream graphs (AudioReach/GPR, CS35L43 HALO DSP amplifiers, WCD938x SoundWire microphone capture, macOS HAL plug-in, and pure-kernel `NativeIOA2Audio` for iOS/iPadOS 27) are documented in [Audio adaptation](/porting/audio).

## 4. Battery and charging {#battery}

| Source | Purpose |
| --- | --- |
| [ShengBattmgr.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengBattmgr.h), [ShengBattmgr.c](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengBattmgr.c) | Request/response format, refresh state machine, `smart_chg` bypass, and unit conversion |
| [ShengBattery.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengBattery.cpp) | `IOPMPowerSource` properties, work loop, timers, and notification handling |
| [BatteryProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/BatteryProbe.cpp) | Class registration and service startup |
| [XNU IOPMPowerSource.h](https://github.com/apple-oss-distributions/xnu/blob/xnu-10063.141.1/iokit/IOKit/pwr_mgt/IOPMPowerSource.h) | Power-source setters and status publication API; match the selected XNU version |
| [Linux qcom_battmgr.c](https://github.com/torvalds/linux/blob/v6.12/drivers/power/supply/qcom_battmgr.c) | Qualcomm battery-manager protocol variants and property handling |

1. Implement the target gauge read or firmware request. For the referenced PMIC
   GLINK protocol, match owner, message type, opcode, property ID and response
   length before consuming a value. Keep one request outstanding and handle its
   timeout before advancing the refresh cycle.
2. Store valid readings separately from absent or failed values. Implement a
   snapshot with presence, external power, charge state, capacity, voltage,
   current, temperature and time remaining. Document each raw-to-OS conversion.
   The reference maps voltage/current from micro-units to milli-units, capacity
   from hundredths of a percent, and remaining time from seconds to minutes.
   Confirm the target's units and charging-current sign before using those mappings.
3. Subclass `IOPMPowerSource` using the selected XNU headers. Create a work loop,
   response queue and request/refresh timers. Feed received messages to the
   decoder; update properties from a completed snapshot.
4. Publish the initial valid properties with `registerService()`, then notify
   changes with `updateStatus()`. Set installed, external-power and charging
   state consistently with capacity and measurements. Adapt adapter details to
   the target OS property definitions.
5. Subscribe to change notifications and schedule periodic refresh. On transport
   loss, cancel pending requests and mark readings stale in the driver; apply
   the selected OS policy for unavailable data until refresh succeeds.
6. Compare raw readings and published properties against the target's gauge or
   stock-system readings. Exercise connect/disconnect, charging/discharging,
   response timeout and service restart. Check OS-visible updates separately
   from protocol responses.

**Result:** the OS receives measurements with documented units and timely updates.
If the firmware owns charging control, retain that ownership while implementing
measurement publication. A host-controlled charger needs its own controller
protocol, limits and thermal policy.

### PD, PPS, MiPPS and `smart_chg` bypass on sheng {#sheng-charging}

Sheng uses the DSP battery manager for PD/PPS contracts, charge pumps, current limits, and thermal regulation. `package/ShengChargeAuth.c` authenticates both gauges with HMAC-SHA256, then authenticates a Xiaomi adapter advertising SVID `0x2717` and a valid PDO2. The USB request changes the data role to host. Authentication runs once per attachment through the battery manager's serialized request queue. When the OS or user enables charge limiting (battery health bypass), `smart_chg` bypass instructs the PMIC/DSP to power the system directly from the adapter without overcharging the pack.

The Linux tool uses the same C state machine through the Xiaomi `qcom-battery` sysfs interface. Run from the sheng device checkout on its matching Linux kernel with Python 3, a C compiler and C headers:

```sh
python3 scripts/charge-sheng-linux.py --out charge-before.json
sudo python3 scripts/charge-sheng-linux.py --authenticate --out charge-auth.json
```

The captures include adapter identity, authentication state, PD/PPS properties, both charge pumps and battery measurements. Compare them with macOS `log-power=1` charger rows using the same charger, cable, battery level and temperature. Host protocol checks cover authentication and attachment changes; negotiated charging power requires the physical adapter measurement.

#### Checking net charge on sheng with iPadOS 27 {#sheng-ipados-charge}

A connected USB cable can power part of the system while the battery still
discharges. Check `ExternalConnected`, `IsCharging`, signed
`ShengBatteryCurrentMA` (positive into the pack) and the change in
`ShengChargeRawMAH` together. Compare samples from one attachment and one
gauge source. A weak SDP with more than 50 mA of net drain clears
`IsCharging` immediately. Three consecutive nonpositive readings while the
DSP reports charging also clear it. Missing status or current cannot assert it.

The board driver probes both cell pairs twice against the independent battery
percentage. `ShengChargeABI` shows which property layout matched. The driver does
not read the firmware version from the DSP.

| Value | Remaining/full property pairs | Keyboard cover | Board writes |
| --- | --- | --- | --- |
| 0, unknown | Incomplete, implausible or ambiguous | Deferred | Wait for a unique match |
| 1, OS1 | `86/87`, `9e/9f` | `dc` | OS1 IDs, no `smart_chg` |
| 2, 7.3.4 | `8a/8b`, `a6/a7` | `e4` | Existing IDs including `smart_chg` |

IDs are hexadecimal. Full capacity determines whether both cells report mAh
or µAh. When the pair is invalid, check the independent percentage and charge
counter. A change in `ShengGaugeValid` starts a new comparison.

- The initial UCSI reset waits for a completed battery refresh and at least
  250 ms, with a 1500 ms deadline. An explicit `ucsi-delay` in seconds overrides
  this default, including zero.
- Only consistent computer-port readings permit an input limit request.
  The reported maximum caps the request, with ceilings of 900 mA for SDP
  and 1500 mA for CDP. `usb-sdp-ma=0` leaves SDP to the firmware. PD/PPS,
  OTG and suspended inputs cannot receive this request.
- `ShengChargeGuard` values 1 and 2 hold host negotiation at 44 °C on entry
  or 45.5 °C when verified. It resumes at 41 °C or cooler with a valid
  temperature above zero. The DSP retains control of the power contract,
  pumps and thermal regulation.
- Value 3 flags no progress below 95% after 180 s of sustained low current
  or noncharging status, or 360 s overall. A gain of 15 mAh or 0.20 percentage
  points resets the window. This flag clears the charging indication without
  forcing a new power contract.

To compare a wall adapter with a computer, read `ShengChargeHistoryV1` after
reconnecting during the same boot. It retains up to 64 samples in memory.
Order the 72-byte rows by sequence, skip zero sequences and split on
attachment, port, layout or gauge changes. `ShengChargeRow` in
`package/ShengChargePolicy.h` defines the signed 32-bit fields. Missing
measurements use `INT32_MIN` and unknown online state uses −1.

`ShengPDVerified` is a firmware reading. `ShengMiPPSVerified` records a
successful host exchange and acknowledged PD mark. Neither the advertised
wattage nor a single USB current reading establishes total charging power.
Measure input power independently when qualifying fast charging.

Run the offline checks in the sheng device checkout.

```sh
python3 scripts/check-charge-policy-host.py
python3 scripts/check-battery-host.py
python3 scripts/check-charger-auth-host.py  # macOS CommonCrypto
```

### Sheng Linux charge reader

The charge reader combines Linux 7.3.4, the static `sheng-charge` executable,
ADSP firmware and the driver's module dependencies. Build it on the host:

```sh
python3 ../UniXNU-sheng/scripts/prepare-linux-charge-reader.py \
  --unixnu . --busybox /path/to/static-aarch64-busybox \
  --out /path/to/sheng-linux-charge.img
```

With the tablet in fastboot, start the charger test from the host:

```sh
python3 ../UniXNU-sheng/scripts/run-sheng-charge-test.py \
  --serial SERIAL --reader /path/to/sheng-linux-charge.img \
  --out /path/to/charge-capture
```

Add `--snapshot` to collect the currently connected source and battery readings while keeping the PC connected.

The host boots the reader and explicitly runs `/bin/sheng-charge-setup` to
load the charging modules. The tool waits up to 30 seconds for a successful
battery-manager property read. Authentication uses the same `ShengChargeAuth.c`
state machine as macOS in an independent session with SIGHUP ignored, standard
input from `/dev/null` and output written to RAM files. Follow the host prompt:
connect the PD charger for 140 seconds, then reconnect the PC within the printed time.

The host retrieves `charge.log`, `charge-console.log`, kernel logs and the
program's exit status, runs `rebootbl`, and verifies fastboot. `result.json`
records authentication and device-return results. The host time limit is
270 seconds; the reader starts its own 300-second return timer before loading
charging modules.

Before loading ADSP modules, `/bin/sheng-charge --arm-fastboot` resolves the
active device tree's SDAM reboot-reason cell, writes bootloader value 2 to bits
7:1 at offset `0x48`, preserves bit 0 and verifies readback. A failed check runs
`rebootbl`. The kernel uses `panic=5` and `qcom_scm.download_mode=off`; its panic
restart preserves the prepared bootloader reason.

The captures include fuel-gauge, adapter and charge-pump readings. The Xiaomi
attributes are under the `pmic_glink.power-supply` auxiliary device's `xiaomi`
directory; the tools discover that path automatically.

## 5. CPU, L3 and GPU DVFS {#power}

Read [CpuFreqProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/CpuFreqProbe.cpp) for EPSS LUT and CPU/L3 operating-point access, [QcomRpmh.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/QcomRpmh.h) for resource
votes, and [ShengPlatformPower.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ShengPlatformPower.cpp) for the OS-facing platform-power integration.
These are references for the corresponding Qualcomm hardware interfaces.
[GpuPowerProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/GpuPowerProbe.cpp) holds the GPU clock governor.

1. Match CPU affinities to performance domains. Read the target's LUT entries,
   reference clocks and enabled state; convert entries into rates using that
   controller's encoding.
2. Implement an operating-point request and status readback. Apply the target's
   regulator, interconnect and thermal requirements in the documented order.
3. Define ownership and reference counting for peripheral power votes. Release
   resources after dependent DMA and interrupts are stopped.
4. Connect the selected OS power callbacks. For suspend/resume, save the required
   state, restore clocks and mappings, rearm interrupts and resume consumers.
5. Measure frequency under load, then verify each peripheral transition and
   resume path with its dependent drivers active.

On SM8550 the governors use these inputs:

- CPU: each CPU's idle time from the scheduler, read every 16 ms. A domain follows its busiest CPU with a 1.25 margin and steps down after four quieter windows.
- GPU: the GMU XO busy counter. The level that keeps the GPU about half busy is voted over HFI together with that level's bandwidth.
- Touch: a touch report holds the P CPU domains and the GPU at their top level until 1 s after the last report (`cpufreq-boost-ms`, `gpu-dcvs-boost-ms`).
- Frames: GPU submissions in 2 of the last 4 windows keep every CPU domain at 60 percent of its top level or more for 300 ms. GPU work after an idle drop starts at twice the current clock, at least 578 MHz, for 50 ms.
- Fence waits: a waiter sleeps until the fence interrupt, at most 1 ms (`gpu-pause-us`), instead of polling.

**Result:** frequency requests and power transitions have observed effects and
preserve the dependent devices' operation.

### Sheng CPU frequency snapshot {#sheng-cpufreq}

A kernel containing the board's `CpuFreqSnapshot.h` interface exposes a read-only,
locally readable snapshot:

```sh
sysctl -n kern.unixnu_cpufreq
# Observe changes at four reads per second; stop with Ctrl-C.
while :; do sysctl -n kern.unixnu_cpufreq; sleep 0.25; done
```

`cpufreq=4` updates the cached snapshot with each governor window, nominally
16 ms. Modes 1-3 update it with the board log poll and have `busy_valid=0`.
The read handler copies the cache under the governor lock and formats it after
unlocking. It performs no MMIO, frequency votes, diagnostic export or storage
I/O. It works independently of `diag`, `gpu-trace` and `diag-export`.

| Row or field | Meaning |
| --- | --- |
| `version=1`, `available`, `sequence` | Text format version, whether a sample exists, and sample counter. Before probe initialization, `available=0`; frequency and load fields are unavailable. |
| `sample_ns`, `age_ns`, `interval_ns` | Sample time in converted Mach absolute nanoseconds, age at read, and governor load window length. A growing age with a fixed sequence indicates sampling has stopped. Check age even when `available=1`. |
| `mode`, `busy_valid`, `touch_boost`, `frame_floor` | Configured mode, whether load was sampled, and active governor boost/floor flags. |
| `d0`, `d1`, `d2` | EPSS domains: CPU0-2 A510/E; CPU3-6 A715/A710/P; CPU7 X3/P. These are three frequency domains; XNU groups these CPUs into two E/P scheduling classes. |
| `mapped`, `enabled`, `ready` | MMIO mapping, sampled hardware enable state, and governor level-table readiness. Disabled or unmapped domains have no valid current state/vote. `ready=0` also applies to modes 1-3. |
| `state_khz` | EPSS domain-state register converted to kHz. This hardware observation can fall during idle and is not a cycle-counter measurement or benchmark score. |
| `vote_khz`, `vote_valid` | Last software frequency request, valid only when `vote_valid=1`. It is distinct from `state_khz`. |
| `busy_pm`, `cpu_busy_pm` | Domain's busiest CPU and CPU0-7 utilization over the load window, in per mille: 1000 means 100%. Only valid with `busy_valid=1`. |
| `lut_min_khz`, `lut_max_khz` | Raw non-turbo LUT bounds, before the configured floor/cap, cached when the domain is first enabled. |
| `min_khz`, `max_khz` | Effective governor table bounds after floor/cap filtering; zero until that table is built. These do not guarantee the hardware can sustain its maximum. |

This interface requires a kernel built with the board change and a boot of that
kernel. Host checks (`scripts/check-cpufreq-snapshot-host.py` in the device
checkout) exercise sampling and bounded output with simulated registers; actual
EPSS readings, overhead and sustained frequencies require device verification.
Record the boot identifier, workload, sequence/age and frequency/load samples
together before changing scheduler policy.

### Cached raw LUT and gated turbo {#sheng-cpufreq-boost}

From a running kernel with the companion board change, save the opaque LUT
without text conversion, then decode it from the device source checkout:

```sh
sysctl -b kern.unixnu_cpufreq_lut > sheng-cpufreq-lut.bin
python3 scripts/decode-cpufreq-lut.py sheng-cpufreq-lut.bin
```

ABI version 2 carries three domains and all 40 raw rows per captured domain,
with capture/enabled flags and the first adjacent equal-frequency row index.
The duplicate index is an analysis candidate; the decoder does not discard
later rows or claim the index proves the hardware table terminator. Reads
copy the lock-protected cache and perform no live MMIO or frequency writes.
The source-storage builder hashes `CpuFreqSnapshot.h` with its other inputs
so an ABI header change invalidates the affected incremental output.

The governor keeps the final single-core turbo row separate from normal
levels. On the qualified sheng LUT, domain 2 offers 3187200 kHz while its
normal maximum is 2956800 kHz. The configured `cpufreq-cap` also bounds turbo.
Touch boost and frame floors use normal levels. Turbo admission requires
`cpufreq-boost=1`, at least 900 per-mille busy load, a ready ThermalProbe,
valid temperature and no thermal-over or LMh rejection. A hardware state
below 80 percent of the previous vote also rejects turbo. A rejection while
boosting falls back immediately to a normal level.

The generic implementation starts disabled; the companion sheng macOS
`BootWatchdogPolicy.c` enables it through built-in `cpufreq-boost=1`.
An explicit `cpufreq-boost=0` disables it. `cpufreq-boost-max-c` defaults to
85 degrees C and is clamped to 50..105; `cpufreq-boost-resume-c` defaults to
seven degrees below that limit and must remain lower. The thermal latch
reopens at or below the resume value. Without an explicit thermal setting,
enabling turbo starts read-only temperature sampling; `thermal=0` prevents
thermal readiness and therefore rejects turbo.

Text snapshots add `boost_enabled`, `boost_khz` and `boost_active`.
`boost_active` describes the software vote, not a measured sustained clock.
The saved cf2 macOS 27.3 capture showed a 3187200 kHz vote and protection
fallback while the corresponding busy hardware samples remained 2956800 kHz.
The sc2 capture retained the enabled policy and detected turbo level. These
observations qualify the request and protection path; they do not establish
sustained 3.1872 GHz operation or a performance gain.

Run the device `scripts/check-cpufreq-snapshot-host.py` for the ten production
snapshot/governor scenarios and ABI v2 decoder cases. Keep device boot ID,
workload, software vote and hardware state together when qualifying turbo.

### PSCI idle, deep sleep and standby {#platform-sleep}

`platform-sleep=1` selects the board's XNU sleep hook and `ArmCpu` PSCI idle/suspend path.
Idle CPUs enter low-power PSCI idle states while awake; during deep sleep and standby, secondary CPUs power down via PSCI `CPU_OFF` and peripherals (Wi-Fi MHI M3, USB PHYs, display/backlight, and touch) enter low-power states. The boot CPU waits for the lid, power key, or
`platform-sleep-wake-after=<seconds>` deadline, acknowledges rejected interrupts,
and restores the saved interrupt enables on wake. Board ticks feed the inherited
firmware watchdog every 10 seconds while asleep.

Opening the lid or pressing the power key requests a full wake. The backlight
returns after two presented frames, with a 1500 ms timeout; a display without
frame counters uses a 600 ms delay. A touchpad report gap above 60 ms starts a
new contact position. A closed cover releases touchscreen contacts and gates
later reports until it opens.

The [device record](https://github.com/UniXNU/UniXNU-sheng/blob/main/porting.toml)
identifies the build checks and device evidence for these paths.

## 6. Build and verify the interfaces

Follow [driver build integration](/porting/drivers#build-integration) to add the
sources, ABI bindings, initialization caller, and archive inputs. The reference
[build-gop-legacy-display.py](https://github.com/UniXNU/UniXNU-sheng/blob/main/scripts/build-gop-legacy-display.py) shows how the DSP, battery service, and power probes are compiled; [LegacyDisplayProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/LegacyDisplayProbe.cpp)
shows their call order. Choose initialization points that satisfy the target's
platform, transport, and OS dependencies.

From the main checkout with the target selected:

```sh
./unixnu status --json
./unixnu kernel
./unixnu payload
./unixnu bootimg
```

Before building, prepare the selected OS and [local inputs](/reference/configuration#local-build-inputs).
Use the target's documented enable arguments. Record protocol replies, graph or
service publication, data flow and restart behavior in its [porting record](/porting/records).
Continue with [bring-up](/porting/bring-up).

### Thermal snapshots and memory-bandwidth votes

The board publishes completed thermal snapshots under an IOLock and rejects
unknown LMh state or samples older than max(1 second, three sample periods).
Pending LMh is acknowledged using EPSS GT_IRQ_STATUS bit 2.

In governor mode, `cpufreq-mem-bcm=0` disables memory voting; the board defaults
to enabled. Load selects MC0/SH0 tiers, with immediate increases and delayed
decreases. `cpufreq-e-min` sets the E-domain minimum (default 768 MHz).
Text snapshots include cached L3 and mem_bcm vote state, not measured bandwidth.

BCM completion uses RSC IRQ status or controller idle plus completed-command
status. The governor retains the shared apps-SMMU lock after its bounded wait
expires, polls on later windows and publishes the saved target only after
completion. It then reconciles the current load with that confirmed tier.
Missing ownership hooks reject voting. A request which never completes retains
the lock and blocks other shared clients; recovery requires separate hardware
qualification. Do not infer successful completion from elapsed time or a boot.

Run `python3 scripts/check-cpufreq-snapshot-host.py` in the device checkout.
The suite includes shared ownership, incomplete/late completion and zero-tier
regressions; these host cases do not replace device stress and sleep/wake tests.
