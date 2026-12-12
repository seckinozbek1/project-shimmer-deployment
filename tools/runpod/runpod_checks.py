#!/usr/bin/env python3
"""Executed proofs of the RunPod tools, against a fake RunPod. Nothing here can reach the network (sockets are
blocked), start a process, read a real key, write a real record or start a machine.

    py -3.12 -X utf8 tools/runpod/runpod_checks.py

Each proof runs twice: as built it must pass, and with its one guard switched off it must fail by an assertion
(any other error counts as a broken proof).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import re
import socket
import subprocess
import sys
import tarfile
import tempfile
import traceback
import types
import urllib.error
import zipfile
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_entry as entry  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runpod_jobs'))
import pod_tier0 as tier0_pod  # noqa: E402
import tier0_ask  # noqa: E402
import pod_reason  # noqa: E402
import reason_ask  # noqa: E402
import rp_api as api  # noqa: E402
import rp_close as closer  # noqa: E402
import rp_core as core  # noqa: E402
import rp_launch as launcher  # noqa: E402
import rp_ledger as opener_tool  # noqa: E402
import rp_reaper as reaper  # noqa: E402
import rp_s3 as s3  # noqa: E402
import rp_smoke as smoke_tool  # noqa: E402
import rp_stop as stopper  # noqa: E402
import rp_watch as watch  # noqa: E402
import rp_work as work  # noqa: E402

T0 = datetime(2030, 1, 1, tzinfo=timezone.utc)
IMAGE = 'example/image@sha256:' + 'a' * 64
TASK_XML = ('<Task><Settings><DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries><StopIfGoingOnBatteries>'
            'false</StopIfGoingOnBatteries><StartWhenAvailable>true</StartWhenAvailable><ExecutionTimeLimit>PT4M'
            '</ExecutionTimeLimit><Enabled>true</Enabled></Settings><Repetition><Interval>PT5M</Interval>'
            '</Repetition><Exec><Arguments>%s --execute</Arguments></Exec></Task>' % (core.HERE / 'rp_reaper.py'))


def blocked(*a, **k):
    raise RuntimeError('a proof tried to reach the network')


class Fake:
    """RunPod as documented: pods, volumes and the rest, with the failures a proof asks for."""

    def __init__(self, env):
        self.env, self.pods, self.volumes, self.price, self.cost = env, [], [], 1.0, 1.0
        self.calls, self.create_status, self.create_makes_pod, self.page = [], 201, True, 100
        self.stuck, self.raw, self.on_list, self.endpoints = set(), {}, None, []
        self.account, self.credit, self.extra_rate, self.bill = 'acct', 1000.0, 0.0, 7.5
        self.prices, self.out_of_stock, self.refusal = {}, {}, None      # other cards; {gpu: creates refused}

    def pod(self, pid, name, status='RUNNING', cost=None, created=None):
        self.pods.append(dict(id=pid, name=name, status=status, cost=self.cost if cost is None else cost,
                              createdAt=core.stamp(created or self.env.t)))

    def made(self):
        return [c for c in self.calls if c[0] == 'POST']

    def deleted(self):
        return [c[1].rsplit('/', 1)[1] for c in self.calls if c[0] == 'DELETE']

    def listing(self, key, rows, query):
        at = int(query.get('cursor', 0))
        more = at + self.page < len(rows)
        return 200, {key: rows[at:at + self.page],
                     'pagination': {'hasNextPage': more, 'nextCursor': str(at + self.page) if more else None}}

    def answer(self, method, path, query, body):
        if method == 'GET' and path in self.raw:
            return self.raw[path]
        if (method, path) == ('GET', '/v2/pods'):
            got = self.listing('pods', [dict(p) for p in self.pods], query)
            if self.on_list:
                hook, self.on_list = self.on_list, None
                hook()
            return got
        if (method, path) == ('POST', '/v2/pods'):
            pid = 'new%d' % len(self.made())
            if self.out_of_stock.get(body['gpu']['id'], 0) > 0:
                self.out_of_stock[body['gpu']['id']] -= 1
                return 400, {'detail': 'There are no longer any instances available with the requested specifications.'}
            if self.refusal:
                return 400, {'detail': self.refusal}
            if self.create_makes_pod:
                self.pod(pid, body['name'])
            return self.create_status, {'id': pid, 'cost': self.cost, 'name': body['name']}
        if path.startswith('/v2/pods/'):
            pid = path.rsplit('/', 1)[1]
            known = any(p['id'] == pid for p in self.pods)
            if method == 'DELETE':
                if pid not in self.stuck:
                    self.pods = [p for p in self.pods if p['id'] != pid]
                return (204 if known else 404), {}
            return (200 if known else 404), {}
        if path == '/v2/catalog/gpus':
            return 200, {'gpus': [{'id': g, 'price': {'secure': p, 'community': 0.1}}
                                  for g, p in dict({'GPU': self.price}, **self.prices).items()]}
        if path == '/v2/billing/pods':
            assert query.get('podId'), 'the bill of the whole account is the owner\'s business'
            return 200, {'records': [], 'metadata': {'totals': {'totalAmount': self.bill}}}
        if path == '/v2/account':
            return 200, {'id': self.account, 'email': None}
        if path == '/v2/account/limits':
            return 200, {'spendRate': {'limit': 80, 'current': self.extra_rate + sum(
                p['cost'] for p in self.pods if isinstance(p['cost'], (int, float)) and p['cost'] > 0)}}
        if path == '/v2/billing/balance':
            return 200, {'balanceAmount': self.credit, 'billingMode': 'PREPAID'}
        for end, key, rows in (('/v2/network-volumes', 'networkVolumes', self.volumes),
                               ('/v2/global-volumes', 'globalVolumes', []), ('/v2/queued-pods', 'queuedPods', []),
                               ('/v2/serverless', 'endpoints', self.endpoints), ('/v2/clusters', 'clusters', [])):
            if path == end:
                return self.listing(key, rows, query)
        raise AssertionError('an undocumented call: %s %s' % (method, path))

    def __call__(self, method, path, query=None, body=None):
        self.calls.append((method, path, body))
        status, got = self.answer(method, path, query or {}, body)
        return status, got if isinstance(got, bytes) else json.dumps(got).encode(), None


class Volume:
    """A network volume behind the S3 API: a folder. Answers only properly signed calls for that one volume."""

    def __init__(self, folder):
        self.folder, self.calls, self.status = folder, [], None
        folder.mkdir()

    def open(self, req, timeout):
        u = urllib.parse.urlsplit(req.full_url)
        assert u.netloc == 's3api-eu-ro-1.runpod.io' and u.path.startswith('/v1/') and req.get_header(
            'Authorization', '').startswith('AWS4-HMAC-SHA256 Credential=user_x/20300101/EU-RO-1/s3/aws4_request,')
        path = self.folder / u.path[len('/v1/'):]
        self.calls.append((req.get_method(), u.path))
        if self.status:
            raise urllib.error.HTTPError(req.full_url, self.status, 'x', {}, None)
        if req.get_method() == 'PUT':
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(req.data)
            return Reply(200, b'')
        if not path.is_file():
            raise urllib.error.HTTPError(req.full_url, 404, 'x', {}, None)
        return Reply(200, path.read_bytes())


class Child:
    """The work, as pod_entry.py sees it: lines it prints, then an exit code."""
    pid = None

    def __init__(self, lines, code):
        self.stdout, self.code, self.killed = lines, code, False

    def wait(self, timeout=None):
        return self.code

    def kill(self):
        self.killed = True


FILES = {'run.py': b'print(1)\n', 'prompts/a.txt': b'Say it.\n'}
VOL = dict(network_volume={'volumeId': 'v1', 'path': '/workspace'}, data_center='EU-RO-1', items_expected=3)


def fake_git(files):
    blobs = {hashlib.sha1(n.encode()).hexdigest(): (n, d) for n, d in files.items()}

    def git(args, data=b''):
        if args[0] == 'rev-parse':
            return b'f' * 40
        if args[0] == 'ls-tree':
            return b''.join(b'100644 blob %s\t%s\0' % (b.encode(), n.encode()) for b, (n, _) in blobs.items()
                            if args[-1] == '.' or n.startswith(args[-1]))
        return b''.join(b'%s blob %d\n%s\n' % (b.encode(), len(blobs[b][1]), blobs[b][1])
                        for b in data.decode().split())
    return git


class Env:
    def __init__(self, folder):
        self.t, self.alerts, self.xml = T0, [], TASK_XML
        self.cfg = json.loads((core.ROOT / 'config' / 'runpod_limits.json').read_text(encoding='utf-8'))
        self.limits = Path(folder) / 'limits.json'
        self.set(launches_enabled=True, hard_limit_usd=100, smoke_max_usd=100)
        self.ctx = core.Ctx(private=folder, results=Path(folder) / 'RESULTS', limits=self.limits, now=lambda: self.t,
                            alert=lambda key, text: self.alerts.append(key), task_xml=lambda: self.xml,
                            sleep=lambda s: None)
        self.ctx.doors = Path(folder) / 'doors'        # never this user's real door folder
        self.fake = Fake(self)
        self.client = api.Client(self.fake, sleep=lambda s: None)
        self.folder = Path(folder)
        opener_tool.open_ledger(self.ctx, 0)
        self.beat()
        self.vol, self.short = Volume(Path(folder) / 'volume'), None
        self.ctx._loop_module = lambda name: type('Floors', (), {
            'disk_problem': staticmethod(lambda size, where: self.short)})

    def s3(self, ctx, volume, center):
        return s3.Client(volume, center, ('user_x', 'not-a-secret'), ctx, self.vol)

    def own_volume(self):
        self.set(declared_network_volumes=[dict(id='v1', size_gb=30, created_utc=core.stamp(T0),
                                                usd_per_gb_month=0.07)])
        self.fake.volumes = [{'id': 'v1', 'name': 'v', 'size': 30}]

    def send(self, files=FILES):
        """Pack and upload a workload to the declared volume; returns its hash."""
        self.own_volume()
        return work.send(self.ctx, self.s3, 'v1', 'EU-RO-1', *work.pack('HEAD', ['.'], {}, fake_git(files)))

    def pod(self, wl, lid='run-one', lines=None, code=0, environ=None, deadline='2030-01-02T00:00:00Z', wrote=None, command=None,
            works=None):
        """The pod's side: the real pod_entry.py over the volume's folder. Returns the work's Child."""
        lines = [b'SHIMMER_ITEM {"text": "{\\"answer\\": 1}", "ok": true}\n'] * 3 if lines is None else lines
        child = Child(lines, code)

        def popen(command, **kw):
            child.started = command, kw
            for name, text in (wrote or {}).items():           # what the work itself writes into its results folder
                (Path(kw['env']['SHIMMER_OUT']) / name).write_text(text, encoding='utf-8')
            if works:                                           # the work itself, run here: (lines, exit code)
                child.stdout, child.code = works(command, kw)
            return child
        self.exit = entry.main([str(self.vol.folder), lid, wl, *(command or ['python3', 'run.py'])],
                               dict(environ or {}, SHIMMER_DEADLINE_UTC=deadline), popen,
                               self.folder / ('pod-' + lid))
        return child

    def result(self, lid='run-one'):
        return json.loads((self.vol.folder / 'jobs' / lid / 'out' / 'RESULT.json').read_text())

    def fetch(self, lid='run-one'):
        return work.fetch(self.ctx, self.s3, lid)[0]

    def set(self, **changes):
        self.cfg.update(changes)
        self.limits.write_text(json.dumps(self.cfg), encoding='utf-8')

    def beat(self, **changes):
        reaper.leave_trace(self.ctx, dict(dict(status='ok', execute=True, alert_failed=False,
                                               finished_utc=core.stamp(self.t)), **changes))

    def wait(self, **kw):
        self.t += timedelta(**kw)

    def spec(self, **changes):
        out = dict(launch_id='run-one', kind='smoke', gpu='GPU', gpu_count=1, image=IMAGE, disk_gb=50, minutes=30,
                   max_usd_per_gpu_hour=1.0, cost_cap_usd=2.0, workload_sha256='b' * 64,
                   command=['python3', '-u', 'tools/runpod_jobs/pod_gate.py'])
        out.update(changes)
        return out

    def launch(self, **changes):
        return launcher.launch(self.ctx, self.client, self.spec(**changes))[0]

    def intent(self, lid='run-one', minutes=30, pod=None, cap=2.0):
        name = core.pod_name(lid, self.t + timedelta(minutes=minutes))
        with core.ledger_lock(self.ctx):
            core.append(self.ctx, 'intent', lid, name=name, deadline_utc=core.stamp(self.t + timedelta(minutes=minutes)),
                        cost_cap_usd=cap, max_usd_per_hour=1.0, disk_usd_per_hour=0.0, kind='smoke', gpu='GPU',
                        gpu_count=1, image=IMAGE, workload_sha256='b' * 64, account_id='acct')
            if pod:
                core.append(self.ctx, 'created', lid, pod_id=pod, usd_per_hour=1.0)
        if pod:
            self.fake.pod(pod, name)
        return name

    def reap(self, execute=True):
        return reaper.reap(self.ctx, self.client, execute)

    def events(self):
        return [json.loads(x)['event'] for x in self.ctx.ledger.read_text().splitlines()][1:]


PROOFS = []


def proof(module, attr, off):
    """Register a proof with the one guard it stands on and that guard's switched-off form."""
    def wrap(fn):
        PROOFS.append((fn, module, attr, off))
        return fn
    return wrap


def yes(*a, **k):
    return True


def no(*a, **k):
    return False


def none(*a, **k):
    return None


# ---- the watchman -----------------------------------------------------------------------------------------

@proof(reaper, 'past_deadline', no)
def reaper_ends_a_pod_past_its_deadline(e):
    e.intent(pod='p1')
    assert e.reap()['kept'] == 1 and not e.fake.deleted()
    e.wait(minutes=31)
    out = e.reap()
    assert e.fake.deleted() == ['p1'] and not e.fake.pods and out['status'] == 'ok'
    assert e.events()[-1] == 'closed'


@proof(core, 'effective_deadline', lambda entry: core.parse(entry['intent']['deadline_utc']))
def reaper_ends_a_pod_whose_cost_cap_is_used_up(e):
    e.intent(pod='p1', minutes=600, cap=1.0)
    e.wait(minutes=61)
    e.reap()
    assert e.fake.deleted() == ['p1']


@proof(reaper, 'no_entry', no)
def reaper_ends_our_pod_without_a_ledger_entry(e):
    e.fake.pod('p1', core.pod_name('lost', T0 + timedelta(hours=5)))
    e.reap()
    assert e.fake.deleted() == ['p1'] and 'ended:no_ledger_entry:lost' in e.alerts


@proof(reaper, 'is_ours', yes)
def reaper_never_touches_a_pod_that_is_not_ours(e):
    e.fake.pod('his', 'my-own-work')
    out = e.reap()
    assert not e.fake.deleted() and out['other_pods'] == 1 and 'other_pods' in e.alerts


@proof(reaper, 'is_duplicate', no)
def reaper_ends_a_second_pod_of_one_launch(e):
    name = e.intent(pod='p1')
    e.fake.pod('p2', name)
    e.reap()
    assert e.fake.deleted() == ['p2'] and e.events()[-1] == 'created'


@proof(core, 'is_open', yes)
def reaper_ends_a_pod_whose_launch_is_closed(e):
    e.intent(pod='p1')
    with core.ledger_lock(e.ctx):
        core.append(e.ctx, 'closed', 'run-one', usd=0.1, reason='closed')
    e.reap()
    assert e.fake.deleted() == ['p1']


@proof(core, 'stop_ordered', no)
def reaper_ends_everything_of_ours_on_a_stop_order(e):
    e.intent(pod='p1')
    e.fake.pod('his', 'my-own-work')
    e.ctx.stop_file.write_text('stop')
    e.reap()
    assert e.fake.deleted() == ['p1']


@proof(reaper, 'limit_spent', no)
def reaper_ends_everything_of_ours_when_the_limit_is_spent(e):
    e.intent(pod='p1', minutes=600, cap=50)
    e.set(hard_limit_usd=2)
    e.wait(hours=2)
    e.reap()
    assert e.fake.deleted() == ['p1']


def _loose_pages(self, path, key, fields, **query):
    return self._get(path, query).get(key) or []


@proof(api.Client, '_pages', _loose_pages)
def reaper_stops_with_an_alert_on_an_unreadable_listing(e):
    for raw in ({}, {'pods': []}, {'pods': [{'id': 'x'}], 'pagination': {'hasNextPage': False}},
                {'pods': [], 'pagination': {'hasNextPage': True, 'nextCursor': None}}):
        e.alerts.clear()
        e.fake.raw['/v2/pods'] = (200, raw)
        out = reaper.one_pass(e.ctx, lambda c: e.client)
        assert out['status'] == 'unreadable' and 'unreadable' in e.alerts and not e.fake.deleted()
        assert launcher.heartbeat_problem(e.ctx)


@proof(api.Client, '_pages', _loose_pages)
def reaper_reads_every_page(e):
    e.fake.page = 1
    e.fake.pod('p1', core.pod_name('one', T0))
    e.fake.pod('p2', core.pod_name('two', T0))
    e.reap()
    assert sorted(e.fake.deleted()) == ['p1', 'p2']


@proof(api.Client, '_get', lambda self, path, query=None: json.loads(self.call('GET', path, query or {}, None)[1]))
def reaper_reads_a_refused_answer_as_unreadable(e):
    empty = {'pods': [], 'pagination': {'hasNextPage': False, 'nextCursor': None}}
    for status in (401, 403, 429, 500):
        e.fake.raw['/v2/pods'] = (status, empty)
        assert e.reap()['status'] == 'unreadable'


@proof(core, 'still_listed', lambda client, ids: set())
def reaper_says_so_when_a_pod_does_not_end(e):
    e.intent(pod='p1', minutes=1)
    e.fake.stuck.add('p1')
    e.wait(minutes=5)
    out = e.reap()
    assert out['status'] == 'unconfirmed' and 'unconfirmed' in e.alerts and e.events()[-1] == 'created'


