"""Proofs for tools/loop/suite_launch.py (D-1060), on fixtures only: a temporary git repository and snapshot folder,
a fake provider, a fake ssh and scp, a fake key generator and a fake clock; no network, no real ledger, no instance.
Each proof is run as built (passes), neutralised (must fail), restored (passes again). The key-present proof also runs
the real remote script under a local bash when one is found.

    py -3.12 -X utf8 tools/loop/suite_launch_checks.py                     # every proof
    py -3.12 -X utf8 tools/loop/suite_launch_checks.py proof_gate_kind     # one proof (the gate kind: proof_gate_kind,
                                                                           # proof_gate_job, proof_gate_launch; D-1177)
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import suite_launch as su  # noqa: E402
import fs_listing_checks as fc  # noqa: E402  (its fake provider, clock and ledger helpers are reused)

STATE = {}


class FakeProvider(fc.FakeProvider):
    """fs_listing's fake, with a launch that attaches no file system (this launcher attaches none)."""

    def request(self, endpoint, body=None, method=None):
        if endpoint == 'instance-operations/launch':
            self.calls.append(endpoint)
            assert 'file_system_names' not in body and body['quantity'] == 1, body
            self.launch_body, self.name = body, body['name']
            self.ledger_at_launch = fc.rows(self.ledger)
            self.status = 'booting'
            return {'data': dict(instance_ids=[fc.IID])}
        return super().request(endpoint, body, method)


class FakeSsh:
    def __init__(self, remote_rc=0):
        self.remote_rc, self.calls, self.scripts, self.uploads = remote_rc, [], [], []

    def __call__(self, argv, timeout):
        self.calls.append(argv[0])
        assert argv[0] in ('ssh', 'scp'), argv
        if argv[0] == 'scp':
            dest = argv[-1]
            if dest.startswith('ubuntu@'):
                self.uploads.append(dest)
                return subprocess.CompletedProcess(argv, 0, b'', b'')
            Path(dest).mkdir(parents=True, exist_ok=True)       # the pull back
            if self.remote_rc == 0:
                for n in ('c1', 'c2'):
                    Path(dest, n + '.rc').write_text('0\n')
                    Path(dest, n + '.out').write_text('PASS 1 of 1\n')
                Path(dest, 'platform.txt').write_text('Linux fixture\n')
            return subprocess.CompletedProcess(argv, 0, b'', b'')
        command = argv[-1]
        if command == 'true' or command == su.PREP_SCRIPT:
            return subprocess.CompletedProcess(argv, 0, b'', b'')
        assert command.startswith('echo ') and command.endswith('| base64 -d | bash'), command
        self.scripts.append(base64.b64decode(command.split()[1]).decode('utf-8'))
        return subprocess.CompletedProcess(argv, self.remote_rc, b'== platform\nLinux\n', b'')


def git(repo, *args):
    done = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True, creationflags=su.no_window())
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


def fixture(base, minutes_cap=75):
    """A fake main checkout (a git repository with one commit), a snapshot folder and a manifest."""
    main = base / 'main'
    main.mkdir()
    git(main, 'init', '-q')
    git(main, 'config', 'user.email', 'fixture@example.invalid')
    git(main, 'config', 'user.name', 'fixture')
    (main / 'tools').mkdir()
    (main / 'tools' / 'one.py').write_text('x = 1\n')
    git(main, 'add', 'tools/one.py')
    git(main, 'commit', '-q', '-m', 'fixture')
    commit = git(main, 'rev-parse', 'HEAD')
    git(main, 'update-ref', su.PUSHED_REF, commit)      # the pushed, scanned history
    snap = main / 'docs' / 'loop' / 'private' / 'runner_snapshots' / 'day' / 'S'
    snap.mkdir(parents=True)
    files = {}
    for name, text in (('test_launch.py', 'print(1)\n'), ('test_close_killed.py', 'print(2)\n'), ('README.txt', 'r\n')):
        (snap / name).write_bytes(text.encode())
        files[name] = hashlib.sha256(text.encode()).hexdigest()
    STATE['hashes'] = dict(files)
    wheels = main / 'external' / 's05' / 'RENTED' / 'wheels'
    wheels.mkdir(parents=True)
    (wheels / 'a-1-py3-none-any.whl').write_bytes(b'wheel one\n')
    manifest = dict(name='fixture', wheels_folder='external/s05/RENTED/wheels',
                    wheels={'a-1-py3-none-any.whl': hashlib.sha256(b'wheel one\n').hexdigest()}, source_folder='docs/loop/private/runner_snapshots/day/S', files=files,
                    commands=list(su.COMMANDS), instance_type='gpu_1x_a10', minutes_cap=minutes_cap, commit=commit,
                    results_dir='external/s05/RENTED/results')
    path = base / 'manifest.json'
    path.write_text(json.dumps(manifest))
    inv = main / 'external' / 's05' / 'X' / 'inputs'
    inv.mkdir(parents=True)
    (inv / 'provider_inventory.json').write_text(json.dumps(dict(
        observed_at=su.utc(__import__('time').time()),
        instance_types=[dict(metadata=dict(type='gpu_1x_a10', hourly_rate=0.75), regions=['us-east-1'])])))
    return main, path, manifest, snap


