"""Writes run_causal_score.py (role C's one pinned runner for the causal local arms scoring) with every path and
expected value written out literally. --root and --expect let the dry run write a copy over a synthetic tree; the
real runner is written with the defaults. Usage:
    py -3.12 -I -X utf8 make_runner.py --out run_causal_score.py
    py -3.12 -I -X utf8 make_runner.py --out DRY/run_causal_score.py --root DRY/RR --expect DRY/expect.json"""
import argparse, json

REAL_ROOT = '<USER_HOME>/local/shimmer-roles'
REAL_EXPECT = {
    'inputs': [
        ['_xfer/lead_to_C/causal_score/causal_b1_digest_gate.py', 4591, '696b1ad9cbf850ddbdec446d20a5031c88304a2335827ca9772069ecb525972c'],
        ['_xfer/lead_to_C/causal_score/causal_b1_replies_digest.py', 6639, '477e71db353b44a1264d37f5e38966f3d4c06aaa2765b07dd3815ccfa551cc38'],
        ['_xfer/lead_to_C/causal_score/code/code.tar.gz', 2446517, '52a56ace1bdd4f5fef08f753c6a88a42e3aef17888b9950ca12e3a3f4f8e1cb2'],
        ['_xfer/lead_to_C/causal_score/E/staged/staged_digests.json', 19198, '92d3653c5cbf9c8d1328fc380828dd593e29f37f9b995c5aed39827968dd8d9d'],
        ['_xfer/lead_to_C/causal_score/E/E_REPLIES_DIGESTS.txt', 63325, 'a00a2d6fd6b36f51b872f27d574cbb867bc76c0300a328e6dad0764eb5150ed0'],
        ['_xfer/lead_to_C/causal_score/E/CAUSAL_E_RUNS_MANIFEST.json', 582, 'ee8b5704b3d42bdb39e89fa9df1b51c39d53081acf76ebb3d772eee7eba80db1'],
    ],
    'b1_list_sha256': 'afdb04201a97b349f7898f7806923ea10bec789b35ba94ba671e88c15b473526',
    'b1_runs': {'m1': 'light-20261203T014002-7eef5b61', 'm2': 'light-20261203T014032-7eef5b61'},
    'e_runs': {'m1': 'light-20261203T112558-35ecbe91', 'm2': 'light-20261203T113129-35ecbe91'},
    # NOT VERIFIED (role folders were not opened): the build folders and sample files role B hands to C, named as
    # CAUSAL_PROBE_ROLE_B.md section 5 and CAUSAL_PROBE_ROLE_C.md section 1 name them; the lead confirms before placing.
    'builds': {'cladder': '_xfer/B_to_C/cladder_probe', 'corr2cause': '_xfer/B_to_C/corr2cause_probe'},
    'samples': {'cladder': '_xfer/B_to_C/cladder_sample.json', 'corr2cause': '_xfer/B_to_C/corr2cause_sample.json'},
    'expect_counts': {'cladder': 144, 'corr2cause': 125},
}
# the rows module is placed beside the other scripts; its size and SHA-256 are read from the file given by
# --rows-module at generation time and written into INPUTS literally
ROWS_REL = '_xfer/lead_to_C/causal_score/causal_score_rows.py'
# The code tar of the E pass holds no tools/chance_test.py, which beta_read (imported by fallback_read, imported by
# the pinned quote_read, the composition rule) needs; the runner adds the blob of 35ecbe91 into the code tree.
CHANCE_REL = '_xfer/lead_to_C/causal_score/code_extra/chance_test.py'
CHANCE_SHA256 = 'ac360e3e983f0bf048d689166fd90cc0830b032906a8ab5fa273c49d45ea8061'   # git show 35ecbe91:tools/chance_test.py, 5010 bytes, LF
PINS = [
    ['scripts/causal_engine.py', '0643ceab6091ebc166541a20eba2ea0c0a6ad66a1dc716f76e5afdb93b933129'],
    ['benchmark/baselines/causal_probe.py', '51f4a3d2a8eafbd6154cff30aba5dd1e7786fd58a8dd5e9d6c601629e5aeb76d'],
    ['benchmark/baselines/causal_probe_prompt.json', '459e16e1394a972420141935efbb344d2f73afd3f76d2eb99d0011e7dbfe172d'],
    ['benchmark/baselines/b1_prompt.json', '1ae97a76503bf068df30e83ed700c6bcafc1987e9c1de1bb5065a5445d6ae0ee'],
    ['benchmark/baselines/bare_model.py', '98bf35e64e22c32f20fe47ccfb2c62e4186f11fd6af50efd68a82ba0687ed0ee'],
    ['benchmark/adapters/common/mapping.py', '152ed99ce212a0a8e5324f4a3d3402a1d6897f44195674cdd09c254bc6dfd321'],
    ['benchmark/adapters/common/metrics.py', 'c5c17d9bbb9641942cf4350b07b514bb9b0d63d8215ec9e2bc886db74a33bd38'],
    ['benchmark/adapters/common/cli.py', '3bc733659d36adc91dbf39aad425275f7e35cc526dbab03be7d39b5f1b220ada'],
    ['benchmark/adapters/common/compare.py', 'ad6dc56ade199bb82d5e6f25615371fd2f70d018e380a4aea3af4ad38d127396'],
    ['benchmark/adapters/cladder/adapter.py', '31b4e91f8aa9a8ec76f006a28a008453ca7c2c78e26ee8f251c90f635d31802d'],
    ['benchmark/adapters/corr2cause/adapter.py', '4006ef95e28c7028d6813b76b1668dfb3f188a5a60f5308d07bdc5989c41a9fa'],
    ['scripts/reply_records.py', '7815a79ade54c8296bc2cdbd905dd8230a5e841c023226884955010f8de4fab5'],
    ['benchmark/baselines/quote_read.py', 'dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc'],
    ['benchmark/baselines/causal_quote_gate.py', 'd60de2f86cde83470ec9b45d4108985ad66af91fae8743f66c0ebac31d7414b9'],
    ['benchmark/baselines/budgeted_score.py', 'a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34'],
    ['scripts/shimmer_system.py', 'd18bb6c32d605a14c2b143cdfd33ac2d3ab1e93ed2ce5fb2a1c0332e4739bd4c'],
    ['config/shimmer_system.json', 'dc83e722791db18e6ba503ff39782832a525e603a9297986477a20e3edd81a50'],
    # the composition rule's own imports (quote_read -> fallback_read -> beta_read, gate_score, score_negotiation),
    # hashed from the 35ecbe91 code tar (CRLF folded)
    ['benchmark/baselines/fallback_read.py', '21a7f2eee75b76a47ae59b1950ab5a15bcf58020facec9b5182288dc6d5d6ffa'],
    ['benchmark/baselines/beta_read.py', 'eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67'],
    ['benchmark/baselines/gate_score.py', '74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957'],
    ['tools/score_negotiation.py', '53125b389ae8129c02adb5ccd850fe0f6c6419e6626590d84c942e6d1a18cc22'],
    ['tools/chance_test.py', 'ac360e3e983f0bf048d689166fd90cc0830b032906a8ab5fa273c49d45ea8061'],
]
B1_ITEMS = [('m1', 'cb1_m1a'), ('m1', 'cb1_m1b'), ('m1', 'cb1_m1c'), ('m2', 'cb1_m2a'), ('m2', 'cb1_m2b'), ('m2', 'cb1_m2c')]
E_ITEMS = [('m1', 'cs2_m1' + c) for c in 'abcdefghi'] + [('m2', 'cs2_m2' + c) for c in 'abcdefghi']

