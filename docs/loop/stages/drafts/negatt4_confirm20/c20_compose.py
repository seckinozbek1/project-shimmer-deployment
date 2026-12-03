"""Attempt 4 confirmation on 20 items, role S side, before scoring: the two nat4_rows.py manifests (nat4-manifest-v1)
that let the attempt 4 scorer, unchanged (nat4_rows.py 11a716b2, nat2_score.py 7a72817d, the bound tree 87541262), score
Shimmer C2's replies composed into QS with the stored attempt 4 B1 answers, beside the stored B1, QS, QSR and cloud, on
the 20 items only. Lead helper, 3 Dec 2026. Python and the tokenizer only; no model, no network. Prints counts and
digests only, never an item id, a prompt or a reply text.

Why a stand-in prompts file. The bound tree cannot read a prompts file built at C2 (ce57a0e1): its check_config refuses
the coherent2 advice template ("the advice template fills {retrieved} once"; proven on a fixture build, LAUNCH_STEPS
step 11). nat4_rows reads the QS prompts file for two things only: the items (one system_advice prompt per item) and the
quote gate's source (neg_quote_gate.quote_source: the {mandate}, {positions}, {articles} and {retrieved} slots rendered
from the item; {retrieved} is empty when retrieval is off for system_advice). So each C2 answers row is scored against
attempt 4's own QS prompts file of the same item: this tool checks, before any manifest is written, that (a) the C2
prompt's item and the attempt 4 QS prompt's item are the same JSON object, item by item, and (b) the bound tree reads
each stand-in file and has retrieval off for system_advice in it. The C2 answers rows are copied unchanged; only the
file header names the stand-in prompts digest (recorded with the C2 prompts digest beside it).

Order (every check before the work folder is written; a refusal writes no manifest, exit 2):
1. Inputs held to the SHA-256s given: attempt 4's MANIFEST.json (score_r3, 50204faf), the C20 hand-back, the lead's
   copy manifest of the C2 pass folders (every listed file at its size and SHA-256, no other file, no link), attempt
   4's smoke_go.json (b42aa0ea), the C2 smoke gate SMOKE_GATE.json, nat4_rows.py beside its pin; the scoring set holds
   the 20 items of the id digest given.
2. Per C2 light item present in the copy (runs/<light item>/: the nval40 pass folder): in a child process on the C2
   tree, the C2 tree's tools/reread_replies.py advisor --run (byte-identical to the bound tree's) writes the v2
   answers file, and nat4_rows.at_allowance (the pinned function) runs with the C2 tree's neg_advisor and reply_records
   on a view of the pass whose advice rows carry their item_id. A light item absent from the copy has no rows: its
   items are "missing" in QS (rule 20).
3. In a child process on the bound tree: each stand-in prompts file reads, with retrieval off for system_advice.
4. Per attempt 4 chunk that holds any of the 20 (each of the 20 in exactly one chunk's B1 rows): B1 rows of the 20
   (the chunk's qs answers file, group b1), stored QS rows (group system_advice), stored QSR rows, and the C2 QS rows
   (from the step 2 files) under the stand-in header; the cloud parts' rows of the 20. Every filtered file keeps its
   source's header and rows unchanged. at_allowance lists are those of attempt 4 (B1, QS, QSR, cloud) filtered to the
   20, and step 2's for C2.
5. MANIFEST_C2.json (QS = C2 composed with stored B1; QSR = attempt 4 stored QSR, information) and MANIFEST_STORED.json
   (QS = attempt 4 stored QS); SMOKE_GO_C20.json: attempt 4's smoke go with the QS arm read from the C2 smoke gate
   (go when PASS for C2's commit), every other arm copied unchanged; COMPOSE.json (counts and digests).

    py -3.12 -X utf8 c20_compose.py make --a4-code A4_TREE --c2-code C2_TREE --c2-commit C2 --nat4-rows NAT4_ROWS
        --a4-manifest MANIFEST.json --expect-a4-manifest-sha256 H --handback C20_HANDBACK.json --expect-handback-sha256 H
        --copy COPY_FOLDER --expect-copy-manifest-sha256 H --set SET20 --expect-ids-sha256 H
        --smoke-go smoke_go.json --expect-smoke-go-sha256 H --smoke-gate SMOKE_GATE.json --expect-smoke-gate-sha256 H
        --work NEW_WORK
"""
import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
A4_HEAD = '87541262f11a53cb367f3015f8b208c9a64a3968'
NAT4_ROWS_SHA = '11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1'
MANIFEST_SCHEMA = 'nat4-manifest-v1'
COPY_SCHEMA = 'c20-copy-v1'
RR_SCHEMA = 'neg-advisor-answers-v2'
MEASUREMENT = 'replay_measurement.json'
ITEMS = 20
GROUP = 'system_advice'
ARMS = ('B1', 'QS', 'QSR', 'cloud')


