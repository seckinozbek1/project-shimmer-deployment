#!/usr/bin/env python3
"""The model work of a RunPod pod: a light run (tools/loop/light_remote.py) with RunPod's machine under it.
pod_entry.py starts it in the unpacked package:

    python3 -u tools/runpod/pod_model.py run [--items ID,ID]    the documents, both arms each
    python3 -u tools/runpod/pod_model.py fetch                  only fills the volume's store of weights (optional)

The stages, the checks and the two arms are light_remote.py's own. What differs from Lambda, and nothing else:

  hardware  the card, its memory, the container's own RAM limit and the free disk, against config/runpod_model.json,
            before anything large is fetched; the Lambda pin's machine figures are not used
  weights   the models from the public hub at the pinned revisions and the packages from the public indexes, onto the
            container's disk (or copied from the volume's store when `fetch` filled it). Every file is held to the
            pin's SHA-256 twice, as on Lambda
  env       a venv of this image's Python, which must be the pin's version, from the pin's lock with hashes; then the
            pin's check of every installed file
  vllm      only with config/runpod_model.json `vllm.on` (off as shipped, #264): a second venv from the vLLM lock, and the
            switch in both arms' environment; each arm's process starts its own server on its first routed call and
            the server ends with it
  results   each document's evidence goes to the volume as it ends. One `SHIMMER_ITEM` line per reply of the bare
            model (its number is fixed); `ok` says that reply and both arms of its document were good

Exit 0 only when every document passed both arms. Standard library only.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import http.client
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'loop'))
import light_remote as lr  # noqa: E402

TRIES = 8
CGROUP = Path('/sys/fs/cgroup')
TORCH_INDEX = 'https://download.pytorch.org/whl/cu121'


def config():
    return engine(lr.read(HERE.parents[1] / 'config' / 'runpod_model.json'))


def engine(cfg):
    """The configuration of the engine the one switch names: unchanged while vllm.on is false."""
    vllm = cfg.get('vllm') or {'on': False}
    lr.refuse(type(vllm['on']) is bool, 'vllm: the switch is true or false')
    if not vllm['on']:
        return cfg
    lr.refuse(re.fullmatch('D-[0-9]{3,}', str(vllm['producer_decision'])) is not None,
              'vllm: on names the recorded decision (D-NNN) that puts the producer on vLLM')
    return dict(cfg, disk_gb=vllm['disk_gb'], min_cuda=vllm['min_cuda'])


def vllm_on(cfg):
    return bool(cfg.get('vllm', {}).get('on'))


# ---- the machine ------------------------------------------------------------------------------------------

def cgroup(root=None):
    """The container's own memory figures: psutil and /proc/meminfo show the whole host's. None where not readable."""
    root, out = Path(root or CGROUP), {}

    def number(*names):
        for name in names:
            try:
                return int((root / name).read_text().split()[0])
            except (OSError, ValueError, IndexError):
                pass
        return None

    def field(name, keys):
        try:
            rows = dict(x.split()[:2] for x in (root / name).read_text().splitlines() if len(x.split()) >= 2)
            return next(int(rows[k]) for k in keys if k in rows)
        except (OSError, ValueError, StopIteration):
            return None
    out['limit_bytes'] = number('memory.max', 'memory/memory.limit_in_bytes')
    if out['limit_bytes'] is not None and out['limit_bytes'] > 1 << 60:
        out['limit_bytes'] = None
    out['with_file_cache_peak_bytes'] = number('memory.peak', 'memory/memory.max_usage_in_bytes')
    anon = field('memory.stat', ('anon',))
    out['own_bytes'] = anon if anon is not None else field('memory/memory.stat', ('total_rss', 'rss'))
    out['oom_kills'] = field('memory.events', ('oom_kill',))
    return out


class RamWatch(threading.Thread):
    """Samples the container's memory every 2 seconds; keeps the largest figure seen."""

    def __init__(self, read=cgroup):
        super().__init__(daemon=True)
        self.read, self.samples, self.own_peak = read, 0, None

    def sample(self):
        own = self.read()['own_bytes']
        if own is not None:
            self.samples += 1
            self.own_peak = max(own, self.own_peak or 0)

    def run(self):
        while True:
            self.sample()
            time.sleep(2)

    def figures(self):
        now = self.read()
        now.pop('own_bytes')
        return dict(now, own_peak_bytes=self.own_peak, samples=self.samples)


def holds_word(word, name):
    """The sealed runner's own whole-word match (gpu_matches): 'A10' never admits an 'A100'."""
    return re.search(r'(?<![A-Za-z0-9])' + re.escape(word) + r'(?![0-9])', name) is not None


