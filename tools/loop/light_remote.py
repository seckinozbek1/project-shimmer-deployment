"""Instance side of the light run path (rule 8 of docs/loop/RULES_20261201.md, issue #345).

Runs on the rented machine only, never on the laptop. tools/loop/light_run.py sends this file, the
plan, the pin, the install lock and two small archives (the commit's runtime files and the
development items) into one run folder, then starts `all` detached and polls `status.json`.

Stages, each refusing when a hash differs from the plan or the pin (`StageRefusal`):
  code     the code archive's SHA-256, then every member against the plan's per-file SHA-256;
  items    the items archive's SHA-256, then every member against the item list;
  weights  the sealed asset archive on the persistent file system (`<mount>/assets-<sha>.tar`) is
           unpacked once per machine into a local cache, then EVERY member (models and wheels) is
           hashed against the pin on every run, in parallel; the exact file set is held too;
  frozen   the frozen adapters (config/final_models.json of the commit) from a content-addressed
           store on the file system (`<mount>/light/frozen/<sha256>`), filled once from a stored
           project archive and held to the commit's digests;
  env      one venv per install lock, built once per machine from the pinned wheels with
           `--require-hashes`, then the runner's own `installed_runtime` check against the pin's
           packages and runtime file hashes on every run;
  run      each item, each arm, in its own project copy and evidence folder, through
           `light_remote.py exec` in the venv: the sealed runner's environment rules, model mode,
           `final_models.admit_ordinary`, network denial, then the pipeline (B3) or the runner's
           own `execute_b1` (B1), assessed by the runner's own `assess`;
  pack     provenance.json and the evidence into results.tar.gz, its SHA-256 printed last.
`exec` and `verify-env` run in the venv; every other stage is standard library only.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import time

LIGHT = Path('/home/ubuntu/light')
BLOCK = 8 * 1024 * 1024
HASH_WORKERS = 16


class StageRefusal(RuntimeError):
    """A one-line refusal naming the stage and the file, never a file's content."""


def refuse(condition, message):
    if not condition:
        raise StageRefusal(message)


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(BLOCK), b''):
            h.update(block)
    return h.hexdigest()


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=1) + '\n', encoding='utf-8')


def safe_member(name):
    parts = name.split('/')
    return bool(name) and not name.startswith('/') and '\\' not in name and all(p not in ('', '.', '..') for p in parts)


# ---- pure checks (fixture-tested in light_run_checks.py) -----------------------------------

def check_files(root, expected, stage, exact=True):
    """Every expected file present, a regular file and of its SHA-256; with `exact`, nothing else."""
    root = Path(root)
    for name, digest in sorted(expected.items()):
        refuse(safe_member(name), '%s: unsafe member name' % stage)
        path = root / name
        refuse(path.is_file() and not path.is_symlink(), '%s: missing file %s' % (stage, name))
        refuse(sha_file(path) == digest, '%s: hash differs for %s' % (stage, name))
    if exact:
        found = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() or p.is_symlink()}
        extra = sorted(found - set(expected))
        refuse(not extra, '%s: unexpected file %s' % (stage, extra[0] if extra else ''))


def parallel_check(root, members, stage, workers=HASH_WORKERS):
    """check_files over {name: {sha256, bytes}} with many readers: sizes first (cheap), then digests."""
    root = Path(root)
    for name, entry in members.items():
        refuse(safe_member(name), '%s: unsafe member name' % stage)
        path = root / name
        refuse(path.is_file() and not path.is_symlink(), '%s: missing file %s' % (stage, name))
        refuse(path.stat().st_size == entry['bytes'], '%s: size differs for %s' % (stage, name))
    names = sorted(members, key=lambda n: -members[n]['bytes'])
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for name, digest in zip(names, pool.map(lambda n: sha_file(root / n), names)):
            refuse(digest == members[name]['sha256'], '%s: hash differs for %s' % (stage, name))
    found = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() or p.is_symlink()}
    extra = sorted(found - set(members))
    refuse(not extra, '%s: unexpected file %s' % (stage, extra[0] if extra else ''))