def launch(base, ssh=None, provider=None, manifest_edit=None, **kw):
    main, path, manifest, snap = fixture(base)
    if manifest_edit:
        manifest_edit(manifest, snap)
        path.write_text(json.dumps(manifest))
    ledger = base / 'budget_ledger.jsonl'
    fc.open_ledger(ledger)
    provider = FakeProvider(ledger) if provider is None else provider
    ssh = FakeSsh() if ssh is None else ssh
    keys = base / 'keys'
    keys.mkdir()
    result = su.execute(path, main=main, provider=provider, ssh=ssh, keygen=fc.fake_keygen, clock=fc.Clock(),
                        ledger=ledger, reaped=[ledger], key_dir=keys, keep_awake=lambda action: False,
                        now_name='20261128t100000', **kw)
    return result, provider, ssh, ledger


def refused(fn, text):
    try:
        fn()
    except su.SuiteRefusal as exc:
        assert text in str(exc), str(exc)
        return
    raise AssertionError('not refused: ' + text)


def local_bash():
    exe = shutil.which('bash')
    if not exe:
        return None
    try:
        ok = subprocess.run([exe, '-c', 'echo ok'], capture_output=True, text=True, timeout=30, creationflags=su.no_window())
    except Exception:
        return None
    return exe if ok.stdout.strip() == 'ok' else None


def proof_happy_path(base):
    result, provider, ssh, ledger = launch(base)
    assert result['status'] == 'ran', result
    assert fc.events(ledger) == ['launch_intent', 'launch', 'termination'], fc.events(ledger)
    assert [r['event'] for r in provider.ledger_at_launch if r['event'] != 'budget_open'] == ['launch_intent']
    intent = [r for r in fc.rows(ledger) if r['event'] == 'launch_intent'][0]
    assert intent['purpose'] == 'suite-run' and intent['instance_name'].startswith('shimmer-loop-suite-fixture-'), intent
    assert provider.status == 'terminated' and provider.keys == [] and result['termination_confirmed']
    assert result['test_exit_codes'] == {'c1': '0', 'c2': '0'}, result['test_exit_codes']
    assert len(ssh.uploads) == 3 and len(ssh.scripts) == 1
    script = ssh.scripts[0]
    assert script.index('loaded: False') < script.index("echo '== tests'") < script.index('run c1 "$R/venv/bin/python" test_launch.py')
    assert 'run c2 "$R/venv/bin/python" test_close_killed.py' in script and 'env -i' in script and 'ANTHROPIC' not in ssh.uploads[0]
    assert 'rm ' not in script and 'rm -' not in script, 'the remote script deletes nothing'
    assert (Path(result['folder']) / 'results' / 'platform.txt').is_file()


def proof_hash_mismatch(base):
    main, path, manifest, snap = fixture(base)
    (snap / 'test_launch.py').write_text('print("changed")\n')
    provider = FakeProvider(base / 'l.jsonl')
    refused(lambda: su.execute(path, main=main, provider=provider, ssh=FakeSsh()), 'SHA-256 mismatch')
    assert provider.calls == []
    refused(lambda: su.dry_run(path, main), 'SHA-256 mismatch')


def proof_extra_file(base):
    main, path, manifest, snap = fixture(base)
    (snap / 'extra.py').write_text('print(3)\n')
    provider = FakeProvider(base / 'l.jsonl')
    refused(lambda: su.execute(path, main=main, provider=provider, ssh=FakeSsh()), 'Extra file')
    assert provider.calls == []
    (snap / 'extra.py').unlink()
    (snap / '__pycache__').mkdir()
    refused(lambda: su.read_manifest(path, main), 'Extra file')


def proof_unknown_command(base):
    main, path, manifest, snap = fixture(base)
    manifest['commands'] = ['python3 test_launch.py', 'python3 README.txt']
    path.write_text(json.dumps(manifest))
    provider = FakeProvider(base / 'l.jsonl')
    refused(lambda: su.execute(path, main=main, provider=provider, ssh=FakeSsh()), 'Unknown command')
    assert provider.calls == []
    manifest['commands'] = ['python3 test_launch.py']
    path.write_text(json.dumps(manifest))
    refused(lambda: su.read_manifest(path, main), 'Unknown command')
    refused(lambda: su.run_script('a' * 40, [], 5, commands=['bash -c id']), 'Unknown command')


