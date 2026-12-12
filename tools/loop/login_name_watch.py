#!/usr/bin/env python3
"""Is the Lambda key's NAME still in the key config file? (G-20261212-1300 item 10)

    py -3.12 -X utf8 tools/loop/login_name_watch.py          # prints "present: True/False", one trace line

The key files are found as the tools find them (tools/runpod/rp_core.key_files, followed here, not imported): the file
$SHIMMER_CONFIG_PATH names, the sibling ../api_keys/config.py, the file .env_path points to. Each is read as TEXT and
only tested for a line that assigns the name; the value is never parsed, kept, printed or traced. The trace line
(mechanism login_name_watch in docs/loop/private/mechanism_trace.jsonl) holds the name, True/False and the file's own
name only. A missing name writes one ALERT.md line (mechanism_common.alert). Called by mechanism_watchdog.main too.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanism_common as mc  # noqa: E402

NAME = 'login_name_watch'
KEY_NAMES = ('LAMBDA_API_KEY',)
ROOT = Path(__file__).resolve().parents[2]


def key_files(root=ROOT, environ=None):
    env = (os.environ if environ is None else environ).get('SHIMMER_CONFIG_PATH')
    out = []
    if env:
        p = Path(env).expanduser()
        out.append(p / 'config.py' if p.is_dir() else p)
    out.append(root.parent / 'api_keys' / 'config.py')
    if root == ROOT and mc.MAIN != root:      # a lane worktree has no api_keys beside it: also the main checkout's sibling
        out.append(mc.MAIN.parent / 'api_keys' / 'config.py')
    pointer = root / '.env_path'
    try:
        if pointer.is_file() and pointer.read_text(encoding='utf-8').strip():
            out.append((root / pointer.read_text(encoding='utf-8').strip()).resolve())
    except OSError:
        pass
    return out


def name_present(name, files=None):
    """(True/False, name of the file it was found in or None). Text only: the assignment's left side is tested."""
    pattern = re.compile(r'^\s*(?:export\s+)?%s\s*[:=]' % re.escape(name), re.M)
    for path in key_files() if files is None else files:
        try:
            text = Path(path).read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        found = pattern.search(text) is not None
        del text
        if found:
            return True, Path(path).name
    return False, None


def check(files=None, names=KEY_NAMES):
    rows = {n: name_present(n, files) for n in names}
    missing = sorted(n for n, (ok, _f) in rows.items() if not ok)
    if missing:
        mc.alert('key_name:' + ','.join(missing), 'Key name watch: %s is no longer assigned in the key config file '
                 '(name only checked, the value is never read).' % ', '.join(missing))
    mc.trace(NAME, 'alert' if missing else 'ok', names={n: ok for n, (ok, _f) in rows.items()},
             files={n: f for n, (_ok, f) in rows.items()})
    return {'result': 'missing ' + ','.join(missing) if missing else 'ok', 'present': {n: ok for n, (ok, _f) in rows.items()}}


def main():
    got = check()
    for n, ok in got['present'].items():
        print('%s present: %s' % (n, ok))
    return 0 if all(got['present'].values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
