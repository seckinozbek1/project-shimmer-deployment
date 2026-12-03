"""Fixture checks of tools/al1_b1j1_launch_plan.py (D-1222): the deal and timing, the argument check, the hand-back
folder check, the money rule and the launch wrapper, with no machine, no network, no ledger and no real staged
folder. Each guarded check also runs with its guard neutralised and must then fail.

    py -3.12 -X utf8 tools/al1_b1j1_launch_plan_checks.py
"""
import hashlib
import json
import os
import sys
import tempfile
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al1_b1j1_launch_plan as P  # noqa: E402

EACH = 0.1505   # the guard's overrun a machine at 1.29 USD an hour (PLAN_750 section 1)


def check_deal():
    hands = P.deal(P.TABLES, P.MACHINES)
    assert [len(h) for h in hands] == [24, 23], [len(h) for h in hands]
    assert sorted(hands[0] + hands[1]) == P.TABLES and len(set(hands[0] + hands[1])) == 47
    assert hands[0][:3] == ['al1_001', 'al1_003', 'al1_005'] and hands[1][-1] == 'al1_046', hands
    e1, e2 = P.expected(1), P.expected(2)
    assert (e1['hold'], e1['run'], e2['hold'], e2['run'], e1['item']) == (115, 105, 115, 105, 15), (e1, e2)
    assert abs(e1['cap'] - 4.821375) < 1e-9 and abs(e1['cap'] + e2['cap'] - 9.64275) < 1e-9, e1['cap']
    assert round(115 * 0.0419, 2) == 4.82 and round(2 * 115 * 0.0419, 2) == 9.64
    assert abs(e1['expected_minutes'] - 104.5) < 1e-9 and abs(e2['expected_minutes'] - 6050 / 60) < 1e-9
    assert round(e1['expected_usd'] + e2['expected_usd'], 2) == 4.41, e1['expected_usd'] + e2['expected_usd']
    assert e1['longest_follow_minutes'] == 153 and e1['deadline_minutes'] > 214, e1
    # the diagnosis's 3- and 4-machine options: 16, 16, 15 tables 90, 90, 85; 12 and 11 tables 75 and 70
    assert [P.hold_minutes(n) for n in (16, 15, 12, 11)] == [90, 85, 75, 70], [P.hold_minutes(n) for n in (16, 15, 12, 11)]


def check_args():
    parser = P.run_parser()
    for m in (1, 2):
        ns = parser.parse_args(P.argv(m))
        assert P.args_problem(m, ns) is None, m
        assert ns.component == 'AL1 route A B1-only J1 pass (D-1222)' and ns.arms == 'B1'
    wrong = [
        (1, '--items', ','.join(P.expected(2)['items'])), (2, '--hold-minutes', '105'), (1, '--arms', 'B3,B1'),
        (2, '--component', 'other'), (1, '--commit', '41792ec7bead77e006730a0bf7596cf5cbfb720c'),
        (1, '--b1-passes', 'external/s05/NEW_ST_BIG/passes_b1.json'), (2, '--item-minutes', '40'),
        (1, '--purpose', 'al1-sys-m1'), (2, '--run-minutes', '115'),
    ]
    for m, flag, value in wrong:
        a = P.argv(m)
        a[a.index(flag) + 1] = value
        assert P.args_problem(m, parser.parse_args(a)) is not None, (m, flag)
    assert P.args_problem(1, parser.parse_args(P.argv(1) + ['--keep-warm'])) is not None


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prompt(t, k, group, user):
    return {'agent': 'PRACTICE_AUDITOR', 'backend': 'local_auditor', 'benchmark': 'scitab', 'checkpoint': 'base',
            'document_id': 'd' + t, 'form': 'b1', 'group': group, 'item_id': '%s-%d' % (t, k), 'max_new_tokens': 512,
            'rule_id': 'R%d' % k, 'user_sha256': sha(user.encode())}


