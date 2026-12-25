# Xiaomi Pad 6 Pro（liuqin）：Fly116 移植记录 —— 已归档、由后续项目接续（2026-12-25）

[Fly116/UniXNU-liuqin](https://github.com/Fly116/UniXNU-liuqin)

小米平板 6 Pro（liuqin / SM8475）的 UniXNU 移植记录。本仓库**已归档**（2026-11-25 停摆），仅作为诊断档案保留，**不是当前最佳 liuqin 移植**。下方记录最初是 iPadOS 17.7.11（21H461）Sheng 路线的 bring-up，后切换为 **pong 栈的 iPadOS 18.7.10（22H374）**（document97@fe0e8d79 + V..ac 累积变体）。

## 归档时（2026-11-25）的最终验证状态

UEFI → DarwinBoot → XNU → UFS 传输（`transport ready LUN=0 block=4096 blocks=30491648`）→ GPT/SHNGROOT →
OS/SystemOS/Data 三卷 APFS 挂载 → `/pong/init` → `execve(/sbin/launchd.ios)`（PID 1 已进入用户态）→ 触摸 ready
（NT36532 固件）。阻塞：dyld 加载共享缓存时 `fcntl(F_ADDFILESIGS)` 返回 **85（EBADEXEC）**。

块级定位：dyld 主缓存（557,056 B）只有 **block 32（off 0x80000，最后一个 16 KiB code 块）** 校验失败；内核读到的字节在 11 GB 镜像中任何位置都搜不到；Apple 原版该块 head 为 `lib/libchannel.d`、尾部全 0；ditto 复制原版后逐字节相同（无损）。剩余假说为 UFS 尾块小 I/O 丢失（单块重读镜像 `boot-ai4-reread.img` 未实测）。完整记录见仓库 `docs/status-2026-11-25.md`。

## 当前 liuqin 移植（请改用这些）

| 仓库 | 系统 | 状态（2026-12-25） |
| --- | --- | --- |
| [document97/UniXNU-liuqin](https://github.com/document97/UniXNU-liuqin)（`liuqin` 分支） | iPadOS 18.7.10 / 22H374 | 已进 SpringBoard 桌面；Adreno 730 Metal、Wi-Fi WPA2/DHCP、USB-CDC 控制台、2.8K 键盘。音频（CS35L41）与蓝牙未完成。8+128 CSOT 基线。 |
| [jcs66/UniXNU-liuqin-ipados27](https://github.com/jcs66/UniXNU-liuqin-ipados27) | iPadOS 27.0.1 / 24A446 | 当前最完整：4×CS35L41 四扬声器 + WCD938x 麦克风、Wi-Fi、蓝牙、M2/M3 深睡、SLPI 传感器、自动旋转。默认 8+256。 |
| [menglilongxia/UniXNU-liuqin-ipados27](https://github.com/menglilongxia/UniXNU-liuqin-ipados27) | iPadOS 27.0.1 / 24A446 | 同线 12+512：~9.37 GiB 内存、Wi-Fi 5 866Mbps、音频、蓝牙、GPU DCVS。 |
| [verssionhack/UniXNU-liuqin](https://github.com/verssionhack/UniXNU-liuqin) | macOS 27.3 / 26C5035r | 已进 macOS 桌面（WindowServer/Dock/Finder），Adreno 730 Metal、120/144Hz 触控。音频、相机、电池 UI、睡眠未开始。 |

## 本移植留下的已验证结论

- 运行时 boot args 来自 payload FAT 的 `EFI/UniXNU/unixnu.toml`（`args = "..."`），不是 `board.toml` / ADT。
- CI 变体补丁必须以 `0001-*.patch` 命名；字母开头的文件会被静默跳过。
- pong 栈的 miniAMFI 无条件放行签名；85 不是 AMFI/CS 参数问题。
- 本平台（早期 Sheng 路线）`IOSleep()` 永不返回，等待需忙等+让出。
- 非苹果平台不初始化 `IOMapper`；自建 DMA 缓冲替代 `prepare()` 永不返回的 wired 描述符。
- IOStorageFamily 的 prelink 绝对符号漏了 board slide（`-0x1000000`）——已修复。
- `IOService::registerService()` 会静默丢弃没有 registry 路径的服务；改为挂到 platform expert。

归档资产：Release `v145-2026-11-23`（12 个 boot 镜像、9 个内核、UEFI FD、`unixnu.toml`、布局文件）与
`v149-2026-11-25`（v146–v149 + ah/ai/ai3/ai4 诊断镜像），以及网盘
<https://pan.baidu.com/s/1V1Gv6C-8MRO38GmQN9lOoQ?pwd=13r6>（提取码 13r6；11.3 GB userdata、变体树、payload）。
