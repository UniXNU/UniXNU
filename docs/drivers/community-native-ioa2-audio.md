# NativeIOA2Audio (community)

Pure-kernel `IOAudio2Device` audio driver for UniXNU ARM64 platforms targeting stock prelinked `com.apple.iokit.IOAudio2Family` on iOS 27.0.1 (`24A446`). Subclasses `IOAudio2Device` directly inside the kernel via late `OSMetaClass` registration so stock `audiomxd` (`HALS_IOA2Manager`) discovers and drives built-in endpoints (`Speaker`, `Receiver`, `HPMic`, and an optional `Actuator`) with zero userspace HAL plugins and no Apple OS file changes.

| Repository | Maintainer | Scope |
| --- | --- | --- |
| [NativeIOA2Audio](https://github.com/breezeczz/NativeIOA2Audio) | [breezeczz](https://github.com/breezeczz) | Board- and haptics-agnostic pure-kernel `IOAudio2Device` driver (`BSD-2-Clause-Patent`) targeting `24A446` `IOAudio2Family`, with configurable endpoints, optional 3-wrap ZTS startup slew, and an optional `NativeIOA2ActuatorOps` hook. |

## Design & Boundary

- **Frontend-only, no DSP/codec/amp drivers**: Owns the `IOAudio2Device` endpoints, 48 kHz 16-bit LPCM 4096-frame (`kIOMemoryKernelUserShared`) ring buffers, 101-point linear-in-dB Q15 volume curve (`-36 dB .. 0 dB`), and `IOAudio2EngineStatus` timestamps. Hardware PCM backends (such as Qualcomm AudioReach/GPR, amplifiers, microphones, and voice graphs) remain in the SoC or device repository and exchange state via `NativeIOA2SharedState` (or `native_ioa2_audio_publish_into()`).
- **Decoupled board policy & optional haptics**: No board headers, boot-arg parsing, or haptics driver symbols. Endpoint visibility (`endpoint_mask`), channel counts, latencies, safety offsets, and the 3-wrap ZTS startup slew (disabled by default for 24 MHz hosts; `{716, 1126, 1280}` helper provided for 19.2 MHz hosts) are passed in `NativeIOA2Config`. An `Actuator` endpoint is published only when `enable_actuator` is set and `actuator_ops->start` succeeds.
- **Late-bound `24A446` ABI**: Follows the `SoftwareAES` late-object pattern (`OriginalIOAudio2ABI.h`, `vm_kernel_slide` + BTI thunks in `abi/ios27-24A446/IOAudio2Bindings.S`, and `scripts/patch_ioa2_asm.py` to strip `__DATA,__mod_init_func`, export the initializer, rewrite the 6 unnamed vtable slot PAC discriminators, and optionally verify all 197/197 slots against a user-supplied kernelcache). No proprietary blobs or Apple binaries are included.

## State

- **Host** (`b96ef3d6`): `scripts/run_host_tests.sh` passes with `-Wall -Wextra -Werror` under GCC 15.2 (`-fsanitize=address,undefined`) and Clang 21.1 (`SAN_FLAGS=""`), testing the freestanding `NativeIOA2Core.c` math/clock/slew/envelope/config code, pure-C11 header compilation, and `patch_ioa2_asm.py` (including `-Oz` `.zerofill` preservation).
- **Cross-compile & prelink** (`arm64e-apple-ios27.0`, `clang-24`, `-Oz`): `NativeIOA2Core.o` (only `_memcpy` undefined at `-Oz`; 0 at `-O2`), `NativeIOA2Audio.late.o` (197/197 PAC vtable discriminators matched against `24A446` `kernelcache.decompressed`, 0 `__mod_init_func`), and `IOAudio2Bindings.o` compile with zero board includes, 0 FP/SIMD instructions, and 0 board/haptics/boot-arg/128-bit-division/userspace-mutation symbols; passes strict fileset prelink (`167` relocated vtables verified, 0 unresolved closure references, 0 stubbed functions).
- **Hardware** (OnePlus Ace 2 Pro `xigua`, SM8550, iOS 27.0.1 `24A446`, temporary RAM boots, 2026-12-16): Stage 2 (120 s) published `Speaker`, `Receiver`, `HPMic`, and `Actuator` (`ring=4096 slew=1`) with optional board haptics hook `fault=0`. Stage 5 (180 s, unattended) completed `audiomxd` discovery and buffer mapping (`maps=10`, `service ready status=0`), actively ran `Speaker` (`startIO`/`stopIO`, `mixed=486720` frames, `speaker_peak=293`, `ctrl=1`, `1019/1019` ADSP PCM writes returned with `fault=0`) and `Actuator` (`startIO`/`stopIO`, idle `env=0`), and exited cleanly (`service end status=0`, 0 panics, `phone_writes=false`). Active `Receiver` playback, `HPMic` capture, and non-zero `Actuator` envelope waveforms remain pending interactive re-test after extraction (previously verified on the pre-extraction monolithic baseline).

## Maintenance

The maintainer owns the repository and its release decisions. UniXNU documentation lists the driver and its state; it does not take over maintenance.
