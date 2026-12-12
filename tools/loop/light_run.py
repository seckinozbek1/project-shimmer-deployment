"""The light run path: a development run of Shimmer (B3) and of the bare model (B1) on one warm rented
machine, started from a git commit, with no laptop admit step (rule 8 of docs/loop/RULES_20261201.md,
issue #345). The sealed path stays for final reads; this path is for development data only.

What travels from the laptop: a small code archive built from the commit's blobs alone (the sealed
runtime file set: `prepare_ordinary_final_run.archive_names`, plus the frozen decoding protocols the
commit's config/decoding_policy.json names and the runner files), the development items, the pin, the
install lock and tools/loop/light_remote.py. Nothing large ever comes to the laptop: the weights and the
wheels stay in the sealed asset archive on the persistent Lambda file system and are unpacked on the
machine; the venv is built there from those wheels; only results and provenance come back.

The pin (`pin` subcommand) is read from an admitted sealed manifest pair (B3 and B1 of one seal): the
asset archive's digest and every member's SHA-256 and size, the models and revisions, the packages and
runtime file hashes, the install lock, the runner environment (model mode, attention, prefill), argv,
topology, the decoding policy digests, the machine image and the hardware candidate. So a light run
uses exactly the engine, decoding and settings of the sealed runs; only the commit may differ, and a
commit whose decoding protocols differ from the pin is refused before any launch.

Every launch is a loop launch: the budget guard decides (`loop_budget_guard.check`, the reaper's
ledgers, config/loop_spend_limits.json read at call time) under the ledger lock, the intent line is
written before the launch request, the launch and termination lines follow, all through the guard's own
`ledger_line` and `append`; the instance is named `shimmer-loop-light-...` so the reaper ends it at its
deadline whatever happens here, and a detached watchdog (`watch`) terminates it at its deadline or on
request, closes the ledger and removes the temporary ssh key.

Subcommands:
  pin        --b3-manifest M --b1-manifest M --install-lock F --project-store J --out PIN
  run        --commit C --pin PIN --staged DIR --items id,id [--b1-passes F] [--arms B3,B1]
             [--component REASON | --frozen-baseline REASON]
             [--purpose P] [--hold-minutes N] [--keep-warm] [--reuse NAME] [--out DIR]
             The declared system (config/shimmer_system.json, read by scripts/shimmer_system.py at start;
             QUOTE-CHECKED-A, D-1150) decides the arms: under quote_checked a run is B3 and B1 on the same
             items (the system, composed after the run by benchmark/baselines/system_read.py); a one-arm run
             names --component REASON (a part of a quote-checked read whose other arm is recorded); plain
             Shimmer runs only as --frozen-baseline REASON at the declared frozen commit. plan.json and
             light_run_summary.json carry the system record. An unreadable or unknown declaration exits 9.
  terminate  --name NAME      (asks the watchdog to end a warm machine)
  watch      --state DIR      (the detached watchdog; started by run)
  status                      (the warm machines this laptop holds)
  fetch      --name NAME --out RUN_DIR [--wait-minutes N]
                              (collects a development run the laptop stopped following after a transport stop)
No pipeline runs on the laptop; nothing here imports the pipeline or a model library.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tarfile
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / 'tools', ROOT / 'tools' / 'loop', ROOT / 'scripts'):
    if str(_p) not in sys.path:
        sys.path.append(str(_p))

import loop_budget_guard as guard  # noqa: E402
from cloud_run_common import credential_locations, lambda_launch_refusal, no_window  # noqa: E402
import shimmer_system  # noqa: E402  (the one reader of config/shimmer_system.json)

REMOTE_SCRIPT = Path(__file__).resolve().parent / 'light_remote.py'
REMOTE_LIGHT = '/home/ubuntu/light'
WORKING_STORE = ROOT / 'config' / 'working_store.json'
NAME_TAG = 'light-'
DEFAULT_TYPES = ('gpu_1x_a10',)
# Development data only. A path or an item id carrying any of these is refused before anything is built:
# the held-out NEWPOOLS sets, role B's held gate set, answer keys, the frozen scorer's keys, the lead's
# outgoing role exchange folders.
HELD_OUT_MARKERS = ('newpools', 'held_d-s', '/gate/held', 'benchmark/keys', 'answer_key', '_xfer/lead_to_', 'nda/')
# Runner files the instance needs beside the sealed runtime set (the sealer adds the first two to every
# project; the runner and its observer are imported by light_remote.py exec).
LIGHT_EXTRA_FILES = ('tools/auditor_linear_core.py', 'tools/auditor_classifier_lora_stable.py',
                     'tools/ordinary_final_run.py', 'tools/cloud_run_observer.py')
RESERVE_MINUTES = 10
POLL_SECONDS = 15


class LightRefusal(RuntimeError):
    """A one-line refusal before or during a light run; never carries a credential or document text."""


def refuse(condition, message):
    if not condition:
        raise LightRefusal(message)


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=1) + '\n', encoding='utf-8')


def utc(epoch):
    return guard.utc(epoch)


def git(*args, input_bytes=None):
    r = subprocess.run(['git', '-c', 'core.autocrlf=false', *args], cwd=ROOT, capture_output=True, input=input_bytes,
                       creationflags=no_window())
    refuse(r.returncode == 0, 'git %s failed' % args[0])
    return r.stdout


# ---- development data only -----------------------------------------------------------------

def held_out_refusal(*texts):
    """The first held-out marker found in any given path or id (case and slash folded), else None."""
    for text in texts:
        folded = str(text).replace('\\', '/').lower()
        for marker in HELD_OUT_MARKERS:
            if marker in folded:
                return 'Development data only: %r is held out (%s)' % (str(text)[-60:], marker)
    return None


# ---- the pin ---------------------------------------------------------------------------------

PIN_KEYS = ('image', 'models', 'packages', 'runtime_file_hashes', 'environment', 'argv', 'topology', 'decoding_policy')


def build_pin(b3_manifest, b1_manifest, install_lock, project_store):
    """The pin from an admitted sealed pair: everything the engine, the weights and the settings are, never
    a seal or a cap. The two manifests must agree on every pinned field and on the asset archive."""
    b3, b1 = read(b3_manifest), read(b1_manifest)
    refuse(b3.get('arm', 'B3') == 'B3' and b1.get('arm') == 'B1', 'The pin needs one B3 and one B1 manifest')
    for key in PIN_KEYS + ('assets_archive',):
        if key == 'assets_archive':
            refuse(b3[key]['sha256'] == b1[key]['sha256'], 'The two manifests name different asset archives')
        else:
            refuse(b3[key] == b1[key], 'The two manifests differ on %s' % key)
    lock = Path(install_lock).read_bytes()
    refuse(sha_bytes(lock) == b3['support_files'].get('install.lock'), 'The install lock is not the one the B3 manifest sealed')
    store = read(project_store)
    refuse(re.fullmatch(r'project-[0-9a-f]{64}\.tar\.gz', store.get('store_name') or '') is not None,
           'The project store record names no stored project archive')
    archive = b3['assets_archive']
    pin = {k: b3[k] for k in PIN_KEYS}
    pin.update(schema='light-run-pin-v1', assets=dict(sha256=archive['sha256'], bytes=archive['bytes'], members=archive['members']),
               install_lock_sha256=sha_bytes(lock), python_version='3.12.3', candidate=b3['instance_candidates'][0],
               frozen_source=dict(store_name=store['store_name'], sha256=store['sha256']),
               source=dict(b3_manifest_sha256=sha_file(b3_manifest), b1_manifest_sha256=sha_file(b1_manifest),
                           source_commit=b3['source_commit']))
    return pin


# ---- the code package (the commit's blobs only) -----------------------------------------------

def commit_names(commit):
    """{path: blob id} of every file at the commit."""
    out = {}
    for line in git('ls-tree', '-r', '--full-tree', commit).decode('utf-8').splitlines():
        meta, path = line.split('\t', 1)
        mode, kind, blob = meta.split()
        if kind == 'blob' and mode != '120000':
            out[path] = blob
    return out


def decoding_protocols(commit):
    """The frozen evaluation protocols the commit's decoding declaration reads at run time."""
    value = json.loads(git('show', commit + ':config/decoding_policy.json').decode('utf-8'))
    return sorted(str(e['protocol']) for e in value['backends'].values() if e.get('status') == 'restored')


