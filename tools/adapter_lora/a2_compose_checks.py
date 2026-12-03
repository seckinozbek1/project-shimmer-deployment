"""Fixture checks of a2_compose.py (adapter step 1 addendum A2) on hand-made folders in a temporary directory: no
real run, reply, key, eval file or staged folder is read or written.

    py -3.12 -X utf8 tools/adapter_lora/a2_compose_checks.py

Each guard is also neutralised once (the check must then fail) and restored (it must pass again).
"""
import hashlib
import io
import json
import shutil
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a2_compose as ac  # noqa: E402
import score_dev  # noqa: E402

qr, fr, beta_read = ac.qr, ac.fr, ac.beta_read
AB = ac.ABSTAIN
NEI = 'not enough info'
FAILED, COUNT = [], [0]
TEXT = 'Table 1: the model reaches 81.2 on the dev split.\nThe baseline reaches 74.0 on the dev split.'
QUOTE_IN = 'the model reaches 81.2 on the dev split'
QUOTE_OUT = 'the model reaches 91.2 on the test split'

# table: [(statement, s label or None for unreadable, b label, gold, findings)]
TABLES = {
    'it_a': ('dA', [('s1', 'supports', 'refutes', 'supports', [QUOTE_IN]),
                    ('s2', 'supports', 'refutes', 'refutes', [QUOTE_OUT]),
                    ('s3', 'refutes', 'refutes', 'refutes', [])]),
    'it_b': ('dB', [('s4', NEI, 'supports', 'supports', []),
                    ('s5', None, 'refutes', 'supports', []),
                    ('s6', None, AB, 'refutes', [])]),
    'it_c': ('dC', [('s7', 'supports', 'refutes', 'supports', [QUOTE_IN]),
                    ('s8', 'supports', 'supports', 'supports', [])]),
}
EXPECTED = {'s1': 'supports', 's2': 'refutes', 's3': 'refutes', 's4': 'supports', 's5': 'refutes', 's6': AB,
            's7': 'refutes', 's8': 'supports'}
NO_RUN = {'it_c'}     # it_c has no s run folder: no finding, rule 2 takes B1


def check(name, ok, detail=''):
    COUNT[0] += 1
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)))
    if not ok:
        FAILED.append(name)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def build(tmp, prompts_ok=True):
    tmp = Path(tmp)
    staged, b1s, b1r, sres = tmp / 'staged', tmp / 'b1_staged', tmp / 'b1_results', tmp / 's_results'
    index, evals, judged = [], [], []
    for item, (doc, rows) in TABLES.items():
        index.append({'item': item, 'document_id': doc})
        items = {'benchmark': 'scitab', 'items': [{'benchmark': 'scitab', 'document_id': doc, 'item_id': s,
                                                   'rule_id': 'CONV-' + s} for s, *_r in rows]}
        for root in (staged, b1s):
            write(root / item / 'b1' / 'items.json', json.dumps(items))
            write(root / item / 'workload' / 'context' / (doc + '.md'), TEXT)
        write(b1s / item / 'b1' / 'replay_prompts.json', json.dumps({'prompts': [], 'table': item}))
        digest = hashlib.sha256((b1s / item / 'b1' / 'replay_prompts.json').read_bytes()).hexdigest()
        write(b1r / 'evidence' / item / 'B1' / 'b1' / 'groups' / 'replay_measurement.json',
              json.dumps({'schema': 'doc-judge-measurement-v1', 'complete': True,
                          'prompts_sha256': digest if prompts_ok else '0' * 64, 'rows': []}))
        findings = []
        for s, sl, _b, gold, quotes in rows:
            evals.append({'item_id': s, 'gold': gold})
            judged.append({'item_id': s, 'gold': gold, 'readable': sl is not None, 'label': sl,
                           'abstain': sl == NEI, 'decided': sl not in (None, NEI), 'correct': sl == gold})
            for n, q in enumerate(quotes):
                findings.append({'record_verdict': 'irregular', 'source_rule_id': 'CONV-' + s, 'unit_id': 'u01',
                                 'item_id': 'A:%s%d' % (s, n), 'quote': q})
        if item not in NO_RUN:
            body = {'backend': 'api', 'model': 'm', 'payload': {'doc_id': doc, 'agent': 'A', 'items': findings}}
            write(sres / 'evidence' / item / 'B3' / 'run' / 'logs' / 'agent_bus.jsonl', json.dumps({'body': body}) + '\n')
    write(staged / 'index.json', json.dumps(index))
    write(tmp / 'eval.jsonl', '\n'.join(json.dumps(e) for e in evals) + '\n')
    write(tmp / 'items.json', json.dumps({'items': list(TABLES)}))
    write(tmp / 's_score.json', json.dumps({'items': judged}))
    return tmp


