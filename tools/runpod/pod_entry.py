#!/usr/bin/env python3
"""What every pod that does work runs (rp_launch.py starts it from the volume, after checking its SHA-256).

    pod_entry.py VOLUME_PATH LAUNCH_ID WORKLOAD_SHA256 COMMAND ...

1. Reads packages/<workload>/list.json, whose own SHA-256 must be <workload>, and unpacks package.tar, where every
   file must match the list. Any mismatch: nothing is run.
2. Runs COMMAND in the unpacked folder, until three minutes before the deadline at most.
3. A line the work prints as `SHIMMER_ITEM {json}` is one item's raw record: it is on disk in items.jsonl before the
   next line is read. Every other line goes to run.log; one that holds SHIMMER_ITEM elsewhere counts as a bad record.
   Error output goes to err.log. The work may add its own files under $SHIMMER_OUT.
4. Last of all, RESULT.json: exit code, and each file's size and SHA-256. No RESULT.json means the run failed.

Everything is written to jobs/<launch id>/out on the volume, which must not exist yet. Standard library only.
"""
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

ITEM = b'SHIMMER_ITEM '
MARGIN_S = 180          # kept back before the deadline, to write RESULT.json
SECRET_NAME = re.compile('KEY|TOKEN|SECRET|PASS|CREDENTIAL', re.I)
MISMATCH, USED, TIME_UP, CANNOT_START = 97, 98, 124, 127


NAME_PART = re.compile(r'[A-Za-z0-9_.-]*[A-Za-z0-9_-]')
RESERVED = re.compile(r'(con|prn|aux|nul|com\d|lpt\d)(\..*)?', re.I)      # names Windows does not allow


def safe_name(name):
    """A plain relative path that cannot lead out of its folder and that the laptop can write."""
    return isinstance(name, str) and len(name) < 200 and all(
        NAME_PART.fullmatch(part) and not RESERVED.fullmatch(part) for part in name.split('/'))


class Bad(Exception):
    """The run cannot start."""

    def __init__(self, code, why):
        super().__init__(why)
        self.code = code


class TimeUp(Exception):
    pass


def same(data, sha):
    return hashlib.sha256(data).hexdigest() == sha


def exactly(members, files):
    return sorted(m.name for m in members) == sorted(files) and all(m.isreg() for m in members)


def unpack(package, workload, into):
    raw = (package / 'list.json').read_bytes()
    if not same(raw, workload):
        raise Bad(MISMATCH, 'the file list is not the one this launch names')
    files = json.loads(raw.decode('utf-8'))['files']
    with tarfile.open(str(package / 'package.tar')) as tar:
        members = tar.getmembers()
        if not exactly(members, files):
            raise Bad(MISMATCH, 'the package does not hold exactly the files of the list')
        for member in members:
            data = tar.extractfile(member).read()
            if not same(data, files[member.name]['sha256']):
                raise Bad(MISMATCH, 'a packaged file does not match the list')
            (into / member.name).parent.mkdir(parents=True, exist_ok=True)
            (into / member.name).write_bytes(data)


def child_env(environ, **more):
    """The pod's environment without anything named like a secret (RunPod may put a key of its own in it)."""
    return dict({k: v for k, v in environ.items() if not SECRET_NAME.search(k)}, PYTHONUNBUFFERED='1', **more)


def on_time_up(*_):
    disarm()                # once only
    raise TimeUp


def arm(seconds):
    """The pod's own `timeout` sends SIGTERM; our alarm comes earlier."""
    if hasattr(signal, 'SIGALRM'):
        signal.signal(signal.SIGTERM, on_time_up)
        signal.signal(signal.SIGALRM, on_time_up)
        signal.alarm(seconds)


def disarm():
    if hasattr(signal, 'SIGALRM'):
        signal.alarm(0)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)


def end_child(child):
    for name in ('SIGTERM', 'SIGKILL'):
        try:
            if hasattr(os, 'killpg'):
                os.killpg(child.pid, getattr(signal, name))
            else:
                child.kill()
            child.wait(timeout=15)
        except (OSError, subprocess.TimeoutExpired):
            pass


def keep_item(f, raw):
    """One item record, on disk before this returns. False when it is not a JSON mapping."""
    try:
        if not isinstance(json.loads(raw.decode('utf-8')), dict):
            return False
    except ValueError:
        return False
    f.write(raw.strip() + b'\n')
    f.flush()
    os.fsync(f.fileno())
    return True


