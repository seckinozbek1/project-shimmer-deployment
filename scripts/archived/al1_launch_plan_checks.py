"""Fixture checks of tools/al1_launch_plan.py: the deal, the argument check and the staged-folder check, with no
machine, no network and no real staged folder. Each check also runs with its guard neutralised and must then fail.

    py -3.12 -X utf8 tools/al1_launch_plan_checks.py
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al1_launch_plan as P  # noqa: E402


def argv_for(machine):
    e = P.expected(machine)
    argv = ['--commit', e['commit'], '--pin', P.PIN[0], '--install-lock', P.LOCK[0], '--staged', 'X/al1_staged_r2',
            '--items', ','.join(e['items']), '--purpose', e['purpose'], '--types', P.TYPES,
            '--hold-minutes', '%g' % e['hold'], '--run-minutes', '%g' % e['run'], '--item-minutes', '%g' % e['item'],
            '--out', e['out']]
    if e['kind'] == 'system':
        argv += ['--arms', 'B3,B1', '--b1-passes', P.PASSES[0]]
    else:
        argv += ['--arms', 'B3', '--component', P.REASON]
    return argv


def check_deal():
    hands = P.layout()
    sizes = [len(hands[m]) for m in range(1, 7)]
    assert sizes == [12, 12, 12, 11, 24, 23], sizes
    system = hands[1] + hands[2] + hands[3] + hands[4]
    assert sorted(system) == P.TABLES and len(set(system)) == 47
    assert sorted(hands[5] + hands[6]) == P.TABLES and len(set(hands[5] + hands[6])) == 47
    assert hands[1][:3] == ['al1_001', 'al1_005', 'al1_009'] and hands[4][-1] == 'al1_044'
    assert hands[5][:2] == ['al1_001', 'al1_003'] and hands[6][:2] == ['al1_002', 'al1_004']
    holds = sum(h for _k, h in P.MACHINES.values())
    assert holds == 630, holds
    guard = holds / 60 * P.RATE * 1.3
    assert abs(guard - 17.6085) < 1e-3, guard


def check_args():
    parser = P.run_parser()
    for m in range(1, 7):
        assert P.args_problem(m, parser.parse_args(argv_for(m))) is None, m
    wrong = [
        (1, lambda a: a.__setitem__(a.index('--items') + 1, ','.join(P.expected(2)['items']))),
        (4, lambda a: a.__setitem__(a.index('--hold-minutes') + 1, '105')),
        (5, lambda a: a.__setitem__(a.index('--component') + 1, 'other')),
        (2, lambda a: a.extend(['--component', P.REASON])),
        (6, lambda a: a.__setitem__(a.index('--commit') + 1, P.SYSTEM_COMMIT)),
        (3, lambda a: a.__setitem__(a.index('--arms') + 1, 'B3')),
        (1, lambda a: a.extend(['--keep-warm'])),
    ]
    for m, change in wrong:
        a = argv_for(m)
        change(a)
        assert P.args_problem(m, parser.parse_args(a)) is not None, (m, a)


def make_staged(root, tables):
    listing = {}
    for t in tables:
        for rel, body in (('b1/items.json', b'{}'), ('workload/_review_targets.json', b'{"targets": []}')):
            path = os.path.join(root, t, *rel.split('/'))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            data = (t + rel).encode() + body
            open(path, 'wb').write(data)
            listing[t + '/' + rel] = hashlib.sha256(data).hexdigest()
    raw = json.dumps(listing, indent=1, sort_keys=True).encode()
    open(os.path.join(root, 'staged_digests.json'), 'wb').write(raw)
    return hashlib.sha256(raw).hexdigest(), len(listing)


def check_staged():
    tables = ['al1_001', 'al1_002', 'al1_003']
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, 'al1_staged_r2')
        digest, files = make_staged(root, tables)
        assert P.staged_problem(root, digest, tables, files) is None
        assert P.staged_problem(root, '0' * 64, tables, files) is not None
        assert P.staged_problem(root, digest, tables + ['al1_004'], files) is not None
        target = os.path.join(root, 'al1_002', 'b1', 'items.json')
        keep = open(target, 'rb').read()
        open(target, 'wb').write(keep + b' ')
        assert P.staged_problem(root, digest, tables, files) is not None
        open(target, 'wb').write(keep)
        extra = os.path.join(root, 'al1_003', 'workload', 'extra.md')
        open(extra, 'wb').write(b'x')
        assert P.staged_problem(root, digest, tables, files) is not None
        os.remove(extra)
        shutil.rmtree(os.path.join(root, 'al1_003'))
        assert P.staged_problem(root, digest, tables, files) is not None


def neutralised(check, name, value):
    """The check must fail when one guard of the module is replaced."""
    saved = getattr(P, name)
    setattr(P, name, value)
    try:
        check()
    except AssertionError:
        return True
    finally:
        setattr(P, name, saved)
    return False


def main():
    results = []
    for check in (check_deal, check_args, check_staged):
        check()
        results.append(check.__name__)
        print('PASS', check.__name__)
    guards = [
        (check_deal, 'deal', lambda ids, n: [list(ids[k * len(ids) // n:(k + 1) * len(ids) // n]) for k in range(n)]),
        (check_args, 'args_problem', lambda machine, ns: None),
        (check_staged, 'staged_problem', lambda *a, **k: None),
    ]
    for check, name, value in guards:
        assert neutralised(check, name, value), 'neutralised %s did not fail %s' % (name, check.__name__)
        print('neutralised %s fails %s; restored passes' % (name, check.__name__))
        check()
    print('all checks ran clean')
    return 0


if __name__ == '__main__':
    sys.exit(main())