class Refused(Exception):
    pass


def need(cond, why):
    if not cond:
        raise Refused(why)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ids_sha(ids):
    return hashlib.sha256(''.join(i + '\n' for i in ids).encode('utf-8')).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def held(path, want, what):
    need(Path(path).is_file() and sha(path) == str(want).lower(), 'the %s is missing or not at the SHA-256 given' % what)


def is_link(p):
    p = str(p)
    return os.path.islink(p) or (os.path.lexists(p) and bool(getattr(os.stat(p, follow_symlinks=False), 'st_reparse_tag', 0)))


def write_new(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(value, indent=1, sort_keys=True) + '\n')
    return sha(path)


def child_env():
    return dict(os.environ, KMP_DUPLICATE_LIB_OK='TRUE', PYTHONDONTWRITEBYTECODE='1')


def child(argv, cwd):
    done = subprocess.run([sys.executable, '-X', 'utf8', '-B'] + [str(x) for x in argv], capture_output=True, text=True,
                          encoding='utf-8', errors='replace', cwd=str(cwd), stdin=subprocess.DEVNULL, env=child_env(),
                          creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    lines = [l for l in (done.stdout or '').splitlines() if l.strip()]
    need(done.returncode == 0 and lines, 'exit %d from %s %s: %s' % (
        done.returncode, Path(str(argv[0])).name, argv[1] if len(argv) > 1 else '',
        (lines[-1] if lines else (done.stderr or '').strip()[-200:])[:200]))
    return json.loads(lines[-1])


# ---- child: C2 tree --------------------------------------------------------------------------------------------------

def prompt_items(prompts_path):
    return {p['prompt_id']: p['item_id'] for p in read_json(prompts_path)['prompts']}


def pass_view(pass_dir, prompts, view):
    """replay_measurement.json with each advice row's item_id from the prompts file by prompt id, the reply records
    (audit/model_replies/*.json) copied byte for byte (as nat4_manifest.pass_view)."""
    src, view = Path(pass_dir), Path(view)
    need(not view.exists(), '%s exists already (nothing is overwritten)' % view.name)
    by = prompt_items(prompts)
    m = read_json(src / MEASUREMENT)
    rows = []
    for r in m.get('rows') or []:
        r = dict(r)
        if r.get('form') == 'advice':
            need(r.get('prompt_id') in by, 'a measurement row names a prompt its prompts file does not hold')
            need(r.get('item_id') in (None, by[r['prompt_id']]), 'a measurement row names another item than its prompt')
            r['item_id'] = by[r['prompt_id']]
        rows.append(r)
    view.mkdir(parents=True)
    (view / MEASUREMENT).write_text(json.dumps(dict(m, rows=rows), sort_keys=True), encoding='utf-8')
    replies = src / 'audit' / 'model_replies'
    if replies.is_dir():
        (view / 'audit' / 'model_replies').mkdir(parents=True)
        for f in sorted(replies.glob('*.json')):
            need(f.is_file() and not is_link(f), 'a reply record is not a plain file')
            (view / 'audit' / 'model_replies' / f.name).write_bytes(f.read_bytes())
            need(sha(view / 'audit' / 'model_replies' / f.name) == sha(f), 'a reply record changed while it was copied')
    return view


class FixtureTok:
    """Fixture proofs only: every reply counts 1 token (no reply reaches its allowance)."""
    def encode(self, text, add_special_tokens=False):
        return [0]


def cmd_c2_pass(a):
    code = Path(a.c2_code)
    out_base = Path(a.out_base)
    answers = Path(str(out_base) + '_answers.json')
    need(not answers.exists(), '%s exists already' % answers.name)
    done = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(code / 'tools' / 'reread_replies.py'), 'advisor',
                           '--prompts', str(a.prompts), '--run', str(a.pass_dir), '--out', str(answers)],
                          capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=str(code),
                          stdin=subprocess.DEVNULL, env=child_env())
    need(done.returncode == 0, 'reread_replies advisor exit %d' % done.returncode)
    value = read_json(answers)
    need(value.get('schema') == RR_SCHEMA and value.get('prompts_sha256') == str(a.want).lower(),
         '%s is not a v2 answers file of its prompts' % answers.name)
    said = (done.stdout or '').strip()
    try:
        drops = json.loads(said)
    except ValueError:
        drops = json.loads(said.splitlines()[-1])
    view = pass_view(a.pass_dir, a.prompts, Path(str(out_base) + '_pass_view'))
    spec = importlib.util.spec_from_file_location('nat4_rows_pinned', a.nat4_rows)
    nr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nr)
    na, rr = nr.code_module(code, 'neg_advisor'), nr.code_module(code, 'reply_records')
    if a.fixture_tokenizer:
        tok, tok_kind = FixtureTok(), 'fixture (not a real count)'
    else:
        from transformers import AutoTokenizer
        tok, tok_kind = AutoTokenizer.from_pretrained(na.TOKENIZER, local_files_only=True), 'B1 tokenizer, local cache'
    groups = nr.at_allowance(na, tok, a.prompts, view, rr)
    items = set(prompt_items(a.prompts).values())
    ids = groups.get(GROUP) or []
    need(set(groups) <= {GROUP} and all(i in items for i in ids), 'an at-allowance id is not a system_advice item of its prompts')
    print(json.dumps({'answers': str(answers), 'answers_sha256': sha(answers), 'rows': len(value.get('rows') or []),
                      'drops': drops, 'at_allowance': sorted(ids), 'tokenizer': tok_kind}))
    return 0


