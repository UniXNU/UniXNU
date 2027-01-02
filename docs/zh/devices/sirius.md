# 小米 8 SE（sirius）

[57UU/UniXNU-sirius](https://github.com/57UU/UniXNU-sirius)

<div v-pre>

Xiaomi Mi 8 SE boots XNU 23.6.0 and iPadOS 17.7.11 through U-Boot UEFI with persistent eMMC Data. All eight cores use 16 KiB pages. Adreno 616 uses 4 KiB GPU pages and NativeMetal ABI 2 for the phone UI. Networking, audio and suspend remain unfinished.

源记录: [porting.toml](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/porting.toml), `15300949db418c6512724b5c5e06ed7395011dfc`.

本页按设备记录自动生成。

| 部分 | 状态 |
| --- | --- |
| [配置](#configuration) | `device-verified` |
| [固件与启动](#firmware) | `device-verified` |
| [CPU 与中断](#cpu) | `device-verified` |
| [内存与 DMA](#memory) | `device-verified` |
| [存储与根卷](#storage) | `device-verified` |
| [显示](#display) | `device-verified` |
| [输入](#input) | `device-verified` |
| [GPU](#gpu) | `device-verified` |
| [网络](#network) | `planned` |
| [音频](#audio) | `planned` |
| [电源](#power) | `device-verified` |
| [镜像组装](#packaging) | `device-verified` |
| [诊断](#diagnostics) | `device-verified` |
| [boot-chain](#boot-chain) | `device-verified` |

## 配置 {#configuration}

`device-verified`

组件: `ArmDTPlatform`, `DarwinBoot`.

### 硬件与依赖 {#configuration-inputs}

- Xiaomi Mi 8 SE with SDM710, 6 GiB of DRAM and eMMC. The SoC feed owns GIC-500, the 19.2 MHz counter and PSCI over SMC.
- The iPad7,1 21H461 profile supplies the IPSW identity, prelink roots, slide, early initializer and original trust modules.

### 配置 {#configuration-configuration}

- Format 2 resolves ARM64, SDM710, iPadOS and the device in that order. Keep patches/xnu/series last. The default CPU page size is 16384.
- The presentation identity is iPhone13,2 with a D53g phone layout. The system volumes and prelink remain on the iPad7,1 profile.

### 操作步骤 {#configuration-procedure}

- Run scripts/prepare-unixnu.sh to clone or check the sibling 57UU/UniXNU checkout. Select sirius\_defconfig, fetch sources and inspect ./unixnu status --json and ./unixnu tree.

### 开发经验 {#configuration-findings}

- Kernel, Data seed and porting checks use 57UU/UniXNU at 3d137320318c3076cc20d27df4c1a98587b519f0. The fork already includes the component catalog and packager changes.
- Profile lists replace inherited values. A selected component must reach the archive list or have a named embedding recipe. The Adreno6xx build is embedded in build-sirius-gpu.py.
- The launchd mount phases require a boot-set identity under /chosen. Preserve the Data UUID and both read-only SHNGROOT windows on updates.

### 完成条件 {#configuration-completion}

- The selected layers resolve to the expected pins and the finished image starts the eight-core system, applications and graphics service.

### 当前范围 {#configuration-limits}

- These partition bounds, PMIC configuration and volume identities are specific to the reference phone.

### 下一步 {#configuration-next_action}

- After changing a source pin, inspect the patch order, archive list, ADT, trust modules and Data UUID before deploying.

### 证据 {#configuration-evidence}

- `device`: [The 21H461 image reached launchd, SpringBoard and backboardd with eight CPUs, 28 read-only application views and the selected phone canvas.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Board overrides, geometry, resources and component ownership.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/board.toml)

## 固件与启动 {#firmware}

`device-verified`

组件: `DarwinBoot`.

### 硬件与依赖 {#firmware-inputs}

- The pinned U-Boot provides GOP, eMMC, EFI services and a FAT volume on vendor. The framework supplies UniXNU.efi.

### 配置 {#firmware-configuration}

- The payload loader selects Payloads/DarwinBoot.efi through EFI/UniXNU/unixnu.toml. Boot files and the automatic boot marker live on the same volume.

### 操作步骤 {#firmware-procedure}

- Verify the completed FAT image, reboot with the normal boot environment and inspect the XNU memory window and first GPU copy.

### 开发经验 {#firmware-findings}

- The build verifies the GMU, SQE and ZAP files against their pinned digests before embedding them. See proprietary-files.txt for firmware provenance.
- DarwinBoot prepares only the SGIs before ExitBootServices. ArmCpu unmasks INTID 19 after it has a handler.
- The firmware reports free runs and the merged UEFI map under /chosen. Physical placement can change across builds.

### 完成条件 {#firmware-completion}

- The marker selects the EFI entry, DarwinBoot loads the kernel and sidecars, and XNU publishes its memory and display geometry.

### 当前范围 {#firmware-limits}

- This device uses the U-Boot finalizer. The standard UEFI firmware builders for other devices do not generate its boot partition.

### 下一步 {#firmware-next_action}

- Check the GIC mask, GOP stride and final memory map after changing either EFI binary.

### 证据 {#firmware-evidence}

- `device`: [An unattended reboot reached XNU, reported the 0xaa000000-byte window and presented the 1170 by 2532 surface through GOP.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Firmware URLs, SHA-256 digests and the source of each system module.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/proprietary-files.txt)
- `source`: [Firmware memory and interrupt handoff.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/drivers/DarwinBoot/DarwinBootPkg/Driver/DarwinBoot.c)

## CPU 与中断 {#cpu}

`device-verified`

组件: `ArmCpu`.

### 硬件与依赖 {#cpu-inputs}

- Six Kryo 360 efficiency cores and two performance cores use Affinity1 0 through 7. GICD is at 0x17a00000 and GICR at 0x17a60000.

### 配置 {#cpu-configuration}

- ArmCpu claims the eight CPU nodes with sheng-smp=1, cpus=8, armcpu-self-ipi=1 and armcpu-timer-intid=19. Enable the native architectural timer and PAN.

### 操作步骤 {#cpu-procedure}

- Capture SIRIUS core for each MPIDR. Check CurrentEL, ID\_AA64MMFR0\_EL1 and TG0/TG1 on all eight cores against the active 16 KiB configuration.

### 开发经验 {#cpu-findings}

- The virtual timer is PPI 3, INTID 19. The BCM local interrupt route is absent. The board keeps GIC affinity routing enabled.
- The six little cores report MMFR0 0x101122 and the other two report 0x101124. All advertise TGran16=1. EL1 uses TG0/TG1 2/1 for 16 KiB pages.
- The native PAN configuration is required for copyin and copyout across exception entry and context switches.

### 完成条件 {#cpu-completion}

- All eight CPUs report matching page settings and the kernel reaches a working user space with the board timer.

### 当前范围 {#cpu-limits}

- The records confirm active cores and granules. Timer and IPI latency per core remain unmeasured.

### 下一步 {#cpu-next_action}

- Collect independent interrupt counts on each cluster when changing interrupt or idle handling.

### 证据 {#cpu-evidence}

- `device`: [Cores 0 through 7 reported EL1, TGran16=1, TCR 0x226519a519 and TG0/TG1 2/1. The launchd checkpoint confirmed 16384-byte pages.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.

## 内存与 DMA {#memory}

`device-verified`

组件: `ArmDTPlatform`.

### 硬件与依赖 {#memory-inputs}

- The DTS describes 0x17d6c0000 bytes starting at 0x80000000. The panel lives at 0x9c000000. DarwinBoot chooses one available contiguous window.
- SDCC1 ADMA2 needs 32-bit DMA buffers. The GPU uses 4 KiB pages in its own SMMU.

### 配置 {#memory-configuration}

- The 16 KiB XNU 10063 configuration uses 39-bit virtual addresses and 32 MiB bootstrap blocks. The active package and image checks require this CPU page size.
- Keep the kernel page size separate from GPU descriptors. Check DWC3 DMA alignment and width. Leave the application SMMU stream registers as configured by firmware.

### 操作步骤 {#memory-procedure}

- Check NEMMC window and SIRIUS startup against kernel.json. Exercise the cross-page client command test, eMMC and USB transfers before interactive rendering.

### 开发经验 {#memory-findings}

- Before reusing an intermediate user page table, invalidate the full range covered by its descriptor. Keep ordinary leaf invalidations local to the affected pages.
- The 0xaa000000-byte allocation crosses 4 GiB, so the eMMC transport explicitly bounds its bounce buffer. The GPU subdivides each CPU page into four SMMU pages.

### 完成条件 {#memory-completion}

- The native kernel executes applications, performs DMA and switches GPU address spaces without translation stalls.

### 当前范围 {#memory-limits}

- XNU owns about 2.66 GiB. The upper physical ranges and firmware allocations need a separate memory-handoff study.

### 下一步 {#memory-next_action}

- Recheck free UEFI runs and reserved ranges before increasing the owned window. Stress page-table reuse after XNU upgrades.

### 证据 {#memory-evidence}

- `device`: [XNU reported 16384-byte pages, DWC3 allocated 0x4000 bytes, the GPU reported 4096-byte descriptors and the two-page client command verified successfully.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.

## 存储与根卷 {#storage}

`device-verified`

### 硬件与依赖 {#storage-inputs}

- SDCC1 controls the eMMC. The GPT places vendor at LBA 11010048 and userdata at 17301504 through 122142686, in 512-byte sectors.
- The original 21H461 kernelcache supplies IOStorageFamily imports. SHNGROOT describes the two read-only OS images.

### 配置 {#storage-configuration}

- NativeEmmc uses a 256-block ADMA2 transfer limit. Preserve tuned HS200 at 100 MHz and 8-bit width only after checking the handoff, GPT and multiblock reads.
- The Data container begins at LBA 35627008 for this image. sirius-data-write=1 enables its 16777216 sectors. The transport checks the request against that window and the outer partition.

### 操作步骤 {#storage-procedure}

- Check storage bindings against the selected OS prelink. Verify the eMMC handoff, window lengths, clean mount flags, fsck result and orderly unmount in a timed test.

### 开发经验 {#storage-findings}

- Keep the transport lock through the final copy to prevent concurrent reads from swapping blocks. Poll card status after writes and flush the card cache.
- OS is 17303552+11870275 sectors and SystemOS is 29175808+6451200. The APFS device number varies with enumeration. Use volume identity to match Data.
- The 16 KiB kernel validates original code-signature slots. In the normal boot, the eMMC read counter advanced by 31084544 bytes between launchd and fsck.

### 完成条件 {#storage-completion}

- The existing Data volume mounts read-write, both system windows remain read-only and fsck exits successfully.

### 当前范围 {#storage-limits}

- The geometry is image-specific. A fresh seed changes the APFS UUID and cannot serve as a routine update. The development SystemOS mount uses the existing owner-root policy.

### 下一步 {#storage-next_action}

- Confirm clean unmount and matching volume identity before recovery tests. Re-derive IOStorageFamily imports on an OS change.

### 证据 {#storage-evidence}

- `device`: [The normal image retained tuned 100 MHz HS200, validated the GPT, mounted the existing clean Data container and completed fsck with status 0.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [The timed build unmounted Data and completed the system unmount sequence.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-long-run.log)

## 显示 {#display}

`device-verified`

组件: `GopFramebuffer`.

### 硬件与依赖 {#display-inputs}

- The handoff GOP is 1080 by 2240 with a 4320-byte row stride. UIKit uses the phone identity and the original CollectionsPoster resources.

### 配置 {#display-configuration}

- Use 390 by 844 points at 3x, with a 15-point corner radius and a split status bar. Keep panel coordinates native. The A616 scales the 1170 by 2532 canvas.
- GopFramebuffer coordinates the producing IOSurface fence and its own presentation fence. A work-loop timer checks pending producers and supplies the 60 Hz compositor tick.

### 操作步骤 {#display-procedure}

- Compare the full panel self-test to the source, preview the physical cutout and check frame grids while entering App Library and leaving Settings. Compare fb copies to GPU frames.

### 开发经验 {#display-findings}

- Use the device corner radius independently of the iPhone point geometry. The phone wallpaper collection needs an index and decoded assets from the pinned 21H461 image.
- The display queue acquires a read only after outstanding producers finish and retires the swap after copying. The scheduler gives a waiting display priority at the next submission boundary.

### 完成条件 {#display-completion}

- The status bar fits around the panel cutout, App Library retains its background and sampled frames match the hardware output within the scaling tolerance.

### 当前范围 {#display-limits}

- The driver can fall back to CPU copies. Compositor ticks do not measure physical vblank. App Library and large blur transitions still have long frame intervals.

### 下一步 {#display-next_action}

- Measure the physical panel timing and correlate producer waits with slow frames before changing render policy.

### 证据 {#display-evidence}

- `device`: [The normal build scaled the phone canvas to 1080 by 2240 and recorded 5199 GPU frames for 5199 copies at the final capture checkpoint.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Enter and leave App Library with no out-of-tolerance samples.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-panels.log)
- `source`: [Full-screen scale and Settings exit samples.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-bringup.log)

## 输入 {#input}

`device-verified`

组件: `ShengHidInput`, `ShengNovatekTouch`, `QcomGeniSpi`.

### 硬件与依赖 {#input-inputs}

- The ST FTS521 is at I2C address 0x49 on QUP1 SE1 at 0x0a84000. The interrupt uses GPIO125 and reset uses GPIO99.

### 配置 {#input-configuration}

- Use sirius-touch=1, sirius-touch-hid=1, touch-hid=1 and dk=0. ShengHidInput brings catalog dependencies on ShengNovatekTouch and QcomGeniSpi. The physical transport here is the board I2C driver.

### 操作步骤 {#input-procedure}

- Check the chip ID, combined HID publication and IOHIDEventDriver match. Perform physical swipes and compare down and up counts with the continuing presentation counter.

### 开发经验 {#input-findings}

- The combined keyboard and touch collection is handled by the kernel event driver. The controller uses native coordinates across the full panel.
- The installed image accepts physical touch input and has no gesture generator.

### 完成条件 {#input-completion}

- The physical panel reports contact and release and drives scrolling, page changes and application transitions.

### 当前范围 {#input-limits}

- The ADT describes power and volume buttons. Physical button handling, multi-touch edge cases and wake gestures require additional testing.

### 下一步 {#input-next_action}

- Check contact continuity during simultaneous touches near every edge and after display power transitions.

### 证据 {#input-evidence}

- `device`: [FTS521 identification and IOHIDEventDriver publication succeeded. The normal startup trace recorded 77 physical down and 77 up events in 260 seconds.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.

## GPU {#gpu}

`device-verified`

组件: `Adreno6xx`, `AdrenoPM4`, `AdrenoFirmware`, `ArmSmmu4K`.

### 硬件与依赖 {#gpu-inputs}

- The A616 reports chip ID 0x06010500. Its dedicated SMMU is at 0x05040000. Power CX before accessing it. Use board firmware for the GMU, SQE and authenticated A615-family ZAP.
- NativeMetal and the Gen6 patches are pinned by scripts/metal/native-inputs.toml. Mesa provides the static compiler libraries. The kernel consumes the pinned Adreno6xx source with an SDM710 patch.

### 配置 {#gpu-configuration}

- sirius-gpu=4 with sirius-metal=2 selects the native driver and ABI 2. Mode 3 selects the A2D display path. NativeMetal ABI 2 is the only supported Metal package.
- Use HFI v1, gfx.lvl at 0x30050 and a 430 MHz request. SID 5 uses CB1 for the GMU. SID 0 uses CB0 for GPU address spaces. GPU mappings and access manifests use 4096-byte units.

### 操作步骤 {#gpu-procedure}

- Run scripts/test-sirius-native-metal.sh. Check graphics.json and the two pinned hashes. Run a pre-mount test, then use a timed build for GPU primary, NativeMetal and presentation counters.
- Measure completed swaps with time requests and inspect separate grid requests. Wait for the queue to drain before comparing submitted and retired.

### 开发经验 {#gpu-findings}

- CPU pages can cover multiple GPU mappings. Maintain the imported IOSurface cache before submission and after a completed write. Release references only after completion. Incomplete manifests take the conservative path.
- A616 uses 32 VSC pipes, 512 KiB GMEM with a 16 KiB reserve and 32 by 32 alignment. The instrumented GMEM run reached 29944 nested buffers. System-memory rendering gave lower median Settings scroll and exit times.
- The native module directly emits PM4. Its ten dynamic imports are system libraries. It has no runtime dependency on metal2vulkan, the Vulkan loader or Turnip.

### 完成条件 {#gpu-completion}

- The CP writes its fence, the client crosses a page boundary and actual Metal draws retire with matching hardware frame counts and no faults.

### 当前范围 {#gpu-limits}

- This is a tested compositor and application subset. Some sandboxed processes receive an access denial. Measure can trap after requesting its device. Camera and AR remain unavailable.

### 下一步 {#gpu-next_action}

- Profile long frames and validate more shader, synchronization and application workloads while preserving client access checks.

### 证据 {#gpu-evidence}

- `device`: [The installation verified ABI 2, the two-page client command, the separate mount and 5593 completed render submissions out of 5593 at the final checkpoint.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Same-kernel comparison including PM4 draw, nested execution, ranges, retries, presentation and frame intervals.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-metal.log)
- `source`: [Hardware fences, full-panel test, application exit and the Measure failure.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-bringup.log)
- `source`: [Content-pinned user-space sources and Gen6 patch set.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/scripts/metal/native-inputs.toml)

## 网络 {#network}

`planned`

### 硬件与依赖 {#network-inputs}

- The reference radio and board firmware still need an inventory.

### 配置 {#network-configuration}

- The current profile selects no network device.

### 操作步骤 {#network-procedure}

- Match the vendor hardware tree and firmware inventory before probing a transport.

### 开发经验 {#network-findings}

- The development service selection also limits networking daemons. Maps has no live network content.

### 完成条件 {#network-completion}

- Verify association, traffic and recovery on each enabled interface.

### 当前范围 {#network-limits}

- Neither working wireless networking nor cellular service is claimed.

### 下一步 {#network-next_action}

- Identify the WCN device and transport from the vendor tree.

### 证据 {#network-evidence}

按下一步操作收集证据。

## 音频 {#audio}

`planned`

### 硬件与依赖 {#audio-inputs}

- The codec, DSP, routing and firmware on this unit still need an inventory.

### 配置 {#audio-configuration}

- The current profile selects no audio component.

### 操作步骤 {#audio-procedure}

- Trace the vendor routes and power dependencies before testing playback.

### 开发经验 {#audio-findings}

- The current display and Metal changes do not provide a sound path.

### 完成条件 {#audio-completion}

- Exercise playback and capture for each implemented route.

### 当前范围 {#audio-limits}

- No route has been verified.

### 下一步 {#audio-next_action}

- Identify the codec and DSP dependencies.

### 证据 {#audio-evidence}

按下一步操作收集证据。

## 电源 {#power}

`device-verified`

组件: `AppleKeyStoreState`.

### 硬件与依赖 {#power-inputs}

- PSCI supports reset and CPU start. PM660 exposes the fuel gauge, USB power and RTC through SPMI. The clusters use Qualcomm cpufreq-hw.

### 配置 {#power-configuration}

- Keep sleep-disabled=1. Use sirius-power=2 for the power source and sirius-cpufreq=1 for the highest non-boost requests. Set rtc0 only after checking the individual unit.

### 操作步骤 {#power-procedure}

- Verify IOPMPowerSource registration and observe voltage, temperature and USB state across the boot. Test a normal shutdown separately from suspend.

### 开发经验 {#power-findings}

- The clock driver checks both cluster domains again after secondary startup. A clock vote and an effective rate are different measurements.
- The development AppleKeyStoreState service answers state queries. It stores no keys and offers no hardware-backed protection.

### 完成条件 {#power-completion}

- The power source registers, reports changing readings and survives an orderly reset.

### 当前范围 {#power-limits}

- Suspend, button behavior, charge calibration and dynamic clock policy remain open. This development device cannot provide secure key storage.

### 下一步 {#power-next_action}

- Compare gauge readings with independent measurements before introducing power policy or suspend.

### 证据 {#power-evidence}

- `device`: [PM660 published IOPMPowerSource with a 100 unit maximum and reported USB present and battery measurements during the normal boot.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Thermal and load samples with an orderly APFS close and reset.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-long-run.log)

## 镜像组装 {#packaging}

`device-verified`

组件: `XnuPrelink`.

### 硬件与依赖 {#packaging-inputs}

- UniXNU Format 2 supplies the 21H461 OS profile, XnuPrelink, the shared scripts/package.sh template and EFI build inputs. The release uses the Sirius U-Boot packager.
- The original IPSW supplies StaticTrustCache and Cryptex1,SystemTrustCache. The selected graphics plugin must be signed and paired with its exact trust bundle and addon.

### 配置 {#packaging-configuration}

- Use scripts/xnu-container.sh release --os 17 and select --gpu-backend native with the matching arguments and assets in docs/build.zh-CN.md.
- The package fixes arch.page\_size at 16384 and selects the native backend. Preserve the kernel, boot, payload and manifest as one set.

### 操作步骤 {#packaging-procedure}

- Verify the template against UniXNU, run the host tests and use scripts/flash-sirius.py --work W without --apply for offline checks. Compare page\_size, command line, kernel and payload hashes with the intended release.

### 开发经验 {#packaging-findings}

- Framework integration lives in 57UU/UniXNU. The device preparation step checks existing copies without applying patches or switching branches.
- The release container mounts both checkouts at their host paths. The packager installs the EFI binaries, ADT, signed resources and boot marker. Verify the CPU page size in kernel.json.
- The prelink recipe can derive storage bindings from the OS profile before the first kernel output exists. The final verifier rejects mixed driver and trust files and test-only arguments in normal images.

### 完成条件 {#packaging-completion}

- The manifest validates offline and the selected kernel, boot image and payload pass the on-device startup checkpoints.

### 当前范围 {#packaging-limits}

- The build requires an owner-provided IPSW, SDK and matching toolchain. Boot image and FAT metadata can change across builds. Compare the signed inputs and recorded outputs individually.

### 下一步 {#packaging-next_action}

- Check the dry run and validate the complete 16 KiB package after any toolchain or profile change.

### 证据 {#packaging-evidence}

- `device`: [The 52068352-byte prelinked kernel booted with 16 KiB CPU pages and the paired native graphics assets. The manifest and release evidence identify all three images.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Tested preparation, packaging, validation and deployment commands.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/build.zh-CN.md)

## 诊断 {#diagnostics}

`device-verified`

### 硬件与依赖 {#diagnostics-inputs}

- DWC3 exports a CDC-ACM stream. The kernel adds process exec and exit events, eMMC read counters, page size, per-core translations and independent render and presentation counters.

### 配置 {#diagnostics-configuration}

- Use sirius\_usb=2 and sirius-spawn-log=1. Pixel and interval requests require a separate timed test with sirius-shot=1. Keep input fixtures and temporary performance probes out of normal builds.

### 操作步骤 {#diagnostics-procedure}

- Use distinct log files for each USB interval of at most 280 seconds. Check continuity with the kernel timestamps. The ring may replay earlier output when the host reconnects.
- Correlate a process exit with the shutdown marker and the last completed GPU work. For startup use differences of the 19.2 MHz counter and the eMMC byte counter.

### 开发经验 {#diagnostics-findings}

- The first host column records arrival time and restarts with each capture. Use the 19.2 MHz kernel counter for launchd to fsck measurements. The normal boot took 0.856 seconds over this interval.
- The normal build reports render totals. Timed builds add command types and access ranges. Timing requests read only completion timestamps. Separate grid requests sample the source and output with a channel tolerance of four for scaled frames.
- The first-boot migration remains skipped. Read-only views and verified file-ID lookup expose the staged system bundles. The development watchdog and stackshot limitations remain in force.

### 完成条件 {#diagnostics-completion}

- Trace a normal deployment to user-space graphics and distinguish failures from clean exits and test shutdown.

### 当前范围 {#diagnostics-limits}

- Some launch services and widgets still fail or consume substantial CPU. The USB log can drop bytes. A capture is evidence only for its observation window.

### 下一步 {#diagnostics-next_action}

- Compare widget startup against the process timeline and repeat transition measurements on the same image before revising scheduling.

### 证据 {#diagnostics-evidence}

- `device`: [Two 260-second captures after reboot showed normal exits of Settings and Magnifier, a subsequent Settings launch and no panic, GPU error or exit of SpringBoard or backboardd.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Timed shutdown and background CPU warnings.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-long-run.log)
- `source`: [Sample counts and pixel checks in both directions of the App Library transition.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-panels.log)

## boot-chain {#boot-chain}

`device-verified`

组件: `DarwinBoot`.

### 硬件与依赖 {#boot-chain-inputs}

- ABL starts the pinned 57UU U-Boot on boot. U-Boot provides the UEFI interface to the 256 MiB FAT payload on vendor p80. The EFI loader then invokes DarwinBoot.

### 配置 {#boot-chain-configuration}

- The normal environment honors explicit BCB requests, checks /EFI/UniXNU/BOOTUNIXNU on mmc 0:50, then uses the existing fallback path. The development environment waits for USB.

### 操作步骤 {#boot-chain-procedure}

- Build the development and normal loaders from the pinned submodule. Verify the DTB and intended mode offline. Confirm the serial, product, loader, SHNGROOT and GPT layout.
- Use direct flash. The development loader checks the vendor data in four 64 MiB reads and checks the complete normal boot image before rebooting. Do not download and launch a temporary boot image.

### 开发经验 {#boot-chain-findings}

- The assembled tree selects UniXNU/package for BOOTAA64.EFI and the board driver for DarwinBoot.efi. The payload report records the hashes of both programs.
- mmc 0:50 is p80 in hexadecimal. The USB gadget maps boot\_a and vendor\_a to the unslotted partitions. A failed optional super probe does not describe the subsequent flash or CRC result.
- The regular environment leaves no pending BCB request when starting XNU. A development payload can resume from installed media after verification.

### 完成条件 {#boot-chain-completion}

- A full reset through the normal U-Boot starts the installed XNU image without host intervention. CRCs match every written extent.

### 当前范围 {#boot-chain-limits}

- These checks require the Sirius development gadget. A copy of boot and vendor cannot restore the user data partition.

### 下一步 {#boot-chain-next_action}

- Recheck both environments and recovery access after each change to U-Boot or the partition layout.

### 证据 {#boot-chain-evidence}

- `device`: [Four vendor readbacks and one boot readback matched the host. Reboot succeeded and the first GOP copy arrived at 64.0 seconds of the normal capture.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/docs/evidence/sirius-20270102-release.log)
  Command: <code>python3 scripts/capture-usb-console.py --quiet --wait 90 --duration 260 --output out/boot.usb --timeline out/boot.timeline</code>. Revision: `3a5bde9fa25a385f558f66ecef20122365cae262`.
- `source`: [Boot selection, partition aliases and read-only layout probes.](https://github.com/57UU/UniXNU-sirius/blob/15300949db418c6512724b5c5e06ed7395011dfc/uboot/unixnu-sirius.env)

</div>
