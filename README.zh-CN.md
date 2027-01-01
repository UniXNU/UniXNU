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
  <a href="https://discord.gg/n6qdhfYPnP"><img alt="Discord" src="https://img.shields.io/badge/Discord-join-5865F2?logo=discord&logoColor=white"></a>
  <a href="https://x.com/UniXNU_new"><img alt="X" src="https://img.shields.io/badge/X-@UniXNU__new-000000?logo=x&logoColor=white"></a>
</p>

**本项目始终免费、自由、开源，遵循 BSD-2-Clause-Patent 协议，且不分发 Apple 或任何厂商的私有二进制与固件。请勿分发或销售包含受版权保护镜像的预编译包。**

<p align="center">
  <a href="README.md">English</a> | 简体中文
</p>

# UniXNU

通过 UEFI 在非 Apple ARM64 硬件上运行 iOS 与 macOS。UniXNU 提供共享构建工具、OS 配置、XNU 补丁、UEFI 启动加载器和跨 SoC/设备可复用驱动组件。

- **GPU 主线**：[`Adreno740`](https://github.com/UniXNU/Adreno740) + [`NativeMetal`](https://github.com/UniXNU/NativeMetal)（直出 AIR -> NIR -> IR3 -> PM4）。旧 `AdrenoMetal` / `metal2vulkan` 已弃用（仅作 `--gpu-backend m2v` 回退）。
- **页表配置**：默认采用 **16 KiB CPU + 4 KiB GPU** 混合页表（`CONFIG_XNU_ARM64_16K_PAGES=y`，`sheng` 默认），同时保留可选 **4 KiB CPU** 编译选项（`CONFIG_XNU_ARM64_16K_PAGES=n`）。
- **文档**：[unixnu.com/zh/](https://unixnu.com/zh/)（[设备移植](https://unixnu.com/zh/porting/)、[构建与启动](https://unixnu.com/zh/building)、[触控输入测试](https://unixnu.com/zh/porting/input)）。

## 核心仓库

| 仓库 | 内容 |
| --- | --- |
| [UniXNU](https://github.com/UniXNU/UniXNU) | 构建工具、组件目录、ARM64 支持、OS 配置与文档站点 |
| [NativeMetal](https://github.com/UniXNU/NativeMetal) | 主线原生 Metal 至 Adreno 740/750 GPU 驱动 |
| [UniXNU-sm8550-common](https://github.com/UniXNU/UniXNU-sm8550-common) | SM8550 公共平台、DPU 9.0 与 IPC/AudioReach 组件 |
| [UniXNU-sheng](https://github.com/UniXNU/UniXNU-sheng) | 小米平板 6S Pro（`sheng`）板级仓库 |
| [uefi-sheng](https://github.com/UniXNU/uefi-sheng) | 小米平板 6S Pro UEFI 固件 |
| [LLM-Docs](https://github.com/UniXNU/LLM-Docs) | 架构文档、性能基准与工程报告 |

请使用 `--recurse-submodules` 克隆。贡献流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

BSD-2-Clause-Patent，详见 [LICENSE](LICENSE)。macOS 27 配置参考了 [macOS-DroidVM](https://github.com/Droid-VM/macOS-DroidVM) 的内核补丁与 Data 种子方案。
