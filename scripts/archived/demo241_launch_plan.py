"""#241 speed measurement on the demo path (DEMO_PLAN_20261202.md section 4, PLAN_750_20261202.md item 3): four
light_run calls on one gpu_1x_a10 at e9cccd28, timings only. No subcommand but `launch` can spend; `end` only asks
light_run's own watchdog to end this step's machine.

    py -3.12 -X utf8 tools/demo241_launch_plan.py plan
    py -3.12 -X utf8 tools/demo241_launch_plan.py dry [--call N]
    py -3.12 -X utf8 tools/demo241_launch_plan.py money [--reserve 6.59] [--margin 1.5] [--a4-pending N]
    py -3.12 -X utf8 tools/demo241_launch_plan.py launch --call N [--logs DIR]
    py -3.12 -X utf8 tools/demo241_launch_plan.py end [--logs DIR]
    py -3.12 -X utf8 tools/demo241_launch_plan.py report [--logs DIR] [--out FILE]

The calls (one item a call, as a showing would be; one machine; FACTORS-A: one machine type):
  1 cold document   contradoc_val34_03 (BETA_CD_VAL, dev), system mode B3+B1, launch hold 52, --keep-warm
  2 warm document   the same item again, --reuse, --keep-warm
  3 warm negotiation round  NEG_ATT4_LIGHT smoke_qs (attempt 4 smoke chunk, 4 items, 8 prompts) at attempt 4's commit
                    87541262, B1 alone, --component, --keep-warm; only with --decision D-n (v2val_1 material)
  4 warm document   contradoc_val34_01 (dev; 1 Dec reference T175841), --reuse, no --keep-warm: light_run ends it;
                    `--after 2` when call 3 is skipped
The demo document of DEMO_PLAN section 2 is not staged; calls 1 and 2 use DEMO_PLAN section 4's fallback item.
The negotiation items of attempts 2 and 3 (ndev36, dev) are refused by the laptop's reader since 3ce59fbd.

Money: only call 1 passes the guard (a reuse call does not); cap = hold x 1.29/60 x 1.3 x 1.5 = 52 x 0.0419 = 2.1798
USD, guard deadline = launch + cap/1.29 h - 10 min (about 91 min). `money` is PLAN_750 rule (a) on the guard's own
reading, read only: spend + running caps + this cap + attempt 4 chunk machines not yet launched at 4.7795 each + the
guard's overrun for every running machine, this one and those + R + M at most the ceiling (750). Exit 0 fits, 1 not.
Calls 2 to 4 add no cap (the machine is counted at its cap from call 1); before each, `launch` prints the guard
reading for the record and refuses (exit 3) unless the previous call finished on the machine (remote_exit present),
the machine is not ended and its deadline leaves run-minutes + 10 (light_run's reuse_refusal checks the last again).

Records each call writes (light_run): output/light_runs/DEMO241/cN/light-*/light_run_summary.json (timing: package,
launch_request, activation, ssh_ready, upload, remote, download, terminate, total, reused, start_timeout_probed,
stopped_at_deadline, error) and results/provenance.json (stages code, items, weights, frozen, env, run, seconds
each) and results/run_results.json (item, arm, seconds, exit_code). This tool adds LOGS/calls.jsonl (one line a
call: call, start and end epochs, exit). `report` reads those fields only (never an evidence file, reply or label)
and the machine's TERMINATION_VERIFIED.json (billed minutes and cost).
Exit codes: 0 PASS or fits, 1 money does not fit, 2 refused, 3 a warm call's precondition does not hold.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COMMIT = 'e9cccd287d64a628b7b1bc546bc901fdcb00941c'
PIN = ('external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json', '56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3')
LOCK = ('external/s05/LIGHT_RUN/install.lock', '2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38')
LIGHT_RUN = ('tools/loop/light_run.py', 'fd87235dfccf5cd6f4bc53e1cced483e0e75be3a8f92aff811213e6761320bde')
LIGHT_REMOTE = ('tools/loop/light_remote.py', '749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55')
CD = dict(staged='external/s05/BETA_CD_VAL/staged',
          digests=('external/s05/BETA_CD_VAL/staged_digests.json',
                   '36b2953f5b5b8a0a2f96f0a129afb166e6160586076b2ad947cff3aac4062280'),
          passes=('external/s05/BETA_CD_VAL/passes_b1.json',
                  '3ba37325b172943663657c41928d4a07be2e762f1a7be7d68e548658669f922f'))
# The negotiation round: attempt 4's smoke chunk in the QS form (4 items, b1 and system_advice, 8 prompts), the only
# staged negotiation item the laptop's reader admits since attempt 4 changed the advice template (3ce59fbd: attempt 2
# and 3 prompts are refused with "the advice template fills {retrieved} once"). It is v2val_1 material, run at
# attempt 4's form commit; call 3 therefore runs only with a dated decision (--decision D-n), see the draft.
NEG_COMMIT = '87541262f11a53cb367f3015f8b208c9a64a3968'
NEG = dict(staged='external/s05/NEG_ATT4_LIGHT/staged',
           digests=('external/s05/NEG_ATT4_LIGHT/staged/staged_digests.json',
                    'f3ba0cad4bf6850861c8ae0069977673c1ad5b06c47ff7ca9443e86aa153eecc'),
           passes=('external/s05/NEG_ATT4_LIGHT/passes_nval40.json',
                   '72e7077aafbb940d89333c213bb16b00ea4a2e24e135f6c8eb8c69ac9185e8ef'))
COMPONENT = ('#241 speed measurement, negotiation round timing only (D-1188); negotiation advice form, '
             'not the quote-checked composition')
PURPOSE = 'demo241'
TYPES = 'gpu_1x_a10'
HOLD = 52.0
RATE = 1.29
FORECAST_FACTOR = 1.3
CAP_FACTOR = 1.5
RESERVE_MINUTES = 10
OUT = 'output/light_runs/DEMO241'
LOGS = 'output/light_runs/DEMO241_logs'
CALLS = {
    1: dict(label='cold document', kind='document', src=CD, commit=COMMIT, item='contradoc_val34_03', arms='B3,B1', component=None,
            keep_warm=True, reuse=False, run=30.0, item_minutes=15.0, target_minutes=8.0),
    2: dict(label='warm document', kind='document', src=CD, commit=COMMIT, item='contradoc_val34_03', arms='B3,B1', component=None,
            keep_warm=True, reuse=True, run=12.0, item_minutes=10.0, target_minutes=8.0),
    3: dict(label='warm negotiation round', kind='negotiation', src=NEG, commit=NEG_COMMIT, item='smoke_qs', arms='B1',
            component=COMPONENT, keep_warm=True, reuse=True, run=30.0, item_minutes=25.0, target_minutes=20.0),
    4: dict(label='warm document', kind='document', src=CD, commit=COMMIT, item='contradoc_val34_01', arms='B3,B1', component=None,
            keep_warm=False, reuse=True, run=12.0, item_minutes=10.0, target_minutes=8.0),
}
# Attempt 4 (NAT4_RUN_ORDER_20261202, nat4_wave.py): ten chunk machines negatt4-h01..h10 at hold 114, cap 4.7795.
A4_CHUNKS = ['negatt4-h%02d' % k for k in range(1, 11)]
A4_CAP = 4.7795
RESERVE = 6.59
MARGIN = 1.5
# The 1 Dec 2026 cold launches (DEMO_PLAN section 1, PLAN_750 item 3): printed beside the one cold reading.
COLD_REFERENCE = 'the 33 cold launches of 1 Dec 2026: start-up 430 to 1,030 s, median 580 s'
REFERENCE_RUNS = {'contradoc_val34_01': ('light-20261201T175841-e9cccd28', 'B3 216.7 s, B1 55.0 s (cold machine)'),
                  'smoke_qs': ('light-20261202T181214-87541262', 'B1 967.6 s (attempt 4 smoke, cold machine)')}
GUARDS = {'args': True, 'money': True, 'warm': True, 'pins': True}


def cap_usd(hold=HOLD):
    return hold / 60 * RATE * FORECAST_FACTOR * CAP_FACTOR


def deadline_minutes(hold=HOLD):
    return cap_usd(hold) / RATE * 60 - RESERVE_MINUTES


def out_dir(call):
    return OUT + '/c%d' % call


def argv(call, warm_name=None):
    c = CALLS[call]
    a = ['--commit', c['commit'], '--pin', PIN[0], '--install-lock', LOCK[0], '--staged', c['src']['staged'],
         '--items', c['item'], '--b1-passes', c['src']['passes'][0], '--arms', c['arms']]
    if c['component']:
        a += ['--component', c['component']]
    a += ['--purpose', PURPOSE, '--types', TYPES]
    if c['reuse']:
        a += ['--reuse', warm_name or 'WARM_NAME']
    else:
        a += ['--hold-minutes', '%g' % HOLD]
    a += ['--run-minutes', '%g' % c['run'], '--item-minutes', '%g' % c['item_minutes']]
    if c['keep_warm']:
        a += ['--keep-warm']
    return a + ['--out', out_dir(call)]


def run_parser():
    """light_run.py's `run` options, the same names and defaults (tools/loop/light_run.py main)."""
    r = argparse.ArgumentParser(prog='demo241 dry', add_help=False)
    for name in ('--commit', '--pin', '--install-lock', '--items'):
        r.add_argument(name, required=True)
    for name in ('--staged', '--sealed-set', '--session', '--b1-passes', '--arms', '--component', '--frozen-baseline',
                 '--reuse', '--out'):
        r.add_argument(name, default=None)
    r.add_argument('--purpose', default='light-dev')
    r.add_argument('--types', default='gpu_1x_a10')
    r.add_argument('--hold-minutes', type=float, default=120)
    r.add_argument('--run-minutes', type=float, default=100)
    r.add_argument('--item-minutes', type=float, default=40)
    r.add_argument('--keep-warm', action='store_true')
    return r


