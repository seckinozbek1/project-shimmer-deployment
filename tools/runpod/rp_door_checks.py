#!/usr/bin/env python3
"""Executed proofs of the route without a volume (pod_door.py, rp_door.py): the pod, its proxy and its work are faked,
no network, no process. Run by runpod_checks.py with its own, or alone:

    py -3.12 -X utf8 tools/runpod/rp_door_checks.py

Each proof passes as built and fails by an assertion with its one guard switched off (runpod_checks.py's rule).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import urllib.error
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_door  # noqa: E402
import pod_entry  # noqa: E402
import rp_api as api  # noqa: E402
import rp_core as core  # noqa: E402
import rp_door as door  # noqa: E402
import rp_launch as launcher  # noqa: E402
import rp_model as model  # noqa: E402
import rp_reaper as reaper  # noqa: E402
import rp_work as work  # noqa: E402

A, B = 'NVIDIA RTX A5000', 'NVIDIA GeForce RTX 3090'


def true(*a, **k):
    return True


def nothing(*a, **k):
    return None


class Answer(io.BytesIO):
    status = 200


class Proxy:
    """What stands between the laptop and the pod's door. `drop` calls are lost, and the answers of others too."""

    def __init__(self, pod, drop=()):
        self.pod, self.drop, self.calls, self.on_call = pod, set(drop), 0, nothing

    def open(self, req, timeout):
        u = urllib.parse.urlsplit(req.full_url)
        assert u.scheme == 'https' and u.netloc == 'new1-8080.proxy.runpod.net'
        self.calls += 1
        self.on_call()
        if self.calls in self.drop:
            raise ConnectionResetError
        status, data = self.pod.answer(req.get_method(), req.selector, req.get_header('X-door'), lambda: req.data or b'')
        if -self.calls in self.drop:        # the pod took it, the answer was lost
            raise TimeoutError
        if status != 200:
            raise urllib.error.HTTPError(req.full_url, status, 'x', {}, io.BytesIO(data))
        return Answer(data)


class Ended:
    @staticmethod
    def poll():
        return 0


class Trial:
    """A packed workload, a door launch of it, its pod's door and the laptop's client."""

    def __init__(self, e, rc, extra=True, **launch):
        self.e, self.rc, e.ctx.doors, self.started = e, rc, e.folder / 'doors', []
        e.ctx.sleep = self.sleep
        extra_file = e.folder / 'adapter'
        extra_file.write_bytes(b'tuned' * 3)
        self.store = {work.sha(b'tuned' * 3): extra_file}
        pin = e.folder / 'pin.json'          # the fixture's store file stands as a pinned adapter
        pin.write_text(json.dumps({'files': {'adapter': {'sha256': work.sha(b'tuned' * 3)}}}))
        cfg = e.folder / 'locked.json'
        cfg.write_text(json.dumps(dict(json.loads(rc.launcher.LOCKED_CONFIG.read_text()), adapter_pin=str(pin))))
        e.ctx.locked_config = cfg
        listing, package = work.pack('HEAD', ['.'], {}, rc.fake_git(rc.FILES))
        self.workload = door.make_package(e.ctx, e.folder / 'pack', listing, package, self.store)
        self.uploads = door.packed(e.ctx, self.workload)['uploads']
        self.code = e.launch(**dict(dict(door=True, items_expected=3, workload_sha256=self.workload,
                                         command=['python3', '-u', 'tools/runpod_jobs/pod_gate.py']), **launch))
        self.naps = 0

    def sleep(self, seconds):
        self.naps += 1
        assert self.naps < 500, 'it never ends'
        self.e.wait(seconds=seconds)

    def body(self):
        return self.e.fake.made()[-1][2]

    def token(self):
        return door.token_file(self.e.ctx, 'run-one').read_text()

    def pod(self, code=0, items=3, starts=True):
        """The pod's side: the real door and the real pod_entry.py; the work itself only prints its items."""
        def start(command):
            self.started.append(command)
            if starts:
                lines = [b'SHIMMER_ITEM {"text": "{}", "ok": true}\n'] * items
                pod_entry.main(command[3:], {'SHIMMER_DEADLINE_UTC': '2030-01-02T00:00:00Z'},
                               lambda *a, **k: self.rc.Child(lines, code), self.e.folder / 'podwork')
            return Ended()
        self.made = pod_door.Door(self.e.folder / 'podroot', 'run-one', self.workload, ['python3', 'run.py'],
                                  self.body()['env'][door.ENV_NAME], start)
        return self.made

    def follow(self, proxy):
        return door.follow(self.e.ctx, lambda pid, token: door.Client(pid, token, proxy), 'run-one', nothing)

    def put(self, name, data=None, start=0, token=None):
        data = Path(self.uploads[name]).read_bytes() if data is None else data
        return self.made.answer('PUT', '/in/%s?start=%d' % (name, start), token or self.token(), lambda: data)


