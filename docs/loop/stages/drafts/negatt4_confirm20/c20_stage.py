"""Attempt 4 confirmation on 20 items: the light path's staged folder (negatt4_confirm20/LAUNCH_STEPS.md step 6). Lead
side, hashes only. Generalised from nd36c2_stage.py (dev36 C2) with these changes: 20 items, sizes and the smoke item
from c20_plan.py's PLAN.json (schema c20-plan-v1), role S's C20 hand-back (c20_build.py) with C2's config digest, and
attempt 4's own replay passes file (external/s05/NEG_ATT4_LIGHT/passes_nval40.json, 72e7077a, pass name nval40,
copied byte for byte), so the evidence lands under <item>/B1/b1/nval40 as attempt 4's did. The staging tool is this
file: attempt 4's nat4_stage.py staged two-group files (b1 and system_advice, 2 prompts an item) and QSR files, which
this run does not have; nd36c2_stage.py is the one-group (system_advice) stager this one generalises.

No prompt, item or reply is opened by the lead: each prompts file is copied byte for byte and held to the SHA-256 in
C20_HANDBACK.json; tools/loop/light_run.py's own item_list then reads the staged folder exactly as a run will, with the
bound commit's reader (light_run.bound_declaration over code_package(C2)), and only counts and digests are printed.

    py -3.12 -X utf8 c20_stage.py --plan PLAN.json --commit C2 --expect-ids-sha256 HEX --expect-config-sha256 HEX
        --prereg PASS_LINE [--handback H] [--staged DIR] [--passes P] [--main M]
    (dry run only) --bound-tree TREE: the bound reader over a local tree's files instead of code_package(commit)

Layout written: <staged>/<light item>/workload/ (w01.tar.gz unpacked), <staged>/<light item>/b1/items.json,
<staged>/<light item>/b1/replay_prompts.json (C20_<light item>_prompts.json); <staged>/staged_digests.json; the
passes file at --passes. The staged folder must not exist. Exit 0 staged, 2 refused.
"""
import argparse
import hashlib
import json
import shutil
import sys
import tarfile
from pathlib import Path

MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
ROLES = Path(r'<USER_HOME>\local\shimmer-roles')
L2 = MAIN / 'external' / 's05' / 'NEGATT4_CONFIRM20'
PREFIX = 'C20'
ITEMS = 20
GROUPS = ['system_advice']
PER_ITEM = 1
CONTEXT = 32768
OLD_CONFIGS = ('3a0bef3ba40263fd2480d4fc577816440ebd748b57379d57a889776562bf2eac',
               '2d6762e49023875b00ce2cd5368f38a0391236e3a8d5fc93fe0a12f87e0b07ba',
               '4cea2c30ec58f706b80a1ffcc5b6d316da604792b86e39305e8570322651638c')
W01_SHA = '926060bbfb974b5c82d32d4cc4f49be67c6cf118edf0393e1c4d478180914eaa'
ITEMS_SHA = '783fd2f82fc843089d888243b3ce757a9126890477210c27243e20226cc9604c'
PASSES_SHA = '72e7077aafbb940d89333c213bb16b00ea4a2e24e135f6c8eb8c69ac9185e8ef'
PASSES = [{'name': 'nval40', 'replay': True, 'args': ['--paths', 'sdpa']}]
BOUND_PARTS = ('tools', 'scripts', 'benchmark/baselines')


class Refused(Exception):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def need(cond, why):
    if not cond:
        raise Refused(why)


def read_plan(plan):
    need(plan is not None and Path(plan).is_file(), 'name --plan: c20_plan.py\'s PLAN.json gives the sizes and the smoke')
    value = json.loads(Path(plan).read_text(encoding='utf-8'))
    need(value.get('schema') == 'c20-plan-v1' and sum(value['sizes']) == ITEMS and max(value['sizes']) <= 3,
         'the plan file is not a c20 plan of 20 prompts in light items of at most 3')
    smoke = {'id': value['smoke_id'], 'prompts': value['smoke']['prompts']} if value.get('smoke') else None
    return tuple(value['sizes']), smoke


