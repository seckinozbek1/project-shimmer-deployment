"""Attempt 4 confirmation on 20 items (D-1334, D-1335): role S builds Shimmer C2's system_advice prompts on the 20 drawn
items at the C2 tree. Generalised from nd36c2_build.py (dev36 C2): the items come from attempt 4's own val40 set folder
(copied byte for byte, never rebuilt) and role S's CONFIRM20_IDS.txt, not from dev36 builds and NAT3 files.

- Ids: --ids (CONFIRM20_IDS.txt, one id a line), held to --expect-ids-file-sha256 (e751d768...; the draw record) first;
  20 distinct ids, every one an item of the val40 set folder; the val40 folder's 40 ids hash to --expect-val40-sha256
  (7a78c82d..., the NAT4 hand-back's items digest). The 20 ids' digest (sorted, LF, as every id digest here) goes back.
- Items: each of the 20 item folders of --val40 (items/<id>/: item.json, key.json, SOURCE.md) copied byte for byte into
  WORK/sets/all20 (the scoring set: role S keeps it, keys included, never handed back), then into each light item's own
  set folder; every copy held to its source's SHA-256. WORK/CONFIRM20_KEPT.json lists the 20 sorted ids (the form
  v2val1_health.py reads as a kept-ids file) for the health count on the 20.
- Light items: the 20 ids ordered by the SHA-256 of the id (attempt 4's chunk order), cut consecutively in --sizes
  (c20_plan.py's PLAN.json `sizes`: 1 to 3 prompts a light item, adding up to 20), c01 to cNN; plus `s01`, the rule 32
  smoke light item of --smoke-items prompts (the first ids of the same order, also run in the wave), and `all20`.
- Config: --config, C2's coherent2 variant inside the code tree; its file SHA-256 and its config digest (neg_advisor._sha
  of the canonical form) must be the recorded ones (9802a7ef..., 7aafa9e8...) and differ from every earlier digest
  (attempt 3, the 814ce7f8 run, C1); the system_advice allowance --new-tokens (6,144). Every prompt: group
  system_advice, form advice, position_checks on, method --method (reason_first), strategy_line on, the audit flag on.
- Tokens: every prompt's rendered user text at or under 32,768 - the allowance, by the B1 tokenizer
  (neg_advisor.token_counter, local cache only).

    py -3.12 -X utf8 c20_build.py --code C2_TREE --expect-head C2 --val40 VAL40_SET --expect-val40-sha256 HEX
        --ids CONFIRM20_IDS.txt --expect-ids-file-sha256 HEX --config VARIANT --expect-config-file-sha256 HEX
        --expect-config-sha256 HEX --sizes 2,2,3,... --smoke-items 1 [--work W] [--out O]

Outputs in --out: C20_c01_prompts.json .. C20_cNN_prompts.json, C20_s01_prompts.json, C20_all20_prompts.json,
C20_HANDBACK.json (counts, digests, tokens, provenance; no id, text or key), then C20_DONE.json last. On any failure
C20_BLOCKED.json (the step and the error class) and exit 2. Nothing is overwritten; nothing to do once C20_DONE.json
exists. No prompt, item or reply text is printed, and no item id.
"""
import argparse
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROLES = Path(r'<USER_HOME>\local\shimmer-roles')
PREFIX = 'C20'
ITEMS = 20
VAL40_ITEMS = 40
SMOKE_ID = 's01'
ALL = 'all20'
GROUP = 'system_advice'
STRATEGY_KEY = 'strategy_line'
CONTEXT = 32768
OLD_CONFIGS = {'3a0bef3ba40263fd2480d4fc577816440ebd748b57379d57a889776562bf2eac': 'attempt 3',
               '2d6762e49023875b00ce2cd5368f38a0391236e3a8d5fc93fe0a12f87e0b07ba': 'the 814ce7f8 run',
               '4cea2c30ec58f706b80a1ffcc5b6d316da604792b86e39305e8570322651638c': 'dev36 C1 (8b0e1adb)'}
ITEM_FILES = ('item.json', 'key.json', 'SOURCE.md')


class Blocked(Exception):
    def __init__(self, step, why):
        super().__init__('%s: %s' % (step, why))
        self.step, self.why = step, why


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ids_sha(ids):
    return hashlib.sha256(''.join(i + '\n' for i in ids).encode('utf-8')).hexdigest()


def parse_sizes(text):
    try:
        sizes = tuple(int(x) for x in str(text).split(','))
    except ValueError:
        raise Blocked('sizes', 'the sizes are not a comma list of numbers')
    if not sizes or sum(sizes) != ITEMS or min(sizes) < 1 or max(sizes) > 3:
        raise Blocked('sizes', 'the sizes must be 1 to 3 prompts a light item and add up to %d' % ITEMS)
    return sizes


