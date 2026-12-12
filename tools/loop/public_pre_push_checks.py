#!/usr/bin/env python3
"""Proofs for tools/loop/public_pre_push.py and tools/loop/install_push_clone_hook.py (G-20261212-1300 item 8), on
invented lines and a throwaway local git repository in a temporary directory (no remote, nothing fetched or pushed).
Each proof is run as built (passes), neutralised (must fail), restored and run again (passes).

  rules        a country name, a personal path, a foreign email, a decision id outside the allowed files, an em dash
               and an en dash each hit; example.com, example.invalid and noreply emails, the decision log and a
               placeholder user folder do not
  exceptions   a path on the config's exception list skips every rule but the key patterns
  spoofed_header  an added line of two plus signs is content, scanned for keys, and never moves the path
  quoted_and_colon_paths  a path with a quote (git writes it C-quoted) and a path with a colon (whole-tree branch) are read whole
  path_withheld   a path that itself hits is printed as "(path withheld)" on every line, never by name
  output       a push with bad added lines exits 1 and prints counts and file:line only, never a matched value; a
               clean push exits 0
  config       an unreadable config or an exception without a reason refuses the push
  installer    a hooks path in the clone makes verify and install refuse; install writes the hook and pins its SHA-256; verify passes, then fails after the hook is edited, when
               it is missing and when nothing is pinned
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import install_push_clone_hook as ih  # noqa: E402
import public_pre_push as pp  # noqa: E402

CFG = pp.load_config()
EM, EN = chr(0x2014), chr(0x2013)
KEY = 's' + 'k-ant-' + 'abcdefghijklmnop'
NEVER = re.compile('(?!)')
BS = chr(92)


def hit_set(items):
    return sorted((p, n, c) for p, n, c in pp.scan(items, CFG))


def observe_rules():
    user = 'C:' + BS + 'Users' + BS
    items = [('a.py', 1, 'in Germany today'), ('a.py', 2, 'p = "%sbob%sx"' % (user, BS)), ('a.py', 3, 'me@foo.org'),
             ('README.md', 4, 'see D-12'), ('a.py', 5, 'a %s b' % EM), ('a.py', 6, 'a %s b' % EN),
             ('a.py', 7, 'x@example.com y@example.invalid noreply@foo.org'), ('docs/loop/DECISIONS.md', 8, 'D-12'),
             ('CHANGELOG.md', 9, 'D-12'), ('a.py', 10, '%sPublic%sx' % (user, BS)), ('a.py', 11, '/home/bob/x'),
             ('a.py', 12, '/c/Users/bob'), ('a.py', 13, 'Germanyx and plain text'), ('a.py', 14, 'see D-12 in code'),
             ('docs/NOTES.md', 15, 'see D-12'), ('docs/loop/x.md', 16, 'see D-12'), ('docs/GUIDE_X.md', 17, 'see D-7')]
    return hit_set(items)


def expected_rules():
    return sorted([('a.py', 1, 'country'), ('a.py', 2, 'personal_path'), ('a.py', 3, 'email'), ('README.md', 4, 'decision_id'),
            ('a.py', 5, 'dash'), ('a.py', 6, 'dash'), ('a.py', 11, 'personal_path'), ('a.py', 12, 'personal_path'),
            ('docs/NOTES.md', 15, 'decision_id'), ('docs/GUIDE_X.md', 17, 'decision_id')])


def neutralise_rules():
    return patch.object(pp, 'DASHES', NEVER)


def observe_exceptions():
    line = 'Germany %s D-1 ' % EM
    clin = 'benchmark/corpora/clinical_reference/context/r.md'
    return hit_set([(clin, 1, line), (clin, 2, line + KEY), ('benchmark/corpora/other/x.txt', 3, line),
                    ('config/public_pre_push.json', 4, line), ('tools/loop/public_pre_push_checks.py', 5, 'Germany ' + EM)])


def expected_exceptions():
    return sorted([('benchmark/corpora/clinical_reference/context/r.md', 1, 'country'),
            ('benchmark/corpora/clinical_reference/context/r.md', 2, 'country'),
            ('benchmark/corpora/clinical_reference/context/r.md', 2, 'key'),
            ('benchmark/corpora/other/x.txt', 3, 'country'), ('benchmark/corpora/other/x.txt', 3, 'dash'),
            ('tools/loop/public_pre_push_checks.py', 5, 'dash')])


def neutralise_exceptions():
    return patch.object(pp, 'exception_rules', lambda path, cfg: set())


def git(cwd, *args, data=None):
    return subprocess.run(['git'] + list(args), cwd=cwd, check=True, capture_output=True, text=True, input=data).stdout


def head(cwd):
    return git(cwd, 'rev-parse', 'HEAD').strip()


def new_repo(tmp):
    git(tmp, 'init', '-q')
    for k, v in (('user.email', 'x@example.invalid'), ('user.name', 'x'), ('commit.gpgsign', 'false')):
        git(tmp, 'config', k, v)


def commit_files(tmp, files, parent=None):
    """A commit whose flat tree holds the given names, built with mktree so a name Windows git would refuse (a colon,
    a quote) can be tested; returns its id."""
    rows = ''.join('100644 blob %s\t%s\0' % (git(tmp, 'hash-object', '-w', '--stdin', data=text).strip(), name)
                   for name, text in sorted(files.items()))
    tree = git(tmp, 'mktree', '-z', data=rows).strip()
    return git(tmp, 'commit-tree', tree, *(['-p', parent] if parent else []), '-m', 'x').strip()


def in_repo(cwd, fn, *args):
    old = os.getcwd()
    os.chdir(cwd)
    try:
        return fn(*args)
    finally:
        os.chdir(old)


def run_main(cwd, local, remote):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = in_repo(cwd, pp.main, 'refs/heads/main %s refs/heads/main %s\n' % (local, remote))
    return code, out.getvalue()


def naive_parse_diff(diff):
    """The earlier reader: any '+++ ' row is a header, so a content line of two plus signs is lost."""
    items, path, number = [], None, 0
    for row in diff.splitlines():
        if row.startswith('+++ '):
            path = row[6:] if row.startswith('+++ b/') else None
        elif row.startswith('@@'):
            m = re.match(r'@@ -\S+ \+(\d+)', row)
            number = int(m.group(1)) if m else 0
        elif row.startswith('+') and path is not None:
            items.append((path, number, row[1:]))
            number += 1
    return items


def naive_parse_grep(output, local):
    items = []
    for row in output.split('\n'):
        parts = row.split(':', 3)
        if len(parts) == 4 and parts[2].isdigit():
            items.append((parts[1], int(parts[2]), parts[3]))
    return items


def observe_spoofed_header():
    """Added lines that look like file headers must still be scanned, and must not move the path."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        new_repo(tmp)
        (Path(tmp) / 'a.txt').write_text('clean\n', encoding='utf-8')
        git(tmp, 'add', '.')
        git(tmp, 'commit', '-q', '-m', 'one')
        first = head(tmp)
        (Path(tmp) / 'a.txt').write_text('clean\n++ %s\n++ b/benchmark/corpora/clinical_reference/x\nnext %s dash\n' % (KEY, EM),
                                         encoding='utf-8')
        git(tmp, 'commit', '-q', '-am', 'two')
        return hit_set(in_repo(tmp, pp.added_items, head(tmp), first))


