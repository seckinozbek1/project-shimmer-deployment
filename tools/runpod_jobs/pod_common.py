"""What both checks share on the pod. Standard library only."""
import json
import os
import re
import signal
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
USER, HOME = 'shimmer', Path('/home/shimmer')      # a plain account: nobody runs Shimmer as root
MARGIN_S = 300          # pod_entry.py stops the work 180 seconds before the deadline; the report is written before that
PLAIN = ('PATH', 'LANG')


def config():
    return json.loads((HERE / 'jobs.json').read_text(encoding='utf-8'))


def item(**fields):
    print('SHIMMER_ITEM ' + json.dumps(fields, sort_keys=True), flush=True)


def seconds_left(environ=os.environ, now=None):
    end = datetime.strptime(environ['SHIMMER_DEADLINE_UTC'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    return (end - (now or datetime.now(timezone.utc))).total_seconds() - MARGIN_S


def plain_env(environ=os.environ, **more):
    """A new user's environment: nothing of the pod's, and so no secret."""
    return dict({k: environ[k] for k in PLAIN if k in environ}, HOME=str(HOME), **{'LANG': 'C.UTF-8', **more})


def as_user(user):
    return {'user': user, 'group': user, 'extra_groups': []} if user else {}


def stop(child):
    for name in ('SIGINT', 'SIGTERM', 'SIGKILL'):
        try:
            if hasattr(os, 'killpg'):
                os.killpg(child.pid, getattr(signal, name))
            else:
                child.kill()
            child.wait(timeout=15)
            if name != 'SIGINT':
                return
        except (OSError, subprocess.TimeoutExpired):
            pass


def run(argv, log, seconds, cwd=None, env=None, user=USER, popen=subprocess.Popen):
    """(exit code or None when its time ran out or it could not start, seconds it took). Output goes to `log`."""
    began = time.monotonic()
    with open(str(log), 'wb') as f:
        try:
            child = popen([str(a) for a in argv], cwd=str(cwd) if cwd else None, env=plain_env() if env is None else env,
                          stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, start_new_session=True,
                          **as_user(user))
        except OSError as exc:
            f.write(('could not start: %s: %s' % (type(exc).__name__, exc)).encode())
            return None, 0.0
        try:
            code = child.wait(timeout=max(1, seconds))
        except subprocess.TimeoutExpired:
            stop(child)
            code = None
    return code, round(time.monotonic() - began, 1)


def tail(path, n=400):
    try:
        return Path(path).read_bytes()[-n:].decode('utf-8', 'replace').strip()
    except OSError:
        return ''


# ---- the machine ------------------------------------------------------------------------------------------

def number(path):
    try:
        return int(Path(path).read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return None


def own_memory():
    """The container's own memory in bytes, its files in the cache left out."""
    try:
        rows = dict(x.split()[:2] for x in Path('/sys/fs/cgroup/memory.stat').read_text().splitlines())
        return int(rows['anon'])
    except (OSError, KeyError, ValueError):
        return None


def card(fields, run_it=subprocess.run):
    try:
        done = run_it(['nvidia-smi', '--query-gpu=' + fields, '--format=csv,noheader,nounits'], capture_output=True,
                      text=True, timeout=20)
        return done.stdout.strip() if done.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def cpus():
    """The processors this container may use: its quota where it has one."""
    have = len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else os.cpu_count() or 1
    try:
        quota, period = Path('/sys/fs/cgroup/cpu.max').read_text().split()
        return max(1, min(have, int(quota) // int(period)))
    except (OSError, ValueError):
        return have


def machine():
    limit = number('/sys/fs/cgroup/memory.max')
    if limit is None:
        try:
            limit = int(re.search(r'MemTotal:\s+(\d+)', Path('/proc/meminfo').read_text()).group(1)) * 1024
        except (OSError, AttributeError):
            limit = None
    free = None
    if hasattr(os, 'statvfs'):
        v = os.statvfs('/')
        free = v.f_bavail * v.f_frsize
    return dict(card=card('name,memory.total'), cpus=cpus(), ram_bytes=limit, disk_free_bytes=free,
                python=os.popen('python3 --version 2>&1').read().strip(), pod_card=os.environ.get('SHIMMER_GPU'),
                image=os.environ.get('SHIMMER_IMAGE'))


class Watch(threading.Thread):
    """The largest card memory and own RAM seen since the last reset; one look every three seconds."""

    def __init__(self):
        super().__init__(daemon=True)
        self.peak = {}

    def look(self):
        got = {'ram_bytes': own_memory()}
        used = card('memory.used')
        if used and used.split()[0].isdigit():
            got['card_mib'] = int(used.split()[0])
        for k, v in got.items():
            if v is not None:
                self.peak[k] = max(v, self.peak.get(k, 0))

    def run(self):
        while True:
            self.look()
            time.sleep(3)


# ---- the copy ---------------------------------------------------------------------------------------------

def prepare_machine(out, seconds):
    """git, the screen library Python's tkinter needs, and a plain account: a bare Python image has none. Not a step of the guide. (exit code, seconds)."""
    script = ('apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends git '
              'ca-certificates libtk8.6 && (id %s || useradd --create-home --home-dir %s %s)' % (USER, HOME, USER))
    return run(['sh', '-c', script], out / 'machine.log', seconds, env=dict(os.environ), user=None)


FETCH = """import json, sys
from huggingface_hub import snapshot_download as get
for m, pinned in json.loads(sys.argv[1]).items():
    got = get(m, ignore_patterns=["onnx/*", "imgs/*"])
    if not got.endswith(pinned):
        print("the hub's newest is not the pinned one:", m, flush=True)
        get(m, revision=pinned, ignore_patterns=["onnx/*", "imgs/*"])
    print(m, got, flush=True)
"""


def fetch_models(python, models, log, seconds):
    """Every model file a local start asks for (jobs.json), at the hub's newest and at the pinned revision."""
    return run([python, '-c', FETCH, json.dumps(models)], log, seconds)


def clone(repository, ref, commit, to, log, seconds):
    """A copy from the public repository; good only when it is exactly the commit this launch names."""
    code, took = run(['git', 'clone', '--branch', ref, repository, to], log, seconds)
    return (code == 0 and head(to, log.with_name('copy_head.log')) == commit), took


def head(tree, log):
    code, _ = run(['git', '-C', tree, 'rev-parse', 'HEAD'], log, 60)
    return tail(log) if code == 0 else None


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=1, sort_keys=True) + '\n', encoding='utf-8')
