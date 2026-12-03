"""v105:A1 proofs: SPEED_PLAN_V1 ranks 2, 4 and 5, each behind its own switch in config/speed_switches.json,
all off as shipped. No model, no key, no instance, nothing launched.

797, rank 2 (controller_overlap): the real controller execute() runs a four-entry batch against the mocked
    provider, ssh and scp of tools/ordinary_final_controller_checks.py. With the sealed speed block, each later
    entry's sealed files are sent into its stage folder after the previous workload's detached start and before
    its first poll; the entry is parked, placed, checked against its sealed digest and extracted in one remote
    step; the evidence is packed and hashed in one step; every entry's collected evidence verifies as before; a
    failed upload sends that entry back to the old steps. Without the block every phase is the one it was.
    D-775: with controller_overlap on in a fixture switch file, a bundle the sealer's own prepare() seals with
    --no-controller-overlap has no speed block and the manifest and seal of one sealed with the switch off;
    the flag reaches prepare() from a plan session's flags through the request argv and the command line.
798, rank 4 (image_layers_default): the sealer's default_image_layers on every bundle kind: with the switch off
    nothing changes; on, an exposed B3 or B1 bundle carrying the asset-copy declaration seals the layer spec
    (its env layer from the declared build record), and a sealed bundle, another arm, a recorded no-copy reason
    or an archive held on the filesystem only seals none; given image flags are kept; the shipped switches are off.
799, rank 5 (cached_constraint_mask): on the fixture tokenizer of scripts/contract_decoding_checks.py, the
    fast admitted set equals the walked one at every state reached character by character along valid,
    duplicate, escaped and refused replies; the stand-in model writes the same reply with the same counts
    for every failure kind with the switch on and off; the switch reaches only the producer grammar.

Every proof runs as built (passes), neutralised (must fail), restored and run again (passes).
"""
from __future__ import annotations

import base64
import contextlib
import hashlib
import inspect
import io
import json
import os
import re
import sys
import tempfile
import textwrap
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / 'tools'), str(ROOT / 'scripts'), str(ROOT / 'benchmark' / 'baselines')):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def caught(function):
    try:
        return function()
    except Exception as exc:     # a neutralised run's error is its observation
        return 'raised ' + type(exc).__name__


def with_source(owner, name, old, new):
    """`owner.name` with one piece of its own source changed, as a neutralisation."""
    function = getattr(owner, name)
    source = textwrap.dedent(inspect.getsource(function))
    if source.count(old) != 1:
        raise AssertionError('the neutralisation is not in %s once: %s' % (name, old))
    space = dict(vars(sys.modules[function.__module__]))
    exec(source.replace(old, new), space)
    return patch.object(owner, name, space[name])


# ---------------------------------------------------------------------------
# 797 rank 2: the controller


def _harness():
    import ordinary_final_controller_checks as occ

    class Harness(occ.ControllerChecks):
        def runTest(self):
            pass
    return occ, Harness()


def _script(command):
    found = re.search(r"printf %s '?([A-Za-z0-9+/=]+)'?", command)
    return base64.b64decode(found.group(1)).decode() if found else ''


