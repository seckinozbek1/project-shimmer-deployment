#!/usr/bin/env python3
"""Check 519 (lane/launch-chain): the watchdog's issue and remote freshness checks (tools/loop/sync_watch.py),
Seckin 18 November 2026 13:53.

On invented fixtures in a temporary directory: a DECISIONS.md and a FOR_SECKIN.md with written times, a gate
folder with an evidence result, and a fake runner standing in for git and gh (it records every argument list, so
the proofs also see that nothing is fetched or pushed and that the private and public remotes are never mixed).
Proofs:

  issue_update_due      a decision or result over 60 minutes old with no issue update after it alerts "issue update
                        due: D-xxx"; an issue update after it, or an event under 60 minutes, does not
  origin_only           gh is called only for the project repository, owner and name pinned; another origin is
                        refused and gh not called
  unbacked_commits      commits on the lead tip on no backup-private ref alert after 2 hours, read from the
                        backup-private refs only
  public_state_late     G-20261212-1300 item 1: lead commits since the newest "snapshot commit of lead <sha>" of
                        PUSH_RECORD.md that wait over 24 hours alert; under 24 hours or none do not; the push
                        clone's local ref is read, nothing is fetched or pushed
  public_state_blind    a missing push record, no dated heading, no snapshot line, an unreadable push clone ref or
                        an unreadable lead log each alert and the trace says alert, never ok; the newest heading
                        by time (not by position, +03:00 and +0300 both read) names the snapshot
  clone_older           item 9: the push clone's tip commit older than the last PUSH_RECORD push by over 3 hours alerts;
                        inside the tolerance or newer does not; the clone path is resolved from the main checkout
  issue_sweep_due       D-839: no sweep record alerts "issue sweep due"; a record older than the decision alerts;
                        a fresh record does not; a record over 24 hours old alerts with no decision at all
  sweep_record          tools/loop/issue_sweep.py record writes the per-milestone counts from a faked gh api reply
                        (project origin only, another origin refused and gh not called), and line gives the
                        FOR_SECKIN line and the panel REL gh object; the fresh record then clears the sweep alert

Each proof is run as built (passes), neutralised (must fail), restored and run again (passes).
"""
from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mechanism_common as mc  # noqa: E402
import sync_watch as sw  # noqa: E402

NOW = dt.datetime(2026, 11, 18, 14, 0, tzinfo=dt.timezone(dt.timedelta(hours=3)))
PROJECT = 'https://github.com/seckinozbek1/project-shimmer-deployment.git'
CLONE = 'fake_clone'
CONFIG = {'push_clone': '../' + CLONE, 'clone_older_tolerance_hours': 3, 'push_clone_ref': 'refs/remotes/origin/main', 'push_record': 'docs/loop/private/PUSH_RECORD.md',
          'lead_commits_late_hours': 24}
SNAPSHOT = 'a1b2c3d4'


def stamp(minutes_ago):
    return (NOW - dt.timedelta(minutes=minutes_ago)).strftime('%Y-%m-%d %H:%M %z')


class Fake:
    def __init__(self, origin=PROJECT, issues=(), unbacked=(), waiting=(), clone_ok=True, log_ok=True, clone_age_h=0.5):
        self.origin, self.issues, self.unbacked = origin, list(issues), list(unbacked)
        self.waiting, self.clone_ok, self.log_ok = list(waiting), clone_ok, log_ok   # waiting: (sha, hours old)
        self.calls = []
        self.clone_dirs, self.clone_age_h = [], clone_age_h

    def __call__(self, argv):
        self.calls.append(list(argv))
        if argv[:1] == ['gh']:
            return 0, json.dumps([{'number': n, 'updatedAt': u} for n, u in self.issues])
        if 'get-url' in argv:
            return 0, self.origin + '\n'
        if 'log' in argv and argv[argv.index('-C') + 1].endswith(CLONE):      # the push clone's local origin/main
            self.clone_dirs.append(argv[argv.index('-C') + 1])
            return (0, '%s %d\n' % ('9' * 40, int((NOW - dt.timedelta(hours=self.clone_age_h)).timestamp()))) \
                if self.clone_ok else (128, '')
        if 'log' in argv and any(a.endswith('..HEAD') for a in argv):     # lead commits since the snapshot
            if not self.log_ok:
                return 128, ''
            return 0, ''.join('%s %d\n' % (sha, int((NOW - dt.timedelta(hours=h)).timestamp())) for sha, h in self.waiting)
        if 'log' in argv:
            if '--remotes=backup-private' not in argv:
                return 0, ''     # the fake's other remotes hold every commit
            return 0, ''.join('%s %d\n' % (sha, int((NOW - dt.timedelta(hours=h)).timestamp())) for sha, h in self.unbacked)
        return 1, ''

    def pushed_or_fetched(self):
        return any(a in ('push', 'fetch', 'pull') for argv in self.calls for a in argv)


