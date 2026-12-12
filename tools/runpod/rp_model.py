#!/usr/bin/env python3
"""The laptop's side of a model run on RunPod (the pod's side is pod_model.py). No step here starts a pod.

    py -3.12 -X utf8 tools/runpod/rp_model.py prepare  --from RUN [--from RUN ...] --out W
    py -3.12 -X utf8 tools/runpod/rp_model.py pack     --work W --commit C
    py -3.12 -X utf8 tools/runpod/rp_model.py pick     --work W --workload SHA --launch-id L --kind smoke|paid
                     --minutes N [--items ID,ID] [--smoke-launch L]
    py -3.12 -X utf8 tools/runpod/rp_model.py adapters --work W --volume ID --data-center DC [--execute]
    py -3.12 -X utf8 tools/runpod/rp_model.py spec     --work W --workload SHA --launch-id L --kind smoke|paid|fetch
                     --gpu ID --price P --minutes N --volume ID --data-center DC [--items ID,ID] [--smoke-launch L]
    py -3.12 -X utf8 tools/runpod/rp_model.py compare  --from RUN [--from RUN ...] --launch L

prepare   takes recorded light runs (their run folders, of one commit, pin and arms) and writes the package's inputs
          to W: the same code and item bytes, the same pin and install lock, one plan. Development items only.
          It prints the next command.
pack      the route without a volume (the trial's): packs the commit's code, these inputs and the tuned adapters for
          the pod's door; prints the workload's SHA-256.
pick      reads RunPod's live stock (reads only, needs the API key), takes the cheapest card that can run this and
          costs at most pick_max_usd_per_hour, and writes the spec for it, with the door, and the other usable cards
          in stock as its fallback (rp_launch.py). For a paid run: only the card type its smoke launch ran on, and
          no fallback.
adapters  puts the tuned adapters (about 140 MB, too large for a package, not in git) on the volume, by SHA-256.
spec      writes W/L.json for rp_launch.py, with its cost cap (the worst case), and W/L.docs.json for rp_smoke.py.
          Without --volume it is a door spec. --price is the catalogue's; the spec allows 3 percent more. Refuses,
          as rp_launch.py does, when all launches and this one together pass the owner's ceiling for the trial.
compare   the same arm, the same documents, on both machines: how many answers are the same, and how long each took.
          Counts and times only, never a score. D-389: an arm run here is never set against another arm run there.
"""
from __future__ import annotations

import argparse
import io
import json
import math
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_core as core  # noqa: E402
import rp_api as api  # noqa: E402
import rp_door as door  # noqa: E402
import rp_launch as launcher  # noqa: E402
import rp_s3 as s3  # noqa: E402
import rp_work as work  # noqa: E402
import pod_model as pod  # noqa: E402

CODE = ('tools/runpod/pod_model.py', 'tools/loop/light_remote.py', 'config/runpod_model.json')
FILES = ('code.tar.gz', 'items.tar.gz', 'plan.json', 'pin.json', 'install.lock')
MOUNT = '/workspace'
MARGIN = launcher.PRICE_MARGIN     # over the catalogue price: RunPod ends up a rounding apart, and a dearer pod is ended at once


def light():
    """tools/loop/light_run.py: its held-out markers, its plan and its archive writer (nothing is launched by it)."""
    return core.Ctx._loop_module('light_run')


def config():
    try:
        return pod.engine(json.loads((core.ROOT / 'config' / 'runpod_model.json').read_text(encoding='utf-8')))
    except pod.lr.StageRefusal as exc:
        raise core.Refused(str(exc)) from None


def code():
    """The files a package carries beside the run's own; with the vLLM switch on, its lock and its list too."""
    cfg = config()
    return CODE + ((cfg['vllm']['lock'], 'config/vllm_sites.json') if pod.vllm_on(cfg) else ())


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def need(ok, why):
    if not ok:
        raise core.Refused(why)


# ---- prepare ----------------------------------------------------------------------------------------------

def members(data):
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
        return {m.name: tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}


