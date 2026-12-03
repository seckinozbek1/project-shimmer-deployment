"""Fixture checks for the light run path (tools/loop/light_run.py, tools/loop/light_remote.py).

No network, no provider call, no spend, no model: temporary folders, a fake provider and the guard in its
mocked mode (its own ledgers and limits). Run: py -3.12 -X utf8 tools/loop/light_run_checks.py
Each check prints PASS or FAIL; the exit code is the number of failures.
  1 refusal on a changed hash (code archive, a code member, an item member, a weights member, the
    weights file set, the pin, a decoding source);
  2 the provenance fields;
  3 the budget guard call (lock held through the decision, the reaper's ledgers, a refused forecast)
    and the ledger lines (intent, termination) with declared fields only;
  4 item list pinning (one changed byte moves the list digest; the instance refuses a list whose
    digest differs from the plan; held-out sets refused);
  5 the watchdog terminates at the deadline, closes the ledger and removes the key; reuse is refused
    near the deadline;
  8 the replay prompts are read by the bound commit's own reader (a prompt built at the bound commit passes,
    a malformed one refuses; this checkout's reader, the path before, refuses the bound prompt).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import light_run as L  # noqa: E402
import light_remote as R  # noqa: E402

guard = L.guard
RESULTS = []


def check(name):
    def wrap(fn):
        try:
            fn()
            RESULTS.append((name, True, ''))
        except Exception as exc:  # a failed proof is reported, never raised
            RESULTS.append((name, False, '%s: %s' % (type(exc).__name__, exc)))
            traceback.print_exc()
        return fn
    return wrap


def refused(fn, *args, contains=''):
    try:
        fn(*args)
    except (R.StageRefusal, L.LightRefusal, guard.GuardRefusal) as exc:
        assert contains in str(exc), 'refused for another reason: %s' % exc
        return str(exc)
    raise AssertionError('not refused')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def code_fixture(root):
    files = {'scripts/a.py': b'print(1)\n', 'config/b.json': b'{}\n'}
    archive = L.deterministic_tar(files)
    run = Path(root) / 'run'
    run.mkdir()
    (run / 'code.tar.gz').write_bytes(archive)
    plan = dict(code=dict(archive_sha256=sha(archive), files={n: sha(d) for n, d in files.items()}))
    return run, plan, files


def pin_fixture():
    return dict(source=dict(b3_manifest_sha256='1' * 64, b1_manifest_sha256='2' * 64, source_commit='3' * 40),
                assets=dict(sha256='4' * 64, bytes=1, members={}), install_lock_sha256='5' * 64, packages={'torch': '2.5.1'},
                environment={'SHIMMER_MODEL_MODE': 'final'}, argv=['--task', 'review'], topology={'lanes': []},
                decoding_policy={'local_producer': dict(status='restored', source='t.json', sha256='6' * 64)},
                image=dict(id='img'), python_version='3.12.3',
                models=[dict(model_id='org/m', revision='7' * 40, files={'tokenizer_config.json': dict(sha256='8' * 64, bytes=1),
                                                                         'model.safetensors': dict(sha256='9' * 64, bytes=1)})])


# ---- 1 refusal on a changed hash ----------------------------------------------------------------

@check('1a code archive hash differs: refused before extraction')
def _():
    with tempfile.TemporaryDirectory() as root:
        run, plan, _files = code_fixture(root)
        plan['code']['archive_sha256'] = '0' * 64
        refused(R.stage_code, run, plan, contains='archive hash differs')
        assert not (run / 'code').exists()


@check('1b code member hash differs: refused, the good archive passes')
def _():
    with tempfile.TemporaryDirectory() as root:
        run, plan, files = code_fixture(root)
        R.stage_code(run, plan)                                    # restore: passes
        assert (run / 'code' / 'scripts/a.py').read_bytes() == files['scripts/a.py']
        import shutil
        shutil.rmtree(run / 'code')
        plan['code']['files']['scripts/a.py'] = sha(b'print(2)\n')  # neutralise: the plan names other bytes
        refused(R.stage_code, run, plan, contains='hash differs for scripts/a.py')


@check('1c weights: a changed byte, a missing file and an extra file are each refused')
def _():
    with tempfile.TemporaryDirectory() as root:
        cache = Path(root)
        data = b'weights' * 1000
        (cache / 'hf_cache').mkdir()
        (cache / 'hf_cache' / 'w.bin').write_bytes(data)
        members = {'hf_cache/w.bin': dict(sha256=sha(data), bytes=len(data))}
        R.parallel_check(cache, members, 'weights')                # passes
        (cache / 'hf_cache' / 'w.bin').write_bytes(b'X' + data[1:])
        refused(R.parallel_check, cache, members, 'weights', contains='hash differs for hf_cache/w.bin')
        (cache / 'hf_cache' / 'w.bin').write_bytes(data)
        (cache / 'hf_cache' / 'extra.bin').write_bytes(b'1')
        refused(R.parallel_check, cache, members, 'weights', contains='unexpected file')
        (cache / 'hf_cache' / 'extra.bin').unlink()
        (cache / 'hf_cache' / 'w.bin').unlink()
        refused(R.parallel_check, cache, members, 'weights', contains='missing file')


@check('1d pin hash differs from the plan: the whole run refuses, provenance still written')
def _():
    with tempfile.TemporaryDirectory() as root:
        run, plan, _ = code_fixture(root)
        pin = pin_fixture()
        (run / 'pin.json').write_text(json.dumps(pin))
        (run / 'light_remote.py').write_bytes(Path(R.__file__).read_bytes())
        plan.update(run_id='r', commit='c' * 40, pin_sha256='0' * 64, remote_script_sha256=R.sha_file(run / 'light_remote.py'),
                    items=dict(set='s', list=[], list_sha256=sha(R.canonical([])), archive_sha256='0' * 64),
                    arms=['B3'], b1_passes=None, machine={}, filesystem=dict(mount=str(root)))
        (run / 'plan.json').write_text(json.dumps(plan))
        code = R.command_all(run)
        assert code == 3, code
        status = json.loads((run / 'status.json').read_text())
        assert status['exit_code'] == 3 and not (run / 'code').exists()
        assert json.loads((run / 'DONE').read_text())['exit_code'] == 3
        assert (run / 'provenance.json').is_file()


@check('1e a decoding source that differs from the pinned policy refuses before any launch')
def _():
    pin = dict(decoding_policy={'local_producer': dict(status='restored', source='tuning/p.json', sha256=sha(b'{"a":1}\n'))})
    assert L.decoding_refusal({'tuning/p.json': b'{"a":1}\n'}, pin) is None
    assert L.decoding_refusal({'tuning/p.json': b'{"a":1}\r\n'}, pin) is None     # line endings are a checkout property
    assert 'differs' in L.decoding_refusal({'tuning/p.json': b'{"a":2}\n'}, pin)
    assert 'absent' in L.decoding_refusal({}, pin)


# ---- 2 provenance ----------------------------------------------------------------------------------

PROVENANCE_FIELDS = ('commit', 'code_archive_sha256', 'code_files_sha256', 'models', 'machine', 'packages',
                     'install_lock_sha256', 'decoding_policy', 'environment', 'prompt_files', 'chat_templates', 'items',
                     'remote_script_sha256', 'plan_sha256', 'pin_sha256', 'assets_sha256', 'stages', 'arms', 'kind')


@check('2 provenance names the commit, model revisions and file hashes, machine, libraries, prompts, templates and item list')
def _():
    with tempfile.TemporaryDirectory() as root:
        run = Path(root)
        pin = pin_fixture()
        (run / 'pin.json').write_text(json.dumps(pin))
        (run / 'light_remote.py').write_text('x')
        rows = [dict(id='i1', files={'input/context/d.md': '0' * 64, 'replay_prompts.json': 'a' * 64}, b1=None)]
        plan = dict(run_id='r', commit='c' * 40, arms=['B3', 'B1'], b1_passes=[], machine=dict(instance_type='gpu_1x_a10', region='us-east-1', hourly_rate=1.29),
                    code=dict(archive_sha256='b' * 64, files={'config/compact_extraction_prompt.json': 'd' * 64, 'scripts/x.py': 'e' * 64}),
                    items=dict(set='dev', list=rows, list_sha256=sha(R.canonical(rows))))
        (run / 'plan.json').write_text(json.dumps(plan))
        (run / 'machine.json').write_text(json.dumps(dict(nvidia_smi='NVIDIA A10, 580.105.08, 23028 MiB', torch='2.5.1+cu121', cuda='12.1')))
        value = R.provenance(run, plan, pin, [dict(stage='code', seconds=1.0, ok=True)])
        missing = [k for k in PROVENANCE_FIELDS if k not in value]
        assert not missing, missing
        assert value['commit'] == 'c' * 40 and value['models'][0]['revision'] == '7' * 40
        assert value['models'][0]['files']['model.safetensors'] == '9' * 64
        assert value['machine']['nvidia_smi'].startswith('NVIDIA A10') and value['machine']['torch'] == '2.5.1+cu121'
        assert value['machine']['instance_type'] == 'gpu_1x_a10'
        assert value['prompt_files'] == {'config/compact_extraction_prompt.json': 'd' * 64}
        assert value['chat_templates'] == {'org/m/tokenizer_config.json': '8' * 64}
        assert value['items']['list_sha256'] == plan['items']['list_sha256'] and value['items']['replay_prompts']['i1'] == 'a' * 64
        assert value['kind'] == 'development'


# ---- 3 the budget guard and the ledger --------------------------------------------------------------

class FakeProvider:
    def __init__(self, instances=()):
        self.instances = list(instances)
        self.terminated = []
        self.deleted = []
        self.calls = []

    def request(self, endpoint, body=None, method=None):
        self.calls.append((endpoint, method))
        if endpoint == 'instances':
            return {'data': list(self.instances)}
        if endpoint.startswith('ssh-keys/') and method == 'DELETE':
            self.deleted.append(endpoint.split('/')[1])
            return {'data': {}}
        raise AssertionError('unexpected provider call ' + endpoint)

    def instance(self, iid):
        hit = [x for x in self.instances if x['instance_id'] == iid]
        return hit[0] if hit else {'instance_id': iid, 'status': 'terminated'}

    def terminate(self, iid):
        self.terminated.append(iid)
        self.instances = [x for x in self.instances if x['instance_id'] != iid]


def mocked_ledgers(root):
    private, r_ledger = Path(root) / 'budget_ledger.jsonl', Path(root) / 'R_ledger.jsonl'
    private.write_text(json.dumps(dict(event='budget_open', time_utc='2026-11-13T09:37:00+00:00', budget_usd=700,
                                       hard_stop_usd=699, a10_reference_price_usd_per_hour=1.29)) + '\n')
    r_ledger.write_text('')
    return private, r_ledger


@check('3a the guard decides under the ledger lock, on the reaper ledgers, with the live rate and the inventory names')
def _():
    with tempfile.TemporaryDirectory() as root:
        private, r_ledger = mocked_ledgers(root)
        saved = guard.reaper_ledgers
        guard.reaper_ledgers = lambda: [private, r_ledger]
        try:
            seen = {}

            def fake_check(**kwargs):
                seen.update(kwargs)
                seen['lock_held'] = Path(str(private) + '.lock').exists()
                return dict(forecast_usd=1.0, cap_usd=1.5)
            prov = FakeProvider([dict(instance_id='a' * 32, name='shimmer-loop-other', status='active')])
            decision, lock = L.guard_decision(prov, private, 60, 1.29, 'gpu_1x_a10', now=1.0, check=fake_check)
            assert seen['lock_held'] and Path(lock).exists()
            assert seen['ledgers'] == [private] and seen['forecast_minutes'] == 60 and seen['hourly_rate'] == 1.29
            assert seen['provider_names'] == ['shimmer-loop-other'] and seen['instance_type'] == 'gpu_1x_a10'
            guard.release_lock(lock)
            # A ledger the reaper does not read is refused before any decision.
            refused(L.guard_decision, prov, Path(root) / 'other.jsonl', 60, 1.29, 'gpu_1x_a10', 1.0, fake_check,
                    contains='not one the reaper reads')
            # An instance outside the loop is refused, and the lock is released.
            prov = FakeProvider([dict(instance_id='b' * 32, name='someone-else', status='active')])
            refused(L.guard_decision, prov, private, 60, 1.29, 'gpu_1x_a10', 1.0, fake_check, contains='not a loop instance')
            assert not Path(str(private) + '.lock').exists()
        finally:
            guard.reaper_ledgers = saved


@check('3b the real guard (mocked mode) admits a small step and refuses a forecast above the step pre-approval')
def _():
    with tempfile.TemporaryDirectory() as root:
        private, r_ledger = mocked_ledgers(root)
        store = Path(root) / 'spend.jsonl'
        store.write_text(json.dumps(dict(event='ceiling', time_utc='2026-11-13T09:37:00+00:00', ceiling_usd=100, warning_usd=90)) + '\n')
        limits = dict(step_preapproved_usd=50.0, remaining_limit_usd=503.0, remaining_baseline_usd=197.0,
                      remaining_ceiling_usd=700.0, decision='D-1127')
        common = dict(ledgers=[private], hourly_rate=1.29, storage_forecast_usd=0.0, now_epoch=time.time(),
                      reserve_minutes=L.RESERVE_MINUTES, reaped=[private, r_ledger], spend_store=store, spend_limits=limits)
        ok = guard.check(forecast_minutes=120, **common)
        assert ok['step_rule'] == 'pre-approved' and ok['cap_usd'] >= ok['forecast_usd']
        refused(lambda: guard.check(forecast_minutes=60 * 40, **common), contains='per-step pre-approval')


@check('3c ledger lines carry the declared IV.3 fields only, under a loop name')
def _():
    with tempfile.TemporaryDirectory() as root:
        ledger = Path(root) / 'budget_ledger.jsonl'
        state = dict(name='shimmer-loop-light-1201-1800', type='gpu_1x_a10', region='us-east-1', rate=1.29, purpose='light-dev',
                     forecast_usd=3.35, cap_usd=5.03)
        L.ledger_append(ledger, 'launch_intent', state, time_utc='t', launch_requested_utc='t', deadline_utc='d')
        L.ledger_append(ledger, 'termination', state, time_utc='t', launch_requested_utc='t', instance_id='a' * 32,
                        actual_minutes=3, actual_cost=0.0645)
        rows = [json.loads(x) for x in ledger.read_text().splitlines()]
        assert [r['event'] for r in rows] == ['launch_intent', 'termination']
        assert all(not guard.undeclared(r) for r in rows)
        refused(L.ledger_append, ledger, 'launch', dict(state, name='not-a-loop-name'), contains='loop instance name')


# ---- 4 item list pinning ------------------------------------------------------------------------------

def staged_fixture(root, text=b'Alpha.\n'):
    folder = Path(root) / 'DEV_SET' / 'staged' / 'item01' / 'workload'
    (folder / 'context').mkdir(parents=True)
    (folder / 'conventions').mkdir()
    (folder / 'context' / 'doc1.md').write_bytes(text)
    (folder / 'conventions' / 'rules.md').write_bytes(b'## CONV-001 rule\n')
    (folder / '_review_targets.json').write_text(json.dumps(dict(targets=['doc1.md'], source='operator')))
    return Path(root) / 'DEV_SET' / 'staged'


@check('4a item list: one changed byte moves the list digest; the order of ids does not')
def _():
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        rows_a, payload_a = L.item_list(staged_fixture(a), ['item01'], None, ['B3'])
        rows_b, _ = L.item_list(staged_fixture(b, b'Alpha!\n'), ['item01'], None, ['B3'])
        assert set(rows_a[0]['files']) == {'input/context/doc1.md', 'input/context/_review_targets.json', 'input/conventions/rules.md'}
        assert sha(R.canonical(rows_a)) != sha(R.canonical(rows_b))
        assert L.deterministic_tar(payload_a) == L.deterministic_tar(dict(reversed(list(payload_a.items()))))


@check('4b the instance refuses an item list or an item member that differs from the plan')
def _():
    with tempfile.TemporaryDirectory() as root:
        rows, payload = L.item_list(staged_fixture(root), ['item01'], None, ['B3'])
        archive = L.deterministic_tar(payload)
        run = Path(root) / 'run'
        run.mkdir()
        (run / 'items.tar.gz').write_bytes(archive)
        plan = dict(items=dict(list=rows, list_sha256=sha(R.canonical(rows)), archive_sha256=sha(archive)))
        R.stage_items(run, plan)                                            # passes
        import shutil
        shutil.rmtree(run / 'items')
        plan['items']['list_sha256'] = '0' * 64
        refused(R.stage_items, run, plan, contains='item list hash differs')
        plan['items']['list_sha256'] = sha(R.canonical(rows))
        rows[0]['files']['input/context/doc1.md'] = '0' * 64
        plan['items']['list_sha256'] = sha(R.canonical(rows))
        refused(R.stage_items, run, plan, contains='hash differs for item01/input/context/doc1.md')


@check('4c held-out sets and ids are refused before anything is built')
def _():
    with tempfile.TemporaryDirectory() as root:
        for bad in ('NEWPOOLS_20261201', 'GATE/held_D-S100'):
            folder = Path(root) / bad / 'staged'
            folder.mkdir(parents=True)
            refused(L.item_list, folder, ['x'], None, ['B3'], contains='Development data only')
        refused(L.item_list, staged_fixture(root), ['newpools_semtab_micro1_01'], None, ['B3'], contains='held out')


# ---- 5 the watchdog and reuse --------------------------------------------------------------------------

@check('5a the watchdog terminates at the deadline, writes the termination line and removes the key')
def _():
    with tempfile.TemporaryDirectory() as root:
        state_dir = Path(root) / 'shimmer-loop-light-x'
        state_dir.mkdir()
        ledger = Path(root) / 'budget_ledger.jsonl'
        iid = 'c' * 32
        state = dict(name='shimmer-loop-light-x', dir=str(state_dir), type='gpu_1x_a10', region='us-east-1', rate=1.29,
                     purpose='light-dev', forecast_usd=1.0, cap_usd=1.5, start_epoch=1000.0, deadline_epoch=1600.0,
                     ssh_key_id='d' * 32, ledger=str(ledger), instance_id=iid)
        (state_dir / 'state.json').write_text(json.dumps(state))
        (state_dir / 'ssh_identity').write_text('k')
        clock = [1000.0]
        prov = FakeProvider([dict(instance_id=iid, name=state['name'], status='active')])
        L.watch(state_dir, sleep=lambda s: clock.__setitem__(0, clock[0] + s), now=lambda: clock[0], prov=prov)
        assert prov.terminated == [iid] and prov.deleted == ['d' * 32]
        assert clock[0] >= 1600.0 and not (state_dir / 'ssh_identity').exists()
        row = json.loads(ledger.read_text().splitlines()[-1])
        assert row['event'] == 'termination' and row['instance_id'] == iid and row['actual_minutes'] == 11
        assert (state_dir / 'TERMINATION_VERIFIED.json').is_file()


@check('5b reuse of a warm machine is refused when its ledger deadline leaves less than the run needs')
def _():
    state = dict(name='shimmer-loop-light-x', deadline_epoch=10_000.0)
    assert L.reuse_refusal(state, 60, now=10_000.0 - 80 * 60) is None
    assert 'minutes before its ledger deadline' in L.reuse_refusal(state, 60, now=10_000.0 - 65 * 60)


# ---- 6 sealed sets on the light path ------------------------------------------------------------------

@check('6a fixed item order is cut into contiguous chunks, every item once')
def _():
    order = ['i%02d' % k for k in range(10)]
    chunks = L.split_ids(order, 4)
    assert [len(c) for c in chunks] == [3, 3, 2, 2] and sum(chunks, []) == order
    assert L.split_ids(order[:2], 4) == [['i00'], ['i01']]


@check('6b the session layout: one entry per item and arm at its place in the whole set, evidence under evidence/')
def _():
    import tarfile
    with tempfile.TemporaryDirectory() as root:
        results = Path(root) / 'results'
        for arm in ('B3', 'B1'):
            ev = results / 'evidence' / 'i02' / arm
            ev.mkdir(parents=True)
            (ev / 'result.json').write_text(json.dumps(dict(execution_integrity_passed=True)))
        names = L.session_entries(results, [dict(id='i02')], ['B3', 'B1'], ['i00', 'i01', 'i02'], Path(root) / 's', 'r', {})
        assert names == ['04_i02_B3', '05_i02_B1'], names
        entry = Path(root) / 's' / 'batch' / '04_i02_B3'
        seal = json.loads((entry / 'seal_entry.json').read_text())
        assert seal['item'] == 'i02' and seal['arm'] == 'B3' and seal['paired_with'] == 5
        with tarfile.open(entry / 'collected_evidence.tar.gz') as tar:
            assert 'evidence/result.json' in tar.getnames()
        refused(L.session_entries, results, [dict(id='i02')], ['B3', 'B1'], ['i00', 'i01', 'i02'], Path(root) / 's', 'r', {},
                contains='exists already')


@check('6c a sealed set whose staged files differ from staged_digests.json, or planned at another commit, is refused')
def _():
    with tempfile.TemporaryDirectory() as root:
        folder = Path(root) / 'NEW_SET'
        staged = staged_fixture(folder.parent / 'x')
        import shutil
        shutil.copytree(staged, folder / 'staged')
        (folder / 'passes_b1.json').write_text('[]')
        (folder / 'plan.json').write_text(json.dumps(dict(commit='abc12345', sets={'contradoc': dict(prefix='NX')},
                                                          b1=dict(passes='passes_b1.json'),
                                                          entries={'u1': [['item01', 'B3', 'NX_item01']]})))
        base = folder / 'staged' / 'item01' / 'workload'
        digests = {p.relative_to(base).as_posix(): R.sha_file(p) for p in base.rglob('*') if p.is_file()}
        (folder / 'staged_digests.json').write_text(json.dumps(dict(commit='abc12345', workloads={'item01': digests}, b1_items={})))
        rows, _payload, record = L.sealed_set_items(folder, ['item01'], ['B3'], 'abc12345' + '0' * 32, {}, root)
        assert record['kind'] == 'staged_digests' and rows[0]['id'] == 'item01'
        refused(L.sealed_set_items, folder, ['item01'], ['B3'], 'ffff0000' + '0' * 32, {}, root, contains='planned at')
        (base / 'context' / 'doc1.md').write_bytes(b'changed')
        refused(L.sealed_set_items, folder, ['item01'], ['B3'], 'abc12345' + '0' * 32, {}, root, contains='differs from staged_digests')
        refused(L.sealed_set_items, folder, ['nope'], ['B3'], 'abc12345' + '0' * 32, {}, root, contains='not in the sealed set')


@check('7a a timed-out start counts as started only when the machine shows the run (D-1132)')
def _():
    import subprocess as sp
    saved_remote, saved_sleep = L.remote, L.time.sleep
    answers = []

    def fake_remote(state, command, timeout=60):
        answer = answers.pop(0)
        if answer == 'timeout':
            raise sp.TimeoutExpired(command, timeout)
        return sp.CompletedProcess([], 0 if answer else 1, stdout=answer.encode(), stderr=b'')
    try:
        L.remote, L.time.sleep = fake_remote, (lambda s: None)
        answers[:] = ['timeout', 'running\n']
        assert L.remote_run_started({}, '/r') is True
        answers[:] = ['', '', '']
        assert L.remote_run_started({}, '/r') is False
        answers[:] = ['timeout', 'timeout', 'timeout']
        assert L.remote_run_started({}, '/r') is False
    finally:
        L.remote, L.time.sleep = saved_remote, saved_sleep


@check('7b a poll sees DONE at once although the controller\'s stdin stays open (issue #348)')
def _():
    # The controller is a child whose stdin is a pipe this check never writes or closes, as the shared console of a
    # `start /b` launch was on 1 Dec. Its transport is a fake ssh that, like the one that hung, reads its stdin to the
    # end before it answers with the machine's DONE. run_local must not hand it the controller's stdin.
    import subprocess as sp
    with tempfile.TemporaryDirectory() as tmp:
        fake = Path(tmp) / 'fake_ssh.py'
        fake.write_text('import sys\nsys.stdin.buffer.read()\n'
                        'print(\'{"exit_code": 0, "results_sha256": "%s"}\')\n' % ('a' * 64), encoding='utf-8')
        controller = ('import json, subprocess, sys, time\nsys.path.insert(0, %r)\nimport light_run as L\n'
                      't = time.time()\n'
                      'try:\n    r = L.run_local([sys.executable, "-I", %r], 20)\n'
                      '    done = json.loads(r.stdout.decode())\n'
                      '    print("SEEN %%.1f %%s" %% (time.time() - t, "results_sha256" in done))\n'
                      'except subprocess.TimeoutExpired:\n    print("TIMEOUT %%.1f" %% (time.time() - t))\n'
                      % (str(HERE), str(fake)))
        proc = sp.Popen([sys.executable, '-X', 'utf8', '-c', controller], stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.PIPE,
                        creationflags=L.no_window())
        try:
            proc.wait(timeout=90)   # never communicate(): it would close the child's stdin and end the test's point
            out, err = proc.stdout.read(), proc.stderr.read()
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.stdin.close()
        words = out.decode().split()
        assert words[:1] == ['SEEN'], 'the poll did not see DONE: %s %s' % (out.decode().strip(), err.decode()[-300:])
        assert words[2] == 'True' and float(words[1]) < 10, out.decode()


# 8 the replay prompts are read by the bound commit's own reader (lead decision, 3 Dec 2026)
BOUND_COMMIT = '814ce7f8dbe481c82f91e936f03611106054df30'   # att3-position-checks: no {retrieved} slot in its config
BOUND_FIXTURE = r'''
import copy, json, sys
from pathlib import Path
tree, out = Path(sys.argv[1]), Path(sys.argv[2])
for p in ('tools', 'scripts', 'benchmark/baselines'):
    sys.path.insert(0, str(tree / p))
import neg_advisor as na
import neg_advisor_checks as nac
root = out / 'set'
b = dict(copy.deepcopy(nac.BUILD), item_id='fx-bound')
(root / 'build' / 'fx-bound').mkdir(parents=True)
(root / 'build' / 'fx-bound' / 'build.json').write_text(json.dumps(b), encoding='utf-8')
(root / 'build' / 'fx-bound' / 'SOURCE.md').write_text('fixture source, invented\n', encoding='utf-8')
nac.sc.build_set(root, count=nac.WORDS)
na.build(root, 'advice', ['system_advice'], out / 'prompts.json',
         config_path=tree / 'benchmark' / 'baselines' / 'neg_advisor_prompt_att3base_position_checks.json')
print('BUILT')
'''


@check('8 replay prompts read by the bound commit\'s reader: a bound-built prompt passes, a malformed one refuses')
def _():
    import subprocess as sp
    try:
        L.git('cat-file', '-e', BOUND_COMMIT + '^{commit}')
    except Exception:  # noqa: BLE001
        raise AssertionError('the bound fixture commit %s is not in this object store' % BOUND_COMMIT[:8])
    files, _archive = L.code_package(BOUND_COMMIT)
    with tempfile.TemporaryDirectory() as t, L.bound_declaration(files) as declare:
        # the fixture build's helper is a test file (not in the code package): read from the same commit's blobs
        (declare.__self__.tree / 'tools' / 'neg_advisor_checks.py').write_bytes(
            L.git('show', BOUND_COMMIT + ':tools/neg_advisor_checks.py').replace(b'\r\n', b'\n'))
        made = sp.run([sys.executable, '-X', 'utf8', '-c', BOUND_FIXTURE, str(declare.__self__.tree), t],
                      capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=L.no_window(),
                      env=dict(__import__('os').environ, PYTHONDONTWRITEBYTECODE='1', KMP_DUPLICATE_LIB_OK='TRUE'))
        assert made.stdout.strip().endswith('BUILT'), made.stderr[-400:]
        good = (Path(t) / 'prompts.json').read_bytes()
        decl = declare(good)
        assert decl == {'prompts_sha256': sha(good), 'prompt_count': 1}, decl
        # malformed: one prompt's text changed under its recorded SHA-256, and a file that is not JSON
        value = json.loads(good)
        value['prompts'][0]['user'] += ' '
        refused(declare, json.dumps(value).encode(), contains='bound commit\'s reader refused')
        refused(declare, b'{not json', contains='bound commit\'s reader refused')
        # neutralised: this checkout's own reader (the path before the change) refuses the bound commit's prompt
        import prepare_ordinary_final_run as sealer
        try:
            sealer.replay_declaration(good)
            neutral_refused = False
        except Exception:  # noqa: BLE001
            neutral_refused = True
        assert neutral_refused, 'this checkout\'s reader read a prompt only the bound commit declares'
        # build_items with and without the bound reader: the same staged prompt
        staged = Path(t) / 'staged'
        root = staged_fixture(staged)
        (root / 'item01' / 'b1').mkdir(parents=True, exist_ok=True)
        (root / 'item01' / 'b1' / 'items.json').write_bytes(json.dumps(
            [{'item_id': 'i1', 'document_id': 'doc1'}]).encode())
        (root / 'item01' / 'b1' / 'replay_prompts.json').write_bytes(good)
        passes = [{'name': 'p', 'replay': True, 'args': ['--paths', 'sdpa']}]
        try:
            rows, _ = L.item_list(root, ['item01'], passes, ['B1'], declare)
            got = rows[0]['b1']['replay']
        except L.LightRefusal as exc:
            got = 'refused: %s' % exc
        assert got == {'prompts_sha256': sha(good), 'prompt_count': 1}, got
        try:
            L.item_list(root, ['item01'], passes, ['B1'])
            old_refused = False
        except Exception:  # noqa: BLE001
            old_refused = True
        assert old_refused, 'item_list without the bound reader read the bound prompt (neutralisation not shown)'


@check('8b the bound reader\'s child gets a minimal environment: a secret-named parent variable is not visible')
def _():
    import os
    probe = (b'def load_prompts(path):\n    import os\n'
             b'    if any(k in os.environ for k in ("SHIMMER_FIXTURE_API_KEY", "SHIMMER_FIXTURE_TOKEN")):\n'
             b'        raise SystemExit("parent variable visible")\n    return [1]\n')
    files = {'benchmark/baselines/replay_prompts.py': probe}
    os.environ['SHIMMER_FIXTURE_API_KEY'] = 'fixture-not-a-key'
    os.environ['SHIMMER_FIXTURE_TOKEN'] = 'fixture-not-a-token'
    try:
        with L.bound_declaration(files) as declare:
            assert declare(b'x')['prompt_count'] == 1, 'the minimal environment did not reach the reader'
            env = L.bound_environment()
            assert set(env) <= set(L.BOUND_ENVIRONMENT) | {'PYTHONDONTWRITEBYTECODE', 'KMP_DUPLICATE_LIB_OK'}, sorted(env)
            # neutralised: the whole parent environment handed down makes the variable visible, and the reader refuses
            keep = L.bound_environment
            L.bound_environment = lambda: dict(os.environ)
            try:
                refused(declare, b'x', contains='parent variable visible')
            finally:
                L.bound_environment = keep
            assert declare(b'x')['prompt_count'] == 1, 'restored: the reader does not read again'
    finally:
        os.environ.pop('SHIMMER_FIXTURE_API_KEY', None)
        os.environ.pop('SHIMMER_FIXTURE_TOKEN', None)


if __name__ == '__main__':
    for name, ok, why in RESULTS:
        print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -- ' + why))
    failures = sum(1 for _, ok, _ in RESULTS if not ok)
    print('%d of %d passed' % (len(RESULTS) - failures, len(RESULTS)))
    raise SystemExit(failures)
