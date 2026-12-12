#!/usr/bin/env python3
"""The pod's side of the general output quality run (rp_tier0.py is the laptop's): one model, every prompt once.

pod_entry.py starts it in the unpacked package, `python3 -u tools/runpod_jobs/pod_tier0.py`. The machine, the pinned
weights, packages and code are pod_model.py's and light_remote.py's own stages, unchanged; no pipeline and no second
arm runs. The model is called by tier0_ask.py inside the pinned environment. Standard library only here.

One SHIMMER_ITEM line per prompt, in smoke_gate.py's reply form; `replies.jsonl` holds them too. Exit 0 only when every
prompt has a reply.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'runpod'), str(HERE.parent / 'loop')]
import light_remote as lr  # noqa: E402
import pod_common  # noqa: E402
import pod_model as pm  # noqa: E402


def lay_out(package, plan, machine, volume):
    """pod_model.lay_out without the documents: this run's only input is its prompts file."""
    inp, run = package / 'input', lr.LIGHT / 'runs' / 'tier0'
    script = package / 'tools' / 'loop' / 'light_remote.py'
    lr.refuse(lr.sha_file(inp / 'pin.json') == plan['pin_sha256'], 'pin: hash differs from the plan')
    lr.refuse(lr.sha_file(script) == plan['remote_script_sha256'], 'plan: remote script hash differs')
    run.mkdir(parents=True)
    for path in (script, *(inp / n for n in ('code.tar.gz', 'pin.json', 'install.lock'))):
        shutil.copyfile(path, run / path.name)
    plan = dict(plan, machine=machine, filesystem=dict(plan['filesystem'], mount=str(volume)))
    lr.write(run / 'plan.json', plan)
    return run, plan


FILES = (('weights_sha256', 'adapter_model.safetensors'), ('config_sha256', 'adapter_config.json'))


def lay_arms(run, package, volume):
    """run/adapters/<arm>/: the two files of every arm of prompts.json that names an adapter, copied from the door's store
    and held to the SHA-256 prompts.json names (pod_probe.lay_arms' own step; a workload with no `arms` runs none)."""
    value = lr.read(Path(package) / 'input' / 'prompts.json')
    store = Path(volume) / 'light' / 'frozen'
    lr.refuse(len(value.get('arms', [])) <= 1, 'arms: this run lays out one arm, prompts.json names %d' % len(value.get('arms', [])))
    lr.refuse(not (Path(run) / 'adapters').exists(), 'arms: the run folder already holds adapters')
    for arm in value.get('arms', []):
        if arm.get('adapter') is None:
            continue
        home = Path(run) / 'adapters' / arm['name']
        home.mkdir(parents=True)
        for key, name in FILES:
            sha = arm['adapter'][key]
            lr.refuse((store / sha).is_file(), 'arms: an adapter file of %s did not come with the launch' % arm['name'])
            shutil.copyfile(store / sha, home / name)
            lr.refuse(lr.sha_file(home / name) == sha, 'arms: an adapter file of %s is not the one named' % arm['name'])
    return len(value.get('arms', []))


MIN_ASK_S = 120         # less than this left for the ask: not started (loading the weights alone takes about a minute)
TIME_UP = 124


def write_why(out, emit, text, code):
    """Every non-zero end says why: a line in run.log and why.json beside the results (RESULT.json's own `why` is only
    for what pod_entry.py itself saw)."""
    emit('why: %s' % text, flush=True)
    (Path(out) / 'why.json').write_text(json.dumps({'exit': code, 'why': text}) + '\n', encoding='utf-8')
    return code