def args_problem(call, ns):
    """None when the call's arguments are the declared layout, else the first difference."""
    if not GUARDS['args']:
        return None
    if call not in CALLS:
        return 'call %r is not 1 to 4' % call
    c = CALLS[call]
    checks = [
        (ns.commit == c['commit'], 'commit is not %s' % c['commit']),
        (ns.items == c['item'], 'item is not %s' % c['item']),
        (ns.arms == c['arms'], 'arms are not %s' % c['arms']),
        (ns.component == c['component'], 'component reason differs'),
        ((ns.staged or '').replace('\\', '/') == c['src']['staged'], 'staged is not %s' % c['src']['staged']),
        ((ns.b1_passes or '').replace('\\', '/') == c['src']['passes'][0], 'b1 passes differ'),
        (ns.purpose == PURPOSE and ns.types == TYPES, 'purpose or type differs'),
        (ns.run_minutes == c['run'] and ns.item_minutes == c['item_minutes'], 'run or item minutes differ'),
        (ns.keep_warm == c['keep_warm'], 'keep-warm is %s for call %d' % (c['keep_warm'], call)),
        (bool(ns.reuse) == c['reuse'], 'reuse is %s for call %d' % (c['reuse'], call)),
        (c['reuse'] or ns.hold_minutes == HOLD, 'hold minutes are not %g' % HOLD),
        (not ns.sealed_set and not ns.session and ns.frozen_baseline is None, 'a staged development run only'),
        ((ns.out or '').replace('\\', '/') == out_dir(call), 'out is not %s' % out_dir(call)),
        (call != 4 or not ns.keep_warm, 'the last call runs without --keep-warm'),
    ]
    for ok, message in checks:
        if not ok:
            return message
    return None


