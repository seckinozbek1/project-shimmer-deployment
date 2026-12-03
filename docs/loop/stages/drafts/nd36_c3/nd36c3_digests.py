"""The two digests the C2 placement and specs need, read from a commit without touching any working copy: the variant
config's file SHA-256 (from git's blob) and its config digest (neg_advisor._sha of the canonical form after load_config,
the number the builder and the prompts carry). The commit's benchmark/baselines, scripts, tools and config are
extracted to a new temporary folder (git archive, read only) and the commit's own neg_advisor reads the variant.

    py -3.12 -X utf8 nd36c3_digests.py --commit C2_FULL_HASH --config benchmark/baselines/VARIANT.json [--main M]

Prints `config_file_sha256 HEX`, `config_sha256 HEX` and the allowance of system_advice; exit 0, or 2 refused.
"""
import argparse
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
PARTS = ('benchmark/baselines', 'scripts', 'tools', 'config')


def git(main, *args):
    env = {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')}
    done = subprocess.run(['git', '-C', str(main)] + list(args), capture_output=True, env=env, stdin=subprocess.DEVNULL,
                          creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if done.returncode:
        raise SystemExit('refused: git %s failed: %s' % (args[0], done.stderr.decode('utf-8', 'replace').strip()[-160:]))
    return done.stdout


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--commit', required=True)
    ap.add_argument('--config', required=True)
    ap.add_argument('--main', default=str(MAIN))
    a = ap.parse_args(argv)
    if not re.fullmatch(r'[0-9a-f]{40}', a.commit):
        print('refused: --commit takes the full 40-character hash')
        return 2
    blob = git(a.main, 'cat-file', 'blob', '%s:%s' % (a.commit, a.config.replace('\\', '/')))
    with tempfile.TemporaryDirectory(prefix='nd36c3_digests_') as t:
        data = git(a.main, 'archive', '--format=tar', a.commit, *PARTS)
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            for m in tar.getmembers():
                if not (m.isfile() or m.isdir()) or m.name.startswith('/') or '..' in m.name.split('/'):
                    print('refused: unsafe archive member')
                    return 2
            tar.extractall(t)
        sys.dont_write_bytecode = True
        sys.path[:0] = [str(Path(t) / 'benchmark' / 'baselines'), str(Path(t) / 'scripts'), str(Path(t) / 'tools')]
        os.environ.setdefault('KMP_DUPLICATE_LIB_OK', 'TRUE')
        import neg_advisor as na
        cfg = Path(t) / a.config
        loaded = na.load_config(cfg)
        digest = na._sha(na._canonical(loaded))
        allowance = na.advice_allowance(loaded, 'system_advice')
    print('config_file_sha256 %s' % hashlib.sha256(blob).hexdigest())
    print('config_sha256 %s' % digest)
    print('system_advice_allowance %s' % allowance)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