@proof(reaper, 'reason_by_name', none)
def reaper_holds_name_deadlines_on_a_broken_ledger(e):
    e.intent(pod='p1', minutes=1)
    e.intent('run-two', pod='p2', minutes=60)
    with open(e.ctx.ledger, 'ab') as f:
        f.write(b'{"torn')
    e.wait(minutes=5)
    out = e.reap()
    assert out['status'] == 'ledger_unreadable' and e.fake.deleted() == ['p1'] and 'ledger' in e.alerts


_reap = reaper.reap


def _ledger_first(ctx, client, execute=True):
    """The wrong order: the ledger as it stood before the pods were listed."""
    early, real = core.view(ctx), core.view
    core.view = lambda c: early
    try:
        return _reap(ctx, client, execute)
    finally:
        core.view = real


@proof(reaper, 'reap', _ledger_first)
def reaper_spares_a_pod_started_while_it_reads(e):
    e.fake.pod('new', core.pod_name('run-one', T0 + timedelta(minutes=30)))
    e.fake.on_list = lambda: e.intent()         # its intent reaches the ledger while the pods are being listed
    e.reap()
    assert not e.fake.deleted()


@proof(api.Client, 'pod_is_gone', yes)
def reaper_closes_a_launch_only_when_its_pod_is_surely_gone(e):
    e.intent(pod='p1')
    e.wait(minutes=15)
    e.fake.raw['/v2/pods'] = (200, {'pods': [], 'pagination': {'hasNextPage': False, 'nextCursor': None}})
    assert not e.reap()['closed']               # missing from one listing, but RunPod still answers for it
    e.fake.pods = []
    assert e.reap()['closed'] == ['run-one']


@proof(core, 'undeclared_volumes', lambda cfg, volumes: [])
def reaper_flags_volumes_and_endpoints(e):
    e.fake.volumes = [{'id': 'v1', 'name': 'v', 'size': 100}]
    e.fake.endpoints = [{'id': 'e1'}]
    out = e.reap()
    assert out['leftovers'] == {'undeclared network volume': 1, 'serverless endpoint': 1}
    assert not e.fake.deleted() and 'leftover:undeclared network volume' in e.alerts
    e.set(declared_network_volumes=[dict(id='v1', size_gb=100, created_utc=core.stamp(T0), usd_per_gb_month=0.07)])
    assert 'undeclared network volume' not in e.reap()['leftovers']


@proof(reaper, 'leave_trace', none)
def reaper_leaves_a_trace_even_when_it_crashes(e):
    lines = lambda: len(e.ctx.trace.read_text().splitlines()) if e.ctx.trace.exists() else 0  # noqa: E731
    before = lines()

    def boom(ctx):
        raise KeyError('x')
    reaper.one_pass(e.ctx, boom)
    assert lines() == before + 1
    assert json.loads(e.ctx.heartbeat.read_text())['status'] == 'error' and 'error' in e.alerts


def _ending_dry(ctx, client, execute=True):
    return _reap(ctx, client, True)


@proof(reaper, 'reap', _ending_dry)
def reaper_without_execute_ends_nothing(e):
    e.intent(pod='p1', minutes=1)
    e.wait(minutes=5)
    out = reaper.one_pass(e.ctx, lambda c: e.client, execute=False)
    assert out['ended'] and not e.fake.deleted() and e.events()[-1] == 'created' and not e.alerts


# ---- the switch and the key -------------------------------------------------------------------------------

class Reply:
    def __init__(self, status, raw):
        self.status, self.raw = status, raw

    def read1(self, n):
        out, self.raw = self.raw, b''
        return out

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


@contextlib.contextmanager
def wired(e):
    """The REAL transport (rp_api.net_transport, rp_api.real_client) with its last step answered by the fake."""
    class Opener:
        def open(self, req, timeout):
            u = urllib.parse.urlsplit(req.full_url)
            status, raw, _ = e.fake(req.get_method(), u.path, dict(urllib.parse.parse_qsl(u.query)),
                                    json.loads(req.data) if req.data else None)
            if status >= 400:
                raise urllib.error.HTTPError(req.full_url, status, 'x', {}, None)
            return Reply(status, raw)
    keep = core.load_key, urllib.request.build_opener
    core.load_key, urllib.request.build_opener = (lambda files=None, names=None: 'FAKE'), lambda *a: Opener()
    try:
        yield
    finally:
        core.load_key, urllib.request.build_opener = keep


@proof(core, 'starts_allowed', yes)
def nothing_starts_while_switched_off(e):
    e.set(launches_enabled=False)
    assert e.launch() == core.REFUSED
    with wired(e):
        assert launcher.launch(e.ctx, api.real_client(e.ctx), e.spec())[0] == core.REFUSED
        try:
            api.real_client(e.ctx).create({'name': 'x'})
        except core.Refused:
            pass
    assert not e.fake.made()


def _blind_limits(e):
    """Every state of the limits file that must not stop an ending."""
    e.set(launches_enabled=False)
    yield
    e.limits.write_text('{"hard')
    yield
    e.ctx.limits_path = e.folder / 'absent.json'
    yield
    e.ctx.limits_path = e.limits
    e.cfg = {k: v for k, v in e.cfg.items() if k != 'smoke_max_minutes'}
    e.set()
    yield


@proof(api, 'starts_spend', yes)
def ending_never_asks_the_switch_or_the_limits_file(e):
    with wired(e):
        for n, _ in enumerate(_blind_limits(e)):
            lid = 'late-%d' % n
            e.intent(lid, pod='p%d' % n, minutes=1)
            e.wait(minutes=5)
            reaper.one_pass(e.ctx, api.real_client)
            assert 'p%d' % n in e.fake.deleted(), 'the watchman, state %d' % n
            e.intent('close-%d' % n, pod='c%d' % n)
            assert closer.close(e.ctx, api.real_client(e.ctx), 'close-%d' % n)[0] == core.OK, 'close, state %d' % n
            e.intent('stop-%d' % n, pod='s%d' % n)
            code = stopper.stop(e.ctx, api.real_client)[0]          # zero is said only after a pass that was ok
            assert code == (core.OK if n == 0 else core.UNCONFIRMED) and not e.fake.pods, 'stop, state %d' % n
            e.ctx.stop_file.rename(e.folder / ('was-%d' % n))
            e.ctx.force_stop = False
    assert not e.fake.pods


# ---- finding 2: a list that cannot be read ----------------------------------------------------------------

@proof(api, 'readable_cost', core.number)
def one_odd_pod_does_not_blind_the_watchman(e):
    e.intent(pod='p1', minutes=1)
    for n, cost in enumerate((None, 'free', 0, -1)):
        e.fake.pods.append(dict(id='his%d' % n, name='my-own-work', status='EXITED', cost=cost, createdAt=None))
    e.wait(minutes=5)
    out = reaper.one_pass(e.ctx, lambda c: e.client)
    assert e.fake.deleted() == ['p1'] and out['status'] == 'ok'


@proof(reaper, 'blind_due', lambda *a: {})
def an_unreadable_list_still_ends_what_the_ledger_names(e):
    e.intent('late-one', pod='p1', minutes=1)
    e.intent('in-time', pod='p2', minutes=60)
    e.wait(minutes=20)
    e.fake.raw['/v2/pods'] = (503, {})
    out = reaper.one_pass(e.ctx, lambda c: e.client)
    assert e.fake.deleted() == ['p1'] and out['status'] == 'unreadable' and out['not_confirmed'] == ['p1']
    assert {'blind', 'unreadable', 'ended:past_deadline:late-one', 'overrun:late-one'} <= set(e.alerts)
    assert 'closed' not in e.events()           # never called closed unseen
    e.ctx.stop_file.write_text('stop')
    reaper.one_pass(e.ctx, lambda c: e.client)
    assert 'p2' in e.fake.deleted()


@proof(api, 'worth_repeating', no)
def a_passing_failure_is_read_again_once(e):
    e.intent(pod='p1')
    real, seen = e.fake.answer, []

    def flaky(method, path, query, body):
        seen.append((method, path))
        return (429, {}) if seen.count(('GET', '/v2/pods')) == 1 and path == '/v2/pods' else \
            real(method, path, query, body)
    e.fake.answer = flaky
    assert e.reap()['status'] == 'ok'


# ---- finding 3: the ledger --------------------------------------------------------------------------------

@proof(core, 'opened', none)
def a_missing_ledger_refuses_every_launch(e):
    e.ctx.ledger = e.ctx.dir / 'absent.jsonl'
    e.ctx.mark = e.ctx.dir / 'absent.json'
    for _ in (1, 2):
        try:
            code = e.launch()
        except core.LedgerError:
            code = core.REFUSED
        assert code == core.REFUSED and not e.fake.made()
        assert any('ledger' in x for x in launcher.local_problems(e.ctx, e.spec())), 'not refused for its ledger'
        assert e.reap()['status'] == 'ledger_unreadable' and 'ledger' in e.alerts
        e.ctx.ledger.write_bytes(b'')


@proof(core, 'check_mark', none)
def a_cut_ledger_refuses_every_launch(e):
    e.intent('old-run', pod='p1')
    e.intent('old-two', pod='p2')
    whole = e.ctx.ledger.read_bytes().splitlines(True)
    for keep in (1, 2, 3):
        e.ctx.ledger.write_bytes(b''.join(whole[:keep]))
        out = e.reap()
        assert out['status'] == 'ledger_unreadable' and not out['ended']
        assert any('ledger' in x for x in launcher.local_problems(e.ctx, e.spec()))
    e.ctx.ledger.write_bytes(b''.join(whole))
    assert e.reap()['status'] == 'ok'


# ---- finding 4: a watchman that stops ---------------------------------------------------------------------

@proof(launcher, 'heartbeat_problem', none)
def another_task_notices_a_dead_watchman(e):
    assert watch.check(e.ctx)['result'] == 'idle'
    e.intent(pod='p1', minutes=600)
    assert watch.check(e.ctx)['result'] == 'ok'
    e.wait(minutes=16)
    assert watch.check(e.ctx)['result'] == 'alert' and 'watchman' in e.alerts
    e.beat(status='unreadable')
    assert watch.check(e.ctx)['result'] == 'alert'
    e.beat()
    assert watch.check(e.ctx)['result'] == 'ok'
    e.ctx.heartbeat.rename(e.folder / 'moved')
    assert watch.check(e.ctx)['result'] == 'alert'


@proof(reaper, 'make_ctx', lambda: core.Ctx())
def a_lost_records_folder_still_leaves_a_watchman(e):
    real, core.ROOT = core.ROOT, e.folder
    seen, keep = [], core.Ctx._real_alert
    core.Ctx._real_alert = lambda self, key, text: seen.append(key)
    try:
        ctx = reaper.make_ctx()
    except RuntimeError:
        ctx = None
    finally:
        core.ROOT, core.Ctx._real_alert = real, keep
    assert ctx is not None and seen == ['records']


def _unguarded(fn):
    fn()
    return True


@proof(reaper, 'safely', _unguarded)
def a_heartbeat_that_cannot_be_written_alerts(e):
    real, pause = os.replace, core.time.sleep

    def deny(a, b):
        raise PermissionError('open elsewhere')
    os.replace, core.time.sleep = deny, lambda s: None
    try:
        out = reaper.one_pass(e.ctx, lambda c: e.client)
    except PermissionError:
        out = {}
    finally:
        os.replace, core.time.sleep = real, pause
    assert out.get('status') == 'trace_failed' and 'trace' in e.alerts


@proof(api, 'out_of_time', no)
def a_slow_pass_stops_reading_but_not_ending(e):
    e.intent(pod='p1')
    real = api.time.monotonic
    with wired(e):
        client = api.real_client(e.ctx)
        api.time.monotonic = lambda: real() + 10 ** 6
        try:
            client.pods()
            read = True
        except api.Unreadable:
            read = False
        finally:
            ended = client.terminate('p1')
            api.time.monotonic = real
    assert not read and ended == 204


# ---- finding 5: overruns and the worst case ---------------------------------------------------------------

@proof(reaper, 'alert_overrun', none)
def a_long_overrun_alerts(e):
    e.intent(pod='p1')
    e.wait(hours=9)
    e.reap()
    assert {'overrun:run-one', 'over_cap:run-one', 'ended:past_deadline:run-one'} <= set(e.alerts)


@proof(core, 'over_cap', none)
def spend_over_a_cap_alerts(e):
    e.intent(pod='p1')
    e.wait(hours=9)
    closer.close(e.ctx, e.client, 'run-one')
    assert 'over_cap:run-one' in e.alerts


@proof(reaper, 'gone_usd', lambda entry, now: core.accrued(entry, min(now, core.effective_deadline(entry))))
def a_pod_found_gone_late_counts_to_now(e):
    e.intent(pod='p1')
    e.wait(hours=10)
    e.fake.pods = []
    e.reap()
    assert core.settled(core.view(e.ctx)['run-one']) >= 9.9 and 'overrun:run-one' in e.alerts


def _alert_every_self_end(ctx, lid, entry, now):
    """The old rule: every pod gone before its deadline alerted, whatever its result."""
    if entry.get('closed', {}).get('reason') in reaper.SELF_ENDS:
        return 'gone', 'whether its work finished or failed is not known', False
    return None


def _volume_run(e, code=0):
    """A volume launch whose pod ran (RESULT.json on the volume) and is then gone by itself."""
    e.wl = e.send()
    assert e.launch(workload_sha256=e.wl, **VOL) == core.OK
    e.pod(e.wl, code=code)
    e.fake.pods = []
    e.wait(minutes=15)


@proof(reaper, 'self_ended', _alert_every_self_end)
def a_pod_gone_by_itself_with_its_work_fetched_is_quiet(e):
    _volume_run(e)
    assert e.fetch() == core.OK
    out = e.reap()
    assert out['closed'] == ['run-one'] and out['self_ended'] == {'run-one': 'ended by itself, work done'}
    e.wait(minutes=20)
    e.reap()
    assert not [a for a in e.alerts if 'run-one' in a]


@proof(reaper, 'quiet_end', no)
def a_pod_seen_exited_with_its_work_fetched_is_quiet(e):
    e.wl = e.send()
    assert e.launch(workload_sha256=e.wl, **VOL) == core.OK
    e.pod(e.wl)
    assert e.fetch() == core.OK
    e.fake.pods[0]['status'] = 'EXITED'
    out = e.reap()
    assert out['self_ended'] == {'run-one': 'ended by itself, work done'} and not e.alerts


@proof(reaper, 'quiet_end', yes)
def a_pod_in_error_or_of_a_launch_keeping_nothing_alerts_when_ended(e):
    assert e.launch() == core.OK                                    # no volume, no door
    e.fake.pods[0]['status'] = 'EXITED'
    e.reap()
    assert 'ended:exited:run-one' in e.alerts
    e.wl = e.send()
    assert e.launch(launch_id='run-two', workload_sha256=e.wl, **VOL) == core.OK
    e.fake.pods[0]['status'] = 'ERROR'
    e.reap()
    assert 'ended:exited:run-two' in e.alerts


@proof(reaper, 'write_marker', none)
def a_self_end_alerts_once_at_any_age(e):
    _volume_run(e, code=1)
    e.fetch()
    for days in (0, 1, 30):
        e.wait(days=days)
        e.reap()
    assert e.alerts.count('self_ended:run-one') == 1


@proof(reaper, 'self_ended', none)
def a_pod_gone_with_no_result_alerts_that_the_work_may_be_lost(e):
    _volume_run(e)
    assert e.reap()['closed'] == ['run-one'] and not e.alerts    # the door or a fetch may still be collecting
    e.wait(seconds=reaper.GONE_GRACE_S + 60)
    assert e.reap().get('self_ended', {}).get('run-one') == 'ended by itself; results not collected'
    assert 'self_ended:run-one' in e.alerts
    e.wait(days=3)
    e.reap()
    assert e.alerts.count('self_ended:run-one') == 1


@proof(reaper, 'GONE_GRACE_S', 0)
def a_result_fetched_within_the_grace_raises_no_alert(e):
    _volume_run(e)
    e.reap()
    e.wait(minutes=5)
    assert e.fetch() == core.OK                                    # collected a little after the pod went
    e.wait(seconds=reaper.GONE_GRACE_S)
    assert e.reap().get('self_ended', {}).get('run-one') == 'ended by itself, work done'
    assert not e.alerts


@proof(reaper, 'self_ended', none)
def a_pod_gone_with_a_failed_result_alerts_at_once(e):
    _volume_run(e, code=1)
    e.fetch()
    out = e.reap()
    assert out.get('self_ended', {}).get('run-one') == 'ended by itself, work failed' and 'self_ended:run-one' in e.alerts


# ---- a card gone between the stock read and the create -----------------------------------------------------

FALLBACK = {'gpus': ['G2', 'G3'], 'max_usd_per_gpu_hour': 1.5}


def _ran_on_gpu(e, lid='run-zero'):
    """A launch whose pod was made on GPU and has ended."""
    e.intent(lid, pod='p0')
    e.fake.pods = []
    with core.ledger_lock(e.ctx):
        core.append(e.ctx, 'closed', lid, reason='closed', usd=0.1)


def _tries(e):
    return [(c[2]['name'].split('-d')[0], c[2]['gpu']['id']) for c in e.fake.made()]


@proof(launcher, 'stock_refused', no)
def a_card_gone_at_create_falls_back_in_order_re_priced(e):
    e.fake.out_of_stock, e.fake.prices = {'GPU': 1, 'G2': 1}, {'G2': 1.0, 'G3': 1.2}
    code, line = launcher.launch(e.ctx, e.client, e.spec(fallback=FALLBACK, env={'SHIMMER_GPU': 'GPU'}))
    assert code == core.OK and 'run-one-r2' in line, line
    assert _tries(e) == [('shimmer-rp-run-one', 'GPU'), ('shimmer-rp-run-one-r1', 'G2'), ('shimmer-rp-run-one-r2', 'G3')]
    got = core.view(e.ctx)
    assert 'create_refused' in got['run-one'] and 'create_refused' in got['run-one-r1'] and 'created' in got['run-one-r2']
    last = got['run-one-r2']['intent']
    assert last['gpu'] == 'G3' and last['max_usd_per_hour'] == round(1.2 * launcher.PRICE_MARGIN, 4)
    assert last['retry_of'] == 'run-one' and e.fake.made()[-1][2]['env']['SHIMMER_GPU'] == 'G3'
    assert last['cost_cap_usd'] < 2.0 and last['cost_cap_usd'] >= launcher.worst_case(
        dict(e.spec(), max_usd_per_gpu_hour=last['max_usd_per_hour']), e.cfg)


