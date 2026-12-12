#!/usr/bin/env python3
"""Every prompt of prompts.json once through the plain base producer, inside the pod's pinned environment.

The model, its own chat template, the attention, the prefill and the frozen decoding are bare_model.LocalBackend's, the
checkpoint `base`: no adapter of ours, unless prompts.json names one arm with a saved adapter (arm_reader). One user turn, no system turn of ours. The network is denied before any load.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def read_prompts(path):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    for p in value['prompts']:
        if sha(p['user']) != p['user_sha256']:
            raise SystemExit('a prompt is not the one its hash names: %s' % p['id'])
    return value


def first_of(value, first):
    """The prompts as they are, or only the first `first` of them in the workload's own order."""
    if first is None:
        return value
    if first < 1:
        raise SystemExit('--first is at least 1')
    return dict(value, prompts=value['prompts'][:first])


def reply_row(p, result, error, seconds):
    """One reply in smoke_gate.py's form, with the text whole."""
    text = result.get('text') if isinstance(result.get('text'), str) else None
    tokens = result.get('output_tokens')
    payload = result.get('payload')
    return dict(id=p['id'], item=p['id'], split=p['split'], text=text, ok=text is not None and not error, error=error,
                output_tokens=tokens, max_new_tokens=p['max_new_tokens'],
                length_reached_allowance=bool(type(tokens) is int and tokens >= p['max_new_tokens']),
                user_sha256=p['user_sha256'], rendered_sha256=sha(payload) if isinstance(payload, str) else None,
                seconds=seconds)


def ask_all(backend, prompts, out, emit=print):
    for p in prompts:
        result, error, began = {}, '', time.perf_counter()
        if int(backend.count_prompt(None, p['user'])) + p['max_new_tokens'] > int(backend.max_context()):
            error = 'prompt_over_context'
        else:
            result = backend.generate(None, p['user'], p['max_new_tokens']) or {}
        row = reply_row(p, result, error, round(time.perf_counter() - began, 2))
        line = json.dumps(row)
        with open(Path(out) / 'replies.jsonl', 'a', encoding='utf-8', newline='\n') as f:
            f.write(line + '\n')
        emit('SHIMMER_ITEM ' + line, flush=True)


def arm_reader(a, pin, reader):
    """The base reader, or, where prompts.json names exactly one arm with an adapter (laid out by pod_tier0.lay_arms), the
    base with that adapter, held to its two SHA-256 (probe_ask.reader_of's own form). No `arms`: the base alone."""
    arms = json.loads(a.prompts.read_text(encoding='utf-8')).get('arms') or []
    if not arms:
        return reader
    if len(arms) != 1 or not arms[0].get('adapter'):
        raise SystemExit('prompts.json names arms this script does not ask: exactly one arm with an adapter')
    adapter = arms[0]['adapter']
    return dict(reader, adapter=dict(path=str(Path(a.run) / 'adapters' / arms[0]['name']),
                                     weights_sha256=adapter['weights_sha256'], config_sha256=adapter['config_sha256']))


def main(argv=None, reader_of=arm_reader):
    """`reader_of` gives the reader the prompts are put to (train_ask.py: the same base with an adapter)."""
    ap = argparse.ArgumentParser()
    for name in ('--run', '--prompts', '--out'):
        ap.add_argument(name, required=True, type=Path)
    ap.add_argument('--first', type=int, default=None)
    a = ap.parse_args(argv)
    value, code = read_prompts(a.prompts), a.run / 'code'
    value = first_of(value, a.first)
    pin = json.loads((a.run / 'pin.json').read_text(encoding='utf-8'))
    sys.path[:0] = [str(code / x) for x in ('scripts', 'tools', 'benchmark/baselines')]
    os.chdir(code)
    import ordinary_final_run as runner
    cache = Path(os.environ['HF_HUB_CACHE'])
    for model in pin['models']:
        directory = cache / ('models--' + model['model_id'].replace('/', '--'))
        runner.admit_cache_ref(directory, model)
    import final_models
    final_models.admit_ordinary()
    from cloud_run_observer import Recorder, deny_network
    rec = Recorder(a.out / 'network.jsonl')
    deny_network(rec)
    import bare_model
    reader = reader_of(a, pin, bare_model.resolve_reader(agent='PROCESSOR', checkpoint=bare_model.BASE))
    backend = bare_model.LocalBackend(reader, bare_model.RunContext(a.out, 'tier0'))
    try:
        loaded = backend.prepare()
        tok, _ = backend._loaded()
        (a.out / 'model.json').write_text(json.dumps(dict(
            model_id=loaded['model_id'], digest=loaded['digest'], checkpoint=loaded['checkpoint'],
            decoding=loaded['decoding'], chat_template_sha256=sha(tok.chat_template),
            prompts_sha256=hashlib.sha256(a.prompts.read_bytes()).hexdigest()), indent=1, default=str) + '\n', encoding='utf-8')
        ask_all(backend, value['prompts'], a.out)
    finally:
        rec.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
