# Ath12kWifi

Ath12kWifi runs Linux ath12k, mac80211 and cfg80211 on XNU. It uses MHI,
QRTR and QMI for device startup and wpa_supplicant 2.12 for userspace
SME/WPA authentication. Ordinary network packets stay in the kernel.

| Field | Value |
| --- | --- |
| Repository | [UniXNU/Ath12kWifi](https://github.com/UniXNU/Ath12kWifi) |
| Sources | Pinned Linux v7.0.14, matching headers and supplicant 2.12 |
| Board inputs | Power, PCIe, BARs, MSI, DMA, firmware and network interface |
| Native interface | `include/nw_abi.h`, `org.unixnu.wifi.control` |
| Selected profiles | Open and WPA2-PSK with PMF |

Follow the [network adaptation procedure](/porting/network) for board inputs
and build integration. The [catalog](/reference/components) records dependencies.

## Runtime and performance

The production manifest starts cfg80211/mac80211 before ath12k and selects
the mainline station runtime. The native control broker serializes scan,
authentication, association, key, EAPOL and radio commands on the wireless
worker. Owner IDs and connection generations associate events with active requests.

The supplicant owns password derivation, handshake and rekey. Profiles live
in RAM; wifid supplies network selection and OS-saved credentials. Radio
power-on waits for that selection. Closing an owner releases its interface.

mac80211 supplies aggregation, reordering, FQ and AQL. DMA clones and A-MSDU
fragments share storage. TX copies directly from the retained mbuf into DMA;
RX copies fragments into aligned cached mbufs and submits up to 64 frames
per batch. NAPI has a 256-packet/2 ms budget; work dispatch has a 64-item/2 ms
budget. MSI and pending deadlines control worker sleep. Cached counters
provide PHY rate and RSSI without firmware statistics requests.

Key WCN7850 capabilities:

- **70x fast scan (no-11D) and passive 802.11d**: Scans active channels rapidly without blocking on active 11D waits while adopting regulatory domains passively from observed beacons.
- **AWDL and AirDrop**: Supports Apple Wireless Direct Link (`awdl0`) channel scheduling and AirDrop transfers alongside [QcaBluetooth](/drivers/qca-bluetooth) BLE Continuity.
- **MHI M3 power state**: Transitions the PCIe/MHI link cleanly into and out of M3 during platform sleep and wake.

## sheng on iPadOS 27

WifiProbe supplies board hardware operations; WifiNet exposes en0 and
Apple80211. WCN7850 is exported as `/arm-io/wlan`, satisfying the stock
24A446 wifid job's device-tree condition. The DMA window is 128 MiB.

The signed supplicant runs at `/usr/libexec/unixnu-wpa_supplicant` through a
read-only Data-backed overlay. Its configuration is under
`/private/var/ngpu/etc/wifi/`. Packaging merges its job into the OS launchd
cache, preserves stock jobs, serializes with Apple `plutil binary1`, and
packages the matching detached signature and trust hashes.

Firmware loads through VFS from
`/private/var/ngpu/firmware/ath12k/WCN7850/hw2.0/` after addon installation.
The board's `package/WifiFirmware.h` defines both the loader and packer path;
`firmware/wcn7850/manifest.json` pins file sizes and SHA-256 hashes.

On 24A446, `Apple80211ScanAsync` waits for scan-done (event 10) even when
scan type 3 requests cached results. On a cache hit, WifiNet rewinds the list
and schedules a completion after 20 ms. An empty cache follows the usual
radio scan policy. Repeated requests share the pending event. A cache hit
preserves an active radio scan and the two-second delay for throttled scans.

For a 656-byte association request, event 9 carries `result` at `0x214`
and `has_result` at `0x218`. The consumer determines the payload length.

| Consumer | Payload | With the 16-byte interface name |
| --- | ---: | ---: |
| iPadOS 27.0.1 (24A446) | 540 bytes | 556 bytes |
| macOS 27.3 (26C5035r) | 548 bytes, including the joined BSSID and padding | 564 bytes |

The legacy 592-byte request uses an event followed by a result query.
UniXNU's arm64e profile already includes `native-wifi-association-event.patch`
to carry the larger events. The board selects the layout in `package/WifiNet.cpp`.

On 24A446, cipher 10 accepts 8–63 bytes or a 64-byte SAE password containing
at least one non-hex character and no NUL. WifiNet rejects 64 hex digits
under cipher 10 because the supplicant would treat them as a PMK. Cipher 6
accepts a 32-byte PMK. Joins complete after port authorization. Cancellation
completes a pending request once. Unanswered joins expire after 30 seconds.
Disconnect and power-off publish BSD and Apple80211 link-down events.

RSSI comes from the association BSS and a peer-cache refresh once per second.
Changes of at least 3 dB publish link updates. SNR is floored at zero.

| Setting | Current behavior |
| --- | --- |
| `wifi=5` | Start the mainline Wi-Fi stack |
| `wifi-aj=0` | Let Settings/wifid select networks |
| `wifi-hw-csum=0` | Use software checksums on the iPadOS 27 raw interface by default. Set `1` to test offload. macOS keeps offload enabled by default. |
| `log-wifi=1` | Enable Wi-Fi diagnostics |
| `log-gpu=0 log-display=0` | Skip GPU/display diagnostic collection |
| Automatic reset | Disabled in the current temporary image |

## macOS 27.3 scan results

Named scans carry their requested frequencies to the supplicant. WifiNet returns
0x8e8-byte records with a continuous-clock timestamp at 0x8d0. Held network ages
include sleep; the joined network reports zero age. The module expires entries
unheard for two minutes, and sheng omits entries older than 60 seconds.
Authentication and the first 15 seconds of a link retain their channel; settled
links refresh requested channels at intervals of at least 20 seconds.

## Verification

From `UniXNU-sheng`, run the board checks below. The association fixture
simulates the radio and timers for iPadOS 27, macOS 27 and earlier raw
interfaces. The event check needs a prepared 24A446 kernel tree in the
sibling UniXNU checkout. The firmware check needs the pinned files under
`.cache/firmware/wcn7850/`.

```sh
python3 scripts/check-wifi-association.py
python3 scripts/check-wifi-event.py
python3 scripts/check-wifi-firmware.py
python3 scripts/check-wifi-rx.py
```

From Ath12kWifi, run the checks affected by a change:

```sh
python3 tools/fetch-sources.py --check
python3 tools/test-mainline-runtime.py
python3 tools/test-supplicant.py
python3 tools/test-cfg80211-control.py
python3 tools/check-mainline-link.py --build-report FILE --kernel FILE
```

Earlier device checks covered Wi-Fi toggling, SSID scanning, WPA2 association,
DHCP, traffic and join-result delivery. To qualify the 24A446 changes, reopen
Wi-Fi Settings with an empty and a populated list, then join, disconnect and
rejoin a test network. Verify DHCP and bidirectional traffic with the default
checksum setting. Record SAE, cancellation, timeout, signal display, firmware
startup and sustained traffic separately in the [sheng network record](/devices/sheng#network).
