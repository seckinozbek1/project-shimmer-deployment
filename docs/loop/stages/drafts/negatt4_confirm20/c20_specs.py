"""Launch specs of the attempt 4 confirmation run on 20 items (D-1334), written from c20_plan.py's PLAN.json: one spec
per machine of the plan (2 or 3, one wave), one for the rule 32 smoke machine, and C20_WAVE.json (the wave, the
backstop, the money arithmetic). Generalised from nd36c2_specs.py: prefix C20, folder external/s05/NEGATT4_CONFIRM20,
attempt 4's passes file passes_nval40.json, results in output/light_runs/NAT4C20. Nothing is launched here.

    py -3.12 -X utf8 c20_specs.py --commit C2_FULL_HASH --decision D-NNNN --plan PLAN.json --out-dir DIR
        --config-path benchmark/baselines/VARIANT.json --config-sha256 HEX [--new-tokens 6144] [--main M] [--light-dir L2]

Each spec: the exact light_run argv (run from the main checkout) with --hold-minutes, --run-minutes and --item-minutes
of its plan row; cap = hold x 0.0419 (guard IV.3 rule); launch_record_checks = that cap and a state deadline of the
reaper's end minus 1 minute. The pins are the SHA-256 of the five pinned files in --main at spec time (printed): the
light_run.py and light_remote.py of the main checkout, attempt 4's pin and install.lock (56eedc87, 2e585327), and the
staged passes file (72e7077a); the launcher checks them again before every launch.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

MAIN = Path(r'<USER_HOME>\local\shimmer-deployment')
FOLDER = Path('external') / 's05' / 'NEGATT4_CONFIRM20'
TYPE = 'gpu_1x_a10'
CONTEXT = 32768
WAVE_SIZE = 3
SPACING_SECONDS = 60
PIN_FILES = ('tools/loop/light_run.py', 'tools/loop/light_remote.py', 'external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json',
             'external/s05/LIGHT_RUN/install.lock', 'external/s05/NEGATT4_CONFIRM20/passes_nval40.json')
COMPONENT = ('attempt 4 confirmation on 20 items: Shimmer C2 system_advice and its audit in the replay pass; B1 '
             'and cloud reused from attempt 4 storage (D-1334)')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pins(main):
    out = {}
    for rel in PIN_FILES:
        p = Path(main) / rel
        if not p.is_file():
            raise SystemExit('refused: pinned file missing: %s' % rel)
        out[rel] = sha(p)
    return out


def argv(main, light, commit, items, purpose, row):
    m, L = Path(main), Path(light)
    return ['py', '-3.12', '-X', 'utf8', '-u', str(m / 'tools' / 'loop' / 'light_run.py'), 'run', '--commit', commit,
            '--pin', str(m / 'external' / 's05' / 'LIGHT_RUN' / 'pin_bcv_e9cccd28.json'),
            '--install-lock', str(m / 'external' / 's05' / 'LIGHT_RUN' / 'install.lock'),
            '--staged', str(L / 'staged'), '--items', ','.join(items), '--arms', 'B1', '--component', COMPONENT,
            '--b1-passes', str(L / 'passes_nval40.json'), '--purpose', purpose, '--types', TYPE,
            '--hold-minutes', str(row['hold']), '--run-minutes', str(row['run']), '--item-minutes', str(row['item']),
            '--out', str(m / 'output' / 'light_runs' / 'NAT4C20')]


def spec(main, light, commit, decision, name, row, plan, new_tokens, config, pin_map):
    purpose = 'c20-%s' % name
    late = bool(row.get('late'))
    return {'schema': 'c20-launch-spec-v1', 'decision': decision, 'machine': name, 'items': list(row['items']),
            'prompts': list(row['item_sizes']), 'purpose': purpose, 'commit': commit, 'type': TYPE,
            'config_path': config[0], 'config_sha256': config[1], 'new_tokens': new_tokens,
            'hold_minutes': row['hold'], 'run_minutes': row['run'], 'item_minutes': row['item'],
            'cap_usd': row['cap'], 'cap_rule': 'hold x 0.0419',
            'launch_record_checks': {'state_cap_usd_at_least': row['cap'],
                                     'state_deadline_at_least_minutes_after_start': row['state_deadline_min']},
            'reaper_end_minutes': row['reaper_end'], 'wall_hi_minutes': row['wall_hi'], 'wall_minutes': row['wall'],
            'start_offset_min': row['start'], 'late': late, 'wave': row.get('wave'),
            'log': str(Path(main) / 'output' / 'light_runs' / 'NAT4C20_logs' / ('%s.log' % name)),
            'argv': argv(main, light, commit, row['items'], purpose, row), 'pins_sha256': pin_map,
            'fetch_rule': 'only after the controller has exited',
            'note': ('rule 32 smoke: one light item of %d prompts, then nd36c2_smoke.py gate (reused)' % row['prompts']
                     if name == 'smoke' else
                     ('late machine: launched by hand when the causal validation frees its slot, refused after the '
                      'money backstop' if late else 'wave machine: light items in sequence, smaller first'))}


def main(argv_=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--commit', required=True)
    ap.add_argument('--decision', required=True, help='the decision id recording this launch (D-NNNN)')
    ap.add_argument('--plan', required=True)
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--config-path', required=True, help='C2\'s variant inside the commit')
    ap.add_argument('--config-sha256', required=True, help='the C2 variant\'s config digest (the build\'s)')
    ap.add_argument('--new-tokens', type=int, default=6144)
    ap.add_argument('--main', default=str(MAIN))
    ap.add_argument('--light-dir', default=None, help='default: MAIN/external/s05/NEGATT4_CONFIRM20')
    a = ap.parse_args(argv_)
    if not re.fullmatch(r'[0-9a-f]{40}', a.commit):
        print('refused: --commit takes the full 40-character C2 hash')
        return 2
    if not re.fullmatch(r'D-\d{3,5}', a.decision):
        print('refused: --decision takes a decision id such as D-1330')
        return 2
    if not re.fullmatch(r'[0-9a-f]{64}', a.config_sha256):
        print('refused: --config-sha256 takes 64 hex characters')
        return 2
    plan = json.loads(Path(a.plan).read_text(encoding='utf-8'))
    if plan.get('schema') != 'c20-plan-v1':
        print('refused: --plan is not a c20 plan')
        return 2
    mp = plan['money_wave']
    if not mp['fits'] or (plan['money_smoke'] and not plan['money_smoke']['fits']):
        print('refused: the plan\'s caps do not fit the room (%.3f + reserves %.3f against %.3f USD)' % (
            mp['running_caps_peak_usd'], mp['guard_reserves_usd'], mp['room_usd']))
        return 2
    light = Path(a.light_dir) if a.light_dir else Path(a.main) / FOLDER
    out = Path(a.out_dir)
    pin_map = pins(a.main)
    config = (a.config_path, a.config_sha256)
    written = {}
    rows = plan['machines']
    for name, row in rows.items():
        written['C20_%s.json' % name] = spec(a.main, light, a.commit, a.decision, name, row, plan, a.new_tokens, config,
                                                pin_map)
    if plan['smoke']:
        written['C20_smoke.json'] = spec(a.main, light, a.commit, a.decision, 'smoke', plan['smoke'], plan,
                                            a.new_tokens, config, pin_map)
    early = [n for n, r in rows.items() if not r['late']]
    late = [n for n, r in rows.items() if r['late']]
    waves = [early[k:k + WAVE_SIZE] for k in range(0, len(early), WAVE_SIZE)]
    written['C20_WAVE.json'] = {
        'schema': 'c20-wave-v1', 'decision': a.decision, 'commit': a.commit, 'config_path': a.config_path,
        'config_sha256': a.config_sha256, 'waves': waves,
        'late': [{'machine': n, 'start_offset_min': rows[n]['start'], 'wall_hi_minutes': rows[n]['wall_hi']} for n in late],
        'spacing_seconds': SPACING_SECONDS, 'within_wave_seconds': 5,
        'backstop_minutes': plan['backstop_minutes_after_first_launch'], 'money': mp, 'money_smoke': plan['money_smoke'],
        'read_time': 'R = first launch + %d minutes, or the first moment every controller has exited with every light '
                     'item exit 0 and integrity passed' % plan['read_offset_minutes'],
        'rules': ['rule 32: the smoke item first, its replies through tools/loop/smoke_gate.py (nd36c2_smoke.py gate, reused), '
                  'SMOKE_GATE.json PASS for this commit before any wave machine',
                  'rule 27: at most 3 requested together (one wave of 2 or 3); at most 5 loop machines (D-1327)',
                  'a launch whose state.json cap_usd or deadline is under its spec is terminated at once and recorded '
                  'refused',
                  'money backstop at the first launch + %d minutes: every c20 machine still running is terminated; '
                  'its unfinished items count wrong (rule 20)' % plan['backstop_minutes_after_first_launch'],
                  'the one relaunch slot: a machine that never started, same items, purpose c20-r',
                  'fetch only after a controller exits']}
    if any((out / n).exists() for n in written):
        print('refused: a spec exists already in %s (nothing is overwritten)' % out)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    for n, v in written.items():
        (out / n).write_text(json.dumps(v, indent=1) + '\n', encoding='utf-8', newline='\n')
    for n in written:
        print('%s %s' % (n, sha(out / n)))
    for rel, h in pin_map.items():
        print('pin %s %s' % (rel, h))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
