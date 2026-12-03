"""Fixtures for the C1 (coherent) dev36 rerun tools (lead drafts, 3 Dec 2026). Invented data only: no real item,
prompt, label, key or reply is read.

- code_tree(root, commit, variant, ...): a small git repository holding benchmark/baselines, scripts, tools and
  config of `commit` (git archive from this repository, read only), one fixture commit, so nd36c3_build.py's head and
  clean-tree checks run on it. When the variant path does not exist at `commit` (C1 not built yet), a fixture variant
  is written from the attempt 3 base variant with the three declared prompt-side keys of C1 (method reason_first,
  strategy_line on, reason_first max_new_tokens 6144) and a fixture block file; a commit that holds the variant (C1)
  is used as it is.
- dev36(root): 36 invented builds (neg_advisor_checks.BUILD cloned), built by score_neg_advisor.build_set.
- nat3_prompts(folder, ids): five two-group (b1, system_advice) prompts files named as attempt 3's, ids by JSON only;
  returns their SHA-256s in order.
"""
import copy
import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
PARTS = ('benchmark/baselines', 'scripts', 'tools', 'config')
BASE_VARIANT = 'benchmark/baselines/neg_advisor_prompt_att3base_position_checks.json'
FIXTURE_VARIANT = 'benchmark/baselines/neg_advisor_prompt_att3base_coherent.json'
FIXTURE_BLOCK = 'benchmark/baselines/neg_position_block_coherent.json'
NAT3_NAMES = ('NAT3_smoke_prompts.json', 'NAT3_c3_prompts.json', 'NAT3_c4_prompts.json', 'NAT3_c5_prompts.json',
              'NAT3_c6_prompts.json')
NAT3_SPLIT = (6, 5, 5, 5, 5)


def clean_env():
    return {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')}


def git(cwd, *args, data=None):
    done = subprocess.run(['git', '-c', 'core.autocrlf=false', '-C', str(cwd)] + list(args), capture_output=True,
                          input=data, env=clean_env(), stdin=None if data is not None else subprocess.DEVNULL)
    if done.returncode:
        raise RuntimeError('git %s failed: %s' % (args[0], done.stderr.decode('utf-8', 'replace').strip()[-200:]))
    return done.stdout


def has_path(commit, path):
    r = subprocess.run(['git', '-C', str(REPO), 'cat-file', '-e', '%s:%s' % (commit, path)], capture_output=True,
                       env=clean_env(), stdin=subprocess.DEVNULL)
    return r.returncode == 0


def fixture_variant(base_bytes):
    v = json.loads(base_bytes.decode('utf-8'))
    for g in v['models']:
        if g['group'] == 'system_advice':
            g['method'] = 'reason_first'
            g['strategy_line'] = 'on'
    rf = v['advice'].setdefault('methods', {}).setdefault('reason_first', {})
    rf['max_new_tokens'] = 6144
    rf.setdefault('instructions_extra', 'fixture: write "rationale" after "id", and "strategy" after "state".')
    v['coherent_note'] = 'fixture variant of the C1 rerun tools (invented)'
    return (json.dumps(v, indent=1, ensure_ascii=False) + '\n').encode('utf-8')


def code_tree(root, commit, variant=FIXTURE_VARIANT, block=FIXTURE_BLOCK, plain=False):
    """A fixture git repository at `root`; returns (head, variant path, block path, fixture_written). `plain`: the
    variant is the attempt 3 base variant itself (no reason_first, no strategy_line), for the refusal cases."""
    root = Path(root)
    root.mkdir(parents=True)
    raw = git(REPO, 'archive', '--format=tar', commit, *PARTS)
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            if not (m.isfile() or m.isdir()) or m.name.startswith('/') or '..' in m.name.split('/'):
                raise RuntimeError('unsafe archive member')
        tar.extractall(root)
    written = False
    if plain:
        variant = BASE_VARIANT
    elif not (root / variant).is_file():
        (root / variant).write_bytes(fixture_variant((root / BASE_VARIANT).read_bytes()))
        written = True
    if not (root / block).is_file():
        src = root / 'benchmark' / 'baselines' / 'neg_position_block.json'
        (root / block).write_bytes(src.read_bytes())
        written = True
    # refusal fixtures: the coherent variant without strategy_line, and without the method (strategy_line kept off)
    v = json.loads((root / variant).read_text(encoding='utf-8'))
    w = copy.deepcopy(v)
    w['advice']['methods']['reason_first']['max_new_tokens'] = 4096
    w['coherent_note'] = 'fixture refusal case fx_allow4096.json'
    (root / 'benchmark' / 'baselines' / 'fx_allow4096.json').write_text(json.dumps(w, indent=1) + '\n', encoding='utf-8')
    for name, drop in (('fx_no_strategy.json', ('strategy_line',)), ('fx_no_method.json', ('strategy_line', 'method'))):
        w = copy.deepcopy(v)
        for g in w['models']:
            if g['group'] == 'system_advice':
                for k in drop:
                    g.pop(k, None)
        w['coherent_note'] = 'fixture refusal case %s' % name
        (root / 'benchmark' / 'baselines' / name).write_text(json.dumps(w, indent=1) + '\n', encoding='utf-8')
    git(root, 'init', '-q')
    git(root, 'config', 'core.autocrlf', 'false')
    git(root, 'add', '-A')
    git(root, '-c', 'user.name=fixture', '-c', 'user.email=fixture@invalid', 'commit', '-q', '-m', 'fixture')
    head = git(root, 'rev-parse', 'HEAD').decode().strip()
    return head, variant, block, written


def load_checks(tree):
    for p in ('scripts', 'tools', 'benchmark/baselines'):
        sys.path.insert(0, str(Path(tree) / p))
    sys.dont_write_bytecode = True
    import neg_advisor_checks as nac
    return nac


def dev36(root, nac):
    ids = ['fx-%02d' % k for k in range(36)]
    for i in ids:
        (root / 'build' / i).mkdir(parents=True)
        (root / 'build' / i / 'build.json').write_text(json.dumps(dict(copy.deepcopy(nac.BUILD), item_id=i)),
                                                      encoding='utf-8')
        (root / 'build' / i / 'SOURCE.md').write_text('fixture source, invented\n', encoding='utf-8')
    nac.sc.build_set(root, count=nac.WORDS)
    return ids


def ids_sha(ids):
    return hashlib.sha256(''.join(i + '\n' for i in ids).encode('utf-8')).hexdigest()


def nat3_prompts(folder, ids, groups=('b1', 'system_advice')):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    shas, k = [], 0
    for name, n in zip(NAT3_NAMES, NAT3_SPLIT):
        chosen = ids[k:k + n]
        k += n
        prompts = [{'prompt_id': 'p%d' % j, 'item_id': i, 'group': g} for j, (i, g) in
                   enumerate((i, g) for i in chosen for g in groups)]
        data = (json.dumps({'schema': 'fixture', 'prompts': prompts}, indent=1) + '\n').encode('utf-8')
        (folder / name).write_bytes(data)
        shas.append(hashlib.sha256(data).hexdigest())
    return shas
