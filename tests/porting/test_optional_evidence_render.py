#!/usr/bin/env python3
"""Regression test for valid planned areas that have no evidence yet."""
import copy
import importlib.util
from pathlib import Path
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('porting_record', ROOT / 'scripts/porting-record.py')
PORTING = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PORTING)
PORTING.ROOT = ROOT


class OptionalEvidenceRenderTests(unittest.TestCase):
    def test_planned_area_without_evidence_renders_as_pending(self):
        record = tomllib.loads((ROOT / 'examples/device/porting.toml').read_text())
        board = tomllib.loads((ROOT / 'examples/device/board.toml').read_text())
        record = copy.deepcopy(record)
        area = next(item for item in record['area'] if item['status'] == 'planned')
        area.pop('evidence', None)

        PORTING.validate(record, board, 'example', allow_custom_components=True)
        for zh, expected in (
            (False, 'Collect evidence using the next action.'),
            (True, '按下一步操作收集证据。'),
        ):
            with self.subTest(zh=zh):
                rendered = PORTING.render(record, 'example/device', '0' * 40, zh)
                self.assertIn(expected, rendered)


if __name__ == '__main__':
    unittest.main()
