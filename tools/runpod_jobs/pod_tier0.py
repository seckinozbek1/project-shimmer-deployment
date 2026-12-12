#!/usr/bin/env python3
"""The pod's side of the general output quality run (rp_tier0.py is the laptop's): one model, every prompt once.

pod_entry.py starts it in the unpacked package, `python3 -u tools/runpod_jobs/pod_tier0.py`. The machine, the pinned
weights, packages and code are pod_model.py's and light_remote.py's own stages, unchanged; no pipeline and no second
arm runs. The model is called by tier0_ask.py inside the pinned environment. Standard library only here.

One SHIMMER_ITEM line per prompt, in smoke_gate.py's reply form; `replies.jsonl` holds them too. Exit 0 only when every
prompt has a reply.
"""
from __future__ import annotations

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


def ask(run, pin, package, out, seconds, emit=print, popen=subprocess.Popen, script='tier0_ask.py'):
    """tier0_ask.py (or the script named) in the pinned environment, its lines handed on; (replies, exit code)."""
    cache = lr.LIGHT / 'cache' / pin['assets']['sha256'] / 'hf_cache'
    env = lr.clean_environment(dict(pin['environment'], HF_HOME=str(cache), HF_HUB_CACHE=str(cache / 'hub'),
                                    PYTHONDONTWRITEBYTECODE='1'))
    argv = [str(lr.venv_dir(run) / 'bin/python'), '-B', str(HERE / script), '--run', str(run),
            '--prompts', str(package / 'input' / 'prompts.json'), '--out', str(out)]
    import threading
    with open(out / 'ask.err.log', 'wb') as err:
        child = popen(argv, stdout=subprocess.PIPE, stderr=err, env=env, cwd=str(run / 'code'))
        clock = threading.Timer(max(1, seconds), child.kill)
        clock.start()
        got = 0
        try:
            for line in child.stdout:
                if line.startswith(b'SHIMMER_ITEM '):
                    got += 1
                emit(line.decode('utf-8').rstrip('\n'), flush=True)
            return got, child.wait()
        finally:
            clock.cancel()


def main(environ=os.environ, emit=print, script='tier0_ask.py', view=lambda pin: pin, adapters=True, more=()):
    """`more`: [(stage name, work(run, package, volume))] run after the frozen stage (pod_probe.py: its adapters laid out)."""
    package, cfg = HERE.parents[1], pm.config()
    lr.LIGHT.mkdir(parents=True, exist_ok=True)
    volume, out, gpu = Path(environ['SHIMMER_VOLUME']), Path(environ['SHIMMER_OUT']), environ.get('SHIMMER_GPU', '')
    plan, pin = lr.read(package / 'input' / 'plan.json'), lr.read(package / 'input' / 'pin.json')
    pin, asked = view(pin), lr.read(package / 'input' / 'prompts.json')
    wanted = len(asked['prompts']) * asked.get('asked_by', 1)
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
        got, code = ask(run, pin, package, out, pod_common.seconds_left(environ), emit, script=script)
    except lr.StageRefusal as exc:
        emit('refused: %s' % exc)
        return 3
    finally:
        for name in ('status.json', 'machine.json', 'verify_env.log'):
            if (run / name).is_file():
                shutil.copyfile(run / name, out / name)
    return 0 if code == 0 and got == wanted else 2


if __name__ == '__main__':
    sys.exit(main())
