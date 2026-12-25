#!/usr/bin/env python3
"""Host tests for apfs_boot_util and SIP-safe SecureToken disable LaunchDaemon."""
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'scripts/macos-boot-shims/apfs_boot_util.c'
RUNTIME_SCRIPT = ROOT / 'scripts/build-boot-runtime.py'


def load_build_boot_runtime():
    spec = importlib.util.spec_from_file_location('build_boot_runtime', RUNTIME_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ApfsBootUtilAndSecureTokenJobTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmpdir = tempfile.TemporaryDirectory()
        cls.exe = Path(cls.tmpdir.name) / 'apfs_boot_util_test'
        subprocess.run(
            ['clang', '-O2', '-Wall', '-Wextra', '-Werror', str(SRC), '-o', str(cls.exe)],
            check=True,
        )
        cls.runtime = load_build_boot_runtime()

    @classmethod
    def tearDownClass(cls):
        cls.tmpdir.cleanup()

    def test_apfs_boot_util_succeeds_without_dslocal_writes(self):
        res = subprocess.run([str(self.exe), '2'], check=True, capture_output=True, text=True)
        self.assertIn('phase 2', res.stderr)

    def test_securetoken_disable_job_migrates_only_eligible_local_users(self):
        job = self.runtime.securetoken_disable_job()
        self.assertEqual(job['Label'], 'org.unixnu.securetoken-disable')
        self.assertIs(job['RunAtLoad'], True)
        self.assertEqual(job['ProgramArguments'][:2], ['/bin/sh', '-c'])

        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            state_file = tmp / 'state.json'
            state = {
                'list_fail_count': 2,
                'users': {
                    'root': {'uid': 0, 'auth': [';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>']},
                    '_spotlight': {'uid': 200, 'auth': [';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>']},
                    'nobody': {'uid': 4294967294, 'auth': []},
                    'unixnu': {
                        'uid': 501,
                        'auth': [
                            ';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>',
                            ';Kerberosv5;;unixnu@LKDC:SHA1.TEST;LKDC:SHA1.TEST;',
                        ],
                    },
                    'alice': {
                        'uid': 502,
                        'auth': [
                            ';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>',
                            ';DisabledTags;Kerberosv5;SecureToken',
                        ],
                    },
                    'bob': {
                        'uid': 503,
                        'auth': [
                            ';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>',
                            ';SecureToken;GUID-1234',
                        ],
                    },
                    'carol': {
                        'uid': 504,
                        'auth': [
                            ';ShadowHash;HASHLIST:<SALTED-SHA512-PBKDF2>',
                            ';OTI;GUID-5678',
                        ],
                    },
                },
                'appends': [],
            }
            state_file.write_text(json.dumps(state), encoding='utf-8')

            mock_dscl = tmp / 'mock-dscl'
            mock_dscl.write_text(
                '#!/usr/bin/env python3\n'
                'import json, sys\n'
                f'STATE = {str(state_file)!r}\n'
                'data = json.loads(open(STATE).read())\n'
                'args = sys.argv[1:]\n'
                'if args == [".", "-list", "/Users", "UniqueID"]:\n'
                '    if data["list_fail_count"] > 0:\n'
                '        data["list_fail_count"] -= 1\n'
                '        open(STATE, "w").write(json.dumps(data))\n'
                '        sys.exit(1)\n'
                '    for name, info in data["users"].items():\n'
                '        print(f"{name:20s} {info[\'uid\']}")\n'
                '    sys.exit(0)\n'
                'if len(args) == 4 and args[0] == "." and args[1] == "-read" and args[3] == "AuthenticationAuthority":\n'
                '    name = args[2].removeprefix("/Users/")\n'
                '    auth = data["users"].get(name, {}).get("auth", [])\n'
                '    if not auth:\n'
                '        sys.exit(1)\n'
                '    print("AuthenticationAuthority: " + " ".join(auth))\n'
                '    sys.exit(0)\n'
                'if len(args) == 5 and args[0] == "." and args[1] == "-append" and args[3] == "AuthenticationAuthority":\n'
                '    name = args[2].removeprefix("/Users/")\n'
                '    data["users"][name]["auth"].append(args[4])\n'
                '    data["appends"].append([name, args[4]])\n'
                '    open(STATE, "w").write(json.dumps(data))\n'
                '    sys.exit(0)\n'
                'sys.exit(2)\n',
                encoding='utf-8',
            )
            mock_dscl.chmod(mock_dscl.stat().st_mode | stat.S_IXUSR)

            mock_sleep = tmp / 'mock-sleep'
            mock_sleep.write_text('#!/bin/sh\nexit 0\n', encoding='utf-8')
            mock_sleep.chmod(mock_sleep.stat().st_mode | stat.S_IXUSR)

            env = dict(os.environ, UNIXNU_DSCL=str(mock_dscl), UNIXNU_SLEEP=str(mock_sleep))
            subprocess.run(job['ProgramArguments'], env=env, check=True)

            after = json.loads(state_file.read_text(encoding='utf-8'))
            self.assertEqual(after['list_fail_count'], 0)
            self.assertEqual(after['appends'], [['unixnu', ';DisabledTags;SecureToken']])
            self.assertIn(';DisabledTags;SecureToken', after['users']['unixnu']['auth'])

            # Second run must be a clean idempotent no-op.
            subprocess.run(job['ProgramArguments'], env=env, check=True)
            after2 = json.loads(state_file.read_text(encoding='utf-8'))
            self.assertEqual(after2['appends'], [['unixnu', ';DisabledTags;SecureToken']])


if __name__ == '__main__':
    unittest.main()