def sha_file(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def read_json(path):
    with open(path, 'rb') as handle:
        return json.loads(handle.read().decode('utf-8'))


def pins_problem(root=ROOT):
    if not GUARDS['pins']:
        return None
    for path, digest in (PIN, LOCK, LIGHT_RUN, LIGHT_REMOTE, CD['digests'], CD['passes'], NEG['digests'], NEG['passes']):
        full = os.path.join(root, *path.split('/'))
        if not os.path.isfile(full) or sha_file(full) != digest:
            return '%s SHA-256 is not %s' % (path, digest[:8])
    return None


# ---- money ------------------------------------------------------------------------------------------------

def overrun_each(rate=RATE):
    for p in (os.path.join(ROOT, 'tools', 'loop'), os.path.join(ROOT, 'tools')):
        if p not in sys.path:
            sys.path.insert(0, p)
    import instance_reaper
    return rate * (instance_reaper.REAPER_PERIOD_SECONDS + instance_reaper.REAPER_MARGIN_SECONDS) / 3600


def a4_pending(intents):
    return [p for p in A4_CHUNKS if p not in intents]


def money(reading, intents, reserve=RESERVE, margin=MARGIN, each=None, pending=None):
    """(fits, line, figures) for call 1. reading: (spend, running records, running caps, ceiling)."""
    spend, running, caps, ceiling = reading
    each = overrun_each() if each is None else each
    pend = len(a4_pending(intents)) if pending is None else pending
    cap = cap_usd()
    overrun = (len(running) + 1 + pend) * each
    total = spend + caps + cap + pend * A4_CAP + overrun + reserve + margin
    stamp = time.strftime('%Y-%m-%d %H:%M:%S %z')
    demo_running = [r for r in running if str(r.get('purpose') or '') == PURPOSE]
    line = ('money %s: spend %.2f, running %d (caps %.2f); #241 cap %.4f (hold %g x 0.0419); attempt 4 chunk machines '
            'not launched %d at %.4f (%.2f); overrun %.2f; R %.2f, M %.2f; rule (a) %.2f against %.0f'
            % (stamp, spend, len(running), caps, cap, HOLD, pend, A4_CAP, pend * A4_CAP, overrun, reserve, margin,
               total, ceiling))
    figures = dict(spend=spend, running=len(running), running_caps=caps, cap=cap, a4_pending=pend, overrun=overrun,
                   total=total, ceiling=ceiling)
    if GUARDS['money'] and demo_running:
        return False, line + ': a demo241 machine is running already: not launched', figures
    if total <= ceiling + 1e-9 or not GUARDS['money']:
        return True, line + ': fits', figures
    return False, line + ': does NOT fit (%.2f over); not launched' % (total - ceiling), figures


def live_reading():
    for p in (os.path.join(ROOT, 'tools', 'loop'), os.path.join(ROOT, 'tools')):
        if p not in sys.path:
            sys.path.insert(0, p)
    import cd_fresh_launch_gate as gate
    rows = gate.ledger_rows()
    intents = [str(r.get('purpose') or '') for r in rows if r.get('event') == 'launch_intent']
    return gate.reading(), intents


# ---- the warm machine --------------------------------------------------------------------------------------

def state_root():
    return os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~'), 'shimmer_light')


def call_summary(call, root=ROOT):
    """The one light_run_summary.json of a call, or None."""
    found = sorted(glob.glob(os.path.join(root, *out_dir(call).split('/'), 'light-*', 'light_run_summary.json')))
    return read_json(found[-1]) if found else None


def warm_problem(call, root=ROOT, states=None, now=None, after=None):
    """(None, warm name) when call N > 1 may run after call `after` (default N - 1), else (reason, None)."""
    after = call - 1 if after is None else after
    if not GUARDS['warm']:
        s = call_summary(1, root) or {}
        return None, (s.get('machine') or {}).get('name')
    if not 1 <= after < call:
        return 'call %d cannot follow call %d' % (call, after), None
    prev = call_summary(after, root)
    if prev is None:
        return 'call %d left no light_run_summary.json' % after, None
    if prev.get('remote_exit') is None:
        return 'call %d did not finish on the machine (remote_exit absent): no further call' % after, None
    first = call_summary(1, root) or {}
    name = (first.get('machine') or {}).get('name')
    if not name or not first.get('kept_warm'):
        return 'call 1 names no kept-warm machine', None
    folder = os.path.join(states or state_root(), name)
    if not os.path.isfile(os.path.join(folder, 'state.json')):
        return 'no state for %s on this laptop' % name, None
    if os.path.exists(os.path.join(folder, 'TERMINATION_VERIFIED.json')) or os.path.exists(os.path.join(folder, 'TERMINATE_REQUEST')):
        return 'machine %s is ended or ending' % name, None
    left = (read_json(os.path.join(folder, 'state.json'))['deadline_epoch'] - (now or time.time())) / 60
    need = CALLS[call]['run'] + RESERVE_MINUTES
    if left < need:
        return 'machine %s has %.0f minutes to its deadline; call %d needs %.0f' % (name, left, call, need), None
    if os.path.isdir(os.path.join(root, *out_dir(call).split('/'))) and call_summary(call, root) is not None:
        return 'call %d has run already' % call, None
    return None, name


def demo_states(states=None):
    """The state folders of this step's machines (purpose demo241) that are not verified ended."""
    base = states or state_root()
    found = []
    for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        path = os.path.join(base, name, 'state.json')
        if os.path.isfile(path) and read_json(path).get('purpose') == PURPOSE \
                and not os.path.exists(os.path.join(base, name, 'TERMINATION_VERIFIED.json')):
            found.append(name)
    return found


# ---- dry, launch, end --------------------------------------------------------------------------------------

def light_run_module():
    for p in (os.path.join(ROOT, 'tools', 'loop'), os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'scripts')):
        if p not in sys.path:
            sys.path.insert(0, p)
    import light_run
    return light_run