def _batch_run(overlap, fail_stage=None):
    """(started labels, ssh/scp calls, every entry's collected digest, failure) of one four-entry batch."""
    occ, h = _harness()
    import ordinary_final_cloud as controller
    digest = hashlib.sha256(occ.EVIDENCE).hexdigest()

    class Transport(occ.FakeTransport):
        def run(self, argv, capture_output=True, timeout=None, creationflags=None):
            if fail_stage is not None and argv[0] == 'scp' and argv[-1].endswith('-stage/%d/' % fail_stage) \
                    and not any(a.endswith('operator_authorization.json') for a in argv):
                self.calls.append((list(argv), timeout))
                return occ.subprocess.CompletedProcess(args=argv, returncode=1, stdout=b'', stderr=b'')
            return super().run(argv, capture_output, timeout, creationflags)

    h.setUp()
    try:
        bundles, entries = h.batch_bundles()
        if overlap:
            h.remanifest(speed=dict(controller_overlap=True))
        line = ('%s  %s/collected_evidence.tar.gz\n' % (digest, controller.REMOTE)).encode()
        outputs = {'evidence_pack_hash': line, **{'batch_evidence_pack_hash_%d' % k: line for k in range(4)}}
        with patch.object(occ, 'FakeTransport', Transport):
            transport, _, failure = h.execute(plan=occ.fixture_plan(h.ledger, batch=entries), outputs=outputs)
        folders = sorted((h.base / 'batch').iterdir())
        digests = [json.loads((f / 'collection_integrity.json').read_text())['sha256'] == digest for f in folders]
        projects = {k: hashlib.sha256((bundles[o] / 'project.tar.gz').read_bytes()).hexdigest()
                    for k, o in enumerate([('i1', 'B3'), ('i1', 'B1'), ('i2', 'B3'), ('i2', 'B1')])}
        return transport, digests, failure, projects
    finally:
        h.doCleanups()


def _call_index(calls, test):
    return next((n for n, (argv, _) in enumerate(calls) if test(argv)), None)


def observe_overlap():
    import ordinary_final_cloud as controller
    import ordinary_final_controller_checks  # noqa: F401  (before the redirect, as run_group does)
    out = {}
    with contextlib.redirect_stdout(io.StringIO()):
        off, off_digests, off_failure, _ = _batch_run(False)
        on, on_digests, on_failure, projects = _batch_run(True)
        fell, fell_digests, fell_failure, _ = _batch_run(True, fail_stage=2)
    old = ('batch_park', 'batch_integrity', 'batch_extract')
    out['off'] = dict(failure=off_failure, digests=off_digests,
                      old_steps=all('%s_%d' % (p, k) in off.started for p in old for k in (1, 2, 3)),
                      old_collect=all('batch_%s_%d' % (p, k) in off.started for p in ('pack_evidence', 'evidence_hash')
                                      for k in range(4)),
                      nothing_new=not any(s.startswith(('batch_place', 'batch_stage_dirs', 'batch_evidence_pack_hash'))
                                          for s in off.started)
                      and not any('-stage/' in a for argv, _ in off.calls for a in argv))
    overlapped, placed = [], []
    for k in (1, 2, 3):
        start = _call_index(on.calls, lambda a: a[0] == 'ssh' and 'setsid nohup' in a[-1]
                            and '/batch_workload_%d.pid' % (k - 1) in a[-1])
        poll = _call_index(on.calls, lambda a: a[0] == 'ssh' and 'echo RUNNING' in a[-1]
                           and '/batch_workload_%d.rc' % (k - 1) in a[-1])
        upload = _call_index(on.calls, lambda a: a[0] == 'scp' and a[-1].endswith('-stage/%d/' % k)
                             and any(x.endswith('project.tar.gz') for x in a))
        overlapped.append(None not in (start, poll, upload) and start < upload < poll)
        launch = next(a for a, _ in on.calls if a[0] == 'ssh' and 'setsid nohup' in a[-1]
                      and '/batch_place_%d.pid' % k in a[-1])
        script = _script(launch[-1])
        placed.append(projects[k] + '  project.tar.gz' in script and '| sha256sum -c -' in script
                      and script.index('mv -- ') < script.index('sha256sum -c') < script.index('tar -xzf project.tar.gz -C project')
                      and controller.REMOTE + '-batch/%d' % (k - 1) in script)
    out['on'] = dict(failure=on_failure, digests=on_digests, upload_during_workload=overlapped, one_place_step=placed,
                     old_steps_gone=not any('%s_%d' % (p, k) in on.started for p in old for k in (1, 2, 3)),
                     one_pack_step=all('batch_evidence_pack_hash_%d' % k in on.started
                                       and 'batch_pack_evidence_%d' % k not in on.started for k in range(4)),
                     stage_dirs='batch_stage_dirs' in on.started)
    out['upload_failed'] = dict(failure=fell_failure, digests=fell_digests,
                                entry_2_old=all('%s_2' % p in fell.started for p in old) and 'batch_place_2' not in fell.started,
                                others_placed='batch_place_1' in fell.started and 'batch_place_3' in fell.started)
    return out


