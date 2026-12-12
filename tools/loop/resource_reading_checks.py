"""Check 853: the resource reading's RAM flag and crash trace (D-1470, D-1471, Seckin 12 Dec 2026 09:17 and 09:18).

tools/loop/resource_reading.py runs as built on fixtures in a temporary folder: the trace, ALERT.md, the alert state,
the reading's own state file, the lead heartbeat and the RAM declaration are all fixture paths, the processes, memory,
boot time and event log are fakes. Nothing under the real docs/loop/private is read or written. Each proof is run as
built, neutralised (must fail), restored (must pass):

  ram_flag_once_per_crossing   free RAM 3.0, 0.8, 0.7, 1.5, 0.9 GiB: the readings carry no_new_local_work false,
                               true, true, false, true, and ALERT.md gains exactly one line per crossing (below,
                               above, below), none for the second reading under the line
  threshold_read_at_call_time  the threshold is read from the declaration at each reading (0.5 in the file: 0.8 GiB is
                               not flagged); an unreadable file holds its fallback 1.2 GiB, never lower
  crash_trace_on_claude_drop   claude processes 3, 3, 3, 2: one crash_trace line naming 3 before and 2 after, the last
                               3 readings before it, and only the declared event lines (a 1000 not naming claude.exe
                               and an undeclared id left out, a message cut to 300 characters), from 10 minutes before
                               the previous reading
  heartbeat_stale_once         a lead heartbeat 30 minutes old gives one crash_trace line, not one per reading; a fresh
                               heartbeat and a second stale spell give one more
  reboot_with_shutdown_line    a boot time moved since the previous reading is logged as a reboot with the User32
                               1074 line beside it
  reboot_after_long_power_off  a previous reading 9 hours old: a reboot's event query starts 10 minutes before it,
                               past the six-hour cap; a claude drop with the same gap stays capped at six hours
  hang_only_for_claude         an Application Hang 1002 is kept only when it names claude.exe
  event_log_failure_recorded   an event log that cannot be read is recorded in the crash_trace line; the reading
                               still exits 0 and writes its own line
  hidden_filtered_query        the event log is read by one PowerShell call with the no-window creation flag, filtered
                               by start time and every declared id
"""
from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import sys
import tempfile
import types
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mechanism_common as mc  # noqa: E402
import launch_floors as lf  # noqa: E402
import loop_heartbeat  # noqa: E402
import resource_reading as rr  # noqa: E402

CREATE_NO_WINDOW = 0x08000000
LONG = 'The process C:\\Windows\\System32\\shutdown.exe has initiated the restart of computer LAPTOP ' + 'x' * 400
FAKE_EVENTS = [
    {'time': '2026-12-12T09:01:00+03:00', 'log': 'Application', 'id': 1000, 'provider': 'Application Error',
     'message': 'Faulting application name: claude.exe, version: 1.0'},
    {'time': '2026-12-12T09:02:00+03:00', 'log': 'Application', 'id': 1000, 'provider': 'Application Error',
     'message': 'Faulting application name: notepad.exe'},
    {'time': '2026-12-12T09:03:00+03:00', 'log': 'Application', 'id': 1001, 'provider': 'Windows Error Reporting',
     'message': 'Fault bucket, type 0\nEvent Name: APPCRASH\nP1: claude.exe'},
    {'time': '2026-12-12T09:00:00+03:00', 'log': 'System', 'id': 2004,
     'provider': 'Microsoft-Windows-Resource-Exhaustion-Detector', 'message': 'Windows successfully diagnosed a low virtual memory condition.'},
    {'time': '2026-12-12T09:04:00+03:00', 'log': 'System', 'id': 1074, 'provider': 'User32', 'message': LONG},
    {'time': '2026-12-12T09:03:30+03:00', 'log': 'Application', 'id': 1002, 'provider': 'Application Hang',
     'message': 'The program notepad.exe version 11.0 stopped interacting with Windows and was closed.'},
    {'time': '2026-12-12T09:03:40+03:00', 'log': 'Application', 'id': 1002, 'provider': 'Application Hang',
     'message': 'The program claude.exe version 2.0 stopped interacting with Windows and was closed.'},
    {'time': '2026-12-12T09:05:00+03:00', 'log': 'System', 'id': 7036, 'provider': 'Service Control Manager',
     'message': 'undeclared'},
]


