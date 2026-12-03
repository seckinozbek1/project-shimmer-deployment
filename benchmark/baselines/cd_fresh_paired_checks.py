"""Fixture checks for cd_fresh_paired.py on invented rows: known answers, outcome words, refusals, the D-1214 parts
(set file in gate_score.set_items' contradoc shape, a rows file with no reading, never-run documents, the line on the
documents all three arms answered, the faults mode from run metadata); then each of five neutralisations must fail
and the restored script pass.
    py -3.12 -X utf8 cd_fresh_paired_checks.py   (last line "all checks ran clean (N, ...)" or "FAIL ...")"""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cd_fresh_paired as P  # noqa: E402
import kg_paired as K  # noqa: E402

N = 10
REASONS = {1: 'correct', 0: 'wrong', 2: 'abstain', 3: 'missing'}
OUTCOMES = {1: 'C', 0: 'W', 2: 'A', 3: 'F'}


def ids(n=N, start=0):
    return ['x%02d' % i for i in range(start, start + n)]


def write_set(path, items):
    """The first-N set file in gate_score.set_items' contradoc shape (invented ids)."""
    path.write_text(json.dumps({'contradoc': [{'item_id': i, 'document_id': 'doc_' + i} for i in items]}),
                    encoding='utf-8')


def write_local(path, d, b1, reading='np_cd', items=None, b1_items=None, extra=None, drop=None, dup=False,
                no_reading=False, skip=()):
    items = items or ids(len(d))
    with open(path, 'w', encoding='utf-8') as fh:
        for arm, pattern, its in (('d_quote_fallback', d, items), ('b_b1', b1, b1_items or items),
                                  ('a_shimmer', [0] * len(d), items)):
            for i, ok in zip(its, pattern):
                if i in skip:
                    continue
                row = {'item_id': i, 'arm': arm, 'reason': REASONS[ok], 'reading': reading}
                if no_reading:
                    del row['reading']
                if drop and arm == 'b_b1' and i == its[0]:
                    del row[drop]
                fh.write(json.dumps(row) + '\n')
                if dup and arm == 'd_quote_fallback' and i == its[0]:
                    fh.write(json.dumps(row) + '\n')
        for row in extra or []:
            fh.write(json.dumps(row) + '\n')


def write_cloud(path, pattern, reading='np_cd', items=None, arm='e_cloud', bad_outcome=False, extra=None,
                no_reading=False):
    items = items or ids(len(pattern))
    with open(path, 'w', encoding='utf-8') as fh:
        for n, (i, ok) in enumerate(zip(items, pattern)):
            row = {'item_id': i, 'arm': arm, 'outcome': 'Z' if (bad_outcome and n == 0) else OUTCOMES[ok],
                   'gold': 'invented', 'benchmark': reading, 'group': 'reason'}
            if no_reading:
                del row['benchmark']
            fh.write(json.dumps(row) + '\n')
        for row in extra or []:
            fh.write(json.dumps(row) + '\n')


def call(t, name, local='local.jsonl', cloud='cloud.jsonl', n=N, set_ids='ids.json', **kw):
    argv = ['--reading', 'np_cd', '--local', str(t / local), '--cloud', str(t / cloud), '--expect-n', str(n),
            '--set-ids', str(t / set_ids), '--out', str(t / name)]
    for k, v in kw.items():
        argv += ['--' + k.replace('_', '-'), v]
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return P.main(argv)
    except Exception:  # a crash is neither a refusal (4) nor a written reading (0)
        return 'crashed'


def result(t, name, code):
    return json.loads((t / name).read_text(encoding='utf-8')) if code == 0 else {}


def by_pair(res):
    return {(c['x'], c['y']): c for c in res.get('comparisons', [])}


def write_run(t, name, commit=P.BOUND_COMMIT, mtype='gpu_1x_a10', remote_exit=0, stopped=False):
    folder = t / 'runs' / name
    folder.mkdir(parents=True)
    (folder / 'light_run_summary.json').write_text(json.dumps(dict(
        commit=commit, remote_exit=remote_exit, machine=dict(instance_type=mtype),
        timing=dict(stopped_at_deadline=True) if stopped else {})), encoding='utf-8')
    (folder / 'plan.json').write_text(json.dumps(dict(commit=commit)), encoding='utf-8')
    return folder / 'light_run_summary.json'


