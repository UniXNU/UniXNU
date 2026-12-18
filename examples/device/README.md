# Device template

Follow [Port a device](https://unixnu.com/porting/) from input collection through publication. Complete the [driver adaptation checklist](https://unixnu.com/porting/drivers) before selecting board-dependent components.

This template targets the modern UniXNU architecture on SM8550:

- Default OS profile: `ipados-27.0.1-24A446` (with a commented `macos-27.3-26C5035r` desktop override in `board.toml`).
- Hybrid page tables: 16 KiB CPU pages (`[arch] page_size = 16384`, `CONFIG_XNU_ARM64_16K_PAGES=y`) paired with 4 KiB GPU SMMU pages (`ArmSmmu4K`). Optional 4 KiB CPU builds remain available through `configs/example_4k_defconfig` and `--page-size 4k`.
- Mainline graphics and audio: `NativeMetal` (`gpu_backend = "native"`, with `AdrenoMetal` / `--gpu-backend m2v` retained only as a deprecated fallback), `NativeIOA2Audio`, and `AppleKeyStoreState`.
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

## Packaging commands

```sh
scripts/package.sh --dry-run --os 27 --page-size 16k --gpu-backend native
scripts/package.sh --check --os 27
scripts/package.sh --os 27 --page-size 16k --gpu-backend native --uefi ../uefi-example
scripts/package.sh --os macos --page-size 16k --gpu-backend native --uefi ../uefi-example --init-data
```

Pass `--page-size 4k` to build the optional 4 KiB CPU defconfig (`*_4k_defconfig`),
or `--gpu-backend m2v` to fall back to the deprecated `AdrenoMetal` backend.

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