@proof(launcher, 'above_fallback', no)
def a_fallback_card_over_the_ceiling_is_never_tried(e):
    e.fake.out_of_stock, e.fake.prices = {'GPU': 1}, {'G2': 2.0, 'G3': 1.0}
    code, line = launcher.launch(e.ctx, e.client, e.spec(fallback=FALLBACK))
    assert code == core.OK and _tries(e) == [('shimmer-rp-run-one', 'GPU'), ('shimmer-rp-run-one-r1', 'G3')], line
    assert 'G2 not tried' in line and 'over the fallback' in line


@proof(launcher, 'STOCK_GONE', '')
def only_the_out_of_stock_refusal_brings_a_further_try(e):
    e.fake.refusal, e.fake.prices = 'The image could not be pulled.', {'G2': 1.0, 'G3': 1.0}
    assert launcher.launch(e.ctx, e.client, e.spec(fallback=FALLBACK))[0] == core.REFUSED
    assert len(e.fake.made()) == 1


@proof(launcher, 'pinned', no)
def a_run_held_to_one_card_waits_and_tries_that_card_only(e):
    _ran_on_gpu(e)
    slept = []
    e.ctx.sleep = slept.append
    assert launcher.check_spec(e.spec(same_card_as='run-zero', fallback=FALLBACK))     # a pinned run has none
    e.fake.out_of_stock = {'GPU': 2}
    code, line = launcher.launch(e.ctx, e.client, e.spec(same_card_as='run-zero'))
    assert code == core.OK and slept == [launcher.SAME_CARD_PAUSE_S] * 2, line
    assert [g for _, g in _tries(e)] == ['GPU'] * 3 and 'created' in core.view(e.ctx)['run-one-r2']


@proof(launcher, 'SAME_CARD_TRIES', 9)
def a_run_held_to_one_card_stops_after_its_declared_tries(e):
    _ran_on_gpu(e)
    e.fake.out_of_stock = {'GPU': 99}
    assert launcher.launch(e.ctx, e.client, e.spec(same_card_as='run-zero'))[0] == core.REFUSED
    assert len(e.fake.made()) == 1 + 3


@proof(launcher, 'card_problem', none)
def same_card_as_holds_the_card_of_the_named_launch(e):
    _ran_on_gpu(e)
    e.fake.prices = {'G2': 1.0}
    assert launcher.launch(e.ctx, e.client, e.spec(gpu='G2', same_card_as='run-zero'))[0] == core.REFUSED
    assert launcher.launch(e.ctx, e.client, e.spec(gpu='G2', same_card_as='nobody'))[0] == core.REFUSED
    assert not e.fake.made()


@proof(launcher, 'card_problem', none)
def same_card_as_never_names_a_launch_that_never_started(e):
    e.fake.out_of_stock = {'GPU': 1}
    assert launcher.launch(e.ctx, e.client, e.spec(launch_id='run-zero'))[0] == core.REFUSED     # create_refused
    code, line = launcher.launch(e.ctx, e.client, e.spec(same_card_as='run-zero'))
    assert code == core.REFUSED and launcher.NEVER_STARTED in line and len(e.fake.made()) == 1, line


@proof(launcher, 'over_approved', no)
def a_further_try_never_costs_more_than_the_approved_cap(e):
    e.fake.out_of_stock, e.fake.prices = {'GPU': 1}, {'G2': 1.4}
    spec = e.spec(cost_cap_usd=0.7, fallback={'gpus': ['G2'], 'max_usd_per_gpu_hour': 2.0})
    assert launcher.worst_case(spec, e.cfg) <= 0.7
    code, line = launcher.launch(e.ctx, e.client, spec)
    assert code == core.REFUSED and len(e.fake.made()) == 1 and 'over the approved 0.70' in line, line


@proof(launcher, 'hourly', lambda spec, pod: pod['cost'] or 0.0)
def a_rate_of_zero_is_not_free(e):
    e.fake.cost = 0
    e.launch()
    assert core.view(e.ctx)['run-one']['created']['usd_per_hour'] == 1.0 and 'rate_unknown:run-one' in e.alerts


@proof(reaper, 'account_problem', none)
def another_accounts_key_closes_nothing(e):
    e.intent(pod='p1')
    e.fake.account, e.fake.pods = 'someone-else', []
    e.wait(minutes=15)
    out = e.reap()
    assert out['status'] == 'wrong_account' and not out['closed'] and 'account' in e.alerts


@proof(closer, 'same_account', yes)
def close_under_another_accounts_key_is_not_confirmed(e):
    e.intent(pod='p1')
    e.fake.account, e.fake.pods = 'someone-else', []
    assert closer.close(e.ctx, e.client, 'run-one')[0] == core.UNCONFIRMED and 'closed' not in e.events()


@proof(launcher, 'live_problem', lambda *a: (None, 'x'))
def no_launch_on_another_account_or_without_credit(e):
    e.intent('old-run')
    e.fake.account = 'someone-else'
    assert e.launch() == core.REFUSED
    e.fake.account, e.fake.credit = 'acct', 1.0
    assert e.launch() == core.REFUSED and not e.fake.made()


# ---- the key ----------------------------------------------------------------------------------------------

_LEAK = 'fake-value-for-this-proof'


def _leaky(files=None):
    exec(compile(Path(files[0]).read_text(), 'config.py', 'exec'), {})


@proof(core, 'load_key', _leaky)
def the_key_never_shows(e):
    good, bad = e.folder / 'good.py', e.folder / 'bad.py'
    good.write_text('RUNPOD_API_KEY = "%s"\nraise SystemExit("imported")\n' % _LEAK)
    bad.write_text('RUNPOD_API_KEY = "%s\n' % _LEAK)
    for path in (bad, good):
        seen = io.StringIO()
        try:
            got = core.load_key([path])
        except BaseException:  # noqa: BLE001
            got = None
            traceback.print_exc(file=seen)
        assert _LEAK not in seen.getvalue(), 'the key showed in an error'
    assert got == _LEAK


# ---- launch -----------------------------------------------------------------------------------------------

@proof(launcher, 'spend_problem', none)
def a_limit_of_zero_refuses_every_launch(e):
    e.set(hard_limit_usd=0)
    assert e.launch() == core.REFUSED and not e.fake.made() and not e.events()


@proof(core, 'number', lambda v, low=0.0: float(v))
def a_limit_that_is_not_a_number_refuses(e):
    for bad in (True, float('nan'), float('inf'), -5, '100', None):
        e.set(hard_limit_usd=bad)
        try:
            assert e.launch(launch_id='run-%d' % len(e.fake.calls)) == core.REFUSED
        except TypeError:
            raise AssertionError('crashed on a bad limit') from None
    assert not e.fake.made()


@proof(core, 'committed_usd', lambda *a: 0.0)
def open_launches_count_at_their_full_cap(e):
    e.set(smoke_max_usd=1000)
    e.intent('run-two', cap=98.5)
    assert e.launch() == core.REFUSED and not e.fake.made()


@proof(core, 'settled', lambda entry: entry['closed']['usd'])
def a_closed_launch_counts_its_cap_until_the_bill_is_read(e):
    e.intent('old-run', pod='p0')
    e.wait(minutes=5)
    closer.close(e.ctx, e.client, 'old-run')
    e.set(hard_limit_usd=3)
    e.beat()
    assert e.launch() == core.REFUSED and not e.fake.made()
    e.fake.bill = 0.1
    e.wait(hours=3)
    e.reap()
    e.beat()
    assert e.launch() == core.OK


_reconcile = closer.reconcile


@proof(closer, 'reconcile', none)
def the_watchman_reads_the_bills(e):
    e.intent('old-run', pod='p0')
    e.wait(minutes=30)
    closer.close(e.ctx, e.client, 'old-run')
    e.wait(hours=1)
    e.fake.bill = 50
    e.reap()
    assert 'billed' not in e.events()                   # too early to be whole
    e.wait(hours=2)
    e.reap()
    assert core.settled(core.view(e.ctx)['old-run']) == 50 and 'over_cap:old-run' in e.alerts


@proof(core, 'settled', lambda entry: entry.get('billed', entry['closed'])['usd'])
def a_low_or_empty_bill_is_not_believed(e):
    e.intent('old-run', pod='p0')
    e.wait(minutes=60)
    closer.close(e.ctx, e.client, 'old-run')
    e.wait(hours=3)
    for bill in (0, 0.1):
        e.fake.bill = bill
        e.reap()
        assert core.settled(core.view(e.ctx)['old-run']) == 2.0
    e.fake.bill = 0
    e.wait(hours=25)
    e.reap()
    assert core.settled(core.view(e.ctx)['old-run']) == 2.0 and 'bill:old-run' in e.alerts


@proof(closer, 'too_low', lambda usd, entry: usd < entry['closed']['usd'] / 2)
def a_bill_under_nine_tenths_is_not_believed_on_the_first_day(e):
    e.intent('old-run', pod='p0', cap=1.0)
    e.wait(minutes=60)
    closer.close(e.ctx, e.client, 'old-run')
    e.wait(hours=3)
    e.fake.bill = 0.89
    e.reap()
    assert 'billed' not in e.events()
    e.fake.bill = 0.91
    e.reap()
    assert core.settled(core.view(e.ctx)['old-run']) == 0.91


@proof(closer, 'bill_due', lambda entry, now: 'closed' in entry and 'billed' not in entry)
def a_bill_is_read_once_more_after_a_day_and_the_larger_holds(e):
    for lid, later, holds in (('run-up', 5.0, 5.0), ('run-down', 0.4, 0.95)):
        e.intent(lid, pod=lid, cap=1.0)
        e.wait(minutes=60)
        closer.close(e.ctx, e.client, lid)
        e.fake.bill = 0.95
        e.wait(hours=3)
        e.reap()
        e.fake.bill = later
        e.wait(hours=10)
        e.reap()
        assert core.settled(core.view(e.ctx)[lid]) == 0.95          # not yet a day
        e.wait(hours=12)
        e.reap()
        e.fake.bill = 9.0
        e.wait(hours=24)
        e.reap()                                                    # never a third time
        assert core.settled(core.view(e.ctx)[lid]) == holds
    assert e.events().count('billed') == 4


@proof(closer, 'bill_due', yes)
def a_pod_never_identified_stays_at_its_cap(e):
    e.intent('lost-run', cap=2.0)
    closer.close(e.ctx, e.client, 'lost-run')
    assert 'unidentified:lost-run' in e.alerts
    e.fake.bill = 60.0                              # the owner's own work, on the same account
    e.wait(hours=25)
    assert not closer.bill_due(core.view(e.ctx)['lost-run'], e.t)
    e.reap()
    assert core.settled(core.view(e.ctx)['lost-run']) == 2.0 and 'billed' not in e.events()


@proof(core, 'accrued', lambda entry, until: (until - core.parse(entry['intent']['time_utc'])).total_seconds()
       / 3600 * core.rate(entry))
def a_lost_create_never_ends_a_healthy_pod(e):
    e.set(hard_limit_usd=30)
    e.intent('lost-run', cap=2.0)
    e.intent('good-run', pod='p1', minutes=1500, cap=25.0)
    e.wait(hours=20)                                # the laptop was off: the first pass comes late
    out = e.reap()
    assert not e.fake.deleted() and out['kept'] == 1 and 'lost-run' in out['closed']


@proof(reaper, 'is_ours', lambda pod, known: pod['name'].startswith(core.PREFIX) or pod['id'] in known)
def a_pod_the_owner_named_like_ours_is_his(e):
    e.fake.pod('his', 'shimmer-rp-notebook')
    out = e.reap()
    assert not e.fake.deleted() and out['other_pods'] == 1


@proof(api, 'says_ended', no)
def a_pod_runpod_calls_terminated_is_gone(e):
    e.intent(pod='p1')
    e.wait(minutes=15)
    e.fake.pods = []
    for status, closed in (('RUNNING', []), ('TERMINATED', ['run-one'])):
        e.fake.raw['/v2/pods/p1'] = (200, {'id': 'p1', 'status': status})
        assert e.reap()['closed'] == closed


@proof(reaper, 'unexplained', no)
def spend_our_pods_do_not_explain_alerts(e):
    e.intent(pod='p1')
    e.reap()
    assert 'spend_rate' not in e.alerts
    e.fake.extra_rate = 0.5
    e.reap()
    assert 'spend_rate' in e.alerts


@proof(reaper, 'read_books', none)
def books_that_cannot_be_read_stop_launches(e):
    e.fake.raw['/v2/account/limits'] = (403, {})
    reaper.one_pass(e.ctx, lambda c: e.client)
    assert 'books' in e.alerts and e.launch() == core.REFUSED


@proof(launcher, 'worst_case', lambda spec, cfg: 0.0)
def a_worst_case_over_its_cap_refuses(e):
    assert e.launch(cost_cap_usd=0.5) == core.REFUSED and not e.fake.made()


@proof(launcher, 'task_problem', none)
def no_launch_without_the_watchman_task(e):
    for xml in (None, TASK_XML.replace('<Enabled>true', '<Enabled>false'), TASK_XML.replace('--execute', ''),
                TASK_XML.replace('PT5M', 'PT30M'), TASK_XML.replace('rp_reaper', 'other'),
                TASK_XML.replace('PT4M', 'PT72H'), TASK_XML.replace('StartWhenAvailable>true', 'StartWhenAvailable>false'),
                TASK_XML.replace('<DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>', '')):
        e.xml = xml
        assert e.launch() == core.REFUSED and not e.fake.made()


@proof(launcher, 'heartbeat_problem', none)
def no_launch_without_a_fresh_good_heartbeat(e):
    for change in (dict(status='unreadable'), dict(execute=False), dict(alert_failed=True),
                   dict(finished_utc=core.stamp(T0 - timedelta(minutes=12))),
                   dict(finished_utc=core.stamp(T0 + timedelta(minutes=12)))):
        e.beat(**change)
        assert e.launch() == core.REFUSED and not e.fake.made()


@proof(launcher, 'stop_problem', none)
def no_launch_under_a_stop_order(e):
    e.ctx.stop_file.write_text('stop')
    assert e.launch() == core.REFUSED and not e.fake.made()


@proof(launcher, 'open_problem', none)
def no_launch_above_the_open_count(e):
    for i in range(3):
        e.intent('other-%d' % i)
    assert e.launch() == core.REFUSED and not e.fake.made()


@proof(launcher, 'live_problem', lambda *a: (None, 'acct'))
def no_launch_above_the_declared_price(e):
    e.fake.price = 1.5
    assert e.launch() == core.REFUSED and not e.fake.made() and not e.events()
    e.fake.price, e.fake.volumes = 1.0, [{'id': 'v1', 'name': 'v', 'size': 10}]
    wl = e.send()
    e.set(declared_network_volumes=[])
    assert e.launch(workload_sha256=wl, **VOL) == core.REFUSED and not e.fake.made()


@proof(core, 'undeclared_volumes', lambda cfg, volumes: ['v1', None])
def the_owners_own_volume_does_not_stop_a_launch(e):
    e.fake.volumes = [{'id': 'v1', 'name': 'his', 'size': 10}]
    assert e.launch() == core.OK and not e.fake.deleted()


@proof(launcher, 'check_spec', lambda spec: [])
def a_spec_with_a_secret_or_a_loose_image_refuses(e):
    for change in (dict(env={'HF_TOKEN': 'x'}), dict(image='example/image:latest'), dict(extra=1)):
        assert e.launch(**change) == core.REFUSED and not e.fake.made()


def item(text):
    return b'SHIMMER_ITEM ' + json.dumps({'text': text, 'ok': True}).encode() + b'\n'


def smoked(e, texts=('{"answer": "x"}',) * 3, red=0, wrote=None, form='json', **spec):
    """A smoke launch that sent its package, ran, closed and was fetched, with its record by the real rp_smoke.py
    over the real smoke gate."""
    e.wl = e.send()
    assert e.launch(workload_sha256=e.wl, **dict(VOL, items_expected=len(texts), **spec)) == core.OK
    assert closer.close(e.ctx, e.client, 'run-one')[0] == core.OK
    e.pod(e.wl, lines=[item(x) for x in texts], wrote=wrote)
    assert e.fetch() == core.OK
    replies = e.folder / 'replies.jsonl'
    replies.write_bytes((work.home(e.ctx, 'run-one') / 'items.jsonl').read_bytes())
    smoke_tool.record(e.ctx, 'run-one', replies, ['answer'] if form == 'json' else [], lambda: red, form)
    return replies


def paid(e, **changes):
    return e.launch(**dict(dict(launch_id='run-paid', kind='paid', smoke_launch_id='run-one',
                                workload_sha256=getattr(e, 'wl', 'b' * 64), **VOL), **changes))


@proof(launcher, 'smoke_problem', none)
def a_paid_run_needs_its_smoke_proof(e):
    e.wl = e.send()
    assert paid(e) == core.REFUSED                                  # no smoke launch at all
    smoked(e)
    made = len(e.fake.made())
    assert paid(e, workload_sha256=e.send({'run.py': b'other'})) == core.REFUSED
    assert paid(e, smoke_limits={'empty': 9}) == core.REFUSED
    assert len(e.fake.made()) == made
    assert paid(e) == core.OK


def _failing(texts, red):
    @proof(launcher, 'smoke_problem', none)
    def check(e):
        smoked(e, texts=texts, red=red)
        assert paid(e) == core.REFUSED
    return check


_failing(['', '{"answer": "x"}', '{"answer": "x"}'], 0).__name__ = 'a_paid_run_refuses_an_empty_smoke_reply'
_failing(['{"answer": "x"}'], 0).__name__ = 'a_paid_run_refuses_too_few_smoke_replies'
_failing(['{"answer": "x"}'] * 3, 2).__name__ = 'a_paid_run_refuses_incomplete_smoke_records'


