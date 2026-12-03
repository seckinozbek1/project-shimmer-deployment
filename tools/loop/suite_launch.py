"""D-1060 (standing order 99): a small guarded one-off Lambda launch that runs a PINNED Python test suite from a
pinned folder once and brings the logs back. Modelled on tools/loop/fs_listing.py and built from the same pieces,
none of them changed or reimplemented:
  * `loop_budget_guard.check` under the ledger lock (inventory read again under the lock, the reaper's ledgers, the
    standing orders, the spend store), its own cap = the smaller of the per-step pre-approval (read at call time from
    config/loop_spend_limits.json, PARALLEL-LAMBDA-A) and the guard's; the ledger lines `launch_intent` (with its
    deadline, before the launch request), `launch`, `termination`, instance `shimmer-loop-suite-<name>-<UTC time>`,
    purpose `suite-run`; the reaper's deadline; terminate-and-confirm in a finally block; a temporary ssh key
    registered and removed;
  * the price: live from the provider's instance-types at launch; in the dry run (no network) from the newest local
    provider inventory through tools/loop/step_cost.py's own reader. A price is never typed in.

The manifest (JSON) names: name, source_folder (under docs/loop/private/runner_snapshots of the main checkout),
files (an object: exact file name -> expected SHA-256; the folder holds exactly these, no more), commands (exactly
the two pinned ones, COMMANDS, or those two and STEP_COMMAND, the b1 run of test_launch.py), instance_type, minutes_cap, commit (the bound commit, full 40 hex, an ancestor of
the main checkout's HEAD) and results_dir (under external/s05/, gitignored). Every hash and every name is checked
before any provider call; any mismatch, extra file, missing file, unknown command or name refuses with no call.

What goes to the instance: the manifest's files (byte copies, hashes checked again there), and a git bundle of the
pinned commit made with `git bundle create` and checked with `git bundle verify` (never the live working tree). The
instance clones it, checks out the commit, and the tests run with GEN_API1_TEST_TREE naming that clone.

The remote command set (TEMPLATES, pinned by TEMPLATES_SHA256) first prints the platform and the python and git
versions, then REFUSES (exit 4) before any test if ANTHROPIC_API_KEY is set, if any environment name looks like a
credential, or if any file named like a key or credential exists in the run folder or the clone (it prints only
`loaded: True/False` and counts). The launcher sends no key. The tests run with a scrubbed environment (env -i).
Nothing is deleted on the instance or on the persistent file system (none is attached); only the instance is
terminated at the end. Results (stdout, stderr, exit code and timing of each command, plus the platform text) come
back with scp to <results_dir>/<instance name>/results.

    py -3.12 -X utf8 tools/loop/suite_launch.py external/s05/GEN_API2_RENTED/manifest.json            # dry run
    py -3.12 -X utf8 tools/loop/suite_launch.py external/s05/GEN_API2_RENTED/manifest.json --execute  # the one launch

The leakage-digest kind (D-1162 item 4, D-1166): commands exactly ['python3 leakage_job.py'], files exactly
LEAKAGE_FILES (plus both LEAKAGE_ROLEB_FILES when role B's sealed inputs ride along), leakage_job.py byte for byte
the commit's tools/loop/leakage_job.py, install.lock the pin's; the instance boots the pin's image with the
persistent file system attached. Its rules are pinned by LEAKAGE_SHA256; the suite kind's are unchanged.

The gate kind (D-1177): commands exactly ['python3 gate_job.py'], files exactly GATE_FILES; job_spec.json names the
manifest commit as the tested commit and a tools commit (each in the history of some backup-private ref, not
only the lead branch's; the HEAD-ancestor check is the suite kinds' alone) whose tools/loop/gate_job.py and
tools/loop/light_remote.py the shipped files equal byte for byte; the instance boots the pin's image with the
persistent file system attached and runs the tested commit's verify_session1.py --results once. No seal, no admit.
Its rules are pinned by GATE_SHA256.

Proofs: tools/loop/suite_launch_checks.py (fixtures, a fake provider and a fake ssh and scp, no network) and
tools/loop/leakage_job_checks.py (the leakage kind and the job's pure pieces); the gate kind and gate_job.py's pure
pieces in suite_launch_checks.py (proof_gate_kind, proof_gate_job, proof_gate_launch).
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import fnmatch
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
for _p in (str(ROOT / 'tools'), str(Path(__file__).resolve().parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import loop_budget_guard as guard  # noqa: E402
import step_cost  # noqa: E402
import shared_paths  # noqa: E402
from cloud_run_common import credential_locations, no_window  # noqa: E402
import fs_listing as base  # noqa: E402  (the provider, key, termination and ssh pieces are fs_listing's own)

PURPOSE = 'suite-run'
REGION = base.REGION
IMAGE_FAMILY = base.IMAGE_FAMILY
STOP_RESERVE_MINUTES = base.STOP_RESERVE_MINUTES
PULLBACK_SECONDS = 180                       # kept free at the end of the deadline for the scp back
MAX_MINUTES_CAP = 120.0
MIN_MINUTES_CAP = 15.0
ACTIVATION_SECONDS = base.ACTIVATION_SECONDS
SSH_ATTEMPTS = base.SSH_ATTEMPTS
TRANSFER_SECONDS = 900
SNAPSHOT_PARENT = ('docs', 'loop', 'private', 'runner_snapshots')
RESULTS_PARENT = ('external', 's05')
KEYS = ('name', 'source_folder', 'files', 'wheels_folder', 'wheels', 'commands', 'instance_type', 'minutes_cap', 'commit', 'results_dir')
COMMANDS = ('python3 test_launch.py', 'python3 test_close_killed.py')      # the only commands this file runs
STEP_COMMAND = 'python3 test_launch.py b1'      # the one optional third command (half b, step b1: the step is the argument)
# The leakage-digest kind (D-1162 item 4, D-1166): one command, the bound commit's own tools/loop/leakage_job.py,
# on the light path's pinned image with the persistent file system attached; the files are exactly these.
LEAKAGE_COMMAND = 'python3 leakage_job.py'
LEAKAGE_SET = [LEAKAGE_COMMAND]
LEAKAGE_FILES = ('install.lock', 'job_spec.json', 'lead_inputs.tar.gz', 'leakage_job.py', 'pin.json')
LEAKAGE_ROLEB_FILES = ('roleb_seal.json', 'roleb_sealed.tar.gz')       # both or neither (role B's sealed inputs)
LEAKAGE_TREE_FILES = {'leakage_job.py': 'tools/loop/leakage_job.py'}  # src bytes equal to the commit's file
LEAKAGE_TREE_NEEDS = ('tools/loop/causal_b_check.py', 'tools/loop/light_remote.py', 'tools/leakage_digest_parts.py',
                      'tools/ordinary_final_run.py')
LEAKAGE_SHA256 = '10ac75a80e4409fee5776b3ce999a8d1af6c6e9e2ffabe2764704974f148c0e6'
# The gate kind (D-1177): one command, tools/loop/gate_job.py, which runs the tested commit's own full gate
# (scripts/verify_session1.py --results) on the light path's pinned environment with the persistent file system
# attached. The job script and light_remote.py are byte for byte a tools commit's (job_spec.json tools_commit, itself
# on a backup-private ref), so the tested commit (the manifest commit) may be older than the job script.
GATE_COMMAND = 'python3 gate_job.py'
GATE_SET = [GATE_COMMAND]
GATE_FILES = ('gate_job.py', 'install.lock', 'job_spec.json', 'light_remote.py', 'pin.json')
GATE_TOOL_FILES = {'gate_job.py': 'tools/loop/gate_job.py', 'light_remote.py': 'tools/loop/light_remote.py'}
GATE_TREE_NEEDS = ('scripts/verify_session1.py', 'tools/ordinary_final_run.py')    # in the tested commit
GATE_SPEC_KEYS = ('job', 'tested_commit', 'tools_commit', 'expected_failing', 'gate_seconds_cap')
GATE_RESERVE_SECONDS = 900          # kept inside the minutes cap beside the gate's own cap (weights, environment, pull back)
# The gate kind's pushed rule: the tested commit and the tools commit each lie in the history of some ref under this
# prefix (every ref pushed to backup-private passed the same pre-push history scan), not only the lead branch's, so a
# bound commit on a side branch (negatt4/form) or a scan-clean copy of the tools (gate/tool) can be used.
GATE_PUSHED_PREFIX = 'refs/remotes/backup-private/'
GATE_SHA256 = '1a83e3310cfeff56cdc855caf7f3a256022e7bc1fb3b159bf78f0f89ddf67408'
COMMAND_SETS = (list(COMMANDS), list(COMMANDS) + [STEP_COMMAND], LEAKAGE_SET, GATE_SET)     # a manifest holds exactly one of these
FILE_NAME = re.compile(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}')
WHEEL_NAME = re.compile(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,126}\.whl')
HEX64 = re.compile(r'[0-9a-f]{64}')
HEX40 = re.compile(r'[0-9a-f]{40}')
MAX_FILES = 16
MAX_WHEELS = 40
PUSHED_REF = 'refs/remotes/backup-private/lead/night-20261119'   # every commit pushed there passed the pre-push history scan (seven key patterns)
BUNDLE_REF = 'refs/suite_launch/pin'                          # the temporary local ref the bundle is made from
INSTALLED = ('anthropic==0.95.0', 'httpx==0.27.0')           # the only packages installed, from the shipped wheels
EXIT_INSTALL, EXIT_PYTHON = 7, 6
# File names that look like a key or a credential: none may exist in the run folder or the clone (checked locally
# in the commit's file list before any call, and again on the instance before any test).
KEY_NAME_PATTERNS = ('.env', '.env.*', '*.env', 'secrets.*', 'secret.*', '*credential*', '*api_key*', '*apikey*',
                     'token.txt', 'gdrive_key*', 'CONNECTORS.local*', '*.pem', 'id_rsa*', 'id_ed25519*',
                     'config_gptzero*')
ENV_NAME_REGEX = '(api_?key|secret|token|password|credential)'

# The whole remote command set. Only validated values are filled in: {commit}, {budget} (seconds), {sums} (hash
# lines), {find} (the quoted key-name tests) and {run_lines} (one line per pinned command, each token quoted).
TEMPLATES = (
    "set -u; R=$HOME/suite_run; test -d $R/src || {{ echo 'run folder absent'; exit 3; }}",
    "echo '== platform'; uname -srm; . /etc/os-release 2>/dev/null; echo \"${{PRETTY_NAME:-unknown}}\"; "
    "python3 --version; git --version; df -B1 --output=avail $R | tail -1",
    "keyfiles() {{ find $R \\( {find} \\) 2>/dev/null | wc -l; }}",
    "echo '== key check'; if [ -n \"${{ANTHROPIC_API_KEY+x}}\" ]; then echo 'ANTHROPIC_API_KEY loaded: True'; exit 4; fi; "
    "echo 'ANTHROPIC_API_KEY loaded: False'",
    "N=$(env | cut -d= -f1 | grep -Eic '" + ENV_NAME_REGEX + "'); echo \"credential-like environment names: $N\"; "
    "[ \"$N\" = 0 ] || exit 4",
    "K=$(keyfiles); echo \"key-like file names in the run folder: $K\"; [ \"$K\" = 0 ] || exit 4",
    "echo '== hashes'; cd $R; sha256sum -c <<'SUMS_END' || exit 5\n{sums}SUMS_END",
    "echo '== bundle'; git init -q tree || exit 5; git -C tree bundle verify ../tree.bundle || exit 5; git -C tree fetch -q ../tree.bundle {ref}:refs/heads/pin || exit 5; "
    "git -C tree checkout -q --detach {commit} || exit 5; test \"$(git -C tree rev-parse HEAD)\" = {commit} || exit 5; "
    "echo \"commit {commit} checked out\"",
    "K=$(keyfiles); echo \"key-like file names after the clone: $K\"; [ \"$K\" = 0 ] || exit 4",
    "mkdir -p results; echo '== python'; command -v python3.12 >/dev/null || {{ echo 'python3.12 missing'; exit 6; }}; "
    "python3.12 --version",
    "echo '== venv'; ( python3.12 -m venv $R/venv && $R/venv/bin/pip install -q --no-index --find-links $R/wheels "
    "{installed} && $R/venv/bin/python -c 'import anthropic, httpx; print(anthropic.__version__, httpx.__version__)' ) "
    "> results/install.txt 2>&1 || {{ echo INSTALL_FAILED; tail -n 5 results/install.txt; exit 7; }}; "
    "echo 'installed versions:'; cat results/install.txt",
    "SECONDS=0; B={budget}",
    "run() {{ n=$1; shift; left=$((B - SECONDS)); if [ $left -le 0 ]; then echo 124 > results/$n.rc; "
    "echo 'no time left' > results/$n.err; return; fi; s=$(date +%s.%N); "
    "(cd $R/src && timeout $left env -i HOME=$HOME PATH=$PATH LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 "
    "GEN_API1_TEST_TREE=$R/tree GIT_AUTHOR_NAME=suite GIT_AUTHOR_EMAIL=suite@localhost "
    "GIT_COMMITTER_NAME=suite GIT_COMMITTER_EMAIL=suite@localhost \"$@\") > results/$n.out 2> results/$n.err; rc=$?; e=$(date +%s.%N); "
    "echo $rc > results/$n.rc; echo \"start $s end $e\" > results/$n.time; }}",
    "echo '== tests'",
    "{run_lines}",
    "uname -a > results/platform.txt; python3 --version >> results/platform.txt; $R/venv/bin/python --version >> results/platform.txt; git --version >> results/platform.txt",
    "echo '== done'; ls results",
)
TEMPLATES_SHA256 = 'c53c1b9a0fb1d93d8560d77727f69fd3d1082ae6e8854e5a36e3f57cbe71383a'
PREP_SCRIPT = 'mkdir -p $HOME/suite_run/src $HOME/suite_run/wheels $HOME/suite_run/results'          # the one preparation command


class SuiteRefusal(RuntimeError):
    """A one-line refusal before or around the launch."""


def refuse(condition, message):
    if not condition:
        raise SuiteRefusal(message)


utc = base.utc
sha256_file = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def templates_digest(templates=None, commands=None, patterns=None):
    value = [list(TEMPLATES if templates is None else templates), list(COMMANDS if commands is None else commands), STEP_COMMAND,
             list(KEY_NAME_PATTERNS if patterns is None else patterns), PREP_SCRIPT]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode('utf-8')).hexdigest()


def pinned():
    return templates_digest() == TEMPLATES_SHA256


def leakage_digest_value(command=None, files=None, roleb=None, tree_files=None, needs=None, filesystem=None):
    value = [LEAKAGE_COMMAND if command is None else command, list(LEAKAGE_FILES if files is None else files),
             list(LEAKAGE_ROLEB_FILES if roleb is None else roleb),
             sorted((LEAKAGE_TREE_FILES if tree_files is None else tree_files).items()),
             list(LEAKAGE_TREE_NEEDS if needs is None else needs), base.FILESYSTEM_NAME if filesystem is None else filesystem]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode('utf-8')).hexdigest()


def leakage_pinned():
    return leakage_digest_value() == LEAKAGE_SHA256


def leakage_checks(manifest, source, main, runner=subprocess.run):
    """The leakage-digest kind's own rules, before any provider call: exactly its files (role B's two together or
    not at all), the job script byte for byte the commit's, the commit holding every file the job imports, and the
    pin's install lock and image. Returns (pin image record, roleb)."""
    refuse(leakage_pinned(), 'The leakage kind differs from its pinned digest; it is never run altered')
    names = set(manifest['files'])
    roleb = set(LEAKAGE_ROLEB_FILES) <= names
    refuse(names == set(LEAKAGE_FILES) | (set(LEAKAGE_ROLEB_FILES) if roleb else set()),
           'The leakage kind holds exactly: %s, and optionally both of %s' % (', '.join(LEAKAGE_FILES), ', '.join(LEAKAGE_ROLEB_FILES)))
    commit = manifest['commit']
    refuse(isinstance(commit, str) and HEX40.fullmatch(commit), 'The commit is the full 40 hex hash')
    for name, path in LEAKAGE_TREE_FILES.items():
        shown = runner(['git', '-C', str(main), 'show', '%s:%s' % (commit, path)], capture_output=True, timeout=120,
                       stdin=subprocess.DEVNULL, creationflags=no_window())
        refuse(shown.returncode == 0 and hashlib.sha256(shown.stdout).hexdigest() == manifest['files'][name],
               '%s is not the commit\'s %s byte for byte' % (name, path))
    for path in LEAKAGE_TREE_NEEDS:
        refuse(git(['cat-file', '-e', '%s:%s' % (commit, path)], main, runner).returncode == 0,
               'The commit does not hold %s' % path)
    try:
        pin = json.loads((Path(source) / 'pin.json').read_text(encoding='utf-8'))
        image, lock = pin['image'], pin['install_lock_sha256']
    except (OSError, ValueError, KeyError, TypeError):
        refuse(False, 'pin.json is not a light path pin')
    refuse(lock == manifest['files']['install.lock'], 'install.lock is not the pin\'s install lock')
    refuse(isinstance(image, dict) and image.get('region') == REGION and isinstance(image.get('id'), str),
           'The pin names no image in %s' % REGION)
    try:
        spec = json.loads((Path(source) / 'job_spec.json').read_text(encoding='utf-8'))
        refuse(isinstance(spec, dict) and spec.get('roleb') is roleb, 'job_spec roleb must say %s' % roleb)
        refuse(spec.get('inputs_sha256') == manifest['files']['lead_inputs.tar.gz'], 'job_spec names another inputs archive')
    except (OSError, ValueError):
        refuse(False, 'job_spec.json cannot be read')
    return image, roleb


