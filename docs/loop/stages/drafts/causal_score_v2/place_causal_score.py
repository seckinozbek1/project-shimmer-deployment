"""Places role C's causal scoring request into a NEW folder _xfer\\lead_to_C\\causal_score: the request (cut at its
lead notes; WRITTEN, ANSWER_BY and RUNNER_SHA256 filled), the pinned runner, the B1 digest gate (696b1ad9), the digest
script (477e71db), the retry's code package (52a56ace, equal on both machines), the two retry run folders
(light_run_summary.json, plan.json, results/), the 18 cs2 staged prompts files and staged_digests.json (92d3653c),
and the lead's E digest list and manifest. Copy only: bytes copied, never parsed; exclusive create; any link
refused; every SHA-256 checked after the copy. Refuses (unless --dry-run) while the request holds TO_FILL.
--dry-run writes nothing."""
import datetime as dt, hashlib, os, shutil, sys
M = r'<USER_HOME>\local\shimmer-deployment'
RR = r'<USER_HOME>\local\shimmer-roles'
HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(RR, '_xfer', 'lead_to_C', 'causal_score')
OUTS = os.path.join(M, 'output', 'light_runs', 'CAUSAL_SHIMMER')
RUNS = {'m1': 'light-20261203T112558-35ecbe91', 'm2': 'light-20261203T113129-35ecbe91'}
STAGED = os.path.join(RR, '_xfer', 'B_to_lead_dev', 'CAUSAL_SHIMMER_RETRY', 'staged')
ITEMS = ['cs2_m1' + c for c in 'abcdefghi'] + ['cs2_m2' + c for c in 'abcdefghi']
B1L = os.path.join(RR, '_xfer', 'R_to_C', 'causal_b1_local')
B1_RUNS = {'m1': 'light-20261203T014002-7eef5b61', 'm2': 'light-20261203T014032-7eef5b61'}
B1_ITEMS = ['cb1_m1a', 'cb1_m1b', 'cb1_m1c', 'cb1_m2a', 'cb1_m2b', 'cb1_m2c']
PINS = {'runner': None,  # filled from the file itself and written into the request
        'gate': '696b1ad9cbf850ddbdec446d20a5031c88304a2335827ca9772069ecb525972c',
        'digest': '477e71db353b44a1264d37f5e38966f3d4c06aaa2765b07dd3815ccfa551cc38',
        'code': '52a56ace1bdd4f5fef08f753c6a88a42e3aef17888b9950ca12e3a3f4f8e1cb2',
        'staged_digests': '92d3653c5cbf9c8d1328fc380828dd593e29f37f9b995c5aed39827968dd8d9d',
        'e_list': 'a00a2d6fd6b36f51b872f27d574cbb867bc76c0300a328e6dad0764eb5150ed0',
        'e_manifest': 'ee8b5704b3d42bdb39e89fa9df1b51c39d53081acf76ebb3d772eee7eba80db1'}
dry = '--dry-run' in sys.argv


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def is_link(p):
    return os.path.islink(p) or os.path.isjunction(p)


def held(p, want, name):
    got = sha(p)
    if got != want:
        raise SystemExit('refused: %s hashes %s, not %s' % (name, got, want))


runner = os.path.join(HERE, 'run_causal_score_v2.py')
pairs = [(runner, os.path.join(DEST, 'run_causal_score.py')),
         (os.path.join(M, 'benchmark', 'baselines', 'causal_b1_digest_gate.py'), os.path.join(DEST, 'causal_b1_digest_gate.py')),
         (os.path.join(M, 'external', 's05', 'CAUSAL_B1', 'causal_b1_replies_digest.py'), os.path.join(DEST, 'causal_b1_replies_digest.py')),
         (os.path.join(OUTS, RUNS['m1'], 'code.tar.gz'), os.path.join(DEST, 'code', 'code.tar.gz')),
         (os.path.join(STAGED, 'staged_digests.json'), os.path.join(DEST, 'E', 'staged', 'staged_digests.json')),
         (os.path.join(HERE, 'lead_E', 'E_REPLIES_DIGESTS.txt'), os.path.join(DEST, 'E', 'E_REPLIES_DIGESTS.txt')),
         (os.path.join(HERE, 'lead_E', 'CAUSAL_E_RUNS_MANIFEST.json'), os.path.join(DEST, 'E', 'CAUSAL_E_RUNS_MANIFEST.json'))]
