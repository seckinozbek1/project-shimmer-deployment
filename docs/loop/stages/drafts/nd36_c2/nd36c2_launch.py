"""Launcher of the dev36 C2 rerun (P26). Generalised from C1's nd36c_launch.py: the machines, their items, hold, cap
and state checks come from the specs nd36c2_specs.py wrote from nd36c2_plan.py's PLAN.json (up to 5 machines, D-1327);
waves of at most 3 requested together, the next wave 60 s later (rule 27); a machine held back for the causal
validation is a "late" machine launched by hand when its slot is free; rule 32: the smoke light item runs first on one
machine and nd36c2_smoke.py gate writes records/SMOKE_GATE.json (PASS, this commit), without which no wave starts.

    py -3.12 -X utf8 nd36c2_launch.py guard
    py -3.12 -X utf8 nd36c2_launch.py launch --machine smoke --decision D-NNNN     the rule 32 smoke (1 machine)
    py -3.12 -X utf8 nd36c2_launch.py wave --decision D-NNNN [--specs DIR]         waves of the plan, backstop
    py -3.12 -X utf8 nd36c2_launch.py launch --machine m5 --decision D-NNNN        a late machine (causal slot free)
    py -3.12 -X utf8 nd36c2_launch.py relaunch --as m2 --decision D-NNNN           the one relaunch slot
    py -3.12 -X utf8 nd36c2_launch.py check-state --machine m1                     the state.json check again
    py -3.12 -X utf8 nd36c2_launch.py backstop [--now]                             money backstop (waits for its time)

Before every launch: the spec's decision equals --decision, the five pins hold their SHA-256, staged_digests.json
names the spec's commit and a largest prompt at or under 32,768 minus the spec's allowance, the log is absent, (a
machine of the wave) SMOKE_GATE.json is PASS for this commit, and the guard reading (read only) is printed. After it:
the machine's state.json must show cap_usd and a deadline at least the spec's launch_record_checks, else
`light_run.py terminate --name <name>` at once and the launch is recorded refused. Records (exclusive create) go to
--records: <machine>.json per launch, WAVE.json (first launch time, backstop time), BACKSTOP.json.

Money backstop: at the first wave launch + the plan's backstop minutes every nd36c2 machine still running is ended with
`light_run.py terminate --name <name>`; a late machine is refused when its planned end would pass that time.

--dry-run (fixtures only): --main is a fixture main folder, --fake-light-run a stand-in for light_run.py (no network,
no provider), the guard reading is not taken, --state-root and the spacing and backstop times are the fixture's;
--skip-smoke-gate only with --dry-run.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
L2 = MAIN / 'external' / 's05' / 'NEG_DEV36_C2'
CAP_MIN = 0.0                   # the checks come from each spec's launch_record_checks
DEADLINE_MIN_MINUTES = 0
CONTEXT = 32768
SPACING_SECONDS = 60            # between waves (rule 27)
WITHIN_WAVE_SECONDS = 5         # between the (at most 3) requests of one wave
WAVE_SIZE = 3
STATE_WAIT_SECONDS = 240
DETACHED = 0x00000008 | 0x00000200 | 0x08000000   # DETACHED_PROCESS | NEW_PROCESS_GROUP | CREATE_NO_WINDOW


class Refused(Exception):
    pass


def need(cond, why):
    if not cond:
        raise Refused(why)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def now_text(epoch=None):
    t = dt.datetime.fromtimestamp(epoch if epoch is not None else time.time()).astimezone()
    return t.strftime('%Y-%m-%d %H:%M:%S %z')


def write_new(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(value, indent=1, sort_keys=True) + '\n')


class Ctx:
    def __init__(self, a):
        self.a = a
        self.main = Path(a.main)
        self.light = Path(a.light_dir) if a.light_dir else self.main / 'external' / 's05' / 'NEG_DEV36_C2'
        self.specs = Path(a.specs) if a.specs else self.light / 'specs'
        self.records = Path(a.records) if a.records else self.light / 'launches'
        self.dry = a.dry_run
        base = os.environ.get('LOCALAPPDATA') or str(Path.home())
        self.state_root = Path(a.state_root) if a.state_root else Path(base) / 'shimmer_light'
        self.light_run = self.main / 'tools' / 'loop' / 'light_run.py'
        if self.dry:
            need(a.fake_light_run and a.state_root, '--dry-run needs --fake-light-run and --state-root')
        else:
            need(not a.fake_light_run, '--fake-light-run is for --dry-run only')
            need(a.spacing_seconds is None or a.spacing_seconds >= SPACING_SECONDS, 'launches stay 60 s apart')
            need(a.backstop_minutes is None, 'a live run takes the backstop minutes from the plan (WAVE.json)')
            need(not a.skip_smoke_gate, '--skip-smoke-gate is for --dry-run only')
        self.spacing = a.spacing_seconds if a.spacing_seconds is not None else SPACING_SECONDS
        self.backstop_minutes = a.backstop_minutes
        self.within_wave = a.within_wave_seconds
        self.state_wait = a.state_wait_seconds

    def command(self, argv):
        """The spec's argv, or in a dry run the same arguments to the fake light_run under this Python."""
        if not self.dry:
            return list(argv)
        k = argv.index(str(self.light_run))
        return [sys.executable, '-X', 'utf8', '-u', str(self.a.fake_light_run)] + list(argv[k + 1:])

    def env(self):
        env = dict(os.environ)
        if self.dry:
            env['LOCALAPPDATA'] = str(self.state_root.parent)
            env['ND36C2_FAKE_STATE_ROOT'] = str(self.state_root)
        return env

    def terminate_cmd(self, name):
        if self.dry:
            return [sys.executable, '-X', 'utf8', str(self.a.fake_light_run), 'terminate', '--name', name]
        return ['py', '-3.12', '-X', 'utf8', '-u', str(self.light_run), 'terminate', '--name', name]