def candidate(cfg, gpu):
    """The card's entry in the form the runner's hardware admission reads."""
    lr.refuse(gpu in cfg['cards'], 'hardware: this card is not declared in config/runpod_model.json')
    return dict(cfg['floors'], type=gpu, gpu_token=cfg['cards'][gpu], gpu_count=1)


def stage_hardware(cfg, gpu, facts, limit, free):
    want = candidate(cfg, gpu)
    rows = [r.split(',') for r in (facts.get('nvidia_smi') or '').splitlines() if r.strip()]
    lr.refuse(len(rows) == 1, 'hardware: not exactly one GPU')
    lr.refuse(holds_word(want['gpu_token'], rows[0][0]), 'hardware: another card than the spec names')
    memory = int(rows[0][2].split()[0]) * 2 ** 20
    lr.refuse(memory >= want['run_gpu_total_bytes'], 'hardware: too little card memory')
    lr.refuse(limit is None or limit >= want['min_ram_bytes'], 'hardware: too little container RAM')
    lr.refuse(facts.get('mem_total_kib', 0) * 1024 >= want['min_ram_bytes'], 'hardware: too little host RAM')
    lr.refuse(free >= (cfg['disk_gb'] - 10) * 10 ** 9, 'hardware: too little free disk')


# ---- weights and packages ---------------------------------------------------------------------------------

def public_open(url, start):
    """A public download, no account. Sends nothing but the address and where to start."""
    headers = {'User-Agent': 'pod-tools/1'}
    if start:
        headers['Range'] = 'bytes=%d-' % start
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60)


def right(path, want):
    return path.is_file() and path.stat().st_size == want['bytes'] and lr.sha_file(path) == want['sha256']


def download(url, path, want, opener=public_open, sleep=time.sleep):
    """One file, of the pinned size and SHA-256 or not at all; a broken download goes on where it stopped."""
    if right(path, want):
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + '.part')
    for n in range(TRIES):
        have = part.stat().st_size if part.exists() else 0
        try:
            with opener(url, have) as r, open(part, 'ab' if have and r.status == 206 else 'wb') as f:
                for piece in iter(lambda: r.read(lr.BLOCK), b''):
                    f.write(piece)
        except (OSError, http.client.HTTPException):
            sleep(5 * (n + 1))
        size = part.stat().st_size if part.exists() else 0
        if size == want['bytes'] and right(part, want):
            os.replace(part, path)
            return
        if size >= want['bytes']:
            part.unlink()
    raise lr.StageRefusal('weights: %s could not be fetched whole' % path.name)


def wanted(pin, cfg):
    """The pin's archive members, without the one wheel no public index has."""
    return {n: v for n, v in pin['assets']['members'].items() if n != cfg['built_on_pod']['wheel']}


def hub_files(pin, cfg):
    """[(url, path under the store, {bytes, sha256})] of every model file."""
    out = []
    for m in pin['models']:
        base = 'hf_cache/hub/models--%s' % m['model_id'].replace('/', '--')
        for name, v in m['files'].items():
            revision = cfg['hub_revisions'].get(m['model_id'] + '/' + name, m['revision'])
            out.append(('https://huggingface.co/%s/resolve/%s/%s' % (m['model_id'], revision, urllib.parse.quote(name)),
                        '%s/snapshots/%s/%s' % (base, m['revision'], name), v))
    return out


def public_lock(text, cfg):
    """The pin's lock without the package built on the pod."""
    return ''.join(x + '\n' for x in text.splitlines() if not x.startswith(cfg['built_on_pod']['requirement'] + '=='))


def fetch_store(store, pin, lock, cfg, opener=public_open, call=subprocess.run):
    """Fill `store` with the pin's files. Every one is checked again by parallel_check afterwards."""
    for m in pin['models']:
        ref = store / ('hf_cache/hub/models--%s/refs/main' % m['model_id'].replace('/', '--'))
        ref.parent.mkdir(parents=True, exist_ok=True)
        ref.write_bytes(m['revision'].encode('ascii'))
    files = sorted(hub_files(pin, cfg), key=lambda f: -f[2]['bytes'])
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for done in [pool.submit(download, url, store / name, v, opener) for url, name, v in files]:
            done.result()
    listed = store.with_name(store.name + '.lock')
    listed.write_text(public_lock(lock, cfg), encoding='utf-8')
    r = call([sys.executable, '-m', 'pip', '--disable-pip-version-check', 'download', '--no-cache-dir', '--no-deps',
              '--only-binary=:all:', '--require-hashes', '--extra-index-url', TORCH_INDEX, '-d', str(store / 'wheels'),
              '-r', str(listed)], capture_output=True)
    lr.refuse(r.returncode == 0, 'weights: the pinned packages could not be fetched')
    name_by_hash(store, wanted(pin, cfg))