def command_dry(call):
    ns = run_parser().parse_args(argv(call, 'dry-warm'))
    problem = args_problem(call, ns) or pins_problem()
    if problem:
        print('REFUSED: call %d: %s' % (call, problem))
        return 2
    L = light_run_module()
    try:
        L.shimmer_system.boot()
        arms, _ = L.system_decision(ns.arms, None, ns.frozen_baseline, ns.component)
        L.guard.require_purpose(ns.purpose)
        commit = L.git('rev-parse', '--verify', ns.commit + '^{commit}').decode().strip()
        arms, system = L.system_decision(','.join(arms), commit, ns.frozen_baseline, ns.component)
        pin_bytes = open(os.path.join(ROOT, ns.pin), 'rb').read()
        pin = json.loads(pin_bytes)
        if sha_file(os.path.join(ROOT, ns.install_lock)) != pin['install_lock_sha256']:
            raise L.LightRefusal('The install lock differs from the pin')
        code_files, code_archive = L.code_package(commit)
        problem = L.decoding_refusal(code_files, pin)
        if problem:
            raise L.LightRefusal(problem)
        passes = L.read(os.path.join(ROOT, ns.b1_passes))
        rows, payload = L.item_list(os.path.join(ROOT, ns.staged), [ns.items], passes, arms)
        items_archive = L.deterministic_tar(payload)
        machine = dict(instance_type='dry', region='dry', hourly_rate=0, name='dry', candidate=None)
        plan = L.make_plan('dry-demo241-c%d' % call, commit, code_files, code_archive, ns.staged, rows, items_archive,
                           pin_bytes, arms, passes, L.filesystem_record(), machine, ns.item_minutes * 60, system=system)
    except (L.LightRefusal, L.guard.GuardRefusal) as exc:
        print('REFUSED: call %d: %s' % (call, exc))
        return 2
    print('call %d dry plan PASS: %s; commit %s arms %s mode %s; item %s; code archive %s (%d files); items list %s; '
          'run %g item %g%s' % (call, CALLS[call]['label'], commit[:8], ','.join(arms), system.get('mode'), ns.items,
                                plan['code']['archive_sha256'][:12], len(code_files), plan['items']['list_sha256'][:12],
                                ns.run_minutes, ns.item_minutes, '' if CALLS[call]['reuse'] else
                                '; hold %g, guard forecast %.4f, cap %.4f USD' % (HOLD, L.guard.forecast_usd(HOLD, RATE),
                                                                                cap_usd())))
    return 0


