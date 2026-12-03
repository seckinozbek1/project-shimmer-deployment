"""Fixture proof of c20_stage.py. A fixture hand-back is built by c20_build.py (test_c20_build.World: fixture code tree
at C2, 40 invented items, 20 of them drawn), then staged: once in its own process with the main checkout's real
tools/loop/light_run.py item_list and its real bound reader (light_run.bound_declaration) over the fixture tree's files
(--bound-tree; read only, the staged folder in a temp folder), and in this process with a stub item_list for the
refusals.

Cases: the real item_list and bound reader read the planned light items plus s01 with their prompt counts, digests of
the hand-back, attempt 4's passes file (72e7077a, pass nval40) copied byte for byte; refused: no --plan, another
20-item digest, no C20_DONE.json, a prompts file off its hand-back SHA-256, an existing staged folder, --commit not the
hand-back's head, no --commit, a hand-back with the C1 config digest, a hand-back without strategy_line on, another
config digest than recorded, a largest prompt over 26,624 tokens, a plan of other sizes, a hand-back not inside val40;
--commit reaches the bound reader.

    py -3.12 -X utf8 test_c20_stage.py [--main M]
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
import c20_fixture as fx  # noqa: E402
import c20_plan as pl  # noqa: E402
import test_c20_build as tb  # noqa: E402

MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
CONFIG = [None]


def load():
    spec = importlib.util.spec_from_file_location('c20_stage_fx', HERE / 'c20_stage.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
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
        if f.name != 'C20_DONE.json' or done:
            shutil.copyfile(f, dest / f.name)
    if break_file:
        (dest / break_file).write_bytes((dest / break_file).read_bytes() + b' ')
    if edit:
        v = json.loads((dest / 'C20_HANDBACK.json').read_text(encoding='utf-8'))
        v.update(edit)
        (dest / 'C20_HANDBACK.json').write_text(json.dumps(v, indent=1) + '\n', encoding='utf-8')
    return dest / 'C20_HANDBACK.json'


def stub_stage(mod, hb, staged, ids_sha, t, commit, main, plan, config=None):
    try:
        return mod.stage(hb, staged, ids_sha, Path(t) / 'no_prereg.md', Path(t) / ('p_%s.json' % Path(staged).name),
                         plan, main=main, item_list=stub_item_list, held_out_refusal=lambda *a: None,
                         canonical=lambda v: json.dumps(v, sort_keys=True).encode(), commit=commit,
                         declare_for=bound_stub, expect_config=config or CONFIG[0]), None
    except mod.Refused as r:
        return None, str(r)


def run(w, main):
    t = w.t
    plan = pl.build_plan(3, 733.0, 0.0, 755.0)
    plan_path = t / 'PLAN.json'
    plan_path.write_text(json.dumps(plan), encoding='utf-8')
    assert plan['sizes'] == tb.SIZES, plan['sizes']
    code, text, o, _wk = w.attempt(tb.load(), 'hb')
    if code:
        raise SystemExit('fixture hand-back not built: ' + text)
    hb = o / 'C20_HANDBACK.json'
    CONFIG[0] = json.loads(hb.read_text(encoding='utf-8'))['config_sha256']
    ids_sha = fx.ids_sha(w.ids20)
    head = w.head
    out = []
    staged = t / 'staged_real'
    env = dict(os.environ, KMP_DUPLICATE_LIB_OK='TRUE', PYTHONDONTWRITEBYTECODE='1')
    done = subprocess.run([sys.executable, '-X', 'utf8', str(HERE / 'c20_stage.py'), '--handback', str(hb),
                           '--staged', str(staged), '--expect-ids-sha256', ids_sha, '--main', str(main),
                           '--passes', str(t / 'passes_nval40.json'), '--prereg', str(t / 'none.md'),
                           '--commit', head, '--bound-tree', str(w.tree), '--expect-config-sha256', CONFIG[0],
                           '--plan', str(plan_path)],
                          capture_output=True, text=True, encoding='utf-8', env=env, stdin=subprocess.DEVNULL)
    msg = (done.stdout + done.stderr).strip()
    rec = json.loads((staged / 'staged_digests.json').read_text(encoding='utf-8')) if done.returncode == 0 else None
    h = json.loads(hb.read_text(encoding='utf-8'))
    allc = plan['chunks'] + ['s01']
    out.append(('real item_list + bound reader over the fixture tree: the planned light items and s01, prompt counts and '
                'digests of the hand-back',
                rec is not None and sorted(rec['items']) == sorted(allc)
                and [rec['items'][c]['prompt_count'] for c in plan['chunks']] == plan['sizes']
                and rec['items']['s01']['prompt_count'] == 1
                and all(v['replay_prompts_sha256'] == h['prompts'][k]['sha256'] for k, v in rec['items'].items())
                and rec['schema'] == 'c20-staged-v1' and rec['code_head'] == head, msg[-400:]))
    out.append(('passes file is attempt 4\'s passes_nval40.json byte for byte (72e7077a)',
                rec is not None and hashlib.sha256((t / 'passes_nval40.json').read_bytes()).hexdigest() ==
                '72e7077aafbb940d89333c213bb16b00ea4a2e24e135f6c8eb8c69ac9185e8ef', ''))
    mod = load()
    a = t / 'a'
    a.mkdir()
    rec, why = stub_stage(mod, hb, a / 's_good', ids_sha, a, head, main, plan_path)
    out.append(('stub: the good hand-back stages %d light items' % len(allc), rec is not None and len(rec['items']) == len(allc), why))
    other = pl.build_plan(2, 733.0, 0.0, 755.0)
    other_path = t / 'PLAN2.json'
    other_path.write_text(json.dumps(other), encoding='utf-8')
    c1 = '4cea2c30ec58f706b80a1ffcc5b6d316da604792b86e39305e8570322651638c'
    cases = [('no --plan refused', hb, ids_sha, head, None, 'name --plan'),
             ('another 20-item digest refused', hb, '0' * 64, head, plan_path, '20-item digest'),
             ('no C20_DONE.json refused', copy_hb(hb, a / 'hb_nodone', done=False), ids_sha, head, plan_path, 'C20_DONE'),
             ('a prompts file off its hand-back SHA-256 refused',
              copy_hb(hb, a / 'hb_bad', break_file='C20_c05_prompts.json'), ids_sha, head, plan_path, 'differs'),
             ('--commit not the hand-back\'s head refused', hb, ids_sha, '0' * 40, plan_path, 'another commit'),
             ('no --commit refused', hb, ids_sha, None, plan_path, 'name --commit'),
             ('a hand-back with the C1 config digest refused',
              copy_hb(hb, a / 'hb_old', edit={'config_sha256': c1}), ids_sha, head, plan_path, 'old one'),
             ('a hand-back without strategy_line on refused',
              copy_hb(hb, a / 'hb_nostrat', edit={'strategy_line': 'off'}), ids_sha, head, plan_path, 'strategy_line on'),
             ('a largest prompt over 26,624 tokens refused',
              copy_hb(hb, a / 'hb_tok', edit={'tokens': {'max': 26625, 'max_new_tokens': 6144}}), ids_sha, head, plan_path,
              'largest prompt'),
             ('a plan of other sizes (2 machines) refused', hb, ids_sha, head, other_path, 'other light items'),
             ('a hand-back not inside val40 refused',
              copy_hb(hb, a / 'hb_val', edit={'items_inside_val40': False}), ids_sha, head, plan_path, 'inside val40')]
    for n, (label, h_, ids_, commit, plan_, needle) in enumerate(cases):
        _, why = stub_stage(mod, h_, a / ('s%d' % n), ids_, a, commit, main, plan_)
        out.append((label, why is not None and needle in why, why))
    _, why = stub_stage(mod, hb, a / 's_cfg', ids_sha, a, head, main, plan_path, config='1' * 64)
    out.append(('another config digest than recorded refused', why is not None and 'recorded C2' in why, why))
    (a / 's_exists').mkdir()
    _, why = stub_stage(mod, hb, a / 's_exists', ids_sha, a, head, main, plan_path)
    out.append(('an existing staged folder refused', why is not None and 'exists already' in why, why))
    seen = []

    @contextlib.contextmanager
    def declare_for(commit):
        seen.append(commit)
        yield lambda data: 'bound'
    (t / 'c').mkdir()
    try:
        load().stage(hb, t / 'c' / 'staged', ids_sha, t / 'x.md', t / 'c' / 'p.json', plan_path, main=main,
                     item_list=stub_item_list, held_out_refusal=lambda *a: None, canonical=lambda v: b'',
                     commit=head, declare_for=declare_for, expect_config=CONFIG[0])
    except Exception as exc:  # noqa: BLE001
        seen.append(str(exc))
    out.append(('--commit reaches the bound reader (item_list gets it)', seen == [head], seen))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--main', default=str(MAIN))
    a = ap.parse_args(argv)
    os.environ.setdefault('KMP_DUPLICATE_LIB_OK', 'TRUE')
    with tempfile.TemporaryDirectory(prefix='c20_stage_', ignore_cleanup_errors=True) as t:
        w = tb.World(t)
        out = run(w, Path(a.main))
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % (detail,)))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
