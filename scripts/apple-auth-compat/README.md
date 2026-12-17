# UniXNU iOS/iPadOS Apple ID, iCloud & APNs Compatibility Suite

Standalone, opt-in userspace compatibility suite for non-SEP iOS/iPadOS targets on UniXNU.

## Attribution

Adapted from `nx789j-hakios-ios26` (`redwood_anisetted.mm`, `apple-auth-store-v1-md.patch`, `inject_store26.m` auth/iCloud/APNs modules, and `scripts/apns/` host tools), modularized for stock UniXNU iOS/iPadOS targets without Substrate or jailbreak dependencies.

## Components

- `ios_auth_compat.m` -> `/usr/lib/libunixnu_ios_auth_compat.dylib`:
  - `DYLD_INTERPOSE` Keychain protection-class mapping (`akpu` / `SecAccessControl` -> `cku`) for non-SEP daemons.
  - Opt-in loopback Anisette-v3 relay (`127.0.0.1:6969`), GSA 4-tuple alignment (`gsa.apple.com`, `gsas.apple.com`, `idmsa.apple.com`), BAA VM exemption, and strict HTTPS `*.icloud.com` header alignment.
  - `cdpd` non-SEP interactive CDP/Octagon UI prompt short-circuit.
  - `cloudd` Personal Persona normalization and `*.icloud-content.com` HTTP/3 guard.
  - `apsd` standalone PKCS#12 client identity loader and BAA opt-out (`PART 4F`).
- `anisetted/`:
  - `unixnu_anisetted.mm` + `unixnu_anisette_util.h`: clean-room loopback Anisette HTTP daemon built against MIT `apple-auth` + `apple-auth-store-v1-md.patch` and MbedTLS.
  - `org.unixnu.anisetted.plist`: LaunchDaemon definition (starts only when `/private/var/db/unixnu-auth/anisette_url.txt` exists).
- `tools/`:
  - `macos_apns_mint.m` & `mint_macos_apns_identity.sh`: one-shot isolated macOS host APNs PKCS#12 minter (writes user-owned `apns_identity.p12` outside Git).
  - `macos_nac_relay.m` & `build_macos_nac_relay.sh`: optional macOS host NAC relay helper.

## Build

```sh
python3 scripts/apple-auth-compat/build.py build/apple-auth-compat ios27 --pagesize 16384
```

Pass `--apple-auth-dir DIR --mbedtls-dir DIR` to also cross-compile `unixnu-anisetted`.
