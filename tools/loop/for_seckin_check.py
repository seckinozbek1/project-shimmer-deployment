"""FOR_SECKIN usage line check (G-20261212-1300 item 7).

    py -3.12 -X utf8 tools/loop/for_seckin_check.py [--file PATH] [--config PATH]

Reads docs/loop/private/FOR_SECKIN.md (entries start with "## YYYY-MM-DD HH:MM +03:00 ...", newest first). Every
entry dated at or after the cut-off in config/for_seckin_check.json must state the weekly usage percent and the
hourly rate, each with a digit beside it (the Turkish patterns live in that config); an entry whose heading date
cannot be read is refused on a line of its own. Exit 1 and one line per offending entry naming it
("for_seckin_check: refused: <heading time> <title>: no weekly usage percent, no hourly rate"); exit 0 and one line
"ok" otherwise; exit 2 when the file or the config cannot be read. Reads only. The lead's entries are written by
hand, so the check runs in the 15-minute mechanism watchdog (tools/loop/mechanism_watchdog.py), which writes an
ALERT.md line for any refusal; there is no writer to hook (api_spend_warning.put_on_top writes only its own
automatic spend warnings).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'config' / 'for_seckin_check.json'


def load_config(path=None):
    try:
        body = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
        re.compile(body['heading_pattern'])
        for key in ('weekly_percent_patterns', 'hourly_rate_patterns'):
            [re.compile(p) for p in body[key]]
        _time(body['cutoff'])
    except (OSError, ValueError, KeyError, TypeError, re.error):
        return None
    return body


def _time(text):
    text = str(text).strip()
    m = re.fullmatch(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}) ?([+-]\d{2}:?\d{2})', text)
    if not m:
        raise ValueError(text)
    return dt.datetime.strptime('%s %s' % (m.group(1), m.group(2).replace(':', '')), '%Y-%m-%d %H:%M %z')


def entries(text, cfg):
    """[(time or None, heading line, body)] of every dated entry; the time is None when the date cannot be read."""
    heading = re.compile(cfg['heading_pattern'])
    found, current = [], None
    for line in text.splitlines():
        m = heading.match(line)
        if m:
            try:
                when = _time('%s %s' % (m.group(1), m.group(2)))
            except ValueError:
                when = None
            current = [when, line[3:].strip(), []]
            found.append(current)
        elif current is not None:
            current[2].append(line)
    return [(t, h, '\n'.join(b)) for t, h, b in found]


def problems(text, cfg):
    """[(heading, missing)] for every entry at or after the cut-off lacking a weekly percent or an hourly rate."""
    cutoff = _time(cfg['cutoff'])
    out = []
    for when, head, body in entries(text, cfg):
        if when is None:
            out.append((head, 'unreadable heading date'))
            continue
        if when < cutoff:
            continue
        missing = []
        if not any(re.search(p, head + '\n' + body) for p in cfg['weekly_percent_patterns']):
            missing.append('no weekly usage percent')
        if not any(re.search(p, head + '\n' + body) for p in cfg['hourly_rate_patterns']):
            missing.append('no hourly rate')
        if missing:
            out.append((head, ', '.join(missing)))
    return out


def check(file=None, config=None):
    """(exit code, [lines])."""
    cfg = load_config(config)
    if cfg is None:
        return 2, ['for_seckin_check: config unreadable']
    try:
        text = Path(file or ROOT / cfg['file']).read_text(encoding='utf-8')
    except OSError:
        return 2, ['for_seckin_check: FOR_SECKIN.md unreadable']
    bad = problems(text, cfg)
    if bad:
        return 1, ['for_seckin_check: refused: %s: %s' % (h[:90], m) for h, m in bad]
    return 0, ['for_seckin_check: ok']


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--file')
    ap.add_argument('--config')
    args = ap.parse_args(argv)
    code, lines = check(args.file, args.config)
    for line in lines:
        print(line)
    return code


if __name__ == '__main__':
    sys.exit(main())
