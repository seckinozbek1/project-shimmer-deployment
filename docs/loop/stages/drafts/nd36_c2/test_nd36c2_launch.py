"""Fixture proof of nd36c2_specs.py and nd36c2_launch.py (dry run: fake_light_run.py stands in for light_run.py; no
network, no provider, no machine). A fixture main folder holds byte copies of the five pinned files from the main
checkout (light_run.py, light_remote.py, the pin, install.lock, attempt 3's passes file as L2's passes_ndev36.json),
so the launcher's pin check runs on real digests; a fixture staged_digests.json names the commit.

Cases: specs: three machines c01-c03, c04-c06, c07-c09 with ITEM 45, RUN 95, HOLD 112, cap 4.693, log and purpose
each, the backstop 150 minutes and 9.68 USD in WAVE; a second write, a short commit, a bad decision refused.
Launcher: state checks (cap 4.692 and a 206-minute deadline fail, 4.693 at 208.3 holds); a wave (spacing 1 s,
backstop 0.15 minutes) launches m1, m2, m3 at least the spacing apart, m2's cap cut to 3.0 is terminated at once and
recorded refused, the detached backstop ends m1 and m3 and writes BACKSTOP.json; refused: another decision, a pin off
its digest, staged prompts over 26,624 tokens, an existing log, a staged folder of another commit, a live spacing under 60 s, a live backstop over 150
minutes; relaunch: a machine whose launch made no state (no A10 offered) is relaunched once under nd36c2-r with its
items, a second relaunch refused; neutralised: with the state check disabled the cut cap is not terminated.

    py -3.12 -X utf8 test_nd36c2_launch.py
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
sys.dont_write_bytecode = True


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
    """A fixture main folder: the five pinned files copied byte for byte, a staged_digests.json naming `commit`
    (unless `staged_fixture` is False: the end-to-end dry run stages for real)."""
    root = Path(root)
    for rel, src in (('tools/loop/light_run.py', 'tools/loop/light_run.py'),
                     ('tools/loop/light_remote.py', 'tools/loop/light_remote.py'),
                     ('external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json', 'external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json'),
                     ('external/s05/LIGHT_RUN/install.lock', 'external/s05/LIGHT_RUN/install.lock'),
                     ('external/s05/NEG_DEV36_C2/passes_ndev36.json',
                      'external/s05/NEG_ATT3_LIGHT/passes_ndev36.json')):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(real / src, root / rel)
    if not staged_fixture:
        return root
    staged = root / 'external' / 's05' / 'NEG_DEV36_C2' / 'staged'
    staged.mkdir(parents=True, exist_ok=True)
    (staged / 'staged_digests.json').write_text(json.dumps(
        {'schema': 'nd36c2-staged-v1', 'code_head': commit, 'tokens_max': tokens_max, 'max_new_tokens': 6144,
         'items': dict({'c%02d' % k: {} for k in range(1, 12)}, s01={})}),
        encoding='utf-8')
    return root


def call(mod, argv, **kw):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = mod.main(argv, **kw)
    return code, buf.getvalue()


def make_plan(t, **kw):
    sys.path.insert(0, str(HERE))
    import nd36c2_plan as pl
    plan = pl.build_plan(**kw)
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


def gate_file(L2, commit=COMMIT, status='PASS'):
    d = L2 / 'launches'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'SMOKE_GATE.json').write_text(json.dumps({'status': status, 'commit': commit}), encoding='utf-8')


def run(t):
    t = Path(t)
    out = []
    sm = load('nd36c2_specs.py')
    plan, plan_path = make_plan(t)
    main = fake_main(t / 'main')
    L2 = main / 'external' / 's05' / 'NEG_DEV36_C2'
    code, text = specs(sm, main, L2 / 'specs', plan_path)
    names = ['m%d' % k for k in range(1, len(plan['machines']) + 1)]
    s = {m: json.loads((L2 / 'specs' / ('ND36C2_%s.json' % m)).read_text(encoding='utf-8')) for m in names} if code == 0 else {}
    w = json.loads((L2 / 'specs' / 'ND36C2_WAVE.json').read_text(encoding='utf-8')) if code == 0 else {}
    sk = json.loads((L2 / 'specs' / 'ND36C2_smoke.json').read_text(encoding='utf-8')) if code == 0 else {}
    ok = code == 0 and len(names) == 5 and all(
        x['items'] == plan['machines'][m]['items']
        and argval(x, '--hold-minutes') == str(plan['machines'][m]['hold'])
        and argval(x, '--run-minutes') == str(plan['machines'][m]['run'])
        and argval(x, '--item-minutes') == str(plan['machines'][m]['item'])
        and argval(x, '--purpose') == 'nd36c2-' + m and argval(x, '--items') == ','.join(x['items'])
        and argval(x, '--commit') == COMMIT and x['cap_usd'] == plan['machines'][m]['cap']
        and x['launch_record_checks']['state_cap_usd_at_least'] == x['cap_usd']
        and x['log'].endswith('ND36C2_logs\\%s.log' % m) and x['new_tokens'] == 6144 for m, x in s.items())
    out.append(('specs: 5 machines from the plan, hold/run/item/cap/state checks/purpose/log of each row', ok, text))
    out.append(('specs: waves [m1 m2 m3] [m4], late [m5] at +40 min; backstop from the plan; money block FITS',
                w.get('waves') == [['m1', 'm2', 'm3'], ['m4']] and [x['machine'] for x in w.get('late', [])] == ['m5']
                and s['m5']['late'] is True and not s['m1']['late'] and w.get('backstop_minutes') == plan['backstop_minutes_after_first_launch']
                and w['money']['fits'] and w['spacing_seconds'] == 60, json.dumps(w)[:300]))
    out.append(('smoke spec: one light item s01 of 2 prompts, purpose nd36c2-smoke, own hold and cap',
                sk.get('items') == ['s01'] and sk.get('prompts') == [2] and sk.get('purpose') == 'nd36c2-smoke'
                and sk.get('cap_usd') == plan['smoke']['cap'], json.dumps(sk)[:200]))
    out.append(('pins: the five files read from the main folder (SHA-256 recorded in every spec)',
                len(s['m1']['pins_sha256']) == 5 and 'pin tools/loop/light_run.py' in text, text[-300:]))
    for label, args, needle in (('a second spec write refused', (), 'exists already'),
                                ('a short commit refused', ('8b0e1adb',), 'full 40-character'),
                                ('a bad decision id refused', (COMMIT, 'D1309'), 'decision id')):
        code, text = specs(sm, main, L2 / 'specs', plan_path, *args)
        out.append((label, code == 2 and needle in text, text))
    over, over_path = make_plan(t, spend=748.0)
    code, text = specs(sm, main, t / 'over_specs', over_path)
    out.append(('a plan whose caps do not fit the room is refused (spend 748)', code == 2 and 'do not fit the room' in text, text))
    lm = load('nd36c2_launch.py')
    out.append(('state checks: a cap under the spec\'s and a short deadline fail; the spec\'s own cap holds',
                lm.state_problem({'cap_usd': 2.0, 'start_epoch': 0, 'deadline_epoch': 90 * 60}, 2.137, 88) is not None
                and lm.state_problem({'cap_usd': 2.137, 'start_epoch': 0, 'deadline_epoch': 87 * 60}, 2.137, 88) is not None
                and lm.state_problem({'cap_usd': 2.137, 'start_epoch': 0, 'deadline_epoch': 89 * 60}, 2.137, 88) is None, ''))
    # rule 32: no gate, a FAIL gate, a gate of another commit: no wave machine goes
    for n, (label, prep) in enumerate((('rule 32: no SMOKE_GATE.json refused', None), ('rule 32: a FAIL gate refused', 'fail'),
                                       ('rule 32: a gate of another commit refused', 'other'))):
        mg = fake_main(t / ('maing%d' % n))
        Lg = mg / 'external' / 's05' / 'NEG_DEV36_C2'
        specs(sm, mg, Lg / 'specs', plan_path)
        if prep:
            gate_file(Lg, status='FAIL' if prep == 'fail' else 'PASS', commit=('cd' * 20) if prep == 'other' else COMMIT)
        code, text = call(lm, ['wave', '--decision', DECISION] + dry(mg, t / ('srg%d' % n) / 'shimmer_light'))
        out.append((label, code == 2 and 'rule 32' in text and not list((t / ('srg%d' % n)).glob('**/state.json')), text))
    # the smoke machine itself needs no gate
    ms = fake_main(t / 'mains')
    Ls = ms / 'external' / 's05' / 'NEG_DEV36_C2'
    specs(sm, ms, Ls / 'specs', plan_path)
    srs = t / 'srs' / 'shimmer_light'
    srs.mkdir(parents=True)
    (srs / 'fake_controls.json').write_text(json.dumps({'seconds': 2}), encoding='utf-8')
    code, text = call(lm, ['launch', '--machine', 'smoke', '--decision', DECISION] + dry(ms, srs))
    out.append(('the smoke machine launches without a gate, state checks held', code == 0 and 'checks held' in text, text))
    # the wave
    sr = t / 'appdata' / 'shimmer_light'
    sr.mkdir(parents=True)
    (sr / 'fake_controls.json').write_text(json.dumps({'seconds': 60, 'cap': {'nd36c2-m2': 1.0}}), encoding='utf-8')
    gate_file(L2)
    code, text = call(lm, ['wave', '--decision', DECISION] + dry(main, sr, '--spacing-seconds', '2',
                                                                  '--within-wave-seconds', '0.5', '--backstop-minutes', '0.2'))
    rec = {m: json.loads((L2 / 'launches' / ('%s.json' % m)).read_text(encoding='utf-8'))
           for m in names if (L2 / 'launches' / ('%s.json' % m)).is_file()}
    out.append(('wave: m1 m3 m4 launched with checks held; m2 (cap cut to 1.0) terminated at once, recorded refused; m5 not launched',
                code == 3 and sorted(rec) == ['m1', 'm2', 'm3', 'm4']
                and all(rec[m]['result'] == 'launched, state checks held' for m in ('m1', 'm3', 'm4'))
                and rec['m2']['result'] == 'refused launch, terminated at once' and rec['m2']['terminate_exit'] == 0, text[-500:]))
    out.append(('wave: 3 requests in the first wave (within-wave gap), the second wave at least the spacing after the first',
                len(rec) == 4 and rec['m2']['launch_epoch'] - rec['m1']['launch_epoch'] >= 0.49
                and rec['m3']['launch_epoch'] - rec['m2']['launch_epoch'] >= 0.49
                and rec['m4']['launch_epoch'] - rec['m3']['launch_epoch'] >= 1.9, ''))
    wave = json.loads((L2 / 'launches' / 'WAVE.json').read_text(encoding='utf-8')) if (L2 / 'launches' / 'WAVE.json').is_file() else {}
    out.append(('WAVE.json: backstop at the first launch + the backstop minutes, its process started; time and by-hand command printed',
                abs(wave.get('backstop_epoch', 0) - rec.get('m1', {}).get('launch_epoch', -1) - 12) < 0.01
                and isinstance(wave.get('backstop_pid'), int) and 'money backstop at' in text
                and 'terminate --name <machine>' in text and 'schtasks /create' in text
                and 'm5 (planned at +40' in text, json.dumps(wave)))
    # a late machine after the backstop: refused
    code, text = call(lm, ['launch', '--machine', 'm5', '--decision', DECISION] + dry(main, sr))
    out.append(('late machine m5 after the money backstop time refused (its ceiling wall would pass it)',
                code == 2 and 'past the money backstop' in text and not (L2 / 'launches' / 'm5.json').exists(), text))
    got = wait_for(L2 / 'launches' / 'BACKSTOP.json', 40)
    bs = json.loads((L2 / 'launches' / 'BACKSTOP.json').read_text(encoding='utf-8')) if got else {}
    out.append(('the detached backstop ended m1 m3 m4 (m2 already ended; smoke not of this wave\'s state root) and wrote BACKSTOP.json',
                sorted(e['purpose'] for e in bs.get('terminated', [])) == ['nd36c2-m1', 'nd36c2-m3', 'nd36c2-m4']
                and all(e['exit'] == 0 for e in bs.get('terminated', [])) and len(bs.get('already_ended', [])) == 1,
                json.dumps(bs)[:400]))
    time.sleep(1.5)
    # a late machine inside the backstop: launched
    ml = fake_main(t / 'mainl')
    Ll = ml / 'external' / 's05' / 'NEG_DEV36_C2'
    specs(sm, ml, Ll / 'specs', plan_path)
    gate_file(Ll)
    srl = t / 'appl' / 'shimmer_light'
    srl.mkdir(parents=True)
    (srl / 'fake_controls.json').write_text(json.dumps({'seconds': 3}), encoding='utf-8')
    code, text = call(lm, ['wave', '--decision', DECISION, '--no-backstop-process'] + dry(
        ml, srl, '--spacing-seconds', '1', '--within-wave-seconds', '0.2', '--backstop-minutes', '600'))
    code2, text2 = call(lm, ['launch', '--machine', 'm5', '--decision', DECISION] + dry(ml, srl))
    out.append(('late machine m5 inside the backstop launches with checks held (4 wave machines + m5 = 5)',
                code == 0 and code2 == 0 and 'checks held' in text2 and (Ll / 'launches' / 'm5.json').is_file(), text + text2))
    # refusals before any launch (a fresh fixture main each)
    for n, (label, prep, argv, needle) in enumerate((
            ('another decision refused', None, ['launch', '--machine', 'm1', '--decision', 'D-1'], 'records decision'),
            ('a pin off its digest refused', 'pin', ['launch', '--machine', 'm1', '--decision', DECISION], 'pin '),
            ('an existing log refused', 'log', ['launch', '--machine', 'm1', '--decision', DECISION], 'log exists'),
            ('a staged folder of another commit refused', 'staged', ['launch', '--machine', 'm1', '--decision', DECISION],
             'another commit'),
            ('staged prompts over 32,768 minus the allowance refused', 'tokens', ['launch', '--machine', 'm1', '--decision', DECISION],
             'prompt bound'))):
        mn = fake_main(t / ('main%d' % n), commit=('cd' * 20) if prep == 'staged' else COMMIT,
                       tokens_max=26625 if prep == 'tokens' else 7015)
        specs(sm, mn, mn / 'external' / 's05' / 'NEG_DEV36_C2' / 'specs', plan_path)
        gate_file(mn / 'external' / 's05' / 'NEG_DEV36_C2')
        if prep == 'pin':
            p = mn / 'external' / 's05' / 'LIGHT_RUN' / 'install.lock'
            p.write_bytes(p.read_bytes() + b'\n')
        if prep == 'log':
            lg = mn / 'output' / 'light_runs' / 'ND36C2_logs' / 'm1.log'
            lg.parent.mkdir(parents=True)
            lg.write_text('', encoding='utf-8')
        code, text = call(lm, argv + dry(mn, t / ('sr%d' % n) / 'shimmer_light'))
        out.append((label, code == 2 and needle in text and not list((t / ('sr%d' % n)).glob('**/state.json')), text))
    for label, argv, needle in (('a live spacing under 60 s refused', ['--spacing-seconds', '10'], '60 s apart'),
                                ('a live backstop override refused', ['--backstop-minutes', '200'], 'from the plan'),
                                ('--skip-smoke-gate refused outside a dry run', ['--skip-smoke-gate'], '--dry-run only')):
        code, text = call(lm, ['wave', '--decision', DECISION, '--main', str(t / 'nowhere')] + argv)
        out.append((label, code == 2 and needle in text, text))
    # relaunch: m3 is not offered an A10 (no state), relaunched once under nd36c2-r
    mr = fake_main(t / 'mainr')
    Lr = mr / 'external' / 's05' / 'NEG_DEV36_C2'
    specs(sm, mr, Lr / 'specs', plan_path)
    gate_file(Lr)
    srr = t / 'appr' / 'shimmer_light'
    srr.mkdir(parents=True)
    (srr / 'fake_controls.json').write_text(json.dumps({'seconds': 3, 'refuse': {'nd36c2-m3': True}}), encoding='utf-8')
    code, text = call(lm, ['launch', '--machine', 'm3', '--decision', DECISION] + dry(mr, srr))
    r3 = json.loads((Lr / 'launches' / 'm3.json').read_text(encoding='utf-8'))
    code2, text2 = call(lm, ['relaunch', '--as', 'm3', '--decision', DECISION] + dry(mr, srr))
    rr = json.loads((Lr / 'launches' / 'relaunch.json').read_text(encoding='utf-8')) \
        if (Lr / 'launches' / 'relaunch.json').is_file() else {}
    out.append(('relaunch: m3 made no machine (no A10); relaunched once as nd36c2-r with its own items and a new log',
                code == 3 and r3['result'] == 'no state.json' and code2 == 0 and rr.get('purpose') == 'nd36c2-r'
                and rr.get('items') == plan['machines']['m3']['items'] and rr.get('result') == 'launched, state checks held'
                and rr.get('log', '').endswith('m3_relaunch.log'), text + text2))
    code3, text3 = call(lm, ['relaunch', '--as', 'm3', '--decision', DECISION] + dry(mr, srr))
    out.append(('a second relaunch refused', code3 == 2 and 'used already' in text3, text3))
    code4, text4 = call(lm, ['relaunch', '--as', 'm1', '--decision', DECISION] + dry(mr, srr))
    out.append(('a relaunch of a machine never launched refused', code4 == 2 and 'never started' in text4, text4))
    # neutralised: the state check off, the cut cap is not terminated
    src = (HERE / 'nd36c2_launch.py').read_text(encoding='utf-8')
    neutral = src.replace("        problem = state_problem(state, rule['state_cap_usd_at_least'], "
                          "rule['state_deadline_at_least_minutes_after_start'])\n        rec.update(name=",
                          '        problem = None\n        rec.update(name=')
    mn = fake_main(t / 'mainn')
    specs(sm, mn, mn / 'external' / 's05' / 'NEG_DEV36_C2' / 'specs', plan_path)
    gate_file(mn / 'external' / 's05' / 'NEG_DEV36_C2')
    srn = t / 'appn' / 'shimmer_light'
    srn.mkdir(parents=True)
    (srn / 'fake_controls.json').write_text(json.dumps({'seconds': 2, 'cap': {'nd36c2-m1': 1.0}}), encoding='utf-8')
    code, text = call(load('nd36c2_launch.py', neutral), ['launch', '--machine', 'm1', '--decision', DECISION] + dry(mn, srn))
    out.append(('neutralised: without the state check a cut cap is recorded launched',
                neutral != src and code == 0 and 'checks held' in text, text))
    neutral2 = src.replace("    if spec['machine'] != 'smoke' and not ctx.a.skip_smoke_gate:", "    if False:")
    mg2 = fake_main(t / 'maing_n')
    specs(sm, mg2, mg2 / 'external' / 's05' / 'NEG_DEV36_C2' / 'specs', plan_path)
    srg2 = t / 'appg' / 'shimmer_light'
    srg2.mkdir(parents=True)
    (srg2 / 'fake_controls.json').write_text(json.dumps({'seconds': 2}), encoding='utf-8')
    code, text = call(load('nd36c2_launch.py', neutral2), ['launch', '--machine', 'm1', '--decision', DECISION] + dry(mg2, srg2))
    out.append(('neutralised: without the rule 32 check a machine launches with no gate', neutral2 != src and code == 0, text))
    time.sleep(3)
    return out


def main():
    with tempfile.TemporaryDirectory(prefix='nd36c2_launch_', ignore_cleanup_errors=True) as t:
        out = run(t)
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % str(detail)[-500:]))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
