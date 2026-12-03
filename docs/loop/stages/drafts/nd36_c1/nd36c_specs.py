"""Launch specs of the dev36 coherent rerun (C1, P26; LAUNCH_STEPS of 3 Dec 2026 section 3; D-1308 cap 10 USD,
D-1309 sizing, re-sized after the C1 Opus check for an output factor up to 2.2 at the 376 s base, p = 827 s).
Three machines in one wave, 60 s apart, each running three light items of at most 3 prompts in sequence, largest
last: m1 c01,c02,c03 (3,3,3 prompts), m2 c04,c05,c06 (3,3,3), m3 c07,c08,c09 (2,3,3). Flags: --item-minutes 45,
--run-minutes 95, --hold-minutes 112; guard cap 112 x 0.0419 = 4.693 USD a machine (3 x 4.693 = 14.08 running caps;
with the guard's overrun reserve about 0.6 and storage share about 0.5: 15.18, under the 15.82 room). The 10 USD cap
is held by a money backstop: at launch(m1) + 150 minutes every one of the three still running is ended with
`light_run.py terminate --name <machine>` (3 x 150 / 60 x 1.29 = 9.68 USD; with about 3 billed minutes each for the
termination and minute rounding, 3 x 153 - 3 = 456 minutes, 9.80 USD at most).

Item limit: a 3-prompt item takes 60 + 3p s: 2,542 s at factor 2.2, under 2,700 s (45 minutes) up to factor 2.34.
Run window: the last item must start before RUN: 345 + 2 x (60 + 3p) <= 5,700 s holds up to factor 2.32 (m3's last
start is earlier). The backstop at 150 binds at about factor 2.34 (m1 billed about 15 + (180 + 9p) / 60 minutes).

Writes ND36C_m1.json, ND36C_m2.json, ND36C_m3.json (the exact light_run argv each, run from the main checkout),
ND36C_relaunch.json (one relaunch slot: a machine that never started, its machine named at use, the same items), and
ND36C_WAVE.json (order, spacing, backstop, state checks, read time). Nothing is launched here.

    py -3.12 -X utf8 nd36c_specs.py --commit C1_FULL_HASH --decision D-NNNN --out-dir DIR [--main M] [--light-dir L2]

Timing at hold 112: light_run follows a machine for at most 12 + RUN + (2 x ITEM + 5) + 4 = 206 minutes; the reaper
ends it at about 1.95 x 112 - 10 = 208.4 minutes (cap / rate x 60 - 10 = 208.3). A launch whose state.json shows
cap_usd under 4.693 or a deadline earlier than start + 207 minutes is terminated at once and recorded as refused.
Read time R = L + 5 + RUN + (2 x ITEM + 5) + 10 + 1 = L + 206 (L = m3's launch), or earlier at the first moment all
three controllers have exited with every light item exit 0 and integrity passed (the R5 clause, if the addendum
carries it). Fetch fallback only after a controller exits, or at launch + 210 minutes with --wait-minutes 5.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
FOLDER = Path('external') / 's05' / 'NEG_DEV36_COHERENT'
MACHINES = {'m1': ('c01', 'c02', 'c03'), 'm2': ('c04', 'c05', 'c06'), 'm3': ('c07', 'c08', 'c09')}
PROMPTS = {'m1': (3, 3, 3), 'm2': (3, 3, 3), 'm3': (2, 3, 3)}
HOLD, RUN, ITEM = 112, 95, 45                          # re-sized for factor 2.2 (C1 Opus check)
RATE_PER_MINUTE = 0.0419
RATE_HOUR = 1.29
CAP = round(HOLD * RATE_PER_MINUTE, 3)                  # 4.693
FOLLOW_MAX = 12 + RUN + (2 * ITEM + 5) + 4              # 206
REAPER_END = round(1.95 * HOLD - 10, 2)                 # 208.4
STATE_DEADLINE_MIN = 207
READ_OFFSET = 5 + RUN + (2 * ITEM + 5) + 10 + 1         # 206
FETCH_FALLBACK_MINUTES, FETCH_WAIT_MINUTES = 210, 5
SPACING_SECONDS = 60
BACKSTOP_MINUTES = 150
MONEY_CAP_USD = 10.0
BACKSTOP_BOUND_USD = round(len(MACHINES) * BACKSTOP_MINUTES / 60 * RATE_HOUR, 2)   # 9.68
TYPE = 'gpu_1x_a10'
COMPONENT = ('dev36 coherent rerun C1: system_advice and its audit in the replay pass on P26; B1 and cloud reused '
             'from attempt 3 (D-1306, D-1308)')
# Checked 13:59 on 3 Dec (LAUNCH_STEPS section 4); the launcher checks them again before every launch.
PINS = {'tools/loop/light_run.py': 'a7c40f854a6283cc8a8405a7b80404c21d756efdcc0e76c221749e58ec55c838',
        'tools/loop/light_remote.py': '749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55',
        'external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json': '56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3',
        'external/s05/LIGHT_RUN/install.lock': '2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38',
        'external/s05/NEG_DEV36_COHERENT/passes_ndev36.json':
            '405b1b1e79607ac6440af341239f7024c93c81b7e2430db13bf5cf6f59edbb34'}
assert CAP == 4.693 and FOLLOW_MAX == 206 and FOLLOW_MAX < REAPER_END and READ_OFFSET == 206
assert STATE_DEADLINE_MIN <= CAP / RATE_HOUR * 60 - 10 and BACKSTOP_BOUND_USD <= MONEY_CAP_USD
assert FETCH_FALLBACK_MINUTES > FOLLOW_MAX and BACKSTOP_MINUTES < FOLLOW_MAX


def argv(main, light, commit, items, purpose, log_name):
    m, L = Path(main), Path(light)
    return ['py', '-3.12', '-X', 'utf8', '-u', str(m / 'tools' / 'loop' / 'light_run.py'), 'run', '--commit', commit,
            '--pin', str(m / 'external' / 's05' / 'LIGHT_RUN' / 'pin_bcv_e9cccd28.json'),
            '--install-lock', str(m / 'external' / 's05' / 'LIGHT_RUN' / 'install.lock'),
            '--staged', str(L / 'staged'), '--items', ','.join(items), '--arms', 'B1', '--component', COMPONENT,
            '--b1-passes', str(L / 'passes_ndev36.json'), '--purpose', purpose, '--types', TYPE,
            '--hold-minutes', str(HOLD), '--run-minutes', str(RUN), '--item-minutes', str(ITEM),
            '--out', str(m / 'output' / 'light_runs' / 'ND36C')]


def spec(main, light, commit, decision, machine, relaunch=False):
    name = 'relaunch' if relaunch else machine
    items = ('MACHINE_ITEMS',) if relaunch else MACHINES[machine]
    purpose = 'nd36c-r' if relaunch else 'nd36c-%s' % machine
    return {'schema': 'nd36c-launch-spec-v1', 'decision': decision, 'machine': 'MACHINE' if relaunch else machine,
            'relaunch_slot': relaunch, 'items': list(items),
            'prompts': None if relaunch else list(PROMPTS[machine]), 'purpose': purpose,
            'commit': commit, 'type': TYPE, 'hold_minutes': HOLD, 'run_minutes': RUN, 'item_minutes': ITEM,
            'cap_usd': CAP, 'cap_rule': 'hold x %.4f' % RATE_PER_MINUTE,
            'launch_record_checks': {'state_cap_usd_at_least': CAP,
                                     'state_deadline_at_least_minutes_after_start': STATE_DEADLINE_MIN},
            'follow_max_minutes': FOLLOW_MAX, 'reaper_end_minutes': REAPER_END,
            'log': str(Path(main) / 'output' / 'light_runs' / 'ND36C_logs' / ('%s.log' % name)),
            'argv': argv(main, light, commit, items, purpose, name),
            'pins_sha256': PINS, 'fetch_fallback_minutes': FETCH_FALLBACK_MINUTES,
            'fetch_wait_minutes': FETCH_WAIT_MINUTES,
            'fetch_rule': 'only after the controller has exited, or at launch + %d minutes with --wait-minutes %d'
                          % (FETCH_FALLBACK_MINUTES, FETCH_WAIT_MINUTES),
            'note': ('the one relaunch: a machine that never started; MACHINE and MACHINE_ITEMS are that machine\'s, '
                     'its freed cap reused (still at most 3 caps at once), never another type' if relaunch
                     else 'three light items in sequence, largest last; the run deadline stops new starts only')}


def main(argv_=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--commit', required=True)
    ap.add_argument('--decision', required=True, help='the decision id recording this launch (D-NNNN)')
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--main', default=str(MAIN))
    ap.add_argument('--light-dir', default=None, help='default: MAIN/external/s05/NEG_DEV36_COHERENT')
    a = ap.parse_args(argv_)
    if not re.fullmatch(r'[0-9a-f]{40}', a.commit):
        print('refused: --commit takes the full 40-character C1 hash')
        return 2
    if not re.fullmatch(r'D-\d{3,5}', a.decision):
        print('refused: --decision takes a decision id such as D-1309')
        return 2
    light = Path(a.light_dir) if a.light_dir else Path(a.main) / FOLDER
    out = Path(a.out_dir)
    written = {}
    for m in MACHINES:
        written['ND36C_%s.json' % m] = spec(a.main, light, a.commit, a.decision, m)
    written['ND36C_relaunch.json'] = spec(a.main, light, a.commit, a.decision, None, relaunch=True)
    written['ND36C_WAVE.json'] = {
        'schema': 'nd36c-wave-v1', 'decision': a.decision, 'commit': a.commit, 'order': list(MACHINES),
        'spacing_seconds': SPACING_SECONDS, 'cap_each_usd': CAP, 'running_caps_usd': round(len(MACHINES) * CAP, 3),
        'money_cap_usd': MONEY_CAP_USD, 'backstop_minutes_after_m1_launch': BACKSTOP_MINUTES,
        'backstop_bound_usd': BACKSTOP_BOUND_USD,
        'backstop_command': 'py -3.12 -X utf8 -u %s terminate --name <machine>' % (Path(a.main) / 'tools' / 'loop' / 'light_run.py'),
        'read_time': 'R = L + %d minutes (L = m3\'s launch), or the first moment all three controllers exited with '
                     'every light item exit 0 and integrity passed' % READ_OFFSET,
        'rules': ['a guard reading before each launch; a launch whose state.json cap_usd is under %.3f or whose '
                  'deadline is earlier than start + %d minutes is terminated at once and recorded refused'
                  % (CAP, STATE_DEADLINE_MIN),
                  '60 s between launches (rule 27); at most 4 loop machines in all (D-1232): at most one other beside',
                  'one wave; the relaunch slot at most once, for a machine that never started, after 60 s, never '
                  'another type',
                  'money backstop at m1 launch + %d minutes: every nd36c machine still running is terminated; its '
                  'unfinished items count wrong (rule 20)' % BACKSTOP_MINUTES,
                  'fetch only after a controller exits, or at launch + %d with --wait-minutes %d'
                  % (FETCH_FALLBACK_MINUTES, FETCH_WAIT_MINUTES)]}
    if any((out / n).exists() for n in written):
        print('refused: a spec exists already in %s (nothing is overwritten)' % out)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    for n, v in written.items():
        (out / n).write_text(json.dumps(v, indent=1) + '\n', encoding='utf-8', newline='\n')
    for n in written:
        print('%s %s' % (n, hashlib.sha256((out / n).read_bytes()).hexdigest()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
