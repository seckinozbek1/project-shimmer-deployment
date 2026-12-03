"""Fixture proof of place_nd36c3_build.py and write_nd36c3_build_start.py. A small fixture git repository holds the
branch fix/nd36-coherent with a variant, a block file and neg_advisor.py; _xfer is a temp folder; the disk rule is
injected (held, then refused).

Cases: the dry run makes and verifies the bundle and writes nothing; the placement writes nd36c3_build.py, the bundle
(verified again) and the live request (every TO_FILL filled, C1, branch, paths, P26 and digests in, no notes, no em
dash); refused: a second placement, another build digest, another request digest, a branch not at C1, a variant not
in C1, the disk floor, GIT_DIR set. Start file: CRLF only, ASCII, the ND36C3 guards (NAT3 files present, ND36C3 tree,
work and hand-back folders absent), BASH_MAX_TIMEOUT_MS, offline tokenizer reads, the request named; a second write
refused. With --real, also a dry run of the real placement against the main checkout's C1 ref (a bundle in temp,
removed; nothing in _xfer).

    py -3.12 -X utf8 test_nd36c3_place.py [--real --c1 HASH --variant V --block B]
"""
import argparse
import hashlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
P26 = 'ee' * 32
CFG = 'cc' * 32
FX_FILE = hashlib.sha256(b'fixture benchmark/baselines/fx_variant.json\n').hexdigest()
C1_FILE, C1_CFG = ('58dab6bd2cfba85c63d2381f878ecb39dd611b3e8239819e8b45488b536b8e83',
                   '4cea2c30ec58f706b80a1ffcc5b6d316da604792b86e39305e8570322651638c')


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
    for rel in ('benchmark/baselines/neg_advisor.py', 'benchmark/baselines/fx_variant.json',
                'benchmark/baselines/fx_block.json'):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(('fixture %s\n' % rel).encode('utf-8'))
    git(root, 'add', '-A')
    git(root, '-c', 'user.name=fixture', '-c', 'user.email=fixture@invalid', 'commit', '-q', '-m', 'base')
    git(root, 'checkout', '-q', '-b', 'fix/nd36-coherent')
    (root / 'benchmark' / 'baselines' / 'fx_more.txt').write_text('c1\n', encoding='utf-8')
    git(root, 'add', '-A')
    git(root, '-c', 'user.name=fixture', '-c', 'user.email=fixture@invalid', 'commit', '-q', '-m', 'c1')
    return git(root, 'rev-parse', 'HEAD')


def call(mod, argv, disk):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = mod.main(argv, disk=disk)
    return code, buf.getvalue()


HELD = (lambda foot, where: (None, 42.0))
FLOOR = (lambda foot, where: ('free 7.85 GiB under footprint %.1f + 10 GiB margin' % foot, 7.85))


