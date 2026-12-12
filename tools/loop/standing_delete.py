"""REPORT-ONLY standing delete planner (G-20261125-2220 items 2 to 4, D-956). It never deletes anything.

It computes three classes of deletable things from records and writes ONE decision file, the exact path list with
sizes, hashes, class and the reason per line. Another person or tool (safe_delete.py) deletes, after
fresh checks and three SAFE reports; this tool has no flag that deletes and imports no deleting call (check 711
reads its own source for that).

  A  finished, clean worktrees the loop made: HEAD on the backup remote, no link, no lock, named by no launch,
     task or planned step, untouched for the configured hours
  B  loop-made copies (a creation record row) whose SHA-256 equals a file that remains (link count 1)
  C  the regenerable kinds of config/disk_sweep.json, planned by disk_sweep's own scan, index and refusals
  (D, finished project archives on the Lambda file system, was retired on 12 December 2026 with that file system,
     D-1394; it is refused by name.)

Every line is kept out by the never-delete list first (docs/loop records, measurement evidence, answer keys,
role folders, Google Drive and OneDrive, git, single copies named in config/standing_delete.json, anything outside the main
checkout and its worktrees, anything with no loop creation record). A set over max_part_gib is split into parts.

    py -3.12 -X utf8 tools/loop/standing_delete.py --decision D-957 [--classes A,B,C] [--seal-text F ...]
        [--tasks-dump F]

Output: <main>/docs/loop/private/standing_delete/<decision>.json, created new (an existing file is never replaced).
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0]))
ROOT = HERE.parents[1]
from cloud_run_common import no_window  # noqa: E402  (HIDDEN-A: every child process without a window)
CONFIG = ROOT / 'config' / 'standing_delete.json'
GIB = 1 << 30
CHUNK = 1 << 20
SELF = Path(__file__).resolve()


class PlanError(RuntimeError):
    pass


def norm(path):
    s = str(path).replace('\\', '/').lower()
    s = re.sub(r'(?<!^)/{2,}', '/', s)
    return s.rstrip('/') if len(s) > 1 else s


def load_config(path=None):
    cfg = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    if cfg.get('version') != 1 or cfg.get('report_only') is not True:
        raise PlanError('config/standing_delete.json is not a version 1 report-only declaration')
    return cfg


def is_link(path):
    p = str(path)
    return os.path.islink(p) or os.path.isjunction(p)


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(CHUNK), b''):
            digest.update(block)
    return digest.hexdigest()


def tree_listing(path, links=None):
    """(sha256 of the sorted 'relative path:size' lines, bytes, files). Content is not read; links are not entered."""
    lines, total = [], 0
    base = str(path)
    for folder, dirs, files in os.walk(base, followlinks=False):
        keep = []
        for d in dirs:
            if is_link(os.path.join(folder, d)):
                if links is not None:
                    links.append(os.path.join(folder, d))
            else:
                keep.append(d)
        dirs[:] = keep
        for name in files:
            full = os.path.join(folder, name)
            if is_link(full):
                if links is not None:
                    links.append(full)
                continue
            size = os.lstat(full).st_size
            total += size
            lines.append('%s:%d' % (norm(os.path.relpath(full, base)), size))
    lines.sort()
    return hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest(), total, len(lines)


def newest_mtime(path):
    newest = 0.0
    for folder, dirs, files in os.walk(str(path), followlinks=False):
        dirs[:] = [d for d in dirs if not is_link(os.path.join(folder, d))]
        for name in files + dirs:
            try:
                newest = max(newest, os.lstat(os.path.join(folder, name)).st_mtime)
            except OSError:
                return None
    try:
        newest = max(newest, os.lstat(str(path)).st_mtime)
    except OSError:
        return None
    return newest


# ------------------------------------------------------------------------------------------ never list

def never_reason(cfg, main, worktrees, path, local=True):
    """Why this path may never be deleted, or None. `main` is the main checkout, `worktrees` the loop's worktrees."""
    n = norm(path)
    for token in cfg['never_path_tokens']:
        if token in n:
            return 'never-delete list: path names %s' % token
    for marker in cfg['drive_markers']:
        if marker in n:
            return 'never-delete list: Google Drive or OneDrive'
    name = n.rsplit('/', 1)[-1]
    for glob in cfg['never_name_globs']:
        if fnmatch.fnmatch(name, glob.lower()):
            return 'never-delete list: name matches %s (answer key, credential, evidence or fingerprint)' % glob
    if not local:
        return None
    roots = [norm(main)] + [norm(w) for w in worktrees]
    inside = [r for r in roots if n == r or n.startswith(r + '/')]
    if not inside:
        return 'never-delete list: outside the main checkout and its worktrees'
    if n in roots:
        # a whole checkout is deletable only as a worktree (class A guards decide), never the main checkout
        if n == norm(main):
            return 'never-delete list: the main checkout itself'
        return None
    for root in inside:
        rel = n[len(root) + 1:]
        for prefix in cfg['never_prefixes_rel']:
            if rel == prefix.lower() or rel.startswith(prefix.lower() + '/'):
                return 'never-delete list: under %s' % prefix
    return None