def log_call(logs, row):
    os.makedirs(logs, exist_ok=True)
    with open(os.path.join(logs, 'calls.jsonl'), 'a', encoding='utf-8') as stream:
        stream.write(json.dumps(row, sort_keys=True) + '\n')


def command_launch(call, logs, runner=subprocess.run, dry=command_dry, reading=None, warm=warm_problem, after=None,
                   decision=None, root=ROOT):
    if call not in CALLS:
        print('REFUSED: call %r is not 1 to 4' % call)
        return 2
    if call == 3 and GUARDS['args'] and not re.fullmatch(r'D-\d+', decision or ''):
        print('REFUSED: call 3 runs v2val_1 smoke material at attempt 4\'s commit: it needs the dated decision '
              '(--decision D-n); without one the sequence skips it and call 4 follows call 2 (--after 2)')
        return 2
    warm_name = None
    if call == 1:
        if call_summary(1, root) is not None or os.path.exists(os.path.join(logs, 'c1.started')):
            print('REFUSED: call 1 was started already (one cold launch only)')
            return 2
        (r, intents) = reading or live_reading()
        fits, line, _ = money(r, intents)
        print(line)
        if not fits:
            return 1
    else:
        problem, warm_name = warm(call, after=after)
        if reading is None:
            try:
                r, _ = live_reading()
                print('guard reading before call %d (no new cap; the machine is counted at %.4f): spend %.2f, running '
                      '%d, caps %.2f' % (call, cap_usd(), r[0], len(r[1]), r[2]))
            except Exception as exc:   # the reading is a record here, not the decision
                print('guard reading before call %d not read: %s' % (call, type(exc).__name__))
        if problem:
            print('STOP before call %d: %s' % (call, problem))
            log_call(logs, dict(call=call, refused=problem, epoch=time.time()))
            return 3
    if dry(call) != 0:
        print('call %d: the dry plan failed: not launched' % call)
        return 2
    if call == 1:
        os.makedirs(logs, exist_ok=True)
        open(os.path.join(logs, 'c1.started'), 'w').close()
    cmd = [sys.executable, '-X', 'utf8', '-u', os.path.join(ROOT, 'tools', 'loop', 'light_run.py'), 'run'] + argv(call, warm_name)
    begin = time.time()
    with open(os.path.join(logs, 'c%d.log' % call), 'a', encoding='utf-8') as log:
        code = runner(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
    log_call(logs, dict(call=call, label=CALLS[call]['label'], item=CALLS[call]['item'], begin_epoch=begin,
                        end_epoch=time.time(), exit=code, warm=warm_name, after=after, decision=decision))
    print('call %d exit %d' % (call, code))
    return code


def command_end(logs, runner=subprocess.run, states=None, wait=600, sleep=time.sleep):
    """Asks light_run's watchdog to end every demo241 machine not verified ended; waits for the verification."""
    base = states or state_root()
    names = demo_states(base)
    for name in names:
        if not os.path.exists(os.path.join(base, name, 'TERMINATE_REQUEST')):
            runner([sys.executable, '-X', 'utf8', os.path.join(ROOT, 'tools', 'loop', 'light_run.py'), 'terminate',
                    '--name', name], cwd=ROOT)
    t = time.time()
    while demo_states(base) and time.time() - t < wait:
        sleep(5)
    left = demo_states(base)
    for name in names:
        path = os.path.join(base, name, 'TERMINATION_VERIFIED.json')
        if os.path.isfile(path):
            v = read_json(path)
            print('ended %s: %s minutes, %.4f USD' % (name, v.get('minutes'), v.get('cost_usd') or 0))
    if left:
        print('NOT verified ended yet: %s (the watchdog and the reaper end them at the deadline)' % ', '.join(left))
        return 2
    print('no demo241 machine left running' if not names else 'all demo241 machines verified ended')
    return 0


# ---- report (timings only) -----------------------------------------------------------------------------------

def call_timing(call, root=ROOT):
    """Timing fields of one call: the summary's timing, provenance stage seconds, run_results seconds."""
    found = sorted(glob.glob(os.path.join(root, *out_dir(call).split('/'), 'light-*', 'light_run_summary.json')))
    if not found:
        return None
    folder = os.path.dirname(found[-1])
    s = read_json(found[-1])
    t = s.get('timing') or {}
    stages, arms = {}, []
    prov = os.path.join(folder, 'results', 'provenance.json')
    if os.path.isfile(prov):
        stages = {r['stage']: r['seconds'] for r in read_json(prov).get('stages') or []}
    rr = os.path.join(folder, 'results', 'run_results.json')
    if os.path.isfile(rr):
        arms = [dict(arm=r['arm'], seconds=r['seconds'], exit_code=r['exit_code']) for r in read_json(rr)]
    setup = sum(v for k, v in stages.items() if k != 'run')
    laptop = sum(t.get(k) or 0 for k in ('package', 'launch_request', 'activation', 'ssh_ready', 'upload'))
    total = t.get('total')
    result = None if total is None else total - (t.get('terminate') or 0)
    return dict(call=call, run_id=s.get('run_id'), remote_exit=s.get('remote_exit'), reused=bool(t.get('reused')),
                machine=(s.get('machine') or {}).get('name'), timing={k: t.get(k) for k in sorted(t)}, stages=stages,
                arms=arms, startup_s=round(laptop + setup, 1), run_stage_s=stages.get('run'),
                click_to_result_s=None if result is None else round(result, 1), terminate_s=t.get('terminate'))


def verdict(seconds, target_minutes):
    if seconds is None:
        return 'no result'
    gap = seconds / 60 - target_minutes
    return ('within (%.1f min under)' % -gap) if gap <= 0 else ('over by %.1f min' % gap)


def report(root=ROOT, states=None):
    lines = ['# #241 speed measurement on the demo path: timings', '',
             'One gpu_1x_a10; commit %s (call 3 at %s, a recorded factor); light_run %s. Timings only: no reply, label '
             'or score read.' % (COMMIT[:8], NEG_COMMIT[:8], LIGHT_RUN[1][:8]),
             'Targets (Seckin, 2 Dec 2026 17:54, G-20261202-1755): short document check 8 min, negotiation round 20 min.',
             '', '| Call | What | Item | Click to result | Target | Against target | Start-up | Run stage | Arms (s) | Exit |',
             '|---|---|---|---|---|---|---|---|---|---|']
    rows, name = [], None
    for call in sorted(CALLS):
        c, t = CALLS[call], call_timing(call, root)
        rows.append(t)
        if t is None:
            lines.append('| %d | %s | %s | not run | %g min | no result | | | | |' % (call, c['label'], c['item'], c['target_minutes']))
            continue
        name = name or t['machine']
        arms = ', '.join('%s %.0f' % (a['arm'], a['seconds']) for a in t['arms'])
        res = t['click_to_result_s']
        lines.append('| %d | %s | %s | %s | %g min | %s | %.0f s | %s | %s | %s |' % (
            call, c['label'], c['item'], 'none' if res is None else '%.0f s (%.1f min)' % (res, res / 60),
            c['target_minutes'], verdict(res, c['target_minutes']), t['startup_s'],
            'none' if t['run_stage_s'] is None else '%.0f s' % t['run_stage_s'], arms or 'none', t['remote_exit']))
    lines += ['', 'Cold start-up (call 1) is one reading: %s, beside %s; no comparison is claimed from one reading.'
              % ('%.0f s' % rows[0]['startup_s'] if rows[0] else 'not measured', COLD_REFERENCE)]
    for item, (run_id, text) in sorted(REFERENCE_RUNS.items()):
        lines.append('1 Dec reference for %s at e9cccd28: %s, %s.' % (item, run_id, text))
    lines.append('Click to result = light_run total minus the termination wait (the last call waits for it); start-up = '
                 'package, launch request, activation, ssh, upload and the machine stages before the run stage.')
    billed = None
    if name:
        path = os.path.join(states or state_root(), name, 'TERMINATION_VERIFIED.json')
        if os.path.isfile(path):
            v = read_json(path)
            billed = v
            lines.append('Billed: machine %s, %s minutes, %.4f USD (cap %.4f).' % (name, v.get('minutes'), v.get('cost_usd') or 0, cap_usd()))
        else:
            lines.append('Billed: machine %s not verified ended yet.' % name)
    return '\n'.join(lines) + '\n', dict(calls=rows, billed=billed)


def command_plan():
    for call in sorted(CALLS):
        c = CALLS[call]
        print('call %d %s: py -3.12 -X utf8 -u tools/loop/light_run.py run %s' % (call, c['label'], ' '.join(
            '"%s"' % x if ' ' in x else x for x in argv(call))))
    print('cap %.4f USD (hold %g x 0.0419 = %.4f); forecast %.4f; guard deadline %.1f min after launch; kept-warm worst '
          '(cap - 0.22) %.2f; expected about 44 min billed, %.2f USD (about 27 min, %.2f USD, without call 3)'
          % (cap_usd(), HOLD, HOLD * 0.0419, HOLD / 60 * RATE * FORECAST_FACTOR, deadline_minutes(),
             cap_usd() - 10 / 60 * RATE, 44 / 60 * RATE, 27 / 60 * RATE))
    return 0


def main(argv_in=None):
    ap = argparse.ArgumentParser(prog='demo241_launch_plan.py')
    sub = ap.add_subparsers(dest='command', required=True)
    sub.add_parser('plan')
    d = sub.add_parser('dry')
    d.add_argument('--call', type=int, default=None)
    m = sub.add_parser('money')
    m.add_argument('--reserve', type=float, default=RESERVE)
    m.add_argument('--margin', type=float, default=MARGIN)
    m.add_argument('--a4-pending', type=int, default=None)
    la = sub.add_parser('launch')
    la.add_argument('--call', type=int, required=True)
    la.add_argument('--logs', default=LOGS)
    la.add_argument('--after', type=int, default=None, help='the call this warm call follows (default N - 1)')
    la.add_argument('--decision', default=None, help='call 3 only: the dated decision admitting it (D-n)')
    e = sub.add_parser('end')
    e.add_argument('--logs', default=LOGS)
    r = sub.add_parser('report')
    r.add_argument('--logs', default=LOGS)
    r.add_argument('--out', default=None)
    a = ap.parse_args(argv_in)
    if a.command == 'plan':
        return command_plan()
    if a.command == 'dry':
        return max(command_dry(c) for c in ([a.call] if a.call else sorted(CALLS)))
    if a.command == 'money':
        reading, intents = live_reading()
        fits, line, _ = money(reading, intents, a.reserve, a.margin, pending=a.a4_pending)
        print(line)
        return 0 if fits else 1
    if a.command == 'launch':
        return command_launch(a.call, a.logs, after=a.after, decision=a.decision)
    if a.command == 'end':
        return command_end(a.logs)
    text, data = report()
    print(text)
    if a.out:
        with open(a.out, 'w', encoding='utf-8') as stream:
            stream.write(text)
        with open(os.path.splitext(a.out)[0] + '.json', 'w', encoding='utf-8') as stream:
            json.dump(data, stream, indent=1, sort_keys=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
