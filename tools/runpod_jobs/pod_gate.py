#!/usr/bin/env python3
"""On the pod: the whole verify gate of one public commit (issue #332).

    python3 -u tools/runpod_jobs/pod_gate.py

Copies the public repository at the tag, installs its requirements.txt, and runs every check of its own
scripts/verify_session1.py with the gate's own --checks option, shared out over a few copies of the tree at once so that
the whole gate fits a one-hour launch. A check red for no known reason is then run again alone, in a copy of its own:
the report says whether it was red both times. The local models' files are fetched first (several checks read
them) and the model hub is then off. One SHIMMER_ITEM line per step and per check; summary.txt is the result in plain words, checks.json all
of it. SHIMMER_CHECKS=N,N runs those checks alone. Exit 0 when every check gave a result, whatever it was; summary.txt says whether the gate passed.
"""
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_common as common  # noqa: E402

RED = ('FAIL', 'ERROR', 'BADFIXTURE', 'CRASHED', 'NOT_RUN')
MISSING = re.compile(r"No module named '([A-Za-z0-9_]+)")
HINTS = (('the public copy may lack a commit it asks for', re.compile('unknown revision|bad object|not a tree|Not a valid object', re.I)),
         ('it may want a model file this run did not fetch', re.compile('local cache|LocalEntryNotFound|offline mode', re.I)),
         ('it may be about Windows', re.compile(r'powershell|schtasks|winreg|\.bat\b|windows', re.I)))


def share(numbers, slow, n):
    """The checks in n even parts, each in the gate's own order."""
    parts, load = [[] for _ in range(n)], [0.0] * n
    for number in sorted(numbers, key=lambda x: -slow.get(str(x), 1.5)):
        at = load.index(min(load))
        parts[at].append(number)
        load[at] += slow.get(str(number), 1.5)
    order = {x: i for i, x in enumerate(numbers)}
    return [sorted(p, key=order.get) for p in parts if p]


