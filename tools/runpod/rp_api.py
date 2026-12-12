"""The RunPod REST API v2, as these tools use it. v1 is gone ("deprecated and no longer available").

Read on 10 December 2026 (documentation pages only, nothing was called):
  https://docs.runpod.io/api-reference-v2/overview.md              base address, Bearer key
  https://docs.runpod.io/api-reference-v2/rate-limits.md           a POST that timed out may have succeeded: list first
  https://docs.runpod.io/api-reference-v2/pods/list-pods.md        GET /v2/pods, cursor pages
  https://docs.runpod.io/api-reference-v2/pods/get-a-pod.md        GET /v2/pods/{id}, cost is USD per hour
  https://docs.runpod.io/api-reference-v2/pods/create-a-pod.md     POST /v2/pods: 201 made, 202 queued
  https://docs.runpod.io/api-reference-v2/pods/terminate-a-pod.md  DELETE /v2/pods/{id}: 204
  https://docs.runpod.io/api-reference-v2/pods/list-queued-pods.md
  https://docs.runpod.io/api-reference-v2/network-volumes/list-network-volumes.md
  https://docs.runpod.io/api-reference-v2/global-volumes/list-global-volumes.md
  https://docs.runpod.io/api-reference-v2/serverless/list-serverless-endpoints.md
  https://docs.runpod.io/api-reference-v2/clusters/list-clusters.md
  https://docs.runpod.io/api-reference-v2/catalog/list-gpu-types.md
  https://docs.runpod.io/api-reference-v2/billing/get-pod-billing-history.md
  https://docs.runpod.io/api-reference-v2/billing/get-the-account-balance.md
  https://docs.runpod.io/api-reference-v2/account/get-your-account.md
  https://docs.runpod.io/api-reference-v2/account/get-account-limits.md   spendRate.current, USD per hour now

Anything but the documented answer raises Unreadable. A create is never repeated. No error text of RunPod's is
passed on: only the status number.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

import rp_core as core

BASE = 'https://api.runpod.io'
MAX_PAGES = 50
CALL_S = 20             # one call, body included
READS_S = 120           # after this long a client reads no more, so a pass ends inside its task's 4 minutes
MAX_BODY = 20 * 2 ** 20


class Unreadable(Exception):
    """RunPod's answer is not the documented one."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):     # the key is never sent on to another address
        return None


def starts_spend(method):
    """GET reads and DELETE ends; anything else may start something that bills."""
    return method not in ('GET', 'DELETE')


def require_switch(ctx):
    if not core.starts_allowed(core.limits(ctx)):
        raise core.Refused('starting is switched off (launches_enabled in config/runpod_limits.json)')


def out_of_time(method, seconds):
    """Reads stop after READS_S; ending a pod never does."""
    return method == 'GET' and seconds > READS_S


def _body(r, until):
    out = b''
    while True:
        piece = r.read1(65536)
        out += piece
        if not piece:
            return out
        if time.monotonic() > until or len(out) > MAX_BODY:
            raise Unreadable('an answer that does not end')


def refusal_text(raw):
    """RunPod's own short reason (detail, code, errors) in its refusal of a create, or ''."""
    try:
        got = json.loads(raw.decode('utf-8'))
        parts = [got.get('detail'), got.get('code')] + list(got.get('errors') or [])
    except (ValueError, AttributeError, TypeError):
        return ''
    return ' '.join('; '.join(p for p in parts if isinstance(p, str)).split())[:300]


