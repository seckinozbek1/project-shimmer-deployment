"""Sizing and money plan of the attempt 4 confirmation run on 20 items (D-1334, D-1335): Shimmer C2's system_advice,
one prompt an item, on 2 or 3 A10 machines in one wave (rule 27: at most 3 requested together), after a rule 32 smoke
of 1 prompt. The one place where piece sizes, hold minutes, caps, the backstop and the money come from; every figure
is computed from measured times, never typed in.

Seconds a prompt. A light run's remote seconds = base 345 + 60 per light item + n x p (n prompts in k light items).
dev36 C1 measured (output/light_runs/ND36C, light_run_summary.json timing.remote; nd36c2_plan.C1_MEASURED):
m1 3476.3 s for 9 prompts in 3 items (p 328), m2 4545.3 for 9 in 3 (p 447), m3 2696.0 for 8 in 3 (p 271).
dev36 C2 (ce57a0e1, the package this run uses): each finished C2 run folder given with --measured-run adds its own p,
read from its light_run_summary.json (timing.remote) and plan.json (items.list, b1.replay.prompt_count). Design p =
the slowest measured x 1.25, rounded up to 10 s (560 with C1 alone); ceiling p = design p x 1.3 (728): the hold, run
and item limits and the backstop use the ceiling p. The fixed time outside the remote run is at most 481 s.

Money (guard rule IV.3): a machine's cap = hold x 0.0419; it runs until its cap at about 1.95 x hold minutes, and the
reaper ends it at 1.95 x hold - 10, so hold = (ceiling wall + 10) / 1.95, rounded up. The room is read at call time:
room = ceiling - spend - running caps - live-session reserve 7.6 - the guard's 1 USD margin (spend and running caps from
tools/loop_budget_guard.ledger_state unless --spend and --running-caps are given; the ceiling is --ceiling, 755 by
D-1334, and the guard's own ceiling is printed beside). The smoke must fit the room with the guard's overrun reserve
and storage share; the wave must fit the room left after the smoke's worst case (the smoke ends before the wave).

    py -3.12 -X utf8 c20_plan.py [--machines auto|2|3] [--ceiling 755] [--spend S --running-caps C]
        [--measured-run RUN_FOLDER ...] [--smoke-prompts 1] [--out PLAN.json] [--main M]

--machines auto takes 3 when the 3-machine wave fits the room, else 2, else exit 3 (nothing fits: a SORU, D-1334).
Exit 0 planned, 3 the chosen layout does not fit the room, 2 refused (an input).
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
SCHEMA = 'c20-plan-v1'
TOTAL = 20
RATE_HOUR = 1.29
CAP_PER_HOLD = 0.0419                 # guard: 1.5 x 1.3 x 1.29 / 60 per hold minute
BASE_S, ITEM_S = 345, 60              # remote base and per light item (C1 specs)
FIXED_OUT_S = 481                     # activation, upload, download, terminate: C1 maximum
C1_MEASURED = {'C1 m1': dict(remote=3476.3, n=9, k=3), 'C1 m2': dict(remote=4545.3, n=9, k=3),
               'C1 m3': dict(remote=2696.0, n=8, k=3)}
P_MARGIN, HI_MARGIN = 1.25, 1.3
MAX_PER_ITEM = 3
LIVE_RESERVE, GUARD_MARGIN, STORAGE_SHARE = 7.6, 1.0, 0.5
OVERRUN_EACH = 0.2
WAVE_SIZE = 3
SMOKE_ID = 's01'


class Refused(Exception):
    pass


def p_of(remote, n, k):
    return (remote - BASE_S - ITEM_S * k) / n


def measured_run(folder):
    """{remote, n, k} of one finished light run folder (counts and seconds only)."""
    folder = Path(folder)
    try:
        summary = json.loads((folder / 'light_run_summary.json').read_text(encoding='utf-8'))
        plan = json.loads((folder / 'plan.json').read_text(encoding='utf-8'))
        remote = float(summary['timing']['remote'])
        rows = plan['items']['list']
        n = sum(int(r['b1']['replay']['prompt_count']) for r in rows)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise Refused('%s is not a finished light run folder (%s)' % (folder.name, type(exc).__name__))
    if summary.get('remote_exit') not in (0, None) or n <= 0:
        raise Refused('%s did not end with remote exit 0 or ran no prompt' % folder.name)
    return {'remote': remote, 'n': n, 'k': len(rows)}


def p_values(extra=None):
    out = {name: p_of(**v) for name, v in C1_MEASURED.items()}
    for name, v in (extra or {}).items():
        out[name] = p_of(**v)
    design = math.ceil(max(out.values()) * P_MARGIN / 10) * 10
    return out, design, design * HI_MARGIN


def items_of(n):
    """Light item sizes of n prompts: as even as possible, at most 3 each, smaller first."""
    if n <= 0:
        return []
    k = math.ceil(n / MAX_PER_ITEM)
    base, extra = divmod(n, k)
    return [base] * (k - extra) + [base + 1] * extra


def wall_minutes(n, p):
    return (FIXED_OUT_S + BASE_S + ITEM_S * len(items_of(n)) + n * p) / 60


def counts_of(total, machines):
    """Prompts per machine, as even as possible, larger first."""
    base, extra = divmod(total, machines)
    return [base + (1 if i < extra else 0) for i in range(machines)]


def guard_reserves(running, main=MAIN):
    try:
        sys.path[:0] = [str(Path(main) / 'tools')]
        import loop_budget_guard as g
        return float(g.overrun_reserve([{}] * max(running - 1, 0), RATE_HOUR)) if running > 1 else OVERRUN_EACH
    except Exception:                                          # noqa: BLE001 - the figure falls back to C1's
        return OVERRUN_EACH * running


def guard_now(main=MAIN):
    """(spend, running caps, running machines, the guard's ceiling) from the guard's own reading, read only."""
    sys.path[:0] = [str(Path(main) / 'tools'), str(Path(main) / 'tools' / 'loop'), str(Path(main) / 'scripts')]
    import loop_budget_guard as g
    s, running, caps, _rows = g.ledger_state(g.reaper_ledgers(), time.time())
    limits = g.read_spend_limits()
    return float(s), float(caps), len(running), limits.get('remaining_ceiling_usd')


def machine_row(name, n, p_design, p_hi, start=0.0, wave=1):
    its = items_of(n)
    wall, wall_hi = wall_minutes(n, p_design), wall_minutes(n, p_hi)
    hold = math.ceil((wall_hi + 10) / 1.95)
    before_last = BASE_S + sum(ITEM_S + s * p_hi for s in its[:-1])
    return {'machine': name, 'prompts': n, 'item_sizes': its, 'start': start, 'wave': wave, 'late': False,
            'wall': round(wall, 1), 'wall_hi': round(wall_hi, 1), 'hold': hold,
            'run': math.ceil(before_last / 60) + 5, 'item': math.ceil(max(ITEM_S + s * p_hi for s in its) / 60),
            'cap': round(hold * CAP_PER_HOLD, 3), 'reaper_end': round(1.95 * hold - 10, 1),
            'state_deadline_min': math.floor(1.95 * hold - 10) - 1,
            'finish': round(start + wall, 1), 'finish_hi': round(start + wall_hi, 1)}


def money(rows, smoke, spend, running_caps, ceiling, main=MAIN):
    room = round(ceiling - spend - running_caps - LIVE_RESERVE - GUARD_MARGIN, 3)
    caps = {r['machine']: r['cap'] for r in rows}
    peak = round(sum(caps.values()), 3)                      # one wave: every machine runs at once
    reserves = round(guard_reserves(len(rows), main) + STORAGE_SHARE, 3)
    smoke_need = round(smoke['cap'] + OVERRUN_EACH + STORAGE_SHARE, 3) if smoke else 0.0
    smoke_worst = round(smoke['wall_hi'] * RATE_HOUR / 60, 3) if smoke else 0.0
    smoke_expected = round(smoke['wall'] * RATE_HOUR / 60, 3) if smoke else 0.0
    wave_room = round(room - smoke_worst, 3)
    expected = round(sum(r['wall'] * RATE_HOUR / 60 for r in rows), 3)
    worst = round(sum(r['wall_hi'] * RATE_HOUR / 60 for r in rows), 3)
    return {'ceiling_usd': ceiling, 'spend_usd': spend, 'running_caps_usd': running_caps,
            'live_reserve_usd': LIVE_RESERVE, 'guard_margin_usd': GUARD_MARGIN, 'room_usd': room,
            'smoke_cap_usd': smoke['cap'] if smoke else None, 'smoke_need_usd': smoke_need,
            'smoke_fits': smoke_need <= room + 1e-9, 'smoke_expected_usd': smoke_expected, 'smoke_worst_usd': smoke_worst,
            'caps_usd': caps, 'running_caps_peak_usd': peak, 'peak_machines': len(rows), 'guard_reserves_usd': reserves,
            'peak_plus_reserves_usd': round(peak + reserves, 3), 'wave_room_usd': wave_room,
            'fits': peak + reserves <= wave_room + 1e-9 and smoke_need <= room + 1e-9,
            'expected_spend_usd': round(expected + smoke_expected, 3), 'worst_spend_usd': round(worst + smoke_worst, 3),
            'spend_after_worst_usd': round(spend + running_caps + worst + smoke_worst, 3),
            'spend_after_worst_plus_live_usd': round(spend + running_caps + worst + smoke_worst + LIVE_RESERVE, 3)}


def build_plan(machines=3, spend=740.0, running_caps=0.0, ceiling=755.0, smoke=1, measured=None, total=TOTAL,
               main=MAIN):
    if machines not in (2, 3):
        raise Refused('the confirmation runs on 2 or 3 machines (one wave, rule 27)')
    if smoke and not 1 <= smoke <= MAX_PER_ITEM:
        raise Refused('the smoke light item holds 1 to 3 prompts')
    p_meas, p_design, p_hi = p_values(measured)
    rows, sizes, chunk_no = [], [], 0
    for i, n in enumerate(counts_of(total, machines)):
        r = machine_row('m%d' % (i + 1), n, p_design, p_hi)
        r['items'] = ['c%02d' % (chunk_no + q + 1) for q in range(len(r['item_sizes']))]
        chunk_no += len(r['item_sizes'])
        sizes += r['item_sizes']
        rows.append(r)
    assert sum(r['prompts'] for r in rows) == total and all(r['reaper_end'] >= r['wall_hi'] for r in rows)
    smoke_row = None
    if smoke:
        smoke_row = machine_row('smoke', smoke, p_design, p_hi)
        smoke_row.update(items=[SMOKE_ID], run=math.ceil(BASE_S / 60) + 5)
    m = money(rows, smoke_row, spend, running_caps, ceiling, main)
    return {'schema': SCHEMA, 'total_prompts': total, 'machines_used': machines, 'p_measured_s': {
                k: round(v) for k, v in p_meas.items()}, 'p_design_s': p_design, 'p_hi_s': p_hi,
            'measured_runs': sorted(measured or {}), 'sizes': sizes,
            'chunks': ['c%02d' % (k + 1) for k in range(len(sizes))], 'machines': {r['machine']: r for r in rows},
            'smoke': smoke_row, 'smoke_id': SMOKE_ID if smoke else None, 'money': m,
            'money_wave': {'fits': m['fits'], 'running_caps_peak_usd': m['running_caps_peak_usd'],
                           'guard_reserves_usd': m['guard_reserves_usd'], 'room_usd': m['wave_room_usd']},
            'money_smoke': {'fits': m['smoke_fits'], 'running_caps_peak_usd': m['smoke_cap_usd'] or 0.0,
                            'guard_reserves_usd': round(OVERRUN_EACH + STORAGE_SHARE, 3), 'room_usd': m['room_usd']},
            'last_finish_min': max(r['finish'] for r in rows), 'last_finish_hi_min': max(r['finish_hi'] for r in rows),
            'backstop_minutes_after_first_launch': math.ceil(max(r['finish_hi'] + 5 for r in rows)),
            'read_offset_minutes': math.ceil(max(r['finish_hi'] for r in rows)) + 5}


def choose(spend, running_caps, ceiling, smoke, measured, machines='auto', main=MAIN):
    """(plan, both): `both` holds the 2- and 3-machine plans for the table; the chosen one per --machines."""
    both = {k: build_plan(k, spend, running_caps, ceiling, smoke, measured, main=main) for k in (2, 3)}
    if machines == 'auto':
        pick = both[3] if both[3]['money']['fits'] else both[2] if both[2]['money']['fits'] else None
    else:
        pick = both[int(machines)]
    return pick, both


def table(plan):
    lines = ['machine  prompts  items       wall  wall_hi  hold  cap     run  item  reaper_end  finish_hi']
    for r in list(plan['machines'].values()) + ([plan['smoke']] if plan['smoke'] else []):
        lines.append('%-8s %7d  %-10s %5.1f  %7.1f  %4d  %5.3f  %4d  %4d  %10.1f  %9.1f' % (
            r['machine'], r['prompts'], '+'.join(map(str, r['item_sizes'])), r['wall'], r['wall_hi'], r['hold'],
            r['cap'], r['run'], r['item'], r['reaper_end'], r['finish_hi']))
    m = plan['money']
    lines.append('money: room = %.2f ceiling - %.2f spend - %.2f running caps - %.2f live - %.2f margin = %.3f USD; smoke '
                 'cap %.3f + reserves %.3f = %.3f %s; wave room after the smoke worst %.3f = %.3f; wave caps %.3f (%d '
                 'machines) + guard reserves %.3f = %.3f %s; expected %.3f, worst %.3f USD; spend after the worst %.3f '
                 '(%.3f with the live reserve)' % (
                     m['ceiling_usd'], m['spend_usd'], m['running_caps_usd'], m['live_reserve_usd'], m['guard_margin_usd'],
                     m['room_usd'], m['smoke_cap_usd'] or 0, OVERRUN_EACH + STORAGE_SHARE, m['smoke_need_usd'],
                     'FITS' if m['smoke_fits'] else 'OVER THE ROOM', m['smoke_worst_usd'], m['wave_room_usd'],
                     m['running_caps_peak_usd'], m['peak_machines'], m['guard_reserves_usd'], m['peak_plus_reserves_usd'],
                     'FITS' if m['fits'] else 'OVER THE ROOM', m['expected_spend_usd'], m['worst_spend_usd'],
                     m['spend_after_worst_usd'], m['spend_after_worst_plus_live_usd']))
    return '\n'.join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--machines', choices=('auto', '2', '3'), default='auto')
    ap.add_argument('--ceiling', type=float, default=755.0)
    ap.add_argument('--spend', type=float, default=None)
    ap.add_argument('--running-caps', type=float, default=None)
    ap.add_argument('--measured-run', action='append', default=[], help='a finished dev36 C2 light run folder')
    ap.add_argument('--smoke-prompts', type=int, default=1)
    ap.add_argument('--main', default=str(MAIN))
    ap.add_argument('--out', default=None)
    a = ap.parse_args(argv)
    try:
        measured = {'C2 %s' % Path(f).name: measured_run(f) for f in a.measured_run}
        guard_ceiling = None
        if a.spend is None or a.running_caps is None:
            spend, caps, n, guard_ceiling = guard_now(a.main)
            print('guard reading: spend %.2f, running %d, running caps %.2f, guard ceiling %s' % (spend, n, caps,
                                                                                               guard_ceiling))
            spend = a.spend if a.spend is not None else spend
            caps = a.running_caps if a.running_caps is not None else caps
        else:
            spend, caps = a.spend, a.running_caps
        pick, both = choose(spend, caps, a.ceiling, a.smoke_prompts, measured, a.machines, a.main)
    except Refused as r:
        print('refused: %s' % r)
        return 2
    p = both[3]
    print('seconds a prompt: %s; design %d, ceiling %.0f' % (
        ', '.join('%s %d' % kv for kv in sorted(p['p_measured_s'].items())), p['p_design_s'], p['p_hi_s']))
    for k in (2, 3):
        print('--- %d machines (sizes %s; last finish %.1f min, ceiling %.1f; backstop %d min after the first launch)' % (
            k, both[k]['sizes'], both[k]['last_finish_min'], both[k]['last_finish_hi_min'],
            both[k]['backstop_minutes_after_first_launch']))
        print(table(both[k]))
    if guard_ceiling is not None and float(guard_ceiling) != a.ceiling:
        print('note: the guard\'s own ceiling is %s; this plan holds the run to --ceiling %.0f' % (guard_ceiling, a.ceiling))
    if pick is None:
        print('chosen: none: neither layout fits the room at ceiling %.0f (a SORU under D-1334)' % a.ceiling)
        return 3
    print('chosen: %d machines (%s)' % (pick['machines_used'], 'auto: 3 when it fits, else 2' if a.machines == 'auto'
                                        else 'given'))
    if a.out:
        if Path(a.out).exists():
            print('refused: %s exists (nothing is overwritten)' % a.out)
            return 2
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(pick, indent=1, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    return 0 if pick['money']['fits'] else 3


if __name__ == '__main__':
    raise SystemExit(main())
