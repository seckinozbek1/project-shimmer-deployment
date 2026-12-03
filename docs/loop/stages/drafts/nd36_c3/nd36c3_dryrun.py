"""End-to-end dry run of the dev36 C2 rerun tooling (C2 steps added: plan, sizes and smoke flags, rule 32 smoke gate,
5-machine waves 3 + 1 and the late machine; C1 text follows), of the dev36 coherent rerun tooling on fixtures, no network, no provider, no machine, no model
(LAUNCH_STEPS of 3 Dec 2026 section 5 steps 5 to 11 in miniature). Order as the real run:

 1. fixture code tree from --commit (C1 by default: its own coherent variant and block file), 36 invented builds,
    five invented NAT3 prompts files naming 26 of them (nd36c3_fixture);
 2. place: place_nd36c3_build.py --dry-run against a fixture repository's branch (bundle made and verified, nothing in
    _xfer; the disk rule injected) and the start file written to a temp folder (CRLF);
 3. role S's build: nd36c3_build.py on the fixture tree (a word count for the tokenizer) -> ND36C3 hand-back;
 4. stage: nd36c3_stage.py in its own process, the main checkout's real light_run item_list and its real bound reader
    over the fixture tree's files, into a fixture main folder's L2 (the pinned files copied byte for byte);
 5. specs: nd36c3_specs.py --commit <fixture head> into L2/specs;
 6. launch: nd36c3_launch.py wave --dry-run with fake_light_run.py (spacing 2 s, backstop 0.2 minutes), the
    state checks, WAVE.json and the detached backstop; BACKSTOP.json read back.
Every step prints counts and digests only; RESULT PASS when every step held.

    py -3.12 -X utf8 nd36c3_dryrun.py [--commit C1_HASH] [--variant VARIANT_PATH] [--block BLOCK_PATH] [--keep DIR]
"""
import argparse
import io
import json
import os
import subprocess
import sys
import tempfile
import time
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import nd36c3_fixture as fx  # noqa: E402
import test_nd36c3_build as tb  # noqa: E402
import test_nd36c3_launch as tl  # noqa: E402
import test_nd36c3_place as tp  # noqa: E402
import test_nd36c3_plan_smoke as ts  # noqa: E402
import nd36c3_plan as pl  # noqa: E402

C1 = '8b0e1adb4b9f585686afb619b92ca6efcf96e28d'
VARIANT = 'benchmark/baselines/neg_advisor_prompt_att3base_coherent.json'
BLOCK = 'benchmark/baselines/neg_position_block_links.json'
DECISION = 'D-9999'


def hb_cfg(w):
    return w.digests(w.variant)[1]


def step(results, label, ok, detail=''):
    results.append((label, bool(ok)))
    print('%s %s%s' % ('PASS' if ok else 'FAIL', label, '' if ok else ' :: %s' % str(detail)[-600:]), flush=True)
    return ok