def run(t, real=None):
    t = Path(t)
    out = []
    pm = load('place_nd36c3_build.py')
    c1 = repo(t / 'repo')
    xfer = t / 'xfer' / 'lead_to_S'
    xfer.mkdir(parents=True)
    scratch = t / 'scratch'
    scratch.mkdir()
    build_sha, req_sha = sha_file(HERE / 'nd36c3_build.py'), sha_file(HERE / 'REQUEST_ROLE_S_ND36C3R_BUILD.md')

    def argv(**change):
        a = {'--c1': c1, '--variant': 'benchmark/baselines/fx_variant.json',
             '--block': 'benchmark/baselines/fx_block.json', '--p26-sha256': P26,
             '--config-file-sha256': FX_FILE, '--config-sha256': CFG,
             '--expect-build-sha256': build_sha, '--expect-request-sha256': req_sha,
             '--main': str(t / 'repo'), '--xfer': str(xfer), '--scratch': str(scratch)}
        a.update(change)
        return [x for kv in a.items() for x in kv]
    code, text = call(pm, argv() + ['--dry-run'], HELD)
    out.append(('dry run: bundle made and verified, nothing in _xfer, scratch emptied',
                code == 0 and 'dry run: nothing written' in text and not list(xfer.iterdir())
                and not any(scratch.rglob('*.bundle')), text))
    code, text = call(pm, argv(), HELD)
    target = xfer / 'ND36C3R_BUILD'
    live = (target / 'REQUEST_ROLE_S_ND36C3R_BUILD.md').read_text(encoding='utf-8') if code == 0 else ''
    out.append(('placement: build, bundle and request written',
                code == 0 and sorted(p.name for p in target.iterdir()) ==
                ['REQUEST_ROLE_S_ND36C3R_BUILD.md', 'nd36c3_build.bundle', 'nd36c3_build.py']
                and sha_file(target / 'nd36c3_build.py') == build_sha, text))
    out.append(('live request: every TO_FILL filled with C1, branch, paths, P26 and digests; notes cut; no em dash',
                'TO_FILL' not in live and live.count(c1) >= 3 and '--branch fix/nd36-coherent' in live
                and '--config benchmark/baselines/fx_variant.json --block-file benchmark/baselines/fx_block.json' in live
                and P26 in live and '--expect-config-file-sha256 %s --expect-config-sha256 %s' % (FX_FILE, CFG) in live
                and build_sha in live and sha_file(target / 'nd36c3_build.bundle') in live
                and 'Notes for the lead' not in live and chr(0x2014) not in live, live[-400:]))
    heads = git(t / 'repo', 'bundle', 'list-heads', str(target / 'nd36c3_build.bundle'))
    out.append(('the placed bundle has the one C1 head', heads == '%s refs/heads/fix/nd36-coherent' % c1, heads))
    import re as _re
    cmd_lines = [x.strip() for blk in live.split('```')[1::2] for x in blk.splitlines() if x.strip()]
    bare = [l for l in cmd_lines if _re.search('(?<!")C:' + _re.escape(chr(92)), l)]
    out.append(('live request: every path of every command in double quotes; the C2 flags on the build command',
                not bare and any('--sizes 3,3,3,3,3,3,2,3,3 --smoke-items 0 --new-tokens 6144 --method reason_first '
                                 '--strategy-line on --old-config-sha256 4cea2c30' in l for l in cmd_lines), str(bare[:2])))
    c2 = ['--sizes', '3,3,3,3,3,3,3,3,2', '--smoke-items', '2']
    code, text = call(pm, argv(**{'--sizes': c2[1], '--smoke-items': '2'}) + ['--dry-run'], HELD)
    out.append(('C2 sizes and smoke item accepted in a dry run', code == 0 and 'dry run: nothing written' in text, text))
    code, text = call(pm, argv(**{'--sizes': '3,3,3'}) + ['--dry-run'], HELD)
    out.append(('sizes that do not add up to 26 refused', code == 2 and 'adds up to 26' in text, text))
    cases = [('a second placement refused', argv(), HELD, 'exists already'),
             ('another build digest refused', argv(**{'--expect-build-sha256': '0' * 64}), HELD, 'not the recorded'),
             ('another request digest refused', argv(**{'--expect-request-sha256': '0' * 64}), HELD, 'not the recorded'),
             ('a branch not at C1 refused', argv(**{'--branch': 'main'}), HELD, 'is not C1'),
             ('a variant file other than recorded refused', argv(**{'--config-file-sha256': '1' * 64}), HELD,
              'not the recorded file'),
             ('a variant not in C1 refused', argv(**{'--variant': 'benchmark/baselines/nope.json'}), HELD, 'not in C1'),
             ('the disk floor refused', argv(**{'--xfer': str(t / 'xfer2')}) + ['--dry-run'], FLOOR, 'disk floor')]
    for label, av, disk, needle in cases:
        code, text = call(pm, av, disk)
        out.append((label, code == 2 and needle in text, text))
    free, need_ = pm.disk_problem(0.8, str(t))[1], 0.8 + pm.MARGIN_GIB
    code, text = call(pm, argv(**{'--xfer': str(t / 'xfer3')}) + ['--dry-run'], pm.disk_problem)
    out.append(('the D-1298/G-1430 disk rule (footprint + 1 GiB, not the 10 GiB margin) read live: %.2f GiB free'
                % free, (code == 0) == (free >= 0.2 + pm.MARGIN_GIB) and 'D-1298/G-1430' in text
                and pm.disk_problem(free + 10, str(t))[0] is not None and need_ == 1.8, text))
    os.environ['GIT_DIR'] = str(t / 'repo' / '.git')
    try:
        code, text = call(pm, argv() + ['--dry-run'], HELD)
    finally:
        del os.environ['GIT_DIR']
    out.append(('GIT_DIR set refused', code == 2 and 'GIT_DIR' in text, text))
    sw = load('write_nd36c3_build_start.py')
    sd = t / 'starts'
    sd.mkdir()
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = sw.main(['--out-dir', str(sd)])
    raw = (sd / 'start_s_nd36c3r_build.cmd').read_bytes() if code == 0 else b''
    txt = raw.decode('ascii', 'replace')
    out.append(('start file: CRLF only, ASCII, ND36C3 guards, NAT3 files, timeout and offline lines, the request named',
                code == 0 and b'\n' not in raw.replace(b'\r\n', b'') and raw.isascii()
                and 'if exist trees\\ND36C3 (' in txt and 'if exist NEG_DEV36C3 (' in txt
                and 'if exist ..\\_xfer\\S_to_lead\\ND36C3 (' in txt and txt.count('\\NEGATT3\\NAT3_') == 5
                and 'set BASH_MAX_TIMEOUT_MS=2700000' in txt and 'set HF_HUB_OFFLINE=1' in txt
                and 'ND36C3R_BUILD\\REQUEST_ROLE_S_ND36C3R_BUILD.md completely' in txt, txt[-300:]))
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            sw.main(['--out-dir', str(sd)])
        second = False
    except FileExistsError:
        second = True
    out.append(('a second start file write refused', second, buf.getvalue()))
    if real:
        rs = t / 'real_scratch'
        rs.mkdir()
        code, text = call(pm, ['--c1', real.c1, '--variant', real.variant, '--block', real.block, '--p26-sha256', P26,
                               '--config-file-sha256', C1_FILE, '--config-sha256', C1_CFG,
                               '--expect-build-sha256', build_sha, '--expect-request-sha256', req_sha,
                               '--xfer', str(t / 'never'), '--scratch', str(rs), '--dry-run'], HELD)
        out.append(('real dry run against the main checkout\'s C1 ref (disk rule injected): bundle verified, '
                    'nothing written', code == 0 and 'dry run: nothing written' in text
                    and not any(rs.rglob('*.bundle')) and not (t / 'never').exists(), text))
        print(text.strip())
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--real', action='store_true')
    ap.add_argument('--c1', default='8b0e1adb4b9f585686afb619b92ca6efcf96e28d')
    ap.add_argument('--variant', default='benchmark/baselines/neg_advisor_prompt_att3base_coherent.json')
    ap.add_argument('--block', default='benchmark/baselines/neg_position_block_links.json')
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory(prefix='nd36c3_place_') as t:
        out = run(t, a if a.real else None)
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % str(detail)[-500:]))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