def proof_over_cap(base):
    ledger = base / 'budget_ledger.jsonl'
    fc.open_ledger(ledger)
    # the rate puts the 75 minute forecast at 1.5 times the declared per-step pre-approval, read from
    # config/loop_spend_limits.json at call time (50 USD since D-1127; was a fixed 4.0 USD/h against 5 USD)
    step = su.guard.read_spend_limits()['step_preapproved_usd']
    provider = FakeProvider(ledger, rate=1.5 * step / (75 / 60 * su.guard.FORECAST_FACTOR))
    main, path, manifest, snap = fixture(base)
    refused(lambda: su.execute(path, main=main, provider=provider, ssh=FakeSsh(), keygen=fc.fake_keygen,
                               clock=fc.Clock(), ledger=ledger, reaped=[ledger], keep_awake=lambda a: False),
            'per-step pre-approval')
    assert 'instance-operations/launch' not in provider.calls and fc.events(ledger) == []
    for cap in (14, 121, 'x', float('nan')):
        manifest['minutes_cap'] = cap
        path.write_text(json.dumps(manifest))
        refused(lambda: su.read_manifest(path, main), 'minutes cap')


def proof_key_present(base):
    # (1) the instance refuses before any test: remote exit 4, instance still terminated, ledger closed
    result, provider, ssh, ledger = launch(base, ssh=FakeSsh(remote_rc=4))
    assert result['status'] == 'failed' and result.get('test_exit_codes') == {}, result
    assert provider.status == 'terminated' and fc.events(ledger) == ['launch_intent', 'launch', 'termination']
    # (2) the real remote script under a local bash, when one is found
    bash = local_bash()
    assert bash, 'no local bash to run the real remote script'
    home = base / 'home'
    (home / 'suite_run' / 'src').mkdir(parents=True)
    script = su.run_script('a' * 40, [('0' * 64, 'src/test_launch.py')], 60)
    home_text = str(home).replace('\\', '/')

    def remote(extra_env=None):
        env = dict(PATH=os.environ.get('PATH', ''), HOME=home_text, **(extra_env or {}))
        return subprocess.run([bash, '-s'], input=script, capture_output=True, text=True, env=env, timeout=120,
                              creationflags=su.no_window())
    clean = remote()
    assert 'ANTHROPIC_API_KEY loaded: False' in clean.stdout and clean.returncode == 5, (clean.returncode, clean.stdout)
    keyed = remote(dict(ANTHROPIC_API_KEY='fxv-9q7z'))
    assert keyed.returncode == 4 and 'ANTHROPIC_API_KEY loaded: True' in keyed.stdout, (keyed.returncode, keyed.stdout)
    assert 'fxv-9q7z' not in keyed.stdout + keyed.stderr
    named = remote(dict(MY_SECRET_THING='x'))
    assert named.returncode == 4 and 'credential-like environment names: 1' in named.stdout, named.stdout
    (home / 'suite_run' / 'src' / 'secrets.env').write_text('x\n')
    filed = remote()
    assert filed.returncode == 4 and 'key-like file names in the run folder: 1' in filed.stdout, filed.stdout
    assert "== tests" not in filed.stdout and "== tests" not in keyed.stdout
    check = subprocess.run([bash, '-n'], input=su.run_script('a' * 40, [('0' * 64, 'src/x')], 60), capture_output=True,
                           text=True, creationflags=su.no_window())
    assert check.returncode == 0, check.stderr
    # (3) a key-like file name in the pinned commit refuses before any call
    main, path, manifest, snap = fixture(base / 'second' if (base / 'second').mkdir() is None else base)
    (main / 'secrets.env').write_text('x\n')
    git(main, 'add', 'secrets.env')
    git(main, 'commit', '-q', '-m', 'second')
    manifest['commit'] = git(main, 'rev-parse', 'HEAD')
    path.write_text(json.dumps(manifest))
    git(main, 'update-ref', su.PUSHED_REF, manifest['commit'])
    refused(lambda: su.read_manifest(path, main), 'look like a key')


def proof_unpushed_commit(base):
    main, path, manifest, snap = fixture(base)
    (main / 'tools' / 'two.py').write_text('y = 2\n')
    git(main, 'add', 'tools/two.py')
    git(main, 'commit', '-q', '-m', 'unpushed')          # HEAD moves past the pushed ref
    manifest['commit'] = git(main, 'rev-parse', 'HEAD')
    path.write_text(json.dumps(manifest))
    provider = FakeProvider(base / 'l.jsonl')
    refused(lambda: su.execute(path, main=main, provider=provider, ssh=FakeSsh()), 'not an ancestor of ' + su.PUSHED_REF)
    assert provider.calls == []
    refused(lambda: su.dry_run(path, main), 'pre-push hook')
    git(main, 'update-ref', '-d', su.PUSHED_REF)
    refused(lambda: su.read_manifest(path, main), 'does not exist')


