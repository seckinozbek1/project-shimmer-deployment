#!/usr/bin/env python3
"""On the pod: the English guide (docs/GUIDE_EN.md) followed to the letter on a machine with nothing of Shimmer on it,
with one worked case and measured times (issues #155 and #211).

    python3 -u tools/runpod_jobs/pod_install.py

Every command the guide gives for Linux is run as written. Where that fails, or the guide does not say how, it is
recorded as a FINDING, and only then is the nearest thing that works tried, so that the rest of the guide can still be
tested; such a step is marked literal false. Nothing in the copy is changed but
the files jobs.json names as a fix that is not public yet. One SHIMMER_ITEM line per step of STEPS,
always all of them; summary.txt is the result in plain words, steps.json all of it. Exit 0 when the test came to its
end, whatever it showed. The console's access token never leaves this process: the kept log has it blanked out.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import threading
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_common as common  # noqa: E402

CARRIED = Path(__file__).resolve().parents[2]      # the package, laid out as the repository
INSIDE = ('python', 'venv', 'install', 'packages', 'startup', 'no_model', 'console')     # clean_install_check.py's
STEPS = {'machine': 'prepare the machine (not a step of the guide)',
         'copy': 'get a copy of the repository',
         'fix': 'lay the fixes that are not public yet over the copy (not a step of the guide)',
         'venv': 'make the environment',
         'packages': 'install the packages',
         'check': 'the guide\'s own check of an install',
         **{'check_' + x: 'the check\'s part: ' + x for x in INSIDE},
         'preflight': 'see what is missing for local models',
         'models': 'fetch the model files',
         'console': 'start the console and choose Local',
         'review': 'one worked case, reviewed with the models',
         'results': 'the result files the guide names',
         'readme': 'the review desk started as the README says',
         'unchanged': 'the copy\'s own files are as they were'}
FROM_THE_START = [
    ('missing', 'Install', 'The guide says "You need Python 3.12 and a copy of this repository" but not where the copy '
                           'comes from or that git is needed.'),
    ('unclear', 'Install', 'The guide\'s check is given in its Windows form only (py -3.12, a backslash path); whether '
                           'the Linux line above it covers this command too is not said.'),
    ('missing', 'Three ways in', 'The guide says the configured model files are needed but not which they are, how large, '
                                 'or how to get them.')]
NOT_HERE = ['every Windows step: start_shimmer.bat, the starter window, Copy access token, Stop Shimmer, py -3.12',
            'clicking through the pages in a browser: the pages and the submit form are called directly',
            'the demo (open_demo.bat), the Cloud choice with provider models, and the rented-machine mode of the console',
            'a Sensitive run (refused as shipped), a negotiation of several rounds, macOS, an 8 GB card',
            'whether a person finds the guide easy to follow']
TOKEN = re.compile('[0-9a-f]{64}')
CASE = 'benchmark/dev_cases/draft_resolution_revision/ordinary'
NAMED = ('reviewed_document.md', 'document_summary.md', 'review_findings.md', 'tracked_changes.docx', 'review_data.json')


class Report:
    def __init__(self):
        self.steps = {}
        self.findings = [dict(kind=k, where=w, what=t, seen='by reading') for k, w, t in FROM_THE_START]

    def step(self, name, status, seconds=None, literal=True, note='', **more):
        self.steps[name] = dict(step=name, status=status, seconds=seconds, literal=literal, note=note, **more)
        common.item(**self.steps[name])

    def found(self, kind, where, what):
        self.findings.append(dict(kind=kind, where=where, what=what, seen='on the machine'))

    def finish(self):
        """Every step has a line, also the ones that were never come to."""
        for name in STEPS:
            if name not in self.steps:
                self.step(name, 'NOT_RUN', note='an earlier step failed or the time ran out')

    def good(self):
        """The guide got a reader from nothing to the result of one worked case."""
        return all(s['status'] == 'PASS' for s in self.steps.values())


def verdict(report):
    if not report.good():
        return 'NOT PASSED'
    return 'PASSED' if all(s['literal'] for s in report.steps.values()) else 'PASSED, but not by the guide\'s words alone'


def words(report, facts):
    lines = ['The clean install by the English guide: %s.' % verdict(report),
             'Machine: %s, %s processors, %s.' % (facts.get('card') or 'no graphics card seen', facts.get('cpus'),
                                                  facts.get('python')), '']
    for name, say in STEPS.items():
        s = report.steps[name]
        lines.append('%-8s %s%s%s%s' % (s['status'], say, '' if s['seconds'] is None else ' (%s)' % clock(s['seconds']),
                                        '' if s['literal'] else ' [not as the guide says]',
                                        ': ' + s['note'] if s['note'] else ''))
    lines += ['', 'Where the guide is wrong, unclear or silent (%d), recorded and not changed:' % len(report.findings)]
    lines += ['  %s, %s (%s): %s' % (f['kind'], f['where'], f['seen'], f['what']) for f in report.findings]
    return '\n'.join(lines + ['', 'Not tested this way:'] + ['  ' + x for x in NOT_HERE]) + '\n'


def clock(seconds):
    return '%d min %02d s' % divmod(round(seconds), 60) if seconds >= 60 else '%d s' % round(seconds)


# ---- the launcher's questions ------------------------------------------------------------------------------

class Talk:
    """Runs a program and answers its questions as they appear. answers: {end of the question: answer}."""

    def __init__(self, argv, cwd, env, answers, user=common.USER, popen=subprocess.Popen):
        self.answers, self.asked, self.heard, self.at = answers, [], b'', 0
        self.child = popen([str(a) for a in argv], cwd=str(cwd), env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, start_new_session=True, **common.as_user(user))
        threading.Thread(target=self.listen, daemon=True).start()

    def listen(self):
        while True:
            got = os.read(self.child.stdout.fileno(), 65536)
            if not got:
                return
            self.heard += got
            self.reply()

    def reply(self):
        """Each question is answered once: what was read before an answer is never looked at again."""
        new = self.heard[self.at:].decode('utf-8', 'replace').rstrip(' ')
        for question, answer in self.answers.items():
            if new.endswith(question):
                self.at = len(self.heard)
                self.asked.append(question)
                try:
                    self.child.stdin.write(answer.encode())
                    self.child.stdin.flush()
                except OSError:
                    pass
                return

    def token(self):
        hit = TOKEN.search(self.heard.decode('utf-8', 'replace'))
        return hit.group(0) if hit else None

    def log(self):
        return blank(self.heard.decode('utf-8', 'replace'))


def blank(text):
    return TOKEN.sub('(token)', text)


LAUNCHER = {'Enter for Local]:': '\n', 'anyway? [y/N]:': 'y\n', '[1-5, Q]:': '3\n', 'now? [Y/n]:': '\n'}


# ---- the console ------------------------------------------------------------------------------------------

def call(path, token=None, body=None, kind=None, port=8000, timeout=60):
    """(status, bytes); status None when nothing answered."""
    req = urllib.request.Request('http://127.0.0.1:%d%s' % (port, path), data=body)
    if token:
        req.add_header('Authorization', 'Bearer ' + token)
    if kind:
        req.add_header('Content-Type', kind)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()
    except OSError:
        return None, b''


def form(fields, files):
    """A multipart form, as a browser sends it: (body, content type)."""
    mark, out = uuid.uuid4().hex, []
    for name, value in fields.items():
        out.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (mark, name, value)).encode())
    for name, data in files.items():
        out += [('--%s\r\nContent-Disposition: form-data; name="files"; filename="%s"\r\nContent-Type: application/octet-'
                 'stream\r\n\r\n' % (mark, name)).encode(), data, b'\r\n']
    return b''.join(out) + ('--%s--\r\n' % mark).encode(), 'multipart/form-data; boundary=' + mark


def worked_case(tree):
    """What the guide's Submit page sends for the repository's own example: fields and files."""
    case = Path(tree) / CASE
    targets = json.loads((case / '_review_targets.json').read_text(encoding='utf-8'))
    files = {p.name: p.read_bytes() for d in ('context', 'conventions') for p in sorted((case / d).iterdir())}
    return dict(task='review', sensitive='false', intake_mode='standalone', confirmed='true', input_language='auto',
                output_language='en', review_targets=json.dumps(targets['targets']),
                prior_files=json.dumps(targets['prior'])), files


def wait_for(good, seconds, every=2):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if good():
            return True
        time.sleep(every)
    return False


def review(tree, token, seconds, ask=call, pause=10):
    """(status, seconds, note, run id): the worked case from submit to its end, or cancelled when its time is up."""
    body, kind = form(*worked_case(tree))
    began = time.monotonic()
    status, raw = ask('/submit', token, body, kind)
    if status != 202:
        return 'FAIL', None, 'the console refused the case (%s): %s' % (status, raw[:300].decode('utf-8', 'replace')), None
    run_id, state = json.loads(raw)['run_id'], {}
    while time.monotonic() - began < seconds:
        status, raw = ask('/runs/' + run_id, token)
        state = json.loads(raw) if status == 200 else state
        if ended(state):
            break
        time.sleep(pause)
    took = round(time.monotonic() - began, 1)
    if state.get('state') == 'stopped':
        return 'PASS' if state.get('outcome') == 'succeeded' else 'FAIL', took, 'ended: %s' % state.get('outcome'), run_id
    ask('/runs/%s/cancel' % run_id, token, b'')
    return 'FAIL', took, 'it waits for a person\'s approval' if state.get('state') == 'awaiting_approval' else \
        'not finished in the time there was; cancelled', run_id


def ended(state):
    return state.get('state') not in (None, 'queued', 'running')


# ---- the steps --------------------------------------------------------------------------------------------

def main():
    cfg, out, report = common.config(), Path(os.environ['SHIMMER_OUT']), Report()
    job, watch, held = cfg['jobs']['install'], common.Watch(), {}
    watch.start()
    facts = common.machine()
    try:
        follow(cfg, job, out, report, watch, held)
    except Exception as exc:  # noqa: BLE001 - what was found so far is still reported
        report.found('unclear', 'this test', 'the test itself broke off: %s: %s' % (type(exc).__name__, str(exc)[:200]))
        held['broken'] = True
    finally:
        if held.get('talk'):
            common.stop(held['talk'].child)
            (out / 'launcher.log').write_text(held['talk'].log(), encoding='utf-8')
    report.finish()
    common.save(out / 'steps.json', dict(machine=facts, steps=report.steps, findings=report.findings, not_tested=NOT_HERE,
                                         commit=job['commit'], verdict=verdict(report)))
    text = words(report, facts)
    (out / 'summary.txt').write_text(text, encoding='utf-8')
    print(text, flush=True)
    return 1 if held.get('broken') else 0


def follow(cfg, job, out, report, watch, held):
    home, env = common.HOME, common.plain_env()
    tree, fresh, result = home / 'shimmer', home / 'fresh', home / 'check.json'
    code, took = common.prepare_machine(out, 300)
    report.step('machine', 'PASS' if code == 0 else 'FAIL', took)
    if code != 0:
        return
    ok, took = common.clone(cfg['repository'], job['ref'], job['commit'], tree, out / 'copy.log', 600)
    report.step('copy', 'PASS' if ok else 'FAIL', took, literal=False, note='git clone; the guide gives no command')
    if not ok:
        return
    ok, note = lay_fix(job.get('fix', {}), tree)
    report.step('fix', 'PASS' if ok else 'FAIL', literal=not job.get('fix'), note=note)
    if not ok:
        return
    # python3.12 -m venv .venv; .venv/bin/python -m pip install -r requirements.txt
    code, took = common.run(['python3.12', '-m', 'venv', '.venv'], out / 'venv.log', 180, cwd=tree)
    report.step('venv', 'PASS' if code == 0 else 'FAIL', took)
    py = tree / '.venv/bin/python'
    code, took = common.run([py, '-m', 'pip', 'install', '-r', 'requirements.txt'], out / 'packages.log', 1200, cwd=tree)
    common.run(['du', '-sm', tree / '.venv'], out / 'packages_size.txt', 120)
    size = common.tail(out / 'packages_size.txt').split()
    report.step('packages', 'PASS' if code == 0 else 'FAIL', took,
                note='%s MB on the disk' % size[0] if code == 0 and size else '')
    if code != 0:
        return
    # The check, "from a fresh copy": as written, then in the form that can run here.
    common.clone(str(tree), job['ref'], job['commit'], fresh, out / 'fresh.log', 300)
    code, _ = common.run(['py', '-3.12', 'tools/clean_install_check.py', '--venv', '..\\shimmer_check_env'],
                         out / 'check_as_written.log', 60, cwd=fresh)
    if code != 0:
        report.found('wrong', 'Install', 'The check\'s command does not run on Linux as written: there is no "py".')
    code, took = common.run(['python3.12', 'tools/clean_install_check.py', '--venv', '../shimmer_check_env', '--report',
                             result], out / 'check.log', 1200, cwd=fresh)
    report.step('check', 'PASS' if code == 0 else 'FAIL', took, literal=False, note='run with python3.12 and a forward slash')
    try:
        for row in json.loads(result.read_text(encoding='utf-8'))['steps']:
            report.step('check_' + row['step'], row['status'], row.get('seconds'), note=row['detail'][:200])
    except (OSError, ValueError, KeyError):
        pass
    # python scripts/preflight.py --check-startup --backend-profile local
    flight = ['scripts/preflight.py', '--check-startup', '--backend-profile', 'local']
    common.run(['python', *flight], out / 'preflight_as_written.log', 180, cwd=tree)
    if 'missing or broken' in common.tail(out / 'preflight_as_written.log', 20000):
        report.found('wrong', 'Three ways in', 'The command begins with plain "python", which is not the environment the '
                     'guide just made: it says the packages are missing although they are installed.')
    code, took = common.run([py, *flight], out / 'preflight.log', 180, cwd=tree)
    report.step('preflight', 'PASS' if 'model' in common.tail(out / 'preflight.log', 20000) else 'FAIL', took, literal=False,
                note='run with .venv/bin/python; a missing model is what it should report')
    models(out, report, tree, py)
    console(out, report, tree, env, held)
    if report.steps['console']['status'] == report.steps['models']['status'] == 'PASS':
        work(out, report, tree, held, watch)
    readme(out, report, tree, py, env, held)
    common.run(['git', 'status', '--porcelain'], out / 'changed.txt', 60, cwd=tree)
    ours = {'M ' + name for name in job.get('fix', {})}
    changed = '\n'.join(x for x in common.tail(out / 'changed.txt').splitlines() if x.strip() not in ours)
    report.step('unchanged', 'FAIL' if changed else 'PASS', note=changed[:200])


def lay_fix(fix, tree, source=CARRIED):
    """The package's own copy of each file over the public one, only where that one has the SHA-256 the fix was made on."""
    for name, public in fix.items():
        if hashlib.sha256((tree / name).read_bytes()).hexdigest() != public:
            return False, name + ' is not the file the fix was made on; nothing was run'
    for name in fix:
        (tree / name).write_bytes((source / name).read_bytes())   # in place, so its owner stays
    return True, ', '.join(fix)


