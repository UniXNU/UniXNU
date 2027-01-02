# MinimalAppleSEP (community)

Experimental opt-in ARM64 SEP / KeyStore vault companion driver for UniXNU platforms without Apple SEP hardware. Plugs into UniXNU's existing `AppleKeyStore` (`aks=1`, `NativeKeyStoreEvents.cpp`) and pairs with [MinimalAppleACM](/drivers/community-minimal-apple-acm) for end-to-end encrypted local passcode verification.

| Repository | Maintainer | Scope |
| --- | --- | --- |
| [MinimalAppleSEP](https://github.com/TongHuaQWQ/MinimalAppleSEP) | [TongHuaQWQ](https://github.com/TongHuaQWQ) | Opt-in SEP / KeyStore companion vault gated behind boot-arg `sep=0\|1\|2\|3` (disabled by default with deferred `OSMetaClass` registration) plus SM7675 `uke` read-only QTEE SMC + UFS RPMB bridge. |

## Design & Companion Link with `MinimalAppleACM`

- **No duplicate `AppleKeyStore` service**: Integrates with UniXNU's existing `AppleKeyStore` (`aks=1`) via in-kernel C hooks (`minimal_sep_verify_aks_password_kernel`, `minimal_sep_query_keybag_state_kernel`, `minimal_sep_aks_audit_kernel`) so `MobileKeyBag` / `LocalAuthentication` work without class conflicts.
- **Runtime deep link with [MinimalAppleACM](/drivers/community-minimal-apple-acm)**: Zero compile-time coupling. When both `acm=3` and `sep=3` are active (`MinimalSEPAcmLink = "linked"`), `MinimalAppleSEP` unwraps 16 B ACM handles passed through `AppleKeyStore sel=42` strictly outside `fLock` (acyclic lock order `AKS → ACM → SEP`), evaluates the `PBKDF2-HMAC-SHA512` verifier outside `fLock`, and calls back into `MinimalAppleACM` on success to arm 300 s verified policy reuse (`cmd=0x03`). Automatically degrades to `standalone` / `degraded` if ACM is absent or `sep-acm=0`.
- **Zero-hardcode `PBKDF2-HMAC-SHA512` & live AKS lockout**: Pure-integer SHA-512 / HMAC-SHA512 / PBKDF2-HMAC-SHA512 synced from OpenDirectory via root-only `sel=7` (`kMinimalSepSelSetPbkdf2Verifier`); enforces 5-attempt / 60 s monotonic lockout across both `VerifySecret` and `SetSecret`, and feeds live failed-attempt count (`"sfa"`) and backoff (`"sb"`) into `AppleKeyStore` `sel=17/35/142`.
- **Three honest root-key backends**: `qtee-rpmb` (`backend=3`, `caps=0x3c` — read-only, zero-write SM7675 QTEE SMC + JEDEC UFS RPMB `READ_WRITE_COUNTER` attestation with `MinimalSEPQteeDiag`), `platform-identity` (`backend=2`, `/chosen/unique-chip-id`), and `software-ephemeral` (`backend=1`).
- **Explicit boundary**: Does **not** emulate Apple factory-fused SEP UID/GID keys, FairPlay (`hi32` / `cryptid=1`), BAA certs, or iCloud ADP.

## State

- **Host**: 9/9 standalone pure-C regression tests (`tests/minimal_sep_host_test.c`) pass with `-Wall -Wextra -Werror`.
- **Hardware** (Xiaomi Pad 7 `uke`, SM7675, macOS 27.3 `26C5035r`, `acm=3 sep=3`, 2026-12-13): Verified `MinimalSEPBackend = "qtee-rpmb"` (`backend=3`, `caps=0x3c`, `MinimalSEPQteeDiag = "ok dev=64B unit=35B serial=26B rel_wr=64 rpmb_wc=12145"`), `MinimalSEPAcmLink = "linked"`, live `aks_get_extended_device_state(0)` `failed=1 → 0` tracking, and Passwords.app + System Settings password change auto-sync.

## Maintenance

The maintainer owns the repository and its release decisions. UniXNU documentation lists the driver and its state; it does not take over maintenance.
