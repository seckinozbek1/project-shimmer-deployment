"""dev36 coherent rerun C2 (P26): role S builds the prompts at the C2 tree (C1 text below; C2 changes: --sizes,
--smoke-items, --method, --strategy-line, --new-tokens, --old-config-sha256 are parameters, defaults = C1)
(C1 text:) role S builds the prompts at the C1 tree (LAUNCH_STEPS of 3 Dec 2026 sections 3.1
and 4; D-1306, D-1308, D-1309). The successor of nd36_build.py (external/s05/NEG_DEV36_NEWSHIMMER, 32c8f0c3) with
these changes only:

- Items: P26, the item ids of attempt 3's prompts files NAT3_smoke and NAT3_c3 to NAT3_c6 (in
  _xfer/S_to_lead/NEGATT3), read by JSON only (item_id and group; each file two-group b1 and system_advice, each held
  to its SHA-256 first). 26 ids, all inside attempt 3's dev36 set (36-id digest --expect-36-sha256), their digest
  equal to --expect-p26-sha256. The 36 build folders are still checked, P26's are copied.
- Light items: c01 to c09, the 26 ids ordered by the SHA-256 of the id, cut consecutively in sizes
  3,3,3,3,3,3,2,3,3 (machine m1 c01-c03, m2 c04-c06, m3 c07-c09; at most 3 prompts a light item, re-sized for a
  reason_first output factor up to 2.2 after the C1 Opus check); plus `p26` on the 26.
- Config: --config, the coherent variant inside the C1 tree (a path relative to the tree or absolute inside it). Its
  digest (neg_advisor._sha of the canonical form after load_config) must differ from BOTH earlier digests
  (attempt 3, 3a0bef3b; the 814ce7f8 run, 2d6762e4), and both its file SHA-256 (--expect-config-file-sha256; C1:
  58dab6bd...) and that config digest (--expect-config-sha256; C1: 4cea2c30...) must be the recorded ones; the
  system_advice allowance must be 6,144. Every prompt must carry position_checks on (the tree's
  neg_position_checks.is_on), method reason_first and strategy_line on.
- Block: --block-file, the coherent block texts file inside the C1 tree; its SHA-256 is recorded (the old builder
  recorded neg_position_block.json; that file's SHA-256 is recorded too).
- Tokens: TOKEN_LIMIT 26,624 (32,768 - 6,144); every prompt's rendered user text at or under it, and that maximum
  plus the prompt's own max_new_tokens at or under 32,768.
- New default folders: --work S/NEG_DEV36C2/work, --out _xfer/S_to_lead/ND36C2; files ND36C2_*.

    py -3.12 -X utf8 nd36c2_build.py --code C1_TREE --expect-head C1 --dev36 S/NEG_ATT3/build/sets/dev36
        --expect-36-sha256 abd61cf1... --expect-p26-sha256 HEX --config VARIANT_PATH --block-file BLOCK_PATH
        --expect-config-file-sha256 HEX --expect-config-sha256 HEX [--nat3 DIR] [--work W] [--out O]

Outputs in --out: ND36C2_c01_prompts.json .. ND36C2_c09_prompts.json, ND36C2_p26_prompts.json, ND36C2_HANDBACK.json
(counts, digests, tokens, provenance; no id, text or key), then ND36C2_DONE.json last. On any failure
ND36C2_BLOCKED.json (the step and the error class) and exit 2. Nothing is overwritten; nothing to do once
ND36C2_DONE.json exists. No prompt, item or reply text is printed.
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
SET = 'v2dev_1'
DEV36_ITEMS = 36
ITEMS = 26
SIZES = (3, 3, 3, 3, 3, 3, 2, 3, 3)      # C1 default; C2 passes --sizes from nd36c2_plan.py
CHUNKS = tuple('c%02d' % k for k in range(1, len(SIZES) + 1))
SMOKE_ID = 's01'
SMOKE_ITEMS = 0                          # C2: --smoke-items 2 builds one light item s01 of 2 of the 26 ids (rule 32)
ALL = 'p26'
PREFIX = 'ND36C2'
GROUP = 'system_advice'
METHOD = 'reason_first'
STRATEGY_KEY = 'strategy_line'
OLD_CONFIGS = {'3a0bef3ba40263fd2480d4fc577816440ebd748b57379d57a889776562bf2eac': 'attempt 3',
               '2d6762e49023875b00ce2cd5368f38a0391236e3a8d5fc93fe0a12f87e0b07ba': 'the 814ce7f8 run'}
STRATEGY_ON = True
CONTEXT = 32768
NEW_TOKENS = 6144
TOKEN_LIMIT = CONTEXT - NEW_TOKENS      # 26,624
NAT3 = (('NAT3_smoke_prompts.json', 'af5fccc45eb514d96c8b35dd37244bdecbd6540124775b5e24ed857ab4bf7c4a'),
        ('NAT3_c3_prompts.json', 'aec6082e8f0c1ef1df2943675989584480cf838682161171d027efbdca99292a'),
        ('NAT3_c4_prompts.json', '58e122e611ae0cc877b81b5c84c51fcac205b0d121f6afe636d73dfd96054d99'),
        ('NAT3_c5_prompts.json', '6fc2c09844865c7d00ee8ebb2320cf11a94016b6c3075207e6fec839369bd88b'),
        ('NAT3_c6_prompts.json', 'fcc26302c6ade1125f7ff55d541105f23e92393fbfff64236adce7b8e724f6e0'))
assert sum(SIZES) == ITEMS and TOKEN_LIMIT == 26624
_DEFAULTS = {'sizes': SIZES, 'method': METHOD, 'old': set(OLD_CONFIGS)}


def configure(sizes=None, smoke_items=0, method=None, strategy_line=None, new_tokens=None, old_configs=()):
    """Set the run's parameters (module globals, as main() does from its flags); sizes: 1 to 3 prompts a light item."""
    global SIZES, CHUNKS, SMOKE_ITEMS, METHOD, STRATEGY_ON, NEW_TOKENS, TOKEN_LIMIT
    SIZES, METHOD, STRATEGY_ON, NEW_TOKENS = _DEFAULTS['sizes'], _DEFAULTS['method'], True, 6144    # every call starts at C1's
    CHUNKS = tuple('c%02d' % k for k in range(1, len(SIZES) + 1))
    TOKEN_LIMIT = CONTEXT - NEW_TOKENS
    for h in list(OLD_CONFIGS):
        if h not in _DEFAULTS['old']:
            del OLD_CONFIGS[h]
    if sizes is not None:
        sizes = tuple(int(x) for x in sizes)
        if sum(sizes) != ITEMS or not sizes or min(sizes) < 1 or max(sizes) > 3:
            raise Blocked('sizes', 'the sizes must be 1 to 3 prompts a light item and add up to %d' % ITEMS)
        SIZES = sizes
        CHUNKS = tuple('c%02d' % k for k in range(1, len(SIZES) + 1))
    SMOKE_ITEMS = int(smoke_items or 0)
    if SMOKE_ITEMS and not 1 <= SMOKE_ITEMS <= 3:
        raise Blocked('sizes', 'the smoke light item holds 1 to 3 prompts')
    if method is not None:
        METHOD = method
    if strategy_line is not None:
        STRATEGY_ON = strategy_line == 'on'
    if new_tokens is not None:
        NEW_TOKENS = int(new_tokens)
        TOKEN_LIMIT = CONTEXT - NEW_TOKENS
    for h in old_configs:
        OLD_CONFIGS[h.lower()] = 'an earlier run (C1)'