def recorded(folder):
    """(plan, {name: bytes}) of one recorded light run, held to its plan's own hashes."""
    folder = Path(folder)
    plan, data = read(folder / 'plan.json'), {n: (folder / n).read_bytes() for n in FILES if n != 'plan.json'}
    need(plan['schema'] == 'light-run-plan-v1', 'not a light run\'s plan')
    for name, sha in (('code.tar.gz', plan['code']['archive_sha256']), ('items.tar.gz', plan['items']['archive_sha256']),
                      ('pin.json', plan['pin_sha256'])):
        need(work.sha(data[name]) == sha, '%s is not the one the run\'s plan names' % name)
    need(work.sha(data['install.lock']) == json.loads(data['pin.json'])['install_lock_sha256'],
         'the install lock is not the pin\'s')
    return plan, data


def may_travel(rows, payload):
    """Development items only: none of light_run's held-out marks, no answer key, no closed folder."""
    return light().held_out_refusal(*(r['id'] for r in rows), *payload) is None and all(map(work.allowed_source, payload))


def work_folder(folder):
    """The folder's plan, its items held to it and tested again: a work folder may not have come from prepare."""
    folder = Path(folder)
    plan, items = read(folder / 'plan.json'), (folder / 'items.tar.gz').read_bytes()
    need(work.sha(items) == plan['items']['archive_sha256'], 'the items are not the ones the plan names')
    need(may_travel(plan['items']['list'], members(items)), 'development items only: one of these is held out')
    return plan


def prepare(folders, out):
    """Write the package's inputs from the recorded runs; returns the document ids."""
    runs = [recorded(f) for f in folders]
    first, data = runs[0]
    for plan, files in runs[1:]:
        need(all(files[n] == data[n] for n in ('code.tar.gz', 'pin.json', 'install.lock'))
             and all(plan[k] == first[k] for k in ('commit', 'arms', 'b1_passes')), 'the runs are not of one commit, pin and arms')
    rows = [r for plan, _ in runs for r in plan['items']['list']]
    payload = {n: d for _, files in runs for n, d in members(files['items.tar.gz']).items()}
    need(len({r['id'] for r in rows}) == len(rows), 'a document is in two of the runs')
    need(first['arms'] == ['B3', 'B1'] and all(r['b1'] for r in rows), 'the runs are not of both arms')
    need(may_travel(rows, payload), 'development items only: one of these is held out')
    lr, archive = light(), None
    need(lr.sha_file(lr.REMOTE_SCRIPT) == first['remote_script_sha256'],
         'tools/loop/light_remote.py has changed since the recorded run')
    archive = lr.deterministic_tar(payload)
    plan = dict(first, run_id='runpod-' + work.sha(archive)[:12], machine=None,
                items=dict(first['items'], list=rows, list_sha256=lr.sha_bytes(lr.canonical(rows)),
                           archive_sha256=work.sha(archive)),
                filesystem=dict(name='runpod network volume', mount=None, region=None))
    out = Path(out)
    out.mkdir(parents=True)
    for name in ('code.tar.gz', 'pin.json', 'install.lock'):
        (out / name).write_bytes(data[name])
    (out / 'items.tar.gz').write_bytes(archive)
    (out / 'plan.json').write_text(json.dumps(plan, sort_keys=True, indent=1) + '\n', encoding='utf-8', newline='\n')
    return [r['id'] for r in rows]


def send_command(out):
    return ' '.join(['py -3.12 -X utf8 tools/runpod/rp_work.py send --commit HEAD', *('--path ' + p for p in code()),
                     *('--input %s=%s' % (n, (Path(out) / n).as_posix()) for n in FILES),
                     '--volume VOLUME --data-center DC --restricted --execute'])


# ---- the adapters -----------------------------------------------------------------------------------------

def adapters(work_folder):
    """{SHA-256: file} of the tuned adapter files the packaged code names, each read and checked."""
    spec = json.loads(members((Path(work_folder) / 'code.tar.gz').read_bytes())['config/final_models.json'])
    out = {}
    for role in ('producer', 'auditor'):
        for e in spec[role]['files'].values():
            path = core.ROOT / e['path']
            if not path.is_file():      # a worktree: the files are in the main checkout only
                path = core.Ctx._loop_module('shared_paths').main_checkout(start=core.HERE) / e['path']
            need(work.allowed_source(e['path']) and path.is_file(), 'an adapter file is not on this laptop')
            out[e['sha256']] = path
    return out