@proof(launcher, 'replies_match', yes)
def a_smoke_record_is_of_its_own_launch_and_replies(e):
    replies = smoked(e)
    old = replies.read_bytes()
    replies.write_bytes(old + old)
    assert paid(e) == core.REFUSED
    replies.write_bytes(old)
    path = e.ctx.dir / 'smoke' / 'run-one.json'
    good = path.read_text()
    path.write_text(json.dumps(dict(json.loads(good), launch_id='another')))
    assert paid(e) == core.REFUSED


@proof(launcher, 'ended_well', yes)
def a_smoke_launch_that_ended_badly_proves_nothing(e):
    e.fake.cost, e.wl = 3.0, e.send()
    assert e.launch(workload_sha256=e.wl, **VOL) == core.REFUSED    # ended at once as too dear
    e.fake.cost = 1.0
    e.pod(e.wl)
    e.fetch()
    with contextlib.suppress(core.Refused):
        smoke_tool.record(e.ctx, 'run-one', work.home(e.ctx, 'run-one') / 'items.jsonl', ['answer'], lambda: 0)
    assert paid(e) == core.REFUSED


@proof(work, 'result_problem', none)
def a_smoke_pod_that_died_proves_nothing(e):
    e.wl = e.send()
    assert e.launch(workload_sha256=e.wl, **VOL) == core.OK
    e.fake.pods = []                                                # killed: no RESULT.json was ever written
    e.wait(minutes=15)
    e.reap()
    entry_ = core.view(e.ctx)['run-one']
    assert entry_['closed']['reason'] == 'pod_gone' and not launcher.ended_well(e.ctx, 'run-one', entry_)


@proof(smoke_tool, 'from_run', yes)
def smoke_replies_must_come_from_the_run(e):
    e.wl = e.send()
    e.launch(workload_sha256=e.wl, **VOL)
    closer.close(e.ctx, e.client, 'run-one')
    e.pod(e.wl)
    assert e.fetch() == core.OK
    other = e.folder / 'other.jsonl'
    other.write_text('{"text": "{\\"answer\\": 2}"}\n' * 3)
    try:
        smoke_tool.record(e.ctx, 'run-one', other, ['answer'], lambda: 0)
        taken = True
    except core.Refused:
        taken = False
    assert not taken


@proof(launcher, 'GOOD_ENDS', ('closed', 'pod_gone'))
def a_smoke_seen_in_the_moment_it_ended_still_counts(e):
    e.wl = e.send()
    assert e.launch(workload_sha256=e.wl, **VOL) == core.OK
    e.pod(e.wl)
    assert e.fetch() == core.OK
    e.fake.pods[0]['status'] = 'EXITED'
    e.reap()
    entry_ = core.view(e.ctx)['run-one']
    assert entry_['closed']['reason'] == 'exited' and launcher.ended_well(e.ctx, 'run-one', entry_)
    assert not launcher.ended_well(e.ctx, 'run-two', entry_)        # the result check still decides


@proof(core, 'trial_problem', none)
def a_paid_launch_is_held_to_the_trials_ceiling(e):
    e.set(smoke_max_usd=5)
    e.intent(cap=2.0)
    for kind in ('smoke', 'paid'):
        for cap, over in ((4.9, True), (2.9, False)):
            bad = launcher.local_problems(e.ctx, e.spec(launch_id='run-two', kind=kind, door=True, items_expected=3,
                                                        cost_cap_usd=cap))
            assert any('whole first trial' in x for x in bad) is over


@proof(core, 'trial_problem', none)
def all_smoke_launches_share_one_ceiling(e):
    e.set(smoke_max_usd=5)
    for n in (1, 2):
        assert e.launch(launch_id='run-%d' % n) == core.OK
    assert e.launch(launch_id='run-3') == core.REFUSED
    for n in (1, 2):
        closer.close(e.ctx, e.client, 'run-%d' % n)     # closed, but the bill is not read: still at its cap
    assert e.launch(launch_id='run-3') == core.REFUSED and len(e.fake.made()) == 2
    e.fake.bill = 0.1
    e.wait(hours=3)
    e.reap()                                        # both are billed now
    e.beat()
    assert e.launch(launch_id='run-4') == core.OK


@proof(launcher, 'smoke_size_problem', none)
def a_large_run_may_not_call_itself_smoke(e):
    e.set(smoke_max_usd=5)
    for change in (dict(gpu_count=8, cost_cap_usd=5), dict(minutes=61, cost_cap_usd=5)):
        e.set(smoke_max_gpus=1, smoke_max_minutes=60)
        assert e.launch(**change) == core.REFUSED and not e.fake.made()


@proof(launcher, 'smoke_size_problem', none)
def only_the_listed_scripts_in_the_exact_form_may_be_smoke(e):
    e.set(smoke_max_usd=5)
    gate = ['python3', '-u', 'tools/runpod_jobs/pod_gate.py']
    for n, bad in enumerate((['python3', '-u', 'tools/runpod_jobs/train_ask.py'],
                             ['python3', '-m', 'tools.runpod_jobs.pod_train'],
                             ['bash', '-c', 'python3 tools/runpod_jobs/pod_train.py --x'],
                             ['python3', '-u', '--script=pod_train.py'],
                             ['python3', '-u', 'tools/runpod_jobs/pod_gate_copy.py'],
                             ['python3', '-u', 'other/pod_gate.py'],
                             ['python3', '-u'])):
        assert e.launch(launch_id='bad-%d' % n, command=bad) == core.REFUSED and not e.fake.made(), bad
    assert e.launch(launch_id='ok-1', command=gate + ['--x']) == core.OK
    model = dict(e.spec(command=['python3', '-u', 'tools/runpod/pod_model.py', 'run', '--items', 'd1']), items_expected=20)
    assert launcher.smoke_size_problem(model, e.cfg) is None
    assert 'smoke_max_items' in launcher.smoke_size_problem(dict(model, items_expected=21), e.cfg)
    assert 'smoke_max_items' not in (launcher.smoke_size_problem(dict(e.spec(command=gate), items_expected=641), e.cfg) or '')


TIER0 = ['python3', '-u', 'tools/runpod_jobs/pod_tier0.py']


def _smoke_off(spec, cfg):
    return 'switched off: nothing is smoke'


@proof(launcher, 'smoke_size_problem', _smoke_off)
def a_pod_tier0_smoke_with_first_10_passes(e):
    e.set(smoke_max_usd=5)
    assert launcher.smoke_size_problem(e.spec(command=TIER0 + ['--first', '10'], items_expected=10), e.cfg) is None
    assert e.launch(launch_id='t0-ok', command=TIER0 + ['--first', '10'], items_expected=10) == core.OK


@proof(launcher, 'smoke_size_problem', none)
def a_pod_tier0_smoke_without_first_is_refused(e):
    e.set(smoke_max_usd=5)
    for n, bad in enumerate((TIER0, TIER0 + ['--first'], TIER0 + ['--first', 'x'], TIER0 + ['--first', '0'],
                             TIER0 + ['--first', '10', '--x'], TIER0 + ['--x', '10'])):
        assert e.launch(launch_id='t0-%d' % n, command=bad, items_expected=10) == core.REFUSED and not e.fake.made(), bad
    assert e.launch(launch_id='t0-n', command=TIER0 + ['--first', '10'], items_expected=9) == core.REFUSED
    assert not e.fake.made()


@proof(launcher, 'smoke_size_problem', none)
def a_pod_tier0_smoke_with_first_21_is_refused(e):
    e.set(smoke_max_usd=5)
    assert e.cfg['smoke_max_items'] == 20
    assert e.launch(launch_id='t0-21', command=TIER0 + ['--first', '21'], items_expected=21) == core.REFUSED
    assert e.launch(launch_id='t0-21b', command=TIER0 + ['--first', '21'], items_expected=10) == core.REFUSED
    assert not e.fake.made()
    assert e.launch(launch_id='t0-20', command=TIER0 + ['--first', '20'], items_expected=20) == core.OK


def _tier0_smoke(e, wrote=True, n=10):
    smoked(e, texts=('{"answer": "x"}',) * n, command=TIER0 + ['--first', str(n)],
           wrote={'tier0_run.json': json.dumps({'first': n, 'prompts_asked': n})} if wrote else None)


@proof(launcher, 'smoke_problem', lambda ctx, spec, launches, cfg: 'switched off: no run starts')
def a_paid_pod_tier0_run_naming_that_smoke_passes_rule_32(e):
    _tier0_smoke(e)
    assert paid(e, command=TIER0, items_expected=40) == core.OK
    assert e.launch(launch_id='run-paid2', kind='paid', smoke_launch_id='run-one', command=TIER0, items_expected=40,
                    workload_sha256=e.send({'run.py': b'other'}), **{k: v for k, v in VOL.items() if k != 'items_expected'}) == core.REFUSED


@proof(launcher, 'tier0_first_problem', none)
def a_pod_tier0_smoke_that_did_not_say_its_first_proves_nothing(e):
    """An older package ignores --first: it asks everything (the item count then differs) and writes no tier0_run.json."""
    try:
        _tier0_smoke(e, wrote=False)                # the smoke record (rp_smoke.py) refuses a smoke that did not end well
    except core.Refused:
        pass
    else:
        raise AssertionError('an older package passed as a pod_tier0 smoke')
    assert paid(e, command=TIER0, items_expected=40) == core.REFUSED and len(e.fake.made()) == 1


@proof(launcher, 'command_form_problem', none)
def a_paid_run_keeps_the_command_form_of_its_smoke(e):
    _tier0_smoke(e)
    made = len(e.fake.made())
    for bad in (['python3', '-u', 'tools/runpod_jobs/pod_gate.py'], ['python3', '-m', 'tools.runpod_jobs.pod_tier0'],
                ['bash', '-c', 'python3 -u tools/runpod_jobs/pod_tier0.py'], ['python3', '-u', 'other/pod_tier0.py']):
        assert paid(e, command=bad, items_expected=40) == core.REFUSED, bad
    assert len(e.fake.made()) == made
    assert paid(e, command=TIER0 + ['--x'], items_expected=40) == core.OK


class _AskBackend:
    def count_prompt(self, system, user):
        return 10

    def max_context(self):
        return 100

    def generate(self, system, user, n):
        return {'text': 'ANSWER: no change', 'output_tokens': 5, 'payload': 'rendered'}


def _reason_child(argv, prompts, first):
    """reason_ask.py's own main, in this process, over a prompts file of the reason schema: only the model (torch,
    transformers), the network recorder and the reply source are stubbed; its --first reading and its own ask_all run."""
    import contextlib
    import io
    out = Path(argv[argv.index('--out') + 1])
    file = out / 'reason_prompts.json'
    file.write_text(json.dumps({'schema': 'output-quality-reason-prompts-v1', 'decoding': reason_ask.decoding(),
                                'model': {'model_id': 'm/x', 'revision': 'r1'}, 'prompts': prompts, 'asked_by': 1}), encoding='utf-8')
    given = argv[3:]
    given[given.index('--prompts') + 1] = str(file)
    names = ('cloud_run_observer', 'torch', 'transformers')
    saved, path, env, real = {n: sys.modules.get(n) for n in names}, list(sys.path), os.environ.get('HF_HUB_CACHE'), reason_ask.ask_all
    sys.modules['cloud_run_observer'] = types.SimpleNamespace(Recorder=lambda p: types.SimpleNamespace(close=lambda: None),
                                                              deny_network=lambda rec: None)
    sys.modules['torch'] = types.SimpleNamespace(bfloat16=1)
    sys.modules['transformers'] = types.SimpleNamespace(
        AutoTokenizer=types.SimpleNamespace(from_pretrained=lambda *a, **k: object()),
        AutoModelForCausalLM=types.SimpleNamespace(from_pretrained=lambda *a, **k: types.SimpleNamespace(eval=lambda: None)))
    os.environ['HF_HUB_CACHE'] = str(out)
    reason_ask.ask_all = lambda say, ps, o, emit=print: real(lambda user, most: {'text': 'ok', 'output_tokens': 2, 'payload': 'r'}, ps, o, emit)
    seen = io.StringIO()
    try:
        with contextlib.redirect_stdout(seen):
            assert reason_ask.main(given) == 0
    finally:
        reason_ask.ask_all = real
        sys.path[:] = path
        for n, v in saved.items():
            if v is None:
                sys.modules.pop(n, None)
            else:
                sys.modules[n] = v
        if env is None:
            os.environ.pop('HF_HUB_CACHE', None)
        else:
            os.environ['HF_HUB_CACHE'] = env
    return [(x + '\n').encode() for x in seen.getvalue().splitlines()]


def _tier0_pod(e, command, left=600, rows=5, job='tier0'):
    """The real pod_entry.py over the real pod_tier0.main and the real ask(), with only the machine stages and the model
    stubbed: tier0_ask's own ask_all runs over the prompts its command line names. Returns the pod's results folder."""
    prompts = [dict(id='t%02d' % i, split='dev', user='u%d' % i, user_sha256=tier0_ask.sha('u%d' % i), max_new_tokens=20)
               for i in range(rows)]
    real_ask, names = tier0_pod.ask, ('lr', 'pm', 'lay_out', 'pod_common', 'ask')

    class Stages:
        def __init__(self, run):
            pass

        def stage(self, name, fn, *a):
            pass

    def child_popen(argv, **kw):
        n = int(argv[argv.index('--first') + 1]) if '--first' in argv else None
        got = []
        if job == 'reason':
            return Child(_reason_child(argv, prompts, n), 0)
        tier0_ask.ask_all(_AskBackend(), tier0_ask.first_of({'prompts': prompts}, n)['prompts'],
                          argv[argv.index('--out') + 1], lambda line, flush=False: got.append((line + '\n').encode()))
        return Child(got, 0)

    def works(cmd, kw):
        lines, saved, tmp = [], {k: getattr(tier0_pod, k) for k in names}, Path(kw['env']['SHIMMER_VOLUME']) / 'pod_stub'
        (tmp / 'run').mkdir(parents=True)
        (tmp / 'run' / 'install.lock').write_text('lock', encoding='utf-8')
        pin = {'assets': {'sha256': 'x'}, 'environment': {}}
        try:
            tier0_pod.lr = types.SimpleNamespace(
                LIGHT=tmp, read=lambda p: {'prompts': prompts} if 'prompts' in str(p) else pin if 'pin' in str(p) else {},
                write=lambda *a: None, machine_facts=lambda: {}, Stages=Stages, StageRefusal=Exception,
                venv_dir=lambda run: Path('/v'), clean_environment=lambda d: d)
            tier0_pod.pm = types.SimpleNamespace(config=lambda: {}, candidate=lambda *a: 'c', stage_hardware=None,
                                                 cgroup=lambda: {'limit_bytes': 1}, frozen=None, stage_weights=None,
                                                 stage_env=None)
            tier0_pod.lay_out = lambda package, plan, machine, volume: (tmp / 'run', plan)
            tier0_pod.pod_common = types.SimpleNamespace(seconds_left=lambda environ: left, MARGIN_S=300)
            tier0_pod.ask = lambda *a, **k: real_ask(*a, popen=child_popen, **k)
            emit = lambda line, flush=False: lines.append((line + '\n').encode())  # noqa: E731
            if job == 'reason':
                keep, pod_reason.view = pod_reason.view, lambda pin: pin
                try:
                    code = pod_reason.main(cmd[3:], environ=kw['env'], emit=emit)
                finally:
                    pod_reason.view = keep
            else:
                code = tier0_pod.main(kw['env'], emit, argv=cmd[3:])
        finally:
            for k, v in saved.items():
                setattr(tier0_pod, k, v)
        return lines, code

    wl = e.send()
    e.pod(wl, command=command, works=works)
    return e.vol.folder / 'jobs' / 'run-one' / 'out'


@proof(tier0_pod, 'read_first', lambda argv: None)
def a_pod_tier0_run_with_first_n_gives_n_replies_and_exit_0(e):
    out = _tier0_pod(e, TIER0 + ['--first', '3'])
    result = e.result()
    assert e.exit == 0 and result['exit_code'] == 0 and result['items'] == 3 and not (out / 'why.json').exists()
    assert len((out / 'replies.jsonl').read_text(encoding='utf-8').splitlines()) == 3
    assert len((out / 'items.jsonl').read_text(encoding='utf-8').splitlines()) == 3
    assert json.loads((out / 'tier0_run.json').read_text(encoding='utf-8'))['first'] == 3
    assert {'replies.jsonl', 'items.jsonl', 'tier0_run.json'} <= set(result['files'])
    rows = [json.loads(x) for x in (out / 'replies.jsonl').read_text(encoding='utf-8').splitlines()]
    assert [r['id'] for r in rows] == ['t00', 't01', 't02']


@proof(tier0_pod, 'write_why', lambda out, emit, text, code: code)
def a_pod_tier0_exit_2_always_says_why(e):
    """The first --first smoke of 12 December ended with exit 2 and no word: 10 seconds were left for the ask (a door
    pod's work deadline is 600 seconds before the pod's, the pod keeps 300 more back, and the stages took 171)."""
    out = _tier0_pod(e, TIER0 + ['--first', '3'], left=10)
    assert (out / 'why.json').is_file(), 'exit 2 with no why'
    why = json.loads((out / 'why.json').read_text(encoding='utf-8'))
    assert e.exit == 2 and why['exit'] == 2 and 'seconds are left' in why['why']
    assert 'why: ' in (out / 'run.log').read_text(encoding='utf-8')
    assert not (out / 'replies.jsonl').exists()


T0_REPLIES = ('CHANGE: "teh cat" -> "the cat"\nREASON: A spelling slip.\nANSWER: edit', 'ANSWER: no change',
              'CHANGE: "trianees" -> "trainees"\nREASON: The correct spelling is "trainees."\nANSWER: edit')


def _smoke_record(e):
    return json.loads((e.ctx.dir / 'smoke' / 'run-one.json').read_text(encoding='utf-8'))


@proof(smoke_tool.gate(), 'tier0_readable', lambda reply, oq: False)
def a_tier0_smoke_is_recorded_in_its_form_and_a_paid_run_may_follow(e):
    """D-1530: Tier 0 replies are CHANGE:/REASON:/ANSWER: lines; smoke_limits stays {} (every limit 0)."""
    assert e.cfg['smoke_limits'] == {}
    smoked(e, texts=T0_REPLIES, form='tier0')
    got = _smoke_record(e)
    assert got['reply_form'] == 'tier0' and got['status'] == 'PASS' and got['clean'] == 3 and not any(got['counts'].values())
    assert paid(e) == core.OK