class Fixture:
    """One temporary private folder; read(ram, claude, boot) runs resource_reading.main once as built."""

    def __init__(self, tmp, threshold=1.0):
        self.root = Path(tmp)
        self.private = self.root / 'private'
        self.private.mkdir()
        self.config = self.root / 'launch_ram_floors.json'
        self.write_config({'fallback_gib': 1.2, 'no_new_local_work_gib': threshold, 'kinds': {}})
        self.boot = mc.now().replace(microsecond=0) - dt.timedelta(days=1)
        self.queries = []
        self.events = list(FAKE_EVENTS)

    def write_config(self, cfg):
        self.config.write_text(cfg if isinstance(cfg, str) else json.dumps(cfg), encoding='utf-8')

    def heartbeat(self, minutes_old):
        t = mc.now().replace(microsecond=0) - dt.timedelta(minutes=minutes_old)
        (self.private / loop_heartbeat.LOOP).write_text('%s session fixture\n' % t.isoformat(), encoding='utf-8')

    def query(self, start):
        self.queries.append(start)
        return list(self.events), []

    def read(self, ram=8.0, claude=3, boot=None):
        p = self.private
        procs = {'python': {'count': 2, 'mem_gib': 0.4}, 'claude': {'count': claude, 'mem_gib': 1.5}}
        with patch.object(mc, 'PRIVATE', p), patch.object(mc, 'TRACE', p / 'mechanism_trace.jsonl'), \
                patch.object(mc, 'ALERT', p / 'ALERT.md'), patch.object(mc, 'ALERT_STATE', p / 'alert_state.json'), \
                patch.object(rr, 'STATE', p / 'resource_reading_state.json'), patch.object(lf, 'CONFIG', self.config), \
                patch.object(mc, 'memory', lambda: {'ram_free_gib': ram, 'commit_used_gib': 20.0}), \
                patch.object(rr, 'processes', lambda: procs), patch.object(rr, 'gpu', lambda: None), \
                patch.object(rr, 'top_memory', lambda n=5: [['claude.exe', 1.0]]), \
                patch.object(rr, 'pagefile_gib', lambda: None), patch.object(rr, 'spend_warning', lambda: {'written': []}), \
                patch.object(rr, 'boot_time', lambda t: boot or self.boot), \
                patch.object(rr, 'run_event_query', self.query), \
                patch.object(rr.shutil, 'disk_usage', lambda path: types.SimpleNamespace(free=500 * mc.GIB)):
            return rr.main()

    def trace(self, mechanism):
        path = self.private / 'mechanism_trace.jsonl'
        if not path.exists():
            return []
        lines = [json.loads(l) for l in path.read_text(encoding='utf-8').splitlines() if l.strip()]
        return [l for l in lines if l.get('mechanism') == mechanism]

    def alert_lines(self):
        path = self.private / 'ALERT.md'
        text = path.read_text(encoding='utf-8') if path.exists() else ''
        return [('below' if 'RAM under' in l else 'above') for l in text.splitlines()
                if 'RAM under' in l or 'RAM back above' in l]


def observe_ram_flag_once_per_crossing():
    with tempfile.TemporaryDirectory() as tmp:
        fx = Fixture(tmp)
        for ram in (3.0, 0.8, 0.7, 1.5, 0.9):
            fx.read(ram=ram)
        flags = [r['no_new_local_work'] for r in fx.trace('resource_reading')]
        return flags, sorted(fx.alert_lines()), len(fx.alert_lines())


def expected_ram_flag_once_per_crossing():
    return [False, True, True, False, True], ['above', 'below', 'below'], 3


def neutralise_ram_flag_once_per_crossing():
    # The reading forgets the last flag: every reading under the line alerts again.
    return patch.object(rr, 'load_state', lambda: {})


def observe_threshold_read_at_call_time():
    with tempfile.TemporaryDirectory() as tmp:
        fx = Fixture(tmp)
        fx.read(ram=0.8)
        fx.write_config({'fallback_gib': 1.2, 'no_new_local_work_gib': 0.5, 'kinds': {}})
        fx.read(ram=0.8)
        fx.write_config('{not json')
        fx.read(ram=1.1)
        return [(r['no_new_local_work'], r['no_new_local_work_gib'], r['no_new_local_work_source'])
                for r in fx.trace('resource_reading')]


