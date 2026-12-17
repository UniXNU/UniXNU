# Security and Apple services adaptation

Complete [platform and memory](/porting/platform) and [storage](/porting/ufs) before enabling security services and Apple account integrations. This guide covers the kernel crypto/keybag stack, verified root storage, and userspace compatibility layers needed for Keychain, Lock Screen, Apple ID, iCloud, APNs, and Apple Music.

## 1. Kernel crypto (`SoftwareAES`) {#software-aes}

[SoftwareAES](/drivers/software-aes) implements `IOAESAccelerator` using XNU's registered corecrypto AES routines.

- **Cipher modes**: `getSupportedOptions()` advertises `5`, covering AES-CBC (ops 0/1), AES-ECB (ops 2/3), and AES-CTR (ops 4/5) with nullable `IOAESIV *` (treated as an all-zero IV).
- **Per-device key derivations**: Derives `0x8a4` (nonce), `0x899`, and `0x89c` (FairPlay) keys from `/chosen/unique-chip-id`, with optional weak-linked fallback to the persistent AKS identity (`native_aks_device_id()`).
- **Local hardware selector emulation**: Optional broad UID-derived selector support (`isLocalHardwareSelector`) can be opted into through `/chosen/fairplay-local-selectors` or the weak `native_aes_local_hardware_selectors()` hook.
- **macOS requirement**: `AppleImage4` waits for an `IOAESAccelerator` service during boot. Include `SoftwareAES` in `components.include` and compile it against the matching OS profile's `IOAESAccelerator` fixture.

## 2. Keybag and screen lock (`AppleKeyStoreState`) {#apple-key-store-state}

[AppleKeyStoreState](/drivers/apple-key-store-state) provides software key wrapping, lock-state handling, and reference-key operations for Keychain, Wi-Fi/Bluetooth credentials, and authentication daemons. Enable it with `aks=1`.

### Persistent device identity

Because non-Apple boards lack an Apple SEP, key wrapping derives a software device key from the identity returned by `native_aks_device_id()`. To keep Keychain items valid across reboots without storing secrets in the boot image, use `NativeKeyStoreIdentityFile.h` to load `/private/var/.unixnu-aks-identity-v1` on the persistent Data volume (validated with `VNODE_LOOKUP_NOFOLLOW_ANY`, regular file, root-owned, mode `0600`, single link).

### Soft screen-lock and macOS login

- **iPadOS**: Pass `aks-sls=3` when no passcode keybag is configured.
- **macOS (`XNU_TARGET_OS_OSX`)**: Omit `aks-sls=3` so device state remains `0` (unlocked). Selectors `17` and `35` return `kIOReturnNotFound` (`0xe00002f0`) for per-user session handles (`< -3`, such as `-501`) so `LocalAuthentication` verifies login passwords through PAM/OpenDirectory. Selectors `8` and `32` (`aks_lock_device`) latch a software screen-lock flag on device handles (`-3..0`) without breaking key wrapping; empty-passcode selector `9` (`MKBUnlockDevice(NULL, NULL)`) returns `kIOReturnNotPermitted` (`0xe00002e2`) so `loginwindow` shows the Lock Screen on wake until unlocked with a non-empty password.

### Selector 43 DER reference keys

Selector `43` (`0x2b`, `aks_ref_key_*`, in `NativeKeyStoreRefKey.h`) implements a canonical ASN.1 DER TLV/dict codec and all 8 symmetric reference-key operations (`"oc"`, `"oe"`, `"ow"`, `"od"`, `"ouw"`, `"ocwe"`, `"ocww"`, `"odel"`):

- Rejects `kKeyClassAkpu` (`12`) with `kIOReturnNotFound`.
- Evaluates `"dacl"`, `"oe"`, `"od"`, and `"odel"` ACLs, rejecting `"prp": true` or passcode/biometry constraints with `0xe007c008` and asymmetric `kt != 0` with `0xe00002c7`.
- Encrypts and authenticates ref-key blobs (`'UXRK'`) and ciphertexts (`'UXRC'`) using `deviceKey()`.
- Enabled by default on iOS/iPadOS builds, disabled by default on macOS builds, and configurable via the `aks-refkey` boot argument or `native_aks_ref_key_enabled()`.

## 3. Verified root storage (`VerifiedRoot`) {#verified-root}

[VerifiedRoot](/drivers/verified-root) authenticates read-only root volumes (`OS`, `SystemOS`, and `App` on macOS) block-by-block against a compiled owner anchor:

1. Generate signed policies and hash tables with `scripts/make-root-policies.py`.
2. Pass the signed policy bundle (`kernel.macho.vroot`) via DarwinBoot's `/chosen/memory-map/RootPolicies` sidecar.
3. For `CONFIG_XNU_SOURCE_STORAGE_TABLES="userdata"`, store each window's `.vroot` hash table inside `userdata`.

See [Integrity and boot policy](/concepts/security) for the full trust chain.

## 4. Apple ID, iCloud and APNs {#apple-id-icloud}

Signing in to Apple ID, syncing iCloud data, and receiving Apple Push Notification service (APNs) messages require consistent device identity and userspace authentication compatibility:

| Component | Role |
| --- | --- |
| `unique-chip-id` + persistent AKS identity | Stable hardware identity and Keychain persistence across reboots |
| `MobileGestalt` / ADT model properties | Consistent product model, serial/board IDs, and device capabilities (see [Platform identity](/guide/mobilegestalt)) |
| `IdsCompat` | Compatibility layer for Identity Services (`identityservicesd`) device registration, push token delivery, and APNs session health |
| `AppleAuthCompat` | Compatibility layer for `akd` (AuthKit) and Apple ID sign-in flows where hardware attestation or virtual-machine checks differ from stock Apple silicon |

Verify Keychain read/write persistence across a reboot before testing Apple ID sign-in or APNs push tokens.

## 5. Apple Music and media DRM {#apple-music-drm}

Apple Music streaming and protected media playback require FairPlay session support:

- **`CoreFPHelper` + `MusicBridge`**: Bridges FairPlay cryptographic requests (`0x899`/`0x89c` keys in `SoftwareAES` and persistent device identity in `AppleKeyStoreState`) so Apple Music playback and licensing handshakes can run on non-Apple hardware.
- **Widevine fallback**: For streaming apps and web players that support EME/CDM without hardware FairPlay attestation, configure the Widevine fallback path alongside [Video codecs](/porting/video).

## Verification checklist

1. `python3 test_software_aes.py` passes in `SoftwareAES` and `python3 test_closed_boundary.py` passes in `AppleKeyStoreState`.
2. Wi-Fi and Bluetooth pairing keys persist across a reboot on the Data volume.
3. On macOS, waking from sleep shows the Lock Screen prompt and accepts the user's password.
4. Apple ID sign-in completes and APNs maintains an active push connection.

## Next step

Continue with [Power, thermal and sleep](/porting/power), or return to the [driver checklist](/porting/drivers).