class Fixture:
    def __init__(self, decisions='', results='', sweep_min=1, record='default'):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.base = Path(self.tmp.name)
        (self.base / 'docs' / 'loop' / 'private').mkdir(parents=True)
        self.private = self.base / 'docs' / 'loop' / 'private'
        (self.base / 'docs' / 'loop' / 'DECISIONS.md').write_text(decisions, encoding='utf-8')
        (self.private / 'FOR_SECKIN.md').write_text(results, encoding='utf-8')
        if sweep_min is not None:     # the other proofs run with a fresh sweep record, so only their own alert shows
            (self.private / 'issue_sweep.json').write_text(json.dumps(
                {'at': (NOW - dt.timedelta(minutes=sweep_min)).isoformat(), 'closed': 0, 'updated': 0,
                 'milestones': {}}), encoding='utf-8')
        if record == 'default':     # a healthy push record: the other proofs see only their own alert
            record = push_record((('2026-11-18 13:00 +0300', SNAPSHOT),))
        if record is not None:
            (self.private / 'PUSH_RECORD.md').write_text(record, encoding='utf-8')
        self.patches = [patch.object(mc, 'PRIVATE', self.private), patch.object(mc, 'TRACE', self.private / 'trace.jsonl'),
                        patch.object(mc, 'ALERT', self.private / 'ALERT.md'),
                        patch.object(mc, 'ALERT_STATE', self.private / 'alert_state.json'),
                        patch.object(mc, 'MAIN', self.base)]

    def __enter__(self):
        for p in self.patches:
            p.start()
        return self

    def __exit__(self, *exc):
        for p in reversed(self.patches):
            p.stop()
        self.tmp.cleanup()

    def check(self, fake):
        return sw.check(now=NOW, main=self.base, private=self.private, runner=fake, config=CONFIG)

    def alert_text(self):
        try:
            return mc.ALERT.read_text(encoding='utf-8')
        except OSError:
            return ''

    def traces(self):
        return [x.get('result') for x in mc.read_trace() if x.get('mechanism') == sw.NAME]


def decisions(*entries):
    return ''.join('## %s: a decision\nWritten %s by the lead.\n- What: x\n\n' % (d, stamp(m)) for d, m in entries)


def results(*minutes):
    return '# For Seckin\n\n' + ''.join('## %s: a verified result\n\ntext\n\n' % stamp(m) for m in minutes)


def push_record(entries):
    """entries: (heading time text, snapshot sha or None), in file order (not time order)."""
    out = '# Push record\n\n'
    for when, sha in entries:
        out += '## %s: a push\n\nFrom the clean push clone.%s\n\n' % (when, ' One snapshot commit of lead %s.' % sha if sha else '')
    return out


def iso_ago(minutes):
    return (NOW - dt.timedelta(minutes=minutes)).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def caught(fn):
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001
        return 'raised %s' % type(exc).__name__


def observe_issue_update_due():
    out = []
    for ds, rs, issue_min in (([('D-900', 90)], [], 100),        # decision 90 min old, issue before it: due
                              ([('D-900', 90)], [], 80),         # issue after it: not due
                              ([('D-900', 30)], [], 100),        # decision under 60 minutes: not yet
                              ([('D-900', 120)], [75], 100)):    # the newer verified result is due
        with Fixture(decisions(*ds), results(*rs)) as f:
            r = f.check(Fake(issues=[(7, iso_ago(issue_min))]))
            out.append((r['issues'].get('due'), 'issue update due: ' in f.alert_text(), f.traces()))
    return out


def expected_issue_update_due():
    return [('D-900', True, ['alert']), (None, False, ['ok']), (None, False, ['ok']),
            ('result %s' % stamp(75)[:16], True, ['alert'])]


def neutralise_issue_update_due():
    return patch.object(sw, 'decision_events', lambda text: [])


def observe_origin_only():
    out = []
    for origin in (PROJECT, 'https://github.com/seckinozbek1/some-other-repo.git',
                   'https://github.com/someone-else/project-shimmer-deployment.git'):
        with Fixture(decisions(('D-901', 90))) as f:
            fake = Fake(origin=origin)
            r = f.check(fake)
            gh = [c for c in fake.calls if c[0] == 'gh']
            out.append((r['issues'].get('due'), len(gh), gh[0][gh[0].index('--repo') + 1] if gh else None))
    return out


def expected_origin_only():
    return [('D-901', 1, 'seckinozbek1/project-shimmer-deployment'), (None, 0, None), (None, 0, None)]


def neutralise_origin_only():
    return patch.object(sw, 'PROJECT_OWNER', 'someone-else')


