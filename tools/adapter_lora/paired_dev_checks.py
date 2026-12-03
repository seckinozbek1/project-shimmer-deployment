"""Fixture checks of paired_dev.py on hand-made rows. Standard library only.

    py -3.12 -X utf8 tools/adapter_lora/paired_dev_checks.py

Known answers: fixture 1 (3 articles, 6 statements): accuracy (a) 3/6, (L) 5/6, difference +0.3333; macro-F1 (a)
(0.6667 + 0.5) / 2 = 0.5833, (L) (0.8 + 1.0) / 2 = 0.9, difference +0.3167. Fixture 2 (2 articles, 8 statements):
every article gains exactly 2 of 4 under (L) while the articles differ in level, so a paired resample gives the
accuracy difference +0.5 in every draw (interval [0.5, 0.5]) and an unpaired one does not. A mismatched id set
and a mismatched gold are refused (exit 2 on the command line). Then each guard is neutralised in turn, the
checks must fail, the guard is restored and the checks must pass again.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paired_dev  # noqa: E402


def row(i, gold, label):
    """A judged row as score_dev writes it; label None = abstained, empty, unreadable or failed."""
    return dict(item_id=i, gold=gold, label=label, decided=label is not None, source='semtab')


S, R = 'supports', 'refutes'
F1_A = [row('s1', S, S), row('s2', R, S), row('s3', S, S), row('s4', R, None), row('s5', S, None), row('s6', R, R)]
F1_L = [row('s1', S, S), row('s2', R, R), row('s3', S, S), row('s4', R, R), row('s5', S, None), row('s6', R, R)]
TABLES = {'s1': 'aaaaaaaaaaaa', 's2': 'aaaaaaaaaaaa', 's3': 'bbbbbbbbbbbb', 's4': 'bbbbbbbbbbbb',
          's5': 'cccccccccccc', 's6': 'cccccccccccc'}
F1_EVAL = [dict(item_id=i, user='# D-%s\n' % t, unit='art-' + t[0]) for i, t in TABLES.items()]
F1_MAP = {'aaaaaaaaaaaa': 'art-a', 'bbbbbbbbbbbb': 'art-b', 's5': 'art-c', 's6': 'art-c'}   # table and statement ids
G = [S, R, S, R]
F2_A = ([row('x%d' % k, G[k], l) for k, l in enumerate([S, R, None, S])]
        + [row('y%d' % k, G[k], None) for k in range(4)])
F2_L = ([row('x%d' % k, G[k], G[k]) for k in range(4)]
        + [row('y%d' % k, G[k], l) for k, l in enumerate([S, R, None, None])])
F2_ART = {'x%d' % k: 'X' for k in range(4)} | {'y%d' % k: 'Y' for k in range(4)}


def by_id(rows):
    return {r['item_id']: r for r in rows}


def refused(fn):
    try:
        fn()
    except paired_dev.Refused:
        return True
    except Exception:
        return False
    return False


def run_checks():
    fails = []
    a, l = by_id(F1_A), by_id(F1_L)
    art = paired_dev.article_map(sorted(a), articles=F1_MAP, eval_rows=F1_EVAL)
    if art != paired_dev.article_map(sorted(a), from_eval=F1_EVAL):
        fails.append('article map from table ids differs from field unit')
    res = paired_dev.paired(a, l, art, seed=20261202, resamples=2000)
    d = res['difference_l_minus_a']
    want = dict(statements=6, articles=3)
    if {k: res[k] for k in want} != want:
        fails.append('counts %r' % ({k: res[k] for k in want},))
    if (res['arm_a']['accuracy'], res['arm_l']['accuracy'], res['arm_a']['correct'], res['arm_l']['correct']) != (0.5, 0.8333, 3, 5):
        fails.append('arm accuracy %r %r' % (res['arm_a'], res['arm_l']))
    if (res['arm_a']['macro_f1'], res['arm_l']['macro_f1']) != (0.5833, 0.9):
        fails.append('arm macro-F1 %r %r' % (res['arm_a']['macro_f1'], res['arm_l']['macro_f1']))
    if (res['arm_a']['coverage'], res['arm_l']['coverage']) != (0.6667, 0.8333):
        fails.append('coverage')
    if (d['accuracy'], d['macro_f1']) != (0.3333, 0.3167):
        fails.append('difference %r %r' % (d['accuracy'], d['macro_f1']))
    if not (d['accuracy_ci95'][0] <= d['accuracy'] <= d['accuracy_ci95'][1]):
        fails.append('accuracy interval misses the point')
    if res != paired_dev.paired(a, l, art, seed=20261202, resamples=2000):
        fails.append('not reproducible under one seed')
    r2 = paired_dev.paired(by_id(F2_A), by_id(F2_L), F2_ART, seed=20261202, resamples=2000)
    if r2['difference_l_minus_a']['accuracy'] != 0.5 or r2['difference_l_minus_a']['accuracy_ci95'] != [0.5, 0.5]:
        fails.append('paired resample: %r' % (r2['difference_l_minus_a'],))
    short = {k: v for k, v in l.items() if k != 's6'}
    if not refused(lambda: paired_dev.paired(a, short, art, resamples=10)):
        fails.append('mismatched id set not refused')
    extra = dict(l, s7=row('s7', S, S))
    if not refused(lambda: paired_dev.paired(a, extra, dict(art, s7='art-c'), resamples=10)):
        fails.append('extra id in (L) not refused')
    regold = dict(l, s1=row('s1', R, S))
    if not refused(lambda: paired_dev.paired(a, regold, art, resamples=10)):
        fails.append('mismatched gold not refused')
    if not refused(lambda: paired_dev.article_map(sorted(a), articles={'s1': 'art-a'})):
        fails.append('statement without article not refused')
    return fails


def cli_checks():
    fails = []
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / 'a.json').write_text(json.dumps(dict(summary={}, items=F1_A)), encoding='utf-8')
        (t / 'l.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in F1_L), encoding='utf-8')
        (t / 'short.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in F1_L[:-1]), encoding='utf-8')
        (t / 'eval.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in F1_EVAL), encoding='utf-8')
        base = [sys.executable, '-X', 'utf8', str(HERE / 'paired_dev.py'), '--articles-from-eval', str(t / 'eval.jsonl'),
                '--resamples', '500']
        p = subprocess.run(base + ['--arm-a', str(t / 'a.json'), '--arm-l', str(t / 'l.jsonl'), '--out', str(t / 'o.json')],
                           capture_output=True, text=True)
        if p.returncode != 0 or not (t / 'o.json').exists():
            fails.append('command line run failed: %s' % p.stdout[-300:] + p.stderr[-300:])
        else:
            o = json.loads((t / 'o.json').read_text(encoding='utf-8'))
            if (o['difference_l_minus_a']['accuracy'], o['difference_l_minus_a']['macro_f1'], o['articles']) != (0.3333, 0.3167, 3):
                fails.append('command line figures')
        p = subprocess.run(base + ['--arm-a', str(t / 'a.json'), '--arm-l', str(t / 'short.jsonl'), '--out', str(t / 'o2.json')],
                           capture_output=True, text=True)
        if p.returncode != 2 or (t / 'o2.json').exists():
            fails.append('command line mismatch not refused (exit %d)' % p.returncode)
    return fails


def independent_pick(pick, keys, rng):
    return paired_dev.draw(keys, rng)


def no_check(a, l):
    return None


def main():
    first = run_checks() + cli_checks()
    print('checks: %s' % ('PASS' if not first else 'FAIL %r' % first))
    ok = not first
    for name, fake in (('same_ids', no_check), ('l_pick', independent_pick)):
        real = getattr(paired_dev, name)
        setattr(paired_dev, name, fake)
        broken = run_checks()
        setattr(paired_dev, name, real)
        again = run_checks()
        print('neutralised %s: %s; restored: %s' % (name, 'FAIL (as required)' if broken else 'PASS (should fail)',
                                                    'PASS' if not again else 'FAIL %r' % again))
        ok = ok and bool(broken) and not again
    print('RESULT: %s' % ('PASS' if ok else 'FAIL'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
