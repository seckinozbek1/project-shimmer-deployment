"""Fixture checks for tools/demo241_launch_plan.py (#241 speed measurement on the demo path). No machine, no network,
no spend, no ledger read: every reading, runner, state folder and result folder is a fixture in a temporary folder.
Each guard is also neutralised once and the check that relies on it must then fail.

    py -3.12 -X utf8 tools/demo241_launch_plan_checks.py
Exit 0 when every check ran clean, 1 otherwise.
"""
import builtins
import contextlib
import io
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import demo241_launch_plan as P  # noqa: E402

FAILS = []


def check(name, ok):
    print('%s: %s' % ('ok  ' if ok else 'FAIL', name))
    if not ok:
        FAILS.append(name)


def neutralised(name, ok):
    """A check run with its guard switched off: it must fail."""
    print('%s: %s' % ('ok  ' if not ok else 'FAIL', name + (' (fails with the guard off, as it must)' if not ok else ' (guard has no effect)')))
    if ok:
        FAILS.append(name)


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as stream:
        json.dump(value, stream)


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        value = fn(*a, **k)
    return value, out.getvalue()


class Result:
    def __init__(self, code):
        self.returncode = code


def summary(root, call, remote_exit=0, reused=True, name='shimmer-loop-light-0101', timing=None, stages=None, arms=None):
    folder = os.path.join(root, *P.out_dir(call).split('/'), 'light-2026120%dT000000-e9cccd28' % call)
    t = timing or ({'package': 4.0, 'upload': 10.0, 'remote': 300.0, 'download': 5.0, 'total': 320.0, 'reused': True}
                   if reused else {'package': 4.0, 'launch_request': 25.0, 'activation': 225.0, 'ssh_ready': 2.0,
                                   'upload': 10.0, 'remote': 700.0, 'download': 5.0, 'total': 975.0})
    write(os.path.join(folder, 'light_run_summary.json'),
          dict(run_id=os.path.basename(folder), remote_exit=remote_exit, kept_warm=call != 4, timing=t,
               machine=dict(name=name)))
    if stages is not False:
        write(os.path.join(folder, 'results', 'provenance.json'),
              dict(stages=[dict(stage=k, seconds=v, ok=True) for k, v in (stages or {'code': 0.1, 'items': 0.0,
                   'weights': 5.0 if reused else 226.0, 'frozen': 2.0, 'env': 8.0 if reused else 92.0, 'run': 280.0}).items()]))
        write(os.path.join(folder, 'results', 'run_results.json'),
              arms or [dict(item='x', arm='B3', seconds=230.0, exit_code=0, reasons=['r']),
                       dict(item='x', arm='B1', seconds=50.0, exit_code=0, reasons=[])])
        write(os.path.join(folder, 'results', 'evidence', 'x', 'B3', 'result.json'), dict(reply='never read'))
    return folder


def state(states, name, deadline_in_minutes=80, purpose=P.PURPOSE):
    write(os.path.join(states, name, 'state.json'), dict(name=name, purpose=purpose,
                                                         deadline_epoch=time.time() + deadline_in_minutes * 60))


