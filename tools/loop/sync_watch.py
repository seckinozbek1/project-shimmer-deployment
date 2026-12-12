"""Issue and remote freshness, checked by the 15-minute watchdog (Seckin, 18 November 2026 13:53, via the lead 13:56).

    py -3.12 -X utf8 tools/loop/sync_watch.py           # one check, one trace line, the result on screen

(1) Issue updates: the newest decision (a `## D-` heading of docs/loop/DECISIONS.md and its "Written <time>"
    line) or verified result (a `## <time>: ...` entry of docs/loop/private/FOR_SECKIN.md) that is more than 60
    minutes old must have a GitHub issue update after it. The issues are read with
    `gh issue list --repo <origin> --state all --limit 30 --json number,updatedAt`, where <origin> is the main
    checkout's origin and must be the project repository (seckinozbek1/project-shimmer-deployment, owner and name);
    any other origin is refused
    and gh is not called. Otherwise ALERT.md "issue update due: D-xxx" (or the result's time).
    Every issue update is a full sweep (Seckin 20 November 2026 13:27, D-839), so the update counts as done only
    when the last sweep record (docs/loop/private/issue_sweep.json "at", written by tools/loop/issue_sweep.py
    record) is newer than that decision or result; a missing record, an older one, or one over 24 hours old
    alerts "issue sweep due". The sweep record is a local file; nothing is fetched for it.
(2) Commits: those on the lead tip (HEAD of the main checkout) on no backup-private ref
    (`git log HEAD --not --remotes=backup-private`) alert once one is over 2 hours old. The public state is read
    from what is real (G-20261212-1300 item 1; the Lambda gate folders it used to read are gone and it logged ok
    while blind): the last push time is the newest dated heading of docs/loop/private/PUSH_RECORD.md, the newest
    "snapshot commit of lead <sha>" line names the lead commit last exported, and the push clone's local
    refs/remotes/origin/main (clone path in config/sync_watch.json, relative to the main checkout) is read; a tip
    commit older than the last push in the record by over 3 hours (clone_older_tolerance_hours) alerts. Lead commits since that snapshot
    (`git log <sha>..HEAD`) that wait over 24 hours alert, and so does any source that cannot be read (the result is
    then "alert", never "ok"). Local refs only; nothing is fetched or pushed.

Each run writes one trace line (mechanism sync_watch) to docs/loop/private/mechanism_trace.jsonl.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanism_common as mc  # noqa: E402

NAME = 'sync_watch'
PROJECT_OWNER = 'seckinozbek1'
PROJECT_REPO = 'project-shimmer-deployment'
COMMIT = re.compile(r'[0-9a-f]{7,40}')
ISSUE_GRACE_MIN = 60
SWEEP_RECORD = 'issue_sweep.json'     # written by tools/loop/issue_sweep.py record at the end of a full sweep
SWEEP_STALE_H = 24
BACKUP_LATE_H = 2
BACKUP_REFS = '--remotes=backup-private'
ORIGIN_MAIN = 'refs/remotes/origin/main'
DECISION = re.compile(r'^## (D-\d+)\b')
WRITTEN = re.compile(r'Written (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) ?([+-]\d{4})')
RESULT = re.compile(r'^## (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) ?([+-]\d{4}):')


def _time(day_minute, zone):
    return dt.datetime.strptime('%s %s' % (day_minute, zone), '%Y-%m-%d %H:%M %z')


def run(argv):
    """(exit code, stdout) of a read-only git or gh call."""
    try:
        done = subprocess.run(argv, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120,
                              creationflags=mc.no_window())
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, str(exc)
    return done.returncode, done.stdout or ''


def decision_events(text):
    """[(id, time)] of every `## D-` heading with a "Written <time>" line within the next three lines."""
    lines = text.splitlines()
    out = []
    for i, line in enumerate(lines):
        m = DECISION.match(line)
        if not m:
            continue
        for follow in lines[i + 1:i + 4]:
            w = WRITTEN.search(follow)
            if w:
                out.append((m.group(1), _time(w.group(1), w.group(2))))
                break
    return out


def result_events(text):
    return [('result %s' % m.group(1), _time(m.group(1), m.group(2)))
            for m in (RESULT.match(line) for line in text.splitlines()) if m]


def _read(path):
    try:
        return Path(path).read_text(encoding='utf-8')
    except OSError:
        return ''


def origin_repo(main, runner):
    """owner/name of the main checkout's origin when it is the project repository, else None."""
    rc, url = runner(['git', '-C', str(main), 'remote', 'get-url', 'origin'])
    m = re.search(r'github\.com[:/]([^/\s]+)/([^/\s]+?)(?:\.git)?\s*$', url.strip()) if rc == 0 else None
    if not m or m.group(1) != PROJECT_OWNER or m.group(2) != PROJECT_REPO:
        return None
    return '%s/%s' % (m.group(1), m.group(2))


