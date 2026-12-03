"""Fixture proof of nd36c3_build.py on a fixture code tree (nd36c3_fixture.code_tree: --commit's benchmark/baselines,
scripts, tools and config in a temp git repository; when --commit holds no --variant, a fixture variant with method
reason_first, strategy_line on and allowance 6144 is written) and 36 invented builds; five invented two-group NAT3
prompts files name 26 of them. A word count stands in for the B1 tokenizer.

Cases: the good source builds c01 to c09 in sizes 3,3,3,3,3,3,2,3,3 and p26 of 26, every prompt system_advice,
position_checks on, reason_first, strategy_line on, one config digest that is neither old one, the hand-back and DONE
written; refused with ND36C3_BLOCKED.json: another head, another 36-id digest, another P26 digest, a NAT3 file off its
SHA-256, a one-group NAT3 file, the attempt 3 base variant (old digest 2d6762e4 at 814ce7f8), a variant without
strategy_line, a variant without the method, a config outside the tree, another config file SHA-256 or config digest than
recorded, an allowance other than 6,144, an existing work folder; neutralised: the
strategy check removed from the source lets the no-strategy variant through (the check is what refuses).

    py -3.12 -X utf8 test_nd36c3_build.py [--commit 814ce7f8 | C1_HASH] [--variant VARIANT_PATH] [--block BLOCK_PATH]
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import nd36c3_fixture as fx  # noqa: E402

BASE = '814ce7f8dbe481c82f91e936f03611106054df30'


def load(text=None):
    path = HERE / 'nd36c3_build.py'
    spec = importlib.util.spec_from_file_location('nd36c3_build_fx%d' % id(text), path)
    m = importlib.util.module_from_spec(spec)
    if text is None:
        spec.loader.exec_module(m)
    else:
        m.__file__ = str(path)
        exec(compile(text, str(path), 'exec'), m.__dict__)
    return m


class World:
    """One fixture code tree, dev36 folder and NAT3 folder, reused by every case."""

    def __init__(self, t, commit, variant, block):
        self.t = Path(t)
        self.tree = self.t / 'code'
        self.head, self.variant, self.block, self.written = fx.code_tree(self.tree, commit, variant, block)
        self.nac = fx.load_checks(self.tree)
        self.ids = fx.dev36(self.t / 'dev36', self.nac)
        # P26: 26 of the 36, not the first 26 (ids 1, 4, 7, .. 28 left out)
        self.p26 = [i for k, i in enumerate(self.ids) if not (k % 3 == 1 and k < 30)]
        assert len(self.p26) == 26
        self.nat3_shas = fx.nat3_prompts(self.t / 'nat3', self.p26)
        self.files = list(zip(fx.NAT3_NAMES, self.nat3_shas))

    def digests(self, config):
        """(file SHA-256, config digest) of a variant in the tree, as the lead records them for C1."""
        import neg_advisor as na
        p = Path(config) if Path(config).is_absolute() else self.tree / config
        if not p.is_file():
            return '0' * 64, '0' * 64
        try:
            return hashlib.sha256(p.read_bytes()).hexdigest(), na._sha(na._canonical(na.load_config(p)))
        except Exception:  # noqa: BLE001 - a variant the tree refuses: the builder says so itself
            return hashlib.sha256(p.read_bytes()).hexdigest(), '0' * 64

    def argv(self, label, **change):
        base = self.t / label
        f_sha, c_sha = self.digests(change.get('--config', self.variant))
        a = {'--code': str(self.tree), '--expect-head': self.head, '--dev36': str(self.t / 'dev36'),
             '--expect-36-sha256': fx.ids_sha(self.ids), '--expect-p26-sha256': fx.ids_sha(self.p26),
             '--config': self.variant, '--block-file': self.block, '--nat3': str(self.t / 'nat3'),
             '--expect-config-file-sha256': f_sha, '--expect-config-sha256': c_sha,
             '--work': str(base / 'work'), '--out': str(base / 'out')}
        a.update(change)
        return [x for kv in a.items() for x in kv], base / 'out'

    def attempt(self, mod, label, files=None, **change):
        argv, out = self.argv(label, **change)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = mod.main(argv, token_counter=self.nac.WORDS, nat3_files=files or self.files)
        return code, buf.getvalue(), out


def refused(code, text, out, needle):
    needles = needle if isinstance(needle, tuple) else (needle,)
    return code == 2 and (out / 'ND36C3_BLOCKED.json').is_file() and any(n in text for n in needles) \
        and not (out / 'ND36C3_DONE.json').exists()


def run(world):
    mod = load()
    out = []
    w = world
    code, text, o = w.attempt(mod, 'good')
    ok = code == 0 and (o / 'ND36C3_DONE.json').is_file()
    out.append(('good source builds (exit 0, DONE last)', ok, text))
    if ok:
        hb = json.loads((o / 'ND36C3_HANDBACK.json').read_text(encoding='utf-8'))
        chunks = ['c%02d' % k for k in range(1, 10)]
        out.append(('c01 to c09 in sizes 3,3,3,3,3,3,2,3,3, one system_advice prompt an item; p26 of 26',
                    [hb['prompts'][c]['items'] for c in chunks] == [3, 3, 3, 3, 3, 3, 2, 3, 3]
                    and all(hb['prompts'][c]['prompts'] == hb['prompts'][c]['items']
                            and hb['prompts'][c]['groups'] == ['system_advice'] for c in chunks)
                    and hb['prompts']['p26']['items'] == 26 and hb['items_sha256'] == fx.ids_sha(w.p26), ''))
        union, order = [], sorted(w.p26, key=lambda i: hashlib.sha256(i.encode()).hexdigest())
        import neg_advisor as na
        for c in chunks:
            union.append(sorted(p['item_id'] for p in na.read_file(o / hb['prompts'][c]['file'])['prompts']))
        k, cut = 0, []
        for n in (3, 3, 3, 3, 3, 3, 2, 3, 3):
            cut.append(sorted(order[k:k + n]))
            k += n
        out.append(('the light items cover P26 once, cut in SHA-256-of-id order', union == cut
                    and sorted(sum(union, [])) == sorted(w.p26), ''))
        v = na.read_file(o / 'ND36C3_c03_prompts.json')
        import neg_position_checks as npc
        out.append(('every prompt: position_checks on, reason_first, strategy_line on, audit on',
                    npc.is_on(v['config'], 'system_advice') and v.get('audit') is True
                    and all(p.get('method') == 'reason_first' and p.get('strategy_line') == 'on' for p in v['prompts']),
                    ''))
        out.append(('the variant\'s own digest, neither old one; allowance recorded; limit 26,624',
                    v['config_sha256'] == hb['config_sha256'] and hb['config_sha256'] not in mod.OLD_CONFIGS
                    and hb['tokens']['limit'] == 26624 and hb['tokens']['max_new_tokens'] == 6144
                    and 0 < hb['tokens']['max'] <= 26624
                    and hb['block_file_sha256'] == hashlib.sha256((w.tree / w.block).read_bytes()).hexdigest(),
                    json.dumps(hb['tokens'])))
        out.append(('no smoke item at the C1 defaults; sizes recorded; no item id in the hand-back',
                    hb['smoke_items'] == 0 and hb['sizes'] == [3, 3, 3, 3, 3, 3, 2, 3, 3]
                    and 'fx-' not in (o / 'ND36C3_HANDBACK.json').read_text(encoding='utf-8'), ''))
        code2, text2, _ = w.attempt(mod, 'good')
        out.append(('a second run after DONE does nothing', code2 == 0 and 'nothing to do' in text2, text2))
    # C2: sizes from the plan, the smoke light item s01, the C1 config digest as an old one
    c2_sizes = [3, 3, 3, 3, 3, 3, 3, 3, 2]
    code, text, o = w.attempt(mod, 'c2', **{'--sizes': ','.join(map(str, c2_sizes)), '--smoke-items': '2'})
    ok2 = code == 0 and (o / 'ND36C3_DONE.json').is_file()
    out.append(('C2 flags: 9 light items in the planned sizes and the smoke item s01 build', ok2, text))
    if ok2:
        hb2 = json.loads((o / 'ND36C3_HANDBACK.json').read_text(encoding='utf-8'))
        import neg_advisor as na2
        got = [sorted(p['item_id'] for p in na2.read_file(o / hb2['prompts'][c]['file'])['prompts'])
               for c in hb2['chunks']]
        sm = sorted(p['item_id'] for p in na2.read_file(o / hb2['prompts']['s01']['file'])['prompts'])
        out.append(('C2: planned sizes cover P26 once; s01 holds 2 of those ids (counts 2 items 2 prompts); chunks only c01-c09',
                    hb2['sizes'] == c2_sizes and [len(g) for g in got] == c2_sizes and sorted(sum(got, [])) == sorted(w.p26)
                    and set(sm) <= set(w.p26) and len(sm) == 2 and hb2['prompts']['s01']['prompts'] == 2
                    and hb2['smoke_id'] == 's01' and 's01' not in hb2['chunks'], json.dumps(hb2['sizes'])))
    code, text, o = w.attempt(mod, 'c2bad', **{'--sizes': '3,3,3'})
    out.append(('sizes that do not add up to 26 refused', code == 2 and 'add up' in text, text))
    code, text, o = w.attempt(mod, 'c2bad2', **{'--sizes': ','.join(['4'] + ['2'] * 11)})
    out.append(('a light item of 4 prompts refused', code == 2 and 'add up' in text, text))
    fsha, csha = w.digests(w.variant)
    code, text, o = w.attempt(mod, 'c2old', **{'--old-config-sha256': csha})
    out.append(('a config equal to the C1 digest given as old refused', refused(code, text, o, 'own (no change)'), text.strip()))
    cases = [('another head refused', {'--expect-head': '0' * 40}, 'C1 commit'),
             ('another 36-id digest refused', {'--expect-36-sha256': '0' * 64}, 'not attempt 3\'s 36'),
             ('another P26 digest refused', {'--expect-p26-sha256': '0' * 64}, 'not the P26 named'),
             ('the attempt 3 base variant (an old digest) refused', {'--config': fx.BASE_VARIANT}, 'own (no change)'),
             ('a variant without strategy_line refused', {'--config': 'benchmark/baselines/fx_no_strategy.json'},
              'strategy_line on'),
             ('a variant without the method refused', {'--config': 'benchmark/baselines/fx_no_method.json'},
              ('method reason_first', 'allowance is 4096')),   # off reason_first the allowance falls to 4,096
             ('a config outside the tree refused', {'--config': str(w.t / 'outside.json')}, 'not inside'),
             ('another config file SHA-256 refused', {'--expect-config-file-sha256': '1' * 64}, 'recorded C1 variant'),
             ('another config digest refused', {'--expect-config-sha256': '1' * 64}, 'recorded C1 variant'),
             ('an allowance other than 6,144 refused', {'--config': 'benchmark/baselines/fx_allow4096.json'}, 'not 6144')]
    for n, (label, change, needle) in enumerate(cases):
        code, text, o = w.attempt(mod, 'bad%d' % n, **change)
        out.append((label, refused(code, text, o, needle), text.strip()))
    bad_files = [(n, '0' * 64 if k == 2 else s) for k, (n, s) in enumerate(w.files)]
    code, text, o = w.attempt(mod, 'nat3sha', files=bad_files)
    out.append(('a NAT3 file off its SHA-256 refused', refused(code, text, o, 'not its SHA-256'), text.strip()))
    one = w.t / 'nat3_one'
    shas = fx.nat3_prompts(one, w.p26, groups=('system_advice',))
    code, text, o = w.attempt(mod, 'nat3one', files=list(zip(fx.NAT3_NAMES, shas)), **{'--nat3': str(one)})
    out.append(('a one-group NAT3 file refused', refused(code, text, o, 'two-group'), text.strip()))
    (w.t / 'exists' / 'work').mkdir(parents=True)
    code, text, o = w.attempt(mod, 'exists')
    out.append(('an existing work folder refused', refused(code, text, o, 'exists already'), text.strip()))
    src = (HERE / 'nd36c3_build.py').read_text(encoding='utf-8')
    neutral = src.replace("    if STRATEGY_ON and any(p.get(STRATEGY_KEY) != 'on' for p in prompts):\n"
                          "        raise Blocked('check ' + target.name, 'a prompt does not carry %s on' % STRATEGY_KEY)\n",
                          '')
    code, text, o = w.attempt(load(neutral), 'neutral', **{'--config': 'benchmark/baselines/fx_no_strategy.json'})
    out.append(('neutralised: without the strategy check the no-strategy variant builds',
                neutral != src and code == 0, text.strip()))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--commit', default=BASE)
    ap.add_argument('--variant', default=fx.FIXTURE_VARIANT)
    ap.add_argument('--block', default=fx.FIXTURE_BLOCK)
    a = ap.parse_args(argv)
    os.environ.setdefault('KMP_DUPLICATE_LIB_OK', 'TRUE')
    with tempfile.TemporaryDirectory(prefix='nd36c3_build_') as t:
        world = World(t, a.commit, a.variant, a.block)
        print('fixture tree at %s (%s), variant %s%s' % (a.commit[:12], world.head[:12], world.variant,
                                                         ' (fixture-written)' if world.written else ' (the commit\'s)'))
        out = run(world)
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % str(detail)[-300:]))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
