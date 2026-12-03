"""The causal leakage job (D-1162 item 4, D-1166): runs on a rented A10 only, never on the laptop, as the one
command of a `leakage-digest` manifest of tools/loop/suite_launch.py. It builds the two lead-side leakage digests of
docs/loop/stages/CAUSAL_PROBE_LEAKAGE.md with tools/leakage_digest_parts.py (the recorded method, its merge proved
equal to leakage.digest plus write_digest), and, when role B's sealed inputs ride along, runs role B's pinned check
tools/loop/causal_b_check.py on them. Standard library only; the model work runs in the light path's pinned
environment, built by light_remote.py's own stages from the persistent file system's asset archive.

Folders on the instance (suite_launch's run folder R = $HOME/suite_run):
  R/src      the manifest's files: this script, job_spec.json, lead_inputs.tar.gz, pin.json, install.lock, and with
             role B: roleb_sealed.tar.gz and roleb_seal.json (role B's digests; the lead never opens the archive)
  R/tree     the bound commit (GEN_API1_TEST_TREE)
  R/job      the work: light/ (light_remote's run folder), inputs/, work_a/, work_b/
  R/results  what comes back to the laptop: job_report.json (counts, digests, timings) and, with role B,
             roleb_results.tar.gz (role B's counts and ids; the lead's launcher copies it to role B unopened)
The two digest files stay on the persistent file system (<mount>/causal_leakage/<job>/) and are named in the report
by SHA-256 and size; they never travel to the laptop.

Resumable in launches (D-1224, after the 13:16 launch of 2 December hit its 120-minute cap inside digest A with no
record of how far it got): the work folders live on the persistent file system, in <mount>/causal_leakage/
<job>.partial/ (work_a/, work_b/ and job_state.json, which names the job and its spec's SHA-256). Every step (the
index, the exact and shingle hashes in chunks of CHUNK mix files, each embedding part, the model record, the merge)
writes a done marker after it ends and a log line with its seconds, and the report is saved after each step, so a
cut launch still shows its progress. A later launch of the same spec skips every marked step. A step starts only
while the time since the job began plus 1.5 times the longest step so far stays within the spec's
stop_after_seconds; otherwise the job ends cleanly with exit 5 (partial: launch the same manifest again). A partial
folder whose job_state.json is absent or names another spec is refused, so a folder left by an older job (the 13:16
launch's causal-leak-20261202.partial) is never reused: a relaunch takes a new job name.

Exit codes: 0 done; 5 partial, progress kept, launch again; 3 a refusal (a hash, a member set, a folder that
exists); 1 any other failure.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

MOUNT = Path('/home/ubuntu/shimmer-filesystem')      # fs_listing.MOUNT, the loop's persistent file system
OUT_PARENT = 'causal_leakage'
SPEC_KEYS = ('job', 'inputs_sha256', 'members', 'mixes_a', 'mixes_b', 'judge_sources', 'part_size', 'roleb', 'reuse',
             'stop_after_seconds')
JUDGE_LISTS = ('rows', 'held_out')
STATE_NAME = 'job_state.json'
CHUNK = 16                 # mix files per exact or shingle step
STEP_MARGIN = 1.5          # a step starts only if 1.5 times the longest step so far still fits
EXIT_PARTIAL = 5


class JobRefusal(RuntimeError):
    pass


class PartialStop(RuntimeError):
    """The next step would not end inside stop_after_seconds: the job ends cleanly, its progress kept."""


def refuse(condition, message):
    if not condition:
        raise JobRefusal(message)


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for block in iter(lambda: fh.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def safe_name(name):
    parts = str(name).split('/')
    return bool(name) and not str(name).startswith('/') and '\\' not in str(name) and all(p not in ('', '.', '..') for p in parts)


def log(message):
    print('%s %s' % (time.strftime('%H:%M:%S'), message), flush=True)


# ---- pure pieces (fixture-tested in tools/loop/leakage_job_checks.py) ---------------------------------------

def read_spec(path):
    spec = json.loads(Path(path).read_text(encoding='utf-8'))
    refuse(isinstance(spec, dict) and set(spec) == set(SPEC_KEYS), 'job_spec holds exactly: ' + ', '.join(SPEC_KEYS))
    refuse(isinstance(spec['job'], str) and spec['job'].replace('-', '').isalnum() and len(spec['job']) <= 40, 'invalid job name')
    refuse(isinstance(spec['members'], dict) and spec['members'], 'members is a non-empty object')
    for name, digest in spec['members'].items():
        refuse(safe_name(name), 'unsafe member name %r' % name)
        refuse(isinstance(digest, str) and len(digest) == 64, 'invalid hash for %s' % name)
    known = set(spec['members'])
    judge_out = set()
    for entry in spec['judge_sources']:
        refuse(isinstance(entry, list) and len(entry) == 3 and entry[0] in known
               and (entry[1] == 'top' or (isinstance(entry[1], str) and entry[1].isdigit())) and safe_name(entry[2])
               and entry[2].startswith('judge/') and entry[2] not in known, 'invalid judge source %r' % (entry,))
        judge_out.add(entry[2])
    for key in ('mixes_a', 'mixes_b'):
        names = [m[0] for m in spec[key]]
        refuse(len(names) == len(set(names)), '%s: repeated mix name' % key)
        for entry in spec[key]:
            refuse(isinstance(entry, list) and len(entry) == 2 and isinstance(entry[0], str) and entry[0]
                   and '=' not in entry[0] and (entry[1] in known or entry[1] in judge_out), 'invalid mix %r in %s' % (entry, key))
    reuse = spec['reuse']
    if reuse is None:
        refuse(spec['mixes_a'] and spec['mixes_b'], 'both digests need mixes')
    else:
        refuse(isinstance(reuse, dict) and set(reuse) == {'job', 'a_sha256', 'b_sha256'} and isinstance(reuse['job'], str)
               and reuse['job'].replace('-', '').isalnum() and all(isinstance(reuse[k], str) and len(reuse[k]) == 64 for k in ('a_sha256', 'b_sha256')),
               "reuse names a job and both digests' SHA-256")
        refuse(spec['roleb'] and not spec['mixes_a'] and not spec['mixes_b'] and not spec['judge_sources'],
               "a reuse run builds nothing and runs role B's check")
    refuse(isinstance(spec['part_size'], int) and 1000 <= spec['part_size'] <= 100000, 'invalid part size')
    refuse(isinstance(spec['roleb'], bool), 'roleb is true or false')
    refuse(type(spec['stop_after_seconds']) is int and 1200 <= spec['stop_after_seconds'] <= 6600,
           'stop_after_seconds is a whole number from 1200 to 6600 (inside the 120-minute cap)')
    return spec


def open_partial(partial, job, spec_sha256):
    """The work folder on the file system: made with its job_state.json, or resumed when that file names this job
    and this spec. Returns 'new' or 'resumed'; anything else is refused."""
    partial = Path(partial)
    state = dict(job=job, spec_sha256=spec_sha256)
    if not partial.exists():
        partial.mkdir(parents=True)
        (partial / STATE_NAME).write_text(json.dumps(state, sort_keys=True), encoding='utf-8')
        return 'new'
    refuse(partial.is_dir() and not partial.is_symlink(), 'the partial output folder is not a plain folder')
    try:
        found = json.loads((partial / STATE_NAME).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        found = None
    refuse(found == state, 'a partial output folder exists already and is not this spec\'s (take a new job name)')
    return 'resumed'


class Steps:
    """Done markers on the file system, a log line and a saved report after each step, and the stop rule."""

    def __init__(self, started, budget_seconds, timings, save=lambda: None, clock=time.time):
        self.started, self.budget, self.timings, self.save, self.clock = started, budget_seconds, timings, save, clock
        self.longest, self.done, self.skipped = 0.0, 0, 0

    def fits(self):
        return self.clock() - self.started + STEP_MARGIN * self.longest <= self.budget

    def run(self, work, name, label, fn):
        marker = Path(work) / 'done' / (name + '.json')
        if marker.is_file():
            self.skipped += 1
            return
        if not self.fits():
            raise PartialStop('%s not started: %.0f s used, longest step %.0f s, stop after %d s'
                              % (label, self.clock() - self.started, self.longest, self.budget))
        begin = self.clock()
        fn()
        seconds = self.clock() - begin
        self.longest = max(self.longest, seconds)
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(json.dumps(dict(step=label, seconds=round(seconds, 1))), encoding='utf-8')
        self.done += 1
        log('%s done %.1f s' % (label, seconds))
        self.save()


def extract_inputs(archive, destination, members):
    """A tar.gz whose member set is exactly `members`, each a regular file held to its SHA-256 before it is written."""
    destination = Path(destination)
    refuse(not destination.exists(), 'inputs: destination exists')
    with tarfile.open(archive, 'r:gz') as tar:
        found = tar.getmembers()
        names = [m.name for m in found]
        refuse(len(names) == len(set(names)) and set(names) == set(members), 'inputs: archive member set differs from the spec')
        for m in found:
            refuse(m.isfile() and safe_name(m.name), 'inputs: unsafe member %s' % m.name)
            path = destination / m.name
            path.parent.mkdir(parents=True, exist_ok=True)
            h = hashlib.sha256()
            with tar.extractfile(m) as src, open(path, 'wb') as dst:
                for block in iter(lambda: src.read(8 * 1024 * 1024), b''):
                    h.update(block)
                    dst.write(block)
            refuse(h.hexdigest() == members[m.name], 'inputs: hash differs for %s' % m.name)
    return len(names)


def judge_rows(session, recipe):
    """The judge's rows of one sealed session file: the `user` text of every row of rows[] and held_out[], the
    question passes left out. `recipe` None reads the top level; an integer reads recipes[recipe]."""
    source = session if recipe is None else session['recipes'][recipe]
    out = []
    for key in JUDGE_LISTS:
        for row in source.get(key) or []:
            if isinstance(row, dict) and isinstance(row.get('user'), str) and row['user'].strip():
                out.append({'user': row['user']})
    return out


def write_judge(inputs, spec):
    counts = {}
    for member, recipe_text, out_name in spec['judge_sources']:
        session = json.loads((inputs / member).read_text(encoding='utf-8'))
        recipe = None if recipe_text == 'top' else int(recipe_text)
        rows = judge_rows(session, recipe)
        refuse(rows, 'judge: no rows in %s %s' % (member, recipe_text))
        path = inputs / out_name
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='\n') as fh:
            for row in rows:
                fh.write(json.dumps(row, sort_keys=True) + '\n')
        counts[out_name] = len(rows)
    return counts


def mixes_text(mixes):
    return ''.join('%s=%s\n' % (name, path) for name, path in mixes)


def parts_needed(index, size):
    total = sum(r['nonempty'] for r in index)
    return -(-total // size) if total else 0


# ---- the run ----------------------------------------------------------------------------------------------

def run_tool(python, args, cwd, env, label, timings):
    begin = time.time()
    done = subprocess.run([python, '-B', *args], cwd=str(cwd), env=env, capture_output=True, text=True)
    timings.append(dict(step=label, seconds=round(time.time() - begin, 1), rc=done.returncode))
    if done.returncode != 0:
        tail = (done.stderr or '')[-1500:]
        print(tail, file=sys.stderr, flush=True)
        refuse(False, '%s failed (exit %s)' % (label, done.returncode))
    return done.stdout


def chunks(count, size=CHUNK):
    """Comma-joined mix indices, `size` at a time: '0,1,..,15', '16,..'."""
    return [','.join(str(i) for i in range(lo, min(lo + size, count))) for lo in range(0, count, size)]


def digest(python, tree, inputs, work, mixes, out, embedded, part_size, env, timings, label, steps):
    tool = str(tree / 'tools' / 'leakage_digest_parts.py')
    work.mkdir(parents=True, exist_ok=True)
    mixes_file = work / 'mixes.txt'
    text = mixes_text(mixes)
    refuse(not mixes_file.exists() or mixes_file.read_text(encoding='utf-8') == text, '%s: the kept mix list differs' % label)
    mixes_file.write_text(text, encoding='utf-8')

    def tool_step(name, step_label, args):
        steps.run(work, name, step_label, lambda: run_tool(python, [tool, *args], inputs, env, step_label, timings))

    tool_step('index', label + ' index', ['index', str(mixes_file), str(work)])
    groups = chunks(len(mixes))
    for kind in ('exact', 'shingles'):
        for n, group in enumerate(groups):
            tool_step('%s_%04d' % (kind, n), '%s %s %d of %d' % (label, kind, n + 1, len(groups)),
                      [kind, str(mixes_file), str(work), group])
    index = json.loads((work / 'index.json').read_text(encoding='utf-8'))
    meta = None
    if embedded:
        parts = parts_needed(index, part_size)
        for k in range(parts):
            tool_step('embed_%04d' % k, '%s embed %d of %d' % (label, k + 1, parts),
                      ['embed', str(mixes_file), str(work), str(k), str(part_size)])

        def model_record():
            probe = run_tool(python, ['-c', 'import sys; sys.path[:0]=[sys.argv[1], sys.argv[2]]; import leakage_digest_parts as p; '
                                      'e=p.gpu_embedder(); import json; print(json.dumps(dict(embed_model=e.model_name, '
                                      'embed_device=e.device, gpu_idle_reading=e.gpu_reading, limit_tokens=e.max_tokens)))',
                                      str(tree / 'tools'), str(tree / 'scripts')], inputs, env, label + ' model record', timings)
            value = json.loads([x for x in probe.splitlines() if x.startswith('{')][-1])
            value['part_size'] = part_size
            if parts:
                value['gpu_idle_reading'] = json.loads((work / 've_0000.json').read_text(encoding='utf-8'))['gpu_reading']
            (work / 'meta.json').write_text(json.dumps(value), encoding='utf-8')

        steps.run(work, 'model', label + ' model record', model_record)
        meta = json.loads((work / 'meta.json').read_text(encoding='utf-8'))
    tool_step('merge', label + ' merge', ['merge', str(mixes_file), str(work), str(out), 'embedded' if embedded else 'plain'])
    return dict(file=out.name, sha256=sha_file(out), bytes=out.stat().st_size, mix_files=len(mixes),
                rows=sum(r['rows'] for r in index), nonempty=sum(r['nonempty'] for r in index),
                embedded=embedded, embedding=meta)


def light_environment(job, src, tree):
    """light_remote.py's own weights and env stages, on a run folder made for this job."""
    sys.path.insert(0, str(tree / 'tools' / 'loop'))
    import light_remote as L
    run = job / 'light'
    run.mkdir(parents=True)
    pin = json.loads((src / 'pin.json').read_text(encoding='utf-8'))
    plan = {'filesystem': {'mount': str(MOUNT)}}
    shutil.copyfile(src / 'pin.json', run / 'pin.json')
    shutil.copyfile(src / 'install.lock', run / 'install.lock')
    shutil.copyfile(tree / 'tools' / 'loop' / 'light_remote.py', run / 'light_remote.py')
    os.symlink(str(tree), str(run / 'code'))
    L.write(run / 'machine.json', L.machine_facts())
    weights = L.stage_weights(run, plan, pin)
    env_stage = L.stage_env(run, plan, pin)
    cache = L.LIGHT / 'cache' / pin['assets']['sha256']
    env = L.clean_environment(dict(pin['environment'], HF_HOME=str(cache / 'hf_cache'), HF_HUB_CACHE=str(cache / 'hf_cache' / 'hub'),
                                   HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', PYTHONDONTWRITEBYTECODE='1'))
    facts = L.read(run / 'machine.json')
    return str(L.venv_dir(run) / 'bin' / 'python'), env, dict(weights=weights, env=env_stage,
                                                              machine={k: facts.get(k) for k in ('gpu', 'torch', 'cuda', 'python')})


def main():
    home = Path(os.environ.get('HOME', '/home/ubuntu'))
    R = home / 'suite_run'
    src, results, job = R / 'src', R / 'results', R / 'job'
    tree = Path(os.environ.get('GEN_API1_TEST_TREE', str(R / 'tree')))
    results.mkdir(exist_ok=True)
    report = dict(schema='causal-leakage-job-v2', started_epoch=time.time(), timings=[], status='failed')
    code = 1

    def save(status=None):
        value = dict(report, status=status or 'running', saved_epoch=time.time())
        (results / 'job_report.json').write_text(json.dumps(value, indent=1, sort_keys=True), encoding='utf-8')

    steps = None
    try:
        spec = read_spec(src / 'job_spec.json')
        report['job'] = spec['job']
        refuse(sha_file(src / 'lead_inputs.tar.gz') == spec['inputs_sha256'], 'inputs: archive hash differs from the spec')
        refuse(MOUNT.is_dir(), 'the persistent file system is not mounted')
        refuse(not job.exists(), 'the job folder exists already')
        reuse = spec['reuse']
        steps = Steps(report['started_epoch'], spec['stop_after_seconds'], report['timings'], save)
        if reuse is None:
            store = MOUNT / OUT_PARENT / spec['job']
            refuse(not store.exists(), 'the output folder on the file system exists already: %s' % store)
        else:
            store = MOUNT / OUT_PARENT / reuse['job']
            refuse(store.is_dir() and not store.is_symlink(), 'the reused digests folder is not on the file system: %s' % store)
            for name, key in (('training_runs_leakage.json.gz', 'a_sha256'), ('findver_reports_leakage.json.gz', 'b_sha256')):
                refuse((store / name).is_file() and sha_file(store / name) == reuse[key], 'the reused %s is not the named file' % name)
            report['reused'] = dict(reuse)
        job.mkdir()
        inputs = job / 'inputs'
        log('inputs')
        report['input_files'] = extract_inputs(src / 'lead_inputs.tar.gz', inputs, spec['members'])
        report['judge_rows'] = write_judge(inputs, spec)
        log('environment')
        python, env, report['environment'] = light_environment(job, src, tree)
        if reuse is None:
            partial = MOUNT / OUT_PARENT / (spec['job'] + '.partial')
            report['partial'] = open_partial(partial, spec['job'], sha_file(src / 'job_spec.json'))
            log('partial folder %s' % report['partial'])
            save()
            log('digest A')
            report['digest_a'] = digest(python, tree, inputs, partial / 'work_a', spec['mixes_a'], partial / 'training_runs_leakage.json.gz',
                                        True, spec['part_size'], env, report['timings'], 'digest A', steps)
            log('digest B')
            report['digest_b'] = digest(python, tree, inputs, partial / 'work_b', spec['mixes_b'], partial / 'findver_reports_leakage.json.gz',
                                        False, spec['part_size'], env, report['timings'], 'digest B', steps)
            os.replace(partial, store)
        report['store'] = str(store)
        if spec['roleb']:
            log('role B check')
            sys.path.insert(0, str(tree / 'tools' / 'loop'))
            import causal_b_check
            report['roleb'] = causal_b_check.run(src / 'roleb_sealed.tar.gz', src / 'roleb_seal.json', job / 'roleb',
                                                 store / 'training_runs_leakage.json.gz', store / 'findver_reports_leakage.json.gz',
                                                 results / 'roleb_results.tar.gz', python, tree, env, report['timings'])
        report['status'] = 'done'
        code = 0
    except PartialStop as exc:
        report['status'] = 'partial'
        report['partial_stop'] = str(exc)
        code = EXIT_PARTIAL
    except JobRefusal as exc:
        report['refusal'] = str(exc)
        code = 3
    except Exception as exc:          # recorded by type; the traceback goes to stderr only
        import traceback
        traceback.print_exc()
        report['error_type'] = type(exc).__name__
    report['ended_epoch'] = time.time()
    if steps is not None:
        report['steps'] = dict(done=steps.done, skipped=steps.skipped, longest_seconds=round(steps.longest, 1))
    (results / 'job_report.json').write_text(json.dumps(report, indent=1, sort_keys=True), encoding='utf-8')
    log('end %s exit %d' % (report['status'], code))
    return code


if __name__ == '__main__':
    raise SystemExit(main())