TEMPLATE = r'''"""Role C's one pinned runner for the causal local arms scoring (B1, E retry, QS). Generated by make_runner.py;
every path and expected value is written out below; nothing is computed from a folder listing. Run once:
    py -3.12 -X utf8 "<this file>"
It prints and records counts, digests, exit codes and aggregate figures only. Full step output (stderr included)
stays in WORK; the hand-back HB holds exit codes, the tools' own printed counts and the builder-safe summary
(benchmark/baselines/causal_score_rows.py summary: no item id, text, reply or reason by kind).
Exit 0 complete, 2 stopped at an integrity check, 3 incomplete (a scoring step failed)."""
import datetime, hashlib, json, os, subprocess, sys, tarfile

INPUTS = __INPUTS__
PINS = __PINS__
CODE_TAR = __CODE_TAR__
CODE_EXTRA = __CODE_EXTRA__
WORK = __WORK__
CODE = __CODE__
STEPS_LOG = __STEPS_LOG__
HB = __HB__
STOPPED = __STOPPED__
B1_GATE = __B1_GATE__
E_DIGEST = __E_DIGEST__
E_COMPARE = __E_COMPARE__
JUDGE = __JUDGE__
SCORE = __SCORE__
SUMMARY = __SUMMARY__
MUST_NOT_EXIST = __MUST_NOT_EXIST__
records = []


def now():
    return datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %z')


def sha(path, fold=False):
    data = open(path, 'rb').read()
    return hashlib.sha256(data.replace(b'\r\n', b'\n') if fold else data).hexdigest()


def log(rec):
    records.append(rec)
    with open(STEPS_LOG, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec, sort_keys=True) + '\n')
    print(rec['step'], rec.get('status'), rec.get('exit'))


def run(step, argv, out_name):
    p = subprocess.run(argv, capture_output=True, text=True, encoding='utf-8', errors='replace')
    with open(out_name, 'x', encoding='utf-8') as f:
        f.write('argv ' + json.dumps(argv) + '\nexit %d\n--- stdout\n%s\n--- stderr\n%s\n' % (p.returncode, p.stdout, p.stderr))
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()][:40]
    log({'step': step, 'exit': p.returncode, 'status': 'ok' if p.returncode == 0 else 'nonzero', 'stdout': lines})
    return p.returncode, lines


def finish(status, code):
    hb = {'status': status, 'time': now(), 'runner_steps': records}
    target = STOPPED if code == 2 else HB
    with open(target, 'x', encoding='utf-8') as f:
        json.dump(hb, f, indent=1, sort_keys=True)
    print('status', status, 'written', os.path.basename(target))
    sys.exit(code)


def main():
    print('start', now())
    for p in MUST_NOT_EXIST:
        if os.path.exists(p):
            print('stop: exists already:', os.path.basename(p))
            sys.exit(2)
    os.makedirs(CODE)
    log({'step': 'start', 'status': 'ok', 'time': now()})
    bad = []
    for path, size, want in INPUTS:
        got = (os.path.getsize(path), sha(path)) if os.path.isfile(path) and not os.path.islink(path) else (None, None)
        if got != (size, want):
            bad.append({'file': os.path.basename(path), 'size': got[0], 'sha256': got[1], 'expected_sha256': want})
    log({'step': 'inputs', 'status': 'ok' if not bad else 'differs', 'checked': len(INPUTS), 'differs': bad})
    if bad:
        finish('stopped: inputs differ', 2)
    with tarfile.open(CODE_TAR) as t:
        t.extractall(CODE, filter='data')
    for src, dest in CODE_EXTRA:
        with open(src, 'rb') as f, open(dest, 'xb') as g:
            g.write(f.read())
    pin_bad = []
    for rel, path, want in PINS:
        got = sha(path, fold=True) if os.path.isfile(path) else None
        if got != want:
            pin_bad.append({'file': rel, 'sha256': got, 'expected': want})
    log({'step': 'pins', 'status': 'ok' if not pin_bad else 'differs', 'checked': len(PINS), 'differs': pin_bad})
    if pin_bad:
        finish('stopped: pinned files differ', 2)
    gate_exit, _ = run('b1_digest_gate', B1_GATE, os.path.join(WORK, 'step_b1_digest_gate.txt'))
    e_exit, e_lines = run('e_digest', E_DIGEST, os.path.join(WORK, 'step_e_digest.txt'))
    e_equal = None
    if e_exit == 0:
        mine_list, given_list, mine_man, given_man = (sha(p) for p in E_COMPARE)
        printed = dict(ln.split(' ', 1) for ln in e_lines if ln.startswith(('list_sha256 ', 'manifest_sha256 ')))
        e_equal = (mine_list == given_list == printed.get('list_sha256') and mine_man == given_man == printed.get('manifest_sha256'))
        log({'step': 'e_digest_compare', 'status': 'equal' if e_equal else 'differs', 'my_list': mine_list,
             'delivered_list': given_list, 'my_manifest': mine_man, 'delivered_manifest': given_man})
    for arm, item, argv in JUDGE:
        run('judge_%s_%s' % (arm, item), argv, os.path.join(WORK, 'step_judge_%s_%s.txt' % (arm, item)))
    judged_ok = sum(1 for r in records if r['step'].startswith('judge_') and r['exit'] == 0)
    log({'step': 'judged', 'status': 'counts', 'b1_gate_exit': gate_exit, 'e_digest_exit': e_exit, 'e_equal_to_delivered': e_equal,
         'judge_items_ok': judged_ok, 'judge_items': len(JUDGE), 'qs_blocked_by_gate': gate_exit != 0})
    if gate_exit != 0:
        finish('stopped: the B1 replies digest gate did not pass; no composition (prereg note B4)', 2)
    if e_equal is not True:
        finish('stopped: the E replies digest differs from the delivered one (R2)', 2)
    if judged_ok != len(JUDGE):
        finish('stopped: %d of %d staged items judged' % (judged_ok, len(JUDGE)), 2)
    for step, argv in SCORE:
        code, _ = run(step, argv, os.path.join(WORK, 'step_%s.txt' % step))
        if code != 0:
            finish('incomplete: scoring step %s exit %d' % (step, code), 3)
    with open(SUMMARY, encoding='utf-8') as f:
        summary = json.load(f)
    log({'step': 'summary', 'status': 'ok', 'summary_sha256': sha(SUMMARY), 'summary': summary})
    finish('complete', 0)


if __name__ == '__main__':
    main()
'''


