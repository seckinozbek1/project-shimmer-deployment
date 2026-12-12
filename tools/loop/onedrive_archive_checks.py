"""Proofs for tools/loop/onedrive_archive.py, on fixtures only: a fixture checkout and a fake rclone (a Python
script run as a real child process, storing "uploads" in a temporary folder) in a temporary folder; no network,
no real OneDrive, no real rclone, no real log. Each proof is run as built (passes), neutralised (must fail),
restored (passes). One line per proof is printed; a link kind this machine cannot create (a symbolic link
without the privilege, a junction off Windows) is printed as SKIP with its reason, never counted as proven.

    py -3.12 -X utf8 -B tools/loop/onedrive_archive_checks.py
"""
from __future__ import annotations

import base64
import contextlib
import datetime as dt
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import tarfile
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backup_coverage_checks as bcc  # noqa: E402 - its audit hook on opens
import onedrive_archive as od  # noqa: E402
import quickxor  # noqa: E402

PART = 'external/s05/RUN1'
NOW = dt.datetime(2026, 12, 10, 12, 0, 0).astimezone()
FOLDER = od.DEST + '/parts_20261210'
# fixture secrets, built at run time so no key-shaped literal sits in this file
ANT = 'sk-' + 'ant-' + 'F' * 30
REFRESH = 'M.Fixture' + 'r' * 40
SENTINEL = 'zq_inner_name'      # the drive-only fixtures' inner names carry it; nothing printed or logged may


def never_real_rclone():
    raise AssertionError('the proofs never resolve the real rclone')


od.rclone_exe = never_real_rclone

FAKE = r'''
import base64, json, os, sys
from pathlib import Path
sys.path.insert(0, os.environ['FAKE_QX_DIR'])
import quickxor
root = Path(os.environ['FAKE_RCLONE_ROOT'])
mode = os.environ.get('FAKE_RCLONE_MODE', '')
with open(root / 'calls.jsonl', 'a', encoding='utf-8') as f:
    f.write(json.dumps(sys.argv[1:]) + '\n')
args = sys.argv[1:]
if args[:2] == ['config', 'file']:       # a local call: only prints where the config file is
    conf = os.environ.get('FAKE_RCLONE_CONF', '')
    if not conf:
        sys.exit(9)
    print('Configuration file is stored at:'); print(conf); sys.exit(0)
if mode == 'down':                       # no network, an expired token: every call fails
    sys.stderr.write('token expired'); sys.exit(1)
if mode.startswith('stall_') and args[0] == mode[6:]:
    (root / 'stalled.pid').write_text(str(os.getpid()))
    import time; time.sleep(3600)        # never reads stdin, never answers
verb, flags, pos, i = args[0], {}, [], 1
while i < len(args):
    a = args[i]
    if a.startswith('--'):
        if a in ('--files-only', '--hash', '--recursive'):
            flags[a] = True; i += 1
        else:
            flags[a] = args[i + 1]; i += 2
    else:
        pos.append(a); i += 1
def local(remote):
    assert remote.startswith('od:')
    return root / 'store' / remote[3:]
if verb == 'rcat':
    data = sys.stdin.buffer.read()
    if int(flags['--size']) != len(data) or mode == 'rcat_fail':
        sys.exit(1)                      # OneDrive's upload session never completes: no file
    target = local(pos[0])
    if mode == 'tamper' and target.name.endswith('.tar.gz'):
        data = data[:-1] + bytes([data[-1] ^ 1])
    if mode == 'short' and target.name.endswith('.tar.gz'):
        data = data[:-1]
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    sys.exit(0)
if verb == 'lsjson':
    folder = local(pos[0])
    if not folder.is_dir():
        sys.stderr.write('directory not found'); sys.exit(3)
    out = []
    for p in sorted(folder.iterdir()):
        e = {'Path': p.name, 'Name': p.name, 'Size': p.stat().st_size, 'IsDir': False}
        if '--hash' in flags and mode != 'nohash':
            e['Hashes'] = {'quickxor': base64.b64decode(quickxor.reference(p.read_bytes())).hex()}
        out.append(e)
    sys.stdout.write(json.dumps(out)); sys.exit(0)
sys.exit(9)
'''


class Env:
    """A fixture checkout, paths and the fake rclone."""

    def __init__(self, base, mode=''):
        self.base = base
        self.main = base / 'main'
        run = self.main / 'external' / 's05' / 'RUN1'
        (run / 'sub').mkdir(parents=True)
        (self.main / 'docs' / 'loop' / 'private').mkdir(parents=True)
        (self.main / 'output').mkdir()
        rng = random.Random(7)
        self.content = {
            PART + '/result.json': json.dumps({'score': [rng.random() for _ in range(300)]}).encode(),
            PART + '/sub/blob.bin': rng.randbytes(60_000),
            PART + '/sub/notes.txt': ('evidence line\n' * 500).encode(),
        }
        for logical, data in self.content.items():
            (self.main / logical).write_bytes(data)
        os.link(run / 'sub' / 'blob.bin', run / 'sub' / 'blob_link.bin')       # a hard link: stored once
        self.content[PART + '/sub/blob_link.bin'] = self.content[PART + '/sub/blob.bin']
        self.paths = {'main': self.main, 'log': base / 'records' / 'backup_log.jsonl',
                      'manifests': base / 'manifests', 'extra': {}}
        self.root = base / 'fake'
        self.root.mkdir()
        script = self.root / 'rclone_fake.py'
        script.write_text(FAKE, encoding='utf-8')
        self.exe = [sys.executable, '-B', str(script)]
        os.environ['FAKE_RCLONE_ROOT'] = str(self.root)
        os.environ['FAKE_QX_DIR'] = str(Path(od.__file__).resolve().parent)
        os.environ['FAKE_RCLONE_MODE'] = mode

    def add_secrets(self):
        run = self.main / 'external' / 's05' / 'RUN1'
        secret = {'.env': 'X=1\n', 'api_key.txt': 'k\n', 'rclone.conf': '[od]\ntype = onedrive\n',
                  'id_ed25519': 'k\n', 'cert.pfx': 'k\n', 'session_token.json': '{}\n',
                  'notes_with_key.txt': 'see ' + ANT + '\n',
                  'auth_cache.json': json.dumps({'refresh_token': REFRESH}),
                  '.ssh/config': 'Host x\n', 'api_keys/readme.txt': 'nothing\n'}
        for rel, text in secret.items():
            (run / rel).parent.mkdir(parents=True, exist_ok=True)
            (run / rel).write_text(text, encoding='utf-8')
        return {PART + '/' + rel for rel in secret}

    def calls(self):
        p = self.root / 'calls.jsonl'
        return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()] if p.exists() else []

    def stored(self, remote):
        return (self.root / 'store' / remote[3:]).read_bytes()

    def log(self):
        return [json.loads(x) for x in self.paths['log'].read_text(encoding='utf-8').splitlines()]

    def archive(self, **kw):
        return od.archive_part(self.paths, PART, self.exe, now=NOW, sleep=lambda s: None, **kw)


def members_of(data):
    out = {}
    with tarfile.open(fileobj=io.BytesIO(gzip.decompress(data)), mode='r:') as tar:
        for m in tar.getmembers():
            out[m.name] = tar.extractfile(m).read() if m.isfile() else ('link', m.linkname)
    return out


def proof_stream_hashes_equal_archive_bytes(base):
    """The upload's SHA-256, MD5 and QuickXorHash (numpy) equal hashing the stored archive bytes (QuickXorHash by
    the byte-by-byte definition); rcat got the exact --size; the archive holds every file with its content (the
    hard link once); the manifest's member SHA-256s, the local copy and the remote copy agree; verified."""
    env = Env(base)
    line = env.archive()
    data = env.stored(line['file'])
    assert line['verified'] is True, line
    assert line['bytes'] == len(data) == line['size_pass_bytes'], (line['bytes'], len(data))
    assert line['sha256'] == hashlib.sha256(data).hexdigest() and line['md5'] == hashlib.md5(data).hexdigest()
    assert line['quickxor'] == base64.b64decode(quickxor.reference(data)).hex()
    assert data[4:8] == b'\0\0\0\0', 'the gzip header carries a time'
    rcat = [c for c in env.calls() if c[0] == 'rcat']
    assert len(rcat) == 2 and rcat[0][rcat[0].index('--size') + 1] == str(len(data)), rcat
    got = members_of(data)
    assert got[PART + '/sub/blob_link.bin'] == ('link', PART + '/sub/blob.bin'), got.keys()
    for logical, content in env.content.items():
        if logical != PART + '/sub/blob_link.bin':
            assert got[logical] == content, logical
    body = env.stored(line['manifest'])
    assert body == Path(line['manifest_local']).read_bytes()
    assert hashlib.sha256(body).hexdigest() == line['manifest_sha256']
    entries = {e['path']: e for e in json.loads(body)['entries']}
    assert set(entries) == set(env.content)
    for logical, content in env.content.items():
        assert entries[logical]['sha256'] == hashlib.sha256(content).hexdigest(), logical
        assert entries[logical]['size'] == len(content)
    for chunk in (1, 7, 159, 160, 161, 4096):          # the numpy fold equals the definition at any chunking
        h, head = quickxor.QuickXor(), data[:5000]
        for i in range(0, len(head), chunk):
            h.update(head[i:i + chunk])
        assert h.b64() == quickxor.reference(head), chunk
    assert env.log()[-1]['verified'] is True and env.log()[-1]['tool'] == 'onedrive_archive'


def proof_credentials_never_included(base):
    """Credential names, credential folders and files holding a key body or an OAuth token are left out by
    path; no secret byte is in the uploaded archive or the manifest; the rest is archived."""
    env = Env(base)
    secrets = env.add_secrets()
    line = env.archive()
    data = gzip.decompress(env.stored(line['file']))
    names = set(members_of(env.stored(line['file'])))
    assert not names & secrets, names & secrets
    assert secrets <= set(line['left_out']), secrets - set(line['left_out'])
    for needle in (ANT, REFRESH, '[od]', 'Host x'):
        assert needle.encode() not in data, needle
        assert needle.encode() not in env.stored(line['manifest']), needle
    assert set(env.content) <= names and line['verified'] is True


def proof_verification_fails_on_mismatch(base):
    """A stored archive one byte short (size) or with one byte changed (QuickXorHash), and a listing with no
    hash, each give verified false in the log line; never true."""
    for mode in ('short', 'tamper', 'nohash'):
        sub = base / mode
        sub.mkdir()
        env = Env(sub, mode=mode)
        line = env.archive()
        assert line['verified'] is False, (mode, line)
        assert env.log()[-1]['verified'] is False
        if mode == 'short':
            assert line['remote_bytes'] == line['bytes'] - 1
        if mode == 'tamper':
            assert line['remote_bytes'] == line['bytes'] and line['remote_quickxor'] != line['quickxor']
    os.environ['FAKE_RCLONE_MODE'] = ''


def proof_only_allowed_rclone_calls(base):
    """Every verb but rcat, lsjson, lsf, hashsum and size is refused before rclone starts; so are unknown flags,
    a debug log level, a remote outside DEST, a path that climbs, rcat without --size or onto another name; an
    existing remote name refuses the part with no upload."""
    env = Env(base)
    bad = [['delete', FOLDER], ['deletefile', FOLDER + '/a.tar.gz'], ['purge', od.DEST], ['sync', 'x', od.DEST],
           ['move', 'x', od.DEST], ['moveto', 'x', FOLDER + '/a.tar.gz'], ['copy', 'x', od.DEST],
           ['copyto', 'x', FOLDER + '/a.tar.gz'], ['rmdir', FOLDER], ['rmdirs', od.DEST], ['cleanup', od.DEST],
           ['config', 'show'], ['dedupe', od.DEST], ['touch', FOLDER + '/a'], ['mkdir', FOLDER], ['backend', 'x'],
           ['lsjson', 'od:other'], ['lsjson', od.DEST + '/../x'], ['lsjson', 'gd:Shimmer-backup/laptop-parts'],
           ['lsjson', '--delete-after', FOLDER], ['lsjson', '-v', FOLDER], ['lsjson', '--log-level', 'DEBUG', FOLDER],
           ['lsjson', FOLDER, FOLDER], ['rcat', FOLDER + '/a.tar.gz'], ['rcat', '--size', '1', od.DEST + '/a.tar.gz'],
           ['rcat', '--size', '1', FOLDER + '/a.txt'], ['rcat', '--size', 'x', FOLDER + '/a.tar.gz']]
    for args in bad:
        try:
            od.rclone_run(env.exe, args)
        except od.Refused:
            continue
        raise AssertionError('admitted: %s' % args)
    assert env.calls() == [], env.calls()
    assert od.rclone_run(env.exe, ['lsjson', '--files-only', FOLDER]).returncode == 3
    stem = PART.replace('/', '__') + '__' + NOW.strftime('%Y%m%d-%H%M%S')
    target = env.root / 'store' / FOLDER[3:] / (stem + '.tar.gz')
    target.parent.mkdir(parents=True)
    target.write_bytes(b'old')
    try:
        env.archive()
    except od.Refused as exc:
        assert 'nothing is overwritten' in str(exc)
    else:
        raise AssertionError('an existing remote name was written')
    assert target.read_bytes() == b'old' and not [c for c in env.calls() if c[0] == 'rcat']


