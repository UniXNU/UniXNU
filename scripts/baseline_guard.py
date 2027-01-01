# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Baseline guard for XNU kernel object rebuilds.

Compares a candidate object's compile recipe, source delta, link filelist, and
link command against its real baseline, failing on any undeclared difference.
Prevents silent loss of preprocessor macros (e.g. -D flags) or -iquote paths
when replaying or patching a single translation unit.
"""
import difflib
import hashlib
import json
from pathlib import Path
import re

SKIPPED_PAIRS = ('-o', '-MF', '-MT', '-MJ')


class GuardError(ValueError):
    pass


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_recipe(path):
    return json.loads(Path(path).read_text().strip().rstrip(','))


def defines(arguments):
    """Return every -D/-U flag in order, whether passed as one token or a pair."""
    found, i = [], 0
    while i < len(arguments):
        item = arguments[i]
        if item in ('-D', '-U'):
            found.append(item + arguments[i + 1])
            i += 2
            continue
        if item.startswith(('-D', '-U')) and len(item) > 2:
            found.append(item)
        i += 1
    return found


def strip_output_and_source(arguments, source):
    """Strip output/depfile flags and the input source path for fair comparison."""
    out, i = [], 0
    while i < len(arguments):
        item = arguments[i]
        if item in SKIPPED_PAIRS:
            i += 2
            continue
        if item == '-c' or item == str(source):
            i += 1
            continue
        out.append(item)
        i += 1
    return out


def check_recipe(base_recipe, cand_recipe, base_source, cand_source,
                 expected_base_source_sha256=None, extra_arguments=(),
                 removed_arguments=(), name='object'):
    """Ensure candidate compile arguments match baseline plus declared changes."""
    if expected_base_source_sha256:
        actual = sha256_file(base_source)
        if actual != expected_base_source_sha256:
            raise GuardError(
                f'{name}: baseline source SHA-256 mismatch: '
                f'expected {expected_base_source_sha256}, got {actual}'
            )
    base_args = strip_output_and_source(base_recipe['arguments'], base_source)
    cand_args = strip_output_and_source(cand_recipe['arguments'], cand_source)
    expected = list(base_args)
    for rem in removed_arguments:
        if rem not in expected:
            raise GuardError(f'{name}: declared removed argument missing in baseline: {rem!r}')
        expected.remove(rem)
    expected.extend(extra_arguments)
    if sorted(expected) != sorted(cand_args):
        base_defs = set(defines(expected))
        cand_defs = set(defines(cand_args))
        missing = sorted(base_defs - cand_defs)
        added = sorted(cand_defs - base_defs)
        diff = '\n'.join(difflib.unified_diff(expected, cand_args, fromfile='expected', tofile='candidate', lineterm=''))
        raise GuardError(
            f'{name}: undeclared compile recipe drift\n'
            f'  missing -D/-U: {missing}\n'
            f'  added -D/-U:   {added}\n{diff}'
        )
    return True


def check_source_delta(base_text, cand_text, allowed_patterns, name='source'):
    """Verify every added/removed non-header diff line matches an allowed regex."""
    compiled = [re.compile(p) for p in allowed_patterns]
    diff = list(difflib.unified_diff(
        base_text.splitlines(), cand_text.splitlines(),
        fromfile='baseline', tofile='candidate', lineterm='', n=0
    ))
    changed = 0
    for line in diff:
        if line.startswith(('---', '+++', '@@')):
            continue
        if line.startswith(('+', '-')):
            body = line[1:]
            if not any(rx.search(body) for rx in compiled):
                raise GuardError(f'{name}: undeclared source line change: {line!r}')
            changed += 1
    return changed


def check_filelist(base_items, cand_items, replaced=(), added=(), removed=(), name='filelist'):
    """Verify link filelist differs only by declared replaced/added/removed entries."""
    base_set = list(base_items)
    expected = list(base_set)
    for old, new in replaced:
        idx = expected.index(old)
        expected[idx] = new
    for rem in removed:
        expected.remove(rem)
    expected.extend(added)
    if expected != list(cand_items):
        diff = '\n'.join(difflib.unified_diff(expected, list(cand_items), fromfile='expected', tofile='candidate', lineterm=''))
        raise GuardError(f'{name}: undeclared filelist drift\n{diff}')
    return True


def check_commands(base_cmd, cand_cmd, allowed_added=(), allowed_removed=(), name='command'):
    """Verify link/tool command tokens differ only by declared changes."""
    expected = list(base_cmd)
    for rem in allowed_removed:
        expected.remove(rem)
    expected.extend(allowed_added)
    if expected != list(cand_cmd):
        diff = '\n'.join(difflib.unified_diff(expected, list(cand_cmd), fromfile='expected', tofile='candidate', lineterm=''))
        raise GuardError(f'{name}: undeclared command drift\n{diff}')
    return True
