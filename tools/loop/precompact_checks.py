"""Gate check 735 (open item 185, D-972): the PreCompact hook writes a compaction summary with three sections.

Fixture root (a temporary folder, never the real docs/loop): a LOOP_STATE.md whose CURRENT block holds Done, Status
and Next lines above an EARLIER block, and a DECISIONS.md with three D- headings. tools/loop/precompact.py main(root)
must write exactly one AUTO_PRECOMPACT file under the fixture's handoff folder, with the headings Done, Open and
Decisions taken in that order. Done holds the CURRENT block's Done line and not the EARLIER block's, Open holds its
Status and Next lines, and Decisions lists the three headings, newest last. With both sources missing it still exits 0
and each section says nothing was found. Nothing is written outside the fixture's handoff folder. Neutralised (the
CURRENT block reader returns every line, so the EARLIER block leaks into Done), the proof fails; restored, it passes.
"""
from __future__ import annotations

import contextlib
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import precompact  # noqa: E402

STATE = """# LOOP_STATE

## CURRENT (2026-01-02 10:00 +00:00, fixture)
- Status: RUNNING (fixture).
- Done since 09:00: fixture item alpha.
- Next unpaid: fixture item beta.
## EARLIER (2026-01-02 09:00 +00:00, fixture)
- Done since 08:00: fixture item stale.
"""
DECISIONS = """# Decisions

## D-001 (fixture): first
- body
## D-002 (fixture): second
## D-003 (fixture): third
"""


class ProofFailed(AssertionError):
    pass


def need(cond, what):
    if not cond:
        raise ProofFailed(what)


def _files(root):
    return sorted(str(p.relative_to(root)).replace('\\', '/') for p in Path(root).rglob('*') if p.is_file())


def proof():
    base = Path(tempfile.mkdtemp(prefix='shimmer_precompact_'))
    try:
        full, empty = base / 'full', base / 'empty'
        (full / 'docs' / 'loop' / 'private').mkdir(parents=True)
        (full / 'docs' / 'loop' / 'private' / 'LOOP_STATE.md').write_text(STATE, encoding='utf-8')
        (full / 'docs' / 'loop' / 'DECISIONS.md').write_text(DECISIONS, encoding='utf-8')
        before = set(_files(full))
        need(precompact.main(full) == 0, 'the hook did not exit 0')
        new = sorted(set(_files(full)) - before)
        need(len(new) == 1 and new[0].startswith('docs/loop/private/handoff/AUTO_PRECOMPACT_'),
             'not exactly one summary under the handoff folder: %s' % new)
        text = (full / new[0]).read_text(encoding='utf-8')
        heads = [text.find(h) for h in ('## Done', '## Open', '## Decisions taken')]
        need(all(h >= 0 for h in heads) and heads == sorted(heads), 'the three sections are missing or out of order')
        done = text[heads[0]:heads[1]]
        open_ = text[heads[1]:heads[2]]
        taken = text[heads[2]:text.find('## LOOP_STATE.md')]
        need('fixture item alpha' in done and 'fixture item stale' not in done,
             'Done is not the CURRENT block\'s Done line alone')
        need('Status: RUNNING' in open_ and 'fixture item beta' in open_, 'Open lacks the Status and Next lines')
        order = [taken.find('D-00%d' % i) for i in (1, 2, 3)]
        need(all(o >= 0 for o in order) and order == sorted(order), 'Decisions do not list D-001 to D-003 in order')
        empty.mkdir()
        need(precompact.main(empty) == 0, 'the hook did not exit 0 with both sources missing')
        written = _files(empty)
        need(len(written) == 1 and written[0].startswith('docs/loop/private/handoff/'),
             'with sources missing, not one file under handoff: %s' % written)
        blank = (empty / written[0]).read_text(encoding='utf-8')
        need(blank.count('(none found') == 2 and 'could not read DECISIONS.md' in blank,
             'with sources missing, the sections do not say nothing was found')
        return 'three sections in order from the CURRENT block and the D- headings; missing sources exit 0 and say so'
    finally:
        shutil.rmtree(base, ignore_errors=True)


@contextlib.contextmanager
def _neutralised():
    original = precompact.current_block
    precompact.current_block = lambda state: state.splitlines()
    try:
        yield
    finally:
        precompact.current_block = original


def run_group(number=735):
    try:
        shipped = proof()
    except ProofFailed as exc:
        return 'FAIL', 'shipped: %s' % exc
    with _neutralised():
        try:
            proof()
            return 'FAIL', 'neutralised (every LOOP_STATE line read as CURRENT), the proof still passed'
        except ProofFailed:
            pass
    try:
        proof()
    except ProofFailed as exc:
        return 'FAIL', 'restored: %s' % exc
    return 'PASS', '%s; neutralised, failed; restored, passed' % shipped


if __name__ == '__main__':
    status, detail = run_group()
    print('735 %s %s' % (status, detail))
    sys.exit(0 if status == 'PASS' else 1)
