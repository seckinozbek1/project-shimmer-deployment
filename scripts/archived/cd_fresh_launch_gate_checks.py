"""Fixture checks for cd_fresh_launch_gate.py on an invented guard reading and invented ledger lines (no real
ledger is read, nothing is launched); then two neutralisations (the overrun reserve dropped, the mark's lower bound
ignored) must each fail and the restored tool pass.
    py -3.12 -X utf8 tools/loop/cd_fresh_launch_gate_checks.py"""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cd_fresh_launch_gate as G  # noqa: E402

BASE = 1796200000.0   # an invented epoch


def utc(epoch):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(epoch, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


class Clock:
    def __init__(self, t):
        self.t = t

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


def run(argv, reading=None, rows=None, clock=None):
    clock = clock or Clock(BASE)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = G.main(argv, reading_fn=reading, rows_fn=rows, clock=clock, sleep=clock.sleep)
    return code, out.getvalue()


def proofs(t):
    res = []
    guard = ['guard', '--machines', '4', '--cap', '3.773']
    code, line = run(guard, reading=lambda: (700.0, [], 0.0, 750.0))
    res.append(('rule (a) holds at 700 for 4 machines (723.78)', code == 0 and '723.78' in line))
    code, line = run(guard, reading=lambda: (727.0, [], 0.0, 750.0))
    res.append(('rule (a) fails at 727 for 4 machines (750.78)', code == 1 and 'FAILS' in line))
    code, line = run(guard, reading=lambda: (690.0, [{'purpose': 'negatt4-h3', 'cap_usd': 4.78}], 4.78, 750.0))
    res.append(('an attempt 4 machine still running fails the gate', code == 1 and 'negatt4 running 1' in line))
    two = [{'purpose': 'other-a'}, {'purpose': 'other-b'}]
    res.append(('the overrun counts each running machine and the k still to launch (4 x 0.1505)',
                abs(G.overrun(two, 2, 1.29) - 4 * 1.29 * 420 / 3600) < 1e-9))
    mark = t / 'mark.json'
    code, _ = run(['mark', '--out', str(mark)])
    res.append(('mark written once', code == 0 and json.loads(mark.read_text())['epoch'] == BASE
                and run(['mark', '--out', str(mark)])[0] == 2))
    rows = [{'event': 'launch_intent', 'purpose': 'cd-fresh-m1', 'time_utc': utc(BASE - 600)},
            {'event': 'launch_intent', 'purpose': 'cd-fresh-m2', 'time_utc': utc(BASE + 30)}]
    intent = ['intent', '--purpose', 'cd-fresh-m1', '--mark', str(mark), '--exit-file', str(t / 'exit.txt'),
              '--tag', 'm1', '--wait', '60']
    code, line = run(intent, rows=lambda: rows)
    res.append(('an intent line written before the mark is not taken (no intent in 60 s)', code == 4))
    rows.append({'event': 'launch_intent', 'purpose': 'cd-fresh-m1', 'time_utc': utc(BASE + 20)})
    t0 = t / 't0.json'
    code, line = run(intent + ['--write-t0', str(t0)], rows=lambda: rows)
    got = json.loads(t0.read_text()) if t0.exists() else {}
    res.append(('m1 found after the mark: T0 is its line, read time T0 + 160',
                code == 0 and got.get('t0_epoch') == BASE + 20 and got.get('read_minutes') == 160))
    m2 = ['intent', '--purpose', 'cd-fresh-m2', '--mark', str(mark), '--exit-file', str(t / 'exit.txt'),
          '--tag', 'm2', '--t0', str(t0), '--within', '5']
    res.append(('m2 within T0 + 5', run(m2, rows=lambda: rows)[0] == 0))
    rows.append({'event': 'launch_intent', 'purpose': 'cd-fresh-m3', 'time_utc': utc(BASE + 20 + 6 * 60)})
    m3 = [x if x not in ('cd-fresh-m2', 'm2') else {'cd-fresh-m2': 'cd-fresh-m3', 'm2': 'm3'}[x] for x in m2]
    res.append(('m3 six minutes after T0 is not part of the run (exit 5)', run(m3, rows=lambda: rows)[0] == 5))
    (t / 'exit.txt').write_text('m4 exit 2 Wed 02/12/2026 18:00\n', encoding='utf-8')
    m4 = [x if x not in ('cd-fresh-m2', 'm2') else {'cd-fresh-m2': 'cd-fresh-m4', 'm2': 'm4'}[x] for x in m2]
    res.append(('a process ended with no intent: not launched (exit 3)', run(m4, rows=lambda: rows)[0] == 3))
    return res


def neutral(name, value):
    real = getattr(G, name)
    setattr(G, name, value)
    try:
        with tempfile.TemporaryDirectory() as d:
            got = proofs(Path(d))
    finally:
        setattr(G, name, real)
    return not all(ok for _, ok in got)


def main():
    with tempfile.TemporaryDirectory() as a:
        first = proofs(Path(a))
    real_find = G.find_intent
    n = [('overrun reserve dropped', neutral('overrun', lambda running, k, rate: 0.0)),
         ('mark lower bound ignored', neutral('find_intent', lambda rows, purpose, since: real_find(rows, purpose, 0)))]
    with tempfile.TemporaryDirectory() as c:
        restored = proofs(Path(c))
    for name, ok in first:
        print(('ok   ' if ok else 'FAIL ') + name)
    for name, failed in n:
        print('neutralised (%s) failed: %s' % (name, failed))
    if all(ok for _, ok in first) and all(f for _, f in n) and all(ok for _, ok in restored):
        print('all checks ran clean (%d, both neutralised failed, restored passed)' % len(first))
        return 0
    print('FAIL cd_fresh_launch_gate checks')
    return 1


if __name__ == '__main__':
    sys.exit(main())
