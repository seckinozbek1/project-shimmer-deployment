#!/usr/bin/env python3
"""Checks for tools/loop/issue_health.py (the daily GitHub issue health script).

On invented fixtures in a temporary directory only: fake gh and git output through the injectable runner, a fake panel
copy, a fake PUSH_RECORD.md and a fake ALERT.md. No real private file, panel, ALERT.md or GitHub call is touched. Names
in the fixtures are placeholders.

  clean_run          a healthy fixture crosses no threshold and writes no ALERT line
  stale_alert        a planted stale issue is caught and one dated ALERT line is written
  triage_review      only a "Triage:" comment or creation inside the window is review: a sweep comment in new wording
                     and a fresh updatedAt leave the issue stale
  waiting_excuses    a "waiting on <named>" line in the body or in a Triage: comment excuses a stale issue
  sweep_waiting      the same line in a non-Triage comment, or naming only a cycle, does not excuse
  finished_milestone an open issue in a finished milestone is caught
  no_milestone       an issue with no milestone is listed
  title_label        a stray Alternatif title with no alternative or conditional label is caught
  panel_no_number    a live panel item with no #N is caught
  terminal_exempt    done, moved and off rows need no number
  panel_missing      an open beta issue missing from the panel is caught
  count_differs      the open count against the panel's GitHub figure
  push_late          over one day since the last push with commits waiting (time from PUSH_RECORD.md headings)
  push_unknown       no dated heading is an unknown push time and an alert; origin/main is never read
  export_source      unpushed counts lead commits since the newest export's source commit (newest line wins), unknown
                     and alerting when none can be read
  no_repeat          an identical line already at the top is not written again
  top_placement      the line goes directly under the heading
  refused_alert      a gh failure and an uncaught exception each write one "issue health refused" line
  alert_unreadable   an ALERT.md that cannot be read refuses and is not replaced
  config_refusal     a bad --config and a bad default config each still write the refused line to ALERT.md
  alert_lock         a held ALERT.md.lock refuses, and the lock is gone after a write
  interleaved_append an append made by another writer between the read and the replace is kept
  private_folder     a missing private folder is made
  refusal_stderr     a refusal whose own line cannot be written exits 3 with the reason on stderr, not stdout
  alert_missing      a missing ALERT.md starts a fresh one
  alert_crlf         a CRLF ALERT.md stays CRLF
  alert_bom          a leading BOM is stripped
  limit_refused      a list that reaches the limit is refused
  command_guard      gh api and any other command outside gh issue, gh label, git log, git rev-list is refused

Each proof is run as built (passes), neutralised (must fail), restored and run again (passes).
"""
from __future__ import annotations

import contextlib
import copy
import datetime as dt
import io
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import issue_health as ih  # noqa: E402

TZ = dt.timezone(dt.timedelta(hours=3))
NOW = dt.datetime(2026, 12, 12, 10, 0, tzinfo=TZ)
PROOFS = ['clean_run', 'stale_alert', 'triage_review', 'waiting_excuses', 'sweep_waiting', 'finished_milestone',
          'no_milestone', 'title_label', 'panel_no_number', 'terminal_exempt', 'panel_missing', 'count_differs',
          'push_late', 'push_unknown', 'export_source', 'no_repeat', 'top_placement', 'refused_alert',
          'alert_unreadable', 'config_refusal', 'alert_lock', 'interleaved_append', 'private_folder',
          'refusal_stderr', 'alert_missing', 'alert_crlf', 'alert_bom', 'limit_refused', 'command_guard']
_cfg = {'value': ih.load_config()}


def cfg():
    return _cfg['value']


@contextlib.contextmanager
def cfg_changed(**kw):
    saved = _cfg['value']
    new = copy.deepcopy(saved)
    new.update(kw)
    _cfg['value'] = new
    try:
        yield
    finally:
        _cfg['value'] = saved


def iso(days_ago=0.0, hours_ago=0.0):
    return (NOW - dt.timedelta(days=days_ago, hours=hours_ago)).isoformat()


