"""Proofs for tools/loop/standing_delete.py (report only), on fixtures in a temporary folder; the real tree, ledger
and Drive are never read. `check()` (gate check 711) runs every proof as built (passes), then neutralises each guard
in turn (the refusal must go, so the case fails), restores it (passes again).

    py -3.12 -X utf8 tools/loop/standing_delete_checks.py
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import standing_delete as sd  # noqa: E402
from cloud_run_common import no_window  # noqa: E402  (HIDDEN-A)

GIT = ['git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', '-c', 'commit.gpgsign=false']
OLD = time.time() - 72 * 3600
H = 'a' * 64
CFG = sd.load_config()


def git(cwd, *args):
    subprocess.run(GIT + list(args), cwd=str(cwd), check=True, capture_output=True, stdin=subprocess.DEVNULL,
                   creationflags=no_window())


def age(path, when=OLD):
    for folder, dirs, files in os.walk(str(path)):
        for name in files + dirs:
            os.utime(os.path.join(folder, name), (when, when))
    os.utime(str(path), (when, when))


# ------------------------------------------------------------------------------------ guard facts

def facts_a(**over):
    f = {'path': 'w', 'under_worktrees': True, 'branch': 'lane/x', 'prefixes': ['lane/'], 'is_self': False,
         'links': [], 'locked': False, 'clean': True, 'on_backup': True, 'remote': 'backup-private',
         'sources_ok': True, 'named_by': None, 'age_hours': 48.0, 'untouched_hours': 24}
    f.update(over)
    return f


def facts_b(**over):
    f = {'path': 'c', 'recorded': True, 'is_file': True, 'is_link': False, 'nlink': 1, 'original': 'o',
         'original_exists': True, 'original_is_link': False, 'same_file': False, 'sha256': H, 'original_sha256': H}
    f.update(over)
    return f


def facts_d(**over):
    name = 'project-' + 'b' * 64 + '.tar.gz'
    f = {'path': 'projects/' + name, 'regex': sd.re.compile(CFG['lambda_name_regex']),
         'never_prefixes': CFG['lambda_never_prefixes'], 'listing_run': 'r1', 'drive_run': 'r1', 'listing_bytes': 10,
         'manifest': {'bytes': 10, 'sha256': H}, 'drive': {'bytes': 10, 'sha256': H}, 'named_by': None,
         'estimate': 1.0, 'limit': 5.0}
    f.update(over)
    return f


# (guards, facts builder, mutation that must be refused, the guard that does it)
GUARD_CASES = [
    (sd.GUARDS_A, facts_a, {'sources_ok': False}, '_a_sources_read'),
    (sd.GUARDS_A, facts_a, {'branch': 'main'}, '_a_loop_made'),
    (sd.GUARDS_A, facts_a, {'is_self': True}, '_a_not_self'),
    (sd.GUARDS_A, facts_a, {'links': ['l']}, '_a_no_link'),
    (sd.GUARDS_A, facts_a, {'locked': True}, '_a_no_lock'),
    (sd.GUARDS_A, facts_a, {'clean': False}, '_a_clean'),
    (sd.GUARDS_A, facts_a, {'on_backup': False}, '_a_head_on_backup'),
    (sd.GUARDS_A, facts_a, {'named_by': 'ledger'}, '_a_not_named'),
    (sd.GUARDS_A, facts_a, {'age_hours': 3.0}, '_a_untouched'),
    (sd.GUARDS_B, facts_b, {'recorded': False}, '_b_recorded'),
    (sd.GUARDS_B, facts_b, {'is_file': False}, '_b_plain_file'),
    (sd.GUARDS_B, facts_b, {'nlink': 2}, '_b_single_link'),
    (sd.GUARDS_B, facts_b, {'original_exists': False}, '_b_original_remains'),
    (sd.GUARDS_B, facts_b, {'sha256': 'c' * 64}, '_b_equal_hash'),
    (sd.GUARDS_D, facts_d, {'path': 'projects/assets-1234abcd'}, '_d_path_form'),
    (sd.GUARDS_D, facts_d, {'drive_run': 'r2'}, '_d_same_run'),
    (sd.GUARDS_D, facts_d, {'listing_bytes': None}, '_d_in_listing'),
    (sd.GUARDS_D, facts_d, {'manifest': None}, '_d_manifest'),
    (sd.GUARDS_D, facts_d, {'drive': {'bytes': 10, 'sha256': 'c' * 64}}, '_d_drive_match'),
    (sd.GUARDS_D, facts_d, {'named_by': 'seal'}, '_d_no_seal'),
    (sd.GUARDS_D, facts_d, {'estimate': 5.0}, '_d_estimate'),
]


def guard_proof(guards, builder, over, name):
    """Good facts pass every guard; the mutated facts are refused; neutralised the refusal is gone."""
    errors = []
    if sd.run_guards(guards, builder()) is not None:
        errors.append('good facts refused')
    if not sd.run_guards(guards, builder(**over)):
        errors.append('%s: the mutated case was not refused' % name)
    return errors


# ------------------------------------------------------------------------------------ fixtures

def make_main(tmp):
    main = Path(tmp) / 'main'
    main.mkdir()
    subprocess.run(['git', 'init', '-q', str(main)], check=True, stdin=subprocess.DEVNULL, creationflags=no_window())
    (main / 'f.txt').write_text('x', encoding='utf-8')
    git(main, 'add', 'f.txt')
    git(main, 'commit', '-q', '-m', 'one')
    remote = Path(tmp) / 'backup.git'
    subprocess.run(['git', 'init', '-q', '--bare', str(remote)], check=True, stdin=subprocess.DEVNULL, creationflags=no_window())
    git(main, 'remote', 'add', 'backup-private', str(remote))
    git(main, 'push', '-q', 'backup-private', 'HEAD:refs/heads/lane/seed')
    git(main, 'fetch', '-q', 'backup-private')
    return main


def add_worktree(main, name, branch, push=True, dirty=False, lock=False, old=True):
    path = main / '.claude' / 'worktrees' / name
    git(main, 'worktree', 'add', '-q', '-b', branch, str(path))
    if push:
        git(path, 'push', '-q', 'backup-private', branch)
        git(main, 'fetch', '-q', 'backup-private')
    if dirty:
        (path / 'dirty.txt').write_text('d', encoding='utf-8')
    if lock:
        git(main, 'worktree', 'lock', str(path))
    if old:
        age(path)
    return path


def plan_fixture_a(tmp):
    main = make_main(tmp)
    paths = {
        'good': add_worktree(main, 'good', 'lane/good'),
        'dirty': add_worktree(main, 'dirty', 'lane/dirty', dirty=True),
        'unpushed': add_worktree(main, 'unpushed', 'lane/unpushed', push=False),
        'locked': add_worktree(main, 'locked', 'lane/locked', lock=True),
        'named': add_worktree(main, 'named', 'lane/named'),
        'fresh': add_worktree(main, 'fresh', 'lane/fresh', old=False),
        'foreign': add_worktree(main, 'foreign', 'other/foreign'),
    }
    # a branch pushed from main's seed commit sits on the backup remote, so only 'unpushed' needs its own commit
    (paths['unpushed'] / 'new.txt').write_text('n', encoding='utf-8')
    git(paths['unpushed'], 'add', 'new.txt')
    git(paths['unpushed'], 'commit', '-q', '-m', 'local only')
    age(paths['unpushed'])
    return main, paths


def run_plan_a(main, extra_text='', sources_ok=True):
    texts = [('fixture', sd.norm(extra_text))]
    return sd.plan_a(main, CFG, texts, sources_ok, self_path=main)


def case_a(tmp):
    main, paths = plan_fixture_a(tmp)
    lines, skipped = run_plan_a(main, extra_text='launch used worktrees/named for a seal')
    got = {sd.norm(l['path']) for l in lines}
    want = {sd.norm(paths['good'])}
    why = {sd.norm(s['path']): s['reason'] for s in skipped}
    errs = []
    if got != want:
        errs.append('class A lines %s, wanted only good (skipped: %s)' % (sorted(got), why))
    return errs


def case_b(tmp):
    main = Path(tmp) / 'mainb'
    main.mkdir()
    (main / 'docs' / 'loop' / 'private').mkdir(parents=True)
    keep = main / 'tools_dir'
    keep.mkdir()
    (keep / 'orig.bin').write_bytes(b'same bytes')
    (main / 'copy_ok.bin').write_bytes(b'same bytes')
    (main / 'copy_diff.bin').write_bytes(b'other bytes')
    (main / 'copy_unrecorded.bin').write_bytes(b'same bytes')
    os.link(str(keep / 'orig.bin'), str(main / 'hardlinked.bin'))
    (main / 'orig_listed.bin').write_bytes(b'same bytes')
    (main / 'copy_of_listed.bin').write_bytes(b'same bytes')
    rows = [{'path': str(main / n), 'original': str(keep / 'orig.bin')} for n in ('copy_ok.bin', 'copy_diff.bin', 'hardlinked.bin')]
    rows += [{'path': str(main / 'copy_of_listed.bin'), 'original': str(main / 'orig_listed.bin')},
             {'path': str(main / 'orig_listed.bin'), 'original': str(keep / 'orig.bin')}]
    (main / 'docs/loop/private/loop_created_copies.jsonl').write_text('\n'.join(json.dumps(r) for r in rows), encoding='utf-8')
    lines, skipped = sd.plan_b(main, CFG, [str(main)])
    lines = sd.drop_dependent(lines, skipped)
    got = {Path(l['path']).name for l in lines}
    errs = []
    if got != {'copy_ok.bin', 'orig_listed.bin'}:
        errs.append('class B lines %s (skipped: %s)' % (sorted(got), [(Path(s['path']).name, s['reason']) for s in skipped]))
    if any(l['sha256'] != hashlib.sha256(b'same bytes').hexdigest() for l in lines):
        errs.append('class B hash not the file hash')
    return errs


def case_c(tmp):
    import disk_sweep as ds
    main = Path(tmp) / 'mainc'
    (main / 'pkg' / '__pycache__').mkdir(parents=True)
    (main / 'pkg' / '__pycache__' / 'a.pyc').write_bytes(b'x' * 10)
    (main / 'pkg' / 'keep.py').write_text('x', encoding='utf-8')
    (main / 'docs' / 'loop' / 'private').mkdir(parents=True)
    (main / 'docs' / 'loop' / 'private' / 'budget_ledger.jsonl').write_text('', encoding='utf-8')
    subprocess.run(['git', 'init', '-q', str(main)], check=True, stdin=subprocess.DEVNULL, creationflags=no_window())
    dcfg = ds.load_config()
    dcfg['kinds'] = [k for k in dcfg['kinds'] if k['name'] == 'python_bytecode_cache']
    lines, _s = sd.plan_c(main, CFG, [str(main)], disk_cfg=dcfg)
    if [sd.norm(l['path']) for l in lines] != [sd.norm(main / 'pkg' / '__pycache__')]:
        return ['class C lines %s' % [l['path'] for l in lines]]
    if lines[0]['class'] != 'C' or not lines[0]['sha256']:
        return ['class C line incomplete']
    return []


def case_d():
    ok = 'project-' + 'b' * 64 + '.tar.gz'
    bad = 'project-' + 'c' * 64 + '.tar.gz'
    seal = 'project-' + 'd' * 64 + '.tar.gz'
    man = {ok: {'bytes': 10, 'sha256': H}, bad: {'bytes': 10, 'sha256': H}, seal: {'bytes': 10, 'sha256': H}}
    drive = {'run': 'r1', 'entries': [{'name': ok, 'bytes': 10, 'sha256': H}, {'name': bad, 'bytes': 10, 'sha256': 'f' * 64},
                                      {'name': seal, 'bytes': 10, 'sha256': H}]}
    listing = {'run': 'r1', 'entries': [{'path': 'projects/' + n, 'bytes': 10} for n in (ok, bad, seal)]
               + [{'path': 'assets-8f0cbd81', 'bytes': 99}, {'path': 'image/env', 'bytes': 99}]}
    texts = [('ledger', sd.norm('a planned seal names ' + seal))]
    lines, skipped = sd.plan_d(CFG, {'listing': listing, 'drive': drive, 'manifest': man, 'estimate': 2.0}, texts)
    errs = []
    if [l['path'] for l in lines] != ['projects/' + ok]:
        errs.append('class D lines %s' % [l['path'] for l in lines])
    if len(skipped) != 4:
        errs.append('class D skipped %d, wanted 4' % len(skipped))
    over, _ = sd.plan_d(CFG, {'listing': listing, 'drive': drive, 'manifest': man, 'estimate': 5.5}, texts)
    if over:
        errs.append('class D listed lines at an estimate over the limit')
    return errs


def case_never_and_parts(tmp):
    main = Path(tmp) / 'mainn'
    wt = [str(main / '.claude' / 'worktrees' / 'w')]
    errs = []
    for path in (main / 'docs' / 'loop' / 'x', main / 'benchmark' / 'keys' / 'a.json', Path(tmp) / 'outside' / 'f',
                 main / 'a' / 'answer_key.json', main / 'a' / '750cf50d.bin', main / 'output' / 'runs' / 'r', main,
                 Path(tmp) / 'shimmer-roles' / 'B' / 'f', Path(tmp) / 'Google Drive' / 'f',
                 main / 'a' / 'FINAL_STATUS.json', main / '.git' / 'HEAD'):
        if not sd.never_reason(CFG, main, wt, path):
            errs.append('never-delete list let through %s' % path)
    if sd.never_reason(CFG, main, wt, main / 'pkg' / '__pycache__'):
        errs.append('never-delete list refused an ordinary path')
    gib = sd.GIB
    lines = [{'path': 'p%d' % i, 'bytes': 6 * gib, 'class': 'B'} for i in range(5)] + [{'path': 'huge', 'bytes': 16 * gib, 'class': 'B'}]
    skipped = []
    parts = sd.split_parts(lines, skipped, 15 * gib)
    if [len(p['paths']) for p in parts] != [2, 2, 1] or any(p['bytes'] > 15 * gib for p in parts) or len(skipped) != 1:
        errs.append('part split wrong: %s %s' % ([len(p['paths']) for p in parts], skipped))
    doc = sd.build_decision('D-999', [dict(l, sha256='x') for l in lines[:2]], [], CFG, main)
    if doc['paths_sha256'] != sd.paths_digest(['p0', 'p1']) or not doc['report_only']:
        errs.append('decision file digest or flag wrong')
    out = Path(tmp) / 'sd' / 'D-999.json'
    sd.write_new(out, doc)
    try:
        sd.write_new(out, doc)
        errs.append('an existing decision file was replaced')
    except FileExistsError:
        pass
    return errs


DELETING = {'remove', 'unlink', 'rmtree', 'rmdir', 'removedirs', 'delete', 'execute'}
MOVING = {'rename', 'replace', 'move', 'renames'}


DS_ALLOWED = {'load_config', 'make_context', 'contents_of', 'refusal'}
GIT_ALLOWED = [('worktree', 'list'), ('status',), ('branch', '-r', '--contains')]


def case_no_delete(source=None):
    """The tool's source has no call that deletes, moves or replaces, no fs_trim or shutil import, no delete flag,
    uses only the allow-listed disk_sweep attributes and only the allow-listed git argv. (disk_sweep.refusal reads
    safe_delete for its link scan only; the tool imports disk_sweep, never safe_delete directly.)"""
    tree = ast.parse(source if source is not None else Path(sd.__file__).read_text(encoding='utf-8'))
    errs = []
    inside = {id(n) for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == 'run_git' for n in ast.walk(f)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, 'id', '')
            owner = getattr(getattr(node.func, 'value', None), 'id', '')
            if name in DELETING or (name in MOVING and owner in ('os', 'shutil', 'Path')):
                errs.append('call %s at line %d' % (name, node.lineno))
            if name == 'run_git':
                words = tuple(a.value for a in node.args[1:] if isinstance(a, ast.Constant))
                if len(words) != len(node.args) - 1 or not any(words[:len(g)] == g for g in GIT_ALLOWED):
                    errs.append('git argv %s at line %d' % (words, node.lineno))
            if owner == 'subprocess' and (name != 'run' or id(node) not in inside):
                errs.append('subprocess.%s at line %d' % (name, node.lineno))
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id == 'ds' and node.attr not in DS_ALLOWED:
                errs.append('disk_sweep attribute %s at line %d' % (node.attr, node.lineno))
            if node.value.id == 'subprocess' and node.attr not in ('run', 'DEVNULL'):
                errs.append('subprocess attribute %s at line %d' % (node.attr, node.lineno))
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] + [getattr(node, 'module', None) or '']
            if any(n in ('safe_delete', 'fs_trim', 'shutil') for n in names):
                errs.append('import of %s at line %d' % (names, node.lineno))
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in ('--execute', '--apply', '--delete', '--force'):
            errs.append('flag %s at line %d' % (node.value, node.lineno))
    return errs


def case_runtime_argv(tmp):
    """Every subprocess argv the tool itself starts, over the class A fixture, is an allow-listed git call."""
    seen = []
    real = sd.subprocess

    class Spy:
        def __getattr__(self, name):
            return getattr(real, name)

        @staticmethod
        def run(argv, *a, **k):
            seen.append(list(argv))
            return real.run(argv, *a, **k)
    with patch.object(sd, 'subprocess', Spy()):
        sub = Path(tmp) / 'rt'
        sub.mkdir()
        main, _paths = plan_fixture_a(sub)
        run_plan_a(main)
    errs = []
    for argv in seen:
        words = tuple(argv[3:])
        if argv[:1] != ['git'] or not any(words[:len(g)] == g for g in GIT_ALLOWED):
            errs.append('argv %s' % argv)
    if not seen:
        errs.append('no subprocess call was seen')
    return errs


def case_out_path(tmp):
    main = Path(tmp) / 'mainout'
    folder = main / CFG['decision_dir_rel']
    folder.mkdir(parents=True)
    (folder / 'old.json').write_text('{}', encoding='utf-8')
    errs = []
    sd.check_out_path(folder / 'D-1.json', main, CFG)
    for bad in (folder / 'old.json', main / 'elsewhere.json', folder / 'sub' / 'D-2.json', folder / 'D-3.txt',
                folder / '..' / 'D-4.json', Path(tmp) / 'D-5.json'):
        try:
            sd.check_out_path(bad, main, CFG)
            errs.append('--out accepted %s' % bad)
        except sd.PlanError:
            pass
    return errs


MUTANTS = ["import disk_sweep as ds\nds.sweep(1)\n", "import disk_sweep as ds\nds.delete_exact('x')\n",
           "import disk_sweep as ds\nds._safe_delete()\n", "run_git(m, 'worktree', 'remove', 'x')\n",
           "run_git(m, 'clean', '-fdx')\n", "subprocess.run(['rm', 'x'])\n", "subprocess.Popen(['del', 'x'])\n"]


def passes():
    errs = []
    for guards, builder, over, name in GUARD_CASES:
        errs += guard_proof(guards, builder, over, name)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        errs += case_a(tmp)
        errs += case_b(tmp)
        errs += case_c(tmp)
        errs += case_never_and_parts(tmp)
        errs += case_runtime_argv(tmp)
        errs += case_out_path(tmp)
    errs += case_d()
    errs += case_no_delete()
    return errs


def check():
    errs = passes()
    if errs:
        return 'FAIL', 'standing_delete_checks does not pass: ' + '; '.join(errs[:5])
    proofs = []
    for guards, builder, over, name in GUARD_CASES:
        with patch.object(sd, name, lambda f: None):
            leaked = not sd.run_guards(guards, builder(**over))       # the refusal must be gone
            e2 = guard_proof(guards, builder, over, name)
        again = guard_proof(guards, builder, over, name)
        if not (leaked and e2 and not again):
            return 'FAIL', 'guard %s neutralised: leaked=%s, still refused=%s, restored errors=%s' % (name, leaked, not e2, again)
        proofs.append(name)
    # the never-delete list neutralised lets a protected path through the class plans
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        with patch.object(sd, 'never_reason', lambda *a, **k: None):
            failed = bool(case_never_and_parts(tmp))
        if not failed:
            return 'FAIL', 'never_reason neutralised: the never-delete proof still passed'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        if case_never_and_parts(tmp):
            return 'FAIL', 'never_reason restored: the proof does not pass'
    with patch.object(sd, 'split_parts', lambda lines, skipped, cap: []):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            if not case_never_and_parts(tmp):
                return 'FAIL', 'split_parts neutralised: the part proof still passed'
    for mutant in MUTANTS:
        if not case_no_delete(source=mutant):
            return 'FAIL', 'the no-delete proof did not refuse: %r' % mutant
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        with patch.object(sd, 'check_out_path', lambda *a, **k: None):
            if case_out_path(tmp) == []:
                return 'FAIL', 'check_out_path neutralised: the --out proof still passed'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        if case_out_path(tmp):
            return 'FAIL', 'check_out_path restored: the --out proof does not pass'
    return 'PASS', ('standing_delete computes classes A to D from records and writes only a decision file; each of %d '
                    'guards refused its case, went when neutralised and came back restored (%s); the never-delete list, '
                    'the 15 GiB part split, the new-file-only write and a source with no delete call, no delete flag and '
                    'no fs_trim or shutil import hold; only the disk_sweep attributes load_config, make_context, contents_of and refusal and only git worktree list, status and branch -r --contains are used (disk_sweep.refusal reads safe_delete for its link scan only); --out takes only a new file in the decision folder' % (len(proofs), ', '.join(proofs)))


if __name__ == '__main__':
    status, detail = check()
    print(status, detail)
    sys.exit(0 if status == 'PASS' else 1)
