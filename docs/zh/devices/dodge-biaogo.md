# OnePlus 13 / dodge / PJZ110: format 2 port \(Biaogo\)

[Biaogo/UniXNU-dodge](https://github.com/Biaogo/UniXNU-dodge)

<div v-pre>

OnePlus 13 PJZ110 \(dodge, SM8750\). Skip Setup and turn the on-screen HUD off for normal use. Display, touch, storage boot, and GPU scanout are device-observed. Network, audio, and long-term stability are not claimed.

源记录: [porting.toml](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/porting.toml), `e9f298d0c6b66a7aa22eca1a3c2852227dfff309`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `implemented` |
| [显示](#display) | `implemented` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [网络](#network) | `not-applicable` |
| [音频](#audio) | `not-applicable` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `NativeKeyStoreEvents`.

### 硬件与依赖 {#configuration-inputs}

- OnePlus 13 PJZ110, OPLUS codename dodge, SM8750, iPadOS 17.7.11 \(21H461\).

### 配置 {#configuration-configuration}

- schema\_version=2. Board name dodge. Defconfig dodge\_defconfig.

### 操作步骤 {#configuration-procedure}

- From a UniXNU checkout: defconfig dodge\_defconfig -D &lt;this repository&gt;; fetch; status.

### 开发经验 {#configuration-findings}

- The published board name is dodge. Process logs stay in the private backup.

### 完成条件 {#configuration-completion}

- board.toml, feeds, and the defconfig name the same device.

### 当前范围 {#configuration-limits}

- This record does not publish private build logs or device identifiers.

### 下一步 {#configuration-next_action}

- Keep the public tree limited to the files needed to build and boot.

### 证据 {#configuration-evidence}

- `source`: [Board name, SoC, and OS profile are dodge / SM8750 / ipados-17.7.11-21H461.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/board.toml)

## 固件与启动 {#firmware}

`implemented`

组件: `PaganiDarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- Embedded UEFI payload. Firmware binaries are not stored in this repository.

### 配置 {#firmware-configuration}

- The boot image embeds the payload. Firmware hashes stay in proprietary-files.txt.

### 操作步骤 {#firmware-procedure}

- Build firmware, then payload and bootimg from the selected device tree.

### 开发经验 {#firmware-findings}

- Temporary boot is the supported trial path. Do not flash the partition that holds the installed system.

### 完成条件 {#firmware-completion}

- Firmware publishes a framebuffer and the documented memory reservations.

### 当前范围 {#firmware-limits}

- The standard initrd path is not separately claimed.

### 下一步 {#firmware-next_action}

- Keep firmware blobs out of the public tree.

### 证据 {#firmware-evidence}

- `source`: [Required firmware inputs are listed by hash, not embedded.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/proprietary-files.txt)

## CPU 与中断 {#cpu}

`implemented`

组件: `PaganiArmCpu`, `PaganiArmDTPlatform`.

### 硬件与依赖 {#cpu-inputs}

- SM8750 CPU topology and GICv3 from the board device tree.

### 配置 {#cpu-configuration}

- Eight CPUs are selected by the board kernel arguments.

### 操作步骤 {#cpu-procedure}

- Resolve the device tree, then build the kernel with the device patch series.

### 开发经验 {#cpu-findings}

- The board boots far enough to reach Setup and the desktop on this device.

### 完成条件 {#cpu-completion}

- All selected CPUs come online without a scheduler lock panic.

### 当前范围 {#cpu-limits}

- Sustained multi-core stress is not claimed.

### 下一步 {#cpu-next_action}

- Leave scheduler experiments in the private tree.

### 证据 {#cpu-evidence}

- `source`: [The board DTS identifies OnePlus 13 PJZ110 on SM8750.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/dts/dodge.dts)

## 内存与 DMA {#memory}

`implemented`

组件: `NativeRamBlock`.

### 硬件与依赖 {#memory-inputs}

- Board memory window from the device tree.

### 配置 {#memory-configuration}

- RAM disk and reserved ranges follow board.toml.

### 操作步骤 {#memory-procedure}

- Build the payload with the selected RAM Data input. Do not commit that input.

### 开发经验 {#memory-findings}

- The desktop path uses the packed RAM disk already selected by the board.

### 完成条件 {#memory-completion}

- The kernel accepts the documented memory window.

### 当前范围 {#memory-limits}

- A larger allocation is not claimed.

### 下一步 {#memory-next_action}

- Do not publish RAM Data images.

### 证据 {#memory-evidence}

- `source`: [Memory and payload settings stay in the board file.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/board.toml)

## 存储与根卷 {#storage}

`implemented`

组件: `NativeUfs`, `NativeVirtioBlock`, `PaganiVerifiedRoot`, `NativeAES`.

### 硬件与依赖 {#storage-inputs}

- UFS root and a packed APFS RAM disk. Partition images are local inputs.

### 配置 {#storage-configuration}

- native-ufs-root=1 and offline-apfs-load=1.

### 操作步骤 {#storage-procedure}

- Prepare RAM Data locally, then build payload and bootimg.

### 开发经验 {#storage-findings}

- The device reaches userspace from the packed root. Erase can reboot. Swipe-to-power-off can power off.

### 完成条件 {#storage-completion}

- Root mount and shutdown do not hit the dead-parent vnode underflow.

### 当前范围 {#storage-limits}

- Write qualification of the installed userdata partition is not claimed.

### 下一步 {#storage-next_action}

- Keep backup and shrink tools in the private tree.

### 证据 {#storage-evidence}

- `source`: [The device patch series includes the dead-parent vnode fix.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/patches/xnu/series)

## 显示 {#display}

`implemented`

组件: `NativeMobileDisplay`, `PaganiPanel`.

### 硬件与依赖 {#display-inputs}

- OnePlus 13 panel timing and the legacy framebuffer.

### 配置 {#display-configuration}

- Panel and legacy display arguments are in board.toml. Normal use turns the HUD off.

### 操作步骤 {#display-procedure}

- Boot with the published arguments. Skip Setup. Disable the on-screen HUD.

### 开发经验 {#display-findings}

- With the HUD off, the low frame-rate symptom is resolved for normal use on this device.

### 完成条件 {#display-completion}

- The panel shows Setup and the desktop without the diagnostic overlay.

### 当前范围 {#display-limits}

- This record does not publish frame traces or probe output.

### 下一步 {#display-next_action}

- Keep display probes in the private tree.

### 证据 {#display-evidence}

- `source`: [Panel and peripheral wiring is board-owned.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/package/PaganiPeripherals.h)

## 输入 {#input}

`implemented`

组件: `PaganiInput`, `QcomGeniSpi`.

### 硬件与依赖 {#input-inputs}

- Buttons and the board touch controller.

### 配置 {#input-configuration}

- pagani-buttons=1 and pagani-touch=1.

### 操作步骤 {#input-procedure}

- Boot and confirm buttons and touch after Setup is skipped.

### 开发经验 {#input-findings}

- Touch and buttons are usable on the device-observed desktop path.

### 完成条件 {#input-completion}

- Press, release, and basic navigation work.

### 当前范围 {#input-limits}

- Gesture coverage and long sessions are not claimed.

### 下一步 {#input-next_action}

- Do not publish touch-debug captures.

### 证据 {#input-evidence}

- `source`: [Input rails and the touch bus are described with the board peripherals.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/package/PaganiPeripherals.h)

## GPU {#gpu}

`implemented`

组件: `Adreno830`, `AdrenoNext`.

### 硬件与依赖 {#gpu-inputs}

- SM8750 Adreno 830. The Metal addon is a local input and is not stored here.

### 配置 {#gpu-configuration}

- GPU handoff and the addon switch are in board.toml. Color correction stays on the scanout path.

### 操作步骤 {#gpu-procedure}

- Supply the addon locally, build payload, and boot.

### 开发经验 {#gpu-findings}

- GPU scanout is part of the device-observed path. Later GPU probes stay private.

### 完成条件 {#gpu-completion}

- Frames reach the panel through the GPU handoff without falling back to the CPU copy.

### 当前范围 {#gpu-limits}

- Addon binaries, pipeline caches, and shader packs are not published.

### 下一步 {#gpu-next_action}

- Keep addon build history in the private repository.

### 证据 {#gpu-evidence}

- `source`: [The A830 kernel components are selected by this device repository.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/components.toml)

## 网络 {#network}

`not-applicable`

### 硬件与依赖 {#network-inputs}

- No network controller is selected.

### 配置 {#network-configuration}

- No network component is enabled.

### 操作步骤 {#network-procedure}

- Do not claim Wi-Fi, cellular, or USB networking from this tree.

### 开发经验 {#network-findings}

- Network is outside this publication.

### 完成条件 {#network-completion}

- No network component is required for the published boot path.

### 当前范围 {#network-limits}

- Network is not implemented here.

### 下一步 {#network-next_action}

- Add a network area only when a controller is selected.

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`not-applicable`

### 硬件与依赖 {#audio-inputs}

- No audio controller is selected.

### 配置 {#audio-configuration}

- No audio component is enabled.

### 操作步骤 {#audio-procedure}

- Do not claim speaker, headphone, or microphone support.

### 开发经验 {#audio-findings}

- Audio is outside this publication.

### 完成条件 {#audio-completion}

- No audio component is required for the published boot path.

### 当前范围 {#audio-limits}

- Audio is not implemented here.

### 下一步 {#audio-next_action}

- Add an audio area only when a controller is selected.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`implemented`

组件: `ShengPlatformPower`, `Sm8750Platform`.

### 硬件与依赖 {#power-inputs}

- PSCI system off and reset.

### 配置 {#power-configuration}

- Shutdown uses the platform halt path.

### 操作步骤 {#power-procedure}

- Verify erase reboot and swipe-to-power-off on a temporary boot.

### 开发经验 {#power-findings}

- Erase can reboot. Swipe-to-power-off can power the device off.

### 完成条件 {#power-completion}

- The halt timer calls the platform restart path before panic.

### 当前范围 {#power-limits}

- Battery gauge and charging control are not claimed.

### 下一步 {#power-next_action}

- Do not publish power-management probe logs.

### 证据 {#power-evidence}

- `source`: [The device patch series includes the platform halt and reset timeout fix.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/patches/xnu/series)

## 镜像组装 {#packaging}

`implemented`

组件: `NativePrelink`.

### 硬件与依赖 {#packaging-inputs}

- Kernel, trust cache, RAM Data, and optional GPU addon. Only the source pins are published.

### 配置 {#packaging-configuration}

- Output is out/dodge/ipados-17.7.11-21H461/dodge/.

### 操作步骤 {#packaging-procedure}

- defconfig, fetch, kernel, payload, bootimg. Keep generated images out of git.

### 开发经验 {#packaging-findings}

- The public tree does not contain IPSW, kernelcache, trust cache, RAM Data, or addon binaries.

### 完成条件 {#packaging-completion}

- A temporary boot image can be assembled from local inputs.

### 当前范围 {#packaging-limits}

- Image bytes are not part of this repository.

### 下一步 {#packaging-next_action}

- Ignore generated output.

### 证据 {#packaging-evidence}

- `source`: [Source pins are recorded without build products.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/feeds.toml)

## 诊断 {#diagnostics}

`implemented`

组件: `BootProgress`, `Stage7Probe`.

### 硬件与依赖 {#diagnostics-inputs}

- Boot progress can draw an overlay. Normal use does not need it.

### 配置 {#diagnostics-configuration}

- Turn the HUD off after Setup. Do not publish probe switches.

### 操作步骤 {#diagnostics-procedure}

- Skip Setup, then disable the HUD.

### 开发经验 {#diagnostics-findings}

- The usable path is skip Setup and HUD off. Probe history stays in the private backup.

### 完成条件 {#diagnostics-completion}

- The desktop remains usable with the HUD disabled.

### 当前范围 {#diagnostics-limits}

- This repository does not publish HUD captures or probe logs.

### 下一步 {#diagnostics-next_action}

- Remove probe code from the public tree only after the boot path no longer references it.

### 证据 {#diagnostics-evidence}

- `source`: [The public instructions name the device and keep process history out of this record.](https://github.com/Biaogo/UniXNU-dodge/blob/e9f298d0c6b66a7aa22eca1a3c2852227dfff309/README.md)

</div>