def models(out, report, tree, py):
    wanted = common.config()['models']
    code, took = common.fetch_models(py, wanted, out / 'models.log', min(900, common.seconds_left()))
    report.step('models', 'PASS' if code == 0 else 'FAIL', took, literal=False, note=', '.join(wanted))


def console(out, report, tree, env, held):
    """./shimmer.sh, Enter for Local, option 3."""
    began = time.monotonic()
    code, _ = common.run(['sh', '-c', 'test -x ./shimmer.sh'], out / 'launcher_mode.log', 30, cwd=tree)
    literal = code == 0
    if not literal:
        report.found('wrong', 'Start the console', '"./shimmer.sh" cannot be run as written: the file in the repository is '
                                                   'not marked as a program. "bash shimmer.sh" was used instead.')
    held['talk'] = talk = Talk(['./shimmer.sh'] if literal else ['bash', 'shimmer.sh'], tree, env, LAUNCHER)
    up = wait_for(lambda: talk.child.poll() is not None or call('/health')[0] == 200, 600)
    took = round(time.monotonic() - began, 1)
    if 'anyway? [y/N]:' in talk.asked:
        report.found('missing', 'Start the console', 'The launcher stopped to say its readiness check had found problems and '
                                                     'asked whether to go on; the guide does not mention this question.')
    held['token'] = token = talk.token()
    page = call('/console?view=desk')[0]
    good = up and talk.child.poll() is None and page == 200 and token and call('/runs', token)[0] == 200
    report.step('console', 'PASS' if good else 'FAIL', took, literal=literal, note='' if good else 'the page gave %s' % page)


