"""Fixture proof of nd36c2_stage.py. A fixture hand-back is built by nd36c2_build.py (test_nd36c2_build.World: fixture
code tree, 36 invented builds, P26 of them), then staged: once in its own process with the main checkout's real
tools/loop/light_run.py item_list and its real bound reader (light_run.bound_declaration) over the fixture tree's
files (--bound-tree; read only, the staged folder in a temp folder), and in this process with a stub item_list for
the refusals.

Cases: the real item_list and bound reader read 9 light items c01 to c09 with 3,3,3,3,3,3,2,3,3 prompts, digests of
the hand-back, the passes file attempt 3's (405b1b1e); refused: another 26-item digest, no ND36C2_DONE.json, a prompts
file off its hand-back SHA-256, an existing staged folder, --commit not the hand-back's head, no --commit, a
hand-back with an old config digest, a hand-back without strategy_line on, another config digest than recorded, a largest prompt over 26,624 tokens,
an allowance other than 6,144; --commit reaches the bound reader;
neutralised: the D-1309 first sizes 2,3,4,... refuse the good hand-back, restored it stages.

    py -3.12 -X utf8 test_nd36c2_stage.py [--commit 814ce7f8 | C1] [--variant V] [--block B] [--main M]
"""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import nd36c2_fixture as fx  # noqa: E402
import test_nd36c2_build as tb  # noqa: E402

MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
SIZES = [3, 3, 3, 3, 3, 3, 2, 3, 3]
CHUNKS = ['c%02d' % k for k in range(1, 10)]
CONFIG = [None]      # the fixture hand-back's config digest, set in run()


def load(text=None):
    path = HERE / 'nd36c2_stage.py'
    spec = importlib.util.spec_from_file_location('nd36c2_stage_fx%d' % id(text), path)
    m = importlib.util.module_from_spec(spec)
    if text is None:
        spec.loader.exec_module(m)
    else:
        m.__file__ = str(path)
        exec(compile(text, str(path), 'exec'), m.__dict__)
    return m


def stub_item_list(staged, ids, passes, arms, declare=None):
    if declare is not None:
        assert declare(b'probe') == 'bound', 'the stager passed another reader'
    rows = []
    for i in ids:
        data = (Path(staged) / i / 'b1' / 'replay_prompts.json').read_bytes()
        rows.append({'id': i, 'files': {'replay_prompts.json': hashlib.sha256(data).hexdigest()},
                     'b1': {'replay': {'prompts_sha256': hashlib.sha256(data).hexdigest(),
                                       'prompt_count': len(json.loads(data)['prompts'])}}})
    return rows, {}


@contextlib.contextmanager
def bound_stub(commit):
    yield lambda data: 'bound'


def copy_hb(hb, dest, done=True, break_file=None, edit=None):
    dest.mkdir(parents=True)
    for f in hb.parent.iterdir():
        if f.name != 'ND36C2_DONE.json' or done:
            shutil.copyfile(f, dest / f.name)
    if break_file:
        (dest / break_file).write_bytes((dest / break_file).read_bytes() + b' ')
    if edit:
        v = json.loads((dest / 'ND36C2_HANDBACK.json').read_text(encoding='utf-8'))
        v.update(edit)
        (dest / 'ND36C2_HANDBACK.json').write_text(json.dumps(v, indent=1) + '\n', encoding='utf-8')
    return dest / 'ND36C2_HANDBACK.json'


def stub_stage(mod, hb, staged, ids_sha, t, commit, main, config=None):
    try:
        return mod.stage(hb, staged, ids_sha, Path(t) / 'no_prereg.md', Path(t) / ('p_%s.json' % Path(staged).name),
                         main=main, item_list=stub_item_list, held_out_refusal=lambda *a: None,
                         canonical=lambda v: json.dumps(v, sort_keys=True).encode(), commit=commit,
                         declare_for=bound_stub, expect_config=config or CONFIG[0]), None
    except mod.Refused as r:
        return None, str(r)


