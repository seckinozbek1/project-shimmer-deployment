#!/usr/bin/env python3
"""Proofs for the excluded-path list of tools/loop/export_public_tree.py (G-20261212-1300 group P addition), on two
throwaway local repositories in a temporary directory (a source and a public clone; dry run, nothing pushed).
Each proof is run as built (passes), neutralised (must fail), restored and run again (passes).

  excluded_path   a path listed in the exclusions config is left out of the export and counted as excluded_path
  refusal         the exporter refuses to run when a listed path would still be exported (here through --keep)
  case_folded     a path differing from a listed one only in letter case is excluded too
  blob_hash       a renamed copy (same blob) is excluded, and a kept file with a listed blob is refused
  config          an unreadable exclusions config, or an entry with no reason, refuses the run
  shipped         the shipped config/export_exclusions.json lists the eleven paths named, each with a reason
"""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import export_public_tree as ex  # noqa: E402

LISTED = 'secret/held_out.json'


def git(cwd, *args):
    subprocess.run(['git'] + list(args), cwd=cwd, check=True, capture_output=True, text=True)


def make_repo(path, files):
    path.mkdir()
    git(path, 'init', '-q')
    for k, v in (('user.email', 'x@example.invalid'), ('user.name', 'x'), ('commit.gpgsign', 'false')):
        git(path, 'config', k, v)
    for name, text in files.items():
        (path / name).parent.mkdir(parents=True, exist_ok=True)
        (path / name).write_text(text, encoding='utf-8')
    git(path, 'add', '.')
    git(path, 'commit', '-q', '-m', 'one')


def run(extra, exclusions='default', src_files=None, pub_files=None):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        base = Path(tmp)
        make_repo(base / 'src', src_files or {'ok.txt': 'fine\n', LISTED: '{}\n'})
        make_repo(base / 'pub', pub_files or {LISTED: '{}\n'})
        (base / 'rules').mkdir()
        (base / 'rules' / 'expressions.txt').write_text('', encoding='utf-8')
        config = base / 'exclusions.json'
        if exclusions == 'default':
            config.write_text(json.dumps({'excluded_paths': [{'path': LISTED, 'reason': 'held out'}]}), encoding='utf-8')
        elif exclusions == 'noreason':
            config.write_text(json.dumps({'excluded_paths': [{'path': LISTED, 'reason': ''}]}), encoding='utf-8')
        argv = ['--source', str(base / 'src'), '--rev', 'HEAD', '--clone', str(base / 'pub'), '--rules', str(base / 'rules'),
                '--report', str(base / 'report.json'), '--dry-run', '--exclusions', str(config)] + extra
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                ex.main(argv)
        except SystemExit as exc:
            return 'refused: ' + str(exc)[:30]
        report = json.loads((base / 'report.json').read_text(encoding='utf-8'))
        return report['excluded'], report['files_exported']


def observe_excluded_path():
    return run([])


def expected_excluded_path():
    return {'excluded_path': 1}, 1


def neutralise_excluded_path():
    return patch.object(ex, 'read_exclusions', lambda path=None: {})


def observe_refusal():
    return run(['--keep', LISTED + '=HEAD'])


def expected_refusal():
    return 'refused: export: refusing, 1 excluded p'


def neutralise_refusal():
    return patch.object(ex, 'read_exclusions', lambda path=None: {})


def observe_case_folded():
    return run([], src_files={'ok.txt': 'fine\n', 'Secret/HELD_out.JSON': 'other content\n'})


def expected_case_folded():
    return {'excluded_path': 1}, 1


def neutralise_case_folded():
    return patch.object(ex, 'is_listed', lambda path: path in ex._EXCLUDED_PATHS.values())


def observe_blob_hash():
    same = {'ok.txt': 'fine\n', LISTED: '{}\n', 'copy/renamed.json': '{}\n'}      # a renamed copy of the listed file
    kept = run(['--keep', 'elsewhere/also.json=HEAD'], src_files={'ok.txt': 'fine\n', LISTED: '{}\n'},
               pub_files={LISTED: '{}\n', 'elsewhere/also.json': '{}\n'})        # the same blob under another name, kept
    return run([], src_files=same), kept


def expected_blob_hash():
    return ({'excluded_path': 1, 'excluded_blob': 1}, 1), 'refused: export: refusing, 1 excluded p'


def neutralise_blob_hash():
    return patch.object(ex, '_EXCLUDED_BLOBS', _NoBlobs())


class _NoBlobs(set):
    def __contains__(self, item):
        return False

    def update(self, *args):
        return None


def observe_config():
    return [run([], exclusions='missing'), run([], exclusions='noreason')]


def expected_config():
    return ['refused: export: config/export_exclusio'] * 2


def neutralise_config():
    return patch.object(ex, 'read_exclusions', lambda path=None: {})


def observe_shipped():
    found = ex.read_exclusions()
    return sorted(found), all(found.values())


def expected_shipped():
    base = 'benchmark/baselines/output_quality/'
    return sorted([base + n + '.json' for n in ('documents', 'documents_2', 'planted', 'planted_2', 'documents_3',
                                                 'documents_3a', 'documents_3b', 'planted_3', 'planted_3a', 'planted_3b')]
                  + ['docs/loop/stages/drafts/paired_reading_kit/proofs.py',
                     'docs/loop/stages/TIER0_BATCH_3A_RECORD_20261213.md',
                     'docs/loop/stages/TIER0_BATCH3B_RECORD_20261213.md',
                     'docs/loop/stages/drafts/TIER0_BATCH3_KEY_READ_20261213.md']), True


def neutralise_shipped():
    return patch.object(ex, 'EXCLUSIONS', HERE / 'no_such_exclusions.json')


PROOFS = ('excluded_path', 'refusal', 'case_folded', 'blob_hash', 'config', 'shipped')


def caught(fn):
    try:
        return fn()
    except BaseException as exc:  # noqa: BLE001 - a refusal is a SystemExit
        return 'raised %s' % type(exc).__name__


def run_all():
    done, space = [], globals()
    for name in PROOFS:
        observe, expected, neutralise = space['observe_' + name], space['expected_' + name], space['neutralise_' + name]
        try:
            first = observe()
            with neutralise():
                broken = caught(observe)
            again = observe()
        except Exception as exc:  # noqa: BLE001
            return 'FAIL', '%s: %s %s' % (name, type(exc).__name__, str(exc)[:300])
        if first != expected():
            return 'FAIL', '%s as built: %s' % (name, str(first)[:600])
        if broken == expected():
            return 'FAIL', '%s still passes when neutralised' % name
        if again != expected():
            return 'FAIL', '%s after restore: %s' % (name, str(again)[:400])
        done.append('%s (neutralised: %s)' % (name, str(broken)[:100]))
    return 'PASS', '%d proofs, each neutralise, fail, restore, pass: %s' % (len(done), '; '.join(done))


if __name__ == '__main__':
    status, detail = run_all()
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
