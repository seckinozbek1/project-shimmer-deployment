"""Proofs for backup_coverage.py and restore_drill.py (D-702 item 4, D-704 item 3; the drive-only roles roots,
operator 16 November 2026 20:41: group roles, check 470), on fixtures only: a temporary main checkout, a fake bare
repository, a fake Drive folder and a fake log. No real data is read or written. Each proof is run as built
(passes), neutralised (must fail), restored (passes).

Google Drive takes no new archive since 11 December 2026 (its writers are retired to scripts/archived), but a
verified archive still there counts, so the proofs build such an archive themselves (archive_now). Groups
no_download_coverage and no_download_drill (D-763, checks 577 and 578): no backup tool reads a file under the Drive
folder, seen through a Python audit hook. Group pause_floor (D-764, check 643): the floor is read at call time.

    py -3.12 -X utf8 tools/loop/backup_coverage_checks.py            # all groups
    py -3.12 -X utf8 tools/loop/backup_coverage_checks.py coverage   # one group (a name of GROUPS)
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive_parts as ap  # noqa: E402
import backup_coverage as cov  # noqa: E402
import restore_drill as rd  # noqa: E402

GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME='fixture', GIT_AUTHOR_EMAIL='fixture@localhost',
               GIT_COMMITTER_NAME='fixture', GIT_COMMITTER_EMAIL='fixture@localhost')
FAKE_KEY = 'sk-' + 'ant-' + 'A' * 30   # a key body for the scan; not a key


def git(repo, *args, inp=None, env=None):
    done = subprocess.run(['git', '--git-dir', str(repo), *args], input=inp, capture_output=True,
                          env=env or GIT_ENV, timeout=120, creationflags=cov.no_window())
    assert done.returncode == 0, done.stderr.decode('utf-8', 'replace')[:200]
    return done.stdout.decode('utf-8', 'replace').strip()


class Fixture:
    """A temporary main checkout with the three roots, a bare repository, a Drive folder and a log."""

    def __init__(self, base):
        self.base = Path(base)
        self.main = self.base / 'main'
        self.paths = {'main': self.main, 'repo': self.base / 'repo', 'drive': self.base / 'drive',
                      'log': self.base / 'backup_log.jsonl', 'manifests': self.base / 'manifests'}
        self.paths['drive'].mkdir()
        self.links = []
        self.write('docs/loop/private/notes/a.md', 'note a\n')
        self.write('docs/loop/private/notes/b.md', 'note b\n')
        self.write('docs/loop/private/LOOP_STATE.md', 'state\n')
        self.write('docs/loop/private/.env', 'NAME=value\n')
        self.write('output/runs/r1.json', '{"r": 1}\n')
        self.write('output/cloud_wheels/w.whl', 'wheel')
        self.write('external/s05/P1/x.bin', 'x' * 1000)
        self.write('external/s05/GATE/ids.json', '[1, 2]\n')
        self.write('external/other/y.txt', 'y\n')

    def write(self, rel, text):
        p = self.main.joinpath(*rel.split('/'))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8', newline='\n')
        return p

    def snapshot(self, logicals):
        """A records/private commit holding these logical paths, as backup_records builds it."""
        repo = self.paths['repo']
        if not repo.exists():
            subprocess.run(['git', 'init', '--bare', '-q', str(repo)], check=True, capture_output=True,
                           creationflags=cov.no_window())
        files = cov.walk(self.main)[0]
        lines = []
        for lg in logicals:
            sha = git(repo, 'hash-object', '-w', '--no-filters', files[lg][0])
            lines.append('100644 %s\t%s\n' % (sha, lg))
        env = dict(GIT_ENV, GIT_INDEX_FILE=str(self.base / 'index'))
        if (self.base / 'index').exists():
            os.remove(self.base / 'index')
        git(repo, 'update-index', '--add', '--index-info', inp=''.join(lines).encode(), env=env)
        tree = git(repo, 'write-tree', env=env)
        commit = git(repo, 'commit-tree', tree, '-m', 'snapshot')
        git(repo, 'update-ref', 'refs/heads/records/private', commit)
        return commit

    def log(self, **line):
        with open(self.paths['log'], 'a', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(line) + '\n')

    def junction(self, rel, target):
        """A junction (Windows) or symlink at rel pointing at target; removed as a link only by close()."""
        link = self.main.joinpath(*rel.split('/'))
        link.parent.mkdir(parents=True, exist_ok=True)
        Path(target).mkdir(parents=True, exist_ok=True)
        if os.name == 'nt':
            import _winapi
            _winapi.CreateJunction(str(target), str(link))
        else:
            os.symlink(str(target), str(link), target_is_directory=True)
        self.links.append(link)
        return link

    def close(self):
        for link in self.links:      # the link alone, never its target (DELETE-SAFE-A)
            if os.name == 'nt':
                os.rmdir(link)
            else:
                os.unlink(link)
        self.links = []

    def report(self, **kw):
        return cov.coverage(self.paths, secret_check=lambda u: set(), **kw)


def row(report, part):
    return {r['part']: r for r in report['parts']}[part]


def with_fixture(fn):
    def run():
        with tempfile.TemporaryDirectory() as t:
            fx = Fixture(t)
            try:
                fn(fx)
            finally:
                fx.close()
    run.__name__ = fn.__name__
    return run


def archive_now(fx, part, when=None):
    """A verified Google Drive archive of the part as the retired drive_archive tool left it: the tar.gz and its
    manifest in the fixture Drive folder, the local manifest copy, the log line (returned). The files are chosen by
    archive_parts.gather, the walk the live OneDrive archive uses."""
    import onedrive_archive as oa
    when = when or dt.datetime.now().astimezone()
    files, links, left = ap.gather(fx.main, part, ap.strict_patterns(), fx.paths.get('extra'))
    stem = part.replace('/', '__').replace('(', '').replace(')', '') + '__' + when.strftime('%Y%m%d-%H%M%S')
    folder = fx.paths['drive'] / ('parts_' + when.strftime('%Y%m%d'))
    folder.mkdir(parents=True, exist_ok=True)
    target, manifest = folder / (stem + '.tar.gz'), folder / (stem + '.manifest.json')
    with open(target, 'wb') as f:
        _, entries = oa.tar_gz(f, files=files, hash_members=True)
    local = fx.paths['manifests'] / manifest.name
    local.parent.mkdir(parents=True, exist_ok=True)
    for copy in (manifest, local):
        copy.write_text(json.dumps({'part': part, 'archive': target.name, 'entries': entries}), encoding='utf-8')
    line = dict(part=part, source=part.rsplit('/', 1)[0] if part.endswith('/' + cov.LOOSE) else part, file=str(target),
                bytes=target.stat().st_size, sha256=cov.sha256_file(target), files=len(files),
                links_not_followed=len(links), manifest=str(manifest), manifest_local=str(local),
                manifest_sha256=cov.sha256_file(local), verified=True, time=when.isoformat(timespec='seconds'),
                tool='drive_archive')
    if cov.drive_only(part):
        line.update(ap.left_counts(left), drive_only=True)
    else:
        line.update(links=links, left_out=[p for p, _ in left])
    fx.log(**line)
    return line


# --- coverage -------------------------------------------------------------------------------------------

@with_fixture
def proof_git_blob_ids_decide(fx):
    fx.snapshot(['private/notes/a.md', 'private/notes/b.md', 'private/LOOP_STATE.md', 'output/runs/r1.json'])
    fx.write('docs/loop/private/notes/a.md', 'note a, changed after the snapshot\n')
    r = fx.report()
    notes = row(r, 'private/notes')
    assert notes['status'] == 'STALE', notes['status']
    assert [g[0] for g in notes['gap']] == ['private/notes/a.md'], notes['gap']
    assert row(r, 'private/(files)')['status'] == 'COVERED'
    assert row(r, 'output/runs')['status'] == 'COVERED'
    assert row(r, 'output/cloud_wheels')['status'] == 'EXCLUDED'
    assert row(r, 'external/s05/P1')['status'] == 'NOT COVERED'


@with_fixture
def proof_drive_needs_verified_and_size(fx):
    good = archive_now(fx, 'external/s05/GATE')
    assert good['verified'] is True
    # a second archive of P1 whose logged size is wrong, and a third marked not verified
    bad = archive_now(fx, 'external/s05/P1', when=dt.datetime.now().astimezone() + dt.timedelta(seconds=1))
    lines = [json.loads(x) for x in fx.paths['log'].read_text(encoding='utf-8').splitlines()]
    lines[1]['bytes'] += 1
    lines.append(dict(lines[1], bytes=lines[1]['bytes'] - 1, verified=False))
    fx.paths['log'].write_text(''.join(json.dumps(x) + '\n' for x in lines), encoding='utf-8')
    assert bad['file']
    r = fx.report()
    assert row(r, 'external/s05/GATE')['status'] == 'COVERED'
    assert row(r, 'external/s05/P1')['status'] == 'NOT COVERED', row(r, 'external/s05/P1')['status']


@with_fixture
def proof_links_recorded_never_followed(fx):
    fx.junction('docs/loop/private/notes/jlink', fx.base / 'outside')
    (fx.base / 'outside' / 'secret_target.txt').write_text('outside\n', encoding='utf-8')
    r = fx.report()
    assert 'private/notes/jlink' in r['links'], r['links']
    assert row(r, 'private/notes')['links'] == ['private/notes/jlink']
    walked = [lg for p in r['parts'] for lg, *_ in p['gap']]
    assert not any('jlink/' in lg for lg in walked), walked


@with_fixture
def proof_exit_on_irreplaceable_gap(fx):
    argv = ['--main', str(fx.main), '--repo', str(fx.paths['repo']), '--drive', str(fx.paths['drive']),
            '--log', str(fx.paths['log']), '--result-dir', str(fx.base / 'results')]
    fx.snapshot(['private/notes/a.md', 'private/notes/b.md', 'private/LOOP_STATE.md'])
    for part in ('external/s05/GATE', 'external/s05/P1'):
        archive_now(fx, part)
    # only output/runs and external/other are not covered: not irreplaceable, exit 0
    assert quiet(cov.main, argv) == 0
    fx.write('external/s05/P1/new_evidence.json', '{}\n')
    r = fx.report()
    assert [x['part'] for x in cov.faults(r)] == ['external/s05/P1'], cov.faults(r)
    assert quiet(cov.main, argv) == 1


@with_fixture
def proof_credentials_and_held_back_excluded(fx):
    fx.write('output/runs/held.json', '{"held": true}\n')
    fx.log(tool='backup_records', time='2026-11-16T10:00:00+03:00', held_back_for_review=['output/runs/held.json'])
    r = fx.report()
    priv = row(r, 'private/(files)')
    assert 'private/.env' in priv['excluded'], priv['excluded']
    assert 'private/.env' not in [g[0] for g in priv['gap']]
    assert 'output/runs/held.json' in row(r, 'output/runs')['excluded']


@with_fixture
def proof_time_only_legacy_archive(fx):
    target = fx.paths['drive'] / 'external_20261116' / 's05__P1.tar.gz'
    target.parent.mkdir()
    body = b'not read: judged by time'
    target.write_bytes(body)
    later = dt.datetime.now().astimezone() + dt.timedelta(seconds=60)
    fx.log(tool='drive_external', part='s05__P1', file=str(target), bytes=target.stat().st_size, verified=True,
           sha256=hashlib.sha256(body).hexdigest(), time=later.isoformat(timespec='seconds'))
    assert row(fx.report(), 'external/s05/P1')['status'] == 'COVERED'
    p = fx.main / 'external' / 's05' / 'P1' / 'x.bin'
    future = time.time() + 3600
    os.utime(p, (future, future))
    assert row(fx.report(), 'external/s05/P1')['status'] == 'STALE'


def without_local_manifest(fx, line):
    """The log line as an archive written before D-763 left it: no local manifest copy, so judged by time."""
    os.replace(line['manifest_local'], line['manifest_local'] + '.moved')
    lines = [json.loads(x) for x in fx.paths['log'].read_text(encoding='utf-8').splitlines()]
    for x in lines:
        if x.get('file') == line['file']:
            x.pop('manifest_local', None)
    fx.paths['log'].write_text(''.join(json.dumps(x) + '\n' for x in lines), encoding='utf-8')


@with_fixture
def proof_loose_files_archive_covers_only_its_part(fx):
    """19 November 2026: the time-judged archive of external/s05/(files) (logged with source external/s05) made
    every older folder of external/s05 look covered, external/s05/NIGHT_gpu_release among them, which no backup
    ever held. A part never backed up comes out NOT COVERED with no file counted as held; the loose files' own part stays COVERED."""
    fx.write('external/s05/README.md', 'loose file\n')
    fx.write('external/s05/NEVER_BACKED/run.json', '{"run": 1}\n')
    line = archive_now(fx, 'external/s05/(files)', when=dt.datetime.now().astimezone() + dt.timedelta(seconds=60))
    assert line['verified'] is True and line['source'] == 'external/s05', line
    without_local_manifest(fx, line)
    r = fx.report()
    never = row(r, 'external/s05/NEVER_BACKED')
    assert never['status'] == 'NOT COVERED' and never['drive_files'] == 0 and never['drive_time'] is None, never
    assert row(r, 'external/s05/(files)')['status'] == 'COVERED', row(r, 'external/s05/(files)')
    assert row(r, 'external/s05/P1')['status'] == 'NOT COVERED'
    # a verified record of the exact part covers it; a line without its SHA-256 does not
    archive_now(fx, 'external/s05/NEVER_BACKED')
    assert row(fx.report(), 'external/s05/NEVER_BACKED')['status'] == 'COVERED'
    lines = [json.loads(x) for x in fx.paths['log'].read_text(encoding='utf-8').splitlines()]
    lines[-1].pop('sha256')
    fx.paths['log'].write_text(''.join(json.dumps(x) + '\n' for x in lines), encoding='utf-8')
    assert row(fx.report(), 'external/s05/NEVER_BACKED')['status'] == 'NOT COVERED'


