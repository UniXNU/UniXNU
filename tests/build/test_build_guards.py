# SPDX-License-Identifier: BSD-2-Clause-Patent
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import baseline_guard as bg
import check_pac_consistency as pg


class TestGuards(unittest.TestCase):
    def test_recipe_detects_missing_define(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / 'foo.c'
            src.write_text('int x = 1;\n')
            base = {'arguments': ['clang', '-DFOO=1', '-DBAR=2', '-c', str(src), '-o', 'a.o']}
            good = {'arguments': ['clang', '-DFOO=1', '-DBAR=2', '-DBAZ=3', '-c', str(src), '-o', 'b.o']}
            bad = {'arguments': ['clang', '-DFOO=1', '-c', str(src), '-o', 'b.o']}
            self.assertTrue(bg.check_recipe(base, good, src, src, extra_arguments=['-DBAZ=3']))
            with self.assertRaises(bg.GuardError):
                bg.check_recipe(base, bad, src, src)

    def test_source_delta_allows_only_declared_lines(self):
        base = 'a\nb\nc\n'
        cand = 'a\nB\nc\n'
        self.assertEqual(bg.check_source_delta(base, cand, [r'^[bB]$']), 2)
        with self.assertRaises(bg.GuardError):
            bg.check_source_delta(base, cand, [r'^other$'])

    def test_filelist_and_command(self):
        self.assertTrue(bg.check_filelist(['a.o', 'b.o'], ['a.o', 'b2.o', 'c.o'],
                                          replaced=[('b.o', 'b2.o')], added=['c.o']))
        with self.assertRaises(bg.GuardError):
            bg.check_filelist(['a.o', 'b.o'], ['a.o', 'c.o'])
        self.assertTrue(bg.check_commands(['ld', '-o', 'k'], ['ld', '-o', 'k', '-x'], allowed_added=['-x']))

    def test_pac_consistency_detects_drift(self):
        with tempfile.TemporaryDirectory() as d:
            b, c = Path(d) / 'base', Path(d) / 'cand'
            b.mkdir()
            c.mkdir()
            (b / 'locore.s').write_text('#define HAS_NATIVE_PAC 1\n#define PAGE_SHIFT 12\n')
            (c / 'locore.s').write_text('#define HAS_NATIVE_PAC 1\n#define PAGE_SHIFT 14\n')
            self.assertEqual(pg.check_pac_consistency(b, c, files=('locore.s',)), ['locore.s'])
            (c / 'locore.s').write_text('#define HAS_NATIVE_PAC 0\n#define PAGE_SHIFT 14\n')
            with self.assertRaises(ValueError):
                pg.check_pac_consistency(b, c, files=('locore.s',))


if __name__ == '__main__':
    unittest.main()
