#!/usr/bin/env python3
"""Executed proofs of the model run on RunPod (rp_model.py, pod_model.py): fixtures only, no model, no GPU, no
network, no process. Run by runpod_checks.py with its own, or alone:

    py -3.12 -X utf8 tools/runpod/rp_model_checks.py

Each proof passes as built and fails by an assertion with its one guard switched off (runpod_checks.py's rule).
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_model as pod  # noqa: E402
import rp_core as core  # noqa: E402
import rp_model as model  # noqa: E402
import rp_work as work  # noqa: E402

lr = pod.lr
GPU = 'NVIDIA GeForce RTX 3090'
SMI = 'NVIDIA GeForce RTX 3090, 580.1, 24576 MiB'
BIG = 64 * 10 ** 9


def refused(fn, *a, **k):
    """The refusal's text, or None when nothing was refused."""
    try:
        fn(*a, **k)
    except (core.Refused, lr.StageRefusal) as exc:
        return str(exc) or 'refused'
    return None


def true(*a, **k):
    return True


def nothing(*a, **k):
    return None


def reply(text='{"label": "x", "reason": "r", "item_id": "i"}', call='c1', agent='G1', asked='a' * 64):
    return dict(call_id=call, agent=agent, backend_ok=True, payload={'sha256': asked}, reply={'text': text})


def arm_evidence(folder, texts):
    """One document's B1 evidence: its measurement rows and reply records."""
    base = folder / 'B1' / 'b1' / 'groups'
    (base / 'audit' / 'model_replies').mkdir(parents=True)
    lr.write(base / 'replay_measurement.json', {'rows': [dict(call_id='c%d' % n, failure=None, output_tokens=5,
                                                               max_new_tokens=100, length_reached_allowance=False)
                                                          for n in range(len(texts))]})
    for n, text in enumerate(texts):
        lr.write(base / 'audit' / 'model_replies' / ('%d.json' % n), reply(text, 'c%d' % n, asked=str(n) * 64))


def rows_of(doc, good=True):
    return [dict(item=doc, arm=a, exit_code=0 if good else 2, seconds=10.0, integrity_passed=good) for a in ('B3', 'B1')]


def recorded_run(folder, ids, **plan_changes):
    """A recorded light run of these documents, its texts all equal."""
    rows, payload = [], {}
    for i in ids:
        payload[i + '/items.json'] = b'{}'
        rows.append(dict(id=i, files={'items.json': work.sha(b'{}')},
                         b1=dict(checkpoints=[{'name': 'groups'}], replay={'prompt_count': 2})))
    lite = model.light()
    items, code, lock = lite.deterministic_tar(payload), lite.deterministic_tar({'a.py': b'1\n'}), b'a==1\nlangdetect==1\n'
    pin = json.dumps({'environment': {}, 'install_lock_sha256': work.sha(lock), 'assets': {'sha256': 'f' * 64, 'members': {}}, 'models': []}).encode()
    plan = dict(schema='light-run-plan-v1', run_id='x', commit='c' * 40, arms=['B3', 'B1'], b1_passes=[],
                code={'archive_sha256': work.sha(code), 'files': {'a.py': work.sha(b'1\n')}}, pin_sha256=work.sha(pin),
                remote_script_sha256=lite.sha_file(lite.REMOTE_SCRIPT), item_timeout_seconds=10, filesystem={},
                items=dict(set='s', list=rows, list_sha256=lite.sha_bytes(lite.canonical(rows)),
                           archive_sha256=work.sha(items)))
    plan.update(plan_changes)
    folder.mkdir(parents=True)
    for name, data in (('code.tar.gz', code), ('items.tar.gz', items), ('pin.json', pin), ('install.lock', lock),
                       ('plan.json', json.dumps(plan).encode())):
        (folder / name).write_bytes(data)
    return folder


