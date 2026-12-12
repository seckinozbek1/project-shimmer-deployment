#!/usr/bin/env python3
"""Key NAME guard: no key name once recorded in the key config file may go missing (G-20261212-1709).

    py -3.12 -X utf8 tools/loop/key_names_guard.py            # check, exit 0 or 1; prints names and counts only
    py -3.12 -X utf8 tools/loop/key_names_guard.py --forget NAME   # the operator's own step: drop a name on purpose

The key file is found as the tools find it (tools/runpod/rp_core.key_files, followed here, not imported): the file
$SHIMMER_CONFIG_PATH names, the sibling ../api_keys/config.py, the file .env_path points to. Unlike login_name_watch
before this change, the sibling is looked for next to this tree AND next to the main checkout (SHIMMER_MAIN_CHECKOUT),
because a lane worktree has no api_keys folder beside it and read as "name missing" (the 13:06 false alert, 12 Dec).

The file is read as TEXT and only the left side of each assignment is kept. A value is never parsed, kept, printed,
traced or written. docs/loop/private/key_names_record.json holds the NAMES, the file's own name, and times, nothing else.
A run finding a recorded name missing, or no key file at all, writes one ALERT.md line, traces it, exits 1 and leaves
the record as it was (so it keeps refusing until the name is back or the operator runs --forget). New names are added.
Called by mechanism_watchdog.main every 15 minutes, beside login_name_watch.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanism_common as mc  # noqa: E402

NAME = 'key_names_guard'
ROOT = Path(__file__).resolve().parents[2]
RECORD = mc.PRIVATE / 'key_names_record.json'
ASSIGN = re.compile(r'^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*(?::[^=\n]*)?=', re.M)


def roots():
    out = [ROOT]
    if mc.MAIN not in out:
        out.append(mc.MAIN)
    return out


def candidates(root_list=None, environ=None):
    """[(label, Path)] in the tools' order; every path whether or not it exists."""
    env = (os.environ if environ is None else environ).get('SHIMMER_CONFIG_PATH')
    out = []
    if env:
        p = Path(env).expanduser()
        out.append(('SHIMMER_CONFIG_PATH', p / 'config.py' if p.is_dir() else p))
    for root in (roots() if root_list is None else root_list):
        out.append(('sibling api_keys', Path(root).parent / 'api_keys' / 'config.py'))
        pointer = Path(root) / '.env_path'
        try:
            if pointer.is_file() and pointer.read_text(encoding='utf-8').strip():
                out.append(('.env_path', (Path(root) / pointer.read_text(encoding='utf-8').strip()).resolve()))
        except OSError:
            pass
    return out


def names_in(path):
    """Sorted assigned names of one file, or None when it cannot be read. Text only, values dropped at once."""
    try:
        text = Path(path).read_text(encoding='utf-8', errors='replace')
    except OSError:
        return None
    found = sorted(set(ASSIGN.findall(text)))
    del text
    return found


def current(files=None):
    """(label, file name, names) of the first readable key file, or (None, None, None)."""
    for label, path in (candidates() if files is None else [('given', Path(f)) for f in files]):
        got = names_in(path)
        if got is not None:
            return label, Path(path).name, got
    return None, None, None


def load_record(record=None):
    try:
        data = json.loads(Path(record or RECORD).read_text(encoding='utf-8'))
        return sorted(set(data.get('names', []))) if isinstance(data, dict) else []
    except (OSError, ValueError):
        return []


def save_record(names, label, fname, record=None):
    path = Path(record or RECORD)
    path.parent.mkdir(parents=True, exist_ok=True)
    body = {'names': sorted(names), 'file': fname, 'source': label, 'recorded': mc.iso(),
            'note': 'names only; a value is never stored here'}
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(body, indent=1) + '\n', encoding='utf-8', newline='\n')
    os.replace(tmp, path)


def check(files=None, record=None):
    label, fname, names = current(files)
    known = load_record(record)
    if names is None:
        mc.alert('key_names:nofile', 'Key names guard: no key config file could be read (names recorded: %d).' % len(known))
        mc.trace(NAME, 'alert', reason='no key file', recorded=len(known))
        return {'result': 'no key file', 'missing': known, 'names': [], 'recorded': known}
    missing = sorted(set(known) - set(names))
    if missing:
        mc.alert('key_names:' + ','.join(missing), 'Key names guard: recorded key name(s) %s no longer assigned in %s '
                 '(names only checked, no value read). Do not push. Restore the name; the record is unchanged.'
                 % (', '.join(missing), fname))
        mc.trace(NAME, 'alert', missing=missing, file=fname, recorded=len(known), now=len(names))
        return {'result': 'missing ' + ','.join(missing), 'missing': missing, 'names': names, 'recorded': known}
    grown = sorted(set(names) - set(known))
    if grown or not known:
        save_record(set(known) | set(names), label, fname, record)
    mc.trace(NAME, 'ok', file=fname, names=len(names), added=grown)
    return {'result': 'ok', 'missing': [], 'names': names, 'recorded': sorted(set(known) | set(names))}


def forget(name, record=None):
    known = load_record(record)
    if name not in known:
        return False
    path = Path(record or RECORD)
    body = json.loads(path.read_text(encoding='utf-8'))
    body['names'] = [n for n in known if n != name]
    body['recorded'] = mc.iso()
    path.write_text(json.dumps(body, indent=1) + '\n', encoding='utf-8', newline='\n')
    return True


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ['--forget'] and len(argv) == 2:
        print('forgotten' if forget(argv[1]) else 'not recorded')
        return 0
    got = check()
    print('%s: recorded %d, now %d, missing %s' % (got['result'], len(got['recorded']), len(got['names']),
                                                  ','.join(got['missing']) or 'none'))
    return 0 if got['result'] == 'ok' else 1


if __name__ == '__main__':
    raise SystemExit(main())