@proof(smoke_tool.gate(), 'tier0_readable', lambda reply, oq: True)
def an_unreadable_tier0_reply_in_a_smoke_is_counted_and_the_paid_run_stays_refused(e):
    smoked(e, texts=T0_REPLIES[:2] + ('I think the text is fine.',), form='tier0')
    got = _smoke_record(e)
    assert got['reply_form'] == 'tier0' and got['counts']['unreadable'] == 1 and got['status'] == 'FAIL'
    assert paid(e) == core.REFUSED and len(e.fake.made()) == 1


# ---- G-20261212-2033 item 3, D-1553: one unreadable reply in ten allowed for the tier0 (writer) form only -------

def _loose(cfg, form, replies, command_head=None):
    """Switched off: every category allowed everywhere (the by-form allowance is then not what stops a smoke)."""
    return {c: 10 ** 6 for c in smoke_tool.gate().CATEGORIES}


def _plain(cfg, form, replies, command_head=None):
    """Switched off: the one global smoke_limits alone, as before D-1553."""
    return dict(cfg['smoke_limits'])


BAD_T0 = 'I think the text is fine.'
_REAL_ALLOWANCE = core.smoke_allowance


def _unbound(cfg, form, replies, command_head=None):
    """Switched off: the command the launch ran is not looked at, only the form the caller named."""
    return _REAL_ALLOWANCE(cfg, form, replies, core.WRITER_HEAD)


def _t0smoked(e, texts, command=TIER0, form='tier0'):
    """A smoke launch of `command` (with --first N) whose replies are recorded in `form`."""
    n = len(texts)
    return smoked(e, texts=texts, form=form, command=command + ['--first', str(n)],
                  wrote={'tier0_run.json': json.dumps({'first': n, 'prompts_asked': n})})


@proof(core, 'smoke_allowance', _plain)
def a_tier0_smoke_with_one_unreadable_reply_in_ten_passes_and_a_paid_run_follows(e):
    assert e.cfg['smoke_limits'] == {} and e.cfg['smoke_limits_by_form'] == {'tier0': {'unreadable_per_10': 1}}
    _t0smoked(e, T0_REPLIES * 3 + (BAD_T0,))
    got = _smoke_record(e)
    assert got['replies'] == 10 and got['counts']['unreadable'] == 1 and got['status'] == 'PASS'
    assert got['limits_used']['unreadable'] == 1 and got['limits_used']['empty'] == 0 and got['limits_form'] == 'tier0'
    assert paid(e, command=TIER0, items_expected=40) == core.OK


@proof(core, 'smoke_allowance', _loose)
def a_tier0_smoke_with_two_unreadable_replies_in_ten_fails(e):
    _t0smoked(e, T0_REPLIES * 2 + T0_REPLIES[:2] + (BAD_T0, BAD_T0))
    got = _smoke_record(e)
    assert got['replies'] == 10 and got['counts']['unreadable'] == 2 and got['status'] == 'FAIL'
    assert paid(e) == core.REFUSED and len(e.fake.made()) == 1


@proof(core, 'smoke_allowance', _loose)
def a_tier0_smoke_with_one_empty_reply_in_ten_fails(e):
    _t0smoked(e, T0_REPLIES * 3 + ('',))
    got = _smoke_record(e)
    assert got['counts']['empty'] == 1 and got['counts']['unreadable'] == 0 and got['status'] == 'FAIL'
    assert paid(e) == core.REFUSED and len(e.fake.made()) == 1


@proof(core, 'smoke_allowance', _loose)
def a_meaning_smoke_with_one_unreadable_reply_in_ten_fails(e):
    gate = smoke_tool.gate()
    real = gate.meaning_readable
    gate.meaning_readable = lambda reply, meaning: reply.get('text') != 'BAD'
    try:
        _t0smoked(e, ('GOOD',) * 9 + ('BAD',), form='meaning')
    finally:
        gate.meaning_readable = real
    got = _smoke_record(e)
    assert got['reply_form'] == 'meaning' and got['counts']['unreadable'] == 1 and got['status'] == 'FAIL'
    assert got['limits_used']['unreadable'] == 0
    assert paid(e) == core.REFUSED and len(e.fake.made()) == 1


@proof(core, 'check_by_form', none)
def a_by_form_entry_naming_another_category_or_form_or_value_is_refused(e):
    for bad in ({'meaning': {'unreadable_per_10': 1}}, {'tier0': {'unreadable_per_10': 2}}, {'tier0': {'empty_per_10': 1}}, {'tier0': {'unreadable': 1}}, {'tier0': {'unreadable_per_10': 1.5}},
                {'tier0': {'unreadable_per_10': -1}}, {'tier0': {'unreadable_per_10': True}},
                {'tier0': {'unreadable_per_10': 11}}, {'draft': {'unreadable_per_10': 1}}, ['tier0']):
        e.set(smoke_limits_by_form=bad)
        try:
            core.limits(e.ctx)
        except core.Refused:
            pass
        else:
            raise AssertionError(bad)
    e.set(smoke_limits_by_form={'tier0': {'unreadable_per_10': 1}})
    assert core.limits(e.ctx)['smoke_limits_by_form'] == {'tier0': {'unreadable_per_10': 1}}


def _other_job_smoke_as_tier0(name):
    @proof(core, 'smoke_allowance', _unbound)
    def check(e):
        head = ['python3', '-u', 'tools/runpod_jobs/pod_%s.py' % name]
        _t0smoked(e, T0_REPLIES * 3 + (BAD_T0,), command=head)
        got = _smoke_record(e)
        assert got['reply_form'] == 'tier0' and got['counts']['unreadable'] == 1 and got['status'] == 'FAIL'
        assert paid(e, command=head, items_expected=40) == core.REFUSED and len(e.fake.made()) == 1
    return check


_other_job_smoke_as_tier0('reason').__name__ = 'a_pod_reason_smoke_recorded_as_tier0_with_one_unreadable_in_ten_is_refused_at_the_paid_run'
_other_job_smoke_as_tier0('meaning').__name__ = 'a_pod_meaning_smoke_recorded_as_tier0_with_one_unreadable_in_ten_is_refused_at_the_paid_run'


@proof(launcher, 'rows_match', yes)
def a_smoke_record_whose_reply_count_was_raised_is_refused(e):
    _t0smoked(e, T0_REPLIES * 3 + (BAD_T0,))
    path = e.ctx.dir / 'smoke' / 'run-one.json'
    got = json.loads(path.read_text(encoding='utf-8'))
    assert got['replies'] == 10 and got['status'] == 'PASS'
    got['replies'] = 20
    got['counts']['unreadable'] = 2
    path.write_text(json.dumps(got), encoding='utf-8')
    assert paid(e, command=TIER0, items_expected=40) == core.REFUSED and len(e.fake.made()) == 1


@proof(core, 'smoke_allowance', _plain)
def twenty_tier0_replies_allow_two_unreadable_and_not_three(e):
    cfg = e.cfg
    assert core.smoke_allowance(cfg, 'tier0', 20, TIER0).get('unreadable') == 2 and core.smoke_allowance(cfg, 'tier0', 9, TIER0).get('unreadable', 0) == 0
    assert core.smoke_allowance(cfg, 'json', 20).get('unreadable', 0) == 0 and core.smoke_allowance(cfg, 'tier0', 20, TIER0[:2] + ['x']).get('unreadable', 0) == 0
    _t0smoked(e, T0_REPLIES * 6 + (BAD_T0, BAD_T0))
    got = _smoke_record(e)
    assert got['replies'] == 20 and got['counts']['unreadable'] == 2 and got['status'] == 'PASS' and paid(e, command=TIER0, items_expected=40) == core.OK


@proof(core, 'smoke_allowance', _loose)
def twenty_tier0_replies_with_three_unreadable_fail(e):
    _t0smoked(e, T0_REPLIES * 5 + (BAD_T0,) * 3 + ('CHANGE: "a" -> "b"\nREASON: x\nANSWER: edit',) * 2)
    got = _smoke_record(e)
    assert got['replies'] == 20 and got['counts']['unreadable'] == 3 and got['status'] == 'FAIL'
    assert paid(e) == core.REFUSED


@proof(smoke_tool.gate(), 'classify', lambda *a, **k: {'unreadable'})
def the_json_smoke_form_is_unchanged(e):
    smoked(e)
    got = _smoke_record(e)
    assert got['reply_form'] == 'json' and got['status'] == 'PASS' and got['clean'] == 3


REASON = ['python3', '-u', 'tools/runpod_jobs/pod_reason.py']


@proof(reason_ask, 'first_of', lambda value, first: value)
def a_pod_reason_run_with_first_n_gives_n_replies_and_exit_0(e):
    out = _tier0_pod(e, REASON + ['--first', '3'], job='reason')
    result = e.result()
    assert e.exit == 0 and result['exit_code'] == 0 and result['items'] == 3 and not (out / 'why.json').exists()
    assert len((out / 'replies.jsonl').read_text(encoding='utf-8').splitlines()) == 3
    assert len((out / 'items.jsonl').read_text(encoding='utf-8').splitlines()) == 3
    assert json.loads((out / 'tier0_run.json').read_text(encoding='utf-8'))['first'] == 3
    rows = [json.loads(x) for x in (out / 'replies.jsonl').read_text(encoding='utf-8').splitlines()]
    assert [r['id'] for r in rows] == ['t00', 't01', 't02']


@proof(tier0_pod, 'write_why', lambda out, emit, text, code: code)
def a_pod_reason_exit_2_always_says_why(e):
    out = _tier0_pod(e, REASON + ['--first', '3'], left=10, job='reason')
    assert (out / 'why.json').is_file(), 'exit 2 with no why'
    why = json.loads((out / 'why.json').read_text(encoding='utf-8'))
    assert e.exit == 2 and why['exit'] == 2 and 'seconds are left' in why['why']
    assert not (out / 'replies.jsonl').exists()


@proof(launcher, 'smoke_size_problem', none)
def a_pod_reason_smoke_is_only_the_exact_first_form(e):
    e.set(smoke_max_usd=5)
    assert launcher.smoke_size_problem(e.spec(command=REASON + ['--first', '10'], items_expected=10), e.cfg) is None
    for n, bad in enumerate((REASON, REASON + ['--first'], REASON + ['--first', '0'], REASON + ['--first', '21'],
                             REASON + ['--first', '10', '--x'], REASON + ['--x', '10'])):
        assert e.launch(launch_id='r-%d' % n, command=bad, items_expected=10) == core.REFUSED and not e.fake.made(), bad
    assert e.launch(launch_id='r-n', command=REASON + ['--first', '10'], items_expected=9) == core.REFUSED
    assert e.launch(launch_id='r-21', command=REASON + ['--first', '21'], items_expected=21) == core.REFUSED
    assert not e.fake.made()
    assert e.launch(launch_id='r-ok', command=REASON + ['--first', '10'], items_expected=10) == core.OK


R_BATCH = {'sha256': 'f' * 64, 'documents': [
    {'id': 'd%d' % i, 'text': 'The fund pays 400 in May.', 'shown': 'The fund pays 600 in May.',
     'fault': {'old': '600', 'new': '400'}} for i in range(3)]}
R_GOOD = 'The "600" should be "400" because the fund pays 400.'


def _reason_smoke(e, texts=(R_GOOD,) * 3):
    e.wl = e.send()
    assert e.launch(workload_sha256=e.wl, **dict(VOL, items_expected=len(texts), command=REASON + ['--first', str(len(texts))])) == core.OK
    assert closer.close(e.ctx, e.client, 'run-one')[0] == core.OK
    e.pod(e.wl, lines=[b'SHIMMER_ITEM ' + json.dumps({'id': 'd%d' % i, 'text': x, 'ok': True}).encode() + b'\n'
                       for i, x in enumerate(texts)],
          wrote={'tier0_run.json': json.dumps({'first': len(texts), 'prompts_asked': len(texts)})})
    assert e.fetch() == core.OK
    replies = e.folder / 'replies.jsonl'
    replies.write_bytes((work.home(e.ctx, 'run-one') / 'items.jsonl').read_bytes())
    smoke_tool.record(e.ctx, 'run-one', replies, [], lambda: 0, 'reason', R_BATCH)


@proof(smoke_tool.gate(), 'reason_readable', lambda reply, ogl, batch: False)
def a_pod_reason_smoke_is_read_by_the_jobs_reader_and_a_paid_run_follows(e):
    assert e.cfg['smoke_limits'] == {}
    _reason_smoke(e)
    got = _smoke_record(e)
    assert got['reply_form'] == 'reason' and got['batch_sha256'] == 'f' * 64 and got['status'] == 'PASS' and got['clean'] == 3
    assert paid(e, command=REASON, items_expected=40) == core.OK


@proof(smoke_tool.gate(), 'reason_readable', lambda reply, ogl, batch: True)
def an_unreadable_reason_reply_in_a_smoke_is_counted_and_the_paid_run_stays_refused(e):
    _reason_smoke(e, texts=(R_GOOD, R_GOOD, 'Just words about it.'))
    got = _smoke_record(e)
    assert got['counts']['unreadable'] == 1 and got['status'] == 'FAIL'
    assert paid(e, command=REASON, items_expected=40) == core.REFUSED and len(e.fake.made()) == 1


@proof(launcher, 'command_form_problem', none)
def a_paid_run_after_a_reason_smoke_keeps_its_command_head(e):
    _reason_smoke(e)
    made = len(e.fake.made())
    for bad in (TIER0, ['python3', '-m', 'tools.runpod_jobs.pod_reason'], ['bash', '-c', 'python3 -u tools/runpod_jobs/pod_reason.py'],
                ['python3', '-u', 'tools/runpod_jobs/pod_gate.py']):
        assert paid(e, command=bad, items_expected=40) == core.REFUSED, bad
    assert len(e.fake.made()) == made
    assert paid(e, command=REASON, items_expected=40) == core.OK


RULE_REPLY = 'CATEGORY: spelling\nRULE: Check that every word is spelled in one way throughout the page.\nSUPPORT: W1, W2, W3'


@proof(smoke_tool.gate(), 'rules_readable', lambda reply, tg: False)
def a_rules_smoke_is_recorded_in_its_form_and_read_by_the_guideline_reader(e):
    assert e.cfg['smoke_limits'] == {}
    smoked(e, texts=(RULE_REPLY,) * 3, form='rules')
    got = _smoke_record(e)
    assert got['reply_form'] == 'rules' and got['status'] == 'PASS' and got['clean'] == 3 and not any(got['counts'].values())
    assert paid(e) == core.OK


@proof(smoke_tool.gate(), 'rules_readable', lambda reply, tg: True)
def an_unreadable_rules_reply_in_a_smoke_is_counted_and_the_paid_run_stays_refused(e):
    smoked(e, texts=(RULE_REPLY, RULE_REPLY, T0_REPLIES[0]), form='rules')
    got = _smoke_record(e)
    assert got['counts']['unreadable'] == 1 and got['status'] == 'FAIL'
    assert paid(e) == core.REFUSED and len(e.fake.made()) == 1


@proof(core, 'limits', lambda ctx: dict(json.loads(ctx.limits_path.read_text(encoding='utf-8')),
                                        smoke_allowed_scripts=['x'], smoke_item_cap_exempt=[], smoke_max_items=1))
def a_missing_smoke_key_refuses_the_limits_file(e):
    for key in ('smoke_allowed_scripts', 'smoke_max_items', 'smoke_item_cap_exempt'):
        e.cfg = {k: v for k, v in e.cfg.items() if k != key}
        e.limits.write_text(json.dumps(e.cfg), encoding='utf-8')
        try:
            core.limits(e.ctx)
        except core.Refused:
            pass
        else:
            raise AssertionError(key)
        e.set(**{key: ['pod_gate.py'] if key != 'smoke_max_items' else 20})


# ---- finding 9: a ledger that cannot be written after the create --------------------------------------------

def _raising_note(ctx, event, lid, **fields):
    with core.ledger_lock(ctx):
        core.append(ctx, event, lid, **fields)
    return True


@proof(launcher, 'note', _raising_note)
def a_failed_ledger_write_never_hides_a_pod(e):
    real = core.append
    for n, (event, status) in enumerate((('create_unknown', 502), ('created', 201), ('create_refused', 400))):
        def full(ctx, what, *a, **k):
            if what == event:
                raise OSError('disk full')
            return real(ctx, what, *a, **k)
        e.fake.create_status, e.fake.create_makes_pod = status, status != 400
        core.append = full
        try:
            code, line = launcher.launch(e.ctx, e.client, e.spec(launch_id='run-%d' % n))
        finally:
            core.append = real
        assert 'unrecorded:run-%d' % n in e.alerts, event
        if event == 'create_unknown':
            assert code == core.OK and 'created' in core.view(e.ctx)['run-0']     # found by name all the same
        else:
            assert code == core.UNCONFIRMED and 'refused: ' not in line, event
    assert len(e.fake.pods) == 1                                     # the unrecorded one was ended


# ---- finding 10: the stop order -----------------------------------------------------------------------------

@proof(core, 'stop_ordered', no)
def a_stop_order_ends_all_of_ours_at_once(e):
    e.intent(pod='p1', minutes=600)
    e.fake.pod('his', 'my-own-work')
    code, line = stopper.stop(e.ctx, lambda c: e.client)
    assert e.fake.deleted() == ['p1'] and code == core.OK and 'zero' in line
    assert e.ctx.stop_file.exists() and e.launch(launch_id='run-two') == core.REFUSED


@proof(stopper, 'zero_problem', none)
def a_stop_order_never_claims_zero_unseen(e):
    e.intent(pod='p1', minutes=600)
    e.fake.stuck.add('p1')
    assert stopper.stop(e.ctx, lambda c: e.client)[0] == core.UNCONFIRMED and 'stop' in e.alerts
    e.fake.stuck.clear()
    e.fake.raw['/v2/pods'] = (503, {})
    assert stopper.stop(e.ctx, lambda c: e.client)[0] == core.UNCONFIRMED


def _no_zero(setup):
    @proof(stopper, 'zero_problem', none)
    def check(e):
        setup(e)
        code, line = stopper.stop(e.ctx, lambda c: e.client)
        assert code == core.UNCONFIRMED and 'NOT confirmed' in line and 'stop' in e.alerts
    return check