def events_of(main, private):
    return decision_events(_read(Path(main) / 'docs' / 'loop' / 'DECISIONS.md')) + \
        result_events(_read(Path(private) / 'FOR_SECKIN.md'))


def sweep_time(private):
    """The time of the last full issue sweep (docs/loop/private/issue_sweep.json "at"), or None."""
    try:
        body = json.loads((Path(private) / SWEEP_RECORD).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return mc_time(body.get('at')) if isinstance(body, dict) else None


def sweep_check(main, private, now):
    """D-839: an issue update counts as done only when the last full sweep is newer than the decision or result
    that made it due; a missing sweep, or one over 24 hours old, is due as well. Local files only."""
    last = sweep_time(private)
    old = [e for e in events_of(main, private) if (now - e[1]).total_seconds() > ISSUE_GRACE_MIN * 60]
    newest = max(old, key=lambda e: e[1]) if old else None
    if last is None:
        due = 'no sweep recorded'
    elif (now - last).total_seconds() > SWEEP_STALE_H * 3600:
        due = 'last sweep over %d hours old' % SWEEP_STALE_H
    elif newest is not None and last < newest[1]:
        due = 'sweep older than %s' % newest[0]
    else:
        due = None
    return {'due': due, 'last_sweep': last.isoformat() if last else None,
            'event': newest[0] if newest else None, 'event_time': newest[1].isoformat() if newest else None}


def issue_check(main, private, now, runner):
    events = events_of(main, private)
    old = [e for e in events if (now - e[1]).total_seconds() > ISSUE_GRACE_MIN * 60]
    if not old:
        return {'due': None, 'note': 'no decision or result older than %d minutes' % ISSUE_GRACE_MIN}
    name, when = max(old, key=lambda e: e[1])
    repo = origin_repo(main, runner)
    if repo is None:
        return {'due': None, 'error': 'origin is not %s; gh not called' % PROJECT_REPO}
    rc, text = runner(['gh', 'issue', 'list', '--repo', repo, '--state', 'all', '--limit', '30', '--json',
                       'number,updatedAt'])
    if rc != 0:
        return {'due': None, 'error': 'gh issue list exit %d' % rc}
    try:
        issues = json.loads(text or '[]')
    except ValueError:
        return {'due': None, 'error': 'gh issue list printed no JSON'}
    updates = [mc_time(i.get('updatedAt')) for i in issues]
    newest = max((u for u in updates if u), default=None)
    due = name if newest is None or newest < when else None
    return {'due': due, 'event': name, 'event_time': when.isoformat(), 'newest_issue_update':
            newest.isoformat() if newest else None}


def mc_time(text):
    try:
        t = dt.datetime.fromisoformat(str(text).replace('Z', '+00:00'))
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def backup_check(main, now, runner):
    rc, text = runner(['git', '-C', str(main), 'log', '--format=%H %ct', '-n', '300', 'HEAD', '--not', BACKUP_REFS])
    if rc != 0:
        return {'late': [], 'error': 'git log exit %d' % rc}
    commits = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].isdigit():
            commits.append((parts[0], dt.datetime.fromtimestamp(int(parts[1]), dt.timezone.utc)))
    late = [c for c, t in commits if (now - t).total_seconds() > BACKUP_LATE_H * 3600]
    return {'unbacked': len(commits), 'late': late}


