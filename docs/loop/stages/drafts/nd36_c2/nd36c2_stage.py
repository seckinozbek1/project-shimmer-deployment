"""dev36 coherent rerun (C1, P26): the light path's staged folder (LAUNCH_STEPS of 3 Dec 2026 sections 4 and 5 step
8; D-1309). Lead side, hashes only. The successor of nd36_stage.py (9e4c947e) with these changes: light items c01 to
c09 in sizes 3,3,3,3,3,3,2,3,3 (from the hand-back, each held to SIZES), 26 items, one group (system_advice, its audit
derived in the run), role S's ND36C2 hand-back (nd36c2_build.py) with method reason_first and strategy_line on and a
config digest that is neither old one, schema nd36c2-staged-v1, the C1 addendum as --prereg, and --commit C1 required
to equal the hand-back's code head. The same w01.tar.gz (926060bb), items.json (783fd2f8) and passes file (attempt 3's
passes_ndev36.json, 405b1b1e, copied byte for byte; pass name ndev36 kept so nd36_retry_check's path holds).

No prompt, item or reply is opened by the lead: each prompts file is copied byte for byte and held to the SHA-256 in
ND36C2_HANDBACK.json; tools/loop/light_run.py's own item_list then reads the staged folder exactly as a run will, with
the bound commit's reader (light_run.bound_declaration over code_package(C1)), and only counts and digests are printed.

    py -3.12 -X utf8 nd36c2_stage.py --handback H --staged DIR --expect-ids-sha256 P26_HEX --passes P --commit C1
        --prereg ADDENDUM --expect-config-sha256 HEX [--main M]

The hand-back must carry the recorded config digest and a largest prompt at or under 26,624 tokens with the
allowance 6,144 (32,768 in all); both are copied into staged_digests.json, where the launcher checks them again.
    (dry run only) --bound-tree TREE: the bound reader over a local tree's files instead of code_package(commit)

Layout written: <staged>/cNN/workload/ (w01.tar.gz unpacked), <staged>/cNN/b1/items.json,
<staged>/cNN/b1/replay_prompts.json (ND36C2_cNN_prompts.json); <staged>/staged_digests.json; the passes file at
--passes. The staged folder must not exist. Exit 0 staged, 2 refused.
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
L2 = MAIN / 'external' / 's05' / 'NEG_DEV36_C2'
SIZES = (3, 3, 3, 3, 3, 3, 2, 3, 3)      # re-sized after the C1 Opus check (factor 2.2)
CHUNKS = tuple('c%02d' % k for k in range(1, len(SIZES) + 1))
ITEMS = 26
PREFIX = 'ND36C2'
GROUPS = ['system_advice']
PER_ITEM = 1
CONTEXT, NEW_TOKENS = 32768, 6144
TOKEN_LIMIT = CONTEXT - NEW_TOKENS       # 26,624: the prompt bound under the coherent config
OLD_CONFIGS = ('3a0bef3ba40263fd2480d4fc577816440ebd748b57379d57a889776562bf2eac',
               '2d6762e49023875b00ce2cd5368f38a0391236e3a8d5fc93fe0a12f87e0b07ba')
W01_SHA = '926060bbfb974b5c82d32d4cc4f49be67c6cf118edf0393e1c4d478180914eaa'
ITEMS_SHA = '783fd2f82fc843089d888243b3ce757a9126890477210c27243e20226cc9604c'
PASSES_SHA = '405b1b1e79607ac6440af341239f7024c93c81b7e2430db13bf5cf6f59edbb34'
PASSES = [{'name': 'ndev36', 'replay': True, 'args': ['--paths', 'sdpa']}]
BOUND_PARTS = ('tools', 'scripts', 'benchmark/baselines')
assert sum(SIZES) == ITEMS
METHOD, STRATEGY, SMOKE = 'reason_first', 'on', None      # C2: --method, --strategy-line, the plan's smoke item
_DEFAULTS = {'sizes': SIZES, 'tokens': NEW_TOKENS, 'old': OLD_CONFIGS}


def configure(plan=None, method='reason_first', strategy='on', new_tokens=None, old_configs=()):
    """C2: sizes and the smoke item from nd36c2_plan.py's PLAN.json; method, strategy_line and the allowance as flags.
    Every call starts at C1's values."""
    global SIZES, CHUNKS, METHOD, STRATEGY, SMOKE, NEW_TOKENS, TOKEN_LIMIT, OLD_CONFIGS
    SIZES, NEW_TOKENS, OLD_CONFIGS = _DEFAULTS['sizes'], _DEFAULTS['tokens'], _DEFAULTS['old']
    SMOKE = None
    if plan:
        value = json.loads(Path(plan).read_text(encoding='utf-8'))
        need(value.get('schema') == 'nd36c2-plan-v1' and sum(value['sizes']) == ITEMS and max(value['sizes']) <= 3,
             'the plan file is not an nd36c2 plan of 26 prompts in light items of at most 3')
        SIZES = tuple(value['sizes'])
        if value.get('smoke'):
            SMOKE = {'id': value['smoke_id'], 'prompts': value['smoke']['prompts']}
    CHUNKS = tuple('c%02d' % k for k in range(1, len(SIZES) + 1))
    METHOD, STRATEGY = method, strategy
    if new_tokens is not None:
        NEW_TOKENS = int(new_tokens)
    TOKEN_LIMIT = CONTEXT - NEW_TOKENS
    OLD_CONFIGS = tuple(OLD_CONFIGS) + tuple(h.lower() for h in old_configs)


