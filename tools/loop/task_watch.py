"""Watch every Shimmer* Windows task (D-1517; Seckin 12 December 2026, G-20261212-1300 item 2).

    py -3.12 -X utf8 tools/loop/task_watch.py            # one check, one trace line, ALERT.md when something is wrong
    py -3.12 -X utf8 tools/loop/task_watch.py --print    # the same, and every task's row on screen

Called by the mechanism watchdog (task ShimmerMechanismWatchdog, every 15 minutes), so it runs without Claude. It
reads `schtasks /Query /FO CSV /V` (every task, read only) and flags a Shimmer* task that is

  disabled      with no reason: not listed in config/allowed_disabled_tasks.json, or listed without a reason or a
                decision id (22 November to 12 December 2026: four watchers sat disabled and nothing noticed);
  failing       last result not in `ok_results` of the same file (0, and the codes for running and not yet run);
  late          enabled, last run older than its schedule period plus a margin (never run counts from its start).

It writes one ALERT.md line naming every flagged task (mechanism_common.alert: CRLF kept, at most every 3 hours for
the same set, never the same top line twice) and one trace line (mechanism task_watch). It starts, stops, enables and
deletes nothing. The date order of the CSV follows the machine's locale: `schtasks_date_order` in the same file.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mechanism_common as mc  # noqa: E402

NAME = 'task_watch'
CONFIG = HERE.parents[1] / 'config' / 'allowed_disabled_tasks.json'
REPEAT_S = 3 * 3600
NEVER = dt.datetime(2000, 1, 1)         # schtasks prints 30/11/1999 for a task that never ran


def load_config(path=None):
    cfg = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    if cfg.get('version') != 1 or not isinstance(cfg.get('tasks'), dict):
        raise ValueError('allowed_disabled_tasks.json is not a version 1 declaration')
    return cfg


def query_csv(runner=subprocess.run):
    """The text of `schtasks /Query /FO CSV /V` (all tasks)."""
    done = runner(['schtasks', '/Query', '/FO', 'CSV', '/V'], capture_output=True, stdin=subprocess.DEVNULL,
                  creationflags=mc.no_window(), timeout=120)
    if done.returncode != 0:
        raise OSError('schtasks exit %s' % done.returncode)
    raw = done.stdout
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        return raw.decode('cp850', 'replace')


def parse_rows(text):
    """{task name: row} for Shimmer* tasks; a task with several triggers has several rows, the first is kept
    (they carry the same state and last result)."""
    out = {}
    for row in csv.DictReader(io.StringIO(text)):
        name = (row.get('TaskName') or '').lstrip('\\')
        if not name.startswith('Shimmer') or name == 'TaskName' or name in out:
            continue
        out[name] = row
    return out


def parse_time(text, order='dmy'):
    text = (text or '').strip()
    if not text or text.upper() in ('N/A', 'DISABLED', 'NONE'):
        return None
    m = re.match(r'^(\d{1,2})[/.](\d{1,2})[/.](\d{4})(?:[ ,]+(\d{1,2}):(\d\d)(?::(\d\d))?)?', text)
    if not m:
        return None
    a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    day, month = (a, b) if order == 'dmy' else (b, a)
    if month > 12 and day <= 12:                 # the other order, plainly
        day, month = month, day
    try:
        return dt.datetime(y, month, day, int(m.group(4) or 0), int(m.group(5) or 0), int(m.group(6) or 0))
    except ValueError:
        return None


def period_min(row):
    """Minutes between runs from the CSV row, or None when the schedule has no fixed period."""
    rep = (row.get('Repeat: Every') or '')
    m = re.search(r'(\d+)\s*Hour\(s\),\s*(\d+)\s*Minute\(s\)', rep)
    if m and (int(m.group(1)) or int(m.group(2))):
        return int(m.group(1)) * 60 + int(m.group(2))
    kind = (row.get('Schedule Type') or '').lower()
    if 'daily' in kind:
        m = re.search(r'Every\s+(\d+)\s+day', row.get('Days') or '')
        return 1440 * (int(m.group(1)) if m else 1)
    if 'weekly' in kind:
        return 7 * 1440
    return None


def judge(rows, cfg, now=None):
    """[{task, state, problem, detail}] for every flagged Shimmer* task. `now` is a naive local time."""
    now = now or dt.datetime.now()
    order = cfg.get('schtasks_date_order', 'dmy')
    ok_results = set(cfg.get('ok_results', [0]))
    found = []
    for name, row in sorted(rows.items()):
        state = (row.get('Scheduled Task State') or row.get('Status') or '').strip()
        status = (row.get('Status') or '').strip()
        listed = cfg['tasks'].get(name)
        if state.lower() == 'disabled' or status.lower() == 'disabled':
            if not (isinstance(listed, dict) and listed.get('reason') and listed.get('decision')):
                found.append({'task': name, 'state': 'disabled', 'problem': 'disabled_no_reason',
                              'detail': 'disabled with no reason on record'})
            continue
        try:
            result = int((row.get('Last Result') or '0').strip())
        except ValueError:
            result = None
        last = parse_time(row.get('Last Run Time'), order)
        never = last is None or last < NEVER
        exempt = cfg.get('late_exempt', {}).get(name)
        if result is not None and result not in ok_results and not (never and result == 267011):
            found.append({'task': name, 'state': state, 'problem': 'failing',
                          'detail': 'last result %s' % result})
        if exempt or status.lower() == 'running':
            continue
        period = period_min(row)
        if not period:
            continue
        margin = cfg.get('daily_margin_min', 180) if period >= 1440 else cfg.get('margin_min', 30)
        if never:
            start = parse_time((row.get('Start Date') or '') + ' ' + (row.get('Start Time') or ''), order)
            if start is None or start + dt.timedelta(minutes=period + margin) > now:
                continue
            found.append({'task': name, 'state': state, 'problem': 'late',
                          'detail': 'never ran, due since %s' % start.strftime('%d %b %H:%M')})
        elif (now - last).total_seconds() / 60 > period + margin:
            found.append({'task': name, 'state': state, 'problem': 'late',
                          'detail': 'last ran %s, %.1f hours ago, schedule every %s minutes'
                          % (last.strftime('%d %b %H:%M'), (now - last).total_seconds() / 3600, period)})
    return found


def alert_text(found):
    parts = []
    for problem, label in (('disabled_no_reason', 'switched off with no reason on record'),
                           ('failing', 'last run failed'), ('late', 'not running on its schedule')):
        rows = [f for f in found if f['problem'] == problem]
        if rows:
            parts.append('%s: %s' % (label, ', '.join(
                f['task'] if problem == 'disabled_no_reason' else '%s (%s)' % (f['task'], f['detail']) for f in rows)))
    return 'Windows task watch (task ShimmerMechanismWatchdog): ' + '; '.join(parts) + '.'


def check(now=None, text=None, cfg=None, runner=subprocess.run, alert=None, trace=None):
    """One check. `text` is injected by the proofs; the real call reads schtasks."""
    cfg = cfg or load_config()
    try:
        rows = parse_rows(text if text is not None else query_csv(runner))
    except (OSError, subprocess.SubprocessError) as exc:
        (trace or mc.trace)(NAME, 'unreadable', error=type(exc).__name__)
        (alert or mc.alert)('task_watch:unreadable', 'Windows task watch could not read the task list (%s).'
                            % type(exc).__name__, every=REPEAT_S)
        return {'result': 'unreadable', 'found': [], 'tasks': 0, 'alert_written': False}
    found = judge(rows, cfg, now)
    written = False
    if found:
        key = 'task_watch:' + ','.join(sorted(f['task'] + ':' + f['problem'] for f in found))
        written = (alert or mc.alert)(key, alert_text(found), every=REPEAT_S)
    result = 'alert' if found else 'ok'
    (trace or mc.trace)(NAME, result, tasks=len(rows), flagged=[(f['task'], f['problem'], f['detail']) for f in found],
                        alert_written=written)
    return {'result': result, 'found': found, 'tasks': len(rows), 'alert_written': written}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--print', action='store_true')
    args = ap.parse_args(argv)
    res = check()
    if args.print:
        for f in res['found']:
            print('%-30s %-20s %s' % (f['task'], f['problem'], f['detail']))
        print('%s: %d Shimmer task(s) read, %d flagged, alert written %s' % (
            res['result'], res['tasks'], len(res['found']), res['alert_written']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
