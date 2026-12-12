#!/usr/bin/env python3
"""The laptop's side of the two checks (pod_gate.py, pod_install.py). No step here starts a pod.

    py -3.12 -X utf8 tools/runpod_jobs/rp_jobs.py pack --work W --commit C
    py -3.12 -X utf8 tools/runpod_jobs/rp_jobs.py pick gate|install --work W --workload SHA --launch-id L [--minutes N] [--checks N,N]
    py -3.12 -X utf8 tools/runpod_jobs/rp_jobs.py report LAUNCH_ID

pack    packs tools/runpod_jobs as committed in C for the pod's door (tools/runpod/rp_door.py); prints the workload.
pick    reads RunPod's live stock (reads only, needs the API key), takes the cheapest declared card and writes W/L.json
        for tools/runpod/rp_launch.py, with the worst case as its cap.
report  prints the fetched summary of a launch.

Each launch is of the kind "smoke": a single run of at most an hour. A "paid" run needs a smoke run of model replies
before it, which these checks do not have.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'runpod')]
import pod_common  # noqa: E402
import pod_install  # noqa: E402
import rp_api as api  # noqa: E402
import rp_core as core  # noqa: E402
import rp_door as door  # noqa: E402
import rp_model as model  # noqa: E402
import rp_work as work  # noqa: E402

CODE = ('tools/runpod_jobs/pod_common.py', 'tools/runpod_jobs/pod_gate.py', 'tools/runpod_jobs/pod_install.py',
        'tools/runpod_jobs/jobs.json')
SCRIPT = {'gate': CODE[1], 'install': CODE[2]}


def items_expected(job):
    gate = pod_common.config()['jobs']['gate']
    return gate['checks'] + gate['preparation_items'] if job == 'gate' else len(pod_install.STEPS)


def build_spec(job, gpu, price, launch_id, workload, minutes, cfg):
    return dict(launch_id=launch_id, kind='smoke', gpu=gpu, gpu_count=1, image=cfg['image'], disk_gb=cfg['disk_gb'],
                minutes=minutes, max_usd_per_gpu_hour=price, cost_cap_usd=1.0, workload_sha256=workload,
                command=['python3', '-u', SCRIPT[job]], env={'SHIMMER_GPU': gpu, 'SHIMMER_IMAGE': cfg['image']},
                min_cuda=cfg['min_cuda'], items_expected=items_expected(job), door=True, restricted=False)


def usable_cards(job, cfg):
    """The full code check computes nothing on the card, so a slow one serves it too."""
    return dict(cfg, never_picked={}) if job == 'gate' else cfg


def run(a, ctx):
    cfg = model.config()
    if a.what == 'pack':
        fix = pod_common.config()['jobs']['install'].get('fix', {})
        listing, package = work.pack(a.commit, (*CODE, *fix), {})
        return 'packed for the door: workload %s' % door.make_package(ctx, Path(a.work) / 'door', listing, package, {})
    if a.what == 'pick':
        stock = api.real_client(ctx).stock()
        gpu, price = model.cheapest(stock, usable_cards(a.job, cfg))
        minutes = a.minutes or pod_common.config()['jobs'][a.job]['minutes']
        spec = dict(build_spec(a.job, gpu, price, a.launch_id, a.workload, minutes, cfg),
                    **model.fallback(stock, usable_cards(a.job, cfg), gpu))
        if a.checks:
            spec['env']['SHIMMER_CHECKS'] = a.checks
            spec['items_expected'] = pod_common.config()['jobs']['gate']['preparation_items'] + len(a.checks.split(','))
        spec = model.capped(ctx, spec)
        to = Path(a.work) / (a.launch_id + '.json')
        to.write_text(json.dumps(spec, indent=1) + '\n', encoding='utf-8', newline='\n')
        return 'spec %s: %s at %.2f USD an hour, %d minutes, cap %.2f USD' % (to.as_posix(), gpu, price, minutes,
                                                                             spec['cost_cap_usd'])
    entry = core.view(ctx).get(a.launch_id)
    model.need(entry is not None, 'no launch of this id')
    problem = work.result_problem(ctx, a.launch_id, entry)
    text = (work.home(ctx, a.launch_id) / 'summary.txt').read_text(encoding='utf-8')
    return text + ('\nThe run itself did not end well: %s\n' % problem if problem else '')


def main(argv=None):
    ap = argparse.ArgumentParser(description='The two checks on RunPod, from the laptop')
    sub = ap.add_subparsers(dest='what', required=True)
    p, q, r = sub.add_parser('pack'), sub.add_parser('pick'), sub.add_parser('report')
    p.add_argument('--commit', required=True)
    q.add_argument('job', choices=tuple(SCRIPT))
    for x in (p, q):
        x.add_argument('--work', required=True)
    q.add_argument('--workload', required=True)
    q.add_argument('--launch-id', required=True)
    q.add_argument('--minutes', type=int)
    q.add_argument('--checks', help='gate only: these checks and no others')
    r.add_argument('launch_id')
    a = ap.parse_args(argv)
    try:
        print(run(a, core.Ctx()))
        return core.OK
    except (core.Refused, core.LedgerError, api.Unreadable) as exc:
        print('refused: %s' % exc)
    except (OSError, ValueError, KeyError) as exc:
        print('refused: %s' % type(exc).__name__)
    return core.REFUSED


if __name__ == '__main__':
    sys.exit(main())
