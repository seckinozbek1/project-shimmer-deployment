"""Launch gate for the ContraDoc near-copy run's start files (CONTRADOC_FRESH_PREREG_20261202, D-1214 point 3).

Read-only: it reads the reaper's ledgers through loop_budget_guard and instance_reaper, writes only the small files
named on its command line, and never launches, requests or spends.

    py -3.12 -X utf8 tools/loop/cd_fresh_launch_gate.py mark --out LOGS/mark.json
        the start file's own clock (epoch), the lower bound for its machines' ledger lines.
    py -3.12 -X utf8 tools/loop/cd_fresh_launch_gate.py guard --machines K --cap 3.773 [--rate 1.29] [--reserve 6.59]
        [--margin 1.5] [--forbid-purpose negatt4]
        PLAN_750 rule (a) on the guard's reading now, for the K machines still to launch: spend + running caps +
        K x cap + overrun (each running machine and the K) + R + M at most the ceiling of
        config/loop_spend_limits.json; and no running machine whose purpose starts with the forbidden prefix
        (attempt 4's machines have ended, D-1214 point 3). Prints one line; exit 0 holds, 1 fails.
    py -3.12 -X utf8 tools/loop/cd_fresh_launch_gate.py intent --purpose cd-fresh-m1 --mark LOGS/mark.json
        --exit-file LOGS/exit.txt --tag m1 [--wait 240] [--write-t0 LOGS/t0.json] [--t0 LOGS/t0.json --within 5]
        waits for the machine's launch_intent ledger line (its purpose, written after the mark): exit 0 found (with
        --write-t0, T0 is that line's time and the read time T0 + 160 minutes is written beside it; with --t0, the
        line must be at most --within minutes after T0, else exit 5: the machine is not part of the run); exit 3
        the light_run process ended with no intent (not launched: for m1, no run and a restart allowed); exit 4
        no intent within --wait seconds.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (str(HERE), str(HERE.parent)):
    if p not in sys.path:
        sys.path.insert(0, p)

READ_MINUTES = 160
POLL_SECONDS = 5


def _guard():
    import loop_budget_guard as g
    return g


def reading(now=None):
    """(spend, running records, running caps, ceiling) from the guard's own reading."""
    g = _guard()
    spend, running, caps, _rows = g.ledger_state(g.reaper_ledgers(), now or time.time())
    return spend, running, caps, float(g.read_spend_limits()['remaining_ceiling_usd'])


def overrun(running, k, rate):
    """The guard's overrun reserve for every running machine and the k still to launch."""
    return _guard().overrun_reserve(list(running) + [{}] * (k - 1), rate)


def rule_a(spend, running, caps, ceiling, k, cap, rate, reserve, margin, forbid):
    total = spend + caps + k * cap + overrun(running, k, rate) + reserve + margin
    blocked = [r for r in running if forbid and str(r.get('purpose') or '').startswith(forbid)]
    ok = total <= ceiling + 1e-9 and not blocked
    line = ('guard %s: spend %.2f, running %d (caps %.2f), %s running %d; rule (a) for %d machine(s) at cap %.3f: '
            '%.2f against %.0f: %s' % (time.strftime('%Y-%m-%d %H:%M:%S %z'), spend, len(running), caps, forbid,
                                       len(blocked), k, cap, total, ceiling, 'holds' if ok else 'FAILS'))
    return ok, line


def ledger_rows():
    import instance_reaper
    g = _guard()
    rows = []
    for path in g.reaper_ledgers():
        rows.extend(instance_reaper.read_ledger(path))
    return rows


def _epoch(value):
    import instance_reaper
    return instance_reaper.parse_time(value).timestamp()


def find_intent(rows, purpose, since):
    """The earliest launch_intent line of `purpose` written at or after `since` (epoch), or None."""
    found = []
    for r in rows:
        if r.get('event') != 'launch_intent' or r.get('purpose') != purpose:
            continue
        try:
            t = _epoch(r['time_utc'])
        except (KeyError, TypeError, ValueError):
            continue
        if t >= since:
            found.append(t)
    return min(found) if found else None


