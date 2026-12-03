"""Place role S's ND36C3R_BUILD request (LAUNCH_STEPS of 3 Dec 2026 section 5 step 5; D-1309). The successor of the
scratchpad place_nd36_build.py, parameterised by the C1 commit, its branch, the variant and block paths and the P26
digest. Rules as before: write only (nothing in _xfer is read back except the bytes just written, to hash them, and
the placed bundle, to verify it), exclusive create (the folder exist_ok=False, files 'xb'), every SHA-256 checked
before and after, the request cut at its lead notes with written and answer_by (written + 60 minutes) from the clock,
refused on TO_FILL, a placeholder, an em dash or a command with an environment-variable prefix.

Steps: (1) refuse when GIT_DIR, GIT_WORK_TREE or GIT_INDEX_FILE is set; git runs only as `git -C <main> ...`;
(2) refs/heads/<branch> must be C1, and the variant and block paths must exist at C1; (3) nd36c3_build.py and the
request draft held to the SHA-256s the lead recorded (--expect-build-sha256, --expect-request-sha256); (4) the
free-disk rule of D-1298 (footprint + 1 GiB, read at call time; G-1430: not the 10 GiB launch_floors margin); (5) the bundle made with `git bundle
create` into a new scratch folder, verified (complete history, "is okay"), its one head C1, the ref read again
after; (6) without --dry-run: <xfer>\\ND36C3R_BUILD made (no link or junction on any parent), nd36c3_build.py,
nd36c3_build.bundle and REQUEST_ROLE_S_ND36C3R_BUILD.md written with exclusive create (the request last), the placed
bundle verified again; (7) the scratch bundle removed (one file, then its empty folder). --dry-run does (1) to (5)
and (7) and writes nothing in _xfer.

    py -3.12 -X utf8 place_nd36c3_build.py --c1 C1_HASH --branch fix/nd36-coherent --variant VARIANT_PATH
        --block BLOCK_PATH --p26-sha256 HEX --config-file-sha256 58dab6bd... --config-sha256 4cea2c30...
        --expect-build-sha256 HEX --expect-request-sha256 HEX [--dry-run]
"""
import argparse
import datetime as dt
import hashlib
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
M = r'<USER_HOME>\local\shimmer-deployment'
X_BASE = os.path.join(r'<USER_HOME>\local\shimmer-roles\_xfer', 'lead' + '_to_S')
REQUEST = 'REQUEST_ROLE_S_ND36C3R_BUILD.md'
BUILD = 'nd36c3_build.py'
BUNDLE = 'nd36c3_build.bundle'
FOLDER = 'ND36C3R_BUILD'
NOTES = '## Notes for the lead'
FOOTPRINT_GIB = 0.8       # scratch + placed bundle (about 70 MB each) and role S's clone (0.41 GiB tree)
DRY_FOOTPRINT_GIB = 0.2   # the dry run's own scratch bundle only (removed at its end)
ENV_PREFIX = re.compile(r'(^|\s)(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+(?:py|python|git|certutil|claude)\b|set\s+[A-Za-z_][A-Za-z0-9_]*=|\$env:)',
                        re.IGNORECASE)
PLACEHOLDERS = ('TO_FILL', 'BOUND_COMMIT', 'D-<n>', '<YYYY', 'ROLE_S_FILL', 'C1_HASH', 'VARIANT_PATH', 'TO_FILL')


class Refused(Exception):
    pass


def refuse(cond, why):
    if not cond:
        raise Refused(why)


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def stamp(t):
    return t.strftime('%Y-%m-%d %H:%M ') + t.strftime('%z')


def commands(text):
    out, fenced = [], False
    for line in text.splitlines():
        if line.strip().startswith('```'):
            fenced = not fenced
            continue
        if fenced and line.strip():
            out.append(line.strip())
        else:
            out += re.findall(r'`([^`]+)`', line)
    return out


MARGIN_GIB = 1.0   # D-1298 rule, ordered for this placement by G-1430 (under G-0914, G-1427): footprint + 1 GiB