def proof_dry_run_reads_and_hashes_nothing(base):
    """--dry-run gives the part's file count and bytes from a stat-only walk: no hash object is made, no key
    scan reads a file, no child process starts, nothing is logged."""
    env = Env(base)
    env.add_secrets()
    files, links, left = od.gather_part(env.paths, PART, scan=False)     # gather's own answer, for comparison
    facts, links2, left2 = od.dry_count(env.paths, PART)
    assert facts == od.file_facts(files) and links == links2 and sorted(left) == sorted(left2), (facts, left2)

    def boom(*a, **k):
        raise AssertionError('called in a dry run')

    saved = [(hashlib, 'sha256'), (hashlib, 'md5'), (hashlib, 'sha1'), (quickxor, 'QuickXor'),
             (od.ap, 'key_body'), (od.cov, 'blob_id'), (subprocess, 'Popen'), (subprocess, 'run')]
    old = [getattr(o, n) for o, n in saved]
    out = io.StringIO()
    try:
        for o, n in saved:
            setattr(o, n, boom)
        with contextlib.redirect_stdout(out):
            code = od.main(['--dry-run', PART, '--main', str(env.main), '--log', str(env.paths['log']),
                            '--manifests', str(env.paths['manifests'])])
    finally:
        for (o, n), v in zip(saved, old):
            setattr(o, n, v)
    lines = [json.loads(x) for x in out.getvalue().splitlines()]
    assert code == 0, out.getvalue()
    row = lines[0]
    assert row['part'] == PART and row['files'] == len(env.content) + 2, row   # two key-body files: no scan
    assert row['bytes'] == sum(os.path.getsize(env.main / p) for p in list(env.content) + [
        PART + '/notes_with_key.txt', PART + '/auth_cache.json']), row
    assert row['left_out'] == 8 and row['key_scan'] == 'not run in a dry run', row
    assert 'dry_run_total' in lines[-1] and not env.paths['log'].exists() and env.calls() == []


def proof_unchanged_part_skipped(base):
    """A part whose files equal its newest verified upload is skipped (no rclone write); a changed file or
    --force uploads a new, differently named archive; nothing earlier is touched."""
    env = Env(base)
    first = env.archive()
    assert first['verified'] is True
    again = od.archive_part(env.paths, PART, env.exe, now=NOW.replace(hour=13), sleep=lambda s: None)
    assert again.get('skipped', '').startswith('unchanged since'), again
    assert len([c for c in env.calls() if c[0] == 'rcat']) == 2
    note = env.main / PART / 'sub' / 'notes.txt'
    note.write_bytes(note.read_bytes() + b'one more line\n')
    third = od.archive_part(env.paths, PART, env.exe, now=NOW.replace(hour=14), sleep=lambda s: None)
    assert third['verified'] is True and third['file'] != first['file']
    assert env.stored(first['file']) and len([c for c in env.calls() if c[0] == 'rcat']) == 4


def roles_env(base):
    """A fixture checkout with a roles root beside it, declared by the shipped config/backup_extra_roots.json: a
    negotiation set with one text, an answer key, a credential file and a file holding a key, and a role folder declared
    out of scope. Every inner name but .env carries SENTINEL."""
    env = Env(base)
    roles = base / 'roles_root'
    put(roles / 'N' / 'set1' / (SENTINEL + '_t1.txt'), b'negotiation text\n')
    put(roles / 'N' / 'set1' / (SENTINEL + '_answer_key.json'), b'{"k": 1}\n')
    put(roles / 'N' / 'set1' / '.env', b'NAME=value\n')
    put(roles / 'N' / 'set1' / (SENTINEL + '_k.txt'), ('a line with ' + ANT + '\n').encode())
    put(roles / '_xfer' / 'B' / (SENTINEL + '_hidden.txt'), b'role B\n')
    env.paths['extra'] = od.cov.extra_roots(env.main, environ={'SHIMMER_ROLES_ROOT': str(roles)})
    return env, roles


@contextlib.contextmanager
def roles_run(env, roles):
    """run(*extra) runs the whole tool on the negotiation set and returns (exit code, everything it showed): the
    printed lines and every file of the records and guards folders (the manifest copies, which name the members
    by design, lie elsewhere), as one text."""
    old = os.environ.get('SHIMMER_ROLES_ROOT')
    os.environ['SHIMMER_ROLES_ROOT'] = str(roles)

    def run_part(*extra):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = od.main(['roles/N/set1', '--main', str(env.main), '--log', str(env.paths['log']), '--manifests',
                            str(env.paths['manifests']), *extra], sleep=lambda s: None)
        kept = [p for d in (env.paths['log'].parent, priv) if d.is_dir() for p in sorted(d.rglob('*')) if p.is_file()]
        return code, out.getvalue() + ''.join(
            '%s\n%s\n' % (p.name, '' if p.name == 'od.lock' else p.read_text(encoding='utf-8', errors='replace'))
            for p in kept)
    try:
        with guarded(env) as priv:
            yield run_part
    finally:
        os.environ.pop('SHIMMER_ROLES_ROOT') if old is None else os.environ.update(SHIMMER_ROLES_ROOT=old)


def named(text):
    """What of a drive-only part's inside a shown text names: never any."""
    return [n for n in (SENTINEL, 'answer_key') if n in text]


def proof_drive_only_part_counts_only(base):
    """Operator, 16 November 2026 20:41: a whole run on a drive-only part (a negotiation set) writes counts, sizes
    and hashes only into the printed lines, the log, the trace, ALERT.md and every other file of the records folder,
    never a name inside the part; the archive holds the one ordinary file; backup_coverage then counts the part
    COVERED, its left-out files excluded."""
    env, roles = roles_env(base)
    (base / 'outside_r').mkdir()
    skip = make_junction(roles / 'N' / 'set1' / (SENTINEL + '_link'), base / 'outside_r')
    try:
        with roles_run(env, roles) as run_part:
            code, dry = run_part('--dry-run')
            assert code == 0 and 'left_out_counts' in dry, dry
            code, shown = run_part()
            assert code == 0, code
            line = env.log()[-1]
    finally:
        if not skip:
            os.rmdir(roles / 'N' / 'set1' / (SENTINEL + '_link'))       # the link alone, never its target
    for word in ('backup_log.jsonl', 'onedrive_archive_scans.json', 'mechanism_trace.jsonl', 'ALERT.md'):
        assert word in shown, 'not read: ' + word
    assert not named(dry + shown), named(dry + shown)
    assert line['verified'] is True and line['drive_only'] is True and line['files'] == 1, line
    assert line['left_out_counts'] == {'declared out of scope': 1, 'credential name': 1, 'key pattern': 1}, line
    assert line['links_not_followed'] == (0 if skip else 1) and 'links' not in line and 'left_out' not in line, line
    assert set(members_of(env.stored(line['file']))) == {'roles/N/set1/%s_t1.txt' % SENTINEL}
    env.paths['log'].write_text(json.dumps(line) + '\n', encoding='utf-8')
    paths = dict(env.paths, repo=base / 'no_repo', drive=base / 'no_drive')
    row = {r['part']: r for r in od.cov.coverage(paths)['parts']}['roles/N/set1']
    assert row['status'] == 'COVERED' and row['covered_by'] == 'OneDrive' and row['excluded_count'] == 2, row['status']
    return ['SKIP directory junction: ' + skip] if skip else []


def proof_drive_only_failure_names_no_file(base):
    """A run on a drive-only part that fails on one of its files names none, in any line or record: a file changed
    between the passes; a file that cannot be read in the size or upload pass (archive_part's own log line); a file
    that cannot be read in the key scan (the parts loop's trace and alert). An OSError's message names its file."""
    def unreadable(disk):
        raise PermissionError(13, 'Permission denied', str(disk))

    def changed(logical):
        raise od.Changed(logical)
    cases = {'changed': ('check_member', lambda logical, disk, *a, **k: changed(logical)),
             'pass': ('check_member', lambda logical, disk, *a, **k: unreadable(disk)),
             'scan': ('scan_file', lambda disk, *a, **k: unreadable(disk))}
    said, leaks = {}, {}
    for case, (name, value) in cases.items():
        sub = base / case
        sub.mkdir()
        env, roles = roles_env(sub)
        with roles_run(env, roles) as run_part:
            restore = patch_attr(od, name, value)()
            try:
                code, shown = run_part('--force')
            finally:
                restore()
            assert code == 1, (case, code)
            said[case], leaks[case] = shown, named(shown)
    assert not any(leaks.values()), leaks
    assert 'a file changed after its key scan' in said['changed'] and all(
        'PermissionError' in said[c] for c in ('pass', 'scan')), 'the failures were not reached'


def proof_drive_only_declared_names_never_opened(base):
    """Operator, 16 November 2026 20:41: archiving a drive-only part never lists, stats or opens a name the
    declaration puts out of scope (an answer key, a role folder), and the archive holds none. Opens are seen by
    backup_coverage_checks' audit hook (so a Path.read_bytes too), the rest by wrapping what asks the system."""
    env, roles = roles_env(base)
    touched = []
    spied = [(os, n) for n in ('scandir', 'listdir', 'stat', 'lstat')]
    spied += [(os.path, n) for n in ('islink', 'isdir', 'isfile', 'exists')]
    real = [getattr(o, n) for o, n in spied]

    def spy(fn):
        def call(p='.', *a, **k):
            touched.append(os.path.normcase(str(p)))
            return fn(p, *a, **k)
        return call
    for (o, n), fn in zip(spied, real):
        setattr(o, n, spy(fn))
    try:
        with bcc.Watching(roles) as opened:
            line = od.archive_part(env.paths, 'roles/N/set1', env.exe, now=NOW, sleep=lambda s: None)
            files, links, left = od.gather_part(env.paths, 'roles/_xfer/B')
            role = od.archive_part(env.paths, 'roles/_xfer/B', env.exe, now=NOW, sleep=lambda s: None)
    finally:
        for (o, n), fn in zip(spied, real):
            setattr(o, n, fn)
    out_of_scope = os.path.normcase(str(roles / '_xfer' / 'B'))
    bad = {what: sum(1 for p in seen if 'answer_key' in Path(p).name or p == out_of_scope
                     or p.startswith(out_of_scope + os.sep)) for what, seen in (('asked', touched), ('opened', opened))}
    assert not any(bad.values()), bad
    for what, seen in (('asked', touched), ('opened', opened)):
        assert any(Path(p).name == SENTINEL + '_t1.txt' for p in seen), 'the spy saw nothing: ' + what
    assert set(members_of(env.stored(line['file']))) == {'roles/N/set1/%s_t1.txt' % SENTINEL}
    assert files == [] and links == [] and left == [('roles/_xfer/B', 'declared out of scope')], (len(files), len(left))
    assert role.get('skipped') == 'no file to archive', role
    entries = json.loads(Path(line['manifest_local']).read_text(encoding='utf-8'))['entries']
    assert [e['path'] for e in entries] == ['roles/N/set1/%s_t1.txt' % SENTINEL], len(entries)


def proof_keep_report_deletes_nothing(base):
    """The keep-last-N report names the verified archives of a part older than its newest N, from the log alone: no
    rclone call, no local deletion; an unverified line is not counted."""
    env = Env(base)
    files = [od.archive_part(env.paths, PART, env.exe, now=NOW + dt.timedelta(seconds=i), force=True,
                             sleep=lambda s: None)['file'] for i in range(4)]
    with open(env.paths['log'], 'a', encoding='utf-8') as f:
        f.write(json.dumps(dict(env.log()[-1], verified=False, file='od:unverified',
                                time=(NOW + dt.timedelta(seconds=9)).isoformat())) + '\n')
    calls, real = len(env.calls()), (os.remove, os.unlink)

    def refuse(*a, **k):
        raise AssertionError('the keep report tried to delete')
    os.remove = os.unlink = refuse
    try:
        report = od.keep_report(env.paths, 2)
    finally:
        os.remove, os.unlink = real
    assert report == [(PART, [files[1], files[0]])], report
    assert len(env.calls()) == calls and all(env.stored(f) for f in files)


def proof_part_listing_matches_coverage(base):
    """--all lists its parts from top-level folder listings only; the parts it would archive are exactly those
    backup_coverage's own stat walk finds (loose files, external/s05 split, a regenerable folder and its
    declared drive-only part, __pycache__ left out), and every part's irreplaceable reason agrees on prefixes."""
    env = Env(base)
    m = env.main
    for rel in ('docs/loop/private/a.jsonl', 'docs/loop/private/panel/p.json', 'output/runs/r1/x.json',
                'output/cloud_wheels/other/w.whl', 'output/cloud_wheels/keep/w.whl', 'output/top.txt',
                'external/gate_prep1/f.npy', 'external/s05/loose.json', 'external/s05/__pycache__/c.pyc',
                'external/__pycache__/d.pyc', 'external/s05/RUN2/deep/e.json'):
        (m / rel).parent.mkdir(parents=True, exist_ok=True)
        (m / rel).write_bytes(b'x')
    env.paths['extra'] = {'roots': [], 'parts': [{'part': 'output/cloud_wheels/keep', 'irreplaceable': 'wheels'}],
                          'spec': {}}
    cheap = od.list_parts(env.paths)
    walked = od.part_rows(env.paths)
    take = lambda rows: {p: r['irreplaceable'] for p, r in rows.items() if not r['excluded']}  # noqa: E731
    assert take(cheap) == take(walked), (take(cheap), take(walked))
    assert 'external/s05/RUN1' in take(cheap) and 'output/cloud_wheels/keep' in take(cheap)
    assert 'external/s05/__pycache__' not in take(cheap) and 'output/cloud_wheels' not in take(cheap)


