# MinimalAppleACM (community)

Minimal opt-in software `AppleCredentialManager` IOKit driver for UniXNU ARM64 platforms without Apple SEP hardware. Enables `LocalAuthentication` GUI authorization flows (System Settings Gatekeeper overrides, Passwords.app unlock, and admin authentication sheets) while pairing optionally with [MinimalAppleSEP](/drivers/community-minimal-apple-sep) for end-to-end encrypted credential verification.

| Repository | Maintainer | Scope |
| --- | --- | --- |
| [MinimalAppleACM](https://github.com/TongHuaQWQ/MinimalAppleACM) | [TongHuaQWQ](https://github.com/TongHuaQWQ) | Hardware-independent software `AppleCredentialManager` / `AppleCredentialManagerUserClient` driver gated behind boot-arg `acm=0\|1\|2\|3` (disabled by default with deferred `OSMetaClass` registration). |

## Design & Boundary

- **Not a hardware SEP**: Context handles, `8 × 256 B` per-context data slots, and transport seeds live in kernel RAM only; no hardware data protection, SecureToken, or biometric verification is claimed.
- **Encrypted transport unwrap (`dataType=7` v2)**: Pure-integer `HKDF-SHA256(salt=handle[16], ikm=seed_dt13[32], info="acm_transport")` + `AES-256-GCM` (16 B IV, empty AAD, 16 B tag) decrypts `LocalAuthenticationCore` credentials in kernel space.
- **Companion link with [MinimalAppleSEP](/drivers/community-minimal-apple-sep)**: Exports in-kernel bridge hooks (`minimal_acm_is_ready_kernel`, `minimal_acm_copy_passphrase_kernel`, `minimal_acm_attach_verified_passphrase_kernel`) with zero compile-time coupling. When both `acm=3` and `sep=3` are active, `MinimalAppleSEP` unwraps 16 B ACM handles from `AppleKeyStore sel=42` and marks verified contexts back in ACM; either driver also runs independently.
- **Fail-Closed & 300 s verified policy reuse**: `cmd=0x03` (`VerifyPolicy`) stays Fail-Closed (`satisfied=0`) for unverified contexts and for biometrics-only (`TouchID`/`FaceID`/`DeviceOwnerAuthenticationWithBiometrics`) or `Watch`/`Companion` policies. Only after `MinimalAppleSEP` verifies a passphrase does `cmd=0x03` return `satisfied=1, state=2` for passcode-capable policies, bounded by a **300-second monotonic TTL** and immediately cleared on `cmd=0x09`, `cmd=0x28 (dt=1|7)`, or `cmd=0x02`.
- **Supported commands (`acm=3`)**: `0x16`, `0x24`/`0x34`/`0x01`, `0x25`/`0x12`, `0x02`, `0x13`, `0x03`, `0x04`, `0x09`, `0x28`, `0x29`, `0x19` (`var=69` 26 B `ACMPoolInfo`), and `0x2c`.

## State

- **Host**: Standalone pure-C unit tests (`tests/minimal_acm_host_test.c`, including live macOS 27.3 `dt=7` AES-256-GCM vectors, 1-bit tag tamper rejection, policy filtering, and 300 s TTL expiry) pass with `-Wall -Wextra -Werror`.
- **Hardware** (Xiaomi Pad 7 `uke`, SM7675, macOS 27.3 `26C5035r`, `acm=3 sep=3`, 2026-12-13): Cross-process `LAContext` credential round-trip, Gatekeeper authorization (`spctl --status` → `assessments disabled`), Passwords.app encrypted `dt=7` unlock, and 300 s TTL verified on hardware with zero `coreauthd` crashes.

## Maintenance

The maintainer owns the repository and its release decisions. UniXNU documentation lists the driver and its state; it does not take over maintenance.