@with_fixture
def proof_result_file_written(fx):
    """Each run writes its result (latest and a dated copy): counts, part names, status with reason; never a
    path inside a part or a file's content."""
    out = fx.base / 'results'
    argv = ['--main', str(fx.main), '--repo', str(fx.paths['repo']), '--drive', str(fx.paths['drive']),
            '--log', str(fx.paths['log']), '--result-dir', str(out)]
    code = quiet(cov.main, argv)
    latest = out / cov.RESULT_NAME
    assert latest.is_file(), 'no result file'
    text = latest.read_text(encoding='utf-8')
    data = json.loads(text)
    dated = list((out / cov.RESULT_HISTORY).glob('backup_coverage_*.json'))
    assert len(dated) == 1 and json.loads(dated[0].read_text(encoding='utf-8')) == data
    assert data['exit'] == code and data['readable'] is True and data['parts_total'] == len(data['parts'])
    rows = {p['part']: p for p in data['parts']}
    assert rows['external/s05/P1']['status'] == 'NOT COVERED' and 'no verified Drive archive' in \
        rows['external/s05/P1']['reason'], rows['external/s05/P1']
    assert 'external/s05/P1' in data['not_covered'] and data['counts'].get('NOT COVERED', 0) >= 1
    for leak in ('x.bin', 'ids.json', 'note a', 'NAME=value', str(fx.main), json.dumps(str(fx.main))[1:-1]):
        assert leak not in text, leak


# --- OneDrive (the changeover, 10 December 2026) --------------------------------------------------------

def onedrive_now(fx, part, left_out=(), verified=True, when=None):
    """What onedrive_archive.archive_part leaves behind for a part (its tar.gz kept in the fixture, its local
    manifest copy, its log line), built by its own tar_gz; returns (archive path, log line)."""
    import onedrive_archive as oa
    when = when or dt.datetime.now().astimezone()
    files = [(lg, i[0]) for lg, i in sorted(cov.walk(fx.main)[0].items())
             if cov.part_of(lg) == part and lg not in left_out]
    stem = part.replace('/', '__') + '__' + when.strftime('%Y%m%d-%H%M%S-%f')
    archive = fx.base / (stem + '.tar.gz')
    with open(archive, 'wb') as f:
        _, entries = oa.tar_gz(f, files=files, hash_members=True)
    manifest = fx.base / 'manifests' / (stem + '.manifest.json')
    manifest.parent.mkdir(exist_ok=True)
    manifest.write_text(json.dumps({'part': part, 'entries': entries}), encoding='utf-8')
    line = dict(tool='onedrive_archive', part=part, file='%s/parts_20261210/%s.tar.gz' % (oa.DEST, stem),
                bytes=archive.stat().st_size, sha256=cov.sha256_file(archive), verified=verified,
                manifest_local=str(manifest), manifest_sha256=cov.sha256_file(manifest), time=when.isoformat())
    fx.log(**line)
    return archive, line


