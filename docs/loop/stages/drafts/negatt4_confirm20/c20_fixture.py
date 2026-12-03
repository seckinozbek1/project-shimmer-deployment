"""Fixtures for the attempt 4 confirmation tooling (lead drafts, 3 Dec 2026). Invented data only: no real item, prompt,
label, key or reply is read.

- code_tree(root, commit, variant, block): nd36c2_fixture.code_tree (a small git repository holding the commit's
  benchmark/baselines, scripts, tools and config, one fixture commit), reused from ../nd36_c2.
- val40(root, nac, n=40): n invented builds (neg_advisor_checks.BUILD cloned) built by score_neg_advisor.build_set into
  root/items/<id>/ (item.json, key.json, SOURCE.md), as attempt 4's val40 set folder holds them.
- ids_file(path, ids): the 20 ids sorted, one per line with LF endings, as role S's CONFIRM20_IDS.txt is written;
  returns its SHA-256.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ND = HERE.parent / 'nd36_c2'
sys.path.insert(0, str(ND))
import nd36c2_fixture as nfx  # noqa: E402

REPO = nfx.REPO
C2 = 'ce57a0e1d8b229113a25f340c08db8f779a8d90a'
VARIANT = 'benchmark/baselines/neg_advisor_prompt_att3base_coherent2.json'
BLOCK = 'benchmark/baselines/neg_position_block_links.json'
git = nfx.git
load_checks = nfx.load_checks


def code_tree(root, commit=C2, variant=VARIANT, block=BLOCK):
    return nfx.code_tree(root, commit, variant, block)


def ids_sha(ids):
    return hashlib.sha256(''.join(i + '\n' for i in ids).encode('utf-8')).hexdigest()


def val40(root, nac, n=40):
    root = Path(root)
    ids = ['fx-v%02d' % k for k in range(n)]
    for i in ids:
        (root / 'build' / i).mkdir(parents=True)
        (root / 'build' / i / 'build.json').write_text(json.dumps(dict(copy.deepcopy(nac.BUILD), item_id=i)),
                                                      encoding='utf-8')
        (root / 'build' / i / 'SOURCE.md').write_text('fixture source, invented\n', encoding='utf-8')
    nac.sc.build_set(root, count=nac.WORDS)
    return ids


def ids_file(path, ids):
    data = ''.join(i + '\n' for i in sorted(ids)).encode('utf-8')
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(data)
    return hashlib.sha256(data).hexdigest()