def expected_overlap():
    return {'off': dict(failure=None, digests=[True] * 4, old_steps=True, old_collect=True, nothing_new=True),
            'on': dict(failure=None, digests=[True] * 4, upload_during_workload=[True] * 3, one_place_step=[True] * 3,
                       old_steps_gone=True, one_pack_step=True, stage_dirs=True),
            'upload_failed': dict(failure=None, digests=[True] * 4, entry_2_old=True, others_placed=True)}


def neutralise_overlap():
    import ordinary_final_cloud as controller
    return with_source(controller, 'place_command', "+' | sha256sum -c - && tar", "+' && tar")


def neutralise_overlap_switch():
    import ordinary_final_cloud as controller
    return patch.object(controller, 'controller_overlap', lambda manifest: False)


# 797, D-775: the sealer's per-request --no-controller-overlap


def _fixture_switches(folder, overlap):
    import prepare_ordinary_final_run as sealer
    (folder / 'config').mkdir(parents=True)
    (folder / 'config' / 'speed_switches.json').write_text(json.dumps(dict(controller_overlap=overlap)), encoding='utf-8')
    return sealer.speed_switches(folder)


def _main_block_kwargs(argv):
    """The keyword arguments the sealer's own command line hands to prepare(), from its __main__ block run on
    `argv` with prepare() recording instead of sealing."""
    import prepare_ordinary_final_run as sealer
    source = Path(sealer.__file__).read_text(encoding='utf-8')
    block = textwrap.dedent(source.split("\nif __name__ == '__main__':\n", 1)[1])
    seen = {}
    space = dict(vars(sealer), __name__='__main__', prepare=lambda *a, **k: seen.update(k))
    with patch.object(sys, 'argv', ['prepare_ordinary_final_run.py'] + argv):
        exec(block, space)
    return seen


def observe_no_overlap_flag():
    """A bundle sealed by the sealer's own prepare() with the overlap switch on in a fixture switch file and
    --no-controller-overlap equals, manifest and seal, one sealed with the switch off, and carries no speed
    block; without the flag the same switch file seals the block. The flag reaches prepare() from a plan
    session's flags through the seal job's request argv and the sealer's own command line."""
    import prepare_ordinary_final_run as sealer
    import seal_route as sr
    import seal_route_driver as driver
    import multi_round_launch_checks as mr_checks
    occ, h = _harness()
    h.setUp()
    try:
        root = h.root
        on, off = _fixture_switches(root / 'switch_on', True), _fixture_switches(root / 'switch_off', False)
        workload = root / 'workload'
        (workload / 'context').mkdir(parents=True)
        (workload / 'conventions').mkdir()
        (workload / 'context' / 'doc.md').write_text('# Doc\n\nA statement.\n', encoding='utf-8', newline='\n')
        (workload / 'conventions' / 'rules.md').write_text(mr_checks.CONVENTIONS, encoding='utf-8', newline='\n')
        occ.write(workload / '_review_targets.json', dict(source='operator', targets=['doc.md'], grounding=[], prior=[]))
        inputs = root / 'inputs'
        inputs.mkdir()
        (inputs / 'runtime.candidate.lock').write_text('', encoding='utf-8')
        occ.write(inputs / 'provider_inventory.json', dict(instances=[], instance_types=[occ.A10_TYPE],
                                                           images=[dict(occ.IMAGE)], observed_at='fixture'))

        def seal(name, switches, **flag):
            out = root / name / 'bundle'
            with mr_checks.sealing_stand_ins(), patch.object(sealer, 'speed_switches', lambda root=None: switches):
                sealer.prepare(out, budget=dict(ledgers=[h.ledger], forecast_minutes=occ.FORECAST_MINUTES,
                                                storage_forecast_usd=occ.STORAGE_USD, reaped=[h.ledger], uncompared=True),
                               workload=workload, inputs_from=inputs, now_epoch=occ.FakeClock().now, **flag)
            return occ.read(out / 'execution_manifest.json'), (out / 'seal.json').read_bytes()
        m_off, s_off = seal('off', off)
        m_flag, s_flag = seal('flag', on, no_controller_overlap=True)
        m_on, _ = seal('on', on)
        m_off_flag, s_off_flag = seal('off_flag', off, no_controller_overlap=True)
        plan = dict(common=['--storage-forecast-usd', '0.1', '--uncompared'],
                    sessions=dict(m0=dict(forecast=10, arm='B3', flags=['--no-controller-overlap'],
                                          entries=[dict(item='i1', workload=str(workload))]),
                                  m4=dict(forecast=10, arm='B3', entries=[dict(item='i1', workload=str(workload))])))
        requests = {r['name']: r for r in driver.plan_requests(plan, ['m0', 'm4'], root)}
        places = dict(workloads=str(root / 'ws'), reuse=str(root / 'reuse'))
        kwargs = {n: _main_block_kwargs(sr.request_argv(r, places, root / 'out', h.ledger, inputs)).get('no_controller_overlap')
                  for n, r in requests.items()}
        refused = caught(lambda: driver.plan_requests(dict(plan, sessions=dict(x=dict(plan['sessions']['m0'],
                                                                                         flags=['--output-dir']))), ['x'], root))
        return {'switch_file_on': on['controller_overlap'], 'flag_has_no_speed': 'speed' not in m_flag,
                'flag_equals_off': m_flag == m_off and s_flag == s_off,
                'off_unchanged_by_flag': m_off_flag == m_off and s_off_flag == s_off,
                'on_has_block': m_on.get('speed'), 'on_differs_only_in_speed':
                    {k: v for k, v in m_on.items() if k != 'speed'} == m_off,
                'request_flags': {n: '--no-controller-overlap' in r['argv'] for n, r in requests.items()},
                'reaches_prepare': kwargs, 'other_flag_refused': refused}
    finally:
        h.doCleanups()