PUSH_HEADING = re.compile(r'^## (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) ?([+-]\d{2}:?\d{2})')
SNAPSHOT_OF_LEAD = re.compile(r'snapshot commit of lead ([0-9a-f]{7,40})\b')
CONFIG = Path(__file__).resolve().parents[2] / 'config' / 'sync_watch.json'


def load_config(path=None):
    """config/sync_watch.json of this file's own tree as a dict, or None when it cannot be read."""
    try:
        body = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    return body if isinstance(body, dict) else None


def push_record_state(text):
    """(time of the newest dated heading, the newest "snapshot commit of lead <sha>" sha) of PUSH_RECORD.md text.
    "Newest" is by heading time, never by position. Either is None when absent."""
    sections, current = [], None
    for line in text.splitlines():
        m = PUSH_HEADING.match(line)
        if m:
            try:
                current = [_time(m.group(1), m.group(2).replace(':', '')), None]
            except ValueError:
                current = None
                continue
            sections.append(current)
        elif current is not None:
            found = SNAPSHOT_OF_LEAD.findall(line)
            if found:
                current[1] = found[-1]
    if not sections:
        return None, None
    last_push = max(s[0] for s in sections)
    withsha = [s for s in sections if s[1]]
    return last_push, (max(withsha, key=lambda s: s[0])[1] if withsha else None)


def origin_check(main, now, runner, private=None, config=None):
    """The real public state, local files and refs only (G-20261212-1300 item 1): the last push time and the
    newest exported lead snapshot from PUSH_RECORD.md, and the push clone's local origin/main. Alerts when lead
    commits since that snapshot wait over lead_commits_late_hours, or when any source cannot be read."""
    cfg = config if config is not None else load_config()
    if not cfg or not cfg.get('push_clone') or not cfg.get('push_record'):
        return {'late': None, 'errors': ['config/sync_watch.json unreadable or incomplete']}
    errors = []
    hours = cfg.get('lead_commits_late_hours', 24)
    record = Path(main) / cfg['push_record']
    if private is not None:
        record = Path(private) / Path(cfg['push_record']).name
    try:
        text = record.read_text(encoding='utf-8')
    except OSError:
        text = None
        errors.append('push record unreadable')
    last_push, snapshot = push_record_state(text) if text is not None else (None, None)
    if text is not None and last_push is None:
        errors.append('push record has no dated heading')
    if text is not None and snapshot is None:
        errors.append('push record names no snapshot commit of lead')
    ref = cfg.get('push_clone_ref') or ORIGIN_MAIN
    clone = Path(cfg['push_clone'])
    if not clone.is_absolute():      # relative to the main checkout, resolved at run time (no personal path in the config)
        clone = (Path(main) / clone).resolve()
    rc, out = runner(['git', '-C', str(clone), 'log', '-1', '--format=%H %ct', ref, '--'])
    clone_tip, clone_time = None, None
    parts = out.split() if rc == 0 else []
    if len(parts) == 2 and COMMIT.fullmatch(parts[0]) and parts[1].isdigit():
        clone_tip, clone_time = parts[0], dt.datetime.fromtimestamp(int(parts[1]), dt.timezone.utc)
    else:
        errors.append('push clone ref %s unreadable' % ref)
    waiting, oldest_h = None, None
    if snapshot and COMMIT.fullmatch(snapshot):
        rc, out = runner(['git', '-C', str(main), 'log', '--format=%H %ct', '-n', '2000', '--end-of-options',
                          '%s..HEAD' % snapshot])
        if rc != 0:
            errors.append('lead log since snapshot %s unreadable' % snapshot[:12])
        else:
            times = [int(p[1]) for p in (l.split() for l in out.splitlines()) if len(p) == 2 and p[1].isdigit()]
            waiting = len(times)
            oldest_h = round((now.timestamp() - min(times)) / 3600, 2) if times else 0.0
    late = bool(oldest_h is not None and oldest_h > hours)
    tolerance = cfg.get('clone_older_tolerance_hours', 3)
    clone_older = bool(clone_time and last_push and (last_push - clone_time).total_seconds() > tolerance * 3600)
    return {'last_push': last_push.isoformat() if last_push else None, 'snapshot_of_lead': snapshot,
            'push_clone_tip': clone_tip, 'push_clone_tip_time': clone_time.isoformat() if clone_time else None,
            'late_hours': hours, 'clone_older': clone_older, 'clone_tolerance_h': tolerance, 'lead_commits_waiting': waiting, 'oldest_waiting_h': oldest_h, 'late': late, 'errors': errors}