def disk_problem(footprint, where):
    """Free disk must be at least the footprint plus 1 GiB (D-1298 rule, G-1430: the laptop's 10 GiB-margin floor of
    launch_floors does not hold this placement); free space read at call time, for the real placement and the dry
    run alike."""
    import shutil
    free = shutil.disk_usage(where).free / 1024 ** 3
    need = footprint + MARGIN_GIB
    if free < need:
        return 'free disk %.2f GiB is under %.2f GiB (footprint %.1f + %.1f GiB, D-1298/G-1430)' % (
            free, need, footprint, MARGIN_GIB), free
    return None, free


def is_link(path):
    return os.path.islink(path) or (os.path.lexists(path) and bool(getattr(os.stat(path, follow_symlinks=False),
                                                                           'st_reparse_tag', 0)))


def no_link_on_path(path):
    p = os.path.abspath(path)
    while True:
        refuse(not (os.path.lexists(p) and is_link(p)), 'a link or junction on the path: %s' % p)
        if os.path.dirname(p) == p:
            return
        p = os.path.dirname(p)


def write_new(path, data):
    with open(path, 'xb') as f:
        f.write(data)
    with open(path, 'rb') as f:
        got = sha_bytes(f.read())
    refuse(got == sha_bytes(data), '%s written with another SHA-256' % os.path.basename(path))
    return got