def build(root, expect):
    IN = root + '/_xfer/lead_to_C/causal_score'
    B1L = root + '/_xfer/R_to_C/causal_b1_local'
    WORK = root + '/C/causal_score'
    CODE = WORK + '/code'
    HBD = root + '/_handoff'
    PY = ['py', '-3.12', '-I', '-X', 'utf8']
    inputs = [[root + '/' + rel, size, h] for rel, size, h in expect['inputs']]
    pins = [[rel, CODE + '/' + rel, h] for rel, h in PINS]
    b1r, er = expect['b1_runs'], expect['e_runs']
    gate = PY + [IN + '/causal_b1_digest_gate.py', '--run', 'm1=' + B1L + '/m1/' + b1r['m1'], '--run', 'm2=' + B1L + '/m2/' + b1r['m2'],
                 '--expect', expect['b1_list_sha256'], '--digest-script', IN + '/causal_b1_replies_digest.py']
    edig = PY + [IN + '/causal_b1_replies_digest.py', '--run', 'm1=' + IN + '/E/m1/' + er['m1'], '--run', 'm2=' + IN + '/E/m2/' + er['m2'],
                 '--out-list', WORK + '/E_REPLIES_DIGESTS.txt', '--out-manifest', WORK + '/CAUSAL_E_RUNS_MANIFEST.json']
    ecmp = [WORK + '/E_REPLIES_DIGESTS.txt', IN + '/E/E_REPLIES_DIGESTS.txt', WORK + '/CAUSAL_E_RUNS_MANIFEST.json', IN + '/E/CAUSAL_E_RUNS_MANIFEST.json']
    judge = []
    for m, item in B1_ITEMS:
        judge.append(['b1', item, PY + [CODE + '/benchmark/baselines/causal_probe.py', 'judge',
                      '--prompts', B1L + '/staged/' + item + '/b1/replay_prompts.json',
                      '--run', B1L + '/' + m + '/' + b1r[m] + '/results/evidence/' + item + '/B1/b1/causal',
                      '--out', WORK + '/judged/b1/' + item]])
    for m, item in E_ITEMS:
        judge.append(['e', item, PY + [CODE + '/benchmark/baselines/causal_probe.py', 'judge',
                      '--prompts', IN + '/E/staged/' + item + '/b1/replay_prompts.json',
                      '--run', IN + '/E/' + m + '/' + er[m] + '/results/evidence/' + item + '/B1/b1/causal',
                      '--out', WORK + '/judged/e/' + item]])
    # the scoring steps (causal_score_rows.py, the adapters, budgeted_score.py), every argument literal
    ROWS = PY + [IN + '/causal_score_rows.py', '--code', CODE]
    builds = {s: root + '/' + p for s, p in expect['builds'].items()}
    samples = {s: root + '/' + p for s, p in expect['samples'].items()}
    b1_pairs = [(B1L + '/staged/' + item + '/b1/replay_prompts.json',
                 B1L + '/' + m + '/' + b1r[m] + '/results/evidence/' + item + '/B1/b1/causal') for m, item in B1_ITEMS]
    e_pairs = [(IN + '/E/staged/' + item + '/b1/replay_prompts.json',
                IN + '/E/' + m + '/' + er[m] + '/results/evidence/' + item + '/B1/b1/causal') for m, item in E_ITEMS]
    score = [['merge', ROWS + ['merge'] + [x for _m, item in B1_ITEMS for x in ('--b1-judged', WORK + '/judged/b1/' + item)]
              + [x for _m, item in E_ITEMS for x in ('--e-judged', WORK + '/judged/e/' + item)] + ['--out', WORK + '/merged']],
             ['replies_b1', ROWS + ['replies', '--form', 'b1'] + [x for p, r in b1_pairs for x in ('--pair', p + '=' + r)]
              + ['--out', WORK + '/replies_b1.json']],
             ['replies_e', ROWS + ['replies', '--form', 'fields'] + [x for p, r in e_pairs for x in ('--pair', p + '=' + r)]
              + ['--out', WORK + '/replies_e.json']]]
    for s in ('cladder', 'corr2cause'):
        D = WORK + '/score/' + s
        AD = PY + [CODE + '/benchmark/adapters/' + s + '/adapter.py']
        score += [
            ['scope_' + s, ROWS + ['scope', '--set', s, '--items', builds[s] + '/items.json']
             + [x for p, _r in b1_pairs for x in ('--b1-prompts', p)] + [x for p, _r in e_pairs for x in ('--e-prompts', p)]
             + ['--expect', str(expect['expect_counts'][s]), '--out-items', D + '/items.json', '--out-scope', D + '/scope.json']],
            ['label_b1_' + s, AD + ['label', '--items', D + '/items.json', '--arm', 'B1', '--runs', WORK + '/merged/b1',
                                   '--out', D + '/b1_labels.json']],
            ['label_e_' + s, AD + ['label-fields', '--items', D + '/items.json', '--answers', WORK + '/merged/answers_' + s + '.json',
                                  '--out', D + '/e_labels.json']],
            ['rows_' + s, ROWS + ['rows', '--set', s, '--items', D + '/items.json', '--bundles', builds[s],
                                 '--b1-labels', D + '/b1_labels.json', '--e-labels', D + '/e_labels.json',
                                 '--b1-replies', WORK + '/replies_b1.json', '--e-replies', WORK + '/replies_e.json', '--out-dir', D]],
            ['compare_qs_' + s, AD + ['compare', '--a', D + '/qs_scored.json', '--b', D + '/b1_scored.json', '--bundles', builds[s],
                                     '--out', D + '/compare_qs.json']],
            ['compare_e_' + s, AD + ['compare', '--a', D + '/e_scored.json', '--b', D + '/b1_scored.json', '--bundles', builds[s],
                                    '--out', D + '/compare_e.json']]]
        for a in ('b1', 'e', 'qs'):
            score.append(['report_%s_%s' % (a, s), AD + ['report', '--labels', D + '/%s_scored.json' % a, '--bundles', builds[s],
                                                         '--population', samples[s], '--out', D + '/report_%s.json' % a]])
        score.append(['budgeted_' + s, PY + [CODE + '/benchmark/baselines/budgeted_score.py', 'score', '--rows', D + '/budgeted_rows.jsonl',
                                             '--seed', '20261202', '--gold-upper-bound', '--out', D + '/budgeted.json']])
    S = WORK + '/score/'
    for arm in ('QS', 'E'):
        a = arm.lower()
        score.append(['decide_' + a, ROWS + ['decide', '--arm', arm]
                      + [x for s in ('cladder', 'corr2cause') for x in ('--compare', s + '=' + S + s + '/compare_' + a + '.json')]
                      + [x for s in ('cladder', 'corr2cause') for x in ('--scope', s + '=' + S + s + '/scope.json')]
                      + [x for s in ('cladder', 'corr2cause') for x in ('--rows-counts', s + '=' + S + s + '/rows_counts.json')]
                      + ['--out', S + 'decision_' + a + '.json']])
    summary_path = WORK + '/causal_score_summary.json'
    score.append(['summary', ROWS + ['summary']
                  + [x for s in ('cladder', 'corr2cause') for x in ('--set', s + '=' + S + s)]
                  + [x for s in ('cladder', 'corr2cause') for x in ('--bundles', s + '=' + builds[s])]
                  + [x for s in ('cladder', 'corr2cause') for x in ('--population', s + '=' + samples[s])]
                  + ['--decision', 'QS=' + S + 'decision_qs.json', '--decision', 'E=' + S + 'decision_e.json']
                  + [x for s in ('cladder', 'corr2cause') for x in ('--budgeted', s + '=' + S + s + '/budgeted.json')]
                  + ['--merge-counts', WORK + '/merged/merge_counts.json', '--out', summary_path]])
    sub = {'__INPUTS__': inputs, '__PINS__': pins, '__CODE_TAR__': IN + '/code/code.tar.gz', '__WORK__': WORK, '__CODE__': CODE,
           '__STEPS_LOG__': WORK + '/runner_steps.jsonl', '__HB__': HBD + '/CCAUSAL_SCORE.json',
           '__STOPPED__': HBD + '/CCAUSAL_SCORE_STOPPED.json', '__B1_GATE__': gate, '__E_DIGEST__': edig,
           '__E_COMPARE__': ecmp, '__JUDGE__': judge, '__SCORE__': score, '__SUMMARY__': summary_path,
           '__CODE_EXTRA__': [[root + '/' + CHANCE_REL, CODE + '/tools/chance_test.py']],
           '__MUST_NOT_EXIST__': [WORK, HBD + '/CCAUSAL_SCORE.json', HBD + '/CCAUSAL_SCORE_STOPPED.json']}
    text = TEMPLATE
    for k, v in sub.items():
        text = text.replace(k, json.dumps(v, indent=1) if isinstance(v, list) else json.dumps(v))
    return text


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--root', default=REAL_ROOT)
    ap.add_argument('--expect')
    ap.add_argument('--rows-module', required=True, help='the causal_score_rows.py that is placed at ROWS_REL')
    ap.add_argument('--chance-test', required=True, help='tools/chance_test.py of 35ecbe91, placed at CHANCE_REL')
    a = ap.parse_args()
    exp = json.load(open(a.expect, encoding='utf-8')) if a.expect else dict(REAL_EXPECT)
    rows_bytes = open(a.rows_module, 'rb').read()
    chance_bytes = open(a.chance_test, 'rb').read()
    if __import__('hashlib').sha256(chance_bytes).hexdigest() != CHANCE_SHA256:
        raise SystemExit('the chance_test.py given is not the 35ecbe91 blob')
    exp['inputs'] = [i for i in exp['inputs'] if i[0] not in (ROWS_REL, CHANCE_REL)] + [
        [ROWS_REL, len(rows_bytes), __import__('hashlib').sha256(rows_bytes).hexdigest()],
        [CHANCE_REL, len(chance_bytes), CHANCE_SHA256]]
    data = build(a.root.replace('\\', '/'), exp).encode('utf-8')
    with open(a.out, 'xb') as f:
        f.write(data)
    print('wrote', a.out, len(data), hashlib_sha := __import__('hashlib').sha256(data).hexdigest())
