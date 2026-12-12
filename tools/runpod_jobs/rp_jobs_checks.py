#!/usr/bin/env python3
"""Executed proofs of the two RunPod checks: fixtures only, no network, no pod, no gate, no model.

    py -3.12 -X utf8 tools/runpod_jobs/rp_jobs_checks.py

Each proof must pass as built and fail by an assertion with its one guard switched off.
"""
import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_common as common  # noqa: E402
import pod_gate as gate  # noqa: E402
import pod_install as install  # noqa: E402
import rp_jobs as jobs  # noqa: E402
import rp_launch as launcher  # noqa: E402

PROOFS, CFG = [], common.config()
TREE = Path(__file__).resolve().parents[2]


def proof(module, attr, off):
    def wrap(fn):
        PROOFS.append((fn, module, attr, off))
        return fn
    return wrap


def check(status, title='t', detail='', **more):
    return dict(status=status, title=title, detail=detail, seconds=1.0, **more)


@proof(gate, 'kind_of', lambda *a: ('known', ''))
def known_missing_and_new_are_told_apart(tmp):
    got = gate.judge({28: check('FAIL'), 900: check('FAIL'), 901: check('ERROR', detail="No module named 'fastapi'"),
                      118: check('FAIL', detail="No module named 'pypdf'"),
                      902: check('ERROR', detail="No module named 'own_thing'")}, CFG, {'own_thing'})
    assert [[c['number'] for c in got[k]] for k in ('known', 'package', 'new')] == [[28], [118, 901], [900, 902]]
    assert not got['good']


@proof(gate, 'passes', lambda out: True)
def only_known_failures_pass(tmp):
    assert gate.judge({28: check('FAIL'), 2: check('PASS'), 1: check('SKIP')}, CFG, set())['good']
    for bad in (check('FAIL'), check('CRASHED'), check('NOT_RUN'), check('BADFIXTURE')):
        assert not gate.judge({28: bad if bad['status'] != 'FAIL' else check('PASS'), 2: check('FAIL')}, CFG, set())['good']
    assert not gate.judge({28: check('NOT_RUN')}, CFG, set())['good'], 'a known check that never ran is not a known failure'


@proof(gate, 'share', lambda numbers, slow, n: [numbers[:1]])
def every_check_is_run_once(tmp):
    numbers = [5, 3, 320, 311, 9, 1, 280, 8]
    parts = gate.share(numbers, CFG['slow_seconds'], 3)
    assert sorted(x for p in parts for x in p) == sorted(numbers)
    assert all(p == [x for x in numbers if x in p] for p in parts), 'the gate\'s own order is kept'


@proof(gate, 'details', lambda text, titles: {})
def the_gates_table_is_read(tmp):
    text = 'noise\nCheck   Status  Detail\n----\n01 one thing  PASS  fine\n02 two things ERROR  ImportError: x\nline two\n\nPASS=1\n'
    assert gate.details(text, ['01 one thing', '02 two things']) == {'01 one thing': 'fine',
                                                                       '02 two things': 'ImportError: x\nline two'}


@proof(gate.Part, 'run', lambda self: None)
def a_check_that_kills_the_gate_stops_nothing_else(tmp):
    def go(todo, name):
        path = tmp / (name + '.jsonl')
        done = todo[:todo.index(7)] if 7 in todo else todo
        path.write_text(''.join(json.dumps(dict(number=n, status='PASS', title=str(n), seconds=1)) + '\n' for n in done)
                        + '{"cut', encoding='utf-8')
        return path, tmp / 'none', False
    part = gate.Part(go, [6, 7, 8], 'p')
    part.run()
    got = gate.gather([part], [6, 7, 8])
    assert [got[n]['status'] for n in (6, 7, 8)] == ['PASS', 'CRASHED', 'PASS']