def packed(e):
    """A prepared package unpacked as pod_entry.py leaves it, and its plan."""
    if not (e.folder / 'W').exists():
        model.prepare([recorded_run(e.folder / 'r1', ['d1']), recorded_run(e.folder / 'r2', ['d2'])], e.folder / 'W')
    place = e.folder / 'pack'
    (place / 'tools' / 'loop').mkdir(parents=True)
    (place / 'tools' / 'loop' / 'light_remote.py').write_bytes(model.light().REMOTE_SCRIPT.read_bytes())
    (place / 'input').mkdir()
    for f in (e.folder / 'W').iterdir():
        (place / 'input' / f.name).write_bytes(f.read_bytes())
    return place, json.loads((e.folder / 'W' / 'plan.json').read_text())


class Swap:
    """Attributes replaced for one proof and put back."""

    def __init__(self, *changes):
        self.changes = changes

    def __enter__(self):
        self.kept = [(o, n, getattr(o, n)) for o, n, _ in self.changes]
        for o, n, v in self.changes:
            setattr(o, n, v)

    def __exit__(self, *exc):
        for o, n, v in self.kept:
            setattr(o, n, v)


def pod_run(e, bad=(), gpu=GPU, smi=SMI, before=nothing, pins=None):
    """The pod's own command_run over a package, with the machine, the downloads and the two arms faked.
    Returns (exit code, the lines it printed)."""
    e.folder.mkdir(parents=True, exist_ok=True)
    place, _ = packed(e)
    out = e.folder / 'out'
    out.mkdir()
    cfg = dict(model.config(), disk_gb=10)
    said = []

    def run_arms(run, plan, pin):
        before()
        if pins is not None:
            pins.append(pin)
        doc = plan['items']['list'][0]['id']
        arm_evidence(run / 'evidence' / doc, [reply()['reply']['text']] * 2)
        lr.write(run / 'run_results.json', rows_of(doc, doc not in bad))
    with Swap((lr, 'LIGHT', e.folder / 'light'), (lr, 'stage_run', run_arms), (lr, 'machine_facts', lambda: {
            'nvidia_smi': smi, 'mem_total_kib': 2 ** 26}), (pod, 'frozen', nothing), (pod, 'stage_weights', nothing),
              (pod, 'stage_env', nothing), (pod, 'cgroup', lambda root=None: dict(limit_bytes=BIG, own_bytes=7)),
              (lr, 'provenance', lambda *a: {'machine': {}})):
        lr.LIGHT.mkdir()
        code = pod.command_run(place, {'SHIMMER_VOLUME': str(e.folder / 'v'), 'SHIMMER_OUT': str(out), 'SHIMMER_GPU': gpu},
                               [], cfg, lambda line, flush=False: said.append(line))
    return code, said


class Body(io.BytesIO):
    status = 200


def switched(**over):
    """The shipped configuration with the vLLM switch on under a recorded decision, or with `over`."""
    cfg = json.loads((core.ROOT / 'config' / 'runpod_model.json').read_text(encoding='utf-8'))
    return dict(cfg, vllm=dict(cfg['vllm'], **dict(dict(on=True, producer_decision='D-001'), **over)))


