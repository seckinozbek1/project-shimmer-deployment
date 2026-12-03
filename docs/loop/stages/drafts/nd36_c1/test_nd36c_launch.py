"""Fixture proof of nd36c_specs.py and nd36c_launch.py (dry run: fake_light_run.py stands in for light_run.py; no
network, no provider, no machine). A fixture main folder holds byte copies of the five pinned files from the main
checkout (light_run.py, light_remote.py, the pin, install.lock, attempt 3's passes file as L2's passes_ndev36.json),
so the launcher's pin check runs on real digests; a fixture staged_digests.json names the commit.

Cases: specs: three machines c01-c03, c04-c06, c07-c09 with ITEM 45, RUN 95, HOLD 112, cap 4.693, log and purpose
each, the backstop 150 minutes and 9.68 USD in WAVE; a second write, a short commit, a bad decision refused.
Launcher: state checks (cap 4.692 and a 206-minute deadline fail, 4.693 at 208.3 holds); a wave (spacing 1 s,
backstop 0.15 minutes) launches m1, m2, m3 at least the spacing apart, m2's cap cut to 3.0 is terminated at once and
recorded refused, the detached backstop ends m1 and m3 and writes BACKSTOP.json; refused: another decision, a pin off
its digest, staged prompts over 26,624 tokens, an existing log, a staged folder of another commit, a live spacing under 60 s, a live backstop over 150
minutes; relaunch: a machine whose launch made no state (no A10 offered) is relaunched once under nd36c-r with its
items, a second relaunch refused; neutralised: with the state check disabled the cut cap is not terminated.

    py -3.12 -X utf8 test_nd36c_launch.py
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
                     ('external/s05/NEG_DEV36_COHERENT/passes_ndev36.json',
                      'external/s05/NEG_ATT3_LIGHT/passes_ndev36.json')):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(real / src, root / rel)
    if not staged_fixture:
        return root
    staged = root / 'external' / 's05' / 'NEG_DEV36_COHERENT' / 'staged'
    staged.mkdir(parents=True, exist_ok=True)
    (staged / 'staged_digests.json').write_text(json.dumps(
        {'schema': 'nd36c-staged-v1', 'code_head': commit, 'tokens_max': tokens_max, 'max_new_tokens': 6144,
         'items': {'c%02d' % k: {} for k in range(1, 10)}}),
        encoding='utf-8')
    return root


def call(mod, argv, **kw):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = mod.main(argv, **kw)
    return code, buf.getvalue()


def specs(mod, main, out, commit=COMMIT, decision=DECISION):
    return call(mod, ['--commit', commit, '--decision', decision, '--out-dir', str(out), '--main', str(main)])


def dry(main, state_root, *extra):
    return ['--main', str(main), '--dry-run', '--fake-light-run', str(HERE / 'fake_light_run.py'),
            '--state-root', str(state_root), '--state-wait-seconds', '20'] + list(extra)


def wait_for(path, seconds):
    end = time.time() + seconds
    while time.time() < end and not Path(path).exists():
        time.sleep(0.2)
    return Path(path).exists()


def run(t):
    t = Path(t)
    out = []
    sm = load('nd36c_specs.py')
    main = fake_main(t / 'main')
    L2 = main / 'external' / 's05' / 'NEG_DEV36_COHERENT'
    code, text = specs(sm, main, L2 / 'specs')
    s = {m: json.loads((L2 / 'specs' / ('ND36C_%s.json' % m)).read_text(encoding='utf-8')) for m in ('m1', 'm2', 'm3')} \
        if code == 0 else {}
    w = json.loads((L2 / 'specs' / 'ND36C_WAVE.json').read_text(encoding='utf-8')) if code == 0 else {}
    ok = code == 0 and [s[m]['items'] for m in ('m1', 'm2', 'm3')] == [['c01', 'c02', 'c03'], ['c04', 'c05', 'c06'],
                                                                     ['c07', 'c08', 'c09']]
    ok = ok and all(x['argv'][x['argv'].index('--items') + 1] == ','.join(x['items'])
                    and x['argv'][x['argv'].index('--hold-minutes') + 1] == '112'
                    and x['argv'][x['argv'].index('--run-minutes') + 1] == '95'
                    and x['argv'][x['argv'].index('--item-minutes') + 1] == '45'
                    and x['argv'][x['argv'].index('--purpose') + 1] == 'nd36c-' + m
                    and x['cap_usd'] == 4.693 and x['launch_record_checks'] == {'state_cap_usd_at_least': 4.693,
                    'state_deadline_at_least_minutes_after_start': 207} and x['log'].endswith('ND36C_logs\\%s.log' % m)
                    and x['argv'][x['argv'].index('--commit') + 1] == COMMIT for m, x in s.items())
    out.append(('specs: m1 c01-c03, m2 c04-c06, m3 c07-c09; ITEM 45 RUN 95 HOLD 112; cap 4.693; state checks; purposes, logs', ok, text))
    out.append(('wave spec: 60 s apart, backstop 150 minutes, bound 9.68 USD under 10, running caps 14.079',
                w.get('spacing_seconds') == 60 and w.get('backstop_minutes_after_m1_launch') == 150
                and w.get('backstop_bound_usd') == 9.68 and w.get('running_caps_usd') == 14.079, json.dumps(w)[:300]))
    for label, args, needle in (('a second spec write refused', (), 'exists already'),
                                ('a short commit refused', ('8b0e1adb',), 'full 40-character'),
                                ('a bad decision id refused', (COMMIT, 'D1309'), 'decision id')):
        code, text = specs(sm, main, L2 / 'specs', *args)
        out.append((label, code == 2 and needle in text, text))
    lm = load('nd36c_launch.py')
    out.append(('state checks: cap 4.692 and a 206-minute deadline fail; 4.693 at 208.3 holds',
                lm.state_problem({'cap_usd': 4.692, 'start_epoch': 0, 'deadline_epoch': 210 * 60}, 4.693, 207) is not None
                and lm.state_problem({'cap_usd': 4.693, 'start_epoch': 0, 'deadline_epoch': 206 * 60}, 4.693, 207) is not None
                and lm.state_problem({'cap_usd': 4.693, 'start_epoch': 0, 'deadline_epoch': 208.3 * 60}, 4.693, 207) is None, ''))
    sr = t / 'appdata' / 'shimmer_light'
    sr.mkdir(parents=True)
    (sr / 'fake_controls.json').write_text(json.dumps({'seconds': 60, 'cap': {'nd36c-m2': 3.0}}), encoding='utf-8')
    code, text = call(lm, ['wave', '--decision', DECISION] + dry(main, sr, '--spacing-seconds', '1',
                                                                  '--backstop-minutes', '0.15'))
    rec = {m: json.loads((L2 / 'launches' / ('%s.json' % m)).read_text(encoding='utf-8'))
           for m in ('m1', 'm2', 'm3') if (L2 / 'launches' / ('%s.json' % m)).is_file()}
    out.append(('wave: m1 and m3 launched with checks held; m2 (cap cut to 3.0) terminated at once, recorded refused',
                code == 3 and len(rec) == 3 and rec['m1']['result'] == rec['m3']['result'] == 'launched, state checks held'
                and rec['m2']['result'] == 'refused launch, terminated at once' and rec['m2']['terminate_exit'] == 0,
                text[-600:]))
    out.append(('wave: launches at least the spacing apart, in order m1 m2 m3',
                len(rec) == 3 and rec['m2']['launch_epoch'] - rec['m1']['launch_epoch'] >= 0.99
                and rec['m3']['launch_epoch'] - rec['m2']['launch_epoch'] >= 0.99, ''))
    wave = json.loads((L2 / 'launches' / 'WAVE.json').read_text(encoding='utf-8')) \
        if (L2 / 'launches' / 'WAVE.json').is_file() else {}
    out.append(('WAVE.json: backstop at m1 launch + the backstop minutes, its detached process started; the time '
                'and the by-hand command printed',
                abs(wave.get('backstop_epoch', 0) - rec.get('m1', {}).get('launch_epoch', -1) - 9) < 0.01
                and isinstance(wave.get('backstop_pid'), int) and 'money backstop at' in text
                and 'terminate --name <machine>' in text and 'schtasks /create' in text, json.dumps(wave)))
    got = wait_for(L2 / 'launches' / 'BACKSTOP.json', 40)
    bs = json.loads((L2 / 'launches' / 'BACKSTOP.json').read_text(encoding='utf-8')) if got else {}
    names = sorted(e['purpose'] for e in bs.get('terminated', []))
    out.append(('the detached backstop ended m1 and m3 (m2 already ended) and wrote BACKSTOP.json',
                names == ['nd36c-m1', 'nd36c-m3'] and all(e['exit'] == 0 for e in bs['terminated'])
                and len(bs.get('already_ended', [])) == 1, json.dumps(bs)[:400]))
    time.sleep(1.5)
    ended = [d for d in sr.glob('light-*') if (d / 'TERMINATION_VERIFIED.json').is_file()]
    out.append(('every fake machine ended on its terminate request (none ran to its own end)',
                len(ended) == 3 and all('terminate request' in (d / 'TERMINATION_VERIFIED.json').read_text()
                                        for d in ended), [d.name for d in ended]))
    # refusals before any launch (a fresh fixture main each)
    for n, (label, prep, argv, needle) in enumerate((
            ('another decision refused', None, ['launch', '--machine', 'm1', '--decision', 'D-1'], 'records decision'),
            ('a pin off its digest refused', 'pin', ['launch', '--machine', 'm1', '--decision', DECISION], 'pin '),
            ('an existing log refused', 'log', ['launch', '--machine', 'm1', '--decision', DECISION], 'log exists'),
            ('a staged folder of another commit refused', 'staged', ['launch', '--machine', 'm1', '--decision', DECISION],
             'another commit'),
            ('staged prompts over 26,624 tokens refused', 'tokens', ['launch', '--machine', 'm1', '--decision', DECISION],
             'prompt bound'))):
        mn = fake_main(t / ('main%d' % n), commit=('cd' * 20) if prep == 'staged' else COMMIT,
                       tokens_max=26625 if prep == 'tokens' else 7015)
        specs(sm, mn, mn / 'external' / 's05' / 'NEG_DEV36_COHERENT' / 'specs')
        if prep == 'pin':
            p = mn / 'external' / 's05' / 'LIGHT_RUN' / 'install.lock'
            p.write_bytes(p.read_bytes() + b'\n')
        if prep == 'log':
            lg = mn / 'output' / 'light_runs' / 'ND36C_logs' / 'm1.log'
            lg.parent.mkdir(parents=True)
            lg.write_text('', encoding='utf-8')
        code, text = call(lm, argv + dry(mn, t / ('sr%d' % n) / 'shimmer_light'))
        out.append((label, code == 2 and needle in text and not list((t / ('sr%d' % n)).glob('**/state.json')), text))
    for label, argv, needle in (('a live spacing under 60 s refused', ['--spacing-seconds', '10'], '60 s apart'),
                                ('a live backstop over 150 minutes refused', ['--backstop-minutes', '200'], '150')):
        code, text = call(lm, ['wave', '--decision', DECISION, '--main', str(t / 'nowhere')] + argv)
        out.append((label, code == 2 and needle in text, text))
    # relaunch: m3 is not offered an A10 (no state), relaunched once under nd36c-r
    mr = fake_main(t / 'mainr')
    Lr = mr / 'external' / 's05' / 'NEG_DEV36_COHERENT'
    specs(sm, mr, Lr / 'specs')
    srr = t / 'appr' / 'shimmer_light'
    srr.mkdir(parents=True)
    (srr / 'fake_controls.json').write_text(json.dumps({'seconds': 3, 'refuse': {'nd36c-m3': True}}), encoding='utf-8')
    code, text = call(lm, ['launch', '--machine', 'm3', '--decision', DECISION] + dry(mr, srr))
    r3 = json.loads((Lr / 'launches' / 'm3.json').read_text(encoding='utf-8'))
    code2, text2 = call(lm, ['relaunch', '--as', 'm3', '--decision', DECISION] + dry(mr, srr))
    rr = json.loads((Lr / 'launches' / 'relaunch.json').read_text(encoding='utf-8')) \
        if (Lr / 'launches' / 'relaunch.json').is_file() else {}
    out.append(('relaunch: m3 made no machine (no A10); relaunched once as nd36c-r with c07,c08,c09',
                code == 3 and r3['result'] == 'no state.json' and code2 == 0 and rr.get('purpose') == 'nd36c-r'
                and rr.get('items') == ['c07', 'c08', 'c09'] and rr.get('result') == 'launched, state checks held',
                text + text2))
    code3, text3 = call(lm, ['relaunch', '--as', 'm3', '--decision', DECISION] + dry(mr, srr))
    out.append(('a second relaunch refused', code3 == 2 and 'used already' in text3, text3))
    code4, text4 = call(lm, ['relaunch', '--as', 'm1', '--decision', DECISION] + dry(mr, srr))
    out.append(('a relaunch of a machine never launched refused', code4 == 2 and 'never started' in text4, text4))
    # neutralised: the state check off, the cut cap is not terminated
    src = (HERE / 'nd36c_launch.py').read_text(encoding='utf-8')
    neutral = src.replace("        problem = state_problem(state, rule['state_cap_usd_at_least'], "
                          "rule['state_deadline_at_least_minutes_after_start'])\n        rec.update(name=",
                          '        problem = None\n        rec.update(name=')
    mn = fake_main(t / 'mainn')
    specs(sm, mn, mn / 'external' / 's05' / 'NEG_DEV36_COHERENT' / 'specs')
    srn = t / 'appn' / 'shimmer_light'
    srn.mkdir(parents=True)
    (srn / 'fake_controls.json').write_text(json.dumps({'seconds': 2, 'cap': {'nd36c-m1': 3.0}}), encoding='utf-8')
    code, text = call(load('nd36c_launch.py', neutral), ['launch', '--machine', 'm1', '--decision', DECISION] + dry(mn, srn))
    out.append(('neutralised: without the state check a cut cap is recorded launched',
                neutral != src and code == 0 and 'checks held' in text, text))
    time.sleep(3)
    return out


def main():
    with tempfile.TemporaryDirectory(prefix='nd36c_launch_', ignore_cleanup_errors=True) as t:
        out = run(t)
    for label, passed, detail in out:
        print('%s %s%s' % ('PASS' if passed else 'FAIL', label, '' if passed else ' :: %s' % str(detail)[-500:]))
    ok = all(p for _, p, _ in out)
    print('RESULT: %s (%d checks)' % ('PASS' if ok else 'FAIL', len(out)))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
