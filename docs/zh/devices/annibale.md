# REDMI K90 \(annibale, SM8750, Adreno 830\) UniXNU bring-up targeting iOS 27.2.1 \(24B156\); repository scaffold, not bootable yet

[AnnibaleK90-RunIOS/UniXNU-annibale](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale)

<div v-pre>

REDMI K90 \(annibale, SM8750, Adreno 830\) UniXNU port. A-slot Android and B-slot UniXNU share a 256 GiB unixnu partition; the B-slot boot chain reaches the iOS lock screen, while locking leaves the device unresponsive and remains unresolved.

源记录: [porting.toml](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/porting.toml), `0d04d91cf91fb0d59093d6d5cd49141cfca93323`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `implemented` |
| [固件与启动](#firmware) | `implemented` |
| [CPU 与中断](#cpu) | `implemented` |
| [内存与 DMA](#memory) | `implemented` |
| [存储与根卷](#storage) | `device-verified` |
| [显示](#display) | `implemented` |
| [输入](#input) | `implemented` |
| [GPU](#gpu) | `implemented` |
| [网络](#network) | `planned` |
| [音频](#audio) | `planned` |
| [电源](#power) | `implemented` |
| [镜像组装](#packaging) | `implemented` |
| [诊断](#diagnostics) | `implemented` |

## 配置 {#configuration}

`implemented`

组件: `SoftwareAES`, `AppleKeyStoreState`, `AnnibalePlatform`, `AnnibaleSMC`.

### 硬件与依赖 {#configuration-inputs}

- Use iOS 27.2.1 \(24B156\) iPhone18,2/V54AP as the OS target.
- Keep K90 on 4 KiB CPU stage-1 page tables and the 24B156 reviewed prelink map.

### 配置 {#configuration-configuration}

- board.toml selects the K90 board components and points \[userdata\] at the unixnu GPT entry \(LBA 61514496..128623359\).
- The device repository is the K90 port under the AnnibaleK90-RunIOS organization.

### 操作步骤 {#configuration-procedure}

- Run ./unixnu defconfig annibale\_defconfig -D ../UniXNU-annibale, then build via the nextmoe-build cloud session.

### 开发经验 {#configuration-findings}

- 2027-01-01: the AnnibalePlatform/AnnibaleSMC and migrated HackiOS driver sources are selected from the device tree; remaining bring-up values are recorded in the component areas.
- The repository now records the 256 GiB unixnu layout and the B-slot deployment path instead of the earlier HackiOS darwin layout.

### 完成条件 {#configuration-completion}

- The defconfig, board and component catalog resolve consistently and the cloud build produces the current deployment images.

### 当前范围 {#configuration-limits}

- The lock-screen responsiveness issue is a runtime problem tracked by the display and firmware areas.

### 下一步 {#configuration-next_action}

- Update the machine-readable porting record after each validated bring-up round.

### 证据 {#configuration-evidence}

- `source`: [Current K90 build, sealing, flashing and rollback procedure.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)

## 固件与启动 {#firmware}

`implemented`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- K90 boot\_b is 96 MiB; the UEFI, payload and AVB footer must fit that partition.
- Use the uefi-annibale fork as the UEFI base.

### 配置 {#firmware-configuration}

- The boot image is built with header version 4, UEFI-chunks payload, nonzero os\_version and a 96 MiB AVB hash footer.

### 操作步骤 {#firmware-procedure}

- Rebuild kernel, package, firmware and payload in nextmoe-build, seal boot.img with avbtool and flash boot\_b after matching the B-slot chain.

### 开发经验 {#firmware-findings}

- 2027-01-01: K90 ABL rejected a zero boot OS version and an unsealed boot\_b; the deployment uses os\_version 15.0.0 with a valid AVB footer.
- 2027-01-01: the B slot reaches the iOS lock screen after vbmeta\_b verification is disabled; Locking leaves the device without USB and is unresolved.
- The A slot Android remains the rollback target and has not been overwritten.

### 完成条件 {#firmware-completion}

- The firmware and sealed boot image boot from B and can be rolled back to A.

### 当前范围 {#firmware-limits}

- Firmware reaches the lock screen but does not survive locking yet.

### 下一步 {#firmware-next_action}

- Capture UEFI/kernel crash evidence for the lock-screen hang.

### 证据 {#firmware-evidence}

- `source`: [Boot sealing and B-slot flashing procedure with deployed hashes.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)

## CPU 与中断 {#cpu}

`implemented`

组件: `ArmDTPlatform`, `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- SM8750 eight-core topology and the 4 KiB stage-1 page-table constraint.

### 配置 {#cpu-configuration}

- The board defconfig keeps the 4K CPU configuration and the SM8750 CPU/timer nodes.

### 操作步骤 {#cpu-procedure}

- Build kernel and boot image; verify the SMP path through the iOS lock screen.

### 开发经验 {#cpu-findings}

- 2027-01-01: the current kernel boots through CPU bring-up to the iOS lock screen.
- The lock-screen loss of responsiveness is not yet attributed to CPU bring-up.

### 完成条件 {#cpu-completion}

- All enabled CPUs enter the kernel and interrupt/timer handling remains stable.

### 当前范围 {#cpu-limits}

- Long-running stability is not verified.

### 下一步 {#cpu-next_action}

- Collect a fresh kernel log during the lock-screen failure.

### 证据 {#cpu-evidence}

- `source`: [Bring-up log and validated boot path.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## 内存与 DMA {#memory}

`implemented`

### 硬件与依赖 {#memory-inputs}

- K90 16 GB memory map and DarwinBoot owned-memory window.

### 配置 {#memory-configuration}

- board.toml keeps the 2 GiB DarwinBoot window and the SM8750 memory reservations.

### 操作步骤 {#memory-procedure}

- Build and boot the current image; compare the UEFI memory map with the DarwinBoot allocation.

### 开发经验 {#memory-findings}

- 2027-01-01: the current image reaches the iOS lock screen with the configured memory window.
- Residual memory pressure or resource exhaustion after locking remains unproven.

### 完成条件 {#memory-completion}

- Allocations remain within the reserved ranges and no boot-time exhaustion is observed.

### 当前范围 {#memory-limits}

- Not verified under long interactive use.

### 下一步 {#memory-next_action}

- Check panic/crash resources if the lock-screen hang repeats.

### 证据 {#memory-evidence}

- `source`: [Memory-window and boot-result history.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## 存储与根卷 {#storage}

`device-verified`

组件: `RamBlock`, `VirtioMmioBlock`, `VerifiedRoot`.

### 硬件与依赖 {#storage-inputs}

- K90 UFS LUN 0 GPT layout and the 256 GiB unixnu partition.
- SHNGROOT root image, 2 GiB development Data seed and B-slot boot chain.

### 配置 {#storage-configuration}

- board.toml \[userdata\] selects unixnu at LBA 61514496..128623359; NativeUfs and build-native-ufs use unixnu.

### 操作步骤 {#storage-procedure}

- Build root image, flash unixnu, flash boot\_b, set\_active b and verify Android A can be restored.

### 开发经验 {#storage-findings}

- 2027-01-01: 256 GiB unixnu was carved from Android userdata; Android A returned with 221 GiB /data and the verify command passed.
- 2027-01-01: the root image is 16,904,093,696 bytes and was flashed to unixnu; the 2 GiB Data seed is in the payload.
- B-slot boot reaches the iOS lock screen; the lock-screen hang is a runtime issue rather than a partition error.

### 完成条件 {#storage-completion}

- The unixnu partition, root image and Android userdata boundaries match the plan and survive reboot.

### 当前范围 {#storage-limits}

- The Data seed remains 2 GiB; growing it to fill the partition requires a macOS host.
- Long-running storage writes are not verified.

### 下一步 {#storage-next_action}

- Optionally grow the Data seed on macOS after the lock-screen issue is fixed.

### 证据 {#storage-evidence}

- `source`: [Complete K90 build, sealing, flashing and rollback procedure with recorded hashes.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)
- `device`: [256 GiB unixnu visible; Android A returned with 221 GiB /data and root after reboot; partition verify passed.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)
  Command: <code>python3 scripts/unixnu-partition.py verify --plan out/unixnu-partition/256-plan/plan.json --serial $ANDROID_SERIAL</code>. Revision: `9e9dd2a3f4da27e6ca1265fd1ca59c76a03e0540`.

## 显示 {#display}

`implemented`

组件: `AnnibalePanel`.

### 硬件与依赖 {#display-inputs}

- K90 panel, DSI, DPU and backlight path from the HackiOS port.
- Display presentation and backlight validation under UniXNU.

### 配置 {#display-configuration}

- AnnibalePanel is built into the kernel and selected by board.toml.

### 操作步骤 {#display-procedure}

- Boot B slot and observe the UEFI menu and iOS lock-screen presentation.

### 开发经验 {#display-findings}

- 2027-01-01: the current B-slot image reaches and displays the iOS lock screen.
- After locking, the device stops responding; display validity beyond the lock-screen frame is not established.

### 完成条件 {#display-completion}

- The panel shows correct frames and user interaction remains responsive after lock/unlock.

### 当前范围 {#display-limits}

- Lock-screen hang is unresolved.

### 下一步 {#display-next_action}

- Correlate the lock-screen event with the display and GPU logs.

### 证据 {#display-evidence}

- `source`: [Display bring-up and device-observed lock-screen result.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## 输入 {#input}

`implemented`

组件: `AnnibaleInput`.

### 硬件与依赖 {#input-inputs}

- K90 Goodix touch, SPMI PMIC buttons and HID event path.

### 配置 {#input-configuration}

- AnnibaleInput is built and selected; input=1 is retained in the board build.

### 操作步骤 {#input-procedure}

- Verify HID publication on a normal B-slot boot and exercise touch/buttons.

### 开发经验 {#input-findings}

- 2027-01-01: the input component is part of the current kernel image.
- Interactive validation is still blocked by the device becoming unresponsive after locking.

### 完成条件 {#input-completion}

- Touch and buttons produce stable HID reports through lock and unlock.

### 当前范围 {#input-limits}

- No full interactive regression after the lock-screen hang.

### 下一步 {#input-next_action}

- Capture HID logs during the first failing lock-screen transition.

### 证据 {#input-evidence}

- `source`: [Input bring-up and HID publication log.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## GPU {#gpu}

`implemented`

组件: `Adreno830`.

### 硬件与依赖 {#gpu-inputs}

- Adreno 830 GPU, GMU, SMMU and firmware path.
- NativeMetal A830 resource contract.

### 配置 {#gpu-configuration}

- Adreno830 is selected by board.toml; NativeMetal's A830 resource constants are in the organization mainline.

### 操作步骤 {#gpu-procedure}

- Boot the current image and inspect GPU publication and lock-screen behavior.

### 开发经验 {#gpu-findings}

- 2027-01-01: the A830 component is linked into the deployed kernel and the image reaches the iOS lock screen.
- NativeMetal A830 contract constants were added on its organization mainline; full A830 rendering is not verified.
- The lock-screen hang remains unresolved and may involve display/GPU state.

### 完成条件 {#gpu-completion}

- GPU submissions, fences and a known render complete without losing device responsiveness.

### 当前范围 {#gpu-limits}

- Full A830 rendering and post-lock stability are unverified.

### 下一步 {#gpu-next_action}

- Compare GPU and display state at lock time using the next capture round.

### 证据 {#gpu-evidence}

- `source`: [GPU bring-up records and current boot limitation.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- K90 Wi-Fi, Bluetooth and cellular baseband from the HackiOS port.

### 配置 {#network-configuration}

- No network component is selected in the current UniXNU deployment.

### 操作步骤 {#network-procedure}

- Bring up network after the lock-screen runtime issue is resolved.

### 开发经验 {#network-findings}

- 2027-01-01: network is not yet part of the current deployment; only the boot-to-lock-screen path has been exercised.

### 完成条件 {#network-completion}

- Wireless and cellular paths are validated on UniXNU.

### 当前范围 {#network-limits}

- Not started in UniXNU.

### 下一步 {#network-next_action}

- Map the K90 wireless and modem drivers to UniXNU components.

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- K90 ADSP and speaker/earpiece/microphone routing from the HackiOS port.

### 配置 {#audio-configuration}

- No audio component is selected in the current UniXNU deployment.

### 操作步骤 {#audio-procedure}

- Verify playback and capture after the core runtime is stable.

### 开发经验 {#audio-findings}

- 2027-01-01: audio is not yet verified under the current UniXNU image.

### 完成条件 {#audio-completion}

- Playback and capture routes work through the selected audio components.

### 当前范围 {#audio-limits}

- Not started in UniXNU.

### 下一步 {#audio-next_action}

- Port the K90 audio routing and codec components.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`implemented`

组件: `AnnibaleBattery`, `AnnibaleBatteryCore`, `AnnibaleSMC`.

### 硬件与依赖 {#power-inputs}

- K90 PMIC, RPMh rails, battery, charging and thermal data.

### 配置 {#power-configuration}

- AnnibaleBattery, AnnibaleBatteryCore and AnnibaleSMC are linked in the current kernel build.

### 操作步骤 {#power-procedure}

- Observe battery and power services during B-slot boot.

### 开发经验 {#power-findings}

- 2027-01-01: the power components are included in the deployed image; battery and charging behavior is not independently validated.
- The lock-screen hang is not attributed to power management.

### 完成条件 {#power-completion}

- Battery readings and power rails match device observations across reboot and sleep.

### 当前范围 {#power-limits}

- Not validated after locking.

### 下一步 {#power-next_action}

- Collect battery/power service logs around lock and wake.

### 证据 {#power-evidence}

- `source`: [Power component integration history.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-driver-migration.md)

## 镜像组装 {#packaging}

`implemented`

组件: `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- Kernel prelink closure, payload volume budget \(boot\_b 96 MiB\), Data seed and boot image format.

### 配置 {#packaging-configuration}

- scripts/package.sh is the unmodified UniXNU device script; board.toml sets header v4, embedded ramdisk and uefi-chunks compression.

### 操作步骤 {#packaging-procedure}

- Use the nextmoe-build cloud session for kernel/package/firmware/payload/boot; build userdata-root.img locally; seal boot\_b with avbtool.

### 开发经验 {#packaging-findings}

- 2027-01-01: cloud builds produced the kernel, package, UEFI firmware, payload and boot image used for the K90 deployment.
- 2027-01-01: boot\_b is sealed to 100,663,296 bytes with a valid AVB footer and nonzero OS version; the pre-release XnuPrelink symbols are on the K90 branch.
- The root image is 16,904,093,696 bytes and is kept outside git.

### 完成条件 {#packaging-completion}

- All deployment artifacts build from the recorded revisions and fit their target partitions.

### 当前范围 {#packaging-limits}

- Runtime lock-screen hang remains a post-packaging issue.

### 下一步 {#packaging-next_action}

- Keep the build inputs and hashes synchronized with the deployment documentation.

### 证据 {#packaging-evidence}

- `source`: [Cloud-build, image-sealing and flash commands with hashes.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)

## 诊断 {#diagnostics}

`implemented`

### 硬件与依赖 {#diagnostics-inputs}

- UEFI panic/crash logs, fastboot logs and device-side boot observations.

### 配置 {#diagnostics-configuration}

- The deployment and migration docs carry the reproducible commands and known hashes.

### 操作步骤 {#diagnostics-procedure}

- Use serial/fastboot logs and the A-slot fallback path; never overwrite boot\_a.

### 开发经验 {#diagnostics-findings}

- 2027-01-01: A-slot rollback was used after the B-slot lock-screen hang and Android booted normally.
- 2027-01-01: B-slot boot reaches the iOS lock screen; post-lock logs are not yet captured.

### 完成条件 {#diagnostics-completion}

- Every claimed milestone has a reproducible command, source revision and accessible result.

### 当前范围 {#diagnostics-limits}

- Post-lock diagnosis is still open.

### 下一步 {#diagnostics-next_action}

- Capture the UEFI/kernel crash ring during the next B-slot lock-screen failure.

### 证据 {#diagnostics-evidence}

- `source`: [Deployment verification and rollback procedure.](https://github.com/AnnibaleK90-RunIOS/UniXNU-annibale/blob/0d04d91cf91fb0d59093d6d5cd49141cfca93323/docs/unixnu-install.md)

</div>
