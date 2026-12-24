#!/usr/bin/env python3
"""Host tests for apfs_boot_util SecureToken migration on existing macOS Data volumes."""
import os
from pathlib import Path
import plistlib
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'scripts/macos-boot-shims/apfs_boot_util.c'


class ApfsBootUtilTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmpdir = tempfile.TemporaryDirectory()
        cls.exe = Path(cls.tmpdir.name) / 'apfs_boot_util_test'
        subprocess.run(
            ['clang', '-O2', '-Wall', '-Wextra', '-Werror',
             '-fsanitize=address,undefined', '-DUNIXNU_APFS_BOOT_UTIL_TEST=1',
             '-framework', 'CoreFoundation', str(SRC), '-o', str(cls.exe)],
            check=True,
        )

    @classmethod
    def tearDownClass(cls):
        cls.tmpdir.cleanup()

    def run_util(self, dslocal_dir):
        env = dict(os.environ, UNIXNU_TEST_DSLOCAL_DIR=str(dslocal_dir))
        return subprocess.run([str(self.exe), '2'], env=env, check=True,
                              capture_output=True, text=True)

    def test_migrates_existing_local_user_and_removes_stale_access_token(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            users = root / 'users'
            users.mkdir()
            (root / 'secureaccesstoken.plist').write_bytes(b'stale-token')
            unixnu_orig = {
                'name': ['unixnu'],
                'uid': ['501'],
                'authentication_authority': [
                    ';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>',
                    ';Kerberosv5;;unixnu@LKDC:SHA1.TEST;LKDC:SHA1.TEST;',
                ],
                'ShadowHashData': [b'fake-hash-bytes'],
            }
            root_orig = {
                'name': ['root'],
                'uid': ['0'],
                'authentication_authority': [';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>'],
            }
            sys_orig = {
                'name': ['_spotlight'],
                'uid': ['200'],
                'authentication_authority': [';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>'],
            }
            already_orig = {
                'name': ['alice'],
                'uid': ['502'],
                'authentication_authority': [
                    ';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>',
                    ';DisabledTags;Kerberosv5;SecureToken',
                ],
            }
            (users / 'unixnu.plist').write_bytes(plistlib.dumps(unixnu_orig, fmt=plistlib.FMT_BINARY))
            (users / 'root.plist').write_bytes(plistlib.dumps(root_orig, fmt=plistlib.FMT_BINARY))
            (users / '_spotlight.plist').write_bytes(plistlib.dumps(sys_orig, fmt=plistlib.FMT_BINARY))
            (users / 'alice.plist').write_bytes(plistlib.dumps(already_orig, fmt=plistlib.FMT_BINARY))
            (users / 'broken.plist').write_bytes(b'not-a-plist')

            res = self.run_util(root)
            self.assertIn('disabled SecureToken on unixnu.plist', res.stderr)
            self.assertFalse((root / 'secureaccesstoken.plist').exists())

            unixnu = plistlib.loads((users / 'unixnu.plist').read_bytes())
            self.assertEqual(
                unixnu['authentication_authority'],
                unixnu_orig['authentication_authority'] + [';DisabledTags;SecureToken'],
            )
            self.assertEqual(unixnu['ShadowHashData'], [b'fake-hash-bytes'])
            self.assertEqual((users / 'unixnu.plist').stat().st_mode & 0o777, 0o600)

            # System users and already-disabled users stay untouched.
            self.assertEqual(plistlib.loads((users / 'root.plist').read_bytes()), root_orig)
            self.assertEqual(plistlib.loads((users / '_spotlight.plist').read_bytes()), sys_orig)
            self.assertEqual(plistlib.loads((users / 'alice.plist').read_bytes()), already_orig)

            # Second run is a clean idempotent no-op.
            res2 = self.run_util(root)
            self.assertNotIn('disabled SecureToken', res2.stderr)
            self.assertEqual(
                plistlib.loads((users / 'unixnu.plist').read_bytes())['authentication_authority'],
                unixnu['authentication_authority'],
            )

    def test_preserves_active_securetoken_user_and_access_token(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            users = root / 'users'
            users.mkdir()
            (root / 'secureaccesstoken.plist').write_bytes(b'active-token')
            tok_orig = {
                'name': ['bob'],
                'uid': ['501'],
                'authentication_authority': [
                    ';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>',
                    ';SecureToken;GUID-1234',
                ],
            }
            (users / 'bob.plist').write_bytes(plistlib.dumps(tok_orig, fmt=plistlib.FMT_BINARY))

            res = self.run_util(root)
            self.assertNotIn('disabled SecureToken', res.stderr)
            self.assertTrue((root / 'secureaccesstoken.plist').exists())
            self.assertEqual(plistlib.loads((users / 'bob.plist').read_bytes()), tok_orig)

    def test_missing_directory_still_succeeds(self):
        with tempfile.TemporaryDirectory() as d:
            self.run_util(Path(d) / 'does-not-exist')


if __name__ == '__main__':
    unittest.main()