def copies(cpus, ram):
    return max(1, min(4, cpus // 2, int((ram or 0) // (5 * 10 ** 9))))


def rows(path):
    """The results file's whole lines so far."""
    out = []
    try:
        for line in Path(path).read_text(encoding='utf-8').split('\n')[:-1]:
            out.append(json.loads(line))
    except (OSError, ValueError):
        pass
    return out


def details(text, titles):
    """{title: what the gate printed beside it}, from the table at the end of its output."""
    out, at = {}, None
    table = text[text.rfind('\nCheck '):] if '\nCheck ' in text else ''
    for line in table.split('\n'):
        hit = next((t for t in titles if line.startswith(t + ' ')), None)
        if hit:
            at, rest = hit, line[len(hit):].split(None, 1)
            out[at] = rest[1].strip() if len(rest) > 1 else ''
        elif at and line.strip() and not line.startswith('PASS='):
            out[at] += '\n' + line.strip()
    return out


def kind_of(number, status, detail, known, own_modules):
    """known, package or new. A known check that now fails for a missing package is still a missing package."""
    missing = [m for m in MISSING.findall(detail or '') if m not in own_modules]
    if missing:
        return 'package', 'the package %s is not installed' % ', '.join(sorted(set(missing)))
    if str(number) in known:
        return 'known', known[str(number)]
    return 'new', '; '.join(say for say, pattern in HINTS if pattern.search(detail or '')) or 'no known reason'


def judge(checks, cfg, own_modules):
    """Every check's place in the report. checks: {number: {status, title, detail, alone}}."""
    out = {'known': [], 'package': [], 'new': [], 'passed': 0, 'warned': [], 'skipped': [], 'new_skips': [],
           'known_now_green': []}
    for number, c in sorted(checks.items()):
        if c['status'] in RED:
            kind, why = kind_of(number, c['status'], c.get('detail'), cfg['known'], own_modules)
            if c['status'] in ('CRASHED', 'NOT_RUN'):
                kind, why = 'new', 'it never gave a result'
            out[kind].append(dict(number=number, why=why, **c))
        elif c['status'] == 'SKIP':
            out['skipped' if number in cfg['known_skips'] else 'new_skips'].append(number)
        else:
            out['passed'] += c['status'] == 'PASS'
            if c['status'] != 'PASS':
                out['warned'].append(number)
            if str(number) in cfg['known']:
                out['known_now_green'].append(number)
    out['good'] = passes(out)
    return out


def passes(out):
    return not out['new'] and not out['package']


def words(verdict, total, where):
    """The result for the owner, in plain words."""
    v = verdict
    lines = ['The full code check of %s: %s.' % (where, 'PASSED' if v['good'] else 'NOT PASSED'),
             '%d checks: %d passed, %d failed for reasons we already know, %d failed because a package is missing, %d '
             'failed for a new reason, %d left out.' % (total, v['passed'], len(v['known']), len(v['package']),
                                                        len(v['new']), len(v['skipped']) + len(v['new_skips'])), '']
    for head, key in (('NEW failures (each needs a look)', 'new'), ('MISSING PACKAGE (the install, not the code)', 'package'),
                      ('KNOWN failures (no action)', 'known')):
        lines.append('%s: %s' % (head, 'none' if not v[key] else ''))
        for c in v[key]:
            again = '' if c.get('alone') is None else ' Run again alone: %s.' % c['alone']
            lines.append('  %d %s (%s). %s.%s' % (c['number'], c['title'], c['status'], c['why'], again))
    for head, key in (('Known failures that now pass', 'known_now_green'), ('Passed with a warning', 'warned'),
                      ('Left out, unlike before', 'new_skips')):
        if v[key]:
            lines.append('%s: %s' % (head, ', '.join(map(str, v[key]))))
    return '\n'.join(lines) + '\n'


class Part(threading.Thread):
    """One share of the checks in one copy of the tree. A check that ends the gate's process is CRASHED; the rest go on."""

    def __init__(self, run, numbers, name):
        super().__init__(daemon=True)
        self.go, self.todo, self.name_, self.results, self.logs, self.crashed = run, list(numbers), name, [], [], set()

    def run(self):
        turn = 0
        while self.todo:
            turn += 1
            results, log, timed_out = self.go(self.todo, '%s-%d' % (self.name_, turn))
            self.results.append(results)
            self.logs.append(log)
            seen = {r['number'] for r in rows(results)}
            self.todo = [n for n in self.todo if n not in seen]
            if timed_out or not self.todo:
                return
            self.crashed.add(self.todo.pop(0))


def gather(parts, numbers):
    got, text = {}, []
    for p in parts:
        for path in p.results:
            for r in rows(path):
                got[r['number']] = dict(status=r['status'], title=r['title'], seconds=r['seconds'])
        text += [Path(x).read_text(encoding='utf-8', errors='replace') for x in p.logs if Path(x).is_file()]
    for t in text:
        found = details(t, [c['title'] for c in got.values()])
        for c in got.values():
            if c['title'] in found:
                c['detail'] = found[c['title']]
    crashed = set().union(*(p.crashed for p in parts)) if parts else set()
    for n in numbers:
        got.setdefault(n, dict(status='CRASHED' if n in crashed else 'NOT_RUN', title='check %d' % n, seconds=None))
    return got


def numbers_of(tree):
    """The gate's own list, read without running it."""
    import ast
    text = (Path(tree) / 'scripts' / 'verify_session1.py').read_text(encoding='utf-8')
    for node in ast.parse(text).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'CHECKS':
            return [int(e.elts[0].value.split()[0]) for e in node.value.elts]
    return []


def main():
    cfg, out = common.config(), Path(os.environ['SHIMMER_OUT'])
    job, notes = cfg['jobs']['gate'], {}
    watch = common.Watch()
    watch.start()
    code, took = common.prepare_machine(out, 300)
    facts = common.machine()
    common.save(out / 'machine.json', facts)
    common.item(step='machine', status='PASS' if code == 0 else 'FAIL', seconds=took)
    home = common.HOME
    tree = home / 'tree'
    ok, took = common.clone(cfg['repository'], job['ref'], job['commit'], tree, out / 'copy.log', 600) if code == 0 else (False, 0)
    common.item(step='copy', status='PASS' if ok else 'FAIL', seconds=took)
    numbers = numbers_of(tree) if ok else []
    ok = ok and len(numbers) == job['checks']
    if ok:
        code, _ = common.run(['python3.12', '-m', 'venv', home / 'venv'], out / 'venv.log', 120)
        code, took = common.run([home / 'venv/bin/python', '-m', 'pip', 'install', '-r', tree / 'requirements.txt'],
                                out / 'packages.log', 1200) if code == 0 else (code, 0)
        ok = code == 0
        common.item(step='packages', status='PASS' if ok else 'FAIL', seconds=took)
    if ok:
        code, took = common.fetch_models(home / 'venv/bin/python', cfg['models'], out / 'models.log', 900)
        ok = code == 0
        common.item(step='models', status='PASS' if ok else 'FAIL', seconds=took)
    only = [int(x) for x in os.environ.get('SHIMMER_CHECKS', '').split(',') if x]
    ok = ok and set(only) <= set(numbers)
    numbers = [n for n in numbers if n in only] if only else numbers
    if not ok:
        (out / 'summary.txt').write_text('The full code check could not start: the machine, the copy, the packages '
                                         'or the model files failed. See the logs.\n', encoding='utf-8')
        return 1
    common.run([home / 'venv/bin/python', '-m', 'pip', 'freeze'], out / 'installed.txt', 120)
    n = copies(facts['cpus'], facts['ram_bytes'])
    env = common.plain_env(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', PYTHONIOENCODING='utf-8',
                           OMP_NUM_THREADS=str(max(1, facts['cpus'] // n)))
    work = home / 'results'
    common.run(['mkdir', work], out / 'mkdir.log', 30)

    def gate_in(copy):
        def go(todo, name):
            results, log = work / (name + '.jsonl'), out / ('gate-%s.log' % name)
            code, _ = common.run([home / 'venv/bin/python', '-u', '-X', 'utf8', 'scripts/verify_session1.py', '--results',
                                  results, '--checks', ','.join(map(str, todo))], log, common.seconds_left(), cwd=copy, env=env)
            return results, log, code is None
        return go

    def fresh_copy(name):
        common.run(['cp', '-a', tree, home / name], out / 'cp.log', 300)
        return home / name
    parts = [Part(gate_in(fresh_copy('tree%d' % i)), p, 'part%d' % i)
             for i, p in enumerate(share(numbers, cfg['slow_seconds'], n))]
    for p in parts:
        p.start()
    said, began = set(), time.monotonic()
    while True:
        alive = any(p.is_alive() for p in parts)
        for p in parts:
            for path in list(p.results) + sorted(work.glob(p.name_ + '-*.jsonl')):
                for r in rows(path):
                    if r['number'] not in said:
                        said.add(r['number'])
                        common.item(step='check', number=r['number'], status=r['status'], seconds=r['seconds'])
        if not alive:
            break
        time.sleep(3)
    checks = gather(parts, numbers)
    for number in sorted(set(numbers) - said):
        common.item(step='check', number=number, status=checks[number]['status'], seconds=None)
    notes['gate_seconds'] = round(time.monotonic() - began)
    own = {p.stem for p in tree.rglob('*.py')} | {p.name for p in tree.iterdir() if p.is_dir()}
    first = judge(checks, cfg, own)
    alone = gate_in(fresh_copy('alone')) if first['new'] or first['package'] else None
    for c in first['new'] + first['package']:
        if common.seconds_left() < 90 or c['status'] == 'NOT_RUN':
            continue
        results, _, _ = alone([c['number']], 'alone%d' % c['number'])
        again = rows(results)
        checks[c['number']]['alone'] = again[0]['status'] if again else 'no result'
    verdict = judge(checks, cfg, own)
    where = 'the public version %s (%s)%s' % (job['ref'], job['commit'][:8], ', %d named checks only' % len(only) if only else '')
    common.save(out / 'checks.json', dict(checks=checks, verdict=verdict, copies=n, peaks=watch.peak, **notes))
    text = words(verdict, len(numbers), where) + '\nRun in %d part(s) at once, %d minutes. A check run beside others can ' \
        'fail for that alone: the "run again alone" notes tell.\n' % (n, notes['gate_seconds'] // 60)
    (out / 'summary.txt').write_text(text, encoding='utf-8')
    print(text, flush=True)
    return 0 if not any(c['status'] == 'NOT_RUN' for c in checks.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
