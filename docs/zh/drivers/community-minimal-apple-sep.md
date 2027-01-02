# MinimalAppleSEP（社区）

面向无 Apple SEP 硬件的 UniXNU ARM64 平台的实验性、可选（opt-in）SEP / KeyStore 伴生密钥库驱动。对接 UniXNU 既有 `AppleKeyStore`（`aks=1`，`NativeKeyStoreEvents.cpp`），并与 [MinimalAppleACM](/zh/drivers/community-minimal-apple-acm) 配套实现端到端加密本地密码校验。

| 仓库 | 维护者 | 范围 |
| --- | --- | --- |
| [MinimalAppleSEP](https://github.com/TongHuaQWQ/MinimalAppleSEP) | [TongHuaQWQ](https://github.com/TongHuaQWQ) | 通过启动参数 `sep=0\|1\|2\|3` 门控的可选 SEP / KeyStore 伴生密钥库（默认关闭、延迟 `OSMetaClass` 注册），含 SM7675 `uke` 只读 QTEE SMC + UFS RPMB 板级桥接。 |

## 设计与 `MinimalAppleACM` 联动

- **不注册重复的 `AppleKeyStore`**：通过内核 C 桥接（`minimal_sep_verify_aks_password_kernel`、`minimal_sep_query_keybag_state_kernel`、`minimal_sep_aks_audit_kernel`）接入 UniXNU 既有 `AppleKeyStore`（`aks=1`），避免类名冲突。
- **与 [MinimalAppleACM](/zh/drivers/community-minimal-apple-acm) 的运行期深层直连**：两驱动零编译期耦合。同时开启 `acm=3 sep=3`（`MinimalSEPAcmLink = "linked"`）时，`MinimalAppleSEP` 严格在 `fLock` 外调用 `MinimalAppleACM`（无环锁序 `AKS → ACM → SEP`）解包 `AppleKeyStore sel=42` 传入的 16 B ACM 句柄，在锁外完成 `PBKDF2-HMAC-SHA512` 校验，通过后回写 `MinimalAppleACM` 激活 300 秒已验证凭据复用（`cmd=0x03`）；未配对或 `sep-acm=0` 时自动降级为 `standalone`/`degraded`。
- **零硬编码 `PBKDF2-HMAC-SHA512` 与实时 AKS 锁定透传**：纯整数 SHA-512 / HMAC-SHA512 / PBKDF2-HMAC-SHA512 通过 root-only `sel=7` 从 OpenDirectory 同步校验子；`VerifySecret` 与 `SetSecret` 同步执行 5 次失败 / 60 秒单调锁定，并将实时失败次数（`"sfa"`）与退避秒数（`"sb"`）透传至 `AppleKeyStore sel=17/35/142`。
- **三档诚实根密钥后端**：`qtee-rpmb`（`backend=3`，`caps=0x3c` — SM7675 只读非破坏性 QTEE SMC + JEDEC UFS RPMB `READ_WRITE_COUNTER` 硬件证明与 `MinimalSEPQteeDiag`，零写入原厂 RPMB 扇区）、`platform-identity`（`backend=2`，绑定 `/chosen/unique-chip-id`）与 `software-ephemeral`（`backend=1`）。
- **明确边界**：不模拟苹果出厂熔丝 SEP UID/GID 私钥、FairPlay（`hi32`/`cryptid=1`）、BAA 硬件证书或 iCloud ADP。

## 状态

- **主机**：9/9 纯 C 独立回归测试（`tests/minimal_sep_host_test.c`）在 `-Wall -Wextra -Werror` 下全通过。
- **真机**（小米平板 7 `uke`，SM7675，macOS 27.3 `26C5035r`，`acm=3 sep=3`，2026-12-13）：实证 `MinimalSEPBackend = "qtee-rpmb"`（`backend=3`，`caps=0x3c`，`MinimalSEPQteeDiag = "ok dev=64B unit=35B serial=26B rel_wr=64 rpmb_wc=12145"`）、`MinimalSEPAcmLink = "linked"`、`aks_get_extended_device_state(0)` 实时 `failed=1 → 0` 追踪，以及「密码」App 解锁与系统设置改密自动热同步。

## 维护

维护者拥有仓库和发布决定。UniXNU 文档记录驱动及其状态，不接管维护。