def exited(exit_file, tag):
    p = Path(exit_file)
    if not p.is_file():
        return False
    return any(line.strip().startswith(tag + ' exit') for line in p.read_text(encoding='utf-8', errors='replace').splitlines())


def stamp(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).astimezone().strftime('%Y-%m-%d %H:%M:%S %z')


def intent(a, rows_fn=None, clock=time.time, sleep=time.sleep):
    rows_fn = rows_fn or ledger_rows
    since = float(json.loads(Path(a.mark).read_text(encoding='utf-8'))['epoch'])
    end = clock() + a.wait
    while True:
        t = find_intent(rows_fn(), a.purpose, since)
        if t is not None:
            break
        if exited(a.exit_file, a.tag):
            print('%s: the light_run process ended with no launch_intent: not launched' % a.tag)
            return 3
        if clock() >= end:
            print('%s: no launch_intent within %d s' % (a.tag, a.wait))
            return 4
        sleep(POLL_SECONDS)
    if a.write_t0:
        out = Path(a.write_t0)
        if out.exists():
            print('%s: T0 is written already' % a.tag)
            return 2
        out.write_text(json.dumps(dict(t0_epoch=t, t0=stamp(t), read_time=stamp(t + READ_MINUTES * 60),
                                       read_minutes=READ_MINUTES, purpose=a.purpose)) + '\n', encoding='utf-8')
        print('%s launch_intent %s: T0; read time %s (T0 + %d minutes)' % (a.tag, stamp(t), stamp(t + READ_MINUTES * 60),
                                                                         READ_MINUTES))
        return 0
    if a.t0:
        t0 = float(json.loads(Path(a.t0).read_text(encoding='utf-8'))['t0_epoch'])
        late = (t - t0) / 60
        if late > a.within:
            print('%s launch_intent %s, %.1f minutes after T0: later than T0 + %d, not part of the run'
                  % (a.tag, stamp(t), late, a.within))
            return 5
        print('%s launch_intent %s, %.1f minutes after T0: within T0 + %d' % (a.tag, stamp(t), late, a.within))
        return 0
    print('%s launch_intent %s' % (a.tag, stamp(t)))
    return 0


def main(argv=None, reading_fn=None, rows_fn=None, clock=time.time, sleep=time.sleep):
    ap = argparse.ArgumentParser(prog='cd_fresh_launch_gate.py')
    sub = ap.add_subparsers(dest='mode', required=True)
    m = sub.add_parser('mark')
    m.add_argument('--out', required=True)
    g = sub.add_parser('guard')
    g.add_argument('--machines', type=int, required=True)
    g.add_argument('--cap', type=float, required=True)
    g.add_argument('--rate', type=float, default=1.29)
    g.add_argument('--reserve', type=float, default=6.59)
    g.add_argument('--margin', type=float, default=1.5)
    g.add_argument('--forbid-purpose', default='negatt4')
    i = sub.add_parser('intent')
    i.add_argument('--purpose', required=True)
    i.add_argument('--mark', required=True)
    i.add_argument('--exit-file', required=True)
    i.add_argument('--tag', required=True)
    i.add_argument('--wait', type=int, default=240)
    i.add_argument('--write-t0')
    i.add_argument('--t0')
    i.add_argument('--within', type=int, default=5)
    a = ap.parse_args(argv)
    if a.mode == 'mark':
        out = Path(a.out)
        if out.exists():
            print('mark: the file exists: written once')
            return 2
        now = clock()
        out.write_text(json.dumps(dict(epoch=now, at=stamp(now))) + '\n', encoding='utf-8')
        print('mark %s' % stamp(now))
        return 0
    if a.mode == 'guard':
        if a.machines < 1:
            print('guard: --machines is at least 1')
            return 1
        spend, running, caps, ceiling = (reading_fn or reading)()
        ok, line = rule_a(spend, running, caps, ceiling, a.machines, a.cap, a.rate, a.reserve, a.margin,
                          a.forbid_purpose)
        print(line)
        return 0 if ok else 1
    return intent(a, rows_fn, clock, sleep)


if __name__ == '__main__':
    sys.exit(main())
