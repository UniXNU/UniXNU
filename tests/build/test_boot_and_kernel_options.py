"""Host-side checks for boot menu selection and Linux kernel target changes."""
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from unixnu import cli, config, kernel
from unixnu.util import Error


class BootMenuTests(unittest.TestCase):
    def test_theme_config_and_cli_precedence(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'UNIXNU_BOOT_MENU_THEME': ''}):
            path = Path(tmp) / 'local.toml'
            parser = cli.parser()
            command = ['build', 'payload', '--config', str(path)]
            for theme in ('default', 'oc-like', 'GRUB'):
                path.write_text(f'[build]\nboot_menu_theme = "{theme}"\n')
                args = parser.parse_args(command)
                config.load_build_options(args)
                self.assertEqual(args.boot_menu_theme, theme.lower())
            args = parser.parse_args(command + ['--boot-menu-theme', 'oc-like'])
            config.load_build_options(args)
            self.assertEqual(args.boot_menu_theme, 'oc-like')
            path.write_text('[build]\nboot_menu_theme = "unknown"\n')
            with self.assertRaisesRegex(Error, 'boot_menu_theme'):
                config.load_build_options(parser.parse_args(command))


class LinuxTargetTests(unittest.TestCase):
    def test_default_and_selected_target(self):
        ctx = SimpleNamespace(tree=Path('/build'))
        selected = {'UNIXNU_XNU_ARCH': 'arm64e', 'UNIXNU_IOS_VERSION': '27.0', 'UNIXNU_TOOLCHAIN': '/tools'}
        with patch.object(Path, 'exists', return_value=True):
            default = kernel.linux_env(ctx, {})
            custom = kernel.linux_env(ctx, selected)
        flag = '-fptrauth-function-pointer-type-discrimination'
        self.assertEqual(default['DARWIN_TRIPLE'], 'arm64-apple-ios17.0')
        self.assertEqual(default['UNIXNU_SDK_VERSION'], '17.0')
        self.assertNotIn(flag, default['CROSS_EXTRA_FLAGS'])
        self.assertEqual(custom['DARWIN_TRIPLE'], 'arm64e-apple-ios27.0')
        self.assertEqual(custom['UNIXNU_SDK_VERSION'], '27.0')
        self.assertEqual(custom['CROSS_CLANG'], '/tools/llvm/bin/clang')
        self.assertIn(flag, custom['CROSS_EXTRA_FLAGS'].split())

    def test_cc_kext_cache_tracks_arch_and_version(self):
        spec = importlib.util.spec_from_file_location('prepare_xnu', ROOT / 'scripts/linux/prepare-xnu.py')
        prepare = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(prepare)
        targets = []

        def build(command, *, check):
            if command[1] == 'clang':
                targets.append((command[command.index('-arch') + 1], command[command.index('-target') + 1]))
            else:
                self.assertEqual(command[1], 'libtool')
                Path(command[command.index('-o') + 1]).touch()

        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            prepare.ROOT = Path(tmp)
            prepare.FAKEROOT = Path(tmp) / 'sdk'
            prepare.PROFILE_SOURCES = ['fixture']
            with patch.object(prepare, 'fetch'), patch.object(prepare.subprocess, 'run', side_effect=build):
                prepare.build_cc_kext()
                prepare.build_cc_kext()
                os.environ['UNIXNU_XNU_ARCH'] = 'arm64e'
                prepare.build_cc_kext()
                os.environ['UNIXNU_IOS_VERSION'] = '27.0'
                prepare.build_cc_kext()
                prepare.build_cc_kext()
            self.assertEqual(targets, [('arm64', 'arm64-apple-ios17.0'), ('arm64e', 'arm64e-apple-ios17.0'),
                                       ('arm64e', 'arm64e-apple-ios27.0')])


    def test_cc_kext_cache_recovers_after_interrupted_target_switch(self):
        spec = importlib.util.spec_from_file_location('prepare_xnu', ROOT / 'scripts/linux/prepare-xnu.py')
        prepare = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(prepare)
        targets = []

        def build(command, *, check):
            output = Path(command[command.index('-o') + 1])
            if command[1] == 'clang':
                target = command[command.index('-target') + 1]
                targets.append(target)
                output.write_text(target)
            else:
                self.assertEqual(command[1], 'libtool')
                output.write_text(Path(command[-1]).read_text())

        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            prepare.ROOT = Path(tmp)
            prepare.FAKEROOT = Path(tmp) / 'sdk'
            prepare.PROFILE_SOURCES = ['fixture']
            archive = prepare.FAKEROOT / 'usr/local/lib/kernel/libcc_kext.a'
            stamp = archive.with_name(archive.name + '.target')
            replace = Path.replace
            with patch.object(prepare, 'fetch'), patch.object(prepare.subprocess, 'run', side_effect=build):
                prepare.build_cc_kext()
                os.environ['UNIXNU_XNU_ARCH'] = 'arm64e'

                def interrupted_replace(path, destination):
                    result = replace(path, destination)
                    if destination == archive:
                        raise OSError('injected interruption after archive publication')
                    return result

                with patch.object(Path, 'replace', interrupted_replace):
                    with self.assertRaisesRegex(OSError, 'injected interruption'):
                        prepare.build_cc_kext()
                self.assertEqual(archive.read_text(), 'arm64e-apple-ios17.0')

                os.environ['UNIXNU_XNU_ARCH'] = 'arm64'
                prepare.build_cc_kext()
                self.assertEqual(archive.read_text(), 'arm64-apple-ios17.0')
                self.assertEqual(stamp.read_text().strip(), 'arm64-apple-ios17.0')
                prepare.build_cc_kext()
            self.assertEqual(targets, ['arm64-apple-ios17.0', 'arm64e-apple-ios17.0',
                                       'arm64-apple-ios17.0'])
