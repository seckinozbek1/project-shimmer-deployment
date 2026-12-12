#!/usr/bin/env python3
"""Every prompt of prompts.json once to the checker, inside the pod's pinned environment (pod_meaning.py starts it).

The checker is D-1497's checker role, the auditor's base model Phi-3.5-mini of config/final_models.json (config/tier0_meaning.json
`checker.model_from` and `model_key`), run bare: its files held to the SHA-256 of base_hashes there and by the pod's weights stage,
a model of a barred family of config/tier0_jury.json refused before anything is asked. It is no seat of the jury. One pass of
the model per prompt, nothing sampled or written by it: the probability of each answer's letter as the first word. The
answer is decided by tools/tier0_meaning.decide from those probabilities and the config's threshold; the laptop decides again
from the probabilities when it filters. One SHIMMER_ITEM line and one replies.jsonl row per prompt, in tier0_ask.py's reply
form with `probability` and `juror` added. The network is denied before any load. Nothing is kept or scored here.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from jury_ask import barred_by  # noqa: E402
from tier0_ask import first_of, read_prompts, reply_row  # noqa: E402

ROOT = HERE.parents[1]


def checker_config(root=ROOT):
    return json.loads((root / 'config' / 'tier0_meaning.json').read_text(encoding='utf-8'))['checker']


def checker_model(root=ROOT):
    """{model_id, revision, base_hashes} of the checker: the model config/tier0_meaning.json names in the config file it names,
    refused when its family, model id or base model holds a barred family's name (the jury config's bar) or when it carries no
    SHA-256 for a file."""
    c = checker_config(root)
    m = json.loads((root / c['model_from']).read_text(encoding='utf-8'))[c['model_key']]
    jury = json.loads((root / 'config' / 'tier0_jury.json').read_text(encoding='utf-8'))
    if barred_by(jury, m['model_id'], m.get('base_model')):
        raise SystemExit('the checker %s is of a barred family' % m['model_id'])
    if not m.get('revision') or not m.get('base_hashes') or not all(len(h) == 64 for h in m['base_hashes'].values()):
        raise SystemExit('the checker %s is not pinned by revision and SHA-256' % m['model_id'])
    return {'model_id': m['model_id'], 'revision': m['revision'], 'base_hashes': m['base_hashes']}


def letter_ids(encode, letter):
    """The tokens that are this letter by themselves, with or without a space before it."""
    found = {tuple(encode(w)) for w in (letter, ' ' + letter)}
    ids = sorted(t[0] for t in found if len(t) == 1)
    if not ids:
        raise SystemExit('a letter is no single token')
    return ids


def probabilities(chances, letters, encode):
    return {x: sum(float(chances[t]) for t in letter_ids(encode, x)) for x in letters}


def sit(name, tok, chances_of, prompts, out, cfg, decide, emit=print, tail=''):
    """The checker over every prompt; `chances_of(ids)` gives the next-token probabilities; `decide` is tier0_meaning.decide."""
    def encode(text):
        return tok.encode(text, add_special_tokens=False)
    for p in prompts:
        began, error, row_p, text, rendered = time.perf_counter(), '', {}, None, None
        try:
            rendered = tok.apply_chat_template([{'role': 'user', 'content': p['user']}], tokenize=False,
                                               add_generation_prompt=True) + tail
            row_p = probabilities(chances_of(encode(rendered)), p['letters'], encode)
            text, _share = decide(dict(zip(p['answers'], (row_p[x] for x in p['letters']))), cfg)
        except RuntimeError as exc:          # a failed prompt is a row with its error, never a stop of the others
            error = '%s: %s' % (type(exc).__name__, exc)
        row = reply_row(p, {'text': text, 'output_tokens': 1, 'payload': rendered}, error, round(time.perf_counter() - began, 2))
        row.update(probability=row_p, checker=name, prompt_tail=tail)
        line = json.dumps(row)
        with open(Path(out) / 'replies.jsonl', 'a', encoding='utf-8', newline='\n') as f:
            f.write(line + '\n')
        emit('SHIMMER_ITEM ' + line, flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    for name in ('--run', '--prompts', '--out'):
        ap.add_argument(name, required=True, type=Path)
    ap.add_argument('--first', type=int, default=None)       # only the first N prompts, in the file's own order
    a = ap.parse_args(argv)
    value = first_of(read_prompts(a.prompts), a.first)
    m, cfg = checker_model(), checker_config()
    sys.path[:0] = [str(a.run / 'code' / x) for x in ('scripts', 'tools')]
    from cloud_run_observer import Recorder, deny_network
    sys.path.append(str(ROOT / 'tools'))  # the packed tools/tier0_meaning.py; the pinned run code keeps precedence
    import tier0_meaning
    rec = Recorder(a.out / 'network.jsonl')
    deny_network(rec)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    folder = Path(os.environ['HF_HUB_CACHE']) / ('models--' + m['model_id'].replace('/', '--')) / 'snapshots' / m['revision']
    try:
        tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
        model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True, device_map={'': 0},
                                                     torch_dtype=torch.bfloat16, attn_implementation='sdpa').eval()

        def chances_of(ids):
            with torch.inference_mode():
                return model(torch.tensor([ids], device='cuda:0'), use_cache=False).logits[0, -1].float().softmax(-1).cpu()
        sit(m['model_id'], tok, chances_of, value['prompts'], a.out, cfg, tier0_meaning.decide, tail=m.get('prompt_tail', ''))
        del model
        gc.collect()
        torch.cuda.empty_cache()
    finally:
        rec.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