def make_pair(root, tables, items_per=2, mutate=None):
    """An old (al1_staged_r2) and a new (al1_staged_b1j1) fixture folder; returns (old, new, new digests sha)."""
    old_dir, new_dir = os.path.join(root, 'old'), os.path.join(root, 'new')
    old_l, new_l = {}, {}
    for t in tables:
        items = {'items': [{'document_id': 'd' + t, 'item_id': '%s-%d' % (t, k)} for k in range(items_per)]}
        old_p = {'b1_prompt_sha256': P.B1_PROMPT_SHA256, 'prompts': [prompt(t, k, g, 'U%d' % k) for k in range(items_per)
                                                                       for g in ('phi', 'qwen_tuned')]}
        new_p = {'b1_prompt_sha256': P.B1_PROMPT_SHA256, 'config_sha256': P.CONFIG_SHA256,
                 'config': {'models': [{'group': g, 'model_id': P.MODEL_ID} for g in P.GROUPS]},
                 'prompts': [prompt(t, k, g, 'U%d' % k if g == 'judge_reason' else 'D%d' % k)
                             for k in range(items_per) for g in P.GROUPS]}
        new_p['prompt_count'] = len(new_p['prompts'])
        if mutate:
            mutate(t, new_p)
        common = {'workload/_review_targets.json': b'{"targets": ["x.md"]}', 'b1/items.json': json.dumps(items).encode()}
        for folder, listing, replay in ((old_dir, old_l, old_p), (new_dir, new_l, new_p)):
            for rel, data in list(common.items()) + [('b1/replay_prompts.json', json.dumps(replay).encode())]:
                path = os.path.join(folder, t, *rel.split('/'))
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, 'wb').write(data)
                listing[t + '/' + rel] = sha(data)
    raws = []
    for folder, listing in ((old_dir, old_l), (new_dir, new_l)):
        raw = json.dumps(listing, indent=1, sort_keys=True).encode()
        open(os.path.join(folder, 'staged_digests.json'), 'wb').write(raw)
        raws.append(sha(raw))
    return old_dir, new_dir, raws[0], raws[1], len(new_l)


def staged_with(mutate=None, after=None, items_per=2):
    tables = ['al1_001', 'al1_002']
    with tempfile.TemporaryDirectory() as tmp:
        old, new, old_sha, new_sha, files = make_pair(tmp, tables, items_per, mutate)
        if after:
            after(old, new)
        return P.staged_problem(new, new_sha, old, old_sha, tables, files, items_per * 2, items_per * 4)


def check_staged():
    problem, counts = staged_with()
    assert problem is None and counts == dict(files=6, bundles=2, items=4, prompts=8), (problem, counts)
    bad = [
        lambda t, v: v.update(config_sha256='3a07d01a' + '0' * 56),
        lambda t, v: v['config']['models'][0].update(model_id='unsloth/Phi-3.5-mini-instruct-bnb-4bit'),
        lambda t, v: v['prompts'][0].update(form='document'),
        lambda t, v: v['prompts'][1].update(user_sha256='0' * 64),
        lambda t, v: v.update(b1_prompt_sha256='dc0ad931' + '0' * 56),
        lambda t, v: v['prompts'].pop(),
    ]
    for change in bad:
        problem, _ = staged_with(change)
        assert problem is not None, change
    problem, _ = staged_with(after=lambda o, n: open(os.path.join(n, 'al1_002', 'b1', 'items.json'), 'ab').write(b' '))
    assert problem is not None
    problem, _ = staged_with(after=lambda o, n: open(os.path.join(n, 'al1_001', 'b1', 'extra.json'), 'wb').write(b'{}'))
    assert problem is not None


def reading(spend, running=(), caps=0.0):
    return (spend, list(running), caps, 750.0)


