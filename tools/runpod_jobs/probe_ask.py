#!/usr/bin/env python3
"""Every development prompt through every arm of prompts.json, inside the pod's pinned environment: the base alone and
the base with each saved adapter, one arm on the card at a time.

Per arm and prompt, on the same model, rendering and attention tier0_ask.py uses (bare_model.LocalBackend, checkpoint
`base`, one user turn, the frozen decoding):
  probe   one forward pass, no text: the first reply token's probability of each declared answer, renormalised over the
          two (CHOICE-A, LocalBackend.choose and scripts/choice_decision.py), with declared_mass and undeclared_top;
  greedy  the full reply, as tier0_ask.py writes it;
  forced  where the greedy reply does not begin with a change, a second greedy reply written from the declared prefix
          ("CHANGE:"), so a threshold the laptop sets below the arm's own choice has a change to keep.
One SHIMMER_ITEM line per arm and prompt; probes.jsonl holds them too. The network is denied before any load. No
Mistral-family model is ever loaded here (G-20261212-1045): the arms are the pinned base and adapters on it.
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tier0_ask import read_prompts, sha  # noqa: E402

CHANGE, NO_CHANGE = 'change', 'no change'
NEVER = re.compile('mistral', re.I)


def check_value(value):
    """The probe's own declarations: two answers, change and no change, whose surfaces the form's two outcomes begin
    with; arm names unique; no Mistral-family name."""
    labels = [a['label'] for a in value['answers']]
    if labels != [CHANGE, NO_CHANGE] or not value['forced_prefix'].strip():
        raise SystemExit('the answers are not the declared change and no change')
    names = [a['name'] for a in value['arms']]
    if len(set(names)) != len(names) or value.get('asked_by') != len(names) or not names:
        raise SystemExit('the arms are not named once each, or asked_by is not their number')
    if NEVER.search(json.dumps(value['arms'])):
        raise SystemExit('a Mistral-family model in the probe')
    return value


def start_of(text, answers):
    """The label of the declared answer whose surface the reply begins with (the surfaces are config/tier0_dev.json's,
    carried in prompts.json), else `other`."""
    head = (text or '').lstrip()
    for a in answers:
        if head.startswith(a['surface']):
            return a['label']
    return 'other'


def probe_arm(name, backend, value, out, after, emit=print, clock=time.perf_counter):
    """Every prompt once on this arm's backend. `after(user, prefix, n)`: the forced reply ({text, output_tokens})."""
    for p in value['prompts']:
        began, error, probe, text, tokens, forced, payload = clock(), '', None, None, None, None, None
        try:
            if int(backend.count_prompt(None, p['user'])) + p['max_new_tokens'] > int(backend.max_context()):
                error = 'prompt_over_context'
            else:
                d = backend.choose(None, p['user'], value['answers'])['decision']
                chance = {a['label']: a['probability'] for a in d['answers']}
                probe = dict(p_change=chance[CHANGE], p_no_change=chance[NO_CHANGE], declared_mass=d['declared_mass'],
                             undeclared_top=d.get('undeclared_top'), token_ids={a['label']: a['token_id'] for a in d['answers']})
                result = backend.generate(None, p['user'], p['max_new_tokens']) or {}
                text, tokens, payload = result.get('text'), result.get('output_tokens'), result.get('payload')
                if start_of(text, value['answers']) != CHANGE:
                    f0 = clock()
                    got = after(p['user'], value['forced_prefix'], p['max_new_tokens'])
                    forced = dict(text=got['text'], output_tokens=got['output_tokens'], seconds=round(clock() - f0, 2))
        except (RuntimeError, ValueError) as exc:
            error = '%s: %s' % (type(exc).__name__, str(exc)[:200])
        row = dict(id='%s.%s' % (p['id'], name), item=p['id'], arm=name, split=p['split'], text=text,
                   ok=text is not None and not error, error=error, output_tokens=tokens, max_new_tokens=p['max_new_tokens'],
                   length_reached_allowance=bool(type(tokens) is int and tokens >= p['max_new_tokens']),
                   user_sha256=p['user_sha256'], rendered_sha256=sha(payload) if isinstance(payload, str) else None,
                   starts=start_of(text, value['answers']), probe=probe, forced=forced, seconds=round(clock() - began, 2))
        line = json.dumps(row)
        with open(Path(out) / 'probes.jsonl', 'a', encoding='utf-8', newline='\n') as f:
            f.write(line + '\n')
        emit('SHIMMER_ITEM ' + line, flush=True)