def net_transport(ctx):
    """transport(method, path, query, body) -> (status, bytes, Retry-After seconds or None). The switch is read at
    every call that starts something, and asked for nothing else: ending must work whatever the limits file says."""
    key = core.load_key()
    opener = urllib.request.build_opener(_NoRedirect)
    began = time.monotonic()

    def call(method, path, query=None, body=None):
        if starts_spend(method):
            require_switch(ctx)
        if out_of_time(method, time.monotonic() - began):
            raise Unreadable('out of time for this pass')
        url = BASE + path + ('?' + urllib.parse.urlencode(query) if query else '')
        req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode())
        req.add_header('Authorization', 'Bearer ' + key)
        req.add_header('User-Agent', 'pod-tools/1')
        if body is not None:
            req.add_header('Content-Type', 'application/json')
        try:
            with opener.open(req, timeout=CALL_S) as r:
                return r.status, _body(r, time.monotonic() + CALL_S), None
        except urllib.error.HTTPError as exc:
            wait = exc.headers.get('Retry-After') if exc.headers else None
            why = b''
            if starts_spend(method):            # why RunPod refused a create; nothing else's error text is kept
                try:
                    why = exc.read(4000)
                except Exception:  # noqa: BLE001 - the status alone then
                    pass
            return exc.code, why, int(wait) if wait and wait.isdigit() else None
        except Unreadable:
            raise
        except Exception as exc:  # noqa: BLE001 - reduced to its class: no address, header or body goes out
            raise Unreadable('no answer (%s)' % type(exc).__name__) from None
    return call


def worth_repeating(status):
    return status in (429, 500, 502, 503, 504)


def readable_cost(value):
    """A pod's rate, or None: 0, absent or odd means the rate is not known (never that the pod is free)."""
    try:
        return core.number(value, 1e-9)
    except ValueError:
        return None


def says_ended(raw):
    try:
        return json.loads(raw.decode('utf-8')).get('status') == 'TERMINATED'
    except (ValueError, AttributeError):
        return False


