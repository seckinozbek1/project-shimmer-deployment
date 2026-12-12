#!/usr/bin/env python3
"""Code in, results out, over one network volume. Without --execute nothing is sent, fetched or written.

    py -3.12 -X utf8 tools/runpod/rp_work.py send --commit C --path P [--path P ...] [--input NAME=FILE ...]
                                                  --volume ID --data-center DC [--restricted] [--execute]
    py -3.12 -X utf8 tools/runpod/rp_work.py fetch LAUNCH_ID [--execute]

send   packs the files of one commit under the given paths (and extra input files, as input/NAME), with a list of
       their SHA-256. The list's own SHA-256 is the spec's workload_sha256: it is printed, and it stands for the code,
       the inputs and pod_entry.py together. Uploads, reads everything back, and only then records the package in
       docs/loop/private/runpod/packages/, which rp_launch.py asks for.
fetch  downloads a launch's outputs to external/s05/RUNPOD_RESULTS/LAUNCH_ID of the main checkout (outside git and
       the git backup, inside the archive backup), checking each size and SHA-256.
       RESULT.json is written there last. Exit 0 only when the run itself ended well. With no RESULT.json on the
       volume, what the log and the item records hold so far is saved beside it, as LAUNCH_ID.partial.
       For a launch whose spec says restricted, it prints ids and counts only.

Only a volume declared in config/runpod_limits.json is ever used: the account's other volumes are the owner's.
Nothing on the volume is ever deleted.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_entry  # noqa: E402
import rp_api as api  # noqa: E402
import rp_core as core  # noqa: E402
import rp_s3 as s3  # noqa: E402

MAX_PACKAGE = 64 * 2 ** 20      # built in memory on the laptop
MAX_RESULT = 50 * 2 ** 20       # RESULT.json itself
MAX_PARTIAL = 200 * 2 ** 20
NEVER = ('benchmark/keys/', 'docs/loop/private/', 'api_keys/')
KEY_LIKE = re.compile(rb'sk-(?:ant|proj)-[A-Za-z0-9_-]{10}|\bsk-[A-Za-z0-9]{20}|AKIA[A-Z0-9]{16}|AIza[A-Za-z0-9_-]{35}'
                      rb'|\brp[as]_[A-Za-z0-9]{20}')


class Named(core.Refused):
    """A refusal that can name a file."""

    def __init__(self, why, name):
        super().__init__('%s: %s' % (why, name))
        self.why = why


def sha(data):
    return hashlib.sha256(data).hexdigest()


safe_name = pod_entry.safe_name


def allowed_source(path):
    """Answer keys, private records, API keys and the role folders never leave the laptop."""
    path = '/' + path.lower().replace('\\', '/').lstrip('/')
    return not any('/' + x in path for x in NEVER) and not excluded(path)


def excluded(path):
    """What config/backup_extra_roots.json excludes: a closed role folder, at the roles root or directly under one of
    its declared folders, and anything named answer_key. path: small letters, forward slashes."""
    try:
        cfg = json.loads((core.ROOT / 'config' / 'backup_extra_roots.json').read_text(encoding='utf-8'))
        out, where = cfg['excluded'], cfg['roots_location']
        closed = {x.lower() for x in out['role_folders']}
        inner = {r['folder'].lower() for r in cfg['roots']}
        if any(x.lower() in path for x in out['name_contains']):
            return True
        marks = ['/%s/' % where['sibling_of_main_checkout'].lower()]
        named = os.environ.get(where['env'])
        if named:
            marks.append('/%s/' % Path(named).resolve().as_posix().lower().strip('/'))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise core.Refused('config/backup_extra_roots.json cannot be read (%s)' % type(exc).__name__) from None
    for mark in marks:
        if mark in path:
            parts = path.split(mark, 1)[1].split('/')
            if parts[0] in closed or (parts[0] in inner and parts[1:2] and parts[1] in closed):
                return True
    return False


def holds_key(data):
    return KEY_LIKE.search(data) is not None


# ---- in: the package --------------------------------------------------------------------------------------

def run_git(args, data=b''):
    done = subprocess.run(['git', *args], cwd=core.ROOT, input=data, capture_output=True, timeout=120,
                          creationflags=core.Ctx._loop_module('mechanism_common').no_window())
    if done.returncode:
        raise core.Refused('git could not read the commit')
    return done.stdout


def commit_files(commit, paths, git):
    """(full commit id, {path: bytes}): the files as committed, whatever line endings the checkout has."""
    full = git(['rev-parse', '--verify', '--end-of-options', commit + '^{commit}']).decode().strip()
    blobs = {}
    for path in paths:
        rows = git(['ls-tree', '-r', '-z', '--full-tree', full, '--', path]).decode('utf-8').split('\0')[:-1]
        if not rows:
            raise core.Refused('the commit holds nothing at %s' % path)
        for row in rows:
            meta, name = row.split('\t', 1)
            mode, kind, blob = meta.split()
            if kind != 'blob' or mode == '120000':
                raise core.Refused('a link or submodule cannot be packed')
            blobs[name] = blob
    raw, out, at = git(['cat-file', '--batch'], ''.join(b + '\n' for b in blobs.values()).encode()), {}, 0
    for name in blobs:
        start = raw.index(b'\n', at) + 1
        size = int(raw[at:start].split()[2])
        out[name], at = raw[start:start + size], start + size + 1
    return full, out


def entry_bytes():
    return (core.HERE / 'pod_entry.py').read_bytes().replace(b'\r\n', b'\n')


def pack(commit, paths, inputs, git=run_git):
    """(list bytes, package bytes). inputs: {name: file}."""
    full, files = commit_files(commit, paths, git)
    for name, path in inputs.items():
        if not allowed_source(Path(path).resolve().as_posix()):
            raise core.Refused('an input that never leaves the laptop')
        files['input/' + name] = Path(path).read_bytes()
    for name, data in files.items():
        if not safe_name(name) or not allowed_source(name):
            raise Named('a file that may not be packed', name)
        if holds_key(data):
            raise Named('a file that looks like it holds an API key', name)
    if sum(len(d) for d in files.values()) > MAX_PACKAGE:
        raise core.Refused('a package over %d MiB' % (MAX_PACKAGE // 2 ** 20))
    package = io.BytesIO()
    with tarfile.open(fileobj=package, mode='w') as tar:
        for name in sorted(files):
            info = tarfile.TarInfo(name)
            info.size = len(files[name])
            tar.addfile(info, io.BytesIO(files[name]))
    listing = {'commit': full, 'entry_sha256': sha(entry_bytes()),
               'files': {n: {'size': len(d), 'sha256': sha(d)} for n, d in files.items()}}
    return json.dumps(listing, sort_keys=True, indent=1).encode(), package.getvalue()


def declared(ctx, volume):
    """The volume is one of Shimmer's own."""
    return any(v['id'] == volume for v in core.limits(ctx)['declared_network_volumes'])