def loose_files(self):
    class Any:
        get = staticmethod(lambda name: (self.out / name) if (self.out / name).is_file() else None)
        items = staticmethod(lambda: ())
    return Any


def plain_token(ctx, lid):
    real = door.token_file(ctx, lid)
    real.parent.mkdir(parents=True, exist_ok=True)
    real.write_text('t' * 43)
    return 't' * 43


def register(rc):
    proof = rc.proof

    @proof(door, 'send', nothing)
    def door_run_from_launch_to_checked_results(e):
        t = Trial(e, rc)
        assert t.code == core.OK
        pod = t.pod()
        token = t.token()
        assert t.follow(Proxy(pod))[0] == core.OK and pod.done
        assert work.result_problem(e.ctx, 'run-one', core.view(e.ctx)['run-one']) is None
        assert not door.token_file(e.ctx, 'run-one').exists() and token
        assert len(t.started) == 1 and t.started[0][3:] == [str(e.folder / 'podroot'), 'run-one', t.workload, 'python3', 'run.py']
        assert (e.folder / 'podroot' / 'light' / 'frozen' / list(t.store)[0]).read_bytes() == b'tuned' * 3

    @proof(door, 'new_token', plain_token)
    def door_token_is_in_no_record_and_not_handed_to_runpod(e):
        t = Trial(e, rc)
        token, body = t.token(), json.dumps(t.body())
        assert len(token) >= 43 and t.body()['env'][door.ENV_NAME] == hashlib.sha256(token.encode()).hexdigest()
        assert token not in body and t.body()['ports'] == ['8080/http']
        for f in e.folder.rglob('*'):
            if f.is_file() and f != door.token_file(e.ctx, 'run-one'):
                assert token.encode() not in f.read_bytes(), f.name

    @proof(pod_door.Door, 'known', true)
    def door_answers_nothing_without_the_token(e):
        t = Trial(e, rc)
        pod = t.pod()
        for method, path in (('GET', '/state'), ('GET', '/out'), ('GET', '/out/RESULT.json'), ('POST', '/done'),
                             ('PUT', '/in/list.json?start=0'), ('GET', '/')):
            for token in (None, '', 'x', t.token()[:-1], hashlib.sha256(t.token().encode()).hexdigest()):
                assert pod.answer(method, path, token, lambda: b'x') == (404, b'')
        assert not t.started

    @proof(pod_door, 'matches', true)
    def door_refuses_an_upload_of_other_bytes(e):
        t = Trial(e, rc)
        t.pod()
        assert t.put('list.json', Path(t.uploads['list.json']).read_bytes() + b' ')[0] == 400
        assert t.put('package.tar')[0] == 404       # nothing but the list may come first
        assert t.put('list.json')[0] == 200
        good = Path(t.uploads['pod_entry.py']).read_bytes()
        assert t.put('pod_entry.py', b'x' * len(good))[0] == 400 and t.put('pod_entry.py', good + b'x')[0] == 400
        for other in ('run.sh', 'store/' + 'a' * 64, '../x', 'RESULT.json'):
            assert t.put(other, b'x')[0] == 404
        assert t.put('pod_entry.py')[0] == 200 and not t.started

    @proof(pod_door, 'arrived', lambda place: False)
    def door_refuses_a_file_that_comes_twice(e):
        t = Trial(e, rc)
        t.pod(starts=False)
        names = ['list.json'] + [n for n in t.uploads if n != 'list.json']
        assert [t.put(n)[0] for n in names] == [200] * 4 and len(t.started) == 1
        assert [t.put(n)[0] for n in names] == [409] * 4 and len(t.started) == 1

    @proof(pod_door.Door, 'files', loose_files)
    def door_serves_only_the_results_folder(e):
        t = Trial(e, rc)
        pod = t.pod()
        pod.out.mkdir(parents=True)
        (pod.out / 'run.log').write_bytes(b'mine')
        (pod.out.parent / 'secret').write_bytes(b'other')
        ask = lambda name: pod.answer('GET', '/out/' + name, t.token(), bytes)      # noqa: E731
        assert ask('run.log') == (200, b'mine')
        for name in ('../secret', '%2e%2e/secret', '..%2fsecret', str(pod.out.parent / 'secret'), '/etc/passwd', ''):
            assert ask(name) == (404, b'')

    @proof(launcher, 'check_spec', lambda spec: [])
    def door_spec_is_never_restricted_and_never_half_one(e):
        for n, change in enumerate((dict(restricted=True), dict(network_volume={'volumeId': 'v1', 'path': '/w'}, data_center='EU-RO-1'),
                                    dict(items_expected=None), dict(ports=['22/tcp']), dict(door='yes'),
                                    dict(env={door.ENV_NAME: 'a' * 64}))):
            assert launcher.check_spec(e.spec(**dict(dict(door=True, items_expected=3), **change))), n
        assert not launcher.check_spec(e.spec(door=True, items_expected=3, kind='paid'))

    @proof(door, 'too_late', true)
    def door_survives_lost_calls_and_a_sleeping_laptop(e):
        t = Trial(e, rc, minutes=60)
        proxy = Proxy(t.pod(), drop=(1, -3, 5, -6, 8, -10, 12, 14, -16))
        proxy.on_call = lambda: e.wait(minutes=5) if proxy.calls in (4, 9) else None
        with_small = pod_door.PIECE
        pod_door.PIECE = 700
        try:
            assert t.follow(proxy)[0] == core.OK and len(t.started) == 1
        finally:
            pod_door.PIECE = with_small

    @proof(door, 'good_copy', true)
    def door_result_of_other_bytes_is_never_kept(e):
        t = Trial(e, rc)
        pod = t.pod()
        pod.out.mkdir(parents=True)
        (pod.out / 'run.log').write_bytes(b'evil')
        client, to = door.Client('new1', t.token(), Proxy(pod)), e.folder / 'got' / 'run.log'
        assert not door.get_file(client, 'run.log', {'size': 4, 'sha256': work.sha(b'good')}, to) and not to.exists()
        assert door.get_file(client, 'run.log', {'size': 4, 'sha256': work.sha(b'evil')}, to) and to.read_bytes() == b'evil'

    @proof(door, 'collect', true)
    def door_says_done_only_from_a_whole_result(e):
        t = Trial(e, rc)
        pod = t.pod(starts=False)           # the work writes nothing and ends
        code, line = t.follow(Proxy(pod))
        assert code == core.UNCONFIRMED and 'without a RESULT.json' in line

    @proof(work, 'all_items', true)
    def door_run_with_too_few_items_did_not_end_well(e):
        t = Trial(e, rc)
        assert t.follow(Proxy(t.pod(items=2)))[0] == core.UNCONFIRMED

    @proof(door, 'too_late', lambda *a: False)
    def door_launch_not_fetched_before_its_pod_is_gone_has_failed(e):
        t = Trial(e, rc)
        proxy = Proxy(t.pod(), drop=range(1, 10000))
        code, line = t.follow(proxy)
        assert code == core.UNCONFIRMED and line.startswith('failed') and e.t < rc.T0.replace(hour=2)
        assert work.result_problem(e.ctx, 'run-one', core.view(e.ctx)['run-one'])

    @proof(pod_door, 'may_close', lambda door, now, began, ended: door.done or (now - ended > 600 if ended is not None
                                                                                else now - began > 900))
    def door_stays_open_after_the_work_until_the_laptop_has_it(e):
        t = Trial(e, rc)
        pod = t.pod(starts=False)
        assert not pod_door.may_close(pod, 800, 0, None) and pod_door.may_close(pod, 901, 0, None)
        pod.child = Ended()
        assert not pod_door.may_close(pod, 90000, 0, 8300)
        pod.done = True
        assert pod_door.may_close(pod, 9000, 0, 8999)

    @proof(pod_door, 'child_env', lambda environ: environ)
    def the_work_ends_early_enough_to_be_fetched(e):
        got = pod_door.child_env({'SHIMMER_DEADLINE_UTC': '2030-01-01T01:00:00Z', 'SHIMMER_DOOR_SHA256': 'x', 'A': 'b'})
        assert got == {'SHIMMER_DEADLINE_UTC': '2030-01-01T00:50:00Z', 'A': 'b'}

    @proof(door, 'package_problem', nothing)
    def a_door_launch_needs_its_own_package(e):
        t = Trial(e, rc)
        assert t.code == core.OK
        other = e.spec(launch_id='run-two', door=True, items_expected=3, workload_sha256='c' * 64)
        assert any('never packed' in x for x in rc.launcher.local_problems(e.ctx, other))   # this guard's own words
        Path(t.uploads['package.tar']).rename(e.folder / 'elsewhere')
        gone = e.spec(launch_id='run-two', door=True, items_expected=3, workload_sha256=t.workload)
        assert any('no longer here' in x for x in rc.launcher.local_problems(e.ctx, gone))
        assert e.launch(launch_id='run-two', door=True, items_expected=3, workload_sha256=t.workload) == core.REFUSED

    @proof(launcher, 'body_of', lambda spec, name, deadline, sha=None: {'name': name, 'cmd': [], 'env': {}})
    def door_pod_keeps_every_time_limit(e):
        body = Trial(e, rc).body()
        assert body.get('stopAt') == core.stamp(rc.T0.replace(minute=30)) and body.get('restarts') == {
            'policy': 'NEVER', 'terminateOnExit': True} and body.get('entrypoint') == ['timeout', '--kill-after=60', '1800']
        assert body['cmd'][:3] == ['python3', '-u', '-c'] and 'mounts' not in body and 'dataCenterIds' not in body

    # ---- D-1472: a laptop restart killed the doors and the pods ended with their results ------------------

    def spawner(e):
        started = []
        e.ctx.spawn_door = lambda command, log: started.append((command, log)) or 4242
        return started

    def follow_as_started(e, pod):
        return door.run_door(e.ctx, lambda pid, token: door.Client(pid, token, Proxy(pod)), 'run-one', nothing)

    @proof(reaper, 'resume_doors', nothing)
    def watchman_starts_a_dead_door_again_and_it_collects(e):
        t, started = Trial(e, rc), spawner(e)
        assert t.code == core.OK
        e.wait(minutes=1)
        reaper.one_pass(e.ctx, lambda ctx: e.client, True)
        assert not started                  # a launch's own door has RESUME_AFTER_S first
        e.wait(minutes=2)
        assert reaper.one_pass(e.ctx, lambda ctx: e.client, False).get('doors') == {'run-one': 'would start its door'}
        assert not started and not door.log_file(e.ctx, 'run-one').exists()
        out = reaper.one_pass(e.ctx, lambda ctx: e.client, True)
        assert out.get('doors') == {'run-one': 'door started again, pid 4242'} and len(started) == 1
        command, log = started[0]
        assert command[-3:] == [str(core.HERE / 'rp_door.py'), 'run-one', '--execute'] and log.parent == e.ctx.doors
        assert follow_as_started(e, t.pod())[0] == core.OK
        assert work.result_problem(e.ctx, 'run-one', core.view(e.ctx)['run-one']) is None
        e.wait(minutes=5)
        reaper.one_pass(e.ctx, lambda ctx: e.client, True)
        assert len(started) == 1

    @proof(door, 'running', lambda ctx, lid: False)
    def never_two_doors_of_one_launch(e):
        Trial(e, rc)
        started = spawner(e)
        e.wait(minutes=3)
        with door.held(e.ctx, 'run-one', nothing):          # a door of this launch runs
            assert door.resume(e.ctx, e.t) == {} and not started
        assert door.resume(e.ctx, e.t) == {'run-one': 'door started again, pid 4242'} and len(started) == 1

    @proof(door, 'held', lambda ctx, lid, say=None: contextlib.nullcontext())
    def a_second_door_waits_for_the_first(e):
        t = Trial(e, rc)
        pod, first, waited = t.pod(), contextlib.ExitStack(), []
        try:
            first.enter_context(door.held(e.ctx, 'run-one', nothing))
            e.ctx.sleep = lambda s: waited.append(s) or first.close()
            code = follow_as_started(e, pod)[0]
        finally:
            first.close()
        assert waited == [door.POLL_S] and code == core.OK

    @proof(door, 'resumable', lambda ctx, lid, entry, now: True)
    def a_door_is_started_only_where_one_is_missing(e):
        Trial(e, rc)
        e.intent('run-two', pod='p2')                        # no door
        started = spawner(e)
        e.wait(minutes=1)
        assert door.resume(e.ctx, e.t) == {}                 # too fresh
        e.wait(minutes=2)
        door.note_end(e.ctx, 'run-one', core.UNCONFIRMED, 'x')
        assert door.resume(e.ctx, e.t) == {}                 # its door returned
        door.end_file(e.ctx, 'run-one').unlink()
        token = door.token_file(e.ctx, 'run-one')
        token.rename(e.folder / 'away')
        assert door.resume(e.ctx, e.t) == {}                 # no token on this laptop
        (e.folder / 'away').rename(token)
        e.ctx.stop_file.write_text('stop')
        assert door.resume(e.ctx, e.t) == {}                 # a stop is ordered
        e.ctx.stop_file.unlink()
        assert not started and door.resume(e.ctx, e.t) == {'run-one': 'door started again, pid 4242'}
        e.wait(minutes=40)
        assert door.resume(e.ctx, e.t) == {} and len(started) == 1      # past its deadline

    @proof(door, 'note_end', nothing)
    def a_door_that_returned_is_not_started_again(e):
        t = Trial(e, rc)
        started = spawner(e)
        assert follow_as_started(e, t.pod(starts=False))[0] == core.UNCONFIRMED      # no RESULT.json
        e.wait(minutes=3)
        assert door.resume(e.ctx, e.t) == {} and not started

    @proof(door, 'marked', true)
    def a_launch_from_before_the_lock_is_never_resumed(e):
        Trial(e, rc)
        started = spawner(e)
        e.wait(minutes=3)
        door.mark_file(e.ctx, 'run-one').unlink()            # its token was made before doors held the lock
        assert door.resume(e.ctx, e.t) == {} and not started
        door.mark_file(e.ctx, 'run-one').write_text('x')
        assert door.resume(e.ctx, e.t) == {'run-one': 'door started again, pid 4242'}

    @proof(door, 'give_up', lambda ctx, lid, code, line: (code, line))
    def a_door_refused_for_good_ends_with_its_reason_and_an_alert(e):
        Trial(e, rc)
        started = spawner(e)
        code, line = door.run_door(e.ctx, lambda pid, token: door.Client('NOT AN ID', token), 'run-one', nothing)
        assert code == core.REFUSED and 'pod id' in line
        e.wait(minutes=3)
        assert door.resume(e.ctx, e.t) == {} and not started and e.alerts.count('door:run-one') == 1
        assert 'pod id' in json.loads(door.end_file(e.ctx, 'run-one').read_text())['line']

    @proof(door, 'door_tries', lambda ctx: 10 ** 6)
    def a_door_failing_for_a_passing_cause_is_retried_door_tries_times(e):
        Trial(e, rc)
        started = spawner(e)
        e.set(door_tries=2)
        e.wait(minutes=3)

        def broken(pid, token):
            raise PermissionError
        assert door.run_door(e.ctx, broken, 'run-one', nothing)[0] == core.UNCONFIRMED
        assert not door.end_file(e.ctx, 'run-one').exists() and 'door:run-one' not in e.alerts
        assert door.resume(e.ctx, e.t) and len(started) == 1           # started again
        assert door.run_door(e.ctx, broken, 'run-one', nothing)[0] == core.UNCONFIRMED
        assert door.end_file(e.ctx, 'run-one').exists() and e.alerts.count('door:run-one') == 1
        assert door.resume(e.ctx, e.t) == {} and len(started) == 1

    @proof(model, 'usable', true)
    def only_a_usable_card_under_the_price_is_picked(e):
        cfg = model.config()
        stock = {'NVIDIA RTX PRO 4000 Blackwell': 0.1, 'NVIDIA L4': 0.2, 'NVIDIA A40': 0.95, B: 0.5}
        assert model.cheapest(stock, cfg) == (B, 0.5) and model.cheapest(dict(stock, **{A: 0.27}), cfg) == (A, 0.27)
        assert model.cheapest(dict(stock, **{A: 0.27}), cfg, B) == (B, 0.5)
        for only, s in ((A, stock), (None, {'NVIDIA A40': 0.95})):
            try:
                assert not model.cheapest(s, cfg, only)
            except core.Refused:
                pass

    @proof(api.Client, 'stock', lambda self: {g['id']: 0.5 for g in self._get('/v2/catalog/gpus', {}).get('gpus')})
    def stock_is_what_runpod_says_a_pod_could_get(e):
        e.fake.raw['/v2/catalog/gpus'] = (200, {'gpus': [
            dict(id='a', availability='LOW', price={'secure': 0.5}), dict(id='b', availability='NONE', price={'secure': 0.5}),
            dict(id='c', price={'secure': 0.5}), dict(id='d', availability='HIGH', price={})]})
        asked = []
        once = e.client._once
        e.client._once = lambda method, path, query, body: asked.append(query) or once(method, path, query, body)
        assert e.client.stock() == {'a': 0.5}
        assert asked == [{'include': 'AVAILABILITY', 'product': 'POD', 'cloud': 'SECURE', 'count': '1'}]

    @proof(model, 'smoke_card', nothing)
    def a_paid_run_is_held_to_its_smokes_card(e):
        e.intent()
        assert model.smoke_card(e.ctx, 'paid', 'run-one') == 'GPU' and model.smoke_card(e.ctx, 'smoke', None) is None

    @proof(model, 'need', nothing)
    def a_door_spec_fits_the_launcher(e):
        plan = {'items': {'list': [dict(id='d1', b1=dict(checkpoints=[1], replay={'prompt_count': 2}))]}}
        make = lambda kind: model.build_spec(plan, model.config(), 'l-one', kind, B, 0.5, 30, None, None, 'b' * 64)     # noqa: E731
        spec = model.capped(e.ctx, make('smoke')[0])
        assert spec['door'] is True and spec['restricted'] is False and not launcher.check_spec(spec)
        try:
            make('fetch')
        except core.Refused:
            return
        raise AssertionError('a fetch with nothing to fill')


if __name__ == '__main__':
    import runpod_checks
    runpod_checks.PROOFS.clear()
    register(runpod_checks)
    sys.exit(runpod_checks.main())
