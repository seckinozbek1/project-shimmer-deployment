"""sealed_rehearsal: before any paid step of a declared pass, run that pass's proofs from the commit's sealed file
list alone (D-972, L-19). Generation attempt 2 sealed an archive missing five tools files the pass loads by path; the
closure proof did not see them, and nothing ran the pass from the archive's own files before the paid launch.

What it does, for `COMMIT --pass NAME` (config/sealed_rehearsal.json at that commit):
  1. writes every file of the sealer's archive rule (archive_closure.sealer_archive) into an empty folder; files the
     rule names that git does not hold (weights) are counted and skipped;
  2. proves no declared laptop-side file is reached by the instance pass (archive_closure.closure with the pass as
     the dispatcher's handler): a laptop-side file the pass reaches is a refusal, since adding it would hide a gap;
  3. adds the laptop-side and support files, then runs each declared proof as `python -I -X utf8 ARGV` in the folder
     (isolated mode: no user site, no current directory, no PYTHONPATH), and needs exit 0 and every declared pass line.

Prints COMPLETE or REFUSED with counts and the last line of each proof; exit 0 or 1 (2: the declaration is
unreadable). It never opens a role's cards, briefs or replies: the proofs build synthetic fixtures.

    py -3.12 -X utf8 tools/loop/sealed_rehearsal.py COMMIT --pass gen [--declared-at COMMIT] [--repo REPO] [--keep DIR]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import archive_closure as ac  # noqa: E402

CONFIG = 'config/sealed_rehearsal.json'


class Unreadable(Exception):
    pass


def declaration(tree, name):
    try:
        cfg = json.loads(tree.read(CONFIG).decode('utf-8'))
        spec = cfg['passes'][name]
        return cfg['dispatcher'], spec
    except (ac.Unreadable, ValueError, KeyError) as exc:
        raise Unreadable('%s at %s has no pass %r (%s)' % (CONFIG, tree.commit, name, type(exc).__name__))


def _write(folder, name, data):
    path = Path(folder, *name.split('/'))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def rehearse(repo, commit, name, folder, python=sys.executable, declared_at=None):
    """{'sealed', 'skipped', 'added', 'reached', 'proofs': [(argv, code, last line, ok)], 'complete'}. With
    declared_at the declaration and the laptop-side files come from that commit (to rehearse an older archive under
    today's declaration, as the discrimination proof does)."""
    tree = ac.Tree(repo, commit)
    decl = ac.Tree(repo, declared_at) if declared_at else tree
    try:
        dispatcher, spec = declaration(decl, name)
        archive = ac.sealer_archive(tree)
        sealed, skipped = 0, 0
        for n in sorted(archive):
            try:
                data = tree.read(n)
            except ac.Unreadable:
                skipped += 1
                continue
            _write(folder, n, data)
            sealed += 1
        result = ac.closure(tree, archive, [dispatcher], ac.sealer_support(tree), dispatcher, spec['handler'])
        laptop = list(spec.get('laptop_side', ()))
        reached = sorted(set(laptop) & (set(result['followed']) | set(result['missing'])
                                        | set(result['missing_named'])))
        for n in laptop + list(spec.get('support', ())):
            _write(folder, n, decl.read(n))
    finally:
        tree.close()
        if decl is not tree:
            decl.close()
    proofs = []
    env = {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}
    env.setdefault('KMP_DUPLICATE_LIB_OK', 'TRUE')
    lines_needed = list(spec.get('pass_line', ()))
    seen_lines = set()
    for argv in spec['proofs']:
        run = subprocess.run([python, '-I', '-X', 'utf8'] + list(argv), cwd=str(folder), capture_output=True,
                             text=True, encoding='utf-8', errors='replace', env=env, creationflags=ac.no_window())
        out = (run.stdout or '') + (run.stderr or '')
        for need in lines_needed:
            if any(line.startswith(need) for line in out.splitlines()):
                seen_lines.add(need)
        last = (out.strip().splitlines() or [''])[-1][:240]
        proofs.append((list(argv), run.returncode, last, run.returncode == 0))
    missing_lines = [n for n in lines_needed if n not in seen_lines]
    complete = not reached and all(p[3] for p in proofs) and not missing_lines
    return {'sealed': sealed, 'skipped': skipped, 'added': len(laptop) + len(spec.get('support', ())),
            'reached': reached, 'proofs': proofs, 'missing_lines': missing_lines, 'complete': complete}


def report(commit, name, r):
    head = '%s %s at %s: %d sealed files written, %d not in git skipped, %d laptop-side or support files added' % (
        'COMPLETE' if r['complete'] else 'REFUSED', name, commit, r['sealed'], r['skipped'], r['added'])
    lines = [head]
    if r['reached']:
        lines.append('  laptop-side file reached by the instance pass (would hide a gap): ' + ', '.join(r['reached']))
    for argv, code, last, ok in r['proofs']:
        lines.append('  %s exit %d: %s' % (' '.join(argv), code, last))
    if r['missing_lines']:
        lines.append('  declared pass line not printed: ' + '; '.join(r['missing_lines']))
    return '\n'.join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog='sealed_rehearsal.py', description=__doc__.split('\n\n')[0])
    ap.add_argument('commit')
    ap.add_argument('--pass', dest='name', required=True)
    ap.add_argument('--repo', default=str(HERE.parents[1]))
    ap.add_argument('--declared-at', help='read the declaration and laptop-side files from this commit')
    ap.add_argument('--keep', help='write the folder here (must not exist) and keep it')
    a = ap.parse_args(argv)
    if a.keep:
        if Path(a.keep).exists():
            print('sealed_rehearsal: --keep folder exists; give a new one')
            return 2
        folder, temp = Path(a.keep), None
        folder.mkdir(parents=True)
    else:
        temp = tempfile.mkdtemp(prefix='shimmer_sealed_rehearsal_')
        folder = Path(temp)
    try:
        r = rehearse(a.repo, a.commit, a.name, folder, declared_at=a.declared_at)
    except (Unreadable, ac.Unreadable) as exc:
        print('sealed_rehearsal: unreadable: %s' % exc)
        return 2
    finally:
        if temp:
            shutil.rmtree(temp, ignore_errors=True)
    print(report(a.commit, a.name, r))
    return 0 if r['complete'] else 1


if __name__ == '__main__':
    sys.exit(main())