def name_by_hash(store, members):
    """Give each fetched package the pin's spelling of its name. Two indexes spell one file differently (Jinja2 and
    jinja2); the SHA-256 alone says which file it is."""
    want = {v['sha256']: n for n, v in members.items() if n.startswith('wheels/')}
    for f in sorted((store / 'wheels').iterdir()):
        name = want.get(lr.sha_file(f))
        if name and f.name != name.split('/', 1)[1]:
            os.replace(f, store / name)


def stage_weights(pin, lock, cfg, volume, fetch=fetch_store):
    """The pin's files in the one place light_remote.py reads them; every byte hashed against the pin."""
    cache, stored = lr.LIGHT / 'cache' / pin['assets']['sha256'], volume / 'store' / pin['assets']['sha256']
    cache.parent.mkdir(parents=True, exist_ok=True)
    if (stored.parent / (stored.name + '.FETCHED')).is_file():
        shutil.copytree(stored, cache, dirs_exist_ok=True)
    else:
        fetch(cache, pin, lock, cfg)
    lr.parallel_check(cache, wanted(pin, cfg), 'weights')


def stage_env(run, pin, cfg, call=subprocess.run, opener=public_open):
    lr.refuse(lr.sha_file(run / 'install.lock') == pin['install_lock_sha256'], 'env: install lock hash differs from the pin')
    lr.refuse(platform.python_version() == pin['python_version'], 'env: this image\'s Python is not the pin\'s')
    venv, extra = lr.venv_dir(run), cfg['built_on_pod']
    venv.parent.mkdir(parents=True, exist_ok=True)
    lock, source = venv.parent / 'public.lock', venv.parent / extra['url'].rsplit('/', 1)[1]
    lock.write_text(public_lock((run / 'install.lock').read_text(encoding='utf-8'), cfg), encoding='utf-8')
    download(extra['url'], source, extra, opener)
    python, wheels = str(venv / 'bin/python'), str(lr.LIGHT / 'cache' / pin['assets']['sha256'] / 'wheels')
    pip = [python, '-m', 'pip', '--disable-pip-version-check']
    for argv in ([sys.executable, '-m', 'venv', str(venv)],
                 [*pip, 'install', '--no-cache-dir', '--no-index', '--find-links', wheels, '--require-hashes', '-r', str(lock)],
                 [*pip, 'install', '--no-cache-dir', '--no-index', '--no-deps', '--no-build-isolation', str(source)],
                 [*pip, 'check'],
                 [python, '-B', str(run / 'light_remote.py'), 'verify-env', '--run', str(run)]):
        r = call(argv, capture_output=True, env=lr.clean_environment({}))
        with open(run / 'verify_env.log', 'ab') as f:
            f.write(r.stdout[-20000:] + r.stderr[-20000:])
        lr.refuse(r.returncode == 0, 'env: %s failed (see verify_env.log)' % (
            'the check against the pin' if 'verify-env' in argv else 'building the pinned environment'))


VLLM_PASSES = ('neg-advisor', 'negotiation')


def one_engine(run, plan):
    """Whether the bare-model arm of every document runs on vLLM too: no comparison of two engines (FACTORS-A)."""
    for doc in plan['items']['list']:
        try:
            schema = str(lr.read(run / 'items' / doc['id'] / 'replay_prompts.json').get('schema'))
        except (OSError, ValueError, AttributeError):
            return False
        if not schema.startswith(VLLM_PASSES):
            return False
    return True