class Client:
    def __init__(self, transport, sleep=time.sleep):
        self._once, self._sleep = transport, sleep

    def call(self, method, path, query, body):
        """(status, bytes). A READ is repeated once when it failed in passing; nothing else ever is."""
        try:
            status, raw, wait = self._once(method, path, query, body)
            if method != 'GET' or not worth_repeating(status):
                return status, raw
        except Unreadable:
            if method != 'GET':
                raise
            wait = None
        self._sleep(min(wait if wait is not None else 2, 20))
        return self._once(method, path, query, body)[:2]

    def _get(self, path, query=None):
        status, raw = self.call('GET', path, query or {}, None)
        if status != 200:
            raise Unreadable('status %s on %s' % (status, path.split('/')[2]))
        try:
            body = json.loads(raw.decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            raise Unreadable('an answer that is not JSON') from None
        if not isinstance(body, dict):
            raise Unreadable('an answer that is not a mapping')
        return body

    def _pages(self, path, key, fields, **query):
        """Every item of a cursor-paged listing; any missing part makes the WHOLE listing unreadable."""
        out, cursor, seen = [], None, set()
        for _ in range(MAX_PAGES):
            body = self._get(path, dict(query, **({'cursor': cursor} if cursor else {})))
            items, page = body.get(key), body.get('pagination')
            if not isinstance(items, list) or not isinstance(page, dict) \
                    or not isinstance(page.get('hasNextPage'), bool):
                raise Unreadable('a listing without its items or its page mark')
            for it in items:
                if not isinstance(it, dict) or not isinstance(it.get('id'), str) or not it['id'] \
                        or any(f not in it for f in fields):
                    raise Unreadable('a listed item without its fields')
            out += items
            if not page['hasNextPage']:
                return out
            cursor = page.get('nextCursor')
            if not isinstance(cursor, str) or not cursor or cursor in seen:
                raise Unreadable('a page mark that leads nowhere')
            seen.add(cursor)
        raise Unreadable('a listing that does not end')

    def pods(self):
        """Every pod. Only id, name and status are needed to watch one; an unreadable rate or date is left unknown."""
        out = self._pages('/v2/pods', 'pods', ('name', 'status'), includeClusterPods='true')
        for p in out:
            if not isinstance(p['name'], str) or not isinstance(p['status'], str):
                raise Unreadable('a pod whose name or status cannot be read')
            p['cost'] = readable_cost(p.get('cost'))
            p['createdAt'] = str(p.get('createdAt') or '')
        return out

    def pod_is_gone(self, pod_id):
        """True only when RunPod, asked for this one pod, answers 404 or that it is TERMINATED."""
        status, raw = self.call('GET', '/v2/pods/' + urllib.parse.quote(pod_id, safe=''), {}, None)
        return status == 404 or (status == 200 and says_ended(raw))

    def create(self, body):
        """(status, pod or None); one call, never repeated. An answer that cannot be read is (status, None)."""
        status, raw = self.call('POST', '/v2/pods', {}, body)
        try:
            pod = json.loads(raw.decode('utf-8'))
            if not isinstance(pod['id'], str) or not pod['id']:
                raise ValueError
            pod['cost'] = readable_cost(pod.get('cost'))
        except (ValueError, KeyError, TypeError, UnicodeDecodeError):
            pod = None
        self.refusal = refusal_text(raw) if pod is None else ''
        return status, pod

    def terminate(self, pod_id):
        return self.call('DELETE', '/v2/pods/' + urllib.parse.quote(pod_id, safe=''), {}, None)[0]

    def network_volumes(self):
        out = self._pages('/v2/network-volumes', 'networkVolumes', ('name', 'size'))
        if any(isinstance(v['size'], bool) or not isinstance(v['size'], (int, float)) for v in out):
            raise Unreadable('a volume whose size cannot be read')
        return out

    def leftovers(self):
        """{kind: ids} of every other billable thing (network volumes are judged apart)."""
        return {
            'global volume': [v['id'] for v in self._pages('/v2/global-volumes', 'globalVolumes', ())],
            'queued pod': [q['id'] for q in self._pages('/v2/queued-pods', 'queuedPods', ('status',))
                           if q['status'] == 'QUEUED'],
            'serverless endpoint': [e['id'] for e in self._pages('/v2/serverless', 'endpoints', ())],
            'cluster': [c['id'] for c in self._pages('/v2/clusters', 'clusters', ())]}

    def price(self, gpu):
        """The Secure Cloud price of one GPU of this type, USD per hour."""
        rows = self._get('/v2/catalog/gpus').get('gpus')
        for row in rows if isinstance(rows, list) else []:
            if isinstance(row, dict) and row.get('id') == gpu:
                try:
                    return core.number(row['price']['secure'], 1e-9)
                except (KeyError, TypeError, ValueError):
                    break
        raise Unreadable('no price for the GPU type')

    def stock(self):
        """{GPU id: USD per hour} of the Secure Cloud cards RunPod says a pod could get now."""
        rows = self._get('/v2/catalog/gpus', {'include': 'AVAILABILITY', 'product': 'POD', 'cloud': 'SECURE',
                                              'count': '1'}).get('gpus')
        if not isinstance(rows, list):
            raise Unreadable('a stock list that cannot be read')
        out = {}
        for row in rows:
            try:
                if row['availability'] in ('LOW', 'MEDIUM', 'HIGH'):
                    out[row['id']] = core.number(row['price']['secure'], 1e-9)
            except (KeyError, TypeError, ValueError):
                pass                # a card whose stock or price is not given is not in stock
        return out

    def billed(self, pod_id, since):
        body = self._get('/v2/billing/pods', {'podId': pod_id})
        try:
            return core.number(body['metadata']['totals']['totalAmount'])
        except (KeyError, TypeError, ValueError):
            raise Unreadable('a bill whose total cannot be read') from None

    def account_id(self):
        got = self._get('/v2/account').get('id')
        if not isinstance(got, str) or not got:
            raise Unreadable('an account without an id')
        return got

    def spend_rate(self):
        """What the whole account spends now, USD per hour, storage included."""
        try:
            return core.number(self._get('/v2/account/limits')['spendRate']['current'])
        except (KeyError, TypeError, ValueError):
            raise Unreadable('a spend rate that cannot be read') from None

    def balance(self):
        """The credit left in USD, or None for an account that is invoiced instead."""
        body = self._get('/v2/billing/balance')
        if body.get('billingMode') == 'POSTPAID':
            return None
        try:
            return core.number(body['balanceAmount'], -1e9)
        except (KeyError, TypeError, ValueError):
            raise Unreadable('a balance that cannot be read') from None


def real_client(ctx):
    return Client(net_transport(ctx), ctx.sleep)
