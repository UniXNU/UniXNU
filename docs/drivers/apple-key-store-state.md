# AppleKeyStoreState

Start with [Security and Apple services](/porting/security-services#apple-key-store-state) and [Platform and memory](/porting/platform) for board inputs, build integration, and verification.

AppleKeyStore state queries, software key wrapping, soft screen-lock, selector 43 DER reference-key operations, and persistent Data-volume identity handling (`aks=1`).

[Source repository](https://github.com/UniXNU/AppleKeyStoreState).

## Capabilities

- **Software key wrapping**: Derives the device key from `native_aks_device_id()` so Keychain items, Wi-Fi passwords, and Bluetooth pairing keys persist across reboots. This is software wrapping, not hardware SEP data protection.
- **Persistent Data identity (`NativeKeyStoreIdentityFile.h`)**: Loads `/private/var/.unixnu-aks-identity-v1` on the Data volume with strict safeguards (`VNODE_LOOKUP_NOFOLLOW_ANY`, regular file, root-owned, mode `0600`, single link, read-only auto-load by default).
- **macOS soft screen-lock and login**: On `XNU_TARGET_OS_OSX`, selectors `17` and `35` return `kIOReturnNotFound` (`0xe00002f0`) for per-user session handles (`< -3`, such as `-501`) while keeping device state on `-3..0` so `LocalAuthentication` uses PAM/OpenDirectory. Selectors `8` and `32` (`aks_lock_device`) latch a software screen-lock flag on device handles without affecting key wrapping; empty-passcode selector `9` (`MKBUnlockDevice(NULL, NULL)`) returns `kIOReturnNotPermitted` (`0xe00002e2`) so `loginwindow` displays the Lock Screen on wake until unlocked with a non-empty password.
- **iPadOS lock state**: On iPadOS without a passcode keybag, the board sets `aks-sls=3`.
- **Selector 43 DER reference keys (`NativeKeyStoreRefKey.h`)**: Implements canonical ASN.1 DER TLV/dict parsing, key-class and ACL checks (rejecting `kKeyClassAkpu = 12`, `"prp": true`, passcode/biometry constraints, and asymmetric `kt != 0`), and all 8 symmetric operations (`"oc"`, `"oe"`, `"ow"`, `"od"`, `"ouw"`, `"ocwe"`, `"ocww"`, `"odel"`) using `'UXRK'` blobs and `'UXRC'` ciphertexts. Enabled by default on iOS/iPadOS, disabled by default on macOS, and controllable via `aks-refkey` or `native_aks_ref_key_enabled()`.

## Verification and integration

Run host tests from the `AppleKeyStoreState` checkout:

```sh
python3 test_closed_boundary.py
```

Build into the kernel from UniXNU:

```sh
./unixnu build kernel -D /path/to/device
```

[Component catalog](/reference/components)
