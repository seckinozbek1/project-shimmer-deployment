"""15-minute watchdog over every standing mechanism (supervisor batch 2026-11-18 12:30 item E; audit D fix 2).

    py -3.12 -X utf8 tools/loop/mechanism_watchdog.py          # one check, one trace line
    py -3.12 -X utf8 tools/loop/mechanism_watchdog.py --print  # the same, and the table on screen

Run by the Windows task ShimmerMechanismWatchdog every 15 minutes (pyw.exe, no window). For each mechanism
it reads that mechanism's own last evidence (a trace line, a status file, a log line or a report file),
compares its age with the expected period plus a slack, and appends one line to
docs/loop/private/mechanism_trace.jsonl (mechanism mechanism_watchdog) with every age. When any mechanism
is overdue it writes one dated line at the top of docs/loop/private/ALERT.md naming all overdue ones: at
once when the overdue set changes, otherwise at most every 3 hours. It reads only: it
starts, stops and deletes nothing.

Evidence (age is measured from the last SUCCESSFUL run where a run can fail):
  resource_reading   trace line mechanism resource_reading                  every 30 min, late after 45 min
  records_backup     backup_log.jsonl tool backup_records, pushed true      every 3 h,    late after 3 h 30
  branch_backup      backup_log.jsonl backup_private run, nothing refused   every 1 h,    late after 1 h 30
  onedrive_backup    trace line onedrive_archive, a whole run done          every 24 h,   late after 36 h
  restore_drill      trace line restore_drill, result PASS                  every 24 h,   late after 26 h
  backup_coverage    trace line backup_coverage, the check completed        every 24 h,   late after 26 h

Every Shimmer* Windows task (D-1517, 12 December 2026): each run also calls tools/loop/task_watch.py (its own trace line,
mechanism task_watch), which reads `schtasks /Query /FO CSV /V` and writes ALERT.md for a task disabled with no reason
in config/allowed_disabled_tasks.json, a last result not 0, or a last run older than its schedule plus a margin. This
replaces the old list of tasks that were "not watched": the daily disk sweep, the compliance, follow-through and
checker-of-checkers sessions and the hourly panel check were switched off from 22 November (D-933) and from 11 December
(disk sweep) with no one told; they run again since 12 December 2026 and are watched like the rest.

The RunPod watchman (task ShimmerRunpodReaper) is watched by every run too, through tools/runpod/rp_watch.py: its
heartbeat late or not "ok" while a launch is open or a stop is ordered writes ALERT.md. The Lambda reaper is no longer
watched (cut plan of 10 December 2026, step 1.4).

The launch chain rule (a step ready over 5 minutes started tools/loop/launch_chain.py, and every run read the status
of every Lambda launch folder) was removed with the Lambda route (cut plan of 10 December 2026, stage 1).

Issue and remote freshness (Seckin 13:53): every run also calls tools/loop/sync_watch.py check (its own trace
line): a decision or verified result over 60 minutes old with no GitHub issue update after it, commits on the
lead tip on no backup-private ref for over 2 hours, and the newest green gate's commit not on origin/main an hour
after the gate each write ALERT.md. It reads local refs only and never fetches or pushes.

Role hand-backs (the lead 16:05): every run also calls tools/loop/handback_watch.py check (its own trace line):
each *_DONE.json or *_HANDBACK.json in the role exchange folders config/handback_watch.json declares (names and
modification times only, never a file's content) that the lead has not acknowledged in
docs/loop/private/handback_ack.json and that is over 10 minutes old writes ALERT.md "role hand-back not taken
up: <name> since <time>", once per file.

FOR_SECKIN usage lines (G-20261212-1300 item 7): every run also calls tools/loop/for_seckin_check.py check: an entry
of docs/loop/private/FOR_SECKIN.md dated from the cut-off of config/for_seckin_check.json on that lacks the weekly
usage percent or the hourly rate writes ALERT.md.

Planned steps (Seckin 21:46, nothing silently waits): every run also calls tools/loop/promise_watch.py check (its
own trace line): each step in docs/loop/private/PLANNED_STEPS.jsonl 5 minutes past its expected start with no
launch, each failed launch with no new launch within 5 minutes, and each role session whose exit file shows exit
while its expected output does not exist writes ALERT.md once per cause.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanism_common as mc  # noqa: E402

NAME = 'mechanism_watchdog'
MIN = 60
H = 3600
LIMITS = {   # name: (expected period s, late after s)
    'resource_reading': (30 * MIN, 45 * MIN),
    'records_backup': (3 * H, 3 * H + 30 * MIN),
    'branch_backup': (1 * H, 1 * H + 30 * MIN),   # lead 14:08: ShimmerBranchBackup every hour
    'loop_recovery': (10 * MIN, 25 * MIN),
    'onedrive_backup': (24 * H, 36 * H),   # counted from the end of a run, which may itself take hours
    'restore_drill': (24 * H, 26 * H),
    'backup_coverage': (24 * H, 26 * H),
}
REPEAT_S = 3 * H


def parse_time(text):
    if not text:
        return None
    try:
        t = dt.datetime.fromisoformat(str(text).replace('Z', '+00:00'))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def read_jsonl(path):
    out = []
    try:
        with open(path, encoding='utf-8') as f:
            for raw in f:
                raw = raw.strip()
                if raw:
                    try:
                        out.append(json.loads(raw))
                    except ValueError:
                        continue
    except OSError:
        pass
    return out


def newest(times):
    times = [t for t in times if t is not None]
    return max(times) if times else None


def evidence(private=None):
    """{mechanism: (last successful time or None, note)}."""
    private = Path(private or mc.PRIVATE)
    trace = read_jsonl(private / 'mechanism_trace.jsonl')
    log = read_jsonl(private / 'backup_log.jsonl')
    out = {}

    def from_trace(name, ok=lambda line: True):
        return newest(parse_time(x.get('time')) for x in trace if x.get('mechanism') == name and ok(x))

    out['resource_reading'] = (from_trace('resource_reading'), 'trace')
    out['records_backup'] = (newest(parse_time(x.get('time')) for x in log
                                    if x.get('tool') == 'backup_records' and x.get('pushed') is True),
                             'backup_log')
    branch = [x for x in log if 'time_utc' in x and 'remote' in x and not x.get('dry_run')]
    ok_branch = [x for x in branch if not x.get('refused')]
    last_any = branch[-1] if branch else None
    out['branch_backup'] = (newest(parse_time(x.get('time_utc')) for x in ok_branch),
                            'last run: %s pushed, %s refused' % (
                                len(last_any.get('pushed') or []) if last_any else '-',
                                len(last_any.get('refused') or []) if last_any else '-'))
    out['onedrive_backup'] = (from_trace('onedrive_archive', lambda x: x.get('result') == 'done'),
                              'every part uploaded and verified, or unchanged since it was')
    drills = [x for x in trace if x.get('mechanism') == 'restore_drill']
    out['restore_drill'] = (from_trace('restore_drill', lambda x: x.get('result') == 'PASS'),
                            'last result: %s' % (drills[-1].get('result') if drills else 'never ran'))
    out['loop_recovery'] = (from_trace('loop_recovery'), 'trace')
    out['backup_coverage'] = (from_trace('backup_coverage', lambda x: x.get('result') in ('ok', 'faults')),
                              'trace')
    return out


def check(t=None, private=None):
    t = t or mc.now()
    rows = {}
    for name, (last, note) in evidence(private).items():
        period, late = LIMITS[name]
        age = None if last is None else (t - last).total_seconds()
        rows[name] = {'last': last.astimezone().isoformat(timespec='seconds') if last else None,
                      'age_min': None if age is None else round(age / 60, 1),
                      'late_after_min': late // 60, 'overdue': age is None or age > late, 'note': note}
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--print', action='store_true')
    args = ap.parse_args(argv)
    rows = check()
    overdue = sorted(n for n, r in rows.items() if r['overdue'])
    written = False
    if overdue:
        parts = ['%s (%s)' % (n, 'never' if rows[n]['age_min'] is None else 'last %s, %.0f min ago, late after %d min'
                              % (rows[n]['last'][:16].replace('T', ' '), rows[n]['age_min'], rows[n]['late_after_min']))
                 for n in overdue]
        written = mc.alert('watchdog:' + ','.join(overdue),
                           'Mechanism watchdog (task ShimmerMechanismWatchdog): overdue: ' + '; '.join(parts) + '.',
                           every=REPEAT_S)
    try:
        import sync_watch
        sync = sync_watch.check()['result']        # its own trace line (mechanism sync_watch)
    except Exception as exc:  # noqa: BLE001 - the watchdog's own line is still written
        sync = 'error %s: %s' % (type(exc).__name__, str(exc)[:200])
    try:
        import task_watch
        tasks = task_watch.check()['result']          # its own trace line (mechanism task_watch)
    except Exception as exc:  # noqa: BLE001 - the watchdog's own line is still written
        tasks = 'error %s: %s' % (type(exc).__name__, str(exc)[:200])
    try:
        import handback_watch
        handback = handback_watch.check()['result']    # its own trace line (mechanism handback_watch)
    except Exception as exc:  # noqa: BLE001 - the watchdog's own line is still written
        handback = 'error %s: %s' % (type(exc).__name__, str(exc)[:200])
    try:
        import promise_watch
        promise = promise_watch.check()['result']      # its own trace line (mechanism promise_watch)
    except Exception as exc:  # noqa: BLE001 - the watchdog's own line is still written
        promise = 'error %s: %s' % (type(exc).__name__, str(exc)[:200])
    try:
        import login_name_watch
        keys = login_name_watch.check()['result']        # its own trace line (mechanism login_name_watch); names only
    except Exception as exc:  # noqa: BLE001 - the watchdog's own line is still written
        keys = 'error %s' % type(exc).__name__
    try:
        import key_names_guard
        key_names = key_names_guard.check()['result']    # its own trace line (mechanism key_names_guard); names only
    except Exception as exc:  # noqa: BLE001 - the watchdog's own line is still written
        key_names = 'error %s' % type(exc).__name__
    for name, value in (('sync_watch', sync), ('handback_watch', handback), ('promise_watch', promise)):
        if str(value).startswith('error'):     # a check that raised is a blind check, never ok
            mc.alert('watchdog:error:' + name, 'The %s check raised: %s.' % (name, value))
    try:                      # G-20261212-1300 item 7: FOR_SECKIN entries from the cut-off carry usage percent and rate
        import for_seckin_check
        fs_code, fs_lines = for_seckin_check.check()
        if fs_code:
            mc.alert('for_seckin:' + ';'.join(fs_lines)[:200], ' '.join(fs_lines)[:600])
        for_seckin = 'ok' if fs_code == 0 else 'alert'
    except Exception as exc:  # noqa: BLE001 - the watchdog's own line is still written
        for_seckin = 'error %s' % type(exc).__name__
        mc.alert('for_seckin:error', 'for_seckin_check could not run (%s).' % type(exc).__name__)
    try:                      # the RunPod watchman's own heartbeat, read from the records only (no RunPod call)
        sys.path.append(str(Path(__file__).resolve().parents[1] / 'runpod'))
        import rp_watch
        runpod = rp_watch.check(rp_watch.core.Ctx(private=mc.PRIVATE))['result']
    except Exception as exc:  # noqa: BLE001 - the watchdog's own line is still written
        runpod = 'error %s' % type(exc).__name__
        mc.alert('runpod:watch', 'The RunPod watchman could not be checked (%s).' % type(exc).__name__)
    mc.trace(NAME, 'alert' if overdue else 'ok', overdue=overdue,
             alert_written=written, mechanisms=rows, sync_watch=sync,
             handback_watch=handback, promise_watch=promise, for_seckin_check=for_seckin, runpod=runpod,
             login_name_watch=keys, key_names_guard=key_names, task_watch=tasks)
    if args.print:
        for n, r in rows.items():
            print('%-17s %-8s last %-25s age_min %-8s %s' % (n, 'OVERDUE' if r['overdue'] else 'ok', r['last'],
                                                             r['age_min'], r['note']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