def run_dir(env):
    return env.main / 'external' / 's05' / 'RUN1'


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def zip_bytes(members, method=None):
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', compression=method or zipfile.ZIP_DEFLATED) as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return buf.getvalue()


def tar_bytes(members, gz=False):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz' if gz else 'w') as tf:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def proof_key_scan_whole_file_streaming_utf16(base):
    """Every file is scanned whatever its size, in bounded memory: a key at the end of a 6 MiB file, keys across
    the first and the third window boundary, UTF-16 LE and BE text with a byte order mark and UTF-16 LE text at
    an odd offset inside binary bytes are each left out as 'key pattern'; clean big, clean UTF-16 files are kept;
    the part line counts the scan by reason; peak scan memory is the same for an 8 MiB and a 40 MiB file (within
    1 MiB) and under 24 MiB."""
    import codecs
    import tracemalloc
    env = Env(base)
    run, rng, chunk = run_dir(env), random.Random(11), od.SCAN_CHUNK
    blob = {'k_big_tail.bin': rng.randbytes(6 << 20) + b' ' + ANT.encode() + b'\n',
            'k_edge1.txt': b'a' * (chunk - 10) + b' ' + ANT.encode() + b' ' + b'b' * 100,
            'k_edge3.bin': rng.randbytes(3 * chunk - 12) + b' ' + ANT.encode() + b' ' + rng.randbytes(500),
            'k_u16le.txt': codecs.BOM_UTF16_LE + ('note: ' + ANT + '\n').encode('utf-16-le'),
            'k_u16be.txt': codecs.BOM_UTF16_BE + ('note: ' + ANT + '\n').encode('utf-16-be'),
            'k_u16_in_bin.dat': rng.randbytes(1001) + json.dumps({'refresh_token': REFRESH}).encode('utf-16-le')
            + rng.randbytes(999)}
    clean = {'big_clean.bin': rng.randbytes(7 << 20),
             'u16_clean.txt': codecs.BOM_UTF16_LE + 'plain words only\n'.encode('utf-16-le')}
    for name, data in list(blob.items()) + list(clean.items()):
        put(run / name, data)
    line = env.archive()
    names = set(members_of(env.stored(line['file'])))
    bad = {PART + '/' + n for n in blob}
    assert bad <= set(line['left_out']), bad - set(line['left_out'])
    assert not bad & names and {PART + '/' + n for n in clean} <= names, names
    ks = line['key_scan']
    assert ks['left_out'] == {'key pattern': len(blob)}, ks
    assert ks['files_scanned'] == len(blob) + len(clean) + len(env.content), ks
    assert ks['bytes_scanned'] >= (6 << 20) + (7 << 20), ks
    assert line['verified'] is True
    pats = od.ap.strict_patterns() + od.EXTRA_PATTERNS
    od.scan_file(run / 'u16_clean.txt', pats)          # one-time tables (fold_table) built outside the measure
    peaks = []
    for mib in (8, 40):
        big = base / ('mem%d.bin' % mib)
        big.write_bytes(rng.randbytes(mib << 20))
        tracemalloc.start()
        try:
            why, digest, _ = od.scan_file(big, pats)
            peaks.append(tracemalloc.get_traced_memory()[1])
        finally:
            tracemalloc.stop()
        assert why == '' and digest == hashlib.sha256(big.read_bytes()).hexdigest()
    assert peaks[1] - peaks[0] < 1 << 20 and peaks[1] < 24 << 20, peaks     # per-window buffers, not file size


def proof_nested_archives_scanned_or_left_out(base):
    """Members of zip (and docx), tar, tar.gz, gzip and xz files are scanned, also a zip inside a tar.gz; a key in
    any member leaves the file out; clean archives, a clean nested one too, are kept. An encrypted zip, a 7z, a
    rar, a broken zip, archives nested deeper than the bound and an unreadable file are left out, each counted
    by its reason; nothing is uploaded unscanned."""
    import lzma
    import zipfile
    env = Env(base)
    run = run_dir(env)
    k = ('x = 1\n' + ANT + '\n').encode()
    enc = bytearray(zip_bytes({'a.txt': b'clean text'}, zipfile.ZIP_STORED))
    enc[6] |= 1
    cd = bytes(enc).find(b'PK\x01\x02')
    enc[cd + 8] |= 1
    deep = b'clean inside'
    for i in range(5):
        deep = zip_bytes({'level%d%s' % (i, '.zip' if i else '.txt'): deep})
    expect = {
        'k_in.zip': 'key pattern', 'k_report.docx': 'key pattern', 'k_in.tar': 'key pattern',
        'k_in.tar.gz': 'key pattern', 'k_note.txt.gz': 'key pattern', 'k_note.txt.xz': 'key pattern',
        'k_nested.tar.gz': 'key pattern', 'locked.zip': 'encrypted archive',
        'pack.7z': 'archive format not inspectable', 'pack.rar': 'archive format not inspectable',
        'broken.zip': 'archive unreadable', 'deep.zip': 'nested archives too deep', 'no_read.json': 'unreadable'}
    files = {
        'k_in.zip': zip_bytes({'inner/n.txt': k * 50}),
        'k_report.docx': zip_bytes({'[Content_Types].xml': b'<Types/>',
                                    'word/document.xml': json.dumps({'refresh_token': REFRESH}).encode()}),
        'k_in.tar': tar_bytes({'d/n.txt': k}),
        'k_in.tar.gz': tar_bytes({'d/n.txt': k * 20}, gz=True),
        'k_note.txt.gz': gzip.compress(k * 30, mtime=0),
        'k_note.txt.xz': lzma.compress(k * 30),
        'k_nested.tar.gz': tar_bytes({'pack/inner.zip': zip_bytes({'n.txt': k * 40})}, gz=True),
        'locked.zip': bytes(enc),
        'pack.7z': b"7z\xbc\xaf'\x1c" + bytes(200), 'pack.rar': b'Rar!\x1a\x07\x00' + bytes(200),
        'broken.zip': b'PK\x03\x04' + bytes(range(256)) * 3, 'deep.zip': deep, 'no_read.json': b'{}',
        'clean.zip': zip_bytes({'a.txt': b'plain ' * 2000}),
        'clean_nested.tar.gz': tar_bytes({'p/inner.zip': zip_bytes({'a.txt': b'plain ' * 500}),
                                          'p/b.txt': b'more plain'}, gz=True),
        'clean.tar': tar_bytes({'c.txt': b'plain'})}
    for name, data in files.items():
        put(run / name, data)
    real_open = od.open_for_scan

    def deny(disk):
        if Path(disk).name == 'no_read.json':
            raise PermissionError(13, 'fixture: denied')
        return real_open(disk)

    od.open_for_scan = deny
    try:
        line = env.archive()
    finally:
        od.open_for_scan = real_open
    names = set(members_of(env.stored(line['file'])))
    for name, why in expect.items():
        assert PART + '/' + name in line['left_out'] and PART + '/' + name not in names, (name, why)
    counts = {}
    for why in expect.values():
        counts[why] = counts.get(why, 0) + 1
    assert line['key_scan']['left_out'] == counts, (line['key_scan'], counts)
    assert {PART + '/' + n for n in ('clean.zip', 'clean_nested.tar.gz', 'clean.tar')} <= names, names
    assert line['key_scan']['archives_opened'] >= 10 and line['verified'] is True, line['key_scan']
    assert ANT.encode() not in gzip.decompress(env.stored(line['file']))


def make_junction(link, target):
    if os.name != 'nt':
        return 'not Windows: no directory junction'
    done = subprocess.run(['cmd', '/c', 'mklink', '/J', str(link), str(target)], capture_output=True,
                          stdin=subprocess.DEVNULL, creationflags=od.cov.no_window())
    return '' if done.returncode == 0 and os.path.isjunction(link) else 'mklink /J exit %d' % done.returncode


def proof_links_never_followed(base):
    """A symbolic link to a file, a symbolic link to a folder and a directory junction inside the part point at
    marked files outside it: none of the marked bytes and no name at or below a link is in the archive, the
    walk never enters the junction, every link is listed and counted as not followed (also by the dry run). A
    hard link is the file itself: with no rule it is archived (a twin inside the part as one tar hard link), and
    a size-and-links rule leaves every name of a hard-linked file out while a single-link file stays.
    Returns SKIP notes for link kinds this machine cannot create."""
    env = Env(base)
    run, outside, skips = run_dir(env), env.main / 'outside_area', []
    m1, m2 = b'OUTSIDE-FILE-MARKER-' + b'q' * 20, b'OUTSIDE-FOLDER-MARKER-' + b'w' * 20
    put(outside / 'target.txt', m1)
    put(outside / 'folder' / 'inner.txt', m2)
    put(outside / 'twin.bin', b't' * 5000)
    links = {}
    try:
        os.symlink(outside / 'target.txt', run / 'file_link.txt')
        links['file_link.txt'] = 'symlink to a file'
    except OSError as exc:
        skips.append('symlink to a file: %s' % type(exc).__name__)
    try:
        os.symlink(outside / 'folder', run / 'folder_link', target_is_directory=True)
        links['folder_link'] = 'symlink to a folder'
    except OSError as exc:
        skips.append('symlink to a folder: %s' % type(exc).__name__)
    why = make_junction(run / 'junction', outside / 'folder')
    if why:
        skips.append('directory junction: ' + why)
    else:
        links['junction'] = 'junction'
    assert 'junction' in links or os.name != 'nt', skips
    try:
        return links_case(env, run, outside, links, skips, m1, m2)
    finally:                                   # each link removed as a link, before the temporary folder goes
        for name in links:
            (os.unlink if name == 'file_link.txt' else os.rmdir)(run / name)
        assert all(p.exists() for p in (outside / 'target.txt', outside / 'folder' / 'inner.txt'))


def links_case(env, run, outside, links, skips, m1, m2):
    os.link(outside / 'twin.bin', run / 'hard.bin')
    entered = []
    real_scandir = os.scandir

    def watch(path='.'):
        entered.append(os.path.normcase(os.path.abspath(path)))
        return real_scandir(path)

    os.scandir = watch
    try:
        line = env.archive()
    finally:
        os.scandir = real_scandir
    data = gzip.decompress(env.stored(line['file']))
    names = set(members_of(env.stored(line['file'])))
    for name in links:
        logical = PART + '/' + name
        assert logical in line['links'], (logical, line['links'])
        assert not any(n == logical or n.startswith(logical + '/') for n in names), names
    assert line['links_not_followed'] == len(links) and m1 not in data and m2 not in data
    for name in ('junction', 'folder_link'):
        assert os.path.normcase(os.path.abspath(run / name)) not in entered, name
    facts, dlinks, _ = od.dry_count(env.paths, PART)
    assert sorted(dlinks) == sorted(PART + '/' + n for n in links), dlinks
    got = members_of(env.stored(line['file']))
    assert got[PART + '/hard.bin'] == b't' * 5000
    assert got[PART + '/sub/blob_link.bin'] == ('link', PART + '/sub/blob.bin')
    rule = [{'id': 'fixture-hard-linked', 'min_bytes': 1000, 'min_links': 2}]
    real_rules = od.cov.archive_exclusions
    od.cov.archive_exclusions = lambda path=None: rule
    try:
        files, _, left = od.gather_part(env.paths, PART, scan=False)
    finally:
        od.cov.archive_exclusions = real_rules
    held = {lg for lg, why in left if why == 'declared regenerable (fixture-hard-linked)'}
    assert held == {PART + '/hard.bin', PART + '/sub/blob.bin', PART + '/sub/blob_link.bin'}, held
    assert PART + '/sub/notes.txt' in {lg for lg, _ in files}
    return ['SKIP ' + s for s in skips]


def current_facts(env):
    files, _, _ = od.gather_part(env.paths, PART, scan=False)
    return od.file_facts(files)


def proof_unchanged_reads_newest_verified_only(base):
    """The unchanged skip compares with the newest VERIFIED upload only: after a change, a newer unverified upload
    of the new state does not make the part skip (it uploads again), and a still newer unverified line with an
    old manifest does not stop a skip. A changed size (time kept), a changed time (bytes kept), an added file and
    a removed file each make the part not unchanged; undoing each makes it unchanged again."""
    env = Env(base)
    at = lambda h: od.archive_part(env.paths, PART, env.exe, now=NOW.replace(hour=h), sleep=lambda s: None)  # noqa
    v1 = at(10)
    assert v1['verified'] is True and at(11).get('skipped', '').startswith('unchanged since'), 'no skip'
    note = run_dir(env) / 'sub' / 'notes.txt'
    note.write_bytes(note.read_bytes() + b'changed\n')
    os.environ['FAKE_RCLONE_MODE'] = 'tamper'
    u2 = at(12)
    os.environ['FAKE_RCLONE_MODE'] = ''
    assert u2['verified'] is False and u2.get('manifest_local'), u2
    v3 = at(13)
    assert not v3.get('skipped') and v3['verified'] is True, v3
    fake = dict(v1, time=NOW.replace(hour=20).isoformat(), verified=False, file=v1['file'])
    with open(env.paths['log'], 'a', encoding='utf-8') as f:
        f.write(json.dumps(fake) + '\n')
    assert od.unchanged_since(env.paths, PART, current_facts(env)) == v3['file']
    assert at(14)['skipped'] == 'unchanged since %s' % v3['file']
    st = os.stat(note)

    def same():
        return od.unchanged_since(env.paths, PART, current_facts(env)) == v3['file']

    body = note.read_bytes()
    note.write_bytes(body + b'x')
    os.utime(note, ns=(st.st_atime_ns, st.st_mtime_ns))
    assert not same(), 'size change'
    note.write_bytes(body)
    os.utime(note, ns=(st.st_atime_ns, st.st_mtime_ns))
    assert same()
    os.utime(note, ns=(st.st_atime_ns, st.st_mtime_ns + 5_000_000_000))
    assert not same(), 'time change'
    os.utime(note, ns=(st.st_atime_ns, st.st_mtime_ns))
    assert same()
    added = run_dir(env) / 'added.txt'
    added.write_bytes(b'new')
    assert not same(), 'added file'
    os.replace(added, base / 'added_away.txt')
    assert same()
    os.replace(note, base / 'notes_away.txt')
    assert not same(), 'removed file'
    os.replace(base / 'notes_away.txt', note)
    assert same()
    os.utime(note, ns=(st.st_atime_ns, st.st_mtime_ns + 7_000_000_000))
    v4 = at(15)
    assert not v4.get('skipped') and v4['verified'] is True, v4


