#!/usr/bin/env python3
"""The laptop's side of the jury over saved replies (pod_jury.py is the pod's). No step here starts a pod.

    py -3.12 -X utf8 tools/runpod_jobs/rp_jury.py prepare --from W --before REPLIES.jsonl [--after REPLIES.jsonl] --out T
    py -3.12 -X utf8 tools/runpod_jobs/rp_jury.py pack    --work T --commit C
    py -3.12 -X utf8 tools/runpod_jobs/rp_jury.py pick    --work T --workload SHA --launch-id L [--minutes N]

Only replies to held-out documents are put to the jury. With --before alone: the five questions on each reply. With --after too:
the five on the AFTER replies, and the two runs side by side in both orders. rp_tier0.py's steps, with other code.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_tier0 as t0  # noqa: E402
import output_quality_jury as jury  # noqa: E402
from jury_ask import jurors as seated_jurors  # noqa: E402

CODE = ('tools/runpod_jobs/pod_jury.py', 'tools/runpod_jobs/jury_ask.py', 'config/tier0_jury.json', 'config/final_models.json',
        'config/output_quality_ogl.json', *t0.CODE)


def prompts_value(before, after=None):
    rows = jury.prompts(after or before) + jury.controls(after or before) + (jury.pair_prompts(before, after) if after else [])
    jurors = seated_jurors(t0.core.ROOT)
    return {'schema': 'output-quality-jury-prompts-v1', 'system': jury.form()['system'], 'prompts': rows, 'asked_by': len(jurors)}


def run(a, ctx):
    if a.what == 'prepare':
        sides = [jury.replies_of(p) if p else None for p in (a.before, a.after)]
        return '%d prompts written to %s' % (t0.prepare(a.source, a.out, prompts_value(*sides)), Path(a.out).as_posix())
    if a.what == 'pack':
        return t0.packed(ctx, Path(a.work), a.commit, CODE, {})
    return t0.picked(ctx, a, CODE[0])


def parser():
    ap = argparse.ArgumentParser(description='The jury, from the laptop')
    p, _k, _q = t0.steps(ap)
    p.add_argument('--before', required=True)
    p.add_argument('--after')
    return ap


if __name__ == '__main__':
    sys.exit(t0.main(run=run, parser=parser))
