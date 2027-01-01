# SmartPalm (community)

[SmartPalm](https://github.com/Frederic711/SmartPalm) is a header-only C++17
component maintained by [Frederic711](https://github.com/Frederic711).
It compares a fingertip's travel with a nearby palm's travel. It only reviews
ambiguous contacts the driver has **not** reported. Ordinary fingers and
definite palms stay on the driver's existing path.

## Run the host check

Use Git, CMake 3.16+ and a C++17 compiler. From an empty working directory,
check out the revision pinned in `components.toml`:

```sh
git clone --no-checkout https://github.com/Frederic711/SmartPalm.git
cd SmartPalm
git checkout --detach dec46efcaa946b35187ade2acf3cb52ab5b74e87
cmake -S . -B build
cmake --build build --parallel
(cd build && ctest --output-on-failure)
```

Expect the candidate, motion and comparison tests to pass. The
[optional two-controller replay](https://github.com/Frederic711/SmartPalm/tree/dec46efcaa946b35187ade2acf3cb52ab5b74e87/ports/host)
also requires a C compiler and two external source trees. In both synthetic
fixtures the independent swipe produced seven relative moves after the anchor;
the moving grip produced none. The Novatek observer estimates a palm centre
from internal region labels, not the public `nvt_contact` output. These are
host checks, not device qualification.

## Connect a port

1. Require measured contacts with stable identities, a palm reference or
   recent palm history, and a separate relative-motion path. A live palm with
   no match is unresolved, not history. Calibrate distance and timing in the port.
2. Add `SmartPalm` to the profile's full [component list](/reference/components).
   Check `./unixnu status --json` in the main checkout. The board build must add
   `drivers/SmartPalm/include` in the assembled tree and include
   `<smartpalm/motion.hpp>`. The embedded component produces no archive and
   does not enable itself.
3. Use one `smartpalm::MotionContact` per candidate. Give each physical contact
   and input target a generation. Anchor at the accepted position; forward
   only subsequent deltas. Do not feed the recovered track to a tap or drag
   recognizer. Finish on lift, lost tracking, hard rejection or route change.
   A stop is not a button release.

Return to the [paired swipe check](/porting/input#near-palm) and record
hardware results separately for each orientation.
