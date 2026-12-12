"""The one-time door of a pod that has no volume: code in, results out, over RunPod's HTTPS proxy (port 8080).

rp_launch.py starts it on the pod; rp_door.py on the laptop is the only caller. The proxy's address can be reached by
anyone who knows the pod's id, so every call must bring this launch's token; the pod holds only the token's SHA-256,
and without the token every call gets the same empty 404.

    PUT /in/NAME?start=N   one piece. list.json first, whose SHA-256 is the launch's workload; then pod_entry.py,
                           package.tar and store/SHA-256, each of the size and SHA-256 that list names. A file that is
                           whole is never taken again; one that does not match is thrown away.
    GET /state             waiting, running or ended; what has arrived
    GET /out               name, size and SHA-256 of every file in this launch's results folder, and of nothing else
    GET /out/NAME?start=N  one piece of one of those
    POST /done             the laptop has everything: the pod may end

When all has arrived pod_entry.py is started, once, on what the launch itself named; nothing that comes through the
door can name a command. The door closes, and the pod with it, when the work is over and the laptop has everything, or
UPLOAD_WAIT_S from the start if the upload is not complete; else the pod's own time limits end it. Standard library only.
"""
import hashlib
import hmac
import json
import os
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

PORT = 8080
PIECE = 4 * 2 ** 20         # the proxy ends a call after about 100 seconds
UPLOAD_WAIT_S = 900
RESULT_WAIT_S = 600         # the work's own deadline is this much earlier than the pod's
ROOT = Path('/tmp/shimmer_volume')
HEX = re.compile('[0-9a-f]{64}')


def sha_of(path):
    digest = hashlib.sha256()
    with open(str(path), 'rb') as f:
        for piece in iter(lambda: f.read(2 ** 20), b''):
            digest.update(piece)
    return digest.hexdigest()


class Door:
    def __init__(self, root, launch_id, workload, command, token_sha, start):
        self.out = root / 'jobs' / launch_id / 'out'
        self.box, self.store = root / 'packages' / workload, root / 'light' / 'frozen'
        self.parts = root / 'parts'
        for folder in (self.box, self.store, self.parts):
            folder.mkdir(parents=True, exist_ok=True)
        self.workload, self.token_sha, self._start = workload, token_sha, start
        self.argv = [str(self.box / 'pod_entry.py'), str(root), launch_id, workload, *command]
        self.lock, self.child, self.done, self.hashes = threading.Lock(), None, False, {}

    # ---- who may ask --------------------------------------------------------------------------------------

    def known(self, token):
        return hmac.compare_digest(hashlib.sha256((token or '').encode('utf-8', 'replace')).hexdigest().encode(),
                                   self.token_sha.encode())

    def answer(self, method, path, token, body):
        """(status, bytes). body: a callable, asked only once the token is known."""
        if not self.known(token):
            return 404, b''
        url = urlsplit(path)
        name = unquote(url.path)
        try:
            start = int(parse_qs(url.query).get('start', ['0'])[0])
        except ValueError:
            return 400, b''
        if method == 'PUT' and name.startswith('/in/'):
            return self.put(name[4:], start, body())
        if method == 'POST' and name == '/done':
            self.done = self.stage() == 'ended'
            return 200, b'{}'
        if method == 'GET' and name == '/state':
            return 200, json.dumps(self.state()).encode()
        if method == 'GET' and name == '/out':
            return 200, json.dumps(self.listing()).encode()
        if method == 'GET' and name.startswith('/out/'):
            return self.piece(name[5:], start)
        return 404, b''

    # ---- in -----------------------------------------------------------------------------------------------

    def expected(self):
        """{name: (place, size or None, SHA-256)} of what may come in now."""
        first = {'list.json': (self.box / 'list.json', None, self.workload)}
        if not (self.box / 'list.json').exists():
            return first
        got = json.loads((self.box / 'list.json').read_text(encoding='utf-8'))
        more = {'pod_entry.py': (self.box / 'pod_entry.py', got['entry_size'], got['entry_sha256']),
                'package.tar': (self.box / 'package.tar', got['package_size'], got['package_sha256'])}
        for sha, size in got['store'].items():
            if HEX.fullmatch(sha):
                more['store/' + sha] = (self.store / sha, size, sha)
        return dict(first, **more)

    def part(self, name):
        return self.parts / name.replace('/', '_')

    def put(self, name, start, data):
        with self.lock:
            place, size, sha = self.expected().get(name, (None, None, None))
            if place is None:
                return 404, b''
            if arrived(place):
                return 409, b'{"whole": true}'
            part = self.part(name)
            size = len(data) if size is None else size
            have = part.stat().st_size if part.exists() else 0
            if start != have:
                return 409, json.dumps({'have': have}).encode()
            with open(str(part), 'ab') as f:
                f.write(data)
            have += len(data)
            if have < size:
                return 200, json.dumps({'have': have}).encode()
            if not matches(part, size, sha):
                part.unlink()
                return 400, b''
            os.replace(str(part), str(place))
            if self.child is None and all(p.exists() for p, _, _ in self.expected().values()):
                self.child = self._start([sys.executable, '-u', *self.argv])
            return 200, json.dumps({'have': have}).encode()

    # ---- out ----------------------------------------------------------------------------------------------

    def stage(self):
        return 'waiting' if self.child is None else 'running' if self.child.poll() is None else 'ended'

    def state(self):
        wanted = self.expected()
        return {'stage': self.stage(), 'whole': [n for n, w in wanted.items() if w[0].exists()],
                'part': {n: self.part(n).stat().st_size for n in wanted if self.part(n).exists()}}

    def files(self):
        """{name: path}: the plain files of the results folder; never a link, never a place outside it."""
        out, home = {}, self.out.resolve()
        for path in sorted(self.out.rglob('*')) if self.out.is_dir() else ():
            if not path.is_symlink() and path.is_file() and home in path.resolve().parents:
                out[path.relative_to(self.out).as_posix()] = path
        return out

    def listing(self):
        out = {}
        for name, path in self.files().items():
            try:
                stat = path.stat()
                mark = (name, stat.st_size, stat.st_mtime_ns)
                if mark not in self.hashes:
                    self.hashes[mark] = sha_of(path)
                out[name] = {'size': stat.st_size, 'sha256': self.hashes[mark]}
            except OSError:
                pass
        return out

    def piece(self, name, start):
        path = self.files().get(name)       # a name is only ever looked up, never made into a path
        if path is None or start < 0:
            return 404, b''
        with open(str(path), 'rb') as f:
            f.seek(start)
            return 200, f.read(PIECE)


