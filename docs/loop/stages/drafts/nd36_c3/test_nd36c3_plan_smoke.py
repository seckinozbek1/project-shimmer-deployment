"""Fixture proof of nd36c3_plan.py (sizing and money) and nd36c3_smoke.py (the rule 32 gate). Invented data only.

Plan: the 26 prompts add up on every slot layout; no light item over 3 prompts; every machine's reaper end covers its
ceiling wall; every cap is hold x 0.0419; wave 1 holds at most 3 machines and wave 2 starts 1 minute later (rule 27);
the causal validation's held slot starts at its free time; with the hold the wall time is longer than without; the
plan fits the room at spend 733 and ceiling 755 and does NOT fit at spend 748; the 4-machine layout (D-1232) and the
3-machine layout also add up; the measured C1 times reproduce (p 328, 447, 271 s) and the design p is 560 s.

Smoke gate: a fixture results folder (run_results.json, saved model replies of REPLIES-A shape: advice replies with
state and proposals, audit calls with no saved text) passes and writes SMOKE_GATE.json; an empty reply, an unreadable
reply, a reply with no `state`, a failed backend, an item with exit 1, an item whose integrity failed, no advice
reply, fewer advice replies than the prompts, a second write: each is refused or FAILs with no SMOKE_GATE.json (a
FAIL writes SMOKE_GATE_FAIL.json); neutralised: with the unreadable count not enforced an unreadable reply passes.

    py -3.12 -X utf8 test_nd36c3_plan_smoke.py
"""
import importlib.util
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import nd36c3_plan as pl  # noqa: E402

GOOD = json.dumps({'state': {'x': 1}, 'proposals': [{'id': 'p', 'rationale': 'r'}], 'strategy': 's'})
COMMIT = 'ab' * 20


def fake_results(root, n_advice=2, replies=None, exit_code=0, integrity=True, item='s01', n_audit=6):
    """A smoke light item's results folder: `replies` overrides the advice replies' texts ('' empty, None no text)."""
    root = Path(root)
    (root).mkdir(parents=True)
    (root / 'run_results.json').write_text(json.dumps(
        [{'arm': 'B1', 'item': item, 'exit_code': exit_code, 'integrity_passed': integrity, 'reasons': [], 'seconds': 1.0}]),
        encoding='utf-8')
    d = root / 'evidence' / item / 'B1' / 'b1' / 'ndev36' / 'audit' / 'model_replies'
    d.mkdir(parents=True)
    texts = replies if replies is not None else [GOOD] * n_advice
    for k, text in enumerate(texts):
        rec = {'backend_ok': text is not None, 'decoding': {'max_new_tokens': 6144}, 'payload': {'form': 'rendered_prompt'},
               'reply': {'length_bytes': len(text or ''), 'sha256': 'x', 'text': text}}
        (d / ('%06d_a.json' % k)).write_text(json.dumps(rec), encoding='utf-8')
    for k in range(n_audit):                                  # audit calls: the record holds no reply text
        (d / ('%06d_z.json' % (100 + k))).write_text(json.dumps({'backend_ok': True, 'reply': None, 'decoding': {}}),
                                                     encoding='utf-8')
    return root


def load(name, text=None):
    path = HERE / name
    spec = importlib.util.spec_from_file_location(name[:-3] + '_fx%d' % id(text), path)
    m = importlib.util.module_from_spec(spec)
    if text is None:
        spec.loader.exec_module(m)
    else:
        m.__file__ = str(path)
        exec(compile(text, str(path), 'exec'), m.__dict__)
    return m


