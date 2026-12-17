# Video codec adaptation

Complete [platform memory and DMA](/porting/platform) and [display adaptation](/porting/display) before bringing up hardware video acceleration. On SM8550 boards, hardware video decode and encode use [QcomIris](/drivers/qcom-iris) paired with a VideoToolbox paravirtualization host bridge.

## Architecture

```text
AVFoundation / MediaToolbox / WebKit
        |
        v
VideoToolbox paravirt host bridge
        |   (IOSurface NV12 / P010 zero-copy buffers)
        v
QcomIris (SM8550 Iris/Venus HFI v6 kernel driver)
        |   (4 KiB SMMU via ArmSmmu4K)
        v
SM8550 Video Subsystem (VPU30) --> DPU 9.0 VIG pipe direct scanout
```

## 1. Collect hardware and firmware inputs

Record these resources from the target SoC DTS and firmware archive:

| Resource | Purpose |
| --- | --- |
| VPU / Iris MMIO windows and interrupts | Control registers, HFI command/message queues, and watchdog |
| Clocks, resets, and GDSCs | Video core, AHB, AXI, and sleep/collapse power domains |
| Interconnect votes | DDR/LLCC bandwidth scaling for 1080p, 4K60, and HDR10 streams |
| SMMU streams | Non-pixel and pixel stream IDs mapped with 4 KiB `ArmSmmu4K` contexts |
| Signed video firmware | Extracted from the board firmware archive and staged with `scripts/stage-video-firmware.py` |

Record firmware filenames, hashes, and provenance in `proprietary-files.txt`.

## 2. Firmware loading and HFI v6 startup

1. Enable video power rails, GDSCs, and core clocks in the SoC power sequence.
2. Authenticate and load the signed Iris/Venus firmware image through the board's PAS/SCM path into its reserved memory carveout.
3. Initialize the HFI v6 shared queues (command, message, and debug queues) in DMA-reachable memory with explicit cache synchronization.
4. Send `SYS_INIT` and `SYS_IMAGE_VERSION`, then verify the firmware reply before accepting client sessions.

**Expected result:** Iris firmware boots, reports its HFI v6 version, and answers ping/capability queries without watchdog timeouts.

## 3. Session lifecycle and VideoToolbox paravirt bridge

1. **Codec capabilities**: Advertise hardware-supported profiles (H.264, HEVC 8-bit/10-bit, VP9, and AV1 decode; H.264/HEVC encode) to the VideoToolbox paravirt host.
2. **Buffer management**: Import `IOSurface` buffers directly into the Iris SMMU context as linear or UBWC 4.0 NV12 (8-bit 4:2:0) and P010 (10-bit 4:2:0) surfaces. Keep CPU-to-device and device-to-CPU cache maintenance paired with buffer ownership.
3. **Zero-copy display path**: Hand decoded `IOSurface` frames straight to the DPU 9.0 VIG pipes (see [Display and brightness](/porting/display)) so video playback avoids software color conversion and GPU blit copies.
4. **Error recovery**: On session error or firmware hang, fail pending frames with explicit status codes, reset the video subsystem, reload firmware, and prevent stale DMA from touching freed `IOSurface` pages.

## 4. Build and verification

Stage the board's video firmware in `board.toml` under `[payload.runtime]`:

```toml
firmware_tools = ["scripts/stage-video-firmware.py", "scripts/stage-devauth-firmware.py"]
```

Verify in stages:

1. **Firmware bring-up**: Confirm `SYS_INIT` succeeds and idle power collapse restores cleanly.
2. **Standalone decode**: Decode a known H.264 and HEVC bitstream and compare output frame checksums.
3. **VideoToolbox playback**: Play 1080p and 4K60 H.264/HEVC video in Safari or QuickTime and verify low CPU load and zero SMMU faults.

## Next step

Continue with [Baseband and cellular](/porting/baseband) on cellular devices, or [Security and Apple services](/porting/security-services).