def write_session(t, bundles, ran):
    batch = t / 'session' / 'batch'
    for k, b in enumerate(bundles):
        for j, arm in enumerate(('B3', 'B1')):
            entry = batch / ('%02d_%s_%s' % (2 * k + j, b, arm))
            entry.mkdir(parents=True)
            if b in ran:
                (entry / 'collected_evidence.tar.gz').write_bytes(b'invented')
    return t / 'session'


def faults_call(t, name, summaries, machines, bundles):
    argv = ['faults', '--expect-machines', str(machines), '--session', str(t / 'session'), '--bundles',
            ','.join(bundles), '--out', str(t / name)]
    for s in summaries:
        argv += ['--summary', str(s)]
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code = P.main(argv)
    except Exception:
        return {}
    return json.loads((t / name).read_text(encoding='utf-8')) if code == 0 else {}


def proofs(t):
    res = []
    write_set(t / 'ids.json', ids())
    # (d) right on all 10; B1 right on 4 (one abstain counted wrong); cloud right on all 10
    write_local(t / 'local.jsonl', [1] * 10, [1, 1, 1, 1, 0, 0, 0, 2, 3, 0])
    write_cloud(t / 'cloud.jsonl', [1] * 10)
    code = call(t, 'o1.json')
    r = result(t, 'o1.json', code)
    c = by_pair(r)
    db1, dcl, b1cl = c.get(('(d)', 'B1'), {}), c.get(('(d)', 'cloud'), {}), c.get(('B1', 'cloud'), {})
    res.append(('the set file in the contradoc shape is read (gate_score.set_items)', code == 0))
    res.append(('three comparisons in the section 4 order',
                [(x['x'], x['y']) for x in r.get('comparisons', [])] == [('(d)', 'B1'), ('(d)', 'cloud'),
                                                                         ('B1', 'cloud')]))
    res.append(('(d) minus B1 is +60 points', db1.get('difference_points') == 60.0))
    res.append(('abstain and missing count wrong (B1 correct 4)', r.get('correct', {}).get('b1') == 4))
    res.append(('discordant 6 against 0', (db1.get('x_right_y_wrong'), db1.get('x_wrong_y_right')) == (6, 0)))
    res.append(('McNemar 6 against 0 is 0.03125', db1.get('mcnemar_p') == 0.03125))
    res.append(('word: (d) above B1 on this set', db1.get('word') == '(d) above B1 on this set'))
    res.append(('word: B1 below cloud on this set', b1cl.get('word') == 'B1 below cloud on this set'))
    res.append(('word: equal arms give no difference shown', dcl.get('word') == 'no difference shown'
                and dcl.get('difference_points') == 0.0))
    res.append(('interval holds the difference', bool(db1) and
                db1['interval_points'][0] <= 60.0 <= db1['interval_points'][1]))
    same = K.paired({i: v for i, v in zip(ids(), [1, 1, 1, 1, 0, 0, 0, 0, 0, 0])}, {i: 1 for i in ids()})
    res.append(('interval equals kg_paired.paired on the same pairs (2000 draws, seed 20261202, percentile)',
                bool(db1) and db1['interval_points'] == same['interval_points']))
    res.append(('seed and draws recorded', (r.get('seed'), r.get('draws')) == (20261202, 2000)))
    res.append(('rows carrying the reading: source "rows"', r.get('reading_source') == {'local': 'rows',
                                                                                        'cloud': 'rows'}))
    aa = r.get('all_answered', [{}])[0]
    res.append(('all-answered line: 8 documents (B1 abstain and missing left out; wrong is an answer)',
                aa.get('n') == 8 and aa.get('correct_x') == 8 and aa.get('correct_y') == 4))
    # 5 against 0 discordant: lower bound above 0 is not enough without p below 0.05
    write_local(t / 'l2.jsonl', [1] * 10, [1, 1, 1, 1, 0, 0, 0, 0, 0, 1])
    write_cloud(t / 'c2.jsonl', [1, 1, 1, 1, 1, 1, 1, 1, 1, 0])
    r2 = by_pair(result(t, 'o2.json', call(t, 'o2.json', 'l2.jsonl', 'c2.jsonl')))
    x = r2.get(('(d)', 'B1'), {})
    res.append(('5 against 0 (p 0.0625) with lower bound above 0 gives no difference shown',
                x.get('mcnemar_p') == 0.0625 and x.get('interval_points', [0])[0] > 0
                and x.get('word') == 'no difference shown'))
    r3 = by_pair(result(t, 'o3.json', call(t, 'o3.json', missing_d='x00,x01,x02,x03,x04,x05')))
    res.append(('missing-d documents count F (d below cloud)',
                r3.get(('(d)', 'cloud'), {}).get('word') == '(d) below cloud on this set'))
    r4 = result(t, 'o4.json', call(t, 'o4.json', missing_cloud='x00'))
    res.append(('missing-cloud documents count F and are counted',
                r4.get('correct', {}).get('cloud') == 9 and r4.get('missing', {}).get('cloud') == 1))
    r5 = result(t, 'o5.json', call(t, 'o5.json', not_a_reading='a chunk ran off gpu_1x_a10'))
    res.append(('--not-a-reading gives "not a reading" on every comparison, figures still shown',
                [x['word'] for x in r5.get('comparisons', [])] == ['not a reading'] * 3
                and by_pair(r5).get(('(d)', 'B1'), {}).get('difference_points') == 60.0))
    # D-1214 point 1: rows with no reading are the file of --reading; a mixed file refuses
    write_local(t / 'l_nr.jsonl', [1] * 10, [1] * 10, no_reading=True)
    write_cloud(t / 'c_nr.jsonl', [1] * 10, no_reading=True)
    r6 = result(t, 'o6.json', call(t, 'o6.json', 'l_nr.jsonl', 'c_nr.jsonl'))
    res.append(('rows with no reading are read as the file of --reading, said so',
                r6.get('reading_source', {}).get('local', '').startswith('command line')
                and r6.get('reading_source', {}).get('cloud', '').startswith('command line')))
    write_local(t / 'l_mix.jsonl', [1] * 10, [1] * 10,
                extra=[{'item_id': 'x00', 'arm': 'c_fallback', 'reason': 'correct'}])
    res.append(('a local file mixing rows with and without a reading refuses', call(t, 'x13.json', 'l_mix.jsonl') == 4))
    # D-1214 point 2: never-run documents are not F; comparisons are over the documents run in both arms
    write_local(t / 'l_cut.jsonl', [1] * 10, [1, 1, 1, 1, 0, 0, 0, 2, 3, 0], skip=('x08', 'x09'))
    r7 = result(t, 'o7.json', call(t, 'o7.json', 'l_cut.jsonl', never_run_local='x08,x09'))
    p7 = by_pair(r7)
    res.append(('never-run documents (no rows) are left out of the local comparisons: n 8',
                p7.get(('(d)', 'B1'), {}).get('n') == 8 and p7.get(('(d)', 'cloud'), {}).get('n') == 8
                and p7.get(('B1', 'cloud'), {}).get('n') == 8))
    res.append(('never-run documents are counted as time cut, not F',
                r7.get('never_run') == {'d': 2, 'b1': 2, 'cloud': 0} and r7.get('missing') == {'d': 0, 'b1': 0,
                                                                                               'cloud': 0}
                and p7.get(('(d)', 'B1'), {}).get('time_cut') == {'(d)': 2, 'B1': 2}))
    res.append(('B1 on the 8 run: 4 right, (d) minus B1 +50 points',
                p7.get(('(d)', 'B1'), {}).get('correct_y') == 4
                and p7.get(('(d)', 'B1'), {}).get('difference_points') == 50.0))
    res.append(('a document with no row and no listing refuses', call(t, 'x14.json', 'l_cut.jsonl') == 4))
    # rows_capture 54b7d954 writes a row for a document with no run (reason missing, or abstain with b1_reason
    # missing; role B 18:17): a never-run listing sets that row aside, the same as when the row is absent
    write_local(t / 'l_rows.jsonl', [1] * 8 + [2, 2], [1, 1, 1, 1, 0, 0, 0, 2, 3, 3],
                extra=None)
    r10 = by_pair(result(t, 'o10.json', call(t, 'o10.json', 'l_rows.jsonl', never_run_local='x08,x09')))
    res.append(('never-run documents with rows present (abstain, missing) are set aside: n 8, +50 points',
                r10.get(('(d)', 'B1'), {}).get('n') == 8
                and r10.get(('(d)', 'B1'), {}).get('difference_points') == 50.0))
    res.append(('a document listed missing and never run in one arm refuses',
                call(t, 'x15.json', never_run_local='x01', missing_d='x01') == 4))
    # faults mode: run metadata only
    bundles = ['cd_fresh_60_%02d' % k for k in range(1, 5)]
    write_session(t, bundles, ran=bundles[:3])
    ok1 = write_run(t, 'm1')
    ok2 = write_run(t, 'm2', stopped=True)
    f1 = faults_call(t, 'f1.json', [ok1, ok2], 2, bundles)
    res.append(('faults: clean metadata gives no fault; the stop and the never-run bundle are listed beside',
                f1.get('faults') == [] and f1.get('gate', {}).get('stopped_at_deadline') == 1
                and f1.get('never_run_bundles') == ['cd_fresh_60_04']))
    f2 = faults_call(t, 'f2.json', [ok1], 2, bundles)
    res.append(('faults: a missing chunk is "not back by the read time"',
                any('not back' in x for x in f2.get('faults', []))))
    off = write_run(t, 'm3', mtype='gpu_1x_a100')
    late = write_run(t, 'm4', remote_exit=None)
    other = write_run(t, 'm5', commit='0' * 40)
    f3 = faults_call(t, 'f3.json', [off, late, other], 3, bundles)
    res.append(('faults: machine type, no DONE and commit are each a fault',
                len(f3.get('faults', [])) == 4))
    r8 = result(t, 'o8.json', call(t, 'o8.json', faults=str(t / 'f3.json')))
    res.append(('a faults file with a fault makes every word "not a reading"',
                [x['word'] for x in r8.get('comparisons', [])] == ['not a reading'] * 3))
    r9 = result(t, 'o9.json', call(t, 'o9.json', faults=str(t / 'f1.json')))
    res.append(('a faults file with no fault leaves the words', by_pair(r9).get(('(d)', 'B1'), {}).get('word')
                == '(d) above B1 on this set'))
    # refusals
    res.append(('a missing id outside the set refuses', call(t, 'x1.json', missing_b1='zz') == 4))
    write_cloud(t / 'c_other.jsonl', [1] * 9, items=ids(9))
    res.append(('cloud documents differing from the local arms refuse', call(t, 'x2.json', cloud='c_other.jsonl') == 4))
    write_local(t / 'l_other.jsonl', [1] * 10, [1] * 10, b1_items=ids(9))
    res.append(('B1 documents differing from (d) refuse', call(t, 'x3.json', local='l_other.jsonl') == 4))
    res.append(('N not the expected count refuses', call(t, 'x4.json', n=40) == 4))
    write_set(t / 'ids_bad.json', ids(start=1))
    res.append(('documents differing from the set file refuse', call(t, 'x5.json', set_ids='ids_bad.json') == 4))
    write_local(t / 'l_read.jsonl', [1] * 10, [1] * 10,
                extra=[{'item_id': 'x00', 'arm': 'c_fallback', 'reason': 'correct', 'reading': 'np_sem'}])
    res.append(('a local row of another reading refuses', call(t, 'x6.json', local='l_read.jsonl') == 4))
    write_cloud(t / 'c_read.jsonl', [1] * 10, reading='np_sem')
    res.append(('a cloud row of another reading refuses', call(t, 'x7.json', cloud='c_read.jsonl') == 4))
    write_local(t / 'l_dup.jsonl', [1] * 10, [1] * 10, dup=True)
    res.append(('an item twice in an arm refuses', call(t, 'x8.json', local='l_dup.jsonl') == 4))
    write_local(t / 'l_noreason.jsonl', [1] * 10, [1] * 10, drop='reason')
    res.append(('a local row without reason refuses', call(t, 'x9.json', local='l_noreason.jsonl') == 4))
    write_cloud(t / 'c_bad.jsonl', [1] * 10, bad_outcome=True)
    res.append(('a cloud outcome outside C, W, A, F refuses', call(t, 'x10.json', cloud='c_bad.jsonl') == 4))
    write_cloud(t / 'c_arm.jsonl', [1] * 10, arm='f_other')
    res.append(('a cloud file without the named arm refuses', call(t, 'x11.json', cloud='c_arm.jsonl') == 4))
    with open(t / 'l_nob1.jsonl', 'w', encoding='utf-8') as fh:
        for i in ids():
            fh.write(json.dumps({'item_id': i, 'arm': 'd_quote_fallback', 'reason': 'correct',
                                 'reading': 'np_cd'}) + '\n')
    res.append(('a local file without B1 refuses', call(t, 'x12.json', local='l_nob1.jsonl') == 4))
    (t / 'ids_list.json').write_text(json.dumps(ids()), encoding='utf-8')
    res.append(('a bare id list is not a contradoc set file: refused', call(t, 'x16.json', set_ids='ids_list.json') == 4))
    res.append(('an existing output refuses', call(t, 'o1.json') == 4))
    res.append(('a refusal writes nothing', not any((t / ('x%d.json' % k)).exists() for k in range(1, 17))))
    return res