def fake_b1(benchmark, passes, by_key, set_file, setting, out):
    """B1's arm as b1_arm_v2 returns it, from the fixture's b labels (gold and cluster from the set file and keys)."""
    _sha, listed = beta_read._listed(set_file, benchmark)
    rows, empty = [], {}
    for item, (doc, rows_in) in TABLES.items():
        for s, _sl, b, gold, _q in rows_in:
            rows.append({'item_id': s, 'cluster': listed[s], 'label': b, 'gold': gold})
            if b == AB:
                empty[s] = 'unparsed'
    return {'rows': rows, 'empty': empty, 'record': {'group': 'judge_direct', 'passes': len(passes)}, 'no_score': None}


def args(tmp, tag):
    t = Path(tmp)
    return ['--eval', str(t / 'eval.jsonl'), '--items', str(t / 'items.json'), '--staged', str(t / 'staged'),
            '--b1-staged', str(t / 'b1_staged'), '--b1-results', str(t / 'b1_results'),
            '--s-score', str(t / 's_score.json'), '--s-results', str(t / 's_results'),
            '--work', str(t / ('work_' + tag)), '--out-replies', str(t / (tag + '_replies.jsonl')),
            '--b1-replies', str(t / (tag + '_b1_replies.jsonl')), '--out', str(t / (tag + '.json'))]


def run(tmp, tag, b1=fake_b1):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = ac.main(args(tmp, tag), b1_arm=b1)
    return code, buf.getvalue()


def labels(path):
    out = {}
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        r = json.loads(line)
        out[r['item_id']] = json.loads(r['reply'])['label']
    return out


def test_compose(tmp):
    build(tmp)
    code, text = run(tmp, 'd')
    check('compose exits 0', code == 0, text)
    got = labels(Path(tmp) / 'd_replies.jsonl')
    check('(d) labels follow build_quote_arm (rule 1, rule 2, quote gate, no run)', got == EXPECTED, got)
    rep = json.loads((Path(tmp) / 'd.json').read_text(encoding='utf-8'))
    c = rep['counts']
    check('rule 2 counts: applied 3, kept 1, took 2', (c['rule2_applied'], c['rule2_kept_shimmer'], c['rule2_took_b1']) == (3, 1, 2), c)
    check('rule 1 counts: 3 replacements (abstain 2, outside_label_set 1)',
          c['rule1_replacements'] == 3 and c['rule1_replacements_by_reason'] == {'abstain': 2, 'outside_label_set': 1}, c)
    check('by relation: passing 1, no finding 1, no passing finding 1',
          {k: v['applied'] for k, v in c['by_relation'].items()} == {'(no relation)': 1, 'no finding': 1, 'no passing finding': 1},
          c['by_relation'])
    check('tables with an s run counted', rep['s']['tables_with_run'] == 2, rep['s'])
    check('complete passes of their staged prompts are used', rep['b1']['passes_used'] == 3
          and rep['b1']['passes_left_out'] == 0, rep['b1'])
    check('B1 replies hold B1 rows unchanged', labels(Path(tmp) / 'd_b1_replies.jsonl') == {
        s: b for _i, (_d, rows) in TABLES.items() for s, _sl, b, _g, _q in rows})
    check('replies digest in the report', rep['replies_sha256'] == hashlib.sha256(
        (Path(tmp) / 'd_replies.jsonl').read_bytes()).hexdigest())
    check('printed lines carry no statement id', not any(s in text for s in EXPECTED), text)
    keys = sorted((Path(tmp) / 'work_d' / 'keys').glob('key_*.json'))
    k = json.loads(keys[0].read_text(encoding='utf-8'))
    check('dev keys in b3_read form (benchmark, document, items with rule and gold)',
          len(keys) == 3 and k['benchmark'] == 'scitab' and k['document'].endswith('.md')
          and set(k['items'][0]) == {'item_id', 'rule_id', 'gold'}, k)
    row = {'labels': ['supports', 'refutes', NEI], 'undecided': NEI, 'gold': 'refutes', 'document': TEXT}
    j = score_dev.judge(row, json.dumps({'label': AB}))
    check('an ABSTAIN reply is unreadable for score_dev (counted wrong)', not j['readable'] and not j['correct'], j)