def _other_account(e):
    e.intent(pod='p1', minutes=600)
    e.fake.account, e.fake.pods = 'someone-else', []


_no_zero(_other_account).__name__ = 'zero_is_not_said_under_another_accounts_key'
_no_zero(lambda e: e.intent(minutes=600)).__name__ = 'zero_is_not_said_while_a_launch_is_open'
_no_zero(lambda e: e.fake.raw.update({'/v2/clusters': (500, {})})).__name__ = 'zero_is_not_said_after_a_pass_not_ok'


@proof(stopper, 'count_left', lambda ctx, client: 0)
def zero_needs_two_listings_that_agree(e):
    real, seen = e.client.pods, []

    def pods():
        seen.append(1)                              # the pass, the first look, the second look
        late = [dict(id='p9', name=core.pod_name('late', T0), status='RUNNING', cost=1.0, createdAt='')]
        return real() + (late if len(seen) % 3 == 0 else [])
    e.client.pods = pods
    assert stopper.stop(e.ctx, lambda c: e.client)[0] == core.UNCONFIRMED


def _never(e, key_error):
    e.ctx.dir = e.folder / 'new'
    for name in ('ledger', 'mark', 'heartbeat', 'stop_file', 'trace'):
        setattr(e.ctx, name, e.ctx.dir / getattr(e.ctx, name).name)
    keep = core.load_key

    def load(files=None, names=core.KEY_NAMES):
        raise key_error
    core.load_key = load
    try:
        return stopper.stop(e.ctx, api.real_client)
    finally:
        core.load_key = keep


@proof(stopper, 'never_opened', no)
def a_stop_order_before_any_use_has_nothing_to_stop(e):
    code, line = _never(e, core.NoKey('none'))
    assert code == core.OK and 'never opened' in line and not e.alerts and not e.ctx.dir.exists()


@proof(stopper, 'never_opened', yes)
def a_stop_order_with_a_key_file_it_cannot_read_is_not_never(e):
    assert _never(e, core.Refused('a key file cannot be read'))[0] == core.UNCONFIRMED
    e.ctx.stop_file.unlink()
    e.ctx.fallback = True
    assert _never(e, core.NoKey('none'))[0] == core.UNCONFIRMED


@proof(launcher, 'write_intent', none)
def the_intent_is_on_disk_before_the_create(e):
    real, seen = e.fake.answer, []

    def watch(method, path, query, body):
        if method == 'POST':
            seen.append(e.events())
        return real(method, path, query, body)
    e.fake.answer = watch
    try:
        e.launch()
    except core.LedgerError:
        pass
    assert seen == [['intent']] and e.events() == ['intent', 'created']


@proof(launcher, 'prior_launch', none)
def a_launch_id_starts_one_pod_only(e):
    assert e.launch() == core.OK and e.launch() == core.OK
    assert len(e.fake.made()) == 1
    assert e.launch(minutes=20) == core.REFUSED
    closer.close(e.ctx, e.client, 'run-one')
    assert e.launch() == core.REFUSED and len(e.fake.made()) == 1


_create = api.Client.create


def _twice(self, body):
    status, pod = _create(self, body)
    return (status, pod) if status == 201 else _create(self, body)


@proof(api.Client, 'create', _twice)
def an_unclear_create_is_never_repeated(e):
    e.fake.create_status = 500
    assert e.launch() == core.OK and len(e.fake.made()) == 1      # found by its name and recorded
    assert e.events() == ['intent', 'create_unknown', 'created']
    e.fake.create_makes_pod = False
    assert e.launch(launch_id='run-two') == core.UNCONFIRMED and 'create_unknown:run-two' in e.alerts
    assert core.is_open(core.view(e.ctx)['run-two'])              # stays at its full cap


@proof(launcher, 'rate_too_high', no)
def a_pod_dearer_than_declared_is_ended_at_once(e):
    e.fake.cost = 3.0
    assert e.launch() == core.REFUSED and e.fake.deleted() == ['new1'] and e.events()[-1] == 'closed'


def _bare_body(spec, name, deadline):
    return dict(name=name, image=spec['image'], gpu={'id': spec['gpu'], 'count': 1})


@proof(launcher, 'body_of', _bare_body)
def the_pod_carries_its_own_time_limits(e):
    assert e.launch() == core.OK
    body = e.fake.made()[0][2]
    assert body.get('restarts') == {'policy': 'NEVER', 'terminateOnExit': True}
    assert body['stopAt'] == core.stamp(T0 + timedelta(minutes=30)) and 'queue' not in body
    assert body['entrypoint'] == ['timeout', '--kill-after=60', '1800'] and body['cmd'] == ['python3', '-u', 'tools/runpod_jobs/pod_gate.py']
    assert 'persistent' not in body.get('mounts', {})


def _ledger_lenient(ctx):
    out = core.View()
    for raw in ctx.ledger.read_text().splitlines() if ctx.ledger.exists() else []:
        with contextlib.suppress(ValueError, KeyError):
            row = json.loads(raw)
            out.setdefault(row['launch_id'], {}).setdefault(row['event'], row)
    return out


@proof(core, 'view', _ledger_lenient)
def a_ledger_that_cannot_be_read_whole_refuses(e):
    e.ctx.ledger.write_text('not a line\n')
    try:
        code = e.launch()
    except core.LedgerError:
        code = core.REFUSED
    assert code == core.REFUSED and not e.fake.made()


# ---- finding 6: code in, results out --------------------------------------------------------------------------

def refused(fn, *a, **k):
    try:
        fn(*a, **k)
    except core.Refused:
        return True
    return False


@proof(work, 'holds_key', no)
def a_package_with_a_key_in_it_is_refused(e):
    assert refused(work.pack, 'HEAD', ['.'], {}, fake_git({'a.py': b'x = "' + b'AKIA' + b'A' * 16 + b'"'}))


@proof(work, 'allowed_source', yes)
def answer_keys_and_private_records_never_leave(e):
    assert refused(work.pack, 'HEAD', ['.'], {}, fake_git({'benchmark/keys/a.json': b'x'}))
    secret = e.folder / 'docs' / 'loop' / 'private' / 'x.txt'
    secret.parent.mkdir(parents=True)
    secret.write_text('x')
    assert refused(work.pack, 'HEAD', ['.'], {'x.txt': str(secret)}, fake_git(FILES))


@proof(work, 'sha', lambda data: 'c' * 64)
def the_workload_hash_stands_for_every_byte(e):
    extra = e.folder / 'items.jsonl'
    seen = set()
    for files, text in ((FILES, 'a'), (dict(FILES, **{'run.py': b'print(2)\n'}), 'a'), (FILES, 'b')):
        extra.write_text(text)
        seen.add(work.sha(work.pack('HEAD', ['.'], {'items.jsonl': str(extra)}, fake_git(files))[0]))
    assert len(seen) == 3
    assert refused(work.pack, 'HEAD', ['absent/'], {}, fake_git(FILES))


@proof(work, 'declared', yes)
def a_volume_that_is_not_ours_is_never_used(e):
    e.fake.volumes = [{'id': 'v1', 'name': 'his', 'size': 30}]
    assert refused(work.send, e.ctx, e.s3, 'v1', 'EU-RO-1', *work.pack('HEAD', ['.'], {}, fake_git(FILES)))
    assert not e.vol.calls
    _ran(e)
    e.set(declared_network_volumes=[])
    e.vol.calls.clear()
    assert e.fetch() == core.REFUSED and not e.vol.calls


@proof(work, 'same_back', yes)
def an_upload_that_reads_back_wrong_is_not_recorded(e):
    real = e.vol.open

    def spoil(req, timeout):
        got = real(req, timeout)
        if req.get_method() == 'PUT' and req.full_url.endswith('package.tar'):
            (e.vol.folder / urllib.parse.urlsplit(req.full_url).path[len('/v1/'):]).write_bytes(b'spoiled')
        return got
    e.vol.open = spoil
    assert refused(e.send) and not (e.ctx.dir / 'packages').exists()


@proof(work, 'package_problem', none)
def no_launch_of_a_workload_that_was_not_sent(e):
    e.own_volume()
    assert e.launch(**VOL) == core.REFUSED and not e.fake.made()
    wl = e.send()
    path = e.ctx.dir / 'packages' / (wl + '.json')
    good = json.loads(path.read_text())
    for bad in (dict(good, volume='v2'), dict(good, list=good['list'] + ' ')):
        path.write_text(json.dumps(bad))
        assert e.launch(workload_sha256=wl, **VOL) == core.REFUSED and not e.fake.made()
    path.write_text(json.dumps(good))
    real, work.entry_bytes = work.entry_bytes, lambda: b'another entry script'
    try:
        assert e.launch(workload_sha256=wl, **VOL) == core.REFUSED and not e.fake.made()
    finally:
        work.entry_bytes = real
    assert e.launch(workload_sha256=wl, **VOL) == core.OK


@proof(launcher, 'check_spec', lambda spec: [])
def a_paid_run_without_a_volume_is_refused(e):
    assert 'kept' in launcher.launch(e.ctx, e.client, e.spec(kind='paid'))[1]
    assert 'S3' in launcher.launch(e.ctx, e.client, e.spec(**dict(VOL, data_center='US-TX-3')))[1]


@proof(work, 'pod_command', lambda spec: spec['command'])
def the_pod_checks_its_entry_script_first(e):
    wl = e.send()
    assert e.launch(workload_sha256=wl, **VOL) == core.OK
    body = e.fake.made()[0][2]
    assert len(body['cmd']) == 12 and 'sha256sum -c' in body['cmd'][2]
    path, entry_sha = body['cmd'][4:6]
    on_volume = e.vol.folder / path[len('/workspace/'):]
    assert hashlib.sha256(on_volume.read_bytes()).hexdigest() == entry_sha
    assert body['cmd'][6:] == ['/workspace', 'run-one', wl, 'python3', '-u', 'tools/runpod_jobs/pod_gate.py'] and body['entrypoint'][0] == 'timeout'
    assert body['mounts'] == {'network': [VOL['network_volume']]}


@proof(entry, 'same', yes)
def the_pod_refuses_a_package_that_does_not_match(e):
    wl = e.send()
    at = e.vol.folder / 'packages' / wl
    whole = {n: (at / n).read_bytes() for n in ('package.tar', 'list.json')}
    changed = [('package.tar', whole['package.tar'].replace(b'Say it.', b'Say no.')),
               ('list.json', whole['list.json'].replace(b'"commit"', b'"Commit"'))]
    for n, (name, data) in enumerate(changed):
        assert data != whole[name]
        (at / name).write_bytes(data)
        child = e.pod(wl, 'bad-%d' % n)
        assert not hasattr(child, 'started') and e.result('bad-%d' % n)['exit_code'] == entry.MISMATCH
        (at / name).write_bytes(whole[name])
    e.pod(wl)
    assert e.result()['exit_code'] == 0


@proof(entry, 'exactly', yes)
def the_pod_runs_exactly_the_files_of_the_list(e):
    wl = e.send()
    e.pod(wl)
    assert e.result()['exit_code'] == 0
    tar = e.vol.folder / 'packages' / wl / 'package.tar'
    for n, names in enumerate((['run.py'], ['run.py', 'prompts/a.txt', 'run.py'])):
        with tarfile.open(tar, 'w') as f:
            for name in names:
                data = FILES.get(name, b'x')
                info = tarfile.TarInfo(name)
                info.size = len(data)
                f.addfile(info, io.BytesIO(data))
        child = e.pod(wl, 'bad-%d' % n)
        assert not hasattr(child, 'started') and e.result('bad-%d' % n)['exit_code'] == entry.MISMATCH


@proof(entry, 'keep_item', lambda f, raw: f.write(raw) > 0)
def each_item_is_on_disk_before_the_next(e):
    wl, seen = e.send(), []
    out = e.vol.folder / 'jobs' / 'run-one' / 'out'

    def lines():
        for n in range(3):
            yield b'SHIMMER_ITEM {"n": %d}\n' % n
            seen.append(len((out / 'items.jsonl').read_bytes().splitlines()))
            assert not (out / 'RESULT.json').exists()
        yield b'a plain line\n'
        yield b'SHIMMER_ITEM not json\n'
    e.pod(wl, lines=lines())
    got = e.result()
    assert seen == [1, 2, 3] and got['items'] == 3 and got['bad_items'] == 1
    assert (out / 'run.log').read_bytes() == b'a plain line\nSHIMMER_ITEM not json\n'
    assert set(got['files']) == {'items.jsonl', 'run.log', 'err.log'}


@proof(entry, 'end_child', none)
def work_out_of_time_is_ended_and_told(e):
    def lines():
        yield b'SHIMMER_ITEM {"n": 1}\n'
        raise entry.TimeUp
    child = e.pod(e.send(), lines=lines())
    assert child.killed and e.exit == entry.TIME_UP and e.result()['exit_code'] == entry.TIME_UP
    assert e.result()['items'] == 1


@proof(entry, 'MARGIN_S', -10 ** 6)
def work_never_starts_without_time_to_finish(e):
    soon = core.stamp(datetime.now(timezone.utc) + timedelta(seconds=100))
    child = e.pod(e.send(), deadline=soon)
    assert not hasattr(child, 'started') and e.result()['exit_code'] == entry.TIME_UP


@proof(entry, 'fresh', lambda out: out.mkdir(parents=True, exist_ok=True))
def a_second_start_never_overwrites_the_first(e):
    wl = e.send()
    e.pod(wl, code=3)
    e.pod(wl, code=0)
    assert e.exit == entry.USED and e.result()['exit_code'] == 3


@proof(entry, 'child_env', lambda environ, **more: dict(environ, **more))
def the_work_never_sees_a_secret(e):
    child = e.pod(e.send(), environ={'RUNPOD_API_KEY': 'x', 'PATH': 'p'})
    env = child.started[1]['env']
    assert 'RUNPOD_API_KEY' not in env and env['PATH'] == 'p' and env['SHIMMER_OUT'].endswith('out')


def _ran(e, **how):
    """A launch that closed, and what its pod left on the volume."""
    wl = e.send()
    assert e.launch(workload_sha256=wl, **VOL) == core.OK
    closer.close(e.ctx, e.client, 'run-one')
    e.pod(wl, **how)
    return wl


def _failed_run(how, name):
    @proof(work, 'result_problem', none)
    def check(e):
        _ran(e, **how)
        code = e.fetch()
        assert code == core.UNCONFIRMED and not launcher.ended_well(e.ctx, 'run-one', core.view(e.ctx)['run-one'])
        assert (work.home(e.ctx, 'run-one') / 'items.jsonl').exists()       # kept all the same
    check.__name__ = name


_failed_run(dict(code=3), 'a_run_that_failed_is_not_done')
_failed_run(dict(lines=[b'nothing\n']), 'a_run_without_an_item_record_is_not_done')
_failed_run(dict(lines=[item('x'), b'SHIMMER_ITEM {\n']), 'a_run_with_a_bad_item_record_is_not_done')


@proof(work, 'whole', yes)
def a_result_that_does_not_match_is_not_done(e):
    _ran(e)
    path = e.vol.folder / 'jobs' / 'run-one' / 'out' / 'items.jsonl'
    good = path.read_bytes()
    path.write_bytes(good.replace(b'1', b'2'))
    assert e.fetch() == core.UNCONFIRMED
    path.write_bytes(good)
    assert e.fetch() == core.OK
    (work.home(e.ctx, 'run-one') / 'items.jsonl').write_bytes(b'changed later')
    assert not launcher.ended_well(e.ctx, 'run-one', core.view(e.ctx)['run-one'])


@proof(work, 'safe_name', yes)
def a_result_name_cannot_lead_elsewhere(e):
    _ran(e)
    path = e.vol.folder / 'jobs' / 'run-one' / 'out' / 'RESULT.json'
    evil = e.vol.folder / 'jobs' / 'run-one' / 'evil.txt'
    evil.write_bytes(b'x')
    got = e.result()
    got['files']['../evil.txt'] = dict(size=1, sha256=hashlib.sha256(b'x').hexdigest())
    path.write_text(json.dumps(got))
    e.fetch()
    assert not (work.home(e.ctx, 'run-one').parent / 'evil.txt').exists()
    for bad in ('../x', '/x', 'C:/x', 'a//x', 'a\\x', 'a/..', '', 'x.', '.'):
        assert not work.safe_name(bad), bad
    assert work.safe_name('a/.b/c-d_e.json')


@proof(s3, 'says_missing', lambda status: status >= 400)
def a_result_that_cannot_be_read_is_not_taken_as_missing(e):
    _ran(e)
    out = e.vol.folder / 'jobs' / 'run-one' / 'out'
    (out / 'RESULT.json').rename(out / 'was')
    assert e.fetch() == core.UNCONFIRMED
    kept = work.home(e.ctx, 'run-one').with_name('run-one.partial')
    assert (kept / 'items.jsonl').exists() and not work.home(e.ctx, 'run-one').exists()
    for status in (403, 500, 301):
        e.vol.status = status
        try:
            e.fetch()
            answered = True
        except api.Unreadable:
            answered = False
        assert not answered


@proof(work, 'disk_problem', none)
def a_fetch_keeps_the_laptops_disk_floor(e):
    _ran(e)
    e.short = 'free disk is under the floor'
    assert e.fetch() == core.REFUSED and not work.home(e.ctx, 'run-one').exists()


@proof(s3, 'sign', lambda *a: 'AWS4-HMAC-SHA256 Credential=user_x/20300101/EU-RO-1/s3/aws4_request,')
def the_volume_calls_are_signed(e):
    got = s3.sign(('user_x', 'not-a-secret'), 'EU-RO-1', 'GET', '/v1/a.txt',
                  {'host': 'h', 'x-amz-date': '20300101T000000Z'}, hashlib.sha256(b'').hexdigest(),
                  '20300101T000000Z')         # sign() was checked against AWS's published example when it was written
    assert got.endswith('Signature=9b917d25599b34b82f67919d06479f5c0b01a07f887fa2b753d230b786f4d4e2')