@proof(gate, 'numbers_of', lambda tree: [])
def the_declared_number_of_checks_is_the_tags(tmp):
    """Reads the tag's gate from git (the one allowed process); runs none of it."""
    src = REAL_RUN(['git', 'show', CFG['jobs']['gate']['commit'] + ':scripts/verify_session1.py'], cwd=str(TREE),
                   capture_output=True).stdout
    (tmp / 'scripts').mkdir()
    (tmp / 'scripts' / 'verify_session1.py').write_bytes(src)
    numbers = gate.numbers_of(tmp)
    assert len(numbers) == len(set(numbers)) == CFG['jobs']['gate']['checks']
    assert b'"--checks"' in src and b'"--results"' in src


@proof(install, 'blank', lambda text: text)
def the_launcher_is_answered_and_its_token_kept_back(tmp):
    """A stand-in for shimmer.sh, its questions in its own words."""
    fake = ("import sys\nfor q in ('Choose [L/C, Enter for Local]: ','Continue to the menu anyway? [y/N]: ',"
            "'Choose an option [1-5, Q]: ','server now? [Y/n]: '):\n"
            " sys.stdout.write(q);sys.stdout.flush();print('got',repr(sys.stdin.readline()),flush=True)\n"
            "print('    '+'ab'*32,flush=True)\n")
    talk = install.Talk([sys.executable, '-c', fake], tmp, dict(os.environ), install.LAUNCHER, user=None, popen=REAL_POPEN)
    talk.child.wait(timeout=30)
    time.sleep(0.5)
    assert talk.asked == list(install.LAUNCHER) and talk.token() == 'ab' * 32
    assert "got 'y\\n'" in talk.log() and "got '3\\n'" in talk.log()
    assert 'ab' * 32 not in talk.log(), 'the token is in the kept log'


@proof(install, 'worked_case', lambda tree: ({'review_targets': '["x"]', 'prior_files': '["x"]'}, {}))
def the_worked_case_is_sent_whole(tmp):
    fields, files = install.worked_case(TREE)
    assert json.loads(fields['review_targets'])[0] in files and json.loads(fields['prior_files'])[0] in files
    assert 'drafting_review_conventions.md' in files and fields['confirmed'] == 'true' and fields['sensitive'] == 'false'
    body, kind = install.form(fields, files)
    assert body.count(b'name="files"') == len(files) and kind.split('boundary=')[1].encode() in body


@proof(install, 'ended', lambda state: False)
def a_review_is_followed_to_its_end_or_cancelled(tmp):
    asked = []

    def ask(states):
        def to(path, token, body=None, kind=None):
            asked.append(path)
            if path == '/submit':
                return 202, b'{"run_id": "r1"}'
            return 200, json.dumps(states.pop(0) if len(states) > 1 else states[0]).encode()
        return to
    good = install.review(TREE, 't', 0.5, ask([{'state': 'running'}, {'state': 'stopped', 'outcome': 'succeeded'}]), 0.01)
    assert good[0] == 'PASS' and '/runs/r1/cancel' not in asked
    began = time.monotonic()
    late = install.review(TREE, 't', 0.1, ask([{'state': 'running'}]), 0.01)
    assert late[0] == 'FAIL' and asked[-1] == '/runs/r1/cancel'
    waits = install.review(TREE, 't', 3, ask([{'state': 'awaiting_approval'}]), 0.01)
    assert 'approval' in waits[2] and time.monotonic() - began < 2, 'it does not wait for an answer nobody will give'


@proof(install, 'lay_fix', lambda fix, tree, source=None: [(tree / n).write_bytes((source / n).read_bytes()) for n in fix])
def a_fix_goes_only_over_the_file_it_was_made_on(tmp):
    tree, ours = Path(tmp) / 'tree', Path(tmp) / 'ours'
    for folder, text in ((tree, b'public'), (ours, b'fixed')):
        folder.mkdir()
        (folder / 'a.py').write_bytes(text)
    install.lay_fix({'a.py': 'another file'}, tree, ours)
    assert (tree / 'a.py').read_bytes() == b'public'
    assert install.lay_fix({'a.py': hashlib.sha256(b'public').hexdigest()}, tree, ours)[0]
    assert (tree / 'a.py').read_bytes() == b'fixed'
    assert all((TREE / name).is_file() for name in CFG['jobs']['install'].get('fix', {}))