def issue(number, title='A task', milestone='beta', labels=(), updated=1.0, created=2.0, comments=(), body=''):
    return {'number': number, 'title': title, 'milestone': {'title': milestone} if milestone else None,
            'labels': [{'name': l} for l in labels], 'updatedAt': iso(updated), 'createdAt': iso(created),
            'comments': list(comments), 'body': body}


def stale_issue(number, **kw):
    kw.setdefault('created', 30.0)
    kw.setdefault('updated', 0.1)
    return issue(number, **kw)


def comment(days_ago, body):
    return {'createdAt': iso(days_ago), 'body': body}


def base_issues():
    return [issue(10), issue(11, milestone='1.0')]


def base_panel(open_count=2):
    return {'STAMP_ISO': iso(hours_ago=1),
            'OPEN': [['Task ten', 'run', 'Working. GitHub #10']],
            'PLAN': [['1', 'Plan item', 'done', 'finished, no number needed']],
            'V105': [], 'RES': [], 'KPIS': [],
            'REL': [{'gh': {'open': open_count, 'closed': 3, 'at': iso()},
                     'items': [['Eleven', 'run', '#11']]}]}


def make_record(push_hours=2.0, sources=('1111aaaa', '2222bbbb')):
    lines = ['# Push record', '']
    for k, sha in enumerate(sources):
        when = NOW - dt.timedelta(hours=(push_hours or 0) + 100 * (len(sources) - 1 - k))
        lines += ['## %s Export %d' % (when.strftime('%Y-%m-%d %H:%M +03:00'), k),
                  '', '- main aaa to bbb, one snapshot commit of lead %s by export_public_tree.py.' % sha, '']
    if push_hours is not None and not sources:
        lines += ['## %s Partial push' % (NOW - dt.timedelta(hours=push_hours)).strftime('%Y-%m-%d %H:%M +03:00'), '']
    return '\n'.join(lines) + '\n'


class Fake:
    """The injectable runner: gh issue list and git rev-list answered from fixtures."""

    def __init__(self, issues, unpushed=0, fail=False, boom=False):
        self.issues, self.unpushed, self.fail, self.boom, self.calls, self.ranges = issues, unpushed, fail, boom, [], []

    def __call__(self, argv, cwd=None):
        self.calls.append(list(argv))
        if self.boom:
            raise RuntimeError('fixture explosion')
        if argv[:3] == ['gh', 'issue', 'list']:
            return (1, '') if self.fail else (0, json.dumps(self.issues))
        if 'rev-list' in argv:
            self.ranges.append(argv[-1])
            return 0, '%d\n' % self.unpushed
        return 1, ''


KEEP = object()


def scenario(issues, panel=None, push_hours=2.0, unpushed=0, runs=1, open_count=None, record=KEEP, alert=KEEP,
             guard=False, fail=False, boom=False, sources=('1111aaaa', '2222bbbb')):
    """Run the script on fixtures; returns a namespace: rec, alert (bytes), calls, ranges, out (guarded result)."""
    with tempfile.TemporaryDirectory() as d:
        main = Path(d)
        private = main / 'docs' / 'loop' / 'private'
        copies = private / 'panel' / 'copies'
        copies.mkdir(parents=True)
        panel = base_panel(len(issues) if open_count is None else open_count) if panel is None else panel
        (copies / 'durum_20261212-0900.json').write_text(json.dumps(panel), encoding='utf-8')
        alert_path = private / 'ALERT.md'
        if alert is KEEP:
            alert_path.write_bytes(b'# ALERT\n\nolder line\n')
        elif alert == 'dir':
            alert_path.mkdir()
        elif alert is not None:
            alert_path.write_bytes(alert)
        text = make_record(push_hours, sources) if record is KEEP else record
        if text is not None:
            (private / 'PUSH_RECORD.md').write_text(text, encoding='utf-8', newline='\n')
        runner = Fake(issues, unpushed, fail, boom)
        rec, out = None, None
        for _ in range(runs):
            if guard:
                out = ih.guarded(main=main, private=private, runner=runner, now=NOW, cfg=cfg())
            else:
                rec, _wrote = ih.health(main=main, private=private, runner=runner, now=NOW, cfg=cfg())
        data = alert_path.read_bytes() if alert_path.is_file() else None
    return SimpleNamespace(rec=rec, alert=data, calls=runner.calls, ranges=runner.ranges, out=out)


