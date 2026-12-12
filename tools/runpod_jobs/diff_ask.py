#!/usr/bin/env python3
"""Every prompt of prompts.json once through the model tools/diff_check.py declares for its questions (the JUDGE agent's), inside
the pod's pinned environment: one forward pass per prompt, nothing written, the probability of each declared answer's first token
(CHOICE-A, scripts/choice_decision.py). One user turn in the model's chat template, no system turn of ours. The network is denied
before any load. One SHIMMER_ITEM line per prompt: {id, model, decision}; `model` is the juror record's model id, never read from
a reply. The threshold is not applied here: tools/diff_check_pilot.py settles each decision on the laptop.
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
from jury_ask import jurors  # noqa: E402
from tier0_ask import read_prompts  # noqa: E402

ROOT = HERE.parents[1]


def judge_model(root=ROOT, registry=None):
    """The model id of the JUDGE agent, from config/agent_registry.json (the one owner of model choice)."""
    registry = registry if registry is not None else json.loads((root / 'config' / 'agent_registry.json').read_text(encoding='utf-8'))['agents']
    return registry['JUDGE']['model']


def judge_juror(root=ROOT, registry=None):
    """The seated juror (config/tier0_jury.json: pinned files, each held to its SHA-256) whose model is the JUDGE agent's; refused
    when there is none, so no other model is ever measured under the name."""
    wanted = judge_model(root, registry)
    found = [m for m in jurors(root) if m['model_id'] == wanted]
    if len(found) != 1:
        raise SystemExit('the JUDGE agent\'s model (%s) is not one seated juror with pinned files' % wanted)
    return found[0]


def decision_of(text, answers, encode, chances_of, decide, bind, declare):
    """The choice decision on rendered `text`: one forward pass, labels, surfaces, tokens and numbers only."""
    question = bind(declare(text, [{'label': a['label'], 'surface': a['surface']} for a in answers]), encode)
    return decide(lambda rendered: chances_of(encode(rendered)), question, None)


def main(argv=None):
    ap = argparse.ArgumentParser()
    for name in ('--run', '--prompts', '--out'):
        ap.add_argument(name, required=True, type=Path)
    a = ap.parse_args(argv)
    value = read_prompts(a.prompts)
    seat = judge_juror()
    sys.path[:0] = [str(a.run / 'code' / x) for x in ('scripts', 'tools')]
    from cloud_run_observer import Recorder, deny_network
    import choice_decision as cd
    rec = Recorder(a.out / 'network.jsonl')
    deny_network(rec)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    try:
        folder = Path(os.environ['HF_HUB_CACHE']) / ('models--' + seat['model_id'].replace('/', '--')) / 'snapshots' / seat['revision']
        tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
        model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True, device_map={'': 0},
                                                     torch_dtype=torch.bfloat16, attn_implementation='sdpa').eval()

        def encode(text):
            return tok.encode(text, add_special_tokens=False)

        def logits_of(ids):
            with torch.inference_mode():
                return model(torch.tensor([ids], device='cuda:0'), use_cache=False).logits[0, -1].float().cpu().tolist()
        for p in value['prompts']:
            rendered = tok.apply_chat_template([{'role': 'user', 'content': p['user']}], tokenize=False, add_generation_prompt=True) \
                + seat.get('prompt_tail', '')
            row = dict(id=p['id'], item=p['item'], model=seat['model_id'], revision=seat['revision'], ok=True,
                       decision=decision_of(rendered, p['answers'], encode, logits_of, cd.decide, cd.bind, cd.declare),
                       user_sha256=p['user_sha256'], rendered_sha256=hashlib.sha256(rendered.encode('utf-8')).hexdigest())
            line = json.dumps(row)
            with open(a.out / 'decisions.jsonl', 'a', encoding='utf-8', newline='\n') as f:
                f.write(line + '\n')
            print('SHIMMER_ITEM ' + line, flush=True)
        del model
        gc.collect()
        torch.cuda.empty_cache()
    finally:
        rec.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
