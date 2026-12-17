# QcomIris

Qualcomm SM8550 Iris/Venus hardware video codec driver for UniXNU, bridging hardware video decode and encode into Apple's VideoToolbox stack.

| Field | Value |
| --- | --- |
| Repository | [UniXNU/QcomIris](https://github.com/UniXNU/QcomIris) |
| Hardware | Qualcomm SM8550 Video Subsystem (VPU30 / Iris HFI v6) |
| Supported OS profiles | iPadOS 27.0.1 (`24A446`), macOS 27.3 (`26C5035r`) |
| Adaptation guide | [Video codec adaptation](/porting/video) |

## Architecture

`QcomIris` owns the SM8550 VPU30 hardware registers, power domains (GDSCs), clocks, HFI v6 command/message queues, signed video firmware startup, and `ArmSmmu4K` 4 KiB SMMU mappings. A VideoToolbox paravirtualization host bridge connects userspace `AVFoundation` / `MediaToolbox` / `VideoToolbox` decode and encode sessions to `QcomIris` using zero-copy `IOSurface` buffers.

## Capabilities

- **Hardware codecs**: H.264, HEVC (8-bit and 10-bit), VP9, and AV1 decode; H.264 and HEVC encode.
- **Zero-copy `IOSurface` formats**: Linear and UBWC 4.0 NV12 (8-bit) and P010 (10-bit) surfaces shared directly with the SM8550 DPU 9.0 VIG display pipes.
- **HFI v6 session lifecycle**: Asynchronous command submission, fence/completion delivery, dynamic resolution change handling, and clean power collapse when idle.
- **Firmware staging**: Uses signed board video firmware staged into the runtime addon by `scripts/stage-video-firmware.py`.

## Integration

1. Stage the device's signed video firmware in `board.toml` (`firmware_tools = ["scripts/stage-video-firmware.py", ...]`) and record its provenance in `proprietary-files.txt`.
2. Provide the target SoC's VPU MMIO windows, GDSC power domains, interconnect bandwidth votes, and 4 KiB SMMU contexts.
3. Connect the VideoToolbox paravirt host bridge so hardware sessions are advertised to `AVFoundation` and `WebKit`.

See [Video codec adaptation](/porting/video) for bring-up and verification steps.