class VanishingProvider(FakeProvider):
    """The launch call raises with no id, and the inventory cannot be listed afterwards."""
    down = False

    def request(self, endpoint, body=None, method=None):
        if endpoint == 'instance-operations/launch':
            self.calls.append(endpoint)
            self.down = True
            raise RuntimeError('launch call lost')
        if endpoint == 'instances' and self.down:
            raise RuntimeError('listing lost')
        return super().request(endpoint, body, method)


def proof_unrecovered_launch(base):
    main, path, manifest, snap = fixture(base)
    ledger = base / 'budget_ledger.jsonl'
    fc.open_ledger(ledger)
    provider = VanishingProvider(ledger)
    keys = base / 'keys'
    keys.mkdir()
    kw = dict(main=main, provider=provider, ssh=FakeSsh(), keygen=fc.fake_keygen, clock=fc.Clock(), ledger=ledger,
              reaped=[ledger], key_dir=keys, keep_awake=lambda a: False, now_name='20261128t100000')
    result = su.execute(path, **kw)
    assert result['termination_confirmed'] is False and result['status'] == 'failed', result
    assert fc.events(ledger) == ['launch_intent'], fc.events(ledger)       # no invented termination line
    assert not list(keys.glob('ssh_identity*'))
    real = su.execute
    ledger2 = base / 'l2.jsonl'
    fc.open_ledger(ledger2)
    p2 = VanishingProvider(ledger2)
    k2 = base / 'keys2'
    k2.mkdir()
    su.execute = lambda manifest_path, **kwargs: real(manifest_path, **dict(kw, provider=p2, ledger=ledger2, reaped=[ledger2],
                                                                           key_dir=k2, now_name='20261128t100001'))
    try:
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            code = su.main([str(path), '--execute'])
    finally:
        su.execute = real
    assert code == 2, code


def proof_install_failed_outcome(base):
    result, provider, ssh, ledger = launch(base, ssh=FakeSsh(remote_rc=7))
    assert result['status'] == 'INSTALL_FAILED', result['status']
    assert provider.status == 'terminated' and fc.events(ledger) == ['launch_intent', 'launch', 'termination']
    script = ssh.scripts[0]
    assert 'pip install -q --no-index --find-links' in script and 'anthropic==0.95.0 httpx==0.27.0' in script
    assert '"$R/venv/bin/python" test_launch.py' in script and 'python3.12 missing' in script
    assert script.index('INSTALL_FAILED') < script.index("echo '== tests'")
    assert len(ssh.uploads) == 3, ssh.uploads                      # files, wheels, bundle


def proof_price_rise_refused(base):
    ledger = base / 'budget_ledger.jsonl'
    fc.open_ledger(ledger)

    class Rising(FakeProvider):
        reads = 0

        def request(self, endpoint, body=None, method=None):
            if endpoint == 'instance-types':
                self.reads += 1
                self.rate = 0.75 if self.reads == 1 else 0.80
            return super().request(endpoint, body, method)
    provider = Rising(ledger)
    main, path, manifest, snap = fixture(base)
    refused(lambda: su.execute(path, main=main, provider=provider, ssh=FakeSsh(), keygen=fc.fake_keygen, clock=fc.Clock(),
                               ledger=ledger, reaped=[ledger], keep_awake=lambda a: False), 'changed since the forecast')
    assert 'instance-operations/launch' not in provider.calls and fc.events(ledger) == []


def proof_dry_run_no_call(base):
    main, path, manifest, snap = fixture(base)
    lines = su.dry_run(path, main)
    text = '\n'.join(lines)
    assert 'no provider call' in text and 'worst case' in text and 'git bundle verify ok' in text, text
    bundle = list((main / 'external' / 's05' / 'RENTED' / 'results' / 'bundle').glob('*.bundle'))
    assert len(bundle) == 1 and subprocess.run(['git', 'bundle', 'verify', str(bundle[0])], capture_output=True,
                                                cwd=str(main), creationflags=su.no_window()).returncode == 0
    assert su.main.__code__ and su.pinned()
    three = su.run_script('a' * 40, [], 5, list(su.COMMANDS) + [su.STEP_COMMAND])     # the optional third command (b1)
    assert 'run c3 "$R/venv/bin/python" test_launch.py b1' in three and 'run c2 "$R/venv/bin/python" test_close_killed.py' in three
    refused(lambda: su.run_script('a' * 40, [], 5, [su.COMMANDS[0], su.STEP_COMMAND]), 'Unknown command')
    refused(lambda: su.run_script('a' * 40, [], 5, list(su.COMMANDS) + ['python3 test_launch.py a1']), 'Unknown command')
    old = su.TEMPLATES
    su.TEMPLATES = old + ('cat $HOME/x',)
    try:
        refused(lambda: su.run_script('a' * 40, [], 5), 'pinned digest')
    finally:
        su.TEMPLATES = old