def run(world, main):
    t = world.t
    code, text, o = world.attempt(tb.load(), 'hb')
    if code:
        raise SystemExit('fixture hand-back not built: ' + text)
    hb = o / 'ND36C2_HANDBACK.json'
    CONFIG[0] = json.loads(hb.read_text(encoding='utf-8'))['config_sha256']
    ids_sha = fx.ids_sha(world.p26)
    head = world.head
    out = []
    staged = t / 'staged_real'
    env = dict(os.environ, KMP_DUPLICATE_LIB_OK='TRUE', PYTHONDONTWRITEBYTECODE='1')
    done = subprocess.run([sys.executable, '-X', 'utf8', str(HERE / 'nd36c2_stage.py'), '--handback', str(hb),
                           '--staged', str(staged), '--expect-ids-sha256', ids_sha, '--main', str(main),
                           '--passes', str(t / 'passes_ndev36.json'), '--prereg', str(t / 'none.md'),
                           '--commit', head, '--bound-tree', str(world.tree), '--expect-config-sha256', CONFIG[0]],
                          capture_output=True, text=True, encoding='utf-8', env=env, stdin=subprocess.DEVNULL)
    msg = (done.stdout + done.stderr).strip()
    rec = json.loads((staged / 'staged_digests.json').read_text(encoding='utf-8')) if done.returncode == 0 else None
    h = json.loads(hb.read_text(encoding='utf-8'))
    out.append(('real item_list + bound reader over the fixture tree: c01..c09 with 3,3,3,3,3,3,2,3,3 prompts, '
                'digests of the hand-back',
                rec is not None and sorted(rec['items']) == CHUNKS
                and [rec['items'][c]['prompt_count'] for c in CHUNKS] == SIZES
                and all(v['replay_prompts_sha256'] == h['prompts'][k]['sha256'] for k, v in rec['items'].items())
                and rec['schema'] == 'nd36c2-staged-v1' and rec['code_head'] == head, msg[-400:]))
    out.append(('passes file is attempt 3\'s byte for byte',
                rec is not None and hashlib.sha256((t / 'passes_ndev36.json').read_bytes()).hexdigest() ==
                '405b1b1e79607ac6440af341239f7024c93c81b7e2430db13bf5cf6f59edbb34', ''))
    mod = load()
    a = t / 'a'
    a.mkdir()
    rec, why = stub_stage(mod, hb, a / 's_good', ids_sha, a, head, main)
    out.append(('stub: the good hand-back stages 9 light items', rec is not None and len(rec['items']) == 9, why))
    # C2: the plan's sizes and the smoke item s01 through configure(plan)
    import nd36c2_plan as pl
    plan = pl.build_plan()
    plan_path = t / 'PLAN.json'
    plan_path.write_text(json.dumps(plan), encoding='utf-8')
    code2, text2, o2 = world.attempt(tb.load(), 'hb2', **{'--sizes': ','.join(map(str, plan['sizes'])), '--smoke-items': '2'})
    mod2 = load()
    mod2.configure(plan_path)
    rec2, why2 = stub_stage(mod2, o2 / 'ND36C2_HANDBACK.json', a / 's_c2', ids_sha, a, head, main) if code2 == 0 else (None, text2)
    cc = ['c%02d' % k for k in range(1, len(plan['sizes']) + 1)]
    out.append(('C2 stub: the planned sizes plus the smoke item s01 stage; s01 holds 2 prompts',
                rec2 is not None and sorted(rec2['items']) == sorted(cc + ['s01'])
                and [rec2['items'][c]['prompt_count'] for c in cc] == plan['sizes']
                and rec2['items']['s01']['prompt_count'] == 2 and rec2['smoke_id'] == 's01', why2))
    mod3 = load()
    mod3.configure(None)
    rec3, why3 = stub_stage(mod3, o2 / 'ND36C2_HANDBACK.json', a / 's_c2_noplan', ids_sha, a, head, main) if code2 == 0 else (None, '')
    out.append(('C2 hand-back staged without the plan (C1 sizes) refused', rec3 is None and 'other light items' in (why3 or ''), why3))
    cases = [('another 26-item digest refused', hb, '0' * 64, head, '26-item digest'),
             ('no ND36C2_DONE.json refused', copy_hb(hb, a / 'hb_nodone', done=False), ids_sha, head, 'ND36C2_DONE'),
             ('a prompts file off its hand-back SHA-256 refused',
              copy_hb(hb, a / 'hb_bad', break_file='ND36C2_c05_prompts.json'), ids_sha, head, 'differs'),
             ('--commit not the hand-back\'s head refused', hb, ids_sha, '0' * 40, 'another commit'),
             ('no --commit refused', hb, ids_sha, None, 'name --commit'),
             ('a hand-back with an old config digest refused',
              copy_hb(hb, a / 'hb_old', edit={'config_sha256': mod.OLD_CONFIGS[1]}), ids_sha, head, 'old one'),
             ('a hand-back without strategy_line on refused',
              copy_hb(hb, a / 'hb_nostrat', edit={'strategy_line': 'off'}), ids_sha, head, 'strategy_line on'),
             ('a largest prompt over 26,624 tokens refused',
              copy_hb(hb, a / 'hb_tok', edit={'tokens': {'max': 26625, 'max_new_tokens': 6144}}), ids_sha, head, 'largest prompt'),
             ('an allowance other than 6,144 refused',
              copy_hb(hb, a / 'hb_alw', edit={'tokens': {'max': 100, 'max_new_tokens': 4096}}), ids_sha, head, 'largest prompt')]
    for n, (label, h_, ids_, commit, needle) in enumerate(cases):
        _, why = stub_stage(mod, h_, a / ('s%d' % n), ids_, a, commit, main)
        out.append((label, why is not None and needle in why, why))
    _, why = stub_stage(mod, hb, a / 's_cfg', ids_sha, a, head, main, config='1' * 64)
    out.append(('another config digest than recorded refused', why is not None and 'recorded C1' in why, why))
    (a / 's_exists').mkdir()
    _, why = stub_stage(mod, hb, a / 's_exists', ids_sha, a, head, main)
    out.append(('an existing staged folder refused', why is not None and 'exists already' in why, why))
    seen = []

    @contextlib.contextmanager
    def declare_for(commit):
        seen.append(commit)
        yield lambda data: 'bound'
    (t / 'c').mkdir()
    try:
        load().stage(hb, t / 'c' / 'staged', ids_sha, t / 'x.md', t / 'c' / 'p.json', main=main,
                     item_list=stub_item_list, held_out_refusal=lambda *a: None, canonical=lambda v: b'',
                     commit=head, declare_for=declare_for, expect_config=CONFIG[0])
    except Exception as exc:  # noqa: BLE001
        seen.append(str(exc))
    out.append(('--commit reaches the bound reader (item_list gets it)', seen == [head], seen))
    src = (HERE / 'nd36c2_stage.py').read_text(encoding='utf-8')
    neutral = src.replace('SIZES = (3, 3, 3, 3, 3, 3, 2, 3, 3)', 'SIZES = (2, 3, 4, 2, 3, 4, 2, 3, 3)')
    (t / 'n').mkdir()
    rec_n, why_n = stub_stage(load(neutral), hb, t / 'n' / 'staged', ids_sha, t / 'n', head, main)
    out.append(('neutralised (other sizes): the good hand-back refused', neutral != src and rec_n is None, why_n))
    (t / 'r').mkdir()
    rec_r, why_r = stub_stage(load(), hb, t / 'r' / 'staged', ids_sha, t / 'r', head, main)
    out.append(('restored: stages again', rec_r is not None, why_r))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--commit', default=tb.BASE)
    ap.add_argument('--variant', default=fx.FIXTURE_VARIANT)
    ap.add_argument('--block', default=fx.FIXTURE_BLOCK)
    ap.add_argument('--main', default=str(MAIN))
    a = ap.parse_args(argv)
    os.environ.setdefault('KMP_DUPLICATE_LIB_OK', 'TRUE')
    with tempfile.TemporaryDirectory(prefix='nd36c2_stage_') as t:
        world = tb.World(t, a.commit, a.variant, a.block)
        out = run(world, Path(a.main))
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % (detail,)))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