def proof_change_between_passes_fails(base):
    """A file changed between the size pass and the upload (one byte flipped with size and time kept, or bytes
    appended), or between its key scan and the size pass, fails the part: logged verified false with the
    change named, the rcat is killed so no archive and no manifest is stored, no manifest copy is written, and
    no line of the log is verified."""
    cases = {
        'flip_after_size_pass': ('measure', 'sub/blob.bin', 'flip'),
        'append_after_size_pass': ('measure', 'sub/notes.txt', 'append'),
        'flip_after_scan': ('gather_part', 'result.json', 'flip'),
    }
    for case, (where, rel, how) in cases.items():
        sub = base / case
        sub.mkdir()
        env = Env(sub)
        target = run_dir(env) / rel

        def mutate():
            st = os.stat(target)
            data = bytearray(target.read_bytes())
            if how == 'flip':
                data[len(data) // 2] ^= 0xFF
                target.write_bytes(bytes(data))
                os.utime(target, ns=(st.st_atime_ns, st.st_mtime_ns))
            else:
                target.write_bytes(bytes(data) + b'appended\n')

        real = getattr(od, where)

        def hooked(*a, **k):
            out = real(*a, **k)
            mutate()
            return out

        setattr(od, where, hooked)
        try:
            line = env.archive()
        finally:
            setattr(od, where, real)
        assert line['verified'] is False, (case, line)
        assert line.get('error', '').startswith('a file changed after its key scan'), (case, line.get('error'))
        assert not any(ln.get('verified') for ln in env.log()) and env.log()[-1]['verified'] is False
        assert not (env.root / 'store' / line['file'][3:]).exists(), case
        assert not (env.root / 'store' / line['manifest'][3:]).exists(), case
        assert 'manifest_local' not in line and not env.paths['manifests'].exists(), case
        rcats = [c for c in env.calls() if c[0] == 'rcat']
        assert len(rcats) == (0 if where == 'gather_part' else 1), (case, rcats)


def proof_manifest_sha_equals_tar_member_bytes(base):
    """Every manifest entry's SHA-256 and size equal the bytes of that member in the uploaded tar stream, in the
    stream's order (a hard-link member carries its target's SHA-256)."""
    env = Env(base)
    line = env.archive()
    entries = json.loads(env.stored(line['manifest']))['entries']
    order, digests, sizes = [], {}, {}
    with tarfile.open(fileobj=io.BytesIO(gzip.decompress(env.stored(line['file']))), mode='r:') as tar:
        for m in tar.getmembers():
            order.append(m.name)
            if m.isfile():
                body = tar.extractfile(m).read()
                digests[m.name], sizes[m.name] = hashlib.sha256(body).hexdigest(), len(body)
            else:
                assert m.islnk(), m.name
                digests[m.name], sizes[m.name] = digests[m.linkname], sizes[m.linkname]
    assert [e['path'] for e in entries] == order, order
    for e in entries:
        assert e['sha256'] == digests[e['path']] and e['size'] == sizes[e['path']], e['path']
    assert line['verified'] is True


@contextlib.contextmanager
def guarded(env, ram=8.0, disk=500 * 2 ** 30, pause_free=500 * 2 ** 30):
    """The run guards' shared files moved into the fixture (trace, ALERT.md, alert state, lock), RAM and disk
    readings set, mechanism_common's sleep a no-op, rclone_exe the fake: no real record is touched."""
    import types
    priv = env.base / 'private'
    priv.mkdir(exist_ok=True)
    swaps = [(od.mc, 'TRACE', priv / 'mechanism_trace.jsonl'), (od.mc, 'ALERT', priv / 'ALERT.md'),
             (od.mc, 'ALERT_STATE', priv / 'alert_state.json'), (od, 'lock_file', lambda: priv / 'od.lock'),
             (od.mc, 'free_ram_gib', lambda: ram), (od.ap, 'free_disk', lambda: disk),
             (od.ap, 'read_disk_free', lambda d: pause_free), (od, 'rclone_exe', lambda: env.exe),
             (od.mc, 'time', types.SimpleNamespace(sleep=lambda s: None, time=__import__('time').time))]
    old = [getattr(o, n) for o, n, _ in swaps]
    env_old = {k: os.environ.get(k) for k in ('SHIMMER_CONFIG_PATH', 'FAKE_RCLONE_CONF')}
    os.environ['SHIMMER_CONFIG_PATH'] = str(env.base / 'no_key_config' / 'config.py')    # never the real one
    os.environ.pop('FAKE_RCLONE_CONF', None)
    for o, n, v in swaps:
        setattr(o, n, v)
    try:
        yield priv
    finally:
        for (o, n, _), v in zip(swaps, old):
            setattr(o, n, v)
        for k, v in env_old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        od.KNOWN_NEEDLES[:] = []


def remote_calls(env):
    """The fake rclone's calls that would reach OneDrive (the local `config file` call left out)."""
    return [c for c in env.calls() if c[:2] != ['config', 'file']]


def main_run(env, *extra):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = od.main([PART, '--main', str(env.main), '--log', str(env.paths['log']), '--manifests',
                        str(env.paths['manifests']), *extra], sleep=lambda s: None)
    return code, [json.loads(x) for x in out.getvalue().splitlines()]


def traced(priv):
    p = priv / 'mechanism_trace.jsonl'
    return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()] if p.exists() else []


def alert_lines(priv):
    p = priv / 'ALERT.md'
    return [x for x in p.read_text(encoding='utf-8').splitlines()[1:] if x.strip()] if p.exists() else []


ALERT_LINE = r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2} [+-]\d{4}: '


def proof_guard_run_lock(base):
    """A second run while another PROCESS holds the onedrive_archive lock does nothing: it prints that another
    run holds the lock, writes a 'skipped' trace line, exits 0, starts no rclone and logs nothing; once the
    holder ends, a run archives the part."""
    env = Env(base)
    with guarded(env) as priv:
        code = ('import sys; from pathlib import Path; sys.path.insert(0, sys.argv[2]); import onedrive_archive as od;'
                'od.lock_file = lambda: Path(sys.argv[1]); f = od.lock(); print("held" if f else "none", flush=True);'
                'sys.stdin.read()')
        holder = subprocess.Popen([sys.executable, '-B', '-c', code, str(priv / 'od.lock'),
                                   str(Path(od.__file__).resolve().parent)], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True, creationflags=od.cov.no_window())
        try:
            assert holder.stdout.readline().strip() == 'held'
            status, out = main_run(env)
        finally:
            holder.stdin.close()
            holder.wait(timeout=60)
        assert status == 0 and 'holds the lock' in out[-1].get('refused', ''), out
        assert traced(priv)[-1]['result'] == 'skipped' and env.calls() == [] and not env.paths['log'].exists()
        status, out = main_run(env)
        assert status == 0 and env.log()[-1]['verified'] is True, out


def proof_guard_trace_lines(base):
    """A real run writes drive_paced-style trace lines, mechanism onedrive_archive: 'plan', 'written' (the
    archive, bytes, SHA-256 and QuickXorHash of the log line, verified), 'done'; a second run 'skipped_unchanged'."""
    env = Env(base)
    with guarded(env) as priv:
        status, _ = main_run(env)
        lines, log = traced(priv), env.log()[-1]
        assert status == 0 and [x['result'] for x in lines] == ['known_values', 'plan', 'written', 'done'], lines
        assert all(x['mechanism'] == 'onedrive_archive' and x.get('time') for x in lines)
        w = lines[2]
        assert (w['part'], w['file'], w['bytes'], w['sha256'], w['quickxor'], w['verified']) == (
            PART, log['file'], log['bytes'], log['sha256'], log['quickxor'], True), w
        main_run(env)
        assert [x['result'] for x in traced(priv)[4:]] == ['known_values', 'plan', 'skipped_unchanged', 'done'], \
            traced(priv)


def proof_guard_alert_on_failure(base):
    """An unverified upload exits 1, traces 'error' (verified false) and 'done_with_errors', and puts one dated
    line at the top of ALERT.md in mechanism_common's format naming the part; a verified run writes no alert."""
    import re
    ok = base / 'ok'
    ok.mkdir()
    env = Env(ok)
    with guarded(env) as priv:
        assert main_run(env)[0] == 0 and alert_lines(priv) == []
    bad = base / 'bad'
    bad.mkdir()
    env = Env(bad, mode='tamper')
    with guarded(env) as priv:
        status, _ = main_run(env)
        lines = alert_lines(priv)
        assert status == 1 and len(lines) == 1, lines
        assert re.match(ALERT_LINE + r'OneDrive backup error on part ' + re.escape(PART) + ': ', lines[0]), lines
        assert (priv / 'ALERT.md').read_text(encoding='utf-8').startswith('# ALERT\n\n')
        res = [x['result'] for x in traced(priv)]
        assert res[-2:] == ['error', 'done_with_errors'] and traced(priv)[-2]['verified'] is False, res
    os.environ['FAKE_RCLONE_MODE'] = ''


def proof_guard_ram_and_disk_wait(base):
    """Before heavy work: free RAM under mechanism_common's start floor exits 3 ('deferred_ram' trace, ALERT.md
    line); free C: under archive_parts.DISK_FLOOR plus the scan room after the wait exits 4 ('held'); free disk
    under the upload pause floor of config/drive_no_download.json (read at call time) exits 6 ('paused'). None
    of them starts rclone or logs a part; with room the same part is archived."""
    import re
    cases = {'ram': ({'ram': od.mc.RAM_START_GIB - 0.5}, 3, 'deferred_ram', 'OneDrive backup did not start'),
             'disk': ({'disk': od.ap.DISK_FLOOR}, 4, 'held', 'OneDrive backup held'),
             'pause': ({'pause_free': 2 ** 30}, od.ap.PAUSED_EXIT, 'paused', 'OneDrive backup paused')}
    for case, (kw, want, result, text) in cases.items():
        sub = base / case
        sub.mkdir()
        env = Env(sub)
        with guarded(env, **kw) as priv:
            status, _ = main_run(env, '--max-wait-min', '0')
            assert status == want, (case, status)
            assert result in [x['result'] for x in traced(priv)], (case, traced(priv))
            assert any(re.match(ALERT_LINE + re.escape(text), x) for x in alert_lines(priv)), (case, alert_lines(priv))
            assert remote_calls(env) == [] and not env.paths['log'].exists(), case
    sub = base / 'room'
    sub.mkdir()
    env = Env(sub)
    with guarded(env):
        assert main_run(env, '--max-wait-min', '0')[0] == 0 and env.log()[-1]['verified'] is True


def proof_f1_vendor_patterns_held_locally(base):
    """F1: with backup_records unimportable (archive_parts.strict_patterns gives []), the vendor key forms are
    still searched: files holding an Anthropic-form or an AWS-form key are left out as 'key pattern'."""
    env = Env(base)
    run = run_dir(env)
    put(run / 'vendor_a.txt', ('see ' + ANT + '\n').encode())
    put(run / 'vendor_b.txt', ('id ' + 'AK' + 'IA' + 'Q7' * 8 + '\n').encode())
    saved_mod = sys.modules.get('backup_records', 'absent')
    real = od.ap.strict_patterns
    sys.modules['backup_records'] = None
    od.ap.strict_patterns = lambda: []
    try:
        assert od.ap.strict_patterns() == []
        line = env.archive()
    finally:
        od.ap.strict_patterns = real
        if saved_mod == 'absent':
            sys.modules.pop('backup_records', None)
        else:
            sys.modules['backup_records'] = saved_mod
    names = set(members_of(env.stored(line['file'])))
    for n in ('vendor_a.txt', 'vendor_b.txt'):
        assert PART + '/' + n in line['left_out'] and PART + '/' + n not in names, n
    assert line['key_scan']['left_out'] == {'key pattern': 2} and line['verified'] is True, line['key_scan']


