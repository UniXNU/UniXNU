# Meizu 21: UniXNU transition with retained Darwin22 kernel and protected APFS root \(XiaoChen8371\)

[XiaoChen8371/unixnu-meizu21](https://github.com/XiaoChen8371/unixnu-meizu21)

<div v-pre>

UniXNU transition: host menu/protocol verified; retained Darwin22 hardware path; r20 not device-tested.

源记录: [porting.toml](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/porting.toml), `6e644239a9c937ec1ffebe17f171a72cfba7a2ec`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `host-verified` |
| [固件与启动](#firmware) | `host-verified` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `host-verified` |
| [存储与根卷](#storage) | `implemented` |
| [显示](#display) | `host-verified` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `planned` |
| [网络](#network) | `planned` |
| [音频](#audio) | `planned` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `host-verified` |
| [诊断](#diagnostics) | `host-verified` |

## 配置 {#configuration}

`host-verified`

### 硬件与依赖 {#configuration-inputs}

- SM8650, retained iOS16.5/Darwin22.5, source pins in unixnu.lock.

### 配置 {#configuration-configuration}

- Format 2 resolves the custom OS profile; inherited Darwin23 archives are explicitly replaced.

### 操作步骤 {#configuration-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#configuration-findings}

- Format 2 resolves the custom OS profile; inherited Darwin23 archives are explicitly replaced.

### 完成条件 {#configuration-completion}

- Replace retained drivers with ABI-audited native component recipes.

### 当前范围 {#configuration-limits}

- The selected native DarwinBoot source is for review only; stage 1 uses the board protocol adapter.

### 下一步 {#configuration-next_action}

- Replace retained drivers with ABI-audited native component recipes.

### 证据 {#configuration-evidence}

- `host`: [Format 2 resolves the custom OS profile; inherited Darwin23 archives are explicitly replaced.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/configure.log)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## 固件与启动 {#firmware}

`host-verified`

### 硬件与依赖 {#firmware-inputs}

- Exact r19 DEBUG FD; real UniXNU 04573c5; retained loader SHA0be90c00; physical FB E3940000.

### 配置 {#firmware-configuration}

- DEBUG menu and production bridge compile; the bridge fits the existing embedded-loader slot.

### 操作步骤 {#firmware-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#firmware-findings}

- DEBUG menu and production bridge compile; the bridge fits the existing embedded-loader slot.

### 完成条件 {#firmware-completion}

- Confirm menu and kernel handoff on Meizu21 after the owner returns.

### 当前范围 {#firmware-limits}

- No r20 hardware boot. Current original firmware sources diverge from the stable binary.

### 下一步 {#firmware-next_action}

- Confirm menu and kernel handoff on Meizu21 after the owner returns.

### 证据 {#firmware-evidence}

- `host`: [DEBUG menu and production bridge compile; the bridge fits the existing embedded-loader slot.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/packaging-check.json)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## CPU 与中断 {#cpu}

`implemented`

### 硬件与依赖 {#cpu-inputs}

- Retained loader uses GICD17100000/GICR17180000, core shift8, and default cpus=1.

### 配置 {#cpu-configuration}

- CPU/interrupt code is preserved in the independent kernel snapshot; no SMP behavior changed.

### 操作步骤 {#cpu-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#cpu-findings}

- CPU/interrupt code is preserved in the independent kernel snapshot; no SMP behavior changed.

### 完成条件 {#cpu-completion}

- Preserve the working primary-core path while auditing native GIC/timer ABI.

### 当前范围 {#cpu-limits}

- No new native ArmCpu integration or SMP verification.

### 下一步 {#cpu-next_action}

- Preserve the working primary-core path while auditing native GIC/timer ABI.

### 证据 {#cpu-evidence}

- `source`: [CPU/interrupt code is preserved in the independent kernel snapshot; no SMP behavior changed.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/kernel-snapshot.json)

## 内存与 DMA {#memory}

`host-verified`

### 硬件与依赖 {#memory-inputs}

- FD A4000000+400000, payload F0000000+3800000, retained kernel window B0000000..D8000000.

### 配置 {#memory-configuration}

- All firmware file offsets and MemoryMap stay unchanged; bounded parser passes 100000 mutations.

### 操作步骤 {#memory-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#memory-findings}

- All firmware file offsets and MemoryMap stay unchanged; bounded parser passes 100000 mutations.

### 完成条件 {#memory-completion}

- Audit native DarwinBoot placement against 16KiB pages and actual free windows.

### 当前范围 {#memory-limits}

- QEMU does not establish DMA or SMMU behavior on SM8650.

### 下一步 {#memory-next_action}

- Audit native DarwinBoot placement against 16KiB pages and actual free windows.

### 证据 {#memory-evidence}

- `host`: [All firmware file offsets and MemoryMap stay unchanged; bounded parser passes 100000 mutations.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/xnup-r20-test.log)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## 存储与根卷 {#storage}

`implemented`

### 硬件与依赖 {#storage-inputs}

- Existing UFS/APFS root and cryptex occupy protected super; boot\_a must remain intact.

### 配置 {#storage-configuration}

- Packaging carries forward the exact small root ramdisk and meizu\_ufs/root\_apfs arguments.

### 操作步骤 {#storage-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#storage-findings}

- Packaging carries forward the exact small root ramdisk and meizu\_ufs/root\_apfs arguments.

### 完成条件 {#storage-completion}

- After menu validation, confirm existing root still mounts; keep super immutable.

### 当前范围 {#storage-limits}

- No root-image transformation, new partition geometry, userdata recipe or storage hardware test.

### 下一步 {#storage-next_action}

- After menu validation, confirm existing root still mounts; keep super immutable.

### 证据 {#storage-evidence}

- `source`: [Packaging carries forward the exact small root ramdisk and meizu\_ufs/root\_apfs arguments.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/inputs.json)

## 显示 {#display}

`host-verified`

### 硬件与依赖 {#display-inputs}

- Physical 1080x2340, BGRx32, stride4320, framebuffer E3940000.

### 配置 {#display-configuration}

- Real UniXNU renders a portrait menu at this geometry in QEMU; r16 Dock correction is retained.

### 操作步骤 {#display-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#display-findings}

- Real UniXNU renders a portrait menu at this geometry in QEMU; r16 Dock correction is retained.

### 完成条件 {#display-completion}

- Check menu and Dock on the phone without changing memory reservations.

### 当前范围 {#display-limits}

- QEMU validates menu layout, not phone panel presentation, backlight or acceleration.

### 下一步 {#display-next_action}

- Check menu and Dock on the phone without changing memory reservations.

### 证据 {#display-evidence}

- `host`: [Real UniXNU renders a portrait menu at this geometry in QEMU; r16 Dock correction is retained.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/qemu-result.log)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## 输入 {#input}

`implemented`

### 硬件与依赖 {#input-inputs}

- Goodix GPIO48/49/50/51, reset161, IRQ162; raw coordinates10800x23400; TCS0 power path.

### 配置 {#input-configuration}

- Existing persistent quiet touch kernel and libhakios/backboardd bridge are preserved.

### 操作步骤 {#input-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#input-findings}

- Existing persistent quiet touch kernel and libhakios/backboardd bridge are preserved.

### 完成条件 {#input-completion}

- Verify repeated iOS touches after r20 boot before replacing the HID path.

### 当前范围 {#input-limits}

- r20 has not been phone-tested; touch input for the UEFI menu is not implemented.

### 下一步 {#input-next_action}

- Verify repeated iOS touches after r20 boot before replacing the HID path.

### 证据 {#input-evidence}

- `source`: [Existing persistent quiet touch kernel and libhakios/backboardd bridge are preserved.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/kernel-snapshot.json)

## GPU {#gpu}

`planned`

### 硬件与依赖 {#gpu-inputs}

- A750/SM8650; native DT profiles43051400 and43051401; stock Meizu firmware pins preserved locally.

### 配置 {#gpu-configuration}

- GPU probe remains off. Neither A740 rendering nor Ace5 preparation proves A750 rendering here.

### 操作步骤 {#gpu-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#gpu-findings}

- GPU probe remains off. Neither A740 rendering nor Ace5 preparation proves A750 rendering here.

### 完成条件 {#gpu-completion}

- Read real SoC/GPU revision first, then port power and memory ownership before firmware execution.

### 当前范围 {#gpu-limits}

- No Meizu GPU power/SMMU/GMU/HFI/CP submission, frontend ABI or Metal verification.

### 下一步 {#gpu-next_action}

- Read real SoC/GPU revision first, then port power and memory ownership before firmware execution.

### 证据 {#gpu-evidence}

- `source`: [GPU probe remains off. Neither A740 rendering nor Ace5 preparation proves A750 rendering here.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/inputs.json)

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- Native WLAN adaptation and firmware transport are not migrated by the boot manager.

### 配置 {#network-configuration}

- No networking driver from another board is enabled in this transition.

### 操作步骤 {#network-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#network-findings}

- No networking driver from another board is enabled in this transition.

### 完成条件 {#network-completion}

- Inventory Meizu WLAN transport/firmware after the boot/GPU migration stage.

### 当前范围 {#network-limits}

- No working network claim or new radio operation.

### 下一步 {#network-next_action}

- Inventory Meizu WLAN transport/firmware after the boot/GPU migration stage.

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- SM8650 DSP/codec routing requires board-specific firmware and service adaptation.

### 配置 {#audio-configuration}

- Existing code is preserved; no Ace5 audio or modem initialization is imported.

### 操作步骤 {#audio-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#audio-findings}

- Existing code is preserved; no Ace5 audio or modem initialization is imported.

### 完成条件 {#audio-completion}

- Audit actual board audio resources and services before enabling a native driver.

### 当前范围 {#audio-limits}

- No audio playback/capture result.

### 下一步 {#audio-next_action}

- Audit actual board audio resources and services before enabling a native driver.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`implemented`

### 硬件与依赖 {#power-inputs}

- Approved touch rails: ldob9=2960mV, ldob12=1800mV, HPM7; verified TCS0 response masks.

### 配置 {#power-configuration}

- The working touch voltage/ACK/recovery implementation remains in the retained kernel.

### 操作步骤 {#power-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#power-findings}

- The working touch voltage/ACK/recovery implementation remains in the retained kernel.

### 完成条件 {#power-completion}

- Preserve existing touch power behavior; audit GPU resource ownership separately.

### 当前范围 {#power-limits}

- No GPU rail write, new PMIC configuration, battery or suspend migration.

### 下一步 {#power-next_action}

- Preserve existing touch power behavior; audit GPU resource ownership separately.

### 证据 {#power-evidence}

- `source`: [The working touch voltage/ACK/recovery implementation remains in the retained kernel.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/kernel-snapshot.json)

## 镜像组装 {#packaging}

`host-verified`

### 硬件与依赖 {#packaging-inputs}

- Pinned complete r19 image, exact legacy loader, current linked kernel, stock DTB, DEBUG menu.

### 配置 {#packaging-configuration}

- Repacked image is unpacked and compared; kernel/root/cmdline/shim/DTB remain exact.

### 操作步骤 {#packaging-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#packaging-findings}

- Repacked image is unpacked and compared; kernel/root/cmdline/shim/DTB remain exact.

### 完成条件 {#packaging-completion}

- Device-test r20 boot\_b while retaining the complete r16 rollback.

### 当前范围 {#packaging-limits}

- r20 unflashed; native UniXNU userdata, generic payload and bootshim recipes are not used.

### 下一步 {#packaging-next_action}

- Device-test r20 boot\_b while retaining the complete r16 rollback.

### 证据 {#packaging-evidence}

- `host`: [Repacked image is unpacked and compared; kernel/root/cmdline/shim/DTB remain exact.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/packaging-check.json)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

## 诊断 {#diagnostics}

`host-verified`

组件: `DarwinBoot`.

### 硬件与依赖 {#diagnostics-inputs}

- Logs include production DEBUG builds, bounded-parser sanitizers and QEMU menu/protocol receiver.

### 配置 {#diagnostics-configuration}

- The QEMU receiver exits before any phone kernel or hardware operation. Sources and image pins are recorded.

### 操作步骤 {#diagnostics-procedure}

- Run scripts/package.sh --check, then scripts/package.sh; inspect the referenced evidence.

### 开发经验 {#diagnostics-findings}

- The QEMU receiver exits before any phone kernel or hardware operation. Sources and image pins are recorded.

### 完成条件 {#diagnostics-completion}

- Record the first phone menu/kernel/desktop checkpoint with image SHA after the owner returns.

### 当前范围 {#diagnostics-limits}

- Host evidence must not be labelled hardware verification; native DarwinBoot ABI is still incompatible.

### 下一步 {#diagnostics-next_action}

- Record the first phone menu/kernel/desktop checkpoint with image SHA after the owner returns.

### 证据 {#diagnostics-evidence}

- `host`: [The QEMU receiver exits before any phone kernel or hardware operation. Sources and image pins are recorded.](https://github.com/XiaoChen8371/unixnu-meizu21/blob/6e644239a9c937ec1ffebe17f171a72cfba7a2ec/evidence/qemu-result.log)
  Command: <code>bash scripts/package.sh</code>. Revision: `63f39b92ede3d30c53f8317d5607bb2ceb099342`.

</div>
