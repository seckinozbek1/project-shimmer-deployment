#!/usr/bin/env python3
"""The laptop's side of a pod without a volume (pod_door.py is the pod's). One command sends the package and collects
the results until the run is over; it can be stopped and started again at any time, and a lost connection or a laptop
asleep only makes it try again.

    py -3.12 -X utf8 tools/runpod/rp_door.py LAUNCH_ID [--execute]

Exit 0 only when RESULT.json and every file it names are here, whole, and the run ended well. A launch whose results
were not fetched before its pod was gone has failed.

The token: 256 random bits made by rp_launch.py for one launch. It is kept in one file under this Windows user's
local application data (outside the repository and every backup) until the results are here, and sent only in a header
to this launch's own pod. The pod's environment holds its SHA-256 only, as SHIMMER_DOOR_SHA256, set by the launch
itself; a spec may not name it. It opens nothing but that pod's door.

One door per launch (D-1472): a door holds an OS lock on LAUNCH_ID.running beside the token for as long as it runs;
the lock goes with its process, so a restart leaves none behind. A second door of the same launch waits until the
first has ended, then finds the results here. A door that returns leaves LAUNCH_ID.ended (its exit code and line).
The watchman (rp_reaper.py, every five minutes) starts a door again, detached and without a window, for every open
door launch whose pod was made, whose results are not here, whose token is here, that is inside its deadline, has no
door running and no door that ended (resume): a laptop restart then loses at most one watchman period of the pod's
time. The pod holds its finished results until the door says done or its own deadline (pod_door.may_close).
Only a launch whose token was made with LAUNCH_ID.locks beside it (by this code) is resumed: older doors hold no lock.
A door refused for good (Refused, Unreadable, a record it cannot use) leaves LAUNCH_ID.ended with the reason and one
ALERT.md line; one that failed for a passing cause (OSError, the ledger) is started again, door_tries times in all
(config/runpod_limits.json), then ends the same way.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_door  # noqa: E402
import rp_api as api  # noqa: E402
import rp_core as core  # noqa: E402
import rp_work as work  # noqa: E402

ENV_NAME = 'SHIMMER_DOOR_SHA256'
POLL_S = 30
CALL_S = 90             # one call; the proxy itself ends one at about 100 seconds
MAX_LISTING = 5 * 2 ** 20
BOOT = ("import sys,zlib,base64;s=sys.argv.pop(1);exec(compile(zlib.decompress(base64.b64decode(s)),"
        "'pod_door','exec'))")
RESUME_AFTER_S = 120    # a launch's own door has this long after the pod is made before the watchman starts one
DOOR_TRIES = 3          # door_tries when config/runpod_limits.json cannot be read
DETACHED, NEW_GROUP, BREAKAWAY = 0x00000008, 0x00000200, 0x01000000


# ---- the token --------------------------------------------------------------------------------------------

def door_dir(ctx):
    return Path(getattr(ctx, 'doors', None) or Path(os.environ.get('LOCALAPPDATA') or Path.home()) / 'shimmer_runpod')


def token_file(ctx, launch_id):
    return door_dir(ctx) / (launch_id + '.door')


def new_token(ctx, launch_id):
    """Make this launch's token and keep it; returns only its SHA-256. One that exists is never replaced."""
    token, path = secrets.token_urlsafe(32), token_file(ctx, launch_id)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'x', encoding='utf-8') as f:
            f.write(token)
        mark_file(ctx, launch_id).write_text('a launch whose doors hold the lock\n', encoding='utf-8')
    except OSError as exc:
        raise core.Refused('the door\'s token could not be kept (%s)' % type(exc).__name__) from None
    return hashlib.sha256(token.encode()).hexdigest()


# ---- the package ------------------------------------------------------------------------------------------

def door_bytes():
    return (core.HERE / 'pod_door.py').read_bytes().replace(b'\r\n', b'\n')