def observe_unbacked_commits():
    with Fixture() as f:
        fake = Fake(unbacked=[('a' * 40, 1), ('b' * 40, 3)])
        r = f.check(fake)
        logs = [c for c in fake.calls if 'log' in c and not any(a.endswith(CLONE) for a in c) and not any(a.endswith('..HEAD') for a in c)]
        return (r['backup_private'], 'not on any backup-private ref' in f.alert_text(),
                all('--remotes=backup-private' in c and not any('origin' in a for a in c) for c in logs),
                fake.pushed_or_fetched())


def expected_unbacked_commits():
    return {'unbacked': 2, 'late': ['b' * 40]}, True, True, False


def neutralise_unbacked_commits():
    return patch.object(sw, 'BACKUP_REFS', '--remotes=origin')


def observe_public_state_late():
    out = []
    for waiting in ([('b' * 40, 30), ('c' * 40, 2)],     # the oldest waits 30 hours: alert
                    [('c' * 40, 23)],                    # under 24 hours: ok
                    []):                                 # nothing since the snapshot: ok
        with Fixture() as f:
            fake = Fake(waiting=waiting)
            r = f.check(fake)['origin_main']
            logs = [c for c in fake.calls if any(a.endswith('..HEAD') for a in c)]
            out.append((r.get('late'), r.get('lead_commits_waiting'), 'lead commits since the last public' in f.alert_text(),
                        f.traces(), [c[c.index('--end-of-options') + 1] for c in logs], fake.pushed_or_fetched()))
    return out


def expected_public_state_late():
    since = SNAPSHOT + '..HEAD'
    return [(True, 2, True, ['alert'], [since], False), (False, 1, False, ['ok'], [since], False),
            (False, 0, False, ['ok'], [since], False)]


def neutralise_public_state_late():
    return patch.object(sw, 'push_record_state', lambda text: (NOW, 'ffffffff'))


def observe_clone_older():
    out = []
    for age_h in (30, 2, 0.5):     # the record's last push is at 13:00 on 18 November, an hour before NOW
        with Fixture(record=push_record((('2026-11-18 13:00 +0300', SNAPSHOT),))) as f:
            fake = Fake(clone_age_h=age_h)
            r = f.check(fake)['origin_main']
            out.append((r.get('clone_older'), 'older than the last push' in f.alert_text(), f.traces(),
                        fake.clone_dirs == [str((f.base / '..' / CLONE).resolve())]))
    return out


def expected_clone_older():
    # NOW is 14:00; the clone tip is age_h before NOW: 30 h (older than the 13:00 push by 29 h), 2 h (12:00, 1 h older:
    # inside the 3 h tolerance), 0.5 h (13:30, newer)
    return [(True, True, ['alert'], True), (False, False, ['ok'], True), (False, False, ['ok'], True)]


def neutralise_clone_older():
    return patch.dict(CONFIG, {'clone_older_tolerance_hours': 10 ** 6})


def observe_public_state_blind():
    out = []
    ordered = push_record((('2026-11-10 13:00 +0300', SNAPSHOT), ('2026-11-17 10:00 +03:00', 'd4e5f6a7'),
                           ('2026-11-12 09:00 +0300', None)))
    cases = (dict(record=None),                                     # no push record: blind
             dict(record='# Push record\n\nno headings\n'),         # no dated heading: blind
             dict(record=push_record((('2026-11-18 13:00 +0300', None),))),   # no snapshot line: blind
             dict(record=ordered, clone_ok=False),                  # the push clone's ref cannot be read: blind
             dict(record=ordered, log_ok=False),                    # the lead log cannot be read: blind
             dict(record=ordered))                                  # everything readable: the newest by time wins
    for case in cases:
        with Fixture(record=case['record']) as f:
            fake = Fake(clone_ok=case.get('clone_ok', True), log_ok=case.get('log_ok', True))
            r = f.check(fake)['origin_main']
            logs = [c for c in fake.calls if any(a.endswith('..HEAD') for a in c)]
            out.append((bool(r.get('errors')), 'public state unreadable' in f.alert_text(), f.traces(),
                        r.get('snapshot_of_lead'), r.get('last_push', '')[:10] if r.get('last_push') else None,
                        [c[c.index('--end-of-options') + 1] for c in logs]))
    return out


def expected_public_state_blind():
    return [(True, True, ['alert'], None, None, []), (True, True, ['alert'], None, None, []),
            (True, True, ['alert'], None, '2026-11-18', []), (True, True, ['alert'], 'd4e5f6a7', '2026-11-17', ['d4e5f6a7..HEAD']),
            (True, True, ['alert'], 'd4e5f6a7', '2026-11-17', ['d4e5f6a7..HEAD']),
            (False, False, ['ok'], 'd4e5f6a7', '2026-11-17', ['d4e5f6a7..HEAD'])]


def neutralise_public_state_blind():
    return patch.object(sw, 'push_record_state', lambda text: (NOW, SNAPSHOT))