def expected_threshold_read_at_call_time():
    return [(True, 1.0, 'config'), (False, 0.5, 'config'), (True, 1.2, 'fallback')]


def neutralise_threshold_read_at_call_time():
    return patch.object(lf, 'no_new_local_work_gib', lambda path=None: (1.0, 'config'))


def observe_crash_trace_on_claude_drop():
    with tempfile.TemporaryDirectory() as tmp:
        fx = Fixture(tmp)
        for count in (3, 3, 3, 3, 2):
            fx.read(claude=count)
        crashes = fx.trace('crash_trace')
        if len(crashes) != 1:
            return 'crash lines: %d' % len(crashes)
        c = crashes[0]
        readings = fx.trace('resource_reading')
        window_ok = bool(fx.queries) and fx.queries[0] <= dt.datetime.fromisoformat(readings[-2]['time']) - \
            dt.timedelta(minutes=10) + dt.timedelta(seconds=2)
        return (c['causes'], c['claude_count_before'], c['claude_count_after'], len(c['last_readings']),
                [r['claude']['count'] for r in c['last_readings']],
                [(e['id'], e['provider']) for e in c['events']['lines']],
                max(len(e['message']) for e in c['events']['lines']), window_ok, c['events']['errors'])


def expected_crash_trace_on_claude_drop():
    return (['claude_count_fell'], 3, 2, 3, [3, 3, 3],
            [(2004, 'Microsoft-Windows-Resource-Exhaustion-Detector'), (1000, 'Application Error'),
             (1001, 'Windows Error Reporting'), (1002, 'Application Hang'), (1074, 'User32')], 300, True, [])


def neutralise_crash_trace_on_claude_drop():
    real = rr.crash_causes

    def no_count(prev, reading, was):
        causes, stale = real(prev, reading, was)
        return [c for c in causes if c != 'claude_count_fell'], stale
    return patch.object(rr, 'crash_causes', no_count)


def observe_heartbeat_stale_once():
    with tempfile.TemporaryDirectory() as tmp:
        fx = Fixture(tmp)
        fx.heartbeat(5)
        fx.read()
        fx.heartbeat(30)
        fx.read()
        fx.read()
        first = len(fx.trace('crash_trace'))
        fx.heartbeat(1)
        fx.read()
        fx.heartbeat(25)
        fx.read()
        crashes = fx.trace('crash_trace')
        return first, [c['causes'] for c in crashes], [r['lead_heartbeat_age_min'] > 20 for r in fx.trace('resource_reading')]


def expected_heartbeat_stale_once():
    return 1, [['lead_heartbeat_stale'], ['lead_heartbeat_stale']], [False, True, True, False, True]


def neutralise_heartbeat_stale_once():
    return patch.object(loop_heartbeat, 'STALE_MINUTES', 10 ** 6)


def observe_reboot_with_shutdown_line():
    with tempfile.TemporaryDirectory() as tmp:
        fx = Fixture(tmp)
        fx.read()
        fx.read(boot=fx.boot + dt.timedelta(seconds=40))      # the same boot read a little apart
        new_boot = mc.now().replace(microsecond=0) - dt.timedelta(minutes=12)
        fx.read(boot=new_boot)
        crashes = fx.trace('crash_trace')
        return ([c['causes'] for c in crashes], [c.get('boot_time_after') == mc.iso(new_boot) for c in crashes],
                [[(e['id'], e['message'][:24]) for e in c.get('shutdown_lines', [])] for c in crashes])


def expected_reboot_with_shutdown_line():
    return [['reboot']], [True], [[(1074, 'The process C:\\Windows\\S')]]


def neutralise_reboot_with_shutdown_line():
    return patch.object(rr, 'REBOOT_TOLERANCE_S', 10 ** 9)


