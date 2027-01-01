# SPDX-License-Identifier: BSD-2-Clause-Patent
"""PAC consistency guard for comparing 4K and 16K XNU source trees.

Ensures a 16K page-size kernel build keeps pointer authentication (PAC/JOP)
handling identical to its 4K baseline across security-critical ARM64 files.
"""
import difflib
from pathlib import Path
import re

PAC_FILES = (
    'osfmk/arm/machine_routines_apple.c',
    'osfmk/arm64/machine_routines_asm.s',
    'osfmk/arm64/pac_asm.h',
    'osfmk/arm64/start.s',
    'pexpert/pexpert/arm64/BCM2837.h',
    'osfmk/arm64/locore.s',
)

PAC_KEYWORD_RE = re.compile(
    r'(?:HAS_NATIVE_PAC|HAS_APPLE_PAC|native_pac_keys|PAC_INIT_KEY_STATE|'
    r'ml_enable_user_jop_key|ml_disable_user_jop_key|ml_default_jop_pid|'
    r'SCTLR_PAC|APIAKey|APIBKey|APDAKey|APDBKey|APGAKey|ptrauth|'
    r'Lskip_user_jop_keys_off|disable_jop|\bPAC\b|\bjop\b|\bJOP\b)'
)


def check_pac_consistency(baseline_xnu_root, candidate_xnu_root, files=PAC_FILES):
    """Fail if any PAC/JOP-related line differs between baseline and candidate trees."""
    base_root, cand_root = Path(baseline_xnu_root), Path(candidate_xnu_root)
    checked = []
    for rel in files:
        base_path, cand_path = base_root / rel, cand_root / rel
        if not base_path.is_file() or not cand_path.is_file():
            raise ValueError(f'PAC consistency check missing file: {rel}')
        base_lines = base_path.read_text(encoding='utf-8', errors='replace').splitlines()
        cand_lines = cand_path.read_text(encoding='utf-8', errors='replace').splitlines()
        base_pac = [line for line in base_lines if PAC_KEYWORD_RE.search(line)]
        cand_pac = [line for line in cand_lines if PAC_KEYWORD_RE.search(line)]
        if base_pac != cand_pac:
            diff = '\n'.join(difflib.unified_diff(
                base_pac, cand_pac, fromfile=f'baseline/{rel}', tofile=f'candidate/{rel}', lineterm=''
            ))
            raise ValueError(f'PAC/JOP consistency drift in {rel}:\n{diff}')
        checked.append(rel)
    return checked