def expected_no_overlap_flag():
    return {'switch_file_on': True, 'flag_has_no_speed': True, 'flag_equals_off': True, 'off_unchanged_by_flag': True,
            'on_has_block': {'controller_overlap': True}, 'on_differs_only_in_speed': True,
            'request_flags': {'m0_i1': True, 'm4_i1': False}, 'reaches_prepare': {'m0_i1': True, 'm4_i1': False},
            'other_flag_refused': 'raised RouteError'}


def neutralise_no_overlap_flag():
    import prepare_ordinary_final_run as sealer
    return with_source(sealer, 'speed_block', 'if no_controller_overlap:', 'if False:')


# ---------------------------------------------------------------------------
# 798 rank 4: the sealer


def observe_layers():
    import prepare_ordinary_final_run as sealer
    off = sealer.speed_switches()  # the shipped file
    on = dict(off, image_layers_default=True, image_env_manifest=None)
    with_env = dict(on, image_env_manifest='docs/loop/fixture_env_manifest.json')
    root = Path('/fixture-root')
    cases = {'exposed_b3': (False, 'B3', None, {}), 'exposed_b1': (False, 'B1', None, {}),
             'sealed_b3': (True, 'B3', None, {}), 'arm_l': (False, 'L', None, {}), 'arm_g': (False, 'G', None, {}),
             'arm_s': (False, 'S', None, {}), 'another_region': (False, 'B3', 'another region', {}),
             'held_on_filesystem': (False, 'B3', None, {'held_on': 'filesystem'})}
    view = lambda v: None if v is None else dict(env_manifest=None if v['env_manifest'] is None else
                                                  Path(v['env_manifest']).as_posix(), measure=v['measure'])
    given = dict(env_manifest=None, measure=True)
    with tempfile.TemporaryDirectory() as folder:
        absent = sealer.speed_switches(Path(folder))
        (Path(folder) / 'config').mkdir()
        (Path(folder) / 'config' / 'speed_switches.json').write_text('{"image_layers_default": "yes"}', encoding='utf-8')
        refused = caught(lambda: sealer.speed_switches(Path(folder)))
    return {'shipped_off': all(off[n] is False for n in sealer.SPEED_SWITCH_NAMES) and off['image_env_manifest'] is None,
            'absent_off': absent == dict({n: False for n in sealer.SPEED_SWITCH_NAMES}, image_env_manifest=None),
            'not_boolean': refused,
            'off': {n: view(sealer.default_image_layers(None, *c, off, root)) for n, c in cases.items()},
            'on': {n: view(sealer.default_image_layers(None, *c, on, root)) for n, c in cases.items()},
            'on_env': view(sealer.default_image_layers(None, False, 'B3', None, {}, with_env, root)),
            'given_kept': (sealer.default_image_layers(given, False, 'B3', None, {}, off, root) is given
                           and sealer.default_image_layers(given, False, 'B3', None, {}, on, root) is given),
            'speed_block': (sealer.speed_block(off), sealer.speed_block(dict(off, controller_overlap=True)))}