def check(now=None, main=None, private=None, runner=None, config=None):
    """Both checks, the alerts, and one trace line; returns the trace line's details."""
    now = now or mc.now()
    main = Path(main or mc.MAIN)
    private = Path(private or mc.PRIVATE)
    runner = runner or run
    issues = issue_check(main, private, now, runner)
    sweep = sweep_check(main, private, now)
    backup = backup_check(main, now, runner)
    origin = origin_check(main, now, runner, private, config)
    if issues.get('due'):
        mc.alert('sync:issue:%s' % issues['due'], 'issue update due: %s (written %s; newest issue update %s).'
                 % (issues['due'], issues['event_time'][:16].replace('T', ' '), issues['newest_issue_update']))
    if sweep.get('due'):
        mc.alert('sync:sweep:%s' % (sweep['event'] or sweep['due']), 'issue sweep due: %s (last sweep %s). Sweep '
                 'all open issues, then run tools/loop/issue_sweep.py record and line (D-839).'
                 % (sweep['due'], sweep['last_sweep'] or 'none'))
    if backup.get('late'):
        mc.alert('sync:backup:%s' % backup['late'][0][:12], 'Commits on the lead tip not on any backup-private ref '
                 'for over %d hours: %d (oldest late %s). Run tools/loop/backup_private.py.'
                 % (BACKUP_LATE_H, len(backup['late']), backup['late'][-1][:12]))
    if origin.get('late'):
        mc.alert('sync:origin:late:%s' % origin['snapshot_of_lead'][:12], '%d lead commits since the last public '
                 'snapshot (lead %s, last push %s) wait over %d hours, the oldest %.1f hours; push through the '
                 'pre-push scan when the operator says to push.' % (origin['lead_commits_waiting'],
                 origin['snapshot_of_lead'][:12], origin['last_push'], origin['late_hours'], origin['oldest_waiting_h']))
    if origin.get('clone_older'):
        mc.alert('sync:origin:clone_older:%s' % origin['last_push'], 'The push clone\'s origin/main tip (%s, committed %s) is '
                 'older than the last push in PUSH_RECORD.md (%s) by more than %d hours: the record and the clone '
                 'disagree.' % (origin['push_clone_tip'][:12], origin['push_clone_tip_time'], origin['last_push'],
                                origin['clone_tolerance_h']))
    if origin.get('errors'):
        mc.alert('sync:origin:blind:%s' % ';'.join(origin['errors']), 'public state unreadable, so not checked: %s.'
                 % '; '.join(origin['errors']))
    result = 'alert' if issues.get('due') or sweep.get('due') or backup.get('late') or origin.get('late') or origin.get('clone_older') or origin.get('errors') else 'ok'
    details = {'issues': issues, 'issue_sweep': sweep, 'backup_private': backup, 'origin_main': origin}
    mc.trace(NAME, result, **details)
    return dict(details, result=result)


if __name__ == '__main__':
    print(json.dumps(check(), indent=1, default=str))