@with_fixture
def proof_onedrive_counts_by_its_manifest(fx):
    """A verified OneDrive line with its local manifest covers the part, and the report says which store does; a
    file changed since is a gap, as for Drive."""
    assert row(fx.report(), 'external/s05/P1')['covered_by'] == 'no store'
    onedrive_now(fx, 'external/s05/P1')
    report = fx.report()
    r = row(report, 'external/s05/P1')
    assert r['status'] == 'COVERED' and r['covered_by'] == 'OneDrive' and r['onedrive_files'] == 1, r
    assert r['drive_files'] == 0 and r['drive_time'] is None and r['onedrive_not_in_manifest'] == 0, r
    assert 'covered by: OneDrive' in cov.render(report)
    archive_now(fx, 'external/s05/GATE')
    onedrive_now(fx, 'external/s05/GATE')
    data = cov.summary(fx.report(), 0)
    rows = {p['part']: p for p in data['parts']}
    assert rows['external/s05/GATE']['covered_by'] == 'Drive, OneDrive', rows['external/s05/GATE']
    assert rows['external/s05/P1']['covered_by'] == 'OneDrive', rows['external/s05/P1']
    assert data['onedrive_archives'] == {'counted': 2, 'not_counted': 0, 'files_not_in_manifests': 0}, data
    fx.write('external/s05/P1/x.bin', 'y' * 1001)
    assert row(fx.report(), 'external/s05/P1')['status'] == 'STALE'


@with_fixture
def proof_onedrive_refused_lines_never_count(fx):
    """Not verified, no manifest, a manifest that is not the logged one, or a newer line not verified: never
    counted, and the report says why."""
    _, line = onedrive_now(fx, 'external/s05/P1', verified=False)
    r = row(fx.report(), 'external/s05/P1')
    assert r['status'] == 'NOT COVERED' and r['onedrive_refused'] == 'newest upload not verified', r
    start = dt.datetime.now().astimezone()
    _, line = onedrive_now(fx, 'external/s05/P1', when=start + dt.timedelta(seconds=1))
    assert row(fx.report(), 'external/s05/P1')['status'] == 'COVERED'
    manifest = Path(line['manifest_local'])
    body = manifest.read_bytes()
    manifest.write_bytes(body + b' ')
    r = row(fx.report(), 'external/s05/P1')
    assert r['status'] == 'NOT COVERED' and 'SHA-256' in r['onedrive_refused'], r
    os.replace(manifest, str(manifest) + '.moved')
    report = fx.report()
    r = row(report, 'external/s05/P1')
    assert r['status'] == 'NOT COVERED' and r['onedrive_refused'] == 'local manifest missing', r
    assert 'OneDrive not counted (local manifest missing)' in cov.render(report)
    manifest.write_bytes(body)
    assert row(fx.report(), 'external/s05/P1')['status'] == 'COVERED'
    onedrive_now(fx, 'external/s05/P1', verified=False, when=start + dt.timedelta(seconds=2))
    assert row(fx.report(), 'external/s05/P1')['status'] == 'NOT COVERED'


@with_fixture
def proof_onedrive_left_out_files_stay_visible(fx):
    """A file the key scan left out of a verified archive is counted as not in the manifest and stays a gap."""
    fx.write('external/s05/P1/left.txt', 'left out by the key scan\n')
    onedrive_now(fx, 'external/s05/P1', left_out=('external/s05/P1/left.txt',))
    report = fx.report()
    r = row(report, 'external/s05/P1')
    assert r['onedrive_not_in_manifest'] == 1 and r['status'] == 'STALE', r
    assert [g[0] for g in r['gap']] == ['external/s05/P1/left.txt'] and r['covered_by'] == 'partly by OneDrive', r
    assert 'not in the OneDrive manifest 1' in cov.render(report)
    assert 'external/s05/P1' in [f['part'] for f in cov.faults(report)]


@with_fixture
def proof_onedrive_leaves_drive_counting_unchanged(fx):
    """With OneDrive holding a part, what the report says of Drive's hold on it stays as it was: no file and no
    time, the same bytes not on Drive, a held-back file still excluded."""
    fx.write('external/s05/P1/held.json', '{}\n')
    fx.log(tool='backup_records', time='2026-11-16T10:00:00+03:00', held_back_for_review=['external/s05/P1/held.json'])
    keys = ('files', 'drive_files', 'drive_time', 'located_files', 'excluded', 'gap_bytes_without_onedrive')
    seen = []
    for _ in range(2):
        r = row(fx.report(), 'external/s05/P1')
        seen.append({k: r[k] for k in keys})
        onedrive_now(fx, 'external/s05/P1')
    assert seen[0] == seen[1], seen
    assert seen[0] == {'files': 2, 'drive_files': 0, 'drive_time': None, 'located_files': 0,
                       'excluded': ['external/s05/P1/held.json'], 'gap_bytes_without_onedrive': 1000}, seen
    assert row(fx.report(), 'external/s05/P1')['status'] == 'COVERED'


# --- declared exclusions, located copies, declared parts --------------------------------------------------

@with_fixture
def proof_declared_exclusions_leave_out_bundles(fx):
    """config/drive_archive_exclusions.json (here a fixture copy): a sealed asset bundle and a large
    hard-linked copy stay out of the archive (a Drive one, and the OneDrive one's own list), the evidence beside
    them goes in, and the part is COVERED."""
    import onedrive_archive as oa
    cfg = fx.base / 'drive_archive_exclusions.json'
    cfg.write_text(json.dumps({'rules': [
        {'id': 'sealed-asset-bundle', 'glob': 'external/s05/*/admitted/*/assets.tar', 'reason': 'fixture'},
        {'id': 'hard-linked-large', 'min_bytes': 100, 'min_links': 2, 'reason': 'fixture'}]}), encoding='utf-8')
    fx.write('external/s05/P3/admitted/B1/assets.tar', 'w' * 2000)
    fx.write('external/s05/P3/admitted/B1/evidence.json', '{"e": 1}\n')
    frozen = fx.write('external/s05/P3/frozen_copy.bin', 'f' * 500)
    os.link(frozen, fx.base / 'frozen_store_copy.bin')          # a second link, outside the checkout
    old = cov.ARCHIVE_EXCLUSIONS
    cov.ARCHIVE_EXCLUSIONS = cfg
    try:
        line = archive_now(fx, 'external/s05/P3')
        import tarfile
        with tarfile.open(line['file'], 'r:gz') as t:
            names = t.getnames()
        assert names == ['external/s05/P3/admitted/B1/evidence.json'], names
        assert sorted(line['left_out']) == ['external/s05/P3/admitted/B1/assets.tar',
                                            'external/s05/P3/frozen_copy.bin'], line['left_out']
        files, _, left = oa.gather_part(fx.paths, 'external/s05/P3', scan=False)
        assert [p for p, _ in files] == names and sorted(p for p, _ in left) == sorted(line['left_out']), (files, left)
        assert row(fx.report(), 'external/s05/P3')['status'] == 'COVERED', row(fx.report(), 'external/s05/P3')
    finally:
        cov.ARCHIVE_EXCLUSIONS = old