def extract_checked(archive, destination, expected, stage):
    """A tar.gz whose member set is exactly `expected` (no links, no traversal), each member held to its
    SHA-256 before it is written."""
    destination = Path(destination)
    refuse(not destination.exists(), '%s: destination exists' % stage)
    with tarfile.open(archive, 'r:gz') as tar:
        members = tar.getmembers()
        names = [m.name for m in members]
        refuse(len(names) == len(set(names)) and set(names) == set(expected), '%s: archive member set differs' % stage)
        for m in members:
            refuse(m.isfile() and safe_member(m.name), '%s: unsafe archive member' % stage)
            data = tar.extractfile(m).read()
            refuse(sha_bytes(data) == expected[m.name], '%s: hash differs for %s' % (stage, m.name))
            path = destination / m.name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)


class Stages:
    """Stage timings and the status the laptop polls."""

    def __init__(self, run):
        self.run = Path(run)
        self.rows = []
        self.current = None

    def status(self, **extra):
        write(self.run / 'status.json', dict(stage=self.current, epoch=time.time(), stages=self.rows, **extra))

    def stage(self, name, fn, *args, **kwargs):
        self.current = name
        self.status()
        begin = time.time()
        try:
            value = fn(*args, **kwargs)
        except BaseException as exc:
            self.rows.append(dict(stage=name, seconds=round(time.time() - begin, 2), ok=False,
                                  error_type=type(exc).__name__,
                                  refusal=str(exc) if isinstance(exc, StageRefusal) else None))
            self.status()
            raise
        self.rows.append(dict(stage=name, seconds=round(time.time() - begin, 2), ok=True))
        self.status()
        return value


# ---- stages ----------------------------------------------------------------------------------

def stage_code(run, plan):
    refuse(sha_file(run / 'code.tar.gz') == plan['code']['archive_sha256'], 'code: archive hash differs from the plan')
    extract_checked(run / 'code.tar.gz', run / 'code', plan['code']['files'], 'code')
    return dict(files=len(plan['code']['files']))


def stage_items(run, plan):
    refuse(sha_file(run / 'items.tar.gz') == plan['items']['archive_sha256'], 'items: archive hash differs from the plan')
    refuse(sha_bytes(canonical(plan['items']['list'])) == plan['items']['list_sha256'], 'items: item list hash differs')
    expected = {}
    for item in plan['items']['list']:
        for name, digest in item['files'].items():
            expected[item['id'] + '/' + name] = digest
    extract_checked(run / 'items.tar.gz', run / 'items', expected, 'items')
    return dict(items=len(plan['items']['list']))


def stage_weights(run, plan, pin):
    """The asset archive's members on local disk, unpacked once per machine from the persistent file
    system, every member hashed against the pin on every run."""
    digest = pin['assets']['sha256']
    cache = LIGHT / 'cache' / digest
    unpacked = False
    if not (cache / 'UNPACKED.json').is_file():
        archive = Path(plan['filesystem']['mount']) / ('assets-' + digest + '.tar')
        refuse(archive.is_file(), 'weights: the asset archive is not on the persistent file system')
        refuse(archive.stat().st_size == pin['assets']['bytes'], 'weights: asset archive size differs from the pin')
        partial = LIGHT / 'cache' / (digest + '.partial')
        if partial.exists():
            subprocess.run(['chmod', '-R', 'u+w', str(partial)], check=False)
            shutil.rmtree(partial)
        partial.mkdir(parents=True)
        # Measured: a whole-file copy off the file system then a local unpack (about 31 s and 19 s on the sealed
        # runs) beats unpacking straight off the file system (about 75 MB/s in the light smoke of 1 Dec).
        # The local copy is a temporary file on the rented machine's own disk, removed once unpacked.
        local = LIGHT / 'cache' / (digest + '.tar.partial')
        r = subprocess.run(['cp', '--', str(archive), str(local)], capture_output=True)
        refuse(r.returncode == 0 and local.stat().st_size == pin['assets']['bytes'], 'weights: copying the asset archive failed')
        r = subprocess.run(['tar', '-xf', str(local), '-C', str(partial)], capture_output=True)
        local.unlink()
        refuse(r.returncode == 0, 'weights: unpacking the asset archive failed')
        if cache.exists():
            subprocess.run(['chmod', '-R', 'u+w', str(cache)], check=False)
            shutil.rmtree(cache)
        partial.rename(cache)
        unpacked = True
    marker = cache / 'UNPACKED.json'
    if marker.exists():
        marker.unlink()
    begin = time.time()
    parallel_check(cache, pin['assets']['members'], 'weights')
    hashed = time.time() - begin
    write(marker, dict(assets_sha256=digest, epoch=time.time()))
    # Read-only from here: no run writes into the pinned cache.
    subprocess.run(['chmod', '-R', 'a-w', str(cache / 'hf_cache'), str(cache / 'wheels')], check=False)
    return dict(unpacked_now=unpacked, members=len(pin['assets']['members']), hash_seconds=round(hashed, 1),
                bytes=sum(e['bytes'] for e in pin['assets']['members'].values()))