# ---- child: bound tree ---------------------------------------------------------------------------------------------

def cmd_a4_check(a):
    sys.path[:0] = [str(Path(a.a4_code) / p) for p in ('scripts', 'tools', 'benchmark/baselines')]
    import neg_advisor as na
    out = []
    for p in a.prompts:
        v = na.read_file(p)
        need(not na.retrieval_of(v['config'], GROUP), 'retrieval is on for system_advice in a stand-in prompts file')
        out.append({'prompts_sha256': sha(p), 'system_advice': sum(1 for q in v['prompts'] if q['group'] == GROUP)})
    print(json.dumps({'read': out}))
    return 0


# ---- make ----------------------------------------------------------------------------------------------------------

def _path(base, p):
    p = Path(p)
    return p if p.is_absolute() else Path(base) / p


def block_file(base, block, key):
    if block.get(key) is None:
        return None
    p = _path(base, block[key])
    need(p.is_file() and sha(p) == str(block[key + '_sha256']).lower(), 'an attempt 4 manifest file is not at its SHA-256')
    return p


def check_copy(copy, expect):
    copy = Path(copy)
    man = copy / 'COPY_MANIFEST.json'
    held(man, expect, 'copy manifest')
    value = read_json(man)
    need(value.get('schema') == COPY_SCHEMA and isinstance(value.get('files'), dict), 'the copy manifest is not c20-copy-v1')
    seen = set()
    for root, dirs, files in os.walk(copy):
        for d in dirs:
            need(not is_link(Path(root) / d), 'a link or junction in the copy folder')
        for f in files:
            p = Path(root) / f
            need(not is_link(p), 'a link in the copy folder')
            rel = p.relative_to(copy).as_posix()
            if rel == 'COPY_MANIFEST.json' or not rel.startswith('runs/'):
                continue
            seen.add(rel)
    need(seen == set(value['files']), 'the copy folder holds other files under runs/ than its manifest lists')
    for rel, row in value['files'].items():
        p = copy / rel
        need(p.stat().st_size == row['bytes'] and sha(p) == row['sha256'], 'a copied file is not at its size and SHA-256')
    return value