def test_left_out(tmp):
    build(tmp, prompts_ok=False)
    code, text = run(tmp, 'lo')
    rep = json.loads((Path(tmp) / 'lo.json').read_text(encoding='utf-8'))
    check('a pass not of its staged prompts is left out and counted', code == 0 and rep['b1']['passes_left_out'] == 3
          and rep['b1']['passes_used'] == 0, rep['b1'])


def test_refusals(tmp):
    t = build(tmp)
    code, _ = run(tmp, 'd')
    code2, text = run(tmp, 'd')
    check('outputs are written once', code == 0 and code2 == 2 and 'exists' in text, text)
    # a context file that differs between the two staged folders
    p = t / 'b1_staged' / 'it_a' / 'workload' / 'context' / 'dA.md'
    p.write_text(TEXT + ' ', encoding='utf-8')
    code, text = run(tmp, 'ctx')
    check('a context file differing between B3 and B1 staged folders is refused', code == 2 and 'context' in text, text)
    p.write_text(TEXT, encoding='utf-8')
    # an s score file missing a statement
    s = json.loads((t / 's_score.json').read_text(encoding='utf-8'))
    (t / 's_score.json').write_text(json.dumps({'items': s['items'][:-1]}), encoding='utf-8')
    code, text = run(tmp, 'miss')
    check('an s score file missing a statement is refused', code == 2 and 'differ' in text, text)
    (t / 's_score.json').write_text(json.dumps(s), encoding='utf-8')
    # another gold
    s2 = {'items': [dict(r, gold='refutes' if r['item_id'] == 's1' else r['gold']) for r in s['items']]}
    (t / 's_score.json').write_text(json.dumps(s2), encoding='utf-8')
    code, text = run(tmp, 'gold')
    check('an s gold differing from eval.jsonl is refused', code == 2 and 'gold' in text, text)
    (t / 's_score.json').write_text(json.dumps(s), encoding='utf-8')
    # no quote field in any s run
    for bus in (t / 's_results').rglob('agent_bus.jsonl'):
        body = json.loads(bus.read_text(encoding='utf-8'))
        for f in body['body']['payload']['items']:
            f.pop('quote', None)
        bus.write_text(json.dumps(body) + '\n', encoding='utf-8')
    code, text = run(tmp, 'noq')
    check('no quote field in the s runs: (d) not scored, refused', code == 2 and 'no quote fields' in text, text)
    # a work folder that is not empty
    w = t / 'work_full'
    w.mkdir()
    (w / 'x').write_text('x')
    code, text = run(tmp, 'full')
    check('a work folder that is not empty is refused', code == 2 and 'work folder' in text, text)