def make_package(ctx, folder, listing, package, store):
    """Lay out what goes through the door; returns the workload's SHA-256. `listing` and `package` are rp_work.pack's;
    `store` is {SHA-256: file} of what is too large for it. The list names every byte that may come in."""
    entry = work.entry_bytes()
    files = {sha: Path(p).resolve() for sha, p in store.items()}
    for sha, path in files.items():
        if not work.allowed_source(path.as_posix()) or pod_door.sha_of(path) != sha:
            raise core.Refused('a file that may not be sent, or is not the one named')
    listing = json.dumps(dict(json.loads(listing), entry_size=len(entry), door_sha256=work.sha(door_bytes()),
                              package_size=len(package), package_sha256=work.sha(package),
                              store={s: p.stat().st_size for s, p in files.items()}), sort_keys=True, indent=1).encode()
    folder, name = Path(folder).resolve(), work.sha(listing)
    folder.mkdir(parents=True, exist_ok=True)
    uploads = {}
    for n, data in (('list.json', listing), ('pod_entry.py', entry), ('package.tar', package)):
        (folder / n).write_bytes(data)
        uploads[n] = str(folder / n)
    uploads.update({'store/' + s: str(p) for s, p in files.items()})
    record = ctx.dir / 'packages' / (name + '.json')
    record.parent.mkdir(parents=True, exist_ok=True)
    core.replace_file(record, json.dumps(dict(door=True, list=listing.decode('utf-8'), uploads=uploads)))
    return name


def packed(ctx, workload):
    return json.loads((ctx.dir / 'packages' / (workload + '.json')).read_text(encoding='utf-8'))


def package_problem(ctx, spec):
    """Why the package a door launch names is not ready here, or None."""
    if spec.get('door') is not True:
        return None
    try:
        got = packed(ctx, spec['workload_sha256'])
        listing = json.loads(got['list'])
        if got['door'] is not True or work.sha(got['list'].encode('utf-8')) != spec['workload_sha256']:
            return 'this workload was not packed for the door'
        if listing['entry_sha256'] != work.sha(work.entry_bytes()) or listing['door_sha256'] != work.sha(door_bytes()):
            return 'pod_entry.py or pod_door.py has changed since the workload was packed'
        there = all(Path(p).is_file() for p in got['uploads'].values())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return 'this workload was never packed (rp_model.py pack)'
    return None if there else 'a file of the package is no longer here'


def pod_command(spec):
    """The whole command of a door pod: the door itself, then what the launch runs."""
    return ['python3', '-u', '-c', BOOT, base64.b64encode(zlib.compress(door_bytes(), 9)).decode(), spec['launch_id'],
            spec['workload_sha256'], *spec['command']]


# ---- calls ------------------------------------------------------------------------------------------------

class Client:
    def __init__(self, pod_id, token, opener=None):
        if not re.fullmatch('[a-z0-9]{4,40}', pod_id):
            raise core.Refused('a pod id that cannot be part of an address')
        self.base, self._token = 'https://%s-%d.proxy.runpod.net' % (pod_id, pod_door.PORT), token
        self._opener = opener or urllib.request.build_opener(api._NoRedirect)      # the token is never sent on

    def call(self, method, path, body=None):
        """(status, bytes) of an answer of the door's; Unreadable for anything that did not come through."""
        req = urllib.request.Request(self.base + path, method=method, data=body)
        for k, v in (('X-Door', self._token), ('User-Agent', 'pod-tools/1'), ('Content-Type', 'application/octet-stream')):
            req.add_header(k, v)
        try:
            with self._opener.open(req, timeout=CALL_S) as r:
                data = r.read(pod_door.PIECE + MAX_LISTING)
                if r.status != 200:
                    raise api.Unreadable('status %d from the door' % r.status)
                return 200, data
        except urllib.error.HTTPError as exc:
            if exc.code in (400, 409):
                return exc.code, exc.read(1000)
            raise api.Unreadable('status %d from the door' % exc.code) from None
        except api.Unreadable:
            raise
        except Exception as exc:  # noqa: BLE001 - reduced to its class
            raise api.Unreadable('no answer from the door (%s)' % type(exc).__name__) from None

    def read(self, path):
        try:
            got = json.loads(self.call('GET', path)[1].decode('utf-8'))
        except ValueError:
            raise api.Unreadable('an answer that is not the door\'s') from None
        if not isinstance(got, dict):
            raise api.Unreadable('an answer that is not the door\'s')
        return got


# ---- in ---------------------------------------------------------------------------------------------------

def send(client, uploads):
    """Whatever has not arrived yet, from where it stopped. list.json goes first."""
    state = client.read('/state')
    if state.get('stage') != 'waiting':
        return
    for name in sorted(uploads, key=lambda n: n != 'list.json'):
        if name not in state['whole']:
            send_file(client, name, Path(uploads[name]), state['part'].get(name, 0))