# ---- the gate kind (D-1177) ------------------------------------------------------------------------------------

import gate_job as gj  # noqa: E402

GATE_JOB = b'print("gate job fixture")\n'
GATE_LIGHT = b'print("light remote fixture")\n'
GATE_LOCK = b'torch==0 --hash=sha256:00\n'


def gate_fixture(base, minutes_cap=100, spec_edit=None, job_bytes=GATE_JOB):
    """A fake main checkout with a tested commit (the gate and the runtime check only) and a later tools commit
    (gate_job.py and light_remote.py), both on the pushed ref, a gate snapshot folder and a gate manifest."""
    main = base / 'main'
    main.mkdir()
    git(main, 'init', '-q')
    git(main, 'config', 'user.email', 'fixture@example.invalid')
    git(main, 'config', 'user.name', 'fixture')
    for rel, text in (('scripts/verify_session1.py', 'print("gate")\n'), ('tools/ordinary_final_run.py', 'x = 1\n')):
        (main / rel).parent.mkdir(parents=True, exist_ok=True)
        (main / rel).write_text(text)
        git(main, 'add', rel)
    git(main, 'commit', '-q', '-m', 'tested')
    tested = git(main, 'rev-parse', 'HEAD')
    (main / 'tools' / 'loop').mkdir(parents=True)
    (main / 'tools' / 'loop' / 'gate_job.py').write_bytes(GATE_JOB)
    (main / 'tools' / 'loop' / 'light_remote.py').write_bytes(GATE_LIGHT)
    git(main, 'add', 'tools/loop/gate_job.py')
    git(main, 'add', 'tools/loop/light_remote.py')
    git(main, 'commit', '-q', '-m', 'tools')
    tools = git(main, 'rev-parse', 'HEAD')
    git(main, 'update-ref', su.PUSHED_REF, tools)
    snap = main / 'docs' / 'loop' / 'private' / 'runner_snapshots' / 'day' / 'G'
    snap.mkdir(parents=True)
    spec = dict(job='gate-fixture', tested_commit=tested, tools_commit=tools, expected_failing=[28, 31],
                gate_seconds_cap=3600)
    if spec_edit:
        spec_edit(spec)
    pin = dict(image=dict(id=fc.IMAGE_ID, region=su.REGION), install_lock_sha256=hashlib.sha256(GATE_LOCK).hexdigest())
    files = {'gate_job.py': job_bytes, 'light_remote.py': GATE_LIGHT, 'install.lock': GATE_LOCK,
             'pin.json': json.dumps(pin).encode(), 'job_spec.json': json.dumps(spec).encode()}
    for name, data in files.items():
        (snap / name).write_bytes(data)
    wheels = main / 'external' / 's05' / 'GATE' / 'wheels'
    wheels.mkdir(parents=True)
    (wheels / 'a-1-py3-none-any.whl').write_bytes(b'wheel one\n')
    manifest = dict(name='gate-fixture', wheels_folder='external/s05/GATE/wheels',
                    wheels={'a-1-py3-none-any.whl': hashlib.sha256(b'wheel one\n').hexdigest()},
                    source_folder='docs/loop/private/runner_snapshots/day/G',
                    files={n: hashlib.sha256(d).hexdigest() for n, d in files.items()}, commands=list(su.GATE_SET),
                    instance_type='gpu_1x_a10', minutes_cap=minutes_cap, commit=tested, results_dir='external/s05/GATE/results')
    path = base / 'gate_manifest.json'
    path.write_text(json.dumps(manifest))
    inv = main / 'external' / 's05' / 'X' / 'inputs'
    inv.mkdir(parents=True)
    (inv / 'provider_inventory.json').write_text(json.dumps(dict(
        observed_at=su.utc(__import__('time').time()),
        instance_types=[dict(metadata=dict(type='gpu_1x_a10', hourly_rate=0.75), regions=['us-east-1'])])))
    return main, path, manifest, snap


def gate_refused(base, text, **kw):
    main, path, manifest, snap = gate_fixture(base, **kw)
    refused(lambda: su.read_manifest(path, main), text)


