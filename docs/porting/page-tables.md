# Page tables

UniXNU supports two CPU page-table configurations while keeping 4 KiB SMMU tables for non-Apple hardware peripherals. Choose the mode that matches your SoC and hypervisor.

## Default: 16 KiB CPU + 4 KiB GPU hybrid {#hybrid-16k}

The default configuration for `sheng` and modern Snapdragon SoCs uses **16 KiB CPU page tables** paired with **4 KiB GPU and peripheral SMMU page tables**:

```ini
CONFIG_XNU_ARM64_16K_PAGES=y
CONFIG_XNU_NATIVE_CS_HASH_CACHE=n
```

Why this is the default:

- **Native Apple ABI match**: Stock iOS, iPadOS, and macOS binaries, dyld shared caches, `mmap` alignments, and CodeDirectory hashes all use 16 KiB pages (`PAGE_SHIFT = 14`). Running the CPU at 16 KiB eliminates userspace page-size translation and avoids building derived 4 KiB code-signing hash tables.
- **4 KiB peripheral SMMU compatibility**: Qualcomm Adreno GPUs, DPU display pipes, UFS, and PCIe endpoints use ARM SMMUv2/MMU-500 hardware contexts that operate on 4 KiB granules. `ArmSmmu4K` programs 4 KiB stage-1 and stage-2 page tables (with 2 MiB block and 64 KiB contiguous entries where aligned), translating each 16 KiB CPU page into four contiguous 4 KiB SMMU descriptors.
- **Lower memory overhead**: Disabling `CONFIG_XNU_NATIVE_CS_HASH_CACHE` removes the read-only derived hash tables that a 4 KiB kernel must allocate for every verified binary.
- **Hardware prerequisite**: Every enabled CPU core must advertise 16 KiB stage-1 granule support in `ID_AA64MMFR0_EL1.TGran16`, and the EL2 hypervisor must allow 16 KiB `TCR_EL1` granules (`TG0 = 2`, `TG1 = 1`).

## Optional: 4 KiB CPU page tables {#option-4k}

For ARM64 SoCs whose CPUs lack 16 KiB granule support or whose hypervisor restricts EL1 to 4 KiB stage-1 translation, enable the 4 KiB CPU compile option in the device defconfig:

```ini
CONFIG_XNU_ARM64_16K_PAGES=n
CONFIG_XNU_NATIVE_CS_HASH_CACHE=y
```

With this option:

- XNU builds against the `BCM2837` 4 KiB granule layout (`ARM_PGSHIFT = 12`, `TCR_EL1` `TG0 = 0`, `TG1 = 2`).
- `CONFIG_XNU_NATIVE_CS_HASH_CACHE=y` enables `native-4k-signature-hash-cache`, which verifies each 16 KiB CodeDirectory block and derives 4 KiB page digests for `cs_validate_page`.
- Userspace commpage fields, `vm_shared_region`, and `mach_loader` run with 4 KiB alignment.

See [4 KiB page tables](/xnu/four-k-page-tables) for the full patch set, bootstrap table budget, and QEMU verification checks for the 4 KiB CPU option.

## Comparison

| Property | 16 KiB CPU + 4 KiB GPU hybrid (Default) | 4 KiB CPU option |
| --- | --- | --- |
| Defconfig flags | `CONFIG_XNU_ARM64_16K_PAGES=y`, `CONFIG_XNU_NATIVE_CS_HASH_CACHE=n` | `CONFIG_XNU_ARM64_16K_PAGES=n`, `CONFIG_XNU_NATIVE_CS_HASH_CACHE=y` |
| CPU `PAGE_SIZE` | 16 KiB (`ARM_PGSHIFT = 14`) | 4 KiB (`ARM_PGSHIFT = 12`) |
| GPU / peripheral SMMU | 4 KiB via `ArmSmmu4K` (plus 2 MiB / 64 KiB mappings) | 4 KiB via `ArmSmmu4K` |
| Code signing | Direct 16 KiB CodeDirectory validation | Derived 4 KiB hash cache per verified binary |
| Target devices | `sheng` (SM8550) and 16 KiB-capable ARM64 SoCs | SoCs or hypervisors restricted to 4 KiB CPU granules |
| Metal stack | `NativeMetal` (16 KiB CPU + 4 KiB GPU) | `NativeMetal` (4 KiB CPU + 4 KiB GPU) |

## Driver rules across both modes

1. Never hardcode `4096` or `16384` for CPU memory: always use `PAGE_SIZE`, `PAGE_SHIFT`, `ARM_PGBYTES`, and `ARM_PGSHIFT`.
2. Keep peripheral SMMU mappings explicitly on 4 KiB boundaries (`ArmSmmu4K` 4 KiB leaf pages, 64 KiB contiguous blocks, or 2 MiB section blocks) regardless of CPU page size.
3. For DPU scanout and GPU imports on a 16 KiB CPU kernel, pass sub-page offsets cleanly and verify alignment in `ShengUfs` / `ArmSmmu4K` (16K-safe DPU SMMU mapping).
4. When signing custom userspace binaries or addons for packaging, match the target profile's code-signing page size (see [Device packaging script](/porting/packaging)).

## Next steps

- [4 KiB page tables reference](/xnu/four-k-page-tables)
- [ArmSmmu4K kit](/drivers/arm-smmu4k)
- [Platform and memory](/porting/platform)
