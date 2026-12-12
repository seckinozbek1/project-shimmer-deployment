#!/usr/bin/env python3
"""The laptop's side of the issue 309 pilot on RunPod (pod_diff.py is the pod's). No step here starts a pod.

    py -3.12 -X utf8 tools/runpod_jobs/rp_diff.py prepare --from W --out T     W: a work folder rp_model.py prepare wrote
    py -3.12 -X utf8 tools/runpod_jobs/rp_diff.py pack    --work T --commit C
    py -3.12 -X utf8 tools/runpod_jobs/rp_diff.py pick    --work T --workload SHA --launch-id L [--minutes N]

prepare puts tools/diff_check.py's own replay prompts of the 30 pilot pairs (replay_prompts: the check's questions, each proved
equal to the check's own) into T/prompts.json beside the work folder's pinned code; the replay file itself is kept as
T/replay_prompts.json for the scorer. The returned result folder holds decisions.jsonl, which tools/diff_check_pilot.py reads.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]
sys.path.insert(1, str(ROOT / 'tools'))
sys.path.insert(1, str(ROOT / 'scripts'))
import diff_check  # noqa: E402
from diff_ask import judge_juror  # noqa: E402

PAIRS = ROOT / 'benchmark' / 'dev_cases' / 'legal_change_pilot' / 'pairs.json'
CODE = ('tools/runpod_jobs/pod_diff.py', 'tools/runpod_jobs/diff_ask.py', 'tools/runpod_jobs/jury_ask.py',
        'config/tier0_jury.json', 'config/final_models.json', 'config/output_quality_ogl.json', 'config/agent_registry.json',
        'scripts/choice_decision.py')


def prompts_value(replay, config):
    """prompts.json's value from a replay prompts file: the check's questions as they are, the answers declared in
    tools/diff_check.json; refused unless the JUDGE agent's model is the one juror the pod will load."""
    judge_juror()
    rows = [{'id': p['prompt_id'], 'item': p['item_id'], 'split': 'development', 'user': p['user'], 'user_sha256': p['user_sha256'],
             'answers': [{'label': a['label'], 'surface': a['surface']} for a in config['answers']], 'max_new_tokens': 0,
             'max_new_tokens_note': 'a forward pass, nothing is written'} for p in replay['prompts']]
    return {'schema': 'output-quality-prompts-v1', 'decision': 'issue 309, D-1577', 'kind': 'diff_check_pilot',
            'replay_sha256': diff_check._sha(json.dumps(replay['prompts'], sort_keys=True)), 'prompts': rows, 'asked_by': 1}


def run(a, ctx):
    import rp_tier0 as t0
    if a.what == 'prepare':
        config = diff_check.load_config()
        out = Path(a.out)
        with tempfile.TemporaryDirectory(prefix='diff_pilot_') as td:
            replay = diff_check.replay_prompts(PAIRS, Path(td) / 'replay.json', config)
            n = t0.prepare(a.source, out, prompts_value(replay, config))
            shutil.copyfile(Path(td) / 'replay.json', out / 'replay_prompts.json')
        return '%d prompts written to %s' % (n, out.as_posix())
    if a.what == 'pack':
        return t0.packed(ctx, Path(a.work), a.commit, CODE + t0.CODE, {})
    return t0.picked(ctx, a, CODE[0])


def parser():
    ap = argparse.ArgumentParser(description='The issue 309 pilot, from the laptop')
    import rp_tier0
    rp_tier0.steps(ap)
    return ap


if __name__ == '__main__':
    import rp_tier0 as t0
    sys.exit(t0.main(run=run, parser=parser))