def same_back(client, path, data):
    return client.get(path, len(data)) == data


def send(ctx, make_s3, volume, center, listing, package):
    if not declared(ctx, volume):
        raise core.Refused('the volume is not declared in config/runpod_limits.json')
    if center not in s3.CENTERS:
        raise core.Refused('not a data center with the S3 API')
    client, at = make_s3(ctx, volume, center), 'packages/%s/' % sha(listing)
    for name, data in (('pod_entry.py', entry_bytes()), ('package.tar', package), ('list.json', listing)):
        client.put(at + name, data)
        if not same_back(client, at + name, data):
            raise core.Refused('the upload does not read back the same')
    record = ctx.dir / 'packages' / (sha(listing) + '.json')
    record.parent.mkdir(parents=True, exist_ok=True)
    core.replace_file(record, json.dumps(dict(volume=volume, data_center=center, list=listing.decode('utf-8'))))
    return sha(listing)


def package_problem(ctx, spec):
    """Why the package a launch names is not known to be on its volume, or None."""
    if not spec.get('network_volume'):
        return None
    try:
        got = json.loads((ctx.dir / 'packages' / (spec['workload_sha256'] + '.json')).read_text(encoding='utf-8'))
        there = (got['volume'], got['data_center']) == (spec['network_volume']['volumeId'], spec['data_center'])
        intact = sha(got['list'].encode('utf-8')) == spec['workload_sha256']
        entry = json.loads(got['list'])['entry_sha256']
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return 'this workload was never sent (rp_work.py send)'
    if not there or not intact:
        return 'this workload was not sent to this volume'
    return None if entry == sha(entry_bytes()) else 'pod_entry.py has changed since the workload was sent'