def arrived(place):
    return place.exists()


def matches(part, size, sha):
    return part.stat().st_size == size and sha_of(part) == sha


def child_env(environ):
    """pod_entry.py's environment: its deadline earlier, so that the results can still be fetched."""
    end = datetime.strptime(environ['SHIMMER_DEADLINE_UTC'], '%Y-%m-%dT%H:%M:%SZ') - timedelta(seconds=RESULT_WAIT_S)
    return dict({k: v for k, v in environ.items() if k != 'SHIMMER_DOOR_SHA256'},
                SHIMMER_DEADLINE_UTC=end.strftime('%Y-%m-%dT%H:%M:%SZ'))


def may_close(door, now, began, ended):
    """The pod has nothing more to do."""
    if ended is not None:
        return door.done
    return door.child is None and now - began > UPLOAD_WAIT_S


def handler(door):
    class Handler(BaseHTTPRequestHandler):
        timeout = 60

        def reply(self):
            status, data = 404, b''
            try:
                size = int(self.headers.get('Content-Length') or 0)
                if 0 <= size <= PIECE:
                    status, data = door.answer(self.command, self.path, self.headers.get('X-Door'),
                                               lambda: self.rfile.read(size))
            except Exception:  # noqa: BLE001 - one bad call never ends the door
                pass
            self.send_response_only(status)
            self.send_header('Content-Type', 'application/octet-stream')
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(data)
        do_GET = do_PUT = do_POST = reply

        def log_message(self, *a):
            pass
    return Handler


def main(argv, environ=os.environ):
    door = Door(ROOT, argv[0], argv[1], argv[2:], environ['SHIMMER_DOOR_SHA256'],
                lambda command: subprocess.Popen(command, env=child_env(environ), stdin=subprocess.DEVNULL))
    server = ThreadingHTTPServer(('0.0.0.0', PORT), handler(door))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    began, ended = time.monotonic(), None
    while not may_close(door, time.monotonic(), began, ended):
        time.sleep(2)
        if ended is None and door.stage() == 'ended':
            ended = time.monotonic()
    time.sleep(3)           # the last answer goes out
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
