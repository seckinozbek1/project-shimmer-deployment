"""Restore drill for the two backups (D-702 item 4: now and weekly).

    py -3.12 -X utf8 tools/loop/restore_drill.py                    # one small covered part from each backup
    py -3.12 -X utf8 tools/loop/restore_drill.py --part private/hooks --kinds git
    py -3.12 -X utf8 tools/loop/restore_drill.py --kinds onedrive   # one recent small OneDrive archive

For each backup kind (git: the records/private snapshot of the private git backup; drive: a verified Drive
archive with a content list) it picks the smallest part that backup_coverage finds fully held by that kind
and unchanged for at least --settle minutes (or the named --part), restores it into a NEW folder
<scratch root>/restore_drill_<YYYYMMDD-HHMMSS>/<kind>/ (default scratch root: the main checkout's sibling
shimmer-scratch; a folder inside the main checkout, a link, or an existing drill folder is refused), and
compares the SHA-256 of every restored file with the live copy. The drill reads the backups and the live
files only, writes only inside its own new folder (and drill_result.json there), deletes nothing, and says
the folder's path. PASS when every kind found a part and every file matched; exit 0 on PASS, 1 on FAIL, 2
when refused.

Drive files and downloads (D-763, 19 November 2026): the drive kind reads an archive only when Windows shows
it is already local (no OFFLINE, RECALL_ON_OPEN or RECALL_ON_DATA_ACCESS attribute, read by os.stat) and it
is at most restore_drill.local_max_bytes, or when it is cloud-only and at most
restore_drill.cloud_only_max_bytes (config/drive_no_download.json, read at call time); any other archive is
refused before it is opened, so the drill never streams a whole cloud archive. Its content list comes from
the local manifest copy (backup_coverage.drive_archives), never from Drive.

OneDrive (kind onedrive, run only when --kinds names it): the newest archive backup_coverage counts
(verified newest line, local manifest copy) of a part that is not drive-only and is at most
restore_drill.onedrive_max_bytes, or that of --part, is fetched into the drill folder by one `rclone cat`
(read-only: it names one remote file and no destination, so nothing on OneDrive can be written, moved or
deleted), killed at restore_drill.onedrive_deadline_s. PASS when its size and SHA-256 equal the log line's
and its members, read from the archive without unpacking them, are exactly the manifest's with the same
size and SHA-256. The live files are not compared: the archive may be older than they are.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import time
import zipfile
import zlib
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backup_coverage as cov  # noqa: E402

KINDS = ('git', 'drive')        # the daily drill
ALL_KINDS = KINDS + ('onedrive',)
SMALL = 20 * 1024 * 1024        # a drilled part is at most this many bytes


class DrillRefused(Exception):
    pass


def inside(path, root):
    try:
        Path(path).resolve().relative_to(Path(root).resolve())
        return True
    except ValueError:
        return False


def drill_folder(scratch_root, main, now):
    scratch_root = Path(scratch_root)
    if inside(scratch_root, main):
        raise DrillRefused('the scratch root %s is inside the main checkout' % scratch_root)
    probe = scratch_root
    while True:
        if probe.exists() and cov.is_link(probe):
            raise DrillRefused('the scratch root %s is or lies under a link' % scratch_root)
        if probe.parent == probe:
            break
        probe = probe.parent
    folder = scratch_root / ('restore_drill_' + now.strftime('%Y%m%d-%H%M%S'))
    if folder.exists():
        raise DrillRefused('%s exists already' % folder)
    folder.mkdir(parents=True)
    return folder


def live_files(main, part):
    files, _, _ = cov.walk(main, within=part)
    return {lg: info for lg, info in files.items() if cov.part_of(lg) == part}


def candidates(report, kind, settle, now_ts):
    rows = []
    for r in report['parts']:
        if r['status'] != 'COVERED' or not r['files'] or r['excluded'] or r['bytes'] > SMALL:
            continue
        if r.get('drive_only'):      # a drive-only root (roles/...) is not drilled: its mismatch lines name files
            continue
        if kind == 'git' and r['git_files'] != r['files']:
            continue
        if kind == 'drive' and r['drive_files'] != r['files']:
            continue
        rows.append(r)
    return sorted(rows, key=lambda r: (r['bytes'], r['part']))


def settled(main, part, settle, now_ts):
    return all(now_ts - max(i[2], i[3]) >= settle * 60 for i in live_files(main, part).values())


def safe_rel(name):
    p = PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or ':' in name:
        raise DrillRefused('an unsafe member name in a backup: %s' % name)
    return p


def restore_git(paths, part, dest):
    tree, commit, _ = cov.git_snapshot(paths['repo'])
    wanted = {p: s for p, s in tree.items() if cov.part_of(p) == part}
    for logical, blob in wanted.items():
        out = dest.joinpath(*safe_rel(logical).parts)
        out.parent.mkdir(parents=True, exist_ok=True)
        done = subprocess.run(['git', '--git-dir', str(paths['repo']), 'cat-file', 'blob', blob],
                              capture_output=True, timeout=600, stdin=subprocess.DEVNULL,
                              creationflags=cov.no_window())
        if done.returncode != 0:
            raise cov.CoverageError('git cat-file failed for %s' % logical)
        out.write_bytes(done.stdout)
    return set(wanted), 'git %s' % (commit or '')[:12]


def read_refusal(path, config=None):
    """Why the drill must not read this Drive archive ('' when it may): stat only, never its content."""
    limits = (cov.no_download_config() if config is None else config).get('restore_drill') or {}
    size = cov.drive_stat(path).st_size
    if cov.cloud_only(path):
        cap = int(limits.get('cloud_only_max_bytes', 0))
        if size > cap:
            return 'cloud-only on Drive, %d bytes above the declared cloud_only_max_bytes %d: not read' % (size, cap)
        return ''
    cap = int(limits.get('local_max_bytes', 0))
    if size > cap:
        return 'local, %d bytes above the declared local_max_bytes %d: not read' % (size, cap)
    return ''


def pick_archive(paths, part, live):
    """(the newest verified archive with a content list that holds every live file of the part and may be
    read, [refusals of the holding archives that may not])."""
    lines = cov.read_log(paths['log'])
    config = cov.no_download_config()
    best, refused = None, []
    for a in cov.drive_archives(lines, paths['drive'], paths['main']):
        if a.members is None:
            continue
        if all(cov.drive_holds(a, lg, i[1], i[2], i[3]) for lg, i in live.items()):
            why = read_refusal(a.path, config)
            if why:
                refused.append(why)
            elif best is None or a.when > best.when:
                best = a
    return best, refused


def restore_drive(paths, part, dest, live):
    a, refused = pick_archive(paths, part, live)
    if a is None:
        raise DrillRefused('no readable verified archive with a content list holds %s%s' % (
            part, ('; ' + refused[0]) if refused else ''))
    prefix = a.line.get('arc_prefix', 'external/' if a.line.get('tool') == 'drive_external' else '')
    got = set()
    if a.path.suffix == '.zip':
        with zipfile.ZipFile(a.path) as z:
            for i in z.infolist():
                logical = prefix + i.filename
                if i.is_dir() or cov.part_of(logical) != part:
                    continue
                out = dest.joinpath(*safe_rel(logical).parts)
                out.parent.mkdir(parents=True, exist_ok=True)
                with z.open(i) as src, open(out, 'wb') as f:
                    for chunk in iter(lambda: src.read(8 << 20), b''):
                        f.write(chunk)
                got.add(logical)
    else:
        with tarfile.open(a.path, 'r:gz') as t:
            members = [m for m in t.getmembers() if (m.isfile() or m.islnk())
                       and cov.part_of(prefix + m.name) == part]
            for m in members:
                safe_rel(m.name)
            # the data filter refuses absolute names, names outside dest and device files
            t.extractall(dest.joinpath(*safe_rel(prefix).parts) if prefix else dest, members=members,
                         filter='data')
            got = {prefix + m.name for m in members}
    return got, a.name


def onedrive_limits():
    """(largest archive in bytes, deadline in seconds) as config/drive_no_download.json declares; 0 when absent."""
    cfg = cov.no_download_config().get('restore_drill') or {}
    return int(cfg.get('onedrive_max_bytes', 0)), int(cfg.get('onedrive_deadline_s', 0))


def pick_onedrive(paths, part=None):
    """The newest counted OneDrive archive within the size limit (of `part` when named), never a drive-only part:
    its mismatch lines would name files."""
    limit, _ = onedrive_limits()
    newest = cov.onedrive_newest(cov.read_log(paths['log']))
    rows = [ln for p, ln in newest.items() if not cov.drive_only(p) and (part is None or p == part)
            and isinstance(ln.get('bytes'), int) and 0 < ln['bytes'] <= limit]
    for line in sorted(rows, key=lambda ln: cov.parse_time(ln['time']), reverse=True):
        archive, _ = cov.onedrive_archive(line)
        if archive is not None:
            return archive
    raise DrillRefused('no counted OneDrive archive of %s within onedrive_max_bytes %d' % (part or 'any part', limit))


def onedrive_exe():
    import onedrive_archive
    try:
        return onedrive_archive.rclone_exe()
    except onedrive_archive.Refused as exc:
        raise DrillRefused(str(exc))


def onedrive_fetch_cmd(exe, remote, size):
    """The one rclone call of the drill: `cat` of one archive under the OneDrive backup folder, at most one byte
    more than it should have. No destination, so no write, move or delete on OneDrive is possible."""
    import onedrive_archive
    if not re.fullmatch(re.escape(onedrive_archive.DEST) + r'/parts_\d{8}/[^/\\]+\.tar\.gz', remote):
        raise DrillRefused('the logged remote name is not an archive under %s' % onedrive_archive.DEST)
    return list(exe) + ['cat', '--count', str(size + 1), '--retries', '1', '--log-level', 'ERROR', remote]


def fetch_onedrive(line, out):
    _, deadline = onedrive_limits()
    if deadline <= 0:
        raise DrillRefused('config declares no onedrive_deadline_s')
    cmd = onedrive_fetch_cmd(onedrive_exe(), line['file'], line['bytes'])
    try:
        with open(out, 'xb') as f:
            done = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL,
                                  timeout=deadline, creationflags=cov.no_window())
    except subprocess.TimeoutExpired:
        raise DrillRefused('rclone cat passed its deadline of %d s and was killed' % deadline)
    if done.returncode != 0:
        raise DrillRefused('rclone cat exit %d' % done.returncode)


def manifest_hashes(line):
    data = json.loads(Path(line['manifest_local']).read_text(encoding='utf-8'))
    return {e['path']: (e['size'], e['sha256']) for e in data['entries']}


def check_onedrive(path, line, wanted):
    """([(name, reason)], members read): the fetched archive against its log line, then every member against the
    manifest; an archive whose own size or hash is wrong is not opened."""
    name = line['file'].rsplit('/', 1)[-1]
    size = path.stat().st_size
    if size != line['bytes']:
        return [(name, 'archive size %d, logged %d' % (size, line['bytes']))], 0
    if cov.sha256_file(path) != line['sha256']:
        return [(name, 'archive SHA-256 differs from the logged one')], 0
    got = {}
    with tarfile.open(path, 'r|gz') as t:
        for m in t:
            if m.isreg():
                h, f = hashlib.sha256(), t.extractfile(m)
                for chunk in iter(lambda: f.read(1 << 20), b''):
                    h.update(chunk)
                got[m.name] = (m.size, h.hexdigest())
            elif m.islnk():            # a hard link inside the archive: the bytes of its earlier member
                got[m.name] = got.get(m.linkname, (None, None))
            else:
                got[m.name] = (None, None)
    bad = []
    for logical in sorted(set(wanted) | set(got)):
        if logical not in got:
            bad.append((logical, 'in the manifest, not in the archive'))
        elif logical not in wanted:
            bad.append((logical, 'in the archive, not in the manifest'))
        elif not wanted[logical][1] or got[logical] != tuple(wanted[logical]):
            bad.append((logical, 'size or SHA-256 differs from the manifest'))
    return bad, len(got)


def drill_onedrive(paths, dest, part, res):
    line = pick_onedrive(paths, part).line
    res['part'] = line['part']
    dest.mkdir()
    out = dest / 'archive.tar.gz'
    fetch_onedrive(line, out)
    wanted = manifest_hashes(line)
    bad, members = check_onedrive(out, line, wanted)
    res.update(source=line['file'].rsplit('/', 1)[-1], files=len(wanted), restored=members, mismatches=bad[:50],
               result='PASS' if not bad and wanted else 'FAIL')


def compare(live, restored_root, restored):
    """[(logical, reason)] for every file that differs, is missing, or is extra."""
    bad = []
    for logical, info in sorted(live.items()):
        out = restored_root.joinpath(*PurePosixPath(logical).parts)
        if logical not in restored or not out.is_file():
            bad.append((logical, 'not restored'))
        elif cov.sha256_file(out) != cov.sha256_file(info[0]):
            bad.append((logical, 'hash differs'))
    for logical in sorted(set(restored) - set(live)):
        bad.append((logical, 'in the backup, not live'))
    return bad


def drill(paths, scratch_root, kinds=KINDS, part=None, settle=10, now=None):
    now = now or dt.datetime.now().astimezone()
    folder = drill_folder(scratch_root, paths['main'], now)
    report = cov.coverage(paths, secret_check=lambda u: set()) if set(kinds) & set(KINDS) else None
    results = []
    for kind in kinds:
        res = {'kind': kind}
        try:
            if kind == 'onedrive':
                drill_onedrive(paths, folder / kind, part, res)
                results.append(res)
                continue
            if part:
                chosen = part
            else:
                pool = [r['part'] for r in candidates(report, kind, settle, now.timestamp())
                        if settled(paths['main'], r['part'], settle, now.timestamp())]
                if not pool:
                    raise DrillRefused('no small, settled part is fully held by the %s backup' % kind)
                chosen = pool[0]
            res['part'] = chosen
            live = live_files(paths['main'], chosen)
            dest = folder / kind
            dest.mkdir()
            if kind == 'git':
                restored, source = restore_git(paths, chosen, dest)
            else:
                restored, source = restore_drive(paths, chosen, dest, live)
            bad = compare(live, dest, restored)
            res.update(source=source, files=len(live), restored=len(restored), mismatches=bad[:50],
                       result='PASS' if not bad and live else 'FAIL')
        except (DrillRefused, cov.CoverageError, OSError, EOFError, ValueError, KeyError, TypeError,
                tarfile.TarError, zipfile.BadZipFile, zlib.error) as exc:
            res.update(result='FAIL', reason=str(exc)[:300])
        results.append(res)
    overall = 'PASS' if results and all(r['result'] == 'PASS' for r in results) else 'FAIL'
    summary = {'time': now.isoformat(timespec='seconds'), 'folder': str(folder), 'result': overall, 'kinds': results}
    (folder / 'drill_result.json').write_text(json.dumps(summary, indent=1), encoding='utf-8', newline='\n')
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--kinds', default=','.join(KINDS), help='of ' + ', '.join(ALL_KINDS))
    ap.add_argument('--part')
    ap.add_argument('--settle', type=float, default=10, help='minutes a drilled part must be unchanged')
    ap.add_argument('--scratch-root')
    ap.add_argument('--main')
    ap.add_argument('--repo')
    ap.add_argument('--drive')
    ap.add_argument('--log')
    args = ap.parse_args(argv)
    paths = cov.default_paths(args.main)
    for key in ('repo', 'drive', 'log'):
        if getattr(args, key):
            paths[key] = Path(getattr(args, key))
    scratch = Path(args.scratch_root) if args.scratch_root else Path(paths['main']).parent / 'shimmer-scratch'
    kinds = [k for k in args.kinds.split(',') if k]
    if any(k not in ALL_KINDS for k in kinds):
        print('kinds are git, drive and onedrive')
        return 2
    try:
        summary = drill(paths, scratch, kinds, args.part, args.settle)
    except DrillRefused as exc:
        print('REFUSED: %s' % exc)
        return 2
    for r in summary['kinds']:
        print('%s %s: part %s, %s files, restored %s, from %s%s' % (
            r['result'], r['kind'], r.get('part', '-'), r.get('files', 0), r.get('restored', 0), r.get('source', '-'),
            ('; ' + r['reason']) if r.get('reason') else ''))
        for logical, why in r.get('mismatches', []):
            print('    %s: %s' % (logical, why))
    print('%s; drill folder left in place: %s' % (summary['result'], summary['folder']))
    return 0 if summary['result'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