def pod_command(spec):
    """The whole command of a pod that works: check pod_entry.py's hash, then let it check and run the rest."""
    root = spec['network_volume']['path']
    return ['sh', '-c', 'echo "$2  $1" | sha256sum -c - && f=$1 && shift 2 && exec python3 -u "$f" "$@"', 'sh',
            '%s/packages/%s/pod_entry.py' % (root, spec['workload_sha256']), sha(entry_bytes()),
            root, spec['launch_id'], spec['workload_sha256'], *spec['command']]


# ---- out: the results -------------------------------------------------------------------------------------

def home(ctx, launch_id):
    return ctx.results() / launch_id


def disk_problem(ctx, size):
    return ctx._loop_module('launch_floors').disk_problem(size / 2 ** 30, where=ctx.results())


def listed_files(result):
    files = result['files']
    for name, f in files.items():
        if not safe_name(name) or name == 'RESULT.json' or type(f['size']) is not int or f['size'] < 0:
            raise ValueError('a file name or size that cannot be used')
    return files


def whole(path, want):
    """The file on the laptop is the one the pod wrote."""
    digest = hashlib.sha256()
    try:
        with open(path, 'rb') as f:
            for piece in iter(lambda: f.read(2 ** 20), b''):
                digest.update(piece)
    except OSError:
        return False
    return digest.hexdigest() == want['sha256'] and path.stat().st_size == want['size']


def all_items(result, entry):
    """Exactly as many item records as the launch's spec expected."""
    want = entry['intent'].get('items_expected')
    return type(want) is int and result['items'] == want


NOT_FETCHED = 'no RESULT.json has been fetched (rp_work.py fetch)'      # not yet here, as against a failed run


def result_problem(ctx, launch_id, entry):
    """Why this launch's work does not count as done, or None: RESULT.json fetched, of this launch and workload, exit
    code 0, exactly the item records its spec expected and no bad one, and every file here and whole."""
    try:
        result = json.loads((home(ctx, launch_id) / 'RESULT.json').read_text(encoding='utf-8'))
        files = listed_files(result)
        if result['schema'] != 'shimmer-result-v1' or result['launch_id'] != launch_id \
                or result['workload_sha256'] != entry['intent'].get('workload_sha256'):
            return 'its RESULT.json is of another launch or workload'
        if type(result['exit_code']) is not int or result['exit_code'] != 0:
            return 'the run failed (exit code %s)' % (
                result['exit_code'] if type(result['exit_code']) is int else 'unreadable')
        if result['bad_items'] != 0 or not all_items(result, entry):
            return 'item records are missing or unreadable'
        good = 'items.jsonl' in files and all(whole(home(ctx, launch_id) / n, f) for n, f in files.items())
    except OSError:
        return NOT_FETCHED
    except (ValueError, KeyError, TypeError, AttributeError):
        return 'its RESULT.json cannot be read'
    return None if good else 'a result file is missing or not whole'


def result_hashes(ctx, launch_id):
    """The SHA-256 of every file the run wrote."""
    got = json.loads((home(ctx, launch_id) / 'RESULT.json').read_text(encoding='utf-8'))
    return {f['sha256'] for f in got['files'].values()}


def counts_line(ctx, launch_id, entry):
    """All that is said of a restricted launch."""
    try:
        got = json.loads((home(ctx, launch_id) / 'RESULT.json').read_text(encoding='utf-8'))
        line = '%d file(s), %d of %d item record(s), %d unreadable' % (
            len(got['files']), got['items'], entry['intent']['items_expected'], got['bad_items'])
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        line = 'no readable RESULT.json fetched'
    return 'launch %s, restricted: %s; ended well: %s' % (
        launch_id, line, 'no' if result_problem(ctx, launch_id, entry) else 'yes')


def open_word(entry):
    """False for a restricted launch: ids and counts only."""
    return entry['intent'].get('restricted') is False


def fetch(ctx, make_s3, launch_id):
    entry = core.view(ctx).get(launch_id)
    code, line = fetch_files(ctx, make_s3, launch_id, entry)
    return code, line if entry is None or open_word(entry) else counts_line(ctx, launch_id, entry)


