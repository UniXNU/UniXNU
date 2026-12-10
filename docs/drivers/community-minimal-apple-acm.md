# MinimalAppleACM (community)

Minimal opt-in software `AppleCredentialManager` IOKit driver for UniXNU ARM64 platforms without Apple SEP hardware. Enables `LocalAuthentication` GUI authorization flows (such as System Settings → Privacy & Security → "Allow applications from Anywhere") while leaving actual password verification to `authd` / `opendirectoryd` (PAM / ShadowHash).

| Repository | Maintainer | Scope |
| --- | --- | --- |
| [MinimalAppleACM](https://github.com/TongHuaQWQ/MinimalAppleACM) | [TongHuaQWQ](https://github.com/TongHuaQWQ) | Hardware-independent software `AppleCredentialManager` / `AppleCredentialManagerUserClient` driver gated behind boot-arg `acm=0\|1\|2\|3` (disabled by default with deferred `OSMetaClass` registration). |

## Design & Boundary

- **Not a hardware SEP**: Context handles, `8 × 256 B` per-context data slots, and transport seeds live in kernel RAM only; no hardware data protection, SecureToken, or biometric verification is claimed.
- **Fail-Closed, no authentication bypass**: `cmd=0x03` (`VerifyPolicy`) always returns `satisfied=0` with a leaf credential requirement. Real password validation remains handled by `authd` → `authorizationhost` → `opendirectoryd`.
- **Supported commands (`acm=3`)**: `0x16` (feature probe), `0x24`/`0x34`/`0x01` (context create), `0x25`/`0x12` (`CreateWithExternalForm`), `0x02` (context delete), `0x13` (activate), `0x03` (`VerifyPolicy` Fail-Closed), `0x04` (`ContainsCredentialTypeEx`), `0x09` (`RemoveCredentialsByType`), `0x28` (`SetData`, `len=0` secure wipe), `0x29` (`GetData` two-stage `getSizeOnly` + `dataType`/`propertyId` split + `IOMemoryDescriptor`), `0x19` (`GetEnvVar`, `var=69` 26 B `ACMPoolInfo`), and `0x2c` (`SetEnvVar`).

## State

- **Host**: Standalone pure-C unit tests (`tests/minimal_acm_host_test.c`) pass with `-Wall -Wextra -Werror`; all kernel translation units compile cleanly against XNU `arm64e-apple-ios27.0.0` headers with zero board-specific includes.
- **Hardware** (Xiaomi Pad 7 `uke`, SM7675, macOS 27.3 `26C5035r`, `acm=3`, 2026-12-10): Cross-process `LAContext` credential round-trip recovers plaintext losslessly with zero `coreauthd` crashes; System Settings Gatekeeper authorization verified through 2 deliberate wrong-password retries (`30× cmd=0x04` returning `ok` → `err=-7`, clean `setCredential:0` slot wipe) followed by a valid password (`spctl --status` → `assessments disabled`).

## Maintenance

The maintainer owns the repository and its release decisions. UniXNU documentation lists the driver and its state; it does not take over maintenance.
