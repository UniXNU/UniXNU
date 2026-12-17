# GopFramebuffer

::: warning LLM-Docs progress and PR requirement
Before modifying `GopFramebuffer` or submitting a display or scanout pull request, check [UniXNU/LLM-Docs](https://github.com/UniXNU/LLM-Docs) for current progress, boot arguments, direct-scanout invariants, and known limits. Any GPU or display pull request must update `UniXNU/LLM-Docs` and cross-link both pull requests per [CONTRIBUTING.md](https://github.com/UniXNU/LLM-Docs/blob/main/CONTRIBUTING.md).
:::

Start with the [adaptation procedure](/porting/display) for board inputs, source changes, build integration and verification order.

Framebuffer presentation using the firmware GOP handoff.

[Source repository](https://github.com/UniXNU/GopFramebuffer).

The implementation reads the firmware framebuffer through `PE_current_console` and integrates with the selected `MobileFramebuffer` ABI. Board hooks supply display policy and hardware scanout integration.

On SM8550 (`sheng`), direct display (`dpu-scanout=2`) drives DPU 9.0 hardware pipes directly with:

- **Multi-layer composition and SmartDMA**: Offloads multiple `IOSurface` layers to hardware SSPP/SmartDMA planes.
- **QSEED4 scaling and NV12/P010 video planes**: Scans out 8-bit NV12 and 10-bit P010 video surfaces directly from [QcomIris](/drivers/qcom-iris) / VideoToolbox with hardware scaling.
- **UBWC 4.0 and DSPP color**: Scans out UBWC 4.0 compressed buffers from [NativeMetal](/drivers/native-metal) with hardware DSPP color transforms.
- **Bidirectional GPU/DPU sync and 120 Hz anti-latchup pacing**: Fixes each swap's target at its first successful GPU fence query (retrying busy queries after 200 microseconds; logging slow frames at 250 ms), signals retirement back to the GPU before surface reuse, and guards dual-DSI 120 Hz CTL flush latches against latchup. The previous frame remains displayed until completion or swap cancellation.

## Integration

The catalog records implementation scope, hardware and OS requirements, board dependencies, revision, build stage, outputs, and runtime identifiers. The selected profile orders build commands by dependency.

```sh
./unixnu build kernel -D /path/to/device
```

[Component catalog](/reference/components)

Frame diagnostics retain allocation, command, completion and GPU/display timing. Pixel capture is disabled. See [GPU frame diagnostics](/porting/gpu-diagnostics).

Frame diagnostics read physical addresses from prepared direct-display slots. Validation reports zero until mapping, and the flip records the mapped address. Diagnostic observers do not prepare descriptors or query their physical segments.