def alert_lines(data):
    return [l for l in (data or b'').decode('utf-8', 'replace').splitlines() if l.lstrip('\ufeff').startswith('2026-')]


# ------------------------------------------------------------------ proofs

def observe_clean_run():
    r = scenario(base_issues())
    return (r.rec['alert'], len(alert_lines(r.alert)))


def expected_clean_run():
    return (False, 0)


def neutralise_clean_run():
    return patch.object(ih, 'thresholds', lambda rec: True)


def observe_stale_alert():
    r = scenario(base_issues() + [stale_issue(20)], open_count=3)
    return (r.rec['stale'], len(alert_lines(r.alert)))


def expected_stale_alert():
    return ([20], 1)


def neutralise_stale_alert():
    return patch.object(ih, 'last_activity', lambda issue, cfg: NOW)


def observe_triage_review():
    sweep = comment(1.0, 'Checked again today, nothing moved on this one.')
    issues = base_issues() + [
        stale_issue(21, comments=[comment(10.0, 'Triage: open, next step is the rerun'), sweep]),
        stale_issue(28, comments=[comment(2.0, 'Triage: open, next step is the rerun')]),
        issue(29, created=3.0, updated=3.0)]
    r = scenario(issues, open_count=5)
    return r.rec['stale']


def expected_triage_review():
    return [21]


def neutralise_triage_review():
    return patch.object(ih, 'is_review_comment', lambda body, cfg: True)


def observe_waiting_excuses():
    issues = base_issues() + [
        stale_issue(22, body="Waiting on Person A's decision"),
        stale_issue(23, comments=[comment(10.0, 'Triage: open. Waiting on #55 to land')]),
        stale_issue(24)]
    r = scenario(issues, open_count=5)
    return r.rec['stale']


def expected_waiting_excuses():
    return [24]


def neutralise_waiting_excuses():
    return patch.object(ih, 'has_waiting', lambda issue, cfg: False)


def observe_sweep_waiting():
    issues = base_issues() + [
        stale_issue(25, comments=[comment(1.0, 'Weekly check, nothing new. Waiting on Person A')]),
        stale_issue(26, comments=[comment(1.0, 'Update: still here. Waiting on the v1.0 cycle')]),
        stale_issue(27, body='Waiting on the v1.0 cycle'),
        stale_issue(28, body='Waiting on D-1500 and Person A')]
    r = scenario(issues, open_count=6)
    return r.rec['stale']


def expected_sweep_waiting():
    return [25, 26, 27]


def neutralise_sweep_waiting():
    """The old rule: any waiting-on text in the body or in any comment excuses."""
    import re as _re
    pat = _re.compile(ih.load_config()['waiting_pattern'], _re.I)
    return patch.object(ih, 'has_waiting', lambda issue, cfg: bool(pat.search(str(issue.get('body') or ''))) or any(
        pat.search(str(c.get('body') or '')) for c in issue.get('comments') or []))


def observe_finished_milestone():
    issues = base_issues() + [issue(30, milestone='v1.0-alpha'), issue(31, milestone='Transition: backups, cleanup')]
    r = scenario(issues, open_count=4)
    return r.rec['finished_milestone']


def expected_finished_milestone():
    return [30, 31]


def neutralise_finished_milestone():
    return patch.object(ih, 'in_finished_milestone', lambda issue, cfg: False)


def observe_no_milestone():
    r = scenario(base_issues() + [issue(32, milestone=None)], open_count=3)
    return r.rec['no_milestone']


def expected_no_milestone():
    return [32]


def neutralise_no_milestone():
    return patch.object(ih, 'lacks_milestone', lambda issue: False)