def test_real_b1_path(tmp):
    """b1_floor_v2.b1_arm_v2 itself on the fixture's keys and set file, the pass reader replaced by fixture rows (no
    reply file exists): the dev keys, the set file, judge_read.label_rows, the scorer and choose_group run for real."""
    import judge_read
    import pair_judge
    build(tmp)
    rows = {s: (doc, b) for _i, (doc, rs) in TABLES.items() for s, _sl, b, _g, _q in rs}
    clean = {s: (doc, b if b != AB else 'refutes') for s, (doc, b) in rows.items()}
    raw = [{'document_id': doc, 'item_id': s, 'group': g, 'benchmark': 'scitab', 'label': b, 'abstain': False}
           for g in ('judge_direct', 'judge_reason') for s, (doc, b) in sorted(clean.items())]
    old = (pair_judge.finished_pass, judge_read.b1_rows)
    pair_judge.finished_pass = lambda prompts, run: (None, None, None)
    seen = {'n': 0}

    def b1_rows(value, seen_rows, records):
        seen['n'] += 1
        return raw if seen['n'] == 1 else []
    judge_read.b1_rows = b1_rows
    try:
        code, text = run(tmp, 'real', b1=None)
    finally:
        pair_judge.finished_pass, judge_read.b1_rows = old
    check('the real B1 arm runs on the dev keys and set file (gold through the scorer equals eval gold)', code == 0, text)
    if code == 0:
        got = labels(Path(tmp) / 'real_b1_replies.jsonl')
        check('B1 labels read back through the scorer', got == {s: b for s, (_d, b) in clean.items()}, got)


def neutralised(name, patch, test):
    """The guard neutralised: the check must fail; restored: it must pass."""
    before = len(FAILED)
    undo = patch()
    with tempfile.TemporaryDirectory() as tmp:
        with redirect_stdout(io.StringIO()):
            test(tmp)
    undo()
    fails_when_off = len(FAILED) > before
    del FAILED[before:]
    check('neutralised guard fails: ' + name, fails_when_off)


def _swap(obj, attr, value):
    old = getattr(obj, attr)
    setattr(obj, attr, value)
    return lambda: setattr(obj, attr, old)


def main():
    for test in (test_compose, test_left_out, test_refusals, test_real_b1_path):
        with tempfile.TemporaryDirectory() as tmp:
            test(tmp)
    # guards neutralised once each
    neutralised('the quote gate (every item passes)', lambda: _swap(qr, 'build_quote_arm', (lambda f=qr.build_quote_arm: (
        lambda system, b1, labels, passes, relations=None: f(system, b1, labels, {i: True for i in passes}, relations)))()),
        test_compose)
    neutralised('the context comparison', lambda: _swap(ac, 'world', (lambda f=ac.world: (
        lambda e, i, s, b: f(e, i, s, s)))()), test_refusals)
    neutralised('the pass precheck', lambda: _swap(ac, 'sha256', (lambda f=ac.sha256: (
        lambda p: '0' * 64 if str(p).endswith('replay_prompts.json') else f(p)))()), test_left_out)
    with tempfile.TemporaryDirectory() as tmp:
        test_compose(tmp)
    with tempfile.TemporaryDirectory() as tmp:
        test_refusals(tmp)
    try:
        undo = _swap(ac, 'QUOTE_READ_SHA256', '0' * 64)
        try:
            ac.pins()
            pin_ok = False
        except ac.Refused:
            pin_ok = True
        finally:
            undo()
        ac.pins()
        check('the module pins refuse other bytes and pass the pinned ones', pin_ok)
    except ac.Refused as exc:
        check('the module pins pass on the pinned bytes', False, exc)
    print('%d checks, %d failed' % (COUNT[0], len(FAILED)))
    print('RESULT: %s' % ('PASS' if not FAILED else 'FAIL'))
    return 0 if not FAILED else 1


if __name__ == '__main__':
    sys.exit(main())