def guard_reading(ctx):
    if ctx.dry:
        return 'guard: not read (dry run)'
    sys.path[:0] = [str(ctx.main / 'tools'), str(ctx.main / 'tools' / 'loop'), str(ctx.main / 'scripts')]
    import loop_budget_guard as g
    s, r, c, _rows = g.ledger_state(g.reaper_ledgers(), time.time())
    L = g.read_spend_limits()
    return 'guard: spend %.2f running %d caps %.2f ceiling %s max %s; running %s' % (
        s, len(r), c, L.get('remaining_ceiling_usd'), L.get('max_running_machines'),
        [x.get('instance_name') for x in r])


def load_spec(ctx, name, decision):
    path = ctx.specs / ('ND36C2_%s.json' % name)
    need(path.is_file(), 'no spec %s' % path)
    spec = json.loads(path.read_text(encoding='utf-8'))
    need(spec.get('schema') == 'nd36c2-launch-spec-v1', '%s is not an nd36c2 launch spec' % path.name)
    need(spec.get('decision') == decision, 'the spec records decision %s, not %s' % (spec.get('decision'), decision))
    return spec


def check_before(ctx, spec):
    for rel, want in sorted(spec['pins_sha256'].items()):
        p = ctx.main / rel
        need(p.is_file() and sha(p) == want, 'pin %s is not its SHA-256 (%s...)' % (rel, want[:8]))
    staged = ctx.light / 'staged' / 'staged_digests.json'
    need(staged.is_file(), 'no staged_digests.json: stage first')
    rec = json.loads(staged.read_text(encoding='utf-8'))
    need(rec.get('code_head') == spec['commit'], 'the staged folder was built at another commit than the spec\'s')
    new = spec['new_tokens']
    need(isinstance(rec.get('tokens_max'), int) and rec['tokens_max'] <= CONTEXT - new and rec.get('max_new_tokens') == new,
         'the staged prompts are over the %d-token prompt bound or not under the %d allowance' % (CONTEXT - new, new))
    if spec['items'] != ['MACHINE_ITEMS']:
        need(all(i in rec.get('items', {}) for i in spec['items']), 'the staged folder lacks a light item of the spec')
    need(not Path(spec['log']).exists(), 'refused: log exists %s (a machine launches once)' % spec['log'])
    if spec['machine'] != 'smoke' and not ctx.a.skip_smoke_gate:
        gate = ctx.records / 'SMOKE_GATE.json'
        need(gate.is_file(), 'rule 32: no SMOKE_GATE.json: run the smoke and nd36c2_smoke.py gate first')
        g = json.loads(gate.read_text(encoding='utf-8'))
        need(g.get('status') == 'PASS' and g.get('commit') == spec['commit'],
             'rule 32: SMOKE_GATE.json is not PASS for this commit')