def call(mod, argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = mod.main(argv)
    return code, buf.getvalue()


def plan_checks():
    out = []
    pm = pl.p_measured()
    out.append(('C1 measured times reproduce: p 328, 447, 271 s; design 560 s; ceiling 728 s',
                [round(pm[m]) for m in ('m1', 'm2', 'm3')] == [328, 447, 271] and pl.P_DESIGN == 560 and pl.P_HI == 728, pm))
    ok, why = True, []
    for machines, hold, mins in ((5, 1, 40), (5, 0, 0), (4, 0, 0), (4, 1, 40), (3, 0, 0), (5, 2, 40)):
        pn = pl.build_plan(machines=machines, causal_hold=hold, causal_minutes=mins)
        rows = list(pn['machines'].values())
        good = (sum(r['prompts'] for r in rows) == 26 and sum(pn['sizes']) == 26 and max(pn['sizes']) <= 3
                and len(pn['machines']) <= machines
                and all(r['reaper_end'] >= r['wall_hi'] and r['cap'] == round(r['hold'] * 0.0419, 3) for r in rows)
                and sum(1 for r in rows if r['wave'] == 1) <= 3
                and all(r['start'] == (0.0 if r['wave'] == 1 else 1.0) or r['late'] for r in rows)
                and pn['money_wave']['fits'])
        ok = ok and good
        why.append((machines, hold, [r['prompts'] for r in rows], round(pn['last_finish_hi_min'])))
    out.append(('26 prompts add up on 5/4/3 machines with and without the causal hold; items at most 3; reaper end covers '
                'the ceiling wall; caps = hold x 0.0419; wave 1 at most 3 machines; the plan fits', ok, why))
    a, b = pl.build_plan(causal_hold=0), pl.build_plan(causal_hold=1, causal_minutes=40)
    out.append(('the causal hold of one slot for 40 minutes makes the last finish later than with no hold, never earlier',
                b['last_finish_min'] >= a['last_finish_min'], (a['last_finish_min'], b['last_finish_min'])))
    five = pl.build_plan()
    late = [r for r in five['machines'].values() if r['late']]
    out.append(('5 machines, hold 1: m1 to m3 wave 1 at 0, m4 wave 2 at +1 minute, m5 late at +40',
                [r['machine'] for r in late] == ['m5'] and five['machines']['m5']['start'] == 40.0
                and five['machines']['m4']['start'] == 1.0 and five['machines']['m4']['wave'] == 2, json.dumps(
                    {k: (v['start'], v['wave'], v['late']) for k, v in five['machines'].items()})))
    m = five['money_wave']
    out.append(('money at spend 733, ceiling 755: room 13.4 = 755 - 733 - 7.6 - 1; peak caps + reserves fit; expected under worst under caps',
                m['room_usd'] == 13.4 and m['fits'] and m['expected_spend_usd'] < m['worst_spend_usd'] < m['running_caps_peak_usd'] * 1.2
                and m['peak_plus_reserves_usd'] <= m['room_usd'], json.dumps(m)[:300]))
    over = pl.build_plan(spend=748.0)
    out.append(('at spend 748 the plan does not fit the room (the specs refuse it)', not over['money_wave']['fits'],
                over['money_wave']['room_usd']))
    old = pl.build_plan(spend=733.0, ceiling=750.0)
    out.append(('at the old ceiling 750 the room is 8.4 and the 5-machine caps still show their own verdict',
                old['money_wave']['room_usd'] == 8.4, old['money_wave']['fits']))
    out.append(('the smoke item: 2 prompts in one item on one machine with its own hold and cap that fits',
                five['smoke']['prompts'] == 2 and five['smoke']['item_sizes'] == [2] and five['money_smoke']['fits'],
                json.dumps(five['smoke'])[:200]))
    out.append(('items_of: 7 -> 2,2,3; 6 -> 3,3; 5 -> 2,3; 4 -> 2,2; 1 -> 1', [pl.items_of(n) for n in (7, 6, 5, 4, 1)] ==
                [[2, 2, 3], [3, 3], [2, 3], [2, 2], [1]], ''))
    return out


def smoke_checks(t):
    out = []
    t = Path(t)
    sm = load('nd36c3_smoke.py')

    def gate(label_dir, **kw):
        recs = t / ('rec_' + label_dir.name)
        argv = ['gate', '--results', str(label_dir), '--commit', COMMIT, '--records', str(recs),
                '--expect-prompts', str(kw.get('expect', 2))]
        code, text = call(sm, argv)
        return code, text, recs

    code, text, recs = gate(fake_results(t / 'good'))
    g = json.loads((recs / 'SMOKE_GATE.json').read_text(encoding='utf-8')) if (recs / 'SMOKE_GATE.json').is_file() else {}
    out.append(('a clean smoke passes: SMOKE_GATE.json with the commit, counts only (6 audit calls without text counted)',
                code == 0 and g.get('status') == 'PASS' and g.get('commit') == COMMIT and g.get('calls_without_saved_text') == 6
                and g['counts_all']['empty'] == 0 and 'fx' not in json.dumps(g), text))
    code2, text2, _ = gate(t / 'good')
    out.append(('a second write is refused (nothing overwritten)', code2 == 2 and 'exists already' in text2, text2))
    for label, kwargs, key in (('an empty advice reply FAILs (empty 1)', dict(replies=[GOOD, '']), 'empty'),
                               ('a reply with no JSON object FAILs (unreadable 1)', dict(replies=[GOOD, 'no json here']), 'unreadable'),
                               ('a broken JSON object FAILs (unreadable)', dict(replies=[GOOD, '{"state": 1, "proposals": [']), 'unreadable'),
                               ('a failed backend reply FAILs (empty)', dict(replies=[GOOD, None]), 'empty'),
                               ('an advice reply with an empty state FAILs (missing_field)',
                                dict(replies=[GOOD, json.dumps({'state': '', 'proposals': [1]})]), 'missing_field')):
        d = fake_results(t / ('bad_' + key + str(len(list(t.glob('bad_*'))))), **kwargs)
        code, text, recs = gate(d)
        out.append((label, code == 1 and 'FAIL' in text and not (recs / 'SMOKE_GATE.json').exists()
                    and (recs / 'SMOKE_GATE_FAIL.json').is_file(), text))
    for label, kwargs, needle in (('an item with exit code 1 refused', dict(exit_code=1), 'exit 0 with integrity'),
                                  ('an item whose integrity failed refused', dict(integrity=False), 'exit 0 with integrity'),
                                  ('another item than the smoke item refused', dict(item='c01'), 'exit 0 with integrity'),
                                  ('no advice reply refused', dict(replies=['{"other": 1}', '{"other": 2}']), 'fewer advice'),
                                  ('one advice reply for 2 prompts refused', dict(n_advice=1), 'fewer advice')):
        d = fake_results(t / ('ref%d' % len(list(t.glob('ref*')))), **kwargs)
        code, text, recs = gate(d)
        out.append((label, code == 2 and needle in text and not (recs / 'SMOKE_GATE.json').exists(), text))
    src = (HERE / 'nd36c3_smoke.py').read_text(encoding='utf-8')
    neutral = src.replace("    over = {**{k: v for k, v in first['over'].items()}, **{'advice_' + k: v for k, v in second['over'].items()}}",
                          "    over = {}")
    d = fake_results(t / 'neutral', replies=[GOOD, 'no json here'])
    nm = load('nd36c3_smoke.py', neutral)
    code, text = call(nm, ['gate', '--results', str(d), '--commit', COMMIT, '--records', str(t / 'rec_neutral'), '--expect-prompts', '2'])
    out.append(('neutralised: with the over-limit check removed an unreadable reply passes (so the check is what stops it)',
                neutral != src and code == 0, text))
    return out


def main():
    out = plan_checks()
    with tempfile.TemporaryDirectory(prefix='nd36c3_smoke_', ignore_cleanup_errors=True) as t:
        out += smoke_checks(t)
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % str(detail)[-400:]))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
