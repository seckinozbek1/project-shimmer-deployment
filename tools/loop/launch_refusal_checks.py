#!/usr/bin/env python3
"""Check 517: no Lambda launch goes out, the watchdog starts nothing, and two live proofs the retired launch chain's
checks carried (scripts/archived/launch_chain_checks.py; cut plan of 10 December 2026, stage 2.1). No provider call,
no key, no ledger or trace of the loop: the mechanism paths point into a temporary folder.

  lambda_launch_refused    Lambda is retired: no launch without the operator's override for today; reads, terminations
                           and laptop steps go on
  watchdog_starts_nothing  a whole watchdog run starts no process, and expects neither the chain nor the Lambda reaper
  driver_admit_exit        seal_route_driver.py admit exits 75 with <out>.exit.json refused_retry on a held ledger
                           lock, records failed and raises on another refusal, records admitted on success
  retry_folder_read        run_folder_pick.py: a part retried into NAME.2 is read there (the ledger's newest launch,
                           else the highest suffix), and the folder read is printed

Each proof is run as built (passes), neutralised (must fail), restored and run again (passes).
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
for _p in (str(HERE.parent), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import mechanism_common as mc  # noqa: E402
import mechanism_watchdog as wd  # noqa: E402


@contextlib.contextmanager
def private_folder():
    """The mechanism paths (trace, alerts, the main checkout) in a temporary folder."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, contextlib.ExitStack() as stack:
        base = Path(tmp)
        private = base / 'private'
        private.mkdir()
        for name, value in (('PRIVATE', private), ('TRACE', private / 'trace.jsonl'), ('ALERT', private / 'ALERT.md'),
                            ('ALERT_STATE', private / 'alert_state.json'), ('MAIN', base)):
            stack.enter_context(patch.object(mc, name, value))
        yield base


def caught(fn):
    try:
        return fn()
    except BaseException as exc:  # noqa: BLE001 - a neutralised proof may raise anything
        return 'raised %s' % type(exc).__name__


# ---- proofs ----

def observe_lambda_launch_refused():
    """Lambda is retired (cut plan, 10 December 2026): with no override, or one for another day, the adapter refuses a
    launch and a key registration before any request, light_run before any provider is made, and a launch folder's preflight
    its launching steps; a read, a termination and the laptop steps go on. With the
    operator's override for today the adapter's request reaches the (fake) transport again."""
    import cloud_run_common as common
    import cloud_run_watchdog
    import lambda_experiment_provider as adapter
    import launch_floors
    import light_run
    body = dict(region_name='us-east-1', instance_type_name='gpu_1x_a10', ssh_key_names=['k'], quantity=1, name='n',
                image={'id': 'i'})
    sent = []

    def run(args, **kw):
        sent.append(args[-1].split('/api/v1/', 1)[1])
        return SimpleNamespace(returncode=0, stdout='{"data": []}\n200', stderr='')

    def told(call):
        try:
            call()
            return 'went on'
        except Exception as exc:  # noqa: BLE001
            return 'refused' if 'Lambda is retired' in str(exc) else 'went on'
    out = {}
    fake = SimpleNamespace(run=run)
    which = SimpleNamespace(which=lambda name: 'curl-fixture')
    with private_folder(), contextlib.ExitStack() as stack:
        for module in (adapter, cloud_run_watchdog):
            stack.enter_context(patch.object(module, 'subprocess', fake))
            stack.enter_context(patch.object(module, 'shutil', which))
            stack.enter_context(patch.object(module, 'load_credential', lambda path: 'fixture-placeholder'))
        providers = []
        stack.enter_context(patch.object(light_run, 'provider', lambda: providers.append(1) or (_ for _ in ()).throw(OSError())))
        client = adapter.LambdaExperiment(None)
        today = time.strftime('%Y-%m-%d')
        for word, value in (('none', None), ('old day', '2026-12-01'), ('today', today)):
            with patch.dict(os.environ), contextlib.redirect_stdout(io.StringIO()):
                os.environ.pop(common.LAMBDA_OVERRIDE, None)
                if value:
                    os.environ[common.LAMBDA_OVERRIDE] = value
                before = len(sent), len(providers)
                row = [told(lambda: client.request('instance-operations/launch', body)),
                       told(lambda: client.request('ssh-keys', dict(name='n', public_key='k'))),
                       told(lambda: light_run.launch('fx', 10, ['gpu_1x_a10'], {}, {}))]
                row.append((len(sent) - before[0], len(providers) - before[1]))
                row.append([launch_floors.ram_problem(s, 99.0, ('seal', 'p1')) is None
                            for s in ('request', 'seal', 'p1', 'watch', 'admit', 'preflight')])
                reads = [told(lambda: client.request('images')), told(lambda: client.request('instances')),
                         told(lambda: client.terminate('a' * 32))]
                row.append(sorted(set(reads)))
                out[word] = row
    return out


def expected_lambda_launch_refused():
    shut = ['refused', 'refused', 'refused', (0, 0), [False, False, False, True, True, True], ['went on']]
    return {'none': shut, 'old day': shut, 'today': ['went on', 'went on', 'went on', (2, 1), [True] * 6, ['went on']]}


def neutralise_lambda_launch_refused():
    import cloud_run_common as common
    import lambda_experiment_provider as adapter
    import light_run
    stack = contextlib.ExitStack()
    for module in (common, adapter, light_run):
        stack.enter_context(patch.object(module, 'lambda_launch_refusal', lambda: None))
    return stack