def run(t, a):
    t = Path(t)
    r = []
    env = dict(os.environ, KMP_DUPLICATE_LIB_OK='TRUE', PYTHONDONTWRITEBYTECODE='1')
    os.environ.update(KMP_DUPLICATE_LIB_OK='TRUE')
    # 1
    w = tb.World(t / 'world', a.commit, a.variant, a.block)
    step(r, '1 fixture tree at %s (head %s), variant %s (%s), 36 builds, P26 %s' % (
        a.commit[:12], w.head[:12], w.variant, 'fixture-written' if w.written else 'the commit\'s',
        fx.ids_sha(w.p26)[:12]), True)
    plan = pl.build_plan()
    sizes = ','.join(map(str, plan['sizes']))
    step(r, '1b plan: sizes %s on %d machines, last finish %.0f min, caps fit %s' % (
        sizes, len(plan['machines']), plan['last_finish_hi_min'], plan['money_wave']['fits']), plan['money_wave']['fits'])
    # 2
    c1 = tp.repo(t / 'repo')
    xfer = t / 'xfer'
    xfer.mkdir()
    (t / 'scratch').mkdir()
    pm = tp.load('place_nd36c3_build.py')
    code, text = tp.call(pm, ['--c1', c1, '--variant', 'benchmark/baselines/fx_variant.json',
                              '--block', 'benchmark/baselines/fx_block.json', '--p26-sha256', fx.ids_sha(w.p26),
                              '--config-file-sha256', tp.FX_FILE, '--config-sha256', hb_cfg(w),
                              '--expect-build-sha256', tp.sha_file(HERE / 'nd36c3_build.py'),
                              '--expect-request-sha256', tp.sha_file(HERE / 'REQUEST_ROLE_S_ND36C3R_BUILD.md'),
                              '--main', str(t / 'repo'), '--xfer', str(xfer), '--scratch', str(t / 'scratch'),
                              '--sizes', sizes, '--smoke-items', '2', '--old-config-sha256', 'ab' * 32,
                              '--dry-run'], tp.HELD)
    step(r, '2a place --dry-run: bundle made and verified, nothing in _xfer', code == 0 and not list(xfer.iterdir()), text)
    sw = tp.load('write_nd36c3_build_start.py')
    (t / 'starts').mkdir()
    with redirect_stdout(io.StringIO()):
        code = sw.main(['--out-dir', str(t / 'starts')])
    raw = (t / 'starts' / 'start_s_nd36c3r_build.cmd').read_bytes()
    step(r, '2b start file written, CRLF only (%d bytes)' % len(raw), code == 0 and b'\n' not in raw.replace(b'\r\n', b''))
    # 3
    code, text, out = w.attempt(tb.load(), 'build', **{'--sizes': sizes, '--smoke-items': '2', '--old-config-sha256': 'ab' * 32})
    hb = json.loads((out / 'ND36C3_HANDBACK.json').read_text(encoding='utf-8')) if code == 0 else {}
    if a.commit == C1:
        step(r, '3a C1 variant: file 58dab6bd, config digest 4cea2c30 (the recorded ones)',
             w.digests(w.variant) == (tp.C1_FILE, tp.C1_CFG), w.digests(w.variant))
    step(r, '3 role S build: %s' % (text.strip().splitlines() or [''])[-1][:160],
         code == 0 and [hb['prompts']['c%02d' % k]['items'] for k in range(1, len(plan['sizes']) + 1)] == plan['sizes']
         and hb['prompts']['s01']['items'] == 2
         and hb['tokens']['max'] <= 26624 and hb['tokens']['max_new_tokens'] == 6144, text)
    # 4
    main = tl.fake_main(t / 'main', commit=w.head, staged_fixture=False)
    L2 = main / 'external' / 's05' / 'NEG_DEV36_C3'
    (t / 'addendum.md').write_text('fixture addendum\n', encoding='utf-8')
    plan_path = t / 'PLAN.json'
    plan_path.write_text(json.dumps(plan), encoding='utf-8')
    done = subprocess.run([sys.executable, '-X', 'utf8', str(HERE / 'nd36c3_stage.py'),
                           '--handback', str(out / 'ND36C3_HANDBACK.json'), '--staged', str(L2 / 'staged'),
                           '--expect-ids-sha256', fx.ids_sha(w.p26), '--main', str(tl.MAIN),
                           '--passes', str(L2 / 'passes_ndev36.json'), '--prereg', str(t / 'addendum.md'),
                           '--commit', w.head, '--bound-tree', str(w.tree),
                           '--expect-config-sha256', hb['config_sha256'], '--plan', str(plan_path),
                           '--old-config-sha256', 'ab' * 32],
                          capture_output=True, text=True, encoding='utf-8', env=env, stdin=subprocess.DEVNULL)
    msg = (done.stdout + done.stderr).strip()
    step(r, '4 stage (real item_list, bound reader over the tree): %s' % (msg.splitlines() or [''])[-1][:200],
         done.returncode == 0 and (L2 / 'staged' / 'staged_digests.json').is_file(), msg)
    # 5
    sm = tl.load('nd36c3_specs.py')
    code, text = tl.call(sm, ['--commit', w.head, '--decision', DECISION, '--out-dir', str(L2 / 'specs'),
                              '--main', str(main), '--plan', str(plan_path), '--config-path', w.variant,
                              '--config-sha256', hb['config_sha256']])
    step(r, '5 specs: %d machines + smoke + wave' % len(plan['machines']),
         code == 0 and sum(1 for x in text.splitlines() if x.startswith('ND36C3_')) == len(plan['machines']) + 2, text)
    # 6 rule 32: the smoke machine, its results, the gate, then the waves
    sr = t / 'appdata' / 'shimmer_light'
    sr.mkdir(parents=True)
    (sr / 'fake_controls.json').write_text(json.dumps({'seconds': 120}), encoding='utf-8')
    lm = tl.load('nd36c3_launch.py')
    dry = ['--main', str(main), '--dry-run', '--fake-light-run', str(HERE / 'fake_light_run.py'), '--state-root', str(sr),
           '--state-wait-seconds', '20']
    code, text = tl.call(lm, ['wave', '--decision', DECISION] + dry)
    step(r, '6a rule 32: a wave before the smoke gate refused', code == 2 and 'rule 32' in text, text)
    code, text = tl.call(lm, ['launch', '--machine', 'smoke', '--decision', DECISION] + dry)
    step(r, '6b smoke machine launched, state checks held', code == 0 and 'checks held' in text, text)
    smoke_res = ts.fake_results(t / 'smoke_results')
    sg = ts.load('nd36c3_smoke.py')
    code, text = ts.call(sg, ['gate', '--results', str(smoke_res), '--commit', w.head, '--records', str(L2 / 'launches'),
                              '--expect-prompts', '2'])
    step(r, '6c smoke gate over the fixture replies: ' + (text.strip().splitlines() or [''])[-3][:60],
         code == 0 and (L2 / 'launches' / 'SMOKE_GATE.json').is_file(), text)
    code, text = tl.call(lm, ['wave', '--decision', DECISION, '--spacing-seconds', '2', '--within-wave-seconds', '0.5',
                              '--backstop-minutes', '0.4'] + dry)
    print(text.strip())
    step(r, '6d wave: m1 m2 m3 then m4 launched, state checks held, backstop scheduled, m5 named as the late machine',
         code == 0 and text.count('launched, state checks held') == 4 and 'm5 (planned at +40' in text
         and (L2 / 'launches' / 'WAVE.json').is_file(), text)
    got = tl.wait_for(L2 / 'launches' / 'BACKSTOP.json', 60)
    bs = json.loads((L2 / 'launches' / 'BACKSTOP.json').read_text(encoding='utf-8')) if got else {}
    names = sorted(e['purpose'] for e in bs.get('terminated', []))
    step(r, '6e backstop at the first launch + 0.4 min ended the wave machines (and the smoke machine if still up): %s' % names,
         set(['nd36c3-m1', 'nd36c3-m2', 'nd36c3-m3', 'nd36c3-m4']) <= set(names), bs)
    time.sleep(2)
    return r


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--commit', default=C1)
    ap.add_argument('--variant', default=VARIANT)
    ap.add_argument('--block', default=BLOCK)
    ap.add_argument('--keep', default=None, help='a new folder to keep the dry run in (default: a temp folder)')
    a = ap.parse_args(argv)
    if a.keep:
        Path(a.keep).mkdir(parents=True, exist_ok=False)
        r = run(a.keep, a)
    else:
        with tempfile.TemporaryDirectory(prefix='nd36c3_dry_', ignore_cleanup_errors=True) as t:
            r = run(t, a)
    ok = all(p for _, p in r)
    print('RESULT: %s (%d steps)' % ('PASS' if ok else 'FAIL', len(r)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
