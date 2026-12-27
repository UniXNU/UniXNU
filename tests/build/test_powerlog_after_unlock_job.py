"""The macOS runtime addon stages org.unixnu.powerlog-after-unlock.plist under Library/LaunchDaemons."""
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


class PowerlogAfterUnlockJobTest(unittest.TestCase):
    def test_job_payload_and_shell_syntax(self):
        job = RUNTIME.powerlog_after_unlock_job()
        self.assertEqual(job['Label'], 'org.unixnu.powerlog-after-unlock')
        self.assertIs(job['RunAtLoad'], True)
        self.assertNotIn('KeepAlive', job)
        prog = job['ProgramArguments']
        self.assertEqual(prog[:2], ['/bin/sh', '-c'])
        self.assertIn('/usr/bin/who', prog[2])
        self.assertIn('/usr/bin/pgrep -x PerfPowerServices', prog[2])
        self.assertIn('CurrentPowerlog.PLSQL', prog[2])
        self.assertIn('/bin/kill "$pid"', prog[2])
        subprocess.run(['/bin/sh', '-n', '-c', prog[2]], check=True)

    def test_addon_packing_roundtrip_under_library_launchdaemons(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            base_addon = root / 'base.bin'
            out_addon = root / 'out.bin'
            ADDON.write(base_addon, [('bin/dummy', 0o755, b'#!/bin/sh\n')])
            jobs_dir = root / 'daemons'
            jobs_dir.mkdir()
            expected = RUNTIME.powerlog_after_unlock_job()
            (jobs_dir / 'org.unixnu.powerlog-after-unlock.plist').write_bytes(
                plistlib.dumps(expected, fmt=plistlib.FMT_XML))
            subprocess.run(
                [sys.executable, str(ROOT / 'scripts/addon-add-dir.py'),
                 str(base_addon), str(out_addon), 'Library/LaunchDaemons', str(jobs_dir)],
                check=True, capture_output=True, text=True,
            )
            entries = {name: (mode, body) for name, mode, body in ADDON.read(out_addon)}
            key = 'Library/LaunchDaemons/org.unixnu.powerlog-after-unlock.plist'
            self.assertIn(key, entries)
            mode, body = entries[key]
            self.assertEqual(mode, 0o644)
            self.assertEqual(plistlib.loads(body), expected)


if __name__ == '__main__':
    unittest.main()