def proof_f2_unprefixed_key_forms(base):
    """F2: a key value with no vendor prefix is found in JSON ("api_key": "v"), YAML (api_key: v), shell
    (NAME_API_KEY=v, NAME_TOKEN=v, NAME_SECRET="v"), an Authorization: Bearer header, and in base64 (aligned, and
    run on from other letters); ordinary model and tokenizer settings, a hash, prose and base64 of plain text
    are kept."""
    env = Env(base)
    run = run_dir(env)
    val = 'k9' + 'Qw3E' * 8
    b64 = lambda s: base64.b64encode(s.encode()).decode()  # noqa: E731
    keyed = {'f2_a.json': json.dumps({'api_key': val}), 'f2_b.yaml': 'service:\n  api_key: %s\n' % val,
             'f2_c.sh': 'export LAMBDA_API_KEY=%s\n' % val, 'f2_d.sh': 'GPTZERO_TOKEN=%s\n' % val,
             'f2_e.sh': 'SERVICE_SECRET="%s"\n' % val, 'f2_f.http': 'GET /x\nAuthorization: Bearer %s\n' % val,
             'f2_g.txt': 'blob: %s\n' % b64(ANT), 'f2_h.txt': 'data%s\n' % b64('config ' + ANT)}
    clean = {'ok_a.json': json.dumps({'max_tokens': 4096, 'pad_token': '<|endoftext|>', 'eos_token': '</s>',
                                      'tokenizer': 'Qwen/Qwen2.5-7B-Instruct', 'bos_token_id': 1}),
             'ok_b.md': 'The bearer of the news.\nsha256 %s\n%s\n' % (hashlib.sha256(b'x').hexdigest(),
                                                                       b64('plain words that mean nothing at all')),
             'ok_c.py': 'token_count = 12\npassword = getpass.getpass()\n'}
    for name, text in list(keyed.items()) + list(clean.items()):
        put(run / name, text.encode())
    line = env.archive()
    names = set(members_of(env.stored(line['file'])))
    for n in keyed:
        assert PART + '/' + n in line['left_out'] and PART + '/' + n not in names, n
    for n in clean:
        assert PART + '/' + n in names, n
    assert line['key_scan']['left_out'] == {'key pattern': len(keyed)}, line['key_scan']


def proof_d1509_code_forms_and_placeholders(base):
    """D-1509: code that only looks like a key form is kept (an unquoted call after a name, a name ending a line
    with code on the next, a template placeholder ending in _HERE, pure base64 text holding 1//), while a planted
    fake key of each same shape is left out: a value on the next line (JSON, YAML, trailing space), after NBSP,
    VT or FF, a password with "(" (.env, JSON, YAML), a placeholder with a value run on after _HERE, a 1// run after
    a quote or a space, and one holding _ or - after a letter or a slash."""
    env = Env(base)
    run = run_dir(env)
    val = 'k9' + 'Qw3E' * 8
    pw = 'Ab' + 'k9Qw3E' * 3 + 'x'
    b64 = 'Zq7' * 14
    clean = {'d_a.py': 'token = secrets.token_urlsafe(32)\n',
             'd_b.py': 'if session.access_token:\n    window.clipboard_append_value()\n',
             'd_c.py': 'ANTHROPIC_API_KEY = "YOUR_' 'ANTHROPIC_KEY_HERE"\nOPENAI_API_KEY = "paste' '_your_key_here"\n',
             'd_d.json': '{"blob": "AAAA1//%s"}\n' % b64, 'd_e.txt': 'x/1//%s\n' % b64,
             'd_f.txt': 'a /1//%s\n' % b64}
    keyed = {'e_a.py': 'token = %s\n' % val, 'e_b.py': 'API_KEY = "YOUR_KEY_HERE_%s"\n' % val,
             'e_c.py': 'API_KEY = "%s"\n' % val, 'e_d.json': '{"refresh": " 1//%s"}\n' % b64,
             'e_e.json': '{"refresh": "1//%s"}\n' % b64, 'e_f.py': 'token: %s\n' % val,
             'e_g.json': '{"api_key":\n  "%s"}\n' % val, 'e_h.yaml': 'password:\n  %s\n' % val,
             'e_i.yaml': 'password: \r\n  %s\n' % val, 'e_j.txt': 'password:\u00a0%s\n' % val,
             'e_k.txt': 'token=\x0b%s\n' % val, 'e_l.txt': 'token=\x0c%s\n' % val,
             'e_m.txt': 'PASSWORD=%s(x\n' % pw, 'e_n.json': '{"password": "%s(x)"}\n' % pw,
             'e_o.yaml': 'password: %s(x)\n' % pw, 'e_p.txt': 'x1//%s\n' % ('Zq7_' * 10),
             'e_q.txt': 'a /1//%s\n' % ('Zq7-' * 10)}
    for name, text in list(keyed.items()) + list(clean.items()):
        put(run / name, text.encode())
    line = env.archive()
    names = set(members_of(env.stored(line['file'])))
    for n in keyed:
        assert PART + '/' + n in line['left_out'] and PART + '/' + n not in names, n
    for n in clean:
        assert PART + '/' + n in names, n
    assert line['key_scan']['left_out'] == {'key pattern': len(keyed)}, line['key_scan']


def proof_late_check_separator_forms(base):
    """The late check of 64040b00: a fake value after a blank line, a bare CR, a line end before the separator, or
    trailing spaces then a blank line is left out, as the scan before the narrowing did; with them the four
    reported forms (next line, a password with "(" after 16 characters, a 1// run holding _ or - after a letter,
    digit or slash, NBSP, VT or FF around the separator). Code on a line after a blank line is still kept."""
    val = 'FAKE' + 'fake' * 4 + 'FAKE'
    b64u = 'FAKE_fake-' * 4
    keyed = ['password:\n\n  %s\n' % val, 'password:\r  %s\r' % val, 'password\n: %s\n' % val,
             '{"token":\r\n\r\n "%s"}' % val, 'secret: \n \n  %s\n' % val, '{"api_key":\n  "%s"}\n' % val,
             'password:\r\n  %s\r\n' % val, 'PASSWORD=%s(x\n' % val, '{"password": "%s(x)"}\n' % val,
             'password: %s(x)\n' % val, 'x1//%s\n' % b64u, '91//%s\n' % b64u, 'a/1//%s\n' % b64u,
             'password: %s\n' % val, 'password : %s\n' % val, 'token=\x0b%s\n' % val,
             'token\x0c= %s\n' % val, 'password: \n %s\n' % val, 'secret =\x0c %s\n' % val]
    clean = ['if session.access_token:\n\n    window.clipboard_append_value()\n',
             'token = secrets.token_urlsafe(32)\n']
    pats = od.default_patterns()
    for i, text in enumerate(keyed + clean):
        p = base / ('f%02d.txt' % i)
        put(p, text.encode())
        od.reset_scan_cache()
        got = od.scan_file(p, pats)[0]
        assert got == ('key pattern' if i < len(keyed) else ''), (i, got)


NARROW_FORM = [re.compile(r'(?:api_key|api-key|apikey|secret|token|password|passwd|credential)["\']?'
                          r'[^\S\r\n]*[:=][^\S\r\n]*(?:\r?\n[^\S\r\n]*)?(?:["\']|(?!' + od.CALL_VALUE + r'))'
                          + od.PLACEHOLDER_VALUE + r'[A-Za-z0-9_\-./+]{16,}', re.IGNORECASE)] + od.FORM_PATTERNS[1:]


def proof_f3a_zip_after_other_bytes(base):
    """F3a: a zip found by its end record after other bytes is opened: a zipapp (.pyz with a shebang line) and a
    self-extracting .exe holding a key are left out as 'key pattern', a clean .pyz is kept, and a damaged one is
    left out as 'archive unreadable'."""
    env = Env(base)
    run, rng = run_dir(env), random.Random(4)
    k = ('K = "' + ANT + '"\n').encode() * 20
    bad = zip_bytes({'cfg/settings.txt': b'plain ' * 100})
    bad = bad.replace(b'PK\x03\x04', b'XX\x03\x04', 1)
    files = {'app.pyz': b'#!/usr/bin/env python3\n' + zip_bytes({'__main__.py': k}),
             'setup.exe': b'MZ' + rng.randbytes(4000) + zip_bytes({'cfg/settings.txt': k}),
             'clean.pyz': b'#!/usr/bin/env python3\n' + zip_bytes({'__main__.py': b'print(1)\n' * 50}),
             'broken_sfx.exe': b'MZ' + rng.randbytes(2000) + bad}
    for n, data in files.items():
        put(run / n, data)
    line = env.archive()
    names = set(members_of(env.stored(line['file'])))
    assert line['key_scan']['left_out'] == {'key pattern': 2, 'archive unreadable': 1}, line['key_scan']
    assert PART + '/clean.pyz' in names and not {PART + '/' + n for n in ('app.pyz', 'setup.exe',
                                                                          'broken_sfx.exe')} & names


def proof_f4_declared_member_names(base):
    """F4: in a drive-only part, an archive whose member path holds a declared word (answer_key) or a role folder
    is left out whole as 'declared name inside archive' (tar.gz, zip, tar); a clean archive and a plain file are
    archived; the log line holds counts only; no ALERT is due for this declared reason."""
    env = Env(base)
    roles = base / 'roles_root'
    folder = roles / '_xfer' / 'lead_to_B'
    put(folder / 'req.json', b'{}')
    put(folder / 'bundle.tar.gz', tar_bytes({'B/answer_key.json': b'{}'}, gz=True))
    put(folder / 'pack.zip', zip_bytes({'x/Answer_Key_copy.json': b'{}'}))
    put(folder / 'labels.tar', tar_bytes({'out/V/labels.json': b'{}'}))
    put(folder / 'clean.tar.gz', tar_bytes({'docs/readme.txt': b'plain'}, gz=True))
    env.paths['extra'] = {'roots': [{'logical': 'roles/_xfer', 'disk': roles / '_xfer', 'irreplaceable': 'x'}],
                          'spec': {'role_folders': ['B', 'V', 'R', 'C', '_seckin'], 'name_contains': ['answer_key']},
                          'parts': []}
    part = 'roles/_xfer/lead_to_B'
    line = od.archive_part(env.paths, part, env.exe, now=NOW, sleep=lambda s: None)
    names = set(members_of(env.stored(line['file'])))
    assert line['verified'] is True and line['left_out_counts'] == {'declared name inside archive': 3}, line
    assert names == {part + '/req.json', part + '/clean.tar.gz'}, names
    assert 'left_out' not in line and set(line['key_scan']['left_out']) <= set(od.SCAN_DECLARED), line['key_scan']


def proof_manifest_of_a_drive_only_part_never_under_git(base):
    """Standing order 98: a drive-only part (a role folder or a negotiation set) is refused before any scan or rclone
    call when its manifest copies would lie inside the main checkout or the git backup repository; elsewhere it is
    archived, and an ordinary part is not held to it."""
    env = Env(base)
    roles = base / 'roles_root'
    put(roles / '_xfer' / 'lead_to_B' / 'req.json', b'{}')
    env.paths['extra'] = {'roots': [{'logical': 'roles/_xfer', 'disk': roles / '_xfer', 'irreplaceable': 'x'}],
                          'spec': {'role_folders': [], 'name_contains': []}, 'parts': []}
    part, good = 'roles/_xfer/lead_to_B', env.paths['manifests']
    for bad, paths in (('main', dict(env.paths, manifests=Path(env.paths['main']) / 'manifests')),
                       ('repo', dict(env.paths, repo=Path(good).parent))):
        try:
            od.archive_part(paths, part, env.exe, now=NOW, sleep=lambda s: None)
            raise AssertionError('written inside the %s' % bad)
        except od.ap.Refused as exc:
            assert 'out of git' in str(exc), exc
        assert remote_calls(env) == [] and not env.paths['log'].exists(), bad
    assert od.archive_part(env.paths, part, env.exe, now=NOW, sleep=lambda s: None)['verified'] is True
    run_dir(env)
    inside = dict(env.paths, manifests=Path(env.paths['main']) / 'manifests')
    assert od.archive_part(inside, PART, env.exe, now=NOW, sleep=lambda s: None)['verified'] is True


def proof_f5_remote_failure_alerts(base):
    """F5: OneDrive unreachable or an expired token (every rclone call fails) refuses the part with an ALERT.md
    line, stops the run and ends the trace 'done_with_errors', never 'done'; an rcat that fails does the same."""
    import re
    for mode, text in (('down', 'OneDrive backup refused part ' + PART + ': the remote folder cannot be read'),
                       ('rcat_fail', 'OneDrive backup error on part ' + PART)):
        sub = base / mode
        sub.mkdir()
        env = Env(sub, mode=mode)
        with guarded(env) as priv:
            status, _ = main_run(env)
            res = [x['result'] for x in traced(priv)]
            assert status != 0 and res[-1] == 'done_with_errors' and 'done' not in res, (mode, status, res)
            assert any(re.match(ALERT_LINE + re.escape(text), x) for x in alert_lines(priv)), (mode, alert_lines(priv))
    os.environ['FAKE_RCLONE_MODE'] = ''


def stop_stalled(env):
    import signal
    pid = env.root / 'stalled.pid'
    if pid.exists():
        try:
            os.kill(int(pid.read_text()), signal.SIGTERM)
        except OSError:
            pass