def expected_spoofed_header():
    return [('a.txt', 2, 'key'), ('a.txt', 4, 'dash')]


def neutralise_spoofed_header():
    return patch.object(pp, 'parse_diff', naive_parse_diff)


def observe_quoted_and_colon_paths():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        new_repo(tmp)
        first = commit_files(tmp, {'a:b.txt': 'x = "%s"\n' % KEY})        # a colon in the name, whole-tree branch
        whole = hit_set(in_repo(tmp, pp.added_items, first, pp.ZERO))
        second = commit_files(tmp, {'a:b.txt': 'x = "%s"\n' % KEY, 'we"ird.txt': 'a %s b\n' % EM}, first)
        diff = hit_set(in_repo(tmp, pp.added_items, second, first))   # a quote: git writes the name C-quoted
        return whole, diff


def expected_quoted_and_colon_paths():
    return [('a:b.txt', 1, 'key')], [('we"ird.txt', 1, 'dash')]


def neutralise_quoted_and_colon_paths():
    return patch.multiple(pp, unquote=lambda text: text, parse_grep=naive_parse_grep)


def observe_path_withheld():
    items = [('Germany/x.txt', 1, 'a %s b' % EM), ('ok/y.txt', 2, 'a %s b' % EM)]
    hits = sorted(pp.scan(items, CFG))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        new_repo(tmp)
        (Path(tmp) / 'a.txt').write_text('clean\n', encoding='utf-8')
        git(tmp, 'add', '.')
        git(tmp, 'commit', '-q', '-m', 'one')
        first = head(tmp)
        (Path(tmp) / 'Germany').mkdir()
        (Path(tmp) / 'Germany' / 'x.txt').write_text('fine\n', encoding='utf-8')   # only the name hits
        git(tmp, 'add', '.')
        git(tmp, 'commit', '-q', '-m', 'two')
        code, text = run_main(tmp, head(tmp), first)
    return hits, code, 'Germany' in text, '(path withheld):0: path:country' in text


def expected_path_withheld():
    return [('(path withheld)', 0, 'path:country'), ('(path withheld)', 1, 'dash'), ('ok/y.txt', 2, 'dash')], 1, False, True


def neutralise_path_withheld():
    orig = pp.categories
    return patch.object(pp, 'categories', lambda p, l, c, k: [] if p == l else orig(p, l, c, k))


