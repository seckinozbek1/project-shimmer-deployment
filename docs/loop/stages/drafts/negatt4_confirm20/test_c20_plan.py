"""Fixture proof of c20_plan.py (sizing and money) and of the reused rule 32 gate (nd36_c2/nd36c2_smoke.py, unchanged)
on a 1-prompt smoke. Invented data only.

Plan: C1's measured times reproduce (328, 447, 271 s; design 560, ceiling 728); 20 prompts add up on 2 and 3 machines,
light items of at most 3, one wave of at most 3; every reaper end covers its ceiling wall; caps = hold x 0.0419; the
room is ceiling - spend - running caps - 7.6 - 1; a finished C2 run folder given with --measured-run adds its own p and
moves the design p when it is slower; auto picks 3 machines when they fit, 2 when only 2 fit, none (exit 3) when
nothing fits; the plan refuses 4 machines; a run folder that did not end exit 0 is refused; the guard reading is used
when no spend is given (a stub guard).

Smoke gate (reused): a 1-prompt fixture results folder passes with --expect-prompts 1 --item s01 and writes
SMOKE_GATE.json (schema nd36c2-smoke-gate-v1, the commit); an empty reply FAILs with no SMOKE_GATE.json.

    py -3.12 -X utf8 test_c20_plan.py
"""
import importlib.util
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
ND = HERE.parent / 'nd36_c2'
sys.path[:0] = [str(HERE), str(ND)]
sys.dont_write_bytecode = True
import c20_plan as pl  # noqa: E402
import test_nd36c2_plan_smoke as ts  # noqa: E402

COMMIT = 'ab' * 20