def proof_f6_rclone_deadlines(base):
    """F6: an rcat that stops reading its input (a stalled upload) is killed at its deadline (floor plus bytes at
    the minimum rate): the part fails ('passed its deadline'), the run alerts and ends 'done_with_errors' within
    seconds; a listing that never answers is killed at its deadline and refuses the part with an alert."""
    import threading
    saved = (od.RCAT_FLOOR_S, od.RCAT_MIN_RATE, od.LIST_TIMEOUT_S)
    od.RCAT_FLOOR_S, od.RCAT_MIN_RATE, od.LIST_TIMEOUT_S = 2, 1 << 40, 2
    try:
        for mode, text in (('stall_rcat', 'passed its deadline'), ('stall_list', 'passed its deadline')):
            sub = base / mode
            sub.mkdir()
            env = Env(sub, mode=mode)
            put(run_dir(env) / 'big.bin', random.Random(9).randbytes(8 << 20))     # more than a pipe buffer
            with guarded(env) as priv:
                box = {}
                t = threading.Thread(target=lambda: box.update(out=main_run(env)), daemon=True)
                t.start()
                t.join(30)
                if t.is_alive():
                    stop_stalled(env)
                    t.join(30)
                    raise AssertionError('%s: still blocked after 30 s' % mode)
                status, _ = box['out']
                res = [x['result'] for x in traced(priv)]
                assert status != 0 and res[-1] == 'done_with_errors', (mode, status, res)
                assert any(text in x for x in alert_lines(priv)), (mode, alert_lines(priv))
                if mode == 'stall_rcat':
                    assert text in env.log()[-1]['error'] and env.log()[-1]['verified'] is False
    finally:
        od.RCAT_FLOOR_S, od.RCAT_MIN_RATE, od.LIST_TIMEOUT_S = saved
        os.environ['FAKE_RCLONE_MODE'] = ''


def proof_f6_lock_stale_and_takeover(base):
    """F6: the lock records its holder (pid, process start, run start). A run that finds a young lock held by a
    running process skips quietly; one held for more than LOCK_ALERT_HOURS writes an ALERT.md line naming the pid;
    when the holder process is killed (no clean-up), the next run takes the lock over and archives."""
    import re
    env = Env(base)
    with guarded(env) as priv:
        code = ('import sys; from pathlib import Path; sys.path.insert(0, sys.argv[2]); import onedrive_archive as od;'
                'od.lock_file = lambda: Path(sys.argv[1]); f = od.lock(); print("held" if f else "none", flush=True);'
                'sys.stdin.read()')
        holder = subprocess.Popen([sys.executable, '-B', '-c', code, str(priv / 'od.lock'),
                                   str(Path(od.__file__).resolve().parent)], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True, creationflags=od.cov.no_window())
        try:
            assert holder.stdout.readline().strip() == 'held'
            info = json.loads((priv / 'od.lock.json').read_text(encoding='utf-8'))
            assert info['pid'] == holder.pid and od.holder_alive(info), info
            assert main_run(env)[0] == 0 and alert_lines(priv) == [] and traced(priv)[-1]['result'] == 'skipped'
            info.update(started_epoch=info['started_epoch'] - 30 * 3600, started='2026-12-09T06:00:00+03:00')
            (priv / 'od.lock.json').write_text(json.dumps(info), encoding='utf-8')
            assert main_run(env)[0] == 0 and env.calls() == []
            lines = alert_lines(priv)
            assert len(lines) == 1 and re.match(ALERT_LINE + 'OneDrive backup did not run: its lock is held by pid %d'
                                                 % holder.pid, lines[0]), lines
            assert traced(priv)[-1]['held_hours'] >= 30
        finally:
            holder.kill()
            holder.wait(timeout=60)
        assert not od.holder_alive(info)
        status, _ = main_run(env)
        assert status == 0 and env.log()[-1]['verified'] is True
        assert json.loads((priv / 'od.lock.json').read_text(encoding='utf-8'))['pid'] == os.getpid()


def proof_f8_left_out_alert(base):
    """F8: files the key scan leaves out (a 7z, a zstd file, a key) give one ALERT.md line for the part with
    counts by reason and no file name, though the part is verified; files left out by a declared credential name
    alone give none."""
    import re
    sub = base / 'scan'
    sub.mkdir()
    env = Env(sub)
    run = run_dir(env)
    put(run / 'pack.7z', b"7z\xbc\xaf'\x1c" + bytes(300))
    put(run / 'data.jsonl.zst', b'\x28\xb5\x2f\xfd' + bytes(300))
    put(run / 'note_k.txt', ('see ' + ANT).encode())
    put(run / '.env', b'X=1\n')
    with guarded(env) as priv:
        assert main_run(env)[0] == 0 and env.log()[-1]['verified'] is True
        lines = alert_lines(priv)
        assert len(lines) == 1 and re.match(
            ALERT_LINE + re.escape('OneDrive backup left 3 file(s) of part %s out of its archive after the key scan: '
                                   'archive format not inspectable 2, key pattern 1.' % PART), lines[0]), lines
        assert not any(n in lines[0] for n in ('pack.7z', 'zst', 'note_k'))
    sub = base / 'names'
    sub.mkdir()
    env = Env(sub)
    put(run_dir(env) / '.env', b'X=1\n')
    with guarded(env) as priv:
        assert main_run(env)[0] == 0 and alert_lines(priv) == []


def proof_known_key_values(base):
    """Exact key values: a run reads fake key values from a fixture config.py (ast only: the file would exit if
    run) and a fixture rclone config (named by `rclone config file`), credential-named strings of 12 or more
    characters only, and leaves out every file holding one raw, in base64 at each of the three offsets, in
    UTF-16, or inside a zip, as 'known key value', with an ALERT.md line; a long non-credential string and a
    short piece of a value are kept. The trace holds counts and per-source loaded flags only, and no value,
    no form of one and no SHA-256 of one appears in the trace, ALERT.md, the logs, the manifest, the archive,
    the rclone calls or the printed output."""
    env = Env(base)
    run, rng = run_dir(env), random.Random(21)
    alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789'
    v1, v2, v3, v4, other = (''.join(rng.choice(alphabet) for _ in range(n)) for n in (40, 33, 52, 28, 30))
    cfg = base / 'key_config'
    cfg.mkdir()
    (cfg / 'config.py').write_text('ANTHROPIC_API_KEY = %r\nlambda_secret: str = %r\nMODEL = %r\nSHORT_TOKEN = %r\n'
                                   'raise SystemExit("this file is never run")\n' % (v1, v2, other, 'abc'),
                                   encoding='utf-8')
    conf = base / 'rc' / 'rclone.conf'
    put(conf, ('[od]\ntype = onedrive\ntoken = %s\ndrive_type = personal\n' % json.dumps(
        {'access_token': v3, 'token_type': 'Bearer', 'refresh_token': v4, 'expiry': '2026-12-10T12:00:00Z'})).encode())
    b64 = lambda s: base64.b64encode(s.encode()).decode()  # noqa: E731
    keyed = {'kv_raw.txt': ('note ' + v1 + ' end').encode(), 'kv_b64_0.txt': ('x ' + b64(v2)).encode(),
             'kv_b64_1.txt': ('x ' + b64('a' + v3)).encode(), 'kv_b64_2.txt': ('x ' + b64('ab' + v4 + 'tail')).encode(),
             'kv_u16.bin': rng.randbytes(501) + ('v ' + v1).encode('utf-16-be') + rng.randbytes(100),
             'kv_zip.zip': zip_bytes({'m.txt': ('id ' + v4).encode()})}
    kept = {'model_name.txt': ('model ' + other).encode(), 'partial.txt': v1[:10].encode()}
    for n, data in list(keyed.items()) + list(kept.items()):
        put(run / n, data)
    with guarded(env) as priv:
        os.environ['SHIMMER_CONFIG_PATH'] = str(cfg)
        os.environ['FAKE_RCLONE_CONF'] = str(conf)
        status, out = main_run(env)
        line = env.log()[-1]
        names = set(members_of(env.stored(line['file'])))
        assert status == 0 and line['verified'] is True, (status, line.get('error'))
        assert line['key_scan']['left_out'] == {'known key value': len(keyed)}, line['key_scan']
        assert {PART + '/' + n for n in keyed} <= set(line['left_out']) and {PART + '/' + n for n in kept} <= names
        kv = [x for x in traced(priv) if x['result'] == 'known_values'][0]
        assert kv['values'] == 4 and kv['sources'] == {'config.py (SHIMMER_CONFIG_PATH)': True,
                                                       'config.py (sibling api_keys/config.py)': False,
                                                       'rclone.conf': True}, kv
        assert any('known key value 6' in x for x in alert_lines(priv)), alert_lines(priv)
        forms = od.known_needles([v1, v2, v3, v4])
        forms += [hashlib.sha256(v.encode()).hexdigest().encode() for v in (v1, v2, v3, v4)]
        records = [json.dumps(out).encode(), gzip.decompress(env.stored(line['file'])), env.stored(line['manifest'])]
        for folder in (priv, env.paths['log'].parent, env.paths['manifests'], env.root):
            records += [p.read_bytes() for p in Path(folder).rglob('*') if p.is_file() and p.suffix != '.py'
                        and 'store' not in p.parts]
        assert not any(f in r for f in forms for r in records), 'a key value form reached a record'
    assert od.KNOWN_NEEDLES == []


def proof_lambda_key_and_hyphen_member(base):
    """A Lambda Cloud key (secret_<name>_<hex>) is left out as 'key pattern'; in a drive-only part an archive member
    named with the hyphen or space spelling (answer-key, answer key) is a declared name like answer_key."""
    env = Env(base)
    put(run_dir(env) / 'lam.txt', ('LAMBDA ' + 'secret' + '_shimmerfixture_' + '0123456789abcdef' * 2).encode())
    line = env.archive()
    assert PART + '/lam.txt' in line['left_out'] and line['key_scan']['left_out'] == {'key pattern': 1}, line
    roles = base / 'roles_root'
    folder = roles / '_xfer' / 'lead_to_B'
    put(folder / 'hy.zip', zip_bytes({'x/answer-key.json': b'{}'}))
    put(folder / 'sp.tar', tar_bytes({'n/Answer Key.txt': b'x'}))
    put(folder / 'clean.zip', zip_bytes({'x/answers.json': b'{}'}))
    env.paths['extra'] = {'roots': [{'logical': 'roles/_xfer', 'disk': roles / '_xfer', 'irreplaceable': 'x'}],
                          'spec': {'role_folders': ['B', 'V'], 'name_contains': ['answer_key']}, 'parts': []}
    part = 'roles/_xfer/lead_to_B'
    line = od.archive_part(env.paths, part, env.exe, now=NOW, sleep=lambda s: None)
    assert line['left_out_counts'] == {'declared name inside archive': 2}, line
    assert set(members_of(env.stored(line['file']))) == {part + '/clean.zip'}


# ---------------------------------------------------------------------- the scan before the speed changes
def reference_hit(text, patterns):
    return any(rx.search(text) for rx in patterns)


