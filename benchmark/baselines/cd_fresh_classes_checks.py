"""Fixture checks for cd_fresh_classes.py on invented rows and an invented gold map (no real data): known per-class
figures, floors, tier split, the not-sure forms line, refusals; then each of four neutralisations must fail and the
restored script pass.
    py -3.12 -X utf8 cd_fresh_classes_checks.py   (last line "all checks ran clean (N, ...)" or "FAIL ...")"""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cd_fresh_classes as Q  # noqa: E402

IDS = ['x%02d' % i for i in range(10)]
GOLD = {i: {'gold': 'pos' if k < 8 else 'neg', 'tier': 1 if k < 8 else 2} for k, i in enumerate(IDS)}
D_REASONS = ['correct'] * 8 + ['wrong', 'abstain']
B1_REASONS = ['correct'] * 4 + ['wrong', 'empty', 'unparsed', 'abstain', 'correct', 'correct']
CLOUD = ['C'] * 9 + ['W']
C_REASONS = ['abstain'] * 4 + ['correct'] * 4 + ['wrong', 'correct']
# rows_capture 54b7d954's form for a document with no run or reply in a fallback arm (role B, 2 Dec 18:17):
# reason "abstain" with the source's reason beside; b1_reason is read first, then shimmer_reason
SUB = {('d_quote_fallback', 'x09'): {'b1_reason': 'missing', 'shimmer_reason': 'abstain'},
       ('c_fallback', 'x00'): {'b1_reason': 'abstain', 'shimmer_reason': 'missing'},
       ('c_fallback', 'x01'): {'shimmer_reason': 'missing'},
       ('c_fallback', 'x02'): {'b1_reason': 'missing', 'shimmer_reason': 'abstain'},
       ('c_fallback', 'x03'): {'b1_reason': 'abstain'}}


def write_fixture(t, gold=GOLD, skip_local=()):
    (t / 'ids.json').write_text(json.dumps({'contradoc': [{'item_id': i, 'document_id': 'doc_' + i} for i in IDS]}),
                                encoding='utf-8')
    (t / 'gold.json').write_text(json.dumps(gold), encoding='utf-8')
    with open(t / 'local.jsonl', 'w', encoding='utf-8') as fh:
        for arm, reasons in (('d_quote_fallback', D_REASONS), ('b_b1', B1_REASONS), ('c_fallback', C_REASONS)):
            for i, r in zip(IDS, reasons):
                if i not in skip_local:
                    row = {'item_id': i, 'arm': arm, 'reason': r}
                    row.update(SUB.get((arm, i), {}))
                    fh.write(json.dumps(row) + '\n')
    with open(t / 'cloud.jsonl', 'w', encoding='utf-8') as fh:
        for i, o in zip(IDS, CLOUD):
            fh.write(json.dumps({'item_id': i, 'arm': 'e_cloud', 'outcome': o, 'gold': GOLD[i]['gold'],
                                 'benchmark': 'np_cd_first20', 'group': 'judge_reason'}) + '\n')


def call(t, name, **kw):
    argv = ['--reading', 'np_cd_first20', '--local', str(t / 'local.jsonl'), '--cloud', str(t / 'cloud.jsonl'),
            '--set-ids', str(t / 'ids.json'), '--expect-n', '10', '--gold', str(t / 'gold.json'),
            '--expect-counts', kw.pop('expect_counts', '8,2'), '--out', str(t / name)]
    for k, v in kw.items():
        argv += ['--' + k.replace('_', '-'), v]
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = Q.main(argv)
    except Exception:
        return 'crashed', {}
    return code, (json.loads((t / name).read_text(encoding='utf-8')) if code == 0 else {})


