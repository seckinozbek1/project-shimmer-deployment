#!/usr/bin/env python3
"""The laptop's side of the general output quality run (pod_tier0.py). No step here starts a pod.

    py -3.12 -X utf8 tools/runpod_jobs/rp_tier0.py prepare --from W --out T [--split second|third|all]
                                                           [--dev-prompts FILE --dev-ids A B C]
    py -3.12 -X utf8 tools/runpod_jobs/rp_tier0.py pack    --work T --commit C
    py -3.12 -X utf8 tools/runpod_jobs/rp_tier0.py pick    --work T --workload SHA --launch-id L [--minutes N]
                                                           [--same-card-as BEFORE_LAUNCH]

prepare  takes the pinned code, pin and lock of a work folder rp_model.py prepared (W), and writes the prompts of both
         sets (tools/output_quality_set.py) beside them. The planted faults' key is never read.
         --dev-prompts FILE --dev-ids A B C (off unless asked, D-1574): puts exactly those 3 development prompts, read from FILE
         (a prompts.json of a development set, same reply form), at the head of the workload, so a smoke of `--first 3` asks
         them alone and shares the paid run's workload_sha256 (rp_launch.smoke_problem; smoke_min_replies is 3). Without the
         option the workload is byte for byte what it was.
pack     packs the commit's scripts and these inputs for the pod's door, with the adapters the pin's code checks; none is
         put on the model.
pick     reads RunPod's live stock (reads only), takes the cheapest card rp_model.py allows and writes T/L.json, kind
         "smoke" as rp_jobs.py's checks are: one run, inside the trial's ceiling, with the other cards in stock as its
         fallback. With --same-card-as (an AFTER run set against a BEFORE one, FACTORS-A): that launch's card type
         only, pinned, no fallback.

The run that follows is rp_launch.py's and is the lead's to start.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'runpod'), str(HERE.parent)]
import output_quality_set as oq  # noqa: E402
import rp_api as api  # noqa: E402
import rp_core as core  # noqa: E402
import rp_door as door  # noqa: E402
import rp_model as model  # noqa: E402
import rp_work as work  # noqa: E402

CODE = ('tools/runpod_jobs/pod_tier0.py', 'tools/runpod_jobs/tier0_ask.py', 'tools/runpod_jobs/pod_common.py',
        'tools/runpod/pod_model.py', 'tools/loop/light_remote.py', 'config/runpod_model.json')
KEPT = ('code.tar.gz', 'pin.json', 'install.lock', 'plan.json')
MINUTES = 60


DEV_HEAD = 3        # smoke_min_replies of config/runpod_limits.json: a smoke asks the first 3 and needs 3 replies


def with_dev_head(value, dev_file, dev_ids):
    """`value` with exactly DEV_HEAD named development prompts of `dev_file` put first (D-1574). A smoke of --first 3 then
    answers no locked item and, the package being one, shares the paid run's workload_sha256. Refuses anything but 3 distinct
    ids, an id not in the file, a different reply form, a development prompt that is also in the workload, or a held-out one."""
    model.need(isinstance(dev_ids, (list, tuple)) and len(dev_ids) == DEV_HEAD and len(set(dev_ids)) == DEV_HEAD,
               'the development head is exactly %d distinct prompt ids' % DEV_HEAD)
    dev = model.read(Path(dev_file))
    model.need(dev.get('form_sha256') == value.get('form_sha256'), 'the development prompts are in another reply form')
    by_id = {p['id']: p for p in dev['prompts']}
    model.need(all(i in by_id for i in dev_ids), 'a development prompt id is not in its file')
    model.need(not set(dev_ids) & {p['id'] for p in value['prompts']}, 'a development prompt id is also a workload id')
    model.need(model.light().held_out_refusal(*dev_ids) is None, 'a development prompt is held out')
    return dict(value, prompts=[by_id[i] for i in dev_ids] + list(value['prompts']))


def prepare(source, out, value=None, split=None, dev_file=None, dev_ids=None):
    """Write the run's inputs; returns the number of prompts."""
    source, out = Path(source), Path(out)
    plan = model.read(source / 'plan.json')
    model.need(work.sha((source / 'code.tar.gz').read_bytes()) == plan['code']['archive_sha256']
               and work.sha((source / 'pin.json').read_bytes()) == plan['pin_sha256'], 'not a prepared work folder')
    out.mkdir(parents=True)
    for name in KEPT:
        shutil.copyfile(source / name, out / name)
    value = value or oq.prompts_value(split)
    if dev_file is not None or dev_ids is not None:
        model.need(dev_file is not None and dev_ids is not None, 'the development head needs its file and its ids together')
        value = with_dev_head(value, dev_file, dev_ids)
    model.need(model.light().held_out_refusal(*(p['id'] for p in value['prompts'])) is None, 'one of these is held out')
    (out / 'prompts.json').write_text(json.dumps(value, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    return len(value['prompts'])


def build_spec(gpu, price, launch_id, workload, minutes, count, cfg, script=CODE[0], kind='smoke', reads_locked=None, first=None):
    """The launch spec. `kind` is smoke or paid; `reads_locked` names the allowed look (D-N) of a package that carries locked
    texts; `first` N makes the command ask only the first N prompts (a smoke, --first N) and items_expected N."""
    command = ['python3', '-u', script] + (['--first', str(first)] if first is not None else [])
    spec = dict(launch_id=launch_id, kind=kind, gpu=gpu, gpu_count=1, image=cfg['image'], disk_gb=cfg['disk_gb'],
                minutes=minutes, max_usd_per_gpu_hour=round(price * model.MARGIN, 4), cost_cap_usd=1.0,
                workload_sha256=workload, command=command,
                env={'SHIMMER_GPU': gpu, 'SHIMMER_IMAGE': cfg['image']}, min_cuda=cfg['min_cuda'], items_expected=first if first is not None else count,
                door=True, restricted=False)
    if reads_locked is not None:
        spec['reads_locked'] = reads_locked
    return spec


def run(a, ctx):
    if a.what == 'prepare':
        return '%d prompts written to %s' % (prepare(a.source, a.out, split=a.split, dev_file=a.dev_prompts, dev_ids=a.dev_ids), Path(a.out).as_posix())
    folder = Path(a.work)
    if a.what == 'pack':
        return packed(ctx, folder, a.commit, CODE, model.adapters(folder))
    return picked(ctx, a, CODE[0])


def packed(ctx, folder, commit, code, store, more=()):
    inputs = {n: str(folder / n) for n in (*KEPT, 'prompts.json', *more)}
    listing, package = work.pack(commit, code, inputs)
    return 'packed for the door: workload %s' % door.make_package(ctx, folder / 'door', listing, package, store)


def picked(ctx, a, script, only=None, check=None):
    """Writes the spec; `check(spec)`: why a capped spec may not be written, or None (rp_train.py: the package's cap)."""
    folder, cfg = Path(a.work), model.config()
    stock, named = api.real_client(ctx).stock(), same_card(ctx, getattr(a, 'same_card_as', None))
    model.need(not (only and named) or only == named, 'the card pinned here is not the card of the launch named')
    only = only or named
    gpu, price = model.cheapest(stock, cfg, only)
    value = model.read(folder / 'prompts.json')
    first = getattr(a, 'first', None)
    count = (first if first is not None else len(value['prompts'])) * value.get('asked_by', 1)
    spec = build_spec(gpu, price, a.launch_id, a.workload, a.minutes, count, cfg, script, kind=getattr(a, 'kind', None) or 'smoke',
                      reads_locked=getattr(a, 'reads_locked', None), first=first)
    spec.update({'same_card_as': a.same_card_as} if named else {} if only else model.fallback(stock, cfg, gpu))
    spec = model.capped(ctx, spec)
    why = check(spec) if check else None
    model.need(why is None, why)
    to = folder / (a.launch_id + '.json')
    to.write_text(json.dumps(spec, indent=1) + '\n', encoding='utf-8', newline='\n')
    return 'spec %s: %s at %.2f USD an hour, %d minutes, %d replies, cap %.2f USD' % (to.as_posix(), gpu, price, a.minutes,
                                                                                     count, spec['cost_cap_usd'])


def same_card(ctx, launch_id):
    """The card type of the launch an AFTER run is set against (FACTORS-A), or None."""
    if not launch_id:
        return None
    entry = core.view(ctx).get(launch_id)
    model.need(entry is not None, 'same_card_as names no launch in the ledger')
    model.need(model.launcher.started(entry), model.launcher.NEVER_STARTED)
    return entry['intent']['gpu']


def steps(ap):
    sub = ap.add_subparsers(dest='what', required=True)
    p, k, q = sub.add_parser('prepare'), sub.add_parser('pack'), sub.add_parser('pick')
    p.add_argument('--from', dest='source', required=True)
    p.add_argument('--out', required=True)
    k.add_argument('--commit', required=True)
    for x in (k, q):
        x.add_argument('--work', required=True)
    q.add_argument('--workload', required=True)
    q.add_argument('--launch-id', required=True)
    q.add_argument('--minutes', type=int, default=MINUTES)
    q.add_argument('--kind', choices=('smoke', 'paid'), default='smoke')
    q.add_argument('--reads-locked', help='the allowed look (D-N) a package that carries locked texts is launched under')
    q.add_argument('--first', type=int, help='a smoke asks only the first N prompts (--first N on the command)')
    q.add_argument('--same-card-as', help='the launch this run is compared with: its card type only, no fallback')
    return p, k, q


def parser():
    ap = argparse.ArgumentParser(description='The general output quality run, from the laptop')
    p, _k, _q = steps(ap)
    p.add_argument('--split', choices=('second', 'third', 'all'))
    p.add_argument('--dev-prompts', help='a development set\'s prompts.json: the source of the 3 head prompts')
    p.add_argument('--dev-ids', nargs=DEV_HEAD, metavar='ID', help='the 3 development prompts put first (off unless asked)')
    return ap


def main(argv=None, run=run, parser=parser):
    a = parser().parse_args(argv)
    try:
        print(run(a, core.Ctx()))
        return core.OK
    except (core.Refused, core.LedgerError, api.Unreadable) as exc:
        print('refused: %s' % exc)
    except (OSError, ValueError, KeyError) as exc:
        print('refused: %s %s' % (type(exc).__name__, exc))
    return core.REFUSED


if __name__ == '__main__':
    sys.exit(main())