def reference_base64(text):
    import re
    runs = [m.group().rstrip('=') for m in re.finditer(r'[A-Za-z0-9+/]{24,}={0,2}', text)]
    for start in range(4):
        pieces = [p for p in (r[start:][:len(r[start:]) // 4 * 4] for r in runs) if len(p) >= 24]
        if pieces:
            yield base64.b64decode('AAAA'.join(pieces), validate=True).decode('utf-8', 'ignore')


class ReferenceScanner:
    """The window search as it was before the speed changes, with no prefilter and no cache: every pattern by
    re.search on every reading of every window, every key value form by `in`."""

    def __init__(self, patterns):
        self.patterns, self.buf, self.tail, self.first = patterns, bytearray(), b'', True

    def feed(self, b):
        self.buf += b
        if len(self.buf) >= od.SCAN_CHUNK:
            self._run()

    def done(self):
        if self.buf or self.first:
            self._run()

    def _run(self):
        window = self.tail + bytes(self.buf)
        self.buf, self.first = bytearray(), False
        if any(n in window for n in od.KNOWN_NEEDLES):
            raise od.ScanStop('known key value')
        texts = [window.decode('utf-8', 'ignore')]
        if b'\x00' in window:
            texts += [window[k:].decode(c, 'ignore') for c in ('utf-16-le', 'utf-16-be') for k in (0, 1)]
        for text in texts:
            if reference_hit(text, self.patterns) or reference_hit('\n'.join(reference_base64(text)), self.patterns):
                raise od.ScanStop('key pattern')
        self.tail = window[-od.SCAN_OVERLAP:]


def reference_scan(disk, patterns, spec=None):
    """(reason, sha256) of scan_file with ReferenceScanner in place of Scanner and the verdict cache never
    filled: every byte and every member of every file is searched."""
    real, store = od.Scanner, od.store_clean
    od.Scanner, od.store_clean = ReferenceScanner, lambda *a: None
    od.reset_scan_cache()
    try:
        return od.scan_file(disk, patterns, spec=spec)[:2]
    finally:
        od.Scanner, od.store_clean = real, store


def scan_fixtures(rng):
    """{name: bytes}: keyed and clean contents in many forms and places, near misses, random text and binary."""
    import bz2
    import lzma
    chunk = od.SCAN_CHUNK
    hexs = '0123456789abcdef'
    val = 'k9' + 'Qw3E' * 8
    keys = [ANT, 'sk-' + 'proj-' + 'G' * 24, 'sk-' + 'H7' * 20, 'AK' + 'IA' + 'Q7' * 8, 'AI' + 'za' + 'b-' * 17 + 'c',
            json.dumps({'refresh_token': REFRESH}), '-----BEGIN RSA ' + 'PRIVATE KEY-----', 'ya29.' + 'a' * 25,
            '1//' + 'b' * 32, 'gh' + 'p_' + 'c1' * 18, 'hf' + '_' + 'd2' * 18, 'api_key = "%s"' % val,
            'PassWord: %s' % val, 'X-' + 'Api-Key=%s' % val, 'Authorization: BEARER %s' % val,
            'credential=' + val, 'passwd\t:\n"%s' % val, 'secret' + '_lam_fixture_' + hexs * 2,
            'to\u212aen = %s' % val, '\u017fecret: %s' % val, 'ap\u0131key=%s' % val,
            json.dumps({'access_token': 'caf\u00e9 \u0131 ' * 6}, ensure_ascii=False)]
    near = ['sk-' + 'ant-' + 'F' * 19, 'sk-' + 'H7' * 15, 'AK' + 'IA' + 'Q7' * 7, 'max_tokens = 4096',
            '"pad_token": "<|endoftext|>"', 'the bearer of the news', '1//' + 'b' * 29, 'gh' + 'x_' + 'c1' * 18,
            'secret: ' + 'v' * 15, 'the token of my esteem', '"refresh_token": "short"', 'hf_hub_download']
    pad = [b'plain words only, nothing else here\n' * 40, 'T\u00fcrk\u00e7e \u0131\u015f\u0131k \u0130zmir \u212a\n'.encode() * 60,
           rng.randbytes(9000), (hashlib.sha256(b'x').hexdigest() + '\n').encode() * 200, b'']
    out, n = {}, 0

    def add(data):
        nonlocal n
        n += 1
        out['f%03d' % n] = data

    def b64(b):
        return base64.b64encode(b)

    token = json.dumps({'refresh_token': REFRESH}).encode()      # base64 broken at widths that are no multiple of 4
    for width in (45, 70, 75, 77, 87):
        for off in range(0, 30, 3):
            line = b64(b'x' * off + token + b' and more text after it' * 8)
            add(b'\n'.join(line[i:i + width] for i in range(0, len(line), width)))
    for text in keys + near:
        raw = text.encode('utf-8')
        p, q = rng.choice(pad), rng.choice(pad)
        add(p + b' ' + raw + b' ' + q)
        add(raw)
        add(p + b64(b'x' * rng.randrange(3) + raw + b' tail of text') + b'\n' + q)
        add(b'zz' * 20 + b64(raw + b' and some more words after it'))
        add(p + b' ' * rng.randrange(2) + text.encode('utf-16-le'))
        add(rng.randbytes(1001) + text.encode('utf-16-be') + rng.randbytes(50))
        add(b64(b'pad ' + raw + b' more words').decode().encode('utf-16-le') + b'\0\0')
        k = len(raw) // 2                                     # undecodable bytes inside are dropped by the reading
        add(p[:500] + raw[:k] + b'\xff\xfe' + raw[k:] + q[:500])
        add(gzip.compress(tar_bytes({'a/b.txt': p[:200] + raw + q[:200], 'a/c.txt': b'clean'}), mtime=0))
        add(zip_bytes({'n.txt': p + raw, 'in.tar': tar_bytes({'m': b' ' + raw})}))
    for text in (keys[0], keys[13], keys[16], near[0]):       # across window edges
        raw = text.encode()
        add(b'a' * (chunk - len(raw) // 2) + b' ' + raw + b' ' + b'b' * 400_000)
        add(rng.randbytes(chunk - 7) + b' ' + raw + b' ' + rng.randbytes(chunk))
        add(b'.' * (chunk - 40) + b64(b'## ' + raw + b' tail tail tail') + b'.' * 900)
        add((' ' * (chunk // 2 - 5) + text).encode('utf-16-le') + b' ' * 90_000)
    add(bz2.compress(keys[1].encode() * 40))
    add(lzma.compress(near[1].encode() * 40))
    add(zip_bytes({'a/one.tar.gz': tar_bytes({'two.zip': zip_bytes({'three.zip': zip_bytes({'x': b'y'})})}, gz=True)}))
    add(zip_bytes({'a/one.zip': zip_bytes({'two.txt': keys[4].encode()})}))
    add(b'#!/x\n' + zip_bytes({'m.py': keys[2].encode()}))
    add(b'#!/x\n' + zip_bytes({'m.py': b'print(1)'}))
    add(b'PK\x03\x04' + bytes(range(256)) * 3)
    add(tar_bytes({'x': keys[0].encode() * 30})[:700])
    add(b"7z\xbc\xaf'\x1c" + bytes(200))
    add(gzip.compress(b'q' * 5000, mtime=0)[:-9])
    add(b'')
    for _ in range(60):                                       # random joins of every piece, some cut
        bits = []
        for _ in range(rng.randrange(1, 7)):
            raw = rng.choice(keys + near).encode()
            raw = raw[:rng.randrange(len(raw) + 1)] if rng.random() < 0.7 else raw
            raw = rng.choice([lambda b: b, b64, lambda b: b64(b'q' + b), bytes.upper, bytes.lower])(raw)
            bits += [rng.choice(pad)[:rng.randrange(1500)], raw]
        add(rng.choice([b'', b' ', b'\n']).join(bits))
    return out


def proof_new_scan_equals_old_scan(base):
    """Differential: over several hundred fixtures (every key pattern, plain and Unicode case-fold spellings, in
    UTF-8, UTF-16, base64 at each offset, inside archives, across window edges, with undecodable bytes inside;
    near misses; random joins; broken, encrypted, nested and unknown archives; loaded key values) the scan gives
    the same reason and SHA-256 as the scan before the speed changes (no prefilter, no cache), each file scanned
    with the cache cold, warm, and as bytes read ahead."""
    rng = random.Random(1907)
    pats = od.default_patterns()
    values = [''.join(rng.choice('ABCDEFGHJKMNPQRSTUVWXYZabcdefghijkm23456789') for _ in range(n)) for n in (13, 28, 40)]
    old = list(od.KNOWN_NEEDLES)
    od.KNOWN_NEEDLES[:] = od.known_needles(values)
    try:
        files = scan_fixtures(rng)
        for i, v in enumerate(values):
            for j, raw in enumerate((v.encode(), v.lower().encode(), v.encode('utf-16-le'), v.encode('utf-16-be'),
                                     base64.b64encode(b'ab' + v.encode() + b'tail'), v[:-1].encode())):
                files['v%d%d' % (i, j)] = rng.randbytes(700) + b' ' + raw + b' ' + b'words ' * 900
                files['w%d%d' % (i, j)] = zip_bytes({'t': b'x ' + raw})
        counts, want = {}, {}
        for name, data in files.items():
            put(base / name, data)
            want[name] = reference_scan(base / name, pats)
            counts[want[name][0]] = counts.get(want[name][0], 0) + 1
        for r in ('', 'key pattern', 'known key value', 'archive unreadable', 'nested archives too deep',
                  'archive format not inspectable'):
            assert counts.get(r, 0) >= 1, (r, counts)
        assert len(files) > 400 and min(counts[''], counts['key pattern']) > 80, counts
        od.reset_scan_cache()
        for turn in ('cold', 'warm', 'bytes'):
            for name, data in files.items():
                kw = {'data': data} if turn == 'bytes' and len(data) < od.SCAN_CHUNK else {}
                got = od.scan_file(base / name, pats, **kw)
                assert got[:2] == want[name], (turn, name, got[:2], want[name])
                assert turn == 'cold' or got[0] or got[2]['reused'] >= 1, (turn, name)
    finally:
        od.KNOWN_NEEDLES[:] = old


def proof_cached_verdict_never_hides_a_key(base):
    """The verdict cache: identical content is scanned once (the window search is not run again for a copy, on
    disk or inside an archive), and a key is still caught (1) in a file of the same size, name length and time
    as a clean cached one, (2) in a large file, and a large tar member, of the same size as a clean cached one,
    (3) in a cached file changed in place with its size and time kept, (4) when the patterns or the loaded key
    values change after the content was cached, (5) in a plain content cached as a member that is a zip after
    other bytes when it stands on disk; a clean content under a credential name stays out, and an archive cached
    clean in an ordinary part is left out in a drive-only part whose declaration names a member."""
    od.reset_scan_cache()
    pats, rng = od.default_patterns(), random.Random(3)
    runs = []
    real = od.Scanner._run

    def counted(self):
        runs.append(1)
        return real(self)

    def scan(name, data, **kw):
        put(base / name, data)
        runs.clear()
        return od.scan_file(base / name, kw.pop('pats', pats), **kw)[0]

    key = ANT.encode()
    small = rng.randbytes(5000) + b' ' * len(key) + rng.randbytes(50)
    big = rng.randbytes(3 << 20) + b' ' * len(key) + rng.randbytes(50)
    arch = lambda d: tar_bytes({'m.bin': d, 'n.txt': b'ok'})  # noqa: E731
    od.Scanner._run = counted
    try:
        for clean, tag in ((small, 's'), (big, 'b')):
            keyed = clean.replace(b' ' * len(key), key)
            assert len(keyed) == len(clean) and keyed != clean
            assert scan(tag + '1', clean) == '' and runs
            assert scan(tag + '_copy_other_name', clean) == '' and not runs, 'an identical copy was searched again'
            assert scan(tag + '2', keyed) == 'key pattern'                                          # (1), (2)
            st = os.stat(base / (tag + '1'))                                                        # (3)
            (base / (tag + '1')).write_bytes(keyed)
            os.utime(base / (tag + '1'), ns=(st.st_atime_ns, st.st_mtime_ns))
            assert od.scan_file(base / (tag + '1'), pats)[0] == 'key pattern', tag
            assert scan(tag + '3.tar', arch(clean)) == '' and runs
            first = len(runs)
            assert scan(tag + '4.tar', arch(clean) + bytes(512)) == '' and len(runs) < first, 'a member copy'
            assert scan(tag + '5.tar', arch(keyed)) == 'key pattern'
            assert scan(tag + '6.zip', zip_bytes({'other/name.bin': keyed})) == 'key pattern'
            assert scan(tag + '7.zip', zip_bytes({'other/name.bin': clean})) == ''
            marker = clean[100:130]                                                                 # (4)
            od.KNOWN_NEEDLES[:] = [marker]
            assert scan(tag + '_copy_other_name', clean) == 'known key value', tag
            od.KNOWN_NEEDLES[:] = []
            assert scan(tag + '_copy_other_name', clean) == ''
            import re
            more = pats + [re.compile(re.escape(' ' * len(key)))]
            assert scan(tag + '_copy_other_name', clean, pats=more) == 'key pattern', tag
        late = rng.randbytes(9 << 20) + key                          # a file left out late is not searched twice
        assert scan('l1', late) == 'key pattern' and runs and scan('l2', late) == 'key pattern' and not runs
        assert scan('l3', late.replace(key, b' ' * len(key))) == '' and runs
        tail = b'MZ words ' + zip_bytes({'cfg.txt': key * 30})                                      # (5)
        assert scan('holder.tar', tar_bytes({'setup.exe': tail})) == '' and scan('setup.exe', tail) == 'key pattern'
        named = zip_bytes({'x/answer_key.json': b'{}'})
        spec = {'role_folders': ['B'], 'name_contains': ['answer_key']}
        assert scan('named.zip', named) == '' and scan('named.zip', named, spec=spec) == 'declared name inside archive'
    finally:
        od.Scanner._run = real
        od.KNOWN_NEEDLES[:] = []
    sub = base / 'env'
    sub.mkdir()
    env = Env(sub)
    body = b'the very same clean content\n'
    for n in ('note.txt', 'id_rsa', '.env'):
        put(run_dir(env) / n, body)
    put(run_dir(env) / 'a_key.txt', b'the very same clean content ' + key)
    line = env.archive()
    names = set(members_of(env.stored(line['file'])))
    assert PART + '/note.txt' in names and not {PART + '/' + n for n in ('id_rsa', '.env', 'a_key.txt')} & names
    assert line['key_scan']['verdicts_reused'] >= 1, line['key_scan']          # the hard link's twin content


def proof_unchanged_before_scan_is_sound(base):
    """The unchanged test before the scan: a second run over an unchanged part scans no kept file and gives the
    same skip and left-out counts as a full scan; a file left out before is scanned again; other patterns, another
    state of the key sources, a changed file, or a manifest copy that is not the logged one each bring the full
    scan back; the record holds the part, the archive and the scan id only; a renewed rclone token alone changes
    no state, a changed key file does, and no value stands in it."""
    import re
    env = Env(base)
    put(run_dir(env) / 'k.txt', ('see ' + ANT).encode())
    at = lambda h, **kw: od.archive_part(env.paths, PART, env.exe, now=NOW.replace(hour=h), sleep=lambda s: None, **kw)  # noqa
    v1 = at(10)
    full = v1['key_scan']['files_scanned']
    assert v1['verified'] is True and full == len(env.content) + 1

    def skipped(h, scans, **kw):
        got = at(h, **kw)
        assert got.get('skipped') == 'unchanged since %s' % v1['file'], got
        assert got['key_scan']['files_scanned'] == scans, (h, scans, got['key_scan'])
        assert got['key_scan']['left_out'] == {'key pattern': 1}, got['key_scan']

    skipped(11, 1)                                            # only the file left out before is scanned
    skipped(12, full, patterns=od.default_patterns() + [re.compile('nothing like this')])
    skipped(13, full)                                         # the record now stands on the other patterns
    skipped(14, 1)
    assert {Path(p).name for p in od.SOURCES} == {'onedrive_archive.py', 'archive_parts.py', 'backup_coverage.py'}
    od.KEY_SOURCE_STATE.append('changed')
    try:
        skipped(15, full)
    finally:
        od.KEY_SOURCE_STATE.pop()
    skipped(16, full)
    skipped(17, 1)
    rec = json.loads(od.scans_file(env.paths).read_text(encoding='utf-8'))
    assert set(rec) == {PART} and set(rec[PART]) == {'file', 'scan_id'} and re.fullmatch('[0-9a-f]{64}',
                                                                                       rec[PART]['scan_id']), rec
    note = run_dir(env) / 'sub' / 'notes.txt'
    note.write_bytes(note.read_bytes() + ANT.encode())        # a key enters a file of the archive
    v2 = at(18)
    assert not v2.get('skipped') and v2['verified'] is True and PART + '/sub/notes.txt' in v2['left_out'], v2
    Path(v2['manifest_local']).write_bytes(b'{}')
    v3 = at(19)
    assert not v3.get('skipped') and v3['key_scan']['files_scanned'] == full, v3
    cfg, conf = base / 'cfg' / 'config.py', base / 'rc' / 'rclone.conf'
    put(cfg, b'API_KEY = "fixture"\n')
    tok = lambda t: put(conf, ('[od]\ntype = onedrive\ntoken = {"access_token": "%s"}\n' % t).encode())  # noqa: E731
    old_env = os.environ.get('SHIMMER_CONFIG_PATH')
    os.environ['SHIMMER_CONFIG_PATH'] = str(cfg)
    try:
        state = lambda: od.key_source_state(env.main, conf)  # noqa: E731
        tok('T' * 30)
        s1 = state()
        tok('U' * 34)
        assert state() == s1 and 'T' * 30 not in json.dumps(s1) and 'fixture' not in json.dumps(s1), s1
        put(cfg, b'API_KEY = "another"\n# longer\n')
        s2 = state()
        assert s2 != s1
        put(conf, b'[od]\ntype = onedrive\nclient_secret = aaa\n')
        s3 = state()
        put(conf, b'[od]\ntype = onedrive\nclient_secret = bbbb\n')
        assert len({json.dumps(x) for x in (s2, s3, state())}) == 3
    finally:
        os.environ.pop('SHIMMER_CONFIG_PATH') if old_env is None else os.environ.update(SHIMMER_CONFIG_PATH=old_env)


PROOFS = [proof_stream_hashes_equal_archive_bytes, proof_credentials_never_included,
          proof_manifest_of_a_drive_only_part_never_under_git, proof_drive_only_part_counts_only,
          proof_drive_only_failure_names_no_file,
          proof_drive_only_declared_names_never_opened, proof_keep_report_deletes_nothing,
          proof_verification_fails_on_mismatch, proof_only_allowed_rclone_calls,
          proof_dry_run_reads_and_hashes_nothing, proof_unchanged_part_skipped, proof_part_listing_matches_coverage,
          proof_key_scan_whole_file_streaming_utf16, proof_nested_archives_scanned_or_left_out,
          proof_links_never_followed, proof_unchanged_reads_newest_verified_only, proof_change_between_passes_fails,
          proof_manifest_sha_equals_tar_member_bytes, proof_guard_run_lock, proof_guard_trace_lines,
          proof_guard_alert_on_failure, proof_guard_ram_and_disk_wait, proof_f1_vendor_patterns_held_locally,
          proof_f2_unprefixed_key_forms, proof_d1509_code_forms_and_placeholders,
          proof_late_check_separator_forms, proof_f3a_zip_after_other_bytes, proof_f4_declared_member_names,
          proof_f5_remote_failure_alerts, proof_f6_rclone_deadlines, proof_f6_lock_stale_and_takeover,
          proof_f8_left_out_alert, proof_known_key_values, proof_lambda_key_and_hyphen_member,
          proof_new_scan_equals_old_scan, proof_cached_verdict_never_hides_a_key, proof_unchanged_before_scan_is_sound]


def patch_attr(obj, name, value):
    def apply():
        old = getattr(obj, name)
        setattr(obj, name, value)
        return lambda: setattr(obj, name, old)
    return apply


def patch_many(*patches):
    def apply():
        undo = [p() for p in patches]
        return lambda: [u() for u in reversed(undo)]
    return apply


ORIGINAL_GATHER = od.gather_part
ORIGINAL_LIST = od.list_parts


def gather_everything(paths, part, scan=True, patterns=None, stats=None, held=None):
    """gather_part with no leave-out rule and no key scan: every file of the part is kept."""
    files, links, left = od.ap.gather(paths['main'], part, [], paths.get('extra'))
    files += [(lg, str(Path(paths['main']) / lg)) for lg, _ in left]
    if stats is not None:
        stats.update(left_out={}, sha256={lg: od.cov.sha256_file(disk) for lg, disk in files})
    return files, links, []


def count_with_scan(paths, part):
    files, links, left = ORIGINAL_GATHER(paths, part, scan=True)
    return od.file_facts(files), links, left


def legacy_scan(disk, patterns):
    """The scan as it was: whole file read, files up to 5 MB, UTF-8 only, no archive member."""
    data = Path(disk).read_bytes()
    counts = {'bytes_scanned': len(data), 'inner_bytes': 0, 'archives_opened': 0, 'members': 0}
    if len(data) <= 5 * 1024 * 1024 and any(rx.search(data.decode('utf-8', 'ignore')) for rx in patterns):
        return 'key pattern', None, counts
    return '', hashlib.sha256(data).hexdigest(), counts


class BlindHashReader(od.ap.HashReader):
    def read(self, n=-1):
        return self.f.read(n)


class NoHashUpload(od.Upload):
    def __init__(self, cmd, size=0):
        super().__init__(cmd, size=size)
        self.qx = type('Q', (), {'update': lambda s, b: None, 'hex': lambda s: '0' * 40})()


NEUTRALISE = {
    'proof_stream_hashes_equal_archive_bytes': patch_attr(od, 'Upload', NoHashUpload),
    'proof_credentials_never_included': patch_attr(od, 'gather_part', gather_everything),
    'proof_verification_fails_on_mismatch': patch_attr(od, 'verdict', lambda *a: True),
    'proof_only_allowed_rclone_calls': patch_attr(od, 'check_args', lambda args: [str(a) for a in args]),
    'proof_dry_run_reads_and_hashes_nothing': patch_attr(od, 'dry_count', count_with_scan),
    'proof_unchanged_part_skipped': patch_attr(od, 'unchanged_since', lambda *a, **k: None),
    'proof_part_listing_matches_coverage': patch_attr(od, 'list_parts', lambda paths: {
        p: dict(r, excluded=r['excluded'] and '__pycache__' not in p) for p, r in ORIGINAL_LIST(paths).items()}),
    'proof_key_scan_whole_file_streaming_utf16': patch_attr(od, 'scan_file', lambda d, p, **k: legacy_scan(d, p)),
    'proof_nested_archives_scanned_or_left_out': patch_attr(od, 'scan_file', lambda d, p, **k: legacy_scan(d, p)),
    'proof_f1_vendor_patterns_held_locally': patch_attr(od, 'VENDOR_PATTERNS', []),
    'proof_f2_unprefixed_key_forms': patch_many(patch_attr(od, 'FORM_PATTERNS', []),
                                                patch_attr(od, 'base64_texts', lambda text: iter(()))),
    'proof_d1509_code_forms_and_placeholders': patch_many(patch_attr(od, 'FORM_PATTERNS', []),
                                                          patch_attr(od, 'EXTRA_PATTERNS', [])),
    # the separator form as merged in 64040b00: one line end at most, none before the separator
    'proof_late_check_separator_forms': patch_attr(od, 'FORM_PATTERNS', NARROW_FORM),
    'proof_f3a_zip_after_other_bytes': patch_attr(od, 'trailing_zip', lambda f: False),
    'proof_f4_declared_member_names': patch_attr(od, 'member_declared', lambda name, spec: None),
    'proof_manifest_of_a_drive_only_part_never_under_git': patch_attr(od.ap, 'refuse_inside_git_backup',
                                                                       lambda paths, folder: None),
    # the log and printed lines carry the left-out names again
    'proof_drive_only_part_counts_only': patch_attr(od.ap, 'left_counts', lambda left: {
        'left_out_counts': {}, 'left_out': [lg for lg, _ in left]}),
    # an error's whole message written, the file it names with it
    'proof_drive_only_failure_names_no_file': patch_attr(od, 'describe', lambda exc, only: '%s: %s' % (
        type(exc).__name__, exc)),
    # declared exclusions no longer matched: answer keys and role folders archived
    'proof_drive_only_declared_names_never_opened': patch_attr(od.cov, 'excluded_name', lambda *a, **k: ''),
    'proof_keep_report_deletes_nothing': patch_attr(od, 'keep_report', lambda paths, keep: [
        os.remove(ln['manifest_local']) for ln in od.cov.read_log(paths['log'])]),
    'proof_f5_remote_failure_alerts': patch_attr(od, 'on_refused', lambda part, exc, failed: bool(
        od.trace('refused', part=part, reason=str(exc))) and False),
    'proof_f6_rclone_deadlines': patch_attr(od.Upload, '_expire', lambda self: None),
    'proof_f6_lock_stale_and_takeover': patch_attr(od, 'lock_held_report', lambda: od.trace('skipped') and {}),
    'proof_f8_left_out_alert': patch_attr(od, 'alert_left_out', lambda part, key_scan: {}),
    'proof_known_key_values': patch_attr(od, 'known_needles', lambda values: []),
    'proof_lambda_key_and_hyphen_member': patch_many(patch_attr(od, 'LAMBDA_PATTERNS', []),
                                                     patch_attr(od, 'declared_spellings', lambda bit: (bit,))),
    'proof_new_scan_equals_old_scan': patch_attr(od, 'squeeze', lambda data: data.lower()),
    'proof_cached_verdict_never_hides_a_key': patch_attr(od, 'cache_key', lambda digest, where: b'any content'),
    'proof_unchanged_before_scan_is_sound': patch_attr(od, 'scan_id', lambda patterns, spec: '0' * 64),
    'proof_links_never_followed': patch_attr(od.cov, 'is_link', lambda path: False),
    'proof_unchanged_reads_newest_verified_only': patch_attr(od, 'newest_upload', lambda paths, part: max(
        [ln for ln in od.cov.read_log(paths['log']) if ln.get('part') == part and ln.get('manifest_local')],
        key=lambda ln: od.cov.parse_time(ln.get('time')) or 0, default=None)),
    'proof_change_between_passes_fails': patch_attr(od, 'check_member', lambda *a, **k: None),
    'proof_manifest_sha_equals_tar_member_bytes': patch_attr(od.ap, 'HashReader', BlindHashReader),
    'proof_guard_run_lock': patch_attr(od, 'lock', lambda: open(os.devnull)),
    'proof_guard_trace_lines': patch_attr(od, 'trace', lambda *a, **k: None),
    'proof_guard_alert_on_failure': patch_attr(od, 'alert', lambda *a, **k: None),
    'proof_guard_ram_and_disk_wait': patch_attr(od, 'wait_for_room', lambda *a, **k: True),
}


def run(proof):
    od.reset_scan_cache()
    with tempfile.TemporaryDirectory() as t:
        try:
            return proof(Path(t)) or []
        finally:
            os.environ['FAKE_RCLONE_MODE'] = ''
            od.reset_scan_cache()


def neutralised(proof):
    restore = NEUTRALISE[proof.__name__]()
    try:
        run(proof)
    except Exception:
        return True
    finally:
        restore()
    return False


def check(report=print):
    passed, skipped = [], []
    for proof in PROOFS:
        try:
            run(proof)
            if not neutralised(proof):
                return 'FAIL', proof.__name__ + ' still passes when neutralised'
            notes = run(proof)
        except Exception as exc:
            return 'FAIL', '%s: %s %s' % (proof.__name__, type(exc).__name__, str(exc)[:300])
        passed.append(proof.__name__)
        report('PASS ' + proof.__name__)
        for note in notes:
            skipped.append(proof.__name__ + ': ' + note)
            report('  %s (case not proven on this machine; the rest of the proof passed)' % note)
    return 'PASS', ('%d proofs%s, each neutralise, fail, restore, pass, fixture checkout and fake rclone only: '
                    % (len(passed), ', %d link cases SKIP' % len(skipped) if skipped else '') +
                    '4 run guards as drive_paced (lock, trace, ALERT.md, RAM and disk wait); every file is key-scanned whatever its size, in UTF-16 too, archive members included, and what '
                    'cannot be scanned is left out by reason; links and junctions are never followed; the unchanged '
                    'skip reads the newest verified manifest only; a file changed between the passes fails the '
                    'part; the manifest SHA-256s equal the tar members; '
                    'stream hashes equal the stored archive bytes and rcat gets the exact size; credentials and key '
                    'bodies never reach the archive; a size or hash mismatch or a missing hash is never verified; '
                    'only the allowed rclone verbs, flags and remote paths run and no name is overwritten; the dry '
                    'run reads, hashes and starts nothing; an unchanged part is skipped; the cheap --all part listing '
                    'equals backup_coverage\'s walk; the faster scan gives the old scan\'s verdicts and a reused '
                    'verdict never hides a key; a drive-only part (a negotiation set) leaves counts only in the log, '
                    'trace, alerts, printed lines and records, on a failure too, and its declared out-of-scope names are never opened; the '
                    'keep-last-N report deletes nothing')


if __name__ == '__main__':
    status, detail = check()
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
