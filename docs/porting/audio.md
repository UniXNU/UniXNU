# Audio adaptation

Complete [platform memory, interrupts and DMA](/porting/platform) first. UniXNU supports two OS audio integration models depending on the target profile:

- **iOS and iPadOS 27 (pure-kernel `IOAudio2Device`)**: Use [NativeIOA2Audio](/drivers/community-native-ioa2-audio) so stock `audiomxd` (`HALS_IOA2Manager`) drives built-in endpoints directly in the kernel with zero userspace HAL plugins and no Apple OS binary edits.
- **macOS 27.3 (CoreAudio HAL bundle + ADSP)**: Pair the board's SM8550 ADSP/GPR/AudioReach PCM engine with the macOS CoreAudio HAL plug-in in `/Library/Audio/Plug-Ins/HAL`.

Both models share the same hardware transport and codec backend on Qualcomm SoCs.

## 1. Pure-kernel audio for iOS and iPadOS 27 (`NativeIOA2Audio`) {#ios27-ioa2}

`NativeIOA2Audio` subclasses stock `IOAudio2Device` inside the prelinked `com.apple.iokit.IOAudio2Family` kext via late `OSMetaClass` registration.

| Responsibility | Owner |
| --- | --- |
| `IOAudio2Device` endpoints (`Speaker`, `Receiver`, `HPMic`, optional `Actuator`) | `NativeIOA2Audio` |
| 48 kHz 16-bit LPCM 4096-frame `kIOMemoryKernelUserShared` rings | `NativeIOA2Audio` |
| 101-point linear-in-dB Q15 volume curve (`-36 dB .. 0 dB`) and `IOAudio2EngineStatus` timestamps | `NativeIOA2Audio` |
| Optional 3-wrap zero-timestamp (ZTS) startup slew (`{716, 1126, 1280}` for 19.2 MHz hosts) | `NativeIOA2Audio` |
| DSP graph, amplifiers, codecs, and hardware PCM period transfers | SoC / board package via `NativeIOA2SharedState` |

Integration steps:

1. Build `NativeIOA2Core.o`, `NativeIOA2Audio.late.o`, and the `abi/ios27-24A446/IOAudio2Bindings.S` thunks against the target `24A446` kernelcache using `scripts/patch_ioa2_asm.py` (verifying all 197 PAC vtable slots).
2. Populate `NativeIOA2Config` with the board's `endpoint_mask`, channel counts, safety offsets, and optional `NativeIOA2ActuatorOps` hook.
3. Publish the endpoints via `native_ioa2_audio_publish_into()` and exchange ring positions with the board's DSP/codec worker through `NativeIOA2SharedState`.

See [NativeIOA2Audio](/drivers/community-native-ioa2-audio) for build flags, host tests, and verified hardware checkpoints.

## 2. SM8550 ADSP, GPR and AudioReach transport {#adsp-audioreach}

On Qualcomm SM8550 boards such as `sheng`, audio routes run through the ADSP using GLINK, GPR, and AudioReach APM graphs.

| Source | Purpose |
| --- | --- |
| `AdspProbe.cpp`, `ShengAdsp.h` (`UniXNU-sheng/package`) | ADSP firmware authentication, SMEM, SMP2P, GLINK channels, and mailbox transport |
| `ShengGpr.h`, `ShengAudioReach.h` | GPR packet framing, APM readiness, graph open/configure/prepare/start/stop/close, memory maps, and PRM clocks |
| `AudioProbe.cpp`, `ShengCs35l43.c` | CS35L43 HALO DSP smart amplifiers over I2C, playback period buffer flow, WCD938x SoundWire capture |
| `ShengAudioService.cpp`, `hal/ShengAudioPlugIn.c` | macOS CoreAudio HAL plug-in (`/Library/Audio/Plug-Ins/HAL`) and kernel user-client interface |

Key SM8550 hardware requirements:

1. **ADSP firmware and GLINK**: Reserve ADSP memory below 4 GiB, load and authenticate the DSP image, and establish SMP2P ready/crash notifications before opening GPR channels. Keep granted GLINK intents even if the remote intent table reports full.
2. **Buffer placement**: The ADSP takes period buffers as a 32-bit address with the stream index (`0x1001 & 0xf`) in the upper word. Allocate period buffers below 4 GiB and leave audio streams in SMMU pass-through (a translating context resets `sheng`).
3. **PRM clocks and macro gates**: Send PRM clock votes on the PRM port using PRM clock IDs (for example, `0x30c` for the TX core clock, not the DTS index). On SM8550, the VA macro gates both the TX macro and the TX SoundWire master clock.
4. **CS35L43 HALO DSP amplifiers**: Configure the I2C smart amplifiers (including HALO DSP firmware/tuning coefficients and TDM slot mapping) before starting the AudioReach speaker playback graph.
5. **Timebase scaling**: CoreAudio expects a 24 MHz host clock. On a 19.2 MHz hardware counter, either run with `timebase-hz=24000000` (macOS) or apply the audio clock correction / ZTS slew so IO cycles do not run 25 percent long and stutter.

## 3. Microphone capture (WCD938x over SoundWire) {#microphone}

1. Release the codec reset (`gpio108` on `sheng`), enable its regulator (`ldob15`), vote TX and VA macro clocks, and open both gates.
2. Start the TX SoundWire master (`0x6d30000`), wait for WCD938x enumeration, and verify manufacturer and part IDs.
3. Configure the analog path (for `sheng`: AMIC3, micbias 3, ADC2, gain) and route the ADC to SoundWire codec data port 1 channel 2 -> master port 2.
4. Route TX decimator 0 from `SWR_MIC1` to codec DMA `TX3` for the 48 kHz mono capture graph.
5. Queue capture reads asynchronously and consume only the returned byte count and offset per period.

## 4. macOS CoreAudio HAL integration {#macos-hal}

On `macos-27.3-26C5035r`, set `payload.runtime.audio_target = "arm64e-apple-macos27.0"` in `board.toml`. The runtime builder compiles the CoreAudio HAL driver bundle and stages it into `/Library/Audio/Plug-Ins/HAL` via the boot addon, while preserving `BTAudioHALPlugin.driver` for Bluetooth audio routing.

## 5. Verification

| Check | Command or boot argument | Expected result |
| --- | --- | --- |
| Direct boot capture test | `audio=4` | `[mic]` and `[mic capture]` report non-zero peak samples and completed periods |
| Full runtime playback and capture | `adsp=2 audio=12` | `[audio-io]` advances cleanly with zero DSP faults or underruns |
| iPadOS 27 `NativeIOA2Audio` | `audiomxd` discovery | `maps=10`, `startIO`/`stopIO` complete with `fault=0` |
| Bluetooth handoff | Connect A2DP headset | Audio switches cleanly between built-in speakers and Bluetooth |

## Next step

Continue with [Video codecs](/porting/video), or return to the [driver checklist](/porting/drivers).