class Blocked(Exception):
    def __init__(self, step, why):
        super().__init__('%s: %s' % (step, why))
        self.step, self.why = step, why


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ids_sha(ids):
    return hashlib.sha256(''.join(i + '\n' for i in ids).encode('utf-8')).hexdigest()


def chunk_members(ids):
    """{c01: [...], .., c09: [...]}: the 26 ids by SHA-256 of the id, cut consecutively in SIZES (each chunk sorted)."""
    order = sorted(ids, key=lambda i: hashlib.sha256(i.encode('utf-8')).hexdigest())
    if len(order) != ITEMS:
        raise Blocked('chunks', '%d items, not %d' % (len(order), ITEMS))
    out, k = {}, 0
    for c, n in zip(CHUNKS, SIZES):
        out[c] = sorted(order[k:k + n])
        k += n
    return out


def smoke_members(ids):
    """The smoke light item: the first SMOKE_ITEMS ids of the same hash order (they also run in the wave)."""
    order = sorted(ids, key=lambda i: hashlib.sha256(i.encode('utf-8')).hexdigest())
    return sorted(order[:SMOKE_ITEMS])


def source_ids(dev36, expect):
    """Attempt 3's dev36 set folder: one build folder per item (build.json naming it, SOURCE.md), and its own
    items/<id>/item.json; the 36-id digest must be `expect`."""
    ids = []
    for p in sorted(Path(dev36).glob('build/*/build.json')):
        try:
            same = json.loads(p.read_text(encoding='utf-8')).get('item_id') == p.parent.name
        except ValueError:
            same = False
        if not same or not (p.parent / 'SOURCE.md').is_file():
            raise Blocked('sources', 'a build folder names another item or holds no SOURCE.md')
        if not (Path(dev36) / 'items' / p.parent.name / 'item.json').is_file():
            raise Blocked('sources', 'attempt 3\'s dev36 folder holds no built item.json for one of its builds')
        ids.append(p.parent.name)
    if len(ids) != DEV36_ITEMS or ids_sha(sorted(ids)) != expect.lower():
        raise Blocked('sources', 'the dev36 folder is not attempt 3\'s 36 (count %d or digest)' % len(ids))
    return sorted(ids)