def proof_gate_kind(base):
    main, path, manifest, snap = gate_fixture(base / 'good' if (base / 'good').mkdir() is None else base)
    plan = su.read_manifest(path, main)
    assert plan['kind'] == 'gate' and plan['pin_image']['id'] == fc.IMAGE_ID, plan['kind']
    assert su.gate_pinned() and su.gate_digest_value(filesystem='another') != su.GATE_SHA256
    assert su.gate_digest_value(reserve=0) != su.GATE_SHA256 and su.leakage_pinned() and su.pinned()
    cases = (('altered', dict(job_bytes=b'print("altered")\n'), 'byte for byte'),
             ('other', dict(spec_edit=lambda s: s.update(tested_commit='b' * 40)), 'another tested commit'),
             ('cap', dict(spec_edit=lambda s: s.update(gate_seconds_cap=100 * 60)), 'gate_seconds_cap'),
             ('list', dict(spec_edit=lambda s: s.update(expected_failing=[28, 28])), 'expected_failing'),
             ('keys', dict(spec_edit=lambda s: s.update(extra=1)), 'job_spec holds exactly'))
    for folder, kw, text in cases:
        (base / folder).mkdir()
        gate_refused(base / folder, text, **kw)
    (base / 'extra').mkdir()
    main, path, manifest, snap = gate_fixture(base / 'extra')
    (snap / 'notes.txt').write_bytes(b'x\n')
    manifest['files']['notes.txt'] = hashlib.sha256(b'x\n').hexdigest()
    path.write_text(json.dumps(manifest))
    refused(lambda: su.read_manifest(path, main), 'The gate kind holds exactly')
    (base / 'unpushed').mkdir()
    main, path, manifest, snap = gate_fixture(base / 'unpushed')
    git(main, 'update-ref', su.PUSHED_REF, manifest['commit'])          # the tools commit is on no backup-private ref
    refused(lambda: su.read_manifest(path, main), 'The tools commit is not on any')
    # side branches: the tools only on gate/tool, the tested commit only on negatt4/form (not under HEAD): accepted;
    # the same tested commit with no backup-private ref: refused
    (base / 'side').mkdir()
    main, path, manifest, snap = gate_fixture(base / 'side')
    tools = json.loads((snap / 'job_spec.json').read_text())['tools_commit']
    side = git(main, 'commit-tree', manifest['commit'] + '^{tree}', '-p', manifest['commit'], '-m', 'side')
    git(main, 'update-ref', su.PUSHED_REF, manifest['commit'])
    git(main, 'update-ref', su.GATE_PUSHED_PREFIX + 'gate/tool', tools)
    spec = json.loads((snap / 'job_spec.json').read_text())
    spec['tested_commit'] = manifest['commit'] = side
    (snap / 'job_spec.json').write_bytes(json.dumps(spec).encode())
    manifest['files']['job_spec.json'] = su.sha256_file(snap / 'job_spec.json')
    path.write_text(json.dumps(manifest))
    refused(lambda: su.read_manifest(path, main), 'The commit is not on any')
    git(main, 'update-ref', su.GATE_PUSHED_PREFIX + 'negatt4/form', side)
    plan = su.read_manifest(path, main)
    assert plan['kind'] == 'gate' and plan['pushed_ref'] == su.GATE_PUSHED_PREFIX + 'negatt4/form', plan['pushed_ref']
    (base / 'nogate').mkdir()
    main, path, manifest, snap = gate_fixture(base / 'nogate')
    git(main, 'rm', '-q', 'scripts/verify_session1.py')
    git(main, 'commit', '-q', '-m', 'no gate')
    head = git(main, 'rev-parse', 'HEAD')
    git(main, 'update-ref', su.PUSHED_REF, head)
    spec = json.loads((snap / 'job_spec.json').read_text())
    spec['tested_commit'] = manifest['commit'] = head
    (snap / 'job_spec.json').write_text(json.dumps(spec))
    manifest['files']['job_spec.json'] = su.sha256_file(snap / 'job_spec.json')
    path.write_text(json.dumps(manifest))
    refused(lambda: su.read_manifest(path, main), 'does not hold scripts/verify_session1.py')


