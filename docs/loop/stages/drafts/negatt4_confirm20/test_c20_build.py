"""Fixture proof of c20_build.py on a fixture code tree at the C2 commit (c20_fixture.code_tree: ce57a0e1's
benchmark/baselines, scripts, tools and config in a temp git repository, its own coherent2 variant) and 40 invented
items built into a val40-shaped set folder; a 20-id file in role S's form (sorted, LF). A word count stands in for the
B1 tokenizer.

Cases: the good source builds the planned light items, s01 (1 prompt) and all20, every prompt system_advice,
position_checks on, reason_first, strategy_line on; the light items cover the 20 once in SHA-256-of-id order; the copied
items equal their sources byte for byte (keys stay in the work folder); CONFIRM20_KEPT.json lists the 20; the hand-back
holds no item id; a second run after DONE does nothing. Refused with C20_BLOCKED.json: another head, an ids file off its
SHA-256, an ids file of 19, an id outside val40, another val40 digest, sizes that do not add up to 20, a light item of
4, the C1 config (an old digest), a variant without strategy_line, another config file SHA-256 or digest, an allowance
other than 6,144, a config outside the tree, an existing work folder. Neutralised: with the strategy check taken out
the no-strategy variant builds (the check is what refuses).

    py -3.12 -X utf8 test_c20_build.py [--commit C2]
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import c20_fixture as fx  # noqa: E402

SIZES = [2, 2, 3, 2, 2, 3, 3, 3]
C1_VARIANT = 'benchmark/baselines/neg_advisor_prompt_att3base_coherent.json'


def load(text=None):
    path = HERE / 'c20_build.py'
    spec = importlib.util.spec_from_file_location('c20_build_fx%d' % id(text), path)
    m = importlib.util.module_from_spec(spec)
    if text is None:
        spec.loader.exec_module(m)
    else:
        m.__file__ = str(path)
        exec(compile(text, str(path), 'exec'), m.__dict__)
    return m


class World:
    """One fixture code tree, val40 folder and ids file, reused by every case."""

    def __init__(self, t, commit=fx.C2):
        self.t = Path(t)
        self.tree = self.t / 'code'
        self.head, self.variant, self.block, self.written = fx.code_tree(self.tree, commit)
        self.nac = fx.load_checks(self.tree)
        self.ids40 = fx.val40(self.t / 'val40', self.nac)
        self.ids20 = sorted(self.ids40[1::2])
        self.ids_path = self.t / 'CONFIRM20_IDS.txt'
        self.ids_file_sha = fx.ids_file(self.ids_path, self.ids20)

    def digests(self, config):
        import neg_advisor as na
        p = Path(config) if Path(config).is_absolute() else self.tree / config
        if not p.is_file():
            return '0' * 64, '0' * 64
        try:
            return hashlib.sha256(p.read_bytes()).hexdigest(), na._sha(na._canonical(na.load_config(p)))
        except Exception:  # noqa: BLE001
            return hashlib.sha256(p.read_bytes()).hexdigest(), '0' * 64

    def argv(self, label, **change):
        base = self.t / label
        f_sha, c_sha = self.digests(change.get('--config', self.variant))
        a = {'--code': str(self.tree), '--expect-head': self.head, '--val40': str(self.t / 'val40'),
             '--expect-val40-sha256': fx.ids_sha(self.ids40), '--ids': str(self.ids_path),
             '--expect-ids-file-sha256': self.ids_file_sha, '--config': self.variant,
             '--expect-config-file-sha256': f_sha, '--expect-config-sha256': c_sha,
             '--sizes': ','.join(map(str, SIZES)), '--smoke-items': '1',
             '--work': str(base / 'work'), '--out': str(base / 'out')}
        a.update(change)
        return [x for kv in a.items() for x in kv], base

    def attempt(self, mod, label, **change):
        argv, base = self.argv(label, **change)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = mod.main(argv, token_counter=self.nac.WORDS)
        return code, buf.getvalue(), base / 'out', base / 'work'


def refused(code, text, out, needle):
    needles = needle if isinstance(needle, tuple) else (needle,)
    return code == 2 and (out / 'C20_BLOCKED.json').is_file() and any(n in text for n in needles) \
        and not (out / 'C20_DONE.json').exists()


def run(w):
    mod = load()
    res = []
    code, text, o, wk = w.attempt(mod, 'good')
    ok = code == 0 and (o / 'C20_DONE.json').is_file()
    res.append(('good source builds (exit 0, DONE last)', ok, text))
    if ok:
        import neg_advisor as na
        import neg_position_checks as npc
        hb = json.loads((o / 'C20_HANDBACK.json').read_text(encoding='utf-8'))
        chunks = ['c%02d' % k for k in range(1, len(SIZES) + 1)]
        res.append(('light items in the planned sizes, s01 of 1, all20 of 20, one system_advice prompt an item',
                    [hb['prompts'][c]['items'] for c in chunks] == SIZES and hb['prompts']['s01']['prompts'] == 1
                    and hb['prompts']['all20']['items'] == 20 and hb['items_sha256'] == fx.ids_sha(w.ids20)
                    and all(hb['prompts'][c]['prompts'] == hb['prompts'][c]['items'] for c in chunks), json.dumps(hb['sizes'])))
        got = [sorted(p['item_id'] for p in na.read_file(o / hb['prompts'][c]['file'])['prompts']) for c in chunks]
        order = sorted(w.ids20, key=lambda i: hashlib.sha256(i.encode()).hexdigest())
        cut, k = [], 0
        for n in SIZES:
            cut.append(sorted(order[k:k + n]))
            k += n
        smoke = [p['item_id'] for p in na.read_file(o / hb['prompts']['s01']['file'])['prompts']]
        res.append(('the light items cover the 20 once in SHA-256-of-id order; s01 is the first id of that order',
                    got == cut and sorted(sum(got, [])) == w.ids20 and smoke == order[:1], ''))
        v = na.read_file(o / hb['prompts']['c03']['file'])
        res.append(('every prompt: position_checks on, reason_first, strategy_line on, audit on; config 7aafa9e8 form',
                    npc.is_on(v['config'], 'system_advice') and v.get('audit') is True
                    and all(p.get('method') == 'reason_first' and p.get('strategy_line') == 'on' for p in v['prompts'])
                    and v['config_sha256'] == hb['config_sha256'] and hb['tokens']['max_new_tokens'] == 6144
                    and 0 < hb['tokens']['max'] <= 26624 and hb['tokens']['prompts'] == 20, json.dumps(hb['tokens'])))
        same = all(hashlib.sha256((wk / 'sets' / 'all20' / 'items' / i / n).read_bytes()).digest()
                   == hashlib.sha256((w.t / 'val40' / 'items' / i / n).read_bytes()).digest()
                   for i in w.ids20 for n in ('item.json', 'key.json', 'SOURCE.md'))
        kept = json.loads((wk / 'CONFIRM20_KEPT.json').read_text(encoding='utf-8'))
        res.append(('the scoring set copies the 20 item folders byte for byte (keys in the work folder only); kept-ids file',
                    same and kept['kept_ids'] == w.ids20 and not any((o / n).exists() for n in ('key.json',))
                    and hb['scoring_set']['kept_ids_file_sha256'] ==
                    hashlib.sha256((wk / 'CONFIRM20_KEPT.json').read_bytes()).hexdigest(), ''))
        res.append(('no item id in the hand-back', 'fx-v' not in (o / 'C20_HANDBACK.json').read_text(encoding='utf-8'), ''))
        code2, text2, _o, _w = w.attempt(mod, 'good')
        res.append(('a second run after DONE does nothing', code2 == 0 and 'nothing to do' in text2, text2))
    bad19 = w.t / 'ids19.txt'
    s19 = fx.ids_file(bad19, w.ids20[:19])
    outside = w.t / 'ids_out.txt'
    s_out = fx.ids_file(outside, w.ids20[:19] + ['fx-zz'])
    fsha, csha = w.digests(w.variant)
    cases = [('another head refused', {'--expect-head': '0' * 40}, 'C2 commit'),
             ('an ids file off its SHA-256 refused', {'--expect-ids-file-sha256': '1' * 64}, 'recorded SHA-256'),
             ('an ids file of 19 refused', {'--ids': str(bad19), '--expect-ids-file-sha256': s19}, 'not 20'),
             ('an id outside val40 refused', {'--ids': str(outside), '--expect-ids-file-sha256': s_out}, 'not an item of'),
             ('another val40 digest refused', {'--expect-val40-sha256': '0' * 64}, 'not attempt 4'),
             ('sizes that do not add up to 20 refused', {'--sizes': '3,3,3'}, 'add up'),
             ('a light item of 4 refused', {'--sizes': '4,4,4,4,4'}, 'add up'),
             ('the C1 variant (an old digest) refused', {'--config': C1_VARIANT}, 'own (no change)'),
             ('a variant without strategy_line refused', {'--config': 'benchmark/baselines/fx_no_strategy.json'},
              'strategy_line on'),
             ('another config file SHA-256 refused', {'--expect-config-file-sha256': '1' * 64}, 'recorded C2'),
             ('another config digest refused', {'--expect-config-sha256': '1' * 64}, 'recorded C2'),
             ('an allowance other than 6,144 refused', {'--config': 'benchmark/baselines/fx_allow4096.json'}, 'not 6144'),
             ('a config outside the tree refused', {'--config': str(w.t / 'outside.json')}, 'outside the tree')]
    for n, (label, change, needle) in enumerate(cases):
        code, text, o, _w = w.attempt(mod, 'bad%d' % n, **change)
        res.append((label, refused(code, text, o, needle), text.strip()))
    (w.t / 'exists' / 'work').mkdir(parents=True)
    code, text, o, _w = w.attempt(mod, 'exists')
    res.append(('an existing work folder refused', refused(code, text, o, 'exists already'), text.strip()))
    src = (HERE / 'c20_build.py').read_text(encoding='utf-8')
    neutral = src.replace("    if any(p.get(STRATEGY_KEY) != 'on' for p in prompts):\n"
                          "        raise Blocked('check ' + target.name, 'a prompt does not carry %s on' % STRATEGY_KEY)\n", '')
    code, text, o, _w = w.attempt(load(neutral), 'neutral', **{'--config': 'benchmark/baselines/fx_no_strategy.json'})
    res.append(('neutralised: without the strategy check the no-strategy variant builds', neutral != src and code == 0,
                text.strip()))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--commit', default=fx.C2)
    a = ap.parse_args(argv)
    os.environ.setdefault('KMP_DUPLICATE_LIB_OK', 'TRUE')
    with tempfile.TemporaryDirectory(prefix='c20_build_', ignore_cleanup_errors=True) as t:
        w = World(t, a.commit)
        print('fixture tree at %s (%s), variant %s' % (a.commit[:12], w.head[:12], w.variant))
        out = run(w)
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % str(detail)[-400:]))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