# ------------------------------------------------------------------------------------------ guards
# Each guard takes the facts dict `f` and returns a reason to keep the line, or None. They are called by module
# name so check 711 can neutralise one and see its refusal go.

def run_guards(names, f):
    module = sys.modules[__name__]
    for name in names:
        reason = getattr(module, name)(f)
        if reason:
            return reason
    return None


def _a_sources_read(f):
    if not f['sources_ok']:
        return 'a record that must name no use of it could not be read (ledger, planned steps or task dump)'


def _a_loop_made(f):
    if not f['under_worktrees']:
        return 'not under the loop worktree folder: no loop creation record'
    if not f['branch'] or not any(f['branch'].startswith(p) for p in f['prefixes']):
        return 'branch %r is not a loop branch' % f['branch']


def _a_not_self(f):
    if f['is_self']:
        return 'it is the worktree this tool runs from'


def _a_no_link(f):
    if f['links']:
        return 'a link or junction inside it (%d)' % len(f['links'])


def _a_no_lock(f):
    if f['locked']:
        return 'git worktree lock is set'


def _a_clean(f):
    if f['clean'] is not True:
        return 'tree is not clean or could not be read'


def _a_head_on_backup(f):
    if not f['on_backup']:
        return 'HEAD is on no %s branch' % f['remote']


def _a_not_named(f):
    if f['named_by']:
        return 'named by %s' % f['named_by']


def _a_untouched(f):
    age = f['age_hours']
    if age is None or age < f['untouched_hours']:
        return 'touched within %s hours or unreadable' % f['untouched_hours']


GUARDS_A = ['_a_sources_read', '_a_loop_made', '_a_not_self', '_a_no_link', '_a_no_lock', '_a_clean',
            '_a_head_on_backup', '_a_not_named', '_a_untouched']


def _b_recorded(f):
    if not f['recorded']:
        return 'no loop creation record row for it'


def _b_plain_file(f):
    if not f['is_file'] or f['is_link']:
        return 'not a plain file'


def _b_single_link(f):
    if f['nlink'] != 1:
        return 'link count %s, not 1' % f['nlink']


def _b_original_remains(f):
    if not f['original']:
        return 'the record names no remaining file'
    if not f['original_exists'] or f['original_is_link']:
        return 'the remaining file is missing or a link'
    if f['same_file']:
        return 'the remaining file is the same file'


def _b_equal_hash(f):
    if not f['sha256'] or f['sha256'] != f['original_sha256']:
        return 'SHA-256 differs from the remaining file'


GUARDS_B = ['_b_recorded', '_b_plain_file', '_b_single_link', '_b_original_remains', '_b_equal_hash']

# ------------------------------------------------------------------------------------------ collection

