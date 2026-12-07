#!/usr/bin/env python3
"""Check the macOS 27.3 AppleTopCaseDriverV2 prelink root and dangling personality pruning."""
import os
from pathlib import Path
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[2]
PROFILE_DIR = ROOT / 'profiles/os/macos-27.3-26C5035r'


class Macos27TrackpadTest(unittest.TestCase):
    def test_apple_topcase_v2_prelink_roots(self):
        profile = tomllib.loads((PROFILE_DIR / 'profile.toml').read_text())
        roots = profile['kernel']['prelink']['roots']
        self.assertIn('com.apple.driver.AppleTopCaseDriverV2', roots)
        self.assertIn('com.apple.driver.AppleMultitouchDriver', roots)
        self.assertIn('com.apple.driver.AppleTopCaseHIDEventDriver', roots)
        self.assertNotIn('com.apple.driver.AppleActuatorDriver', roots)
        self.assertNotIn('com.apple.driver.AppleUSBTopCaseDriver', roots)

    def test_apple_topcase_v2_dangling_personalities_pruned_when_kernelcache_present(self):
        kc_env = os.environ.get('UNIXNU_KERNELCACHE_DECOMPRESSED')
        kc_path = Path(kc_env) if kc_env else (ROOT / 'out/ipsw/26C5035r/kernelcache.decompressed')
        prelink_env = os.environ.get('UNIXNU_XNU_PRELINK_DIR')
        prelink_dir = Path(prelink_env) if prelink_env else (ROOT / 'kits/XnuPrelink')
        if not kc_path.is_file() or not (prelink_dir / 'fileset_emit.py').is_file():
            return

        profile = tomllib.loads((PROFILE_DIR / 'profile.toml').read_text())
        roots = profile['kernel']['prelink']['roots']

        sys.path.insert(0, str(prelink_dir))
        try:
            from fileset_emit import dependency_closure, prelink_info, rebase_collection
            from kc_image import Image
        finally:
            if sys.path and sys.path[0] == str(prelink_dir):
                sys.path.pop(0)

        cache = Image(kc_path.read_bytes())
        closure = dependency_closure(cache, roots)
        rebased, _, _ = rebase_collection(cache, cache.base, closure=closure, roots=roots)
        _, meta = prelink_info(rebased)
        entries = {e['CFBundleIdentifier']: e for e in meta['_PrelinkInfoDictionary']}
        self.assertIn('com.apple.driver.AppleTopCaseDriverV2', entries)
        personalities = entries['com.apple.driver.AppleTopCaseDriverV2'].get('IOKitPersonalities', {})
        self.assertIn('Mac MTP MT - Mac17,11', personalities)
        self.assertIn('Mac MTP MT - TopCase - MTP', personalities)
        for name, item in personalities.items():
            target = item.get('CFBundleIdentifierKernel') or item.get('CFBundleIdentifier')
            self.assertNotIn(
                target,
                ('com.apple.driver.AppleActuatorDriver', 'com.apple.driver.AppleUSBTopCaseDriver'),
                f'dangling personality {name} -> {target} was not pruned',
            )
            if isinstance(target, str) and target != 'com.apple.kernel' and not target.startswith('com.apple.kpi.'):
                self.assertIn(target, closure, f'dangling personality {name} -> {target} outside closure')


if __name__ == '__main__':
    unittest.main()