def observe_title_label():
    issues = base_issues() + [issue(40, title='Alternatif: another route'),
                              issue(41, title='Koşullu step', labels=['conditional']),
                              issue(42, title='Alternatif route', labels=['alternative'])]
    r = scenario(issues, open_count=5)
    return r.rec['title_without_label']


def expected_title_label():
    return [40]


def neutralise_title_label():
    return patch.object(ih, 'label_names', lambda i: {'alternative'})


def observe_panel_no_number():
    panel = base_panel()
    panel['OPEN'].append(['Live item without number', 'run', 'no reference here'])
    r = scenario(base_issues(), panel=panel)
    return r.rec['panel']['items_without_issue']


def expected_panel_no_number():
    return ['OPEN: Live item without number']


def neutralise_panel_no_number():
    return patch.object(ih, 'row_refs', lambda row: {10, 11})


def observe_terminal_exempt():
    panel = base_panel()
    panel['OPEN'] += [['Finished one', 'done', 'no number'], ['Moved one', 'moved', 'no number'],
                      ['Off one', 'off', 'no number']]
    r = scenario(base_issues(), panel=panel)
    return r.rec['panel']['items_without_issue']


def expected_terminal_exempt():
    return []


def neutralise_terminal_exempt():
    return patch.object(ih, 'is_live', lambda state, cfg: True)


def observe_panel_missing():
    issues = base_issues() + [issue(50), issue(51, labels=['alternative'])]
    panel = base_panel(4)
    panel['OPEN'].append(['Fifty-one with company', 'run', '#51 and #10'])
    r = scenario(issues, panel=panel)
    return r.rec['panel']['issues_missing']


def expected_panel_missing():
    return [50, 51]


def neutralise_panel_missing():
    return patch.object(ih, 'row_refs', lambda row: {10, 11, 50, 51})


def observe_count_differs():
    r = scenario(base_issues(), panel=base_panel(7))
    return (r.rec['panel']['count_differs'], r.rec['panel']['panel_open'])


def expected_count_differs():
    return (True, 7)


def neutralise_count_differs():
    return patch.object(ih, 'panel_gh_open', lambda panel, cfg: None)


def observe_push_late():
    late = scenario(base_issues(), push_hours=30.0, unpushed=4)
    none = scenario(base_issues(), push_hours=30.0, unpushed=0)
    return (late.rec['push_late'], none.rec['push_late'], b'last push 30 hours ago with 4 commits' in late.alert)


def expected_push_late():
    return (True, False, True)


def neutralise_push_late():
    real = ih.push_facts

    def facts(runner, cfg, main, now, private=None):
        out = real(runner, cfg, main, now, private)
        out['hours'] = 1.0
        return out
    return patch.object(ih, 'push_facts', facts)


def observe_push_unknown():
    r = scenario(base_issues(), record='# Push record\n\nno dated heading, snapshot commit of lead 3333cccc\n')
    return (r.rec['push']['hours'], r.rec['alert'], b'last push time unknown' in r.alert,
            any('log' in c for c in r.calls))


def expected_push_unknown():
    return (None, True, True, False)


def neutralise_push_unknown():
    return patch.object(ih, 'last_push_time', lambda private, cfg: NOW - dt.timedelta(hours=1))


def observe_export_source():
    r = scenario(base_issues(), unpushed=7)
    r2 = scenario(base_issues(), record='# Push record\n\n## 2026-12-12 08:00 +03:00 Partial push\n\nnothing else\n')
    return (r.ranges, r.rec['push']['unpushed'], r2.rec['push']['unpushed'], r2.rec['alert'],
            b'unpushed lead commits unknown' in r2.alert)


def expected_export_source():
    return (['2222bbbb..lead/night-20261119'], 7, None, True, True)


def neutralise_export_source():
    return patch.object(ih, 'last_export_source', lambda private, cfg: 'ffff0000')


def observe_no_repeat():
    r = scenario(base_issues() + [stale_issue(20)], open_count=3, runs=2)
    return len(alert_lines(r.alert))


def expected_no_repeat():
    return 1