def code_names(commit, names):
    import prepare_ordinary_final_run as sealer
    extra = [n for n in (*decoding_protocols(commit), *LIGHT_EXTRA_FILES) if n in names]
    missing = [n for n in (*decoding_protocols(commit), *LIGHT_EXTRA_FILES) if n not in names]
    refuse(not missing, 'Runtime-read file absent from the commit: %s' % (missing[0] if missing else ''))
    return sorted(sealer.archive_names(sorted(names), extra))


def blobs(commit, wanted):
    """{path: bytes} for the given paths, read from git's object store by blob id (never the working
    tree), with CR LF made LF as the sealer's runtime_source makes it."""
    ids = [wanted[p] for p in sorted(wanted)]
    data = git('cat-file', '--batch', input_bytes=('\n'.join(ids) + '\n').encode())
    out, pos = {}, 0
    for path in sorted(wanted):
        header_end = data.index(b'\n', pos)
        blob, kind, size = data[pos:header_end].decode().split()
        refuse(blob == wanted[path] and kind == 'blob', 'git object read out of order')
        size = int(size)
        out[path] = data[header_end + 1: header_end + 1 + size].replace(b'\r\n', b'\n')
        pos = header_end + 1 + size + 1
    return out


def deterministic_tar(files):
    """A gzip tar of {name: bytes}, byte-identical for the same files (fixed times, owners, order)."""
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode='w', format=tarfile.PAX_FORMAT) as tar:
        for name in sorted(files):
            info = tarfile.TarInfo(name)
            info.size, info.mtime, info.mode, info.uid, info.gid = len(files[name]), 0, 0o644, 0, 0
            info.uname = info.gname = ''
            tar.addfile(info, io.BytesIO(files[name]))
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode='wb', mtime=0) as stream:
        stream.write(raw.getvalue())
    return out.getvalue()


def code_package(commit):
    names = commit_names(commit)
    files = blobs(commit, {n: names[n] for n in code_names(commit, names)})
    for name, data in files.items():
        if not name.endswith(('.safetensors', '.npy')):
            refuse(not credential_locations(data, name), 'Possible credential in %s; stop without printing content' % name)
    return files, deterministic_tar(files)


def decoding_refusal(files, pin):
    """The commit's frozen protocols must be the bytes the pin's decoding policy names (DECODING-A): a light
    run never decodes under another policy than the sealed runs."""
    for backend, entry in sorted(pin['decoding_policy'].items()):
        source = entry['source']
        if source not in files:
            return 'Decoding source %s absent from the commit (%s)' % (source, backend)
        # decoding_policy.digest: SHA-256 over the LF form, which the code package already holds.
        if sha_bytes(files[source].replace(b'\r\n', b'\n')) != entry['sha256']:
            return 'Decoding source %s differs from the pinned policy (%s)' % (source, backend)
    return None


# ---- the bound commit's reader of the replay prompts ---------------------------------------------
# The replay prompts are read by the bound commit's own reader (benchmark/baselines/replay_prompts.py and the
# modules it loads, e.g. neg_advisor.py): the code the machine runs, never this checkout's. A prompts file built at
# the bound commit is held to that commit's checks (lead decision, 3 Dec 2026: this checkout's neg_advisor refused a
# dev36 prompts file built at its bound commit for a template slot the bound commit does not declare).
BOUND_READER = r'''
import json, sys
from pathlib import Path
tree = Path(sys.argv[1])
for p in ('tools', 'scripts', 'benchmark/baselines'):
    sys.path.insert(0, str(tree / p))
import replay_prompts
print(json.dumps({'prompt_count': len(replay_prompts.load_prompts(Path(sys.argv[2])))}))
'''


# The bound reader's child sees these variables only (security review B, 3 Dec 2026): no other laptop variable,
# so no credential, token or key path set in the lead's shell reaches the bound commit's code; Python runs with -I.
BOUND_ENVIRONMENT = ('PATH', 'SYSTEMROOT', 'TEMP', 'TMP')


def bound_environment():
    env = {k: os.environ[k] for k in BOUND_ENVIRONMENT if k in os.environ}
    env.update(PYTHONDONTWRITEBYTECODE='1', KMP_DUPLICATE_LIB_OK='TRUE')
    return env


class bound_declaration:
    """Context manager giving declare(bytes) -> {prompts_sha256, prompt_count}: the bound commit's
    replay_prompts.load_prompts, run in its own process over the code package's files (code_package(commit)),
    written once to a temporary tree. A refusal there is a LightRefusal with the reader's last line."""

    def __init__(self, code_files):
        self.code_files = code_files

    def __enter__(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='light_bound_')
        self.tree = Path(self._tmp.name) / 'code'
        for name, data in self.code_files.items():
            target = self.tree / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        if not (self.tree / 'benchmark' / 'baselines' / 'replay_prompts.py').is_file():
            self._tmp.cleanup()
            refuse(False, 'The bound commit carries no benchmark/baselines/replay_prompts.py')
        return self.declare

    def __exit__(self, *exc):
        self._tmp.cleanup()
        return False

    def declare(self, data):
        path = Path(self._tmp.name) / 'replay_prompts.json'
        path.write_bytes(data)
        done = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8', '-c', BOUND_READER, str(self.tree), str(path)],
                              capture_output=True, text=True, encoding='utf-8', errors='replace',
                              env=bound_environment(), cwd=self._tmp.name, stdin=subprocess.DEVNULL, creationflags=no_window(0))
        lines = [l for l in (done.stdout or '').splitlines() if l.startswith('{"prompt_count"')]
        if done.returncode or not lines:
            last = ((done.stderr or done.stdout or '').strip().splitlines() or ['no output'])[-1][:200]
            refuse(False, 'The bound commit\'s reader refused replay_prompts.json: %s' % last)
        return dict(prompts_sha256=hashlib.sha256(data).hexdigest(), prompt_count=json.loads(lines[-1])['prompt_count'])


# ---- the items package --------------------------------------------------------------------------

def item_list(staged, ids, passes, arms, declare=None):
    """[{id, files: {name: sha256}, b1}] and {path-in-archive: bytes} for the named development items of a
    staged folder (<staged>/<id>/workload, <staged>/<id>/b1/items.json, b1/replay_prompts.json), the
    workload read by the sealer's own workload_members and placed as the sealer places it. Held-out sets are
    refused here; they come only through sealed_set_items."""
    refuse(ids and len(ids) == len(set(ids)), 'Name each development item once')
    problem = held_out_refusal(staged, *ids)
    refuse(problem is None, problem or '')
    entries = [(item, Path(staged) / item / 'workload', Path(staged) / item / 'b1' / 'items.json',
                Path(staged) / item / 'b1' / 'replay_prompts.json') for item in ids]
    return build_items(entries, passes, arms, development=True, declare=declare)


