"""The macOS runtime addon stages AirPlay software-encoder preferences under Library/Preferences."""
from pathlib import Path
import importlib.util
import plistlib
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('build_boot_runtime', ROOT / 'scripts/build-boot-runtime.py')
RUNTIME = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNTIME)

ADDON_SPEC = importlib.util.spec_from_file_location('addon_add_dir', ROOT / 'scripts/addon-add-dir.py')
ADDON = importlib.util.module_from_spec(ADDON_SPEC)
ADDON_SPEC.loader.exec_module(ADDON)


class AirPlaySwEncoderPrefsTest(unittest.TestCase):
    def test_default_preference_payloads(self):
        prefs = RUNTIME.airplay_sw_encoder_prefs()
        self.assertEqual(set(prefs.keys()), {'com.apple.airplay.plist', 'com.apple.coremedia.plist'})
        self.assertIs(prefs['com.apple.airplay.plist']['AVConfBasedMirroringSenderAllowAllDevices'], False)
        self.assertIs(prefs['com.apple.airplay.plist']['AVConfBasedMirroringReceiverAllowAllDevices'], False)
        self.assertIs(prefs['com.apple.airplay.plist']['receiverSupports444'], False)
        cm = prefs['com.apple.coremedia.plist']
        self.assertIs(cm['wirelessdisplay_enable_hw_acc'], False)
        self.assertEqual(cm['wirelessdisplay_encoder_codec_type'], 'avc1')
        self.assertEqual(cm['wirelessdisplay_encoder_input_pixel_format'], '420f')
        self.assertEqual(cm['wirelessdisplay_writeback_pixel_format'], '420f')
        self.assertEqual(cm['wirelessdisplay_encoderusage'], 'facetime')
        self.assertIs(type(cm['wirelessdisplay_encodermaxframes']), int)
        self.assertEqual(cm['wirelessdisplay_encodermaxframes'], 8)

    def test_addon_packing_roundtrip_under_library_preferences(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            base_addon = root / 'base.bin'
            out_addon = root / 'out.bin'
            ADDON.write(base_addon, [('bin/dummy', 0o755, b'#!/bin/sh\n')])
            prefs_dir = root / 'prefs'
            prefs_dir.mkdir()
            for name, body in RUNTIME.airplay_sw_encoder_prefs().items():
                (prefs_dir / name).write_bytes(plistlib.dumps(body, fmt=plistlib.FMT_XML))
            subprocess.run(
                [sys.executable, str(ROOT / 'scripts/addon-add-dir.py'),
                 str(base_addon), str(out_addon), 'Library/Preferences', str(prefs_dir)],
                check=True, capture_output=True, text=True,
            )
            entries = {name: (mode, body) for name, mode, body in ADDON.read(out_addon)}
            for fname, expected in RUNTIME.airplay_sw_encoder_prefs().items():
                key = f'Library/Preferences/{fname}'
                self.assertIn(key, entries)
                mode, body = entries[key]
                self.assertEqual(mode, 0o644)
                self.assertEqual(plistlib.loads(body), expected)


if __name__ == '__main__':
    unittest.main()
