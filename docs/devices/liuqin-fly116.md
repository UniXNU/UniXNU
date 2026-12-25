# Xiaomi Pad 6 Pro \(liuqin\): Fly116 port record — archived, superseded \(2026-12-25\)

[Fly116/UniXNU-liuqin](https://github.com/Fly116/UniXNU-liuqin)

UniXNU port record for the Xiaomi Pad 6 Pro \(liuqin / SM8475\). This repository is **archived** (paused 2026-11-25);
it is kept as a diagnostic record, **not** as the current best liuqin port. The path below was first an iPadOS 17.7.11
\(21H461\) Sheng-based bring-up, then switched to the **pong stack on iPadOS 18.7.10 \(22H374\)** (document97@fe0e8d79 + V..ac cumulative variants).

## Final verified state at archive (2026-11-25)

UEFI → DarwinBoot → XNU → UFS transport (`transport ready LUN=0 block=4096 blocks=30491648`) → GPT/SHNGROOT →
OS/SystemOS/Data APFS mounts → `/pong/init` → `execve(/sbin/launchd.ios)` \(PID 1 entered userland\) → touch ready
\(NT36532 firmware\). Blocker: dyld loading the shared cache fails `fcntl(F_ADDFILESIGS)` with **85 \(EBADEXEC\)**.

Block-level diagnosis: the dyld main cache \(557,056 B\) fails only on **block 32 \(off 0x80000, the last 16 KiB code block\)**;
the bytes the kernel reads are not found anywhere in the 11 GB image; the Apple original has head `lib/libchannel.d` and an
all-zero tail; a ditto copy of the original is byte-identical. The remaining hypothesis is a UFS tail small-I/O drop
\(single-block reread image `boot-ai4-reread.img` was never tested\). Full record: `docs/status-2026-11-25.md` in the repo.

## Current liuqin ports (use these instead)

| Repository | System | Status \(2026-12-25\) |
| --- | --- | --- |
| [document97/UniXNU-liuqin](https://github.com/document97/UniXNU-liuqin) \(`liuqin` branch\) | iPadOS 18.7.10 / 22H374 | Reaches SpringBoard desktop; Adreno 730 Metal, Wi-Fi WPA2/DHCP, USB-CDC console, 2.8K keyboard. Audio \(CS35L41\) and Bluetooth not yet done. 8+128 CSOT baseline. |
| [jcs66/UniXNU-liuqin-ipados27](https://github.com/jcs66/UniXNU-liuqin-ipados27) | iPadOS 27.0.1 / 24A446 | Most complete: 4×CS35L41 speakers + WCD938x microphone, Wi-Fi, Bluetooth, M2/M3 deep sleep, SLPI sensors, rotation. 8+256 default. |
| [menglilongxia/UniXNU-liuqin-ipados27](https://github.com/menglilongxia/UniXNU-liuqin-ipados27) | iPadOS 27.0.1 / 24A446 | Same line, 12+512: ~9.37 GiB RAM, Wi-Fi 5 866 Mbps, audio, Bluetooth, GPU DCVS. |
| [verssionhack/UniXNU-liuqin](https://github.com/verssionhack/UniXNU-liuqin) | macOS 27.3 / 26C5035r | Reaches the macOS desktop \(WindowServer/Dock/Finder\), Adreno 730 Metal, 120/144 Hz touch. Audio, camera, battery UI and sleep not started. |

## Verified findings kept from this port

- Runtime boot args come from the payload FAT `EFI/UniXNU/unixnu.toml` \(`args = "..."`\), not from `board.toml` / the ADT.
- CI variant patches must be named `0001-*.patch`; letter-prefixed files are silently skipped.
- The pong-stack miniAMFI accepts signatures unconditionally; the 85 failure is not an AMFI/CS-argument issue.
- `IOSleep()` never returns on this platform \(early Sheng path\); waits must spin/yield.
- Non-Apple platforms do not initialise `IOMapper`; private DMA buffers replace wired descriptors whose `prepare()` never returns.
- IOStorageFamily prelink absolute symbols were missing the board slide \(-0x1000000\) — fixed.
- `IOService::registerService()` silently drops services without a registry path; attach to the platform expert.

Archive assets: Release `v145-2026-11-23` \(12 boot images, 9 kernels, UEFI FD, `unixnu.toml`, layout files\) and
`v149-2026-11-25` \(v146–v149 + ah/ai/ai3/ai4 diagnostics\), plus cloud drive
<https://pan.baidu.com/s/1V1Gv6C-8MRO38GmQN9lOoQ?pwd=13r6> \(code 13r6; 11.3 GB userdata images, variant tree, payloads\).
