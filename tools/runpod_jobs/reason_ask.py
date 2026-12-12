#!/usr/bin/env python3
"""Every prompt of prompts.json once to the reason model, inside the pod's pinned environment (pod_reason.py starts it).

The model and its files are config/output_quality_ogl.json's `reason`, each file held to its SHA-256 by the pod's
weights stage. One user turn in the model's own chat template; the decoding is the config's, read here at call time and
held equal to the one the prompts were made with. One SHIMMER_ITEM line and one replies.jsonl row per prompt, in
tier0_ask.py's reply form. The network is denied before any load. Nothing is kept or scored here: the laptop keeps a
reason only when every quote in it stands in the text (tools/output_quality_ogl.py assemble).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tier0_ask import first_of, read_prompts, reply_row  # noqa: E402


def decoding():
    return json.loads((HERE.parents[1] / 'config' / 'output_quality_ogl.json').read_text(encoding='utf-8'))['reason']['decoding']


def checked(value):
    """The prompts, made with the decoding the config names now."""
    if value.get('schema') != 'output-quality-reason-prompts-v1' or value.get('decoding') != decoding():
        raise SystemExit('the prompts are not the reason prompts of this config')
    return value


def ask_all(say, prompts, out, emit=print):
    """`say(user, max_new_tokens)` gives {text, output_tokens, payload}; one row per prompt."""
    for p in prompts:
        began, error = time.perf_counter(), ''
        try:
            result = say(p['user'], p['max_new_tokens'])
        except RuntimeError as exc:         # a failed prompt is a row with its error, never a stop of the others
            result, error = {}, '%s: %s' % (type(exc).__name__, exc)
        row = reply_row(p, result, error, round(time.perf_counter() - began, 2))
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
    value = first_of(checked(read_prompts(a.prompts)), a.first)
    rule = decoding()
    sys.path[:0] = [str(a.run / 'code' / x) for x in ('scripts', 'tools')]
    from cloud_run_observer import Recorder, deny_network
    rec = Recorder(a.out / 'network.jsonl')
    deny_network(rec)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    m = value['model']
    folder = Path(os.environ['HF_HUB_CACHE']) / ('models--' + m['model_id'].replace('/', '--')) / 'snapshots' / m['revision']
    try:
        tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
        model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True, device_map={'': 0},
                                                     torch_dtype=torch.bfloat16, attn_implementation='sdpa').eval()

        def say(user, most):
            rendered = tok.apply_chat_template([{'role': 'user', 'content': user}], tokenize=False, add_generation_prompt=True)
            ids = tok(rendered, return_tensors='pt', add_special_tokens=False).input_ids.to('cuda:0')
            with torch.inference_mode():
                out = model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=min(most, rule['max_new_tokens']),
                                     do_sample=rule['do_sample'], num_beams=rule['num_beams'], pad_token_id=tok.eos_token_id)
            new = out[0, ids.shape[1]:]
            return {'text': tok.decode(new, skip_special_tokens=True).strip(), 'output_tokens': int(new.shape[0]), 'payload': rendered}
        ask_all(say, value['prompts'], a.out)
    finally:
        rec.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