def check_money():
    run = lambda *a, **k: P.money(*a, each=EACH, **k)  # noqa: E731
    att4 = ['negatt4-smoke', 'negatt4-h01']
    status, line, _ = run(reading(690), ['cd-x'], None)
    assert status == 'wait' and 'attempt 4' in line, line
    status, line, _ = run(reading(690, [{'purpose': 'negatt4-h07'}], 3.0), att4, None)
    assert status == 'wait' and 'still running' in line, line
    # attempt 4 closed at 700: ContraDoc's rule (a) admits 4 machines (700 + 4 x 3.77325 + 4 x 0.1505 + 8.09 =
    # 723.79); AL1 on top: 700 + 15.093 + 9.64275 + 6 x 0.1505 + 8.09 = 733.72875: fits.
    status, line, f = run(reading(700), att4, None)
    assert status == 'fits' and f['cd_reserved_machines'] == 4 and abs(f['total'] - 733.72875) < 1e-6, (line, f)
    # at 720: ContraDoc keeps 4 (743.79); AL1 on top 753.73: no fit, gap 3.73 printed for Seckin.
    status, line, f = run(reading(720), att4, None)
    assert status == 'no-fit' and f['cd_reserved_machines'] == 4 and 'over the 750 limit' in line, (line, f)
    assert abs(f['gap'] - 3.72875) < 1e-6, f['gap']
    # at 730: ContraDoc gets 2 (745.94); AL1 on top 755.88: no fit, gap 5.88.
    status, line, f = run(reading(730), att4, None)
    assert status == 'no-fit' and f['cd_reserved_machines'] == 2 and abs(f['gap'] - 5.88125) < 1e-6, (line, f)
    # at 740: ContraDoc gets none (its own rule (a) fails for 2); AL1 alone 758.03: no fit.
    status, line, f = run(reading(740), att4, None)
    assert status == 'no-fit' and f['cd_reserved_machines'] == 0, (line, f)
    # ContraDoc fixed at N 20 with its two machines running at their caps: nothing more reserved.
    status, line, f = run(reading(705, [{'purpose': 'cd-fresh-m1'}, {'purpose': 'cd-fresh-m2'}], 7.5465), att4, 'N 20\n')
    assert status == 'fits' and f['cd_reserved_machines'] == 0 and f['cd_running'] == 2, (line, f)
    status, line, _ = run(reading(705, [{'purpose': 'cd-fresh-m1'}], 3.77), att4 + ['cd-fresh-m1'], None)
    assert status == 'wait' and 'ContraDoc' in line, line
    status, line, _ = run(reading(705), att4, 'N 3\n')
    assert status == 'wait', line


def check_launch():
    calls = []

    def runner(cmd, **kw):
        calls.append(cmd)
        return types.SimpleNamespace(returncode=0)
    with tempfile.TemporaryDirectory() as tmp:
        code = P.command_launch(2, tmp, 'X/al1_staged_b1j1', runner=runner, dry=lambda m, s: 0)
        exit_line = open(os.path.join(tmp, 'exit.txt'), encoding='utf-8').read()
        code_fail = P.command_launch(1, tmp, 'X/al1_staged_b1j1', runner=runner, dry=lambda m, s: 2)
    assert code == 0 and exit_line.startswith('m2 exit 0 '), exit_line
    assert code_fail == 2 and len(calls) == 1, calls
    cmd = calls[0]
    assert cmd[cmd.index('run') + 1:] == P.argv(2, 'X/al1_staged_b1j1'), cmd
    assert cmd[cmd.index('--component') + 1] == P.COMPONENT


CHECKS = [check_deal, check_args, check_staged, check_money, check_launch]
NEUTRALISE = [(check_args, 'args'), (check_staged, 'staged'), (check_money, 'money')]


def main():
    for check in CHECKS:
        check()
        print('PASS %s' % check.__name__)
    saved = P.deal
    P.deal = lambda ids, n: [list(ids[k * len(ids) // n:(k + 1) * len(ids) // n]) for k in range(n)]
    try:
        check_deal()
        failed = False
    except AssertionError:
        failed = True
    finally:
        P.deal = saved
    assert failed, 'a block deal did not fail check_deal'
    check_deal()
    print('a block deal fails check_deal; restored passes')
    for check, guard in NEUTRALISE:
        P.GUARDS[guard] = False
        try:
            check()
            failed = False
        except AssertionError:
            failed = True
        finally:
            P.GUARDS[guard] = True
        assert failed, 'neutralised %s did not fail %s' % (guard, check.__name__)
        check()
        print('neutralised %s fails %s; restored passes' % (guard, check.__name__))
    print('all %d checks ran clean' % len(CHECKS))
    return 0


if __name__ == '__main__':
    sys.exit(main())