def chunks_of(sizes):
    return tuple('c%02d' % k for k in range(1, len(sizes) + 1))


def hash_order(ids):
    return sorted(ids, key=lambda i: hashlib.sha256(i.encode('utf-8')).hexdigest())


def chunk_members(ids, sizes):
    order = hash_order(ids)
    out, k = {}, 0
    for c, n in zip(chunks_of(sizes), sizes):
        out[c] = sorted(order[k:k + n])
        k += n
    return out


def read_ids(path, expect):
    p = Path(path)
    if not p.is_file() or sha(p) != str(expect).lower():
        raise Blocked('ids', 'the ids file is missing or not at the recorded SHA-256')
    lines = p.read_bytes().decode('utf-8').split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    if any(not x or x != x.strip() for x in lines):
        raise Blocked('ids', 'the ids file holds an empty line or spaces')
    if len(lines) != ITEMS or len(set(lines)) != ITEMS:
        raise Blocked('ids', 'the ids file holds %d ids (%d distinct), not %d' % (len(lines), len(set(lines)), ITEMS))
    return sorted(lines)


def val40_ids(folder, expect):
    ids = sorted(p.parent.name for p in Path(folder).glob('items/*/item.json'))
    if len(ids) != VAL40_ITEMS or ids_sha(ids) != str(expect).lower():
        raise Blocked('val40', 'the val40 set folder is not attempt 4\'s 40 items (count %d or digest)' % len(ids))
    return ids


def copy_item(src_folder, dest_folder):
    src, dest = Path(src_folder), Path(dest_folder)
    names = sorted(f.name for f in src.iterdir())
    if names != sorted(ITEM_FILES) or any(not (src / n).is_file() or (src / n).is_symlink() for n in names):
        raise Blocked('copy', 'an item folder does not hold exactly item.json, key.json and SOURCE.md as plain files')
    dest.mkdir(parents=True)
    for n in names:
        shutil.copyfile(src / n, dest / n)
        if sha(src / n) != sha(dest / n):
            raise Blocked('copy', 'a copied item file differs from its source')


def run_builder(builder, set_dir, config, target):
    cmd = [sys.executable, '-X', 'utf8', str(builder), 'build', '--set', str(set_dir), '--form', 'advice',
           '--groups', GROUP, '--config', str(config), '--out', str(target)]
    done = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                          creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if done.returncode:
        raise Blocked('build ' + target.name, 'the builder refused (exit %d)' % done.returncode)


def check_file(na, npc, target, chosen, method):
    value = na.read_file(target)
    prompts = value['prompts']
    if sorted((p['item_id'], p['group']) for p in prompts) != sorted((i, GROUP) for i in chosen) \
            or any(p['form'] != 'advice' or p.get('stance_context') is not None for p in prompts):
        raise Blocked('check ' + target.name, 'the prompts are not one plain system_advice prompt per item')
    if not value.get('audit'):
        raise Blocked('check ' + target.name, 'the audit flag is off')
    if not npc.is_on(value['config'], GROUP):
        raise Blocked('check ' + target.name, 'position_checks is not on for system_advice')
    if any(p.get('method') != method for p in prompts):
        raise Blocked('check ' + target.name, 'a prompt is not under the method %s' % method)
    if any(p.get(STRATEGY_KEY) != 'on' for p in prompts):
        raise Blocked('check ' + target.name, 'a prompt does not carry %s on' % STRATEGY_KEY)
    return value


def inside(code, path):
    p = Path(path)
    p = p if p.is_absolute() else code / p
    try:
        p.resolve().relative_to(code.resolve())
    except ValueError:
        return None
    return p


def git_out(code, *args):
    return subprocess.run(['git', '-C', str(code)] + list(args), capture_output=True, text=True,
                          stdin=subprocess.DEVNULL).stdout.strip()


