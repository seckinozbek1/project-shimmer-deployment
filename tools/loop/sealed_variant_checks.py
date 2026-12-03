"""Proofs for light_run.sealed_commit_variant (D-1162, launch path L1), run on a throwaway git repository.

A sealed set planned at commit P is accepted at a run commit C only through a config entry naming that sealed set,
P and C; P must be an ancestor of C and the files that differ (git diff --no-renames) a non-empty subset of the
entry's allow-list. The variant is recorded with the allow-list file's SHA-256 and each changed file's blob SHA-256
at C. Cases: the planned commit itself (no variant), the declared descendant changing only the allowed file
(admitted and recorded), an undeclared run commit, another sealed set name, a descendant also changing another file,
a sibling (not a descendant), a missing allow-list (all refused). Neutralised: an entry whose allow-list also names
the other file admits that descendant, so the proof fails; restored, it passes.

    py -3.12 -X utf8 tools/loop/sealed_variant_checks.py      (last line "PASS ..." or "FAIL ...")
"""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import light_run as L  # noqa: E402

ALLOWED = 'config/ontology_runtime.json'
SET = 'FIXTURE_SET'


def run(repo, *args):
    r = subprocess.run(['git', '-c', 'core.autocrlf=false', '-c', 'user.name=fixture', '-c', 'user.email=fixture@invalid',
                        *args], cwd=repo, capture_output=True, creationflags=L.no_window())
    if r.returncode != 0:
        raise RuntimeError('fixture git %s failed' % args[0])
    return r.stdout.decode().strip()


def commit_files(repo, files, message):
    for name, text in files.items():
        p = Path(repo) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode('utf-8'))
        run(repo, 'add', name)
    run(repo, 'commit', '-q', '-m', message)
    return run(repo, 'rev-parse', 'HEAD')


def build(repo):
    run(repo, 'init', '-q')
    planned = commit_files(repo, {ALLOWED: '{"mode": "off"}\n', 'code.py': 'x = 1\n'}, 'planned')
    only_allowed = commit_files(repo, {ALLOWED: '{"mode": "relations"}\n'}, 'switch only')
    both = commit_files(repo, {'code.py': 'x = 2\n'}, 'switch and code')
    run(repo, 'checkout', '-q', '--orphan', 'other')
    run(repo, 'rm', '-q', '-r', '--cached', '.')
    sibling = commit_files(repo, {ALLOWED: '{"mode": "relations"}\n', 'code.py': 'x = 1\n'}, 'unrelated history')
    return planned, only_allowed, both, sibling


def variants(path, planned, runs, allowed):
    path.write_text(json.dumps({'variants': [dict(sealed_set=SET, planned_commit=planned, run_commit=r,
                                                  allowed_files=allowed) for r in runs]}), encoding='utf-8')
    return path


def refused(planned, commit, path, sealed_set=SET):
    try:
        L.sealed_commit_variant(planned, commit, path, sealed_set=sealed_set)
    except L.LightRefusal as exc:
        return 'not at this commit' in str(exc)
    return False


def proofs(planned, only_allowed, both, sibling, declared, wide_both, missing):
    out = []
    out.append(('planned commit gives no variant',
                L.sealed_commit_variant(planned, planned, declared, sealed_set=SET) is None))
    rec = L.sealed_commit_variant(planned, only_allowed, declared, sealed_set=SET)
    blob = hashlib.sha256(b'{"mode": "relations"}\n').hexdigest()
    good = bool(rec) and rec['changed_files'] == [ALLOWED] and rec['planned_commit'] == planned \
        and rec['sealed_set'] == SET and rec['changed_blob_sha256'] == {ALLOWED: blob} \
        and rec['variants_sha256'] == L.sha_bytes(Path(declared).read_bytes())
    out.append(('declared descendant changing only the allowed file is admitted, blob hash recorded', good))
    out.append(('an undeclared run commit refuses', refused(planned, both, declared)))
    out.append(('another sealed set name refuses', refused(planned, only_allowed, declared, sealed_set='OTHER_SET')))
    out.append(('another changed file refuses', refused(planned, both, wide_both)))
    out.append(('a commit that does not descend refuses', refused(planned, sibling, declared)))
    out.append(('a missing allow-list refuses', refused(planned, only_allowed, missing)))
    return out


def main():
    real_root = L.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        repo = t / 'repo'
        repo.mkdir()
        planned, only_allowed, both, sibling = build(repo)
        declared = variants(t / 'declared.json', planned, [only_allowed, sibling], [ALLOWED])
        narrow_both = variants(t / 'narrow_both.json', planned, [only_allowed, both, sibling], [ALLOWED])
        wide_both = variants(t / 'wide_both.json', planned, [only_allowed, both, sibling], [ALLOWED, 'code.py'])
        missing = t / 'absent.json'
        L.ROOT = repo
        try:
            first = proofs(planned, only_allowed, both, sibling, declared, narrow_both, missing)
            neutral = proofs(planned, only_allowed, both, sibling, declared, wide_both, missing)
            restored = proofs(planned, only_allowed, both, sibling, declared, narrow_both, missing)
        finally:
            L.ROOT = real_root
    shipped = json.loads((real_root / 'config' / 'sealed_set_variants.json').read_text(encoding='utf-8'))
    entries = shipped.get('variants') or []
    ok_shipped = len(entries) == 1 and entries[0].get('allowed_files') == [ALLOWED] \
        and entries[0].get('sealed_set') == 'NEW_CD_FRESH60'
    for name, ok in first:
        print(('ok   ' if ok else 'FAIL ') + name)
    ok_first = all(ok for _, ok in first)
    failed_neutral = not all(ok for _, ok in neutral)
    ok_restored = all(ok for _, ok in restored)
    print('shipped entry is NEW_CD_FRESH60 with allow-list exactly %s: %s' % (ALLOWED, ok_shipped))
    print('neutralised (an entry allowing the other file too) failed: %s' % failed_neutral)
    if ok_first and failed_neutral and ok_restored and ok_shipped:
        print('PASS sealed-set commit variants: %d proofs, neutralised failed, restored passed' % len(first))
        return 0
    print('FAIL sealed-set commit variants')
    return 1


if __name__ == '__main__':
    sys.exit(main())