def build_items(entries, passes, arms, development, declare=None):
    """entries: [(id, workload folder, items.json path, replay_prompts.json path)], built in sorted id order.
    `declare` reads a replay_prompts.json's bytes into its declaration (bound_declaration: the bound commit's
    own reader); None keeps the sealer's reader of this checkout (fixtures without a code package)."""
    import prepare_ordinary_final_run as sealer
    rows, payload = [], {}
    for item, workload, items_path, replay_path in sorted(entries):
        refuse(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,80}', item) is not None, 'Invalid item id')
        members = sealer.workload_members(workload)
        refuse('_review_targets.json' in members, 'The workload names its review targets (_review_targets.json)')
        files = {}
        for name, data in members.items():
            placed = 'input/context/_review_targets.json' if name == '_review_targets.json' else 'input/' + name
            refuse(not development or not held_out_refusal(name), 'A workload member name is held out')
            files[placed] = data
        b1 = None
        if 'B1' in arms:
            items_bytes = Path(items_path).read_bytes()
            replay_bytes = Path(replay_path).read_bytes()
            refuse(not credential_locations(replay_bytes, 'replay_prompts.json'), 'Possible credential in replay_prompts.json')
            b1 = sealer.b1_fields(items_bytes, members['_review_targets.json'], passes,
                                  (declare or sealer.replay_declaration)(replay_bytes))
            files['items.json'] = items_bytes
            files['replay_prompts.json'] = replay_bytes
        rows.append(dict(id=item, files={n: sha_bytes(d) for n, d in sorted(files.items())}, b1=b1))
        payload.update({item + '/' + n: d for n, d in files.items()})
    return rows, payload


# ---- a sealed set read on the light path (operator scope change, 1 Dec 2026 17:48) -------------------

def sealed_set_info(folder):
    """The sealed set's launch folder facts: its plan, bundle prefix, B1 passes and ordered item ids."""
    folder = Path(folder)
    plan = read(folder / 'plan.json')
    sets = plan['sets']
    refuse(len(sets) == 1, 'A sealed set folder declares exactly one set')
    (benchmark, spec), = sets.items()
    passes = read(folder / plan['b1']['passes'])
    order = []
    for part in sorted(plan['entries'], key=lambda k: int(re.sub(r'\D', '', k) or 0)):
        for item, _arm, _bundle in plan['entries'][part]:
            if item not in order:
                order.append(item)
    return dict(plan=plan, benchmark=benchmark, prefix=spec['prefix'], passes=passes, order=order,
                commit=plan['commit'], frozen_tag=plan.get('frozen_tag'))


VARIANTS_FILE = ROOT / 'config' / 'sealed_set_variants.json'


def sealed_commit_variant(planned, commit, variants_path=None, sealed_set=None):
    """None when the run commit is the planned one. Otherwise the variant record, admitted only when an entry of
    config/sealed_set_variants.json (read at call time, D-1162 L1) names this sealed set, this planned commit and
    this run commit, the planned commit is an ancestor of the run commit, and the files that differ (git diff
    --no-renames --name-only) are a non-empty subset of that entry's allow-list. The record carries the SHA-256 of
    each changed file's blob at the run commit. Anything else refuses as a run at another commit always has."""
    if commit.startswith(planned):
        return None
    message = 'The sealed set was planned at %s, not at this commit' % planned
    path = Path(variants_path or VARIANTS_FILE)
    refuse(path.is_file(), message)
    raw = path.read_bytes()
    try:
        entries = json.loads(raw.decode('utf-8'))['variants']
    except (ValueError, KeyError, TypeError):
        raise LightRefusal(message + ' (variant allow-list unreadable)')
    refuse(isinstance(entries, list), message + ' (variant allow-list unreadable)')
    try:
        full = git('rev-parse', '--verify', planned + '^{commit}').decode().strip()
    except LightRefusal:
        raise LightRefusal(message + ' (the planned commit is unknown here)')
    entry = None
    for e in entries:
        if (isinstance(e, dict) and e.get('sealed_set') == sealed_set and e.get('planned_commit') == full
                and e.get('run_commit') == commit):
            entry = e
            break
    refuse(entry is not None, message + ' (no variant entry for this sealed set and run commit)')
    allowed = entry.get('allowed_files')
    refuse(isinstance(allowed, list) and allowed and all(isinstance(a, str) and a for a in allowed),
           message + ' (variant allow-list unreadable)')
    r = subprocess.run(['git', 'merge-base', '--is-ancestor', full, commit], cwd=ROOT, capture_output=True,
                       creationflags=no_window())
    refuse(r.returncode == 0, message + ' (not a descendant)')
    changed = sorted(n for n in git('diff', '--no-renames', '--name-only', full, commit).decode().splitlines() if n)
    refuse(changed and set(changed) <= set(allowed), message + ' (files outside the variant allow-list differ)')
    blobs = {name: sha_bytes(git('show', '%s:%s' % (commit, name))) for name in changed}
    return dict(sealed_set=sealed_set, planned_commit=full, run_commit=commit, changed_files=changed,
                changed_blob_sha256=blobs, variants_file='config/sealed_set_variants.json',
                variants_sha256=sha_bytes(raw))

def _argv_value(argv, flag):
    refuse(flag in argv, 'A sealed request has no %s' % flag)
    return argv[argv.index(flag) + 1]


