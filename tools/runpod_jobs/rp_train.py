#!/usr/bin/env python3
"""The laptop's side of the small training run and the second measurement (pod_train.py is the pod's). No step here
starts a pod.

    py -3.12 -X utf8 tools/runpod_jobs/rp_train.py prepare --from W --training F --out T
    py -3.12 -X utf8 tools/runpod_jobs/rp_train.py pack    --work T --commit C
    py -3.12 -X utf8 tools/runpod_jobs/rp_train.py pick    --work T --workload SHA --launch-id L --same-card-as BEFORE
                                                           [--minutes N]

F is tools/output_quality_train.py's file, checked again here against the prompts. One launch: the training, then all 95
prompts (75 held out, 20 training) through tier0_ask.py, unchanged, with the adapter: the AFTER run, the same prompts as
BEFORE. pick holds it to config/tier0_training.json's job: the card of the BEFORE launch and no other (--same-card-as
must name job.before), job.minutes unless --minutes says otherwise, and a cap (the worst case at the live price) no
higher than job.max_cost_usd, one step of the package. rp_tier0.py's steps, with other code.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_tier0 as t0  # noqa: E402
import train_ask  # noqa: E402

CODE = ('tools/runpod_jobs/pod_train.py', 'tools/runpod_jobs/train_ask.py', 'config/output_quality_ogl.json', 'config/tier0_review.json',
        *t0.CODE)


def settings():
    return t0.model.read(t0.core.ROOT / 'config' / 'tier0_training.json')


def card():
    return settings()['card']


def job():
    return settings()['job']


def over_package(spec):
    """Why a spec's cap is over the package's step, or None."""
    most = job()['max_cost_usd']
    return None if spec['cost_cap_usd'] <= most else 'a cap of %.2f USD, over the %.2f USD a launch of the package may hold' % (
        spec['cost_cap_usd'], most)


def prepare(source, training, out):
    value = t0.oq.prompts_value('all')
    train_ask.check_file(json.loads(Path(training).read_text(encoding='utf-8')), value)
    count = t0.prepare(source, out, value)
    shutil.copyfile(training, Path(out) / 'training.json')
    return count


def run(a, ctx):
    if a.what == 'prepare':
        return 'the training file and %d prompts written to %s' % (prepare(a.source, a.training, a.out), Path(a.out).as_posix())
    if a.what == 'pack':
        return t0.packed(ctx, Path(a.work), a.commit, CODE, t0.model.adapters(a.work), more=('training.json',))
    t0.model.need(getattr(a, 'same_card_as', None) == job()['before'],
                  'the AFTER run is held to the BEFORE launch: --same-card-as %s' % job()['before'])
    return t0.picked(ctx, a, CODE[0], only=card(), check=over_package)


def parser():
    ap = argparse.ArgumentParser(description='The small training run, from the laptop')
    p, _k, q = t0.steps(ap)
    p.add_argument('--training', required=True)
    q.set_defaults(minutes=job()['minutes'])
    return ap


if __name__ == '__main__':
    sys.exit(t0.main(run=run, parser=parser))