@proof(core, 'load_key', lambda files=None, names=(): 'x')
def a_missing_volume_key_refuses_by_name(e):
    real, core.key_files = core.key_files, lambda *a: [e.folder / 'absent.py']
    try:
        s3.real_client(e.ctx, 'v1', 'EU-RO-1')
        line = ''
    except core.Refused as exc:
        line = str(exc)
    finally:
        core.key_files = real
    assert line == 'RUNPOD_S3_ACCESS_KEY loaded: False'


@proof(entry, 'misplaced', no)
def a_misplaced_item_counts_as_bad(e):
    _ran(e, lines=[item('x')] * 3 + [b'50%|####' + item('lost')])
    assert e.result()['bad_items'] == 1 and e.fetch() == core.UNCONFIRMED


@proof(entry, 'err_file', lambda out: open(out / 'run.log', 'ab'))
def error_output_has_its_own_file(e):
    child = e.pod(e.send())
    assert Path(child.started[1]['stderr'].name).name == 'err.log' and 'err.log' in e.result()['files']


@proof(work, 'all_items', yes)
def a_short_or_long_run_is_not_done(e):
    _ran(e, lines=[item('x')] * 2)
    assert e.fetch() == core.UNCONFIRMED
    made = e.result()
    for n, good in ((4, False), (None, False), (3, True)):
        (work.home(e.ctx, 'run-one') / 'RESULT.json').write_text(json.dumps(dict(made, items=n)))
        assert (work.result_problem(e.ctx, 'run-one', core.view(e.ctx)['run-one']) is None) == good


@proof(launcher, 'check_spec', lambda spec: [])
def a_run_on_a_volume_names_its_items(e):
    wl = e.send()
    for bad in (None, 0, True, '3'):
        assert e.launch(workload_sha256=wl, **dict(VOL, items_expected=bad)) == core.REFUSED and not e.fake.made()


@proof(entry, 'safe_name', yes)
def one_odd_output_name_fails_the_run_but_loses_nothing_else(e):
    out = e.vol.folder / 'jobs' / 'run-one' / 'out'

    def lines():
        (out / 'a b+c.txt').write_text('x')
        (out / 'good.txt').write_text('x')
        yield from [item('x')] * 3
    _ran(e, lines=lines())
    got = e.result()
    assert got['exit_code'] == entry.MISMATCH and 'good.txt' in got['files'] and 'a b+c.txt' not in got['files']
    assert e.fetch() == core.UNCONFIRMED and (work.home(e.ctx, 'run-one') / 'good.txt').exists()
    for bad in ('con', 'a/NUL.txt', 'com1'):
        assert not entry.safe_name(bad)


@proof(work, 'excluded', no)
def role_folders_never_leave(e):
    for bad in ('C:/x/shimmer-roles/B/a.txt', 'C:/x/shimmer-roles/_xfer/_seckin/a.txt', 'C:/x/my_ANSWER_KEY.json'):
        assert not work.allowed_source(bad), bad
    for good in ('C:/x/shimmer-roles/_xfer/lead_to_B/a.txt', 'scripts/b/c.py'):
        assert work.allowed_source(good), good


@proof(work, 'home', lambda ctx, lid: ctx.dir / 'results' / lid)
def results_stay_out_of_the_private_records(e):
    _ran(e)
    assert e.fetch() == core.OK
    assert (e.folder / 'RESULTS' / 'run-one' / 'items.jsonl').exists() and not (e.ctx.dir / 'results').exists()
    ctx = core.Ctx(private=e.folder)
    ctx._loop_module = lambda name: type('Shared', (), {'external_dir': staticmethod(lambda start: Path('X:/ext'))})
    assert work.home(ctx, 'run-one') == Path('X:/ext/s05/RUNPOD_RESULTS/run-one')


@proof(work, 'open_word', yes)
def a_restricted_launch_is_told_in_counts_only(e):
    wl = e.send()
    assert e.launch(workload_sha256=wl, restricted=True, **VOL) == core.OK
    e.pod(wl)
    out = e.vol.folder / 'jobs' / 'run-one' / 'out'
    good = (out / 'items.jsonl').read_bytes()
    (out / 'items.jsonl').write_bytes(b'spoiled')
    code, line = work.fetch(e.ctx, e.s3, 'run-one')
    assert code == core.UNCONFIRMED and 'items.jsonl' not in line and 'restricted' in line
    (out / 'items.jsonl').write_bytes(good)
    code, line = work.fetch(e.ctx, e.s3, 'run-one')
    assert code == core.OK and line == 'launch run-one, restricted: 3 file(s), 3 of 3 item record(s), 0 unreadable; ' \
                                       'ended well: yes'


@proof(s3, 'TRIES', 1)
def a_volume_that_fails_in_passing_is_asked_again(e):
    real, left = e.vol.open, [3]

    def flaky(req, timeout):
        if left[0]:
            left[0] -= 1
            raise urllib.error.HTTPError(req.full_url, 502, 'x', {}, None)
        return real(req, timeout)
    e.vol.open = flaky
    try:
        sent = e.send()
    except api.Unreadable:
        sent = None
    assert sent


@proof(s3.Client, '_again', staticmethod(lambda fn: fn()))
def a_download_that_breaks_off_is_made_again(e):
    _ran(e)
    real, left = e.vol.open, [1]

    class Broken(Reply):
        def read1(self, n):
            raise ConnectionError('cut')

    def flaky(req, timeout):
        if left[0] and req.full_url.endswith('items.jsonl'):
            left[0] -= 1
            return Broken(200, b'')
        return real(req, timeout)
    e.vol.open = flaky
    try:
        code = e.fetch()
    except api.Unreadable:
        code = None
    assert code == core.OK


@proof(launcher, 'check_spec', lambda spec: ['x'])
def the_smoke_specs_are_good(e):
    specs = sorted((core.ROOT / 'docs' / 'loop' / 'stages' / 'drafts' / 'runpod_smoke').glob('*.json'))
    for path in specs:
        assert not launcher.check_spec(json.loads(path.read_text(encoding='utf-8'))), path.name
    assert not specs or len(specs) >= 3
    assert not launcher.check_spec(e.spec())


# ---- close ------------------------------------------------------------------------------------------------

@proof(core, 'terminate_and_confirm', lambda ctx, client, ids, **k: [client.terminate(i) for i in ids] and set())
def close_believes_only_the_listing(e):
    e.intent(pod='p1')
    e.fake.stuck.add('p1')
    assert closer.close(e.ctx, e.client, 'run-one')[0] == core.UNCONFIRMED
    assert e.events()[-1] == 'created' and 'close' in e.alerts


@proof(core, 'close_line', lambda ctx, lid, reason, usd: core.append(ctx, 'closed', lid, reason=reason, usd=usd))
def close_twice_writes_one_line(e):
    e.intent(pod='p1')
    e.wait(minutes=30)
    for _ in range(2):
        assert closer.close(e.ctx, e.client, 'run-one')[0] == core.OK
    assert e.events() == ['intent', 'created', 'closed'] and e.fake.deleted().count('p1') >= 1
    assert abs(core.view(e.ctx)['run-one']['closed']['usd'] - 0.5) < 1e-6


@proof(closer, 'mine', yes)
def close_ends_only_its_own_pod(e):
    e.intent(pod='p1')
    e.intent('run-two', pod='p2')
    e.fake.pod('his', 'my-own-work')
    assert closer.close(e.ctx, e.client, 'run-one')[0] == core.OK
    assert [p['id'] for p in e.fake.pods] == ['p2', 'his']


# ---- locked test items (D-1509 B1) ------------------------------------------------------------------------

def locked_package(e, members, sha='c' * 64):
    """A door package record whose package.tar holds these {name: bytes or JSON value} members."""
    tar = e.folder / ('package_%s.tar' % sha[:4])
    with tarfile.open(tar, 'w') as t:
        for name, v in members.items():
            data = v if isinstance(v, bytes) else json.dumps(v).encode()
            info = tarfile.TarInfo(name)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
    record = e.ctx.dir / 'packages' / (sha + '.json')
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps(dict(door=True, list='{}', uploads={'package.tar': str(tar)})), encoding='utf-8')
    return e.spec(workload_sha256=sha, door=True, items_expected=1)


def prompts(*ids):
    return {'input/prompts.json': {'prompts': [{'id': i, 'text': 'x'} for i in ids]}}


def locked(e, members, sha='c' * 64, **spec):
    return launcher.locked_problem(e.ctx, dict(locked_package(e, members, sha), **spec))


def known_decision():
    return re.search(r'(?m)^## (D-[0-9]+)', launcher.LOCKED_DECISIONS.read_text(encoding='utf-8')).group(1)


def cfg_with(e, **changes):
    """A copy of the shipped locked-items config with these keys changed; the path."""
    path = e.folder / ('cfg_%d.json' % len(list(e.folder.glob('cfg_*.json'))))
    path.write_text(json.dumps(dict(json.loads(launcher.LOCKED_CONFIG.read_text()), **changes)))
    return path


def two_decisions():
    found = re.findall(r'(?m)^## (D-[0-9]+)', launcher.LOCKED_DECISIONS.read_text(encoding='utf-8'))
    return found[0], found[1]


def locked_text(name='documents_2.json', n=4):
    docs = json.loads((core.ROOT / 'benchmark' / 'baselines' / 'output_quality' / name).read_text(encoding='utf-8'))
    return [d for d in docs['documents'] if d['id'][0] in 'tu'][n]['text']


def targz(files):
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode='w:gz') as t:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
    return out.getvalue()


@proof(launcher, 'locked_problem', none)
def a_locked_test_item_in_the_input_refuses_the_launch(e):
    spec = locked_package(e, prompts('t07', 'd01'))
    why = launcher.locked_problem(e.ctx, spec)
    assert why and '1 locked' in why and 't07' not in why
    assert any('locked test item' in x for x in launcher.local_problems(e.ctx, spec))
    assert locked(e, prompts('u55'), 'd' * 64) and locked(e, prompts('d01', 'd02'), 'e' * 64) is None


@proof(launcher, 'locked_problem', none)
def a_real_shaped_package_passes(e):
    code = targz({'src/units.py': b'# UNITS-A: u01 u02-record-x are unit ids, t03 and u12 too\n',
                  'static/font.woff2': bytes(range(256)) * 4, 'static/font.ttf': b'\xff\xfe\x00\x01'})
    members = {'code.tar.gz': code, 'pin.json': {'a': 'u07'},
               **prompts(*['l%02d' % i for i in range(1, 21)], 'dev-0001', 'dev-0002')}
    assert locked(e, members, '0' * 64) is None
    assert locked(e, {**members, **prompts('u07')}, '1' * 64)                    # but an id position still holds
    assert locked(e, {'code.tar.gz': targz({'a.bin': bytes(range(128, 256))})}, '2' * 64)   # unknown binary refuses


@proof(launcher, 'locked_problem', none)
def only_the_declared_ids_are_locked(e):
    for i, bad in enumerate(['t01', 't20', 'u01', 'u55', 'T07', 'u30', 'h001', 'h110', 'H057']):
        assert locked(e, prompts(bad), '%064x' % i), bad
    for i, free in enumerate(['u00', 't21', 'u100', 't1', 'u56', 'u5', 't00', 't200', 'h000', 'h111', 'h1']):
        assert locked(e, prompts(free), '%064x' % (i + 100)) is None, free


@proof(launcher, 'locked_problem', none)
def the_t_and_u_ids_match_only_in_id_positions(e):
    here = [{'input/planted.json': {'clean': ['d1', 'u12']}},                 # a list under an id-like key
            {'input/a.json': {'rows': [{'doc_id': 'doc_t09_v2'}]}},           # *_id, split at _
            {'input/a.json': {'items': ['file-u30.md']}},                     # split at - and .
            {'input/a.json': {'ids': ['U32']}},                               # case
            {'input/a.json': {'items': {'t05': 'x'}}},                        # a key of a dict held by an id key
            {'input/rows.jsonl': b'{"id": "u40"}\n'},
            {'input/t12.csv': b'a,b\n'},                                      # a path part
            {'t13/readme.txt': b'x'}]
    for i, members in enumerate(here):
        assert locked(e, members, '%064x' % (i + 200)), members
    away = [{'input/x.json': {'t05': 'x'}},                                   # a key
            {'input/a.json': {'name': 't06', 'text': 'see u12 and t11 here'}},
            {'input/a.json': ['u13']},                                        # a list of no id key
            {'input/notes.md': b'u14 t15 are in free text'},
            {'input/a.json': {'id': 'x', 'rows': [{'text': 'u02-record-x'}]}}]
    for i, members in enumerate(away):
        assert locked(e, members, '%064x' % (i + 300)) is None, members


@proof(launcher, 'locked_problem', none)
def the_text_of_a_locked_document_is_found_anywhere(e):
    text = locked_text()
    ws = text.split()
    cases = [{'input/p.json': {'prompts': [{'id': 'x1', 'text': 'Read this:\n' + text + '\nThanks'}]}},
             {'input/notes.md': ('words before ' + text + ' words after').encode()},
             {'code/x.py': ('# ' + ' '.join(ws[10:40])).encode()}]                 # a run of 30 words
    for i, members in enumerate(cases):
        assert locked(e, members, '%064x' % (i + 400)), members
    assert locked(e, {'input/a.json': {'text': ' '.join(ws[3:12])}}, 'f' * 64) is None      # under 12 words


@proof(launcher, 'locked_problem', none)
def listed_ids_match_anywhere(e):
    listed = e.folder / 'ids.json'
    listed.write_text(json.dumps(['ContraDoc-77', 4242]))
    cfg = e.folder / 'cfg.json'
    cfg.write_text(json.dumps(dict(json.loads(launcher.LOCKED_CONFIG.read_text()), ids=['sci tab-9'],
                                   id_files=[str(listed)])))
    for i, bad in enumerate([['contradoc_77'], [4242], ['SCI-TAB-9'], ['see ContraDoc 77 here']]):
        assert launcher.locked_problem(e.ctx, locked_package(e, {'input/a.json': bad}, '%064x' % (i + 500)), cfg), bad
    assert launcher.locked_problem(e.ctx, locked_package(e, {'input/a.json': ['contradoc-78']}, 'a' * 64), cfg) is None


@proof(launcher, 'locked_problem', none)
def an_unreadable_package_or_member_refuses(e):
    assert locked(e, {'input/a.json': b'\xef\xbb\xbf' + json.dumps({'id': 'u41'}).encode()}, '1' * 64)   # BOM read
    assert locked(e, {'input/a.json': b'\xef\xbb\xbf' + json.dumps({'id': 'd41'}).encode()}, '2' * 64) is None
    assert locked(e, {'input/a.json': b'{broken'}, '3' * 64)
    assert locked(e, {'input/a.jsonl': b'{"id": "d1"}\n{broken\n'}, '4' * 64)
    assert locked(e, {'input/a.bin': bytes(range(128, 256))}, '5' * 64)
    spec = locked_package(e, prompts('d1'), '6' * 64)
    where = Path(json.loads((e.ctx.dir / 'packages' / ('6' * 64 + '.json')).read_text())['uploads']['package.tar'])
    where.write_bytes(b'not a tar at all' * 40)
    assert launcher.locked_problem(e.ctx, spec)
    where.rename(e.folder / 'gone.tar')
    assert launcher.locked_problem(e.ctx, spec)                                  # the file is gone


@proof(launcher, 'locked_problem', none)
def a_top_level_member_that_is_not_a_file_refuses(e):
    spec = locked_package(e, prompts('d1'), '7' * 64)
    where = Path(json.loads((e.ctx.dir / 'packages' / ('7' * 64 + '.json')).read_text())['uploads']['package.tar'])
    with tarfile.open(where, 'a') as t:
        link = tarfile.TarInfo('input/link')
        link.type, link.linkname = tarfile.SYMTYPE, '/etc/passwd'
        t.addfile(link)
    assert launcher.locked_problem(e.ctx, spec)


@proof(launcher, 'locked_problem', none)
def a_malformed_locked_list_refuses_every_launch(e):
    spec = locked_package(e, prompts('d1'), '8' * 64)
    good = json.loads(launcher.LOCKED_CONFIG.read_text())
    for i, text in enumerate(['{', '[]', '{"id_patterns": [], "ids": []}',
                              json.dumps(dict(good, id_patterns=['('])), json.dumps(dict(good, id_files=['nowhere.json'])),
                              json.dumps(dict(good, text_files=['nowhere.json'])),
                              json.dumps(dict(good, adapter_pin='nowhere.json')),
                              json.dumps(dict(good, shingle_words='12')), json.dumps({k: v for k, v in good.items() if k != 'text_sha256'}),
                              json.dumps(dict(good, allowed_looks='D-1'))]):
        bad = e.folder / ('bad%d.json' % i)
        bad.write_text(text)
        assert launcher.locked_problem(e.ctx, spec, bad), text
    assert launcher.locked_problem(e.ctx, spec, e.folder / 'missing.json')
    assert launcher.locked_problem(e.ctx, spec) is None


def dev_entry(e, rows, stored=None, ext='.json', raw=None, **changes):
    """A training input file (named relative to the proof's root, e.folder) with these rows, and the dev_adapters entry
    declaring it (the file's real SHA-256 unless `stored` says otherwise); (entry, path)."""
    name = 'train_%d%s' % (len(list(e.folder.glob('train_*'))), ext)
    path = e.folder / name
    path.write_bytes(raw if raw is not None else json.dumps({'rows': rows}).encode())
    entry = dict(weights_sha256='a1' * 32, config_sha256='b2' * 32, trained_on=[name], note='a proof adapter',
                 trained_on_sha256={name: stored or hashlib.sha256(path.read_bytes()).hexdigest()}, decision='D-1559')
    return dict(entry, **changes), path


def dev_launch(e, entry, store, sha):
    """locked_problem of a door launch whose store holds `store` (a sha), under a config declaring `entry`."""
    spec = locked_package(e, prompts('d1'), sha)
    record = e.ctx.dir / 'packages' / (sha + '.json')
    got = json.loads(record.read_text())
    got['uploads']['store/' + store] = 'x'
    record.write_text(json.dumps(got))
    e.ctx.locked_config = cfg_with(e, dev_adapters=[entry] if entry else [])
    e.ctx.dev_roots = [e.folder]
    return launcher.locked_problem(e.ctx, spec)