def sealed_set_items(folder, ids, arms, commit, pin, workdir, declare=None):
    """The items of a sealed set exactly as its sealed requests carry them, checked against every sealed
    record before anything is built: with a seal request (request/seal_request.json), its commit, install
    lock and asset archive must be the pin's and the commit given, its seal_workloads.tar its recorded digest,
    and each item's B3 and B1 requests are read from that archive (the B1 workload byte-equal to the B3 one,
    the B1 passes the set's passes file); without one, the staged folder must equal staged_digests.json file by
    file (workloads, items.json, replay_prompts.json) at the same commit. Returns (rows, payload, record)."""
    import prepare_ordinary_final_run as sealer
    folder = Path(folder)
    info = sealed_set_info(folder)
    variant = sealed_commit_variant(info['commit'], commit, sealed_set=folder.name)
    # Under a variant every sealed record is checked against the planned commit it was sealed at.
    sealed_commit = variant['planned_commit'] if variant else commit
    if info['frozen_tag']:
        tagged = git('rev-parse', '--verify', 'refs/tags/' + info['frozen_tag'] + '^{commit}').decode().strip()
        refuse(tagged == sealed_commit, 'The frozen tag %s does not name this commit' % info['frozen_tag'])
    unknown = sorted(set(ids) - set(info['order']))
    refuse(not unknown, 'Item %s is not in the sealed set' % (unknown[0] if unknown else ''))
    entries = []
    request = folder / 'request' / 'seal_request.json'
    if request.is_file():
        r = read(request)
        refuse(r['commit'] == sealed_commit and r['job']['commit'] == sealed_commit, 'The seal request names another commit')
        # The request carries the laptop's copy of the lock; the instance seal writes it LF (C4 launch 4), the bytes
        # the pin holds. Same lock: the request's file is its recorded digest and its LF form is the pin's.
        lock = (folder / 'request' / 'install.lock').read_bytes()
        refuse(sha_bytes(lock) == r['files']['install.lock'], 'The request install lock differs from the seal request')
        refuse(sha_bytes(lock.replace(b'\r\n', b'\n')) == pin['install_lock_sha256'], 'The seal request names another install lock')
        refuse(r['assets']['sha256'] == pin['assets']['sha256'], 'The seal request names another asset archive')
        tar_path = folder / 'request' / 'seal_workloads.tar'
        refuse(sha_file(tar_path) == r['files']['seal_workloads.tar'], 'seal_workloads.tar differs from the seal request')
        ws = Path(workdir) / 'ws'
        ws.mkdir(parents=True)
        with tarfile.open(tar_path) as tar:
            for m in tar.getmembers():
                refuse((m.isfile() or m.isdir()) and not m.name.startswith('/') and '..' not in m.name.split('/'),
                       'Unsafe member in seal_workloads.tar')
            tar.extractall(ws)
        requests = {q['name']: [a.replace('{ws}', str(ws)) for a in q['argv']] for q in r['job']['requests']}
        for item in ids:
            b3 = requests.get(info['prefix'] + '_' + item)
            b1 = requests.get(info['prefix'] + '1_' + item)
            refuse(b3 is not None and _argv_value(b3, '--arm') == 'B3', 'No sealed B3 request for %s' % item)
            refuse(b1 is not None and _argv_value(b1, '--arm') == 'B1', 'No sealed B1 request for %s' % item)
            workload = Path(_argv_value(b3, '--workload'))
            refuse(sealer.workload_members(workload) == sealer.workload_members(Path(_argv_value(b1, '--workload'))),
                   'The sealed B1 workload differs from the B3 workload for %s' % item)
            refuse(read(_argv_value(b1, '--b1-checkpoints')) == info['passes'], 'The sealed B1 passes differ for %s' % item)
            entries.append((item, workload, Path(_argv_value(b1, '--items')), Path(_argv_value(b1, '--replay-prompts'))))
        source = dict(kind='seal_request', seal_request_sha256=sha_file(request),
                      seal_workloads_sha256=r['files']['seal_workloads.tar'])
    else:
        digests = read(folder / 'staged_digests.json')
        refuse(sealed_commit.startswith(digests['commit']), 'staged_digests.json names another commit')
        for item in ids:
            base = folder / 'staged' / item
            want = digests['workloads'][item]
            got = {p.relative_to(base / 'workload').as_posix(): sha_file(p)
                   for p in (base / 'workload').rglob('*') if p.is_file()}
            refuse(got == want, 'The staged workload of %s differs from staged_digests.json' % item)
            if 'B1' in arms:
                b1 = digests['b1_items'][item]
                refuse(sha_file(base / 'b1' / 'items.json') == b1['sha256'], 'items.json of %s differs from staged_digests.json' % item)
                refuse(sha_file(base / 'b1' / 'replay_prompts.json') == b1['replay_prompts_sha256'],
                       'replay_prompts.json of %s differs from staged_digests.json' % item)
            entries.append((item, base / 'workload', base / 'b1' / 'items.json', base / 'b1' / 'replay_prompts.json'))
        source = dict(kind='staged_digests', staged_digests_sha256=sha_file(folder / 'staged_digests.json'))
    rows, payload = build_items(entries, info['passes'], arms, development=False, declare=declare)
    record = dict(source, folder=folder.name, benchmark=info['benchmark'], prefix=info['prefix'],
                  plan_sha256=sha_file(folder / 'plan.json'), passes_sha256=sha_bytes(canonical(info['passes'])),
                  commit_variant=variant)
    return rows, payload, record


def split_ids(order, machines):
    """Fixed item-id order, cut into `machines` contiguous chunks of near-equal size (the first ones larger)."""
    refuse(machines >= 1, 'At least one machine')
    size, extra = divmod(len(order), machines)
    out, start = [], 0
    for k in range(machines):
        n = size + (1 if k < extra else 0)
        if n:
            out.append(order[start:start + n])
        start += n
    return out


def session_entries(results_dir, rows, arms, order, session, run_id, machine):
    """The sealed runs' evidence layout from one light run's results: <session>/batch/<NN>_<item>_<arm>/ with
    seal_entry.json and collected_evidence.tar.gz (members evidence/...), NN the entry's place in the whole
    set (item order x arms), so every machine's entries form one session a batch reader takes as it is."""
    session = Path(session)
    written = []
    for row in rows:
        base = order.index(row['id']) * len(arms)
        for k, arm in enumerate(arms):
            evidence = Path(results_dir) / 'evidence' / row['id'] / arm
            index = base + k
            entry = session / 'batch' / ('%02d_%s_%s' % (index, row['id'], arm))
            refuse(not entry.exists(), 'Session entry exists already: %s' % entry.name)
            entry.mkdir(parents=True)
            write(entry / 'seal_entry.json', dict(item=row['id'], arm=arm, index=index,
                                                  paired_with=(index + 1 if k == 0 else index - 1) if len(arms) == 2 else None,
                                                  exposure='exposed', light_run=run_id, machine=machine))
            if evidence.is_dir():
                with tarfile.open(entry / 'collected_evidence.tar.gz', 'w:gz') as tar:
                    tar.add(evidence, arcname='evidence')
                write(entry / 'collection_integrity.json', dict(sha256=sha_file(entry / 'collected_evidence.tar.gz'),
                                                               bytes=(entry / 'collected_evidence.tar.gz').stat().st_size))
                if (evidence / 'result.json').is_file():
                    (entry / 'result.json').write_bytes((evidence / 'result.json').read_bytes())
            written.append(entry.name)
    return written


# ---- the plan ------------------------------------------------------------------------------------

def make_plan(run_id, commit, code_files, code_archive, items_set, rows, items_archive, pin_bytes, arms, passes,
              filesystem, machine, item_timeout_seconds, system=None):
    pin = json.loads(pin_bytes)
    return dict(schema='light-run-plan-v1', run_id=run_id, commit=commit, arms=list(arms), b1_passes=passes, system=system,
                code=dict(archive_sha256=sha_bytes(code_archive), files={n: sha_bytes(d) for n, d in code_files.items()}),
                items=dict(set=items_set, list=rows, list_sha256=sha_bytes(canonical(rows)),
                           archive_sha256=sha_bytes(items_archive)),
                pin_sha256=sha_bytes(pin_bytes), remote_script_sha256=sha_file(REMOTE_SCRIPT),
                filesystem=dict(name=filesystem['name'], mount=filesystem['mount'], region=filesystem['region']),
                frozen_source=pin['frozen_source'], machine=machine, item_timeout_seconds=item_timeout_seconds)


# ---- the provider, the guard and the ledger -------------------------------------------------------

def state_root():
    base = os.environ.get('LOCALAPPDATA') or str(Path.home())
    return Path(base) / 'shimmer_light'


def credential_path():
    """The repository's one resolver (agent_wrapper.resolve_config_path), as the controller uses it."""
    import agent_wrapper
    path = agent_wrapper.resolve_config_path()
    refuse(path is not None, 'No provider credential file: set SHIMMER_CONFIG_PATH')
    return Path(path)


def provider():
    from lambda_experiment_provider import LambdaExperiment
    return LambdaExperiment(credential_path())


def filesystem_record():
    return read(WORKING_STORE)['filesystem']


def choose_type(rows, types, region):
    """The first declared type offered now in the file system's region: (type, live rate, entry)."""
    by_type = {x['metadata']['type']: x for x in rows}
    for name in types:
        entry = by_type.get(name)
        if entry and region in (entry.get('regions') or []) and entry.get('architecture') == 'x86_64':
            return name, entry['metadata']['hourly_rate'], entry
    raise LightRefusal('None of %s is offered in %s now; poll again later' % (', '.join(types), region))


def ledger_path():
    return guard.reaper_ledgers()[0]


def guard_decision(prov, ledger, forecast_minutes, rate, instance_type, now=None, check=None):
    """The guard's decision for one light launch under its lock (the caller releases it after the intent line)."""
    guard.require_reaped(ledger)
    for attempt in range(40):
        try:
            lock = guard.acquire_lock(ledger)
            break
        except guard.GuardRefusal:
            # Several light runs of one set start together; each waits its turn for the one decision at a time.
            if attempt == 39 or check is not None:
                raise
            time.sleep(6)
    try:
        inventory = prov.request('instances')['data']
        guard.refuse_foreign_inventory(inventory)
        decision = (check or guard.check)(ledgers=[ledger], forecast_minutes=forecast_minutes, hourly_rate=rate,
                                          storage_forecast_usd=0.0, now_epoch=now or time.time(),
                                          reserve_minutes=RESERVE_MINUTES, provider_names=guard.loop_inventory(inventory),
                                          instance_type=instance_type)
    except BaseException:
        guard.release_lock(lock)
        raise
    return decision, lock


