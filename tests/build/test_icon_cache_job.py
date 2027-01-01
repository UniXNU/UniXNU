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

    def test_ignores_unstable_binary_hash_and_reordering_but_invalidates_semantic_fields(self):
        import json
        base = {
            'driver': 'NativeAdrenoMetalV2',
            'driver_rev': '2fae0f52b038b81b7ad6a103e4c556c476a483f9',
            'mesa_compiler_commit': '85fda3b36405bcaea8bffc64aa4f2651dc90770d',
            'build_mode': 'release',
            'target': 'macos27',
            'air_cache_tar_sha256': 'adf04fdd4ef1a8d402f61f2d3a5e272bde2a32611b59a082dcbee6b6290da99a',
            'unsigned_executable_sha256': 'd8340299' + '0' * 56,
        }
        self.stores()
        self.build(json.dumps(base, indent=2) + '\n')
        self.assertEqual(self.clear(), 0)
        stamp1 = (self.root / STAMP).read_text().strip()

        # Rebuilt binary hash + key order + whitespace change must NOT clear stores or rewrite stamp.
        system, index, user, _, _ = self.stores()
        reordered = dict(reversed(list(base.items())))
        reordered['unsigned_executable_sha256'] = 'a3d80a68' + '1' * 56
        reordered['linked_dylibs'] = ['/usr/lib/libSystem.B.dylib']
        self.build(json.dumps(reordered))
        self.assertEqual(self.clear(), 0)
        self.assertTrue(system.exists() and index.exists() and user.exists())
        self.assertEqual((self.root / STAMP).read_text().strip(), stamp1)

        # Changing any semantic field (including -dirty on driver_rev) MUST clear stores and update stamp.
        for key, value in [
            ('driver', 'NativeAdrenoMetalV3'),
            ('driver_rev', base['driver_rev'] + '-dirty'),
            ('mesa_compiler_commit', 'deadbeef' + '0' * 32),
            ('build_mode', 'debug'),
            ('target', 'ipados27'),
            ('air_cache_tar_sha256', 'cafebabe' + '0' * 56),
        ]:
            system, index, user, _, _ = self.stores()
            changed = dict(base)
            changed[key] = value
            self.build(json.dumps(changed))
            self.assertEqual(self.clear(), 0, key)
            self.assertFalse(system.exists() or index.exists() or user.exists(), key)
            self.assertNotEqual((self.root / STAMP).read_text().strip(), stamp1, key)
            # Reset to base so each case compares against stamp1.
            self.build(json.dumps(base))
            self.assertEqual(self.clear(), 0, key)

    def test_corrupt_gpu_build_json_fails_closed_without_clearing(self):
        for label, bad in [
            ('syntax', '{not-valid-json'),
            ('empty', ''),
            ('whitespace', ' \n\t '),
            ('trailing-comma', '{"driver":"x",}'),
            ('multi-doc', '{"driver":"x"}{"driver":"y"}'),
            ('non-object', '["x"]'),
            ('utf16', b'{"driver":"x"}'.decode('ascii').encode('utf-16')),
            ('nan', '{"driver":NaN}'),
            ('leading-zero', '{"driver":01}'),
            ('embedded-nul', b'{"driver":"x"}\x00{"driver":"y"}'),
            ('bad-utf8', b'{"driver":"\xff"}'),
            ('plus-num', '{"driver":+1}'),
            ('trailing-dot', '{"driver":1.}'),
            ('leading-dot', '{"driver":.2}'),
        ]:
            system, index, user, _, _ = self.stores()
            path = self.root / BUILD
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(bad, bytes):
                path.write_bytes(bad)
            else:
                path.write_text(bad)
            self.assertNotEqual(self.clear(), 0, label)
            self.assertTrue(system.exists() and index.exists() and user.exists(), label)
            self.assertFalse((self.root / STAMP).exists(), label)

        # Valid RFC 8259 JSON with \u0000 and 1e400 MUST succeed.
        for label, valid in [
            ('escaped-nul', '{"driver":"x","meta":"\\u0000"}'),
            ('large-exp', '{"driver":"x","meta":1e400}'),
        ]:
            self.build(valid)
            self.assertEqual(self.clear(), 0, label)

    def test_null_and_typed_semantic_values_distinguished(self):
        import json
        unseeded = {
            'driver': 'NativeAdrenoMetalV2',
            'driver_rev': '2fae0f52b038b81b7ad6a103e4c556c476a483f9',
            'mesa_compiler_commit': '85fda3b36405bcaea8bffc64aa4f2651dc90770d',
            'build_mode': 'release',
            'target': 'macos27',
            'air_cache_tar_sha256': None,
            'unsigned_executable_sha256': '1' * 64,
        }
        # Valid JSON containing null must succeed.
        self.stores()
        self.build(json.dumps(unseeded))
        self.assertEqual(self.clear(), 0)
        stamps = {'null': (self.root / STAMP).read_text().strip()}
        for label, val in [
            ('missing', ...),
            ('str-null', 'null'),
            ('str-1', '1'),
            ('int-1', 1),
            ('float-1', 1.0),
            ('float-eps', 1.0000000001),
            ('bool-true', True),
            ('str-true', 'true'),
            ('newline-x', 'x'),
            ('newline-x-nl', 'x\n'),
            ('array-1', ['a']),
            ('dict-a', {'a': 1}),
        ]:
            d = dict(unseeded)
            if val is ...:
                d.pop('air_cache_tar_sha256')
            else:
                d['air_cache_tar_sha256'] = val
            self.stores()
            self.build(json.dumps(d))
            self.assertEqual(self.clear(), 0, label)
            st = (self.root / STAMP).read_text().strip()
            self.assertNotIn(st, stamps.values(), f'{label} collided with {stamps}')
            stamps[label] = st

        # Nested dict key order produces identical stamp.
        d1 = dict(unseeded, air_cache_tar_sha256={'a': 1, 'b': 2})
        d2 = dict(unseeded, air_cache_tar_sha256={'b': 2, 'a': 1})
        self.build(json.dumps(d1))
        self.assertEqual(self.clear(), 0)
        s1 = (self.root / STAMP).read_text().strip()
        self.build(json.dumps(d2))
        self.assertEqual(self.clear(), 0)
        self.assertEqual((self.root / STAMP).read_text().strip(), s1)

        # Cross-field newline injection must NOT collide.
        c1 = {'driver': 'x', 'driver_rev': '1', 'mesa_compiler_commit': 'y\ndriver_rev=string:z\nmesa_compiler_commit=string:t'}
        c2 = {'driver': 'x\ndriver_rev=integer:1\nmesa_compiler_commit=string:y', 'driver_rev': 'z', 'mesa_compiler_commit': 't'}
        self.build(json.dumps(c1))
        self.assertEqual(self.clear(), 0)
        sc1 = (self.root / STAMP).read_text().strip()
        self.build(json.dumps(c2))
        self.assertEqual(self.clear(), 0)
        self.assertNotEqual((self.root / STAMP).read_text().strip(), sc1)

if __name__ == '__main__':
    unittest.main()