def old_set_ids_of(path):
    """1ebb9091's reader: a bare list or a dict with ids, items or document_ids."""
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    if isinstance(value, dict):
        value = value.get('ids', value.get('items', value.get('document_ids')))
    if not isinstance(value, list) or not value or len(set(value)) != len(value):
        raise P.Refused('the set ids file is not a list of distinct ids')
    return set(str(v) for v in value)


def neutral_run(patch_name, value):
    real = getattr(P, patch_name)
    setattr(P, patch_name, value)
    try:
        with tempfile.TemporaryDirectory() as d:
            got = proofs(Path(d))
    finally:
        setattr(P, patch_name, real)
    return not all(ok for _, ok in got)


def main():
    with tempfile.TemporaryDirectory() as a:
        first = proofs(Path(a))
    neutral = [('McNemar forced to 1', neutral_run('mcnemar_p', lambda b, c: 1.0)),
               ('same-documents check removed', neutral_run('same_items', lambda arms: True)),
               ('set file read as a bare list (1ebb9091)', neutral_run('set_ids_of', old_set_ids_of)),
               ('reading rule: every file taken as carrying its reading',
                neutral_run('_reading_source', lambda carried, total, reading, what: 'rows')),
               ('faults mode lists nothing', neutral_run('faults', lambda s, m, se, b: dict(
                   faults=[], gate=dict(machines_expected=m, summaries=0, chunks_back=0, stopped_at_deadline=0,
                                        nonzero_remote_exit=0, never_run_documents=0), never_run_bundles=[])))]
    with tempfile.TemporaryDirectory() as c:
        restored = proofs(Path(c))
    for name, ok in first:
        print(('ok   ' if ok else 'FAIL ') + name)
    for name, failed in neutral:
        print('neutralised (%s) failed: %s' % (name, failed))
    if all(ok for _, ok in first) and all(f for _, f in neutral) and all(ok for _, ok in restored):
        print('all checks ran clean (%d, all %d neutralised failed, restored passed)' % (len(first), len(neutral)))
        return 0
    print('FAIL cd_fresh_paired checks')
    return 1


if __name__ == '__main__':
    sys.exit(main())
