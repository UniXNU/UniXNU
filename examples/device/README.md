# Device template

Follow [Port a device](https://unixnu.com/porting/) from input collection through publication. Complete the [driver adaptation checklist](https://unixnu.com/porting/drivers) before selecting board-dependent components.

This template mirrors the modern UniXNU architecture (aligned with `UniXNU-sheng`) on SM8550:

- Default OS profile: `ipados-27.0.1-24A446` (with a commented `macos-27.3-26C5035r` desktop override in `board.toml`).
- Boot image header v4: `[bootimg.image]` sets `header_version = 4`, `embed_ramdisk_in_kernel = true`, and `ramdisk_compression = "uefi-chunks"`.
- Hybrid page tables: 16 KiB CPU pages (`[arch] page_size = 16384`, `CONFIG_XNU_ARM64_16K_PAGES=y`, `CONFIG_XNU_NATIVE_CS_HASH_CACHE=n`) paired with 4 KiB GPU SMMU pages (`ArmSmmu4K`). Optional 4 KiB CPU builds remain available through `configs/example_4k_defconfig` and `--page-size 4k`.
- Mainline graphics and audio: `NativeMetal` (`gpu_backend = "native"`, with `AdrenoMetal` / `--gpu-backend m2v` retained only as a deprecated fallback), `fb-bgra=1` / `fb-gpu=1` / `dpu-scanout=2`, `NativeIOA2Audio`, and `AppleKeyStoreState`.
- Optional components documented in `board.toml`: `QcomIris` (hardware video decode/encode), `QcomSdx70Baseband` (Snapdragon X70 cellular modem), and `apple_auth_compat = true` (Apple ID / Anisette / FairPlay compatibility).

Complete the hardware inputs before building.

1. Copy this directory to `UniXNU-<device>` and read `AGENTS.md`.
2. Set the board name, description, firmware paths, and component selection in `board.toml`. Add the shared `UniXNURamDiskDxe` and filesystem dependencies to the firmware DSC and FDF using the [firmware integration guide](https://unixnu.com/porting/uefi-firmware#required-integration).
3. Pin a reviewed SoC commit in `feeds.toml`.
4. Rename `configs/example_defconfig` (and optional `configs/example_4k_defconfig`) and `dts/board.dts` for the board, then update `kernel.defconfig`, `[package.defconfig]`, and `device_tree.source`. Fill in the DTS model, compatible values, memory map, CPU topology, and peripherals.
5. Pin the official firmware archive in `board.toml` `[firmware.image]` and list the extracted inputs and SHA-256 hashes in `proprietary-files.txt`; extracted firmware lives in no repository.
6. Set partition geometry and payload runtime inputs from the device's records.
7. Match the identity in `porting.toml` to `board.toml`. Cover every selected component and transitive dependency, with board-specific ownership paths, findings, and completion criteria.
8. Enable the template CI workflows (`.github/workflows/package.yml` and `.github/workflows/porting-record.yml`) and require the `Porting record` check on the official device branch.
9. Set `example = false`, inspect the resolved build command with `scripts/package.sh --dry-run`, then run `scripts/package.sh --check --os <profile>` and fix what it reports. Commit the generated `unixnu.lock`; keep local overrides in the ignored `local.toml`.
10. Complete the shared [repository checklist](https://unixnu.com/porting/device-repository#completion), build and record results, then follow [publication](https://unixnu.com/porting/device-repository#publish). Add the **`unixnu` GitHub topic** and verify it appears in the repository topics.

The zero memory range and `REQUIRED_` values identify inputs to complete.
`patches/xnu/series` lists board patches in application order. `package/` contains
board packaging. Shared resources come from the selected SoC and component sources.

- [Device repository](https://unixnu.com/porting/device-repository)
- [Device tree](https://unixnu.com/porting/device-tree)
- [Component catalog](https://unixnu.com/reference/components)
- [Migration](https://unixnu.com/porting/migration)

## Zero-Config CI and Packaging

> [!WARNING]
> **Default Account & Password**: When `UNIXNU_LAB_PASSWORD` is not set in GitHub Secrets, CI creates the local administrator account `unixnu` with the public default password **`password`**, skips Setup Assistant (OOBE when `skip_setup = true`), and enables auto-login. **Change this password immediately after your first login.**

Forking and running `.github/workflows/package.yml` works **with zero required secrets**:

- `unique_chip_id` (optional input / `UNIXNU_UNIQUE_CHIP_ID` secret): defaults to public `00000001` in both CI and `scripts/package.sh`. On macOS 27.3, enable `aks-data-identity=2` so each device generates and persists a unique AKS identity in `/private/var/.unixnu-aks-identity-v1` on first boot. Set the input or secret to assign a device-specific platform seed.
- `data_size_gib` (optional input / `UNIXNU_DATA_GIB`): overrides `[payload.runtime] data_gib` when creating a new installation Data seed. Cached seeds (`data-seed-v3-...`) are preserved across runs for the same seed/OS/page-size key.
- `init_data` (default `true`): creates a new installation Data seed automatically when no cached seed exists, and preserves the cached seed on subsequent runs.
- `header_version = 4` with `embed_ramdisk_in_kernel = true`: emits Android boot header v4 images with the `UNXNFAT1` payload embedded in the kernel image.
- Remove `--skip-extract` in `.github/workflows/package.yml` once `scripts/extract-files.py` and `proprietary-files.txt` `@fetch` entries are configured.

## Packaging commands

```sh
scripts/package.sh --dry-run --os 27 --page-size 16k --gpu-backend native
scripts/package.sh --check --os 27
scripts/package.sh --os 27 --page-size 16k --gpu-backend native --uefi ../uefi-example
scripts/package.sh --os macos --page-size 16k --gpu-backend native --uefi ../uefi-example --init-data

# Custom Data volume size and optional platform seed
UNIXNU_DATA_GIB=128 UNIXNU_UNIQUE_CHIP_ID=<8 hex digits> scripts/package.sh --os macos --init-data --uefi ../uefi-example
```

Pass `--page-size 4k` to build the optional 4 KiB CPU defconfig (`*_4k_defconfig`),
or `--gpu-backend m2v` to fall back to the deprecated `AdrenoMetal` backend.

## Flashing

1. Prepare the device partitions following the [dual-system partition guide](https://unixnu.com/porting/dual-system-partition).
2. Download the `images-<os>-<page_size>` artifact from GitHub Actions (or use local outputs under `<UniXNU>/out/<device>/<os_profile>/<config>/`).
3. Reboot into fastboot mode and test-boot or flash the v4 image:

```sh
# Temporary test boot without modifying the boot partition
fastboot boot boot.img

# Or flash to your active boot slot (replace boot_a with boot_b if needed)
fastboot flash boot_a boot.img
```

4. On first boot (macOS with `skip_setup = true` and `aks-data-identity=2`), Setup Assistant is skipped, auto-login enters `unixnu` (default password `password`), and a unique AKS identity is persisted on disk. Change the account password immediately after login.

## Porting record

`porting.toml` is the shared maintainer and agent record. Publish it with
`board.toml` and the `unixnu` topic. The central catalog workflow pins the
source and generates both language editions twice daily. Put board driver
submodules in this device repository. See the [record guide](https://unixnu.com/porting/records)
and [UFS guide](https://unixnu.com/porting/ufs).

```sh
python3 scripts/porting-record.py check --device ../UniXNU-example
```

Run this command from the `UniXNU` checkout.

## Local builds and boot diagnosis

Copy `unixnu.example.toml` to `unixnu.local.toml` in the main `UniXNU` checkout and fill
in device inputs using the [configuration reference](https://unixnu.com/reference/configuration#local-build-inputs).
Read [boot arguments](https://unixnu.com/xnu/boot-arguments#apply-arguments)
before changing the command line. Rebuild the payload and boot image after
argument changes. Use the [green-bar diagnosis](https://unixnu.com/guide/debugging#green-bar)
for stalls at loader handoff. Record the last confirmed stage and relevant logs.