def send_file(client, name, path, at):
    size = path.stat().st_size
    with open(path, 'rb') as f:
        while at < size:
            f.seek(at)
            status, raw = client.call('PUT', '/in/%s?start=%d' % (name, at), f.read(pod_door.PIECE))
            try:
                got = json.loads(raw.decode('utf-8')) if raw else {}
            except ValueError:
                raise api.Unreadable('an answer that is not the door\'s') from None
            if status == 400:
                raise core.Refused('the pod refused a file of the package: it does not match its hash')
            if got.get('whole'):
                return
            if type(got.get('have')) is not int or not 0 <= got['have'] <= size:
                raise api.Unreadable('an answer that is not the door\'s')
            at = got['have']


# ---- out --------------------------------------------------------------------------------------------------

def good_copy(part, want):
    return work.whole(part, want)


def get_file(client, name, want, to):
    """One file, whole or not at all; a download that broke off goes on where it stopped."""
    if work.whole(to, want):
        return True
    to.parent.mkdir(parents=True, exist_ok=True)
    part = to.with_name(to.name + '.part')
    part.touch()
    while part.stat().st_size < want['size']:
        data = client.call('GET', '/out/%s?start=%d' % (urllib.parse.quote(name), part.stat().st_size))[1]
        if not data:
            break
        with open(part, 'ab') as f:
            f.write(data)
    if good_copy(part, want):
        os.replace(part, to)
        return True
    part.unlink()           # it changed while it was read, or is not what the pod wrote
    return False


def collect(ctx, client, launch_id):
    """Fetch what the results folder holds now. True once RESULT.json and all it names are here."""
    here, files = work.home(ctx, launch_id), client.read('/out')
    try:
        named = work.listed_files({'files': {n: f for n, f in files.items() if n not in ('RESULT.json', 'RESULT.json.part')}})
        result = files.get('RESULT.json')
        if result is not None and (type(result['size']) is not int or not 0 < result['size'] <= work.MAX_RESULT):
            raise ValueError
        short = work.disk_problem(ctx, sum(f['size'] for f in named.values()))
    except (ValueError, KeyError, TypeError, AttributeError):
        raise api.Unreadable('a results list that cannot be used') from None
    if short:
        raise api.Unreadable(short)
    for name, want in named.items():
        get_file(client, name, want, here / name)
    waiting = here / 'RESULT.json.fetched'
    if result is None or not get_file(client, 'RESULT.json', result, waiting):
        return False
    try:
        final = work.listed_files(json.loads(waiting.read_bytes()))
    except (ValueError, KeyError, TypeError, AttributeError):
        raise core.Refused('RESULT.json cannot be used') from None
    if not all(work.whole(here / n, f) for n, f in final.items()):
        return False
    os.replace(waiting, here / 'RESULT.json')
    return True


def follow(ctx, make_client, launch_id, say=print):
    """Send, then collect until the run is over. (exit code, line)."""
    def entry():
        return core.view(ctx).get(launch_id)
    first = entry()
    if first is None or first['intent'].get('door') is not True:
        return core.REFUSED, 'refused: no launch of this id that uses the door'
    if work.result_problem(ctx, launch_id, first) is None:
        return core.OK, 'collected already; the run ended well'
    if 'created' not in first:
        return core.REFUSED, 'refused: this launch has no pod that is known'
    try:
        token = token_file(ctx, launch_id).read_text(encoding='utf-8')
    except OSError:
        return core.REFUSED, 'refused: this launch\'s token is not on this laptop'
    client = make_client(first['created']['pod_id'], token)
    uploads = packed(ctx, first['intent']['workload_sha256'])['uploads']
    end, last = core.parse(first['intent']['deadline_utc']) + timedelta(seconds=core.OVERRUN_S), None
    while True:
        try:
            send(client, uploads)
            stage = client.read('/state')['stage']
            if collect(ctx, client, launch_id):
                say_done(client)
                token_file(ctx, launch_id).unlink(missing_ok=True)
                problem = work.result_problem(ctx, launch_id, entry())
                return (core.UNCONFIRMED, 'collected, but ' + problem) if problem else \
                    (core.OK, 'collected and checked; the run ended well')
            if stage == 'ended' and 'RESULT.json' not in client.read('/out'):
                say_done(client)
                return core.UNCONFIRMED, 'failed: the work ended without a RESULT.json; what it wrote is here'
            now = 'the pod is ' + stage
        except (api.Unreadable, KeyError) as exc:
            now = 'no contact: %s' % exc
        except OSError as exc:
            now = 'a file here cannot be written now (%s)' % type(exc).__name__
        if now != last:
            say(now)
            last = now
        if too_late(ctx, entry(), end):
            return core.UNCONFIRMED, 'failed: the pod is gone or past its deadline, and its results were not fetched'
        ctx.sleep(POLL_S)