def put_adapters(ctx, make_s3, volume, center, files):
    """Upload each under its SHA-256, where light_remote.py's frozen stage looks; one file in memory at a time."""
    need(work.declared(ctx, volume), 'the volume is not declared in config/runpod_limits.json')
    need(center in s3.CENTERS, 'not a data center with the S3 API')
    client = make_s3(ctx, volume, center)
    for sha, path in sorted(files.items()):
        data = path.read_bytes()
        need(work.sha(data) == sha, 'an adapter file is not the one the code names')
        at = 'light/frozen/' + sha
        try:
            if work.same_back(client, at, data):
                continue
        except s3.Missing:
            pass
        client.put(at, data)
        need(work.same_back(client, at, data), 'an upload does not read back the same')
    return len(files)


# ---- the launch spec --------------------------------------------------------------------------------------

def replies_of(docs):
    return sum(d['b1']['replay']['prompt_count'] * len(d['b1']['checkpoints']) for d in docs)


def build_spec(plan, cfg, launch_id, kind, gpu, price, minutes, volume, center, workload, items=(), smoke=None):
    need(gpu in cfg['cards'] or kind == 'fetch', 'this card cannot run the pinned packages, or is not declared '
                                                 '(config/runpod_model.json)')
    docs = [d for d in plan['items']['list'] if not items or d['id'] in items]
    need(len(docs) == len(items or docs), 'an item that is not in the package')
    command = ['python3', '-u', CODE[0]] + (['fetch'] if kind == 'fetch' else ['run'] + (
        ['--items', ','.join(items)] if items else []))
    spec = dict(launch_id=launch_id, kind='paid' if kind == 'paid' else 'smoke', gpu=gpu, gpu_count=1, image=cfg['image'],
                disk_gb=cfg['disk_gb'], minutes=minutes, max_usd_per_gpu_hour=round(price * MARGIN, 4), workload_sha256=workload,
                command=command, env={'SHIMMER_GPU': gpu, 'SHIMMER_IMAGE': cfg['image']}, min_cuda=cfg['min_cuda'],
                items_expected=1 if kind == 'fetch' else replies_of(docs), cost_cap_usd=1.0)
    if volume:
        spec.update(network_volume={'volumeId': volume, 'path': MOUNT}, data_center=center, restricted=True)
    else:
        need(kind != 'fetch', 'fetch fills a volume, and this run has none')
        spec.update(door=True, restricted=False)       # development items only: work_folder saw to that
    if smoke:
        spec['smoke_launch_id'] = smoke
    return spec, [d['id'] for d in docs]


def cheapest(stock, cfg, only=None):
    """(card, USD per hour): the cheapest usable one in stock, or only this one; the config's order settles a tie."""
    fit = [(stock[g], n, g) for n, g in enumerate(cfg['cards']) if g in stock and usable(g, stock[g], cfg)
           and only in (None, g)]
    need(fit, 'no usable card%s is in stock now at %.2f USD an hour or less; try again later' % (
        '' if only is None else ' of the smoke\'s type', cfg['pick_max_usd_per_hour']))
    return min(fit)[2], min(fit)[0]


def fallback(stock, cfg, chosen):
    """{'fallback': ...} for a spec, or {}: the other usable cards in stock, in cheapest's order, at most
    rp_launch.FALLBACK_MAX, under the same ceiling (pick_max_usd_per_hour with the margin). rp_launch.py tries them
    only when RunPod refuses the create for want of the chosen card. Never for a run held to one card type."""
    rest = sorted((stock[g], n, g) for n, g in enumerate(cfg['cards'])
                  if g in stock and g != chosen and usable(g, stock[g], cfg))
    gpus = [g for _, _, g in rest][:launcher.FALLBACK_MAX]
    return {'fallback': {'gpus': gpus, 'max_usd_per_gpu_hour': round(cfg['pick_max_usd_per_hour'] * MARGIN, 4)}} \
        if gpus else {}


def usable(gpu, price, cfg):
    return gpu not in cfg['never_picked'] and price <= cfg['pick_max_usd_per_hour']


def smoke_card(ctx, kind, smoke):
    """The card a paid run is held to."""
    if kind != 'paid':
        return None
    entry = core.view(ctx).get(smoke)
    need(entry is not None, 'a paid run names its smoke launch')
    return entry['intent']['gpu']