def misplaced(line):
    return ITEM in line


def err_file(out):
    """The work's error output has its own file: a progress bar there cannot run into an item's line."""
    return open(str(out / 'err.log'), 'wb')


def run(command, cwd, env, out, seconds, counts, popen=subprocess.Popen):
    """Run the work; returns its exit code (TIME_UP when its time ran out). Fills counts."""
    if seconds <= 0:
        raise Bad(TIME_UP, 'no time is left before the deadline')
    with open(str(out / 'run.log'), 'wb') as log, open(str(out / 'items.jsonl'), 'wb') as items, \
            err_file(out) as err:
        try:
            child = popen(command, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=err, start_new_session=True)
        except OSError as exc:
            raise Bad(CANNOT_START, 'the command cannot be started (%s)' % type(exc).__name__)
        try:
            arm(seconds)
            for line in child.stdout:
                if line.startswith(ITEM):
                    good = keep_item(items, line[len(ITEM):])
                    counts['items' if good else 'bad_items'] += 1
                    if good:
                        continue
                elif misplaced(line):
                    counts['bad_items'] += 1
                log.write(line)
                log.flush()
            code = child.wait()
            end_child(child)            # nothing the work left behind may still write
            return code
        except TimeUp:
            end_child(child)
            return TIME_UP
        finally:
            disarm()


def outputs(out):
    """({path: size and SHA-256} of the run's files, how many are left out: links, and names the laptop cannot write)."""
    got, odd, seen = {}, 0, {'result.json'}
    for path in sorted(out.rglob('*')):
        name = path.relative_to(out).as_posix()
        if path.is_dir() and not path.is_symlink():
            continue
        if path.is_symlink() or not path.is_file() or not safe_name(name) or name.lower() in seen:
            odd += 1
            continue
        seen.add(name.lower())
        sha, size = hashlib.sha256(), 0
        with open(str(path), 'rb') as f:
            for piece in iter(lambda: f.read(2 ** 20), b''):
                sha.update(piece)
                size += len(piece)
        got[name] = {'size': size, 'sha256': sha.hexdigest()}
    return got, odd


def fresh(out):
    """This launch's own new folder; one that exists belongs to an earlier start and is left alone."""
    out.mkdir(parents=True)


def main(argv, environ=os.environ, popen=subprocess.Popen, work=Path('/tmp/shimmer_work')):
    volume, launch_id, workload, command = Path(argv[0]), argv[1], argv[2], argv[3:]
    out = volume / 'jobs' / launch_id / 'out'
    try:
        fresh(out)
    except FileExistsError:
        return USED
    counts, began, why = {'items': 0, 'bad_items': 0}, datetime.now(timezone.utc), None
    try:
        work.mkdir(parents=True, exist_ok=True)
        unpack(volume / 'packages' / workload, workload, work)
        deadline = datetime.strptime(environ['SHIMMER_DEADLINE_UTC'], '%Y-%m-%dT%H:%M:%SZ').replace(
            tzinfo=timezone.utc)
        env = child_env(environ, SHIMMER_VOLUME=str(volume), SHIMMER_OUT=str(out), SHIMMER_LAUNCH_ID=launch_id)
        left = int((deadline - datetime.now(timezone.utc)).total_seconds()) - MARGIN_S
        code = run(command, work, env, out, left, counts, popen)
    except Bad as exc:
        code, why = exc.code, str(exc)
    except Exception as exc:  # noqa: BLE001 - a broken package or a full disk must be told apart from success
        code, why = MISMATCH, 'the run could not be done (%s)' % type(exc).__name__
    files, odd = outputs(out)
    if odd:
        code, why = code or MISMATCH, (why + '; ' if why else '') + '%d output file(s) cannot be fetched' % odd
    result = dict(schema='shimmer-result-v1', launch_id=launch_id, workload_sha256=workload, exit_code=code, why=why,
                  started_utc=str(began), finished_utc=str(datetime.now(timezone.utc)), files=files, **counts)
    part = out / 'RESULT.json.part'
    with open(str(part), 'w', encoding='utf-8') as f:
        json.dump(result, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(str(part), str(out / 'RESULT.json'))
    return code if 0 <= code <= 255 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