def gate_digest_value(command=None, files=None, tool_files=None, needs=None, spec_keys=None, reserve=None, filesystem=None):
    value = [GATE_COMMAND if command is None else command, list(GATE_FILES if files is None else files),
             sorted((GATE_TOOL_FILES if tool_files is None else tool_files).items()),
             list(GATE_TREE_NEEDS if needs is None else needs), list(GATE_SPEC_KEYS if spec_keys is None else spec_keys),
             GATE_RESERVE_SECONDS if reserve is None else reserve, base.FILESYSTEM_NAME if filesystem is None else filesystem,
             GATE_PUSHED_PREFIX]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode('utf-8')).hexdigest()


def gate_pushed_ref(commit, main, runner=subprocess.run):
    """(ref, tip) of a backup-private ref whose history holds `commit` (the lead branch's ref first), or (None, None)."""
    found = git(['for-each-ref', '--contains', commit, '--format=%(refname) %(objectname)', GATE_PUSHED_PREFIX], main, runner)
    if found.returncode != 0:
        return None, None
    pairs = [line.split() for line in found.stdout.splitlines() if len(line.split()) == 2]
    pairs = [p for p in pairs if p[0].startswith(GATE_PUSHED_PREFIX) and HEX40.fullmatch(p[1])]
    pairs.sort(key=lambda p: (p[0] != PUSHED_REF, p[0]))
    return (pairs[0][0], pairs[0][1]) if pairs else (None, None)