def proofs(t):
    res = []
    write_fixture(t)
    forms = {'B3': {'present': True, 'option_sha256': 'a' * 64}, 'B1': {'present': True, 'option_sha256': 'a' * 64},
             'cloud': {'present': False, 'option_sha256': None}}
    (t / 'forms.json').write_text(json.dumps(forms), encoding='utf-8')
    code, r = call(t, 'o1.json', not_sure_forms=str(t / 'forms.json'))
    arms = r.get('arms', {})
    d, b1, cl = arms.get('d_quote_fallback', {}), arms.get('b_b1', {}), arms.get('e_cloud', {})
    res.append(('written (exit 0), three arms', code == 0 and sorted(arms) == ['b_b1', 'c_fallback', 'd_quote_fallback', 'e_cloud']))
    res.append(('abstain with b1_reason missing is F, not A ((d) neg: W 1, F 1)',
                d.get('confusion', {}).get('neg') == {'C': 0, 'W': 1, 'A': 0, 'F': 1}))
    cf = arms.get('c_fallback', {})
    res.append(('fallback sub-reasons: b1_reason read first, then shimmer_reason (c pos: C 4, A 2, F 2)',
                cf.get('confusion', {}).get('pos') == {'C': 4, 'W': 0, 'A': 2, 'F': 2}))
    res.append(('budgeted accuracy beside: (d) 0.8 (A 0), B1 6 of 9.5 = 0.6316 (A 1)',
                d.get('budgeted_accuracy') == 0.8 and d.get('abstained') == 0
                and b1.get('budgeted_accuracy') == 0.6316 and b1.get('abstained') == 1))
    res.append(('class counts pos 8, neg 2; floors 0.8 and 0.2',
                r.get('class_counts') == {'pos': 8, 'neg': 2} and r.get('majority_floor') == 0.8
                and r.get('minority_floor') == 0.2))
    res.append(('(d): accuracy 0.8, recall pos 1.0 and neg 0.0, balanced 0.5',
                d.get('accuracy') == 0.8 and d.get('recall') == {'neg': 0.0, 'pos': 1.0}
                and d.get('balanced_accuracy') == 0.5))
    res.append(('(d) at the majority floor is said so', d.get('at_or_below_majority_floor') is True))
    res.append(('B1: outcomes through outcome_from_reason (pos C 4, W 1, A 1, F 2)',
                b1.get('confusion', {}).get('pos') == {'C': 4, 'W': 1, 'A': 1, 'F': 2}))
    res.append(('B1: recall pos 4 of 8, neg 2 of 2, balanced 0.75, accuracy 0.6 below the floor (said so)',
                b1.get('recall_counts') == {'pos': '4 of 8', 'neg': '2 of 2'} and b1.get('balanced_accuracy') == 0.75
                and b1.get('accuracy') == 0.6 and b1.get('at_or_below_majority_floor') is True))
    res.append(('cloud: accuracy 0.9, balanced 0.75, above the floor',
                cl.get('accuracy') == 0.9 and cl.get('balanced_accuracy') == 0.75
                and cl.get('at_or_below_majority_floor') is False))
    res.append(('tier split: (d) tier 1 8 of 8, tier 2 0 of 2; tier counts 8 and 2',
                {k: (v['correct'], v['n']) for k, v in d.get('tiers', {}).items()} == {'1': (8, 8), '2': (0, 2)}
                and r.get('tier_counts') == {'1': 8, '2': 2}))
    res.append(('small class (2 documents) noted', r.get('small_class') == 2))
    res.append(('not-sure forms differ: said beside', (r.get('not_sure_forms') or {}).get('differ') is True))
    res.append(('cloud gold agrees 10 of 10', r.get('gate', {}).get('cloud_gold_agrees') == '10 of 10'))
    res.append(('rows with no reading taken from the command line, said so',
                r.get('reading_source', {}).get('local', '').startswith('command line')))
    res.append(('fixed sentence and family line carried', r.get('fixed_sentence') == Q.FIXED_SENTENCE
                and r.get('family_line') == Q.FAMILY_LINE))
    # never-run (time cut) documents are left out of that arm and counted
    write_fixture(t, skip_local=('x09',))
    code, r2 = call(t, 'o2.json', never_run_local='x09')
    d2 = r2.get('arms', {}).get('d_quote_fallback', {})
    res.append(('never run: (d) over 9 documents, 8 right, neg 0 of 1, counted 1',
                d2.get('n') == 9 and d2.get('correct') == 8 and d2.get('recall_counts', {}).get('neg') == '0 of 1'
                and d2.get('never_run') == 1))
    code, r3 = call(t, 'o3.json', missing_b1='x08', never_run_local='x09')
    res.append(('a missing document is set F whatever its row (B1 neg: F 1 of 1 run)',
                code == 0 and r3.get('arms', {}).get('b_b1', {}).get('confusion', {}).get('neg') == {'C': 0, 'W': 0,
                                                                                                      'A': 0, 'F': 1}))
    res.append(('a document listed missing and never run in one arm refuses',
                call(t, 'x6.json', missing_b1='x09', never_run_local='x09')[0] == 4))
    write_fixture(t)
    # refusals
    res.append(('class counts other than expected refuse', call(t, 'x1.json', expect_counts='7,3')[0] == 4))
    bad = dict(GOLD)
    bad.pop('x00')
    write_fixture(t, gold=bad)
    res.append(('a gold map not covering the set refuses', call(t, 'x2.json')[0] == 4))
    notier = {i: {'gold': v['gold']} for i, v in GOLD.items()}
    write_fixture(t, gold=notier)
    res.append(('a gold entry without a tier refuses', call(t, 'x3.json')[0] == 4))
    write_fixture(t, skip_local=('x09',))
    res.append(('a document with no row and no listing refuses', call(t, 'x4.json')[0] == 4))
    write_fixture(t)
    real = Q.BUDGETED_SHA256
    Q.BUDGETED_SHA256 = '0' * 64
    try:
        res.append(('budgeted_score.py other than a668d50f refuses', call(t, 'x5.json')[0] == 4))
    finally:
        Q.BUDGETED_SHA256 = real
    res.append(('an existing output refuses', call(t, 'o1.json')[0] == 4))
    res.append(('a refusal writes nothing', not any((t / ('x%d.json' % k)).exists() for k in range(1, 7))))
    return res


def neutral_run(name, value):
    real = getattr(Q, name)
    setattr(Q, name, value)
    try:
        with tempfile.TemporaryDirectory() as d:
            got = proofs(Path(d))
    finally:
        setattr(Q, name, real)
    return not all(ok for _, ok in got)


def main():
    with tempfile.TemporaryDirectory() as a:
        first = proofs(Path(a))
    neutral = [('every reason mapped to C', neutral_run('outcome_of', lambda reason: 'C')),
               ('fallback sub-reason ignored', neutral_run('local_outcome', lambda reason, sub: Q.outcome_of(reason))),
               ('balanced accuracy forced to 1', neutral_run('balanced', lambda recalls: 1.0)),
               ('floors forced to one half', neutral_run('floors', lambda counts: (0.5, 0.5))),
               ('tier split emptied', neutral_run('tier_split', lambda o, g, i: {}))]
    with tempfile.TemporaryDirectory() as c:
        restored = proofs(Path(c))
    for name, ok in first:
        print(('ok   ' if ok else 'FAIL ') + name)
    for name, failed in neutral:
        print('neutralised (%s) failed: %s' % (name, failed))
    if all(ok for _, ok in first) and all(f for _, f in neutral) and all(ok for _, ok in restored):
        print('all checks ran clean (%d, all %d neutralised failed, restored passed)' % (len(first), len(neutral)))
        return 0
    print('FAIL cd_fresh_classes checks')
    return 1


if __name__ == '__main__':
    sys.exit(main())