@with_fixture
def proof_vanished_and_lock_files_never_fatal(fx):
    """A file gone between the folder listing and its stat is skipped and counted as vanished, never fatal, and a
    file a declared not_parts glob of config/drive_archive_exclusions.json matches (here private/*.lock, the
    budget ledger's lock) belongs to no part (the coverage run of 18 November 16:22 failed on such a lock)."""
    cfg = fx.base / 'drive_archive_exclusions.json'
    cfg.write_text(json.dumps({'rules': [], 'not_parts': [
        {'id': 'private-lock-files', 'glob': 'private/*.lock', 'reason': 'fixture'}]}), encoding='utf-8')
    fx.write('docs/loop/private/budget_ledger.jsonl.lock', '{"pid": 1}\n')
    gone = fx.main / 'external' / 'other' / 'y.txt'
    real = cov.stat_entry

    def vanishing(path):
        if Path(path) == gone:
            raise FileNotFoundError(2, 'The system cannot find the file specified', str(path))
        return real(path)
    old = cov.ARCHIVE_EXCLUSIONS, cov.stat_entry
    cov.ARCHIVE_EXCLUSIONS, cov.stat_entry = cfg, vanishing
    try:
        report = fx.report()
        listed = cov.walk(fx.main)[0]
        text = cov.render(report)
    finally:
        cov.ARCHIVE_EXCLUSIONS, cov.stat_entry = old
    assert report['vanished'] == ['external/other/y.txt'], report['vanished']
    assert report['not_parts'] == 1, report['not_parts']
    assert 'private/budget_ledger.jsonl.lock' not in listed and 'external/other/y.txt' not in listed
    assert 'vanished during the scan' in text and 'not parts by declaration' in text


@with_fixture
def proof_located_copy_covers_a_part(fx):
    """A part too large for Drive is covered by a verified located_copy line (location and hash) for the
    files written no later than the copy (Seckin 18 November 15:20)."""
    assert row(fx.report(), 'external/s05/P1')['status'] == 'NOT COVERED'
    later = dt.datetime.now().astimezone() + dt.timedelta(seconds=60)
    fx.log(tool='located_copy', part='external/s05/P1', location='lambda-fs:fixture/external/s05/P1',
           sha256='0' * 64, bytes=1000, verified=True, time=later.isoformat(timespec='seconds'))
    r = row(fx.report(), 'external/s05/P1')
    assert r['status'] == 'COVERED' and r['located']['location'].startswith('lambda-fs:'), r


WHEELS = 'output/cloud_wheels/ordinary_final_cp312'


@with_fixture
def proof_declared_wheelhouse_part_accepted(fx):
    """The shipped config/backup_extra_roots.json declares output/cloud_wheels/ordinary_final_cp312 a drive-only
    part (supervisor, 19 November 2026): it is reported as a part of its own, NOT COVERED until archived, taken by
    the OneDrive archive's --all list, and COVERED by a OneDrive or a Drive archive of it; every other wheel folder
    stays excluded as regenerable. The roles root resolves beside the fixture, so it is missing."""
    import onedrive_archive as oa
    fx.write(WHEELS + '/pkg-1.0-py3-none-any.whl', 'pinned wheel')
    fx.write('output/cloud_wheels/linux_cp312/other-1.0-py3-none-any.whl', 'older wheel')
    fx.paths['extra'] = cov.extra_roots(fx.main, environ={})
    assert fx.paths['extra']['roots'] == [], fx.paths['extra']['roots']
    r = fx.report()
    wheels = row(r, WHEELS)
    assert wheels['status'] == 'NOT COVERED' and wheels['drive_only'] and wheels['files'] == 1, wheels
    assert wheels['git_time'] is None and not wheels['irreplaceable'], wheels
    rest = row(r, 'output/cloud_wheels')
    assert rest['status'] == 'EXCLUDED' and rest['files'] == 0, rest
    assert not any(p['part'].startswith('output/cloud_wheels/linux') for p in r['parts'])
    listed = oa.list_parts(fx.paths)
    assert listed[WHEELS]['excluded'] is False and listed['output/cloud_wheels']['excluded'] is True, listed
    onedrive_now(fx, WHEELS)
    assert row(fx.report(), WHEELS)['covered_by'] == 'OneDrive'
    line = archive_now(fx, WHEELS)
    import tarfile
    with tarfile.open(line['file'], 'r:gz') as t:
        names = t.getnames()
    assert line['verified'] is True and names == [WHEELS + '/pkg-1.0-py3-none-any.whl'], names
    both_stores = row(fx.report(), WHEELS)
    assert both_stores['status'] == 'COVERED' and both_stores['covered_by'] == 'Drive, OneDrive', both_stores


# --- restore drill --------------------------------------------------------------------------------------

def drill_setup(fx):
    fx.snapshot(['private/notes/a.md', 'private/notes/b.md', 'private/LOOP_STATE.md'])
    archive_now(fx, 'external/s05/GATE')
    return fx.base / 'scratch'


@with_fixture
def proof_drill_restores_and_matches(fx):
    scratch = drill_setup(fx)
    before = {lg: cov.sha256_file(i[0]) for lg, i in cov.walk(fx.main)[0].items()}
    s = rd.drill(fx.paths, scratch, settle=0)
    assert s['result'] == 'PASS', s
    # private/(files) holds the excluded .env, so the smallest fully held git part is private/notes
    assert {k['kind']: k['part'] for k in s['kinds']} == {'git': 'private/notes', 'drive': 'external/s05/GATE'}, s
    assert Path(s['folder']).is_dir() and Path(s['folder']).parent == scratch
    assert (Path(s['folder']) / 'git' / 'private' / 'notes' / 'a.md').is_file()
    assert {lg: cov.sha256_file(i[0]) for lg, i in cov.walk(fx.main)[0].items()} == before


@with_fixture
def proof_drill_detects_a_difference(fx):
    scratch = drill_setup(fx)
    fx.write('docs/loop/private/notes/a.md', 'changed after the snapshot, same size?\n')
    s = rd.drill(fx.paths, scratch, kinds=['git'], part='private/notes', settle=0)
    assert s['result'] == 'FAIL', s
    assert ['private/notes/a.md', 'hash differs'] in [list(m) for m in s['kinds'][0]['mismatches']], s


@with_fixture
def proof_drill_refuses_inside_main(fx):
    drill_setup(fx)
    try:
        rd.drill(fx.paths, fx.main / 'scratch', settle=0)
    except rd.DrillRefused:
        assert not (fx.main / 'scratch').exists()
        return
    raise AssertionError('a drill folder inside the main checkout was accepted')


FAKE_RCLONE = """import json, sys, time
from pathlib import Path
here = Path(__file__).resolve().parent
with open(here / 'calls.jsonl', 'a') as f:
    f.write(json.dumps(sys.argv[1:]) + '\\n')
cfg = json.loads((here / 'fake.json').read_text())
time.sleep(cfg.get('sleep', 0))
sys.stdout.buffer.write(Path(cfg['body']).read_bytes())
sys.exit(cfg.get('exit', 0))
"""


class FakeRclone:
    """rclone mocked: a local program that records its arguments and prints one fixture file (no network). The
    drill's declared limits come from a fixture config."""

    def __init__(self, fx, body, max_bytes=1 << 20, deadline=60):
        self.fx, self.n = fx, 0
        self.dir = fx.base / 'fake_rclone'
        self.dir.mkdir()
        (self.dir / 'rclone.py').write_text(FAKE_RCLONE, encoding='utf-8')
        self.serve(body)
        self.limits(max_bytes, deadline)

    def serve(self, body, **kw):
        (self.dir / 'fake.json').write_text(json.dumps(dict(kw, body=str(body))), encoding='utf-8')

    def limits(self, max_bytes, deadline):
        (self.dir / 'cfg.json').write_text(json.dumps({'restore_drill': {
            'onedrive_max_bytes': max_bytes, 'onedrive_deadline_s': deadline}}), encoding='utf-8')

    def calls(self):
        p = self.dir / 'calls.jsonl'
        return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []

    def drill(self, part=None):
        self.n += 1
        undo = both(patch_attr(rd, 'onedrive_exe', lambda: [sys.executable, str(self.dir / 'rclone.py')]),
                    patch_attr(cov, 'NO_DOWNLOAD_CONFIG', self.dir / 'cfg.json'))()
        try:
            return rd.drill(self.fx.paths, self.fx.base / ('od_scratch%d' % self.n), kinds=['onedrive'], part=part,
                            settle=0)
        finally:
            undo()


def relog(fx, line):
    fx.paths['log'].write_text(json.dumps(line) + '\n', encoding='utf-8')