def ledger_append(ledger, event, state, **fields):
    line = guard.ledger_line(event, instance_name=state['name'], type=state['type'], region=state['region'],
                             price_usd_per_hour=state['rate'], purpose=state['purpose'], forecast_usd=state['forecast_usd'],
                             cap_usd=state['cap_usd'], **fields)
    guard.append(ledger, line)


def ssh_options(state_dir):
    return ['-i', str(state_dir / 'ssh_identity'), '-o', 'IdentitiesOnly=yes', '-o', 'BatchMode=yes',
            '-o', 'StrictHostKeyChecking=accept-new', '-o', 'UserKnownHostsFile=' + str(state_dir / 'known_hosts'),
            '-o', 'ConnectTimeout=10', '-o', 'ServerAliveInterval=15', '-o', 'ServerAliveCountMax=4']


def run_local(argv, timeout, input_bytes=None):
    # Issue #348 (1 Dec 2026): ssh and scp never inherit this process's stdin. Started with `start /b` from one
    # console, the attempt 3 controllers' ssh calls all hung on that shared input from about 23:29 to 00:50 (every
    # poll timed out, all five recovered within 16 s of each other), so DONE went unseen for 42 to 68 minutes.
    stdin = {} if input_bytes is not None else dict(stdin=subprocess.DEVNULL)
    r = subprocess.run(argv, capture_output=True, timeout=timeout, input=input_bytes, creationflags=no_window(), **stdin)
    data = r.stdout + r.stderr
    hits = credential_locations(data, argv[0])
    refuse(not hits, 'Possible credential in a transport answer; diagnostics withheld')
    return r


def remote(state, command, timeout=60):
    state_dir = Path(state['dir'])
    return run_local(['ssh', *ssh_options(state_dir), 'ubuntu@' + state['ip'], command], timeout)


def remote_run_started(state, run_dir, tries=3):
    """True when the run's log exists and its light_remote process runs, or the run has written DONE or status.json:
    read on the machine, so a start whose ssh channel stayed open is not mistaken for a run that never began."""
    probe = ('test -f ' + shlex.quote(run_dir + '/all.log') + ' && { test -f ' + shlex.quote(run_dir + '/DONE')
             + ' || test -f ' + shlex.quote(run_dir + '/status.json') + ' || pgrep -f ' + shlex.quote('light_remote.py all --run ' + run_dir)
             + ' >/dev/null ; } && echo running')
    for _ in range(tries):
        try:
            r = remote(state, probe, 30)
        except subprocess.TimeoutExpired:
            continue
        if r.returncode == 0 and b'running' in r.stdout:
            return True
        time.sleep(5)
    return False


def scp_to(state, files, target, timeout=600):
    state_dir = Path(state['dir'])
    r = run_local(['scp', *ssh_options(state_dir), *map(str, files), 'ubuntu@' + state['ip'] + ':' + target], timeout)
    refuse(r.returncode == 0, 'Upload to the machine failed')


def scp_from(state, source, target, timeout=1800):
    state_dir = Path(state['dir'])
    r = run_local(['scp', *ssh_options(state_dir), 'ubuntu@' + state['ip'] + ':' + source, str(target)], timeout)
    refuse(r.returncode == 0, 'Download from the machine failed')


def launch(purpose, hold_minutes, types, pin, timing, holder=None):
    """Guard, intent line, ssh key, launch, launch line, detached watchdog; returns the machine's state."""
    refusal = lambda_launch_refusal()
    refuse(refusal is None, refusal)
    prov = provider()
    fs = filesystem_record()
    guard.require_purpose(purpose)
    t = time.time()
    rows = prov.request('instance-types')['data']
    instance_type, rate, entry = choose_type(rows, list(types), fs['region'])
    refuse(any(i['id'] == pin['image']['id'] for i in prov.request('images')['data']), 'The pinned machine image is not offered')
    ledger = ledger_path()
    decision, lock = guard_decision(prov, ledger, hold_minutes, rate, instance_type)
    name = guard.instance_name(NAME_TAG + time.strftime('%m%d-%H%M%S'))
    state_dir = state_root() / name
    try:
        refuse(not state_dir.exists(), 'Machine state folder exists already')
        state_dir.mkdir(parents=True)
        r = subprocess.run(['ssh-keygen', '-t', 'ed25519', '-N', '', '-q', '-f', str(state_dir / 'ssh_identity'), '-C', name],
                           capture_output=True, creationflags=no_window())
        refuse(r.returncode == 0, 'Temporary ssh key generation failed')
        registration = prov.request('ssh-keys', dict(name=name, public_key=(state_dir / 'ssh_identity.pub').read_text().strip()))['data'][0]
        start = time.time()
        cap = decision['cap_usd']
        deadline = start + cap / rate * 3600 - RESERVE_MINUTES * 60
        state = dict(name=name, dir=str(state_dir), type=instance_type, region=fs['region'], rate=rate, purpose=purpose,
                     forecast_usd=decision['forecast_usd'], cap_usd=cap, start_epoch=start, deadline_epoch=deadline,
                     ssh_key_id=registration['id'], ledger=str(ledger), decision=decision, instance_id=None, ip=None,
                     candidate=guard.candidate(entry))
        write(state_dir / 'state.json', state)
        if holder is not None:
            holder['state'] = state
        ledger_append(ledger, 'launch_intent', state, time_utc=utc(start), launch_requested_utc=utc(start), deadline_utc=utc(deadline))
    finally:
        guard.release_lock(lock)
    body = dict(region_name=fs['region'], instance_type_name=instance_type, ssh_key_names=[name], quantity=1, name=name,
                image={'id': pin['image']['id']}, file_system_names=[fs['name']])
    try:
        iid = prov.request('instance-operations/launch', body)['data']['instance_ids'][0]
    except Exception:
        # No instance id: the watchdog still runs, finds none by name and closes the ledger.
        iid = None
    state['instance_id'] = iid
    write(state_dir / 'state.json', state)
    if iid:
        ledger_append(ledger, 'launch', state, time_utc=utc(time.time()), launch_requested_utc=utc(start),
                      instance_id=iid, deadline_utc=utc(deadline))
    start_watchdog(state_dir)
    refuse(iid is not None, 'The launch request failed; the watchdog closes the ledger')
    timing['launch_request'] = round(time.time() - t, 1)
    t = time.time()
    while time.time() - start < 900:
        meta = prov.instance(iid)
        if meta.get('status') == 'active' and meta.get('public_ip'):
            break
        refuse(meta.get('status') not in ('terminated', 'terminating'), 'The machine ended before it was active')
        time.sleep(5)
    else:
        raise LightRefusal('Activation timeout')
    state['ip'] = meta['public_ip']
    write(state_dir / 'state.json', state)
    timing['activation'] = round(time.time() - t, 1)
    t = time.time()
    for _ in range(60):
        try:
            if remote(state, 'true', 30).returncode == 0:
                break
        except subprocess.TimeoutExpired:
            pass
        time.sleep(5)
    else:
        raise LightRefusal('SSH not ready')
    timing['ssh_ready'] = round(time.time() - t, 1)
    return state


def start_watchdog(state_dir):
    flags = getattr(subprocess, 'DETACHED_PROCESS', 0) | getattr(subprocess, 'CREATE_NEW_PROCESS_GROUP', 0)
    proc = subprocess.Popen([sys.executable, '-X', 'utf8', str(Path(__file__).resolve()), 'watch', '--state', str(state_dir)],
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            creationflags=no_window(flags), close_fds=True)
    write(Path(state_dir) / 'watchdog.json', dict(pid=proc.pid, started_epoch=time.time()))