def read_first(argv):
    """`--first N` (N at least 1), or None: only the first N prompts of the workload are asked."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--first', type=int, default=None)
    first = ap.parse_args(argv).first
    if first is not None and first < 1:
        ap.error('--first is at least 1')
    return first


def ask(run, pin, package, out, seconds, emit=print, popen=subprocess.Popen, script='tier0_ask.py', first=None):
    """tier0_ask.py (or the script named) in the pinned environment, its lines handed on; (replies, exit code)."""
    cache = lr.LIGHT / 'cache' / pin['assets']['sha256'] / 'hf_cache'
    env = lr.clean_environment(dict(pin['environment'], HF_HOME=str(cache), HF_HUB_CACHE=str(cache / 'hub'),
                                    PYTHONDONTWRITEBYTECODE='1'))
    argv = [str(lr.venv_dir(run) / 'bin/python'), '-B', str(HERE / script), '--run', str(run),
            '--prompts', str(package / 'input' / 'prompts.json'), '--out', str(out)]
    if first is not None:
        argv += ['--first', str(first)]
    import threading
    with open(out / 'ask.err.log', 'wb') as err:
        child = popen(argv, stdout=subprocess.PIPE, stderr=err, env=env, cwd=str(run / 'code'))
        fired = []
        clock = threading.Timer(max(1, seconds), lambda: (fired.append(1), child.kill()))
        clock.start()
        got = 0
        try:
            for line in child.stdout:
                if line.startswith(b'SHIMMER_ITEM '):
                    got += 1
                emit(line.decode('utf-8').rstrip('\n'), flush=True)
            code = child.wait()
            return got, (TIME_UP if fired else code)
        finally:
            clock.cancel()


def main(environ=os.environ, emit=print, script='tier0_ask.py', view=lambda pin: pin, adapters=True, more=(), argv=None):
    """`more`: [(stage name, work(run, package, volume))] run after the frozen stage (pod_probe.py: its adapters laid out).
    `argv`: the command's own arguments (default sys.argv[1:]); `--first N` asks only the first N prompts."""
    first = read_first(sys.argv[1:] if argv is None else argv)
    package, cfg = HERE.parents[1], pm.config()
    lr.LIGHT.mkdir(parents=True, exist_ok=True)
    volume, out, gpu = Path(environ['SHIMMER_VOLUME']), Path(environ['SHIMMER_OUT']), environ.get('SHIMMER_GPU', '')
    plan, pin = lr.read(package / 'input' / 'plan.json'), lr.read(package / 'input' / 'pin.json')
    pin, asked = view(pin), lr.read(package / 'input' / 'prompts.json')
    more = [*more, *([('arms', lay_arms)] if asked.get('arms') and 'arms' not in [n for n, _ in more] else [])]
    wanted = (len(asked['prompts']) if first is None else min(first, len(asked['prompts']))) * asked.get('asked_by', 1)
    if first is not None:
        (out / 'tier0_run.json').write_text(json.dumps({'first': first, 'prompts_asked': wanted}) + '\n', encoding='utf-8')
    run, plan = lay_out(package, plan, dict(instance_type=gpu, candidate=pm.candidate(cfg, gpu), provider='runpod'), volume)
    stages = lr.Stages(run)
    lock = (run / 'install.lock').read_text(encoding='utf-8')
    try:
        lr.write(run / 'machine.json', lr.machine_facts())
        stages.stage('hardware', pm.stage_hardware, cfg, gpu, lr.read(run / 'machine.json'), pm.cgroup()['limit_bytes'],
                     shutil.disk_usage(lr.LIGHT).free)
        for name, work in (('code', lambda: lr.stage_code(run, plan)),
                           *([('frozen', lambda: pm.frozen(run, plan))] if adapters else []),
                           *[(n, (lambda w=w: w(run, package, volume))) for n, w in more],
                           ('weights', lambda: pm.stage_weights(pin, lock, cfg, volume)),
                           ('env', lambda: pm.stage_env(run, pin, cfg))):
            stages.stage(name, work)
        left = pod_common.seconds_left(environ)
        if left < MIN_ASK_S:
            return write_why(out, emit, 'only %d seconds are left for the ask after the stages (the work\'s deadline, '
                             'less the %d seconds kept back); it was not started' % (max(0, left), pod_common.MARGIN_S), 2)
        got, code = ask(run, pin, package, out, left, emit, script=script, first=first)
    except lr.StageRefusal as exc:
        emit('refused: %s' % exc)
        write_why(out, emit, 'a stage refused: %s' % exc, 3)
        return 3
    finally:
        for name in ('status.json', 'machine.json', 'verify_env.log'):
            if (run / name).is_file():
                shutil.copyfile(run / name, out / name)
    if code == 0 and got == wanted:
        return 0
    return write_why(out, emit, ('the ask ran out of its time (%s) after %d of %d replies' % (code, got, wanted)) if code == TIME_UP
                     else 'the ask ended with exit code %s after %d of %d replies' % (code, got, wanted), 2)


if __name__ == '__main__':
    sys.exit(main())