def stage_vllm(package, plan, cfg, run, call=subprocess.run):
    """The vLLM environment and the switch the arms run under: {name: value}. Refused before any document when the
    packaged code is older than the switch (its bare model would run on transformers unseen) or the build fails."""
    vllm, lock = cfg['vllm'], package / cfg['vllm']['lock']
    lr.refuse({'scripts/vllm_bare.py', 'config/vllm_sites.json'} <= set(plan['code']['files']),
              'vllm: the packaged code is older than the switch')
    lr.refuse(one_engine(run, plan), 'vllm: the bare-model arm stays on transformers (config/vllm_sites.json), so the two '
                                     'arms would run on two engines')
    lr.refuse(lock.is_file() and lr.sha_file(lock) == vllm['lock_sha256'], 'vllm: the lock is not the declared one')
    venv = lr.LIGHT / 'env_vllm' / vllm['lock_sha256'][:16] / 'venv'
    venv.parent.mkdir(parents=True, exist_ok=True)
    python = str(venv / 'bin/python')
    for argv in ([sys.executable, '-m', 'venv', str(venv)],
                 [python, '-m', 'pip', '--disable-pip-version-check', 'install', '--no-cache-dir', '--no-deps',
                  '--only-binary=:all:', '--require-hashes', '-r', str(lock)],
                 [python, '-c', 'import torch, vllm; assert torch.cuda.is_available()']):
        lr.refuse(call(argv, capture_output=True, env=lr.clean_environment({})).returncode == 0,
                  'vllm: building the second environment failed')
    sites = lr.read(HERE.parents[1] / 'config' / 'vllm_sites.json')
    return {'SHIMMER_VLLM_AGENTS': ','.join([*sites['agents'], 'BARE_MODEL']), 'SHIMMER_VLLM_PYTHON': python,
            'SHIMMER_VLLM_JOB': json.dumps(dict(vllm['job'], producer_decision=vllm['producer_decision']), sort_keys=True)}


# ---- the documents ----------------------------------------------------------------------------------------

def replies(evidence, doc):
    """Every reply the bare model was asked for, in order, as the smoke gate reads one. One that is missing is not ok.
    The order and number come from the document's plan, so a lost reply cannot lower the count."""
    out = []
    for check in doc['b1']['checkpoints']:
        folder = evidence / 'B1' / 'b1' / check['name']
        try:
            rows = lr.read(folder / 'replay_measurement.json')['rows']
        except (OSError, ValueError, KeyError):
            rows = []
        kept = {}
        for path in folder.rglob('model_replies/*.json'):
            try:
                kept[lr.read(path)['call_id']] = lr.read(path)
            except (OSError, ValueError, KeyError):
                pass
        for n in range(doc['b1']['replay']['prompt_count']):
            row = rows[n] if n < len(rows) else {}
            got = kept.get(row.get('call_id'), {})
            out.append(dict(text=(got.get('reply') or {}).get('text'), ok=got.get('backend_ok') is True and not row.get('failure'),
                            **{k: row.get(k) for k in ('output_tokens', 'max_new_tokens', 'length_reached_allowance')}))
    return out


def report(run, out, doc, rows, emit=print):
    """One document's evidence to the volume, then its lines. Returns whether both arms were good."""
    evidence = run / 'evidence' / doc['id']
    target = out / 'evidence' / (doc['id'] + '.tar.gz')
    target.parent.mkdir(exist_ok=True)
    with tarfile.open(target, 'w:gz') as tar:
        if evidence.is_dir():
            tar.add(evidence, arcname=doc['id'])
        for log in (run / 'work' / doc['id']).glob('*/exec.std*.log'):      # an arm that never began leaves only these
            tar.add(log, arcname='%s/work/%s/%s' % (doc['id'], log.parent.name, log.name))
    good = len(rows) == 2 and all(r['integrity_passed'] is True and r['exit_code'] == 0 for r in rows)
    with open(out / 'arms.jsonl', 'a', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(dict(r, reply_records=len(list((evidence / r['arm']).rglob('model_replies/*.json'))))) + '\n')
    seconds = {r['arm']: r['seconds'] for r in rows}
    for n, reply in enumerate(replies(evidence, doc), 1):
        emit('SHIMMER_ITEM ' + json.dumps(dict(reply, ok=reply['ok'] and good, id='%s.%d' % (doc['id'], n), item=doc['id'],
                                               arm='B1', both_arms_good=good, seconds=seconds)), flush=True)
    return good


def all_good(goods, docs):
    return len(goods) == len(docs) and all(goods)


def chosen(plan, ids):
    docs = [d for d in plan['items']['list'] if not ids or d['id'] in ids]
    lr.refuse(len(docs) == len(ids or docs), 'items: an id that is not in the package')
    return docs


def lay_out(package, plan, machine, volume):
    """The run folder light_remote.py expects, with this machine in the plan it reads. The package's own plan keeps
    its hashes: the pin, the remote script, the code and the items are checked against it first."""
    inp, run = package / 'input', lr.LIGHT / 'runs' / plan['run_id']
    script = package / 'tools' / 'loop' / 'light_remote.py'
    lr.refuse(lr.sha_file(inp / 'pin.json') == plan['pin_sha256'], 'pin: hash differs from the plan')
    lr.refuse(lr.sha_file(script) == plan['remote_script_sha256'], 'plan: remote script hash differs')
    run.mkdir(parents=True)
    for path in (script, *(inp / n for n in ('code.tar.gz', 'items.tar.gz', 'pin.json', 'install.lock'))):
        shutil.copyfile(path, run / path.name)
    plan = dict(plan, machine=machine, filesystem=dict(plan['filesystem'], mount=str(volume)))
    lr.write(run / 'plan.json', plan)
    return run, plan