@with_fixture
def proof_onedrive_drill_fetches_and_matches(fx):
    """The newest counted archive within the limit is fetched by one read-only rclone cat and matches its logged
    size and SHA-256 and the manifest's members (a hard link inside the archive among them)."""
    import onedrive_archive as oa
    start = dt.datetime.now().astimezone()
    os.link(fx.main / 'external/s05/GATE/ids.json', fx.main / 'external/s05/GATE/ids_link.json')
    onedrive_now(fx, 'external/other', when=start - dt.timedelta(hours=2))
    archive, line = onedrive_now(fx, 'external/s05/GATE', when=start - dt.timedelta(hours=1))
    fake = FakeRclone(fx, archive)
    s = fake.drill()
    k = s['kinds'][0]
    assert s['result'] == 'PASS' and k['part'] == 'external/s05/GATE' and k['files'] == k['restored'] == 2, s
    assert fake.calls() == [['cat', '--count', str(line['bytes'] + 1), '--retries', '1', '--log-level', 'ERROR',
                             line['file']]], fake.calls()
    assert line['file'].startswith(oa.DEST + '/')
    assert Path(s['folder'], 'onedrive', 'archive.tar.gz').is_file() and fx.base in Path(s['folder']).parents


@with_fixture
def proof_onedrive_drill_detects_damage(fx):
    """Other bytes of the same size, a short file, a failing rclone, and an archive whose members are not the
    manifest's all FAIL."""
    archive, line = onedrive_now(fx, 'external/s05/GATE')
    body = archive.read_bytes()
    fake = FakeRclone(fx, archive)
    damaged = fx.base / 'damaged'
    for data, word in ((body[:-1] + bytes([body[-1] ^ 1]), 'SHA-256'), (body[:-1], 'size')):
        damaged.write_bytes(data)
        fake.serve(damaged)
        k = fake.drill()['kinds'][0]
        assert k['result'] == 'FAIL' and word in k['mismatches'][0][1], k
    fake.serve(archive, exit=3)
    k = fake.drill()['kinds'][0]
    assert k['result'] == 'FAIL' and 'rclone cat exit 3' in k['reason'], k
    fake.serve(archive)
    manifest = Path(line['manifest_local'])
    data = json.loads(manifest.read_text(encoding='utf-8'))
    for entries in ([dict(data['entries'][0], sha256='0' * 64)], data['entries'] + [dict(data['entries'][0], path='x')]):
        manifest.write_text(json.dumps(dict(data, entries=entries)), encoding='utf-8')
        relog(fx, dict(line, manifest_sha256=cov.sha256_file(manifest)))
        k = fake.drill()['kinds'][0]
        assert k['result'] == 'FAIL' and k['mismatches'], k


@with_fixture
def proof_onedrive_drill_refuses_before_rclone(fx):
    """Above the declared size, not verified, or a remote name outside the backup folder: no rclone call at all."""
    archive, line = onedrive_now(fx, 'external/s05/GATE')
    fake = FakeRclone(fx, archive, max_bytes=line['bytes'] - 1)
    for bad in (line, dict(line, verified=False), dict(line, file='od:elsewhere/parts_20261210/x.tar.gz'),
                dict(line, file=line['file'].replace('parts_20261210/', 'parts_20261210/../'))):
        relog(fx, bad)
        s = fake.drill()
        assert s['result'] == 'FAIL' and not fake.calls(), (s, fake.calls())
        fake.limits(1 << 20, 60)
    relog(fx, line)
    assert fake.drill()['result'] == 'PASS' and len(fake.calls()) == 1


@with_fixture
def proof_onedrive_drill_has_a_deadline(fx):
    archive, _ = onedrive_now(fx, 'external/s05/GATE')
    fake = FakeRclone(fx, archive, deadline=1)
    fake.serve(archive, sleep=8)
    began = time.monotonic()
    k = fake.drill()['kinds'][0]
    assert k['result'] == 'FAIL' and 'deadline' in k['reason'] and time.monotonic() - began < 6, k


# --- drive-only roots (operator, 16 November 2026 20:41) -------------------------------------------------

SENTINEL = 'zq_inner_name'          # inner file names carry it; no printed or logged line may


class RolesFixture(Fixture):
    """The checkout fixture plus a roles root beside it, read through the shipped config/backup_extra_roots.json
    with SHIMMER_ROLES_ROOT pointing at it."""

    def __init__(self, base):
        super().__init__(base)
        self.roles = self.base / 'roles_root'
        for rel, text in (('_xfer/ex1/%s_a.txt' % SENTINEL, 'exchange a\n'), ('_xfer/ex2/%s_b.txt' % SENTINEL, 'b\n'),
                          ('_xfer/B/%s_hidden.txt' % SENTINEL, 'role B\n'),
                          ('N/set1/%s_t1.txt' % SENTINEL, 'negotiation text\n'),
                          ('N/set1/answer_key.json', '{"k": 1}\n'), ('N/%s_loose.txt' % SENTINEL, 'loose\n'),
                          ('B/x.txt', 'role B\n'), ('_seckin/y.txt', 'operator\n')):
            p = self.roles.joinpath(*rel.split('/'))
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding='utf-8', newline='\n')
        self.environ = {'SHIMMER_ROLES_ROOT': str(self.roles)}
        self.paths['extra'] = cov.extra_roots(self.main, environ=self.environ)

    def roles_junction(self, rel, target):
        """A link under the roles root; removed as a link only by close()."""
        link = self.roles.joinpath(*rel.split('/'))
        Path(target).mkdir(parents=True, exist_ok=True)
        if os.name == 'nt':
            import _winapi
            _winapi.CreateJunction(str(target), str(link))
        else:
            os.symlink(str(target), str(link), target_is_directory=True)
        self.links.append(link)
        return link

    def roles_write(self, rel, text):
        p = self.roles.joinpath(*rel.split('/'))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8', newline='\n')
        return p


def with_roles(fn):
    def run():
        with tempfile.TemporaryDirectory() as t:
            fx = RolesFixture(t)
            try:
                fn(fx)
            finally:
                fx.close()
    run.__name__ = fn.__name__
    return run


@with_roles
def proof_roles_parts_covered_by_drive_only(fx):
    r = fx.report()
    ex1 = row(r, 'roles/_xfer/ex1')
    assert ex1['status'] == 'NOT COVERED' and ex1['drive_only'], ex1
    assert ex1['irreplaceable'] == 'role exchange', ex1['irreplaceable']
    assert row(r, 'roles/N/set1')['irreplaceable'] == 'negotiation set'
    assert row(r, 'roles/N/(files)')['files'] == 1
    assert 'roles/_xfer/ex1' in [x['part'] for x in cov.faults(r)]
    archive_now(fx, 'roles/_xfer/ex1')
    assert row(fx.report(), 'roles/_xfer/ex1')['status'] == 'COVERED'
    fx.roles_write('_xfer/ex1/%s_new.txt' % SENTINEL, 'new\n')
    assert row(fx.report(), 'roles/_xfer/ex1')['status'] == 'STALE'


@with_roles
def proof_git_never_counts_or_carries_drive_only(fx):
    # a records snapshot that (wrongly) holds a roles/ path with the file's exact blob id
    disk = fx.roles / '_xfer' / 'ex2' / ('%s_b.txt' % SENTINEL)
    repo = fx.paths['repo']
    subprocess.run(['git', 'init', '--bare', '-q', str(repo)], check=True, capture_output=True,
                   creationflags=cov.no_window())
    sha = git(repo, 'hash-object', '-w', '--no-filters', str(disk))
    env = dict(GIT_ENV, GIT_INDEX_FILE=str(fx.base / 'index'))
    git(repo, 'update-index', '--add', '--index-info',
        inp=('100644 %s\troles/_xfer/ex2/%s_b.txt\n' % (sha, SENTINEL)).encode(), env=env)
    git(repo, 'update-ref', 'refs/heads/records/private', git(repo, 'commit-tree', git(repo, 'write-tree', env=env),
                                                                   '-m', 'snapshot'))
    r = fx.report()
    ex2 = row(r, 'roles/_xfer/ex2')
    assert ex2['git_files'] == 0 and ex2['git_time'] is None and ex2['status'] == 'NOT COVERED', ex2
    assert cov.git_refusal(r) == 1, r['git']
    assert 'REFUSED' in cov.render(r)
    assert cov.drive_only_carried([('private/x', str(disk), 1)], fx.roles) == ['private/x']
    assert cov.drive_only_carried([('private/x', str(fx.main / 'docs'), 1)], fx.roles) == []


