#!/usr/bin/env python3
"""Every prompt of prompts.json once to every juror, inside the pod's pinned environment; one juror on the card at a time.

One pass of the model per prompt, nothing sampled or written: the probability of the two declared answers as the first
word. The answer is the likelier one; with under half the probability on the two together it is `none`. The network is
denied before any load. A juror of a barred family (config/tier0_jury.json barred_families: the writer's, and the training
reasons' writer's) is refused before anything is asked, here and on the laptop (rp_jury.py).
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tier0_ask import read_prompts  # noqa: E402

ROOT = HERE.parents[1]


def barred_by(cfg, *names):
    """The barred families any of these names (a family, a model id, a base model) holds, by name or declared alias."""
    return {f for f, v in cfg['barred_families'].items() for n in names if n
            for alias in (f, *v['aliases']) if alias.casefold() in str(n).casefold()}


def writers(root=ROOT):
    """[(who, names)]: the writer and the training reasons' writer, as their own configs declare them."""
    def read(name):
        return json.loads((root / 'config' / name).read_text(encoding='utf-8'))
    r = read('output_quality_ogl.json')['reason']
    return [('writer', [read('final_models.json')['producer']['model_id']]),
            ('training reasons\' writer', [r['model_id'], r.get('base_model'), r.get('family')])]


def seated(cfg, root=ROOT):
    """The jurors of a jury config. No jury sits unless the writer and the training reasons' writer each fall under a
    barred family; a juror is refused with no family or base model declared, or where its family, model id or base
    model holds a barred family's name or alias."""
    if not cfg['barred_families']:
        raise SystemExit('the jury config bars no family')
    for who, names in writers(root):
        if not barred_by(cfg, *names):
            raise SystemExit('the %s (%s) falls under no barred family' % (who, names[0]))
    for m in cfg['jurors']:
        if not m.get('family') or not m.get('base_model') or barred_by(cfg, m['family'], m['model_id'], m['base_model']):
            raise SystemExit('juror %s refused: its family is the writer\'s or a training-reason writer\'s, or its family or '
                             'base model is not declared' % m.get('name'))
    return cfg['jurors']


def jurors(root=ROOT):
    return seated(json.loads((root / 'config' / 'tier0_jury.json').read_text(encoding='utf-8')), root)


WAYS = {'yes': ('Yes', 'yes', ' Yes', ' yes', 'YES'), 'no': ('No', 'no', ' No', ' no', 'NO'), 'A': ('A', ' A'), 'B': ('B', ' B')}


def token_ids(encode, answer):
    """The tokens that are this answer by themselves; a spelling of more than one token is no first word."""
    ids = {tuple(encode(w)) for w in WAYS[answer]}
    out = sorted(t[0] for t in ids if len(t) == 1)
    if not out:
        raise SystemExit('an answer is no single token')
    return out


def verdict(chances, answers, encode):
    """(the answer or `none`, {answer: probability}) from the probability of every token."""
    p = {a: sum(float(chances[t]) for t in token_ids(encode, a)) for a in answers}
    first, second = (p[a] for a in answers)
    if not first + second >= 0.5 or first == second:
        return 'none', p
    return answers[0] if first > second else answers[1], p


def sit(name, system, tok, chances_of, prompts, out, emit=print, tail=''):
    """One juror over every prompt; `tail` (the juror's declared prompt_tail) follows the rendered turn."""
    def encode(text):
        return tok.encode(text, add_special_tokens=False)
    for p in prompts:
        rendered = tok.apply_chat_template([{'role': 'system', 'content': system}, {'role': 'user', 'content': p['user']}],
                                           tokenize=False, add_generation_prompt=True) + tail
        text, chance = verdict(chances_of(encode(rendered)), p['answers'], encode)
        row = dict(id='%s.%s' % (p['id'], name), item=p['id'], prompt=p['id'], juror=name, text=text, ok=True, error='',
                   probability=chance, user_sha256=p['user_sha256'], prompt_tail=tail,
                   rendered_sha256=hashlib.sha256(rendered.encode('utf-8')).hexdigest())
        line = json.dumps(row)
        with open(Path(out) / 'verdicts.jsonl', 'a', encoding='utf-8', newline='\n') as f:
            f.write(line + '\n')
        emit('SHIMMER_ITEM ' + line, flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    for name in ('--run', '--prompts', '--out'):
        ap.add_argument(name, required=True, type=Path)
    a = ap.parse_args(argv)
    value = read_prompts(a.prompts)
    seats = jurors()
    sys.path[:0] = [str(a.run / 'code' / x) for x in ('scripts', 'tools')]
    from cloud_run_observer import Recorder, deny_network
    rec = Recorder(a.out / 'network.jsonl')
    deny_network(rec)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    try:
        for m in seats:
            folder = Path(os.environ['HF_HUB_CACHE']) / ('models--' + m['model_id'].replace('/', '--')) / 'snapshots' / m['revision']
            tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
            model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True, device_map={'': 0},
                                                         torch_dtype=torch.bfloat16, attn_implementation='sdpa').eval()

            def chances_of(ids, model=model):
                with torch.inference_mode():
                    return model(torch.tensor([ids], device='cuda:0'), use_cache=False).logits[0, -1].float().softmax(-1).cpu()
            sit(m['name'], value['system'], tok, chances_of, value['prompts'], a.out, tail=m.get('prompt_tail', ''))
            del model, chances_of
            gc.collect()
            torch.cuda.empty_cache()
    finally:
        rec.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
