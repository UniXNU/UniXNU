# Novatek NT36532E touch driver

Start with the [adaptation procedure](/porting/input) for board inputs, source changes, build integration and verification order.

ShengNovatekTouch is an independent UniXNU module, included by UniXNU-sheng. It is a complete touch and active stylus driver for the Novatek NT36532E controller (supporting Xiaomi Focus Pen / Smart Pen Gen 2 packets alongside finger contacts) and a worked example for new touch drivers.

| Repository | Path | Contents |
| --- | --- | --- |
| [ShengNovatekTouch](https://github.com/UniXNU/ShengNovatekTouch) | `NvtTouchCore.c` | Pure touch processing |
| ShengNovatekTouch | `NvtProtocol.c` | Controller protocol |
| ShengNovatekTouch | `NvtProtocol.h` | Protocol constants and bus interface |
| [QcomGeniSpi](https://github.com/UniXNU/QcomGeniSpi) | `GeniSpi.c` | GENI SPI engine |
| [UniXNU-sheng](https://github.com/UniXNU/UniXNU-sheng) | `package/TouchBoard.h` | Board constants and clock helpers |
| UniXNU-sheng | `package/TouchProbe.cpp` | Kernel probe and frame loop |
| UniXNU-sheng | `package/TouchBoardTests.c` | Host tests for the board helpers |
| [ShengHidInput](https://github.com/UniXNU/ShengHidInput) | `NativeHidInput.cpp` | HID digitizer source |

## Two layers

The driver separates pure logic from hardware access.

```
NvtTouchCore.c      matrix to contacts, no allocation, no I/O
NvtProtocol.c       chip identification, firmware, frames, through nvt_bus
TouchProbe.cpp      MMIO, clocks, pins, DMA, SMMU, threads
NativeHidInput.cpp  contacts to HID reports
```

The pure core and the protocol take a `struct nvt_bus`:

```c
struct nvt_bus {
  void *ctx;
  int (*xfer)(void *ctx, const uint8_t *tx, uint8_t *rx, size_t len);
  void (*delay_ms)(void *ctx, unsigned ms);
};
```

The host tests supply a fake bus. The kernel probe supplies the GENI SPI transfer.

## Touch processing

`NvtTouchCore.c` processes a 40 by 60 matrix of 16-bit values:

1. Use the first type 2 matrix or the per-node median of 72 type 4 matrices as the baseline.
2. Group nodes above the noise floor by local maximum after baseline subtraction.
3. Check the positive and negative areas and region sizes for palms. Compute weighted centroids.
4. Adapt to grounding conditions with six levels of sensitivity and a down threshold from 180 to 300.
5. Report on the first qualifying scan when the peak reaches the down threshold and at least two nodes in its region exceed the noise floor. Reject grips within 67 pixels of the edge spanning at least nine active border nodes.
6. Track contacts by ID and apply a One Euro filter per axis. Adjust the baseline every ten quiet scans.

During a pinch, distinct peaks assigned to established fingers stay separate. A quiet matrix releases the contacts. A partial dropout can retain the last reported position for up to three scans and rejoin near the predicted position.

The core has no allocation. Its scratch arrays live in `struct nvt_touch_core`, which the probe allocates once. The comments record why: kernel thread stacks are 16 KiB and the scratch is larger.

## Controller protocol

`NvtProtocol.c` provides:

| Function | Purpose |
| --- | --- |
| `nvt_identify` | Read the chip id and select the map |
| `nvt_fw_parse` | Parse the firmware image into ILM and DLM parts |
| `nvt_download_firmware` | Reset the bootloader, write the parts, verify the SRAM |
| `nvt_start_scanning` | Read the firmware version and matrix geometry |
| `nvt_peek_frame_header` | Read the 64-byte THP preview |
| `nvt_read_frame` | Read a complete THP frame |
| `nvt_frame_header_valid` | Reject a torn frame |
| `nvt_frame_matrix` | Decode the matrix |

The transfer length, read maximum and frame length are constants from the vendor protocol.

## Board constants

`TouchBoard.h` holds every address and bit with a source comment:

| Group | Examples |
| --- | --- |
| QUP wrapper and serial engine | Base addresses and sizes |
| SMMU | Stream ID and apps SMMU base |
| GCC | Vote registers, halt registers, DFS levels |
| TLMM | GPIO numbers, function, drive strength |
| SPI | Mode and maximum frequency |

The clock helpers are pure functions. `tb_choose_clock` selects the DFS level and divider that give the highest rate not above the target. The host tests cover the divider arithmetic.

## Probe stages

The probe is off by default. The boot argument `touch=<n>` selects a stage:

| Stage | Work |
| --- | --- |
| 1 | Read GCC branches, DFS levels, pins and the serial engine identity |
| 2 | Vote and wait for the QUP clocks, configure the pins |
| 3 | Initialize GENI SPI, select the clock, identify the chip |
| 4 | Download the firmware, start scanning, process frames |

Each stage reports on the diagnostic page. The first failure stops the sequence.

## Hardware path

1. Vote for GPLL0 and the QUP branches in GCC.
2. Wait for the branch clocks to leave the off state.
3. Configure the SPI pins in TLMM.
4. Map the QUP wrapper and the serial engine.
5. Initialize GENI SPI.
6. Select the DFS level and divider.
7. Allocate a physically contiguous DMA buffer.
8. Map the buffer through the apps SMMU with a bypass stream.
9. Maintain the cache around each transfer.
10. Reset the touch bootloader and download the firmware.
11. On a GPIO 25 rising edge, check the THP counter, read a fresh frame and publish contacts.

The SMMU mapping follows the same bypass model as the UFS driver. The DMA buffer is cached, and the driver performs explicit clean and invalidate operations around each transfer.

## HID publication

The probe publishes contacts through globals:

```c
volatile uint32_t native_touch_seq;
volatile uint32_t native_touch_count;
volatile int native_touch_xs[NVT_SLOTS];
volatile int native_touch_ys[NVT_SLOTS];
volatile int native_touch_ids[NVT_SLOTS];
```

The writer increments the sequence before and after the update, so the reader detects a torn snapshot. `ShengHidInput` reads the snapshot and emits digitizer reports.

On sheng, enable `tlog=1` with diagnostic export to capture `kernel.touchpath.bin`.
Run `python3 scripts/decode-sheng-touchpath.py kernel.touchpath.bin --jsonl paths.jsonl` from the device repository.
Each row follows a physical contact from its first observed centroid in units of 0.1 panel pixel.
It includes raw and filtered displacement, holds, release, edge classification and the HID submission result.
The three uptime timestamps mark the most recent IRQ before reading, completion of the SPI read and return from publishing the contact set.
They can be compared with display flips in `kernel.rings.txt`.

## Adapting the example

1. Keep the pure processing layer separate from the bus.
2. Put every board constant in a header with its source.
3. Run the existing host checks for the reused processing and clock helpers.
4. Add a staged boot argument so each hardware step is observable.
5. Publish contacts through a sequence counter and a fixed size snapshot.
6. Keep the driver off by default until a boot log shows each stage.

## Next steps

- [XNU drivers](/drivers/xnu-drivers)
- [Device tree matching](/drivers/device-tree-matching)
- [Reference device record](/devices/sheng)
