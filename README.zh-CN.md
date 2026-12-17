<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/logo-light.svg">
    <img alt="UniXNU" src="assets/logo-light.svg" width="200">
  </picture>
</p>

<p align="center">
  <a href="https://unixnu.com"><img alt="文档" src="https://img.shields.io/badge/docs-unixnu.com-2A5BD7?logo=readthedocs&logoColor=white"></a>
  <a href="https://t.me/unixnu"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-@unixnu-26A5E4?logo=telegram&logoColor=white"></a>
  <a href="https://qun.qq.com/universal-share/share?ac=1&authKey=Pubz23DOCY76nxjlGuSms2zesk4jRvas4zrXJRYk7omf7CprXbGQigLEI%2BCoYR8D&busi_data=eyJncm91cENvZGUiOiIxMTI2MTE2NzU5IiwidG9rZW4iOiJwSHJsUDN1UnN2Vi8yM210TjJRbzBIcERmcUpyOS9lb0hHVVpadWdvVFdScVpSYUFLT1YzTk5TWC9mN2xWYmtIIiwidWluIjoiMzE1MTEwOTc0MSJ9&data=_cJgr-jX9yJ2-GXwVjRN5FOhDyk5B-HAfIk5LSunbW_XkkmKqNXbpH33wzP93J0p9DI1fbjgBUrUfTVhwDcxjg&svctype=4&tempid=h5_group_info"><img alt="QQ 群" src="https://img.shields.io/badge/QQ%20Group-join-12B7F5?logo=qq&logoColor=white"></a>
  <a href="https://x.com/UniXNU_new"><img alt="X" src="https://img.shields.io/badge/X-@UniXNU__new-000000?logo=x&logoColor=white"></a>
</p>

**本项目始终免费、自由、开源，遵循 BSD-2-Clause-Patent 协议，且不分发 Apple 或任何厂商的私有二进制与固件。请勿分发或销售包含受版权保护镜像的预编译包。**

<p align="center">
  <a href="README.md">English</a> | 简体中文
</p>

# UniXNU

> **迁移通知：** 请按[迁移指南](https://unixnu.com/zh/porting/migration)更新设备仓库，接入共享 SoC 支持并统一组件名称。

一个独立项目，通过 UEFI 在非 Apple ARM64 硬件上运行 iOS 与 macOS。UniXNU 类似 OpenCore，是通用的 UEFI 环境和驱动加载系统：通过统一的 UEFI 层加载设备所需的驱动并启动系统。

UniXNU 为不同 SoC 和设备的移植提供共享构建工具、ARM64 支持、OS 配置和可复用组件。SoC 仓库提供公共平台支持，设备仓库提供板级配置和硬件集成。

**最新进展：** `Adreno740` 与 [`NativeMetal`](https://github.com/UniXNU/NativeMetal) 实现 SM8550 / Adreno 740 原生直出 Metal GPU 加速（原 `AdrenoMetal` / `metal2vulkan` + Turnip 路线仅保留为已弃用的回退选项 `--gpu-backend m2v`）。详见 [Adreno 740 驱动文档](https://unixnu.com/zh/drivers/adreno740)。

UniXNU 支持 **16 KiB CPU + 4 KiB GPU** 混合页大小配置（`CONFIG_XNU_ARM64_16K_PAGES=y`），并保留可选的 **4 KiB CPU** 编译基线（`CONFIG_XNU_ARM64_16K_PAGES=n`），自动向 `XnuPrelink` 与用户态 `codesign` 传递对应页大小。

文档：[unixnu.com](https://unixnu.com/zh/)。从[移植设备](https://unixnu.com/zh/porting/)或[构建与启动](https://unixnu.com/zh/building)开始。

## 仓库

| 仓库 | 内容 |
| --- | --- |
| [UniXNU](https://github.com/UniXNU/UniXNU) | 构建工具、组件目录、ARM64 支持、OS 配置、UEFI package、文档 |
| [UniXNU-sm8550-common](https://github.com/UniXNU/UniXNU-sm8550-common) | SM8550 共享支持 |
| [UniXNU-sheng](https://github.com/UniXNU/UniXNU-sheng) | 小米平板 6S Pro |
| [uefi-sheng](https://github.com/UniXNU/uefi-sheng) | 小米平板 6S Pro 的 UEFI 固件 |

克隆时使用 `--recurse-submodules`。

## 参与贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。

macOS 27 配置的内核补丁（union 根卷、4K/16K 内核上的代码签名页、24 MHz 时基、实时与 mmap 修正、禁止执行）和 Data 种子里的账户设置参考了由 UniXNU 引导的 [macOS-DroidVM](https://github.com/Droid-VM/macOS-DroidVM)。

## 许可证

BSD-2-Clause-Patent，见 [LICENSE](LICENSE)。
