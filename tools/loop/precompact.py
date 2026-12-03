"""PreCompact hook: the compaction summary of the lead session (open item 185, D-972) and a mechanical safety copy.

Writes ``docs/loop/private/handoff/AUTO_PRECOMPACT_<timestamp>.md``: three sections (Done, Open, Decisions taken)
read by their line marks from the CURRENT block of ``docs/loop/private/LOOP_STATE.md`` and the D- headings of
``docs/loop/DECISIONS.md``, then the copy of LOOP_STATE.md and the last 50 lines of DECISIONS.md. The next session
start prints the newest handoff file (tools/loop/session_start.py). No model writes any of it.
It always exits 0, even after an error, because exit code 2 would block compaction. It
does not replace the handoff the lead writes. Loop machinery, not product code.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ROOT / 'docs' / 'loop' / 'private'


def read(path, tail=None):
    try:
        lines = path.read_text(encoding='utf-8').splitlines()
    except Exception as exc:
        return '(could not read {}: {})'.format(path.name, type(exc).__name__)
    return '\n'.join(lines[-tail:] if tail else lines)


DONE_MARKS = ('- done', '- finished')
OPEN_MARKS = ('- status', '- next', '- now', '- running', '- held', '- watch', '- lead action', '- spend')


def current_block(state):
    """The lines of LOOP_STATE's first `## CURRENT` block (empty when there is none)."""
    lines, inside = [], False
    for line in state.splitlines():
        if line.startswith('## '):
            if inside:
                break
            inside = line.startswith('## CURRENT')
            continue
        if inside:
            lines.append(line)
    return lines


def summary(state, decisions):
    """The three sections of item 185 (D-972): Done, Open, Decisions taken. Built from the loop's own files by
    their line marks, never by a model; a section with nothing found says so."""
    block = current_block(state) if not state.startswith('(could not read') else []
    done = [l for l in block if l.lower().startswith(DONE_MARKS)]
    open_ = [l for l in block if l.lower().startswith(OPEN_MARKS)]
    if decisions.startswith('(could not read'):
        taken = [decisions]
    else:
        taken = ['- ' + l[3:].strip() for l in decisions.splitlines() if l.startswith('## D-')][-12:]
    none = ['- (none found in the CURRENT block of LOOP_STATE.md)']
    return (['## Done', ''] + (done or none) + ['', '## Open', ''] + (open_ or none)
            + ['', '## Decisions taken (newest last)', ''] + (taken or ['- (no D- heading in the DECISIONS.md tail)']))


def main(root=None):
    try:
        base = Path(root) if root else ROOT
        private = base / 'docs' / 'loop' / 'private'
        stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
        out = private / 'handoff' / f'AUTO_PRECOMPACT_{stamp}.md'
        out.parent.mkdir(parents=True, exist_ok=True)
        state = read(private / 'LOOP_STATE.md')
        decisions = read(base / 'docs' / 'loop' / 'DECISIONS.md', tail=400)
        body = (['# Compaction summary', '', f'Written {stamp} UTC by tools/loop/precompact.py before the context was '
                 'compacted (open item 185, D-972). Mechanical, from the loop\'s own files; read the newest '
                 'HANDOFF_*.md too.', '',
                 'Rules: read docs/loop/RULES_20261201.md first; its rules outrank older lines everywhere '
                 '(G-20261201-1645 item 3).', '']
                + summary(state, decisions)
                + ['', '## LOOP_STATE.md', '', state, '', '## Last 50 lines of DECISIONS.md', '',
                   '\n'.join(decisions.splitlines()[-50:]), ''])
        out.write_text('\n'.join(body), encoding='utf-8')
    except Exception:
        pass
    return 0


if __name__ == '__main__':
    sys.stdin.read() if not sys.stdin.isatty() else None
    sys.exit(main())