def proof_gate_job(base):
    spec = dict(job='gate-e9cccd28', tested_commit='a' * 40, tools_commit='b' * 40, expected_failing=[28, 31, 118],
                gate_seconds_cap=4500)
    p = base / 'spec.json'
    p.write_text(json.dumps(spec))
    assert gj.read_spec(p)['job'] == 'gate-e9cccd28'
    for bad in (dict(spec, gate_seconds_cap=60), dict(spec, tools_commit='HEAD'), dict(spec, expected_failing=[1, 1]),
                dict(spec, job='Gate e9'), {k: v for k, v in spec.items() if k != 'job'}):
        p.write_text(json.dumps(bad))
        try:
            gj.read_spec(p)
        except gj.JobRefusal:
            continue
        raise AssertionError('job spec not refused: %r' % bad)
    rows = [dict(number=0, status='PASS', seconds=1.0), dict(number=28, status='FAIL', seconds=2.0),
            dict(number=31, status='ERROR', seconds=0.5), dict(number=118, status='BADFIXTURE', seconds=0.1),
            dict(number=145, status='SKIP', seconds=0.0)]
    out = base / 'results.jsonl'
    out.write_text(''.join(json.dumps(r) + '\n' for r in rows) + 'not json\n')
    read, unreadable = gj.read_rows(out)
    summary = gj.summarise(read, spec['expected_failing'], unreadable)
    assert summary['failing_matches_expected'] and summary['failing'] == [28, 31, 118] and summary['skipped'] == [145], summary
    assert summary['total'] == 5 and summary['unreadable_lines'] == 1 and summary['counts']['ERROR'] == 1, summary
    moved = gj.summarise(read[:2] + [dict(number=31, status='PASS'), dict(number=200, status='FAIL')] + read[3:], spec['expected_failing'])
    assert not moved['failing_matches_expected'] and moved['failing_not_expected'] == [200] and moved['expected_not_failing'] == [31], moved
    env = gj.gate_environment(dict(PATH='/usr/bin', HOME='/home/ubuntu', LANG='C.UTF-8', ANTHROPIC_API_KEY='fxv-9q7z',
                                   SHIMMER_MODEL_MODE='final', GEN_API1_TEST_TREE='/t'), '/cache')
    assert set(env) == {'PATH', 'HOME', 'LANG', 'PYTHONIOENCODING', 'PYTHONUNBUFFERED', 'HF_HOME', 'HF_HUB_CACHE',
                        'HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE'} and env['HF_HUB_OFFLINE'] == '1', sorted(env)
    assert gj.gate_argv('/v/python', '/r/results.jsonl') == ['/v/python', '-u', '-X', 'utf8', 'scripts/verify_session1.py',
                                                             '--results', '/r/results.jsonl']


class GateSsh(FakeSsh):
    """The pull back of a gate run: one command's files, the job report and the results lines."""

    def __call__(self, argv, timeout):
        if argv[0] == 'scp' and not argv[-1].startswith('ubuntu@'):
            dest = argv[-1]
            Path(dest).mkdir(parents=True, exist_ok=True)
            Path(dest, 'c1.rc').write_text('0\n')
            Path(dest, 'c1.out').write_text('end done exit 0\n')
            Path(dest, 'job_report.json').write_text('{"status": "done"}')
            Path(dest, 'results.jsonl').write_text('{"number": 0, "status": "PASS"}\n')
            self.calls.append('scp')
            return subprocess.CompletedProcess(argv, 0, b'', b'')
        return super().__call__(argv, timeout)


def proof_gate_launch(base):
    main, path, manifest, snap = gate_fixture(base)
    lines = '\n'.join(su.dry_run(path, main))
    assert 'kind gate (pin image %s, file system shimmer-filesystem attached' % fc.IMAGE_ID in lines, lines
    ledger = base / 'budget_ledger.jsonl'
    fc.open_ledger(ledger)
    provider = fc.FakeProvider(ledger)                     # requires the file system on the launch body
    ssh = GateSsh()
    keys = base / 'keys'
    keys.mkdir()
    result = su.execute(path, main=main, provider=provider, ssh=ssh, keygen=fc.fake_keygen, clock=fc.Clock(), ledger=ledger,
                        reaped=[ledger], key_dir=keys, keep_awake=lambda action: False, now_name='20261202t150000')
    assert result['status'] == 'ran' and result['test_exit_codes'] == {'c1': '0'}, result
    assert provider.launch_body['image'] == {'id': fc.IMAGE_ID} or fc.IMAGE_ID in json.dumps(provider.launch_body['image'])
    assert provider.launch_body['file_system_names'] == ['shimmer-filesystem'] and provider.status == 'terminated'
    assert fc.events(ledger) == ['launch_intent', 'launch', 'termination'], fc.events(ledger)
    script = ssh.scripts[0]
    assert 'run c1 "$R/venv/bin/python" gate_job.py' in script and 'env -i' in script and 'run c2' not in script
    assert script.index('loaded: False') < script.index("echo '== tests'")
    folder = Path(result['folder']) / 'results'
    assert (folder / 'job_report.json').is_file() and (folder / 'results.jsonl').is_file()


PROOFS = [proof_happy_path, proof_hash_mismatch, proof_extra_file, proof_unknown_command, proof_over_cap,
          proof_key_present, proof_dry_run_no_call, proof_unpushed_commit, proof_unrecovered_launch,
          proof_install_failed_outcome, proof_price_rise_refused, proof_gate_kind, proof_gate_job, proof_gate_launch]


def patch_attr(obj, name, value):
    def apply():
        old = getattr(obj, name)
        setattr(obj, name, value)
        return lambda: setattr(obj, name, old)
    return apply


