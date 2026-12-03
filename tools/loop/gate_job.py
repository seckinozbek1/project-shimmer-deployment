"""The rented full gate (D-1177): runs on a rented A10 only, never on the laptop, as the one command of a `gate`
manifest of tools/loop/suite_launch.py. It builds the light path's pinned environment (light_remote.py's own weights
and env stages, from the persistent file system's asset archive, pin 56eedc87, install.lock 2e585327), then runs the
tested commit's own gate once:

    <pinned venv python> -u -X utf8 scripts/verify_session1.py --results <R/results/results.jsonl>

in the clone of the tested commit, with arm G's gate environment (tools/ordinary_final_run.py gate_environment: PATH,
HOME and LANG only, the pinned model cache, the hub offline; nothing SHIMMER_, no credential). Standard library only.

This file and light_remote.py travel as the manifest's files and are byte for byte a tools commit's (job_spec.json
tools_commit), so a commit older than this file (the parity run on e9cccd28) can be tested by it.

Folders on the instance (suite_launch's run folder R = $HOME/suite_run):
  R/src      gate_job.py, light_remote.py, job_spec.json, pin.json, install.lock
  R/tree     the tested commit (GEN_API1_TEST_TREE), a clone of the verified bundle
  R/job      the work: light/ (light_remote's run folder)
  R/results  what comes back: results.jsonl (one line per check: number, title, status, seconds) and job_report.json
             (counts, the failing and skipped check numbers, the comparison with the expected failing set, timings)
The gate's full log stays on the persistent file system (<mount>/gate_runs/<job>/verify.log), named in the report by
SHA-256 and size; it never travels to the laptop.

Exit codes: 0 the gate ran to its end (whatever it found); 3 a refusal; 1 any other failure.
Proofs: tools/loop/suite_launch_checks.py (proof_gate_kind, proof_gate_job).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

MOUNT = Path('/home/ubuntu/shimmer-filesystem')      # fs_listing.MOUNT, the loop's persistent file system
OUT_PARENT = 'gate_runs'
SPEC_KEYS = ('job', 'tested_commit', 'tools_commit', 'expected_failing', 'gate_seconds_cap')
FAILING = ('FAIL', 'ERROR', 'BADFIXTURE')
STATUSES = ('PASS', 'WARN', 'SKIP') + FAILING
GATE_ENV_KEEP = ('PATH', 'HOME', 'LANG')             # ordinary_final_run.gate_environment's list, less the Windows names
CREDENTIAL = re.compile(r'(api_?key|secret|token|password|credential)', re.I)
SECONDS_RANGE = (600, 7200)


class JobRefusal(RuntimeError):
    pass


def refuse(condition, message):
    if not condition:
        raise JobRefusal(message)


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for block in iter(lambda: fh.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def log(message):
    print('%s %s' % (time.strftime('%H:%M:%S'), message), flush=True)


# ---- pure pieces (fixture-tested in tools/loop/suite_launch_checks.py) ----------------------------------------

def read_spec(path):
    spec = json.loads(Path(path).read_text(encoding='utf-8'))
    refuse(isinstance(spec, dict) and set(spec) == set(SPEC_KEYS), 'job_spec holds exactly: ' + ', '.join(SPEC_KEYS))
    refuse(isinstance(spec['job'], str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{0,39}', spec['job']), 'invalid job name')
    for key in ('tested_commit', 'tools_commit'):
        refuse(isinstance(spec[key], str) and re.fullmatch(r'[0-9a-f]{40}', spec[key]), '%s is a full 40 hex hash' % key)
    failing = spec['expected_failing']
    refuse(isinstance(failing, list) and all(type(n) is int and n >= 0 for n in failing) and len(set(failing)) == len(failing),
           'expected_failing is a list of distinct check numbers')
    cap = spec['gate_seconds_cap']
    refuse(type(cap) is int and SECONDS_RANGE[0] <= cap <= SECONDS_RANGE[1], 'gate_seconds_cap is %d to %d seconds' % SECONDS_RANGE)
    return spec


def read_rows(path):
    """The gate's results lines; a line that is not a JSON object is counted, never read."""
    rows, unreadable = [], 0
    if Path(path).is_file():
        for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError:
                unreadable += 1
                continue
            if isinstance(row, dict) and type(row.get('number')) is int:
                rows.append(row)
            else:
                unreadable += 1
    return rows, unreadable


def summarise(rows, expected_failing, unreadable=0):
    """Counts by status, the failing and skipped check numbers, and the parity rule of D-1177: it holds when the
    set of failing checks equals the expected set exactly (FAIL, ERROR and BADFIXTURE all count as failing)."""
    numbers = [r['number'] for r in rows]
    by = {r['number']: r.get('status') for r in rows}
    failing = sorted(n for n, s in by.items() if s in FAILING)
    expected = sorted(set(expected_failing))
    return dict(total=len(rows), counts={s: sum(1 for v in by.values() if v == s) for s in STATUSES},
                other_status=sorted(n for n, s in by.items() if s not in STATUSES),
                repeated=sorted({n for n in numbers if numbers.count(n) > 1}), unreadable_lines=unreadable,
                failing=failing, skipped=sorted(n for n, s in by.items() if s == 'SKIP'),
                expected_failing=expected, failing_matches_expected=failing == expected,
                failing_not_expected=sorted(set(failing) - set(expected)),
                expected_not_failing=sorted(set(expected) - set(failing)),
                seconds=round(sum(float(r.get('seconds') or 0) for r in rows), 1))