def frozen_files(run):
    spec = read(run / 'code' / 'config' / 'final_models.json')
    out = {}
    for role in ('producer', 'auditor'):
        for entry in spec[role]['files'].values():
            out[entry['path']] = entry['sha256']
    return out


def stage_frozen(run, plan):
    """The frozen adapter files the commit's config/final_models.json names, from the content-addressed
    store on the persistent file system, filled once from a stored project archive."""
    wanted = frozen_files(run)
    store = Path(plan['filesystem']['mount']) / 'light' / 'frozen'
    missing = {p: d for p, d in wanted.items() if not (store / d).is_file()}
    filled = 0
    if missing:
        archive = Path(plan['filesystem']['mount']) / 'projects' / plan['frozen_source']['store_name']
        refuse(archive.is_file(), 'frozen: the stored project archive is not on the persistent file system')
        temp = LIGHT / 'frozen_tmp'
        if temp.exists():
            shutil.rmtree(temp)
        temp.mkdir(parents=True)
        r = subprocess.run(['tar', '-xzf', str(archive), '-C', str(temp), *sorted(missing)], capture_output=True)
        refuse(r.returncode == 0, 'frozen: extracting the frozen files from the stored project failed')
        store.mkdir(parents=True, exist_ok=True)
        for path, digest in missing.items():
            refuse(sha_file(temp / path) == digest, 'frozen: hash differs for %s' % path)
            partial = store / (digest + '.partial')
            shutil.copyfile(temp / path, partial)
            os.replace(partial, store / digest)
            filled += 1
        shutil.rmtree(temp)
    for path, digest in wanted.items():
        refuse(sha_file(store / digest) == digest, 'frozen: stored file hash differs for %s' % path)
        target = run / 'code' / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(store / digest, target)
    return dict(files=len(wanted), filled_now=filled)


def venv_dir(run):
    return LIGHT / 'env' / sha_file(run / 'install.lock')[:16] / 'venv'


def stage_env(run, plan, pin):
    refuse(sha_file(run / 'install.lock') == pin['install_lock_sha256'], 'env: install lock hash differs from the pin')
    r = subprocess.run(['/usr/bin/python3.12', '-I', '-S', '-c', 'import sys;print("%d.%d.%d" % sys.version_info[:3])'],
                       capture_output=True, text=True)
    refuse(r.returncode == 0 and r.stdout.strip() == pin['python_version'], 'env: system Python differs from the pin')
    venv = venv_dir(run)
    built = False
    if not (venv.parent / 'BUILT.json').is_file():
        if venv.parent.exists():
            shutil.rmtree(venv.parent)
        venv.parent.mkdir(parents=True)
        cache = LIGHT / 'cache' / pin['assets']['sha256']
        for argv in (['/usr/bin/python3.12', '-m', 'venv', str(venv)],
                     [str(venv / 'bin/python'), '-m', 'pip', '--disable-pip-version-check', 'install', '--no-index',
                      '--find-links', str(cache / 'wheels'), '--require-hashes', '-r', str(run / 'install.lock')],
                     [str(venv / 'bin/python'), '-m', 'pip', 'check']):
            r = subprocess.run(argv, capture_output=True)
            (run / 'env_build.log').open('ab').write(r.stdout[-20000:] + r.stderr[-20000:])
            refuse(r.returncode == 0, 'env: building the pinned environment failed')
        write(venv.parent / 'BUILT.json', dict(install_lock_sha256=pin['install_lock_sha256'], epoch=time.time()))
        built = True
    r = subprocess.run([str(venv / 'bin/python'), '-B', str(run / 'light_remote.py'), 'verify-env', '--run', str(run)],
                       capture_output=True, text=True, env=clean_environment({}))
    (run / 'verify_env.log').write_text(r.stdout[-20000:] + r.stderr[-20000:], encoding='utf-8')
    refuse(r.returncode == 0, 'env: the installed runtime differs from the pin (see verify_env.log)')
    facts = read(run / 'machine.json')
    return dict(built_now=built, venv=str(venv), **{k: facts.get(k) for k in ('torch', 'cuda')})