class Placer:
    def __init__(self, a):
        self.a = a
        self.main = a.main
        self.ref = 'refs/heads/' + a.branch
        self.c1 = a.c1.lower()

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')}
        done = subprocess.run(['git', '-C', self.main] + list(args), capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, env=env, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        return done.returncode, (done.stdout or '') + (done.stderr or '')

    def ref_is_c1(self):
        rc, out = self.git('rev-parse', '--verify', self.ref)
        refuse(rc == 0 and out.strip() == self.c1, '%s is not C1 (%s)' % (self.ref, out.strip()[:12]))

    def paths_at_c1(self):
        for p in (self.a.variant, self.a.block, 'benchmark/baselines/neg_advisor.py'):
            rc, _ = self.git('cat-file', '-e', '%s:%s' % (self.c1, p.replace('\\', '/')))
            refuse(rc == 0, '%s is not in C1' % p)
        env = {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')}
        blob = subprocess.run(['git', '-C', self.main, 'cat-file', 'blob', '%s:%s' % (self.c1, self.a.variant.replace('\\', '/'))],
                              capture_output=True, stdin=subprocess.DEVNULL, env=env,
                              creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout
        refuse(sha_bytes(blob) == self.a.config_file_sha256.lower(),
               'the variant at C1 is not the recorded file (%s)' % sha_bytes(blob)[:12])

    def verify_bundle(self, path):
        rc, out = self.git('bundle', 'verify', path)
        refuse(rc == 0 and 'is okay' in out and 'complete history' in out,
               'git bundle verify did not end okay with a complete history: %s' % out.strip().splitlines()[-1:])
        rc, heads = self.git('bundle', 'list-heads', path)
        lines = [l for l in heads.splitlines() if l.strip()]
        refuse(rc == 0 and lines == ['%s %s' % (self.c1, self.ref)], 'the bundle heads are not the one C1 ref: %r' % lines)

    def live_request(self, build_sha, bundle_sha, bundle_bytes, now):
        with open(os.path.join(HERE, REQUEST), 'rb') as f:
            raw = f.read()
        refuse(sha_bytes(raw) == self.a.expect_request_sha256.lower(),
               'the request draft is not the recorded one (%s)' % sha_bytes(raw)[:12])
        text = raw.decode('utf-8')
        k = text.find(NOTES)
        refuse(k > 0, 'no "%s" section to cut at' % NOTES)
        text = text[:k].rstrip() + '\n'
        refuse(len(re.findall(r'(?m)^written: .*$', text)) == 1 and len(re.findall(r'(?m)^answer_by: .*$', text)) == 1,
               'not exactly one written and one answer_by line')
        text = re.sub(r'(?m)^written: .*$', 'written: ' + stamp(now), text)
        text = re.sub(r'(?m)^answer_by: .*$', 'answer_by: ' + stamp(now + dt.timedelta(minutes=60)), text)
        fills = {'TO_FILL_C1': self.c1, 'TO_FILL_BRANCH': self.a.branch, 'TO_FILL_VARIANT': self.a.variant,
                 'TO_FILL_BLOCK': self.a.block, 'TO_FILL_P26_SHA256': self.a.p26_sha256.lower(),
                 'TO_FILL_CONFIG_FILE_SHA256': self.a.config_file_sha256.lower(),
                 'TO_FILL_CONFIG_SHA256': self.a.config_sha256.lower(),
                 'TO_FILL_SIZES': self.a.sizes, 'TO_FILL_SMOKE_ITEMS': str(self.a.smoke_items),
                 'TO_FILL_NEW_TOKENS': str(self.a.new_tokens), 'TO_FILL_METHOD': self.a.method,
                 'TO_FILL_STRATEGY': self.a.strategy_line, 'TO_FILL_OLD_CONFIG': self.a.old_config_sha256.lower(),
                 'TO_FILL_BUILD_SHA256': build_sha, 'TO_FILL_BUNDLE_SHA256': bundle_sha,
                 'TO_FILL_BUNDLE_BYTES': '{:,}'.format(bundle_bytes)}
        for key in sorted(fills, key=len, reverse=True):
            refuse(key in text, '%s is not in the request' % key)
            text = text.replace(key, fills[key])
        for p in PLACEHOLDERS:
            refuse(p not in text, 'the live request holds %s' % p)
        hit = [l for l in commands(text) if ENV_PREFIX.search(l)]
        refuse(not hit, 'a command of the live request has an environment-variable prefix: %r' % (hit[0][:80] if hit else ''))
        refuse('\u2014' not in text, 'the live request holds an em dash')
        return text.encode('utf-8')

    def run(self, disk=disk_problem):
        a = self.a
        bad = [k for k in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE') if os.environ.get(k)]
        refuse(not bad, 'git environment variables are set: %s' % ', '.join(bad))
        for name, v, n in (('--c1', a.c1, 40), ('--p26-sha256', a.p26_sha256, 64),
                           ('--config-file-sha256', a.config_file_sha256, 64), ('--config-sha256', a.config_sha256, 64),
                           ('--expect-build-sha256', a.expect_build_sha256, 64),
                           ('--expect-request-sha256', a.expect_request_sha256, 64),
                           ('--old-config-sha256', a.old_config_sha256, 64)):
            refuse(re.fullmatch(r'[0-9a-fA-F]{%d}' % n, v) is not None, '%s takes %d hex characters' % (name, n))
        self.ref_is_c1()
        self.paths_at_c1()
        with open(os.path.join(HERE, BUILD), 'rb') as f:
            build = f.read()
        refuse(sha_bytes(build) == a.expect_build_sha256.lower(), '%s is not the recorded one (%s)' % (BUILD, sha_bytes(build)[:12]))
        print('%s %s (%d bytes, as recorded)' % (BUILD, sha_bytes(build), len(build)))
        refuse(re.fullmatch(r'[1-3](,[1-3])*', a.sizes) and sum(map(int, a.sizes.split(','))) == 26,
               '--sizes is a comma list of 1 to 3 that adds up to 26')
        self.live_request(sha_bytes(build), '0' * 64, 0, dt.datetime.now().astimezone())   # every text check first
        print('request draft %s (as recorded)' % a.expect_request_sha256.lower())
        target = os.path.join(a.xfer, FOLDER)
        if not a.dry_run:
            no_link_on_path(a.xfer)
            refuse(os.path.isdir(a.xfer), 'lead_to_S is not there')
            refuse(not os.path.lexists(target), 'lead_to_S\\%s exists already (nothing is overwritten)' % FOLDER)
        foot = DRY_FOOTPRINT_GIB if a.dry_run else FOOTPRINT_GIB
        problem, free = disk(foot, self.main)
        refuse(problem is None, 'disk floor: %s' % problem)
        print('disk: %.2f GiB free, footprint %.1f GiB + %.1f GiB held (D-1298/G-1430)' % (free, foot, MARGIN_GIB))
        now = dt.datetime.now().astimezone()
        scratch = os.path.join(a.scratch, 'nd36c3_bundle_%s' % now.strftime('%Y%m%dT%H%M%S'))
        os.makedirs(scratch, exist_ok=False)
        tmp = os.path.join(scratch, BUNDLE)
        try:
            rc, out = self.git('bundle', 'create', tmp, self.ref)
            refuse(rc == 0 and os.path.isfile(tmp), 'git bundle create failed: %s' % out.strip().splitlines()[-1:])
            self.ref_is_c1()
            self.verify_bundle(tmp)
            with open(tmp, 'rb') as f:
                data = f.read()
            b_sha = sha_bytes(data)
            print('bundle %s (%d bytes; verify okay, complete history, one head %s %s)' % (b_sha, len(data), self.c1, self.ref))
            text = self.live_request(sha_bytes(build), b_sha, len(data), dt.datetime.now().astimezone())
            print('live request %s (%d bytes)' % (sha_bytes(text), len(text)))
            if a.dry_run:
                print('dry run: nothing written in _xfer')
                return 0
            no_link_on_path(a.xfer)
            refuse(not os.path.lexists(target), 'lead_to_S\\%s exists already (nothing is overwritten)' % FOLDER)
            os.makedirs(target, exist_ok=False)
            no_link_on_path(target)
            got = write_new(os.path.join(target, BUILD), build)
            refuse(got == a.expect_build_sha256.lower(), '%s placed off its digest' % BUILD)
            print('placed %s\\%s %s' % (FOLDER, BUILD, got))
            placed = os.path.join(target, BUNDLE)
            refuse(write_new(placed, data) == b_sha, 'the bundle placed off its digest')
            self.verify_bundle(placed)
            print('placed %s\\%s %s (verified again)' % (FOLDER, BUNDLE, b_sha))
            print('placed %s\\%s %s' % (FOLDER, REQUEST, write_new(os.path.join(target, REQUEST), text)))
            return 0
        finally:
            if os.path.isfile(tmp) and not is_link(tmp):
                os.remove(tmp)
            if os.path.isdir(scratch) and not is_link(scratch) and not os.listdir(scratch):
                os.rmdir(scratch)


def parse(argv=None):
    ap = argparse.ArgumentParser()
    for n in ('c1', 'variant', 'block', 'p26-sha256', 'config-file-sha256', 'config-sha256', 'expect-build-sha256',
              'expect-request-sha256'):
        ap.add_argument('--' + n, required=True)
    ap.add_argument('--branch', default='fix/nd36-coherent')
    ap.add_argument('--sizes', default='3,3,3,3,3,3,2,3,3', help='from nd36c3_plan.py (its `sizes`)')
    ap.add_argument('--smoke-items', type=int, default=0, help='rule 32 smoke light item s01: its prompts (C2: 2)')
    ap.add_argument('--new-tokens', type=int, default=6144)
    ap.add_argument('--method', default='reason_first')
    ap.add_argument('--strategy-line', choices=('on', 'off'), default='on')
    ap.add_argument('--old-config-sha256', default='4cea2c30ec58f706b80a1ffcc5b6d316da604792b86e39305e8570322651638c',
                    help='the C1 config digest the C2 variant must differ from (default: C1\'s)')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--main', default=M)
    ap.add_argument('--xfer', default=X_BASE)
    ap.add_argument('--scratch', default=tempfile.gettempdir())
    return ap.parse_args(argv)


def main(argv=None, disk=disk_problem):
    try:
        return Placer(parse(argv)).run(disk)
    except Refused as r:
        print('REFUSED: %s' % r)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
