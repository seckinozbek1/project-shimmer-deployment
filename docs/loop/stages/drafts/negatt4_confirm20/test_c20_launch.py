"""Fixture proof of c20_specs.py and c20_launch.py (dry run: fake_light_run.py stands in for light_run.py; no network,
no provider, no machine). A fixture main folder holds byte copies of the five pinned files from the main checkout
(light_run.py, light_remote.py, attempt 4's pin and install.lock, attempt 4's passes_nval40.json as L2's), so the
launcher's pin check runs on real digests; a fixture staged_digests.json names the commit.

Cases: specs: 3 machines from the plan (hold, run, item, cap, state checks, purpose c20-mN, log), the smoke spec (s01,
1 prompt), C20_WAVE.json with one wave [m1 m2 m3], no late machine, the backstop from the plan, the money FITS, the
five pins recorded, every argv naming passes_nval40.json and output/light_runs/NAT4C20; a second write, a short commit,
a bad decision and a plan that does not fit the room refused. Launcher: rule 32 (no gate, a FAIL gate, a gate of
another commit, a gate of another schema: no wave machine); the smoke launches without a gate; the wave launches m1 m2
m3 within one wave, m2's cap cut to 1.0 is terminated at once and recorded refused, WAVE.json and the detached backstop
end the others; refused: another decision, a pin off its digest, an existing log, a staged folder of another commit,
staged prompts over the bound, a live spacing under 60 s, a live backstop override, --skip-smoke-gate live; relaunch
once under c20-r; neutralised: without the state check a cut cap is recorded launched; without the rule 32 check a
machine launches with no gate.

    py -3.12 -X utf8 test_c20_launch.py
"""
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import time
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
COMMIT = 'ab' * 20
DECISION = 'D-9999'
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import c20_plan as pl  # noqa: E402


def load(name, text=None):
    path = HERE / name
    spec = importlib.util.spec_from_file_location(name[:-3] + '_fx%d' % id(text), path)
    m = importlib.util.module_from_spec(spec)
    if text is None:
        spec.loader.exec_module(m)
    else:
        m.__file__ = str(path)
        exec(compile(text, str(path), 'exec'), m.__dict__)
    return m


def fake_main(root, commit=COMMIT, real=MAIN, staged_fixture=True, tokens_max=7015):
    root = Path(root)
    for rel, src in (('tools/loop/light_run.py', 'tools/loop/light_run.py'),
                     ('tools/loop/light_remote.py', 'tools/loop/light_remote.py'),
                     ('external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json', 'external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json'),
                     ('external/s05/LIGHT_RUN/install.lock', 'external/s05/LIGHT_RUN/install.lock'),
                     ('external/s05/NEGATT4_CONFIRM20/passes_nval40.json',
                      'external/s05/NEG_ATT4_LIGHT/passes_nval40.json')):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(real / src, root / rel)
    if not staged_fixture:
        return root
    staged = root / 'external' / 's05' / 'NEGATT4_CONFIRM20' / 'staged'
    staged.mkdir(parents=True, exist_ok=True)
    (staged / 'staged_digests.json').write_text(json.dumps(
        {'schema': 'c20-staged-v1', 'code_head': commit, 'tokens_max': tokens_max, 'max_new_tokens': 6144,
         'items': dict({'c%02d' % k: {} for k in range(1, 12)}, s01={})}), encoding='utf-8')
    return root


def call(mod, argv, **kw):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = mod.main(argv, **kw)
    return code, buf.getvalue()


def make_plan(t, machines=3, spend=733.0, ceiling=755.0):
    plan = pl.build_plan(machines, spend, 0.0, ceiling)
    path = Path(t) / ('PLAN_%d.json' % (len(list(Path(t).glob('PLAN_*.json'))) + 1))
    path.write_text(json.dumps(plan), encoding='utf-8')
    return plan, path


def specs(mod, main, out, plan_path, commit=COMMIT, decision=DECISION):
    return call(mod, ['--commit', commit, '--decision', decision, '--out-dir', str(out), '--main', str(main),
                      '--plan', str(plan_path), '--config-path', 'benchmark/baselines/fx_variant.json',
                      '--config-sha256', 'a' * 64])


def dry(main, state_root, *extra):
    return ['--main', str(main), '--dry-run', '--fake-light-run', str(HERE / 'fake_light_run.py'),
            '--state-root', str(state_root), '--state-wait-seconds', '20'] + list(extra)


def wait_for(path, seconds):
    end = time.time() + seconds
    while time.time() < end and not Path(path).exists():
        time.sleep(0.2)
    return Path(path).exists()


def argval(x, flag):
    return x['argv'][x['argv'].index(flag) + 1]