def observe_issue_sweep_due():
    out = []
    for ds, sweep_min in (([('D-902', 90)], None),          # no sweep record: due
                          ([('D-902', 90)], 120),           # the sweep is older than the decision: due
                          ([('D-902', 90)], 10),            # a fresh sweep after the decision: not due
                          ([], 25 * 60)):                   # no decision, but the last sweep is over 24 hours old
        with Fixture(decisions(*ds), sweep_min=sweep_min) as f:
            fake = Fake(issues=[(7, iso_ago(5))])            # the issue update itself is after the decision
            r = f.check(fake)
            out.append((bool(r['issue_sweep'].get('due')), r['issue_sweep'].get('last_sweep') is not None,
                        'issue sweep due: ' in f.alert_text(), f.traces(), fake.pushed_or_fetched()))
    return out


def expected_issue_sweep_due():
    return [(True, False, True, ['alert'], False), (True, True, True, ['alert'], False),
            (False, True, False, ['ok'], False), (True, True, True, ['alert'], False)]


def neutralise_issue_sweep_due():
    return patch.object(sw, 'sweep_time', lambda private: NOW)


MILESTONES = [{'title': 'v1.0-alpha', 'open_issues': 4, 'closed_issues': 11, 'description': 'not read'},
              {'title': 'research preview', 'open_issues': 0, 'closed_issues': 2},
              {'title': 'beta', 'open_issues': 9, 'closed_issues': 0},
              {'title': '1.0', 'open_issues': 3, 'closed_issues': 1}]


class FakeGhApi(Fake):
    def __call__(self, argv):
        if argv[:2] == ['gh', 'api']:
            self.calls.append(list(argv))
            return 0, json.dumps(MILESTONES)
        return super().__call__(argv)


def observe_sweep_record():
    import issue_sweep
    out = []
    for origin in (PROJECT, 'https://github.com/someone-else/project-shimmer-deployment.git'):
        with Fixture(sweep_min=None) as f:
            fake = FakeGhApi(origin=origin)
            try:
                issue_sweep.record(5, 3, main=f.base, private=f.private, runner=fake, now=NOW)
            except issue_sweep.SweepError:
                pass
            body = issue_sweep.load(f.private)
            gh = [c for c in fake.calls if c[0] == 'gh']
            line = issue_sweep.for_seckin_line(body) if body else None
            panel = issue_sweep.panel_gh(body) if body else None
            fresh = f.check(Fake(issues=[(7, iso_ago(5))]))['issue_sweep'].get('due') if body else 'no record'
            out.append((body and body['milestones'], line, panel and panel['alpha'], panel and panel['v11']['open'],
                        [c[2] for c in gh], fresh, fake.pushed_or_fetched()))
    return out


def expected_sweep_record():
    at = NOW.isoformat(timespec='seconds')
    return [({'v1.0-alpha': {'open': 4, 'closed': 11}, 'research preview': {'open': 0, 'closed': 2},
              'beta': {'open': 9, 'closed': 0}, '1.0': {'open': 3, 'closed': 1}},
             'GitHub taraması: 5 konu kapandı, 3 güncellendi; açık: v1.0-alpha 4, research preview 0, '
             'Transition: backups, cleanup and RunPod setup -, beta 9, 1.0 3',
             {'open': 4, 'closed': 11, 'at': at}, 3,
             ['repos/seckinozbek1/project-shimmer-deployment/milestones?state=all&per_page=100'], None, False),
            (None, None, None, None, [], 'no record', False)]


def neutralise_sweep_record():
    import issue_sweep
    return patch.object(issue_sweep, 'milestone_counts', lambda main=None, runner=None: {})


PROOFS = ('issue_update_due', 'origin_only', 'unbacked_commits', 'public_state_late', 'public_state_blind', 'clone_older',
          'issue_sweep_due', 'sweep_record')


def run_all():
    done, space = [], globals()
    for name in PROOFS:
        observe, expected, neutralise = space['observe_' + name], space['expected_' + name], space['neutralise_' + name]
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                first = observe()
                with neutralise():
                    broken = caught(observe)
                again = observe()
        except Exception as exc:  # noqa: BLE001
            return 'FAIL', '%s: %s %s' % (name, type(exc).__name__, str(exc)[:300])
        if first != expected():
            return 'FAIL', '%s as built: %s' % (name, str(first)[:600])
        if broken == expected():
            return 'FAIL', '%s still passes when neutralised' % name
        if again != expected():
            return 'FAIL', '%s after restore: %s' % (name, str(again)[:400])
        done.append('%s (neutralised: %s)' % (name, str(broken)[:160]))
    return 'PASS', '%d proofs, each neutralise, fail, restore, pass, no git or gh call: %s' % (len(done), '; '.join(done))


if __name__ == '__main__':
    status, detail = run_all()
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