def clean_environment(extra):
    """The sealed runner's rule: nothing SHIMMER_, HF_, TRANSFORMERS_ or credential-named is inherited."""
    keep = {k: v for k, v in os.environ.items()
            if not k.startswith(('SHIMMER_', 'HF_', 'TRANSFORMERS_')) and not k.endswith(('API_KEY', 'TOKEN', 'SECRET', 'PASSWORD'))}
    keep.update(extra)
    return keep


def machine_facts():
    facts = dict(python=platform.python_version(), kernel=platform.release())
    r = subprocess.run(['nvidia-smi', '--query-gpu=name,driver_version,memory.total', '--format=csv,noheader'],
                       capture_output=True, text=True)
    facts['nvidia_smi'] = r.stdout.strip() if r.returncode == 0 else None
    try:
        facts['cpu_count'] = os.cpu_count()
        with open('/proc/meminfo') as stream:
            facts['mem_total_kib'] = int(stream.readline().split()[1])
    except OSError:
        pass
    return facts


def item_project(run, plan, item, arm):
    """A fresh project copy for one item and arm: the commit's files, the frozen files, the workload."""
    folder = run / 'work' / item['id'] / arm
    refuse(not folder.exists(), 'run: the work folder exists already')
    folder.mkdir(parents=True)
    shutil.copytree(run / 'code', folder / 'project', symlinks=False)
    source = run / 'items' / item['id']
    for name in item['files']:
        if name.startswith('input/'):
            target = folder / 'project' / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, target)
    return folder


def stage_run(run, plan, pin):
    venv = venv_dir(run)
    results = []
    for item in plan['items']['list']:
        if (run / 'STOP').exists():
            # The laptop's run deadline: no new item starts; what is done is packed and returned.
            break
        for arm in plan['arms']:
            folder = item_project(run, plan, item, arm)
            evidence = run / 'evidence' / item['id'] / arm
            evidence.parent.mkdir(parents=True, exist_ok=True)
            env = clean_environment(dict(pin['environment'], HF_HOME=str(LIGHT / 'cache' / pin['assets']['sha256'] / 'hf_cache'),
                                         HF_HUB_CACHE=str(LIGHT / 'cache' / pin['assets']['sha256'] / 'hf_cache/hub'),
                                         PYTHONDONTWRITEBYTECODE='1'))
            begin = time.time()
            argv = [str(venv / 'bin/python'), '-B', str(run / 'light_remote.py'), 'exec', '--run', str(run),
                    '--item', item['id'], '--arm', arm, '--folder', str(folder), '--evidence', str(evidence)]
            with open(folder / 'exec.stdout.log', 'wb') as out, open(folder / 'exec.stderr.log', 'wb') as err:
                try:
                    code = subprocess.run(argv, stdout=out, stderr=err, env=env, cwd=str(folder / 'project'),
                                          timeout=plan['item_timeout_seconds']).returncode
                except subprocess.TimeoutExpired:
                    code = 124
            for name in ('exec.stdout.log', 'exec.stderr.log'):
                if evidence.exists():
                    shutil.copyfile(folder / name, evidence / name)
            result = read(evidence / 'result.json') if (evidence / 'result.json').is_file() else None
            row = dict(item=item['id'], arm=arm, exit_code=code, seconds=round(time.time() - begin, 1),
                       integrity_passed=(result or {}).get('execution_integrity_passed'),
                       reasons=(result or {}).get('reasons'))
            results.append(row)
            write(run / 'run_results.json', results)
            shutil.rmtree(folder / 'project', ignore_errors=True)
    return dict(entries=len(results), passed=sum(1 for r in results if r['integrity_passed']))