def run_git(path, *args):
    done = subprocess.run(['git', '-C', str(path)] + list(args), capture_output=True, stdin=subprocess.DEVNULL,
                          timeout=300, creationflags=no_window())
    return done.returncode, done.stdout.decode('utf-8', 'replace')


def worktree_entries(main):
    rc, out = run_git(main, 'worktree', 'list', '--porcelain')
    if rc != 0:
        raise PlanError('git worktree list failed')
    entries, cur = [], {}
    for line in out.splitlines() + ['']:
        if not line.strip():
            if cur:
                entries.append(cur)
            cur = {}
        elif ' ' in line:
            k, v = line.split(' ', 1)
            cur[k] = v
        else:
            cur[line] = True
    return entries


def read_text_sources(main, cfg, extra=()):
    texts, ok = [], True
    for rel in cfg['text_sources_rel']:
        try:
            texts.append((rel, norm(Path(main, rel).read_text(encoding='utf-8', errors='replace'))))
        except OSError:
            ok = False
    for path in extra:
        try:
            texts.append((str(path), norm(Path(path).read_text(encoding='utf-8', errors='replace'))))
        except OSError:
            ok = False
    return texts, ok


def named_in(texts, *needles):
    for source, text in texts:
        for needle in needles:
            if needle and norm(needle) in text:
                return '%s (%s)' % (source, needle)
    return None


def plan_a(main, cfg, texts, texts_ok, clock=time.time, self_path=None):
    kept, lines, skipped = None, [], []
    entries = worktree_entries(main)
    base = norm(Path(main) / cfg['worktrees_rel'])
    all_trees = [e['worktree'] for e in entries if 'worktree' in e]
    self_norm = norm(self_path or ROOT)
    for e in entries:
        path = e.get('worktree')
        if not path or not norm(path).startswith(base + '/'):
            continue
        branch = (e.get('branch') or '').replace('refs/heads/', '')
        links = []
        try:
            digest, size, _files = tree_listing(path, links)
        except OSError:
            skipped.append({'path': path, 'class': 'A', 'reason': 'tree could not be read'})
            continue
        rc, status = run_git(path, 'status', '--porcelain')
        rc2, contained = run_git(path, 'branch', '-r', '--contains', 'HEAD')
        remote = cfg['backup_remote']
        mtime = newest_mtime(path)
        f = {'path': path, 'under_worktrees': True, 'branch': branch, 'prefixes': cfg['worktree_branch_prefixes'],
             'is_self': norm(path) == self_norm or self_norm.startswith(norm(path) + '/'),
             'links': links, 'locked': 'locked' in e, 'clean': (rc == 0 and status.strip() == ''),
             'on_backup': rc2 == 0 and any(l.strip().startswith(remote + '/') for l in contained.splitlines()),
             'remote': remote, 'sources_ok': texts_ok,
             'named_by': named_in(texts, path, Path(path).name, branch),
             'age_hours': None if mtime is None else (clock() - mtime) / 3600.0,
             'untouched_hours': cfg['untouched_hours']}
        reason = never_reason(cfg, main, all_trees, path) or run_guards(GUARDS_A, f)
        if reason:
            skipped.append({'path': path, 'class': 'A', 'reason': reason})
        else:
            lines.append({'path': path, 'bytes': size, 'sha256': digest, 'digest_kind': 'tree-listing', 'class': 'A',
                          'reason': 'finished clean worktree of branch %s, HEAD on %s, untouched %.0f hours, named by '
                                    'no launch, task or planned step' % (branch, remote, f['age_hours'])})
    return lines, skipped


