# Touch, button and keyboard adaptation

Complete [display geometry](/porting/display) and [interrupt/DMA setup](/porting/platform).
Record touch-controller model, firmware, matrix geometry, physical orientation,
bus wiring, reset/IRQ pins and the OS HID ABI.

Use [driver build integration](/porting/drivers#build-integration) to connect
initialization, archive recipes and the OS ABI, then run this page's hardware checks.

## Sources and interfaces {#source-map}

These links identify reviewed source revisions. Match interfaces to the selected
SoC, component and OS versions. The linked device sources provide board integration
examples.

| Implementation | Source | What to read and implement |
| --- | --- | --- |
| Bus and sensor | [GeniSpi.h](https://github.com/UniXNU/QcomGeniSpi/blob/main/GeniSpi.h), [NvtProtocol.h](https://github.com/UniXNU/ShengNovatekTouch/blob/main/NvtProtocol.h) | `nvt_bus`, chip identification, firmware download, stylus packets, and frame reads |
| Contact processing | [NvtTouchCore.c](https://github.com/UniXNU/ShengNovatekTouch/blob/main/NvtTouchCore.c) | Matrix processing and contact tracking for the supported sensor |
| Board integration | [TouchBoard.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/TouchBoard.h), [TouchProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/TouchProbe.cpp) | Power/reset, transport callbacks, interrupt handling, Focus Pen / Smart Pen Gen 2, and coordinates |
| Keyboard cover | [Wn8030.h](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/Wn8030.h), [KeyboardProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/KeyboardProbe.cpp), [KeyboardCover.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/KeyboardCover.cpp) | Controller image load, frame codec, attach/hall gating, keyboard + native Apple `MTCompactV7` multitouch trackpad |
| OS reports | [NativeHidInput.cpp](https://github.com/UniXNU/ShengHidInput/blob/main/NativeHidInput.cpp), [ButtonProbe.cpp](https://github.com/UniXNU/UniXNU-sheng/blob/main/package/ButtonProbe.cpp) | `IOHIDDevice`, report descriptors, Consumer Control `0x0C/0x01` keys, and coherent contact snapshots |

## 1. Select the transport and sensor protocol

Read `QcomGeniSpi`,
`ShengNovatekTouch` and
`ShengHidInput`. Their responsibilities are:


For a different sensor, implement its identification, firmware and report
protocol. For a different bus controller, implement the transfer/delay callbacks
used by `nvt_bus` when reusing the Novatek protocol.

Implement `nvt_bus.xfer` as one full-duplex transfer with chip select held
throughout. Supply caller-owned buffers and the delay callback from `NvtProtocol.h`.
Call `nvt_identify`, `nvt_fw_parse`, `nvt_download_firmware` and `nvt_read_frame`
in that order, checking each return code. On download failure, preserve stage,
CRC and SRAM-readback diagnostics before retrying. Publish decoded coordinates,
IDs and contact count as one coherent frame for the HID consumer.

## 2. Adapt the board path

1. Define the target's controller windows, bus mode/rate, GPIOs, interrupt and
   SMMU stream from its DTS and clock/pin definitions. `TouchBoard.h` is a board
   data-layout reference.
2. Implement power/reset ownership and verify engine firmware, pins and clocks.
3. Set DMA addressing and cache maintenance for the target SMMU context.
4. Read the chip ID, then load its firmware and check the returned geometry.
5. Decode complete frames and map coordinates to the display's orientation.
6. Check stable contact IDs, simultaneous contacts, edge behavior and release.

The Novatek processing core uses a 40 × 60 matrix. Verify geometry and bounds
when adapting its firmware or processing core. Firmware extraction is owned by
the device's `scripts/gen-touch-firmware.py` and proprietary-file inventory.

The reference probe arguments `touch=1`, `2`, `3` and `4` select resource inspection, clocks/pins,
controller identification, then firmware/scanning. Use those stages only after
adapting the hardware values consumed by that stage.

**Expected result:** coherent contact frames in display coordinates, including
lift events. The HID layer consumes `native_touch_*` through a sequence counter;
preserve snapshot consistency when replacing the producer.

## 3. Publish HID reports

Qualify IOHIDFamily methods and object layouts against the selected kernelcache.
The reference archive recipe uses a prelinked candidate and ABI records; see
[build inputs](/porting/migration#build-inputs). Adapt the report descriptor,
logical coordinate ranges and contact limits to the sensor.

Select the sensor, transport and HID components in the complete component list.
The reference display recipe links the sensor and bus objects; its HID recipe binds
the OS interface. `touch-hid=1` enables its touch publication path.
From the assembled target tree, inspect their integration:

```sh
rg -n 'TouchProbe|GeniSpi|NvtProtocol|NvtTouchCore|NvtFirmware' scripts/build-gop-legacy-display.py
rg -n 'native_touch_|ReportDescriptor' drivers/ShengHidInput/NativeHidInput.cpp
```

**Expected result:** the OS receives correct down, move and up reports for each
contact, and UI gestures follow the panel orientation.

### Check a swipe next to a resting palm {#near-palm}

A small contact beside a palm can be a fingertip or part of the grip. Replay the same
tip positions at equal intervals, changing only the reference palm. For example,
hold Y fixed and use these X coordinates in the sensor's units:

| Case | Tip X | Palm X | Check |
| --- | --- | --- | --- |
| Independent swipe | 100 → 124 → 148 | 300 → 300 → 300 | Intentional motion continues; no tap on lift |
| Grip adjustment | 100 → 124 → 148 | 300 → 324 → 348 | No pointer movement, scroll or click |

Continue the trajectories as needed for the controller's scale and scan rate.
Check that a turn does not replace an accepted contact ID, and that a canceled
contact cannot reappear when its slot is reused. Repeat both cases in portrait
and landscape. Count missed swipes and unintended activations separately.
If firmware hides rejected contacts, check the visible result on hardware.

[SmartPalm](/drivers/community-smartpalm) provides an optional host replay.
The check does not require that component or a decision on a specific scan.

## 4. Adapt physical buttons

Use `ButtonProbe.cpp` in the [source map](#source-map) as a reference for
interrupt sampling and HID button events.

Map the target's GPIO or PMIC inputs, polarity, ownership, interrupt routing and
acknowledgement. Access only the PMIC peripherals owned by the selected execution
environment. Adapt `BootResetCore.h` helpers where the SPMI controller differs.
Connect press/release state to the HID **Consumer Control (`0x0C / 0x01`)** report. The reference uses report 2 bits
for Power (`0x30`), Volume Increment (`0xE9`), and Volume Decrement (`0xEA`) and enables this with
`buttons=1`.

**Expected result:** every press and release produces the expected report,
including held and simultaneous buttons, with bounded interrupt activity.

## 5. Adapt a stylus (Focus Pen / Smart Pen Gen 2)

For active styluses such as the Xiaomi Focus Pen / Smart Pen Gen 2 on `sheng`:

1. Decode active pen coordinates, tip pressure, tilt/azimuth, hover state, and barrel button packets from the touch controller frames alongside finger contacts.
2. Publish a Digitizer Pen HID collection (`0x0D / 0x02`) through `ShengHidInput` with synchronized palm rejection so resting hands do not interrupt stylus strokes.
3. Verify hover tracking, pressure curves, barrel button events, and clean transition between pen and multi-finger touch.

## 6. Adapt a keyboard cover and trackpad

A cover whose controller sits on I2C reaches the system as one `IOHIDDevice`.
On macOS and iPadOS, the trackpad can expose **native Apple `MTCompactV7` multitouch** packets (enabling native macOS/iPadOS multi-finger gestures such as two-finger scroll, pinch-to-zoom, and Mission Control swipes) or standard HID Touch Pad collections (`0x0D / 0x05`) for iPadOS `SmartCoverServiceFilter`:

- For iPadOS `SmartCoverServiceFilter`: expose Keyboard (`1/6`), Touch Pad (`0x0D/0x05`), and Finger (`0x0D/0x22`) Application/Physical collections, a transport name not containing `test`, and X/Y physical extents in centimetres (unit `0x11`).
- For native Apple multitouch: emit `MTCompactV7` contact frames with calibrated sensor dimensions, finger IDs, touch state, and click button state so Apple's native multitouch gesture recognizer handles pointer motion and gestures directly.

Keyboard Power (keyboard page, usage `0x66`) as an input and a feature element
sets `KeyboardEnabled`; report 0 when the cover is folded or closed so the
system shows the on-screen keyboard.

Check the touchpad Y direction against the HID convention and send a touching
contact with Touch Valid 0 as lifted: the filter aborts `backboardd` when such a
palm is the last child of a frame.

The `sheng` reference loads the WN8030 RAM image through its boot ROM, reads one
68-byte frame per interrupt, and gates input with the hall sensors.
`keyboard=1` enables it.

**Expected result:** typing, Caps Lock, pointer, and multi-finger trackpad gestures work; folding
or closing the cover disables input; detaching removes the device.

## Next step

Rebuild through [Building](/building), record touch, buttons and keyboard separately, then
continue with [GPU adaptation](/porting/gpu).

For the arm64e public-source build path and its current linking/runtime limits, see [public-source driver builds](/porting/migration#source-drivers). Historical iOS 17 device results do not qualify this path.