def fetch_files(ctx, make_s3, launch_id, entry):
    if entry is None or not entry['intent'].get('volume_id'):
        return core.REFUSED, 'refused: no launch of this id that wrote to a volume'
    if result_problem(ctx, launch_id, entry) is None:
        return core.OK, 'fetched already'
    if not declared(ctx, entry['intent']['volume_id']):
        return core.REFUSED, 'refused: the volume is not declared in config/runpod_limits.json'
    client = make_s3(ctx, entry['intent']['volume_id'], entry['intent']['data_center'])
    base, here = 'jobs/%s/out/' % launch_id, home(ctx, launch_id)
    try:
        raw = client.get(base + 'RESULT.json', MAX_RESULT)
    except s3.Missing:
        return core.UNCONFIRMED, 'no RESULT.json: the run has not finished, or it failed. ' + partial(
            ctx, client, base, here)
    try:
        files = listed_files(json.loads(raw))
    except (ValueError, KeyError, TypeError, AttributeError):
        return core.UNCONFIRMED, 'RESULT.json cannot be used'
    short = disk_problem(ctx, sum(f['size'] for f in files.values()))
    if short:
        return core.REFUSED, 'refused: ' + short
    for name, f in files.items():
        if not whole(here / name, f):
            client.get_file(base + name, here / name, f['size'])
            if not whole(here / name, f):
                return core.UNCONFIRMED, 'a downloaded file does not match RESULT.json: %s' % name
    here.mkdir(parents=True, exist_ok=True)
    (here / 'RESULT.json').write_bytes(raw)
    problem = result_problem(ctx, launch_id, entry)
    return (core.UNCONFIRMED, '%d file(s) fetched, but %s' % (len(files), problem)) if problem else \
        (core.OK, '%d file(s) fetched and checked; the run ended well' % len(files))


def partial(ctx, client, base, here):
    """What an unfinished run wrote so far; result_problem never looks at it."""
    short = disk_problem(ctx, 2 * MAX_PARTIAL)
    if short:
        return 'Nothing saved: ' + short
    saved = []
    for name in ('items.jsonl', 'run.log'):
        try:
            client.get_file(base + name, here.with_name(here.name + '.partial') / name, MAX_PARTIAL)
            saved.append(name)
        except api.Unreadable:
            pass
    return 'Saved as they stand: %s.' % (', '.join(saved) or 'nothing')


def main(argv=None):
    ap = argparse.ArgumentParser(description='Code in, results out, over one RunPod network volume')
    sub = ap.add_subparsers(dest='what', required=True)
    s = sub.add_parser('send')
    s.add_argument('--commit', required=True)
    s.add_argument('--path', action='append', required=True)
    s.add_argument('--input', action='append', default=[])
    s.add_argument('--volume', required=True)
    s.add_argument('--data-center', required=True)
    s.add_argument('--restricted', action='store_true', help='print no file name')
    f = sub.add_parser('fetch')
    f.add_argument('launch_id')
    for p in (s, f):
        p.add_argument('--execute', action='store_true')
    a = ap.parse_args(argv)
    try:
        ctx = core.Ctx()
        if a.what == 'send':
            listing, package = pack(a.commit, a.path, dict(x.split('=', 1) for x in a.input))
            if a.execute:
                send(ctx, s3.real_client, a.volume, a.data_center, listing, package)
            code, line = core.OK, '%s: workload_sha256 %s, %d file(s), %.1f MiB' % (
                'sent' if a.execute else 'dry run, RunPod not contacted', sha(listing),
                len(json.loads(listing)['files']), len(package) / 2 ** 20)
        elif a.execute:
            code, line = fetch(ctx, s3.real_client, a.launch_id)
        else:
            entry = core.view(ctx).get(a.launch_id)
            code, line = core.OK, 'dry run, RunPod not contacted: ' + (
                'no such launch' if entry is None else counts_line(ctx, a.launch_id, entry) if not open_word(entry)
                else result_problem(ctx, a.launch_id, entry) or 'fetched, and the run ended well')
    except (core.Refused, core.LedgerError, api.Unreadable) as exc:
        hide = isinstance(exc, Named) and getattr(a, 'restricted', False)
        code, line = core.REFUSED, 'refused: %s' % (exc.why if hide else exc)
    except (OSError, ValueError) as exc:
        code, line = core.REFUSED, 'refused: %s' % type(exc).__name__
    print(line)
    return code


if __name__ == '__main__':
    sys.exit(main())
