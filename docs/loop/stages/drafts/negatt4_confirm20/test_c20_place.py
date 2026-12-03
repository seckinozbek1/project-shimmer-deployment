"""Fixture proof of place_c20_build.py and write_c20_build_start.py. A small fixture git repository holds the branch
fix/nd36-coherent2 with a variant and neg_advisor.py; _xfer is a temp folder; the disk rule is injected (held, then
refused).

Cases: the dry run makes and verifies the bundle and writes nothing; the placement writes c20_build.py, the bundle
(verified again) and the live request (every TO_FILL filled: C2, branch, variant, sizes, smoke, ids path and digest,
digests; notes cut; no em dash; every path of every command in double quotes); refused: a second placement, another
build digest, another request digest, a branch not at C2, a variant file other than recorded, a variant not in C2,
sizes that do not add up to 20, the disk floor, GIT_DIR set. Start file: CRLF only, ASCII, the C20 guards (val40 set and
ids file present, C20 tree, build20 and hand-back folders absent), BASH_MAX_TIMEOUT_MS, offline tokenizer reads, the
request named; a second write refused. With --real, a dry run of the real placement against the main checkout's C2 ref
(a bundle in temp, removed; nothing in _xfer).

    py -3.12 -X utf8 test_c20_place.py [--real]
"""
import argparse
import hashlib
import importlib.util
import io
import os
import re
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
CFG = 'cc' * 32
IDS = 'dd' * 32
FX_FILE = hashlib.sha256(b'fixture benchmark/baselines/fx_variant.json\n').hexdigest()
C2 = 'ce57a0e1d8b229113a25f340c08db8f779a8d90a'
C2_VARIANT = 'benchmark/baselines/neg_advisor_prompt_att3base_coherent2.json'
C2_FILE = '9802a7ef731707172b41e4d43fb708c9787f67913f444f8e1b924d8047db8b9b'
C2_CFG = '7aafa9e8c8a4cb38017b2be2d47fd8285bc65be22029acaf43d41fa21607e980'
SIZES = '2,2,3,2,2,3,3,3'