@proof(install.Report, 'finish', lambda self: None)
def every_step_has_its_line(tmp):
    r = install.Report()
    r.step('copy', 'PASS', 3.0, literal=False)
    r.finish()
    assert set(r.steps) == set(install.STEPS) and len(r.steps) == jobs.items_expected('install')
    text = install.words(r, {})
    assert 'NOT PASSED' in text and text.count('NOT_RUN') == len(install.STEPS) - 1 and 'by reading' in text


@proof(install, 'verdict', lambda r: 'PASSED')
def a_step_not_as_the_guide_says_is_said(tmp):
    r = install.Report()
    for name in install.STEPS:
        r.step(name, 'PASS')
    assert install.verdict(r) == 'PASSED'
    r.step('copy', 'PASS', literal=False)
    assert install.verdict(r) == 'PASSED, but not by the guide\'s words alone'


@proof(common, 'plain_env', lambda environ=os.environ, **more: dict(environ))
def nothing_of_the_pods_reaches_a_command(tmp):
    got = common.plain_env({'PATH': '/bin', 'RUNPOD_X': 'x', 'SHIMMER_GPU': 'g'}, EXTRA='1')
    assert set(got) == {'PATH', 'HOME', 'LANG', 'EXTRA'}


@proof(common, 'seconds_left', lambda *a: 9999)
def the_report_is_written_before_the_time_is_up(tmp):
    now = datetime(2026, 12, 10, 12, 0, 0, tzinfo=timezone.utc)
    assert common.seconds_left({'SHIMMER_DEADLINE_UTC': '2026-12-10T12:10:00Z'}, now) == 300


@proof(common, 'head', lambda tree, log: 'c' * 40)
def a_copy_of_another_commit_is_refused(tmp):
    ok, _ = common.clone('u', 'r', 'c' * 40, tmp, tmp / 'x.log', 1)       # run() is blocked: no head can be read
    assert not ok


@proof(jobs, 'build_spec', lambda *a: {})
def the_launcher_takes_the_specs(tmp):
    cfg = jobs.model.config()
    for job in jobs.SCRIPT:
        spec = jobs.build_spec(job, 'NVIDIA A40', 0.59, 'x-one', '0' * 64, 60, cfg)
        assert launcher.check_spec(spec) == [] and spec['command'][-1] in jobs.CODE and spec['items_expected'] > 1
    assert jobs.items_expected('gate') == 641 and jobs.items_expected('install') == 20


@proof(jobs, 'usable_cards', lambda job, cfg: cfg)
def a_slow_card_serves_the_code_check_only(tmp):
    cfg, stock = jobs.model.config(), {'NVIDIA L4': 0.2, 'NVIDIA A40': 0.5}
    assert jobs.model.cheapest(stock, jobs.usable_cards('gate', cfg))[0] == 'NVIDIA L4'
    assert jobs.model.cheapest(stock, jobs.usable_cards('install', cfg))[0] == 'NVIDIA A40'


def blocked(*a, **k):
    raise OSError('blocked')


REAL_RUN, REAL_POPEN = subprocess.run, subprocess.Popen


def main():
    socket.create_connection = urllib.request.urlopen = blocked
    common.run = lambda *a, **k: (0, 0.0)
    common.item = lambda **k: None
    bad = 0
    for fn, module, attr, off in PROOFS:
        line = 'pass; fails with the guard off'
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            try:
                fn(Path(a))
                real = module.__dict__[attr]
                setattr(module, attr, off)
                try:
                    fn(Path(b))
                    line = 'FAILED: passes with the guard off'
                except AssertionError:
                    pass
                except Exception as exc:  # noqa: BLE001
                    line = 'FAILED: the guard off gives %s, not an assertion' % type(exc).__name__
                finally:
                    setattr(module, attr, real)
            except Exception as exc:  # noqa: BLE001
                line = 'FAILED as built: %s %s' % (type(exc).__name__, exc)
        bad += line.startswith('FAILED')
        print('%-58s %s' % (fn.__name__, line))
    print('%d proofs, %d failed' % (len(PROOFS), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