def build(a, token_counter=None):
    out, work, code = Path(a.out), Path(a.work), Path(a.code)
    sizes = parse_sizes(a.sizes)
    chunks = chunks_of(sizes)
    smoke_n = int(a.smoke_items or 0)
    if smoke_n and not 1 <= smoke_n <= 3:
        raise Blocked('sizes', 'the smoke light item holds 1 to 3 prompts')
    new_tokens = int(a.new_tokens)
    limit = CONTEXT - new_tokens
    if work.exists():
        raise Blocked('folders', 'the work folder exists already (nothing is overwritten)')
    builder = code / 'benchmark' / 'baselines' / 'neg_advisor.py'
    config = inside(code, a.config)
    if config is None or not builder.is_file() or not config.is_file():
        raise Blocked('inputs', 'the code tree or the variant config is missing, or the config is outside the tree')
    head = git_out(code, 'rev-parse', 'HEAD')
    if head != a.expect_head.lower():
        raise Blocked('inputs', 'the code tree is not at the C2 commit named')
    if git_out(code, 'status', '--porcelain', '--untracked-files=no'):
        raise Blocked('inputs', 'the code tree has changed tracked files')
    sys.path[:0] = [str(code / 'tools'), str(code / 'scripts'), str(code / 'benchmark' / 'baselines')]
    sys.dont_write_bytecode = True
    import neg_advisor as na
    import neg_position_checks as npc
    try:
        loaded = na.load_config(config)
        want_config = na._sha(na._canonical(loaded))
        allowance = na.advice_allowance(loaded, GROUP)
    except Exception as e:                                   # noqa: BLE001
        raise Blocked('config', 'the variant config does not load (%s)' % type(e).__name__)
    if want_config in OLD_CONFIGS:
        raise Blocked('config', 'the variant config is %s\'s own (no change)' % OLD_CONFIGS[want_config])
    if sha(config) != a.expect_config_file_sha256.lower() or want_config != a.expect_config_sha256.lower():
        raise Blocked('config', 'the variant config is not the recorded C2 variant (file or config digest)')
    if allowance != new_tokens:
        raise Blocked('config', 'the system_advice allowance is %r, not %d' % (allowance, new_tokens))
    ids = read_ids(a.ids, a.expect_ids_file_sha256)
    pool = val40_ids(a.val40, a.expect_val40_sha256)
    if not set(ids) <= set(pool):
        raise Blocked('ids', 'an id of the 20 is not an item of the val40 set')
    members = chunk_members(ids, sizes)
    if smoke_n:
        members[SMOKE_ID] = sorted(hash_order(ids)[:smoke_n])
    members[ALL] = list(ids)
    try:
        count = token_counter or na.token_counter()
    except Exception as e:                                   # noqa: BLE001
        raise Blocked('tokenizer', 'the B1 tokenizer is not in the local cache (%s)' % type(e).__name__)
    work.mkdir(parents=True)
    for i in ids:
        copy_item(Path(a.val40) / 'items' / i, work / 'sets' / ALL / 'items' / i)
    names = chunks + ((SMOKE_ID,) if smoke_n else ())
    for c in names:
        for i in members[c]:
            copy_item(work / 'sets' / ALL / 'items' / i, work / 'sets' / c / 'items' / i)
    if sorted(na.read_items(work / 'sets' / ALL)) != ids:
        raise Blocked('copy', 'the copied set does not read as the 20 items')
    (work / 'CONFIRM20_KEPT.json').write_text(json.dumps({'step': 'negatt4-confirm20', 'kept_ids': ids}) + '\n',
                                              encoding='utf-8', newline='\n')
    out.mkdir(parents=True, exist_ok=True)
    (work / 'prompts').mkdir()
    results, configs, prov, allowances = {}, set(), set(), set()
    tokens = {'prompts': 0, 'sum': 0, 'max': 0}
    for name in names + (ALL,):
        fname = '%s_%s_prompts.json' % (PREFIX, name)
        target = work / 'prompts' / fname
        if (out / fname).exists():
            raise Blocked('copy ' + name, 'the output exists already (nothing is overwritten)')
        run_builder(builder, work / 'sets' / name, config, target)
        value = check_file(na, npc, target, members[name], a.method)
        configs.add(value.get('config_sha256'))
        if name in chunks:
            for p in value['prompts']:
                t = count(p['user'])
                tokens['prompts'] += 1
                tokens['sum'] += t
                tokens['max'] = max(tokens['max'], t)
                allowances.add(p.get('max_new_tokens'))
                prov.add(json.dumps({k: p.get(k) for k in ('backend', 'agent', 'checkpoint', 'model', 'revision',
                                                            'adapter', 'provenance') if k in p}, sort_keys=True))
        shutil.copyfile(target, out / fname)
        if sha(out / fname) != sha(target):
            raise Blocked('copy ' + name, 'the copy differs')
        results[name] = {'file': fname, 'sha256': sha(target), 'items': len(members[name]),
                         'prompts': len(value['prompts']), 'groups': [GROUP], 'items_sha256': ids_sha(members[name])}
    if configs != {want_config}:
        raise Blocked('config', 'the prompts name another config digest than the variant\'s own')
    if tokens['prompts'] != ITEMS or tokens['max'] > limit:
        raise Blocked('tokens', 'the light items hold %d prompts or a prompt is over the %d-token budget'
                      % (tokens['prompts'], limit))
    if allowances != {new_tokens} or tokens['max'] + new_tokens > CONTEXT:
        raise Blocked('tokens', 'the prompts carry another allowance than %d, or the largest prompt and it pass %d'
                      % (new_tokens, CONTEXT))
    handback = {'looks': 0, 'items': ITEMS, 'items_sha256': ids_sha(ids), 'ids_file_sha256': sha(a.ids),
                'val40_items_sha256': ids_sha(pool), 'items_inside_val40': True,
                'chunk_order': 'the 20 ids by SHA-256 of the id, cut consecutively in sizes %s, %s to %s'
                               % (','.join(map(str, sizes)), chunks[0], chunks[-1]),
                'chunks': list(chunks), 'sizes': list(sizes), 'smoke_items': smoke_n,
                'smoke_id': SMOKE_ID if smoke_n else None, 'groups': [GROUP], 'position_checks': 'on',
                'method': a.method, STRATEGY_KEY: 'on', 'old_config_sha256': sorted(OLD_CONFIGS),
                'config_sha256': want_config, 'variant_config_path': config.resolve().relative_to(code.resolve()).as_posix(),
                'variant_config_file_sha256': sha(config), 'prompts': results,
                'scoring_set': {'folder': str(work / 'sets' / ALL), 'items': ITEMS, 'items_sha256': ids_sha(ids),
                                'kept_ids_file': str(work / 'CONFIRM20_KEPT.json'),
                                'kept_ids_file_sha256': sha(work / 'CONFIRM20_KEPT.json')},
                'tokens': dict(tokens, counter='B1 tokenizer through neg_advisor.token_counter, rendered user text',
                               limit=limit, context=CONTEXT, max_new_tokens=next(iter(allowances))),
                'provenance': sorted(prov), 'builder_sha256': sha(builder),
                'position_checks_sha256': sha(code / 'benchmark' / 'baselines' / 'neg_position_checks.py'),
                'c20_build_sha256': sha(__file__), 'code_head': head}
    (out / ('%s_HANDBACK.json' % PREFIX)).write_text(json.dumps(handback, indent=1) + '\n', encoding='utf-8')
    (out / ('%s_DONE.json' % PREFIX)).write_text(json.dumps({
        'status': 'DONE', 'time': dt.datetime.now().astimezone().isoformat(timespec='seconds'),
        'handback_sha256': sha(out / ('%s_HANDBACK.json' % PREFIX))}, indent=1) + '\n', encoding='utf-8')
    return handback, sha(out / ('%s_HANDBACK.json' % PREFIX))


