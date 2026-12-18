# UniXNU iOS/iPadOS Apple ID, iCloud & APNs Compatibility Suite

Standalone, default-on userspace compatibility suite for non-SEP iOS/iPadOS targets on UniXNU.

## Attribution

Adapted from `GIT-LINCC/nx789j-hakios-ios26` (`zus12873/nx789j-hakios-ios26`: `redwood_anisetted.mm`, `apple-auth-store-v1-md.patch`, `inject_store26.m` auth/iCloud/APNs modules, and `scripts/apns/` host tools), with clean-room ADI provisioning from `apple-auth/apple-auth` (`v0.1.3`, MIT) and cryptography from `Mbed-TLS/mbedtls` (`3.6.2`), modularized for stock UniXNU iOS/iPadOS targets without Substrate or jailbreak dependencies.

## Components

- `ios_auth_compat.m` -> `/usr/lib/libunixnu_ios_auth_compat.dylib`:
  - `DYLD_INTERPOSE` Keychain protection-class mapping (`akpu` / `SecAccessControl` -> `cku`) for non-SEP daemons.
  - Default-on loopback Anisette-v3 relay (`http://127.0.0.1:6969`), GSA 4-tuple alignment (`gsa.apple.com`, `gsas.apple.com`, `idmsa.apple.com`), `AIASSession` `Request.cpd` alignment, BAA VM/process exemption (`AKDevice`, `AKStrongDeviceIdentitySigner`, `AKNativeAnisetteService`), AppleAccount Absinthe skip, and strict HTTPS `*.icloud.com` header alignment.
  - `cdpd` non-SEP interactive CDP/Octagon UI prompt short-circuit.
  - `cloudd` Personal Persona normalization, `*.icloud.com` C2 header alignment, and `*.icloud-content.com` HTTP/3 guard.
  - `apsd` default-on BAA opt-out (`APSIdentityUtilities`), standalone PKCS#12 client identity loader (`APSKeychainClientIdentityProvider`), and `akd` APNs fast-nil / `cmd=100` guard / optional token-file support.
- `anisetted/`:
  - `unixnu_anisetted.mm` + `unixnu_anisette_util.h`: clean-room loopback Anisette HTTP daemon built against pinned MIT `apple-auth` (`v0.1.3` / `98c862f`) + `apple-auth-store-v1-md.patch` and MbedTLS (`3.6.2`). Creates `/private/var/db/unixnu-auth/adi` automatically on startup with zero pre-created files.
  - `org.unixnu.anisetted.plist`: default-on LaunchDaemon (`RunAtLoad=true`, `KeepAlive=true`, executing `/usr/libexec/unixnu-anisetted`).
- `tools/`:
  - `macos_apns_mint.m` & `mint_macos_apns_identity.sh`: one-shot isolated macOS host APNs PKCS#12 minter (writes user-owned `apns_identity.p12` outside Git).
  - `macos_nac_relay.m` & `build_macos_nac_relay.sh`: optional macOS host NAC relay helper.

## Opt-Out & Configuration

All modules are enabled by default with zero manual files on the device:

- Create `/private/var/db/unixnu-auth/disable_auth_compat` to disable the compatibility layer completely.
- Create `/private/var/db/unixnu-auth/anisette_url.txt` to override the loopback URL (or write `off` to disable Anisette relay only).
- Stage a user-minted `0600` PKCS#12 identity at `/private/var/db/unixnu-auth/apns_identity.p12` (or `/private/var/mobile/Library/ApplePushService/apns_identity.p12`) for standalone APNs Courier authentication.

## Build

```sh
python3 scripts/apple-auth-compat/build.py build/apple-auth-compat ios27 --pagesize 16384
```

`build.py` automatically fetches, SHA-256/commit-verifies, patches, and cross-compiles pinned `apple-auth` (`v0.1.3`) and `mbedtls` (`3.6.2`) into `.cache/apple-auth-deps`, producing `lib/libunixnu_ios_auth_compat.dylib`, `bin/unixnu-anisetted`, and `daemons/org.unixnu.anisetted.plist`. Pass `--skip-anisetted` for offline dylib/plist-only host tests, or `--no-fetch-deps` to require an already-populated cache.
