"""Sizing and money plan of the dev36 C2 rerun (P26, 26 prompts): the one place where piece sizes, hold minutes, caps,
the backstop and the cap arithmetic come from. Everything is computed from C1's measured times, never typed in.

C1 measured (output/light_runs/ND36C, light_run_summary.json timing; counts and seconds only), remote seconds and
whole-machine seconds, with n prompts in k light items on a machine: base 345 s + 60 s per item + n x p:
    m1 remote 3476.3 total 3957.1 n 9 k 3  -> p 328 s
    m2 remote 4545.3 total 4880.9 n 9 k 3  -> p 447 s   (the slowest; the operator note said 45 to 58 minutes, m2 ran 75.8)
    m3 remote 2696.0 total 3108.7 n 8 k 3  -> p 271 s
Fixed time outside the remote run (activation, upload, download, terminate) at most 481 s.
Design p = the slowest measured x P_MARGIN (1.25) = 559, rounded up to 560 s. Ceiling p (hold, run and item limits,
backstop) = design p x HI_MARGIN (1.3) = 728 s.

Money (guard rule IV.3): a machine's cap = hold x 0.0419 (1.5 x the 1.3 forecast of `hold` minutes at 1.29 USD/hour);
it runs until its cap at about 1.95 x hold minutes, and the reaper ends it at 1.95 x hold - 10. So hold = the ceiling
wall minutes + 10, over 1.95, rounded up. The room (D-1327: ceiling 755, at most 5 machines): ceiling - spend -
live-session reserve 7.6 - the guard's 1 USD margin; the guard also holds an overrun reserve per running machine and the
storage share, read from the guard when importable, else the C1 figures. Running caps of all machines at once plus those
reserves must stay at or under the room.

    py -3.12 -X utf8 nd36c3_plan.py [--machines 5] [--causal-hold 1] [--causal-minutes 40] [--spend 733]
        [--ceiling 755] [--total-prompts 26] [--smoke-prompts 2] [--out PLAN.json]

Waves: at most 3 machines at once per request, the next wave 60 s later (rule 27): with 5 machines, m1..m3 at once
and m4, m5 60 s later; the machines held by the causal validation (the last ones) start at their free time instead.
"""
import argparse
import json
import math
import sys
from pathlib import Path

RATE_HOUR = 1.29
CAP_PER_HOLD = 0.0419                 # guard: 1.5 x 1.3 x 1.29 / 60 per hold minute
BASE_S, ITEM_S = 345, 60              # remote base and per light item (C1 specs)
FIXED_OUT_S = 481                     # activation, upload, download, terminate: C1 maximum
C1_MEASURED = {'m1': dict(remote=3476.3, total=3957.1, n=9, k=3), 'm2': dict(remote=4545.3, total=4880.9, n=9, k=3),
               'm3': dict(remote=2696.0, total=3108.7, n=8, k=3)}
P_MARGIN, HI_MARGIN = 1.25, 1.3
MAX_PER_ITEM = 3
LIVE_RESERVE, GUARD_MARGIN, STORAGE_SHARE = 7.6, 1.0, 0.5
OVERRUN_EACH = 0.2                    # C1: about 0.6 over 3 machines
WAVE_SIZE, WAVE_GAP_MIN = 3, 1.0      # rule 27
SMOKE_ID = 's01'


def p_measured():
    return {m: (v['remote'] - BASE_S - ITEM_S * v['k']) / v['n'] for m, v in C1_MEASURED.items()}


P_DESIGN = math.ceil(max(p_measured().values()) * P_MARGIN / 10) * 10     # 560
P_HI = P_DESIGN * HI_MARGIN                                               # 728


def items_of(n):
    """Light item sizes of n prompts: as even as possible, at most 3 each, smaller first."""
    if n <= 0:
        return []
    k = math.ceil(n / MAX_PER_ITEM)
    base, extra = divmod(n, k)
    return [base] * (k - extra) + [base + 1] * extra


def wall_minutes(n, p):
    """Whole-machine minutes for n prompts at p seconds a prompt (launch to terminated)."""
    k = len(items_of(n))
    return (FIXED_OUT_S + BASE_S + ITEM_S * k + n * p) / 60