def find_state(ctx, purpose, since):
    """The newest light-* state.json with this purpose started at or after `since` (minus 5 s), or None."""
    best = None
    if not ctx.state_root.is_dir():
        return None
    for d in ctx.state_root.glob('light-*'):
        f = d / 'state.json'
        try:
            s = json.loads(f.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if s.get('purpose') == purpose and float(s.get('start_epoch', 0)) >= since - 5:
            if best is None or s['start_epoch'] > best['start_epoch']:
                best = s
    return best


def state_problem(state, cap_min=CAP_MIN, deadline_min=DEADLINE_MIN_MINUTES):
    cap = float(state.get('cap_usd') or 0)
    room = (float(state['deadline_epoch']) - float(state['start_epoch'])) / 60
    if cap + 1e-9 < cap_min:
        return 'cap_usd %.3f under %.3f' % (cap, cap_min)
    if room + 1e-9 < deadline_min:
        return 'deadline %.1f minutes after start, under %d' % (room, deadline_min)
    return None


def terminate(ctx, name):
    done = subprocess.run(ctx.terminate_cmd(name), capture_output=True, text=True, env=ctx.env(), cwd=str(ctx.main),
                          stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    return done.returncode, ((done.stdout or '') + (done.stderr or '')).strip().splitlines()[-1:] or ['']


def launch_one(ctx, spec, record_name, sleep=time.sleep):
    check_before(ctx, spec)
    print(guard_reading(ctx), flush=True)
    log = Path(spec['log'])
    log.parent.mkdir(parents=True, exist_ok=True)
    f = open(log, 'xb')
    t0 = time.time()
    p = subprocess.Popen(ctx.command(spec['argv']), cwd=str(ctx.main), stdout=f, stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, env=ctx.env(), creationflags=DETACHED)
    f.close()
    print('%s pid %d started %s' % (record_name, p.pid, now_text(t0)), flush=True)
    rec = {'machine': record_name, 'purpose': spec['purpose'], 'items': spec['items'], 'pid': p.pid,
           'launch_epoch': t0, 'launch_time': now_text(t0), 'log': str(log), 'commit': spec['commit'],
           'decision': spec['decision']}
    state = None
    while time.time() - t0 < ctx.state_wait:
        state = find_state(ctx, spec['purpose'], t0)
        if state is not None or p.poll() is not None:
            state = state or find_state(ctx, spec['purpose'], t0)
            break
        sleep(2)
    if state is None:
        rec.update(result='no state.json', exit=p.poll(),
                   note='no machine state within %d s (the guard or light_run refused before a launch, or it is slow); '
                        'read the log\'s last line and run check-state' % ctx.state_wait)
    else:
        rule = spec['launch_record_checks']
        problem = state_problem(state, rule['state_cap_usd_at_least'], rule['state_deadline_at_least_minutes_after_start'])
        rec.update(name=state['name'], cap_usd=state['cap_usd'], start_epoch=state['start_epoch'],
                   deadline_epoch=state['deadline_epoch'],
                   deadline_minutes=round((state['deadline_epoch'] - state['start_epoch']) / 60, 1))
        if problem:
            rc, last = terminate(ctx, state['name'])
            rec.update(result='refused launch, terminated at once', problem=problem, terminate_exit=rc,
                       terminate_last=last[0][:200])
        else:
            rec.update(result='launched, state checks held')
    write_new(ctx.records / ('%s.json' % record_name), rec)
    print('%s: %s%s' % (record_name, rec['result'], (' (%s)' % rec['problem']) if rec.get('problem') else ''),
          flush=True)
    return rec


def backstop_line(ctx, epoch):
    cmd = 'py -3.12 -X utf8 "%s" backstop --now' % Path(__file__).resolve()
    when = dt.datetime.fromtimestamp(epoch).astimezone()
    return ('money backstop at %s: %s\n  by hand, per machine still running: py -3.12 -X utf8 -u "%s" terminate '
            '--name <machine>\n  as a one-time task: schtasks /create /tn ShimmerND36C2Backstop /sc once /sd %s /st %s '
            '/tr "%s"' % (now_text(epoch), cmd, ctx.light_run, when.strftime('%d/%m/%Y'), when.strftime('%H:%M'),
                         cmd.replace('"', '\\"')))


def start_backstop(ctx, epoch):
    args = [sys.executable, '-X', 'utf8', str(Path(__file__).resolve()), 'backstop', '--at', '%.3f' % epoch,
            '--main', str(ctx.main), '--records', str(ctx.records), '--light-dir', str(ctx.light)]
    if ctx.dry:
        args += ['--dry-run', '--fake-light-run', str(ctx.a.fake_light_run), '--state-root', str(ctx.state_root)]
    log = open(ctx.records / 'backstop.log', 'xb')
    p = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=ctx.env(),
                         cwd=str(ctx.main), creationflags=DETACHED)
    log.close()
    return p.pid


def load_wave(ctx):
    path = ctx.specs / 'ND36C2_WAVE.json'
    need(path.is_file(), 'no %s: write the specs first' % path.name)
    return json.loads(path.read_text(encoding='utf-8'))


def cmd_wave(ctx, a, sleep=time.sleep):
    plan = load_wave(ctx)
    need(not (ctx.records / 'WAVE.json').exists(), 'a wave was started already (WAVE.json exists)')
    waves = plan['waves']                                     # lists of machine names, at most 3 each
    need(all(len(w) <= WAVE_SIZE for w in waves), 'a wave of more than 3 requests (rule 27)')
    specs = {m: load_spec(ctx, m, a.decision) for w in waves for m in w}
    for s in specs.values():
        check_before(ctx, s)                                  # every machine is checked before the first goes
    minutes = ctx.backstop_minutes if ctx.backstop_minutes is not None else plan['backstop_minutes']
    recs, last_wave_end = [], None
    for w in waves:
        if last_wave_end is not None:
            wait = ctx.spacing - (time.time() - last_wave_end)
            if wait > 0:
                sleep(wait)
        for n, m in enumerate(w):
            if n:
                sleep(ctx.within_wave)
            recs.append(launch_one(ctx, specs[m], m, sleep=sleep))
            if len(recs) == 1:
                first = recs[0]['launch_epoch']
                backstop = first + minutes * 60
                wave = {'decision': a.decision, 'first_launch_epoch': first, 'first_launch_time': recs[0]['launch_time'],
                        'backstop_epoch': backstop, 'backstop_time': now_text(backstop), 'backstop_minutes': minutes,
                        'spacing_seconds': ctx.spacing, 'waves': waves, 'late': plan['late']}
                if not a.no_backstop_process:
                    wave['backstop_pid'] = start_backstop(ctx, backstop)
                write_new(ctx.records / 'WAVE.json', wave)
                print(backstop_line(ctx, backstop), flush=True)
        last_wave_end = time.time()
    bad = [r['machine'] for r in recs if r['result'] != 'launched, state checks held']
    print('wave: %d launched with checks held; not held: %s; late machines to launch by hand when the causal slot '
          'is free: %s' % (len(recs) - len(bad), ', '.join(bad) or 'none',
                           ', '.join('%s (planned at +%s min)' % (m['machine'], m['start_offset_min'])
                                     for m in plan['late']) or 'none'))
    return 0 if not bad else 3


def late_refusal(ctx, spec):
    """A late machine must end before the money backstop: now + its ceiling wall at most the backstop."""
    path = ctx.records / 'WAVE.json'
    if not path.is_file() or not spec.get('late'):
        return None
    wave = json.loads(path.read_text(encoding='utf-8'))
    if time.time() + spec['wall_hi_minutes'] * 60 > wave['backstop_epoch']:
        return ('the late machine %s would run past the money backstop (%s): its ceiling wall is %.1f minutes'
                % (spec['machine'], wave['backstop_time'], spec['wall_hi_minutes']))
    return None


def cmd_backstop(ctx, a, sleep=time.sleep):
    wave_path = ctx.records / 'WAVE.json'
    wave = json.loads(wave_path.read_text(encoding='utf-8')) if wave_path.is_file() else None
    need(wave is not None or a.at is not None, 'no WAVE.json and no --at: nothing to time the backstop by')
    at = float(a.at) if a.at is not None else float(wave['backstop_epoch'])
    since = float(wave['first_launch_epoch']) - 60 if wave else at - 6 * 3600
    if not a.now:
        while time.time() < at:
            sleep(min(30.0, max(0.05, at - time.time())))
    ended, left = [], []
    for d in sorted(ctx.state_root.glob('light-*')) if ctx.state_root.is_dir() else []:
        try:
            s = json.loads((d / 'state.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if not str(s.get('purpose', '')).startswith('nd36c2-') or float(s.get('start_epoch', 0)) < since:
            continue
        if (d / 'TERMINATION_VERIFIED.json').exists() or (d / 'TERMINATE_REQUEST').exists():
            left.append(s['name'])
            continue
        rc, last = terminate(ctx, s['name'])
        ended.append({'name': s['name'], 'purpose': s['purpose'], 'exit': rc, 'last': last[0][:200]})
    rec = {'time': now_text(), 'at': now_text(at), 'terminated': ended, 'already_ended': left}
    path = ctx.records / 'BACKSTOP.json'
    if path.exists():
        path = ctx.records / ('BACKSTOP_%d.json' % int(time.time()))
    write_new(path, rec)
    print('backstop %s: terminate asked for %d (%s); already ended %d' % (
        rec['time'], len(ended), ', '.join(e['name'] for e in ended) or 'none', len(left)))
    return 0


def cmd_check_state(ctx, a):
    rec = json.loads((ctx.records / ('%s.json' % a.machine)).read_text(encoding='utf-8'))
    state = find_state(ctx, rec['purpose'], rec['launch_epoch'])
    need(state is not None, 'no state.json for %s yet' % rec['purpose'])
    rule = load_spec(ctx, a.machine, rec['decision'])['launch_record_checks']
    problem = state_problem(state, rule['state_cap_usd_at_least'], rule['state_deadline_at_least_minutes_after_start'])
    if problem and a.terminate:
        print('terminate %s: %s' % (state['name'], terminate(ctx, state['name'])))
    print('%s %s: cap %.3f, deadline %.1f min after start: %s' % (
        a.machine, state['name'], state['cap_usd'], (state['deadline_epoch'] - state['start_epoch']) / 60,
        problem or 'checks held'))
    return 0 if problem is None else 3


def parse(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=('guard', 'wave', 'launch', 'relaunch', 'check-state', 'backstop'))
    ap.add_argument('--decision', default=None)
    ap.add_argument('--machine', help='m1 .. m5 or smoke')
    ap.add_argument('--as', dest='as_machine', help='relaunch: the machine that never started')
    ap.add_argument('--main', default=str(MAIN))
    ap.add_argument('--light-dir', default=None)
    ap.add_argument('--specs', default=None)
    ap.add_argument('--records', default=None)
    ap.add_argument('--state-root', default=None)
    ap.add_argument('--at', default=None, help='backstop: the epoch to act at (default WAVE.json)')
    ap.add_argument('--now', action='store_true', help='backstop: act at once')
    ap.add_argument('--terminate', action='store_true', help='check-state: terminate when a check fails')
    ap.add_argument('--ended-early', action='store_true',
                    help='relaunch: the first machine was made but ended before its run (TERMINATION_VERIFIED)')
    ap.add_argument('--no-backstop-process', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--fake-light-run', default=None)
    ap.add_argument('--spacing-seconds', type=float, default=None)
    ap.add_argument('--within-wave-seconds', type=float, default=WITHIN_WAVE_SECONDS)
    ap.add_argument('--skip-smoke-gate', action='store_true', help='dry run only')
    ap.add_argument('--backstop-minutes', type=float, default=None)
    ap.add_argument('--state-wait-seconds', type=float, default=STATE_WAIT_SECONDS)
    return ap.parse_args(argv)


def main(argv=None, sleep=time.sleep):
    a = parse(argv)
    try:
        ctx = Ctx(a)
        if a.command == 'guard':
            print(guard_reading(ctx))
            return 0
        if a.command in ('wave', 'launch', 'relaunch'):
            need(a.decision, '--decision names the launch decision id')
        if a.command == 'wave':
            return cmd_wave(ctx, a, sleep)
        if a.command == 'launch':
            need(a.machine, '--machine m1 .. m5 or smoke')
            spec = load_spec(ctx, a.machine, a.decision)
            why = late_refusal(ctx, spec)
            need(why is None, why)
            rec = launch_one(ctx, spec, a.machine, sleep)
            return 0 if rec['result'] == 'launched, state checks held' else 3
        if a.command == 'relaunch':
            need(a.as_machine, '--as names the machine that never started')
            first = json.loads((ctx.records / ('%s.json' % a.as_machine)).read_text(encoding='utf-8')) \
                if (ctx.records / ('%s.json' % a.as_machine)).is_file() else None
            never = first is not None and first['result'] == 'no state.json'
            ended = first is not None and first.get('name') and a.ended_early and \
                (ctx.state_root / first['name'] / 'TERMINATION_VERIFIED.json').is_file()
            need(never or ended, 'the relaunch is only for a machine that never started: its record says no '
                                 'state.json, or (--ended-early) its machine has TERMINATION_VERIFIED')
            need(not (ctx.records / 'relaunch.json').exists(), 'the one relaunch was used already')
            need(a.as_machine != 'smoke', 'the smoke machine is not relaunched by this slot')
            spec = load_spec(ctx, a.as_machine, a.decision)
            old = spec['purpose']
            spec['purpose'] = 'nd36c2-r'
            spec['argv'] = [spec['purpose'] if x == old else x for x in spec['argv']]
            relog = str(Path(spec['log']).with_name('%s_relaunch.log' % a.as_machine))
            spec['log'] = relog
            rec = launch_one(ctx, spec, 'relaunch', sleep)
            return 0 if rec['result'] == 'launched, state checks held' else 3
        if a.command == 'check-state':
            need(a.machine, '--machine m1 .. m5 or smoke')
            return cmd_check_state(ctx, a)
        return cmd_backstop(ctx, a, sleep)
    except Refused as r:
        print('refused: %s' % r)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