def work(out, report, tree, held, watch):
    watch.peak = {}
    status, took, note, run_id = review(tree, held['token'], common.seconds_left() - 240)
    report.step('review', status, took, note='%s; most card memory %s MiB, most RAM %s MB' % (
        note, watch.peak.get('card_mib'), watch.peak.get('ram_bytes', 0) // 10 ** 6))
    folder = tree / 'output/runs' / str(run_id)
    if run_id and folder.is_dir():
        with tarfile.open(str(out / 'review.tar.gz'), 'w:gz') as tar:
            tar.add(str(folder), arcname=run_id)
        have = {p.name for p in folder.rglob('*') if p.is_file()}
        lacking = [n for n in ('_run_summary.md', *NAMED) if n not in have]
        if status == 'PASS' and lacking:
            report.found('wrong', 'Run a review', 'The run ended without: ' + ', '.join(lacking))
        report.step('results', 'FAIL' if lacking else 'PASS', note='missing: ' + ', '.join(lacking) if lacking else '')


def readme(out, report, tree, py, env, held):
    """python scripts/server.py with SHIMMER_KEYLESS_LOCAL=1 and SHIMMER_HOST=127.0.0.1, then the desk with no token."""
    common.stop(held['talk'].child)
    wait_for(lambda: call('/health')[0] is None, 30)
    began = time.monotonic()
    with open(str(out / 'readme_server.log'), 'wb') as log:
        child = subprocess.Popen([str(py), 'scripts/server.py'], cwd=str(tree), stdin=subprocess.DEVNULL, stdout=log,
                                 stderr=subprocess.STDOUT, start_new_session=True, **common.as_user(common.USER),
                                 env=dict(env, SHIMMER_KEYLESS_LOCAL='1', SHIMMER_HOST='127.0.0.1'))
        wait_for(lambda: child.poll() is not None or call('/health')[0] == 200, 180)
        good = call('/console?view=desk')[0] == 200 and call('/runs')[0] == 200
        report.step('readme', 'PASS' if good else 'FAIL', round(time.monotonic() - began, 1))
        common.stop(child)


if __name__ == '__main__':
    sys.exit(main())