def offsets(machines, causal_hold, causal_minutes):
    """Free-at offset in minutes of each machine in launch order (wave 1: WAVE_SIZE at 0, next waves 1 minute apart;
    the last `causal_hold` machines wait for the causal validation's slot)."""
    out = [(i // WAVE_SIZE) * WAVE_GAP_MIN for i in range(machines)]
    for i in range(machines - causal_hold, machines):
        out[i] = max(out[i], float(causal_minutes))
    return out


def spread(total, offs, p):
    """Fewest-minutes assignment: counts per machine (launch order) minimising the last finish."""
    def assign(T):
        counts = [0] * len(offs)
        for _ in range(total):
            best, bi = None, None
            for i, o in enumerate(offs):
                end = o + wall_minutes(counts[i] + 1, p)
                if end <= T + 1e-9 and (best is None or end < best):
                    best, bi = end, i
            if bi is None:
                return None
            counts[bi] += 1
        return counts
    T = 1.0
    while True:
        c = assign(T)
        if c is not None:
            return c, max(o + wall_minutes(n, p) for o, n in zip(offs, c) if n)
        T += 0.25


def best_use(total, offs, p, tolerance_min=3.0):
    """The fewest machines (first j in launch order) whose last finish is within `tolerance_min` of the best."""
    results = []
    for j in range(1, len(offs) + 1):
        counts, T = spread(total, offs[:j], p)
        results.append((j, counts + [0] * (len(offs) - j), T))
    best = min(r[2] for r in results)
    return next(r for r in results if r[2] <= best + tolerance_min)


def guard_reserves(running):
    try:
        sys.path[:0] = [str(Path(__file__).resolve().parents[5] / 'tools')]
        import loop_budget_guard as g
        return float(g.overrun_reserve([{}] * max(running - 1, 0), RATE_HOUR)) if running > 1 else OVERRUN_EACH
    except Exception:                                          # noqa: BLE001 - the figure falls back to C1's
        return OVERRUN_EACH * running


def money(machine_rows, spend, ceiling, extra_smoke=None):
    """Cap arithmetic for the rows [{'machine','hold','wall_hi','wall','start'}], simultaneous caps by time."""
    room = round(ceiling - spend - LIVE_RESERVE - GUARD_MARGIN, 3)
    caps = {r['machine']: round(r['hold'] * CAP_PER_HOLD, 3) for r in machine_rows}
    # peak of running caps: at each machine's start, the caps of every machine whose [start, start + ceiling wall) covers it
    peak, at = 0.0, None
    for r in machine_rows:
        t = r['start']
        cur = sum(caps[q['machine']] for q in machine_rows if q['start'] <= t < q['start'] + q['wall_hi'])
        cur_n = sum(1 for q in machine_rows if q['start'] <= t < q['start'] + q['wall_hi'])
        if cur > peak:
            peak, at, peak_n = cur, r['machine'], cur_n
    peak_n = peak_n if at else 0
    reserves = round(guard_reserves(peak_n) + STORAGE_SHARE, 3)
    expected = round(sum(r['wall'] * RATE_HOUR / 60 for r in machine_rows), 3)
    worst = round(sum(r['wall_hi'] * RATE_HOUR / 60 for r in machine_rows), 3)
    return {'room_usd': room, 'ceiling_usd': ceiling, 'spend_usd': spend, 'live_reserve_usd': LIVE_RESERVE,
            'guard_margin_usd': GUARD_MARGIN, 'caps_usd': caps, 'running_caps_peak_usd': round(peak, 3),
            'peak_machines': peak_n, 'guard_reserves_usd': reserves, 'peak_plus_reserves_usd': round(peak + reserves, 3),
            'fits': peak + reserves <= room + 1e-9, 'expected_spend_usd': expected, 'worst_spend_usd': worst}


def build_plan(total=26, machines=5, causal_hold=1, causal_minutes=40, spend=733.0, ceiling=755.0, smoke=2, tolerance=3.0):
    offs = offsets(machines, causal_hold, causal_minutes)
    j, counts, T = best_use(total, offs, P_DESIGN, tolerance)
    rows, chunk_no, sizes, mach = [], 0, [], {}
    for i in range(machines):
        n = counts[i]
        if not n:
            continue
        name = 'm%d' % (i + 1)
        its = items_of(n)
        ids = ['c%02d' % (chunk_no + q + 1) for q in range(len(its))]
        chunk_no += len(its)
        sizes += its
        wall, wall_hi = wall_minutes(n, P_DESIGN), wall_minutes(n, P_HI)
        hold = math.ceil((wall_hi + 10) / 1.95)
        # RUN: the last item must start before it (counted from the controller's start, base included)
        before_last = BASE_S + sum(ITEM_S + s * P_HI for s in its[:-1])
        run = math.ceil(before_last / 60) + 5
        item = math.ceil(max(ITEM_S + s * P_HI for s in its) / 60)
        rows.append({'machine': name, 'prompts': n, 'items': ids, 'item_sizes': its, 'start': offs[i],
                     'wave': i // WAVE_SIZE + 1, 'late': offs[i] > (i // WAVE_SIZE) * WAVE_GAP_MIN, 'wall': round(wall, 1),
                     'wall_hi': round(wall_hi, 1), 'hold': hold, 'run': run, 'item': item,
                     'cap': round(hold * CAP_PER_HOLD, 3), 'reaper_end': round(1.95 * hold - 10, 1),
                     'state_deadline_min': math.floor(1.95 * hold - 10) - 1, 'finish': round(offs[i] + wall, 1),
                     'finish_hi': round(offs[i] + wall_hi, 1)})
    assert sum(r['prompts'] for r in rows) == total
    assert all(r['reaper_end'] >= r['wall_hi'] for r in rows)
    smoke_row = None
    if smoke:
        its = items_of(smoke)
        w_hi = wall_minutes(smoke, P_HI)
        hold = math.ceil((w_hi + 10) / 1.95)
        smoke_row = {'machine': 'smoke', 'prompts': smoke, 'items': [SMOKE_ID], 'item_sizes': its, 'start': 0.0,
                     'wall': round(wall_minutes(smoke, P_DESIGN), 1), 'wall_hi': round(w_hi, 1), 'hold': hold,
                     'run': math.ceil(BASE_S / 60) + 5, 'item': math.ceil((ITEM_S + smoke * P_HI) / 60),
                     'cap': round(hold * CAP_PER_HOLD, 3), 'reaper_end': round(1.95 * hold - 10, 1),
                     'state_deadline_min': math.floor(1.95 * hold - 10) - 1}
    m_wave = money(rows, spend, ceiling)
    m_smoke = money([dict(smoke_row, machine='smoke')], spend, ceiling) if smoke_row else None
    return {'schema': 'nd36c3-plan-v1', 'total_prompts': total, 'machines_available': machines,
            'causal_hold': causal_hold, 'causal_minutes': causal_minutes, 'offsets_min': offs,
            'p_measured_s': {k: round(v) for k, v in p_measured().items()}, 'p_design_s': P_DESIGN, 'p_hi_s': P_HI,
            'sizes': sizes, 'chunks': ['c%02d' % (k + 1) for k in range(len(sizes))],
            'machines': {r['machine']: r for r in rows}, 'smoke': smoke_row, 'smoke_id': SMOKE_ID if smoke else None,
            'money_wave': m_wave, 'money_smoke': m_smoke,
            'last_finish_min': max(r['finish'] for r in rows), 'last_finish_hi_min': max(r['finish_hi'] for r in rows),
            'backstop_minutes_after_first_launch': math.ceil(max(r['finish_hi'] + 5 for r in rows)),
            'read_offset_minutes': math.ceil(max(r['finish_hi'] for r in rows)) + 5}


def table(plan):
    lines = ['machine  start  prompts  items       wall  wall_hi  hold  cap     run  item  reaper_end  finish_hi']
    for r in plan['machines'].values():
        lines.append('%-8s %5.0f  %7d  %-10s %5.1f  %7.1f  %4d  %5.3f  %4d  %4d  %10.1f  %9.1f' % (
            r['machine'], r['start'], r['prompts'], '+'.join(map(str, r['item_sizes'])), r['wall'], r['wall_hi'],
            r['hold'], r['cap'], r['run'], r['item'], r['reaper_end'], r['finish_hi']))
    s = plan['smoke']
    if s:
        lines.append('smoke    %5.0f  %7d  %-10s %5.1f  %7.1f  %4d  %5.3f  %4d  %4d  %10.1f' % (
            0, s['prompts'], '+'.join(map(str, s['item_sizes'])), s['wall'], s['wall_hi'], s['hold'], s['cap'],
            s['run'], s['item'], s['reaper_end']))
    for tag, m in (('wave', plan['money_wave']), ('smoke', plan['money_smoke'])):
        if not m:
            continue
        lines.append('money %s: room = %.2f ceiling - %.2f spend - %.2f live - %.2f margin = %.3f USD; running caps peak '
                     '%.3f (%d machines) + guard reserves %.3f = %.3f; %s; expected %.3f, worst %.3f USD' % (
                         tag, m['ceiling_usd'], m['spend_usd'], m['live_reserve_usd'], m['guard_margin_usd'], m['room_usd'],
                         m['running_caps_peak_usd'], m['peak_machines'], m['guard_reserves_usd'], m['peak_plus_reserves_usd'],
                         'FITS' if m['fits'] else 'OVER THE ROOM', m['expected_spend_usd'], m['worst_spend_usd']))
    return '\n'.join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--machines', type=int, default=5)
    ap.add_argument('--causal-hold', type=int, default=1)
    ap.add_argument('--causal-minutes', type=float, default=40)
    ap.add_argument('--spend', type=float, default=733.0)
    ap.add_argument('--ceiling', type=float, default=755.0)
    ap.add_argument('--total-prompts', type=int, default=26)
    ap.add_argument('--smoke-prompts', type=int, default=2)
    ap.add_argument('--tolerance-min', type=float, default=3.0)
    ap.add_argument('--out', default=None)
    a = ap.parse_args(argv)
    plan = build_plan(a.total_prompts, a.machines, a.causal_hold, a.causal_minutes, a.spend, a.ceiling, a.smoke_prompts,
                      a.tolerance_min)
    print(table(plan))
    print('sizes %s; last finish %.1f min (ceiling %.1f); backstop %d min after the first launch; read offset %d min' % (
        plan['sizes'], plan['last_finish_min'], plan['last_finish_hi_min'], plan['backstop_minutes_after_first_launch'],
        plan['read_offset_minutes']))
    if a.out:
        if Path(a.out).exists():
            print('refused: %s exists (nothing is overwritten)' % a.out)
            return 2
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(plan, indent=1, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    ok = plan['money_wave']['fits'] and (not plan['money_smoke'] or plan['money_smoke']['fits'])
    return 0 if ok else 3


if __name__ == '__main__':
    raise SystemExit(main())