def too_late(ctx, entry, end):
    return not core.is_open(entry) or ctx.now() > end


def say_done(client):
    """Let the pod end now; if it does not hear this it ends itself a little later."""
    try:
        client.call('POST', '/done', b'')
    except api.Unreadable:
        pass


# ---- one door per launch, and the watchman's resume ------------------------------------------------------

def lock_file(ctx, launch_id):
    return door_dir(ctx) / (launch_id + '.running')


def end_file(ctx, launch_id):
    return door_dir(ctx) / (launch_id + '.ended')


def log_file(ctx, launch_id):
    return door_dir(ctx) / (launch_id + '.log')


def take(f):
    """The launch's lock, now or not at all."""
    try:
        core._os_lock(f, True)
        return True
    except OSError:
        return False


@contextlib.contextmanager
def held(ctx, launch_id, say=print):
    """This launch's one door: the lock, waited for while another door of it runs. It goes with its process."""
    path = lock_file(ctx, launch_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'a+b') as f:
        told = False
        while not take(f):
            if not told:
                say('another door of this launch is running; waiting until it ends')
                told = True
            ctx.sleep(POLL_S)
        try:
            yield
        finally:
            core._os_lock(f, False)


def running(ctx, launch_id):
    """A door of this launch runs now (holds its lock). Writes nothing when no door ever ran here."""
    path = lock_file(ctx, launch_id)
    if not path.exists():
        return False
    with open(path, 'a+b') as f:
        if not take(f):
            return True
        core._os_lock(f, False)
        return False


def note_end(ctx, launch_id, code, line):
    """The door returned: the watchman does not start it again."""
    core.replace_file(end_file(ctx, launch_id), json.dumps(dict(launch_id=launch_id, code=code, line=line,
                                                                time_utc=core.stamp(ctx.now()))))


def mark_file(ctx, launch_id):
    return door_dir(ctx) / (launch_id + '.locks')


def tries_file(ctx, launch_id):
    return door_dir(ctx) / (launch_id + '.tries')


def marked(ctx, launch_id):
    """The launch was made by an rp_launch.py whose doors hold the lock (D-1472). A launch made before has doors that
    hold none, so the watchman never starts one beside them."""
    return mark_file(ctx, launch_id).exists()


def door_tries(ctx):
    """How many times a door that failed for a passing cause is started again before it stops for good: door_tries in
    config/runpod_limits.json, read now; DOOR_TRIES when it cannot be read."""
    try:
        return int(core.number(json.loads(ctx.limits_path.read_text(encoding='utf-8'))['door_tries'], 1))
    except (OSError, ValueError, KeyError, TypeError):
        return DOOR_TRIES


def give_up(ctx, launch_id, code, line):
    """The door stops for good: LAUNCH_ID.ended with its reason, so the watchman never starts it again, and one
    ALERT.md line."""
    try:
        note_end(ctx, launch_id, code, line)
    except OSError:
        pass                    # alerted below all the same; the tries still stop at door_tries
    ctx.alert('door:' + launch_id, 'the door of launch %s stopped and is not started again (%s); its results may be '
                                   'lost at its deadline.' % (launch_id, line))
    return code, line


def count_try(ctx, launch_id):
    path = tries_file(ctx, launch_id)
    try:
        n = int(path.read_text(encoding='utf-8')) + 1
    except (OSError, ValueError):
        n = 1
    path.parent.mkdir(parents=True, exist_ok=True)
    core.replace_file(path, str(n))
    return n


def run_door(ctx, make_client, launch_id, say=print):
    """follow, as this launch's one door; (exit code, line). A permanent refusal (Refused, Unreadable, a record that
    cannot be used) stops it for good at once; a passing cause (a file or the ledger not readable now) leaves it to the
    watchman to start again, at most door_tries times."""
    try:
        with held(ctx, launch_id, say):
            code, line = follow(ctx, make_client, launch_id, say)
            note_end(ctx, launch_id, code, line)
        return code, line
    except (core.Refused, api.Unreadable) as exc:
        return give_up(ctx, launch_id, core.REFUSED, 'refused: %s' % exc)
    except (KeyError, ValueError, TypeError) as exc:
        return give_up(ctx, launch_id, core.REFUSED, 'refused: a record that cannot be used (%s)' % type(exc).__name__)
    except (OSError, core.LedgerError) as exc:
        line = 'failed for now (%s)' % type(exc).__name__
        try:
            n = count_try(ctx, launch_id)
        except OSError:
            n = door_tries(ctx)
        if n >= door_tries(ctx):
            return give_up(ctx, launch_id, core.UNCONFIRMED, '%s, %d times' % (line, n))
        return core.UNCONFIRMED, '%s; the watchman starts it again (%d of %d)' % (line, n, door_tries(ctx))