def expected_layers():
    sealed_spec = dict(env_manifest=None, measure=False)
    return {'shipped_off': True, 'absent_off': True, 'not_boolean': 'raised RuntimeError',
            'off': {n: None for n in ('exposed_b3', 'exposed_b1', 'sealed_b3', 'arm_l', 'arm_g', 'arm_s',
                                      'another_region', 'held_on_filesystem')},
            'on': {'exposed_b3': sealed_spec, 'exposed_b1': sealed_spec, 'sealed_b3': None, 'arm_l': None,
                   'arm_g': None, 'arm_s': None, 'another_region': None, 'held_on_filesystem': None},
            'on_env': dict(env_manifest='/fixture-root/docs/loop/fixture_env_manifest.json', measure=False),
            'given_kept': True, 'speed_block': (None, {'controller_overlap': True})}


def neutralise_layers():
    import prepare_ordinary_final_run as sealer
    return with_source(sealer, 'default_image_layers', "or asset_copy_reason is not None ", "")


# ---------------------------------------------------------------------------
# 799 rank 5: the constraint mask


def _replies(cdc):
    cd = cdc.cd
    item = cdc.item
    return [cdc.VALID,
            cd.canonical(dict(items=[item('s0', questions=['Gap: missing date', 'Gap: missing date'], refs=['REF-0001']),
                                     item('s40')])),
            cd.canonical(dict(items=[item('s0', questions=['Gap: "missing"\ndate'], uncertainty=['  ', 'date \\ x'],
                                          refs=['REF-0001']), item('s40', questions=['Gap: a', 'Gap: ab', 'Gap: a'])])),
            cd.canonical(dict(items=[item('s0'), item('s40', status='extracted')])),
            cd.canonical(cdc.spec()['refusal'])] + [reply for reply, _ in cdc.KINDS.values()]


def observe_mask():
    import contract_decoding_checks as cdc
    cd = cdc.cd
    tok = cdc.FixtureTokenizer()
    owned, citable = cdc.owned_spans()
    spec = cdc.spec()
    contract = cd.Contract.from_binding(owned, citable, spec)
    walked = cd.ContractProcessor(contract, spec, tok, 0, [cdc.EOS], {})
    switch_on = lambda name, root=None: name == 'cached_constraint_mask'
    with patch.object(cd, 'speed_switch', switch_on):
        fast = cd.ContractProcessor(contract, spec, tok, 0, [cdc.EOS], {})
        envelope = cd.ContractProcessor(contract, spec, tok, 0, [cdc.EOS], {},
                                        grammar=cd.EnvelopeGrammar(cd.EnvelopeContract.for_agent('VERIFIER', cd.envelope_declaration()[0]),
                                                                   cd.envelope_declaration()[0]))
    compared = mismatched = 0
    kinds = set()
    for reply in _replies(cdc):
        state = walked.grammar.start()
        for ch in reply:
            if state is None or state == cd.DONE:
                break
            a, b = walked._admitted(state), fast._admitted(state)
            covered = fast.fast.admitted(state) is not None
            if covered:
                kinds.add(state[0])
            compared += 1
            same = sorted(a[0]) == sorted(b[0]) and ((a[1] is None) == (b[1] is None)) \
                and (a[1] is None or bool((a[1] == b[1]).all()))
            mismatched += not same
            state = walked.grammar.step(state, ch)
    decoded = {}
    for name, (intended, _) in cdc.KINDS.items():
        off = cdc.decode_kind(intended, True)
        with patch.object(cd, 'speed_switch', switch_on):
            on = cdc.decode_kind(intended, True)
        decoded[name] = off == on
    return {'switch_off_walks': walked.fast is None, 'switch_on_fast': fast.fast is not None,
            'envelope_untouched': envelope.fast is None, 'states_compared': compared > 300,
            'mismatched': mismatched, 'kinds_covered': sorted(kinds), 'same_replies_and_counts': decoded}


