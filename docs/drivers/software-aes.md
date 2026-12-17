# SoftwareAES

Start with [Security and Apple services](/porting/security-services#software-aes) and [Platform and memory](/porting/platform) for board inputs, build integration, and verification.

Software AES-CBC, AES-ECB, and AES-CTR through XNU's registered corecrypto AES routines and the `IOAESAccelerator` ABI.

[Source repository](https://github.com/UniXNU/SoftwareAES).

## Capabilities

- **Modes**: `getSupportedOptions()` advertises `5` (CBC ops 0/1, ECB ops 2/3, CTR ops 4/5) in 4096-byte chunks with nullable `IOAESIV *` (treated as all-zero IV).
- **Per-device key derivations**: Supports `0x8a4` (nonce), `0x899`, and `0x89c` (FairPlay) keys derived from `/chosen/unique-chip-id`, with optional weak-linked fallback to `native_aks_device_id()`.
- **Local hardware selector emulation**: Optional UID-derived selector emulation (`isLocalHardwareSelector`) via `/chosen/fairplay-local-selectors` or `native_aes_local_hardware_selectors()`.
- **Telemetry**: Exports `native_aes_completed`, `native_aes_bytes`, `native_aes_ticks`, and per-key/refused-query counters for diagnostics.

## Verification and integration

Run host tests from the `SoftwareAES` checkout:

```sh
python3 test_software_aes.py
```

Build into the kernel from UniXNU:

```sh
./unixnu build kernel -D /path/to/device
```

[Component catalog](/reference/components)