def parse(argv=None):
    ap = argparse.ArgumentParser()
    for n in ('code', 'expect-head', 'val40', 'expect-val40-sha256', 'ids', 'expect-ids-file-sha256', 'config',
              'expect-config-file-sha256', 'expect-config-sha256', 'sizes'):
        ap.add_argument('--' + n, required=True)
    ap.add_argument('--smoke-items', type=int, default=1)
    ap.add_argument('--method', default='reason_first')
    ap.add_argument('--new-tokens', type=int, default=6144)
    ap.add_argument('--work', default=str(ROLES / 'S' / 'negatt4_confirm' / 'build20'))
    ap.add_argument('--out', default=str(ROLES / '_xfer' / 'S_to_lead' / PREFIX))
    return ap.parse_args(argv)


def main(argv=None, token_counter=None):
    a = parse(argv)
    out = Path(a.out)
    if (out / ('%s_DONE.json' % PREFIX)).is_file():
        print('%s_DONE.json exists: nothing to do' % PREFIX)
        return 0
    try:
        hb, hb_sha = build(a, token_counter)
    except Blocked as b:
        out.mkdir(parents=True, exist_ok=True)
        if not (out / ('%s_BLOCKED.json' % PREFIX)).exists():
            (out / ('%s_BLOCKED.json' % PREFIX)).write_text(json.dumps(
                {'status': 'BLOCKED', 'step': b.step, 'error': b.why}, indent=1) + '\n', encoding='utf-8')
        print('BLOCKED at %s: %s' % (b.step, b.why))
        return 2
    print('%s built: %d items (%s), light items %s, smoke %d, tokens sum %d max %d (allowance %d), config %s, handback %s'
          % (PREFIX, hb['items'], hb['items_sha256'], ' '.join('%s %d' % (c, hb['prompts'][c]['items'])
                                                               for c in hb['chunks']),
             hb['smoke_items'], hb['tokens']['sum'], hb['tokens']['max'], hb['tokens']['max_new_tokens'],
             hb['config_sha256'], hb_sha))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