def gate_pinned():
    return gate_digest_value() == GATE_SHA256


def gate_checks(manifest, source, main, runner=subprocess.run):
    """The gate kind's own rules, before any provider call: exactly its files; job_spec.json names the manifest commit
    as the tested commit and a tools commit on a backup-private ref; gate_job.py and light_remote.py byte for byte that
    tools commit's; the tested commit holding the gate and the runtime check; the gate's own cap inside the minutes
    cap; the pin's install lock and image. Returns the pin image record."""
    refuse(gate_pinned(), 'The gate kind differs from its pinned digest; it is never run altered')
    refuse(set(manifest['files']) == set(GATE_FILES), 'The gate kind holds exactly: %s' % ', '.join(GATE_FILES))
    commit = manifest['commit']
    refuse(isinstance(commit, str) and HEX40.fullmatch(commit), 'The commit is the full 40 hex hash')
    try:
        spec = json.loads((Path(source) / 'job_spec.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        refuse(False, 'job_spec.json cannot be read')
    refuse(isinstance(spec, dict) and set(spec) == set(GATE_SPEC_KEYS), 'job_spec holds exactly: ' + ', '.join(GATE_SPEC_KEYS))
    refuse(spec['tested_commit'] == commit, 'job_spec names another tested commit than the manifest')
    failing = spec['expected_failing']
    refuse(isinstance(failing, list) and all(type(n) is int and n >= 0 for n in failing) and len(set(failing)) == len(failing),
           'job_spec expected_failing is a list of distinct check numbers')
    cap = spec['gate_seconds_cap']
    refuse(type(cap) is int and 600 <= cap <= manifest['minutes_cap'] * 60 - GATE_RESERVE_SECONDS,
           'job_spec gate_seconds_cap is at least 600 and leaves %d s of the minutes cap' % GATE_RESERVE_SECONDS)
    tools = spec['tools_commit']
    refuse(isinstance(tools, str) and HEX40.fullmatch(tools), 'job_spec tools_commit is the full 40 hex hash')
    refuse(git(['cat-file', '-t', tools], main, runner).stdout.strip() == 'commit', 'The tools commit is not in the main repository')
    refuse(gate_pushed_ref(tools, main, runner)[0] is not None,
           'The tools commit is not on any %s ref: its history was not scanned by the pre-push hook' % GATE_PUSHED_PREFIX)
    for name, path in GATE_TOOL_FILES.items():
        shown = runner(['git', '-C', str(main), 'show', '%s:%s' % (tools, path)], capture_output=True, timeout=120,
                       stdin=subprocess.DEVNULL, creationflags=no_window())
        refuse(shown.returncode == 0 and hashlib.sha256(shown.stdout).hexdigest() == manifest['files'][name],
               '%s is not the tools commit\'s %s byte for byte' % (name, path))
    for path in GATE_TREE_NEEDS:
        refuse(git(['cat-file', '-e', '%s:%s' % (commit, path)], main, runner).returncode == 0,
               'The tested commit does not hold %s' % path)
    try:
        pin = json.loads((Path(source) / 'pin.json').read_text(encoding='utf-8'))
        image, lock = pin['image'], pin['install_lock_sha256']
    except (OSError, ValueError, KeyError, TypeError):
        refuse(False, 'pin.json is not a light path pin')
    refuse(lock == manifest['files']['install.lock'], 'install.lock is not the pin\'s install lock')
    refuse(isinstance(image, dict) and image.get('region') == REGION and isinstance(image.get('id'), str),
           'The pin names no image in %s' % REGION)
    return image


def find_expression():
    return ' -o '.join('-iname ' + shlex.quote(p) for p in KEY_NAME_PATTERNS)


def key_like(path):
    name = str(path).replace('\\', '/').rsplit('/', 1)[-1].lower()
    return any(fnmatch.fnmatchcase(name, p.lower()) for p in KEY_NAME_PATTERNS)


def run_script(commit, sums, budget_seconds, commands=None):
    """The one remote script, from the pinned templates and validated values only."""
    refuse(pinned(), 'The remote command set differs from its pinned digest; it is never run altered')
    refuse(isinstance(commit, str) and HEX40.fullmatch(commit), 'Invalid commit')
    refuse(isinstance(budget_seconds, int) and budget_seconds > 0, 'Invalid test budget')
    commands = list(COMMANDS if commands is None else commands)
    refuse(commands in COMMAND_SETS, 'Unknown command: only the pinned commands run')
    lines = ''
    for hexed, name in sums:
        refuse(HEX64.fullmatch(hexed) and (name == 'tree.bundle' or (name.split('/')[0] in ('src', 'wheels')
                                                               and (FILE_NAME.fullmatch(name.split('/')[-1]) or WHEEL_NAME.fullmatch(name.split('/')[-1])))),
               'Invalid hash line')
        lines += '%s  %s\n' % (hexed, name)
    def tokens(command):
        parts = command.split()
        return ['"$R/venv/bin/python"' if i == 0 and t == 'python3' else shlex.quote(t) for i, t in enumerate(parts)]
    run_lines = '; '.join('run %s %s' % ('c%d' % i, ' '.join(tokens(c))) for i, c in enumerate(commands, 1))
    return '\n'.join(t.format(commit=commit, budget=budget_seconds, sums=lines, find=find_expression(), installed=' '.join(INSTALLED), ref=shlex.quote(BUNDLE_REF),
                              run_lines=run_lines) for t in TEMPLATES)


def remote_argument(script):
    """The script travels as base64 text (no quoting problems over ssh); the remote decodes and runs it."""
    return 'echo %s | base64 -d | bash' % base64.b64encode(script.encode('utf-8')).decode('ascii')


# ----------------------------------------------------------------------------------------------- the manifest

def git(args, cwd, runner=subprocess.run):
    done = runner(['git', '-C', str(cwd), *args], capture_output=True, text=True, timeout=600,
                  stdin=subprocess.DEVNULL, creationflags=no_window())
    return done


def inside(path, parent):
    try:
        Path(path).resolve().relative_to(Path(parent).resolve())
        return True
    except ValueError:
        return False


def no_links(path, stop):
    """No part of `path` below `stop` is a link or junction."""
    part, stop = Path(path), Path(stop)
    while part != stop and stop in part.parents:
        refuse(not (os.path.islink(str(part)) or getattr(os.path, 'isjunction', lambda p: False)(str(part))),
               'A link is on the path of %s' % part.name)
        part = part.parent


def listing(source):
    """Every name in the source folder (files, folders, caches alike)."""
    return sorted(p.name for p in Path(source).iterdir())


def read_manifest(path, main, runner=subprocess.run):
    """The manifest, checked against the disk and git. Returns a plan record. Raises SuiteRefusal; no provider call."""
    main = Path(main)
    try:
        manifest = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        refuse(False, 'The manifest cannot be read')
    refuse(isinstance(manifest, dict) and set(manifest) == set(KEYS),
           'The manifest holds exactly: ' + ', '.join(KEYS))
    refuse(isinstance(manifest['name'], str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{0,19}', manifest['name']),
           'The name is lower case letters, digits and hyphens, at most 20')
    refuse(isinstance(manifest['instance_type'], str) and re.fullmatch(r'[a-z0-9_]{1,40}', manifest['instance_type']),
           'Invalid instance type')
    cap = manifest['minutes_cap']
    refuse(type(cap) in (int, float) and math.isfinite(cap) and MIN_MINUTES_CAP <= cap <= MAX_MINUTES_CAP,
           'The minutes cap is a number from %d to %d' % (MIN_MINUTES_CAP, MAX_MINUTES_CAP))
    refuse(manifest['commands'] in COMMAND_SETS, 'Unknown command: the manifest commands must be exactly %s, optionally followed by %s'
           % (' and '.join(COMMANDS), STEP_COMMAND))
    # source folder: under the snapshots folder of the main checkout, no link on the way
    refuse(isinstance(manifest['source_folder'], str), 'Invalid source folder')
    source = (main / manifest['source_folder']).resolve()
    refuse(source.is_dir() and inside(source, main.joinpath(*SNAPSHOT_PARENT)) and source != main.joinpath(*SNAPSHOT_PARENT).resolve(),
           'The source folder is a folder under docs/loop/private/runner_snapshots')
    no_links(main / manifest['source_folder'], main)
    # files: exactly the named ones, each with its hash
    files = manifest['files']
    refuse(isinstance(files, dict) and 0 < len(files) <= MAX_FILES, 'files is an object of 1 to %d names' % MAX_FILES)
    for name, expected in files.items():
        refuse(FILE_NAME.fullmatch(name) is not None, 'Unknown file name %r' % name)
        refuse(isinstance(expected, str) and HEX64.fullmatch(expected), 'The hash of %s is 64 lower case hex' % name)
    present = listing(source)
    extra = [n for n in present if n not in files]
    refuse(not extra, 'Extra file in the source folder (not in the manifest): %s' % ', '.join(extra))
    missing = [n for n in files if n not in present]
    refuse(not missing, 'File named in the manifest is missing: %s' % ', '.join(missing))
    for name, expected in sorted(files.items()):
        item = source / name
        refuse(item.is_file() and not item.is_symlink(), '%s is not a regular file' % name)
        refuse(sha256_file(item) == expected, 'SHA-256 mismatch: %s' % name)
    refuse(isinstance(manifest['wheels_folder'], str), 'Invalid wheels folder')
    wheel_dir = (main / manifest['wheels_folder']).resolve()
    refuse(wheel_dir.is_dir() and inside(wheel_dir, main.joinpath(*RESULTS_PARENT)), 'The wheels folder is a folder under external/s05')
    no_links(main / manifest['wheels_folder'], main)
    wheels = manifest['wheels']
    refuse(isinstance(wheels, dict) and 0 < len(wheels) <= MAX_WHEELS, 'wheels is an object of 1 to %d names' % MAX_WHEELS)
    for name, expected in wheels.items():
        refuse(WHEEL_NAME.fullmatch(name) is not None, 'Unknown wheel name %r' % name)
        refuse(isinstance(expected, str) and HEX64.fullmatch(expected), 'The hash of %s is 64 lower case hex' % name)
    extra = [n for n in listing(wheel_dir) if n not in wheels]
    refuse(not extra, 'Extra file in the wheels folder (not in the manifest): %s' % ', '.join(extra))
    missing = [n for n in wheels if n not in listing(wheel_dir)]
    refuse(not missing, 'Wheel named in the manifest is missing: %s' % ', '.join(missing))
    for name, expected in sorted(wheels.items()):
        refuse((wheel_dir / name).is_file() and not (wheel_dir / name).is_symlink(), '%s is not a regular file' % name)
        refuse(sha256_file(wheel_dir / name) == expected, 'SHA-256 mismatch: %s' % name)
    for command in manifest['commands']:
        refuse(command.split()[1] in files, 'A command names a file the manifest does not hold')
    # commit: a full hash, a commit, an ancestor of HEAD in the main checkout
    commit = manifest['commit']
    refuse(isinstance(commit, str) and HEX40.fullmatch(commit), 'The commit is the full 40 hex hash')
    refuse(git(['cat-file', '-t', commit], main, runner).stdout.strip() == 'commit', 'The commit is not in the main repository')
    pushed_ref = PUSHED_REF
    if manifest['commands'] == GATE_SET:
        # the gate kind: the tested commit may sit on another backup-private branch (attempt 4 on negatt4/form)
        pushed_ref, pushed = gate_pushed_ref(commit, main, runner)
        refuse(pushed_ref is not None, 'The commit is not on any %s ref: its history was not scanned by the pre-push hook'
               % GATE_PUSHED_PREFIX)
    else:
        refuse(git(['merge-base', '--is-ancestor', commit, 'HEAD'], main, runner).returncode == 0,
               'The commit is not an ancestor of the main checkout HEAD (a sanity check beside the pushed-ref rule)')
        pushed = git(['rev-parse', '--verify', '-q', PUSHED_REF + '^{commit}'], main, runner).stdout.strip()
        refuse(HEX40.fullmatch(pushed) is not None, 'The pushed ref %s does not exist here' % PUSHED_REF)
        refuse(git(['merge-base', '--is-ancestor', commit, pushed], main, runner).returncode == 0,
               'The commit is not an ancestor of %s (%s): its history was not scanned by the pre-push hook' % (PUSHED_REF, pushed[:12]))
    tree = git(['ls-tree', '-r', '--name-only', commit], main, runner)
    refuse(tree.returncode == 0, 'The commit file list cannot be read')
    hits = [n for n in tree.stdout.splitlines() if key_like(n)]
    refuse(not hits, '%d file name(s) in the commit look like a key or credential (first: %s)' % (len(hits), hits[0] if hits else ''))
    # results folder: under external/s05 of the main checkout
    refuse(isinstance(manifest['results_dir'], str), 'Invalid results folder')
    results = (main / manifest['results_dir']).resolve()
    refuse(inside(results, main.joinpath(*RESULTS_PARENT)) and results != main.joinpath(*RESULTS_PARENT).resolve(),
           'The results folder is a folder under external/s05')
    no_links(main / manifest['results_dir'], main)
    kind, image, roleb = ('leakage-digest' if manifest['commands'] == LEAKAGE_SET else 'gate' if manifest['commands'] == GATE_SET
                          else 'suite'), None, None
    if kind == 'leakage-digest':
        image, roleb = leakage_checks(manifest, source, main, runner)
    elif kind == 'gate':
        image = gate_checks(manifest, source, main, runner)
    return dict(manifest, source=str(source), results=str(results), file_hashes=dict(sorted(files.items())),
                wheel_hashes=dict(sorted(wheels.items())), wheel_dir=str(wheel_dir), pushed_ref=pushed_ref, pushed_sha=pushed,
                commit_files=len(tree.stdout.splitlines()), kind=kind, pin_image=image, roleb=roleb)


def end_time(provider, iid, recovered, clock):
    """The confirmed end: the termination's confirmation when there is an instance; with none, only when the
    inventory could be read to show there is none (an unreadable inventory is NOT a confirmation)."""
    if iid:
        return base.terminate_confirmed(provider, iid, clock)
    return clock.time() if recovered else None


def sums_for(plan, bundle):
    return ([(h, 'src/' + n) for n, h in plan['file_hashes'].items()]
            + [(h, 'wheels/' + n) for n, h in plan['wheel_hashes'].items()] + [(bundle['sha256'], 'tree.bundle')])


def make_bundle(plan, main, runner=subprocess.run):
    """git bundle create of the pinned commit and its history only (never HEAD, which may hold unscanned commits):
    a temporary local ref at the manifest commit is bundled, verified, checked (the bundle's one tip is the manifest
    commit) and then that one ref is deleted with git update-ref -d. Returns the bundle's path and SHA-256."""
    commit = plan['commit']
    folder = Path(plan['results']) / 'bundle'
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / ('%s.bundle' % commit[:12])
    refuse(git(['rev-parse', '--verify', '-q', BUNDLE_REF], main, runner).returncode != 0,
           'The temporary ref %s already exists' % BUNDLE_REF)
    set_ref = git(['update-ref', BUNDLE_REF, commit], main, runner)
    refuse(set_ref.returncode == 0, 'The temporary bundle ref could not be made')
    try:
        if not target.exists():
            made = git(['bundle', 'create', str(target), BUNDLE_REF], main, runner)
            refuse(made.returncode == 0 and target.is_file(), 'git bundle create failed')
        verified = git(['bundle', 'verify', str(target)], main, runner)
        refuse(verified.returncode == 0, 'git bundle verify failed')
        heads = git(['bundle', 'list-heads', str(target)], main, runner).stdout.split()
        refuse(heads == [commit, BUNDLE_REF], 'The bundle tip is not the manifest commit (only %s is allowed)' % BUNDLE_REF)
    finally:
        git(['update-ref', '-d', BUNDLE_REF], main, runner)
    return dict(path=str(target), sha256=sha256_file(target), bytes=target.stat().st_size, tip=commit)


# ----------------------------------------------------------------------------------------------- money

def worst_case(minutes_cap, rate):
    """Minutes cap times the price, and the guard's forecast (that times the 1.3 forecast factor)."""
    return dict(raw_usd=round(minutes_cap / 60.0 * rate, 4), forecast_usd=round(guard.forecast_usd(minutes_cap, rate), 4))


def money_refusals(forecast, limits=None):
    """The step limit (D-708): a forecast above the per-step pre-approval is refused here (it goes to the operator)."""
    limits = limits or guard.read_spend_limits()
    try:
        guard.step_rule(forecast, limits)
    except guard.GuardRefusal as exc:
        refuse(False, str(exc))
    return limits


def local_rate(main, instance_type):
    """The dry run's price: the newest local provider inventory, through step_cost's own reader."""
    path = step_cost.newest_inventory(step_cost.inventory_candidates(main))
    refuse(path is not None, 'No local provider inventory to price the dry run from')
    try:
        inventory = step_cost.read_json(path, 'provider inventory')
        rate, regions = step_cost.hourly_rate(inventory, instance_type)
        age = (datetime.now(timezone.utc) - step_cost.observed(inventory)).total_seconds() / 86400
    except step_cost.StepCostError as exc:
        refuse(False, str(exc))
    return rate, regions, Path(path).name, round(age, 2)


def dry_run(manifest_path, main=None, runner=subprocess.run):
    """Everything up to the first provider call. Returns the plan lines (the bundle is made locally)."""
    main = Path(shared_paths.main_checkout() if main is None else main)
    plan = read_manifest(manifest_path, main, runner)
    rate, regions, inventory, age = local_rate(main, plan['instance_type'])
    refuse(REGION in regions, '%s has no capacity in %s in the local inventory' % (plan['instance_type'], REGION))
    cost = worst_case(plan['minutes_cap'], rate)
    limits = money_refusals(cost['forecast_usd'])
    bundle = make_bundle(plan, main, runner)
    script = run_script(plan['commit'], sums_for(plan, bundle), 1)
    lines = ['dry run, no provider call',
             'manifest %s, commit %s, kind %s%s' % (plan['name'], plan['commit'], plan['kind'], (
                 ' (pin image %s, file system %s attached, role B sealed inputs %s, leakage kind digest ok)'
                 % (plan['pin_image']['id'], base.FILESYSTEM_NAME, 'included' if plan['roleb'] else 'not included'))
                 if plan['kind'] == 'leakage-digest' else
                 ' (pin image %s, file system %s attached, tools commit byte for byte, gate kind digest ok)'
                 % (plan['pin_image']['id'], base.FILESYSTEM_NAME) if plan['kind'] == 'gate' else ''),
             'files %d, every SHA-256 matches, no extra file; commands %d: %s' % (
                 len(plan['file_hashes']), len(plan['commands']), '; '.join(plan['commands'])),
             'commit file list: %d names, none key-like; commit is an ancestor of %s (%s)' % (
                 plan['commit_files'], plan['pushed_ref'], plan['pushed_sha']),
             'wheels %d (%d bytes), every SHA-256 matches, installed from the shipped files only: %s' % (
                 len(plan['wheel_hashes']), sum((Path(plan['wheel_dir']) / n).stat().st_size for n in plan['wheel_hashes']),
                 ' '.join(INSTALLED)),
             'bundle %s: %d bytes, sha256 %s, git bundle verify ok' % (Path(bundle['path']).name, bundle['bytes'], bundle['sha256']),
             'instance %s in %s, minutes cap %g, price %.4f USD/h from %s (%.2f days old)' % (
                 plan['instance_type'], REGION, plan['minutes_cap'], rate, inventory, age),
             'worst case %.4f USD (cap x price); guard forecast %.4f USD (x%.1f); step limit %.2f USD (%s): within' % (
                 cost['raw_usd'], cost['forecast_usd'], guard.FORECAST_FACTOR, limits['step_preapproved_usd'],
                 limits['decision']),
             'remaining-spend limit and the ledger are checked by the guard at the launch itself',
             'remote script %d bytes, pinned digest ok; hashes for %d uploads' % (len(script.encode('utf-8')),
                                                                                  len(sums_for(plan, bundle)))]
    for name, expected in plan['file_hashes'].items():
        lines.append('  %s %s' % (expected, name))
    return lines


# ----------------------------------------------------------------------------------------------- the launch

def execute(manifest_path, *, main=None, provider=None, ssh=None, keygen=None, clock=time, ledger=None, reaped=None,
            spend_store=None, key_dir=None, keep_awake=base.awake, now_name=None, runner=subprocess.run,
            bundler=None, limits=None):
    """The one launch. Refusals before the intent line raise; after it, every failure is recorded and the
    instance is still terminated and the ledger closed."""
    main = Path(shared_paths.main_checkout() if main is None else main)
    plan = read_manifest(manifest_path, main, runner)            # every hash and name, before any provider call
    bundle = (bundler or make_bundle)(plan, main, runner)
    sums = sums_for(plan, bundle)
    run_script(plan['commit'], sums, 1)                           # the pin and the values, before any provider call
    cap_minutes = float(plan['minutes_cap'])
    deadline_minutes = cap_minutes + STOP_RESERVE_MINUTES
    ledger = Path(guard.reaper_ledgers()[0] if ledger is None else ledger)
    guard.require_reaped(ledger, reaped)
    name = guard.instance_name('suite-%s-%s' % (plan['name'], now_name or datetime.now(timezone.utc).strftime('%Y%m%dt%H%M%S')))
    provider = base.real_provider() if provider is None else provider
    ssh = base.ssh_run if ssh is None else ssh
    keygen = base.generate_key if keygen is None else keygen
    guard.refuse_foreign_inventory(provider.request('instances')['data'])
    rows = [x for x in provider.request('instance-types')['data'] if x['metadata'].get('type') == plan['instance_type']]
    refuse(len(rows) == 1 and REGION in (rows[0].get('regions') or []) and rows[0].get('architecture') == 'x86_64'
           and type(rows[0]['metadata'].get('hourly_rate')) in (int, float) and rows[0]['metadata']['hourly_rate'] > 0,
           '%s has no capacity in %s now' % (plan['instance_type'], REGION))
    kind, rate = plan['instance_type'], float(rows[0]['metadata']['hourly_rate'])
    cost = worst_case(cap_minutes, rate)
    forecast = guard.forecast_usd(cap_minutes, rate)
    limits = money_refusals(forecast, limits)
    images = [i for i in provider.request('images')['data']
              if i.get('region') == REGION and i.get('family') == IMAGE_FAMILY and i.get('architecture') == 'x86_64']
    refuse(images, 'No %s image in %s' % (IMAGE_FAMILY, REGION))
    image = sorted(images, key=lambda i: str(i.get('version')))[-1]
    attach = {}
    if plan['kind'] in ('leakage-digest', 'gate'):
        # the light path's pinned image (its Python is the pin's) and the persistent file system (the asset archive)
        image = next((i for i in images if i.get('id') == plan['pin_image']['id']), None)
        refuse(image is not None, 'The pin\'s image %s is not offered in %s now' % (plan['pin_image']['id'], REGION))
        attach = dict(file_system_names=[base.FILESYSTEM_NAME])
    folder = Path(plan['results']) / name
    keys = Path(tempfile.mkdtemp(prefix='suite-launch-') if key_dir is None else key_dir)
    identity = keys / 'ssh_identity'
    refuse(not identity.exists() and not Path(str(identity) + '.pub').exists(), 'Temporary key path occupied')
    run = dict(instance_name=name, purpose=PURPOSE, type=kind, region=REGION, price_usd_per_hour=rate,
               worst_case_usd=cost['raw_usd'], forecast_usd=round(forecast, 4), minutes_cap=cap_minutes,
               commit=plan['commit'], bundle_sha256=bundle['sha256'], file_hashes=plan['file_hashes'], phases=[])
    lock = guard.acquire_lock(ledger)
    registration = iid = None
    intent = launch_line = held = False
    start = deadline = None
    try:
        inventory = provider.request('instances')['data']
        decision = guard.check(ledgers=[ledger], forecast_minutes=cap_minutes, hourly_rate=rate,
                               storage_forecast_usd=0.0, now_epoch=clock.time(), reserve_minutes=STOP_RESERVE_MINUTES,
                               provider_names=guard.loop_inventory(inventory), instance_type=kind, reaped=reaped,
                               spend_store=spend_store, spend_limits=limits)
        cap = min(limits['step_preapproved_usd'], decision['cap_usd'])
        base.own_cap_refusal(forecast, cap)
        run.update(cap_usd=round(cap, 4), budget=decision)
        # LOOP-LAUNCH-A: status and inventory read again right before the launch; a dearer price or a type that
        # is gone refuses (the forecast was made on the first reading)
        guard.refuse_foreign_inventory(provider.request('instances')['data'])
        again = [x for x in provider.request('instance-types')['data'] if x['metadata'].get('type') == kind]
        refuse(len(again) == 1 and REGION in (again[0].get('regions') or [])
               and type(again[0]['metadata'].get('hourly_rate')) in (int, float)
               and 0 < again[0]['metadata']['hourly_rate'] <= rate,
               'The price or the availability of %s changed since the forecast' % kind)
        folder.mkdir(parents=True, exist_ok=False)
        public = keygen(identity, name)
        registration = provider.request('ssh-keys', dict(name=name, public_key=public))['data'][0]
        start = clock.time()
        deadline = start + min(deadline_minutes * 60, cap / rate * 3600)
        common = dict(instance_name=name, type=kind, region=REGION, price_usd_per_hour=rate, purpose=PURPOSE,
                      forecast_usd=round(forecast, 4), cap_usd=round(cap, 4))
        base.record(ledger, 'launch_intent', time_utc=utc(start), launch_requested_utc=utc(start),
                    deadline_utc=utc(deadline), **common)
        intent = True
    finally:
        guard.release_lock(lock)
        if not intent and registration is not None:
            try:
                provider.request('ssh-keys/' + registration['id'], method='DELETE')
            except Exception:
                pass
            registration = None
        if not intent:
            for path in (identity, Path(str(identity) + '.pub'), keys / 'known_hosts'):
                Path(path).unlink(missing_ok=True)      # the launcher's own temporary key files only
    status = 'failed'
    try:
        held = bool(keep_awake('hold'))
        launched = provider.request('instance-operations/launch', dict(
            region_name=REGION, instance_type_name=kind, ssh_key_names=[registration['name']], quantity=1,
            name=name, image={'id': image['id']}, **attach))['data']
        iid = launched['instance_ids'][0]
        base.record(ledger, 'launch', time_utc=utc(clock.time()), launch_requested_utc=utc(start), instance_id=iid,
                    deadline_utc=utc(deadline), **common)
        launch_line = True
        while True:
            state = provider.instance(iid)
            if state.get('status') == 'active' and state.get('public_ip'):
                break
            refuse(clock.time() - start < ACTIVATION_SECONDS, 'Activation timeout')
            clock.sleep(5)
        refuse(float(state.get('hourly_rate', rate)) == rate, 'The activated price differs from the selected price')
        options = ['-F', 'none', '-o', 'ForwardAgent=no', '-i', str(identity), '-o', 'IdentitiesOnly=yes', '-o', 'BatchMode=yes',
                   '-o', 'StrictHostKeyChecking=accept-new', '-o', 'UserKnownHostsFile=' + str(keys / 'known_hosts'),
                   '-o', 'ConnectTimeout=10', '-o', 'ServerAliveInterval=15', '-o', 'ServerAliveCountMax=2']
        target = 'ubuntu@' + state['public_ip']
        sshv = ['ssh', *options, target]
        for attempt in range(SSH_ATTEMPTS):
            try:
                ready = ssh(sshv + ['true'], 20).returncode == 0
            except subprocess.TimeoutExpired:
                ready = False
            run['phases'].append(dict(phase='ssh_ready', attempt=attempt, ready=ready))
            if ready:
                break
            clock.sleep(5)
        else:
            refuse(False, 'ssh not ready')

        def room(reserve):
            left = int(deadline - reserve - clock.time())
            refuse(left > 0, 'The deadline leaves no time')
            return left

        step = ssh(sshv + [PREP_SCRIPT], min(120, room(STOP_RESERVE_MINUTES * 60)))
        refuse(step.returncode == 0, 'The run folder could not be prepared')
        uploads = [str(Path(plan['source']) / n) for n in plan['file_hashes']]
        began = clock.time()
        up = ssh(['scp', '-q', *options, *uploads, target + ':suite_run/src/'], min(TRANSFER_SECONDS, room(STOP_RESERVE_MINUTES * 60)))
        refuse(up.returncode == 0, 'The files could not be uploaded')
        up = ssh(['scp', '-q', *options, *[str(Path(plan['wheel_dir']) / n) for n in plan['wheel_hashes']],
                  target + ':suite_run/wheels/'], min(TRANSFER_SECONDS, room(STOP_RESERVE_MINUTES * 60)))
        refuse(up.returncode == 0, 'The wheels could not be uploaded')
        up = ssh(['scp', '-q', *options, bundle['path'], target + ':suite_run/tree.bundle'],
                 min(TRANSFER_SECONDS, room(STOP_RESERVE_MINUTES * 60)))
        refuse(up.returncode == 0, 'The bundle could not be uploaded')
        run['phases'].append(dict(phase='upload', seconds=round(clock.time() - began, 1)))
        budget = room(STOP_RESERVE_MINUTES * 60 + PULLBACK_SECONDS)
        script = run_script(plan['commit'], sums, budget, plan['commands'])
        began = clock.time()
        try:
            done = ssh(sshv + [remote_argument(script)], budget + 60)
        except subprocess.TimeoutExpired:
            done = None
            run['phases'].append(dict(phase='run', timed_out=True))
        if done is not None:
            out, err = done.stdout or b'', done.stderr or b''
            run['phases'].append(dict(phase='run', returncode=done.returncode, seconds=round(clock.time() - began, 1),
                                      stdout_bytes=len(out), stderr_bytes=len(err)))
            hits = credential_locations(out + err, 'run')
            refuse(not hits, 'Possible credential in the run output; output withheld')
            Path(folder, 'run_stdout.txt').write_bytes(out)
            Path(folder, 'run_stderr.txt').write_bytes(err)
            run['remote_returncode'] = done.returncode
        back = Path(folder, 'results')
        back.mkdir()
        got = ssh(['scp', '-q', '-r', *options, target + ':suite_run/results/.', str(back)],
                  min(TRANSFER_SECONDS, max(60, int(deadline - clock.time()))))
        run['phases'].append(dict(phase='pullback', returncode=got.returncode))
        codes = {}
        for rc in sorted(back.glob('*.rc')):
            codes[rc.stem] = rc.read_text(encoding='utf-8', errors='replace').strip()
        run['test_exit_codes'] = codes
        scan = []
        for item in back.glob('*'):
            scan += credential_locations(item.read_bytes(), item.name)
        run['credential_scan_hits_in_results'] = len(scan)
        if done is not None and done.returncode == EXIT_INSTALL:
            status = 'INSTALL_FAILED'     # its own outcome, not a test failure
        refuse(done is not None and done.returncode == 0, 'The remote script exited %s (see run_stdout.txt)'
               % (done.returncode if done is not None else 'by timeout'))
        refuse(got.returncode == 0 and len(codes) == len(plan['commands']), 'The results did not come back whole')
        status = 'ran'
    except Exception as exc:
        run['failure'] = dict(error_type=type(exc).__name__,
                              message=str(exc) if isinstance(exc, (SuiteRefusal, base.ListingRefusal, guard.GuardRefusal)) else 'see phases')
    finally:
        recovered = True
        if iid is None:
            try:
                matches = [x for x in provider.request('instances')['data'] if x.get('name') == name]
                refuse(len(matches) <= 1, 'Ambiguous launch recovery')
                if matches:
                    iid = matches[0]['instance_id']
            except Exception as exc:
                recovered = False
                run['recovery_failure'] = type(exc).__name__
        end = end_time(provider, iid, recovered, clock)
        run['termination_confirmed'] = end is not None
        if recovered and end is not None:
            try:
                if iid and not launch_line:
                    base.record(ledger, 'launch', time_utc=utc(end), launch_requested_utc=utc(start), instance_id=iid,
                                deadline_utc=utc(deadline), **common)
                if iid:
                    minutes = max(0, math.ceil((end - start) / 60))
                    base.record(ledger, 'termination', time_utc=utc(end), launch_requested_utc=utc(start), instance_id=iid,
                                actual_minutes=minutes, actual_cost=round(rate * minutes / 60, 4), **common)
                    run.update(actual_minutes=minutes, actual_cost=round(rate * minutes / 60, 4))
            except Exception as exc:
                run['ledger_close_failure'] = type(exc).__name__
        if held:
            keep_awake('release')
        try:
            provider.request('ssh-keys/' + registration['id'], method='DELETE')
            run['ssh_key_removed'] = all(k.get('id') != registration['id'] for k in provider.request('ssh-keys')['data'])
        except Exception as exc:
            run['ssh_key_removed'] = False
            run['ssh_key_failure'] = type(exc).__name__
        for path in (identity, Path(str(identity) + '.pub'), keys / 'known_hosts'):
            Path(path).unlink(missing_ok=True)       # the launcher's own temporary key files only
        try:
            left = [x for x in provider.request('instances')['data']
                    if (iid and x.get('instance_id') == iid) or x.get('name') == name]
            run['own_instance_absent'] = not [x for x in left if x.get('status') != 'terminated']
        except Exception as exc:
            run['own_instance_absent'] = None
            run['inventory_failure'] = type(exc).__name__
        run.update(status=status, instance_id=iid, requested_utc=utc(start), deadline_utc=utc(deadline))
        base.save(folder, 'run.json', run)
    return dict(run, folder=str(folder))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], allow_abbrev=False)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--execute', action='store_true', help='launch; without it only the plan is printed')
    args = parser.parse_args(argv)
    try:
        if not args.execute:
            print('\n'.join(dry_run(args.manifest)))
            return 0
        result = execute(args.manifest)
    except (SuiteRefusal, base.ListingRefusal, guard.GuardRefusal, shared_paths.MainCheckoutError) as exc:
        print('refused: ' + str(exc))
        return 2
    print('%s on %s at %.2f USD/h: %s; termination confirmed: %s; billed %s min, %s USD; test exit codes %s; folder %s' % (
        result['instance_name'], result['type'], result['price_usd_per_hour'], result['status'],
        result['termination_confirmed'], result.get('actual_minutes'), result.get('actual_cost'),
        result.get('test_exit_codes'), result['folder']))
    if result.get('failure'):
        print('failure: %s %s' % (result['failure']['error_type'], result['failure']['message']))
    if not result['termination_confirmed']:
        print('TERMINATION NOT CONFIRMED: the ledger stays open and the reaper ends the instance at its deadline')
        return 2
    return 0 if result['status'] == 'ran' else 1


if __name__ == '__main__':
    raise SystemExit(main())