def command_run(package, environ, ids, cfg, emit=print):
    volume, out, gpu = Path(environ['SHIMMER_VOLUME']), Path(environ['SHIMMER_OUT']), environ.get('SHIMMER_GPU', '')
    plan, pin = lr.read(package / 'input' / 'plan.json'), lr.read(package / 'input' / 'pin.json')
    docs, watch = chosen(plan, ids), RamWatch()
    run, plan = lay_out(package, plan, dict(instance_type=gpu, candidate=candidate(cfg, gpu), provider='runpod'), volume)
    stages, goods = lr.Stages(run), []
    lock = (run / 'install.lock').read_text(encoding='utf-8')

    def leave():
        for name in ('status.json', 'machine.json', 'verify_env.log'):
            if (run / name).is_file():
                shutil.copyfile(run / name, out / name)
        lr.write(out / 'ram.json', watch.figures())
    try:
        lr.write(run / 'machine.json', lr.machine_facts())
        stages.stage('hardware', stage_hardware, cfg, gpu, lr.read(run / 'machine.json'), cgroup()['limit_bytes'],
                     shutil.disk_usage(lr.LIGHT).free)
        for name, work in (('code', lambda: lr.stage_code(run, plan)), ('items', lambda: lr.stage_items(run, plan)),
                           ('frozen', lambda: frozen(run, plan)),
                           ('weights', lambda: stage_weights(pin, lock, cfg, volume)),
                           ('env', lambda: stage_env(run, pin, cfg))):
            stages.stage(name, work)
            leave()
        if vllm_on(cfg):
            switch = stages.stage('vllm', stage_vllm, package, plan, cfg, run)
            pin = dict(pin, environment=dict(pin['environment'], **switch))
        watch.start()
        where = lr.provenance(run, plan, pin, stages.rows)
        where['machine'].update(image=environ.get('SHIMMER_IMAGE'), provider='runpod')
        lr.write(out / 'provenance.json', dict(where, runpod_model_config_sha256=lr.sha_bytes(lr.canonical(cfg)),
                                               package_plan_sha256=lr.sha_file(package / 'input' / 'plan.json'),
                                               ran=[d['id'] for d in docs]))
        for doc in docs:
            (run / 'run_results.json').unlink(missing_ok=True)
            stages.stage('run ' + doc['id'], lr.stage_run, run, dict(plan, items=dict(plan['items'], list=[doc])), pin)
            goods.append(report(run, out, doc, lr.read(run / 'run_results.json'), emit))
            leave()
    except lr.StageRefusal as exc:
        emit('refused: %s' % exc)
        return 3
    finally:
        leave()
    return 0 if all_good(goods, docs) else 2


def frozen(run, plan):
    """The tuned adapters, sent beside the package; never unpacked from an archive here."""
    store = Path(plan['filesystem']['mount']) / 'light' / 'frozen'
    lr.refuse(all((store / d).is_file() for d in lr.frozen_files(run).values()),
              'frozen: the tuned adapters did not come with the launch (rp_model.py pack; for a volume, adapters)')
    lr.stage_frozen(run, plan)


def command_fetch(package, environ, cfg, fetch=fetch_store, emit=print):
    pin = lr.read(package / 'input' / 'pin.json')
    store = Path(environ['SHIMMER_VOLUME']) / 'store' / pin['assets']['sha256']
    try:
        fetch(store, pin, (package / 'input' / 'install.lock').read_text(encoding='utf-8'), cfg)
        lr.parallel_check(store, wanted(pin, cfg), 'weights')
    except lr.StageRefusal as exc:
        emit('refused: %s' % exc)
        return 3
    (store.parent / (store.name + '.FETCHED')).write_text('whole\n')
    emit('SHIMMER_ITEM ' + json.dumps({'ok': True, 'files': len(wanted(pin, cfg))}), flush=True)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description='The model work of a RunPod pod')
    ap.add_argument('what', choices=('run', 'fetch'))
    ap.add_argument('--items', default='')
    a = ap.parse_args(argv)
    package, cfg = HERE.parents[1], config()
    lr.LIGHT.mkdir(parents=True, exist_ok=True)
    if a.what == 'fetch':
        return command_fetch(package, os.environ, cfg)
    return command_run(package, os.environ, [x for x in a.items.split(',') if x], cfg)


if __name__ == '__main__':
    sys.exit(main())