def generate_after(bare_model, final_models, backend, user, prefix, max_new_tokens):
    """LocalBackend.generate's own steps, with the reply begun by `prefix`: the same rendering, attention, prefill and
    frozen decoding; the text returned begins with the prefix."""
    import torch
    tok, mdl = backend._loaded()
    prompt = backend._render(None, user) + prefix
    inputs = tok(prompt, return_tensors='pt', add_special_tokens=False).to(mdl.device)
    attention = bare_model.declared_attention(backend.reader)
    with torch.no_grad(), bare_model.b1_attention(mdl, implementation=attention['attention_implementation']):
        out, _measured = final_models.generate_with_prefill(mdl, inputs, max_new_tokens=max_new_tokens,
                                                            decoding_kwargs=backend.reader['decoding']['kwargs'],
                                                            prefill=bare_model.prefill_of(attention))
    start = int(inputs['input_ids'].shape[1])
    text = tok.decode(out[0][start:], skip_special_tokens=True)
    n = int(out[0].shape[0]) - start
    del inputs, out
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return {'text': prefix + text, 'output_tokens': n}


def reader_of(base, run, arm):
    """The base reader, or the base with this arm's adapter, laid out by pod_probe.py and held to its two SHA-256."""
    if arm.get('adapter') is None:
        return base
    return dict(base, adapter=dict(path=str(Path(run) / 'adapters' / arm['name']),
                                   weights_sha256=arm['adapter']['weights_sha256'],
                                   config_sha256=arm['adapter']['config_sha256']))


def main(argv=None):
    ap = argparse.ArgumentParser()
    for name in ('--run', '--prompts', '--out'):
        ap.add_argument(name, required=True, type=Path)
    a = ap.parse_args(argv)
    value, code = check_value(read_prompts(a.prompts)), a.run / 'code'
    pin = json.loads((a.run / 'pin.json').read_text(encoding='utf-8'))
    sys.path[:0] = [str(code / x) for x in ('scripts', 'tools', 'benchmark/baselines')]
    os.chdir(code)
    import ordinary_final_run as runner
    cache = Path(os.environ['HF_HUB_CACHE'])
    for model in pin['models']:
        runner.admit_cache_ref(cache / ('models--' + model['model_id'].replace('/', '--')), model)
    import final_models
    final_models.admit_ordinary()
    from cloud_run_observer import Recorder, deny_network
    rec = Recorder(a.out / 'network.jsonl')
    deny_network(rec)
    import bare_model
    base = bare_model.resolve_reader(agent='PROCESSOR', checkpoint=bare_model.BASE)
    if NEVER.search(base['model_id']):
        raise SystemExit('a Mistral-family model in the probe')
    try:
        models = {}
        for arm in value['arms']:
            folder = a.out / 'arms' / arm['name']
            folder.mkdir(parents=True)
            backend = bare_model.LocalBackend(reader_of(base, a.run, arm), bare_model.RunContext(folder, 'probe-' + arm['name']))
            loaded = backend.prepare()
            tok, _ = backend._loaded()
            models[arm['name']] = dict(model_id=loaded['model_id'], digest=loaded['digest'], checkpoint=loaded['checkpoint'],
                                       decoding=loaded['decoding'], chat_template_sha256=sha(tok.chat_template))
            (a.out / 'model.json').write_text(json.dumps(dict(
                arms=models, prompts_sha256=__import__('hashlib').sha256(a.prompts.read_bytes()).hexdigest()),
                indent=1, default=str) + '\n', encoding='utf-8')
            probe_arm(arm['name'], backend, value, a.out,
                      lambda user, prefix, n, b=backend: generate_after(bare_model, final_models, b, user, prefix, n))
            backend.release()
            del backend, tok
            gc.collect()
    finally:
        rec.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
