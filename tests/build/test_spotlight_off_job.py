"""The macOS runtime addon stages org.unixnu.spotlight-off.plist under Library/LaunchDaemons."""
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


class SpotlightOffJobTest(unittest.TestCase):
    def test_job_payload_and_shell_syntax(self):
        job = RUNTIME.spotlight_off_job()
        self.assertEqual(job['Label'], 'org.unixnu.spotlight-off')
        self.assertIs(job['RunAtLoad'], True)
        self.assertNotIn('KeepAlive', job)
        prog = job['ProgramArguments']
        self.assertEqual(prog[:2], ['/bin/sh', '-c'])
        self.assertIn('/private/var/db/.unixnu-spotlight-enable', prog[2])
        self.assertIn('/usr/bin/mdutil -a -i off', prog[2])
        subprocess.run(['/bin/sh', '-n', '-c', prog[2]], check=True)

    def test_opt_in_marker_skips_mdutil_logic(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            marker = root / 'enable'
            ran = root / 'ran'
            script = (
                RUNTIME.spotlight_off_job()['ProgramArguments'][2]
                .replace('/private/var/db/.unixnu-spotlight-enable', str(marker))
                .replace('/usr/bin/mdutil -a -i off', f'touch {ran}')
            )
            marker.write_text('')
            subprocess.run(['/bin/sh', '-c', script], check=True)
            self.assertFalse(ran.exists())
            marker.unlink()
            subprocess.run(['/bin/sh', '-c', script], check=True)
            self.assertTrue(ran.exists())

    def test_addon_packing_roundtrip_under_library_launchdaemons(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            base_addon = root / 'base.bin'
            out_addon = root / 'out.bin'
            ADDON.write(base_addon, [('bin/dummy', 0o755, b'#!/bin/sh\n')])
            jobs_dir = root / 'daemons'
            jobs_dir.mkdir()
            expected = RUNTIME.spotlight_off_job()
            (jobs_dir / 'org.unixnu.spotlight-off.plist').write_bytes(plistlib.dumps(expected, fmt=plistlib.FMT_XML))
            subprocess.run(
                [sys.executable, str(ROOT / 'scripts/addon-add-dir.py'),
                 str(base_addon), str(out_addon), 'Library/LaunchDaemons', str(jobs_dir)],
                check=True, capture_output=True, text=True,
            )
            entries = {name: (mode, body) for name, mode, body in ADDON.read(out_addon)}
            key = 'Library/LaunchDaemons/org.unixnu.spotlight-off.plist'
            self.assertIn(key, entries)
            mode, body = entries[key]
            self.assertEqual(mode, 0o644)
            self.assertEqual(plistlib.loads(body), expected)


if __name__ == '__main__':
    unittest.main()
