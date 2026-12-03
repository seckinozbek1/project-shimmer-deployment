"""Fixture checks for kg_paired.py: known answers, refusals, neutralised fail and restored pass.
    py -3.12 -X utf8 kg_paired_checks.py   (last line "all checks ran clean (N, ...)" or "FAIL ...")"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kg_paired as K  # noqa: E402

ARMS = ('d_quote_fallback', 'a_shimmer')


def write(path, pattern, reading='np_cd', extra=None, drop_reason=False, dup=False):
    with open(path, 'w', encoding='utf-8') as fh:
        for arm in ARMS:
            for i, ok in enumerate(pattern):
                row = {'item_id': 'i%02d' % i, 'arm': arm, 'reading': reading,
                       'reason': 'correct' if ok == 1 else ('abstain' if ok == 2 else 'wrong')}
                if drop_reason and i == 0:
                    del row['reason']
                fh.write(json.dumps(row) + '\n')
                if dup and i == 0:
                    fh.write(json.dumps(row) + '\n')
        for row in extra or []:
            fh.write(json.dumps(row) + '\n')


def call(t, name, off, on, n=10, **kw):
    argv = ['--reading', 'np_cd', '--off', str(t / off), '--on', str(t / on), '--expect-n', str(n),
            '--arms', ','.join(ARMS), '--out', str(t / name)]
    for k, v in kw.items():
        argv += ['--' + k.replace('_', '-'), v]
    return K.main(argv)


def proofs(t, mcnemar):
    res = []
    write(t / 'off.jsonl', [1, 1, 1, 1, 1, 0, 0, 0, 0, 2])
    write(t / 'on.jsonl', [1, 1, 1, 1, 1, 1, 1, 1, 1, 0])
    (t / 'ids.json').write_text(json.dumps(['i%02d' % i for i in range(10)]))
    code = call(t, 'o1.json', 'off.jsonl', 'on.jsonl', set_ids=str(t / 'ids.json'))
    r = json.loads((t / 'o1.json').read_text())['arms']['d_quote_fallback'] if code == 0 else {}
    res.append(('difference +40 points', r.get('difference_points') == 40.0))
    res.append(('discordant 4 against 0', (r.get('on_right_off_wrong'), r.get('on_wrong_off_right')) == (4, 0)))
    res.append(('abstain counts wrong', r.get('correct_off') == 5))
    res.append(('McNemar 4 against 0 is 0.125', abs(mcnemar(4, 0) - 0.125) < 1e-12))
    res.append(('McNemar 6 against 0 is 0.03125', abs(mcnemar(6, 0) - 0.03125) < 1e-12))
    res.append(('interval holds the difference', bool(r) and r['interval_points'][0] <= 40.0 <= r['interval_points'][1]))
    code = call(t, 'o2.json', 'off.jsonl', 'on.jsonl', on_missing='i05,i06')
    r = json.loads((t / 'o2.json').read_text())['arms']['d_quote_fallback'] if code == 0 else {}
    res.append(('on-missing documents count F', r.get('correct_on') == 7 and r.get('on_right_off_wrong') == 2))
    code = call(t, 'o3.json', 'off.jsonl', 'on.jsonl', off_missing='i00')
    r = json.loads((t / 'o3.json').read_text())['arms']['d_quote_fallback'] if code == 0 else {}
    res.append(('off-missing documents count F', r.get('correct_off') == 4))
    res.append(('a missing id outside the set refuses', call(t, 'x1.json', 'off.jsonl', 'on.jsonl', on_missing='zz') == 4))
    write(t / 'short.jsonl', [1, 1, 1])
    res.append(('different item sets refuse', call(t, 'x2.json', 'off.jsonl', 'short.jsonl') == 4))
    res.append(('N not the expected count refuses', call(t, 'x3.json', 'off.jsonl', 'on.jsonl', n=60) == 4))
    write(t / 'mixed.jsonl', [1] * 10, extra=[{'item_id': 'i00', 'arm': 'b_b1', 'reason': 'correct', 'reading': 'np_st'}])
    res.append(('a row of another reading refuses', call(t, 'x4.json', 'off.jsonl', 'mixed.jsonl') == 4))
    write(t / 'dup.jsonl', [1] * 10, dup=True)
    res.append(('a duplicate item (one item a document) refuses', call(t, 'x5.json', 'off.jsonl', 'dup.jsonl') == 4))
    write(t / 'noreason.jsonl', [1] * 10, drop_reason=True)
    res.append(('a row without reason refuses', call(t, 'x6.json', 'off.jsonl', 'noreason.jsonl') == 4))
    (t / 'ids_bad.json').write_text(json.dumps(['i%02d' % i for i in range(1, 11)]))
    res.append(('ids differing from the set file refuse',
                call(t, 'x7.json', 'off.jsonl', 'on.jsonl', set_ids=str(t / 'ids_bad.json')) == 4))
    res.append(('an existing output refuses', call(t, 'o1.json', 'off.jsonl', 'on.jsonl') == 4))
    res.append(('a read without the primary arm refuses',
                K.main(['--reading', 'np_cd', '--off', str(t / 'off.jsonl'), '--on', str(t / 'on.jsonl'),
                        '--expect-n', '10', '--arms', 'a_shimmer', '--out', str(t / 'x8.json')]) == 4))
    return res


def main():
    real = K.mcnemar_p
    with tempfile.TemporaryDirectory() as a:
        first = proofs(Path(a), K.mcnemar_p)
    K.mcnemar_p = lambda b, c: 1.0  # neutralised: McNemar always 1
    try:
        with tempfile.TemporaryDirectory() as b:
            neutral = proofs(Path(b), K.mcnemar_p)
    finally:
        K.mcnemar_p = real
    with tempfile.TemporaryDirectory() as c:
        restored = proofs(Path(c), K.mcnemar_p)
    for name, ok in first:
        print(('ok   ' if ok else 'FAIL ') + name)
    failed = not all(ok for _, ok in neutral)
    print('neutralised (McNemar forced to 1) failed: %s' % failed)
    if all(ok for _, ok in first) and failed and all(ok for _, ok in restored):
        print('all checks ran clean (%d, neutralised failed, restored passed)' % len(first))
        return 0
    print('FAIL kg_paired checks')
    return 1


if __name__ == '__main__':
    sys.exit(main())
