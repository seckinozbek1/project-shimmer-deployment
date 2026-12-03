"""Attempt 4 confirmation on 20 items: the paired differences of Shimmer C2 (QS composed with the stored B1) against the
stored attempt 4 QS, on the same 20 items, with a paired bootstrap 95 percent interval (pass line,
NEGATT4_CONFIRM20_PASS_LINE_20261203.md: 10,000 resamples, seed 20261203). Indicator only: n is 20. Lead helper, 3 Dec
2026; role S runs it after the two nat4_rows.py score runs (the C2 manifest and the stored manifest of c20_compose.py)
exited 0. Counts and figures only.

The scorer's own figure functions are used, unchanged, through nat4_rows.py's pinned code tree (87541262) and
nat2_score.py (7a72817d): per item, score_neg_advisor.item_parts on the composed QS reply as nat4_rows scored it (the
work folder's QS/local_answers.json, step off, given = the reply), then the paired statistic score_neg_advisor._paired
of nat2_score.fn_of(M) and the scorer's BCa (score_neg_advisor.sn.bca) with the pass line's resamples and seed, exactly
as nat4_rows.gaps_between does for QSR minus QS but with these two values. Budgeted accuracy (rule 21, BA = C / (N -
min(A, 0.05 N)) per measure) is read from each run's rows file through budgeted_score.outcome_from_reason and
budgeted_accuracy, per item, with the same paired BCa.

Checks before any figure (exit 2, nothing written): both SCORE files and rows files and both work QS answers files at
the SHA-256s given; both runs on the same 20 items (the id digest); the B1, QSR and cloud figures of the two runs equal
(they read the same stored answers); for each run, the pooled QS figure recomputed here equals that run's printed QS
figure (M1, M4, M10), so the parts are the scorer's own.

    py -3.12 -X utf8 c20_paired.py --code BOUND_TREE --nat4-rows NAT4_ROWS --set SET20 --expect-ids-sha256 H
        --c2-work W_C2 --c2-score SCORE_C2.json --c2-rows ROWS_C2.jsonl --stored-work W_ST --stored-score SCORE_STORED.json
        --stored-rows ROWS_STORED.jsonl --expect HEX ... (8 digests in that order: c2 score, c2 rows, c2 QS answers,
        stored score, stored rows, stored QS answers, then nat4_rows.py and nat2_score.py) --out PAIRED.json
        [--resamples 10000] [--seed 20261203]
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

NAT4_ROWS_SHA = '11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1'
NAT2_SHA = '7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d'
MEASURES = ('M1', 'M4', 'M10')
OTHER_ARMS = ('B1', 'QSR', 'cloud')
RESAMPLES, SEED, ALPHA = 10000, 20261203, 0.05
LABEL = ('confirmation on 20 held validation items, after a development fix; the fix was chosen on dev36, not on these '
         'items')


class Refused(Exception):
    pass


def need(cond, why):
    if not cond:
        raise Refused(why)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ids_sha(ids):
    return hashlib.sha256(''.join(i + '\n' for i in ids).encode('utf-8')).hexdigest()


def load_nat4(path):
    need(Path(path).is_file() and sha(path) == NAT4_ROWS_SHA, 'nat4_rows.py is not at its pin (11a716b2)')
    spec = importlib.util.spec_from_file_location('nat4_rows_pinned', path)
    nr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nr)
    n2 = nr.load_nat2()
    need(n2 is not None, 'nat2_score.py beside nat4_rows.py is not at its pin (7a72817d)')
    return nr, n2


def qs_replies(sc, work):
    value = json.loads((Path(work) / 'QS' / 'local_answers.json').read_text(encoding='utf-8'))
    return {i: (r or {}).get('reply') for i, r in sc.replies_by_item(value, 'system_advice').items()}


def parts_of(sc, items, keys, replies, ids):
    return {i: sc.item_parts(items[i], keys[i], replies.get(i), given=replies.get(i), open_stance=False) for i in ids}


def ba_parts(bs, rows_path, arm, measure, ids):
    """{item: Counter(C, A, N)} of one arm and measure from a nat4_rows rows file (one row a key proposal)."""
    out = {i: Counter() for i in ids}
    for line in Path(rows_path).read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get('arm') != arm or r.get('measure') != measure:
            continue
        need(r['item_id'] in out, 'a rows file names an item outside the 20')
        o = bs.outcome_from_reason(r['reason'])
        out[r['item_id']]['N'] += 1
        out[r['item_id']]['C'] += o == 'C'
        out[r['item_id']]['A'] += o == 'A'
    return out


def ba_fn(bs):
    def fn(c):
        n = c.get('N', 0)
        return None if not n else bs.budgeted_accuracy(c.get('C', 0), c.get('A', 0), n)
    return fn


def paired(sc, fn, a, b, ids, resamples, seed):
    parts = [sc._wrap('a', a[i]) + sc._wrap('b', b[i]) for i in ids]
    est, lo, hi, und = sc.sn.bca(sc._paired(fn), parts, alpha=ALPHA, resamples=resamples, seed=seed)
    return {'difference': est, 'interval': [lo, hi], 'undefined_share': und, 'items_paired': len(ids)}


def pooled(fn, parts, ids):
    return fn(sum((parts[i] for i in ids), Counter()))


def run(a):
    names = ('c2 score', 'c2 rows', 'c2 QS answers', 'stored score', 'stored rows', 'stored QS answers',
             'nat4_rows.py', 'nat2_score.py')
    need(len(a.expect) == len(names), '--expect takes %d digests' % len(names))
    files = (a.c2_score, a.c2_rows, Path(a.c2_work) / 'QS' / 'local_answers.json', a.stored_score, a.stored_rows,
             Path(a.stored_work) / 'QS' / 'local_answers.json', a.nat4_rows, Path(a.nat4_rows).parent / 'nat2_score.py')
    for n, f, want in zip(names, files, a.expect):
        need(Path(f).is_file() and sha(f) == want.lower(), 'the %s is missing or not at the SHA-256 given' % n)
    need(a.expect[6].lower() == NAT4_ROWS_SHA and a.expect[7].lower() == NAT2_SHA, 'the scorer pins are not attempt 4\'s')
    nr, n2 = load_nat4(a.nat4_rows)
    try:
        nr.check_pins(a.code)
    except nr.Refused as r:
        raise Refused(r.message)
    nrc, sc, _ct = n2.modules(a.code)
    bs = nr.code_module(a.code, 'budgeted_score')
    keys = sc.read_keys(Path(a.set))
    items = sc.na.read_items(Path(a.set))
    ids = sorted(keys)
    need(sorted(items) == ids and ids_sha(ids) == a.expect_ids_sha256.lower(), 'the set is not the 20 items given')
    s_c2 = json.loads(Path(a.c2_score).read_text(encoding='utf-8'))
    s_st = json.loads(Path(a.stored_score).read_text(encoding='utf-8'))
    for s in (s_c2, s_st):
        need(s.get('items') == len(ids) and s.get('items_sha256') == ids_sha(ids), 'a score file is not on the 20 items')
    for arm in OTHER_ARMS:
        for m in MEASURES:
            need((s_c2['figures'][arm].get(m) or {}).get('estimate') == (s_st['figures'][arm].get(m) or {}).get('estimate'),
                 'the two runs read %s %s differently (they must read the same stored answers)' % (arm, m))
    parts_c2 = parts_of(sc, items, keys, qs_replies(sc, a.c2_work), ids)
    parts_st = parts_of(sc, items, keys, qs_replies(sc, a.stored_work), ids)
    out = {'schema': 'c20-paired-v1', 'label': LABEL, 'items': len(ids), 'items_sha256': ids_sha(ids),
           'resamples': a.resamples, 'seed': a.seed, 'alpha': ALPHA, 'indicator_only': 'n is 20: no significance claim',
           'difference': 'Shimmer C2 minus stored attempt 4 QS, paired on the same items', 'figures': {}, 'paired': {},
           'inputs_sha256': dict(zip(names, (x.lower() for x in a.expect)))}
    for m in MEASURES:
        fn = n2.fn_of(sc, m)
        src = n2.source_of(m)
        a_p = {i: parts_c2[i][src] for i in ids}
        b_p = {i: parts_st[i][src] for i in ids}
        for tag, pp, s in (('C2', a_p, s_c2), ('stored', b_p, s_st)):
            got, want = pooled(fn, pp, ids), (s['figures']['QS'].get(m) or {}).get('estimate')
            need((got is None and want is None) or (got is not None and want is not None and abs(got - want) < 1e-9),
                 'the %s QS %s recomputed here (%r) is not the scorer\'s printed figure (%r)' % (tag, m, got, want))
        out['paired'][m] = paired(sc, fn, a_p, b_p, ids, a.resamples, a.seed)
        out['figures'][m] = {'Shimmer C2': (s_c2['figures']['QS'].get(m) or {}).get('estimate'),
                             'QS attempt 4 (stored)': (s_st['figures']['QS'].get(m) or {}).get('estimate'),
                             'B1 (stored)': (s_st['figures']['B1'].get(m) or {}).get('estimate'),
                             'QSR attempt 4 (stored, not run)': (s_st['figures']['QSR'].get(m) or {}).get('estimate'),
                             'cloud (stored)': (s_st['figures']['cloud'].get(m) or {}).get('estimate')}
    fb = ba_fn(bs)
    for m in MEASURES:
        key = 'BA_' + m
        a_p = ba_parts(bs, a.c2_rows, 'QS', m, ids)
        b_p = ba_parts(bs, a.stored_rows, 'QS', m, ids)
        for arm in OTHER_ARMS:
            need(ba_parts(bs, a.c2_rows, arm, m, ids) == ba_parts(bs, a.stored_rows, arm, m, ids),
                 'the two rows files read %s %s differently' % (arm, m))
        out['paired'][key] = paired(sc, fb, a_p, b_p, ids, a.resamples, a.seed)
        out['figures'][key] = {'Shimmer C2': pooled(fb, a_p, ids), 'QS attempt 4 (stored)': pooled(fb, b_p, ids)}
        for arm, label in (('B1', 'B1 (stored)'), ('QSR', 'QSR attempt 4 (stored, not run)'), ('cloud', 'cloud (stored)')):
            out['figures'][key][label] = pooled(fb, ba_parts(bs, a.stored_rows, arm, m, ids), ids)
    raw = json.loads((Path(a.c2_work) / 'pipeline' / 'local_answers.json').read_text(encoding='utf-8'))
    raw_by = sc.replies_by_item(raw, 'system_advice')
    out['c2_items_without_reply'] = sum(1 for i in ids if (raw_by.get(i) or {}).get('reply') is None)
    out['c2_without_reply_rule'] = ('items whose own C2 reply is absent or unreadable (the pipeline-alone rows of the C2 '
                                    'run); integrity line 3: at most 1 of 20, counted wrong')
    out['m1_point_not_below_stored'] = (out['figures']['M1']['Shimmer C2'] is not None
                                        and out['figures']['M1']['QS attempt 4 (stored)'] is not None
                                        and out['figures']['M1']['Shimmer C2'] >= out['figures']['M1']['QS attempt 4 (stored)'])
    return out


def fmt(x):
    return 'n/a' if x is None else '%.3f' % x


def main(argv=None):
    ap = argparse.ArgumentParser()
    for n in ('code', 'nat4-rows', 'set', 'expect-ids-sha256', 'c2-work', 'c2-score', 'c2-rows', 'stored-work',
              'stored-score', 'stored-rows', 'out'):
        ap.add_argument('--' + n, required=True)
    ap.add_argument('--expect', nargs='+', required=True)
    ap.add_argument('--resamples', type=int, default=RESAMPLES)
    ap.add_argument('--seed', type=int, default=SEED)
    a = ap.parse_args(argv)
    if Path(a.out).exists():
        print('refused: %s exists already (nothing is overwritten)' % Path(a.out).name)
        return 2
    try:
        out = run(a)
    except (Refused, OSError, ValueError, KeyError, TypeError) as exc:
        print('refused: %s' % (exc if isinstance(exc, Refused) else '%s: %s' % (type(exc).__name__, str(exc)[:300])))
        return 2
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(out, indent=1, sort_keys=True) + '\n')
    print(LABEL)
    for k in MEASURES + tuple('BA_' + m for m in MEASURES):
        f, p = out['figures'][k], out['paired'][k]
        print('%-6s %s | C2 minus stored QS %s [%s, %s] (paired BCa, %d resamples, seed %d, %d items)' % (
            k, ' | '.join('%s %s' % (lab, fmt(v)) for lab, v in f.items()), fmt(p['difference']), fmt(p['interval'][0]),
            fmt(p['interval'][1]), out['resamples'], out['seed'], p['items_paired']))
    print('M1 point of Shimmer C2 not below stored QS: %s; C2 items without a reply: %d' % (
        str(out['m1_point_not_below_stored']).lower(), out['c2_items_without_reply']))
    print('indicator only: n is 20, no significance claim')
    print('written %s SHA-256 %s' % (Path(a.out).name, sha(a.out)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