def plan_b(main, cfg, worktrees):
    lines, skipped = [], []
    record = Path(main, cfg['creation_record_rel'])
    try:
        rows = [json.loads(l) for l in record.read_text(encoding='utf-8').splitlines() if l.strip()]
    except (OSError, ValueError):
        return [], [{'path': str(record), 'class': 'B', 'reason': 'creation record unreadable: class B skipped'}]
    for row in rows:
        path, original = row.get('path'), row.get('original')
        if not path:
            continue
        is_file = os.path.isfile(path) and not is_link(path)
        f = {'path': path, 'recorded': True, 'is_file': is_file, 'is_link': is_link(path),
             'nlink': os.lstat(path).st_nlink if os.path.lexists(path) else None, 'original': original,
             'original_exists': bool(original) and os.path.isfile(original), 'original_is_link': bool(original) and is_link(original),
             'same_file': False, 'sha256': None, 'original_sha256': None}
        if is_file and f['original_exists']:
            try:
                f['same_file'] = os.path.samefile(path, original)
            except OSError:
                f['same_file'] = True
        reason = never_reason(cfg, main, worktrees, path) or (original and never_reason(cfg, main, worktrees, original))
        if not reason:
            reason = run_guards(['_b_recorded', '_b_plain_file', '_b_single_link', '_b_original_remains'], f)
        if not reason:
            f['sha256'], f['original_sha256'] = sha256_of(path), sha256_of(original)
            reason = run_guards(['_b_equal_hash'], f)
        if reason:
            skipped.append({'path': path, 'class': 'B', 'reason': reason})
        else:
            lines.append({'path': path, 'bytes': os.lstat(path).st_size, 'sha256': f['sha256'],
                          'digest_kind': 'file', 'class': 'B', 'original': original,
                          'reason': 'loop-made copy, SHA-256 equals the remaining file %s, link count 1' % original})
    return lines, skipped


def plan_c(main, cfg, worktrees, disk_cfg=None, ledger=None):
    import disk_sweep as ds
    disk_cfg = disk_cfg or ds.load_config()
    ledger = ledger or Path(main, 'docs/loop/private/budget_ledger.jsonl')
    lines, skipped = [], []
    ctx = ds.make_context(Path(main), disk_cfg, ledger)
    if ctx.index.errors or ctx.scan.errors or not ctx.ledger_ok:
        return [], [{'path': str(main), 'class': 'C', 'reason': 'disk_sweep index incomplete or ledger unreadable: class C skipped'}]
    for cand in ctx.scan.candidates:
        if cand.kind.get('report_only'):
            continue
        contents = ds.contents_of(cand.path)
        reason = ds.refusal(ctx, cand, contents) or never_reason(cfg, main, worktrees, cand.path)
        if reason:
            skipped.append({'path': cand.path, 'class': 'C', 'reason': reason})
            continue
        digest, size, _files = tree_listing(cand.path)
        lines.append({'path': cand.path, 'bytes': contents.freed, 'sha256': digest, 'digest_kind': 'tree-listing',
                      'class': 'C', 'reason': '%s: %s' % (cand.kind['name'], cand.kind['reason'])})
    return lines, skipped


# ------------------------------------------------------------------------------------------ the decision file

def drop_dependent(lines, skipped):
    """A class B copy whose remaining file is itself on the list (or inside a listed folder) stays: both would go."""
    paths = [norm(l['path']) for l in lines]
    keep = []
    for l in lines:
        orig = norm(l['original']) if l.get('original') else None
        if orig and any(orig == p or orig.startswith(p + '/') for p in paths):
            skipped.append({'path': l['path'], 'class': l['class'], 'reason': 'the remaining file is itself on the list'})
        else:
            keep.append(l)
    return keep


def split_parts(lines, skipped, max_bytes):
    parts, cur, size = [], [], 0
    for l in lines:
        if l['bytes'] > max_bytes:
            skipped.append({'path': l['path'], 'class': l['class'], 'reason': 'one item over the part cap'})
            continue
        if cur and size + l['bytes'] > max_bytes:
            parts.append(cur)
            cur, size = [], 0
        cur.append(l)
        size += l['bytes']
    if cur:
        parts.append(cur)
    out = []
    for i, part in enumerate(parts, 1):
        for l in part:
            l['part'] = i
        out.append({'part': i, 'bytes': sum(l['bytes'] for l in part), 'paths': [l['path'] for l in part]})
    return out


def paths_digest(paths):
    return hashlib.sha256(chr(10).join(sorted(norm(p) for p in paths)).encode('utf-8')).hexdigest()