def capped(ctx, spec):
    """The spec with the worst case as its cap, inside the trial's ceiling."""
    cfg = core.limits(ctx)
    spec = dict(spec, cost_cap_usd=math.ceil(launcher.worst_case(spec, cfg) * 100) / 100)
    bad = launcher.check_spec(spec)
    need(not bad, '; '.join(bad))
    why = core.trial_problem(ctx, cfg, core.view(ctx), spec['cost_cap_usd'])
    need(why is None, why)
    return spec


# ---- compare ----------------------------------------------------------------------------------------------

def label_of(text):
    """The answer in one bare-model reply, or None."""
    try:
        return json.loads(text[text.index('{'):text.rindex('}') + 1]).get('label')
    except (ValueError, AttributeError):
        return None


def calls(files):
    """{arm: {(agent, SHA-256 of what was asked): [(reply's SHA-256, reply), ...]}} of one document's evidence."""
    out = {'B3': {}, 'B1': {}}
    for name, data in sorted(files.items()):
        parts = name.split('/')
        if 'model_replies' in parts and name.endswith('.json'):
            row = json.loads(data)
            text = (row.get('reply') or {}).get('text') or ''
            out[next(a for a in out if a in parts)].setdefault(
                (row['agent'], (row.get('payload') or {}).get('sha256')), []).append((work.sha(text.encode('utf-8')), text))
    return out


def tally(here, there):
    """Counts over two machines' calls of one arm."""
    out = dict(calls_here=sum(map(len, here.values())), calls_there=sum(map(len, there.values())), same_question=0,
               same_reply=0, same_label=0)
    for key in set(here) & set(there):
        for (sha_a, text_a), (sha_b, text_b) in zip(here[key], there[key]):
            out['same_question'] += 1
            out['same_reply'] += sha_a == sha_b
            out['same_label'] += label_of(text_a) is not None and label_of(text_a) == label_of(text_b)
    return out


def folder_files(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob('model_replies/*.json')}


def compare(folders, home):
    """{arm: counts and seconds} over the documents the launch at `home` ran."""
    there = {r['id']: Path(f) for f in folders for r in read(Path(f) / 'plan.json')['items']['list']}
    slow = {(r['item'], r['arm']): r['seconds'] for f in folders for r in read(Path(f) / 'results' / 'run_results.json')}
    quick = [json.loads(x) for x in (home / 'arms.jsonl').read_text(encoding='utf-8').splitlines()]
    out = {a: dict(seconds_here=0.0, seconds_there=0.0, documents=0) for a in ('B3', 'B1')}
    for row in quick:
        arm = out[row['arm']]
        arm['documents'] += 1
        arm['seconds_here'] += row['seconds']
        arm['seconds_there'] += slow[row['item'], row['arm']]
    for doc in sorted({r['item'] for r in quick}):
        ours = calls(members((home / 'evidence' / (doc + '.tar.gz')).read_bytes()))
        theirs = calls(folder_files(there[doc] / 'results' / 'evidence' / doc))
        for a in out:
            for k, n in tally(ours[a], theirs[a]).items():
                out[a][k] = out[a].get(k, 0) + n
    return out


def compare_lines(got, ram):
    lines = ['Not a score. Each arm against itself on the other machine; arms are never compared across machines (D-389).']
    for a, g in got.items():
        lines.append('%s: %d document(s), %.0f s here, %.0f s on Lambda (%.2f times); %d calls here, %d there; asked the '
                     'same: %d; of those the same reply: %d%s' % (
                         a, g['documents'], g['seconds_here'], g['seconds_there'],
                         g['seconds_here'] / g['seconds_there'] if g['seconds_there'] else 0, g['calls_here'],
                         g['calls_there'], g['same_question'], g['same_reply'],
                         ', the same label: %d' % g['same_label'] if a == 'B1' else ''))
    if isinstance(ram.get('own_peak_bytes'), int):
        lines.append('RAM: the container\'s own peak %.1f GB, its limit %s' % (
            ram['own_peak_bytes'] / 1e9, '%.1f GB' % (ram['limit_bytes'] / 1e9) if ram.get('limit_bytes') else 'not set'))
    else:
        lines.append('RAM: the container gave no figure')
    return lines


# ---- the command line -------------------------------------------------------------------------------------