def gate_file(L2, commit=COMMIT, status='PASS', schema='nd36c2-smoke-gate-v1'):
    d = L2 / 'launches'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'SMOKE_GATE.json').write_text(json.dumps({'status': status, 'commit': commit, 'schema': schema}), encoding='utf-8')


def L2_of(main):
    return main / 'external' / 's05' / 'NEGATT4_CONFIRM20'


def run(t):
    t = Path(t)
    out = []
    sm = load('c20_specs.py')
    plan, plan_path = make_plan(t)
    main = fake_main(t / 'main')
    L2 = L2_of(main)
    code, text = specs(sm, main, L2 / 'specs', plan_path)
    names = ['m1', 'm2', 'm3']
    s = {m: json.loads((L2 / 'specs' / ('C20_%s.json' % m)).read_text(encoding='utf-8')) for m in names} if code == 0 else {}
    w = json.loads((L2 / 'specs' / 'C20_WAVE.json').read_text(encoding='utf-8')) if code == 0 else {}
    sk = json.loads((L2 / 'specs' / 'C20_smoke.json').read_text(encoding='utf-8')) if code == 0 else {}
    ok = code == 0 and len(plan['machines']) == 3 and all(
        x['items'] == plan['machines'][m]['items'] and argval(x, '--hold-minutes') == str(plan['machines'][m]['hold'])
        and argval(x, '--run-minutes') == str(plan['machines'][m]['run'])
        and argval(x, '--item-minutes') == str(plan['machines'][m]['item'])
        and argval(x, '--purpose') == 'c20-' + m and argval(x, '--items') == ','.join(x['items'])
        and argval(x, '--commit') == COMMIT and x['cap_usd'] == plan['machines'][m]['cap']
        and argval(x, '--b1-passes').endswith('NEGATT4_CONFIRM20\\passes_nval40.json')
        and argval(x, '--out').endswith('light_runs\\NAT4C20') and argval(x, '--arms') == 'B1'
        and x['launch_record_checks']['state_cap_usd_at_least'] == x['cap_usd']
        and x['log'].endswith('NAT4C20_logs\\%s.log' % m) and x['new_tokens'] == 6144 for m, x in s.items())
    out.append(('specs: 3 machines from the plan, hold/run/item/cap/state checks/purpose/log, nval40 passes, NAT4C20 out', ok, text))
    out.append(('specs: one wave [m1 m2 m3], no late machine; backstop from the plan; money FITS',
                w.get('waves') == [['m1', 'm2', 'm3']] and w.get('late') == [] and not any(x['late'] for x in s.values())
                and w.get('backstop_minutes') == plan['backstop_minutes_after_first_launch'] and w['money']['fits'],
                json.dumps(w)[:300]))
    out.append(('smoke spec: one light item s01 of 1 prompt, purpose c20-smoke, own hold and cap',
                sk.get('items') == ['s01'] and sk.get('prompts') == [1] and sk.get('purpose') == 'c20-smoke'
                and sk.get('cap_usd') == plan['smoke']['cap'], json.dumps(sk)[:200]))
    out.append(('pins: the five files read from the main folder, passes_nval40.json among them',
                len(s['m1']['pins_sha256']) == 5 and s['m1']['pins_sha256'].get(
                    'external/s05/NEGATT4_CONFIRM20/passes_nval40.json') ==
                '72e7077aafbb940d89333c213bb16b00ea4a2e24e135f6c8eb8c69ac9185e8ef', text[-300:]))
    for label, args, needle in (('a second spec write refused', (), 'exists already'),
                                ('a short commit refused', ('ce57a0e1',), 'full 40-character'),
                                ('a bad decision id refused', (COMMIT, 'D1338'), 'decision id')):
        code, text = specs(sm, main, L2 / 'specs', plan_path, *args)
        out.append((label, code == 2 and needle in text, text))
    _over, over_path = make_plan(t, spend=746.0)
    code, text = specs(sm, main, t / 'over_specs', over_path)
    out.append(('a plan whose caps do not fit the room is refused (spend 746, ceiling 755)',
                code == 2 and 'do not fit the room' in text, text))
    lm = load('c20_launch.py')
    for n, (label, prep) in enumerate((('rule 32: no SMOKE_GATE.json refused', None), ('rule 32: a FAIL gate refused', 'fail'),
                                       ('rule 32: a gate of another commit refused', 'other'),
                                       ('rule 32: a gate of another schema refused', 'schema'))):
        mg = fake_main(t / ('maing%d' % n))
        Lg = L2_of(mg)
        specs(sm, mg, Lg / 'specs', plan_path)
        if prep:
            gate_file(Lg, status='FAIL' if prep == 'fail' else 'PASS', commit=('cd' * 20) if prep == 'other' else COMMIT,
                      schema='other' if prep == 'schema' else 'nd36c2-smoke-gate-v1')
        code, text = call(lm, ['wave', '--decision', DECISION] + dry(mg, t / ('srg%d' % n) / 'shimmer_light'))
        out.append((label, code == 2 and 'rule 32' in text and not list((t / ('srg%d' % n)).glob('**/state.json')), text))
    ms = fake_main(t / 'mains')
    specs(sm, ms, L2_of(ms) / 'specs', plan_path)
    srs = t / 'srs' / 'shimmer_light'
    srs.mkdir(parents=True)
    (srs / 'fake_controls.json').write_text(json.dumps({'seconds': 2}), encoding='utf-8')
    code, text = call(lm, ['launch', '--machine', 'smoke', '--decision', DECISION] + dry(ms, srs))
    out.append(('the smoke machine launches without a gate, state checks held', code == 0 and 'checks held' in text, text))
    sr = t / 'appdata' / 'shimmer_light'
    sr.mkdir(parents=True)
    (sr / 'fake_controls.json').write_text(json.dumps({'seconds': 60, 'cap': {'c20-m2': 1.0}}), encoding='utf-8')
    gate_file(L2)
    code, text = call(lm, ['wave', '--decision', DECISION] + dry(main, sr, '--spacing-seconds', '2',
                                                                  '--within-wave-seconds', '0.5', '--backstop-minutes', '0.2'))
    rec = {m: json.loads((L2 / 'launches' / ('%s.json' % m)).read_text(encoding='utf-8'))
           for m in names if (L2 / 'launches' / ('%s.json' % m)).is_file()}
    out.append(('wave: m1 m3 launched with checks held; m2 (cap cut to 1.0) terminated at once, recorded refused',
                code == 3 and sorted(rec) == names
                and all(rec[m]['result'] == 'launched, state checks held' for m in ('m1', 'm3'))
                and rec['m2']['result'] == 'refused launch, terminated at once' and rec['m2']['terminate_exit'] == 0, text[-500:]))
    out.append(('wave: 3 requests in one wave, the within-wave gap between them',
                len(rec) == 3 and rec['m2']['launch_epoch'] - rec['m1']['launch_epoch'] >= 0.49
                and rec['m3']['launch_epoch'] - rec['m2']['launch_epoch'] >= 0.49, ''))
    wave = json.loads((L2 / 'launches' / 'WAVE.json').read_text(encoding='utf-8')) if (L2 / 'launches' / 'WAVE.json').is_file() else {}
    out.append(('WAVE.json: backstop at the first launch + the backstop minutes, its process started; by-hand and task lines',
                abs(wave.get('backstop_epoch', 0) - rec.get('m1', {}).get('launch_epoch', -1) - 12) < 0.01
                and isinstance(wave.get('backstop_pid'), int) and 'money backstop at' in text
                and 'terminate --name <machine>' in text and 'ShimmerC20Backstop' in text, json.dumps(wave)))
    got = wait_for(L2 / 'launches' / 'BACKSTOP.json', 40)
    bs = json.loads((L2 / 'launches' / 'BACKSTOP.json').read_text(encoding='utf-8')) if got else {}
    out.append(('the detached backstop ended m1 and m3 (m2 already ended) and wrote BACKSTOP.json',
                sorted(e['purpose'] for e in bs.get('terminated', [])) == ['c20-m1', 'c20-m3']
                and all(e['exit'] == 0 for e in bs.get('terminated', [])) and len(bs.get('already_ended', [])) == 1,
                json.dumps(bs)[:400]))
    time.sleep(1.5)
    for n, (label, prep, argv, needle) in enumerate((
            ('another decision refused', None, ['launch', '--machine', 'm1', '--decision', 'D-1'], 'records decision'),
            ('a pin off its digest refused', 'pin', ['launch', '--machine', 'm1', '--decision', DECISION], 'pin '),
            ('an existing log refused', 'log', ['launch', '--machine', 'm1', '--decision', DECISION], 'log exists'),
            ('a staged folder of another commit refused', 'staged', ['launch', '--machine', 'm1', '--decision', DECISION],
             'another commit'),
            ('staged prompts over 32,768 minus the allowance refused', 'tokens',
             ['launch', '--machine', 'm1', '--decision', DECISION], 'prompt bound'))):
        mn = fake_main(t / ('main%d' % n), commit=('cd' * 20) if prep == 'staged' else COMMIT,
                       tokens_max=26625 if prep == 'tokens' else 7015)
        specs(sm, mn, L2_of(mn) / 'specs', plan_path)
        gate_file(L2_of(mn))
        if prep == 'pin':
            p = mn / 'external' / 's05' / 'NEGATT4_CONFIRM20' / 'passes_nval40.json'
            p.write_bytes(p.read_bytes() + b'\n')
        if prep == 'log':
            lg = mn / 'output' / 'light_runs' / 'NAT4C20_logs' / 'm1.log'
            lg.parent.mkdir(parents=True)
            lg.write_text('', encoding='utf-8')
        code, text = call(lm, argv + dry(mn, t / ('sr%d' % n) / 'shimmer_light'))
        out.append((label, code == 2 and needle in text and not list((t / ('sr%d' % n)).glob('**/state.json')), text))
    for label, argv, needle in (('a live spacing under 60 s refused', ['--spacing-seconds', '10'], '60 s apart'),
                                ('a live backstop override refused', ['--backstop-minutes', '200'], 'from the plan'),
                                ('--skip-smoke-gate refused outside a dry run', ['--skip-smoke-gate'], '--dry-run only')):
        code, text = call(lm, ['wave', '--decision', DECISION, '--main', str(t / 'nowhere')] + argv)
        out.append((label, code == 2 and needle in text, text))
    mr = fake_main(t / 'mainr')
    Lr = L2_of(mr)
    specs(sm, mr, Lr / 'specs', plan_path)
    gate_file(Lr)
    srr = t / 'appr' / 'shimmer_light'
    srr.mkdir(parents=True)
    (srr / 'fake_controls.json').write_text(json.dumps({'seconds': 3, 'refuse': {'c20-m3': True}}), encoding='utf-8')
    code, text = call(lm, ['launch', '--machine', 'm3', '--decision', DECISION] + dry(mr, srr))
    r3 = json.loads((Lr / 'launches' / 'm3.json').read_text(encoding='utf-8'))
    code2, text2 = call(lm, ['relaunch', '--as', 'm3', '--decision', DECISION] + dry(mr, srr))
    rr = json.loads((Lr / 'launches' / 'relaunch.json').read_text(encoding='utf-8')) \
        if (Lr / 'launches' / 'relaunch.json').is_file() else {}
    out.append(('relaunch: m3 made no machine (no A10); relaunched once as c20-r with its own items and a new log',
                code == 3 and r3['result'] == 'no state.json' and code2 == 0 and rr.get('purpose') == 'c20-r'
                and rr.get('items') == plan['machines']['m3']['items'] and rr.get('result') == 'launched, state checks held'
                and rr.get('log', '').endswith('m3_relaunch.log'), text + text2))
    code3, text3 = call(lm, ['relaunch', '--as', 'm3', '--decision', DECISION] + dry(mr, srr))
    out.append(('a second relaunch refused', code3 == 2 and 'used already' in text3, text3))
    src = (HERE / 'c20_launch.py').read_text(encoding='utf-8')
    neutral = src.replace("        problem = state_problem(state, rule['state_cap_usd_at_least'], "
                          "rule['state_deadline_at_least_minutes_after_start'])\n        rec.update(name=",
                          '        problem = None\n        rec.update(name=')
    mn = fake_main(t / 'mainn')
    specs(sm, mn, L2_of(mn) / 'specs', plan_path)
    gate_file(L2_of(mn))
    srn = t / 'appn' / 'shimmer_light'
    srn.mkdir(parents=True)
    (srn / 'fake_controls.json').write_text(json.dumps({'seconds': 2, 'cap': {'c20-m1': 1.0}}), encoding='utf-8')
    code, text = call(load('c20_launch.py', neutral), ['launch', '--machine', 'm1', '--decision', DECISION] + dry(mn, srn))
    out.append(('neutralised: without the state check a cut cap is recorded launched',
                neutral != src and code == 0 and 'checks held' in text, text))
    neutral2 = src.replace("    if spec['machine'] != 'smoke' and not ctx.a.skip_smoke_gate:", "    if False:")
    mg2 = fake_main(t / 'maing_n')
    specs(sm, mg2, L2_of(mg2) / 'specs', plan_path)
    srg2 = t / 'appg' / 'shimmer_light'
    srg2.mkdir(parents=True)
    (srg2 / 'fake_controls.json').write_text(json.dumps({'seconds': 2}), encoding='utf-8')
    code, text = call(load('c20_launch.py', neutral2), ['launch', '--machine', 'm1', '--decision', DECISION] + dry(mg2, srg2))
    out.append(('neutralised: without the rule 32 check a machine launches with no gate', neutral2 != src and code == 0, text))
    time.sleep(3)
    return out


def main():
    with tempfile.TemporaryDirectory(prefix='c20_launch_', ignore_cleanup_errors=True) as t:
        out = run(t)
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % str(detail)[-500:]))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
