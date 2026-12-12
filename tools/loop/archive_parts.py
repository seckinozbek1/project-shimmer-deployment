"""What every archive tool of the backup parts shares: the walk of a part with its leave-out rules, the upload pause,
the disk figures and the refusal that keeps a part out of git. Held apart from any one storage service (cut plan of
10 December 2026, step 0.6): onedrive_archive.py imports it, and drive_archive.py and drive_paced.py while they last.

A part under a declared root outside the repository (roles/<folder>/..., config/backup_extra_roots.json, whose key is
still named drive_only: the role exchange folders and the negotiation sets) is never carried by git: `never_in_git`
names it, `refuse_inside_git_backup` refuses a folder git would carry, and backup_records.py refuses such a path in a
snapshot (backup_coverage.drive_only_carried).

onedrive_archive.py's scan id holds this file's hash: any change here makes its next run scan every file again.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backup_coverage as cov  # noqa: E402

GIB = 2 ** 30
SCAN_MAX = 5 * 1024 * 1024
PAUSED_EXIT = 6
DISK_FLOOR = 12 * GIB  # D-729 (supervisor for Seckin, 18 Nov 13:08): never waits on the laptop's general floor (was 33)
POLL_S = 120           # how often the free disk is read while waiting for room
WAIT_TRACE_S = 30 * 60


def free_disk():
    return shutil.disk_usage('C:/').free


def strict_patterns():
    try:
        import backup_records
        return [rx for _, rx in backup_records.STRICT]
    except Exception:
        return []


class HashReader:
    def __init__(self, f):
        self.f, self.h = f, hashlib.sha256()

    def read(self, n=-1):
        b = self.f.read(n)
        self.h.update(b)
        return b


class Refused(Exception):
    """A part this tool must not archive (an undeclared drive-only root, a Drive folder inside a backup)."""


class Paused(Exception):
    """Free disk on the declared disk is under the upload pause floor: nothing more is written this run."""

    def __init__(self, free, floor, disk):
        super().__init__('free %d under floor %d on %s' % (free, floor, disk))
        self.free, self.floor, self.disk = free, floor, disk


def read_disk_free(disk):
    """Free bytes on `disk` (the upload pause reading; monkeypatched by the proofs)."""
    return shutil.disk_usage(disk).free


def pause_floor(config=None):
    """(floor bytes, disk) from config/drive_no_download.json upload_pause, read now. No declaration refuses
    the write: the floor is never typed into this tool."""
    spec = cov.no_download_config(config).get('upload_pause') or {}
    gib = spec.get('floor_gib')
    if not isinstance(gib, (int, float)) or isinstance(gib, bool) or gib <= 0:
        raise Refused('config/drive_no_download.json declares no upload_pause.floor_gib; nothing is written')
    return int(gib * 2 ** 30), spec.get('disk') or 'C:/'


def pause_check(config=None, reader=None):
    """Raise Paused when free disk on the declared disk is under the declared floor (both read now)."""
    floor, disk = pause_floor(config)
    free = (reader or read_disk_free)(disk)
    if free < floor:
        raise Paused(free, floor, disk)
    return free


def part_root(main, part, extra=None):
    """The disk folder of a part, or for a `(files)` part the folder whose loose files it is. A drive-only
    part (roles/<folder>/...) is found under its declared root in `extra` (backup_coverage.extra_roots)."""
    bits = part.split('/')
    loose = bits[-1] == cov.LOOSE
    if cov.drive_only(part):
        roots = {r['logical']: Path(r['disk']) for r in (extra or {}).get('roots', ())}
        base = roots.get('/'.join(bits[:2]))
        if base is None or len(bits) < 3:
            raise Refused('not a part of a declared drive-only root')
        return base.joinpath(*(bits[2:-1] if loose else bits[2:])), loose
    rel = dict(cov.ROOTS)[bits[0]]
    return Path(main).joinpath(*rel, *(bits[1:-1] if loose else bits[1:])), loose


def gather(main, part, patterns, extra=None):
    """(files [(logical, disk path)], links [logical], left_out [(logical, reason)]) of one part. Under a
    drive-only root a name the declaration excludes is never opened; it is left out as 'declared out of scope'."""
    root, loose = part_root(main, part, extra)
    prefix = part.rsplit('/', 1)[0] if loose else part
    rules = cov.archive_exclusions()       # config/drive_archive_exclusions.json, read now
    spec = (extra or {}).get('spec') or {} if cov.drive_only(part) else None
    base_depth = 1
    files, links, left = [], [], []
    if spec is not None:
        why = cov.excluded_name(root.name, 1, spec) if not loose else ''
        if why:
            return files, links, [(prefix, 'declared out of scope')]
    if cov.is_link(root):
        return files, [prefix], left
    stack = [(root, prefix)]
    while stack:
        d, logical_dir = stack.pop()
        try:
            entries = sorted(os.scandir(d), key=lambda e: e.name)
        except OSError:
            continue
        for e in entries:
            logical = logical_dir + '/' + e.name
            if spec is not None and cov.excluded_name(e.name, logical.count('/') - base_depth, spec):
                left.append((logical, 'declared out of scope'))     # never opened
                continue
            if cov.is_link(e.path):
                links.append(logical)
            elif e.is_dir(follow_symlinks=False):
                if not loose and e.name not in cov.SKIP_DIRS and logical not in cov.REGENERABLE:
                    stack.append((Path(e.path), logical))
            elif cov.credential_name(e.name):
                left.append((logical, 'credential name'))
            elif rules and cov.archive_excluded(logical, *size_links(e.path), rules):
                left.append((logical, cov.archive_excluded(logical, *size_links(e.path), rules)))
            elif patterns and e.stat(follow_symlinks=False).st_size <= SCAN_MAX and key_body(e.path, patterns):
                left.append((logical, 'key pattern'))
            else:
                files.append((logical, e.path))
    return files, links, left


def size_links(path):
    """(size, hard link count); os.stat, not the scandir entry, so Windows fills st_nlink."""
    st = os.stat(path, follow_symlinks=False)
    return st.st_size, st.st_nlink


def key_body(path, patterns):
    try:
        text = Path(path).read_bytes().decode('utf-8', errors='ignore')
    except OSError:
        return False
    return any(rx.search(text) for rx in patterns)


def left_counts(left):
    """A drive-only part's log and printed line: what was left out, by reason, as counts; never a name."""
    counts = {}
    for _, why in left:
        counts[why] = counts.get(why, 0) + 1
    return {'left_out_counts': counts}


def inside(path, root):
    try:
        Path(path).resolve().relative_to(Path(root).resolve())
        return True
    except ValueError:
        return False


def never_in_git(part):
    """A path or part that goes to cloud archives only and is never carried by git (backup_coverage.drive_only)."""
    return cov.drive_only(part)


def refuse_inside_git_backup(paths, folder):
    """Refuse a folder inside the main checkout or the git backup repository: what a part kept out of git writes
    there, git would carry."""
    for key in ('main', 'repo'):
        if paths.get(key) and inside(folder, paths[key]):
            raise Refused('the folder is inside the %s; a part kept out of git never goes there' % key)
