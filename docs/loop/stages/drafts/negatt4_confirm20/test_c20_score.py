"""End-to-end fixture proof of the confirmation scoring route: c20_compose.py, then nat4_rows.py score (attempt 4's,
unchanged, 11a716b2, at an export of the bound commit 87541262) on both manifests, then c20_paired.py. Invented data
only (test_nat4_rows' 22 invented items, health, bar; passes made by the bound neg_advisor.run with its fixture
backend). The export of 87541262 stands in for both trees (its own prompts files are readable there; the real C2 tree
is never needed by the composition logic, only by its child step).

World: attempt 4 in miniature: two chunks h01 and h02 of 11 items, each a QS pass (b1 and system_advice) and a QSR
pass, the cloud parts; attempt 4's manifest written by nat4_manifest.local_pass, chunk_entry and cloud_part themselves.
The confirmation: 20 of the 22 items (two left out, one from each chunk), their scoring set and a health file on the
20 (ndev22_health.py with --dev-items 20); "C2": system_advice prompts of the 20 in light items 2,2,3,2,2,3,3,3 by the
SHA-256 order, passes by a fixture backend that differs from attempt 4's on every proposal's conflict label (the fixture replies carry no quotes, so the quote gate keeps B1's answer for
every proposal and the figures of all arms coincide: the check is that C2's rows reach the scorer and the paired tool
runs, not a non-zero difference); the copy
folder and its manifest as place_c20_score.py writes them; the C2 smoke gate PASS.

Cases: compose exit 0 (20 items, 2 attempt 4 chunks, every C2 item answered); both manifests scored by nat4_rows.py
score, exit 0; the paired tool exit 0 with 10,000 resamples and seed 20261203, B1/QSR/cloud equal across the runs, the
recomputed QS figures equal the scorer's, C2's rows reaching the scorer; the smoke gate FAIL gives QS no-go in
SMOKE_GO_C20.json; refused: the attempt 4 manifest off its digest, a C2 prompt whose item differs from attempt 4's, a
copied file altered, a C2 light item missing from the copy (exit 0: its items missing, counted); the paired tool
refuses a stored score whose B1 figure differs and a wrong digest; neutralised: with the item check taken out the
altered item passes the stand-in step.

    py -3.12 -X utf8 test_c20_score.py [--keep DIR]
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
EXT = MAIN / 'external' / 's05'
A4 = '87541262f11a53cb367f3015f8b208c9a64a3968'
NAT4_ROWS = EXT / 'NEG_ATT4_LIGHT' / 'nat4_rows.py'
C2_COMMIT = 'cd' * 20
SIZES = [2, 2, 3, 2, 2, 3, 3, 3]
sys.dont_write_bytecode = True
os.environ.setdefault('KMP_DUPLICATE_LIB_OK', 'TRUE')


def H(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ids_sha(ids):
    return hashlib.sha256(''.join(i + '\n' for i in ids).encode('utf-8')).hexdigest()


def jdump(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=1), encoding='utf-8')
    return Path(path)


def export(dst):
    raw = subprocess.run(['git', '-c', 'core.autocrlf=false', '-C', str(MAIN), 'archive', '--format=tar', A4, 'benchmark', 'scripts', 'tools', 'config'],
                         capture_output=True, stdin=subprocess.DEVNULL, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            assert (m.isfile() or m.isdir()) and not m.name.startswith('/') and '..' not in m.name.split('/')
        tar.extractall(dst)
    return Path(dst)


class NarrowTok:
    def encode(self, text, add_special_tokens=False):
        return [0]


def copy_items(src_set, dest_set, ids, build=False):
    for i in ids:
        shutil.copytree(Path(src_set) / 'items' / i, Path(dest_set) / 'items' / i)
        if build:
            shutil.copytree(Path(src_set) / 'build' / i, Path(dest_set) / 'build' / i)


def world(t):
    t = Path(t)
    code = export(t / 'a4')
    for p in (EXT / 'NEG_ATT4_LIGHT', EXT / 'NEG_ATT2_LIGHT', EXT / 'NEG_DEV22_B1'):
        sys.path.insert(0, str(p))
    import test_nat4_rows as tr
    import nat4_manifest as nm
    import nat4_rows as nr
    nr.check_pins(code)
    fx = tr.make_inputs(code, t / 'fx')
    for sub in ('tools', 'scripts', 'benchmark/baselines', 'benchmark/adapters'):
        if str(code / sub) not in sys.path:
            sys.path.insert(0, str(code / sub))
    import neg_advisor_checks as nac
    na, r = nac.na, fx['root']
    words = lambda u: len(u.split())  # noqa: E731
    ids22 = sorted(p.name for p in (r / 'dev_set' / 'items').iterdir())
    halves = {'h01': ids22[:11], 'h02': ids22[11:]}
    qsr_cfg = code / 'benchmark' / 'baselines' / 'neg_advisor_prompt_qsr.json'

    def runner(argv, **kw):
        argv = [str(x) for x in argv]
        if Path(argv[4]).name == 'nat4_rows.py' and argv[5] == 'at-allowance':
            groups = nr.at_allowance(nr.code_module(code, 'neg_advisor'), NarrowTok(), argv[argv.index('--prompts') + 1],
                                     argv[argv.index('--pass') + 1], nr.code_module(code, 'reply_records'))
            Path(argv[argv.index('--out') + 1]).write_text(json.dumps({'groups': groups}), encoding='utf-8')
            return subprocess.CompletedProcess(argv, 0, stdout='', stderr='')
        return subprocess.run(argv, **kw)
    a4dir = t / 'a4run'
    chunks, sums = [], {}
    for h, ids in halves.items():
        s = a4dir / ('set_' + h)
        copy_items(r / 'dev_set', s, ids)
        made, groups, drops = {}, {}, {}
        for arm, groups_, cfg in (('qs', ['b1', 'system_advice'], None), ('qsr', ['system_advice'], qsr_cfg)):
            pf = a4dir / ('NAT4_%s_%s_prompts.json' % (h, arm))
            kw = {'config_path': cfg} if cfg else {}
            na.build(s, 'advice', groups_, pf, count=words, **kw)
            na.run(pf, a4dir / ('pass_%s_%s' % (h, arm)), backend_factory=nac.FakeBackend, reader_for=nac.fake_reader,
                   run_id='fx')
            made[arm], groups[arm], drops[arm] = nm.local_pass(code, pf, H(pf), a4dir / ('pass_%s_%s' % (h, arm)), arm,
                                                               a4dir / ('%s_%s' % (h, arm)), runner)
        allowance = {'b1': groups['qs'].get('b1') or [], 'qs': groups['qs'].get('system_advice') or [],
                     'qsr': groups['qsr'].get('system_advice') or []}
        chunks.append(nm.chunk_entry(h, made['qs'], (a4dir / ('NAT4_%s_qs_prompts.json' % h), made['qs']),
                                     (a4dir / ('NAT4_%s_qsr_prompts.json' % h), made['qsr']), allowance, drops, sums))
    na.build(r / 'dev_set', 'advice', ['b1'], a4dir / 'cloud_prompts.json', count=words)
    pids = [q['prompt_id'] for q in json.loads((a4dir / 'cloud_prompts.json').read_text(encoding='utf-8'))['prompts']]
    jdump(a4dir / 'texts.json', {pid: json.dumps(nac.GOOD_REPLY) for pid in pids})
    jdump(a4dir / 'stops.json', {pid: 'end_turn' for pid in pids})
    cp = a4dir / 'cloud_prompts.json'
    c_ans, c_allow, c_drops = nm.cloud_part(code, cp, H(cp), a4dir / 'texts.json', a4dir / 'stops.json',
                                            a4dir / 'cloud', runner)
    man = {'schema': nm.MANIFEST_SCHEMA, 'chunks': chunks,
           'cloud': [dict(nm.block(c_ans, H(cp), 'cloud', c_drops, sums), at_allowance=c_allow)]}
    a4_manifest = jdump(a4dir / 'MANIFEST.json', man)
    ids20 = [i for i in ids22 if i not in (halves['h01'][3], halves['h02'][5])]
    set20 = t / 'set20'
    copy_items(r / 'dev_set', set20, ids20, build=True)
    import test_ndev22_health as th
    cmd = th.health_cmd(code, fx, t / 'health20.json', dev_sha=ids_sha(ids20), extra=['--dev-items', '20'])
    cmd[cmd.index('--dev-set') + 1] = str(set20)
    rc, text = th.run(cmd)
    assert rc == 0, text[-400:]
    # C2 in miniature: system_advice prompts by light item, passes by a backend that differs on the conflict labels
    order = sorted(ids20, key=lambda i: hashlib.sha256(i.encode()).hexdigest())
    hb_dir = t / 'S_to_lead' / 'C20'
    hb_dir.mkdir(parents=True)
    copy = t / 'C20_SCORE'
    files, prompts, k = {}, {}, 0

    class C2Backend(nac.FakeBackend):
        def generate(self, system, user, n):
            out = super().generate(system, user, n)
            try:
                v = json.loads(out['text'])
            except (TypeError, ValueError, KeyError):
                return out
            if isinstance(v, dict) and v.get('proposals'):
                for prop in v['proposals']:
                    prop['conflict'] = 'no_conflict'
                return dict(out, text=json.dumps(v))
            return out
    for c_no, n in enumerate(SIZES):
        c = 'c%02d' % (c_no + 1)
        members = sorted(order[k:k + n])
        k += n
        s = t / 'c2sets' / c
        copy_items(set20, s, members)
        pf = hb_dir / ('C20_%s_prompts.json' % c)
        na.build(s, 'advice', ['system_advice'], pf, count=words)
        pass_dir = t / 'c2runs' / c
        na.run(pf, pass_dir, backend_factory=C2Backend, reader_for=nac.fake_reader, run_id='fx')
        prompts[c] = {'file': pf.name, 'sha256': H(pf), 'items': n, 'prompts': n, 'groups': ['system_advice'],
                      'items_sha256': ids_sha(members)}
        for f in sorted(pass_dir.rglob('*')):
            if f.is_file():
                rel = 'runs/%s/%s' % (c, f.relative_to(pass_dir).as_posix())
                (copy / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, copy / rel)
                files[rel] = {'bytes': f.stat().st_size, 'sha256': H(f)}
    jdump(copy / 'COPY_MANIFEST.json', {'schema': 'c20-copy-v1', 'files': files})
    hb = jdump(hb_dir / 'C20_HANDBACK.json', {'items': 20, 'items_sha256': ids_sha(ids20), 'code_head': C2_COMMIT,
                                               'chunks': ['c%02d' % (q + 1) for q in range(len(SIZES))], 'sizes': SIZES,
                                               'prompts': prompts})
    sg = jdump(t / 'smoke_go.json', {'reading_sample': {'passed': True, 'last_line': 'PASS'},
                                     'arms': {a: {'go': True, 'reasons': [], 'rows': 4, 'coverage': 1.0}
                                              for a in ('B1', 'QS', 'QSR', 'cloud')}})
    gate = jdump(t / 'SMOKE_GATE.json', {'schema': 'nd36c2-smoke-gate-v1', 'status': 'PASS', 'commit': C2_COMMIT})
    return {'t': t, 'code': code, 'fx': fx, 'a4_manifest': a4_manifest, 'set20': set20, 'ids20': ids20,
            'health': t / 'health20.json', 'hb': hb, 'copy': copy, 'smoke_go': sg, 'gate': gate, 'tr': tr}


def compose(w, work, script=None, **change):
    a = {'--a4-code': str(w['code']), '--c2-code': str(w['code']), '--c2-commit': C2_COMMIT, '--nat4-rows': str(NAT4_ROWS),
         '--a4-manifest': str(w['a4_manifest']), '--expect-a4-manifest-sha256': H(w['a4_manifest']),
         '--handback': str(w['hb']), '--expect-handback-sha256': H(w['hb']), '--copy': str(w['copy']),
         '--expect-copy-manifest-sha256': H(w['copy'] / 'COPY_MANIFEST.json'), '--set': str(w['set20']),
         '--expect-ids-sha256': ids_sha(w['ids20']), '--smoke-go': str(w['smoke_go']),
         '--expect-smoke-go-sha256': H(w['smoke_go']), '--smoke-gate': str(w['gate']),
         '--expect-smoke-gate-sha256': H(w['gate']), '--work': str(work)}
    a.update(change)
    argv = [x for kv in a.items() for x in kv]
    done = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(script or HERE / 'c20_compose.py'), 'make']
                          + argv + ['--fixture-tokenizer', '--skip-head-check'], capture_output=True, text=True,
                          encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    return done.returncode, (done.stdout + done.stderr).strip()


def score(w, man, smoke, tag):
    t = w['t']
    bar = w['fx']['root'] / 'bar.json'
    cmd = [sys.executable, '-X', 'utf8', '-B', str(NAT4_ROWS), 'score', '--code', str(w['code']), '--set', str(w['set20']),
           '--manifest', str(man), '--expect-manifest-sha256', H(man), '--health', str(w['health']),
           '--expect-health-sha256', H(w['health']), '--expect-ids-sha256', ids_sha(w['ids20']), '--items', '20',
           '--smoke-go', str(smoke), '--expect-smoke-go-sha256', H(smoke), '--bar', str(bar), '--expect-bar-sha256', H(bar),
           '--cloud-cut', 'none', '--line', 'read-time', '--work', str(t / ('w_' + tag)),
           '--out', str(t / ('SCORE_%s.json' % tag)), '--rows-out', str(t / ('ROWS_%s.jsonl' % tag))]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL,
                          cwd=tempfile.gettempdir())
    return done.returncode, (done.stdout + done.stderr).strip()


def paired(w, out, stored_score=None, expect_override=None):
    t = w['t']
    st_score = stored_score or t / 'SCORE_STORED.json'
    files = [t / 'SCORE_C2.json', t / 'ROWS_C2.jsonl', t / 'w_C2' / 'QS' / 'local_answers.json', st_score,
             t / 'ROWS_STORED.jsonl', t / 'w_STORED' / 'QS' / 'local_answers.json', NAT4_ROWS,
             NAT4_ROWS.parent.parent / 'NEG_ATT2_LIGHT' / 'nat2_score.py']
    expect = [H(f) for f in files]
    if expect_override:
        expect[expect_override[0]] = expect_override[1]
    cmd = [sys.executable, '-X', 'utf8', '-B', str(HERE / 'c20_paired.py'), '--code', str(w['code']),
           '--nat4-rows', str(t / 'tools' / 'nat4_rows.py'), '--set', str(w['set20']),
           '--expect-ids-sha256', ids_sha(w['ids20']), '--c2-work', str(t / 'w_C2'), '--c2-score', str(t / 'SCORE_C2.json'),
           '--c2-rows', str(t / 'ROWS_C2.jsonl'), '--stored-work', str(t / 'w_STORED'), '--stored-score', str(st_score),
           '--stored-rows', str(t / 'ROWS_STORED.jsonl'), '--out', str(out), '--expect'] + expect
    done = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL,
                          cwd=tempfile.gettempdir())
    return done.returncode, (done.stdout + done.stderr).strip()


def run(t):
    t = Path(t)
    w = world(t)
    res = []
    tools = t / 'tools'
    tools.mkdir()
    shutil.copyfile(NAT4_ROWS, tools / 'nat4_rows.py')
    shutil.copyfile(NAT4_ROWS.parent.parent / 'NEG_ATT2_LIGHT' / 'nat2_score.py', tools / 'nat2_score.py')
    code, text = compose(w, t / 'cw')
    rec = json.loads((t / 'cw' / 'COMPOSE.json').read_text(encoding='utf-8')) if code == 0 else {}
    res.append(('compose: 20 items, 2 attempt 4 chunks, 8 C2 light items present, every C2 item answered, smoke QS go',
                code == 0 and rec.get('a4_chunks_used') == 2 and rec.get('c2_light_items_present') == 8
                and rec.get('c2_items_answered') == 20 and rec.get('c2_items_missing') == 0 and rec.get('smoke_qs_go') is True
                and 'fx-dev' not in json.dumps(rec), text[-600:]))
    sgo = json.loads((t / 'cw' / 'SMOKE_GO_C20.json').read_text(encoding='utf-8')) if code == 0 else {}
    man_c2 = json.loads((t / 'cw' / 'MANIFEST_C2.json').read_text(encoding='utf-8')) if code == 0 else {}
    res.append(('manifests: stand-in QS prompts of attempt 4, C2 rows unchanged under the stand-in header; QSR stored',
                code == 0 and all(ch['qs']['prompts'].endswith('_qs_prompts.json') and ch['qsr']['answers']
                                  for ch in man_c2['chunks'])
                and all(json.loads(Path(ch['qs']['answers']).read_text(encoding='utf-8'))['prompts_sha256'] ==
                        ch['qs']['prompts_sha256'] for ch in man_c2['chunks'])
                and sgo['arms']['QS']['go'] is True, ''))
    rc1, t1 = score(w, t / 'cw' / 'MANIFEST_C2.json', t / 'cw' / 'SMOKE_GO_C20.json', 'C2')
    rc2, t2 = score(w, t / 'cw' / 'MANIFEST_STORED.json', t / 'cw' / 'SMOKE_GO_C20.json', 'STORED')
    res.append(('nat4_rows.py score (attempt 4, unchanged) on both manifests: exit 0', rc1 == 0 and rc2 == 0,
                (t1[-400:], t2[-400:])))
    rc, text = paired(w, t / 'PAIRED.json')
    p = json.loads((t / 'PAIRED.json').read_text(encoding='utf-8')) if rc == 0 else {}
    c2_in = json.loads((t / 'cw' / 'c2qs_h01.json').read_text(encoding='utf-8'))['rows']
    a4_in = json.loads((t / 'cw' / 'a4qs_h01.json').read_text(encoding='utf-8'))['rows']
    res.append(('C2\'s rows reach the scorer: the composed C2 answers differ from attempt 4\'s, and so does the QS '
                'answers file the scorer wrote',
                json.dumps(c2_in, sort_keys=True) != json.dumps(a4_in, sort_keys=True)
                and H(t / 'w_C2' / 'QS' / 'local_answers.json') != H(t / 'w_STORED' / 'QS' / 'local_answers.json'), ''))
    res.append(('paired: exit 0, 10,000 resamples, seed 20261203, M1/M4/M10 and BA with differences, label',
                rc == 0 and p.get('resamples') == 10000 and p.get('seed') == 20261203
                and set(p.get('paired', {})) == {'M1', 'M4', 'M10', 'BA_M1', 'BA_M4', 'BA_M10'}
                and p['paired']['M1']['difference'] is not None and p['c2_items_without_reply'] == 0
                and p['label'].startswith('confirmation on 20 held validation items'), text[-800:]))
    print(text)
    bad = json.loads((t / 'SCORE_STORED.json').read_text(encoding='utf-8'))
    bad['figures']['B1']['M1']['estimate'] = 0.0123
    jdump(t / 'SCORE_STORED_bad.json', bad)
    rc, text = paired(w, t / 'PAIRED_bad.json', stored_score=t / 'SCORE_STORED_bad.json')
    res.append(('paired refuses a stored score whose B1 figure differs from the C2 run\'s', rc == 2 and 'B1 M1' in text, text[-300:]))
    rc, text = paired(w, t / 'PAIRED_bad2.json', expect_override=(1, '0' * 64))
    res.append(('paired refuses a rows file off its digest', rc == 2 and 'not at the SHA-256' in text, text[-300:]))
    # compose refusals and the smoke FAIL
    code, text = compose(w, t / 'cw2', **{'--expect-a4-manifest-sha256': '0' * 64})
    res.append(('compose refuses the attempt 4 manifest off its digest', code == 2 and 'attempt 4 manifest' in text
                and not (t / 'cw2').exists(), text[-300:]))
    fail_gate = jdump(t / 'SMOKE_GATE_FAIL.json', {'schema': 'nd36c2-smoke-gate-v1', 'status': 'FAIL', 'commit': C2_COMMIT})
    code, text = compose(w, t / 'cw3', **{'--smoke-gate': str(fail_gate), '--expect-smoke-gate-sha256': H(fail_gate)})
    g3 = json.loads((t / 'cw3' / 'SMOKE_GO_C20.json').read_text(encoding='utf-8')) if code == 0 else {}
    res.append(('a C2 smoke gate FAIL gives QS no-go in SMOKE_GO_C20.json (the other arms unchanged)',
                code == 0 and g3['arms']['QS']['go'] is False and g3['arms']['B1']['go'] is True, text[-300:]))
    hb = json.loads(w['hb'].read_text(encoding='utf-8'))
    alt_dir = t / 'alt' / 'C20'
    shutil.copytree(w['hb'].parent, alt_dir)
    pf = alt_dir / hb['prompts']['c02']['file']
    v = json.loads(pf.read_text(encoding='utf-8'))
    v['prompts'][0]['item']['round'] = str(v['prompts'][0]['item'].get('round')) + ' (altered)'
    pf.write_text(json.dumps(v), encoding='utf-8')
    hb['prompts']['c02']['sha256'] = H(pf)
    alt_hb = jdump(alt_dir / 'C20_HANDBACK.json', hb)
    code, text = compose(w, t / 'cw4', **{'--handback': str(alt_hb), '--expect-handback-sha256': H(alt_hb)})
    res.append(('compose refuses a C2 prompt whose item is not attempt 4\'s (the stand-in check)',
                code == 2 and 'stand-in does not hold' in text, text[-300:]))
    src = (HERE / 'c20_compose.py').read_text(encoding='utf-8')
    neutral = src.replace("            need(json.dumps(a4_items[i], sort_keys=True) == json.dumps(c2_items[i][1], sort_keys=True),\n"
                          "                 'a C2 prompt\\'s item is not the attempt 4 QS prompt\\'s item (the stand-in does not hold)')\n", '')
    (t / 'neutral').mkdir()
    shutil.copyfile(HERE / 'c20_compose.py', t / 'neutral' / 'orig.py')
    (t / 'neutral' / 'c20_compose.py').write_text(neutral, encoding='utf-8')
    code, text = compose(w, t / 'cw5', script=t / 'neutral' / 'c20_compose.py',
                         **{'--handback': str(alt_hb), '--expect-handback-sha256': H(alt_hb)})
    res.append(('neutralised: without the item check the altered item passes the stand-in step (refused later, if at '
                'all, only by the reread of the pass made from the unaltered file)',
                neutral != src and 'stand-in does not hold' not in text
                and (code == 0 or 'reread_replies advisor exit' in text), text[-300:]))
    alt_copy = t / 'alt_copy'
    shutil.copytree(w['copy'], alt_copy)
    m = json.loads((alt_copy / 'COPY_MANIFEST.json').read_text(encoding='utf-8'))
    first = sorted(m['files'])[0]
    (alt_copy / first).write_bytes((alt_copy / first).read_bytes() + b' ')
    code, text = compose(w, t / 'cw6', **{'--copy': str(alt_copy)})
    res.append(('compose refuses a copied file off its digest', code == 2 and 'size and SHA-256' in text, text[-300:]))
    part_copy = t / 'part_copy'
    shutil.copytree(w['copy'], part_copy)
    m = json.loads((part_copy / 'COPY_MANIFEST.json').read_text(encoding='utf-8'))
    shutil.rmtree(part_copy / 'runs' / 'c03')
    m['files'] = {k: v for k, v in m['files'].items() if not k.startswith('runs/c03/')}
    jdump(part_copy / 'COPY_MANIFEST.json', m)
    code, text = compose(w, t / 'cw7', **{'--copy': str(part_copy),
                                          '--expect-copy-manifest-sha256': H(part_copy / 'COPY_MANIFEST.json')})
    r7 = json.loads((t / 'cw7' / 'COMPOSE.json').read_text(encoding='utf-8')) if code == 0 else {}
    res.append(('a C2 light item absent from the copy: exit 0, its 3 items missing (rule 20), counted',
                code == 0 and r7.get('c2_items_missing') == 3 and r7.get('c2_light_items_present') == 7, text[-300:]))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--keep', default=None)
    a = ap.parse_args(argv)
    if a.keep:
        Path(a.keep).mkdir(parents=True, exist_ok=False)
        out = run(a.keep)
    else:
        with tempfile.TemporaryDirectory(prefix='c20_score_', ignore_cleanup_errors=True) as t:
            out = run(t)
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % (str(detail)[-600:],)))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