def expected_mask():
    import contract_decoding_checks as cdc
    return {'switch_off_walks': True, 'switch_on_fast': True, 'envelope_untouched': True, 'states_compared': True,
            'mismatched': 0, 'kinds_covered': ['lit', 'str'], 'same_replies_and_counts': {n: True for n in cdc.KINDS}}


def neutralise_mask():
    import contract_decoding as cd
    return with_source(cd.FastAdmitted, 'free', "(nonblank or ix['nonblank'][t]) and ", '')


def neutralise_mask_literal():
    import contract_decoding as cd
    return with_source(cd.FastAdmitted, 'literal', 'for i in range(1, len(rest)):', 'for i in range(1, 1):')


GROUPS = {'797': ('overlap', ('neutralise_overlap', 'neutralise_overlap_switch')),
          '798': ('layers', ('neutralise_layers',)),
          '799': ('mask', ('neutralise_mask', 'neutralise_mask_literal'))}
# Further proofs a check runs after its first, each as built, neutralised, restored (D-775).
MORE = {'797': (('no_overlap_flag', ('neutralise_no_overlap_flag',)),)}
WHAT = {'797': 'rank 2: next entry uploaded during the workload, one place step, one pack-and-hash step, evidence '
               'verified, a failed upload back on the old steps; off unchanged; a bundle sealed with '
               '--no-controller-overlap (a plan session flag) equals one sealed with the switch off',
        '798': 'rank 4: image layers sealed by default for an exposed B3 or B1 bundle with the asset-copy '
               'declaration, none elsewhere; off unchanged',
        '799': 'rank 5: the same admitted set at every state and the same replies and counts, producer grammar '
               'only; off unchanged'}


def run_group(number):
    total = 0
    for name, neutralisations in (GROUPS[number],) + MORE.get(number, ()):
        status, detail = run_part(number, name, neutralisations)
        if status != 'PASS':
            return status, detail
        total += len(neutralisations)
    return 'PASS', '%d neutralisations failed and restored, no model, no launch: %s' % (total, WHAT[number])


def run_part(number, name, neutralisations):
    if number == '797':
        # Imported before any redirect: the controller checks import the gate module, which wraps sys.stdout.
        import ordinary_final_controller_checks  # noqa: F401
    space = globals()
    observe, expected = space['observe_' + name], space['expected_' + name]
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            first = observe()
            broken = []
            for n in neutralisations:
                with space[n]():
                    broken.append(caught(observe))
            again = observe()
    except Exception as exc:
        return 'FAIL', '%s: %s %s' % (name, type(exc).__name__, str(exc)[:300])
    if first != expected():
        return 'FAIL', '%s as built: %s' % (name, str(first)[:900])
    for n, value in zip(neutralisations, broken):
        if value == expected():
            return 'FAIL', '%s still passes under %s' % (name, n)
    if again != expected():
        return 'FAIL', '%s after restore: %s' % (name, str(again)[:400])
    return 'PASS', ''


if __name__ == '__main__':
    for n in (sys.argv[1:] or sorted(GROUPS)):
        status, detail = run_group(n)
        print(n, status, detail)