def observe_reboot_after_long_power_off():
    """The previous reading 9 hours old (a long power-off): the reboot's query starts 10 minutes before it, past the
    six-hour cap, so the shutdown lines are asked for; a claude drop alone with the same gap stays capped."""
    def age_last_reading(fx, hours):
        state_path = fx.private / 'resource_reading_state.json'
        state = json.loads(state_path.read_text(encoding='utf-8'))
        old = mc.now().replace(microsecond=0) - dt.timedelta(hours=hours)
        state['readings'][-1]['time'] = mc.iso(old)
        state_path.write_text(json.dumps(state), encoding='utf-8')
        return old
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        fx = Fixture(tmp)
        fx.read()
        old = age_last_reading(fx, 9)
        fx.read(boot=mc.now().replace(microsecond=0) - dt.timedelta(minutes=5))
        gap = (old - fx.queries[-1]).total_seconds()
        out.append((fx.trace('crash_trace')[-1]['causes'], 590 <= gap <= 610,
                    [e['id'] for e in fx.trace('crash_trace')[-1]['shutdown_lines']]))
    with tempfile.TemporaryDirectory() as tmp:
        fx = Fixture(tmp)
        fx.read(claude=3)
        age_last_reading(fx, 9)
        fx.read(claude=2)
        back = (mc.now() - fx.queries[-1]).total_seconds()
        out.append((fx.trace('crash_trace')[-1]['causes'], rr.EVENT_SPAN_CAP_S - 30 <= back <= rr.EVENT_SPAN_CAP_S + 30))
    return out


def expected_reboot_after_long_power_off():
    return [(['reboot'], True, [1074]), (['claude_count_fell'], True)]


def neutralise_reboot_after_long_power_off():
    # The six-hour cap applied to a reboot too.
    real = rr.events_since
    return patch.object(rr, 'events_since',
                        lambda start: real(max(start, mc.now() - dt.timedelta(seconds=rr.EVENT_SPAN_CAP_S))))


def observe_hang_only_for_claude():
    return [(e['id'], 'claude.exe' in e['message']) for e in rr.select_events(FAKE_EVENTS) if e['id'] == 1002]


def expected_hang_only_for_claude():
    return [(1002, True)]


def neutralise_hang_only_for_claude():
    return patch.object(rr, 'EVENT_RULES', tuple((log, p, n, False if n == 1002 else c)
                                                 for log, p, n, c in rr.EVENT_RULES))


SYSTEM_CRASH = [
    {'time': '2026-12-12T09:10:00+03:00', 'log': 'Application', 'id': 1001, 'provider': 'Windows Error Reporting',
     'message': 'Fault bucket , type 0\nEvent Name: LiveKernelEvent\nResponse: Not available'},
    {'time': '2026-12-12T09:11:00+03:00', 'log': 'Application', 'id': 1001, 'provider': 'Windows Error Reporting',
     'message': 'Fault bucket , type 0\nEvent Name: APPCRASH\nP1: notepad.exe'}]


def observe_system_crash_report_kept():
    return [(e['id'], e['time'][11:16]) for e in rr.select_events(SYSTEM_CRASH)]


def expected_system_crash_report_kept():
    return [(1001, '09:10')]


def neutralise_system_crash_report_kept():
    # G-20261212-1300 item 9b: the 12:43 pull dropped every crash report that did not name claude.exe
    return patch.object(rr, 'SYSTEM_CRASH_BUCKETS', ())


def observe_power_lines_survive_the_cap():
    many = [{'time': '2026-12-12T10:%02d:00+03:00' % n, 'log': 'Application', 'id': 1001, 'provider': 'Windows Error Reporting',
             'message': 'Fault bucket , type 0\nEvent Name: LiveKernelEvent'} for n in range(41)]
    old = {'time': '2026-12-12T09:00:00+03:00', 'log': 'System', 'id': 1074, 'provider': 'User32', 'message': 'restart'}
    got = rr.select_events(many + [old])
    return len(got), [e['id'] for e in got].count(1074), len([e for e in got if e['id'] == 1001])


def expected_power_lines_survive_the_cap():
    return 41, 1, 40


def neutralise_power_lines_survive_the_cap():
    return patch.object(rr, 'ALWAYS_KEPT', ())