def watch(state_dir, sleep=time.sleep, now=time.time, prov=None):
    """The detached watchdog: at the deadline or on TERMINATE_REQUEST, terminate, verify, close the ledger,
    remove the temporary ssh key. It is the one writer of the termination line."""
    state_dir = Path(state_dir)
    prov = prov or provider()
    while True:
        state = read(state_dir / 'state.json')
        write(state_dir / 'watchdog_heartbeat.json', dict(epoch=now()))
        if now() >= state['deadline_epoch'] or (state_dir / 'TERMINATE_REQUEST').exists():
            break
        sleep(10)
    iid = state.get('instance_id')
    if iid is None:
        try:
            found = [x for x in prov.request('instances')['data'] if x.get('name') == state['name']]
            iid = found[0]['instance_id'] if len(found) == 1 else None
        except Exception:
            iid = None
    while iid:
        try:
            if prov.instance(iid).get('status') == 'terminated':
                break
            prov.terminate(iid)
        except Exception:
            pass
        sleep(5)
    end = now()
    minutes = max(0, math.ceil((end - state['start_epoch']) / 60)) if iid else 0
    ledger_append(state['ledger'], 'termination', state, time_utc=utc(end), launch_requested_utc=utc(state['start_epoch']),
                  instance_id=iid, actual_minutes=minutes, actual_cost=round(state['rate'] * minutes / 60, 4))
    try:
        prov.request('ssh-keys/' + state['ssh_key_id'], method='DELETE')
    except Exception:
        write(state_dir / 'ssh_key_delete_failure.json', dict(epoch=now()))
    for name in ('ssh_identity', 'ssh_identity.pub'):
        (state_dir / name).unlink(missing_ok=True)
    write(state_dir / 'TERMINATION_VERIFIED.json', dict(epoch=end, instance_id=iid, minutes=minutes,
                                                        cost_usd=round(state['rate'] * minutes / 60, 4)))
    return 0


def warm_state(name):
    state_dir = state_root() / name
    refuse((state_dir / 'state.json').is_file(), 'No warm machine named %s on this laptop' % name)
    refuse(not (state_dir / 'TERMINATION_VERIFIED.json').exists() and not (state_dir / 'TERMINATE_REQUEST').exists(),
           'Machine %s is ended or ending' % name)
    return read(state_dir / 'state.json')


def reuse_refusal(state, need_minutes, now=None):
    left = (state['deadline_epoch'] - (now or time.time())) / 60
    if left < need_minutes + RESERVE_MINUTES:
        return 'Machine %s has %.0f minutes before its ledger deadline; this run needs %.0f' % (state['name'], left, need_minutes)
    return None


# ---- the system -------------------------------------------------------------------------------------

def system_decision(arms_text, commit=None, frozen_reason=None, component_reason=None, path=None):
    """(arms, system record) under the declared system (QUOTE-CHECKED-A); LightRefusal otherwise. With commit None
    the arms alone are decided (before any git call); with the resolved commit the frozen baseline is held to it."""
    try:
        name = shimmer_system.current(path)
        frozen = shimmer_system.declared(shimmer_system.FROZEN_BASELINE, path)
        record = shimmer_system.record(path)
    except shimmer_system.Refused as exc:
        raise LightRefusal('System declaration refused: %s' % exc)
    arms = [a for a in (arms_text or ','.join(shimmer_system.declared(None, path)['arms'])).split(',') if a]
    refuse(set(arms) <= {'B3', 'B1'} and arms and len(set(arms)) == len(arms), 'Arms are B3 and B1')
    refuse(frozen_reason is None or component_reason is None, 'Give --frozen-baseline or --component, not both')
    if frozen_reason is not None or name == shimmer_system.FROZEN_BASELINE:
        refuse(frozen_reason is not None and frozen_reason.strip(),
               'A plain Shimmer run is a frozen baseline run: it names --frozen-baseline REASON')
        refuse(commit is None or commit == frozen['commit'],
               'Plain Shimmer runs only as the frozen baseline, at commit %s (%s)' % (frozen['commit'][:8], frozen['tag']))
        mode, reason = 'frozen_baseline', frozen_reason
    elif component_reason is not None:
        refuse(component_reason.strip(), '--component needs a reason')
        refuse(len(arms) == 1, '--component runs one arm; B3 and B1 together are the system itself')
        mode, reason = 'component', component_reason
    else:
        refuse(sorted(arms) == ['B1', 'B3'],
               'Under system quote_checked a light run is B3 and B1 on the same items; a one-arm run names '
               '--component REASON, plain Shimmer only --frozen-baseline REASON')
        mode, reason = 'system', None
    return arms, dict(record, mode=mode, reason=reason)


# ---- the run ----------------------------------------------------------------------------------------

