# UniXNU-Gunyah (community)

Opt-in Qualcomm Gunyah EL2 hardware virtualization stack for UniXNU platforms on Qualcomm Snapdragon SoCs, providing an XNU kernel control plane (`UkeGunyahService`), a macOS direct-call userspace Hypervisor library (`libGunyahHV.dylib`), a VirtIO-MMIO v2 VMM (`uke-vmm`), and a headless SSH Linux launcher (`uke-linux`).

| Repository | Maintainer | Scope |
| --- | --- | --- |
| [UniXNU-Gunyah](https://github.com/TongHuaQWQ/UniXNU-Gunyah) | [TongHuaQWQ](https://github.com/TongHuaQWQ) | Opt-in Qualcomm Gunyah EL2 driver (`kext/`, gated behind boot-arg `gunyah-probe=1`, disabled by default), userspace `libGunyahHV.dylib` (`hv-compat/`), VirtIO-MMIO v2 `virtio-blk` / `virtio-net` VMM (`vmm/`), and reproducible Linux 6.12 / Alpine guest recipes (`guest/`). |

## Design

- **XNU 16 KiB host / 4 KiB guest EL2 control plane (`kext/`)**: Self-contained `UkeGunyahService` IOUserClient + EL2/RM/SCM driver (`UkeGunyahAbi.h`, `Sm7675Scm.h`, `UkeGunyahProbe.cpp`, `UkeGunyahService.cpp`) supporting up to 4 vCPUs (SMP), `MEM_APPEND` up to 512 MiB, multi-doorbell hardware vIRQ injection, and zero-leak teardown (`mask=0x0 last_err=0`).
- **SM7675 retail RM memory model**: Uses exclusive `MEM_LEND` for main guest RAM paired with a dedicated `MEM_SHARE` DMA pool (`restricted-dma-pool`, 512 KiB default) for zero-copy VirtIO rings and buffers.
- **Direct-call userspace Hypervisor library (`hv-compat/libGunyahHV.dylib`)**: Exposes standard ARM64 Hypervisor C APIs (`hv_vm_create`, `hv_vm_map`, `hv_vcpu_create`, `hv_vcpu_run`, `hv_vm_destroy`) plus Gunyah Proxy-VM extensions (`gh_hv_get_caps`, `gh_hv_set_dtb`, `gh_hv_get_shm`, `gh_hv_ring_doorbell`).
- **VirtIO-MMIO v2 storage, networking & headless terminal (`vmm/`)**: `virtio-blk` (persistent ext4, Doorbell SPI 16), `virtio-net` (`utun` + `pfctl` NAT, TX ring depth 32, Doorbell SPI 17), and `uke-linux` headless SSH launcher.

## State

- **Host & CI**: GitHub Actions CI passes Linux ASan/UBSan unit tests (`test_virtio_blk`, `test_virtio_net`, `test_hv_compat` with `-Wall -Wextra -Werror`) and macOS ARM64 native builds (`libGunyahHV.dylib`, `hv_selftest`, `uke-vmm`).
- **Hardware** (Xiaomi Pad 7 `uke`, SM7675, macOS 27.3 `26C5035r`, 16 KiB XNU host, `gunyah-probe=1`, 2026-12-20):
  - `hv_selftest` via `libGunyahHV.dylib`: `magic=0xcafebabe1337c0de`, `msg=Hello from Gunyah EL1!`, `hv_vm_destroy: r=0x0`.
  - Persistent 256 MiB Alpine Linux 6.12 (`root=/dev/vda rw`, 2 vCPUs SMP): 2.03 s boot to headless SSH, cross-reboot ext4 persistence (`errs=0`, `bell_errs=0`), external networking (`ping` 0% loss, `apk update` 25,265 packages), and zero-leak teardown (`mask=0x0 last_err=0`).

## Maintenance

The maintainer owns the repository and its release decisions. UniXNU documentation lists the driver and its state; it does not take over maintenance.
