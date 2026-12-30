<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg">
    <img alt="UniXNU" src="assets/logo-light.svg" width="200">
  </picture>
</p>

<p align="center">
  <a href="https://unixnu.com"><img alt="Documentation" src="https://img.shields.io/badge/docs-unixnu.com-2A5BD7?logo=readthedocs&logoColor=white"></a>
  <a href="https://t.me/unixnu"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-@unixnu-26A5E4?logo=telegram&logoColor=white"></a>
  <a href="https://qun.qq.com/universal-share/share?ac=1&authKey=Pubz23DOCY76nxjlGuSms2zesk4jRvas4zrXJRYk7omf7CprXbGQigLEI%2BCoYR8D&busi_data=eyJncm91cENvZGUiOiIxMTI2MTE2NzU5IiwidG9rZW4iOiJwSHJsUDN1UnN2Vi8yM210TjJRbzBIcERmcUpyOS9lb0hHVVpadWdvVFdScVpSYUFLT1YzTk5TWC9mN2xWYmtIIiwidWluIjoiMzE1MTEwOTc0MSJ9&data=_cJgr-jX9yJ2-GXwVjRN5FOhDyk5B-HAfIk5LSunbW_XkkmKqNXbpH33wzP93J0p9DI1fbjgBUrUfTVhwDcxjg&svctype=4&tempid=h5_group_info"><img alt="QQ Group" src="https://img.shields.io/badge/QQ%20Group-join-12B7F5?logo=qq&logoColor=white"></a>
  <a href="https://discord.gg/n6qdhfYPnP"><img alt="Discord" src="https://img.shields.io/badge/Discord-join-5865F2?logo=discord&logoColor=white"></a>
  <a href="https://x.com/UniXNU_new"><img alt="X" src="https://img.shields.io/badge/X-@UniXNU__new-000000?logo=x&logoColor=white"></a>
</p>

<p align="center">
  English | <a href="README.zh-CN.md">简体中文</a>
</p>

# UniXNU

Run iOS and macOS on non-Apple ARM64 hardware through UEFI. UniXNU provides the shared build system, OS profiles, XNU patches, UEFI loader, and reusable driver components across SoCs and devices.

- **GPU mainline**: [`Adreno740`](https://github.com/UniXNU/Adreno740) + [`NativeMetal`](https://github.com/UniXNU/NativeMetal) (direct AIR -> NIR -> IR3 -> PM4). Legacy `AdrenoMetal` / `metal2vulkan` is deprecated (`--gpu-backend m2v`).
- **Page tables**: Hybrid **16 KiB CPU + 4 KiB GPU** (`CONFIG_XNU_ARM64_16K_PAGES=y`, default for `sheng`), with optional **4 KiB CPU** support (`CONFIG_XNU_ARM64_16K_PAGES=n`).
- **Documentation**: [unixnu.com](https://unixnu.com) ([Port a device](https://unixnu.com/porting/), [Build and boot](https://unixnu.com/building), [Test touch input](https://unixnu.com/porting/input)).

## Key Repositories

| Repository | Contents |
| --- | --- |
| [UniXNU](https://github.com/UniXNU/UniXNU) | Build tools, component catalog, ARM64 support, OS profiles, documentation |
| [NativeMetal](https://github.com/UniXNU/NativeMetal) | Mainline native Metal to Adreno 740/750 GPU driver |
| [UniXNU-sm8550-common](https://github.com/UniXNU/UniXNU-sm8550-common) | Shared SM8550 platform, DPU 9.0, and IPC/AudioReach kits |
| [UniXNU-sheng](https://github.com/UniXNU/UniXNU-sheng) | Xiaomi Pad 6S Pro (`sheng`) board repository |
| [uefi-sheng](https://github.com/UniXNU/uefi-sheng) | UEFI firmware for Xiaomi Pad 6S Pro |
| [LLM-Docs](https://github.com/UniXNU/LLM-Docs) | Architecture notes, benchmarks, and engineering reports |

Clone with `--recurse-submodules`. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

BSD-2-Clause-Patent. See [LICENSE](LICENSE). The macOS 27 profile builds on kernel and Data seed ideas from [macOS-DroidVM](https://github.com/Droid-VM/macOS-DroidVM).