def load(name):
    spec = importlib.util.spec_from_file_location(name[:-3] + '_fx', HERE / name)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(cwd, *args):
    env = {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')}
    return subprocess.run(['git', '-c', 'core.autocrlf=false', '-C', str(cwd)] + list(args), capture_output=True,
                          text=True, env=env, stdin=subprocess.DEVNULL, check=True).stdout.strip()


def repo(root):
    root.mkdir(parents=True)
    git(root, 'init', '-q', '-b', 'main')
    for rel in ('benchmark/baselines/neg_advisor.py', 'benchmark/baselines/fx_variant.json'):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(('fixture %s\n' % rel).encode('utf-8'))
    git(root, 'add', '-A')
    git(root, '-c', 'user.name=fixture', '-c', 'user.email=fixture@invalid', 'commit', '-q', '-m', 'base')
    git(root, 'checkout', '-q', '-b', 'fix/nd36-coherent2')
    (root / 'benchmark' / 'baselines' / 'fx_more.txt').write_text('c2\n', encoding='utf-8')
    git(root, 'add', '-A')
    git(root, '-c', 'user.name=fixture', '-c', 'user.email=fixture@invalid', 'commit', '-q', '-m', 'c2')
    return git(root, 'rev-parse', 'HEAD')


def call(mod, argv, disk):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = mod.main(argv, disk=disk)
    return code, buf.getvalue()


HELD = (lambda foot, where: (None, 42.0))
FLOOR = (lambda foot, where: ('free 0.85 GiB under footprint %.1f + 1 GiB' % foot, 0.85))


def run(t, real=False):
    t = Path(t)
    out = []
    pm = load('place_c20_build.py')
    c2 = repo(t / 'repo')
    xfer = t / 'xfer' / 'lead_to_S'
    xfer.mkdir(parents=True)
    scratch = t / 'scratch'
    scratch.mkdir()
    build_sha, req_sha = sha_file(HERE / 'c20_build.py'), sha_file(HERE / 'REQUEST_ROLE_S_C20_BUILD.md')

    def argv(**change):
        a = {'--c2': c2, '--variant': 'benchmark/baselines/fx_variant.json', '--config-file-sha256': FX_FILE,
             '--config-sha256': CFG, '--sizes': SIZES, '--smoke-items': '1', '--ids-file-sha256': IDS,
             '--expect-build-sha256': build_sha, '--expect-request-sha256': req_sha,
             '--main': str(t / 'repo'), '--xfer': str(xfer), '--scratch': str(scratch)}
        a.update(change)
        return [x for kv in a.items() for x in kv]
    code, text = call(pm, argv() + ['--dry-run'], HELD)
    out.append(('dry run: bundle made and verified, nothing in _xfer, scratch emptied',
                code == 0 and 'dry run: nothing written' in text and not list(xfer.iterdir())
                and not any(scratch.rglob('*.bundle')), text))
    code, text = call(pm, argv(), HELD)
    target = xfer / 'C20_BUILD'
    live = (target / 'REQUEST_ROLE_S_C20_BUILD.md').read_text(encoding='utf-8') if code == 0 else ''
    out.append(('placement: build, bundle and request written',
                code == 0 and sorted(p.name for p in target.iterdir()) ==
                ['REQUEST_ROLE_S_C20_BUILD.md', 'c20_build.bundle', 'c20_build.py']
                and sha_file(target / 'c20_build.py') == build_sha, text))
    cmd_lines = [x.strip() for blk in live.split('```')[1::2] for x in blk.splitlines() if x.strip()]
    bare = [l for l in cmd_lines if re.search(r'[A-Za-z]:\\', re.sub(r'"[^"]*"', '""', l))]
    out.append(('live request: every TO_FILL filled; notes cut; no em dash; every command path in double quotes',
                'TO_FILL' not in live and live.count(c2) >= 3 and '--branch fix/nd36-coherent2' in live
                and '--sizes %s --smoke-items 1 --method reason_first --new-tokens 6144' % SIZES in live
                and '--ids "<USER_HOME>\\local\\shimmer-roles\\S\\negatt4_confirm\\CONFIRM20_IDS.txt" '
                    '--expect-ids-file-sha256 %s' % IDS in live
                and '--expect-config-file-sha256 %s --expect-config-sha256 %s' % (FX_FILE, CFG) in live
                and build_sha in live and sha_file(target / 'c20_build.bundle') in live
                and 'Notes for the lead' not in live and chr(0x2014) not in live and not bare, str(bare[:2]) + live[-300:]))
    heads = git(t / 'repo', 'bundle', 'list-heads', str(target / 'c20_build.bundle'))
    out.append(('the placed bundle has the one C2 head', heads == '%s refs/heads/fix/nd36-coherent2' % c2, heads))
    cases = [('a second placement refused', argv(), HELD, 'exists already'),
             ('another build digest refused', argv(**{'--expect-build-sha256': '0' * 64}), HELD, 'not the recorded'),
             ('another request digest refused', argv(**{'--expect-request-sha256': '0' * 64}), HELD, 'not the recorded'),
             ('a branch not at C2 refused', argv(**{'--branch': 'main'}), HELD, 'is not C2'),
             ('a variant file other than recorded refused', argv(**{'--config-file-sha256': '1' * 64}), HELD,
              'not the recorded file'),
             ('a variant not in C2 refused', argv(**{'--variant': 'benchmark/baselines/nope.json'}), HELD, 'not in C2'),
             ('sizes that do not add up to 20 refused', argv(**{'--sizes': '3,3,3'}) + ['--dry-run'], HELD, 'adds up to 20'),
             ('the disk floor refused', argv(**{'--xfer': str(t / 'xfer2')}) + ['--dry-run'], FLOOR, 'disk floor')]
    for label, av, disk, needle in cases:
        code, text = call(pm, av, disk)
        out.append((label, code == 2 and needle in text, text))
    os.environ['GIT_DIR'] = str(t / 'repo' / '.git')
    try:
        code, text = call(pm, argv() + ['--dry-run'], HELD)
    finally:
        del os.environ['GIT_DIR']
    out.append(('GIT_DIR set refused', code == 2 and 'GIT_DIR' in text, text))
    sw = load('write_c20_build_start.py')
    sd = t / 'starts'
    sd.mkdir()
    with redirect_stdout(io.StringIO()):
        code = sw.main(['--out-dir', str(sd)])
    raw = (sd / 'start_s_c20_build.cmd').read_bytes() if code == 0 else b''
    txt = raw.decode('ascii', 'replace')
    out.append(('start file: CRLF only, ASCII, C20 guards, val40 and ids present, timeout and offline lines, request named',
                code == 0 and b'\n' not in raw.replace(b'\r\n', b'') and raw.isascii()
                and 'if exist trees\\C20 (' in txt and 'if exist negatt4_confirm\\build20 (' in txt
                and 'if exist ..\\_xfer\\S_to_lead\\C20 (' in txt and 'if not exist NEG_ATT4\\build\\sets\\val40 (' in txt
                and 'if not exist negatt4_confirm\\CONFIRM20_IDS.txt (' in txt
                and 'set BASH_MAX_TIMEOUT_MS=2700000' in txt and 'set HF_HUB_OFFLINE=1' in txt
                and 'C20_BUILD\\REQUEST_ROLE_S_C20_BUILD.md completely' in txt, txt[-300:]))
    try:
        with redirect_stdout(io.StringIO()):
            sw.main(['--out-dir', str(sd)])
        second = False
    except FileExistsError:
        second = True
    out.append(('a second start file write refused', second, ''))
    if real:
        rs = t / 'real_scratch'
        rs.mkdir()
        code, text = call(pm, ['--c2', C2, '--variant', C2_VARIANT, '--config-file-sha256', C2_FILE,
                               '--config-sha256', C2_CFG, '--sizes', SIZES, '--ids-file-sha256',
                               'e751d7684a42a050ffdebac71fa8f4c3b663ebe202a69448f3c0900e71e36529',
                               '--expect-build-sha256', build_sha, '--expect-request-sha256', req_sha,
                               '--xfer', str(t / 'never'), '--scratch', str(rs), '--dry-run'], HELD)
        out.append(('real dry run against the main checkout\'s C2 ref (disk rule injected): bundle verified, nothing '
                    'written', code == 0 and 'dry run: nothing written' in text and not any(rs.rglob('*.bundle'))
                    and not (t / 'never').exists(), text))
        print(text.strip())
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--real', action='store_true')
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory(prefix='c20_place_', ignore_cleanup_errors=True) as t:
        out = run(t, a.real)
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % str(detail)[-500:]))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
