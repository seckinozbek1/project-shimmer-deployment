"""Executed proofs of the causal leakage route (D-1162 item 4, D-1166), on invented fixtures only, no network, no
model, no provider: the leakage-digest kind of tools/loop/suite_launch.py (leakage_checks, its pin), the job's pure
pieces (tools/loop/leakage_job.py: read_spec, extract_inputs, judge_rows, parts_needed, and since D-1224 the
resumable form: open_partial, Steps, chunks) and role B's sealed check
(tools/loop/causal_b_check.py: read_seal, unpack, commands). Each proof: the good case passes, the bad case is
refused; then the guard is neutralised and the bad case must get through (caught), then restored.

Run: py -3.12 -X utf8 tools/loop/leakage_job_checks.py
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import tarfile
import tempfile
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import causal_b_check as B  # noqa: E402
import leakage_job as J  # noqa: E402
import suite_launch as S  # noqa: E402

H = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731


def make_tar(path, members):
    with tarfile.open(path, 'w:gz') as tar:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))


def refused(fn, *args, kinds=(J.JobRefusal, B.CheckRefusal, S.SuiteRefusal)):
    try:
        fn(*args)
    except kinds:
        return True
    return False


# ---- fixtures ------------------------------------------------------------------------------------------------

def spec_fixture():
    members = {'train/a.json': H(b'a'), 'sessions/s.json': H(b's'), 'reports/r1.txt': H(b'r')}
    return dict(job='causal-leak-test', inputs_sha256='0' * 64, members=members,
                mixes_a=[['train_a', 'train/a.json'], ['judge_s', 'judge/s.jsonl']],
                mixes_b=[['reports', 'reports/r1.txt']],
                judge_sources=[['sessions/s.json', 'top', 'judge/s.jsonl']], part_size=10000, roleb=False, reuse=None,
                stop_after_seconds=6000)


def case_spec(tmp):
    good = spec_fixture()
    p = tmp / 'spec.json'
    p.write_text(json.dumps(good), encoding='utf-8')
    ok = not refused(J.read_spec, p)
    bad = dict(good, mixes_a=good['mixes_a'] + [['ghost', 'train/missing.json']])
    p.write_text(json.dumps(bad), encoding='utf-8')
    bad1 = refused(J.read_spec, p)
    reuse = dict(job='causal-leak-test', a_sha256='1' * 64, b_sha256='2' * 64)
    p.write_text(json.dumps(dict(good, mixes_a=[], mixes_b=[], judge_sources=[], roleb=True, reuse=reuse)), encoding='utf-8')
    ok = ok and not refused(J.read_spec, p)
    p.write_text(json.dumps(dict(good, roleb=True, reuse=reuse)), encoding='utf-8')
    bad2 = refused(J.read_spec, p)
    p.write_text(json.dumps(dict(good, stop_after_seconds=7200)), encoding='utf-8')   # past the 120-minute cap
    return ok, bad1 and bad2 and refused(J.read_spec, p)


def case_partial(tmp):
    """D-1224: a new partial folder is made with its state; the same job and spec resume it; a folder of another
    spec, or one with no state file (the 13:16 launch's), is refused."""
    first = J.open_partial(tmp / 'p.partial', 'causal-leak-test', 'a' * 64)
    again = J.open_partial(tmp / 'p.partial', 'causal-leak-test', 'a' * 64)
    (tmp / 'old.partial').mkdir()
    other = refused(J.open_partial, tmp / 'p.partial', 'causal-leak-test', 'b' * 64)
    stateless = refused(J.open_partial, tmp / 'old.partial', 'causal-leak-test', 'a' * 64)
    return (first, again) == ('new', 'resumed'), other and stateless


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def case_steps(tmp):
    """D-1224: a marked step is skipped on resume; a step starts only while 1.5 times the longest step still fits
    the stop time, else the job stops partial; each step saves the report."""
    clock, ran, saved = Clock(), [], []

    def work(name, seconds):
        def fn():
            ran.append(name)
            clock.now += seconds
        return fn

    steps = J.Steps(0.0, 1000, [], save=lambda: saved.append(1), clock=clock)
    steps.run(tmp, 's1', 'step 1', work('s1', 300))
    steps.run(tmp, 's2', 'step 2', work('s2', 200))
    stopped = refused(steps.run, tmp, 's3', 'step 3', work('s3', 100), kinds=(J.PartialStop,))  # 500 + 450 fits, ran
    late = refused(steps.run, tmp, 's4', 'step 4', work('s4', 100), kinds=(J.PartialStop,))     # 600 + 450 does not
    resumed = J.Steps(0.0, 1000, [], clock=Clock())
    for name in ('s1', 's2', 's3'):
        resumed.run(tmp, name, name, work(name + ' again', 1))
    good = ran == ['s1', 's2', 's3'] and not stopped and len(saved) == 3 and resumed.skipped == 3
    return good, late and 's4' not in ran


def case_digest_resume(tmp):
    """D-1224: digest A's steps with a stand-in tool: the first launch stops partial at its stop time, the second
    skips every marked step and finishes; together they run each step exactly once, in the one-launch order."""
    clock, ran = Clock(), []

    def fake_tool(python, args, cwd, env, label, timings):
        ran.append(label)
        clock.now += 100
        if args[0] == '-c':
            return json.dumps(dict(embed_model='m', embed_device='gpu', gpu_idle_reading='idle', limit_tokens=1024))
        work = Path(args[3])
        if args[1] == 'index':
            (work / 'index.json').write_text(json.dumps([{'rows': 9, 'nonempty': 9}, {'rows': 3, 'nonempty': 3}]), encoding='utf-8')
        elif args[1] == 'embed':
            (work / ('ve_%04d.json' % int(args[4]))).write_text(json.dumps(dict(gpu_reading='idle')), encoding='utf-8')
        elif args[1] == 'merge':
            Path(args[4]).write_bytes(b'digest')
        return '{}'

    saved = J.run_tool
    J.run_tool = fake_tool
    try:
        mixes = [['a', 'a.json'], ['b', 'b.json']]
        out = tmp / 'A.json.gz'
        first = J.Steps(0.0, 600, [], clock=clock)
        stopped = refused(J.digest, 'py', tmp, tmp, tmp / 'work', mixes, out, True, 5, {}, [], 'digest A', first,
                          kinds=(J.PartialStop,))
        one = list(ran)
        clock.now = 0.0
        second = J.Steps(0.0, 6000, [], clock=clock)
        value = J.digest('py', tmp, tmp, tmp / 'work', mixes, out, True, 5, {}, [], 'digest A', second)
    finally:
        J.run_tool = saved
    order = ['digest A index', 'digest A exact 1 of 1', 'digest A shingles 1 of 1', 'digest A embed 1 of 3',
             'digest A embed 2 of 3', 'digest A embed 3 of 3', 'digest A model record', 'digest A merge']
    good = ran == order and value['nonempty'] == 12 and value['embedding']['part_size'] == 5 and second.skipped == len(one)
    return good, stopped and 0 < len(one) < len(order)


def case_chunks(_tmp):
    return J.chunks(33) == [','.join(map(str, range(16))), ','.join(map(str, range(16, 32))), '32'], J.chunks(0) == []


def case_extract(tmp):
    members = {'train/a.json': b'{"rows": [{"t": "one two"}]}', 'reports/r1.txt': b'report'}
    expected = {k: H(v) for k, v in members.items()}
    archive = tmp / 'in.tar.gz'
    make_tar(archive, members)
    ok = not refused(J.extract_inputs, archive, tmp / 'x1', expected)
    tampered = dict(expected, **{'reports/r1.txt': H(b'other')})
    return ok, refused(J.extract_inputs, archive, tmp / 'x2', tampered)


def case_extra_member(tmp):
    members = {'a.txt': b'a', 'b.txt': b'b'}
    archive = tmp / 'extra.tar.gz'
    make_tar(archive, members)
    return (not refused(J.extract_inputs, archive, tmp / 'e1', {k: H(v) for k, v in members.items()}),
            refused(J.extract_inputs, archive, tmp / 'e2', {'a.txt': H(b'a')}))


def case_judge(_tmp):
    session = {'rows': [{'user': 'u1', 'answer': 'x'}], 'held_out': [{'user': 'u2'}],
               'question_passes': [{'user': 'question text'}]}
    top = J.judge_rows(session, None)
    recipes = {'recipes': [session, {'rows': [{'user': 'v1'}], 'held_out': []}]}
    ok = [r['user'] for r in top] == ['u1', 'u2'] and [r['user'] for r in J.judge_rows(recipes, 1)] == ['v1']
    return ok, all(r['user'] != 'question text' for r in top)


def case_parts(_tmp):
    idx = [{'nonempty': 15000}, {'nonempty': 5001}]
    return J.parts_needed(idx, 10000) == 3, J.parts_needed([], 10000) == 0


def seal_fixture(tmp, members, checks, b_mixes=()):
    archive = tmp / 'roleb_sealed.tar.gz'
    make_tar(archive, members)
    seal = dict(schema=B.SCHEMA, archive_sha256=B.sha_file(archive), members={k: H(v) for k, v in members.items()},
                b_mixes=[list(m) for m in b_mixes], checks=checks)
    path = tmp / 'roleb_seal.json'
    path.write_text(json.dumps(seal), encoding='utf-8')
    return archive, path, seal


def case_seal(tmp):
    members = {'cladder.json': b'[]', 'c2c.csv': b'input,label\n', 'fresh.json': b'[]'}
    checks = [{'set': 'cladder', 'input': 'cladder.json'}, {'set': 'corr2cause', 'input': 'c2c.csv'}]
    archive, path, seal = seal_fixture(tmp, members, checks, [('fresh', 'fresh.json')])
    ok = not refused(B.read_seal, path)
    cmds = B.commands(seal, 'A.json.gz', 'B.json.gz', 'b_sets_digest.json.gz')
    embed_ok = (cmds[0][1][0] == 'leakage-digest' and '--embed' in cmds[0][1]
                and all(('--embed' in c[1]) == (not c[0].endswith('reports')) for c in cmds[1:]) and len(cmds) == 7)
    bad = dict(seal, checks=[{'set': 'tabfact', 'input': 'cladder.json'}])
    path.write_text(json.dumps(bad), encoding='utf-8')
    return ok and embed_ok, refused(B.read_seal, path)


def case_unpack(tmp):
    members = {'cladder.json': b'[1]'}
    archive = tmp / 'u.tar.gz'
    make_tar(archive, members)
    ok = not refused(B.unpack, archive, tmp / 'u1', {'cladder.json': H(b'[1]')})
    return ok, refused(B.unpack, archive, tmp / 'u2', {'cladder.json': H(b'[2]')})


def leakage_source(tmp, job_bytes, roleb=False, extra=None):
    source = tmp / ('src_%d' % len(list(tmp.iterdir())))
    source.mkdir()
    lock = b'torch==0 --hash=sha256:00\n'
    pin = dict(image=dict(id='img-1', region=S.REGION), install_lock_sha256=H(lock))
    inputs = b'inputs'
    files = {'install.lock': lock, 'lead_inputs.tar.gz': inputs, 'leakage_job.py': job_bytes,
             'pin.json': json.dumps(pin).encode('utf-8'),
             'job_spec.json': json.dumps(dict(roleb=roleb, inputs_sha256=H(inputs))).encode('utf-8')}
    if roleb:
        files.update({'roleb_seal.json': b'{}', 'roleb_sealed.tar.gz': b'sealed'})
    files.update(extra or {})
    for name, data in files.items():
        (source / name).write_bytes(data)
    manifest = dict(commit='a' * 40, files={n: H(d) for n, d in files.items()}, commands=S.LEAKAGE_SET)
    return manifest, source


def fake_runner(commit_job_bytes, missing=()):
    def run(argv, **_kw):
        if argv[3] == 'show':
            return SimpleNamespace(returncode=0, stdout=commit_job_bytes, stderr=b'')
        if argv[3] == 'cat-file':
            path = argv[5].split(':', 1)[1]
            return SimpleNamespace(returncode=1 if path in missing else 0, stdout='', stderr='')
        return SimpleNamespace(returncode=0, stdout='', stderr='')
    return run


def case_kind(tmp):
    job = b'print("job")\n'
    manifest, source = leakage_source(tmp, job)
    ok = not refused(S.leakage_checks, manifest, source, tmp, fake_runner(job))
    m2, s2 = leakage_source(tmp, b'print("altered")\n')
    altered = refused(S.leakage_checks, m2, s2, tmp, fake_runner(job))
    m3, s3 = leakage_source(tmp, job, extra={'notes.txt': b'x'})
    extra = refused(S.leakage_checks, m3, s3, tmp, fake_runner(job))
    m4, s4 = leakage_source(tmp, job, roleb=True)
    (s4 / 'roleb_seal.json').unlink()
    del m4['files']['roleb_seal.json']
    half = refused(S.leakage_checks, m4, s4, tmp, fake_runner(job))
    m5, s5 = leakage_source(tmp, job)
    missing = refused(S.leakage_checks, m5, s5, tmp, fake_runner(job, missing=('tools/loop/causal_b_check.py',)))
    m6, s6 = leakage_source(tmp, job, roleb=True)
    with_b = not refused(S.leakage_checks, m6, s6, tmp, fake_runner(job))
    return ok and with_b, altered and extra and half and missing


def case_pins(_tmp):
    return S.pinned() and S.leakage_pinned(), S.leakage_digest_value(filesystem='another') != S.LEAKAGE_SHA256


CASES = [('job spec', case_spec), ('inputs archive hashes', case_extract), ('inputs member set', case_extra_member),
         ('judge rows', case_judge), ('embedding parts', case_parts), ('role B seal and commands', case_seal),
         ('role B unpack', case_unpack), ('leakage kind rules', case_kind), ('pins', case_pins),
         ('partial folder state', case_partial), ('step markers and stop rule', case_steps), ('mix chunks', case_chunks),
         ('digest resumes across launches', case_digest_resume)]


def run_all():
    results = []
    with tempfile.TemporaryDirectory() as root:
        for name, fn in CASES:
            tmp = Path(root) / name.replace(' ', '_')
            tmp.mkdir()
            good, bad = fn(tmp)
            results.append((name, bool(good), bool(bad)))
    return results


NEUTRALISE = [
    ('job spec', J, 'read_spec', lambda path: json.loads(Path(path).read_text(encoding='utf-8'))),
    ('inputs archive hashes', J, 'extract_inputs', lambda a, d, m: 0),
    ('role B unpack', B, 'unpack', lambda a, d, m: None),
    ('leakage kind rules', S, 'leakage_checks', lambda m, s, main, runner=None: (None, False)),
    ('partial folder state', J, 'open_partial', lambda partial, job, sha: 'resumed'),
    ('step markers and stop rule', J.Steps, 'fits', lambda self: True),
]


def main():
    first = run_all()
    failed = [n for n, g, b in first if not (g and b)]
    if failed:
        print('FAIL', ', '.join(failed))
        return 1
    for name, module, attr, stub in NEUTRALISE:
        saved = getattr(module, attr)
        setattr(module, attr, stub)
        try:
            caught = [n for n, g, b in run_all() if n == name and not (g and b)]
        finally:
            setattr(module, attr, saved)
        if not caught:
            print('FAIL neutralised %s was not caught' % name)
            return 1
    again = [n for n, g, b in run_all() if not (g and b)]
    if again:
        print('FAIL after restore:', ', '.join(again))
        return 1
    print('PASS %d proofs (%s); %d guards neutralised, each caught, then restored' % (
        len(first), ', '.join(n for n, _g, _b in first), len(NEUTRALISE)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