def provenance(run, plan, pin, stages):
    machine = read(run / 'machine.json') if (run / 'machine.json').is_file() else {}
    code = plan['code']['files']
    prompt_files = {n: d for n, d in code.items()
                    if ('prompt' in n.rsplit('/', 1)[-1] or n.startswith('scripts/prompts/'))}
    templates = {}
    for model in pin['models']:
        for name in ('tokenizer_config.json', 'chat_template.jinja', 'chat_template.json'):
            if name in model['files']:
                templates[model['model_id'] + '/' + name] = model['files'][name]['sha256']
    return dict(
        schema='light-run-provenance-v1', run_id=plan['run_id'], kind='development',
        commit=plan['commit'], code_archive_sha256=plan['code']['archive_sha256'],
        code_files_sha256=sha_bytes(canonical(code)), code_file_count=len(code),
        remote_script_sha256=sha_file(run / 'light_remote.py'), plan_sha256=sha_file(run / 'plan.json'),
        pin_sha256=sha_file(run / 'pin.json'), pin_source=pin['source'],
        assets_sha256=pin['assets']['sha256'],
        models=[dict(model_id=m['model_id'], revision=m['revision'],
                     files={k: v['sha256'] for k, v in m['files'].items()}) for m in pin['models']],
        frozen_files=frozen_files(run) if (run / 'code' / 'config' / 'final_models.json').is_file() else None,
        install_lock_sha256=pin['install_lock_sha256'], packages=pin['packages'],
        environment=pin['environment'], argv=pin['argv'], topology=pin['topology'],
        decoding_policy={k: v['sha256'] for k, v in pin['decoding_policy'].items()},
        prompt_files=prompt_files, chat_templates=templates,
        items=dict(set=plan['items']['set'], list_sha256=plan['items']['list_sha256'], source=plan['items'].get('source'),
                   ids=[i['id'] for i in plan['items']['list']],
                   replay_prompts={i['id']: i['files'].get('replay_prompts.json') for i in plan['items']['list']}),
        arms=plan['arms'], b1_passes=plan['b1_passes'],
        machine=dict(machine, instance_type=plan['machine'].get('instance_type'), region=plan['machine'].get('region'),
                     hourly_rate=plan['machine'].get('hourly_rate'), image=pin['image']),
        stages=stages, written_epoch=time.time())


def pack(run):
    names = ['provenance.json', 'status.json', 'run_results.json', 'machine.json', 'verify_env.log']
    with tarfile.open(run / 'results.tar.gz', 'w:gz') as tar:
        for name in names:
            if (run / name).is_file():
                tar.add(run / name, arcname=name, recursive=False)
        if (run / 'evidence').is_dir():
            tar.add(run / 'evidence', arcname='evidence')
    return sha_file(run / 'results.tar.gz')


def command_all(run):
    run = Path(run)
    plan = read(run / 'plan.json')
    pin = read(run / 'pin.json')
    stages = Stages(run)
    code = 0
    try:
        refuse(sha_file(run / 'pin.json') == plan['pin_sha256'], 'pin: hash differs from the plan')
        refuse(sha_file(run / 'light_remote.py') == plan['remote_script_sha256'], 'plan: remote script hash differs')
        write(run / 'machine.json', machine_facts())
        stages.stage('code', stage_code, run, plan)
        stages.stage('items', stage_items, run, plan)
        stages.stage('weights', stage_weights, run, plan, pin)
        stages.stage('frozen', stage_frozen, run, plan)
        stages.stage('env', stage_env, run, plan, pin)
        stages.stage('run', stage_run, run, plan, pin)
    except BaseException as exc:
        code = 3 if isinstance(exc, StageRefusal) else 1
    write(run / 'provenance.json', provenance(run, plan, pin, stages.rows))
    stages.current = 'pack'
    stages.status(exit_code=code)
    digest = pack(run)
    (run / 'DONE').write_text(json.dumps(dict(exit_code=code, results_sha256=digest)) + '\n', encoding='utf-8')
    return code


# ---- inside the venv ------------------------------------------------------------------------

