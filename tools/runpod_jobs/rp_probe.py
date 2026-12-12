#!/usr/bin/env python3
"""The laptop's side of the Tier 0 development probe (pod_probe.py is the pod's). No step here starts a pod.

    py -3.12 -X utf8 tools/runpod_jobs/rp_probe.py prepare  --from W --dev DIR/dev_batch.json --out T
    py -3.12 -X utf8 tools/runpod_jobs/rp_probe.py estimate --work T
    py -3.12 -X utf8 tools/runpod_jobs/rp_probe.py pack     --work T --commit C
    py -3.12 -X utf8 tools/runpod_jobs/rp_probe.py pick     --work T --workload SHA --launch-id L --same-card-as tier0-form3-1
                                                            [--minutes N]

prepare   the pinned code, pin and lock of W (rp_model.py's work folder, as rp_tier0.py takes it) and prompts.json: every
          development document's text as shown, in the form 3 prompt the held-out run used (benchmark/baselines/
          output_quality/prompt.json), never its key; the arms of config/tier0_dev.json, each adapter's two files held
          to the SHA-256 its launch's RESULT.json names (and its training/result.json); the two declared answers.
estimate  the minutes from measured times: the setup and the seconds a reply of each arm's own earlier run (BEFORE
          tier0-form3-1, the adapters' training launches), a forced reply priced as a reply of that arm, times the
          config's margin, plus the door's ten minutes.
pack      the commit's code and these inputs for the door, with the tuned adapters the pinned code checks and the arms'
          adapter files in the store.
pick      the card of tier0-form3-1 only (same_card_as, FACTORS-A), the estimate's minutes unless --minutes, and a cap
          (the worst case at the live price) no higher than probe.max_cost_usd (1 USD). Reads RunPod's live stock only.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_tier0 as t0  # noqa: E402

CODE = ('tools/runpod_jobs/pod_probe.py', 'tools/runpod_jobs/probe_ask.py', *t0.CODE)
ADAPTER = 'training/adapter/'
NAMES = (('weights_sha256', 'adapter_model.safetensors'), ('config_sha256', 'adapter_config.json'))
DOOR_MINUTES = 10           # pod_door.RESULT_WAIT_S: the work's deadline is this much before the pod's
LOAD_SECONDS = 90           # one more load of the base per arm beyond the first (the env stage of tier0-form3-1 is 101 s)


def settings():
    return t0.model.read(t0.core.ROOT / 'config' / 'tier0_dev.json')


def probe():
    return settings()['probe']


def home(relative):
    """A path in this checkout, else in the main checkout (a worktree holds no external/ folder)."""
    path = t0.core.ROOT / relative
    if not path.exists():
        path = t0.core.Ctx._loop_module('shared_paths').main_checkout(start=t0.core.HERE) / relative
    return path


def adapter_of(result_dir):
    """{weights_sha256, config_sha256, launch} of a training launch's saved adapter, with the two files: each held to
    RESULT.json, to training/result.json and to its own bytes."""
    result_dir = Path(result_dir)
    result = t0.model.read(result_dir / 'RESULT.json')
    t0.model.need(result.get('exit_code') == 0 and not result.get('why'), '%s did not end well' % result_dir.name)
    trained = t0.model.read(result_dir / 'training' / 'result.json')['adapter']
    t0.model.need(trained, '%s saved no adapter' % result_dir.name)
    out, files = {'launch': result['launch_id']}, {}
    for key, name in NAMES:
        named = result['files'].get(ADAPTER + name, {}).get('sha256')
        path = result_dir / 'training' / 'adapter' / name
        t0.model.need(named and named == trained[key], '%s: %s is not the one its RESULT.json and result.json name' % (
            result_dir.name, name))
        t0.model.need(path.is_file() and t0.work.sha(path.read_bytes()) == named, '%s: %s is not the file named' % (
            result_dir.name, name))
        out[key], files[named] = named, path
    return out, files


def arms(cfg=None):
    """([arm for prompts.json], {SHA-256: file} for the store)."""
    cfg = cfg or probe()
    got, store = [], {}
    for arm in cfg['arms']:
        if arm['result'] is None:
            got.append({'name': arm['name'], 'adapter': None})
            continue
        adapter, files = adapter_of(home(arm['result']))
        got.append({'name': arm['name'], 'adapter': adapter})
        store.update(files)
    return got, store


def prompts_value(dev, cfg=None, made=None):
    """prompts.json: the shown text of every development document in the form 3 prompt; no key of it travels."""
    cfg = cfg or probe()
    form = t0.oq._read('prompt.json')
    t0.model.need(dev.get('purpose') == 'development' and dev.get('schema') == 'output-quality-ogl-batch-v1',
                  'not the development batch')
    rows = []
    for d in dev['documents']:
        user = t0.oq.prompt_of(form, d['shown'])
        rows.append({'id': d['id'], 'split': 'development', 'user': user, 'user_sha256': t0.oq.sha(user),
                     'max_new_tokens': form['max_new_tokens']})
    got = made if made is not None else arms(cfg)[0]
    return {'schema': 'tier0-probe-prompts-v1', 'form_sha256': t0.oq.sha(json.dumps(form, sort_keys=True)),
            'dev_sha256': dev['sha256'], 'prompts': rows, 'arms': got, 'answers': cfg['answers'],
            'forced_prefix': cfg['forced_prefix'], 'asked_by': len(got)}


PROBE_SECONDS = 1.0         # one forward pass over the prompt, no text: priced as a second, over a prefill's measured time


def measured(result_dir):
    """{setup, change, other, other_share} of an earlier launch: its stages' seconds, the mean seconds of its replies
    that begin with a change and of the rest, and the share of the rest."""
    import probe_ask
    result_dir, answers = Path(result_dir), probe()['answers']
    stages = t0.model.read(result_dir / 'status.json')['stages']
    rows = [json.loads(x) for x in (result_dir / 'replies.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    change = [r['seconds'] for r in rows if probe_ask.start_of(r['text'], answers) == probe_ask.CHANGE]
    other = [r['seconds'] for r in rows if probe_ask.start_of(r['text'], answers) != probe_ask.CHANGE]
    return {'setup': sum(s['seconds'] for s in stages), 'change': sum(change) / len(change) if change else None,
            'other': sum(other) / len(other) if other else 0.0, 'other_share': len(other) / len(rows)}


def estimate(n, cfg=None, read=measured):
    """(minutes, the figures it is made of) for n prompts on every arm: per prompt the probe, the greedy reply (a change
    at the arm's change rate, else its other rate plus a forced change); a forced change of an arm that wrote none is
    priced at BEFORE's change rate."""
    cfg = cfg or probe()
    before = read(home('external/s05/RUNPOD_RESULTS/' + cfg['same_card_as']))
    setup, parts, seconds = 0.0, {}, 0.0
    for arm in cfg['arms']:
        m = before if arm['result'] is None else read(home(arm['result']))
        setup = max(setup, m['setup'])
        change = m['change'] if m['change'] is not None else before['change']
        per = PROBE_SECONDS + (1 - m['other_share']) * change + m['other_share'] * (m['other'] + change)
        parts[arm['name']] = round(per, 2)
        seconds += per * n
    seconds += setup + LOAD_SECONDS * (len(parts) - 1)
    minutes = math.ceil(seconds * cfg['minutes_margin'] / 60) + DOOR_MINUTES
    return minutes, {'setup_seconds': round(setup), 'seconds_a_prompt': parts, 'prompts': n, 'work_seconds': round(seconds),
                     'margin': cfg['minutes_margin'], 'door_minutes': DOOR_MINUTES}


def prepare(source, dev_path, out):
    dev = json.loads(Path(dev_path).read_text(encoding='utf-8'))
    return t0.prepare(source, out, prompts_value(dev))


def over_cap(spec):
    most = probe()['max_cost_usd']
    return None if spec['cost_cap_usd'] <= most else 'a cap of %.2f USD, over the %.2f USD this probe may hold' % (
        spec['cost_cap_usd'], most)


def run(a, ctx):
    cfg = probe()
    if a.what == 'prepare':
        return '%d prompts on %d arms written to %s' % (prepare(a.source, a.dev, a.out), len(cfg['arms']), Path(a.out).as_posix())
    folder = Path(a.work)
    n = len(t0.model.read(folder / 'prompts.json')['prompts'])
    if a.what == 'estimate':
        minutes, parts = estimate(n, cfg)
        return '%d minutes: %s' % (minutes, json.dumps(parts, sort_keys=True))
    if a.what == 'pack':
        _got, store = arms(cfg)
        return t0.packed(ctx, folder, a.commit, CODE, dict(t0.model.adapters(folder), **store))
    t0.model.need(getattr(a, 'same_card_as', None) == cfg['same_card_as'],
                  'the probe is held to the BEFORE launch: --same-card-as %s' % cfg['same_card_as'])
    if a.minutes is None:
        a.minutes = estimate(n, cfg)[0]
    return t0.picked(ctx, a, CODE[0], only=cfg['card'], check=over_cap)


def parser():
    ap = argparse.ArgumentParser(description='The Tier 0 development probe, from the laptop')
    p, _k, q = t0.steps(ap)
    p.add_argument('--dev', required=True)
    q.set_defaults(minutes=None)
    e = ap._subparsers._group_actions[0].add_parser('estimate')
    e.add_argument('--work', required=True)
    return ap


if __name__ == '__main__':
    sys.exit(t0.main(run=run, parser=parser))