@with_roles
def proof_records_snapshot_refuses_drive_only(fx):
    import backup_records as br
    target = fx.base / 'records_repo'
    old = br.REPO
    br.REPO = target
    try:
        disk = fx.roles / 'N' / 'set1' / ('%s_t1.txt' % SENTINEL)
        try:
            br.snapshot([('roles/N/set1/%s_t1.txt' % SENTINEL, str(disk), disk.stat().st_size)])
            refused = False
        except br.bp.BackupError:
            refused = True
    finally:
        br.REPO = old
    assert refused and not target.exists(), 'a drive-only path reached the git snapshot'


@with_roles
def proof_declared_exclusions_never_opened(fx):
    opened = []
    real_scandir, real_stat = os.scandir, os.stat

    def scandir(p='.'):
        opened.append(str(p))
        return real_scandir(p)

    def stat(p, *a, **k):
        opened.append(str(p))
        return real_stat(p, *a, **k)
    os.scandir, os.stat = scandir, stat
    try:
        r = fx.report()
    finally:
        os.scandir, os.stat = real_scandir, real_stat
    bad = [p for p in opened if Path(p).name in ('B', '_seckin') or 'answer_key' in Path(p).name
           or ('_xfer' in Path(p).parts and 'B' in Path(p).parts)]
    assert not bad, len(bad)
    b = row(r, 'roles/_xfer/B')
    assert b['status'] == 'EXCLUDED' and b['declared'] == 'declared role folder' and not b['irreplaceable'], b
    assert row(r, 'roles/N/set1')['declared_excluded'] == 1 and row(r, 'roles/N/set1')['files'] == 1
    assert r['extra']['declared_excluded'] == 2 and r['extra']['roots'] == ['roles/_xfer', 'roles/N'], r['extra']
    assert not any(p['part'].startswith(('roles/B', 'roles/_seckin')) for p in r['parts'])


@with_roles
def proof_public_report_counts_only(fx):
    fx.roles_junction('N/set1/%s_link' % SENTINEL, fx.base / 'outside_r')
    r = fx.report()
    text = cov.render(r, gaps=10)
    dumped = json.dumps(cov.public(r), default=str)
    assert SENTINEL not in text and SENTINEL not in dumped and 'answer_key' not in dumped
    assert 'paths not printed (drive-only root)' in text and 'excluded by declaration 1' in text
    assert row(cov.public(r), 'roles/N/set1')['links_count'] == 1


def proof_roles_location_declared():
    with tempfile.TemporaryDirectory() as t:
        base = Path(t)
        (base / 'main').mkdir()
        (base / 'sib' / 'N').mkdir(parents=True)
        (base / 'env_root' / '_xfer').mkdir(parents=True)
        cfg = base / 'roots.json'
        decl = {'version': 1, 'roots_location': {'env': 'SHIMMER_ROLES_ROOT', 'sibling_of_main_checkout': 'sib'},
                'roots': [{'folder': '_xfer', 'drive_only': True}, {'folder': 'N', 'drive_only': True},
                          {'folder': 'C', 'drive_only': True}],
                'excluded': {'role_folders': ['C'], 'name_contains': ['answer_key']}}
        cfg.write_text(json.dumps(decl), encoding='utf-8')
        sib = cov.extra_roots(base / 'main', environ={}, config_path=cfg)
        assert [r['logical'] for r in sib['roots']] == ['roles/N'] and sib['missing'] == ['roles/_xfer'], sib
        assert sib['refused'] == [('roles/C', 'declared role folder')], sib['refused']
        env = cov.extra_roots(base / 'main', environ={'SHIMMER_ROLES_ROOT': str(base / 'env_root')}, config_path=cfg)
        assert [r['logical'] for r in env['roots']] == ['roles/_xfer'] and env['how'] == 'SHIMMER_ROLES_ROOT', env
        for environ, changed in (({'SHIMMER_ROLES_ROOT': 'relative/folder'}, None),
                                 ({}, dict(decl, roots=[{'folder': 'N', 'drive_only': False}]))):
            if changed:
                cfg.write_text(json.dumps(changed), encoding='utf-8')
            try:
                cov.extra_roots(base / 'main', environ=environ, config_path=cfg)
            except cov.CoverageError:
                continue
            raise AssertionError('a relative roles root or a root not declared drive_only was accepted')


# --- no file under the Drive folder is read (D-763, 19 November 2026; checks 577 and 578) ----------------
# Drive for desktop downloads a cloud-only file the moment its content is read; the old read-backs pulled whole
# archives (38.8 GiB) into its cache. Every open is seen through a Python audit hook ('open' events, which also catch
# tarfile's own opens); a cloud-only file is faked by a backup_coverage.drive_stat that adds
# FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS.

WATCH = {'root': None, 'reads': []}


def _hook(event, args):
    root = WATCH['root']
    if event != 'open' or root is None or not args:
        return
    target = args[0]
    if isinstance(target, int):
        return
    try:
        p = os.path.normcase(os.path.abspath(os.fsdecode(target)))
    except (TypeError, ValueError):
        return
    if not (p == root or p.startswith(root + os.sep)):
        return
    mode = args[1] if len(args) > 1 else None
    flags = args[2] if len(args) > 2 else 0
    if isinstance(mode, str):
        reads = 'r' in mode or '+' in mode
    else:
        reads = (flags or 0) & 3 != os.O_WRONLY
    if reads:
        WATCH['reads'].append(p)


sys.addaudithook(_hook)


class Watching:
    """Records every read open under `root` while active."""

    def __init__(self, root):
        self.root = os.path.normcase(os.path.abspath(str(root)))

    def __enter__(self):
        WATCH['root'], WATCH['reads'] = self.root, []
        return WATCH['reads']

    def __exit__(self, *exc):
        WATCH['root'] = None
        return False


def cloud_stat(drive):
    """A drive_stat under which every file under `drive` is a cloud-only placeholder."""
    real = os.stat
    root = os.path.normcase(os.path.abspath(str(drive)))

    class St:
        def __init__(self, st):
            self._st = st
            self.st_size = st.st_size
            self.st_mtime = st.st_mtime
            self.st_file_attributes = (getattr(st, 'st_file_attributes', 0) or 0) | cov.FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS

    def fake(path):
        st = real(path, follow_symlinks=False)
        p = os.path.normcase(os.path.abspath(str(path)))
        return St(st) if p.startswith(root + os.sep) else st
    return fake


@with_fixture
def proof_coverage_reads_log_and_stat_only(fx):
    line = archive_now(fx, 'external/s05/GATE')
    # a legacy archive with no manifest, small enough for the old member listing
    legacy = fx.paths['drive'] / 'external_20261116' / 's05__P1.tar.gz'
    legacy.parent.mkdir()
    body = b'a legacy archive the old member listing would have streamed'
    legacy.write_bytes(body)
    later = dt.datetime.now().astimezone() + dt.timedelta(seconds=60)
    fx.log(tool='drive_external', part='s05__P1', file=str(legacy), bytes=legacy.stat().st_size, verified=True,
           sha256=hashlib.sha256(body).hexdigest(), time=later.isoformat(timespec='seconds'))
    restore = patch_attr(cov, 'drive_stat', cloud_stat(fx.paths['drive']))()
    try:
        with Watching(fx.paths['drive']) as reads:
            report = fx.report()
            archives = cov.drive_archives(cov.read_log(fx.paths['log']), fx.paths['drive'], fx.main)
        assert not reads, 'backup_coverage read %d file(s) under Drive' % len(reads)
        assert row(report, 'external/s05/GATE')['status'] == 'COVERED'
        assert row(report, 'external/s05/P1')['status'] == 'COVERED'
        assert sorted(a.how for a in archives) == ['manifest', 'time'], [a.how for a in archives]
        # the local manifest copy gone: judged by time, the Drive manifest still never opened
        os.replace(line['manifest_local'], line['manifest_local'] + '.moved')
        with Watching(fx.paths['drive']) as reads:
            archives = cov.drive_archives(cov.read_log(fx.paths['log']), fx.paths['drive'], fx.main)
        assert not reads and sorted(a.how for a in archives) == ['time', 'time'], [a.how for a in archives]
    finally:
        restore()


def manifest_from_drive(line, drive):
    """The regression: the manifest read from beside the archive on Drive."""
    m = line.get('manifest')
    return Path(m) if m and Path(m).is_file() else None