def combine(*appliers):
    def apply():
        restores = [a() for a in appliers]
        return lambda: [r() for r in reversed(restores)]
    return apply


def no_key_check_templates():
    return tuple('true' if ('ANTHROPIC_API_KEY' in t or 'keyfiles)' in t or 'grep -Eic' in t) else t
                 for t in su.TEMPLATES)


NEUTRALISE = {
    'proof_happy_path': patch_attr(su.base, 'record', lambda ledger, event, **f: None if event == 'launch_intent'
                                   else su.guard.append(ledger, su.guard.ledger_line(event, **f))),
    'proof_hash_mismatch': patch_attr(su, 'sha256_file', lambda p: STATE['hashes'].get(Path(p).name) or hashlib.sha256(Path(p).read_bytes()).hexdigest()),
    'proof_extra_file': patch_attr(su, 'listing', lambda source: [n.name for n in sorted(Path(source).iterdir()) if n.name not in ('extra.py', '__pycache__')]),
    'proof_unknown_command': combine(patch_attr(su, 'COMMANDS', ('python3 test_launch.py', 'python3 README.txt')),
                                     patch_attr(su, 'COMMAND_SETS', (['python3 test_launch.py', 'python3 README.txt'],)),
                                     patch_attr(su, 'pinned', lambda: True)),
    'proof_over_cap': combine(patch_attr(su, 'money_refusals', lambda forecast, limits=None: su.guard.read_spend_limits()),
                              patch_attr(su.base, 'own_cap_refusal', lambda forecast, cap: None),
                              patch_attr(su.guard, 'step_rule', lambda *a, **k: 'pre-approved'),
                              patch_attr(su, 'MAX_MINUTES_CAP', 10 ** 9),
                              patch_attr(su, 'MIN_MINUTES_CAP', 0)),
    'proof_key_present': combine(patch_attr(su, 'TEMPLATES', None), patch_attr(su, 'pinned', lambda: True)),
    'proof_dry_run_no_call': patch_attr(su, 'pinned', lambda: True),
    'proof_unpushed_commit': patch_attr(su, 'PUSHED_REF', 'HEAD'),
    'proof_unrecovered_launch': patch_attr(su, 'end_time', lambda provider, iid, recovered, clock: base_end(provider, iid, clock)),
    'proof_install_failed_outcome': patch_attr(su, 'EXIT_INSTALL', 99),
    'proof_price_rise_refused': patch_attr(su, 'refuse', lambda condition, message: (_ for _ in ()).throw(su.SuiteRefusal(message)) if (not condition and 'changed since' not in message) else None),
    # the gate kind's rules skipped: the pin's image is returned and nothing else is checked
    'proof_gate_kind': patch_attr(su, 'gate_checks', lambda manifest, source, main, runner=None:
                                  json.loads((Path(source) / 'pin.json').read_text(encoding='utf-8'))['image']),
    # only FAIL counts as failing: an ERROR or BADFIXTURE check would read as parity
    'proof_gate_job': patch_attr(gj, 'FAILING', ('FAIL',)),
    # the gate manifest read as the suite kind: the stock image, no file system attached
    'proof_gate_launch': patch_attr(su, 'GATE_SET', ['python3 not_the_gate.py']),
}


def base_end(provider, iid, clock):
    return su.base.terminate_confirmed(provider, iid, clock) if iid else clock.time()      # the old behaviour


def run(proof):
    with tempfile.TemporaryDirectory() as t:
        proof(Path(t))


def neutralised(proof):
    if proof.__name__ == 'proof_key_present':
        restore = combine(patch_attr(su, 'TEMPLATES', no_key_check_templates()), patch_attr(su, 'pinned', lambda: True))()
    else:
        restore = NEUTRALISE[proof.__name__]()
    try:
        run(proof)
    except Exception:
        return True
    finally:
        restore()
    return False


def check(names=None):
    """Every proof, or only those named (run singly: suite_launch_checks.py proof_gate_kind)."""
    passed = []
    chosen = [p for p in PROOFS if names is None or p.__name__ in names]
    if names is not None and len(chosen) != len(set(names)):
        return 'FAIL', 'unknown proof name in: ' + ', '.join(names)
    for proof in chosen:
        try:
            run(proof)
            if not neutralised(proof):
                return 'FAIL', proof.__name__ + ' still passes when neutralised'
            run(proof)
        except Exception as exc:
            return 'FAIL', '%s: %s %s' % (proof.__name__, type(exc).__name__, str(exc)[:300])
        passed.append(proof.__name__)
    return 'PASS', ('%d of %d proofs, each neutralise, fail, restore, pass, fakes only (a real local bash for the remote '
                    'key check): ' % (len(passed), len(chosen)) + ', '.join(passed))


if __name__ == '__main__':
    status, detail = check(sys.argv[1:] or None)
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