class Refused(Exception):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def need(cond, why):
    if not cond:
        raise Refused(why)


def tree_files(tree):
    """{posix path: bytes} of a local tree's code parts (dry run: stands in for light_run.code_package(commit))."""
    tree = Path(tree)
    out = {}
    for part in BOUND_PARTS:
        for p in sorted((tree / part).rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and '.git' not in p.parts:
                out[p.relative_to(tree).as_posix()] = p.read_bytes()
    return out


def stage(handback, staged, expect_ids, prereg, passes_path, main=MAIN, item_list=None, held_out_refusal=None,
          canonical=None, commit=None, declare_for=None, bound_tree=None, expect_config=None):
    """`commit` (C1): the staged prompts are read by that commit's own reader, as `light_run run --commit` reads
    them; `bound_tree` (dry run): the same bound reader over a local tree's files."""
    main = Path(main)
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
    need(commit is not None, 'name --commit C1: the staged prompts are read by the bound commit\'s reader')
    w01 = main / 'external' / 's05' / 'NEG_DEV22_B1' / 'inputs' / 'w01.tar.gz'
    items_json = main / 'external' / 's05' / 'NEG_DEV22_B1' / 'inputs' / 'items.json'
    passes_src = main / 'external' / 's05' / 'NEG_ATT3_LIGHT' / 'passes_ndev36.json'
    need(held_out_refusal(staged) is None, 'the staged path carries a held-out marker')
    need(not Path(staged).exists(), 'the staged folder exists already (nothing is overwritten)')
    need(Path(handback).is_file(), 'no %s_HANDBACK.json yet: wait for role S' % PREFIX)
    need((Path(handback).parent / ('%s_DONE.json' % PREFIX)).is_file(), 'role S has not written %s_DONE.json: wait' % PREFIX)
    hb = json.loads(Path(handback).read_text(encoding='utf-8-sig'))
    need(hb.get('items') == ITEMS and isinstance(hb.get('items_sha256'), str) and len(hb['items_sha256']) == 64,
         'the hand-back names no 26-item digest')
    need(expect_ids is not None and hb['items_sha256'] == expect_ids.lower(), 'the 26-item digest is not the expected one')
    need(hb.get('position_checks') == 'on' and hb.get('groups') == GROUPS and hb.get('method') == METHOD
         and hb.get('strategy_line') == STRATEGY,
         'the hand-back is not system_advice with position_checks on, method %s and strategy_line %s' % (METHOD, STRATEGY))
    need(isinstance(hb.get('config_sha256'), str) and hb['config_sha256'] not in OLD_CONFIGS,
         'the hand-back\'s config digest is an old one')
    need(expect_config is not None and hb['config_sha256'] == str(expect_config).lower(),
         'the hand-back\'s config digest is not the recorded C1 one (--expect-config-sha256)')
    tok = hb.get('tokens') or {}
    need(isinstance(tok.get('max'), int) and 0 < tok['max'] <= TOKEN_LIMIT and tok.get('max_new_tokens') == NEW_TOKENS
         and tok['max'] + NEW_TOKENS <= CONTEXT,
         'the hand-back\'s largest prompt (%r tokens) or allowance (%r) is outside %d + %d <= %d'
         % (tok.get('max'), tok.get('max_new_tokens'), TOKEN_LIMIT, NEW_TOKENS, CONTEXT))
    need(hb.get('code_head') == str(commit).lower(), 'the hand-back was built at another commit than --commit')
    need(hb.get('chunks') == list(CHUNKS) and hb.get('sizes') == list(SIZES), 'the hand-back names other light items')
    need((hb.get('smoke_id') == SMOKE['id'] and hb.get('smoke_items') == SMOKE['prompts']) if SMOKE
         else not hb.get('smoke_items'), 'the hand-back smoke item is not the one of the plan')
    ALLC = CHUNKS + ((SMOKE['id'],) if SMOKE else ())
    need(sha(w01) == W01_SHA and sha(items_json) == ITEMS_SHA, 'the attempt 1 placeholder inputs differ from their digests')
    need(sha(passes_src) == PASSES_SHA, 'attempt 3\'s passes_ndev36.json differs from its digest')
    need(not Path(passes_path).exists() or sha(passes_path) == PASSES_SHA, 'a different passes file is in the way')
    need(json.loads(passes_src.read_text(encoding='utf-8')) == PASSES, 'attempt 3\'s passes file is not the sdpa replay pass')
    prompts = hb.get('prompts') or {}
    seen = []
    for c, n in list(zip(CHUNKS, SIZES)) + ([(SMOKE['id'], SMOKE['prompts'])] if SMOKE else []):
        row = prompts.get(c) or {}
        need(row.get('items') == n and row.get('groups') == GROUPS and row.get('prompts') == PER_ITEM * n,
             'the hand-back row of %s is not %d items in group system_advice with %d prompts' % (c, n, PER_ITEM * n))
        src = Path(handback).parent / row['file']
        need(src.is_file() and sha(src) == row['sha256'], '%s differs from the hand-back SHA-256' % row['file'])
        seen.append(row.get('items_sha256'))
    need(len(set(seen[:len(CHUNKS)])) == len(CHUNKS), 'two light items name the same items')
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
    record = {'schema': 'nd36c2-staged-v1', 'items_sha256': hb['items_sha256'], 'handback_sha256': sha(handback),
              'prereg_sha256': sha(prereg) if Path(prereg).is_file() else None, 'passes_sha256': sha(passes_path),
              'workload_source_sha256': W01_SHA, 'nd36c2_stage_sha256': sha(__file__),
              'config_sha256': hb.get('config_sha256'), 'code_head': hb.get('code_head'),
              'block_file_sha256': hb.get('block_file_sha256'), 'sizes': list(SIZES), 'smoke_id': SMOKE['id'] if SMOKE else None,
              'tokens_max': tok['max'], 'max_new_tokens': tok['max_new_tokens'], 'token_limit': TOKEN_LIMIT, 'items': {}}
    for c in ALLC:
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
            rows, _payload = item_list(staged, list(ALLC), PASSES, ['B1'], declare)
    except Refused:
        raise
    except Exception as exc:                                 # noqa: BLE001 - light_run's own refusal, by its text
        raise Refused('light_run item_list refused the staged items: %s: %s' % (type(exc).__name__, str(exc)[:200]))
    need(sorted(r['id'] for r in rows) == sorted(ALLC), 'light_run reads other items than were staged')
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
    ap.add_argument('--expect-ids-sha256', required=True)
    ap.add_argument('--main', default=str(MAIN))
    ap.add_argument('--prereg', required=True, help='the C1 addendum (FINAL)')
    ap.add_argument('--passes', default=str(L2 / 'passes_ndev36.json'))
    ap.add_argument('--commit', required=True, help='C1: its own reader reads the staged prompts, as the run does')
    ap.add_argument('--expect-config-sha256', required=True, help='the C1 variant\'s config digest (4cea2c30... at 8b0e1adb)')
    ap.add_argument('--plan', default=None, help='C2: nd36c2_plan.py PLAN.json (sizes, smoke item)')
    ap.add_argument('--method', default='reason_first')
    ap.add_argument('--strategy-line', choices=('on', 'off'), default='on')
    ap.add_argument('--new-tokens', type=int, default=None)
    ap.add_argument('--old-config-sha256', action='append', default=[], help='the C1 config digest')
    ap.add_argument('--bound-tree', default=None, help='dry run only: the bound reader over this tree\'s files')
    a = ap.parse_args(argv)
    try:
        configure(a.plan, a.method, a.strategy_line, a.new_tokens, a.old_config_sha256)
        rec = stage(a.handback, a.staged, a.expect_ids_sha256, a.prereg, a.passes, a.main, commit=a.commit,
                    bound_tree=a.bound_tree, expect_config=a.expect_config_sha256)
    except Refused as r:
        print('refused: %s' % r)
        return 2
    print('staged %s: %d light items (%s); 26-item digest %s; passes %s; staged_digests %s' % (
        a.staged, len(rec['items']), ' '.join('%s %d' % (k, v['prompt_count']) for k, v in sorted(rec['items'].items())),
        rec['items_sha256'], rec['passes_sha256'][:12], sha(Path(a.staged) / 'staged_digests.json')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