@with_fixture
def proof_drill_refuses_cloud_only(fx):
    scratch = drill_setup(fx)
    cfg = fx.base / 'drive_no_download.json'
    cfg.write_text(json.dumps({'restore_drill': {'local_max_bytes': 1 << 20, 'cloud_only_max_bytes': 0}}),
                   encoding='utf-8')
    restore = both(patch_attr(cov, 'NO_DOWNLOAD_CONFIG', cfg),
                   patch_attr(cov, 'drive_stat', cloud_stat(fx.paths['drive'])))()
    try:
        with Watching(fx.paths['drive']) as reads:
            s = rd.drill(fx.paths, scratch, kinds=['drive'], part='external/s05/GATE', settle=0)
        assert not reads, 'restore_drill read %d file(s) under Drive' % len(reads)
        k = s['kinds'][0]
        assert s['result'] == 'FAIL' and 'cloud-only' in k['reason'], k
        # a small cloud-only archive within the declared cloud_only_max_bytes is read and restored
        cfg.write_text(json.dumps({'restore_drill': {'local_max_bytes': 1 << 20, 'cloud_only_max_bytes': 1 << 20}}),
                       encoding='utf-8')
        s = rd.drill(fx.paths, fx.base / 'scratch2', kinds=['drive'], part='external/s05/GATE', settle=0)
        assert s['result'] == 'PASS', s
    finally:
        restore()
    # an archive already local (no recall attribute) is restored; one above local_max_bytes is refused unread
    s = rd.drill(fx.paths, fx.base / 'scratch3', kinds=['drive'], part='external/s05/GATE', settle=0)
    assert s['result'] == 'PASS', s
    cfg.write_text(json.dumps({'restore_drill': {'local_max_bytes': 1, 'cloud_only_max_bytes': 0}}), encoding='utf-8')
    restore = patch_attr(cov, 'NO_DOWNLOAD_CONFIG', cfg)()
    try:
        with Watching(fx.paths['drive']) as reads:
            s = rd.drill(fx.paths, fx.base / 'scratch4', kinds=['drive'], part='external/s05/GATE', settle=0)
    finally:
        restore()
    assert s['result'] == 'FAIL' and 'local_max_bytes' in s['kinds'][0]['reason'] and not reads, s


# --- the upload pause floor (D-764; check 643) ------------------------------------------------------------

@with_fixture
def proof_pause_floor_from_config(fx):
    """The floor is config/drive_no_download.json upload_pause.floor_gib (a fixture copy), read at call time: at the
    same 20 GiB reading the OneDrive archive's parts loop starts a part under a 12 GiB floor and stops before it
    under a 30 GiB one (no restart), one alert naming both figures; with no floor declared nothing starts."""
    import argparse
    import contextlib
    import io
    import onedrive_archive as oa
    cfg = fx.base / 'drive_no_download.json'
    started, alerts = [], []

    def declare(gib):
        cfg.write_text(json.dumps({} if gib is None else {'upload_pause': {'disk': 'C:/', 'floor_gib': gib}}),
                       encoding='utf-8')

    def run(part):
        started.clear()
        alerts.clear()
        args = argparse.Namespace(dry_run=False, max_wait_min=0, force=False)
        with contextlib.redirect_stdout(io.StringIO()):
            return oa.run_parts(args, fx.paths, {part: {'excluded': False}}, [part], ['no rclone'], 0.0, lambda s: None)

    def archive_stub(paths, part, exe, **kw):
        started.append(part)
        return {'part': part, 'file': 'od:x', 'verified': True}
    restore = both(patch_attr(cov, 'NO_DOWNLOAD_CONFIG', cfg), patch_attr(ap, 'read_disk_free', lambda d: 20 * ap.GIB),
                   patch_attr(ap, 'free_disk', lambda: 500 * ap.GIB), patch_attr(oa, 'trace', lambda *a, **k: None),
                   patch_attr(oa, 'alert', lambda key, text, **k: alerts.append(text)),
                   patch_attr(oa, 'archive_part', archive_stub))()
    try:
        declare(12)
        assert run('external/s05/GATE') == 0 and started == ['external/s05/GATE'] and not alerts, (started, alerts)
        declare(30)
        assert run('external/s05/P1') == ap.PAUSED_EXIT and not started, started
        assert len(alerts) == 1 and 'free 20.0 GiB under floor 30.0 GiB' in alerts[0], alerts
        declare(None)
        assert run('external/other') == ap.PAUSED_EXIT and not started, started
        assert len(alerts) == 1 and 'upload_pause' in alerts[0], alerts
        try:
            ap.pause_check()
        except ap.Refused as exc:
            assert 'upload_pause' in str(exc), exc
        else:
            raise AssertionError('no declared floor was not refused')
    finally:
        restore()


def quiet(fn, argv):
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(argv)


def patch_attr(owner, name, value):
    def apply():
        old = getattr(owner, name)
        setattr(owner, name, value)
        return lambda: setattr(owner, name, old)
    return apply


def both(*patches):
    def apply():
        undo = [p() for p in patches]
        return lambda: [u() for u in reversed(undo)]
    return apply


def old_time_scope(line, main):
    """The scope rule before 19 November 2026: the line's source first (the parent folder of a `(files)` part)."""
    if line.get('tool') == 'drive_external' and line.get('part'):
        return cov.legacy_scope(line['part'], main)
    return line.get('source') or None


def git_restore_writes_nothing(paths, part, dest):
    tree = cov.git_snapshot(paths['repo'])[0]
    return {p for p in tree if cov.part_of(p) == part}, 'git'


def onedrive_unchecked(line):
    """The OneDrive rule neutralised: the newest line taken at its word, verified or not, whatever its manifest."""
    a = cov.Archive(line, line['file'], time.time())
    m = Path(line['manifest_local'])
    a.members, a.how = cov.read_manifest(m if m.exists() else str(m) + '.moved'), 'manifest'
    return a, ''


def holds_whole_part(archive, logical, size, mtime, changed):
    """The member rule neutralised: an archive of the part holds every file of it."""
    return archive.line.get('part') == cov.part_of(logical)


REAL_DRIVE_ARCHIVES = cov.drive_archives


def drive_plus_onedrive(lines, drive, main):
    """The Drive count neutralised: OneDrive's archives counted as Drive's."""
    more = [cov.onedrive_archive(ln)[0] for ln in cov.onedrive_newest(lines).values()]
    return REAL_DRIVE_ARCHIVES(lines, drive, main) + [a for a in more if a]


def no_onedrive(paths, part=None):
    raise rd.DrillRefused('no OneDrive kind')