held(pairs[1][0], PINS['gate'], 'gate')
held(pairs[2][0], PINS['digest'], 'digest script')
held(pairs[3][0], PINS['code'], 'code package m1')
held(os.path.join(OUTS, RUNS['m2'], 'code.tar.gz'), PINS['code'], 'code package m2')
held(pairs[4][0], PINS['staged_digests'], 'staged_digests.json')
held(pairs[5][0], PINS['e_list'], 'E list')
held(pairs[6][0], PINS['e_manifest'], 'E manifest')
pairs.append((os.path.join(M, 'benchmark', 'baselines', 'causal_score_rows.py'), os.path.join(DEST, 'causal_score_rows.py')))
held(pairs[-1][0], '6e43d344a257ca8da699a2b269d145345d7af190e81c3dad98417c440459115e', 'causal_score_rows.py (D-1302)')
pairs.append((os.path.join(HERE, 'chance_test_35ecbe91.py'), os.path.join(DEST, 'code_extra', 'chance_test.py')))
held(pairs[-1][0], 'ac360e3e983f0bf048d689166fd90cc0830b032906a8ab5fa273c49d45ea8061', 'chance_test.py at 35ecbe91')
for m, rid in RUNS.items():
    run = os.path.join(OUTS, rid)
    for name in ('light_run_summary.json', 'plan.json'):
        pairs.append((os.path.join(run, name), os.path.join(DEST, 'E', m, rid, name)))
    base = os.path.join(run, 'results')
    for root, dirs, files in os.walk(base):
        for d in dirs:
            if is_link(os.path.join(root, d)):
                raise SystemExit('refused: link %s' % os.path.join(root, d))
        for f in files:
            src = os.path.join(root, f)
            pairs.append((src, os.path.join(DEST, 'E', m, rid, 'results', os.path.relpath(src, base))))
for item in ITEMS:
    pairs.append((os.path.join(STAGED, item, 'b1', 'replay_prompts.json'), os.path.join(DEST, 'E', 'staged', item, 'b1', 'replay_prompts.json')))
for src, dst in pairs:
    if not os.path.isfile(src) or is_link(src):
        raise SystemExit('refused: missing or link %s' % src)
# what the runner reads from the B1 copy placed at 09:47 (existence only, nothing copied or opened)
need_b1 = [os.path.join(B1L, m, r) for m, r in B1_RUNS.items()] + [os.path.join(B1L, 'staged', i, 'b1') for i in B1_ITEMS]
missing_b1 = [p for p in need_b1 if not os.path.isdir(p) or is_link(p)]
if missing_b1:
    raise SystemExit('refused: B1 copy incomplete (%d folders missing)' % len(missing_b1))
now = dt.datetime.now().astimezone()
st = lambda t: t.strftime('%Y-%m-%d %H:%M %z')
req = open(os.path.join(HERE, 'REQUEST_ROLE_C_CAUSAL_SCORE.md'), encoding='utf-8').read()
req = req[:req.index('## Notes for the lead')].rstrip() + '\n'
runner_sha = sha(runner)
req = req.replace('RUNNER_SHA256', runner_sha).replace('ANSWER_BY', st(now + dt.timedelta(minutes=45))).replace('WRITTEN', st(now))
assert '\u2014' not in req
todo = 'TO_FILL' in req
req_bytes = req.encode('utf-8')
if os.path.exists(DEST) or is_link(os.path.dirname(DEST)):
    raise SystemExit('refused: %s exists' % DEST)
total = sum(os.path.getsize(s) for s, _ in pairs) + len(req_bytes)
print('files', len(pairs) + 1, 'bytes', total, 'run results files', sum('results' in d for _, d in pairs),
      'staged prompts files', sum(d.endswith('replay_prompts.json') for _, d in pairs), 'B1 copy folders found', len(need_b1))
print('runner sha256', runner_sha, 'request sha256', hashlib.sha256(req_bytes).hexdigest(), 'request holds TO_FILL', todo)
if dry:
    raise SystemExit('dry run: nothing written')
if todo:
    raise SystemExit('refused: the request still holds TO_FILL')
os.makedirs(DEST)
with open(os.path.join(DEST, 'REQUEST_ROLE_C_CAUSAL_SCORE.md'), 'xb') as f:
    f.write(req_bytes)
for src, dst in pairs:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(src, 'rb') as a, open(dst, 'xb') as b:
        shutil.copyfileobj(a, b)
    assert sha(src) == sha(dst), dst
print('copied and checked', len(pairs) + 1, 'written', st(now))