def command_verify_env(run):
    run = Path(run)
    pin = read(run / 'pin.json')
    sys.path[:0] = [str(run / 'code' / 'scripts'), str(run / 'code' / 'tools')]
    import ordinary_final_run as runner
    runner.installed_runtime(pin)
    import torch
    facts = read(run / 'machine.json')
    facts.update(torch=torch.__version__, cuda=torch.version.cuda,
                 cudnn=torch.backends.cudnn.version() if torch.backends.cudnn.is_available() else None,
                 gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)
    import transformers
    facts['transformers'] = transformers.__version__
    write(run / 'machine.json', facts)
    print('installed runtime matches the pin')
    return 0


def command_exec(run, item_id, arm, folder, evidence):
    """One item, one arm: the sealed runner's execute() steps after its authorization, on a plan
    instead of a seal (development only; nothing here is a sealed result)."""
    run, folder, evidence = Path(run), Path(folder), Path(evidence)
    plan = read(run / 'plan.json')
    pin = read(run / 'pin.json')
    item = next(i for i in plan['items']['list'] if i['id'] == item_id)
    project = folder / 'project'
    cache = Path(os.environ['HF_HUB_CACHE'])
    sys.path[:0] = [str(project / 'scripts'), str(project / 'tools')]
    os.chdir(project)
    import ordinary_final_run as runner
    # The runner's cache admission: exact refs and the exact snapshot file set (the digests were
    # held in the weights stage of this run, and the cache is read-only since).
    for model in pin['models']:
        directory = cache / ('models--' + model['model_id'].replace('/', '--'))
        runner.admit_cache_ref(directory, model)
        snapshot = directory / 'snapshots' / model['revision']
        runner.require({p.relative_to(snapshot).as_posix() for p in snapshot.rglob('*') if p.is_file()} == set(model['files']),
                       'Unsealed cache files')
    import final_models
    final_models.admit_ordinary()
    import psutil
    import torch
    evidence.mkdir(exist_ok=False)
    # The selected machine type's own candidate (light_run records guard.candidate of it), else the pin's.
    candidate = (plan.get('machine') or {}).get('candidate') or pin['candidate']
    runner.write(evidence / 'hardware_admission.json', runner.hardware_admission(folder, torch, psutil, candidate))
    from cloud_run_observer import Recorder, deny_network
    rec = Recorder(evidence / 'network.jsonl')
    deny_network(rec)
    if arm == 'B1':
        base = run / 'items' / item_id
        manifest = dict(arm='B1', b1=item['b1'])
        return runner.execute_b1(base, manifest, project, evidence, rec)
    argv = list(pin['argv'])
    topology = folder / 'topology.json'
    runner.write(topology, pin['topology'])
    if '--topology-config' in argv:
        argv[argv.index('--topology-config') + 1] = str(topology)
    argv += ['--output-dir', str(evidence / 'run')]
    code = 1
    try:
        import pipeline
        code = pipeline.main(argv)
    except BaseException as exc:
        runner.write(evidence / 'terminal_error.json', runner.failure_identity(exc, project))
    finally:
        rec.close()
        import model_telemetry
        import run_completion
        directories = [p.parent.parent for p in evidence.rglob('audit/run_completion.json')]
        if len(directories) == 1:
            directory = directories[0]
            raw = [json.loads(line) for line in (directory / 'logs/model_telemetry.jsonl').read_text(encoding='utf8').splitlines() if line]
            result = runner.assess(run_completion.read(directory), raw, None)
            model_telemetry.recompute(directory)
        else:
            result = runner.assess(None, [], None)
        result['pipeline_exit_code'] = code
        runner.write(evidence / 'result.json', result)
    return 0 if code == 0 and result['execution_integrity_passed'] else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    a = sub.add_parser('all')
    a.add_argument('--run', required=True)
    v = sub.add_parser('verify-env')
    v.add_argument('--run', required=True)
    e = sub.add_parser('exec')
    for name in ('--run', '--item', '--arm', '--folder', '--evidence'):
        e.add_argument(name, required=True)
    args = parser.parse_args(argv)
    if args.command == 'all':
        return command_all(args.run)
    if args.command == 'verify-env':
        return command_verify_env(args.run)
    return command_exec(args.run, args.item, args.arm, args.folder, args.evidence)


if __name__ == '__main__':
    raise SystemExit(main())