def command_run(args):
    timing = {}
    t0 = time.time()
    commit = git('rev-parse', '--verify', args.commit + '^{commit}').decode().strip()
    arms, system = system_decision(args.arms, commit, args.frozen_baseline, args.component)
    ids = [i for i in args.items.split(',') if i]
    pin_bytes = Path(args.pin).read_bytes()
    pin = json.loads(pin_bytes)
    code_files, code_archive = code_package(commit)
    problem = decoding_refusal(code_files, pin)
    refuse(problem is None, problem or '')
    source = None
    if args.sealed_set:
        info = sealed_set_info(args.sealed_set)
        passes = info['passes'] if 'B1' in arms else None
        with tempfile.TemporaryDirectory() as work, bound_declaration(code_files) as declare:
            rows, payload, source = sealed_set_items(args.sealed_set, ids, arms, commit, pin, work, declare)
        set_name = Path(args.sealed_set).name
    else:
        refuse(args.staged, 'A development run names --staged')
        passes = read(args.b1_passes) if 'B1' in arms else None
        with bound_declaration(code_files) as declare:
            rows, payload = item_list(args.staged, ids, passes, arms, declare)
        set_name = Path(args.staged).parent.name + '/' + Path(args.staged).name
    items_archive = deterministic_tar(payload)
    timing['package'] = round(time.time() - t0, 1)
    run_id = 'light-' + time.strftime('%Y%m%dT%H%M%S') + '-' + commit[:8]
    out = Path(args.out or (ROOT / 'output' / 'light_runs')) / run_id
    out.mkdir(parents=True)
    holder, done, machine = {}, None, None
    try:
        t = time.time()
        if args.reuse:
            state = warm_state(args.reuse)
            holder['state'] = state
            problem = reuse_refusal(state, args.run_minutes)
            refuse(problem is None, problem or '')
            timing['reused'] = True
        else:
            state = launch(args.purpose, args.hold_minutes, args.types.split(','), pin, timing, holder)
        # The hardware admission reads the selected type's own candidate (guard.candidate), as the sealed runner does.
        machine = dict(instance_type=state['type'], region=state['region'], hourly_rate=state['rate'], name=state['name'],
                       candidate=state.get('candidate'))
        fs = filesystem_record()
        plan = make_plan(run_id, commit, code_files, code_archive, set_name, rows, items_archive, pin_bytes, arms,
                         passes, fs, machine, args.item_minutes * 60, system=system)
        plan['items']['source'] = source
        for name, data in (('code.tar.gz', code_archive), ('items.tar.gz', items_archive),
                           ('plan.json', json.dumps(plan, sort_keys=True, indent=1).encode() + b'\n'), ('pin.json', pin_bytes)):
            (out / name).write_bytes(data)
        (out / 'install.lock').write_bytes(Path(args.install_lock).read_bytes())
        refuse(sha_file(out / 'install.lock') == pin['install_lock_sha256'], 'The install lock differs from the pin')
        (out / 'light_remote.py').write_bytes(REMOTE_SCRIPT.read_bytes())
        write(out / 'launch_state.json', {k: v for k, v in state.items() if k not in ('decision',)})
        run_dir = REMOTE_LIGHT + '/runs/' + run_id
        t = time.time()
        r = remote(state, 'mkdir -p ' + shlex.quote(run_dir) + ' && test -d ' + shlex.quote(fs['mount']), 60)
        refuse(r.returncode == 0, 'The persistent file system is not mounted on the machine')
        scp_to(state, [out / n for n in ('code.tar.gz', 'items.tar.gz', 'plan.json', 'pin.json', 'install.lock', 'light_remote.py')],
               run_dir + '/')
        timing['upload'] = round(time.time() - t, 1)
        timing['upload_bytes'] = sum((out / n).stat().st_size for n in ('code.tar.gz', 'items.tar.gz', 'plan.json', 'pin.json'))
        t = time.time()
        # Only the python process goes to the background, with every descriptor redirected, so the ssh channel
        # closes at once (the first smoke's start held it open from a backgrounded list).
        try:
            r = remote(state, 'cd ' + shlex.quote(run_dir) + ' && { setsid nohup /usr/bin/python3.12 -I light_remote.py all --run '
                       + shlex.quote(run_dir) + ' > all.log 2>&1 < /dev/null & } ; echo started', 60)
            started = r.returncode == 0
        except subprocess.TimeoutExpired:
            # 1 Dec 2026: on 7 of 13 launches the start's ssh channel stayed open past 60 s although the job had
            # started on the machine. A timed-out start is checked on the machine itself before it counts as a stop.
            started = remote_run_started(state, run_dir)
            timing['start_timeout_probed'] = started
        refuse(started, 'The remote run did not start')
        done = None
        deadline = time.time() + args.run_minutes * 60
        last, failed = None, 0
        while time.time() < deadline:
            time.sleep(POLL_SECONDS)
            try:
                r = remote(state, 'cat ' + shlex.quote(run_dir + '/DONE') + ' 2>/dev/null || cat '
                           + shlex.quote(run_dir + '/status.json') + ' 2>/dev/null', 30)
                failed = 0
            except subprocess.TimeoutExpired:
                failed += 1
                if failed in (4, 40):   # a silent run of timed-out polls hid issue #348 for an hour
                    print('poll timed out %d times in a row at %.0f s' % (failed, time.time() - t), flush=True)
                continue   # an unreachable poll is not a result
            if r.returncode != 0 or not r.stdout.strip():
                continue
            try:
                value = json.loads(r.stdout.decode('utf-8'))
            except ValueError:
                continue
            if 'results_sha256' in value:
                done = value
                break
            if value.get('stage') != last:
                last = value.get('stage')
                print('stage', last, 'at %.0f s' % (time.time() - t), flush=True)
        if done is None:
            # Past the run deadline: ask the machine to start no new item, then wait for the items in hand.
            try:
                remote(state, 'touch ' + shlex.quote(run_dir + '/STOP'), 30)
            except subprocess.TimeoutExpired:
                pass
            timing['stopped_at_deadline'] = True
            late = time.time() + args.item_minutes * 2 * 60 + 300
            while time.time() < late:
                time.sleep(POLL_SECONDS)
                try:
                    r = remote(state, 'cat ' + shlex.quote(run_dir + '/DONE') + ' 2>/dev/null', 30)
                except subprocess.TimeoutExpired:
                    continue
                if r.returncode == 0 and r.stdout.strip():
                    try:
                        done = json.loads(r.stdout.decode('utf-8'))
                        break
                    except ValueError:
                        continue
        timing['remote'] = round(time.time() - t, 1)
        if done:
            t = time.time()
            scp_from(state, run_dir + '/results.tar.gz', out / 'results.tar.gz')
            refuse(sha_file(out / 'results.tar.gz') == done['results_sha256'], 'Returned results hash differs')
            with tarfile.open(out / 'results.tar.gz') as tar:
                for m in tar.getmembers():
                    refuse(m.isfile() or m.isdir(), 'Unsafe result member')
                    refuse(not m.name.startswith('/') and '..' not in m.name.split('/'), 'Unsafe result member')
                tar.extractall(out / 'results')
            timing['download'] = round(time.time() - t, 1)
            if args.sealed_set:
                session = Path(args.session or (ROOT / 'output' / 'light_runs' / (Path(args.sealed_set).name + '_session')))
                write(out / 'session_entries.json', session_entries(out / 'results', rows, arms, info['order'], session,
                                                                     run_id, machine))
    except BaseException as exc:
        timing['error'] = '%s: %s' % (type(exc).__name__, str(exc)[:200] if isinstance(exc, (LightRefusal, guard.GuardRefusal)) else '')
        raise
    finally:
        state = holder.get('state')
        if state and not args.keep_warm:
            # Any stop after the launch still ends the machine; a kept-warm one ends at its deadline.
            (Path(state['dir']) / 'TERMINATE_REQUEST').touch()
            t = time.time()
            while time.time() - t < 600 and not (Path(state['dir']) / 'TERMINATION_VERIFIED.json').exists():
                time.sleep(5)
            timing['terminate'] = round(time.time() - t, 1)
        timing['total'] = round(time.time() - t0, 1)
        write(out / 'light_run_summary.json', dict(run_id=run_id, commit=commit, out=str(out), timing=timing,
                                                   remote_exit=(done or {}).get('exit_code'), machine=machine,
                                                   kept_warm=bool(args.keep_warm), system=system,
                                                   commit_variant=(source or {}).get('commit_variant')))
    timing['total'] = round(time.time() - t0, 1)
    summary = dict(run_id=run_id, commit=commit, out=str(out), remote_exit=(done or {}).get('exit_code'),
                   machine=machine, kept_warm=bool(args.keep_warm), timing=timing, system=system,
                   commit_variant=(source or {}).get('commit_variant'),
                   provenance=str(out / 'results' / 'provenance.json') if done else None)
    write(out / 'light_run_summary.json', summary)
    print(json.dumps(summary, indent=1), flush=True)
    return 0 if done and done['exit_code'] == 0 else 2


def command_run_set(args):
    """One light run per chunk of the set's fixed item order, each on its own machine, started a few seconds
    apart (the ledger lock admits one decision at a time). Each run is an ordinary `run` with --sealed-set."""
    refusal = lambda_launch_refusal()
    refuse(refusal is None, refusal)
    info = sealed_set_info(args.sealed_set)
    chunks = split_ids(info['order'], args.machines)
    logs = Path(args.logs)
    logs.mkdir(parents=True, exist_ok=True)
    started = []
    for k, chunk in enumerate(chunks):
        if args.only and k not in args.only:
            continue
        # Setup on a fresh machine is about 8 minutes (copy, unpack, hash, venv); the run time has a 30 percent margin.
        run_minutes = math.ceil(len(chunk) * args.minutes_per_item * 1.3 + 15)
        argv = [sys.executable, '-X', 'utf8', '-u', str(Path(__file__).resolve()), 'run', '--commit', args.commit,
                '--pin', args.pin, '--install-lock', args.install_lock, '--sealed-set', str(args.sealed_set),
                '--items', ','.join(chunk), '--arms', 'B3,B1', '--types', args.types,
                '--purpose', ('light-' + Path(args.sealed_set).name.lower().replace('_', '-'))[:36] + '-%d' % k,
                '--hold-minutes', str(run_minutes + 10), '--run-minutes', str(run_minutes),
                '--item-minutes', str(args.item_minutes)]
        log = open(logs / ('chunk_%02d.log' % k), 'ab')
        proc = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                creationflags=no_window(getattr(subprocess, 'CREATE_NEW_PROCESS_GROUP', 0)))
        started.append(dict(chunk=k, items=chunk, pid=proc.pid, run_minutes=run_minutes))
        time.sleep(8)
    write(logs / 'run_set.json', dict(set=Path(args.sealed_set).name, machines=args.machines, chunks=started,
                                      order_sha256=sha_bytes(canonical(info['order'])), started_epoch=time.time()))
    print(json.dumps(started, indent=1))
    return 0