def p26_ids(nat3, dev_ids, expect, files):
    """The P26 ids: the item ids of attempt 3's five two-group prompts files, each held to its SHA-256 first, read
    by JSON only (item_id and group). The ids must be 26, inside the 36, and hash to `expect`."""
    found = set()
    for name, want in files:
        path = Path(nat3) / name
        if not path.is_file() or sha(path) != want:
            raise Blocked('p26', '%s is missing or not its SHA-256' % name)
        try:
            prompts = json.loads(path.read_text(encoding='utf-8'))['prompts']
            groups = sorted({p['group'] for p in prompts})
            ids = {p['item_id'] for p in prompts}
        except (ValueError, KeyError, TypeError):
            raise Blocked('p26', '%s is not a prompts file' % name)
        if groups != ['b1', GROUP]:
            raise Blocked('p26', '%s is not an attempt 3 two-group prompts file' % name)
        found |= ids
    p26 = sorted(found)
    if len(p26) != ITEMS or not set(p26) <= set(dev_ids) or ids_sha(p26) != expect.lower():
        raise Blocked('p26', 'attempt 3\'s prompts name %d items, not the P26 named (count, set or digest)' % len(p26))
    return p26


def build_set_dir(sna, count, dev36, ids, target):
    for i in ids:
        dest = target / 'build' / i
        dest.mkdir(parents=True)
        for name in ('build.json', 'SOURCE.md'):
            shutil.copyfile(Path(dev36) / 'build' / i / name, dest / name)
            if sha(Path(dev36) / 'build' / i / name) != sha(dest / name):
                raise Blocked('copy', 'a copied build file differs')
    try:
        return sna.build_set(target, count=count)
    except Exception as e:                                   # noqa: BLE001
        raise Blocked('build_set', type(e).__name__)


def run_builder(builder, set_dir, config, target):
    cmd = [sys.executable, '-X', 'utf8', str(builder), 'build', '--set', str(set_dir), '--form', 'advice',
           '--groups', GROUP, '--config', str(config), '--out', str(target)]
    done = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                          creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if done.returncode:
        raise Blocked('build ' + target.name, 'the builder refused (exit %d)' % done.returncode)


