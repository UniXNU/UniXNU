# Redmi K70 Ultra / Dimensity 9300+ \| iPhone iOS 27.2.1 candidate \(ikun514\)

[ikun514/K70U-UniXNU-Port](https://github.com/ikun514/K70U-UniXNU-Port)

<div v-pre>

Redmi K70 Ultra 24B156. F44i reached PID 1 call 2856 after 22 successful spawns under the 384 MiB request. SIGABRT followed \_\_pthread\_kill. Graphics unconfirmed.

Source record: [porting.toml](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/porting.toml), `d9adcf1d082d28ca8cdacc2fe5ebd13b91543630`.

This page is generated from the device record.

| Area | Status |
| --- | --- |
| [Configuration](#configuration) | `host-verified` |
| [Firmware and boot](#firmware) | `device-verified` |
| [CPU and interrupts](#cpu) | `host-verified` |
| [Memory and DMA](#memory) | `implemented` |
| [Storage and root](#storage) | `device-verified` |
| [Display](#display) | `planned` |
| [Input](#input) | `planned` |
| [GPU](#gpu) | `planned` |
| [Network](#network) | `planned` |
| [cellular](#cellular) | `planned` |
| [Audio](#audio) | `planned` |
| [Power](#power) | `planned` |
| [Image assembly](#packaging) | `host-verified` |
| [Diagnostics](#diagnostics) | `device-verified` |

## Configuration {#configuration}

`host-verified`

Components: `ArmDTPlatform`, `ArmCpu`, `XnuPrelink`.

### Hardware and dependencies {#configuration-inputs}

- 24B156 iPhone18,2 profile and MT6989 SoC pin

### Configuration {#configuration-configuration}

- board.toml selects the external ios-27.2.1-24B156 profile for rothko.

### Procedure {#configuration-procedure}

- Compare IPSW identity, phone ADT and source revision using scripts/verify-rothko.py --profile.

### Development findings {#configuration-findings}

- Catalog matching also checks the launchd and MSUEarlyBootTask inputs from the verified 24B156 OS profile.
- F44i is opt-in via --f44 --ram-var LAYOUT --window-mib 384. The default ADT stays at the F44h configuration.
- The 114-patch profile samples existing ArmCpu counters without enabling secondary CPUs.
- F44g adds spawn and event hooks to the existing 114-patch 4 KiB profile.
- F44f sampled 43/38/0 both before volume creation and at cache access. The IPC panic and libobjc fault did not recur.
- F44f sets the final user geometry at bootstrap identity-map retirement and checks it at user table installation. TTBR1, IPC and pointer authentication are unchanged.
- F44e sampled live TCR fields at VMSTART. TTBR0 covers 43 bits, TTBR1 covers 38 and TG0 is 0.
- F44e resolves 114 patches for the 4 KiB arm64e profile and adds an early TCR sample.
- F44d generated 43-bit user and 38-bit kernel geometry. No live VMABI was captured before the kernel panic.
- The 24B156 trust build uses a 43-bit TTBR0 with a 16-entry L0 root, 4 KiB pages, and the original TTBR1 and bootstrap identity tables.
- F44c adds an opt-in --ram-var mode restricted to source crypto and the existing owner-trust build.
- The Linux builder and clean resolver share one ordered device patch check.
- F44b adds a bounded cache progress watchdog test only on the DEVELOPMENT trust path.
- The Linux build selects F35 through F42 and F44 from one media profile. Only --trust-media enables the existing F43 owner trust flags.
- The pinned iPhone profile resolves to arm64e, 4096-byte pages and 114 ordered patches including the optional volatile Data path and shared-region trace.
- The F43b boot path uses --trust-media PUBLIC\_ANCHOR --audit-crypto source. The default configuration does not enable owner trust.

### Completion criteria {#configuration-completion}

- Resolve a complete arm64e source tree with no legacy device patches.

### Current limits {#configuration-limits}

- The selected 24B156 fileset has a strict prelink. Other OS builds and full service compatibility are untested.

### Next action {#configuration-next_action}

- Keep the iPhone profile, dynamic media binding and normal matching order when tracing PID 1.

### Evidence {#configuration-evidence}

- `host`: [F44h metadata replay matched 23 distinct candidate paths.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg SEED --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches replayed on 24B156 arm64e. Boot timing still needs a device measurement.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `host`: [Host resolver replayed 112 patches for arm64e 24B156 including the last two cache trace patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `host`: [Resolved iPhone18,2 24B156 arm64e with 4096-byte pages and applied 110 patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9b009c81644b5ebf4503e2c49729b5a8e42ee5ab`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `host`: [31 executable kexts and 7 KPIs, zero missing and zero stubs.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Run strict_fileset.py for F01 with the 24B156 manifest and matched reference</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `host`: [UniXNU selected the arm64e phone profile and applied 103 patches to ac9718fb. The resulting tree matched fe0381d9. No compilation or hardware run.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/iphone-check.md)
  Command: <code>python scripts/resolve-iphone.py ../deps</code>. Revision: `8eacda86ebe26dd71f618b04f737f75842777617`.
- `host`: [Clean native-only arm64e link passed with 103 patches. SHA-256 104791f0e8298391a9d78870b59aa843572167153f606b190a8c35f3a1993347.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Firmware and boot {#firmware}

`device-verified`

Components: `DarwinBoot`.

### Hardware and dependencies {#firmware-inputs}

- Silicium-Rothko, DarwinBoot and MT6989 memory map

### Configuration {#firmware-configuration}

- board.toml retains the external Silicium-Rothko platform reference.

### Procedure {#firmware-procedure}

- Establish a recoverable non-LK boot path and reconcile the firmware reservations.

### Development findings {#firmware-findings}

- F44i used the original 966c370 firmware and reached PID 1 call 2856. Android A returned in 612 seconds.
- Startup program correlation runs after Android fallback with the saved pmsg and local 24B156 inputs. It does not modify the firmware.
- The 16116-byte F44i ADT differs from F44h only by the chosen darwinboot-memory-size value of 402653184.
- F44h returned to Android A in 657 seconds. Two bounded reloads were observed after reading the last numbered cache header.
- Positive event counts and successful PID 1 spawns share the same bounded three reloads within 45 seconds of the final cache header.
- F44g returned to Android A in 581 seconds. No additional event-driven watchdog reload was requested.
- The existing watchdog mode, timeout and automatic B retry policy are retained. Event progress reloads have a separate 10-second minimum spacing.
- B returned to Android A after 578 seconds. F44f passed the previous IPC exception and entered launchd event processing.
- F44f uses the same invalid TTBR0 handoff on the boot CPU and CPU resume paths before ordinary task activation.
- F44e handed off the 31-directory layout and booted Android A again in 253 seconds after the B test.
- F44e retains the local 31-directory handoff and requests a separate volatile IOKit volume after the read-only union check.
- F44d booted B and fell back to Android A after a panic following the PID 1 switch. Full boot\_b readback matched.
- F44d switches the user geometry on each CPU at first user table installation. The boot-time identity map is unchanged.
- F44c handed off a 16072-byte ADT and reached RAMVAR stage 4. Android A boot completed after 578 seconds.
- Local packaging extends only /chosen with 31 startup directory records. The 16072-byte ADT fits the 16 KiB limit.
- F44b recorded WDT mode 125 length 51200 and 81 bounded reloads. Android A returned after 565 seconds, boot complete after 580 seconds.
- The lab DT describes watchdog@1c00b000. The diagnostic only reloads an enabled timer on forward progress without programming its length or mode.
- F44 reached the f44 pmsg tag. ADB returned on Android A after 237 seconds. Boot reason values reboot and bootloader do not identify the reset source.
- The offline Data inspection reads the pinned 24B156 image and tar index without accessing handset storage.
- F44 packaging checks the 966c370 label and requires SYS08K, SYS32K and terminal diagnostics in the fileset.
- F44 preserves firmware 966c370 and adds a distinct UFS trace tag.
- The staged UFS logger preserves the historical per-image marker and counter tags for firmware 966c370.
- F43b uses SILICIUM\_UEFI-966c370-release.fd and the sparse fileset payload. The f43 tag is common to both F43 runs. Identify the corrected run by its artifact and successful union mount.
- The historical entry probes and menu fixture are isolated in scripts/legacy. The current build uses scripts/entry.

### Completion criteria {#firmware-completion}

- Verify handoff and storage ownership before any hardware run.

### Current limits {#firmware-limits}

- No confirmed XNU display output or identified reset source for the F43b fallback.

### Next action {#firmware-next_action}

- Correlate the last PID 1 records with elapsed time and reset evidence while retaining the same firmware.

### Evidence {#firmware-evidence}

- `device`: [K70U-F44i/boot.lab.bin. RAMVAR 8/0/31, 81/81, 22 successful PID 1 spawns then SIGABRT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [F44h metadata replay matched 23 distinct candidate paths.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg SEED --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F44g/boot.lab.bin. 13/14 successful PID 1 spawns. Last entry 1367 workq\_kernreturn. No panic, PID 1 exit or service identity captured.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches replayed on 24B156 arm64e. Boot timing still needs a device measurement.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `device`: [K70U-F44c/boot.lab.bin. SystemOS disk3s1, RAMVAR 4/2/0, 81/81, REGION 83/105/0. Signal 11 at the same unslid address as F44b.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local 24B156 cache address correlation</code>. Revision: `204bb98b5b36031f7a04cc34be42f3d2e0253e4f`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `device`: [K70U-F44b/boot.lab.bin, 966c370. HS-G1 104.86 MiB/s. ACCEPT, SystemOS disk4s1, DYLD\_FLAGS\_8. CALL \#520 syscall 536 returned 0. FAIL and REASON after \#646.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after Android A recovery</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `device`: [K70U-F44/boot.lab.bin, kernel 83823b3, firmware 966c370. HS-G1 104.84 MiB/s, ACCEPT, SYS\_MOUNT\_OK /dev/disk1s1, DYLD\_FLAGS\_8, PID 1, 17/81 positive numbered reads, fcntl \#129 outstanding.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after boot_b header readback and Android A recovery</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `host`: [24B156. Found launchd configuration, log and run directories. The catalog lists 733 jobs. All eight sampled executables resolve to regular files.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `device`: [K70U-F43b/boot.lab.bin, firmware 966c370. Header k70u.uefi=966c370:f43. SystemOS mounted and PID 1 started. Automatic Android A fallback after 242 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read boot_b identity and pmsg-ramoops-0 after Android A recovery. Decode PID 1 records with python scripts/entry/boot_trace.py PMSG.</code>. Revision: `b441cafa54ce6a9fa8323e0ca12185ef061a75b9`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. The synthetic ADT provided eight logical CPUs in two clusters and boot CPU 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. b1720a returned after PE\_init\_platform and used the inherited N12 36 command-mode display pipeline.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. b17209 returned after PE\_init\_platform and used the inherited N12 36 command-mode display pipeline.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. Native arm\_init returned from PE\_init\_platform\(FALSE, BootArgs\).](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. Native startup set VBAR and SCTLR, then reached the first 19 arm\_init instructions.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra boot\_b b17202 recorded X:425b7001 at EL1 through the XNU entry and boot\_args loads. Intentional return before MMU. Automatic fallback to A succeeded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/entry-b17202.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' | python scripts/legacy/banner_evidence.py /local/K70U-b17202/boot.lab.bin /local/clean-native.macho</code>. Revision: `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.
- `source`: [RothkoRamDiskDxe publishes a bounded read-only volume. See docs/rothko-lab.md for the simulated Android harness.](https://github.com/ikun514/Silicium-Rothko/tree/db6311053464bbd1dbbfe313ce7b8d14eb68eed7/Platforms/Xiaomi/rothkoPkg)
- `host`: [Silicium-Rothko produced a 2097152-byte FD with 54 modules. No Android boot image or device execution.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python3 Platforms/Xiaomi/rothkoPkg/DeviceBuild.py TARGET=RELEASE ENABLE_SECUREBOOT=0 FD_BASE=0x40400000 FD_SIZE=0x200000 FD_BLOCKS=0x200 DEVICE_MODEL=0 DISABLE_DEBUG_MACRO_CHECK=TRUE</code>. Revision: `db6311053464bbd1dbbfe313ce7b8d14eb68eed7`.
- `host`: [The db63110 FD dispatched ArmGicDxe under Unicorn 2.1.4 and stopped on GICD\_TYPER.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python check_handoff.py shim.bin SILICIUM_UEFI.fd vendor_boot.img</code>. Revision: `48c5c0c8e14e55abd0dd564f724ab4ef44ee3163`.

## CPU and interrupts {#cpu}

`host-verified`

Components: `ArmCpu`, `MtkCpuFreq`.

### Hardware and dependencies {#cpu-inputs}

- MT6989 GICv3, PSCI and 13 MHz timer

### Configuration {#cpu-configuration}

- rothko\_defconfig requests ArmCpu and architectural timer support.

### Procedure {#cpu-procedure}

- Compare the SoC DTSI with the generated ADT and ArmCpu startup code.

### Development findings {#cpu-findings}

- At calls 740 and 1163 ArmCpu reported no SMP request, no running secondaries and timer activity on CPU 0 only.
- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- F18 with kernel 283db29 retains default platform registration for the first time since the typed notification fix. Host emulation verified argument zero and 41 markers including configuration worker and BSD calls.
- F17 observed an IOAESAccelerator wait after boot CPU registration.
- F16 reached an unbounded IOKit matching wait during top-level publication.
- F15 completed typed notification delivery and boot CPU registration. Eight probes do not imply eight running cores.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F14 observed a kernel exception after PLATPM in platform expert startup.
- F13 reached the candidate start call during synchronous matching.
- F12 entered the CPU registration wait in kperf\_init\_early.
- F11 reached VMLIM\! after initiating IOKit service matching.
- F10 reached the \_\_PRELINK\_TEXT mapping update in arm\_vm\_prot\_finalize.
- F09 reached machine\_lockdown after OSKextRemoveKextBootstrap.
- F08 completed PE\_init\_iokit and initialize\_screen after adding AAPL,phandle.
- F07 reached IRQMAP 16. The GIC node has phandle but lacks AAPL,phandle.
- F06 completed IOLibInit and reached IODeviceTreeAlloc.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- BootCpuData, first thread and the configured 13 MHz time base were checked immediately after rtclock\_early\_init. b1720b host readback from topology\_info and the early clock reports eight configured CPUs, two clusters, boot CPU zero and a 13 MHz platform timebase. Android reports arch\_timer on GICv3 INTID 27. K70U ArmCpu uses ArmCpuStartupPolicy.h and omits obsolete framebuffer markers. The shared ArmDTPlatform is linked. The host test checks the device CPU affinities, GICv3, PSCI and 13 MHz timer settings. Android measured advancing 13 MHz counters on all eight CPUs across two runs. CPU 7 required a targeted sample while awake. The matching vendor base DTB maps node names to the same eight reg values used by the generated ADT.

### Completion criteria {#cpu-completion}

- Capture eight CPU starts and timer interrupts on the candidate.

### Current limits {#cpu-limits}

- Only CPU 0 timer activity observed. No secondary CPU startup or CPU frequency control demonstrated.

### Next action {#cpu-next_action}

- Measure timer interrupts and secondary CPU starts independently of PID 1 progress.

### Evidence {#cpu-evidence}

- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `device`: [K70U-F18/boot.lab.bin reached BSD initialization and the call to vfsinit. Android A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `7083ad36cf1debe671590d8d18b1d68151904832`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `device`: [K70U-F14/boot.lab.bin. 14 markers through PLATPM. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F14 boot_b and pmsg following recovery</code>. Revision: `4ba2aea92046db319326aeb556fca29a248ce1ef`.
- `device`: [K70U-F13/boot.lab.bin. 8 markers through STARTD. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F13 boot_b and pmsg following recovery</code>. Revision: `6ffd8982f892d0f9b0bc0d4dd20f9640bcb67107`.
- `device`: [K70U-F12/boot.lab.bin. 11 markers through CPUSLP. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F12 boot_b and pmsg following recovery</code>. Revision: `fd93b12a53842ece37ed0156a9f86edc50d071de`.
- `device`: [K70U-F11/boot.lab.bin. 25 markers through VMLIM\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F11 boot_b and pmsg following recovery</code>. Revision: `3029c4975e4b45090a674621cffaf4f20adfbe65`.
- `device`: [K70U-F10/boot.lab.bin. 8 markers through PLKTXT. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F10 boot_b and pmsg following recovery</code>. Revision: `9bd1d072d8d0c69a5dad4a6119ce0a6af43d2596`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. BootCpuData, first thread and the configured 13 MHz time base were checked immediately after rtclock\_early\_init.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `host`: [The local ArmCpu and shared ArmDTPlatform passed the arm64e object audit and linked without undefined symbols.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.
- `host`: [All eight affinities matched only their own reset target and produced distinct SGI targets.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/linux-build.md)
  Command: <code>python3 scripts/check-rothko-dts.py ../deps/soc</code>. Revision: `6610484ec5dc1ba4863ca32f55fb5d034b18b083`.

## Memory and DMA {#memory}

`implemented`

Components: `RamBlock`.

### Hardware and dependencies {#memory-inputs}

- Reserved memory, kernel page size and DMA mappings

### Configuration {#memory-configuration}

- F43b uses a 4 KiB arm64e kernel and a bounded UEFI placement window.

### Procedure {#memory-procedure}

- Compare live memory ranges with the UEFI exclusion list and kernel page tables.

### Development findings {#memory-findings}

- F44i requested a 384 MiB contiguous allocation. The prior memorystatus panic did not recur. No independent kernel RAM counter was recorded.
- The F44i 384 MiB request uses DarwinBoot AllocateWindow, without a specified base or memory exclusions. It requires conventional memory granted by UEFI.
- F44h ended with the memorystatus victims-exhausted panic under the default 256 MiB DarwinBoot window. The exact pressure cause was not recorded.
- F19 returned from vfsinit and IOKitBSDInit. IOFindBSDRoot reached RDARGS and RDWAIT with IOMedia. No root selection, mount or launchd. Separate security service waits remain.
- F18 default platform registration ran configuration workers. CPUWAK CPUGOT PERFOK BSDINI IOTIME MATCHW UNLOCK VFSINI. The 4080-byte pmsg reached its trace limit. No proof of accelerator availability or root mount.
- F17 observed an IOAESAccelerator wait after boot CPU registration.
- F16 reached an unbounded IOKit matching wait during top-level publication.
- F15 completed typed notification delivery and boot CPU registration. Eight probes do not imply eight running cores.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F14 observed a kernel exception after PLATPM in platform expert startup.
- F13 reached the candidate start call during synchronous matching.
- F12 entered the CPU registration wait in kperf\_init\_early.
- F11 reached VMLIM\! after initiating IOKit service matching.
- F10 reached the \_\_PRELINK\_TEXT mapping update in arm\_vm\_prot\_finalize.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 host emulation resolved both startup mappings through the generated L1 and L2 tables. The physical pmsg address has no bootstrap identity mapping.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- The separate return probe used a 24 MiB bootstrap mapping. The b1720b return checks the virtual CPU entry and initial thread pointers, and restores the incoming CONTEXTIDR\_EL1 before Linux. XnuPrelink 0ac4483 layout.validate accepted a 0x592c000 fileset layout at 4 KiB. This exceeds the 24 MiB native-only carrier window. K70U-b17207/boot.lab.bin returned P:087bc001. The full 0x480-byte BootArgs copy and both PE and SecureDT bounds agree. The c94ea72 threaded starts adapter lets XNU perform its own early rebases and structor setup. The boot\_args copy and SecureDT bounds match on host. K70U-b17206/boot.lab.bin returned N:07e53ff1. x29 and SCTLR.M match the EL1t frame. The exception pair returned on the expected SP\_EL1. b17206 host trace reaches the arm\_init frame with native SCTLR.M/C enabled and the EL1t vector prefix. K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered. K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA. Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered. The original input held just 11 whole blocks. The b17203 host probe now checks 34 pages and two 12-block maps before TCR\_EL1. The 12 GiB live FDT pstore reservation and ramoops boot arguments match the reserved firmware range. The inferred pmsg range is 0x480f0000 through 0x4816ffff. The rooted Android A boot reports 12 GiB. The revised system ranges do not intersect the 57 fixed reservations. Dynamic allocations remain unverified. The native build uses 4 KiB CPU pages. Android reports 4 KiB pages. The device exposes reservation names but not their ranges to the shell. Static RAM ranges span 1 GiB in the vendor DTB and 7 GiB in the public DTS. Neither qualifies the upstream 24 GB layout. PlaceImage used 23.75 MiB in a synthetic 256 MiB window. Two static low memory ranges have sufficient space before firmware allocations.

### Completion criteria {#memory-completion}

- Reconcile all CPU and DMA mappings without overlap.

### Current limits {#memory-limits}

- The 256 MiB window is insufficient to infer full RAM availability. The inherited 24 GiB ranges conflict with the 12 GiB target.

### Next action {#memory-next_action}

- Measure resident memory and DMA allocations during dyld cache loading.

### Evidence {#memory-evidence}

- `device`: [K70U-F44i/boot.lab.bin. RAMVAR 8/0/31, 81/81, 22 successful PID 1 spawns then SIGABRT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `device`: [K70U-F14/boot.lab.bin. 14 markers through PLATPM. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F14 boot_b and pmsg following recovery</code>. Revision: `4ba2aea92046db319326aeb556fca29a248ce1ef`.
- `device`: [K70U-F13/boot.lab.bin. 8 markers through STARTD. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F13 boot_b and pmsg following recovery</code>. Revision: `6ffd8982f892d0f9b0bc0d4dd20f9640bcb67107`.
- `device`: [K70U-F12/boot.lab.bin. 11 markers through CPUSLP. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F12 boot_b and pmsg following recovery</code>. Revision: `fd93b12a53842ece37ed0156a9f86edc50d071de`.
- `device`: [K70U-F11/boot.lab.bin. 25 markers through VMLIM\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F11 boot_b and pmsg following recovery</code>. Revision: `3029c4975e4b45090a674621cffaf4f20adfbe65`.
- `device`: [K70U-F10/boot.lab.bin. 8 markers through PLKTXT. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F10 boot_b and pmsg following recovery</code>. Revision: `9bd1d072d8d0c69a5dad4a6119ce0a6af43d2596`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `host`: [F02 bootstrap roots map the expected startup code, stack and inputs. No physical pmsg mapping.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Run check_f02.py with the F01 fileset and matched native kernel</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. The separate return probe used a 24 MiB bootstrap mapping.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. The full 0x480-byte BootArgs copy and both PE and SecureDT bounds agree.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. x29 and SCTLR.M match the EL1t frame. The exception pair returned on the expected SP\_EL1.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `622293df7b1751afc1961a3370450947baf517bd`.
- `host`: [Page stamp 0 and both startup compilation records agree with the 4096-byte profile.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Storage and root {#storage}

`device-verified`

Components: `SoftwareAES`, `RamBlock`, `AppleKeyStoreState`, `VerifiedRoot`, `NativeMtkUfs`, `NativeAES`, `NativeRamBlock`, `RothkoRamMedia`.

### Hardware and dependencies {#storage-inputs}

- UFS4 controller, root volume and read-only policy

### Configuration {#storage-configuration}

- The lab device uses a dedicated unixnu partition \(sdc93\), with OS and SystemOS over read-only UFS and AppOS in RAM. The signed policy bundle begins at offset 16128 MiB in unixnu.
- F42 uses audit only. F43b selects --trust-media with source crypto and XNU\_OWNER\_ROOT\_TRUST=1. The root must meet the existing verified read-only provider and device binding checks.

### Procedure {#storage-procedure}

- Use the pinned 24B156 inputs and existing public anchor. Run the local signed-window replay and stage the F43 profile with scripts/build-iphone-linux.py --trust-media PUBLIC\_ANCHOR --audit-crypto source.
- Check BIND, POLICY, AUTH and ACCEPT together, then verify the selected SystemOS device, read-only union and dyld flags in the same boot.

### Development findings {#storage-findings}

- HorizonSetup and snapshottool activation errors match absent paths on the unmounted local 24B156 OS image.
- The F44i handoff preserves all RAM directory metadata and existing verified storage inputs.
- RAMVAR 8/0/31, 81/81, successful region map and SYS32K in the same F44h boot. HorizonSetup and snapshottool were absent from the local OS scan.
- Host tests cover service snapshot fields and shared watchdog limits without altering the verified UFS transport.
- F44g maintained RAMVAR 8/0/31, 81/81 numbered reads, successful shared mapping and SYS32K.
- The local var\_input.py --inspect --spawns report matches a synthetic logd identifier in the 733-entry catalog and leaves an unknown identifier unresolved.
- Cache header servicing remains bounded. Only a positive PID 1 event result can request one of three additional reloads within 45 seconds of the final header.
- One boot reached RAMVAR 8/0/31, 81/81 numbered reads, 82 successful registrations, REGION 83/105/0 and SYS32K.
- The F44e RAM volume and read-only UFS providers are unchanged for the F44f timing comparison.
- F44e mounted separate writable RAM-backed APFS at /private/var after the union check. VARVOL 0/15/1, VARMNT 0, first RAM write and RAMVAR 8/0/31 including the local directory record file.
- Mock descriptors confirmed that OS, SystemOS and AppOS reject writes. Volatile Data rejects short buffers, block overflows and out-of-range requests, and round-trips the last block.
- A separate 32 MiB provider accepts RAM writes only. Mount requires one matching APFS volume from this provider, a verified block node and a writable mount with nosuid and nodev.
- F44d resolved /private/var, /dev/md0 and recordStore.data successfully. The mount stage still returned ENOENT.
- The simulated F44d writer reports separate mountpoint, device and source lookup errors and retains the RAMVAR stage.
- VARPATH separately reports mountpoint, md0 identity and source-file lookup errors before the APFS mount.
- F44c registered md0. Mount returned ENOENT at stage 4 with no directories created. The shared region was mapped after all 81 positive cache reads.
- F44c uses a fresh 32 MiB APFS image for md0 with no UFS write path. Verify the backing range and writable mount before populating directories.
- F44b reached SYS08K. All 81 numbered parts had positive reads. 82 signature registrations returned zero. Shared region mapping succeeded with 83 files and 105 mappings.
- The build checks the exact device patch tail before staging the selected media.
- SystemOS reports cumulative blocks and transfer time every 256 successful requests, including verification and copy-out.
- F44 read headers from the main cache and numbered parts 01 through 17. SYS02K was reached during fcntl \#117. No SYS04K or shared region result.
- The offline F44 cache decoder counts distinct positive reads for the 81 expected numbered parts, separately from region mapping results.
- F44 adds SYS08K and SYS32K plus numeric PID 1 cache pread results. Policy and device binding are unchanged.
- F43b \(b441caf\) loaded 32241 policy blocks over HS-G1 at 104.89 MiB/s. Apple EAUTH \(80\) was recorded. The owner-verified root was accepted with owner\_authorized=1.
- The observed SystemOS node was /dev/disk5s1. Device numbers can change between boots. SYS02K counts 2048 successful SystemOS read requests, independent of transfer length.
- RothkoRamMedia/Ufs owns the read-only engine, IOBlockStorageDevice provider and runtime. The build stages fixed sources with a generated feature header and an external public anchor. F42 and F43 use the page index and asynchronous registration without the F40/F41 sleeps.
- F28 reached GPTOK after device reset. F30 mounted the OS root. The F34 diagnostic continuation after EAUTH does not qualify as trusted root acceptance.
- F42 reached AUTH with trust disabled and released the full policy table before service registration. F43b retained the page index and verified block reads.
- The local 24B156 first-var.tar.gz seed has 189 directories, 56 files and one symbolic link. It includes the launchd database and log directories.

### Completion criteria {#storage-completion}

- Establish a verified read-only path and identify the matching root volume.

### Current limits {#storage-limits}

- The verified path covers read-only OS and SystemOS on this lab device. F44b confirmed the shared-region mapping. Writable /private/var has no runtime confirmation.

### Next action {#storage-next_action}

- Identify missing executables and Data dependencies during child startup. Verify service readiness separately from successful spawn calls.

### Evidence {#storage-evidence}

- `host`: [F44h trace replay. 24 unique candidate matches across 23 distinct paths. No executable or trace exported.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F44g/boot.lab.bin. 13/14 successful PID 1 spawns. Last entry 1367 workq\_kernreturn. No panic, PID 1 exit or service identity captured.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `host`: [Synthetic 186084-byte trace and local catalog lookup passed. No child readiness inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and var_input.py --inspect --spawns PMSG</code>. Revision: `fbedbea158064dd2ce7cde8e20466d63e83a1cac`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches replayed on 24B156 arm64e. Boot timing still needs a device measurement.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [Host replay passed for the actual block transfer method with mocked IOKit dependencies.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_vario.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_vario.py zig cc</code>. Revision: `6ceb331c4dabba113deaebb8701a7b458c734736`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay passed with Zig cc, 185489 bytes. The simulated TCR does not measure hardware.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py clang++</code>. Revision: `da41677bcb5a0356e21c183a4eee5ed1c59e6050`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `device`: [K70U-F44c/boot.lab.bin. SystemOS disk3s1, RAMVAR 4/2/0, 81/81, REGION 83/105/0. Signal 11 at the same unslid address as F44b.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local 24B156 cache address correlation</code>. Revision: `204bb98b5b36031f7a04cc34be42f3d2e0253e4f`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `device`: [K70U-F44b/boot.lab.bin, 966c370. HS-G1 104.86 MiB/s. ACCEPT, SystemOS disk4s1, DYLD\_FLAGS\_8. CALL \#520 syscall 536 returned 0. FAIL and REASON after \#646.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after Android A recovery</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Host resolver replayed 112 patches for arm64e 24B156 including the last two cache trace patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `device`: [K70U-F44/boot.lab.bin, kernel 83823b3, firmware 966c370. HS-G1 104.84 MiB/s, ACCEPT, SYS\_MOUNT\_OK /dev/disk1s1, DYLD\_FLAGS\_8, PID 1, 17/81 positive numbered reads, fcntl \#129 outstanding.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after boot_b header readback and Android A recovery</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `device`: [K70U-F43b/boot.lab.bin, firmware 966c370. HS-G1 104.89 MiB/s. XNU\_OWNER\_ROOT\_TRUST=1, owner=1, readonly=1, rootdev=mount\_device=selected\_device=0x1000007. ACCEPT, SYS\_MOUNT\_OK: /dev/disk5s1, DYLD\_FLAGS\_8 and SYS02K.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read boot_b identity and pmsg-ramoops-0 after Android A recovery. Decode PID 1 records with python scripts/entry/boot_trace.py PMSG.</code>. Revision: `b441cafa54ce6a9fa8323e0ca12185ef061a75b9`.
- `host`: [Nine profiles staged with the expected feature flags. Incomplete trust inputs rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python drivers/RothkoRamMedia/Test/test_stage.py</code>. Revision: `9b009c81644b5ebf4503e2c49729b5a8e42ee5ab`.
- `device`: [K70U-F42/boot.lab.bin firmware 966c370. HS-G1 104.84 MiB/s. VRFREE VROK\!\! SUBMIT OSR001 OSUUID ROOT BIND POLICY AUTH. owner=1 readonly=1 mount\_device=selected\_device=rootdev=0x1000008 apple\_autherr=80 trust=0 owner\_authorized=0. No ACCEPT. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F42 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `dce666e3b205a9b91231d786baeeffa3fcaa3b64`.
- `device`: [K70U-F40/boot.lab.bin firmware 966c370. 480 bytes. G1GOOD VRLOAD VRHEAD VRYLD\! without VRWAKE before publication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F40 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `948162fb1b9c7494488cc2cb1a142d7a6b54ea43`.
- `device`: [K70U-F39/boot.lab.bin firmware 966c370. 1824 bytes. OSPASS SYPASS and NOTIFY OSSYNC OSPUB\! MSTATE OSMAT\! without OSBACK or first upper request.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F39 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `6cb891a5850ba8b3f3e475d7fbaf8096126a98c0`.
- `device`: [K70U-F38/boot.lab.bin firmware 966c370. 1776 bytes. VRREAD at 1201210 us, policy opening 175958 us, OSPASS and SYPASS then SUBMIT. No MSTATE or upper read observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F38 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `e8a54f9c33fd9219dfcc10f548feadb6b26a7639`.
- `device`: [K70U-F37/boot.lab.bin kernel 2801c8d firmware 966c370. 1648 bytes. G1GOOD, VRREAD, VROK\!\!, SUBMIT. 104.92 MiB/s for policy load. No ROOT or AUTH. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F37 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `088debee42c0d1d7a9758611add2260ad0616ac9`.
- `device`: [K70U-F36/boot.lab.bin kernel 243a9e7 firmware 966c370. 272 bytes, reached VRHEAD but no VRHALF or policy decision. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F36 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `434a0b1d6e9e7d39fd62a3a61f937dd2c5c08676`.
- `device`: [K70U-F35/boot.lab.bin on rothko, 966c370. 632 bytes. ROOT and AUTH reported 0x1000006, APFS errno 80, owner\_authorized 0. No ACCEPT or INIT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read boot_b header and decode pmsg-ramoops-0 using scripts/entry/boot_trace.py after Android A fallback</code>. Revision: `e23e540e11f5c575572a29310c0f67a8d2c8f6c5`.
- `device`: [F34 boot.lab.bin handover and 1712-byte device log. OS and SystemOS mounted. Root auth returned 80. The experiment continued to launchd exec and four EL0 faults. No verified root or launchd main loop.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F34 boot_b header, sdc93 geometry and pmsg-ramoops-0 on Android A</code>. Revision: `92e33047fe15f42540e1423cc20448f016c722e4`.
- `device`: [Android A mock service plane only. SystemOS submitted before OS. No partial submissions for six injected failures.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python drivers/NativeMtkUfs/Test/publish-pair.py --android SERIAL zig cc -x c++</code>. Revision: `321dea4b99636cfed5af5cb685c4918f9a06a6a5`.
- `device`: [Android A file replay of 141-10399-248.dmg, 33 block requests and 20 root entries. Restore launchd and dyld read only. No mount.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python drivers/NativeMtkUfs/Test/replay-apfs.py --android SERIAL --directory --boot-files DITING RestoreRamDisk IMAGE zig cc -x c++</code>. Revision: `19ee342267ab4f2ee478cdd32bb1135bc6dd52b2`.
- `device`: [K70U-F26/boot.lab.bin 12 markers in 288 bytes. BASEOK CLASOK LISTEN SUBMIT WHOLER READOK WHOLER APPUUI. The descendant IOMedia UUID matched AppCryptex. Android A booted at 251 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `356faa9d1799e1870215eca70a07c1500f51c7eb`.
- `device`: [K70U-F25/boot.lab.bin observed 23 markers in 464 bytes. STORAG BLOCKD BLOCKR IMEDIA MEDBSD before PLATOK, APFSLD APCONT APVOLM VOLBSD SCHEME between ROOTIN and MDGOOD, then RDWAIT. No ROOTOK or MOUNT\!. Android A booted at 250 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `e99d90ab3f92bce1416a2027bde175364f2ce253`.
- `device`: [K70U-F24/boot.lab.bin MDADD\! MDNXSB RDWAIT. XNU registered a memory device with the expected 16 MiB APFS header. No root mount. Android A returned at 253 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `425700832c9835cdd3ca47f4348a28fa4b7fd085`.
- `host`: [AppCryptex UUID and XID 15 through the block callback. Directory parser rejected block 21 after 19 byte-matched reads. No mount.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python drivers/NativeMtkUfs/Test/replay-apfs.py --directory DITING AppOS IMAGE zig cc -x c++</code>. Revision: `e19e0ef31ce7cc3831ae49d64cedaacb82871830`.
- `host`: [F23-derived arm64e driver built at 374288 bytes. Partial link 73752 bytes, all 202 remaining import names found in standalone XNU. No device driver activation.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python3 drivers/NativeMtkUfs/Test/build-object.py TREE STORAGE OUT --test-ld64 LD64</code>. Revision: `22f40b70cfa8d91741c12c35f03ad1ab1aa85705`.
- `host`: [Linux 24B156 arm64e partial link resolved 7 base names. All 202 remaining imports named by standalone XNU and the fileset kernel. No loading or hardware tests.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python3 drivers/NativeMtkUfs/Test/build-object.py TREE STORAGE OUT --test-ld64 LD64</code>. Revision: `65159987a19e4db499b194d92a26b2fe4665f28c`.
- `device`: [K70U-F23/boot.lab.bin pmsg REF=3 XOU=102 IPV=01450000 with HCE=0. RDWAIT without ROOTOK or MOUNT. Android A returned at 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `cbd2572fcf7783af8cfa88bb789f8139fb89b2fb`.
- `device`: [K70U-F22/boot.lab.bin PWR and PHY e2f3000d PDN 0 CAP 55c7051f VER 400 HCE 0 then RDWAIT. No register writes. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `ad14ae795d862b4ccef46222512e9f9b3d8a87c7`.
- `device`: [K70U-F21/boot.lab.bin TOP 07050202 AO 00000000 then RDWAIT. No root or UFS access. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `a530be010bf694746aaf3044a67c503979e3dd2f`.
- `host`: [NativeMtkUfs.o arm64e MH\_OBJECT 376608 bytes. Symbol name comparison only. No hardware access or link test.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python3 drivers/NativeMtkUfs/Test/build-object.py $TREE $STORAGE $OUT followed by llvm-nm comparisons in docs/rothko-lab.md</code>. Revision: `e46e37467dc856ffb7a48f0d035418350120833c`.
- `device`: [F20 boot.lab.bin reached RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback observed. A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `10a94c94c5192703779c57169b150182e558082e`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `source`: [The direct-DMA guard precedes register mapping. The 32-bit and 64-bit span calculations use subtraction.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/NativeMtkUfs/NativeMtkUfs.cpp)
- `host`: [Synthetic partition, manifest and APFS bounds passed. A separate stdin run rejected the old range on this unit.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>c++ -std=c++17 -Wall -Wextra -Werror drivers/NativeMtkUfs/Test/read-window.cpp -o read-window &amp;&amp; ./read-window</code>. Revision: `7244a2d34932e7f89c6429f7e5d61947aca67fba`.
- `source`: [An empty approval denies access. Two v1 read-only image entries must fit the partition and contain their APFS regions.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/NativeMtkUfs/RothkoMedia.h)
- `device`: [LU2 uses 4096-byte blocks. The reference unixnu range overlaps userdata. No storage selected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read sysfs SCSI addresses, queue geometry and sdc partition start and size after F02</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.

## Display {#display}

`planned`

Components: `GopFramebuffer`, `NativeMobileDisplay`.

### Hardware and dependencies {#display-inputs}

- 1220x2712 panel and GOP framebuffer

### Configuration {#display-configuration}

- The previous framebuffer ABI is version-specific.

### Procedure {#display-procedure}

- Validate stride, format, flush and the iPhone compositor interface.

### Development findings {#display-findings}

- Early tests used the boot logo helper now archived in scripts/legacy. F43b records PID 1 execution only.
- F17 models bounded matching labels after TOPLST on 24 emulated sites. The F15 drivers and hardware policy remain unchanged.
- F16 host check passed 40 top-level publication and wait markers with the F15 kernel. No peripheral or storage changes.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- F09 reached machine\_lockdown after OSKextRemoveKextBootstrap.
- F08 completed PE\_init\_iokit and initialize\_screen after adding AAPL,phandle.
- F07 reached IRQMAP 16. The GIC node has phandle but lacks AAPL,phandle.
- F06 completed IOLibInit and reached IODeviceTreeAlloc.
- F05 entered kernel\_bootstrap\_thread and reached the call to PE\_init\_iokit.
- F04 passed arm\_vm\_init, established an XNU IO mapping and reached the kernel\_bootstrap branch after machine\_conf.
- F03 entered high-VA arm\_init, completed cpu\_init and reached the arm\_vm\_init call site.
- F02 reached the physical XNU stack and table checkpoints after the loader handoff.
- F01 ran DarwinBoot from UniXNU and printed the window and video parameters after placing the fileset. Earlier results follow.
- The owner saw UEFI after selecting B with the 68e275f RELEASE. boot\_logo.c and Linux test images are historical diagnostics only. The iOS display driver remains unverified. The L:a6712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The DSI controller toggled from idle to busy and back to idle after submission. b1720a samples INTSTA.BUSY without clearing any status bits. Host simulation distinguishes a new pulse from an already high level. The L:80712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The panel appearance is not established by register writes alone. d02 ended in kernel panic. b17209 uses the live N12 36 display path with one validated DSI start pulse after platform init. d01 gated off before module loading. d02 tests the live banner via an independent nonblocking kmsg reader. d01 adds a RAM-only Linux KMS handoff for the observed DSI panel. A successful commit still requires visual confirmation. K70U-b17208/boot.lab.bin returned L:00002d02. Owner observed no visible Apple logo. Two boot RAM layers yielded 11522 nonblack samples. b17208 host run with live FDT produced matching XNU boot artwork on both simulated layers. Panel refresh remains unverified. The phone profile carries display identity only. The test ADT contains only the interrupt controller under arm-io. Android binds n12\_36\_02\_0b\_dsc\_cmd on this unit. No display initialization is in this kernel target.

### Completion criteria {#display-completion}

- Demonstrate sustained updates at native resolution.

### Current limits {#display-limits}

- No confirmed XNU frame or sustained iOS compositor output on the command-mode panel.

### Next action {#display-next_action}

- Verify an XNU-originated frame is submitted on the command-mode panel after screen acquisition.

### Evidence {#display-evidence}

- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. The L:a6712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The DSI controller toggled from idle to busy and back to idle after submission.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. The L:80712d02 marker encodes mutex 0, banks 0x7, buffer mask 1 and 11522 samples. The panel appearance is not established by register writes alone.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17208/boot.lab.bin returned L:00002d02. Owner observed no visible Apple logo. Two boot RAM layers yielded 11522 nonblack samples.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.
- `host`: [Both boot layers match expected pixels on the host. Invalid SecureDT bounds prevent any display writes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>python scripts/legacy/table_probe.py b17208.offline.bin clean-native.macho &lt; live.dtb</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.

## Input {#input}

`planned`

Components: `NativeHidInput`, `GoodixBerlin9916K`.

### Hardware and dependencies {#input-inputs}

- FocalTech SPI6 on the test phone and physical keys

### Configuration {#input-configuration}

- Input is disabled pending ABI validation.

### Procedure {#input-procedure}

- Check HID descriptors and coordinate mapping against phone orientation.

### Development findings {#input-findings}

- Android reports SPI6 on GICv3 INTID 303 and FocalTech on mtk-eint 4. Android binds focaltech\_ts on spi6.0 with ten slots. DTBO specifies 100 units per pixel and a 15 MHz SPI ceiling. The legacy Goodix initialization is unsuitable for this unit. Input remains disabled.

### Completion criteria {#input-completion}

- Verify UI hit targets and key wake across lock cycles.

### Current limits {#input-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#input-next_action}

- Identify the FocalTech controller and packet format before enabling a transport.

### Evidence {#input-evidence}

Collect evidence using the next action.

## GPU {#gpu}

`planned`

### Hardware and dependencies {#gpu-inputs}

- Immortalis-G720 resources and memory ownership

### Configuration {#gpu-configuration}

- No native GPU driver selected.

### Procedure {#gpu-procedure}

- Document GPU firmware, address translation and driver requirements.

### Development findings {#gpu-findings}

- The archived boot\_logo helper draws through the inherited framebuffer. Its output does not establish GPU acceleration.
- F17 models bounded matching labels after TOPLST on 24 emulated sites. The F15 drivers and hardware policy remain unchanged.
- F16 host check passed 40 top-level publication and wait markers with the F15 kernel. No peripheral or storage changes.
- F15 host build with the 283db29 callback: 93503488-byte strict fileset, 37 emulated call sites, no change to display or storage.
- The b1720a controller observation adds no MMIO stores and submits no GPU commands. b17209 preserves display routing and uses no GPU work. Only the existing display mutex and DSI START can be written. d02 only changes the DRM handoff condition. No GPU work is submitted. d01 uses DRM dumb buffers without GPU command submission. b17208 boot\_logo.c uses CPU stores to boot display RAM only. It does not start the GPU or use the compositor. No native GPU driver selected.

### Completion criteria {#gpu-completion}

- Verify a rendered frame with independent completion evidence.

### Current limits {#gpu-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#gpu-next_action}

- Document GPU firmware, address translation and driver requirements.

### Evidence {#gpu-evidence}

Collect evidence using the next action.

## Network {#network}

`planned`

### Hardware and dependencies {#network-inputs}

- MT6639 Wi-Fi and Bluetooth controller

### Configuration {#network-configuration}

- No radio service selected.

### Procedure {#network-procedure}

- Inventory bus, clocks and firmware transport.

### Development findings {#network-findings}

- No radio service selected.

### Completion criteria {#network-completion}

- Demonstrate stable Wi-Fi association and Bluetooth discovery independently.

### Current limits {#network-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#network-next_action}

- Inventory bus, clocks and firmware transport.

### Evidence {#network-evidence}

Collect evidence using the next action.

## cellular {#cellular}

`planned`

### Hardware and dependencies {#cellular-inputs}

- MT6989 modem and IPC inventory

### Configuration {#cellular-configuration}

- No cellular integration selected.

### Procedure {#cellular-procedure}

- Identify the modem transport and service boundary.

### Development findings {#cellular-findings}

- No cellular integration selected.

### Completion criteria {#cellular-completion}

- Document transport availability before any service claim.

### Current limits {#cellular-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#cellular-next_action}

- Identify the modem transport and service boundary.

### Evidence {#cellular-evidence}

Collect evidence using the next action.

## Audio {#audio}

`planned`

### Hardware and dependencies {#audio-inputs}

- Board codec, DSP and speaker routing

### Configuration {#audio-configuration}

- No audio driver selected.

### Procedure {#audio-procedure}

- Trace the playback path and required power sequencing.

### Development findings {#audio-findings}

- No audio driver selected.

### Completion criteria {#audio-completion}

- Demonstrate controlled output and stream teardown.

### Current limits {#audio-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#audio-next_action}

- Trace the playback path and required power sequencing.

### Evidence {#audio-evidence}

Collect evidence using the next action.

## Power {#power}

`planned`

Components: `MtkCpuFreq`.

### Hardware and dependencies {#power-inputs}

- Battery gauge, charger, thermal and CPU clocks

### Configuration {#power-configuration}

- Old fixed frequency requests are disabled.

### Procedure {#power-procedure}

- Map power domains and sensor interfaces before enabling policy.

### Development findings {#power-findings}

- Old fixed frequency requests are disabled.

### Completion criteria {#power-completion}

- Verify telemetry, thermal response and resume separately.

### Current limits {#power-limits}

- No iOS 27.2.1 device evidence for this area.

### Next action {#power-next_action}

- Map power domains and sensor interfaces before enabling policy.

### Evidence {#power-evidence}

Collect evidence using the next action.

## Image assembly {#packaging}

`host-verified`

Components: `XnuPrelink`, `DarwinBoot`.

### Hardware and dependencies {#packaging-inputs}

- External iPhone profile and K70U firmware adapter

### Configuration {#packaging-configuration}

- The F43b path uses strict\_fileset.py, fileset\_volume.py --f43 and lab\_sign.py. Offline probes are kept under scripts/legacy.

### Procedure {#packaging-procedure}

- Check the pinned profile, strict 24B156 closure, matching F43 marker and the firmware version. Keep keys and images outside the checkout.

### Development findings {#packaging-findings}

- K70U-F44i/boot.lab.bin kept the F44h strict fileset. Only the extra darwinboot-memory-size ADT property changed in the handoff.
- The extended --spawns inspection only reads existing local OS inputs. It leaves the signed handoff and var seed unchanged.
- F44i reused the exact F44h strict fileset, 0 missing and 0 stubbed. Verified the signed AVB extent of 49786880 bytes.
- K70U-F44h/boot.lab.bin used the default DarwinBoot window and a 93536256-byte strict fileset, zero missing or stubbed references and a verified 49786880-byte AVB extent.
- F44h retains the same source-crypto profile, local RAM layout and signed boot-only format.
- K70U-F44g/boot.lab.bin retained the 93536256-byte strict fileset and 49786880-byte AVB extent. Storage class sizes match the 24B156 original.
- The F44g diagnostic build keeps the same trust-media and volatile Data inputs.
- K70U-F44f/boot.lab.bin passed local AVB verification over 49786880 bytes with zero missing or stubbed references in the 93536256-byte strict fileset.
- The F44f timing patch is selected by the existing trust-media kernel profile and leaves boot image layout unchanged.
- K70U-F44e/boot.lab.bin passed local AVB verification over 49786880 bytes, with a 93536256-byte strict fileset and zero unresolved references or stubs.
- F44e reuses the staged blank APFS pages and local ADT. The native kernel includes the RAM provider and upstream trust checkpoint.
- K70U-F44d/boot.lab.bin, 93536256-byte strict fileset, zero unresolved references or stubs and 49782784-byte verified AVB extent.
- The user table geometry is selected only for the owner-trust diagnostic kernel.
- K70U-F44c/boot.lab.bin contains the empty RAM APFS pages and a local directory layout. Verified the signed 49778688-byte payload.
- The blank APFS volume is generated at build time. Seed metadata is added locally before signing. No archive or filesystem is tracked.
- K70U-F44b/boot.lab.bin used a 23836376-byte native kernel and 93519872-byte strict fileset. AVB verified the signed 49811456-byte payload.
- The source build rejects a reordered or incomplete patch sequence.
- F44b keeps the f44 header and adds WDT, FCNTL and SYSIO markers.
- K70U-F44/boot.lab.bin used a 23834480-byte native kernel and 93519872-byte strict fileset with zero unresolved references and zero stubs.
- The existing 246-entry Data seed lacks six of the directories created by the reference seed builder. Keep the archive outside the boot image.
- fileset\_volume.py --f44 and lab\_sign.py use the f44 header while retaining independent F43 input validation.
- The F44 trust build keeps source crypto and the F43b SystemOS checks.
- The UFS archive builder compiles the C verification sources with the startup record and the C++ transport with the IOKit record. Historical hook scripts are outside the build.
- F43b used a 23826200-byte native kernel and a 93519872-byte strict fileset with zero unresolved references and zero stubs. The signed boot artifact was 49807360 bytes.
- The existing F43b fileset produced a 49790976-byte unsigned body in a separate host packaging check.

### Completion criteria {#packaging-completion}

- Reproduce a complete iPhone package with tracked inputs.

### Current limits {#packaging-limits}

- The host packaging check reused the existing fileset. It did not rebuild the kernel or sign a new device image.

### Next action {#packaging-next_action}

- Require the same strict prelink and image checks on any future kernel build.

### Evidence {#packaging-evidence}

- `device`: [K70U-F44i/boot.lab.bin. RAMVAR 8/0/31, 81/81, 22 successful PID 1 spawns then SIGABRT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [24 F44h matches, no new seed generated.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg SEED --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Parsed both ADTs and compared every other field. Only the additional 44-byte size property differs. Other sizes rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F44g/boot.lab.bin. 13/14 successful PID 1 spawns. Last entry 1367 workq\_kernreturn. No panic, PID 1 exit or service identity captured.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches selected for the existing iPhone profile.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `device`: [K70U-F44c/boot.lab.bin. SystemOS disk3s1, RAMVAR 4/2/0, 81/81, REGION 83/105/0. Signal 11 at the same unslid address as F44b.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local 24B156 cache address correlation</code>. Revision: `204bb98b5b36031f7a04cc34be42f3d2e0253e4f`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `device`: [K70U-F44b/boot.lab.bin, 966c370. HS-G1 104.86 MiB/s. ACCEPT, SystemOS disk4s1, DYLD\_FLAGS\_8. CALL \#520 syscall 536 returned 0. FAIL and REASON after \#646.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after Android A recovery</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Host resolver replayed 112 patches for arm64e 24B156 including the last two cache trace patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `device`: [K70U-F44/boot.lab.bin, kernel 83823b3, firmware 966c370. HS-G1 104.84 MiB/s, ACCEPT, SYS\_MOUNT\_OK /dev/disk1s1, DYLD\_FLAGS\_8, PID 1, 17/81 positive numbered reads, fcntl \#129 outstanding.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after boot_b header readback and Android A recovery</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `host`: [24B156. Found launchd configuration, log and run directories. The catalog lists 733 jobs. All eight sampled executables resolve to regular files.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `host`: [Repacked the existing F43b fileset offline. LZ4 49784632 bytes, ADT 14352 bytes, trust caches 97432 bytes.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/fileset_volume.py --f43 DEPS DTB MANIFEST FILESET IMAGES SHIM FD OUTPUT.offline.bin</code>. Revision: `9b009c81644b5ebf4503e2c49729b5a8e42ee5ab`.
- `host`: [105 patches applied to pinned 4 KiB target.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/linux-build.md)
  Command: <code>python scripts/resolve-iphone.py ../../work</code>. Revision: `283db29457000c331854b73c26fc0ac37ca938c0`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. B used the b17201 parent and init image and recovered to a successful A with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. Only boot\_b changed. b17201 init\_boot\_b and vbmeta\_b were retained. A recovered with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. The known b17201 init\_boot and lab parent replaced d02. Only boot\_b, init\_boot\_b and vbmeta\_b changed. A recovered with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17208/boot.lab.bin returned L:00002d02. Only boot\_b changed. The display helper ran after XNU platform init and A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. Read back the adapted Mach-O and 369 chain starts from boot\_b. Six loader length records match. A restored with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. Only boot\_b changed. The matching B loader length occurred six times. A recovered with root.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra boot\_b b17202 recorded X:425b7001 at EL1 through the XNU entry and boot\_args loads. Intentional return before MMU. Automatic fallback to A succeeded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/entry-b17202.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' | python scripts/legacy/banner_evidence.py /local/K70U-b17202/boot.lab.bin /local/clean-native.macho</code>. Revision: `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.
- `host`: [Native-only MH\_EXECUTE, 23760648 bytes, 18 segments and 27 load commands. No boot image.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

## Diagnostics {#diagnostics}

`device-verified`

### Hardware and dependencies {#diagnostics-inputs}

- UEFI handoff and kernel progress markers

### Configuration {#diagnostics-configuration}

- F43b uses the F43 media tag and DEVELOPMENT BootTrace.cpp counters. The original entry experiments are archived in scripts/legacy.

### Procedure {#diagnostics-procedure}

- Assign a source revision and artifact name to every captured boot stage.

### Development findings {#diagnostics-findings}

- The rolling LAST slot captured successful \_\_pthread\_kill at call 2856 then PID 1 REASON 6/2/6. No BREAK, FAIL or kernel panic.
- Local launchd XML and MSUEarlyBootTask C strings supplement the job catalog. Ambiguous IDs remain unresolved. All 24 F44h activations have a single local candidate.
- F44i retains the F44h event and pressure traces to compare the contiguous memory request with the prior boot.
- F44h captured 24 program activations and 22 successful PID 1 spawns. IOSurfaceRoot, IOCPU and IOMedia were observed twice. All other queried classes were inconclusive.
- F44h captures a system executable ID immediately after exec\_save\_path and reports activation status before execargs\_free. Event returns trigger bounded snapshots of 16 IOKit classes.
- F44g logged 25 direct kevent\_id successes with zero events and 13 non-shadow child exit requests. Spawn 921 returned ENOENT. No saved-path tags survived at the late cleanup site.
- Host trace replay checks child status, positive event delivery, reload limits and a synthetic service identifier.
- F44g samples completed kevent\_id calls, catalog identifiers from saved system executable paths and child exit reasons. No arguments or full path strings are logged.
- PID 1 interleaved 26 successful kevent\_id returns with 14 posix\_spawn results, including ENOENT at call 920 and 13 successes. Last observed entry 1366 was workq\_kernreturn. No panic or PID 1 exit.
- F44f checks for the requested geometry on user table installation. Compare VMSTART, SWITCH and KSTATE with F44e to evaluate the timing change.
- F44e KSTATE identifies a kernel pointer authentication exception in ipc\_kobject\_disable\_locked+0x38 after the PID 1 switch. INIT index 1 was not reached.
- VMSTART samples TCR before creating volatile Data. KSTATE captures the saved PC, LR and ESR on a kernel exception. VARVOL and VARMNT separate publication from the mount syscall.
- F44d reached SWITCH then K70PAN before INIT index 1 or any user fault. Only the panic format survived.
- The F44d trace test injects a synthetic TCR on every host, checks 43/38-bit reporting and preserves 64-bit fault context after generic trace saturation.
- VMABI samples user and kernel address widths and the TG0 encoding during the first successful numbered cache read.
- F44c captured slide 0x90e0000 and translation fault 0x92000004. The PC resolves to libobjc.A.dylib at 0x18041b170 after mprotect \#648.
- RAMVAR records setup stage, errno and completed directory count. SLIDE and CONTEXT identify the shared region and failed user access.
- All 646 recorded F44b calls returned. After mprotect, PID 1 reported an invalid address at PC 0x18b84f170 and REASON 11/2/11. The first var lookup followed exit handling.
- Both Linux and host verification require the cache steps patch after the cache trace.
- F44b timestamps fcntl commands, signature reads and registration. A new numbered header may service the running watchdog for up to 120 seconds.
- F44 logged 199 successful fault results and 128 paired calls. CALL \#129 entered fcntl \(92\) at 43147982 us with no observed return or panic.
- Inspect the launchd job catalog and program paths separately from runtime service publication.
- A synthetic 32769-call host replay exercised the fixed last-transition slot, pairing, lookup categories, cache suffixes and terminal events in 185174 bytes.
- F44 samples calls 1 through 2048 and faults 1 through 512, then milestones. A fixed pmsg slot tracks later syscall transitions.
- Offline staging tests cover all nine F35 through F43 profiles, including rejection of incomplete trust inputs.
- F43b launchd exec succeeded after shadow cleanup. FAULT \#1..32 and \#128 all returned result=0. All first 128 CALL/RETURN pairs were present. No BREAK, FAIL, REASON or K70PAN was captured.
- The last paired syscall was pread \(153\), error=0. The next scheduled CALL sample was \#512. SYS02K alone does not identify cache files.

### Completion criteria {#diagnostics-completion}

- Reproduce early kernel checkpoints with redacted evidence.

### Current limits {#diagnostics-limits}

- F44b reached SIGSEGV after successful shared-region mapping. No evidence links the fault to a Data write. Elapsed fallback time does not identify a watchdog reset.

### Next action {#diagnostics-next_action}

- Resolve the terminating PID 1 user stack and late syscall errors with the same contiguous memory request.

### Evidence {#diagnostics-evidence}

- `device`: [K70U-F44i/boot.lab.bin. RAMVAR 8/0/31, 81/81, 22 successful PID 1 spawns then SIGABRT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `host`: [F44h trace replay. 24 unique candidate matches across 23 distinct paths. No executable or trace exported.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/var_input.py)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --spawns PMSG</code>. Revision: `857a512abddc8c69386ebe666a2ce2d2cf728614`.
- `host`: [Identical F44h kernel and trace format in a locally verified payload.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/entry/fileset_volume.py)
  Command: <code>python scripts/entry/fileset_volume.py --f44 --window-mib 384 --ram-var LAYOUT ...</code>. Revision: `90dc0a49337d14a8da14e1e7fe3d42418234170e`.
- `device`: [K70U-F44h/boot.lab.bin. 22/23 PID 1 spawns. Call 1826 mprotect returned 0 before memorystatus panic. Timers mask 1, secondaries 0.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local program ID correlation</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `host`: [186113-byte synthetic trace and 114-patch replay passed. Runtime service availability pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and python scripts/resolve-iphone.py DEPS</code>. Revision: `157f9119f0a5bdc82c4161a33652087d0a6020d5`.
- `device`: [K70U-F44g/boot.lab.bin. 13/14 successful PID 1 spawns. Last entry 1367 workq\_kernreturn. No panic, PID 1 exit or service identity captured.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and var_input.py --inspect --spawns PMSG</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `host`: [Synthetic 186084-byte trace and local catalog lookup passed. No child readiness inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc and var_input.py --inspect --spawns PMSG</code>. Revision: `fbedbea158064dd2ce7cde8e20466d63e83a1cac`.
- `host`: [The launchd tracing patch replayed in the 114-patch series for 24B156.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `33a30e0223f94abcb7ceca0f5d8f14c281e06873`.
- `device`: [K70U-F44f/boot.lab.bin. RAMVAR 8/0/31, SYS32K and repeated PID 1 event processing. Child readiness and reset cause unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and bsd/kern/syscalls.master</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `host`: [114 patches replayed on 24B156 arm64e. Boot timing still needs a device measurement.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `9197763ddabca9a819c9d69ced779addde32df71`.
- `device`: [K70U-F44e/boot.lab.bin. Writable RAM Data seeded. VMSTART 43/38/0. ESR 0x72000002 in kernel IPC. No user calls.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and matching native __TEXT_EXEC offset</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `host`: [114 patches replayed and 23938616-byte 24B156 arm64e kernel built. Device test pending.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/build-iphone-linux.py)
  Command: <code>python scripts/resolve-iphone.py DEPS and incremental unixnu kernel --skip-prelink</code>. Revision: `9723e628a6329768bd9ad551fee1185330fca68c`.
- `device`: [K70U-F44d/boot.lab.bin. SystemOS disk3s1, VARPATH 0/0/0, RAMVAR 4/2/0, SWITCH followed by K70PAN. No user calls observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG</code>. Revision: `8a468a1be210b46924e706de8c5b0fd5ff826914`.
- `host`: [Host replay passed with Zig cc, 185489 bytes. The simulated TCR does not measure hardware.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py clang++</code>. Revision: `da41677bcb5a0356e21c183a4eee5ed1c59e6050`.
- `host`: [Host replay of 114 ordered patches for iPhone18,2 on 4 KiB arm64e. No device outcome inferred.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `85ae0bca3d111e0aebfb20a58a0d0642a39a91ff`.
- `device`: [K70U-F44c/boot.lab.bin. SystemOS disk3s1, RAMVAR 4/2/0, 81/81, REGION 83/105/0. Signal 11 at the same unslid address as F44b.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG and local 24B156 cache address correlation</code>. Revision: `204bb98b5b36031f7a04cc34be42f3d2e0253e4f`.
- `host`: [Extracted 22 directory attributes. Added nine startup directories and parents. ADT readback changed only the requested property.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect --layout LAYOUT</code>. Revision: `ab5f82ca12dfd6b35fb9fa05e5f5425b17dcd94c`.
- `device`: [K70U-F44b/boot.lab.bin, 966c370. HS-G1 104.86 MiB/s. ACCEPT, SystemOS disk4s1, DYLD\_FLAGS\_8. CALL \#520 syscall 536 returned 0. FAIL and REASON after \#646.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after Android A recovery</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Host resolver replayed 112 patches for arm64e 24B156 including the last two cache trace patches.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/scripts/resolve-iphone.py)
  Command: <code>python scripts/resolve-iphone.py DEPS</code>. Revision: `091c368d39c0c733ef2a3f577ca407fb7d2f08f4`.
- `host`: [Simulated 512 KiB pmsg and watchdog registers. Disabled, duplicate, failed and expired reads did not reload. A new valid part reloaded once.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/drivers/RothkoRamMedia/Test/test_trace.py)
  Command: <code>python drivers/RothkoRamMedia/Test/test_trace.py zig cc</code>. Revision: `278bc719bfb74fc6bea6284d168af61fa15a2337`.
- `device`: [K70U-F44/boot.lab.bin, kernel 83823b3, firmware 966c370. HS-G1 104.84 MiB/s, ACCEPT, SYS\_MOUNT\_OK /dev/disk1s1, DYLD\_FLAGS\_8, PID 1, 17/81 positive numbered reads, fcntl \#129 outstanding.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/boot_trace.py PMSG after boot_b header readback and Android A recovery</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `host`: [24B156. Found launchd configuration, log and run directories. The catalog lists 733 jobs. All eight sampled executables resolve to regular files.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>python scripts/entry/var_input.py DITING OS.dmg first-var.tar.gz --inspect</code>. Revision: `c3c5be6dc71383f82a45d03002e72713e731b377`.
- `device`: [K70U-F43b/boot.lab.bin, firmware 966c370. INIT index=1 errno=0, launchd PID 1. FAULT \#1..32/\#128 all result=0. CALL \#128 returned from 153 with error=0. SYS02K observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read boot_b identity and pmsg-ramoops-0 after Android A recovery. Decode PID 1 records with python scripts/entry/boot_trace.py PMSG.</code>. Revision: `b441cafa54ce6a9fa8323e0ca12185ef061a75b9`.
- `device`: [K70U-F42/boot.lab.bin firmware 966c370. HS-G1 104.84 MiB/s. VRFREE VROK\!\! SUBMIT OSR001 OSUUID ROOT BIND POLICY AUTH. owner=1 readonly=1 mount\_device=selected\_device=rootdev=0x1000008 apple\_autherr=80 trust=0 owner\_authorized=0. No ACCEPT. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F42 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `dce666e3b205a9b91231d786baeeffa3fcaa3b64`.
- `device`: [K70U-F40/boot.lab.bin firmware 966c370. 480 bytes. G1GOOD VRLOAD VRHEAD VRYLD\! without VRWAKE before publication.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F40 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `948162fb1b9c7494488cc2cb1a142d7a6b54ea43`.
- `device`: [K70U-F39/boot.lab.bin firmware 966c370. 1824 bytes. OSPASS SYPASS and NOTIFY OSSYNC OSPUB\! MSTATE OSMAT\! without OSBACK or first upper request.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F39 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `6cb891a5850ba8b3f3e475d7fbaf8096126a98c0`.
- `device`: [K70U-F38/boot.lab.bin firmware 966c370. 1776 bytes. VRREAD at 1201210 us, policy opening 175958 us, OSPASS and SYPASS then SUBMIT. No MSTATE or upper read observed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F38 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `e8a54f9c33fd9219dfcc10f548feadb6b26a7639`.
- `device`: [K70U-F37/boot.lab.bin kernel 2801c8d firmware 966c370. 1648 bytes. G1GOOD, VRREAD, VROK\!\!, SUBMIT. 104.92 MiB/s for policy load. No ROOT or AUTH. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F37 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `088debee42c0d1d7a9758611add2260ad0616ac9`.
- `device`: [K70U-F36/boot.lab.bin kernel 243a9e7 firmware 966c370. 272 bytes, reached VRHEAD but no VRHALF or policy decision. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F36 boot_b header and decode pmsg-ramoops-0 on Android A</code>. Revision: `434a0b1d6e9e7d39fd62a3a61f937dd2c5c08676`.
- `device`: [K70U-F35/boot.lab.bin on rothko, 966c370. 632 bytes. ROOT and AUTH reported 0x1000006, APFS errno 80, owner\_authorized 0. No ACCEPT or INIT.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read boot_b header and decode pmsg-ramoops-0 using scripts/entry/boot_trace.py after Android A fallback</code>. Revision: `e23e540e11f5c575572a29310c0f67a8d2c8f6c5`.
- `device`: [F34 boot.lab.bin handover and 1712-byte device log. OS and SystemOS mounted. Root auth returned 80. The experiment continued to launchd exec and four EL0 faults. No verified root or launchd main loop.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/rothko-lab.md)
  Command: <code>Read F34 boot_b header, sdc93 geometry and pmsg-ramoops-0 on Android A</code>. Revision: `92e33047fe15f42540e1423cc20448f016c722e4`.
- `device`: [K70U-F26/boot.lab.bin 12 markers in 288 bytes. BASEOK CLASOK LISTEN SUBMIT WHOLER READOK WHOLER APPUUI. The descendant IOMedia UUID matched AppCryptex. Android A booted at 251 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `356faa9d1799e1870215eca70a07c1500f51c7eb`.
- `device`: [K70U-F25/boot.lab.bin observed 23 markers in 464 bytes. STORAG BLOCKD BLOCKR IMEDIA MEDBSD before PLATOK, APFSLD APCONT APVOLM VOLBSD SCHEME between ROOTIN and MDGOOD, then RDWAIT. No ROOTOK or MOUNT\!. Android A booted at 250 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `e99d90ab3f92bce1416a2027bde175364f2ce253`.
- `device`: [K70U-F24/boot.lab.bin MDADD\! MDNXSB RDWAIT. XNU registered a memory device with the expected 16 MiB APFS header. No root mount. Android A returned at 253 s.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 after automatic recovery to Android A</code>. Revision: `425700832c9835cdd3ca47f4348a28fa4b7fd085`.
- `device`: [K70U-F23/boot.lab.bin pmsg REF=3 XOU=102 IPV=01450000 with HCE=0. RDWAIT without ROOTOK or MOUNT. Android A returned at 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `cbd2572fcf7783af8cfa88bb789f8139fb89b2fb`.
- `device`: [K70U-F22/boot.lab.bin PWR and PHY e2f3000d PDN 0 CAP 55c7051f VER 400 HCE 0 then RDWAIT. No register writes. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `ad14ae795d862b4ccef46222512e9f9b3d8a87c7`.
- `device`: [K70U-F21/boot.lab.bin TOP 07050202 AO 00000000 then RDWAIT. No root or UFS access. Recovered A.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `a530be010bf694746aaf3044a67c503979e3dd2f`.
- `device`: [F20 boot.lab.bin reached RDXML\! RDCAST RDWAIT TIMED\! with no HFS fallback observed. A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `10a94c94c5192703779c57169b150182e558082e`.
- `device`: [K70U-F19/boot.lab.bin reached VFSOUT BSDOUT ROOTIN RDWAIT W19:IOMedia TIMED\!. No root mounted. Android A recovered in 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `f272c74836842514503aecab2890dda73131c676`.
- `device`: [K70U-F18/boot.lab.bin reached BSD initialization and the call to vfsinit. Android A recovered after 253 seconds.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and pmsg-ramoops-0 from Android A after automatic recovery</code>. Revision: `7083ad36cf1debe671590d8d18b1d68151904832`.
- `device`: [K70U-F17/boot.lab.bin. 17 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F17 pmsg after Android recovery</code>. Revision: `6f83805afd37012055c4cc675190a9f922330715`.
- `device`: [K70U-F16/boot.lab.bin. 53 stage markers ending at SLEEP\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F16 pmsg after Android recovery</code>. Revision: `9e92121a4507e7b0a8b76792543c9ba8b7167c7d`.
- `device`: [K70U-F15/boot.lab.bin. ITEMOK, PMDONE and CPUDRN followed by another STARTD. Android A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read pmsg following F15 recovery</code>. Revision: `e29b2898f6e2be75ef4a431fab0976e460c9d326`.
- `device`: [K70U-F14/boot.lab.bin. 14 markers through PLATPM. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F14 boot_b and pmsg following recovery</code>. Revision: `4ba2aea92046db319326aeb556fca29a248ce1ef`.
- `device`: [K70U-F13/boot.lab.bin. 8 markers through STARTD. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F13 boot_b and pmsg following recovery</code>. Revision: `6ffd8982f892d0f9b0bc0d4dd20f9640bcb67107`.
- `device`: [K70U-F12/boot.lab.bin. 11 markers through CPUSLP. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F12 boot_b and pmsg following recovery</code>. Revision: `fd93b12a53842ece37ed0156a9f86edc50d071de`.
- `device`: [K70U-F11/boot.lab.bin. 25 markers through VMLIM\!. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F11 boot_b and pmsg following recovery</code>. Revision: `3029c4975e4b45090a674621cffaf4f20adfbe65`.
- `device`: [K70U-F10/boot.lab.bin. 8 markers through PLKTXT. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F10 boot_b and pmsg following recovery</code>. Revision: `9bd1d072d8d0c69a5dad4a6119ce0a6af43d2596`.
- `device`: [K70U-F09/boot.lab.bin. 16 markers through LOCKIN. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F09 boot_b header and pmsg after A recovery</code>. Revision: `3c5b6e9653fa78a49237f722d1b5900c8566e2a6`.
- `device`: [K70U-F08/boot.lab.bin. 117 markers through COMMPG after 20 IRQMAP calls. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F08 boot_b header and pmsg after A recovery</code>. Revision: `83bad2b0c4a6223f7275338a0cdfc4f4592ffb94`.
- `device`: [K70U-F07/boot.lab.bin. 68 markers through IRQMAP 16. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F07 boot_b header and pmsg after A recovery</code>. Revision: `58d83995424452d4465ffd2c46e9945812ac2e5b`.
- `device`: [K70U-F06/boot.lab.bin. 25 markers through DTDATA in IODeviceTreeAlloc.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F06 boot_b header and pmsg after A recovery</code>. Revision: `8896f7456ab6bf75a8cf9579602fb5c97091e186`.
- `device`: [K70U-F05/boot.lab.bin. 41 markers through IOKIT\! including MEMEND, THROK\! and THREAD.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F05 boot_b header and pmsg after A recovery</code>. Revision: `26c1db68cdffe464fc327308889791c4a646b3b6`.
- `device`: [K70U-F04/boot.lab.bin. All 24 markers through KSTART, including VMDONE, CONEND and FIQEND.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read boot_b header and K70U-F04 records from pmsg after A recovery</code>. Revision: `da1379db3fb52b230e4dca562c206a2c41129dd1`.
- `device`: [K70U-F03/boot.lab.bin. All 14 markers from MAPPED to VMINIT. HIGHVA, CLOCKD and CPUDON confirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read F03 boot_b identity and pmsg after A recovery</code>. Revision: `97e8d2275c8fb344b9a9e56b984161d5c0ecb2f1`.
- `device`: [K70U-F02/boot.lab.bin via DarwinBoot. STACK\! then TABLES before TCR\_EL1. No post-MMU evidence.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Identify F02 from boot_b and read the two K70U-F02 markers from pmsg-ramoops-0 after A recovery</code>. Revision: `93818f02f74dc3f34da99fbeee1ec841218b909e`.
- `device`: [K70U-F01/boot.lab.bin. Photo shows UniXNU F01, external menu, DarwinBoot ARM64 and 1220x2712 video parameters. A recovered automatically.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Compare F01 boot_b readback and the physical display with DarwinBoot output sites</code>. Revision: `776f9227a8b31d32a5f00e0fefc54dd2a8c8874c`.
- `device`: [K70U-uefi-68e275f/boot.lab.bin on boot\_b. Owner observed UEFI. Exact menu and DarwinBoot unconfirmed.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Check B selection in hardware fastboot and observe the display after reboot</code>. Revision: `6903f2f21b0a39ba433518d9bd9af687202d6d71`.
- `device`: [K70U-b1720b/boot.lab.bin K:0802000d. The static pending banner changed to a checked early clock result in ramoops.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `6a049de3b9a0f66b83b2ef50a7e96c6ebfdebf09`.
- `device`: [K70U-b1720a/boot.lab.bin L:a6712d02. The boot\_b readback and previous kernel banner agree. All three negative refresh markers were rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `78d24eda668ca6f8017dcdf64a14f7c8dd4e4b24`.
- `device`: [K70U-b17209/boot.lab.bin L:80712d02. The boot\_b readback and previous kernel banner agree. All three negative refresh markers were rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>Read console-ramoops-0 and run banner_evidence.py on the installed boot_b body with the local Mach-O</code>. Revision: `d1ac6384006c4b15634774698d3aceb6adc076c4`.
- `device`: [K70U-b17208-d01/init\_boot.img and vbmeta.img ran. XNU L:00002d02, PID 1 gate 0, no module request, black panel. A restored.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `2721d92f5466f7ef875ff758e516b07ea991cb25`.
- `device`: [K70U-b17208/boot.lab.bin returned L:00002d02. The display helper counted both boot layers. The panel did not show the logo.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `d6e442e4c9bd14dd87409272fab6bac5c3d0ca3b`.
- `device`: [K70U-b17207/boot.lab.bin returned P:087bc001. The marker joins the observed SecureDT root and initialized flag. Negative cases rejected.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `13e5c840465f733cf2a9e068ba4f7119230e98a5`.
- `device`: [K70U-b17206/boot.lab.bin returned N:07e53ff1. The EL1t vector handled the SVC prefix. The diagnostic handler checked ELR and SPSR and executed ERET.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `475afaa8e5f57e9a7351ba9686fb845625d5a580`.
- `device`: [K70U b17205 boot\_b logged S:56007205 after a high EL1h SVC, exception return and descriptor checks. The active A system recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `e2909f9a35fa5960fff73129f357995fa4b4110e`.
- `device`: [K70U b17204 boot\_b returned H:07000681 after XNU configured TCR, TTBR0, TTBR1 and MAIR. The diagnostic shim enabled translation and executed at a high VA.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `ca41c4274d9a9fadfd60dcab500728a41598e557`.
- `device`: [Redmi K70 Ultra b17203 boot\_b recorded T:43a00601 after checking both roots and 12 pairs of bootstrap descriptors. A recovered.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/archive/rothko-lab-f01-f26.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' and inspect the prior kernel version line against boot_b</code>. Revision: `622293df7b1751afc1961a3370450947baf517bd`.
- `device`: [Redmi K70 Ultra boot\_b b17202 recorded X:425b7001 at EL1 through the XNU entry and boot\_args loads. Intentional return before MMU. Automatic fallback to A succeeded.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/entry-b17202.md)
  Command: <code>adb exec-out su -c 'cat /sys/fs/pstore/console-ramoops-0' | python scripts/legacy/banner_evidence.py /local/K70U-b17202/boot.lab.bin /local/clean-native.macho</code>. Revision: `3240c0cef6dddabbc8e3c3945ea5af91a5f46c69`.
- `host`: [Compiler checks passed for runtime authenticated null operations. Static authenticated null initialization and hardware PAC remain unqualified.](https://github.com/ikun514/K70U-UniXNU-Port/blob/d9adcf1d082d28ca8cdacc2fe5ebd13b91543630/docs/linux-build.md)
  Command: <code>MAKEFLAGS=-j32 python3 scripts/build-iphone-linux.py ../deps ../full-b -j 48</code>. Revision: `c94ea7278c0257aaa2552c605efd46d8dc2d37ad`.

</div>
