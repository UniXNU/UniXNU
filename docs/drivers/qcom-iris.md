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

## Iris 2 on SM8475

The SM8550 configuration above uses VPU3 by default. For SM8475, select a `QcomIris` revision that provides `qcom_iris_core_set_vpu_gen()` and stage the device-signed `vpu20_4v.mbn` firmware.

1. Call `qcom_iris_core_set_vpu_gen(core, 2)` after `qcom_iris_core_setup()` and before `qcom_iris_core_init()`. Sessions inherit VPU2 when registered with the core.
2. If the platform requires different table-walk or mapping attributes, call `qcom_iris_mmu_configure()` between `qcom_iris_mmu_prepare()` and `qcom_iris_mmu_program()`. The defaults are non-coherent table walks and write-back, inner-shareable mappings.
3. Decode a 10-bit HEVC sample. Check that the session returns a P010 surface after the first settings change and resumes after a drain. Verify other codecs separately on the target device.

See [Video codec adaptation](/porting/video) for bring-up and verification steps.
