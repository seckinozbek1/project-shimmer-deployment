"""Place role B's CLadder with background request (STEPS.md step 1; D-1339). In the style of
docs/loop/stages/drafts/nd36_c2/place_nd36c2_build.py: write only (nothing in _xfer is read back except the bytes just
written, to hash them, and the placed bundle, to verify it), exclusive create (the folder exist_ok=False, files 'xb'),
every SHA-256 checked before and after, the request's written and answer_by (written + 75 minutes) from the clock,
refused on a placeholder left, an em dash or a command with an environment-variable prefix.

Steps: (1) refuse when GIT_DIR, GIT_WORK_TREE or GIT_INDEX_FILE is set; git runs only as `git -C <repo> ...`;
(2) the code commit must exist and descend from the prerequisite c5c18f93; at the commit, background.py, adapter.py
and causal_b_check.py must have the recorded SHA-256 values; (3) the request draft held to --expect-request-sha256;
(4) the free-disk rule of D-1298 (footprint + 1 GiB, read at call time); (5) refs/heads/xfer/cladder-bg-<8> made at
the commit when absent (refused when it names another commit); the bundle made with `git bundle create <ref>
^<prerequisite>` into a new scratch folder, verified ("is okay"; it requires the prerequisite, and every commit it
requires is in the prerequisite's history, which role B's store holds; one head);
(6) without --dry-run: <xfer>\\cladder_background made (no link or junction on any parent), the bundle,
B_INPUTS.json and REQUEST_ROLE_B_CLADDER_BACKGROUND.md written with exclusive create (the request last), the placed
bundle verified again; (7) the scratch bundle removed (one file, then its empty folder). --dry-run does (1) to (5) and
(7) and writes nothing in _xfer (the xfer ref, when made, stays: it is the bundle's name for the commit).

    py -3.12 -X utf8 place_cladder_bg.py --commit FULL_COMMIT --expect-request-sha256 HEX [--dry-run]
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
M = r'<USER_HOME>\local\shimmer-deployment'
X_BASE = os.path.join(r'<USER_HOME>\local\shimmer-roles\_xfer', 'lead' + '_to_B')
FOLDER = 'cladder_background'
REQUEST = 'REQUEST_ROLE_B_CLADDER_BACKGROUND.md'
BUNDLE = 'shimmer_cladder_bg.bundle'
INPUTS = 'B_INPUTS.json'
NOTES = '## Notes for the lead'
PREREQ = 'c5c18f936e8bdec04f050bb3211b55574a324f8b'
PINS = {'benchmark/adapters/cladder/background.py': '16c9f69f90a4ea679a3d05ffe46f9bdd4bf9716f7a253552dc9dffa154763151',
        'benchmark/adapters/cladder/adapter.py': '31b4e91f8aa9a8ec76f006a28a008453ca7c2c78e26ee8f251c90f635d31802d',
        'tools/loop/causal_b_check.py': '0609249b6410c3f25ccf14b55365a65bc750fb272a22cfc7f769fac50f6528d2'}
FIXED = {'bundle_prerequisite': PREREQ,
         'background_py_sha256': PINS['benchmark/adapters/cladder/background.py'],
         'cladder_adapter_sha256': PINS['benchmark/adapters/cladder/adapter.py'],
         'causal_b_check_sha256': PINS['tools/loop/causal_b_check.py'],
         'leakage_digest_training_sha256': '546092a1bb0bf39d804b9eb8ff6c816319f817fa2b415ba33fb1f82518544ef1',
         'leakage_digest_findver_sha256': '040bc4c39c7c2e61ffb43ec841c8c9cbd7a26e62dd1b8653ff1e612a7fae0ccc',
         'max_context': 32768, 'output_allowance': 2048, 'token_counter': 'benchmark/dryrun/token_counter.py'}
MARGIN_GIB = 1.0          # D-1298 rule: footprint + 1 GiB
FOOTPRINT_GIB = 0.8       # scratch + placed bundle and role B's worktree of the commit
DRY_FOOTPRINT_GIB = 0.2   # the dry run's own scratch bundle only (removed at its end)
ENV_PREFIX = re.compile(r'(^|\s)(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+(?:py|python|git|certutil|claude)\b|set\s+[A-Za-z_][A-Za-z0-9_]*=|\$env:)',
                        re.IGNORECASE)
PLACEHOLDERS = ('TO_FILL', 'filled at placement', 'set from the clock', '<bundle_ref>', '<first 8 of code_commit>')
DRAFT_CELLS = {
    'code_commit': "| `code_commit` | (filled at placement: the lead helper's commit holding `background.py`) |",
    'bundle': '| `bundle` | `shimmer_cladder_bg.bundle` in this folder, its byte size and SHA-256 (filled at placement) |',
    'bundle_ref': '| `bundle_ref` | `refs/heads/xfer/cladder-bg-<first 8 of code_commit>` |'}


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
        if line.startswith('    ') and line.strip():
            out.append(line.strip())
        out += re.findall(r'`([^`]+)`', line)
    return out


def disk_problem(footprint, where):
    free = shutil.disk_usage(where).free / 1024 ** 3
    need = footprint + MARGIN_GIB
    if free < need:
        return 'free disk %.2f GiB is under %.2f GiB (footprint %.1f + %.1f GiB, D-1298)' % (free, need, footprint, MARGIN_GIB), free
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
        self.repo = a.main
        self.commit = a.commit.lower()
        self.ref = 'refs/heads/xfer/cladder-bg-' + self.commit[:8]

    def git(self, *args, raw=False):
        env = {k: v for k, v in os.environ.items() if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE')}
        done = subprocess.run(['git', '-C', self.repo] + list(args), capture_output=True, text=not raw,
                              stdin=subprocess.DEVNULL, env=env, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if raw:
            return done.returncode, done.stdout
        return done.returncode, (done.stdout or '') + (done.stderr or '')

    def check_commit(self):
        rc, out = self.git('rev-parse', '--verify', self.commit + '^{commit}')
        refuse(rc == 0 and out.strip() == self.commit, 'the commit is not in the repository')
        rc, _ = self.git('merge-base', '--is-ancestor', PREREQ, self.commit)
        refuse(rc == 0, 'the prerequisite %s is not an ancestor of the commit' % PREREQ[:8])
        for path, want in PINS.items():
            rc, blob = self.git('cat-file', 'blob', '%s:%s' % (self.commit, path), raw=True)
            refuse(rc == 0 and sha_bytes(blob) == want, '%s at the commit is not the recorded file' % path)

    def make_ref(self):
        rc, out = self.git('rev-parse', '--verify', '--quiet', self.ref)
        if rc == 0:
            refuse(out.strip() == self.commit, '%s exists and names another commit' % self.ref)
            return
        rc, out = self.git('update-ref', self.ref, self.commit, '0' * 40)
        refuse(rc == 0, 'could not make %s: %s' % (self.ref, out.strip()[-200:]))

    def verify_bundle(self, path):
        rc, out = self.git('bundle', 'verify', path)
        refuse(rc == 0 and 'is okay' in out, 'git bundle verify did not end okay: %s' % out.strip().splitlines()[-1:])
        needs = re.findall(r'(?m)^([0-9a-f]{40})\b', out.split('requires', 1)[1]) if 'requires' in out else []
        refuse(PREREQ in needs, 'the bundle does not require %s: %r' % (PREREQ[:8], needs))
        for need in needs:   # role B's store holds c5c18f93 and its whole history, so every need must be in it
            rc, _ = self.git('merge-base', '--is-ancestor', need, PREREQ)
            refuse(rc == 0, 'the bundle requires %s, which is not in the history of %s' % (need[:8], PREREQ[:8]))
        self.needs = needs
        rc, heads = self.git('bundle', 'list-heads', path)
        lines = [l for l in heads.splitlines() if l.strip()]
        refuse(rc == 0 and lines == ['%s %s' % (self.commit, self.ref)], 'the bundle heads are not the one ref: %r' % lines)

    def inputs(self, b_sha, b_bytes):
        data = dict(FIXED, code_commit=self.commit, bundle_ref=self.ref,
                    bundle={'name': BUNDLE, 'bytes': b_bytes, 'sha256': b_sha})
        return (json.dumps(data, indent=1, sort_keys=True) + '\n').encode('utf-8')

    def live_request(self, b_sha, b_bytes, now):
        with open(os.path.join(HERE, REQUEST), 'rb') as f:
            raw = f.read().replace(b'\r\n', b'\n')       # the committed (LF) bytes, whatever the checkout wrote
        refuse(sha_bytes(raw) == self.a.expect_request_sha256.lower(),
               'the request draft is not the recorded one (%s)' % sha_bytes(raw)[:12])
        text = raw.decode('utf-8')
        k = text.find(NOTES)
        if k > 0:
            text = text[:k].rstrip() + '\n'
        refuse(len(re.findall(r'(?m)^written: .*$', text)) == 1 and len(re.findall(r'(?m)^answer_by: .*$', text)) == 1,
               'not exactly one written and one answer_by line')
        text = re.sub(r'(?m)^written: .*$', 'written: ' + stamp(now), text)
        text = re.sub(r'(?m)^answer_by: .*$', 'answer_by: ' + stamp(now + dt.timedelta(minutes=75)), text)
        fills = {'code_commit': "| `code_commit` | `%s` |" % self.commit,
                 'bundle': '| `bundle` | `shimmer_cladder_bg.bundle` in this folder, %s bytes, SHA-256 `%s` |' % (
                     '{:,}'.format(b_bytes), b_sha),
                 'bundle_ref': '| `bundle_ref` | `%s` |' % self.ref}
        for key, old in DRAFT_CELLS.items():
            refuse(text.count(old) == 1, 'the draft cell for %s is not there once' % key)
            text = text.replace(old, fills[key])
        refuse('"<bundle_ref>:' in text, 'the fetch command is not in the draft')
        text = text.replace('<bundle_ref>', self.ref)
        for p in PLACEHOLDERS:
            refuse(p not in text, 'the live request holds %s' % p)
        hit = [l for l in commands(text) if ENV_PREFIX.search(l)]
        refuse(not hit, 'a command of the live request has an environment-variable prefix: %r' % (hit[0][:80] if hit else ''))
        refuse('\u2014' not in text and '\u2013' not in text, 'the live request holds an em or en dash')
        return text.encode('utf-8')

    def run(self, disk=disk_problem):
        a = self.a
        bad = [k for k in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE') if os.environ.get(k)]
        refuse(not bad, 'git environment variables are set: %s' % ', '.join(bad))
        for name, v, n in (('--commit', a.commit, 40), ('--expect-request-sha256', a.expect_request_sha256, 64)):
            refuse(re.fullmatch(r'[0-9a-fA-F]{%d}' % n, v) is not None, '%s takes %d hex characters' % (name, n))
        self.check_commit()
        print('commit %s: descends from %s; background.py, adapter.py, causal_b_check.py as recorded' % (self.commit, PREREQ[:8]))
        self.live_request('0' * 64, 0, dt.datetime.now().astimezone())     # every text check first
        print('request draft %s (as recorded)' % a.expect_request_sha256.lower())
        target = os.path.join(a.xfer, FOLDER)
        if not a.dry_run:
            no_link_on_path(a.xfer)
            refuse(os.path.isdir(a.xfer), 'lead_to_B is not there')
            refuse(not os.path.lexists(target), 'lead_to_B\\%s exists already (nothing is overwritten)' % FOLDER)
        foot = DRY_FOOTPRINT_GIB if a.dry_run else FOOTPRINT_GIB
        problem, free = disk(foot, self.repo)
        refuse(problem is None, 'disk floor: %s' % problem)
        print('disk: %.2f GiB free, footprint %.1f GiB + %.1f GiB held (D-1298)' % (free, foot, MARGIN_GIB))
        self.make_ref()
        now = dt.datetime.now().astimezone()
        scratch = os.path.join(a.scratch, 'cladder_bg_bundle_%s' % now.strftime('%Y%m%dT%H%M%S'))
        os.makedirs(scratch, exist_ok=False)
        tmp = os.path.join(scratch, BUNDLE)
        try:
            rc, out = self.git('bundle', 'create', tmp, self.ref, '^' + PREREQ)
            refuse(rc == 0 and os.path.isfile(tmp), 'git bundle create failed: %s' % out.strip().splitlines()[-1:])
            self.verify_bundle(tmp)
            with open(tmp, 'rb') as f:
                data = f.read()
            b_sha = sha_bytes(data)
            print('bundle %s (%d bytes; verify okay, requires %s, all in the history of %s; one head %s %s)' % (
                b_sha, len(data), ', '.join(n[:8] for n in self.needs), PREREQ[:8], self.commit, self.ref))
            inputs = self.inputs(b_sha, len(data))
            text = self.live_request(b_sha, len(data), dt.datetime.now().astimezone())
            print('B_INPUTS.json %s (%d bytes)' % (sha_bytes(inputs), len(inputs)))
            print('live request %s (%d bytes)' % (sha_bytes(text), len(text)))
            if a.dry_run:
                print('dry run: nothing written in _xfer')
                return 0
            no_link_on_path(a.xfer)
            refuse(not os.path.lexists(target), 'lead_to_B\\%s exists already (nothing is overwritten)' % FOLDER)
            os.makedirs(target, exist_ok=False)
            no_link_on_path(target)
            placed = os.path.join(target, BUNDLE)
            refuse(write_new(placed, data) == b_sha, 'the bundle placed off its digest')
            self.verify_bundle(placed)
            print('placed %s\\%s %s (verified again)' % (FOLDER, BUNDLE, b_sha))
            print('placed %s\\%s %s' % (FOLDER, INPUTS, write_new(os.path.join(target, INPUTS), inputs)))
            print('placed %s\\%s %s' % (FOLDER, REQUEST, write_new(os.path.join(target, REQUEST), text)))
            return 0
        finally:
            if os.path.isfile(tmp) and not is_link(tmp):
                os.remove(tmp)
            if os.path.isdir(scratch) and not is_link(scratch) and not os.listdir(scratch):
                os.rmdir(scratch)


def parse(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--commit', required=True)
    ap.add_argument('--expect-request-sha256', required=True)
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--main', default=M, help='the repository git runs in (any worktree of it)')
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