def observe_watchdog_starts_nothing():
    """A whole watchdog run: no process started, no launch_chain or Lambda reaper row expected (both retired), the
    RunPod watchman's answer and the live rows still there, the run traced. The other watches (sync, hand-back,
    promise, task) stand in; they have their own checks."""
    ok = SimpleNamespace(check=lambda: {'result': 'ok'})
    watches = patch.dict(sys.modules, {n: ok for n in ('sync_watch', 'handback_watch', 'promise_watch', 'task_watch')})
    started = []

    def popen(*args, **kw):
        started.append(args)
        raise OSError('the watchdog starts nothing')
    with private_folder(), watches, patch.object(subprocess, 'Popen', popen):
        wd.main([])
        row = json.loads(mc.TRACE.read_text(encoding='utf-8').splitlines()[-1])
        return (len(started), 'launch_chain' in wd.LIMITS, 'launch_chain' in row,
                'reaper' in wd.LIMITS or 'reaper' in row, 'runpod' in row,
                sorted(set(wd.LIMITS) - set(row['mechanisms'])),
                {'records_backup', 'resource_reading'} <= set(row['mechanisms']))


def expected_watchdog_starts_nothing():
    return 0, False, False, False, True, [], True


def neutralise_watchdog_starts_nothing():
    real = wd.evidence

    def starting(private=None):           # the former start of a late mechanism
        with contextlib.suppress(OSError):
            subprocess.Popen([sys.executable, '-c', 'pass'], creationflags=mc.no_window())
        return real(private)
    return patch.object(wd, 'evidence', starting)


def observe_driver_admit_exit():
    """seal_route_driver.py (not controller-bound): a held ledger lock is an AdmitRetry; the admit command exits 75
    and writes <out>.exit.json refused_retry with its pid; another failure writes failed and raises; an admission
    writes admitted and exits 0."""
    import loop_budget_guard as guard
    import seal_route_driver as drv
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / 'admitted'
        args = SimpleNamespace(job=None, run=None, reuse=None, out=out, request=None)

        def held(*a, **k):
            drv.lock_refusal_is_retry(lambda ledger: (_ for _ in ()).throw(guard.GuardRefusal(
                'Another launch holds the ledger lock (fixture)')))('ledger')

        def broken(*a, **k):
            raise drv.sr.RouteError('Seal job read copy is stale: fixture')
        with contextlib.redirect_stdout(io.StringIO()):
            for fn in (held, broken, lambda *a, **k: [{'name': 'b'}]):
                try:
                    rc = drv.admit_main(args, {}, 'ledger', admit_fn=fn)
                except drv.sr.RouteError:
                    rc = 'raised'
                path = drv.admit_exit_path(out)
                body = json.loads(path.read_text(encoding='utf-8'))
                rows.append((rc, body['exit_code'], body['outcome'], body['kind'], body['pid'] == os.getpid()))
    return rows, path.name


def expected_driver_admit_exit():
    return ([(75, 75, 'refused_retry', 'ledger_lock', True), ('raised', 1, 'failed', 'RouteError', True),
             (0, 0, 'admitted', None, True)], 'admitted.exit.json')


def neutralise_driver_admit_exit():
    import seal_route_driver as drv
    return patch.object(drv, 'lock_refusal_is_retry', lambda lock: lock)   # the GuardRefusal raised as is


def observe_retry_folder_read():
    """The lead 18 Nov 22:2x (ROUTE_GATE_3efb3a37, ALERT 21:24): a part retried into run_part/NAME.2 is read there:
    the folder of the ledger's newest launch (its instance id in launch.json); with no ledger match, the highest
    suffix; the folder read is printed."""
    import run_folder_pick as rfp
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / 'run_part'
        (base / 'GX_FULL').mkdir(parents=True)
        for name, instance in (('GX_FULL.2', 'i-two'), ('GX_FULL.3', 'i-three')):
            (base / name).mkdir()
            (base / name / 'launch.json').write_text(json.dumps({'instance_id': instance}), encoding='utf-8')
        (base / 'GX_FULLER.9').mkdir()                  # another bundle's name is never a candidate
        ledger = Path(tmp) / 'ledger.jsonl'

        def read(rows):
            ledger.write_text(''.join(json.dumps(r) + '\n' for r in rows), encoding='utf-8')
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                folder = rfp.chosen(base, 'GX_FULL', ledger, 'fx-part', 'part')
            return Path(folder).name, printed.getvalue().strip().split(' (')[0]
        by_ledger = read([{'event': 'launch', 'purpose': 'fx-part', 'instance_id': 'i-one'},
                          {'event': 'launch', 'purpose': 'fx-other', 'instance_id': 'i-three'},
                          {'event': 'launch', 'purpose': 'fx-part', 'instance_id': 'i-two'},
                          {'event': 'termination', 'purpose': 'fx-part', 'instance_id': 'i-two'}])
        return by_ledger, read([{'event': 'launch', 'purpose': 'fx-part', 'instance_id': 'i-gone'}])


def expected_retry_folder_read():
    return ('GX_FULL.2', 'part reads run_part/GX_FULL.2'), ('GX_FULL.3', 'part reads run_part/GX_FULL.3')


def neutralise_retry_folder_read():
    import run_folder_pick as rfp            # the old reading: run_part/NAME whenever it exists
    return patch.object(rfp, 'pick', lambda base, name, rows, purpose: (
        (Path(base) / name, 'the first folder') if (Path(base) / name).is_dir() else (None, 'none')))


PROOFS = ('lambda_launch_refused', 'watchdog_starts_nothing', 'driver_admit_exit', 'retry_folder_read')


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
    return 'PASS', '%d proofs, each neutralise, fail, restore, pass, no provider call: %s' % (len(done), '; '.join(done))


if __name__ == '__main__':
    status, detail = run_all(sys.argv[1:] or None)
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