def observe_output():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        new_repo(tmp)
        (Path(tmp) / 'a.txt').write_text('clean\n', encoding='utf-8')
        git(tmp, 'add', '.')
        git(tmp, 'commit', '-q', '-m', 'one')
        first = head(tmp)
        (Path(tmp) / 'a.txt').write_text('clean\nvisit Germany\nnext %s dash\n' % EM, encoding='utf-8')
        git(tmp, 'commit', '-q', '-am', 'two')
        second = head(tmp)
        code, text = run_main(tmp, second, first)
        (Path(tmp) / 'a.txt').write_text('clean\nvisit Germany\nnext %s dash\nfine\n' % EM, encoding='utf-8')
        git(tmp, 'commit', '-q', '-am', 'three')    # only a clean line added after the bad ones
        code2, text2 = run_main(tmp, head(tmp), second)
        leaked = 'Germany' in text or EM in text
        return (code, 'a.txt:2: country' in text, 'a.txt:3: dash' in text, 'country 1' in text, leaked, code2,
                text2.count('refused'))


def expected_output():
    return (1, True, True, True, False, 0, 0)


def neutralise_output():
    return patch.object(pp, 'scan', lambda items, cfg, paths=(): [])


def observe_config():
    out = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        good = json.loads(Path(pp.CONFIG).read_text(encoding='utf-8'))
        bad = dict(good, allowed_exceptions=[{'path': 'x/', 'reason': ' '}])
        for name, body in (('missing.json', None), ('noreason.json', bad), ('good.json', good)):
            path = Path(tmp) / name
            if body is not None:
                path.write_text(json.dumps(body), encoding='utf-8')
            try:
                pp.load_config(path)
                out.append('loaded')
            except SystemExit:
                out.append('refused')
    return out


def expected_config():
    return ['refused', 'refused', 'loaded']


def neutralise_config():
    return patch.object(pp.Path, 'read_text', lambda self, encoding=None: json.dumps(
        {'country_names': ['x'], 'email_allowed_domains': [], 'email_allowed_local_parts_prefix': [],
         'email_allowed_domain_suffixes': [], 'path_name_allowed': [], 'decision_id_allowed_paths': [],
         'allowed_exceptions': []}))


def observe_installer():
    out = []
    quiet = os.path.join(tempfile.gettempdir(), 'pre_push_empty_gitconfig')
    Path(quiet).write_text('', encoding='utf-8')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, patch.dict(
            os.environ, {'GIT_CONFIG_GLOBAL': quiet, 'GIT_CONFIG_NOSYSTEM': '1'}):
        clone, main = Path(tmp) / 'clone', Path(tmp) / 'main'
        clone.mkdir()
        new_repo(clone)
        (main / 'tools' / 'loop').mkdir(parents=True)
        (main / 'tools' / 'loop' / 'public_pre_push.py').write_text('# stand-in\n', encoding='utf-8')
        config = Path(tmp) / 'push_clone_hook.json'
        config.write_text(json.dumps({'version': 1, 'push_clone': '../clone', 'hook_sha256': None}), encoding='utf-8')
        out.append(ih.verify(config=config, main=main)[0])             # nothing pinned yet
        digest = ih.install(main=main, config=config)                  # the clone is found from the main checkout
        hook = clone / '.git' / 'hooks' / 'pre-push'
        raw = hook.read_bytes()
        out.append((len(digest), b'\r' in raw, (main.as_posix() + '/tools/loop/public_pre_push.py') in raw.decode('utf-8')))
        out.append(ih.verify(config=config, main=main)[0])             # as installed
        git(clone, 'config', 'core.hooksPath', 'elsewhere')
        out.append(ih.verify(config=config, main=main)[0])             # a hooks path: git would skip the hook
        try:
            ih.install(main=main, config=config)
            out.append('installed')
        except SystemExit:
            out.append('refused')
        git(clone, 'config', '--unset', 'core.hooksPath')
        hook.write_bytes(raw + b'echo extra\n')
        out.append(ih.verify(config=config, main=main)[0])             # edited
        hook.rename(hook.with_name('pre-push.moved'))
        out.append(ih.verify(config=config, main=main)[0])             # missing
        try:
            ih.install(clone=Path(tmp) / 'no_clone', main=main, config=config)
            out.append('installed')
        except SystemExit:
            out.append('refused')
        out.append('main_checkout' in json.loads(config.read_text(encoding='utf-8')))
    return out


def expected_installer():
    return [False, (64, False, True), True, False, 'refused', False, False, 'refused', False]


def neutralise_installer():
    return patch.object(ih, 'hooks_path_set', lambda clone: None)


PROOFS = ('rules', 'exceptions', 'spoofed_header', 'quoted_and_colon_paths', 'path_withheld', 'output', 'config',
          'installer')


def caught(fn):
    try:
        return fn()
    except BaseException as exc:  # noqa: BLE001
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