def tree_files(tree):
    tree = Path(tree)
    out = {}
    for part in BOUND_PARTS:
        for p in sorted((tree / part).rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and '.git' not in p.parts:
                out[p.relative_to(tree).as_posix()] = p.read_bytes()
    return out


def stage(handback, staged, expect_ids, prereg, passes_path, plan, main=MAIN, item_list=None, held_out_refusal=None,
          canonical=None, commit=None, declare_for=None, bound_tree=None, expect_config=None, new_tokens=6144,
          method='reason_first'):
    main = Path(main)
    sizes, smoke = read_plan(plan)
    chunks = tuple('c%02d' % k for k in range(1, len(sizes) + 1))
    limit = CONTEXT - new_tokens
    if item_list is None:
        sys.path[:0] = [str(main / 'tools' / 'loop'), str(main / 'tools'), str(main / 'scripts')]
        import light_run
        item_list, held_out_refusal, canonical = light_run.item_list, light_run.held_out_refusal, light_run.canonical
        need(hasattr(light_run, 'bound_declaration'), 'this light_run.py has no bound reader (a7c40f85 or later)')
        if bound_tree is not None:
            files = tree_files(bound_tree)
            declare_for = lambda c: light_run.bound_declaration(files)  # noqa: E731
        elif commit is not None:
            declare_for = lambda c: light_run.bound_declaration(light_run.code_package(c)[0])  # noqa: E731
    need(commit is not None, 'name --commit C2: the staged prompts are read by the bound commit\'s reader')
    w01 = main / 'external' / 's05' / 'NEG_DEV22_B1' / 'inputs' / 'w01.tar.gz'
    items_json = main / 'external' / 's05' / 'NEG_DEV22_B1' / 'inputs' / 'items.json'
    passes_src = main / 'external' / 's05' / 'NEG_ATT4_LIGHT' / 'passes_nval40.json'
    need(held_out_refusal(staged) is None, 'the staged path carries a held-out marker')
    need(not Path(staged).exists(), 'the staged folder exists already (nothing is overwritten)')
    need(Path(handback).is_file(), 'no %s_HANDBACK.json yet: wait for role S' % PREFIX)
    need((Path(handback).parent / ('%s_DONE.json' % PREFIX)).is_file(), 'role S has not written %s_DONE.json: wait' % PREFIX)
    hb = json.loads(Path(handback).read_text(encoding='utf-8-sig'))
    need(hb.get('items') == ITEMS and isinstance(hb.get('items_sha256'), str) and len(hb['items_sha256']) == 64,
         'the hand-back names no 20-item digest')
    need(expect_ids is not None and hb['items_sha256'] == expect_ids.lower(), 'the 20-item digest is not the expected one')
    need(hb.get('items_inside_val40') is True, 'the hand-back does not say the 20 are inside val40')
    need(hb.get('position_checks') == 'on' and hb.get('groups') == GROUPS and hb.get('method') == method
         and hb.get('strategy_line') == 'on',
         'the hand-back is not system_advice with position_checks on, method %s and strategy_line on' % method)
    need(isinstance(hb.get('config_sha256'), str) and hb['config_sha256'] not in OLD_CONFIGS,
         'the hand-back\'s config digest is an old one')
    need(expect_config is not None and hb['config_sha256'] == str(expect_config).lower(),
         'the hand-back\'s config digest is not the recorded C2 one (--expect-config-sha256)')
    tok = hb.get('tokens') or {}
    need(isinstance(tok.get('max'), int) and 0 < tok['max'] <= limit and tok.get('max_new_tokens') == new_tokens
         and tok['max'] + new_tokens <= CONTEXT,
         'the hand-back\'s largest prompt (%r tokens) or allowance (%r) is outside %d + %d <= %d'
         % (tok.get('max'), tok.get('max_new_tokens'), limit, new_tokens, CONTEXT))
    need(hb.get('code_head') == str(commit).lower(), 'the hand-back was built at another commit than --commit')
    need(hb.get('chunks') == list(chunks) and hb.get('sizes') == list(sizes), 'the hand-back names other light items')
    need((hb.get('smoke_id') == smoke['id'] and hb.get('smoke_items') == smoke['prompts']) if smoke
         else not hb.get('smoke_items'), 'the hand-back smoke item is not the one of the plan')
    allc = chunks + ((smoke['id'],) if smoke else ())
    need(sha(w01) == W01_SHA and sha(items_json) == ITEMS_SHA, 'the attempt 1 placeholder inputs differ from their digests')
    need(sha(passes_src) == PASSES_SHA, 'attempt 4\'s passes_nval40.json differs from its digest')
    need(not Path(passes_path).exists() or sha(passes_path) == PASSES_SHA, 'a different passes file is in the way')
    need(json.loads(passes_src.read_text(encoding='utf-8')) == PASSES, 'attempt 4\'s passes file is not the sdpa replay pass')
    prompts = hb.get('prompts') or {}
    seen = []
    for c, n in list(zip(chunks, sizes)) + ([(smoke['id'], smoke['prompts'])] if smoke else []):
        row = prompts.get(c) or {}
        need(row.get('items') == n and row.get('groups') == GROUPS and row.get('prompts') == PER_ITEM * n,
             'the hand-back row of %s is not %d items in group system_advice with %d prompts' % (c, n, PER_ITEM * n))
        src = Path(handback).parent / row['file']
        need(src.is_file() and sha(src) == row['sha256'], '%s differs from the hand-back SHA-256' % row['file'])
        seen.append(row.get('items_sha256'))
    need(len(set(seen[:len(chunks)])) == len(chunks), 'two light items name the same items')
    with tarfile.open(w01) as tar:
        members = {}
        for m in tar.getmembers():
            need(m.isfile() or m.isdir(), 'unsafe workload member')
            need(not m.name.startswith('/') and '..' not in m.name.split('/'), 'unsafe workload member')
            if m.isfile():
                members[m.name.removeprefix('./')] = tar.extractfile(m).read()
    Path(passes_path).parent.mkdir(parents=True, exist_ok=True)
    if not Path(passes_path).exists():
        shutil.copyfile(passes_src, passes_path)
    need(sha(passes_path) == PASSES_SHA, 'the passes copy differs')
    record = {'schema': 'c20-staged-v1', 'items_sha256': hb['items_sha256'], 'handback_sha256': sha(handback),
              'prereg_sha256': sha(prereg) if Path(prereg).is_file() else None, 'passes_sha256': sha(passes_path),
              'workload_source_sha256': W01_SHA, 'c20_stage_sha256': sha(__file__), 'plan_sha256': sha(plan),
              'config_sha256': hb.get('config_sha256'), 'code_head': hb.get('code_head'), 'sizes': list(sizes),
              'smoke_id': smoke['id'] if smoke else None, 'tokens_max': tok['max'],
              'max_new_tokens': tok['max_new_tokens'], 'token_limit': limit, 'items': {}}
    for c in allc:
        base = Path(staged) / c
        for name, data in members.items():
            (base / 'workload' / name).parent.mkdir(parents=True, exist_ok=True)
            (base / 'workload' / name).write_bytes(data)
        (base / 'b1').mkdir(parents=True)
        shutil.copyfile(items_json, base / 'b1' / 'items.json')
        row = prompts[c]
        shutil.copyfile(Path(handback).parent / row['file'], base / 'b1' / 'replay_prompts.json')
        need(sha(base / 'b1' / 'replay_prompts.json') == row['sha256'], 'the copy of %s differs' % row['file'])
        record['items'][c] = {'items': row['items'], 'groups': row['groups'], 'chunk_items_sha256': row.get('items_sha256'),
                              'prompt_count': row['prompts'], 'replay_prompts_sha256': row['sha256'],
                              'items_json_sha256': ITEMS_SHA,
                              'workload_files': {n: hashlib.sha256(d).hexdigest() for n, d in sorted(members.items())}}
    try:
        with declare_for(commit) as declare:
            rows, _payload = item_list(staged, list(allc), PASSES, ['B1'], declare)
    except Refused:
        raise
    except Exception as exc:                                 # noqa: BLE001 - light_run's own refusal, by its text
        raise Refused('light_run item_list refused the staged items: %s: %s' % (type(exc).__name__, str(exc)[:200]))
    need(sorted(r['id'] for r in rows) == sorted(allc), 'light_run reads other items than were staged')
    for r in rows:
        decl = (r['b1'] or {}).get('replay') or {}
        want = record['items'][r['id']]
        need(decl.get('prompts_sha256') == want['replay_prompts_sha256'] and decl.get('prompt_count') == want['prompt_count'],
             'light_run reads %s otherwise than the hand-back (count %r, want %d)'
             % (r['id'], decl.get('prompt_count'), want['prompt_count']))
        want['light_run_files'] = r['files']
    record['light_run_list_sha256'] = hashlib.sha256(canonical(rows)).hexdigest()
    (Path(staged) / 'staged_digests.json').write_text(json.dumps(record, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    return record


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--handback', default=str(ROLES / '_xfer' / 'S_to_lead' / PREFIX / ('%s_HANDBACK.json' % PREFIX)))
    ap.add_argument('--staged', default=str(L2 / 'staged'))
    ap.add_argument('--expect-ids-sha256', required=True, help='the 20 ids\' digest (sorted, LF), from the draw record')
    ap.add_argument('--main', default=str(MAIN))
    ap.add_argument('--prereg', required=True, help='the confirmation pass line file')
    ap.add_argument('--passes', default=str(L2 / 'passes_nval40.json'))
    ap.add_argument('--commit', required=True, help='C2: its own reader reads the staged prompts, as the run does')
    ap.add_argument('--expect-config-sha256', required=True, help='C2\'s config digest (7aafa9e8...)')
    ap.add_argument('--plan', required=True, help='c20_plan.py PLAN.json (sizes, smoke item)')
    ap.add_argument('--method', default='reason_first')
    ap.add_argument('--new-tokens', type=int, default=6144)
    ap.add_argument('--bound-tree', default=None, help='dry run only: the bound reader over this tree\'s files')
    a = ap.parse_args(argv)
    try:
        rec = stage(a.handback, a.staged, a.expect_ids_sha256, a.prereg, a.passes, a.plan, a.main, commit=a.commit,
                    bound_tree=a.bound_tree, expect_config=a.expect_config_sha256, new_tokens=a.new_tokens,
                    method=a.method)
    except Refused as r:
        print('refused: %s' % r)
        return 2
    print('staged %s: %d light items (%s); 20-item digest %s; passes %s; staged_digests %s' % (
        a.staged, len(rec['items']), ' '.join('%s %d' % (k, v['prompt_count']) for k, v in sorted(rec['items'].items())),
        rec['items_sha256'], rec['passes_sha256'][:12], sha(Path(a.staged) / 'staged_digests.json')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
