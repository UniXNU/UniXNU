# UniXNU-Gunyah（社区驱动）

面向高通骁龙平台 UniXNU 设备的按需启用 Gunyah EL2 硬件虚拟化全栈方案，包含 XNU 内核控制面（`UkeGunyahService`）、macOS 直接调用用户态动态库（`libGunyahHV.dylib`）、VirtIO-MMIO v2 虚拟机监控器（`uke-vmm`）以及免串口原生终端一键启动器（`uke-linux`）。

| 仓库 | 维护者 | 范围 |
| --- | --- | --- |
| [UniXNU-Gunyah](https://github.com/TongHuaQWQ/UniXNU-Gunyah) | [TongHuaQWQ](https://github.com/TongHuaQWQ) | 按需启用的高通 Gunyah EL2 驱动（`kext/`，通过启动参数 `gunyah-probe=1` 开启，默认关闭）、用户态 `libGunyahHV.dylib`（`hv-compat/`）、VirtIO-MMIO v2 `virtio-blk` / `virtio-net` VMM（`vmm/`）以及可复现 Linux 6.12 / Alpine 客户机构建配方（`guest/`）。 |

## 设计要点

- **16 KiB XNU 宿主 / 4 KiB 客户机 EL2 控制面（`kext/`）**：自包含 `UkeGunyahService` IOUserClient 与 EL2/RM/SCM 驱动（`UkeGunyahAbi.h`、`Sm7675Scm.h`、`UkeGunyahProbe.cpp`、`UkeGunyahService.cpp`），支持最多 4 vCPU（SMP）、`MEM_APPEND` 最高 512 MiB 内存、多路硬件 Doorbell 中断注入与零泄漏回收（`mask=0x0 last_err=0`）。
- **SM7675 零售版 RM 内存模型**：主客户机 RAM 使用独占 `MEM_LEND`，并搭配独立的 `MEM_SHARE` 受限 DMA 池（`restricted-dma-pool`，默认 512 KiB）承接全部 VirtIO 队列与数据缓冲。
- **macOS 直接调用用户态动态库（`hv-compat/libGunyahHV.dylib`）**：导出标准 ARM64 Hypervisor C API（`hv_vm_create`、`hv_vm_map`、`hv_vcpu_create`、`hv_vcpu_run`、`hv_vm_destroy`）以及 Gunyah Proxy-VM 扩展接口（`gh_hv_get_caps`、`gh_hv_set_dtb`、`gh_hv_get_shm`、`gh_hv_ring_doorbell`）。
- **VirtIO-MMIO v2 存储、网络与免串口终端（`vmm/`）**：`virtio-blk`（持久化 ext4，Doorbell SPI 16）、`virtio-net`（`utun` + `pfctl` NAT，TX 队列深度 32，Doorbell SPI 17），以及 `uke-linux` 后台静默启动 + 自动免密 SSH 原生终端。

## 当前状态

- **宿主单测与 CI**：GitHub Actions CI 全绿通过 Linux ASan/UBSan 单元测试（`test_virtio_blk`、`test_virtio_net`、`test_hv_compat`，`-Wall -Wextra -Werror`）与 macOS ARM64 原生构建（`libGunyahHV.dylib`、`hv_selftest`、`uke-vmm`）。
- **真机实证**（小米平板 7 `uke`，SM7675，macOS 27.3 `26C5035r`，16 KiB XNU 宿主，`gunyah-probe=1`，2026-12-20）：
  - `libGunyahHV.dylib` 直调自测（`hv_selftest`）：`magic=0xcafebabe1337c0de`、`msg=Hello from Gunyah EL1!`、`hv_vm_destroy: r=0x0`。
  - 256 MiB 持久化 Alpine Linux 6.12（`root=/dev/vda rw`，双核 SMP）：2.03 秒启动至免串口 SSH，跨重启 ext4 读写零错误（`errs=0`、`bell_errs=0`），外网 NAT 与 `apk update`（25,265 个可用包）全通，退出零泄漏（`mask=0x0 last_err=0`）。

## 维护说明

由仓库维护者自主负责版本迭代与发布决策。UniXNU 文档仅登记该驱动及其验证状态，不接管其维护工作。