def check_file(na, npc, target, chosen):
    value = na.read_file(target)
    prompts = value['prompts']
    if sorted((p['item_id'], p['group']) for p in prompts) != sorted((i, GROUP) for i in chosen) \
            or any(p['form'] != 'advice' or p.get('stance_context') is not None for p in prompts):
        raise Blocked('check ' + target.name, 'the prompts are not one plain system_advice prompt per item')
    if not value.get('audit'):
        raise Blocked('check ' + target.name, 'the audit flag is off')
    if not npc.is_on(value['config'], GROUP):
        raise Blocked('check ' + target.name, 'position_checks is not on for system_advice')
    if any(p.get('method') != METHOD for p in prompts):
        raise Blocked('check ' + target.name, 'a prompt is not under the method %s' % METHOD)
    if STRATEGY_ON and any(p.get(STRATEGY_KEY) != 'on' for p in prompts):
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


def build(a, token_counter=None):
    out, work, code = Path(a.out), Path(a.work), Path(a.code)
    if work.exists():
        raise Blocked('folders', 'the work folder exists already (nothing is overwritten)')
    builder = code / 'benchmark' / 'baselines' / 'neg_advisor.py'
    config, block = inside(code, a.config), inside(code, a.block_file)
    if config is None or block is None:
        raise Blocked('inputs', 'the variant config or the block file is not inside the code tree')
    if not builder.is_file() or not config.is_file() or not block.is_file():
        raise Blocked('inputs', 'the code tree, the variant config or the block file is missing')
    head = subprocess.run(['git', '-C', str(code), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    if head != a.expect_head.lower():
        raise Blocked('inputs', 'the code tree is not at the C1 commit named')
    dirty = subprocess.run(['git', '-C', str(code), 'status', '--porcelain', '--untracked-files=no'],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        raise Blocked('inputs', 'the code tree has changed tracked files')
    sys.path[:0] = [str(code / 'tools'), str(code / 'scripts'), str(code / 'benchmark' / 'baselines')]
    sys.dont_write_bytecode = True
    import neg_advisor as na
    import neg_position_checks as npc
    import score_neg_advisor as sna
    try:
        want_config = na._sha(na._canonical(na.load_config(config)))
    except Exception as e:                                   # noqa: BLE001
        raise Blocked('config', 'the variant config does not load (%s)' % type(e).__name__)
    if want_config in OLD_CONFIGS:
        raise Blocked('config', 'the variant config is %s\'s own (no change)' % OLD_CONFIGS[want_config])
    if sha(config) != a.expect_config_file_sha256.lower() or want_config != a.expect_config_sha256.lower():
        raise Blocked('config', 'the variant config is not the recorded C1 variant (file or config digest)')
    try:
        allowance = na.advice_allowance(na.load_config(config), GROUP)
    except Exception as e:                                   # noqa: BLE001
        raise Blocked('config', 'the allowance does not read (%s)' % type(e).__name__)
    if allowance != NEW_TOKENS:
        raise Blocked('config', 'the system_advice allowance is %r, not %d' % (allowance, NEW_TOKENS))
    ids = source_ids(a.dev36, a.expect_36_sha256)
    p26 = p26_ids(a.nat3, ids, a.expect_p26_sha256, NAT3)
    members = chunk_members(p26)
    try:
        count = token_counter or na.token_counter()
    except Exception as e:                                   # noqa: BLE001
        raise Blocked('tokenizer', 'the B1 tokenizer is not in the local cache (%s)' % type(e).__name__)
    work.mkdir(parents=True)
    built = build_set_dir(sna, count, a.dev36, p26, work / 'sets' / ALL)
    if sorted(na.read_items(work / 'sets' / ALL)) != p26:
        raise Blocked('build_set', 'the built items are not the sources\' items')
    for i in p26:
        if sha(work / 'sets' / ALL / 'items' / i / 'item.json') != sha(Path(a.dev36) / 'items' / i / 'item.json'):
            raise Blocked('build_set', 'an item differs from attempt 3\'s built item')
    if SMOKE_ITEMS:
        members[SMOKE_ID] = smoke_members(p26)
    for c in CHUNKS + ((SMOKE_ID,) if SMOKE_ITEMS else ()):
        build_set_dir(sna, count, a.dev36, members[c], work / 'sets' / c)
        for i in members[c]:
            if sha(work / 'sets' / c / 'items' / i / 'item.json') != sha(work / 'sets' / ALL / 'items' / i / 'item.json'):
                raise Blocked('chunks', 'a chunk item differs from the P26 set')
    out.mkdir(parents=True, exist_ok=True)
    (work / 'prompts').mkdir()
    results, configs, prov, allowances = {}, set(), set(), set()
    tokens = {'prompts': 0, 'sum': 0, 'max': 0}
    plan = [(c, work / 'sets' / c, members[c]) for c in CHUNKS + ((SMOKE_ID,) if SMOKE_ITEMS else ())] \
        + [(ALL, work / 'sets' / ALL, p26)]
    for name, set_dir, chosen in plan:
        fname = '%s_%s_prompts.json' % (PREFIX, name)
        target = work / 'prompts' / fname
        if (out / fname).exists():
            raise Blocked('copy ' + name, 'the output exists already (nothing is overwritten)')
        run_builder(builder, set_dir, config, target)
        value = check_file(na, npc, target, chosen)
        configs.add(value.get('config_sha256'))
        if name != ALL and name != SMOKE_ID:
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
        results[name] = {'file': fname, 'sha256': sha(target), 'items': len(chosen), 'prompts': len(value['prompts']),
                         'groups': [GROUP], 'items_sha256': ids_sha(chosen)}
    if configs != {want_config}:
        raise Blocked('config', 'the prompts name another config digest than the variant\'s own')
    if tokens['max'] > TOKEN_LIMIT:
        raise Blocked('tokens', 'a prompt is over the %d-token budget' % TOKEN_LIMIT)
    if allowances != {NEW_TOKENS} or tokens['max'] + NEW_TOKENS > CONTEXT:
        raise Blocked('tokens', 'the prompts carry another allowance than %d, or the largest prompt and it pass %d'
                      % (NEW_TOKENS, CONTEXT))
    handback = {'looks': 0, 'set': SET, 'items': len(p26), 'items_sha256': ids_sha(p26),
                'source': {'dev36_items_equal_attempt3': True, 'dev36_builds': len(ids),
                           'dev36_items_sha256': ids_sha(ids), 'p26_from': [n for n, _ in NAT3],
                           'p26_from_sha256': [s for _, s in NAT3]},
                'chunk_order': 'the 26 ids by SHA-256 of the id, cut consecutively in sizes %s, %s to %s'
                               % (','.join(map(str, SIZES)), CHUNKS[0], CHUNKS[-1]),
                'chunks': list(CHUNKS), 'sizes': list(SIZES), 'smoke_items': SMOKE_ITEMS,
                'smoke_id': SMOKE_ID if SMOKE_ITEMS else None,
                'groups': [GROUP], 'position_checks': 'on', 'method': METHOD, STRATEGY_KEY: 'on' if STRATEGY_ON else 'off',
                'old_config_sha256': sorted(OLD_CONFIGS), 'config_sha256': want_config,
                'variant_config_path': config.resolve().relative_to(code.resolve()).as_posix(),
                'variant_config_file_sha256': sha(config),
                'block_file_path': block.resolve().relative_to(code.resolve()).as_posix(),
                'block_file_sha256': sha(block), 'prompts': results,
                'tokens': dict(tokens, counter='B1 tokenizer through neg_advisor.token_counter, rendered user text',
                               limit=TOKEN_LIMIT, context=CONTEXT, max_new_tokens=next(iter(allowances)),
                               budget=built.get('limit')),
                'provenance': sorted(prov), 'builder_sha256': sha(builder),
                'position_checks_sha256': sha(code / 'benchmark' / 'baselines' / 'neg_position_checks.py'),
                'position_block_sha256': sha(code / 'benchmark' / 'baselines' / 'neg_position_block.json'),
                'scorer_sha256': sha(code / 'tools' / 'score_neg_advisor.py'), 'nd36c2_build_sha256': sha(__file__),
                'code_head': head}
    (out / ('%s_HANDBACK.json' % PREFIX)).write_text(json.dumps(handback, indent=1) + '\n', encoding='utf-8')
    (out / ('%s_DONE.json' % PREFIX)).write_text(json.dumps({
        'status': 'DONE', 'time': dt.datetime.now().astimezone().isoformat(timespec='seconds'),
        'handback_sha256': sha(out / ('%s_HANDBACK.json' % PREFIX))}, indent=1) + '\n', encoding='utf-8')
    return handback, sha(out / ('%s_HANDBACK.json' % PREFIX))


def parse(argv=None):
    ap = argparse.ArgumentParser()
    for n in ('code', 'expect-head', 'dev36', 'expect-36-sha256', 'expect-p26-sha256', 'config', 'block-file',
              'expect-config-file-sha256', 'expect-config-sha256'):
        ap.add_argument('--' + n, required=True)
    ap.add_argument('--sizes', default=None, help='C2: comma list of prompts a light item (from nd36c2_plan.py)')
    ap.add_argument('--smoke-items', type=int, default=0, help='C2: prompts of the rule 32 smoke light item s01')
    ap.add_argument('--method', default=None)
    ap.add_argument('--strategy-line', choices=('on', 'off'), default=None)
    ap.add_argument('--new-tokens', type=int, default=None)
    ap.add_argument('--old-config-sha256', action='append', default=[], help='C1 config digest, to differ from')
    ap.add_argument('--nat3', default=str(ROLES / '_xfer' / 'S_to_lead' / 'NEGATT3'))
    ap.add_argument('--work', default=str(ROLES / 'S' / 'NEG_DEV36C2' / 'work'))
    ap.add_argument('--out', default=str(ROLES / '_xfer' / 'S_to_lead' / PREFIX))
    return ap.parse_args(argv)


def main(argv=None, token_counter=None, nat3_files=None):
    a = parse(argv)
    out = Path(a.out)
    if (out / ('%s_DONE.json' % PREFIX)).is_file():
        print('%s_DONE.json exists: nothing to do' % PREFIX)
        return 0
    global NAT3
    keep = NAT3
    try:
        configure(a.sizes.split(',') if a.sizes else None, a.smoke_items, a.method, a.strategy_line, a.new_tokens,
                  a.old_config_sha256)
    except Blocked as b:
        print('BLOCKED at %s: %s' % (b.step, b.why))
        return 2
    if nat3_files is not None:                               # fixtures only: invented files and their digests
        NAT3 = tuple(nat3_files)
    try:
        hb, hb_sha = build(a, token_counter)
    except Blocked as b:
        out.mkdir(parents=True, exist_ok=True)
        if not (out / ('%s_BLOCKED.json' % PREFIX)).exists():
            (out / ('%s_BLOCKED.json' % PREFIX)).write_text(json.dumps(
                {'status': 'BLOCKED', 'step': b.step, 'error': b.why}, indent=1) + '\n', encoding='utf-8')
        print('BLOCKED at %s: %s' % (b.step, b.why))
        return 2
    finally:
        NAT3 = keep
    print('%s built: %d items (%s), light items %s, tokens sum %d max %d (allowance %d), config %s, handback %s' % (
        PREFIX, hb['items'], hb['items_sha256'], ' '.join('%s %d' % (c, hb['prompts'][c]['items']) for c in CHUNKS),
        hb['tokens']['sum'], hb['tokens']['max'], hb['tokens']['max_new_tokens'], hb['config_sha256'], hb_sha))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