def call(fn, argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = fn(argv)
    return code, buf.getvalue()


def fake_run(root, remote, prompts, exit_code=0):
    root = Path(root)
    root.mkdir(parents=True)
    (root / 'light_run_summary.json').write_text(json.dumps({'remote_exit': exit_code, 'timing': {'remote': remote}}),
                                                 encoding='utf-8')
    rows = [{'id': 'c%02d' % (k + 1), 'b1': {'replay': {'prompt_count': n}}} for k, n in enumerate(prompts)]
    (root / 'plan.json').write_text(json.dumps({'items': {'list': rows}}), encoding='utf-8')
    return root


def plan_checks(t):
    out = []
    pm, design, hi = pl.p_values()
    out.append(('C1 measured times reproduce: 328, 447, 271 s; design 560; ceiling 728',
                [round(pm[k]) for k in ('C1 m1', 'C1 m2', 'C1 m3')] == [328, 447, 271] and design == 560 and hi == 728, pm))
    ok, why = True, []
    for k in (2, 3):
        p = pl.build_plan(k, spend=733.0, running_caps=0.0, ceiling=755.0)
        rows = list(p['machines'].values())
        good = (sum(r['prompts'] for r in rows) == 20 and sum(p['sizes']) == 20 and max(p['sizes']) <= 3
                and len(rows) == k and all(r['wave'] == 1 and r['start'] == 0.0 for r in rows)
                and all(r['reaper_end'] >= r['wall_hi'] and r['cap'] == round(r['hold'] * 0.0419, 3) for r in rows)
                and p['smoke']['prompts'] == 1 and p['smoke']['item_sizes'] == [1]
                and p['chunks'] == ['c%02d' % (q + 1) for q in range(len(p['sizes']))]
                and sum((r['items'] for r in rows), []) == p['chunks'])
        ok = ok and good
        why.append((k, p['sizes'], [r['hold'] for r in rows]))
    out.append(('20 prompts add up on 2 and 3 machines in one wave; items at most 3; reaper end covers the ceiling '
                'wall; caps = hold x 0.0419; smoke of 1', ok, why))
    p3 = pl.build_plan(3, spend=733.0, running_caps=1.0, ceiling=755.0)
    m = p3['money']
    out.append(('room = 755 - 733 - 1 running caps - 7.6 - 1 = 12.4; wave room after the smoke worst; fits',
                m['room_usd'] == 12.4 and abs(m['wave_room_usd'] - (12.4 - m['smoke_worst_usd'])) < 1e-6 and m['fits']
                and m['expected_spend_usd'] < m['worst_spend_usd'], json.dumps(m)[:300]))
    slow = fake_run(t / 'c2slow', remote=345 + 60 * 3 + 9 * 600, prompts=[3, 3, 3])
    fast = fake_run(t / 'c2fast', remote=345 + 60 * 2 + 2 * 300, prompts=[1, 1])
    q = pl.build_plan(3, 733.0, 0.0, 755.0, measured={'C2 slow': pl.measured_run(slow), 'C2 fast': pl.measured_run(fast)})
    out.append(('a C2 run folder adds its own p (600 and 300 s); the slower moves the design p to 750 and the ceiling to 975',
                q['p_measured_s']['C2 slow'] == 600 and q['p_measured_s']['C2 fast'] == 300 and q['p_design_s'] == 750
                and q['p_hi_s'] == 975, (q['p_measured_s'], q['p_design_s'])))
    bad = fake_run(t / 'c2bad', remote=1000, prompts=[1], exit_code=1)
    try:
        pl.measured_run(bad)
        refused = False
    except pl.Refused:
        refused = True
    out.append(('a C2 run folder that did not end exit 0 is refused', refused, ''))
    try:
        pl.build_plan(4)
        r4 = False
    except pl.Refused:
        r4 = True
    out.append(('4 machines refused (one wave of at most 3)', r4, ''))
    pick, both = pl.choose(733.0, 0.0, 755.0, 1, None)
    out.append(('auto at spend 733, ceiling 755: 3 machines', pick is both[3] and pick['machines_used'] == 3, ''))
    s2 = 755 - 7.6 - 1 - both[2]['money']['peak_plus_reserves_usd'] - both[2]['money']['smoke_worst_usd'] - 0.01
    pick2, both2 = pl.choose(s2, 0.0, 755.0, 1, None)
    out.append(('auto where only 2 fit: 2 machines', pick2 is both2[2] and not both2[3]['money']['fits']
                and both2[2]['money']['fits'], s2))
    code, text = call(pl.main, ['--spend', '741.1', '--running-caps', '0', '--ceiling', '755'])
    out.append(('auto at spend 741.1 and ceiling 755 (after C2\'s expected spend): nothing fits, exit 3, a SORU',
                code == 3 and 'chosen: none' in text and 'SORU' in text, text[-300:]))
    code, text = call(pl.main, ['--spend', '741.1', '--running-caps', '0', '--ceiling', '765',
                                '--out', str(t / 'PLAN.json')])
    w = json.loads((t / 'PLAN.json').read_text(encoding='utf-8')) if code == 0 else {}
    out.append(('auto at spend 741.1 and ceiling 765 (D-1339): 3 machines, PLAN.json written (schema c20-plan-v1)',
                code == 0 and w.get('schema') == 'c20-plan-v1' and w.get('machines_used') == 3, text[-300:]))
    code, text = call(pl.main, ['--spend', '741.1', '--running-caps', '0', '--ceiling', '765', '--out', str(t / 'PLAN.json')])
    out.append(('a second PLAN.json write refused', code == 2 and 'nothing is overwritten' in text, text[-200:]))
    real = pl.guard_now
    pl.guard_now = lambda main: (735.0, 2.0, 1, 765.0)
    try:
        code, text = call(pl.main, [])
    finally:
        pl.guard_now = real
    out.append(('no --spend: the guard reading is used (stub 735.00, caps 2.00) and its ceiling 765 printed beside 755',
                'guard reading: spend 735.00, running 1, running caps 2.00' in text and '- 735.00 spend - 2.00 running caps'
                in text and 'guard\'s own ceiling is 765' in text, text[:400]))
    return out


def smoke_checks(t):
    out = []
    sg = ts.load('nd36c2_smoke.py')
    good = ts.fake_results(t / 'smoke_good', n_advice=1)
    recs = t / 'rec_good'
    code, text = ts.call(sg, ['gate', '--results', str(good), '--commit', COMMIT, '--records', str(recs),
                              '--expect-prompts', '1', '--item', 's01'])
    g = json.loads((recs / 'SMOKE_GATE.json').read_text(encoding='utf-8')) if (recs / 'SMOKE_GATE.json').is_file() else {}
    out.append(('reused gate: a clean 1-prompt smoke passes, SMOKE_GATE.json PASS for the commit (schema nd36c2-smoke-gate-v1)',
                code == 0 and g.get('status') == 'PASS' and g.get('commit') == COMMIT
                and g.get('schema') == 'nd36c2-smoke-gate-v1', text))
    bad = ts.fake_results(t / 'smoke_bad', replies=[''])
    recs = t / 'rec_bad'
    code, text = ts.call(sg, ['gate', '--results', str(bad), '--commit', COMMIT, '--records', str(recs),
                              '--expect-prompts', '1', '--item', 's01'])
    out.append(('reused gate: an empty reply FAILs, no SMOKE_GATE.json', code == 1 and not (recs / 'SMOKE_GATE.json').exists()
                and (recs / 'SMOKE_GATE_FAIL.json').is_file(), text))
    return out


def main():
    with tempfile.TemporaryDirectory(prefix='c20_plan_', ignore_cleanup_errors=True) as t:
        out = plan_checks(Path(t)) + smoke_checks(Path(t))
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % str(detail)[-400:]))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
