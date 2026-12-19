# ShengHidInput

Start with the [input adaptation procedure](/porting/input) for board inputs, source changes, build integration, and verification order.

Touch, stylus, physical button, and keyboard/trackpad integration with `IOHIDFamily`.

[Source repository](https://github.com/UniXNU/ShengHidInput).

## Capabilities

- **Multi-touch digitizer**: Consumes coherent contact snapshots from [ShengNovatekTouch](/drivers/sheng-novatek-touch).
- **Consumer Control (`0x0C/0x01`) physical buttons**: Reports Power, Volume Increment, and Volume Decrement keys through the HID Consumer Control report (`buttons=1`).
- **Focus Pen / Smart Pen Gen 2**: Publishes active stylus coordinates, pressure, tilt, hover, and barrel button packets with palm rejection.
- **Native Apple `MTCompactV7` multitouch trackpad**: Supports native Apple `MTCompactV7` multitouch trackpad reports on the keyboard cover alongside standard HID keyboard reports for full multi-finger macOS and iPadOS gestures.

The implementation uses board touch/input state and the selected `IOHIDFamily` ABI. Its archive builder reads a qualified prelinked candidate and its ABI records. Board policy and the selected OS ABI are required inputs.

On macOS a separate touch screen service observes IOHIDEventDriver publication through IOKit. A failed report schedules a retry.

## Integration

The catalog records implementation scope, hardware and OS requirements, board dependencies, revision, build stage, outputs, and runtime identifiers. The selected profile orders build commands by dependency.

```sh
./unixnu build kernel -D /path/to/device
```

[Component catalog](/reference/components)

For the arm64e public-source build path and its current linking/runtime limits, see [public-source driver builds](/porting/migration#source-drivers). Historical iOS 17 device results do not qualify this path.