def command_pin(args):
    pin = build_pin(args.b3_manifest, args.b1_manifest, args.install_lock, args.project_store)
    write(args.out, pin)
    print('pin written', args.out, sha_file(args.out))
    return 0


def command_terminate(args):
    state = warm_state(args.name)
    (Path(state['dir']) / 'TERMINATE_REQUEST').touch()
    print('termination requested for', args.name)
    return 0


def command_fetch(args):
    """Collect a development run the laptop stopped following (a transport stop) while the machine went on: wait for
    the machine's DONE, bring results.tar.gz back into the run's own local folder, check its hash and unpack it, and
    write light_run_summary.json as `run` does, marked fetched. Sealed-set runs are not fetched here."""
    out = Path(args.out)
    plan = read(out / 'plan.json')
    refuse(not plan['items'].get('source'), 'A sealed-set run is not fetched by this command')
    refuse(not (out / 'results').exists(), 'The run folder holds results already')
    state = read(state_root() / args.name / 'state.json')
    refuse(not (state_root() / args.name / 'TERMINATION_VERIFIED.json').exists(), 'Machine %s has ended' % args.name)
    run_dir = REMOTE_LIGHT + '/runs/' + out.name
    timing, t, done = dict(fetched=True), time.time(), None
    deadline = t + args.wait_minutes * 60
    while time.time() < deadline:
        try:
            r = remote(state, 'cat ' + shlex.quote(run_dir + '/DONE') + ' 2>/dev/null', 30)
        except subprocess.TimeoutExpired:
            r = None
        if r is not None and r.returncode == 0 and r.stdout.strip():
            try:
                done = json.loads(r.stdout.decode('utf-8'))
                break
            except ValueError:
                pass
        time.sleep(POLL_SECONDS)
    timing['wait'] = round(time.time() - t, 1)
    if done:
        t = time.time()
        scp_from(state, run_dir + '/results.tar.gz', out / 'results.tar.gz')
        refuse(sha_file(out / 'results.tar.gz') == done['results_sha256'], 'Returned results hash differs')
        with tarfile.open(out / 'results.tar.gz') as tar:
            for m in tar.getmembers():
                refuse(m.isfile() or m.isdir(), 'Unsafe result member')
                refuse(not m.name.startswith('/') and '..' not in m.name.split('/'), 'Unsafe result member')
            tar.extractall(out / 'results')
        timing['download'] = round(time.time() - t, 1)
    machine = dict(instance_type=state['type'], region=state['region'], hourly_rate=state['rate'], name=state['name'],
                   candidate=state.get('candidate'))
    summary = dict(run_id=out.name, commit=plan.get('commit'), out=str(out), remote_exit=(done or {}).get('exit_code'),
                   machine=machine, kept_warm=True, timing=timing,
                   provenance=str(out / 'results' / 'provenance.json') if done else None)
    write(out / 'light_run_summary.json', summary)
    print(json.dumps(summary, indent=1), flush=True)
    return 0 if done and done['exit_code'] == 0 else 2


def command_status(_args):
    root = state_root()
    for folder in sorted(root.glob(guard.PREFIX + '*')) if root.exists() else []:
        state = read(folder / 'state.json')
        ended = (folder / 'TERMINATION_VERIFIED.json').exists()
        print(state['name'], state.get('instance_id'), 'ended' if ended else
              'running, %.0f min to deadline' % ((state['deadline_epoch'] - time.time()) / 60))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('pin')
    for name in ('--b3-manifest', '--b1-manifest', '--install-lock', '--project-store', '--out'):
        p.add_argument(name, required=True)
    r = sub.add_parser('run')
    r.add_argument('--commit', required=True)
    r.add_argument('--pin', required=True)
    r.add_argument('--install-lock', required=True)
    r.add_argument('--staged')
    r.add_argument('--sealed-set', help='a sealed set launch folder (external/s05/NEW_*): its items exactly as sealed')
    r.add_argument('--session', help='where the session layout of a sealed set is written')
    r.add_argument('--items', required=True)
    r.add_argument('--b1-passes')
    r.add_argument('--arms', default=None, help='default: the declared system\'s arms (config/shimmer_system.json)')
    r.add_argument('--component', default=None, metavar='REASON',
                   help='one arm only, a part of a quote-checked read whose other arm is recorded')
    r.add_argument('--frozen-baseline', default=None, metavar='REASON',
                   help='plain Shimmer, only at the declared frozen commit, to reproduce recorded figures')
    r.add_argument('--purpose', default='light-dev')
    r.add_argument('--types', default=','.join(DEFAULT_TYPES))
    r.add_argument('--hold-minutes', type=float, default=120, help='how long the machine may live (the guard forecast)')
    r.add_argument('--run-minutes', type=float, default=100, help='how long this run may take on the machine')
    r.add_argument('--item-minutes', type=float, default=40, help='one item and arm at most')
    r.add_argument('--keep-warm', action='store_true')
    r.add_argument('--reuse')
    r.add_argument('--out')
    s_ = sub.add_parser('run-set')
    s_.add_argument('--sealed-set', required=True)
    s_.add_argument('--machines', type=int, required=True)
    s_.add_argument('--commit', required=True)
    s_.add_argument('--pin', required=True)
    s_.add_argument('--install-lock', required=True)
    s_.add_argument('--types', default=','.join(DEFAULT_TYPES))
    s_.add_argument('--minutes-per-item', type=float, required=True, help='B3 and B1 of one item, measured')
    s_.add_argument('--item-minutes', type=float, default=40)
    s_.add_argument('--only', type=lambda v: [int(x) for x in v.split(',') if x], default=None,
                    help='start only these chunks (a restart of chunks whose launch was refused)')
    s_.add_argument('--logs', required=True)
    t = sub.add_parser('terminate')
    t.add_argument('--name', required=True)
    w = sub.add_parser('watch')
    w.add_argument('--state', required=True)
    sub.add_parser('status')
    f = sub.add_parser('fetch')
    f.add_argument('--name', required=True, help='the machine the run was started on')
    f.add_argument('--out', required=True, help='the run folder the laptop wrote (output/light_runs/light-...)')
    f.add_argument('--wait-minutes', type=float, default=30)
    args = parser.parse_args(argv)
    try:
        if args.command == 'pin':
            return command_pin(args)
        if args.command == 'run':
            shimmer_system.boot()
            arms, _system = system_decision(args.arms, None, args.frozen_baseline, args.component)
            args.arms = ','.join(arms)
            refuse('B1' not in arms or args.b1_passes or args.sealed_set, 'A B1 arm needs --b1-passes')
            return command_run(args)
        if args.command == 'run-set':
            return command_run_set(args)
        if args.command == 'terminate':
            return command_terminate(args)
        if args.command == 'watch':
            return watch(args.state)
        if args.command == 'fetch':
            return command_fetch(args)
        return command_status(args)
    except (LightRefusal, guard.GuardRefusal) as exc:
        print('Refused:', exc, flush=True)
        return 3
    except subprocess.TimeoutExpired:
        print('Stopped: a transport step passed its deadline', flush=True)
        return 4


if __name__ == '__main__':
    raise SystemExit(main())