def filtered(src, keep, group=None, header=None, view=None):
    """A copy of an answers file holding only the rows of `keep` (and of `group`), rows unchanged."""
    value = read_json(src)
    rows = [r for r in value.get('rows') or [] if r.get('item_id') in keep and (group is None or r.get('group') == group)]
    out = dict(value, rows=rows)
    if header is not None:
        out['prompts_sha256'] = header
    if view is not None:
        out['c20_view'] = view
    return out


def make(a):
    held(a.nat4_rows, NAT4_ROWS_SHA, 'nat4_rows.py (11a716b2)')
    head = subprocess.run(['git', '-C', str(a.a4_code), 'rev-parse', 'HEAD'], capture_output=True, text=True,
                          stdin=subprocess.DEVNULL).stdout.strip()
    need(a.skip_head_check or head == A4_HEAD, 'the bound checkout is not at 87541262')
    held(a.a4_manifest, a.expect_a4_manifest_sha256, 'attempt 4 manifest')
    held(a.handback, a.expect_handback_sha256, 'C20 hand-back')
    held(a.smoke_go, a.expect_smoke_go_sha256, 'attempt 4 smoke go file')
    held(a.smoke_gate, a.expect_smoke_gate_sha256, 'C2 smoke gate file')
    need(len(a.c2_commit) == 40, '--c2-commit takes the full 40-character hash')
    work = Path(a.work)
    need(not work.exists(), 'the work folder exists already (nothing is overwritten)')
    ids = sorted(p.parent.name for p in Path(a.set).glob('items/*/key.json'))
    need(len(ids) == ITEMS and ids_sha(ids) == a.expect_ids_sha256.lower(), 'the scoring set is not the 20 items given')
    keep = set(ids)
    hb = read_json(a.handback)
    need(hb.get('items_sha256') == a.expect_ids_sha256.lower() and hb.get('code_head') == a.c2_commit.lower(),
         'the hand-back names other items or another commit')
    copy = check_copy(a.copy, a.expect_copy_manifest_sha256)
    a4 = read_json(a.a4_manifest)
    need(a4.get('schema') == MANIFEST_SCHEMA, 'the attempt 4 manifest is not nat4-manifest-v1')
    base = Path(a.a4_manifest).resolve().parent
    # C2 light items: their prompts files (from the hand-back folder, at the hand-back digests) and their items
    c2_prompts, c2_items = {}, {}
    for c in list(hb['chunks']):
        row = hb['prompts'][c]
        p = Path(a.handback).parent / row['file']
        held(p, row['sha256'], 'C2 prompts file %s' % c)
        c2_prompts[c] = p
        for q in read_json(p)['prompts']:
            need(q.get('group') == GROUP and q.get('form') == 'advice', 'a C2 prompt is not system_advice advice')
            c2_items[q['item_id']] = (c, q['item'])
    need(set(c2_items) == keep, 'the C2 light items do not hold exactly the 20')
    # attempt 4 chunks: where each of the 20 sits, and the stand-in item check
    where, chunks = {}, []
    for ch in a4['chunks']:
        b1p = block_file(base, ch['b1'], 'answers')
        if b1p is None:
            continue
        here = {r['item_id'] for r in read_json(b1p).get('rows') or [] if r.get('group') == 'b1'} & keep
        if not here:
            continue
        for i in here:
            need(i not in where, 'an item of the 20 has B1 rows in two attempt 4 chunks')
            where[i] = ch['name']
        qs_prompts = _path(base, ch['qs']['prompts'])
        need(sha(qs_prompts) == str(ch['qs']['prompts_sha256']).lower(), 'an attempt 4 QS prompts file is off its digest')
        a4_items = {q['item_id']: q['item'] for q in read_json(qs_prompts)['prompts'] if q.get('group') == GROUP}
        for i in here:
            need(i in a4_items, 'an attempt 4 QS prompts file lacks a system_advice prompt of its item')
            need(json.dumps(a4_items[i], sort_keys=True) == json.dumps(c2_items[i][1], sort_keys=True),
                 'a C2 prompt\'s item is not the attempt 4 QS prompt\'s item (the stand-in does not hold)')
        chunks.append((ch, sorted(here), b1p, qs_prompts))
    need(set(where) == keep, '%d of the 20 have no stored B1 rows in the attempt 4 manifest' % len(keep - set(where)))
    # step 3: the bound tree reads every stand-in prompts file, retrieval off for system_advice
    checked = child([HERE / 'c20_compose.py', 'a4-check', '--a4-code', a.a4_code]
                    + sum([['--prompts', str(q)] for _c, _h, _b, q in chunks], []), a.a4_code)
    need(len(checked['read']) == len(chunks), 'the bound tree did not read every stand-in prompts file')
    work.mkdir(parents=True)
    # step 2: C2 answers per light item present in the copy
    c2_rows, c2_allow, c2_record, present = {}, set(), {}, []
    for c in hb['chunks']:
        pass_dir = Path(a.copy) / 'runs' / c
        if not (pass_dir / MEASUREMENT).is_file():
            c2_record[c] = {'present': False}
            continue
        present.append(c)
        argv = [HERE / 'c20_compose.py', 'c2-pass', '--c2-code', a.c2_code, '--prompts', c2_prompts[c],
                '--want', sha(c2_prompts[c]), '--pass', pass_dir, '--out-base', work / ('c2_%s' % c),
                '--nat4-rows', a.nat4_rows] + (['--fixture-tokenizer'] if a.fixture_tokenizer else [])
        said = child(argv, a.c2_code)
        for r in read_json(said['answers'])['rows']:
            if r.get('group') == GROUP:
                need(r['item_id'] not in c2_rows, 'a C2 item is answered in two light items')
                c2_rows[r['item_id']] = r
        c2_allow |= set(said['at_allowance'])
        c2_record[c] = {'present': True, 'answers_sha256': said['answers_sha256'], 'rows': said['rows'],
                        'drops': said['drops'], 'at_allowance': len(said['at_allowance']), 'tokenizer': said['tokenizer'],
                        'prompts_sha256': sha(c2_prompts[c])}
    # step 4: filtered files and the two manifests
    man_c2 = {'schema': MANIFEST_SCHEMA, 'chunks': [], 'cloud': []}
    man_st = {'schema': MANIFEST_SCHEMA, 'chunks': [], 'cloud': []}
    files = {}

    def put(name, value):
        files[name] = write_new(work / name, value)
        return str(work / name)
    for ch, here, b1p, qs_prompts in chunks:
        h = ch['name']
        hs = set(here)
        allow = ch.get('at_allowance') or {}
        b1f = put('b1_%s.json' % h, filtered(b1p, hs, 'b1'))
        b1_block = {'answers': b1f, 'answers_sha256': files['b1_%s.json' % h],
                    'prompts_sha256': ch['b1']['prompts_sha256']}
        qs_src = block_file(base, ch['qs'], 'answers')
        qsr_src = block_file(base, ch['qsr'], 'answers')
        st_qs = {'prompts': str(qs_prompts), 'prompts_sha256': ch['qs']['prompts_sha256'], 'answers': None,
                 'answers_sha256': None}
        if qs_src is not None:
            f = put('a4qs_%s.json' % h, filtered(qs_src, hs, GROUP))
            st_qs.update(answers=f, answers_sha256=files['a4qs_%s.json' % h])
        qsr = {'prompts': str(_path(base, ch['qsr']['prompts'])), 'prompts_sha256': ch['qsr']['prompts_sha256'],
               'answers': None, 'answers_sha256': None}
        if qsr_src is not None:
            f = put('a4qsr_%s.json' % h, filtered(qsr_src, hs, GROUP))
            qsr.update(answers=f, answers_sha256=files['a4qsr_%s.json' % h])
        rows = [c2_rows[i] for i in here if i in c2_rows]
        c2_qs = {'prompts': str(qs_prompts), 'prompts_sha256': ch['qs']['prompts_sha256'], 'answers': None,
                 'answers_sha256': None}
        if rows:
            view = {'rule': 'C2 answers rows unchanged; header names attempt 4\'s QS prompts file of the same items '
                            '(stand-in: the bound tree cannot read a C2 prompts file; items checked equal)',
                    'c2_answers_sha256': sorted({c2_record[c2_items[i][0]]['answers_sha256'] for i in here if i in c2_rows}),
                    'c2_prompts_sha256': sorted({sha(c2_prompts[c2_items[i][0]]) for i in here if i in c2_rows})}
            f = put('c2qs_%s.json' % h, {'schema': RR_SCHEMA, 'prompts_sha256': ch['qs']['prompts_sha256'],
                                         'rows': rows, 'c20_view': view})
            c2_qs.update(answers=f, answers_sha256=files['c2qs_%s.json' % h])
        flt = lambda xs: sorted(set(xs or []) & hs)  # noqa: E731
        man_st['chunks'].append({'name': h, 'b1': b1_block, 'qs': st_qs, 'qsr': qsr,
                                 'at_allowance': {'b1': flt(allow.get('b1')), 'qs': flt(allow.get('qs')),
                                                  'qsr': flt(allow.get('qsr'))}})
        man_c2['chunks'].append({'name': h, 'b1': b1_block, 'qs': c2_qs, 'qsr': qsr,
                                 'at_allowance': {'b1': flt(allow.get('b1')), 'qs': flt(c2_allow),
                                                  'qsr': flt(allow.get('qsr'))}})
    for k, part in enumerate(a4['cloud']):
        p = block_file(base, part, 'answers')
        entry = {'answers': None, 'answers_sha256': None, 'prompts_sha256': part['prompts_sha256'], 'at_allowance': []}
        if p is not None:
            f = put('cloud_%d.json' % k, filtered(p, keep))
            entry.update(answers=f, answers_sha256=files['cloud_%d.json' % k],
                         at_allowance=sorted(set(part.get('at_allowance') or []) & keep))
        man_c2['cloud'].append(entry)
        man_st['cloud'].append(dict(entry))
    sg = read_json(a.smoke_go)
    gate = read_json(a.smoke_gate)
    arms = dict(sg.get('arms') or {})
    need(set(arms) == set(ARMS), 'attempt 4\'s smoke go file does not hold the four arms')
    ok = gate.get('status') == 'PASS' and gate.get('commit') == a.c2_commit.lower() \
        and gate.get('schema') == 'nd36c2-smoke-gate-v1'
    arms['QS'] = {'go': bool(ok), 'reasons': [] if ok else ['C2 rule 32 smoke gate not PASS for this commit'],
                  'source': 'C20 SMOKE_GATE.json %s (rule 32, nd36c2_smoke.py gate)' % sha(a.smoke_gate)}
    sg_out = dict(sg, arms=arms, c20_note='attempt 4 smoke go (b42aa0ea) with the QS arm read from the C2 smoke gate')
    files['SMOKE_GO_C20.json'] = write_new(work / 'SMOKE_GO_C20.json', sg_out)
    files['MANIFEST_C2.json'] = write_new(work / 'MANIFEST_C2.json', man_c2)
    files['MANIFEST_STORED.json'] = write_new(work / 'MANIFEST_STORED.json', man_st)
    missing_c2 = len(keep - set(c2_rows))
    record = {'schema': 'c20-compose-v1', 'items': ITEMS, 'items_sha256': ids_sha(ids),
              'a4_manifest_sha256': sha(a.a4_manifest), 'handback_sha256': sha(a.handback),
              'copy_manifest_sha256': sha(Path(a.copy) / 'COPY_MANIFEST.json'), 'c2_commit': a.c2_commit.lower(),
              'a4_chunks_used': len(chunks), 'c2_light_items': len(hb['chunks']), 'c2_light_items_present': len(present),
              'c2_items_answered': len(c2_rows), 'c2_items_missing': missing_c2, 'c2_at_allowance': len(c2_allow & keep),
              'c2_passes': c2_record, 'standin_read': checked['read'], 'smoke_qs_go': bool(ok), 'files': files,
              'c20_compose_sha256': sha(__file__), 'note': 'counts and digests only; no item id'}
    files['COMPOSE.json'] = write_new(work / 'COMPOSE.json', record)
    return record


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='command', required=True)
    m = sub.add_parser('make')
    for n in ('a4-code', 'c2-code', 'c2-commit', 'nat4-rows', 'a4-manifest', 'expect-a4-manifest-sha256', 'handback',
              'expect-handback-sha256', 'copy', 'expect-copy-manifest-sha256', 'set', 'expect-ids-sha256', 'smoke-go',
              'expect-smoke-go-sha256', 'smoke-gate', 'expect-smoke-gate-sha256', 'work'):
        m.add_argument('--' + n, required=True)
    m.add_argument('--fixture-tokenizer', action='store_true', help='fixture proofs only')
    m.add_argument('--skip-head-check', action='store_true', help='fixture proofs only (an exported tree has no git)')
    c = sub.add_parser('c2-pass')
    for n in ('c2-code', 'prompts', 'want', 'out-base', 'nat4-rows'):
        c.add_argument('--' + n, required=True)
    c.add_argument('--pass', dest='pass_dir', required=True)
    c.add_argument('--fixture-tokenizer', action='store_true')
    k = sub.add_parser('a4-check')
    k.add_argument('--a4-code', required=True)
    k.add_argument('--prompts', action='append', required=True)
    a = ap.parse_args(argv)
    try:
        if a.command == 'c2-pass':
            return cmd_c2_pass(a)
        if a.command == 'a4-check':
            return cmd_a4_check(a)
        rec = make(a)
    except (Refused, OSError, ValueError, KeyError, TypeError) as exc:
        print('refused: %s' % (exc if isinstance(exc, Refused) else '%s: %s' % (type(exc).__name__, str(exc)[:300])))
        return 2
    if a.fixture_tokenizer:
        print('fixture tokenizer: at-allowance counts are not real counts')
    print('C20 compose: %d items (%s); attempt 4 chunks %d; C2 light items present %d of %d; C2 items answered %d, '
          'missing %d; C2 at allowance %d; smoke QS %s; MANIFEST_C2 %s; MANIFEST_STORED %s; SMOKE_GO_C20 %s; COMPOSE %s' % (
              rec['items'], rec['items_sha256'], rec['a4_chunks_used'], rec['c2_light_items_present'],
              rec['c2_light_items'], rec['c2_items_answered'], rec['c2_items_missing'], rec['c2_at_allowance'],
              'go' if rec['smoke_qs_go'] else 'no-go', rec['files']['MANIFEST_C2.json'],
              rec['files']['MANIFEST_STORED.json'], rec['files']['SMOKE_GO_C20.json'], rec['files']['COMPOSE.json']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