def build_decision(decision, lines, skipped, cfg, main, clock=None):
    lines = drop_dependent(lines, skipped)
    parts = split_parts(lines, skipped, int(cfg['max_part_gib'] * GIB))
    for part in parts:
        part['paths_sha256'] = paths_digest(part['paths'])
    kept = [l for l in lines if 'part' in l]
    return {'version': 1, 'report_only': True, 'decision': decision,
            'generated': (clock or (lambda: datetime.now(timezone.utc)))().isoformat(timespec='seconds'),
            'main_checkout': str(main), 'lines': kept, 'parts': parts, 'skipped': skipped,
            'paths_sha256': paths_digest([l['path'] for l in kept]),
            'total_bytes': sum(l['bytes'] for l in kept),
            'note': 'REPORT ONLY: this file deletes nothing; a deletion needs fresh checks, three SAFE reports and '
                    'safe_delete.py (G-20261125-2220 item 3)'}


def check_out_path(out, main, cfg):
    """--out may only name a NEW file directly inside the decision folder of the main checkout."""
    folder = Path(os.path.realpath(Path(main, cfg['decision_dir_rel'])))
    target = Path(os.path.realpath(out))
    if target.parent != folder or target.suffix != '.json' or os.path.lexists(out):
        raise PlanError('--out must be a new .json file inside %s' % folder)


def write_new(path, doc):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'x', encoding='utf-8') as stream:      # never replaces an existing decision file
        stream.write(json.dumps(doc, indent=2) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--decision', required=True, help='decision id, for example D-957')
    ap.add_argument('--classes', default='A,B,C')
    ap.add_argument('--main', help='the main checkout (default: shared_paths rule)')
    ap.add_argument('--config')
    ap.add_argument('--out')
    ap.add_argument('--tasks-dump', help='text dump of the scheduled tasks (class A refuses without it)')
    ap.add_argument('--seal-text', action='append', default=[])
    args = ap.parse_args(argv)
    if not re.match(r'^D-\d+$', args.decision):
        print('standing_delete refused: decision id must look like D-957')
        return 2
    try:
        import shared_paths
        cfg = load_config(args.config)
        main_dir = Path(args.main) if args.main else shared_paths.main_checkout(ROOT, fallback=ROOT)
        classes = {c.strip().upper() for c in args.classes.split(',') if c.strip()}
        if classes - {'A', 'B', 'C'}:
            raise PlanError('unknown class %s (class D, the Lambda project archives, was retired on 12 December 2026)'
                            % ','.join(sorted(classes - {'A', 'B', 'C'})))
        extra = list(args.seal_text) + ([args.tasks_dump] if args.tasks_dump else [])
        texts, texts_ok = read_text_sources(main_dir, cfg, extra)
        if not args.tasks_dump:
            texts_ok = False
        worktrees = [e['worktree'] for e in worktree_entries(main_dir) if 'worktree' in e]
        lines, skipped = [], []
        if 'A' in classes:
            l, s = plan_a(main_dir, cfg, texts, texts_ok)
            lines += l
            skipped += s
        if 'B' in classes:
            l, s = plan_b(main_dir, cfg, worktrees)
            lines += l
            skipped += s
        if 'C' in classes:
            l, s = plan_c(main_dir, cfg, worktrees)
            lines += l
            skipped += s
        doc = build_decision(args.decision, lines, skipped, cfg, main_dir)
        out = Path(args.out) if args.out else Path(main_dir, cfg['decision_dir_rel'], args.decision + '.json')
        check_out_path(out, main_dir, cfg)
        write_new(out, doc)
    except (PlanError, OSError, ValueError) as exc:
        print('standing_delete refused: %s' % exc)
        return 2
    print('standing_delete (report only): %d lines, %d parts, %.3f GiB, %d skipped; decision file %s' % (
        len(doc['lines']), len(doc['parts']), doc['total_bytes'] / GIB, len(doc['skipped']), out))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
