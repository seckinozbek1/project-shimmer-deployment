"""Files on one RunPod network volume, through its S3 API: put and get, nothing else (nothing is listed or deleted).

Read on 10 December 2026 (documentation only, nothing was called): https://docs.runpod.io/storage/s3-api.md
  https://s3api-<data center, small letters>.runpod.io/<volume id>/<path>; the region is the data center's name;
  AWS-style signatures, refused when the clock is over an hour out; one put is under 500 MB; a 502 may pass by
  itself; what the API calls <path> a pod sees under the place the volume is mounted. The API itself costs nothing.

The S3 key is its own pair (not the pod key), read by name from the operator's config outside the repository. No
value is printed, and an error names a status or a class only.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import urllib.error
import urllib.request

import rp_api as api
import rp_core as core

CENTERS = ('EU-CZ-1', 'EU-RO-1', 'EUR-IS-1', 'EUR-NO-1', 'US-CA-2', 'US-GA-2', 'US-IL-1', 'US-KS-2', 'US-MD-1',
           'US-MO-1', 'US-MO-2', 'US-NC-1', 'US-NC-2', 'US-NE-1', 'US-WA-1')
KEYS = ('RUNPOD_S3_ACCESS_KEY', 'RUNPOD_S3_SECRET_KEY')
TIMEOUT_S = 60
MAX_PUT = 400 * 2 ** 20
TRIES = 5               # RunPod's page suggests up to ten for a 502


class Cut(api.Unreadable):
    """An answer that broke off in the middle."""


class Missing(api.Unreadable):
    """RunPod says there is no such file."""


def sign(keys, region, method, path, headers, payload_sha, when):
    """The Authorization header (AWS Signature Version 4, service s3). headers: small-letter names, host included."""
    names = ';'.join(sorted(headers))
    request = '\n'.join([method, path, ''] + ['%s:%s' % (k, headers[k]) for k in sorted(headers)] +
                        ['', names, payload_sha])
    scope = '%s/%s/s3/aws4_request' % (when[:8], region)
    text = '\n'.join(['AWS4-HMAC-SHA256', when, scope, hashlib.sha256(request.encode()).hexdigest()])
    key = ('AWS4' + keys[1]).encode()
    for part in (when[:8], region, 's3', 'aws4_request'):
        key = hmac.new(key, part.encode(), hashlib.sha256).digest()
    return 'AWS4-HMAC-SHA256 Credential=%s/%s,SignedHeaders=%s,Signature=%s' % (
        keys[0], scope, names, hmac.new(key, text.encode(), hashlib.sha256).hexdigest())


def says_missing(status):
    return status == 404


class Client:
    def __init__(self, volume, center, keys, ctx, opener=None):
        self.volume, self.center, self._keys, self._ctx = volume, center, keys, ctx
        self._opener = opener or urllib.request.build_opener(api._NoRedirect)

    def _once(self, method, path, body):
        host = 's3api-%s.runpod.io' % self.center.lower()
        path = '/%s/%s' % (self.volume, path)
        sha, when = hashlib.sha256(body).hexdigest(), self._ctx.now().strftime('%Y%m%dT%H%M%SZ')
        headers = {'host': host, 'x-amz-content-sha256': sha, 'x-amz-date': when}
        auth = sign(self._keys, self.center, method, path, headers, sha, when)
        req = urllib.request.Request('https://' + host + path, method=method, data=body if method == 'PUT' else None)
        for k, v in dict(headers, Authorization=auth, **{'User-Agent': 'pod-tools/1',
                                                         'Content-Type': 'application/octet-stream'}).items():
            req.add_header(k, v)
        return self._opener.open(req, timeout=TIMEOUT_S)

    def _open(self, method, path, body=b''):
        """The open answer. Both calls can be repeated safely; each is, when it failed in passing."""
        for n in range(TRIES):
            last = n == TRIES - 1
            try:
                return self._once(method, path, body)
            except urllib.error.HTTPError as exc:
                if says_missing(exc.code):
                    raise Missing('no such file on the volume') from None
                if last or not api.worth_repeating(exc.code):
                    raise api.Unreadable('status %d from the volume' % exc.code) from None
            except Exception as exc:  # noqa: BLE001 - reduced to its class
                if last:
                    raise api.Unreadable('no answer from the volume (%s)' % type(exc).__name__) from None
            self._ctx.sleep(5 * (n + 1))

    def put(self, path, data):
        if len(data) > MAX_PUT:
            raise core.Refused('a file too large for one upload')
        with self._open('PUT', path, data) as r:
            if r.status != 200:
                raise api.Unreadable('status %d from the volume' % r.status)

    def _pieces(self, path):
        with self._open('GET', path) as r:
            if r.status != 200:
                raise api.Unreadable('status %d from the volume' % r.status)
            while True:
                try:
                    piece = r.read1(2 ** 20)
                except Exception as exc:  # noqa: BLE001
                    raise Cut('an answer cut short (%s)' % type(exc).__name__) from None
                if not piece:
                    return
                yield piece

    @staticmethod
    def _again(fn):
        """A download that broke off is made again from its start, twice."""
        for _ in range(2):
            try:
                return fn()
            except Cut:
                pass
        return fn()

    def get(self, path, most):
        return self._again(lambda: self._get(path, most))

    def get_file(self, path, to, most):
        """Download to a file; it has its name only once it is whole."""
        self._again(lambda: self._get_file(path, to, most))

    def _get(self, path, most):
        out = b''
        for piece in self._pieces(path):
            out += piece
            if len(out) > most:
                raise api.Unreadable('a file larger than expected')
        return out

    def _get_file(self, path, to, most):
        to.parent.mkdir(parents=True, exist_ok=True)
        part, size = to.with_name(to.name + '.part'), 0
        with open(part, 'wb') as f:
            for piece in self._pieces(path):
                size += len(piece)
                if size > most:
                    raise api.Unreadable('a file larger than expected')
                f.write(piece)
        os.replace(part, to)


def real_client(ctx, volume, center):
    return Client(volume, center, tuple(core.load_key(names=(name,)) for name in KEYS), ctx)
