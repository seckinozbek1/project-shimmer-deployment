#!/usr/bin/env python3
"""The laptop's side of the meaning check of the writer's changes (pod_meaning.py is the pod's). No step here starts a pod.

    py -3.12 -X utf8 tools/runpod_jobs/rp_meaning.py prepare --from W --replies R.jsonl --documents D.json --out T
    py -3.12 -X utf8 tools/runpod_jobs/rp_meaning.py pack    --work T --commit C
    py -3.12 -X utf8 tools/runpod_jobs/rp_meaning.py pick    --work T --workload SHA --launch-id L [--minutes N]

prepare  writes tools/tier0_meaning.py's prompts (one per placed change) beside the pinned code of a work folder rp_model.py
         prepared (W); the prompts never hold the writer's rules, and a reply or document of the held-out sets (ids t01 to t20 and u01 to u55, the documents of documents_2.json) is refused by tools/tier0_meaning.py before any prompt is made; rp_tier0.prepare's own held-out marker check then runs as well, on ids it can read.
pack     packs the commit's scripts and these inputs for the pod's door.
pick     reads RunPod's live stock (reads only), takes the cheapest card rp_model.py allows and writes T/L.json, kind "smoke"
         as rp_jobs.py's checks are; a full run's spec is the same with its own minutes. The run is rp_launch.py's and the
         lead's to start; every run that costs money waits for the operator's yes.

After the run, its replies.jsonl goes to `py -3.12 -X utf8 tools/tier0_meaning.py filter` with the replies and documents the
prompts were made from. The smoke form is exactly `python3 -u tools/runpod_jobs/pod_meaning.py --first N`, recorded with
`rp_smoke.py --reply-form meaning`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import rp_tier0 as t0  # noqa: E402
import tier0_meaning as meaning  # noqa: E402

CODE = ('tools/runpod_jobs/pod_meaning.py', 'tools/runpod_jobs/meaning_ask.py', 'tools/runpod_jobs/jury_ask.py',
        'tools/tier0_meaning.py', 'config/tier0_meaning.json', 'config/tier0_jury.json', 'config/final_models.json',
        'config/output_quality_ogl.json', *t0.CODE)


def prompts_value(replies, documents):
    return meaning.prompts_value(meaning.replies_of(replies), meaning.documents_of(documents))


def run(a, ctx):
    if a.what == 'prepare':
        return '%d prompts written to %s' % (t0.prepare(a.source, a.out, prompts_value(a.replies, a.documents)), Path(a.out).as_posix())
    if a.what == 'pack':
        return t0.packed(ctx, Path(a.work), a.commit, CODE, {})
    return t0.picked(ctx, a, CODE[0])


def parser():
    ap = argparse.ArgumentParser(description='The meaning check, from the laptop')
    p, _k, _q = t0.steps(ap)
    p.add_argument('--replies', required=True)
    p.add_argument('--documents', required=True)
    return ap


def main(argv=None):
    return t0.main(argv, run=run, parser=parser)


if __name__ == '__main__':
    sys.exit(main())
