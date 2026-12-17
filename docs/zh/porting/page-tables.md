# 页表配置

UniXNU 支持两种 CPU 页表模式，同时对外设与 GPU 统一保持 4 KiB SMMU 页表。请按目标 SoC 与 Hypervisor 能力选择配置。

## 默认方案: 16 KiB CPU + 4 KiB GPU 混合页表 {#hybrid-16k}

`sheng` 与现代骁龙 SoC 默认采用 **16 KiB CPU 页表 + 4 KiB GPU/外设 SMMU 页表**:

```ini
CONFIG_XNU_ARM64_16K_PAGES=y
CONFIG_XNU_NATIVE_CS_HASH_CACHE=n
```

核心优势:

- **原生 Apple ABI 对齐**: 原厂 iOS、iPadOS 与 macOS 二进制、dyld 共享缓存、`mmap` 对齐与 CodeDirectory 均采用 16 KiB 页 (`PAGE_SHIFT = 14`)，无需代码签名哈希页大小转换。
- **兼容 4 KiB 外设 SMMU**: Adreno GPU、DPU 显示管线、UFS 与 PCIe 使用 `ArmSmmu4K` 4 KiB 页表 (对齐大块自动提升为 2 MiB 或 64 KiB 连续页映射)，将每个 16 KiB CPU 页拆分为四个连续 4 KiB SMMU 条目。
- **硬件前提**: 所有启用的 CPU 核心需在 `ID_AA64MMFR0_EL1.TGran16` 声明支持 16 KiB 粒度，且 EL2 Hypervisor 允许 16 KiB `TCR_EL1` (`TG0 = 2`, `TG1 = 1`)。

## 可选方案: 4 KiB CPU 页表编译选项 {#option-4k}

如果目标 ARM64 SoC 或 Hypervisor 限制 EL1 仅支持 4 KiB 页表，可在设备 defconfig 中启用 4 KiB CPU 模式:

```ini
CONFIG_XNU_ARM64_16K_PAGES=n
CONFIG_XNU_NATIVE_CS_HASH_CACHE=y
```

该模式基于 `BCM2837` 4 KiB 布局 (`ARM_PGSHIFT = 12`)，由 `CONFIG_XNU_NATIVE_CS_HASH_CACHE=y` 从 16 KiB CodeDirectory 块派生 4 KiB 校验哈希表。详细补丁与验证见 [4 KiB 页表参考](/zh/xnu/four-k-page-tables)。

## 对比

| 项目 | 16 KiB CPU + 4 KiB GPU 混合 (默认) | 4 KiB CPU 可选模式 |
| --- | --- | --- |
| Defconfig 开关 | `CONFIG_XNU_ARM64_16K_PAGES=y`, `CONFIG_XNU_NATIVE_CS_HASH_CACHE=n` | `CONFIG_XNU_ARM64_16K_PAGES=n`, `CONFIG_XNU_NATIVE_CS_HASH_CACHE=y` |
| CPU `PAGE_SIZE` | 16 KiB (`ARM_PGSHIFT = 14`) | 4 KiB (`ARM_PGSHIFT = 12`) |
| GPU / 外设 SMMU | 4 KiB (`ArmSmmu4K`, 含 2 MiB / 64 KiB 映射) | 4 KiB (`ArmSmmu4K`) |
| 代码签名 | 直接校验 16 KiB CodeDirectory | 按需派生 4 KiB 哈希缓存 |
| 适用设备 | `sheng` (SM8550) 及支持 16 KiB 的 SoC | 仅支持 4 KiB CPU 粒度的 SoC 或 Hypervisor |

## 下一步

- [4 KiB 页表参考](/zh/xnu/four-k-page-tables)
- [ArmSmmu4K 工具包](/zh/drivers/arm-smmu4k)
- [平台与内存](/zh/porting/platform)
