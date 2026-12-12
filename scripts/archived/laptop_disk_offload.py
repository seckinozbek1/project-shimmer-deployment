"""G-20261209-1447 item 5 (offload plan, "Laptop disks", route B): copy the Docker Desktop data disk and the WSL
Ubuntu disk from where they are to the operator's OneDrive with rclone (remote `od`), and prove the copy by
three independent readings: rclone's QuickXorHash of the local file, this repository's own QuickXorHash of
the local file (tools/loop/quickxor.py), and OneDrive's stored QuickXorHash; plus the size on both sides, and
the file unchanged (size and modification time) against the SHA-256 manifest taken before the upload.

Nothing is deleted or moved here. Deleting the local files is a separate step through tools/loop/safe_delete.py
with a DELETE_APPROVALS line, after an independent agent has read this tool's result.

    py -3.12 -X utf8 tools/loop/laptop_disk_offload.py                 # dry run: checks and the commands only
    py -3.12 -X utf8 tools/loop/laptop_disk_offload.py --execute       # upload and verify, one disk after the other
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import quickxor  # noqa: E402

ROOT = HERE.parents[1]
LOCAL = Path(os.environ.get('LOCALAPPDATA', r'<USER_HOME>\AppData\Local'))
DISKS = (
    ('docker_data.vhdx', LOCAL / 'Docker' / 'wsl' / 'disk' / 'docker_data.vhdx'),
    ('ubuntu_ext4.vhdx', LOCAL / 'Packages' / 'CanonicalGroupLimited.Ubuntu_79rhkp1fndgsc' / 'LocalState' / 'ext4.vhdx'),
)
DEST = 'od:Shimmer-backup/laptop-disks-20261209'
OUT = ROOT / 'docs' / 'loop' / 'private' / 'offload' / 'laptop_disks'
MANIFEST = OUT / 'sha256_before_upload.txt'
COPY_FLAGS = ['--immutable', '--checksum', '--onedrive-chunk-size', '160Mi', '--retries', '10',
              '--low-level-retries', '20', '--stats', '60s', '--stats-one-line', '--log-level', 'INFO']


class Refused(RuntimeError):
    pass


def refuse(ok, message):
    if not ok:
        raise Refused(message)


def rclone_exe():
    found = shutil.which('rclone')
    if found:
        return found
    for path in sorted((LOCAL / 'rclone-bin').glob('**/rclone.exe')):
        return str(path)
    refuse(False, 'rclone is not installed yet (FOR_SECKIN SORU of 9 Dec 15:00)')


def no_window():
    return 0x08000000 if os.name == 'nt' else 0


def run(argv, log=None, timeout=None):
    if log:
        with open(log, 'ab') as f:
            return subprocess.run(argv, stdout=f, stderr=subprocess.STDOUT, timeout=timeout, creationflags=no_window())
    return subprocess.run(argv, capture_output=True, timeout=timeout, creationflags=no_window())


def stopped():
    """WSL lists every distribution Stopped and no Docker Desktop process runs."""
    done = run(['wsl', '-l', '-v'])
    text = (done.stdout or b'').decode('utf-16-le', 'replace') if b'\x00' in (done.stdout or b'') else \
        (done.stdout or b'').decode('utf-8', 'replace')
    rows = [l.split() for l in text.splitlines()[1:] if l.strip()]
    wsl_ok = done.returncode == 0 and rows and all('Stopped' in r for r in rows)
    tasks = run(['tasklist', '/FI', 'IMAGENAME eq Docker Desktop.exe', '/NH'])
    docker_ok = b'Docker Desktop.exe' not in (tasks.stdout or b'')
    return bool(wsl_ok), bool(docker_ok)


def manifest_lines():
    """The newest SHA-256 line per path: sha256, size, mtime_utc."""
    rows = {}
    for line in MANIFEST.read_text(encoding='utf-8-sig').splitlines():
        parts = line.split('\t')
        if len(parts) >= 4:
            rows[parts[3]] = dict(sha256=parts[0], size=int(parts[1]), mtime_utc=parts[2])
    return rows


def unchanged(path, row):
    st = Path(path).stat()
    mtime = datetime.fromtimestamp(st.st_mtime, timezone.utc)
    recorded = datetime.fromisoformat(row['mtime_utc'].replace('Z', '+00:00'))
    return st.st_size == row['size'] and abs((mtime - recorded).total_seconds()) < 1


def first_field(out):
    return (out or b'').decode('utf-8', 'replace').strip().split(' ')[0] if out else ''


def offload_one(name, path, rows, exe, execute):
    path = Path(path)
    refuse(path.is_file(), 'Missing: %s' % path)
    row = rows.get(str(path))
    refuse(row is not None, 'No SHA-256 manifest line for %s' % path)
    refuse(unchanged(path, row), 'Changed since its SHA-256 line (size or time): %s; hash it again first' % path)
    remote = '%s/%s' % (DEST, name)
    result = dict(name=name, path=str(path), size=row['size'], sha256=row['sha256'], remote=remote)
    copy = [exe, 'copyto', *COPY_FLAGS, '--log-file', str(OUT / ('rclone_%s.log' % name)), str(path), remote]
    if not execute:
        result['would_run'] = copy
        return result
    began = datetime.now(timezone.utc)
    done = run(copy)
    result.update(copy_returncode=done.returncode, copy_seconds=round((datetime.now(timezone.utc) - began).total_seconds()))
    refuse(done.returncode == 0, 'rclone copyto failed for %s (see its log)' % name)
    remote_q = first_field(run([exe, 'hashsum', 'quickxor', remote]).stdout)
    local_q = first_field(run([exe, 'hashsum', 'quickxor', str(path)]).stdout)
    own_q = quickxor.file_hash(path)
    size = json.loads((run([exe, 'size', '--json', remote]).stdout or b'{}').decode('utf-8', 'replace') or '{}')
    result.update(quickxor_remote=remote_q, quickxor_local_rclone=local_q, quickxor_local_own=own_q,
                  remote_bytes=size.get('bytes'), remote_count=size.get('count'),
                  unchanged_after=unchanged(path, row))
    result['verified'] = bool(remote_q and remote_q == local_q == own_q and size.get('bytes') == row['size']
                              and size.get('count') == 1 and result['unchanged_after'])
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], allow_abbrev=False)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        wsl_ok, docker_ok = stopped()
        refuse(wsl_ok, 'A WSL distribution is not Stopped (wsl --shutdown first)')
        refuse(docker_ok, 'Docker Desktop is running; it must be quit first')
        exe = rclone_exe() if args.execute else (shutil.which('rclone') or 'rclone')
        rows = manifest_lines()
        results = []
        hold = None
        if args.execute:
            try:
                import keep_awake
                hold = keep_awake.hold()
            except Exception:
                hold = False
        try:
            for name, path in DISKS:
                results.append(offload_one(name, path, rows, exe, args.execute))
                if args.execute:
                    (OUT / 'offload_result.json').write_text(json.dumps(results, indent=1) + '\n', encoding='utf-8')
                    refuse(results[-1]['verified'], 'Not verified: %s' % name)
        finally:
            if hold:
                try:
                    keep_awake.release()
                except Exception:
                    pass
    except Refused as exc:
        print('refused: %s' % exc)
        return 2
    for r in results:
        print(json.dumps({k: v for k, v in r.items() if k != 'would_run'}))
        if 'would_run' in r:
            print('would run: ' + ' '.join(r['would_run']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