def main():
    # 1. The four calls' arguments are the declared layout; light_run's own parser reads them.
    ok = all(P.args_problem(c, P.run_parser().parse_args(P.argv(c, 'm'))) is None for c in P.CALLS)
    check('1 the four calls parse as declared', ok)
    a3 = P.argv(3, 'm')
    check('1b call 3 is B1 alone with --component at 87541262; call 4 has no --keep-warm; only call 1 has a hold',
          a3[a3.index('--arms') + 1] == 'B1' and '--component' in a3 and P.NEG_COMMIT in a3
          and '--keep-warm' not in P.argv(4, 'm') and ['--hold-minutes' in P.argv(c, 'm') for c in P.CALLS] == [True, False, False, False])
    bad = P.argv(4, 'm') + ['--keep-warm']
    check('1c call 4 with --keep-warm is refused', P.args_problem(4, P.run_parser().parse_args(bad)) is not None)
    P.GUARDS['args'] = False
    neutralised('1d (args guard off) call 4 with --keep-warm is refused',
          P.args_problem(4, P.run_parser().parse_args(bad)) is not None)
    P.GUARDS['args'] = True

    # 2. Money: cap = hold x 0.0419; rule (a) with attempt 4's unlaunched chunk machines reserved.
    check('2 cap is 52 x 1.29/60 x 1.3 x 1.5 = 2.1801 and the deadline about 91.4 min',
          abs(P.cap_usd() - 2.1801) < 1e-4 and abs(P.deadline_minutes() - 91.4) < 0.05)
    each = 1.29 * 420 / 3600
    fits, line, f = P.money((684.90, [], 0.0, 750.0), ['negatt4-smoke'], each=each)
    check('2b 684.90 spent, nothing running, 10 attempt 4 machines pending: 744.62, fits',
          fits and abs(f['total'] - 744.62) < 0.01 and f['a4_pending'] == 10)
    fits2, _, f2 = P.money((692.0, [], 0.0, 750.0), [], each=each)
    check('2c 692 spent with 10 pending does not fit', not fits2 and f2['total'] > 750)
    fits3, _, f3 = P.money((690.0, [], 0.0, 750.0), P.A4_CHUNKS, each=each)
    check('2d attempt 4 all launched (and counted in the reading): no reserve, fits', fits3 and f3['a4_pending'] == 0)
    fits4, line4, _ = P.money((600.0, [dict(purpose='demo241')], 2.18, 750.0), P.A4_CHUNKS, each=each)
    check('2e a running demo241 machine refuses a second cold launch', not fits4 and 'running already' in line4)
    P.GUARDS['money'] = False
    fits5, _, _ = P.money((692.0, [], 0.0, 750.0), [], each=each)
    neutralised('2f (money guard off) 692 spent does not fit', not fits5)
    P.GUARDS['money'] = True

    with tempfile.TemporaryDirectory() as tmp:
        root, states, logs = os.path.join(tmp, 'repo'), os.path.join(tmp, 'states'), os.path.join(tmp, 'logs')
        # 3. Warm preconditions.
        w = lambda c, after=None: P.warm_problem(c, root, states, after=after)  # noqa: E731
        check('3 no call 1 summary: call 2 stops', w(2)[0] is not None)
        summary(root, 1, reused=False, name='m1')
        state(states, 'm1')
        check('3b call 1 finished, machine warm: call 2 runs on m1', w(2) == (None, 'm1'))
        summary(root, 2, remote_exit=None, name='m1')
        check('3c call 2 did not finish on the machine: call 3 stops', w(3)[0] is not None and 'remote_exit' in w(3)[0])
        check('3d call 4 after call 2 (call 3 skipped) also stops on that', w(4, after=2)[0] is not None)
        summary(root, 2, remote_exit=0, name='m1')
        check('3e call 4 may follow call 2 when call 3 is skipped', w(4, after=2) == (None, 'm1'))
        check('3f call 4 without --after needs call 3', w(4)[0] is not None)
        state(states, 'm1', deadline_in_minutes=30)
        check('3g 30 minutes to the deadline: call 3 (run 30 + 10) stops', w(3)[0] is not None and 'deadline' in w(3)[0])
        state(states, 'm1')
        open(os.path.join(states, 'm1', 'TERMINATE_REQUEST'), 'w').close()
        check('3h an ending machine is never reused', w(3)[0] is not None)
        os.remove(os.path.join(states, 'm1', 'TERMINATE_REQUEST'))
        P.GUARDS['warm'] = False
        summary(root, 2, remote_exit=None, name='m1')
        neutralised('3i (warm guard off) an unfinished call 2 stops call 3', w(3)[0] is not None)
        P.GUARDS['warm'] = True
        summary(root, 2, remote_exit=0, name='m1')

        # 4. Launch: money decides call 1, call 3 needs a decision, warm calls pass --reuse.
        calls = []
        runner = lambda cmd, **k: (calls.append(cmd), Result(0))[1]  # noqa: E731
        dry = lambda c: 0  # noqa: E731
        root2 = os.path.join(tmp, 'repo2')
        code, _ = quiet(P.command_launch, 1, os.path.join(tmp, 'logs_a'), runner=runner, dry=dry,
                        reading=((700.0, [], 0.0, 750.0), []), root=root2)
        check('4 call 1 refused on money (exit 1), nothing run', code == 1 and not calls)
        code, _ = quiet(P.command_launch, 1, logs, runner=runner, dry=dry, reading=((684.9, [], 0.0, 750.0), []), root=root2)
        check('4b call 1 fits: light_run run with --hold-minutes 52 --keep-warm, marker written',
              code == 0 and len(calls) == 1 and '--hold-minutes' in calls[0] and '--keep-warm' in calls[0]
              and os.path.exists(os.path.join(logs, 'c1.started')))
        code, _ = quiet(P.command_launch, 1, logs, runner=runner, dry=dry, reading=((684.9, [], 0.0, 750.0), []), root=root2)
        check('4c a second call 1 is refused', code == 2 and len(calls) == 1)
        code, _ = quiet(P.command_launch, 3, logs, runner=runner, dry=dry, reading=((0, [], 0, 750), []),
                        warm=lambda c, after=None: (None, 'm1'))
        check('4d call 3 without --decision is refused', code == 2 and len(calls) == 1)
        code, _ = quiet(P.command_launch, 3, logs, runner=runner, dry=dry, reading=((0, [], 0, 750), []),
                        warm=lambda c, after=None: (None, 'm1'), decision='D-1300')
        c3 = calls[-1]
        check('4e call 3 with a decision reuses m1, B1 alone, component, keep-warm',
              code == 0 and c3[c3.index('--reuse') + 1] == 'm1' and '--component' in c3 and '--keep-warm' in c3)
        code, _ = quiet(P.command_launch, 4, logs, runner=runner, dry=dry, reading=((0, [], 0, 750), []),
                        warm=lambda c, after=None: ('call 3 did not finish', None))
        check('4f a warm precondition that fails stops with exit 3, nothing run', code == 3 and len(calls) == 2)
        rows = [json.loads(x) for x in open(os.path.join(logs, 'calls.jsonl'), encoding='utf-8')]
        check('4g calls.jsonl holds call 1, call 3 (with its decision) and the refused call 4',
              [r['call'] for r in rows] == [1, 3, 4] and rows[1]['decision'] == 'D-1300' and 'refused' in rows[2])

        # 5. End: every demo241 machine not verified ended gets a terminate request.
        st2 = os.path.join(tmp, 'states2')
        state(st2, 'mA')
        state(st2, 'other', purpose='al1-sys-m1')
        asked = []

        def term(cmd, **k):
            asked.append(cmd[-1])
            write(os.path.join(st2, cmd[-1], 'TERMINATION_VERIFIED.json'), dict(minutes=45, cost_usd=0.9675))
            return Result(0)
        code, out = quiet(P.command_end, logs, runner=term, states=st2, wait=1, sleep=lambda s: None)
        check('5 end asks for mA only and reports its billed minutes', code == 0 and asked == ['mA'] and '45 minutes' in out)
        code, out = quiet(P.command_end, logs, runner=term, states=st2, wait=1, sleep=lambda s: None)
        check('5b end with nothing running is a no-op', code == 0 and asked == ['mA'])

        # 6. Report: timings only, against the targets, never an evidence or reply file.
        root3 = os.path.join(tmp, 'repo3')
        summary(root3, 1, reused=False, name='mA')
        summary(root3, 2, name='mA')
        summary(root3, 3, name='mA', timing={'package': 4.0, 'upload': 10.0, 'remote': 1300.0, 'download': 4.0,
                                              'total': 1320.0, 'reused': True},
                stages={'code': 0.1, 'items': 0.0, 'weights': 5.0, 'frozen': 2.0, 'env': 8.0, 'run': 1270.0},
                arms=[dict(item='smoke_qs', arm='B1', seconds=1269.0, exit_code=0)])
        summary(root3, 4, name='mA', timing={'package': 4.0, 'upload': 10.0, 'remote': 300.0, 'download': 5.0,
                                              'terminate': 140.0, 'total': 460.0, 'reused': True})
        opened = []
        real_open = builtins.open

        def spy(path, *a, **k):
            opened.append(str(path))
            return real_open(path, *a, **k)
        builtins.open = spy
        try:
            text, data = P.report(root3, st2)
        finally:
            builtins.open = real_open
        check('6 the report opens no evidence or reply file',
              not any(('evidence' in p.replace('\\', '/')) or p.endswith('result.json') for p in opened))
        lines = [x for x in text.splitlines() if x.startswith('| ')]
        check('6b call 1 cold: 975 s click to result, over the 8 min target by 8.2 min; start-up 586 s (266 laptop side + 320 machine stages)',
              '975 s (16.2 min)' in lines[1] and 'over by 8.2 min' in lines[1] and '| 586 s |' in lines[1])
        check('6c call 2 warm: 320 s, within 8 min', 'within (2.7 min under)' in lines[2])
        check('6d call 3 negotiation: 1320 s, over the 20 min target by 2.0 min', 'over by 2.0 min' in lines[3])
        check('6e call 4: the termination wait is not counted (460 - 140 = 320 s)', '320 s (5.3 min)' in lines[4])
        check('6f the cold reading is printed beside the 1 Dec 33 launches, billed minutes from the watchdog',
              '430 to 1,030 s, median 580 s' in text and 'mA, 45 minutes, 0.9675 USD' in text)
        check('6g the run_results reasons field is not carried', 'reasons' not in json.dumps(data))
        root4 = os.path.join(tmp, 'repo4')
        summary(root4, 1, reused=False, name='mB')
        text4, _ = P.report(root4, st2)
        check('6h calls not run show as not run, no figure', text4.count('| not run |') == 3)

    print('all checks ran clean' if not FAILS else '%d FAILED: %s' % (len(FAILS), '; '.join(FAILS)))
    return 0 if not FAILS else 1


if __name__ == '__main__':
    sys.exit(main())