def register(proof):
    @proof(lr, 'refuse', nothing)
    def vllm_ships_off_and_goes_on_only_under_a_decision(e):
        shipped = json.loads((core.ROOT / 'config' / 'runpod_model.json').read_text(encoding='utf-8'))
        assert shipped['vllm']['on'] is False and model.config() == shipped and model.code() == model.CODE
        on = pod.engine(switched())
        assert (on['disk_gb'], on['min_cuda']) == (shipped['vllm']['disk_gb'], shipped['vllm']['min_cuda'])
        for bad in (dict(producer_decision=None), dict(producer_decision='soon'), dict(on='true')):
            assert refused(pod.engine, switched(**bad)), bad
        assert set(model.code()) <= set(model.CODE)
        assert work.sha((core.ROOT / shipped['vllm']['lock']).read_bytes().replace(b'\r\n', b'\n')) == shipped['vllm']['lock_sha256']

    @proof(lr, 'refuse', nothing)
    def vllm_stage_refuses_older_code_another_lock_and_a_broken_build(e):
        run, plan = e.folder / 'run', lambda files: {'code': {'files': files}, 'items': {'list': [{'id': 'd1'}]}}
        (run / 'items' / 'd1').mkdir(parents=True)
        lr.write(run / 'items' / 'd1' / 'replay_prompts.json', {'schema': 'neg-advisor-v1'})
        package, calls, new = e.folder / 'p', [], {'scripts/vllm_bare.py': 1, 'config/vllm_sites.json': 1}
        cfg = switched(lock='x.lock', lock_sha256=work.sha(b'vllm==1'))
        package.mkdir()
        (package / 'x.lock').write_bytes(b'vllm==1')

        def stage(files=new, cfg=cfg, code=0):
            return pod.stage_vllm(package, plan(files), cfg, run, lambda argv, **k: calls.append(argv) or
                                  SimpleNamespace(returncode=code))
        with Swap((lr, 'LIGHT', e.folder / 'light')):
            got = stage()
            assert any('--require-hashes' in c for c in calls) and 'env_vllm' in got['SHIMMER_VLLM_PYTHON']
            agents, job = got['SHIMMER_VLLM_AGENTS'].split(','), json.loads(got['SHIMMER_VLLM_JOB'])
            assert 'BARE_MODEL' in agents and 'PROCESSOR' in agents and 'JUDGE' not in agents
            assert job['producer_decision'] == 'D-001' and job['batch'] == 1
            assert refused(stage, {'scripts/other.py': 1}) and refused(stage, code=1)
            assert refused(stage, cfg=switched(lock='x.lock', lock_sha256='0' * 64))
            lr.write(run / 'items' / 'd1' / 'replay_prompts.json', {'schema': 'b3-prompt-replay-v1'})
            assert 'two engines' in (refused(stage) or '')

    @proof(pod, 'vllm_on', lambda cfg: False)
    def vllm_switch_reaches_both_arms_and_only_when_on(e):
        seen, real = [], lr.stage_run
        base = model.config
        with Swap((pod, 'stage_vllm', lambda *a: {'SHIMMER_VLLM_AGENTS': 'BARE_MODEL'})):
            for cfg in (base(), switched()):
                with Swap((model, 'config', lambda: cfg)):
                    assert pod_run(SimpleNamespace(folder=e.folder / str(len(seen))), pins=seen)[0] == 0
        assert lr.stage_run is real
        assert ['SHIMMER_VLLM_AGENTS' in p.get('environment', {}) for p in seen[::2]] == [False, True]

    @proof(pod, 'holds_word', true)
    def pod_refuses_another_card_than_the_spec_names(e):
        cfg, facts = model.config(), {'nvidia_smi': SMI, 'mem_total_kib': 2 ** 26}
        assert refused(pod.stage_hardware, cfg, GPU, facts, None, BIG) is None
        for smi in ('NVIDIA A40, 580.1, 46068 MiB', 'NVIDIA RTX PRO 4000 Blackwell, 580.1, 24467 MiB'):
            assert 'another card' in (refused(pod.stage_hardware, cfg, GPU, dict(facts, nvidia_smi=smi), None, BIG) or '')

    @proof(lr, 'refuse', nothing)
    def pod_refuses_a_machine_below_the_floors(e):
        cfg, facts = model.config(), {'nvidia_smi': SMI, 'mem_total_kib': 2 ** 26}
        assert refused(pod.stage_hardware, cfg, GPU, facts, BIG, BIG) is None
        for f, limit, free in ((dict(facts, nvidia_smi='NVIDIA GeForce RTX 3090, 580.1, 16000 MiB'), None, BIG),
                               (facts, 12 * 10 ** 9, BIG), (dict(facts, mem_total_kib=2 ** 23), None, BIG),
                               (facts, None, 10 ** 9), (dict(facts, nvidia_smi=SMI + '\n' + SMI), None, BIG)):
            assert refused(pod.stage_hardware, cfg, GPU, f, limit, free)

    @proof(model, 'need', nothing)
    def a_card_the_pinned_packages_cannot_drive_gets_no_spec(e):
        plan = {'items': {'list': []}}
        for gpu in ('NVIDIA RTX PRO 4000 Blackwell', 'NVIDIA GeForce RTX 5090', 'NVIDIA A10'):
            assert refused(model.build_spec, plan, model.config(), 'l-one', 'smoke', gpu, 0.5, 30, 'v1', 'EU-RO-1', 'b' * 64)

    @proof(pod, 'right', lambda path, want: path.is_file())
    def a_downloaded_file_of_other_bytes_is_never_used(e):
        want, to = {'bytes': 4, 'sha256': work.sha(b'good')}, e.folder / 'w' / 'f'
        assert refused(pod.download, 'u', to, want, lambda u, n: Body(b'evil'), nothing) and not to.exists()
        pod.download('u', to, want, lambda u, n: Body(b'good'), nothing)
        assert to.read_bytes() == b'good'

    @proof(pod, 'TRIES', 1)
    def a_broken_download_goes_on_where_it_stopped(e):
        asked = []

        def opener(url, start):
            asked.append(start)
            r = Body(b'good'[start:start + 2])
            r.status = 206 if start else 200
            return r
        why = refused(pod.download, 'u', e.folder / 'f', {'bytes': 4, 'sha256': work.sha(b'good')}, opener, nothing)
        assert why is None and asked == [0, 2]

    @proof(lr, 'parallel_check', nothing)
    def weights_are_hashed_against_the_pin_on_the_pod(e):
        pin = {'assets': {'sha256': 'f' * 64, 'members': {'hf_cache/m': {'bytes': 4, 'sha256': work.sha(b'good')}}}}

        def fetch(cache, *a):
            (cache / 'hf_cache').mkdir(parents=True, exist_ok=True)
            (cache / 'hf_cache' / 'm').write_bytes(fetch.data)
        with Swap((lr, 'LIGHT', e.folder / 'light')):
            fetch.data = b'good'
            pod.stage_weights(pin, '', model.config(), e.folder / 'v', fetch)
            fetch.data = b'evil'
            assert refused(pod.stage_weights, pin, '', model.config(), e.folder / 'v', fetch)

    @proof(pod, 'name_by_hash', nothing)
    def a_package_an_index_spells_differently_gets_the_pins_name(e):
        cfg, wheels = model.config(), e.folder / 'wheels'
        pin = {'models': [], 'assets': {'members': {'wheels/pin-1.whl': {'bytes': 4, 'sha256': work.sha(b'good')}}}}

        def fetched(argv, **k):
            wheels.mkdir(exist_ok=True)
            (wheels / 'Index_spelling-1.whl').write_bytes(b'good')
            (wheels / 'other-1.whl').write_bytes(b'evil')
            return SimpleNamespace(returncode=0)
        pod.fetch_store(e.folder, pin, '', cfg, call=fetched)
        assert sorted(f.name for f in wheels.iterdir()) == ['other-1.whl', 'pin-1.whl']

    @proof(pod, 'public_lock', lambda text, cfg: text)
    def only_the_package_no_index_has_is_left_out_of_the_lock(e):
        cfg = model.config()
        assert pod.public_lock('a==1 --hash=x\nlangdetect==1.0.9 --hash=y\nb==2\n', cfg) == 'a==1 --hash=x\nb==2\n'
        pin = {'assets': {'members': {cfg['built_on_pod']['wheel']: 1, 'wheels/a.whl': 2}}}
        assert pod.wanted(pin, cfg) == {'wheels/a.whl': 2}

    @proof(lr, 'refuse', nothing)
    def pod_refuses_an_image_of_another_python_or_a_broken_build(e):
        run, pin = e.folder / 'run', {'install_lock_sha256': work.sha(b'a==1\n'), 'assets': {'sha256': 'f' * 64}}
        run.mkdir()
        (run / 'install.lock').write_bytes(b'a==1\n')
        data, calls = b'sdist', []
        cfg = model.config()
        cfg['built_on_pod'].update(bytes=5, sha256=work.sha(data))

        def stage(version, code=0):
            return refused(pod.stage_env, run, dict(pin, python_version=version), cfg, lambda argv, **k: calls.append(argv) or
                           SimpleNamespace(returncode=code, stdout=b'', stderr=b''), lambda u, n: Body(data))
        with Swap((lr, 'LIGHT', e.folder / 'light')):
            assert stage(pod.platform.python_version()) is None
            assert any('verify-env' in c for c in calls) and any('--require-hashes' in c for c in calls)
            assert stage('3.11.1') and stage(pod.platform.python_version(), 1)

    @proof(pod, 'all_good', true)
    def a_document_that_failed_fails_the_run(e):
        code, said = pod_run(e, bad=('d2',))
        assert code == 2
        items = [json.loads(x.split(' ', 1)[1]) for x in said if x.startswith('SHIMMER_ITEM ')]
        assert [i['ok'] for i in items] == [True, True, False, False]

    @proof(pod, 'report', lambda run, out, doc, rows, emit=print: True)
    def pod_run_keeps_every_document_and_prints_its_lines(e):
        code, said = pod_run(e)
        assert code == 0 and [json.loads(x.split(' ', 1)[1])['id'] for x in said if x.startswith('SHIMMER_ITEM ')] \
            == ['d1.1', 'd1.2', 'd2.1', 'd2.2']
        assert sorted(p.name for p in (e.folder / 'out' / 'evidence').iterdir()) == ['d1.tar.gz', 'd2.tar.gz']
        assert len(model.calls(model.members((e.folder / 'out' / 'evidence' / 'd1.tar.gz').read_bytes()))['B1']) == 2
        assert len((e.folder / 'out' / 'arms.jsonl').read_text().splitlines()) == 4
        assert (e.folder / 'out' / 'ram.json').is_file() and (e.folder / 'out' / 'provenance.json').is_file()

    @proof(pod, 'stage_hardware', nothing)
    def pod_run_stops_before_any_download_on_the_wrong_card(e):
        code, said = pod_run(e, smi='NVIDIA A40, 580.1, 46068 MiB')
        assert code == 3 and not any(x.startswith('SHIMMER_ITEM') for x in said)

    @proof(lr, 'stage_items', nothing)
    def pod_run_refuses_items_that_are_not_the_plans(e):
        model.prepare([recorded_run(e.folder / 'r1', ['d1'])], e.folder / 'W')
        (e.folder / 'W' / 'items.tar.gz').write_bytes(b'other')
        assert pod_run(e)[0] == 3

    @proof(pod, 'replies', lambda evidence, doc: [])
    def a_lost_reply_is_a_bad_line_never_a_missing_one(e):
        doc = dict(id='d', b1=dict(checkpoints=[{'name': 'groups'}], replay={'prompt_count': 2}))
        arm_evidence(e.folder / 'ev', ['{"label": "x"}'])
        assert [r['ok'] for r in pod.replies(e.folder / 'ev', doc)] == [True, False]
        assert [r['ok'] for r in pod.replies(e.folder / 'none', doc)] == [False, False]

    @proof(pod, 'cgroup', lambda root=None: dict(limit_bytes=None, own_bytes=None))
    def ram_is_the_containers_own_not_the_hosts(e):
        (e.folder / 'memory.max').write_text('25000000000\n')
        (e.folder / 'memory.stat').write_text('anon 8000000000\nfile 9000000000\n')
        got = pod.cgroup(e.folder)
        assert got['limit_bytes'] == 25 * 10 ** 9 and got['own_bytes'] == 8 * 10 ** 9
        (e.folder / 'memory.max').write_text('max\n')
        assert pod.cgroup(e.folder)['limit_bytes'] is None

    @proof(pod.RamWatch, 'sample', nothing)
    def ram_peak_is_the_largest_sample(e):
        values = iter((5, 9, 3, 3))
        watch = pod.RamWatch(lambda: dict(limit_bytes=None, own_bytes=next(values)))
        for _ in range(3):
            watch.sample()
        assert watch.figures()['own_peak_bytes'] == 9 and watch.samples == 3

    @proof(model, 'may_travel', true)
    def a_held_out_item_is_never_packed(e):
        for n, name in enumerate(('newpools_1', 'x_answer_key')):
            assert refused(model.prepare, [recorded_run(e.folder / ('r%d' % n), [name])], e.folder / ('W%d' % n))

    @proof(model, 'may_travel', true)
    def a_held_out_item_in_a_work_folder_gets_neither_package_nor_spec(e):
        for what in ('pack', 'spec'):
            for n, name in enumerate(('newpools_1', 'x_answer_key', 'd1')):
                folder, made = recorded_run(e.folder / (what + str(n)), [name]), []
                args = SimpleNamespace(what=what, work=str(folder), commit='HEAD', launch_id='l-one', kind='smoke',
                                             gpu=GPU, price=0.5, minutes=30, volume=None, data_center=None,
                                             workload='b' * 64, items='', smoke_launch=None)
                stop = lambda *a, **k: made.append(1) or (b'', b'')  # noqa: E731
                with Swap((work, 'pack', stop), (model, 'adapters', lambda w: {}),
                          (model.door, 'make_package', lambda *a: 'w'), (model, 'capped', lambda ctx, s: made.append(1) or s)):
                    why = refused(model.run, args, e.ctx)
                assert ('held out' in (why or '') and not made) if name != 'd1' else (why is None and made), (what, name, why)

    @proof(model, 'need', nothing)
    def runs_that_differ_or_were_changed_are_not_packed(e):
        a = recorded_run(e.folder / 'a', ['d1'])
        for n, b in enumerate((recorded_run(e.folder / 'b', ['d2'], commit='e' * 40), a,
                               recorded_run(e.folder / 'c', ['d3'], remote_script_sha256='0' * 64))):
            assert refused(model.prepare, [a, b] if n < 2 else [b], e.folder / ('W%d' % n))
        (a / 'items.tar.gz').write_bytes(b'changed')
        assert refused(model.recorded, a)

    @proof(core, 'trial_problem', nothing)
    def a_paid_launch_counts_against_the_trials_ceiling_too(e):
        e.set(smoke_max_usd=5)
        e.intent(cap=2.0)
        spec = model.build_spec({'items': {'list': []}}, model.config(), 'l-one', 'fetch', GPU, 0.5, 30, 'v1', 'EU-RO-1',
                                'b' * 64)[0]
        assert refused(model.capped, e.ctx, spec) is None
        with core.ledger_lock(e.ctx):
            core.append(e.ctx, 'intent', 'run-paid', **{k: v for k, v in core.view(e.ctx)['run-one']['intent'].items()
                                                        if k not in ('event', 'launch_id', 'time_utc')} | {
                'kind': 'paid', 'cost_cap_usd': 2.9})
        assert 'whole first trial' in (refused(model.capped, e.ctx, spec) or '')

    @proof(model, 'MARGIN', 1.0)
    def a_rate_a_rounding_over_the_catalogues_ends_no_pod(e):
        spec = model.build_spec({'items': {'list': []}}, model.config(), 'l-one', 'smoke', GPU, 0.5, 60, None, None, 'b' * 64)[0]
        assert not model.launcher.rate_too_high(spec, {'cost': 0.514}) and model.launcher.rate_too_high(spec, {'cost': 0.516})
        assert model.launcher.worst_case(spec, e.cfg) > 67 / 60 * 0.515

    @proof(model, 'usable', true)
    def the_fallback_is_the_other_usable_cards_in_stock_in_order(e):
        cfg = model.config()
        stock = {'NVIDIA L4': 0.2, 'NVIDIA A40': 0.5, 'NVIDIA RTX A5000': 0.3, 'NVIDIA L40S': 2.0, 'NVIDIA RTX A6000': 0.5}
        gpu, price = model.cheapest(stock, cfg)
        more = model.fallback(stock, cfg, gpu)
        assert gpu == 'NVIDIA RTX A5000' and more['fallback']['gpus'] == ['NVIDIA A40', 'NVIDIA RTX A6000']
        assert more['fallback']['max_usd_per_gpu_hour'] == round(cfg['pick_max_usd_per_hour'] * model.MARGIN, 4)
        spec = model.build_spec({'items': {'list': []}}, cfg, 'l-one', 'smoke', gpu, price, 30, None, None, 'b' * 64)[0]
        assert model.launcher.check_spec(dict(spec, items_expected=1, **more)) == []
        assert model.fallback({gpu: price}, cfg, gpu) == {}

    @proof(model, 'replies_of', lambda docs: 1)
    def the_spec_is_one_the_launcher_accepts_and_counts_its_replies(e):
        _, plan = packed(e)
        e.own_volume()
        spec, docs = model.build_spec(plan, model.config(), 'l-one', 'smoke', GPU, 0.5, 30, 'v1', 'EU-RO-1', 'b' * 64, ['d1'])
        spec = model.capped(e.ctx, spec)
        assert spec['items_expected'] == 2 and docs == ['d1'] and spec['restricted'] is True
        assert spec['command'][-2:] == ['--items', 'd1'] and not model.launcher.smoke_size_problem(spec, e.cfg)
        assert 'smoke_max_items' in model.launcher.smoke_size_problem(dict(spec, items_expected=e.cfg['smoke_max_items'] + 1), e.cfg)

    @proof(work, 'same_back', true)
    def an_adapter_upload_that_does_not_read_back_is_refused(e):
        e.own_volume()
        data = e.folder / 'adapter'
        data.write_bytes(b'weights')
        real = e.s3

        def lossy(ctx, volume, center):
            client = real(ctx, volume, center)
            client.put = nothing
            client.get = lambda path, most: b'other'
            return client
        files = {work.sha(b'weights'): data}
        assert refused(model.put_adapters, e.ctx, lossy, 'v1', 'EU-RO-1', files)
        assert model.put_adapters(e.ctx, real, 'v1', 'EU-RO-1', files) == 1
        assert (e.vol.folder / 'light' / 'frozen' / work.sha(b'weights')).read_bytes() == b'weights'

    @proof(work, 'declared', true)
    def adapters_go_to_no_undeclared_volume(e):
        data = e.folder / 'adapter'
        data.write_bytes(b'weights')
        assert refused(model.put_adapters, e.ctx, e.s3, 'v1', 'EU-RO-1', {work.sha(b'weights'): data})

    @proof(model, 'tally', lambda here, there: dict(calls_here=0, calls_there=0, same_question=0, same_reply=0, same_label=0))
    def compare_counts_the_same_answers_and_gives_no_score(e):
        here = model.calls({'d/B1/x/model_replies/%d.json' % n: json.dumps(reply(t, asked=str(n))).encode()
                            for n, t in enumerate(('{"label": "a"}', '{"label": "b", "z": 1}', '{"label": "c"}', 'no'))})
        there = model.calls({'d/B1/x/model_replies/%d.json' % n: json.dumps(reply(t, asked=str(n))).encode()
                             for n, t in enumerate(('{"label": "a"}', '{"label": "b", "z": 2}', '{"label": "d"}', 'no'))})
        got = model.tally(here['B1'], there['B1'])
        assert got == dict(calls_here=4, calls_there=4, same_question=4, same_reply=2, same_label=2)

    @proof(pod, 'hub_files', lambda pin, cfg: [('https://huggingface.co/x/resolve/main/' + n, 'x/' + n, 1) for n in
                                               ('model.safetensors', 'config.json')])
    def every_download_names_a_pinned_revision(e):
        cfg = model.config()
        files = pod.hub_files({'models': [dict(model_id='BAAI/bge-m3', revision='a' * 40, files={
            'model.safetensors': 1, 'config.json': 2})]}, cfg)
        at = {f[1].rsplit('/', 1)[1]: f[0] for f in files}
        assert '/resolve/%s/' % cfg['hub_revisions']['BAAI/bge-m3/model.safetensors'] in at['model.safetensors']
        assert '/resolve/%s/' % ('a' * 40) in at['config.json'] and all('/snapshots/' + 'a' * 40 in f[1] for f in files)

    @proof(model.light(), 'lambda_launch_refusal', nothing)
    def lambda_stays_refused(e):
        lite = model.light()

        def reached():
            raise AssertionError('a Lambda launch went past its refusal')
        with Swap((lite, 'provider', reached)):
            try:
                lite.launch('p', 10, ('gpu_1x_a10',), {}, {})
            except lite.LightRefusal as exc:
                assert 'Lambda is retired' in str(exc)


if __name__ == '__main__':
    import runpod_checks
    runpod_checks.PROOFS.clear()
    register(runpod_checks.proof)
    sys.exit(runpod_checks.main())
