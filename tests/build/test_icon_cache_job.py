"""The macOS desktop image drops the icon stores once whenever the GPU plugin's build record changes."""
from pathlib import Path
import importlib.util
import os
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('build_boot_runtime', ROOT / 'scripts/build-boot-runtime.py')
RUNTIME = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNTIME)

BUILD = 'Library/GPUBundles/NativeAdrenoMetal.bundle/Contents/Resources/gpu-build.json'
SYSTEM_STORE = 'Library/Caches/com.apple.iconservices.store'
USER_CACHE = 'private/var/folders/qy/abc/C'
STAMP = 'private/var/db/unixnu/icon-cache-build'


class IconCacheJob(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)

    def tearDown(self):
        self.directory.cleanup()

    def stores(self):
        """The icon stores of the system and one user, another cache of that user, and the plugin's own cache of the agent."""
        paths = [self.root / SYSTEM_STORE / 'a.isdata', self.root / USER_CACHE / 'com.apple.iconservices/store.index',
                 self.root / USER_CACHE / 'com.apple.iconservices.store/b.isdata',
                 self.root / USER_CACHE / 'com.apple.dock.iconcache',
                 self.root / USER_CACHE / 'com.apple.iconservicesagent/com.apple.metal/m2v/pipelines.log']
        for path in paths:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('kept\n')
        return paths

    def build(self, text):
        path = self.root / BUILD
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def clear(self):
        command = RUNTIME.ICON_CACHE_FUNCTION + 'restart_icon_services() { :; }\nclear_stale_icon_caches "$1"'
        return subprocess.run(['/bin/sh', '-c', command, 'test', str(self.root)],
                              capture_output=True, text=True).returncode

    def test_stores_go_once_per_plugin_build_and_other_caches_stay(self):
        system, index, user, dock, pipelines = self.stores()
        self.build('{"component": "one"}\n')
        self.assertEqual(self.clear(), 0)
        self.assertFalse(system.exists() or index.exists() or user.exists())
        self.assertFalse((self.root / SYSTEM_STORE).exists())
        self.assertTrue(dock.exists() and pipelines.exists())
        self.assertTrue((self.root / STAMP).read_text().strip())

        system, index, user, _, _ = self.stores()
        self.assertEqual(self.clear(), 0)
        self.assertTrue(system.exists() and index.exists() and user.exists())

        self.build('{"component": "two"}\n')
        self.assertEqual(self.clear(), 0)
        self.assertFalse(system.exists() or index.exists() or user.exists())
        self.assertEqual(self.clear(), 0)

    def test_an_image_without_the_plugin_keeps_its_stores(self):
        paths = self.stores()
        self.assertEqual(self.clear(), 0)
        self.assertTrue(all(path.exists() for path in paths))
        self.assertFalse((self.root / STAMP).exists())

    def test_the_job_runs_as_root_at_boot_for_manual_sessions(self):
        job = RUNTIME.icon_cache_job()
        self.assertEqual(job['Label'], 'org.unixnu.icon-cache.generation')
        self.assertIs(job['RunAtLoad'], True)
        self.assertNotIn('UserName', job)
        self.assertEqual(job['ProgramArguments'][:2], ['/bin/sh', '-c'])
        command = job['ProgramArguments'][2]
        self.assertTrue(command.startswith(RUNTIME.ICON_CACHE_FUNCTION))
        self.assertIn('/private/var/ngpu/test/share/manual-session', command)


    def test_prunes_unreadable_zz_datavault_and_restarts_services(self):
        system, index, user, dock, pipelines = self.stores()
        zz = self.root / 'private/var/folders/zz'
        zz_sub = zz / 'zyxvpxvq6csfxvn_n0000000000000'
        zz_store = zz_sub / 'C/com.apple.iconservices.store/locked.isdata'
        zz_store.parent.mkdir(parents=True, exist_ok=True)
        zz_store.write_text('sip-protected\n')
        os.chmod(zz_sub, 0o000)
        os.chmod(zz, 0o000)
        try:
            self.build('{"component": "three"}\n')
            restarted = self.root / 'restarted.log'
            command = (
                RUNTIME.ICON_CACHE_FUNCTION
                + f'restart_icon_services() {{ printf "restarted\n" >> "{restarted}"; }}\n'
                + 'clear_stale_icon_caches "$1"'
            )
            res = subprocess.run(['/bin/sh', '-c', command, 'test', str(self.root)],
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f'stderr={res.stderr!r}')
            self.assertFalse(system.exists() or index.exists() or user.exists())
            self.assertTrue(dock.exists() and pipelines.exists())
            self.assertEqual(restarted.read_text().strip(), 'restarted')
            self.assertTrue((self.root / STAMP).read_text().strip())
            # Second run with identical build stamp is a no-op and does not restart again.
            res2 = subprocess.run(['/bin/sh', '-c', command, 'test', str(self.root)],
                                  capture_output=True, text=True)
            self.assertEqual(res2.returncode, 0)
            self.assertEqual(restarted.read_text().splitlines(), ['restarted'])
        finally:
            os.chmod(zz, 0o755)
            os.chmod(zz_sub, 0o755)
            self.assertTrue(zz_store.exists())

    def test_non_zz_unreadable_folder_fails_closed_without_stamp(self):
        self.stores()
        bad = self.root / 'private/var/folders/aa/unreadable'
        bad.mkdir(parents=True, exist_ok=True)
        os.chmod(bad, 0o000)
        try:
            self.build('{"component": "four"}\n')
            self.assertNotEqual(self.clear(), 0)
            self.assertFalse((self.root / STAMP).exists())
        finally:
            os.chmod(bad, 0o755)

    def test_skips_unreadable_sip_datavault_siblings_in_user_folder(self):
        system, index, user, dock, pipelines = self.stores()
        user_dir = user.parent.parent
        # Replicate real macOS SIP DataVault siblings inside user 0/ and C/ that broke find(1) in run-m49-full-1.
        dv_zero = user_dir / '0/com.apple.ScreenTimeAgent'
        dv_cache = user_dir / 'C/com.apple.WebKit.GPU.Sandbox'
        (dv_zero / 'locked').parent.mkdir(parents=True, exist_ok=True)
        (dv_zero / 'locked').write_text('sip\n')
        (dv_cache / 'locked').parent.mkdir(parents=True, exist_ok=True)
        (dv_cache / 'locked').write_text('sip\n')
        os.chmod(dv_zero, 0o000)
        os.chmod(dv_cache, 0o000)
        try:
            self.build('{"component": "six"}\n')
            restarted = self.root / 'restarted_dv.log'
            command = (
                RUNTIME.ICON_CACHE_FUNCTION
                + f'restart_icon_services() {{ printf "restarted\n" >> "{restarted}"; }}\n'
                + 'clear_stale_icon_caches "$1"'
            )
            res = subprocess.run(['/bin/sh', '-c', command, 'test', str(self.root)],
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f'stderr={res.stderr!r}')
            self.assertFalse(system.exists() or index.exists() or user.exists())
            self.assertTrue(dock.exists() and pipelines.exists())
            self.assertEqual(restarted.read_text().strip(), 'restarted')
            self.assertTrue((self.root / STAMP).read_text().strip())
        finally:
            os.chmod(dv_zero, 0o755)
            os.chmod(dv_cache, 0o755)
            self.assertTrue((dv_zero / 'locked').exists())
            self.assertTrue((dv_cache / 'locked').exists())

    def test_manual_session_gate_controls_execution(self):
        self.stores()
        self.build('{"component": "five"}\n')
        gate = self.root / 'private/var/ngpu/test/share/manual-session'
        gate.parent.mkdir(parents=True, exist_ok=True)
        job_cmd = RUNTIME.icon_cache_job()['ProgramArguments'][2]
        # Re-point the gate path and root into self.root to verify the exact gating expression.
        gated = (
            job_cmd
            .replace('/private/var/ngpu/test/share/manual-session', str(gate))
            .replace('clear_stale_icon_caches ""', 'restart_icon_services() { :; }\nclear_stale_icon_caches "$1"')
        )
        # Missing gate -> exit 0, caches untouched, no stamp
        res_missing = subprocess.run(['/bin/sh', '-c', gated, 'test', str(self.root)], capture_output=True, text=True)
        self.assertEqual(res_missing.returncode, 0)
        self.assertFalse((self.root / STAMP).exists())
        # Gate = 0 -> exit 0, caches untouched, no stamp
        gate.write_text('0\n')
        res_zero = subprocess.run(['/bin/sh', '-c', gated, 'test', str(self.root)], capture_output=True, text=True)
        self.assertEqual(res_zero.returncode, 0)
        self.assertFalse((self.root / STAMP).exists())
        # Gate = 1 -> clears caches and writes stamp
        gate.write_text('1\n')
        res_one = subprocess.run(['/bin/sh', '-c', gated, 'test', str(self.root)], capture_output=True, text=True)
        self.assertEqual(res_one.returncode, 0, f'stderr={res_one.stderr!r}')
        self.assertTrue((self.root / STAMP).read_text().strip())

if __name__ == '__main__':
    unittest.main()
