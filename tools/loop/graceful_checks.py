#!/usr/bin/env python3
"""Proofs for tools/loop/graceful_stop.py (D-916), on invented fixtures only.

No real folder, ledger, ALERT.md or Windows task is touched: the stop tool gets a fake schtasks runner injected as a callable.

  stop_dry_run        no --execute: no change call, no record
  stop_execute        only the declared start tasks disabled, keep tasks untouched, record and one alert line
  stop_idempotent     a second execute changes nothing
  stop_resume         re-enables exactly the tasks this tool disabled
  resume_retired      a record naming every retired task of the shipped config: --resume re-enables none of them, the
                      other task of the record only, and the shipped stop list holds no retired task
  stop_no_kill        only /query and /change /disable|/enable are ever issued

Each proof is run as built (passes), neutralised (must fail), restored and run again (passes).
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import graceful_stop as gs  # noqa: E402

STOP = ['ShimmerLaunchChain', 'ShimmerUntScitabPrepare', 'ShimmerUntContradocPrepare', 'ShimmerDevpStart']
KEEP = ['ShimmerLoopReaper', 'ShimmerFreezeTag', 'ShimmerBScore', 'ShimmerMechanismWatchdog']


# ---- stop fixture
class Fake:
    def __init__(self, disabled=()):
        self.state = {n: 'Ready' for n in STOP + KEEP}
        for n in disabled:
            self.state[n] = 'Disabled'
        self.calls = []

    def __call__(self, args):
        self.calls.append(list(args))
        name = args[args.index('/tn') + 1]
        if args[0] == '/query':
            return (0, '"\\%s","N/A","%s"\n' % (name, self.state[name])) if name in self.state else (1, '')
        if args[0] == '/change':
            self.state[name] = 'Disabled' if '/disable' in args else 'Ready'
            return 0, ''
        return 1, ''

    def changes(self):
        return [c for c in self.calls if c[0] != '/query']


class Stop:
    def __init__(self, disabled=()):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.private = Path(self.tmp.name)
        (self.private / 'budget_ledger.jsonl').write_text(
            json.dumps({'event': 'launch', 'instance_name': 'inst-a', 'deadline_utc': '2026-11-21T12:00:00+00:00'}) + '\n'
            + json.dumps({'event': 'launch', 'instance_name': 'inst-b', 'deadline_utc': '2026-11-21T13:00:00+00:00'}) + '\n'
            + json.dumps({'event': 'termination', 'instance_name': 'inst-b'}) + '\n', encoding='utf-8')
        self.fake = Fake(disabled)
        self.config = {'stop': STOP, 'keep': KEEP}
        self.alerts = []

    def stop(self, execute):
        with contextlib.redirect_stdout(io.StringIO()):
            return gs.stop(self.config, self.fake, self.private, execute, alert=lambda k, t, every=0: self.alerts.append(t) or True)

    def resume(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return gs.resume(self.fake, self.private, retired=())

    def record(self):
        return gs.read_record(self.private)

    def close(self):
        self.tmp.cleanup()


def observe_stop_dry_run():
    s = Stop()
    try:
        out = s.stop(False)
        return out, s.fake.changes(), s.record(), s.alerts
    finally:
        s.close()


def expected_stop_dry_run():
    return [], [], None, []


def neutralise_stop_dry_run():
    real = gs.stop
    return patch.object(gs, 'stop', lambda config, runner, private, execute, **k: real(config, runner, private, True, **k))


def observe_stop_execute():
    s = Stop()
    try:
        done = s.stop(True)
        rec = s.record()
        return ([d['task'] for d in done], [s.fake.state[n] for n in KEEP], [s.fake.state[n] for n in STOP],
                [d['prior_state'] for d in rec['disabled']], all('/enable' in d['re_enable'] for d in rec['disabled']),
                rec['open_launches'], len(s.alerts))
    finally:
        s.close()


def expected_stop_execute():
    return (STOP, ['Ready'] * 4, ['Disabled'] * 4, ['Ready'] * 4, True,
            [{'instance_name': 'inst-a', 'deadline_utc': '2026-11-21T12:00:00+00:00'}], 1)


def neutralise_stop_execute():
    real = gs.stop
    return patch.object(gs, 'stop', lambda config, runner, private, execute, **k: real(
        dict(config, stop=config['stop'] + config['keep']), runner, private, execute, **k))


def observe_stop_idempotent():
    s = Stop()
    try:
        s.stop(True)
        before = (s.private / gs.RECORD).read_bytes()
        n_calls = len(s.fake.changes())
        again = s.stop(True)
        return again, len(s.fake.changes()) - n_calls, (s.private / gs.RECORD).read_bytes() == before, len(s.alerts)
    finally:
        s.close()


def expected_stop_idempotent():
    return [], 0, True, 1


def neutralise_stop_idempotent():
    return patch.object(gs, 'task_state', lambda name, runner: 'Ready')


def observe_stop_resume():
    s = Stop(disabled=['ShimmerDevpStart'])      # already disabled by someone else: not ours, never re-enabled
    try:
        s.stop(True)
        done = s.resume()
        again = s.resume()
        return (sorted(done), [s.fake.state[n] for n in STOP], s.record()['status'], again)
    finally:
        s.close()


def expected_stop_resume():
    return (sorted(['ShimmerLaunchChain', 'ShimmerUntContradocPrepare', 'ShimmerUntScitabPrepare']),
            ['Ready', 'Ready', 'Ready', 'Disabled'], 'resumed', [])


def neutralise_stop_resume():
    real = gs.read_record

    def everything(private):
        rec = real(private)
        if rec:
            rec['disabled'] = [{'task': n} for n in STOP]
        return rec
    return patch.object(gs, 'read_record', everything)


RETIRED_TASKS = ('ShimmerLaunchChain', 'ShimmerDevpStart', 'ShimmerNscoreStart', 'ShimmerNcloudRun', 'ShimmerNcmpbBuild',
                 'ShimmerNcmpbAfter', 'ShimmerBScore')


def observe_resume_retired():
    s = Stop()
    try:
        names = list(RETIRED_TASKS) + ['ShimmerLive']
        for n in names:
            s.fake.state[n] = 'Disabled'
        gs.write_record(s.private, {'status': 'stopped', 'disabled': [{'task': n} for n in names]})
        with contextlib.redirect_stdout(io.StringIO()):
            done = gs.resume(s.fake, s.private)         # the shipped config/graceful_stop.json
        shipped = gs.load_config()
        rec = s.record()
        return (done, sorted({s.fake.state[n] for n in RETIRED_TASKS}), rec['status'], rec['disabled'],
                sorted(set(shipped['stop']) & set(shipped['retired'])))
    finally:
        s.close()


def expected_resume_retired():
    return ['ShimmerLive'], ['Disabled'], 'resumed', [], []


def neutralise_resume_retired():
    real = gs.load_config
    return patch.object(gs, 'load_config', lambda path=None: dict(real(path), retired=[]))


def observe_stop_no_kill():
    s = Stop()
    try:
        s.stop(True)
        s.resume()
        return sorted({tuple(c[:1] + [x for x in c if x in ('/disable', '/enable')]) for c in s.fake.calls})
    finally:
        s.close()


def expected_stop_no_kill():
    return [('/change', '/disable'), ('/change', '/enable'), ('/query',)]


def neutralise_stop_no_kill():
    real = gs.task_state

    def killer(name, runner):
        runner(['/end', '/tn', name])
        return real(name, runner)
    return patch.object(gs, 'task_state', killer)


PROOFS = ('stop_dry_run',
          'stop_execute', 'stop_idempotent', 'stop_resume', 'resume_retired',
          'stop_no_kill')


def caught(fn):
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001
        return 'raised %s' % type(exc).__name__


def run_all():
    done, space = [], globals()
    for name in PROOFS:
        observe, expected, neutralise = space['observe_' + name], space['expected_' + name], space['neutralise_' + name]
        try:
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
        done.append('%s (neutralised: %s)' % (name, str(broken)[:100]))
    return 'PASS', '%d proofs, each neutralise, fail, restore, pass: %s' % (len(done), '; '.join(done))


if __name__ == '__main__':
    status, detail = run_all()
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