@proof(launcher, 'locked_problem', none)
def a_declared_development_adapter_launches_only_on_a_clean_training_file(e):
    clean = [{'id': 'd%d' % i, 'text': 'an ordinary sentence number %d about nothing held out' % i} for i in range(3)]
    entry, path = dev_entry(e, clean)
    for store in (entry['weights_sha256'], entry['config_sha256']):
        assert dev_launch(e, entry, store, '5' * 63 + '0') is None
    # a training file holding a locked item id is refused, and so is one holding a locked document's text
    dirty, _ = dev_entry(e, clean + [{'id': 't07', 'text': 'x'}])
    why = dev_launch(e, dirty, dirty['weights_sha256'], '5' * 63 + '1')
    assert why and 'locked test item' in why and 't07' not in why
    text, _ = dev_entry(e, clean + [{'id': 'd9', 'text': locked_text()}])
    assert dev_launch(e, text, text['weights_sha256'], '5' * 63 + '2')
    # a training file that is not the one recorded, or is not there, is refused
    other, _ = dev_entry(e, clean, stored='0' * 64)
    assert 'differs' in (dev_launch(e, other, other['weights_sha256'], '5' * 63 + '3') or '')
    gone, gpath = dev_entry(e, clean)
    gpath.rename(gpath.with_suffix('.moved'))
    assert 'not there' in (dev_launch(e, gone, gone['weights_sha256'], '5' * 63 + '4') or '')
    # an undeclared store sha is still refused, with or without a declared adapter beside it
    assert dev_launch(e, entry, 'e' * 64, '5' * 63 + '5')
    assert dev_launch(e, None, entry['weights_sha256'], '5' * 63 + '6')
    # only a JSON text file: a binary or a .txt training file is refused even when declared with its real sha
    for i, (ext, raw) in enumerate([('.safetensors', bytes(range(128, 256))), ('.txt', b'ordinary text'),
                                    ('.json', bytes(range(128, 256)))]):
        bad, _ = dev_entry(e, [], ext=ext, raw=raw)
        assert dev_launch(e, bad, bad['weights_sha256'], '7' * 63 + str(i)), ext
    # an archive named .json, a .jsonl with an unparsable line: refused, never read member by member
    esc = json.dumps({'text': locked_text()}).encode()
    arch = targz({'a.txt': esc})
    tarp = io.BytesIO()
    with tarfile.open(fileobj=tarp, mode='w') as t:
        info = tarfile.TarInfo('a.txt')
        info.size = len(esc)
        t.addfile(info, io.BytesIO(esc))
    for i, raw in enumerate([tarp.getvalue(), arch, b'{"id": "d1"}\n{broken\n']):
        bad, _ = dev_entry(e, [], ext='.jsonl' if i == 2 else '.json', raw=raw)
        assert dev_launch(e, bad, bad['weights_sha256'], '9' * 63 + str(i)), i
    good, _ = dev_entry(e, [], ext='.jsonl', raw=b'{"id": "d1"}\n\n{"id": "d2"}\n')
    assert dev_launch(e, good, good['weights_sha256'], '9' * 63 + '5') is None
    hit, _ = dev_entry(e, [], ext='.jsonl', raw=b'{"id": "d1"}\n{"id": "u07"}\n')
    assert dev_launch(e, hit, hit['weights_sha256'], '9' * 63 + '6')
    # a file found through '..' is outside its root: the read refuses even where the entry was not checked at load
    inner = e.folder / 'inner'
    inner.mkdir(exist_ok=True)
    assert launcher.dev_file(path.name, [e.folder]) is not None
    assert launcher.dev_file('../' + path.name, [inner]) is None


@proof(launcher, 'locked_problem', none)
def a_malformed_development_adapter_entry_refuses_the_config(e):
    clean = [{'id': 'd1', 'text': 'an ordinary sentence'}]
    spec = locked_package(e, prompts('d1'), '6' * 64)
    entry, _ = dev_entry(e, clean)
    assert launcher.locked_problem(e.ctx, spec, cfg_with(e, dev_adapters=[entry])) is None
    bads = [{k: v for k, v in entry.items() if k != key} for key in entry]
    bads += [dict(entry, weights_sha256='xyz'), dict(entry, config_sha256=entry['weights_sha256']), dict(entry, trained_on=[]),
             dict(entry, trained_on_sha256={}), dict(entry, decision='1559'), dict(entry, note=''), dict(entry, extra=1),
             dict(entry, trained_on=entry['trained_on'] * 2)]
    name = entry['trained_on'][0]
    for odd in (str(e.folder / name), '/' + name, 'C:\\' + name, '../' + name, 'a/../' + name, name + '.txt', 'x.safetensors'):
        bads.append(dict(entry, trained_on=[odd], trained_on_sha256={odd: entry['trained_on_sha256'][name]}))
    for bad in bads:
        assert launcher.locked_problem(e.ctx, spec, cfg_with(e, dev_adapters=[bad])), bad
    assert launcher.locked_problem(e.ctx, spec, cfg_with(e, dev_adapters='no'))
    assert launcher.locked_problem(e.ctx, spec, cfg_with(e, dev_adapters=[entry, entry]))


@proof(launcher, 'locked_problem', none)
def a_door_store_file_must_be_a_pinned_adapter(e):
    spec = locked_package(e, prompts('d1'), '9' * 64)
    record = e.ctx.dir / 'packages' / ('9' * 64 + '.json')
    got = json.loads(record.read_text())
    pinned = sorted(launcher.Rules(launcher.LOCKED_CONFIG).pinned)[0]
    got['uploads']['store/' + pinned] = 'x'
    record.write_text(json.dumps(got))
    assert launcher.locked_problem(e.ctx, spec) is None
    got['uploads']['store/' + 'e' * 64] = 'x'
    record.write_text(json.dumps(got))
    assert launcher.locked_problem(e.ctx, spec)


@proof(launcher, 'locked_problem', none)
def the_command_and_env_are_read_in_id_positions(e):
    plain = e.spec(command=['python3', '-u', 'tools/x.py', '--items', 'dev-0001', 'dev-0002', '--out', 't03'])
    assert launcher.locked_problem(e.ctx, plain) is None                          # --out is no id flag
    for command in (['run', '--items', 't03'], ['run', '--items=u12,d1'], ['run', '--doc', 'u30'],
                    ['run', '--ids', 'd1', 't04']):
        assert launcher.locked_problem(e.ctx, e.spec(command=command)), command
    assert launcher.locked_problem(e.ctx, e.spec(env={'SHIMMER_ITEMS': 't05,t06'}))
    assert launcher.locked_problem(e.ctx, e.spec(env={'SHIMMER_NOTE': 't05'})) is None
    assert launcher.locked_problem(e.ctx, e.spec(env={'SHIMMER_NOTE': locked_text()}))


@proof(launcher, 'locked_problem', none)
def a_volume_package_is_read_by_its_listed_names(e):
    def volume(sha, names, raw=None):
        record = e.ctx.dir / 'packages' / (sha + '.json')
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(raw or json.dumps(dict(volume='v', data_center='d', list=json.dumps(
            {'files': {n: {} for n in names}}))))
        return e.spec(workload_sha256=sha, network_volume={'volumeId': 'v', 'path': '/w'}, data_center='EU-RO-1',
                      items_expected=1)
    assert launcher.locked_problem(e.ctx, volume('1' * 63 + '0', ['input/prompts.json', 'code/a.py'])) is None
    bad = volume('1' * 63 + '1', ['input/prompts.json', 'input/u12.json'])
    assert launcher.locked_problem(e.ctx, bad)
    assert launcher.locked_problem(e.ctx, volume('1' * 63 + '2', [], raw='{')), 'an unreadable record refuses'
    e.ctx.locked_config = cfg_with(e, allowed_looks=[known_decision()])
    assert launcher.locked_problem(e.ctx, dict(bad, reads_locked=known_decision())) is None


@proof(launcher, 'locked_problem', none)
def a_launch_without_door_or_volume_carries_nothing(e):
    spec = locked_package(e, prompts('t03'), '2' * 63 + '0')
    plain = dict(spec, door=False)                    # a record with a locked package exists, but nothing is sent
    assert launcher.locked_problem(e.ctx, plain) is None
    assert launcher.locked_problem(e.ctx, dict(plain, command=['run', '--items', 't03']))     # only its command counts


@proof(launcher, 'locked_problem', lambda *a, **k: 'switched off: refuses everything')
def reads_locked_lets_a_look_through_and_is_logged(e):
    look, other = two_decisions()
    e.ctx.locked_config = cfg_with(e, allowed_looks=[look])
    assert e.launch(reads_locked=look) == core.OK
    assert core.view(e.ctx)['run-one']['intent']['reads_locked'] == look
    assert launcher.check_spec(e.spec(reads_locked='yes')) and launcher.check_spec(e.spec(reads_locked='D-12x'))
    assert launcher.locked_problem(e.ctx, e.spec(reads_locked='D-99999999'))      # not a decision on record
    assert launcher.locked_problem(e.ctx, dict(locked_package(e, prompts('t03'), '3' * 64), reads_locked=look)) is None


@proof(launcher, 'locked_problem', none)
def reads_locked_takes_only_the_allowed_decisions(e):
    look, other = two_decisions()
    e.ctx.locked_config = cfg_with(e, allowed_looks=[look])
    spec = locked_package(e, prompts('t03'), '4' * 64)
    assert 'allowed_looks' in (launcher.locked_problem(e.ctx, dict(spec, reads_locked=other)) or '')   # exists, not allowed
    assert launcher.locked_problem(e.ctx, dict(spec, reads_locked=look)) is None
    e.ctx.locked_config = cfg_with(e, allowed_looks=['D-99999999'])                  # allowed, but no entry line
    assert launcher.locked_problem(e.ctx, dict(spec, reads_locked='D-99999999'))
    e.ctx.locked_config = cfg_with(e, allowed_looks='D-1')                           # a bad list refuses too
    assert launcher.locked_problem(e.ctx, dict(spec, reads_locked=look))


@proof(launcher, 'locked_problem', none)
def an_edited_documents_file_refuses_every_launch(e):
    src = core.ROOT / 'benchmark' / 'baselines' / 'output_quality'
    for name in ('documents.json', 'documents_2.json', 'documents_3.json'):
        key = 'benchmark/baselines/output_quality/' + name
        copy = e.folder / name
        copy.write_bytes((src / name).read_bytes().replace(b'\r\n', b'\n'))
        pins = dict(json.loads(launcher.LOCKED_CONFIG.read_text())['text_sha256'])
        cfg = cfg_with(e, text_files=[str(copy)], text_sha256={str(copy): pins[key]})
        assert launcher.locked_problem(e.ctx, e.spec(), cfg) is None
        copy.write_bytes(copy.read_bytes().replace(b'the', b'tho', 1))             # one word edited
        assert launcher.locked_problem(e.ctx, e.spec(), cfg)
    assert launcher.locked_problem(e.ctx, e.spec()) is None                      # the shipped files match their pins


@proof(launcher, 'locked_problem', none)
def a_locked_text_split_into_short_strings_or_zipped_is_found(e):
    ws = locked_text().split()
    chunks = [' '.join(ws[i:i + 3]) for i in range(0, len(ws), 3)]
    assert locked(e, {'input/p.json': {'parts': chunks}}, '5' * 64)
    assert locked(e, {'input/p.json': {'rows': [{'t': c} for c in chunks]}}, '6' * 64)
    assert locked(e, {'input/p.json': {'parts': chunks[:3]}}, '7' * 64) is None
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('a/notes.txt', ' '.join(ws))
    assert locked(e, {'input/pack.zip': out.getvalue()}, '8' * 64)
    clean = io.BytesIO()
    with zipfile.ZipFile(clean, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('a/notes.txt', 'nothing locked in here at all')
    assert locked(e, {'input/pack.zip': clean.getvalue()}, '9' * 64) is None
    assert locked(e, {'input/doc.pdf': b'%PDF-1.4 \xff\xfe binary'}, 'a' * 64)       # a pdf is unreadable, not skipped


@proof(launcher, 'locked_problem', none)
def locked_text_before_an_empty_zip_end_record_is_refused(e):
    end = b'PK\x05\x06' + bytes(18)                    # an empty zip: the 22 byte end record
    text = locked_text().encode()
    assert zipfile.is_zipfile(io.BytesIO(text + end))
    assert locked(e, {'input/a.zip': text + end}, 'b' * 64)                      # leading data
    assert locked(e, {'input/a.zip': end}, 'c' * 64) is None                     # a plain empty zip is fine
    commented = io.BytesIO()
    with zipfile.ZipFile(commented, 'w') as z:
        z.writestr('a.txt', 'x')
        z.comment = b'hidden words'
    assert locked(e, {'input/a.zip': commented.getvalue()}, 'd' * 64)           # a comment


@proof(launcher, 'decision_known', yes)
def an_entry_line_with_an_offset_of_either_form_counts(e):
    saved = launcher.LOCKED_DECISIONS
    try:
        launcher.LOCKED_DECISIONS = e.folder / 'DECISIONS.md'
        launcher.LOCKED_DECISIONS.write_text(
            '- 2026-12-11 10:00 +0300 D-1463 (a): the second sources\n- 2026-12-11 10:05 +0300 D-1467 (b): x\n'
            '- 2026-12-13 10:00 +0300 D-1574 (c): the locked read\n- 2026-12-13 10:05 +0300 D-1575 (d): the look\n',
            encoding='utf-8')
        assert launcher.locked_problem(e.ctx, e.spec(reads_locked='D-1463')) is None     # the shipped config
        assert launcher.locked_problem(e.ctx, e.spec(reads_locked='D-1467')) is None
        assert launcher.locked_problem(e.ctx, e.spec(reads_locked='D-1574')) is None
        assert launcher.locked_problem(e.ctx, e.spec(reads_locked='D-1575')) is None
        e.ctx.locked_config = cfg_with(e, allowed_looks=['D-1463', 'D-1468'])
        assert launcher.locked_problem(e.ctx, e.spec(reads_locked='D-1468'))      # allowed, but no entry line
    finally:
        launcher.LOCKED_DECISIONS = saved


@proof(launcher, 'locked_problem', none)
def the_h_ids_and_the_third_documents_need_the_look_d_1575(e):
    saved = launcher.LOCKED_DECISIONS
    try:
        launcher.LOCKED_DECISIONS = e.folder / 'DECISIONS.md'
        launcher.LOCKED_DECISIONS.write_text('- 2026-12-13 10:05 +0300 D-1575 (d): the look\n', encoding='utf-8')
        docs = json.loads((core.ROOT / 'benchmark' / 'baselines' / 'output_quality' / 'documents_3.json').read_text(
            encoding='utf-8'))['documents']
        ws = docs[0]['text'].split()
        for i, members in enumerate([prompts('h001'), {'input/a.txt': ' '.join(ws[:30])}]):
            sha = '%064x' % (i + 900)
            assert locked(e, members, sha), 'refused without reads_locked'
            assert locked(e, members, sha, reads_locked='D-1575') is None
    finally:
        launcher.LOCKED_DECISIONS = saved


@proof(launcher, 'decision_known', yes)
def a_decision_counts_only_by_its_own_entry_line(e):
    saved = launcher.LOCKED_DECISIONS
    try:
        launcher.LOCKED_DECISIONS = e.folder / 'DECISIONS.md'
        launcher.LOCKED_DECISIONS.write_text('## D-12 (2026-12-01 10:00 +03:00): x\nSee D-77 and D-1234 here\n'
                                             '- 2026-12-02 11:30 +03:00 D-13 (a): y, also D-78\n', encoding='utf-8')
        assert launcher.decision_known('D-12') and launcher.decision_known('D-13')
        assert not launcher.decision_known('D-77') and not launcher.decision_known('D-1') and not launcher.decision_known('D-78')
    finally:
        launcher.LOCKED_DECISIONS = saved


@proof(launcher, 'locked_problem', none)
def a_locked_launch_is_refused_before_any_call_to_runpod(e):
    spec = locked_package(e, prompts('t03'), 'a' * 64)
    code, line = launcher.launch_one(e.ctx, e.client, spec)
    assert code == core.REFUSED and 'locked test item' in line and 't03' not in line
    assert e.fake.calls == []


# ---- the shipped limits -----------------------------------------------------------------------------------

@proof(core, 'starts_allowed', yes)
def as_shipped_every_launch_refuses(e):
    shipped = json.loads((core.ROOT / 'config' / 'runpod_limits.json').read_text(encoding='utf-8'))
    if shipped['hard_limit_usd'] > 0 or shipped['launches_enabled']:
        e.set(launches_enabled=False)   # the owner has set his limit since: the switch alone must still hold
    else:
        e.set(**shipped)
        assert any('owner has not set it' in x for x in launcher.local_problems(e.ctx, e.spec()))
    assert any('switched off' in x for x in launcher.local_problems(e.ctx, e.spec()))


def run(fn):
    with tempfile.TemporaryDirectory(prefix='rp_checks_') as folder:
        fn(Env(folder))


def main():
    socket.socket.connect = socket.create_connection = socket.getaddrinfo = blocked
    subprocess.run = subprocess.Popen = blocked
    core.Ctx._private = core.Ctx._real_alert = core.Ctx._real_task_xml = blocked
    bad = 0
    for fn, module, attr, off in PROOFS:
        line = 'pass; fails with the guard off'
        try:
            run(fn)
        except Exception as exc:  # noqa: BLE001
            line = 'FAILED as built: %s %s' % (type(exc).__name__, traceback.extract_tb(exc.__traceback__)[-1].lineno)
        else:
            real = module.__dict__[attr]
            setattr(module, attr, off)
            try:
                run(fn)
                line = 'BROKEN PROOF: passes with %s switched off' % attr
            except AssertionError:
                pass
            except Exception as exc:  # noqa: BLE001
                line = 'BROKEN PROOF: %s with %s switched off' % (type(exc).__name__, attr)
            finally:
                setattr(module, attr, real)
        bad += not line.startswith('pass;')
        print('%-62s %s' % (fn.__name__, line))
    print('%d proofs, %d bad' % (len(PROOFS), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    import rp_door_checks
    import rp_model_checks
    rp_model_checks.register(proof)
    rp_door_checks.register(sys.modules[__name__])
    sys.exit(main())
