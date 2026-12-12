"""Install and verify the push clone's pre-push hook (G-20261212-1300 item 8).

    py -3.12 -X utf8 tools/loop/install_push_clone_hook.py install [--clone DIR] [--main DIR] [--config FILE]
    py -3.12 -X utf8 tools/loop/install_push_clone_hook.py verify  [--clone DIR] [--config FILE]

install writes <clone>/.git/hooks/pre-push (LF, a one-line sh script that runs tools/loop/public_pre_push.py of the
main checkout and passes git's arguments and stdin on) and records the hook file's SHA-256 in
config/push_clone_hook.json. verify exits 0 only when the installed hook's SHA-256 equals the pinned one and
core.hooksPath is set nowhere git reads for the clone (a hooks path elsewhere would make git skip .git/hooks); a
missing hook, a missing pin, a different file or a hooks path exits 1 with one line. install refuses under a hooks
path too. The pin covers only the wrapper file: public_pre_push.py and config/public_pre_push.json are read from the
main checkout at push time and are not pinned by it. The clone path in the config is relative to the main checkout
(for example ../shimmer-push-clone) and resolved at run time. Nothing is fetched or pushed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE.parents[1] / 'config' / 'push_clone_hook.json'
SCRIPT = 'tools/loop/public_pre_push.py'


def main_checkout():
    sys.path.insert(0, str(HERE))
    import mechanism_common as mc
    return mc.MAIN


def hook_text(main):
    return '#!/bin/sh\nexec py -3.12 -X utf8 "%s/%s" "$@"\n' % (Path(main).as_posix(), SCRIPT)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load(config=None):
    path = Path(config or CONFIG)
    try:
        body = json.loads(path.read_text(encoding='utf-8'))
        assert isinstance(body, dict) and isinstance(body.get('push_clone'), str) and body['push_clone']
    except (OSError, ValueError, AssertionError):
        raise SystemExit('install_push_clone_hook: %s unreadable or without push_clone' % path.name)
    return path, body


def clone_dir(value, main=None):
    """The clone folder: an absolute value as it is, a relative one from the main checkout, resolved at run time."""
    path = Path(value)
    return path if path.is_absolute() else (Path(main) if main else main_checkout()) / path


def hooks_path_set(clone):
    """The core.hooksPath value git reads for the clone (any level), or None; an unreadable answer counts as set."""
    try:
        done = subprocess.run(['git', '-C', str(clone), 'config', '--get', 'core.hooksPath'], capture_output=True,
                              text=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except OSError:
        return '(git not run)'
    if done.returncode == 0:
        return done.stdout.strip() or '(empty)'
    return None if done.returncode == 1 else '(unreadable)'


def hook_path(clone):
    return Path(clone) / '.git' / 'hooks' / 'pre-push'


def install(clone=None, main=None, config=None):
    """Write the hook and pin it; returns its SHA-256. Refuses when the clone has no .git/hooks folder."""
    path, body = load(config)
    main = Path(main) if main else main_checkout()
    clone = Path(clone) if clone else clone_dir(body['push_clone'], main)
    hook = hook_path(clone)
    if not hook.parent.is_dir():
        raise SystemExit('install_push_clone_hook: %s is not a git clone with a hooks folder' % hook.parent)
    if hooks_path_set(clone):
        raise SystemExit('install_push_clone_hook: core.hooksPath is set for the clone, so git would skip its hooks folder')
    if not (main / SCRIPT).is_file():
        raise SystemExit('install_push_clone_hook: %s not found in the main checkout' % SCRIPT)
    data = hook_text(main).encode('utf-8')
    hook.write_bytes(data)
    try:
        os.chmod(hook, 0o755)
    except OSError:
        pass
    body.pop('main_checkout', None)
    body['hook_sha256'] = sha256(data)
    path.write_text(json.dumps(body, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    return body['hook_sha256']


def verify(clone=None, config=None, main=None):
    """(ok, one-line reason). Ok only when the installed hook's SHA-256 equals the pinned one."""
    path, body = load(config)
    pinned = body.get('hook_sha256')
    if not isinstance(pinned, str) or len(pinned) != 64:
        return False, 'no pinned hook hash in %s (not installed yet)' % path.name
    clone = Path(clone) if clone else clone_dir(body['push_clone'], main)
    hooks = hooks_path_set(clone)
    if hooks:
        return False, 'core.hooksPath is set for the clone (%s), so git does not run the installed hook' % hooks
    hook = hook_path(clone)
    try:
        found = sha256(hook.read_bytes())
    except OSError:
        return False, 'the pre-push hook is missing (%s)' % hook
    if found != pinned:
        return False, 'the installed pre-push hook differs from the pinned one (%s... against %s...)' % (found[:12], pinned[:12])
    return True, 'the pre-push hook matches the pinned hash (%s...)' % pinned[:12]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('action', choices=('install', 'verify'))
    ap.add_argument('--clone')
    ap.add_argument('--main')
    ap.add_argument('--config')
    args = ap.parse_args(argv)
    if args.action == 'install':
        print('install_push_clone_hook: installed, pinned %s...' % install(args.clone, args.main, args.config)[:12])
        return 0
    ok, reason = verify(args.clone, args.config)
    print('install_push_clone_hook: %s: %s' % ('ok' if ok else 'FAILED', reason))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
