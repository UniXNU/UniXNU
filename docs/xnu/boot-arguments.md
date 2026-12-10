# Boot arguments

## Apply boot arguments {#apply-arguments}

The effective command line combines `[payload] kernel_args` in the board profile, `[build] kernel_args` in `unixnu.local.toml`, and `--kernel-arg` overrides. Later sources replace arguments with the same name. The payload builder writes it to `EFI/UniXNU/unixnu.toml` as the XNU entry's `args`. UniXNU passes the selected entry to DarwinBoot, which copies the line into XNU's `boot_args.CommandLine` at boot. Kernel configuration switches are compiled by `./unixnu kernel`.

With [local build inputs](/reference/configuration#local-build-inputs) saved:

```sh
./unixnu payload --kernel-arg serial=3 --kernel-arg debug=0x14e
./unixnu bootimg
jq -r .kernel_args out/<device>/<os_profile>/<config>/payload/payload.json
mtype -i out/<device>/<os_profile>/<config>/payload/payload.img ::/EFI/UniXNU/unixnu.toml
```

Boot the newly generated `boot/boot.img`. `bootimg` copies the current payload into that file. Editing a payload after packaging requires running `bootimg` again. A custom `--ramdisk FILE` selects that file's configuration. Check the XNU entry you select and any appended `confirm_args`. When several volumes contain `unixnu.toml`, check the configuration on the boot manager's own volume first.

The payload command prints `kernel args:` and DarwinBoot prints `DARWINBOOT: command line:` before handoff. If they differ, inspect the selected volume and entry. If they match and behavior is unchanged, check that the kernel or selected driver implements the argument. A green handoff bar is covered in [early boot diagnosis](/guide/debugging#green-bar).

## Format

An argument matches:

```
[A-Za-z0-9_.-]+(=[A-Za-z0-9_.,-]+)?
```

The joined line is at most 1000 bytes. DarwinBoot copies it into a 1024-byte buffer.

```sh
./unixnu build payload --kernel-arg serial=3 --kernel-arg debug=0x14e
```

## Common arguments

| Argument | Purpose |
| --- | --- |
| `-v` | Verbose kernel output |
| `serial=3` | Selects the serial console |
| `debug=0x14e` | Enables the debug output mask |
| `kextlog=0xfff` | Verbose kext logging |
| `-apfs_shared_datavolume` | Uses the shared APFS data volume |
| `-no_slto_panic` | Suppresses the SLTO panic |
| `kt_fixed_zones=<n>` | Fixes the kernel trace zone count |
| `boot-progress=<n>` | Selects the boot progress display level |
| `cs_debug=<mask>` | Code signing debug output |
| `amfi_get_out_of_my_way=1` | Runs without AMFI enforcement |
| `pmap_debug=<mask>` | Pmap debug output |
| `zlog=<name>` | Selects the zone log |

Use `amfi_get_out_of_my_way=1` only in a diagnostic boot. It changes the security policy.

## Platform arguments

| Argument | Purpose |
| --- | --- |
| `platform-stage=<n>` | Stops the platform expert at a fixed stage |
| `pmgr=<n>` | Selects the board PMGR integration |
| `native-ufs-root=1` | Uses the native UFS root path |
| `native-ufs-stats-delay=<n>` | Delays the UFS statistics read |
| `armcpu-diagnostics=1` | Prints the CPU and interrupt state |
| `armcpu-spi-ipi=1` | Uses the SPI path for inter-processor interrupts |
| `smp=1` | Starts the secondary CPUs |
| `cpufreq=<n>` | Selects the CPU frequency path |
| `touch=<n>` | Runs the touch probe stage |
| `touch-hz=<n>` | Selects the touch SPI clock |
| `touch-mode=<n>` | Forces the touch SPI mode |
| `touch-hid=1` | Publishes touch contacts to HID |
| `aks=1` | Enables the AKS path |
| `aks-sls=<n>` | Selects the reported lock state; 3 means no passcode |
| `usb=<n>` | Runs QcomDwc3; 2 adds register sampling, 3 also cycles the bus once |
| `usb-host=<s>` | Forces USB host mode after a delay |
| `usb-back=<s>` | Returns to the cable's role after this time in forced host mode |
| `gpu-power=<n>` | Selects the GPU power sequence |
| `gpu-metal=1` | Enables the Metal path |
| `gpu-addon=1` | Mounts the GPU addon content |
| `data-persist=<n>` | 1 proves the Data store window read-only, 2 opens it for writes |
| `data-reset=<n>` | 1 discards the Data overlay, 2 also asks for Setup |
| `log-reserve=<mib>` | End-of-userdata reserve for the diagnostic log and export region, default 1024 |
| `data-fua=1` | Runs the Data store write through (every write with FUA) instead of write back |
| `ufs-bench=1` | Runs the UFS read benchmark before the boot goes on, logs it and restarts into fastboot |
| `disable-watchdogd=1` | Stops the watchdog daemon |
| `disable-jobs=<list>` | Skips the named launch jobs |
| `offline-legacy-*=1` | Enables the legacy display and input probes |
| `offline-owner-root-check=1` | Starts the verified root check |
| `offline-owner-root-audit=1` | Enables the root binding audit |
| `offline-apfs-load=1` | Loads APFS at the offline checkpoint |
| `offline-mobile-graphics-*=1` | Enables the mobile graphics probes |
| `boot-ui-focus=<name>` | Selects the process for the boot UI trace |

The list above includes board specific arguments. Check the device page and the board file for the set a device uses.

## GPU driver arguments (Adreno740) {#gpu-driver-arguments}

These kernel arguments are parsed by `Adreno740` and take effect on the next boot. See [Adreno740](/drivers/adreno740) for cache maintenance and ring scheduling behavior.

| Argument | Default | Rollback / Disable | Parse site | Purpose |
| --- | --- | --- | --- | --- |
| `gpu-preempt=0..2` | `0` (board may pass `2`) | `0` | `NativeAdrenoSubmit.cpp` | Selects ring preemption mode: `0` uses one ring, `1` routes low/background to ring 1, `2` routes normal and lower priorities to ring 1 |
| `gpu-preempt-min-slice-us=<n>` | `1200` (range `0..4000`) | `0` | `NativeAdrenoSubmit.cpp` | Sets the minimum ring 1 execution slice in microseconds when ring 0 has no queued work; `0` restores immediate ring 0 preemption |
| `gpu-impw-seed-skip=0..2` | `2` (invalid values fall back to `2`) | `1` or `0` | `NativeAdrenoVm.cpp` | Controls submit-time CPU cache clean skipping for imported surfaces with matching `cpu_tag` and page coverage (`WorkComplete` `dc civac` is always kept): `0` disables, `1` skips eligible read-only imports, `2` extends skipping to eligible write imports |
| `gpu-import-rw-coherent=0\|1` | `1` (enabled) | `0` | `NativeAdrenoUserClient.cpp` | Allows non-compositor clients to opt into WB-IS coherent RW imports when individual surfaces pass eligibility checks (compositor scanout and `ownerUncached` surfaces are excluded) |
| `gpu-maint-scoped=0\|1` | `1` (enabled) | `0` | `NativeAdrenoVm.cpp` | Scopes imported-surface cache maintenance to the submitted manifest; `0` falls back to full-table maintenance |
| `gpu-maint-all=0\|1` | `0` (disabled) | `0` | `NativeAdrenoVm.cpp` | Forces full-table cache maintenance and disables both `gpu-maint-scoped` and `gpu-impw-seed-skip` |
| `gpu-status-page=0\|1` | `1` (enabled) | `0` | `NativeAdrenoUserClient.cpp` | Exposes the read-only shared fence status page; `0` falls back to `GetStatus` traps |
| `gpu-fence-wake=0\|1` | `1` (enabled) | `0` | `NativeAdrenoSubmit.cpp` | Wakes fence waiters from the GPU completion interrupt; `0` uses timed polling |
| `gpu-pool=0\|1` | `1` (enabled) | `0` | `NativeAdrenoMemory.cpp` | Enables kernel GPU memory pool reuse; `0` disables pool reuse |

## Heterogeneous CPU scheduling arguments (SM8550) {#cpu-scheduling-arguments}

These arguments are parsed by the SM8550 board scheduler patch (`patches/xnu-12377/sheng-edge-prime-cpu.patch`) and `CpuFreqProbe.cpp`. All rules yield to real-time threads (`sched_pri >= BASEPRI_RTQUEUES`) and only apply active-render isolation while a GPU render lease (250 ms) is active.

| Argument | Default | Rollback / Disable | Parse site | Purpose |
| --- | --- | --- | --- | --- |
| `edge-prime-cpu=<cpu>` | `7` | `-1` | `sheng-edge-prime-cpu.patch` | Reserves the prime CPU (CPU 7, Cortex-X3) for active GPU render threads via its private `bound_runq` and steers `WindowServer` onto A715 cores (CPU 3, 4) during active rendering |
| `edge-gpu-render-boost=0\|1` | `1` (enabled) | `0` | `sheng-edge-prime-cpu.patch` | Enables the 250 ms GPU render lease, prime CPU reservation, and `DF`/`FG` interactivity floor for active GPU render threads |
| `edge-ep-bg-keep=0\|1` | `1` (enabled) | `0` | `sheng-edge-prime-cpu.patch` | Keeps E-preferred `UT` and `BG` threads on A510 cores instead of migrating onto Gold cores while a GPU render lease is active |
| `edge-gold-spill-e=0\|1` | `1` (enabled) | `0` | `sheng-edge-prime-cpu.patch` | Allows ordinary (`role == 0`) threads to overflow from saturated Gold cores onto idle A510 cores when Gold core derecommendation is active |
| `edge-gold-lmh-shed=0..3` | `1` (values above `3` clamp to `3`) | `0` | `CpuFreqProbe.cpp`, `ThermalPolicy.h` | Derecommends A710 Gold cores under active GPU framing when prime CPU busy ratio is at least 50% and either prime LMh clipping or at least 3 hot Gold cores occur: `0` disables (`0xFF`), `1` parks CPU 6 (`0xBF`), `2` parks CPU 5 and 6 (`0x9F`), `3` adapts between `0xBF` and `0x9F`; restores `0xFF` immediately at thermal pressure level 3 or above |
| `edge-pe-spill=0\|1` | `0` (disabled) | `0` | `zzzzzzzzzzz-sheng-edge-matrix.patch` | Enables Edge P/E cluster spill scheduling in the two-cluster scheduler matrix |

## CPU and GPU DVFS and thermal arguments (SM8550) {#dvfs-thermal-arguments}

On SM8550-AB, `GpuPowerProbe.cpp` maps valid GPU OPP levels `1..8` to `220, 295, 348, 401, 475, 550, 615, 680 MHz`.

| Argument | Default | Rollback / Disable | Parse site | Purpose |
| --- | --- | --- | --- | --- |
| `cpufreq-thermal-legacy=0\|1` | `0` (disabled) | `1` | `CpuFreqProbe.cpp` | Switches from per-domain thermal curves back to the legacy `over_any` 75% / 50% cap path and disables the new domain shedding and Gold core parking logic |
| `cpufreq-e-shed=0\|1` | `1` (enabled) | `0` | `CpuFreqProbe.cpp` | Enables E-first thermal shedding (never below `768 MHz`) and `d0` efficiency-knee framing caps (`1344`, `1017.6`, `902.4 MHz`) when prime CPU busy ratio is at least 50% during framing or Gold shedding |
| `cpufreq-prime-frame-pct=<0..100>` | `100` | `60` | `CpuFreqProbe.cpp` | Sets the non-turbo floor percentage for the prime domain (`d2`) during active GPU framing |
| `cpufreq-d1-lmh-cap=<mhz>` | Omitted (`2323200 kHz`) | `0` | `CpuFreqProbe.cpp` | Sets the cooperative `d1` anti-overvoltage cap (`2323.2`, `2188.8`, `2054.4 MHz`) protecting prime `d2` on shared `VDD_APC1` when `d2` busy ratio is at least 50% (explicit non-zero values clamp to `2188..2803` MHz; `0` disables) |
| `cpufreq-d2-shed-turbo=0\|1` | `0` (disabled) | `0` | `CpuFreqProbe.cpp` | Opt-in toggle allowing `d2` `3187.2 MHz` turbo votes when Gold core parking is active and `d2` is unclipped |
| `gpu-dcvs-min=<1..8>` | `3` (`348 MHz`) | Explicit level (for example `8` for `680 MHz`) | `GpuPowerProbe.cpp` | Sets the minimum GPU OPP level, bounded by active thermal ceilings |
| `gpu-dcvs-active-min=<1..8>` | `3` (`348 MHz`) | `6` (`550 MHz`) | `GpuPowerProbe.cpp` | Sets the minimum GPU OPP level during active workloads (effective floor is `max(floor, activeMin)`) |
| `gpu-dcvs-display-top=0\|1` | `0` (disabled) | `1` | `GpuPowerProbe.cpp` | When `1`, votes top clock (`680 MHz`) whenever recent GPU busy ratio is at least 3% and display activity age is within 250 ms |
| `gpu-dcvs-thermal=0\|1` | `1` (enabled) | `0` | `GpuPowerProbe.cpp` | Enables progressive GPU thermal ceilings (`88`, `92`, `96 C` with `2 C` hysteresis mapping to levels 7, 6, 4 plus `TRAPPING` level 4), enforced after floor, touch, and wake votes (`SLEEPING` level 1 remains enforced even when `0`) |
| `gpu-dcvs-span=<1..8>` | `3` (nominal 16 ms per window) | `1` | `GpuPowerProbe.cpp` | Sets the number of sampling windows summed for GPU busy estimation and frequency stepping |

## NativeMetal process environment variables {#nativemetal-env-vars}

These environment variables are read per process by `UniXNU/NativeMetal` and cached on first initialization.

| Environment variable | Default | Override / Rollback | Parse site | Purpose |
| --- | --- | --- | --- | --- |
| `NM_V2_COHERENT_CLIENT_IOSURFACE` | Enabled (non-compositor) | Set to `0`, `false`, `FALSE`, `off`, or `OFF` to disable | `rust/backend-xnu-adreno/src/lib.rs` | Requests WB-IS coherent RW imports for external client IOSurfaces when the kernel reports `IMPORT_RW_COHERENT` (always disabled for `WindowServer` and `backboardd`) |
| `NM_V2_SKIP_WC_IMPORT_MAINT` | Enabled | Set to `0`, `false`, `FALSE`, `off`, or `OFF` to disable | `rust/backend-xnu-adreno/src/lib.rs` | Probes kernel-verified `NativeAdrenoMapFlagRequireUncached` WC/NC imports to skip redundant submit-time userspace `dc cvac` |
| `NM_V2_GL_ASYNC_COMMIT` | Disabled (inline eligible GL CBs) | First character `'1'` restores async offload | `objc/NativeAdrenoMetalV2/NativeAdrenoMetalV2.mm` | Controls inline submission for eligible OpenGL command buffers (buffers with waits, split segments, or shadow work always fall back to `_submitQueue`) |
| `NM_V2_GCD_COMPLETION` | Disabled (dedicated non-RT executor) | First character `'1'` falls back to GCD `_completionQueue` | `objc/NativeAdrenoMetalV2/NativeAdrenoMetalV2.mm` | Controls completion callback dispatch on non-real-time command queues |
| `NM_V2_ZERO_FULL_DESC_SLICE` | Disabled (selective zeroing) | Non-empty value whose first character is not `'0'` (for example `'1'`) enables full zeroing | `objc/NativeAdrenoMetalV2/NativeAdrenoMetalV2.mm` | Restores zeroing the entire descriptor slice on every render pass instead of selective slot zeroing |

## macOS AirDrop and AirPlay arguments {#macos-airdrop-airplay-arguments}

These arguments and runtime switches control macOS 27 AirDrop (`awdl0` / `rapportd`) and AirPlay mirroring compatibility on boards without Apple SEP / AVE hardware.

| Argument | Default | Rollback / Disable | Parse site | Purpose |
| --- | --- | --- | --- | --- |
| `awdl=0\|1` | `0` (disabled) | `0` | `macos-droidvm-k27-parity.patch` | Exempts `/usr/libexec/wifip2pd` from the default `deny-exec` list when `deny-exec` is not explicitly overridden, allowing board AWDL drivers to pair with `wifip2pd` |
| `airdrop-compat=0\|1` | `1` (enabled on macOS) | `0` (or `defaults write com.apple.rapport UnixnuAirdropCompatDisabled -bool true`) | `macos-airdrop-compat-inject.patch` | Injects `/usr/lib/libunixnu_airdrop_compat.dylib` into `/usr/libexec/rapportd` (`com.apple.rapportd`) so same-Apple-ID AirDrop pairing falls back cleanly when nearby IDS is unregistered |

For AirPlay mirroring, `scripts/build-boot-runtime.py` stages `/Library/Preferences/com.apple.airplay.plist` and `com.apple.coremedia.plist` by default on macOS (disable per build with `airplay_sw_encoder=false`) to select classic TCP 4:2:0 software H.264 sending and 4:2:0 receiving instead of Apple AVE hardware encoding or 4:4:4 HEVC.

## Adding an argument

1. Add the default to `[payload] kernel_args`.
2. Add a one-off value with `--kernel-arg`.
3. Read the value in the kernel with `PE_parse_boot_argn`:

```c
unsigned stage = 0;
if (PE_parse_boot_argn("my-driver-stage", &stage, sizeof(stage))) {
  ...
}
```

4. Document the argument in the device page.

## Debugging

| Need | Arguments |
| --- | --- |
| Early kernel output | `-v serial=3 debug=0x14e` |
| Kext load detail | `kextlog=0xfff` |
| Boot progress | `boot-progress=2` |
| Platform stop | `platform-stage=<n>` |
| Storage detail | `native-ufs-root=1 native-ufs-stats-delay=30` |
| Display detail | `offline-legacy-gop=1 offline-legacy-phase=<n>` |
| Code signing detail | `cs_debug=<mask>` |

A panic log records the last kernel output. The embedded panic region is read from the device tree when `XNU_DT_PANIC_REGION` is set.

## Next steps

- [Troubleshooting](/reference/troubleshooting)
- [Boot the image](/guide/boot)
- [Devices](/devices/)