def neutralise_no_repeat():
    return patch.object(ih, 'same_as_top', lambda rest, line: False)


def observe_top_placement():
    r = scenario(base_issues() + [stale_issue(20)], open_count=3)
    text = r.alert.decode('utf-8')
    return text.index('Issue health') < text.index('older line')


def expected_top_placement():
    return True


def neutralise_top_placement():
    return patch.object(ih, 'insert_top', lambda head, rest, dated: head + '\n\n' + rest.strip('\n') + '\n\n' + dated + '\n')


def observe_refused_alert():
    out = []
    for kw in ({'fail': True}, {'boom': True}):
        r = scenario(base_issues(), guard=True, **kw)
        lines = alert_lines(r.alert)
        out.append((r.out[0], len(lines), bool(lines) and 'issue health refused: ' in lines[0]))
    return out


def expected_refused_alert():
    return [(2, 1, True), (2, 1, True)]


def neutralise_refused_alert():
    return patch.object(ih, 'put_alert', lambda path, line, now: False)


def observe_alert_unreadable():
    r = scenario(base_issues() + [stale_issue(20)], open_count=3, alert='dir', guard=True)
    return (r.out[0], r.out[1][:62], r.alert)


def expected_alert_unreadable():
    return (3, 'issue health refused: ALERT.md cannot be read (PermissionError', None)


def neutralise_alert_unreadable():
    def lenient(path):
        try:
            return Path(path).read_bytes().decode('utf-8')
        except OSError:
            return '# ALERT\n'
    return patch.object(ih, 'read_alert', lenient)


def _refused_with(**kw):
    with tempfile.TemporaryDirectory() as d:
        private = Path(d)
        (private / 'ALERT.md').write_bytes(b'# ALERT\n\nolder line\n')
        code, text = ih.guarded(private=private, runner=Fake([]), now=NOW, **kw)
        lines = alert_lines((private / 'ALERT.md').read_bytes())
    return code, len(lines), bool(lines) and 'issue health refused: ' in lines[0]


def observe_config_refusal():
    with tempfile.TemporaryDirectory() as d:
        bad = Path(d) / 'bad.json'
        bad.write_text('{not json', encoding='utf-8')
        explicit = _refused_with(config_path=str(bad))
        with patch.object(ih, 'CONFIG', bad):
            default = _refused_with()
    return [explicit, default]


def expected_config_refusal():
    return [(2, 1, True), (2, 1, True)]


def neutralise_config_refusal():
    def boom(cfg):
        raise ValueError('config unreadable')
    return patch.object(ih, 'alert_file_name', boom)


def observe_alert_lock():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / 'ALERT.md'
        path.write_bytes(b'# ALERT\n\nolder line\n')
        lock = Path(str(path) + '.lock')
        lock.write_bytes(b'')
        with patch.object(ih, 'LOCK_TRIES', 3), patch.object(ih, 'LOCK_WAIT_S', 0.01):
            try:
                held = ih.put_alert(path, 'new line', NOW)
            except ih.HealthError:
                held = 'refused'
        unchanged = path.read_bytes() == b'# ALERT\n\nolder line\n'
        lock.rename(Path(d) / 'moved.lock')
        wrote = ih.put_alert(path, 'new line', NOW)
        return (held, unchanged, wrote, lock.exists())


def expected_alert_lock():
    return ('refused', True, True, False)


@contextlib.contextmanager
def _no_lock(path):
    yield


def neutralise_alert_lock():
    return patch.object(ih, 'alert_lock', _no_lock)


def observe_interleaved_append():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / 'ALERT.md'
        path.write_bytes(b'# ALERT\n\nolder line\n')
        real = ih.read_alert
        state = {'n': 0}

        def racing(p):
            raw = real(p)
            state['n'] += 1
            if state['n'] == 1:
                with open(p, 'ab') as f:
                    f.write(b'appended by another writer\n')
            return raw
        with patch.object(ih, 'read_alert', racing):
            ih.put_alert(path, 'new line', NOW)
        text = path.read_text(encoding='utf-8')
    return ('appended by another writer' in text, 'new line' in text)