def resumable(ctx, launch_id, entry, now):
    """The watchman should start this launch's door: an open door launch made by this code (marked), its pod made at
    least RESUME_AFTER_S ago, inside its deadline and overrun, its token here, its results not here, no door of it
    running and none ended."""
    intent = entry['intent']
    if intent.get('door') is not True or not core.is_open(entry) or 'created' not in entry:
        return False
    if (now - core.parse(entry['created']['time_utc'])).total_seconds() < RESUME_AFTER_S or \
            now > core.parse(intent['deadline_utc']) + timedelta(seconds=core.OVERRUN_S):
        return False
    if end_file(ctx, launch_id).exists() or not token_file(ctx, launch_id).exists() or not marked(ctx, launch_id):
        return False
    return work.result_problem(ctx, launch_id, entry) == work.NOT_FETCHED and not running(ctx, launch_id)


def detached(command, log):
    """Start `command` on its own, with no window (HIDDEN-A), outside the watchman task's job where Windows allows it,
    its output appended to `log`. Returns its pid."""
    if os.name != 'nt':
        with open(log, 'ab') as out:
            return subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                                    cwd=str(core.ROOT), close_fds=True, start_new_session=True).pid
    no_window = core.Ctx._loop_module('mechanism_common').no_window
    with open(log, 'ab') as out:
        for extra in (BREAKAWAY, 0):
            try:
                return subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                                        cwd=str(core.ROOT), close_fds=True,
                                        creationflags=no_window() | DETACHED | NEW_GROUP | extra).pid
            except OSError:
                if not extra:
                    raise
    return None


def resume(ctx, now, execute=True):
    """{launch id: word} of every door launch the watchman starts a door for (a dry pass starts none)."""
    if core.stop_ordered(ctx):
        return {}
    out, spawn = {}, getattr(ctx, 'spawn_door', None) or detached
    for lid, entry in sorted(core.view(ctx).items()):
        try:
            due = resumable(ctx, lid, entry, now)
        except (core.Refused, OSError, ValueError, KeyError) as exc:
            out[lid] = 'not known whether its door runs (%s)' % type(exc).__name__
            continue
        if not due:
            continue
        if not execute:
            out[lid] = 'would start its door'
            continue
        try:
            log = log_file(ctx, lid)
            log.parent.mkdir(parents=True, exist_ok=True)
            pid = spawn([sys.executable, '-X', 'utf8', str(core.HERE / 'rp_door.py'), lid, '--execute'], log)
            out[lid] = 'door started again, pid %s' % pid
        except Exception as exc:  # noqa: BLE001 - alerted
            out[lid] = 'its door could not be started (%s)' % type(exc).__name__
            ctx.alert('door:' + lid, 'the door of launch %s is not running and could not be started (%s); its '
                                     'results may be lost at its deadline.' % (lid, type(exc).__name__))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description='Send the package to a door pod and collect its results')
    ap.add_argument('launch_id')
    ap.add_argument('--execute', action='store_true')
    a = ap.parse_args(argv)
    try:
        ctx = core.Ctx()
        if a.execute:
            code, line = run_door(ctx, Client, a.launch_id, lambda x: print(time.strftime('%H:%M'), x, flush=True))
        else:
            got = core.view(ctx).get(a.launch_id)
            code, line = core.OK, 'dry run, the pod not contacted: ' + (
                'no such launch' if got is None else work.result_problem(ctx, a.launch_id, got) or
                'collected, and the run ended well')
    except (core.Refused, core.LedgerError, api.Unreadable) as exc:
        code, line = core.REFUSED, 'refused: %s' % exc
    except (OSError, ValueError, KeyError) as exc:
        code, line = core.REFUSED, 'refused: %s' % type(exc).__name__
    print(line)
    return code


if __name__ == '__main__':
    sys.exit(main())