def run(a, ctx):
    if a.what == 'prepare':
        ids = prepare(a.source, a.out)
        return ('%d document(s) packed: %s\nnext, without a volume: rp_model.py pack --work %s --commit HEAD\nor, for a '
                'volume: %s' % (len(ids), ','.join(ids), Path(a.out).as_posix(), send_command(a.out)))
    if a.what == 'pack':
        work_folder(a.work)
        listing, package = work.pack(a.commit, code(), {n: str(Path(a.work) / n) for n in FILES})
        return 'packed for the door: workload %s' % door.make_package(ctx, Path(a.work) / 'door', listing, package,
                                                                      adapters(a.work))
    if a.what == 'adapters':
        files = adapters(a.work)
        if not a.execute:
            return 'dry run, RunPod not contacted: %d file(s), %.0f MB' % (
                len(files), sum(p.stat().st_size for p in files.values()) / 1e6)
        return '%d adapter file(s) on the volume' % put_adapters(ctx, s3.real_client, a.volume, a.data_center, files)
    if a.what in ('spec', 'pick'):
        more = {}
        if a.what == 'pick':
            stock, only = api.real_client(ctx).stock(), smoke_card(ctx, a.kind, a.smoke_launch)
            a.gpu, a.price = cheapest(stock, config(), only)
            a.volume = a.data_center = None
            more = fallback(stock, config(), a.gpu) if only is None else {}
        spec, docs = build_spec(work_folder(a.work), config(), a.launch_id, a.kind, a.gpu, a.price, a.minutes,
                                a.volume, a.data_center, a.workload, [x for x in a.items.split(',') if x], a.smoke_launch)
        spec.update(more)
        spec = capped(ctx, spec)
        for name, value in ((a.launch_id + '.json', spec), (a.launch_id + '.docs.json', docs)):
            (Path(a.work) / name).write_text(json.dumps(value, indent=1) + '\n', encoding='utf-8', newline='\n')
        return 'spec %s: %s at %.2f USD an hour, %d document(s), %d item record(s), cap %.2f USD' % (
            (Path(a.work) / (a.launch_id + '.json')).as_posix(), a.gpu, a.price, len(docs), spec['items_expected'],
            spec['cost_cap_usd'])
    entry = core.view(ctx).get(a.launch)
    need(entry is not None and work.result_problem(ctx, a.launch, entry) is None, 'the launch has no fetched, good result')
    home = work.home(ctx, a.launch)
    return '\n'.join(compare_lines(compare(a.source, home), read(home / 'ram.json')))


def main(argv=None):
    ap = argparse.ArgumentParser(description='The laptop\'s side of a model run on RunPod')
    sub = ap.add_subparsers(dest='what', required=True)
    p = sub.add_parser('prepare')
    p.add_argument('--out', required=True)
    c = sub.add_parser('compare')
    c.add_argument('--launch', required=True)
    for x in (p, c):
        x.add_argument('--from', dest='source', action='append', required=True)
    k = sub.add_parser('pack')
    k.add_argument('--commit', required=True)
    d, s, q = sub.add_parser('adapters'), sub.add_parser('spec'), sub.add_parser('pick')
    d.add_argument('--execute', action='store_true')
    for x in (k, d, s, q):
        x.add_argument('--work', required=True)
    for x in (d, s):
        for name in ('--volume', '--data-center'):
            x.add_argument(name, required=x is d)
    for x in (s, q):
        for name in ('--launch-id', '--workload'):
            x.add_argument(name, required=True)
        x.add_argument('--kind', choices=('smoke', 'paid', 'fetch') if x is s else ('smoke', 'paid'), required=True)
        x.add_argument('--minutes', type=int, required=True)
        x.add_argument('--items', default='')
        x.add_argument('--smoke-launch')
    s.add_argument('--gpu', required=True)
    s.add_argument('--price', type=float, required=True)
    a = ap.parse_args(argv)
    try:
        print(run(a, core.Ctx()))
        return core.OK
    except (core.Refused, core.LedgerError, work.api.Unreadable) as exc:
        print('refused: %s' % exc)
    except (OSError, ValueError, KeyError) as exc:
        print('refused: %s' % type(exc).__name__)
    return core.REFUSED


if __name__ == '__main__':
    sys.exit(main())