def observe_one_filter_per_log_and_id():
    import re
    script = rr.event_script(dt.datetime(2026, 12, 12, 8, 50, tzinfo=dt.timezone.utc))
    filters = re.findall(r"@\{LogName='(\w+)';Id=([\d,]+);", script)
    pairs = {(log, rid) for _l, _p, number, _c in rr.EVENT_RULES for log, rid in [(_l, str(number))]}
    return len(filters), len(pairs), set(filters) == pairs, all(',' not in rid for _log, rid in filters)


def expected_one_filter_per_log_and_id():
    n = len({(log, str(number)) for log, _p, number, _c in rr.EVENT_RULES})
    return n, n, True, True


def neutralise_one_filter_per_log_and_id():
    def grouped(start):                # the old form: one filter per log with every id of it in one list
        ids = {}
        for log, _p, number, _c in rr.EVENT_RULES:
            ids.setdefault(log, []).append(str(number))
        filters = ','.join("@{LogName='%s';Id=%s;StartTime=$s}" % (log, ','.join(n)) for log, n in ids.items())
        return "$s=1;foreach($f in @(%s)){}" % filters
    return patch.object(rr, 'event_script', grouped)


def observe_event_log_failure_recorded():
    def broken(start):
        raise RuntimeError('the event log service is not running')
    with tempfile.TemporaryDirectory() as tmp:
        fx = Fixture(tmp)
        fx.read(claude=2)
        fx.query = broken
        code = fx.read(claude=1)
        crashes = fx.trace('crash_trace')
        last = fx.trace('resource_reading')[-1]
        return (code, len(crashes), crashes[0]['events']['lines'] if crashes else None,
                crashes[0]['events']['errors'] if crashes else None, 'watch_error' in last, last['watch'])


def expected_event_log_failure_recorded():
    return (0, 1, [], ['RuntimeError: the event log service is not running'], False,
            {'crash_trace': ['claude_count_fell']})


def neutralise_event_log_failure_recorded():
    def bare(start):
        raw, errors = rr.run_event_query(start)
        return {'from': mc.iso(start), 'lines': rr.select_events(raw), 'errors': errors}
    return patch.object(rr, 'events_since', bare)


def observe_hidden_filtered_query():
    seen = []

    def fake_run(argv, **kw):
        seen.append((argv, kw))
        out = json.dumps({'events': FAKE_EVENTS[0], 'errors': []})
        return types.SimpleNamespace(returncode=0, stdout=out, stderr='')
    start = dt.datetime(2026, 12, 12, 8, 50, tzinfo=dt.timezone(dt.timedelta(hours=3)))
    with patch.object(rr.subprocess, 'run', fake_run):
        raw, errors = rr.run_event_query(start)
    argv, kw = seen[0]
    script = argv[-1]
    ids_named = all(('%d' % number) in script for _log, _p, number, _c in rr.EVENT_RULES)
    return (len(seen), argv[0], kw.get('creationflags'), '2026-12-12T08:50:00+03:00' in script,
            "LogName='Application'" in script and "LogName='System'" in script and 'StartTime=$s' in script,
            ids_named, [e['id'] for e in raw], errors)


def expected_hidden_filtered_query():
    return 1, 'powershell.exe', CREATE_NO_WINDOW, True, True, True, [1000], []


def neutralise_hidden_filtered_query():
    return patch.object(mc, 'no_window', lambda: 0)


PROOFS = ['ram_flag_once_per_crossing', 'threshold_read_at_call_time', 'crash_trace_on_claude_drop',
          'heartbeat_stale_once', 'reboot_with_shutdown_line', 'reboot_after_long_power_off', 'hang_only_for_claude',
          'event_log_failure_recorded', 'hidden_filtered_query', 'system_crash_report_kept',
          'power_lines_survive_the_cap', 'one_filter_per_log_and_id']


def caught(fn):
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001
        return 'raised %s' % type(exc).__name__


def run_all(names=None):
    done, space = [], globals()
    for name in names or PROOFS:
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
        done.append('%s (neutralised: %s)' % (name, str(broken)[:140]))
    return 'PASS', '%d proofs, each neutralise, fail, restore, pass, fixtures only: %s' % (len(done), '; '.join(done))


if __name__ == '__main__':
    status, detail = run_all(sys.argv[1:] or None)
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