def gate_environment(source, cache):
    """Arm G's gate environment: PATH, HOME and LANG from the scrubbed job environment, the pinned model cache, the
    hub offline. Nothing SHIMMER_ or credential-named; a credential-named name refuses."""
    env = {k: source[k] for k in GATE_ENV_KEEP if k in source}
    env.update(PYTHONIOENCODING='utf-8', PYTHONUNBUFFERED='1', HF_HOME=str(Path(cache) / 'hf_cache'),
               HF_HUB_CACHE=str(Path(cache) / 'hf_cache' / 'hub'), HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    refuse(not any(CREDENTIAL.search(k) for k in env) and not any(k.startswith('SHIMMER_') for k in env),
           'the gate environment holds a credential-named or SHIMMER_ name')
    return env


def gate_argv(python, results):
    return [str(python), '-u', '-X', 'utf8', 'scripts/verify_session1.py', '--results', str(results)]


# ---- the run ------------------------------------------------------------------------------------------------

def light_environment(job, src, tree):
    """light_remote.py's own weights and env stages (the tools commit's copy), on a run folder made for this job."""
    sys.path.insert(0, str(src))
    import light_remote as L
    run = job / 'light'
    run.mkdir(parents=True)
    pin = json.loads((src / 'pin.json').read_text(encoding='utf-8'))
    plan = {'filesystem': {'mount': str(MOUNT)}}
    for name in ('pin.json', 'install.lock', 'light_remote.py'):
        shutil.copyfile(src / name, run / name)
    os.symlink(str(tree), str(run / 'code'))
    L.write(run / 'machine.json', L.machine_facts())
    weights = L.stage_weights(run, plan, pin)
    env_stage = L.stage_env(run, plan, pin)
    cache = L.LIGHT / 'cache' / pin['assets']['sha256']
    facts = L.read(run / 'machine.json')
    return (L.venv_dir(run) / 'bin' / 'python', cache,
            dict(weights=weights, env=env_stage, machine={k: facts.get(k) for k in ('gpu', 'torch', 'cuda', 'python')}))


def main():
    home = Path(os.environ.get('HOME', '/home/ubuntu'))
    R = home / 'suite_run'
    src, results, job = R / 'src', R / 'results', R / 'job'
    tree = Path(os.environ.get('GEN_API1_TEST_TREE', str(R / 'tree')))
    results.mkdir(exist_ok=True)
    report = dict(schema='rented-gate-job-v1', started_epoch=time.time(), timings=[], status='failed')
    code = 1
    try:
        spec = read_spec(src / 'job_spec.json')
        report.update(job=spec['job'], tested_commit=spec['tested_commit'], tools_commit=spec['tools_commit'])
        head = subprocess.run(['git', '-C', str(tree), 'rev-parse', 'HEAD'], capture_output=True, text=True)
        refuse(head.returncode == 0 and head.stdout.strip() == spec['tested_commit'], 'the clone is not the tested commit')
        refuse((tree / 'scripts' / 'verify_session1.py').is_file(), 'the tested commit has no scripts/verify_session1.py')
        refuse(MOUNT.is_dir(), 'the persistent file system is not mounted')
        refuse(not job.exists(), 'the job folder exists already')
        store = MOUNT / OUT_PARENT / spec['job']
        refuse(not store.exists(), 'the log folder on the file system exists already: %s' % store)
        job.mkdir()
        log('environment')
        begin = time.time()
        python, cache, report['environment'] = light_environment(job, src, tree)
        report['timings'].append(dict(step='environment', seconds=round(time.time() - begin, 1)))
        env = gate_environment(os.environ, cache)
        report['gate_environment_names'] = sorted(env)
        out = results / 'results.jsonl'
        refuse(not out.exists(), 'a results file exists already')
        gate_log = job / 'verify.log'
        log('gate')
        begin = time.time()
        timed_out = False
        with open(gate_log, 'wb') as sink:
            proc = subprocess.Popen(gate_argv(python, out), cwd=str(tree), env=env, stdout=sink, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL)
            try:
                rc = proc.wait(timeout=spec['gate_seconds_cap'])
            except subprocess.TimeoutExpired:
                proc.kill()
                rc, timed_out = proc.wait(), True
        report['timings'].append(dict(step='gate', seconds=round(time.time() - begin, 1), rc=rc, timed_out=timed_out))
        rows, unreadable = read_rows(out)
        report['gate'] = dict(summarise(rows, spec['expected_failing'], unreadable), exit_code=rc, timed_out=timed_out)
        store.mkdir(parents=True)
        shutil.copyfile(gate_log, store / 'verify.log')
        report['gate_log'] = dict(path=str(store / 'verify.log'), sha256=sha_file(store / 'verify.log'),
                                  bytes=(store / 'verify.log').stat().st_size)
        report['results_sha256'] = sha_file(out) if out.is_file() else None
        report['status'] = 'timed_out' if timed_out else 'done'
        code = 0 if not timed_out else 1
    except JobRefusal as exc:
        report['refusal'] = str(exc)
        code = 3
    except Exception as exc:          # recorded by type; the traceback goes to stderr only
        import traceback
        traceback.print_exc()
        report['error_type'] = type(exc).__name__
    report['ended_epoch'] = time.time()
    (results / 'job_report.json').write_text(json.dumps(report, indent=1, sort_keys=True), encoding='utf-8')
    gate = report.get('gate') or {}
    log('end %s exit %d; checks %s, failing %s, matches expected %s' % (
        report['status'], code, gate.get('total'), gate.get('failing'), gate.get('failing_matches_expected')))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
