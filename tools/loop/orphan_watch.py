"""The daily mechanical orphan watch (D-1517; standing orphan-watcher rule of 10 December 2026, D-1428).

    py -3.12 -X utf8 tools/loop/orphan_watch.py            # one run, report file, one trace line
    py -3.12 -X utf8 tools/loop/orphan_watch.py --print    # the same, and the lists on screen

Run by the task ShimmerOrphanWatch once a day, without Claude. It only lists; deciding what to cut (root-down:
trigger, code, config, rules and docs) stays with the light Opus agent of the rule, which starts from this list.

  A  task_missing_script   an enabled Shimmer* Windows task whose script file does not exist (it can only fail)
  B  task_retired_route    an enabled Shimmer* task that starts a script of a retired route (markers in
                           config/orphan_watch.json)
  C  names_removed         a `tools/<folder>/<name>.py` or `scripts/<name>.py` path written in code, config or a
                           document that no longer exists on disk or in scripts/archived (something still calling
                           something removed)
  D  nothing_calls         a tools/loop script (not a *_checks file) whose name no other file mentions and that no
                           task starts

Declared in config/orphan_watch.json. It writes docs/loop/private/orphan_watch_last.json (the lists, the time) and one
trace line (mechanism orphan_watch). It writes an ALERT.md line only for A, B or C and only when that set changed
(at most daily). It deletes, moves and edits nothing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mechanism_common as mc  # noqa: E402

NAME = 'orphan_watch'
ROOT = HERE.parents[1]
CONFIG = ROOT / 'config' / 'orphan_watch.json'
PATH_RE = re.compile(r'\b(tools(?:/[A-Za-z0-9_]+)+|scripts(?:/[A-Za-z0-9_]+)+)\.py\b')


def load_config(path=None):
    cfg = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    if cfg.get('version') != 1:
        raise ValueError('config/orphan_watch.json is not a version 1 declaration')
    return cfg


def walk_files(root, rel, depth, skip, suffixes):
    base = Path(root) / rel
    stack = [(base, 0)]
    while stack:
        folder, level = stack.pop()
        try:
            with os.scandir(folder) as it:
                entries = list(it)
        except OSError:
            continue
        for e in entries:
            if e.is_dir(follow_symlinks=False):
                if e.name not in skip and level < depth:
                    stack.append((Path(e.path), level + 1))
            elif e.name.endswith(suffixes):
                yield Path(e.path)


def read_text(path):
    try:
        return Path(path).read_text(encoding='utf-8', errors='replace')
    except OSError:
        return ''


def task_actions(rows):
    """{task: (state, the script path in its action or None)}."""
    out = {}
    for name, row in rows.items():
        run = row.get('Task To Run') or ''
        found = re.findall(r'[A-Za-z]:\\[^"\s]*\.py', run)      # the script is the last drive path of the action
        out[name] = ((row.get('Scheduled Task State') or row.get('Status') or '').strip(), found[-1] if found else None)
    return out


def scan(root=None, cfg=None, rows=None):
    root = Path(root or ROOT)
    cfg = cfg or load_config()
    skip = set(cfg['skip_dir_names'])
    texts = {}
    for d in cfg['scan_dirs']:
        for p in walk_files(root, d, cfg['scan_depth'], skip, ('.py', '.ps1', '.cmd', '.json')):
            texts[p] = read_text(p)
    for d in cfg['text_dirs']:
        for p in walk_files(root, d, 1, skip, ('.json', '.md')):
            texts[p] = read_text(p)
    for name in cfg['text_files']:
        if (root / name).exists():
            texts[root / name] = read_text(root / name)
    actions = task_actions(rows or {})
    missing = sorted(t for t, (state, script) in actions.items()      # a disabled task is on the allowed list, not here
                     if script and state.lower() != 'disabled' and not Path(script).exists())
    retired = sorted(t for t, (state, script) in actions.items()
                     if script and state.lower() != 'disabled'
                     and any(m in Path(script).name.lower() for m in cfg['retired_script_markers']))
    removed = {}
    for p, text in texts.items():
        if p.name.endswith(('_checks.py', '_tests.py')) or p.suffix == '.md' and p.name not in cfg['text_files']:
            continue                    # fixtures name paths that do not exist, and the records tell history
        for m in PATH_RE.finditer(text):
            rel = m.group(1) + '.py'
            if not (root / rel).exists() and not (root / 'scripts' / 'archived' / Path(rel).name).exists() \
                    and '*' not in rel and not rel.endswith('_checks.py') and 'scratch' not in rel \
                    and not rel.startswith('scripts/archived/'):
                removed.setdefault(rel, set()).add(str(p.relative_to(root)).replace('\\', '/'))
    started = {Path(s).name for _, s in actions.values() if s}
    entry = root / cfg['entry_dir']
    alltext = '\n'.join(t for p, t in texts.items())
    nothing = []
    for p in sorted(entry.glob('*.py')):
        stem = p.stem
        if stem.endswith(('_checks', '_tests')) or stem.startswith('__') or p.name in started:
            continue
        own = texts.get(p, '')
        if len(re.findall(r'(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])' % re.escape(stem), alltext)) - \
                len(re.findall(r'(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])' % re.escape(stem), own)) <= 0:
            nothing.append(p.name)
    return {'task_missing_script': missing, 'task_retired_route': retired,
            'names_removed': {k: sorted(v)[:5] for k, v in sorted(removed.items())}, 'nothing_calls': nothing}


def run(root=None, cfg=None, rows=None, alert=None, trace=None, report_dir=None):
    cfg = cfg or load_config()
    if rows is None:
        import task_watch
        rows = task_watch.parse_rows(task_watch.query_csv())
    lists = scan(root, cfg, rows)
    hard = {k: lists[k] for k in ('task_missing_script', 'task_retired_route', 'names_removed') if lists[k]}
    report = {'time': mc.iso(), 'counts': {k: len(v) for k, v in lists.items()}, **lists}
    folder = Path(report_dir or mc.PRIVATE)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / cfg['report_file']).write_text(json.dumps(report, indent=1, ensure_ascii=False) + '\n',
                                             encoding='utf-8', newline='\n')
    written = False
    if hard:
        key = 'orphan_watch:' + hashlib.sha1(json.dumps(hard, sort_keys=True).encode()).hexdigest()[:10]
        parts = ['%s: %d' % (k.replace('_', ' '), len(v)) for k, v in hard.items()]
        first = [(v if isinstance(v, list) else sorted(v))[0] for v in hard.values()]
        written = (alert or mc.alert)(key, 'Orphan watch (task ShimmerOrphanWatch, daily): %s (first: %s). The full list is '
                                      'in the orphan watch report.' % ('; '.join(parts), ', '.join(first)),
                                      every=cfg['alert_every_s'])
    (trace or mc.trace)(NAME, 'alert' if hard else 'ok', counts=report['counts'], alert_written=written)
    return {'lists': lists, 'alert_written': written, 'report': str(folder / cfg['report_file'])}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--print', action='store_true')
    args = ap.parse_args(argv)
    res = run()
    if args.print:
        for k, v in res['lists'].items():
            print('%-20s %d' % (k, len(v)))
            for item in list(v)[:15]:
                print('   ', item)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