def expected_interleaved_append():
    return (True, True)


def neutralise_interleaved_append():
    return patch.object(ih, 'unchanged_since', lambda path, raw: True)


def observe_private_folder():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / 'missing' / 'private' / 'ALERT.md'
        wrote = ih.put_alert(path, 'new line', NOW)
        return (wrote, path.read_bytes()[:7])


def expected_private_folder():
    return (True, b'# ALERT')


def neutralise_private_folder():
    return patch.object(ih, 'ensure_dir', lambda path: None)


def observe_refusal_stderr():
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), patch.object(
            ih, 'guarded', lambda **kw: (3, 'issue health refused: boom text')):
        code = ih.main([])
    return (code, 'boom text' in err.getvalue(), out.getvalue())


def expected_refusal_stderr():
    return (3, True, '')


def neutralise_refusal_stderr():
    return patch.object(ih, 'emit', lambda code, text: print(text))


def observe_alert_missing():
    r = scenario(base_issues() + [stale_issue(20)], open_count=3, alert=None)
    return (r.alert or b'')[:8], len(alert_lines(r.alert))


def expected_alert_missing():
    return (b'# ALERT\n', 1)


def neutralise_alert_missing():
    def strict(path):
        raise ih.HealthError('ALERT.md cannot be read (FileNotFoundError)')
    return patch.object(ih, 'read_alert', strict)


def observe_alert_crlf():
    r = scenario(base_issues() + [stale_issue(20)], open_count=3, alert=b'# ALERT\r\n\r\nolder line\r\n')
    return (r.alert.count(b'\n') == r.alert.count(b'\r\n'), len(alert_lines(r.alert)))


def expected_alert_crlf():
    return (True, 1)


def neutralise_alert_crlf():
    return patch.object(ih, 'line_ending', lambda raw: '\n')


def observe_alert_bom():
    r = scenario(base_issues() + [stale_issue(20)], open_count=3, alert=b'\xef\xbb\xbf# ALERT\n\nolder line\n')
    return (r.alert[:2], b'\xef\xbb\xbf' in r.alert, len(alert_lines(r.alert)))


def expected_alert_bom():
    return (b'# ', False, 1)


def neutralise_alert_bom():
    return patch.object(ih, 'strip_bom', lambda text: text)


def observe_limit_refused():
    issues = [issue(n) for n in range(1, 6)]
    with cfg_changed(gh_limit=5):
        try:
            scenario(issues, open_count=5)
        except ih.HealthError as exc:
            return 'refused, names the limit' if 'limit 5' in str(exc) else 'refused'
    return 'not refused'


def expected_limit_refused():
    return 'refused, names the limit'


def neutralise_limit_refused():
    return patch.object(ih, 'read_issues', lambda runner, cfg, cwd=None: [issue(n) for n in range(1, 6)])


def observe_command_guard():
    def runner(argv, cwd=None):
        return 0, ''
    out = []
    for argv in (['gh', 'api', 'repos/x/y/milestones'], ['gh', 'pr', 'list'], ['git', 'push'], ['git', 'fetch'],
                 ['gh', 'issue', 'list'], ['gh', 'label', 'list'], ['git', '-C', 'x', 'log', '-1']):
        try:
            ih._call(runner, argv)
            out.append('ran')
        except ih.HealthError:
            out.append('refused')
    return out


def expected_command_guard():
    return ['refused', 'refused', 'refused', 'refused', 'ran', 'ran', 'ran']


def neutralise_command_guard():
    return patch.object(ih, 'command_allowed', lambda argv: True)


def caught(fn):
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001
        return 'raised %s: %s' % (type(exc).__name__, exc)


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
        done.append('%s (neutralised: %s)' % (name, str(broken)[:80]))
    return 'PASS', '%d proofs, each neutralise, fail, restore, pass, fixtures only: %s' % (len(done), '; '.join(done))


if __name__ == '__main__':
    status, detail = run_all()
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
