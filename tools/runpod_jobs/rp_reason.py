#!/usr/bin/env python3
"""The laptop's side of the reasons for the planted-fault training pairs (pod_reason.py is the pod's). No step here
starts a pod.

    py -3.12 -X utf8 tools/runpod_jobs/rp_reason.py prepare --from W --batch B --out T
    py -3.12 -X utf8 tools/runpod_jobs/rp_reason.py pack    --work T --commit C
    py -3.12 -X utf8 tools/runpod_jobs/rp_reason.py pick    --work T --workload SHA --launch-id L [--minutes N]
    py -3.12 -X utf8 tools/runpod_jobs/rp_reason.py dry-run --batch B --out FOLDER [--from W] [--commit C] [--launch-id L]

B is tools/output_quality_ogl.py's batch; its prompts (one a planted fault) go to the reason model of
config/output_quality_ogl.json, an open model under Apache-2.0, never Claude. rp_tier0.py's steps with other code;
`pick` takes the cheapest card in stock with no fallback and refuses a worst case over the job's max_cost_usd (D-1463:
about 2 USD). `dry-run` is everything up to a launch with no RunPod call: the prompts, the package for the door (into
FOLDER's own records), the spec at the ceiling price of config/runpod_model.json, its cap, the launch tool's form check
and the trial's ceiling, read only. The run that follows is rp_launch.py's and is the lead's to start; launches stay off
until config/runpod_limits.json says otherwise. Its replies.jsonl goes to output_quality_ogl.py assemble.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import rp_tier0 as t0  # noqa: E402
import output_quality_ogl as ogl  # noqa: E402

CODE = ('tools/runpod_jobs/pod_reason.py', 'tools/runpod_jobs/reason_ask.py', 'config/output_quality_ogl.json',
        'config/tier0_jury.json', *t0.CODE)


def job():
    return ogl.config()['job']


def within(spec, most=None):
    """The spec, when its worst case is inside the job's ceiling."""
    most = job()['max_cost_usd'] if most is None else most
    t0.model.need(spec['cost_cap_usd'] <= most, 'the worst case %.2f USD is over the %.2f USD this job may cost'
                  % (spec['cost_cap_usd'], most))
    return spec


def write_spec(folder, spec):
    to = Path(folder) / (spec['launch_id'] + '.json')
    to.write_text(json.dumps(spec, indent=1) + '\n', encoding='utf-8', newline='\n')
    return to


def picked(ctx, a):
    """The cheapest usable card in stock now, no fallback, capped at the worst case and inside the job's ceiling."""
    cfg = t0.model.config()
    gpu, price = t0.model.cheapest(t0.api.real_client(ctx).stock(), cfg)
    count = len(t0.model.read(Path(a.work) / 'prompts.json')['prompts'])
    spec = within(t0.model.capped(ctx, t0.build_spec(gpu, price, a.launch_id, a.workload, a.minutes, count, cfg, CODE[0])))
    to = write_spec(a.work, spec)
    return 'spec %s: %s at %.2f USD an hour, %d minutes, %d replies, cap %.2f USD' % (
        to.as_posix(), gpu, price, a.minutes, count, spec['cost_cap_usd'])


def dry_run(batch, out, source=None, commit='HEAD', launch_id='ogl-reason-dry', minutes=None, ctx=None):
    """Everything up to a launch and no launch, nor any RunPod call: the lines to print."""
    import output_quality_train as built
    out = Path(out)
    t0.model.need(not out.exists(), 'the output folder exists')
    value = ogl.prompts_value(batch)
    work = out / 'work'
    if source:
        t0.prepare(source, work, value)
    else:
        work.mkdir(parents=True)
        (work / 'prompts.json').write_text(json.dumps(value, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    names = [*(t0.KEPT if source else ()), 'prompts.json']
    listing, package = t0.work.pack(commit, CODE, {n: str(work / n) for n in names})
    ctx, note = (ctx, None) if ctx is not None else built.dry_ctx(out / 'records', t0.core)
    workload = t0.door.make_package(ctx, work / 'door', listing, package, {})
    mcfg, limits = t0.model.config(), t0.core.limits(ctx)
    card, price, count = next(iter(mcfg['cards'])), mcfg['pick_max_usd_per_hour'], len(value['prompts'])
    spec = t0.build_spec(card, price, launch_id, workload, minutes or job()['minutes'], count, mcfg, CODE[0])
    spec['cost_cap_usd'] = math.ceil(t0.model.launcher.worst_case(spec, limits) * 100) / 100
    form = t0.model.launcher.check_spec(spec)
    trial = t0.core.trial_problem(ctx, limits, t0.core.view(ctx), spec['cost_cap_usd'])
    within(spec)
    write_spec(work, spec)
    docs = batch['documents']
    return ['DRY RUN: nothing is launched, RunPod is not called',
            'batch: %s' % ogl.summary(batch),
            'reason model: %s at %s (%s), greedy, at most %d new tokens' % (
                value['model']['model_id'], value['model']['revision'][:12], value['model']['license'], value['decoding']['max_new_tokens']),
            'prompts: %d (one a planted fault); %d documents need no reason' % (count, sum(d['fault'] is None for d in docs)),
            'package: workload %s, %d files, %d bytes; the pinned code, pin and lock %s' % (
                workload[:12], len(json.loads(listing)['files']), len(package), 'in it' if source else 'not in it (no --from)'),
            'spec: %s, %d minutes, %d replies, at the ceiling price %.2f USD an hour (the live stock not read)'
            % (card, spec['minutes'], count, price),
            'cost cap: %.2f USD (the worst case: the pod runs to its deadline, ended one late watchman pass after); '
            'the job may cost at most %.2f USD' % (spec['cost_cap_usd'], job()['max_cost_usd']),
            "launch tool's form check: %s" % ('passed' if not form else '; '.join(form)),
            'trial ceiling (%.2f USD): %s%s' % (limits['smoke_max_usd'], trial or 'inside it', '; ' + note if note else ''),
            'launches enabled (config/runpod_limits.json): %s' % limits['launches_enabled'],
            'stopped: the reasons are the pod\'s; assemble reads its replies.jsonl']


def run(a, ctx):
    if a.what == 'prepare':
        value = ogl.prompts_value(json.loads(Path(a.batch).read_text(encoding='utf-8')))
        return '%d prompts written to %s' % (t0.prepare(a.source, a.out, value), Path(a.out).as_posix())
    if a.what == 'pack':
        return t0.packed(ctx, Path(a.work), a.commit, CODE, {})
    if a.what == 'pick':
        return picked(ctx, a)
    return '\n'.join(dry_run(json.loads(Path(a.batch).read_text(encoding='utf-8')), a.out, a.source, a.commit,
                             a.launch_id, a.minutes))


def parser():
    ap = argparse.ArgumentParser(description='The reasons for the planted-fault training pairs, from the laptop')
    p, _k, q = t0.steps(ap)
    p.add_argument('--batch', required=True)
    q.set_defaults(minutes=job()['minutes'])
    d = ap._subparsers._group_actions[0].add_parser('dry-run')
    d.add_argument('--batch', required=True)
    d.add_argument('--out', required=True)
    d.add_argument('--from', dest='source')
    d.add_argument('--commit', default='HEAD')
    d.add_argument('--launch-id', default='ogl-reason-dry')
    d.add_argument('--minutes', type=int)
    return ap


def main(argv=None):
    try:
        return t0.main(argv, run=run, parser=parser)
    except ogl.Refused as exc:
        print(exc)
        return t0.core.REFUSED


if __name__ == '__main__':
    sys.exit(main())
