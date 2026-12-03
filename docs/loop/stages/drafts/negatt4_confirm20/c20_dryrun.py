"""End-to-end dry run of the attempt 4 confirmation tooling on fixtures: no network, no provider, no machine, no model
(LAUNCH_STEPS steps 3 to 10 in miniature, generalised from nd36c2_dryrun.py). Order as the real run:

 1. fixture code tree at C2 (its coherent2 variant), 40 invented val40 items, 20 drawn (c20_fixture);
    the plan from c20_plan (3 machines at spend 733, ceiling 755);
 2. place: place_c20_build.py --dry-run against a fixture repository's branch (bundle made and verified, nothing in
    _xfer; the disk rule injected) and the start file written to a temp folder (CRLF);
 3. role S's build: c20_build.py on the fixture tree (a word count for the tokenizer) -> C20 hand-back;
 4. stage: c20_stage.py in its own process, the main checkout's real light_run item_list and bound reader over the
    fixture tree's files, into a fixture main folder's L2 (attempt 4's passes file copied byte for byte);
 5. specs: c20_specs.py --commit <fixture head> into L2/specs;
 6. rule 32: a wave before the gate refused; the smoke machine on fake_light_run.py; the reused gate
    (nd36c2_smoke.py gate --expect-prompts 1 --item s01) over fixture replies; the wave of 3 with the detached backstop,
    BACKSTOP.json read back.
Every step prints counts and digests only; RESULT PASS when every step held.

    py -3.12 -X utf8 c20_dryrun.py [--keep DIR]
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
ND = HERE.parent / 'nd36_c2'
sys.path[:0] = [str(HERE), str(ND)]
sys.dont_write_bytecode = True
import c20_fixture as fx  # noqa: E402
import c20_plan as pl  # noqa: E402
import test_c20_build as tb  # noqa: E402
import test_c20_launch as tl  # noqa: E402
import test_c20_place as tp  # noqa: E402
import test_nd36c2_plan_smoke as ts  # noqa: E402

DECISION = 'D-9999'


def step(results, label, ok, detail=''):
    results.append((label, bool(ok)))
    print('%s %s%s' % ('PASS' if ok else 'FAIL', label, '' if ok else ' :: %s' % str(detail)[-600:]), flush=True)
    return ok


def run(t):
    t = Path(t)
    r = []
    env = dict(os.environ, KMP_DUPLICATE_LIB_OK='TRUE', PYTHONDONTWRITEBYTECODE='1')
    os.environ.update(KMP_DUPLICATE_LIB_OK='TRUE')
    # 1
    w = tb.World(t / 'world')
    step(r, '1 fixture tree at C2 (head %s), variant %s, 40 val40 items, 20 drawn (%s)' % (
        w.head[:12], w.variant, fx.ids_sha(w.ids20)[:12]), True)
    plan = pl.build_plan(3, 733.0, 0.0, 755.0)
    sizes = ','.join(map(str, plan['sizes']))
    step(r, '1b plan: sizes %s on %d machines, caps fit %s' % (sizes, len(plan['machines']), plan['money']['fits']),
         plan['money']['fits'] and sizes == ','.join(map(str, tb.SIZES)), plan['money'])
    # 2
    c2 = tp.repo(t / 'repo')
    xfer = t / 'xfer'
    xfer.mkdir()
    (t / 'scratch').mkdir()
    pm = tp.load('place_c20_build.py')
    code, text = tp.call(pm, ['--c2', c2, '--variant', 'benchmark/baselines/fx_variant.json',
                              '--config-file-sha256', tp.FX_FILE, '--config-sha256', tp.CFG, '--sizes', sizes,
                              '--smoke-items', '1', '--ids-file-sha256', w.ids_file_sha,
                              '--expect-build-sha256', tp.sha_file(HERE / 'c20_build.py'),
                              '--expect-request-sha256', tp.sha_file(HERE / 'REQUEST_ROLE_S_C20_BUILD.md'),
                              '--main', str(t / 'repo'), '--xfer', str(xfer), '--scratch', str(t / 'scratch'),
                              '--dry-run'], tp.HELD)
    step(r, '2a place --dry-run: bundle made and verified, nothing in _xfer', code == 0 and not list(xfer.iterdir()), text)
    sw = tp.load('write_c20_build_start.py')
    (t / 'starts').mkdir()
    with redirect_stdout(io.StringIO()):
        code = sw.main(['--out-dir', str(t / 'starts')])
    raw = (t / 'starts' / 'start_s_c20_build.cmd').read_bytes()
    step(r, '2b start file written, CRLF only (%d bytes)' % len(raw), code == 0 and b'\n' not in raw.replace(b'\r\n', b''))
    # 3
    code, text, out, _work = w.attempt(tb.load(), 'build', **{'--sizes': sizes})
    hb = json.loads((out / 'C20_HANDBACK.json').read_text(encoding='utf-8')) if code == 0 else {}
    step(r, '3 role S build: %s' % (text.strip().splitlines() or [''])[-1][:160],
         code == 0 and [hb['prompts'][c]['items'] for c in plan['chunks']] == plan['sizes']
         and hb['prompts']['s01']['items'] == 1 and hb['items_inside_val40'] is True
         and hb['tokens']['max'] <= 26624 and hb['tokens']['max_new_tokens'] == 6144, text)
    # 4
    main = tl.fake_main(t / 'main', commit=w.head, staged_fixture=False)
    L2 = tl.L2_of(main)
    plan_path = t / 'PLAN.json'
    plan_path.write_text(json.dumps(plan), encoding='utf-8')
    done = subprocess.run([sys.executable, '-X', 'utf8', str(HERE / 'c20_stage.py'),
                           '--handback', str(out / 'C20_HANDBACK.json'), '--staged', str(L2 / 'staged'),
                           '--expect-ids-sha256', fx.ids_sha(w.ids20), '--main', str(tl.MAIN),
                           '--passes', str(L2 / 'passes_nval40.json'), '--prereg', str(t / 'passline.md'),
                           '--commit', w.head, '--bound-tree', str(w.tree),
                           '--expect-config-sha256', hb['config_sha256'], '--plan', str(plan_path)],
                          capture_output=True, text=True, encoding='utf-8', env=env, stdin=subprocess.DEVNULL)
    msg = (done.stdout + done.stderr).strip()
    step(r, '4 stage (real item_list, bound reader over the tree): %s' % (msg.splitlines() or [''])[-1][:200],
         done.returncode == 0 and (L2 / 'staged' / 'staged_digests.json').is_file(), msg)
    # 5
    sm = tl.load('c20_specs.py')
    code, text = tl.call(sm, ['--commit', w.head, '--decision', DECISION, '--out-dir', str(L2 / 'specs'),
                              '--main', str(main), '--plan', str(plan_path), '--config-path', w.variant,
                              '--config-sha256', hb['config_sha256']])
    step(r, '5 specs: %d machines + smoke + wave' % len(plan['machines']),
         code == 0 and sum(1 for x in text.splitlines() if x.startswith('C20_')) == len(plan['machines']) + 2, text)
    # 6
    sr = t / 'appdata' / 'shimmer_light'
    sr.mkdir(parents=True)
    (sr / 'fake_controls.json').write_text(json.dumps({'seconds': 120}), encoding='utf-8')
    lm = tl.load('c20_launch.py')
    dry = tl.dry(main, sr)
    code, text = tl.call(lm, ['wave', '--decision', DECISION] + dry)
    step(r, '6a rule 32: a wave before the smoke gate refused', code == 2 and 'rule 32' in text, text)
    code, text = tl.call(lm, ['launch', '--machine', 'smoke', '--decision', DECISION] + dry)
    step(r, '6b smoke machine launched, state checks held', code == 0 and 'checks held' in text, text)
    smoke_res = ts.fake_results(t / 'smoke_results', n_advice=1)
    sg = ts.load('nd36c2_smoke.py')
    code, text = ts.call(sg, ['gate', '--results', str(smoke_res), '--commit', w.head, '--records', str(L2 / 'launches'),
                              '--expect-prompts', '1', '--item', 's01'])
    step(r, '6c smoke gate (nd36c2_smoke.py reused, 1 prompt, item s01): exit %d' % code,
         code == 0 and (L2 / 'launches' / 'SMOKE_GATE.json').is_file(), text)
    code, text = tl.call(lm, ['wave', '--decision', DECISION, '--spacing-seconds', '2', '--within-wave-seconds', '0.5',
                              '--backstop-minutes', '0.4'] + dry)
    print(text.strip())
    step(r, '6d wave: m1 m2 m3 launched in one wave, state checks held, backstop scheduled',
         code == 0 and text.count('launched, state checks held') == 3 and (L2 / 'launches' / 'WAVE.json').is_file(), text)
    got = tl.wait_for(L2 / 'launches' / 'BACKSTOP.json', 60)
    bs = json.loads((L2 / 'launches' / 'BACKSTOP.json').read_text(encoding='utf-8')) if got else {}
    names = sorted(e['purpose'] for e in bs.get('terminated', []))
    step(r, '6e backstop at the first launch + 0.4 min ended the wave machines: %s' % names,
         {'c20-m1', 'c20-m2', 'c20-m3'} <= set(names), bs)
    time.sleep(2)
    return r


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--keep', default=None, help='a new folder to keep the dry run in (default: a temp folder)')
    a = ap.parse_args(argv)
    if a.keep:
        Path(a.keep).mkdir(parents=True, exist_ok=False)
        r = run(a.keep)
    else:
        with tempfile.TemporaryDirectory(prefix='c20_dry_', ignore_cleanup_errors=True) as t:
            r = run(t)
    ok = all(p for _, p in r)
    print('RESULT: %s (%d steps)' % ('PASS' if ok else 'FAIL', len(r)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