GROUPS = {
    'coverage': [
        # content no longer compared: the path alone counts as covered
        (proof_git_blob_ids_decide, patch_attr(cov, 'git_holds', lambda tree, logical, disk, size: logical in tree)),
        # every logged archive accepted, whatever its verification and size
        (proof_drive_needs_verified_and_size, patch_attr(cov, 'archive_ok', lambda line, path: True)),
        # links no longer recognised: the walk enters the junction
        (proof_links_recorded_never_followed, patch_attr(cov, 'is_link', lambda p: False)),
        # nothing counted as irreplaceable
        (proof_exit_on_irreplaceable_gap, patch_attr(cov, 'irreplaceable', lambda part, files: False)),
        # credential names no longer recognised
        (proof_credentials_and_held_back_excluded, patch_attr(cov, 'credential_name', lambda name: False)),
        # the change time no longer read
        (proof_time_only_legacy_archive, patch_attr(cov, 'changed_time', lambda st: 0.0)),
        # a vanished file fatal again: the scan stops on it
        (proof_vanished_and_lock_files_never_fatal, patch_attr(cov, 'VANISHED_ERRORS', ())),
        # the 19 November defect back: the scope taken from the line's source and every folder under it held
        (proof_loose_files_archive_covers_only_its_part, both(
            patch_attr(cov, 'time_scope', old_time_scope),
            patch_attr(cov, 'scope_holds', lambda scope, part: part == scope or part.startswith(scope + '/')))),
        # the scope alone taken from the source: the loose files' own part no longer recognised
        (proof_loose_files_archive_covers_only_its_part, patch_attr(cov, 'time_scope', old_time_scope)),
        # the result printed only, never written
        # OneDrive lines no longer read: the part it holds is NOT COVERED
        (proof_onedrive_counts_by_its_manifest, patch_attr(cov, 'onedrive_newest', lambda lines: {})),
        # every OneDrive line taken at its word, verified or not, with or without its manifest
        (proof_onedrive_refused_lines_never_count, patch_attr(cov, 'onedrive_archive', onedrive_unchecked)),
        # a verified line alone holds the whole part: the left-out file is hidden
        (proof_onedrive_left_out_files_stay_visible, patch_attr(cov, 'drive_holds', holds_whole_part)),
        # OneDrive's files counted as Drive's
        (proof_onedrive_leaves_drive_counting_unchanged, patch_attr(cov, 'drive_archives', drive_plus_onedrive)),
        (proof_result_file_written, patch_attr(cov, 'write_result', lambda data, folder, now=None: ['not', 'written'])),
        # no declared rule matches any more: the asset bundle and the hard-linked copy are archived
        (proof_declared_exclusions_leave_out_bundles, patch_attr(cov, 'archive_excluded', lambda *a, **k: '')),
        # located copies no longer read: the part stays NOT COVERED
        (proof_located_copy_covers_a_part, patch_attr(cov, 'located_copies', lambda lines: {})),
        # the parts declaration no longer read: the wheelhouse stays inside the excluded regenerable folder
        (proof_declared_wheelhouse_part_accepted, patch_attr(cov, 'drive_only_parts', lambda data, name='': [])),
    ],
    'drill': [
        (proof_drill_restores_and_matches, patch_attr(rd, 'restore_git', git_restore_writes_nothing)),
        (proof_drill_detects_a_difference, patch_attr(rd, 'compare', lambda live, root, restored: [])),
        (proof_drill_refuses_inside_main, patch_attr(rd, 'inside', lambda path, root: False)),
        # the onedrive kind falls back to Drive's archives: nothing to restore
        (proof_onedrive_drill_fetches_and_matches, patch_attr(rd, 'pick_onedrive', no_onedrive)),
        # the fetched archive no longer compared
        (proof_onedrive_drill_detects_damage, patch_attr(rd, 'check_onedrive', lambda p, line, wanted: ([], 1))),
        # the declared size limit ignored
        (proof_onedrive_drill_refuses_before_rclone, patch_attr(rd, 'onedrive_limits', lambda: (1 << 40, 60))),
        # the remote name no longer checked
        (proof_onedrive_drill_refuses_before_rclone, patch_attr(
            rd, 'onedrive_fetch_cmd', lambda exe, remote, size: list(exe) + ['cat', remote])),
        # the deadline gone
        (proof_onedrive_drill_has_a_deadline, patch_attr(rd, 'onedrive_limits', lambda: (1 << 20, 600))),
    ],
    'roles': [
        # the roles/ namespace no longer split into parts: roles/<root>/<folder> is never reported
        (proof_roles_parts_covered_by_drive_only, patch_attr(cov, 'EXTRA_NS', 'not-roles')),
        # nothing counted as drive-only: the git snapshot counts for roles/ paths again
        (proof_git_never_counts_or_carries_drive_only, patch_attr(cov, 'drive_only', lambda logical: False)),
        # the records snapshot's refusal emptied: a roles/ path is stored in git
        (proof_records_snapshot_refuses_drive_only, patch_attr(cov, 'drive_only_carried', lambda *a, **k: [])),
        # declared exclusions no longer matched: role folders and answer_key names are opened
        (proof_declared_exclusions_never_opened, patch_attr(cov, 'excluded_name', lambda *a, **k: '')),
        # the report printed whole: inner paths of a drive-only part are shown
        (proof_public_report_counts_only, patch_attr(cov, 'public', lambda r: dict(r, drive_only_links=0, drive_only_vanished=0))),
        # the roles root variable ignored: only the sibling folder is read
        (proof_roles_location_declared, patch_attr(
            cov, 'roles_location', lambda main, environ=None, location=None:
            (Path(main).parent / location['sibling_of_main_checkout'], 'sibling of the main checkout'))),
    ],
    'no_download_coverage': [
        (proof_coverage_reads_log_and_stat_only, patch_attr(cov, 'local_manifest', manifest_from_drive)),
    ],
    'no_download_drill': [
        (proof_drill_refuses_cloud_only, patch_attr(rd, 'read_refusal', lambda path, config=None: '')),
    ],
    'pause_floor': [
        # a floor typed into the tool, whatever the declaration says
        (proof_pause_floor_from_config, patch_attr(ap, 'pause_floor', lambda config=None: (12 * ap.GIB, 'C:/'))),
    ],
}

DETAIL = {
    'coverage': 'git coverage by blob id, Drive coverage only from verified archives of the logged size, links '
                'recorded and never followed, exit 1 on an irreplaceable gap, credential names and held-back '
                'files excluded, a legacy archive judged by time, a file vanished during the scan skipped and '
                'counted and a declared not_parts lock file in no part, a time-judged archive holding its own '
                'exact part only (a folder never backed up NOT COVERED, a log line without its SHA-256 '
                'refused) and the result written to a file with counts, part names and reasons only, OneDrive '
                'counted beside Drive from a verified newest line whose local manifest matches (its left-out '
                'files counted and kept as gaps, the covering store named, Drive counting unchanged), the declared '
                'regenerable files (config/drive_archive_exclusions.json) left out with the evidence kept, a located '
                'copy covering a part, and the declared wheelhouse part (config/backup_extra_roots.json parts) '
                'accepted while the rest of output/cloud_wheels stays excluded',
    'drill': 'both backups restored into a new folder outside the checkout and matched by hash, a changed file '
             'caught, a drill folder inside the main checkout refused; a OneDrive archive (rclone mocked) fetched '
             'by one read-only cat with a size limit and a deadline and matched by size, SHA-256 and members',
    'roles': 'the declared drive-only roots (role exchange folders, negotiation sets) reported part by part '
             'as COVERED, STALE or NOT COVERED by Drive archives only, the git snapshot never counted and a '
             'snapshot holding a roles/ path a fault, backup_records refusing such a snapshot before storing, '
             'declared role folders and answer_key names never opened and recorded as excluded, the printed '
             'and JSON report carrying counts only, the roots location read from SHIMMER_ROLES_ROOT or the '
             'declared sibling folder and a relative root or a root not declared drive_only refused',
    'no_download_coverage': 'backup_coverage reads the log, the local manifest copy and os.stat only: a cloud-only '
                            'archive with its manifest copy covered by manifest, a legacy archive and one without '
                            'a local copy judged by time, no Drive manifest and no member listing opened',
    'no_download_drill': 'restore_drill refuses a cloud-only archive (RECALL_ON_DATA_ACCESS faked through drive_stat) '
                         'above the declared cloud_only_max_bytes and a local one above local_max_bytes before '
                         'opening it, and restores a local archive or a cloud-only one within the declared limit',
    'pause_floor': 'the upload pause floor is read from config/drive_no_download.json at call time (12 then 30 GiB at '
                   'the same 20 GiB reading): the OneDrive archive stops before the part under it, and with no '
                   'upload_pause.floor_gib nothing is started',
}


def run_group(name):
    passed = 0
    for proof, neutralise in GROUPS[name]:
        try:
            proof()
            restore = neutralise()
            try:
                proof()
                held = False
            except Exception:
                held = True
            finally:
                restore()
            if not held:
                return 'FAIL', proof.__name__ + ' still passes when neutralised'
            proof()
        except Exception as exc:
            return 'FAIL', '%s: %s %s' % (proof.__name__, type(exc).__name__, str(exc)[:200])
        passed += 1
    return 'PASS', '%d proofs, each neutralise, fail, restore, pass, fixtures only: %s' % (passed, DETAIL[name])


def check_coverage():
    return run_group('coverage')


def check_drill():
    return run_group('drill')


def check_roles():
    return run_group('roles')


def check_no_download_coverage():
    return run_group('no_download_coverage')


def check_no_download_drill():
    return run_group('no_download_drill')


def check_pause_floor():
    return run_group('pause_floor')


if __name__ == '__main__':
    names = sys.argv[1:] or list(GROUPS)
    worst = 0
    for n in names:
        status, detail = run_group(n)
        print(n, status, detail)
        worst = worst or (status != 'PASS')
    raise SystemExit(1 if worst else 0)
