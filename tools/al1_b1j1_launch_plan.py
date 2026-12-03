"""AL1 route A launch plan (D-1222): the B1-only J1 pass on the 47 AL1 tables, two A10 machines at e9cccd28, with no
machine, no network and no spend in any subcommand but `launch`.

    py -3.12 -X utf8 tools/al1_b1j1_launch_plan.py deal
    py -3.12 -X utf8 tools/al1_b1j1_launch_plan.py staged --expect-digests SHA [--staged DIR] [--old DIR]
    py -3.12 -X utf8 tools/al1_b1j1_launch_plan.py dry --machine N [--staged DIR]
    py -3.12 -X utf8 tools/al1_b1j1_launch_plan.py money [--reserve 6.59] [--margin 1.5]
    py -3.12 -X utf8 tools/al1_b1j1_launch_plan.py launch --machine N --logs DIR [--staged DIR]

Layout (D-1222): the 47 tables al1_001..al1_047 dealt in turn in id order over 2 machines (24 and 23), arm B1 only,
`--component "AL1 route A B1-only J1 pass (D-1222)"`, NEW_SEMTAB_BIG's passes_b1.json (3ba37325: every group of the
prompts file replayed, sdpa), pin and install lock of AL1, item minutes 15. Timing from the measured 220 s a table and
the pre-registration's 990 s overhead a machine: hold = expected minutes rounded up to the next 5, plus 10; run =
hold - 10; the guard's cap is hold x 1.29/60 x 1.3 x 1.5 = hold x 0.041925 (written 0.0419).

`launch` builds light_run's argument list here, from the same constants `dry` checks (no shell quoting: the
component reason holds spaces and parentheses), runs `dry` again, then `tools/loop/light_run.py run` with it, its
output to LOGS/mN.log and one exit line to LOGS/exit.txt. It is the only subcommand that can spend.

`staged`: the role B hand-back folder (REQ-AL1-B1J1-BUILD-20261202): staged_digests.json by the given SHA-256, every
listed file present and equal, no other file, 47 bundles, 235 files; every file but b1/replay_prompts.json equal to
the handed-over al1_staged_r2 list (ead4362d); each new replay_prompts.json: config_sha256 477fa07a, b1_prompt_sha256
ab607fd5, config groups judge_direct and judge_reason with model unsloth/phi-4-bnb-4bit, every prompt form b1, one
prompt per item and group, 432 in all; and each judge_reason prompt's metadata and user_sha256 equal to the old phi
form-b1 prompt of the same item (role B checked the full bytes; text fields are not compared here).

`money` (D-1222 condition 1), on the guard's own reading (read only): (a) attempt 4 has run and ended: a launch_intent
line whose purpose starts with negatt4 exists and no such machine is running; (b) ContraDoc's cap is reserved: if
its N is fixed (output/light_runs/CD_FRESH_logs/n_fixed.txt) its machines are in the reading; if a cd-fresh machine
has a launch_intent line but N is not fixed, wait; else the machines ContraDoc's own rule (a) admits now (4, 2 or 0)
are reserved at 3.7733 each; (c) PLAN_750 rule (a): spend + running caps + reserved ContraDoc caps + the two AL1 caps
+ the guard's overrun for every running machine and the ones to launch + R + M at most the ceiling of
config/loop_spend_limits.json (750). Exit 0 fits; 1 does not fit (nothing is spent: the B3 arms are reported alone,
"declared B1 arm never ran; Run not valid", and Seckin gets one line with the amount and the gap, both printed);
3 wait (attempt 4 not ended, or ContraDoc launching).
Exit codes elsewhere: 0 PASS, 2 refused.
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COMMIT = 'e9cccd287d64a628b7b1bc546bc901fdcb00941c'
COMPONENT = 'AL1 route A B1-only J1 pass (D-1222)'
PIN = ('external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json', '56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3')
LOCK = ('external/s05/LIGHT_RUN/install.lock', '2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38')
PASSES = ('external/s05/NEW_SEMTAB_BIG/passes_b1.json', '3ba37325b172943663657c41928d4a07be2e762f1a7be7d68e548658669f922f')
CELL_SELECTION = '51d3dc5bc21c1504faef973386274c5b99492489b49c773cbcf17c9bb32d70ba'
STAGED = '<USER_HOME>/local/shimmer-roles/_xfer/B_to_lead_dev/AL1_B1J1/al1_staged_b1j1'
OLD_STAGED = '<USER_HOME>/local/shimmer-roles/_xfer/B_to_lead_dev/AL1_STAGED/al1_staged_r2'
OLD_DIGESTS_SHA256 = 'ead4362d3e259aaa850f5557b2fff342e06beb9df6db0c53f0a9d7f78a821a57'
CONFIG_SHA256 = '477fa07a0ac84cc5c99de18d5fd6d6f8d1421fac39e14c9d0dd3f3fdbebc5361'
B1_PROMPT_SHA256 = 'ab607fd58393cd0e2a5f67968cd70d2568ba0de0f081b49af1c7500d5f40ccc2'
GROUPS = ('judge_direct', 'judge_reason')
MODEL_ID = 'unsloth/phi-4-bnb-4bit'
META = ('agent', 'backend', 'benchmark', 'checkpoint', 'document_id', 'form', 'item_id', 'max_new_tokens', 'rule_id',
        'user_sha256')
TABLES = ['al1_%03d' % k for k in range(1, 48)]
FILES = 235
ITEMS = 216
PROMPTS = 432
TYPES = 'gpu_1x_a10'
ITEM_MINUTES = 15.0
TABLE_SECONDS = 220
OVERHEAD_SECONDS = 990
RATE = 1.29
FORECAST_FACTOR = 1.3
CAP_FACTOR = 1.5
OUT = 'external/s05/AL1_20261202/b1j1'
MACHINES = 2
# ContraDoc (CONTRADOC_FRESH_PREREG 12.2, 12.3; D-1220): cap a machine at hold 90, machines by N.
CD_CAP = 90 / 60 * RATE * FORECAST_FACTOR * CAP_FACTOR
CD_N_FILE = 'output/light_runs/CD_FRESH_logs/n_fixed.txt'
CD_PURPOSE = 'cd-fresh-m'
CD_MACHINES = {'N 40': 4, 'N 20': 2, 'N 0': 0}
ATTEMPT4_PURPOSE = 'negatt4'
RESERVE = 6.59
MARGIN = 1.5
GUARDS = {'deal': True, 'args': True, 'staged': True, 'money': True}


def deal(ids, n):
    """Dealt in turn in the given order: hand k gets ids k, k + n, k + 2n, ..."""
    return [list(ids[k::n]) for k in range(n)]


def hold_minutes(tables):
    """Expected minutes rounded up to the next 5, plus 10 (the pre-registration's formula)."""
    expected = (tables * TABLE_SECONDS + OVERHEAD_SECONDS) / 60
    return int(5 * math.ceil(expected / 5 - 1e-9)) + 10


def cap_usd(hold):
    return hold / 60 * RATE * FORECAST_FACTOR * CAP_FACTOR


def expected(machine):
    items = deal(TABLES, MACHINES)[machine - 1]
    hold = hold_minutes(len(items))
    minutes = (len(items) * TABLE_SECONDS + OVERHEAD_SECONDS) / 60
    late = ITEM_MINUTES * 2 + 5
    return dict(items=items, hold=float(hold), run=float(hold - 10), item=ITEM_MINUTES,
                purpose='al1-b1j1-m%d' % machine, out=OUT + '/m%d' % machine,
                cap=cap_usd(hold), forecast=hold / 60 * RATE * FORECAST_FACTOR, expected_minutes=minutes,
                expected_usd=minutes / 60 * RATE, controller_bound_usd=(12 + (hold - 10) + late + 4) / 60 * RATE,
                hard_bound_usd=cap_usd(hold) - 10 / 60 * RATE, deadline_minutes=cap_usd(hold) / RATE * 60 - 10,
                longest_follow_minutes=12 + (hold - 10) + late + 1)


def argv(machine, staged=STAGED):
    e = expected(machine)
    return ['--commit', COMMIT, '--pin', PIN[0], '--install-lock', LOCK[0], '--staged', staged,
            '--items', ','.join(e['items']), '--b1-passes', PASSES[0], '--arms', 'B1', '--component', COMPONENT,
            '--purpose', e['purpose'], '--types', TYPES, '--hold-minutes', '%g' % e['hold'],
            '--run-minutes', '%g' % e['run'], '--item-minutes', '%g' % e['item'], '--out', e['out']]


def run_parser():
    """light_run.py's `run` options, the same names and defaults (tools/loop/light_run.py main)."""
    r = argparse.ArgumentParser(prog='al1_b1j1_launch_plan dry', add_help=False)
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


def args_problem(machine, ns):
    """None when the machine's arguments are the declared layout, else the first difference."""
    if not GUARDS['args']:
        return None
    if machine not in range(1, MACHINES + 1):
        return 'Machine %r is not 1 or 2' % machine
    e = expected(machine)
    checks = [
        ([i for i in ns.items.split(',') if i] == e['items'], 'items differ from the deal for machine %d' % machine),
        (ns.commit == COMMIT, 'commit is not %s' % COMMIT),
        (ns.arms == 'B1', 'the arm is B1 alone'),
        (ns.component == COMPONENT, 'component reason is not %s' % COMPONENT),
        ((ns.b1_passes or '').replace('\\', '/') == PASSES[0], 'b1 passes are not %s' % PASSES[0]),
        (ns.hold_minutes == e['hold'], 'hold minutes are not %g' % e['hold']),
        (ns.run_minutes == e['run'], 'run minutes are not %g' % e['run']),
        (ns.item_minutes == e['item'], 'item minutes are not %g' % e['item']),
        (ns.purpose == e['purpose'], 'purpose is not %s' % e['purpose']),
        (ns.types == TYPES, 'types are not %s' % TYPES),
        ((ns.out or '').replace('\\', '/') == e['out'], 'out is not %s' % e['out']),
        (ns.pin.replace('\\', '/') == PIN[0], 'pin path is not %s' % PIN[0]),
        (ns.install_lock.replace('\\', '/') == LOCK[0], 'install lock path is not %s' % LOCK[0]),
        (bool(ns.staged) and not ns.sealed_set and not ns.session, 'a staged development run only'),
        (not ns.keep_warm and not ns.reuse and ns.frozen_baseline is None, 'no keep-warm, no reuse, no frozen baseline'),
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


# ---- the staged folder -------------------------------------------------------------------------------

def listed_files(folder):
    out = set()
    for base, _dirs, names in os.walk(folder):
        for name in names:
            rel = os.path.relpath(os.path.join(base, name), folder).replace('\\', '/')
            if '/' in rel:
                out.add(rel)
    return out


def prompts_problem(name, value, old, items):
    prompts = value.get('prompts') or []
    models = (value.get('config') or {}).get('models') or []
    if value.get('config_sha256') != CONFIG_SHA256:
        return '%s: config_sha256 is not %s' % (name, CONFIG_SHA256[:8])
    if value.get('b1_prompt_sha256') != B1_PROMPT_SHA256:
        return '%s: b1_prompt_sha256 is not %s' % (name, B1_PROMPT_SHA256[:8])
    if sorted(m.get('group') for m in models) != sorted(GROUPS) or any(m.get('model_id') != MODEL_ID for m in models):
        return '%s: the config groups are not %s on %s' % (name, ' and '.join(GROUPS), MODEL_ID)
    if any(p.get('form') != 'b1' for p in prompts) or sorted({p.get('group') for p in prompts}) != sorted(GROUPS):
        return '%s: a prompt is not form b1 of the two groups' % name
    ids = sorted(items)
    for g in GROUPS:
        if sorted(p.get('item_id') for p in prompts if p.get('group') == g) != ids:
            return '%s: group %s does not hold one prompt per item' % (name, g)
    if value.get('prompt_count') != len(prompts):
        return '%s: prompt_count is not the prompt count' % name
    old_b1 = {p.get('item_id'): p for p in old.get('prompts') or [] if p.get('group') == 'phi' and p.get('form') == 'b1'}
    for p in prompts:
        if p.get('group') != 'judge_reason':
            continue
        o = old_b1.get(p.get('item_id'))
        if o is None or any(o.get(k) != p.get(k) for k in META):
            return '%s: a judge_reason prompt differs from the old phi b1 prompt (metadata or user_sha256)' % name
    return None


def staged_problem(folder, expect_digests, old_folder=OLD_STAGED, old_digests=OLD_DIGESTS_SHA256, tables=TABLES,
                   files=FILES, items_total=ITEMS, prompts_total=PROMPTS):
    """None when the hand-back folder is the declared rebuild, else the first difference; and the counts."""
    if not GUARDS['staged']:
        return None, {}
    listing_path = os.path.join(folder, 'staged_digests.json')
    if not os.path.isfile(listing_path):
        return 'staged_digests.json missing', {}
    if sha_file(listing_path) != expect_digests:
        return 'staged_digests.json SHA-256 is not %s' % expect_digests, {}
    old_path = os.path.join(old_folder, 'staged_digests.json')
    if not os.path.isfile(old_path) or sha_file(old_path) != old_digests:
        return 'the handed-over al1_staged_r2 list is not %s' % old_digests[:8], {}
    listed, old_listed = read_json(listing_path), read_json(old_path)
    if set(listed) != listed_files(folder):
        return 'files on disk differ from staged_digests.json', {}
    if len(listed) != files or set(listed) != set(old_listed):
        return '%d staged files, or another file set than al1_staged_r2' % len(listed), {}
    if sorted({rel.split('/')[0] for rel in listed}) != sorted(tables):
        return 'bundles are not %s to %s' % (tables[0], tables[-1]), {}
    for rel, value in sorted(listed.items()):
        if sha_file(os.path.join(folder, *rel.split('/'))) != value:
            return 'staged file %s differs from its digest' % rel, {}
        replay = rel.endswith('/b1/replay_prompts.json')
        if not replay and value != old_listed[rel]:
            return 'staged file %s differs from al1_staged_r2' % rel, {}
        if replay and value == old_listed[rel]:
            return 'staged file %s is the old prompts file' % rel, {}
    n_items = n_prompts = 0
    for t in tables:
        rows = read_json(os.path.join(folder, t, 'b1', 'items.json'))
        rows = rows.get('items') if isinstance(rows, dict) else rows
        value = read_json(os.path.join(folder, t, 'b1', 'replay_prompts.json'))
        old = read_json(os.path.join(old_folder, t, 'b1', 'replay_prompts.json'))
        problem = prompts_problem(t, value, old, [r.get('item_id') for r in rows])
        if problem:
            return problem, {}
        n_items += len(rows)
        n_prompts += len(value['prompts'])
    if (n_items, n_prompts) != (items_total, prompts_total):
        return '%d items and %d prompts, not %d and %d' % (n_items, n_prompts, items_total, prompts_total), {}
    return None, dict(files=len(listed), bundles=len(tables), items=n_items, prompts=n_prompts)


# ---- money (D-1222 condition 1) ------------------------------------------------------------------------

def overrun_each(rate=RATE):
    """The guard's overrun reserve of one machine (loop_budget_guard.overrun_reserve, one rate)."""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'loop'))
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import instance_reaper
    return rate * (instance_reaper.REAPER_PERIOD_SECONDS + instance_reaper.REAPER_MARGIN_SECONDS) / 3600


def money(reading, intents, n_fixed, reserve=RESERVE, margin=MARGIN, each=None):
    """(status, line, figures). reading: (spend, running records, running caps, ceiling); intents: the purposes of every
    launch_intent line; n_fixed: the text of ContraDoc's n_fixed.txt or None."""
    spend, running, caps, ceiling = reading
    each = overrun_each() if each is None else each
    running_purposes = [str(r.get('purpose') or '') for r in running]
    al1_caps = sum(expected(m)['cap'] for m in range(1, MACHINES + 1))
    figures = dict(spend=spend, running=len(running), running_caps=caps, ceiling=ceiling, al1_caps=al1_caps)
    stamp = time.strftime('%Y-%m-%d %H:%M:%S %z')
    if GUARDS['money']:
        if not any(p.startswith(ATTEMPT4_PURPOSE) for p in intents):
            return 'wait', 'money %s: attempt 4 has no launch_intent line yet: wait' % stamp, figures
        if any(p.startswith(ATTEMPT4_PURPOSE) for p in running_purposes):
            return 'wait', 'money %s: an attempt 4 machine is still running: wait' % stamp, figures
    cd_running = sum(1 for p in running_purposes if p.startswith(CD_PURPOSE))
    if n_fixed is not None:
        n = n_fixed.strip()
        if n not in CD_MACHINES:
            return 'wait', 'money %s: ContraDoc n_fixed.txt reads %r: wait' % (stamp, n), figures
        cd_reserved, cd_basis = 0, 'ContraDoc %s fixed, its machines in the reading' % n
    elif any(p.startswith(CD_PURPOSE) for p in intents):
        return 'wait', 'money %s: a ContraDoc machine has launched and its N is not fixed: wait' % stamp, figures
    else:
        cd_reserved = 0
        for k in (4, 2):
            if spend + caps + k * CD_CAP + (len(running) + k) * each + reserve + margin <= ceiling + 1e-9:
                cd_reserved = k
                break
        cd_basis = 'ContraDoc not launched: %d machine(s) reserved by its rule (a) now' % cd_reserved
    k = cd_reserved + MACHINES
    total = spend + caps + cd_reserved * CD_CAP + al1_caps + (len(running) + k) * each + reserve + margin
    gap = total - ceiling
    figures.update(cd_reserved_machines=cd_reserved, cd_reserved_usd=cd_reserved * CD_CAP, overrun=(len(running) + k) * each,
                   reserve=reserve, margin=margin, total=total, gap=gap, cd_running=cd_running)
    line = ('money %s: spend %.2f, running %d (caps %.2f); %s (%.2f); AL1 B1 two machines caps %.2f; overrun %.2f; '
            'R %.2f, M %.2f; rule (a) %.2f against %.0f' % (stamp, spend, len(running), caps, cd_basis,
                                                           cd_reserved * CD_CAP, al1_caps, (len(running) + k) * each,
                                                           reserve, margin, total, ceiling))
    if total <= ceiling + 1e-9 or not GUARDS['money']:
        return 'fits', line + ': fits', figures
    return 'no-fit', line + (': does NOT fit; nothing is spent. Line for Seckin: AL1 B1 pass needs %.2f USD at caps '
                             '(expected about %.2f); it is %.2f USD over the 750 limit after attempt 4 and ContraDoc.'
                             % (al1_caps, sum(expected(m)['expected_usd'] for m in range(1, MACHINES + 1)), gap)), figures


def live_reading():
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'loop'))
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import cd_fresh_launch_gate as gate
    rows = gate.ledger_rows()
    intents = [str(r.get('purpose') or '') for r in rows if r.get('event') == 'launch_intent']
    n_path = os.path.join(ROOT, *CD_N_FILE.split('/'))
    n_fixed = open(n_path, encoding='utf-8').read() if os.path.isfile(n_path) else None
    return gate.reading(), intents, n_fixed


# ---- dry and launch ------------------------------------------------------------------------------------

def light_run_module():
    for p in (os.path.join(ROOT, 'tools', 'loop'), os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'scripts')):
        if p not in sys.path:
            sys.path.insert(0, p)
    import light_run
    return light_run


def command_dry(machine, staged):
    ns = run_parser().parse_args(argv(machine, staged))
    problem = args_problem(machine, ns)
    if problem:
        print('REFUSED: M%d: %s' % (machine, problem))
        return 2
    for path, digest in (PIN, LOCK, PASSES):
        if sha_file(os.path.join(ROOT, path)) != digest:
            print('REFUSED: M%d: %s SHA-256 is not %s' % (machine, path, digest))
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
        ids = [i for i in ns.items.split(',') if i]
        rows, payload = L.item_list(ns.staged, ids, passes, arms)
        items_archive = L.deterministic_tar(payload)
        machine_record = dict(instance_type='dry', region='dry', hourly_rate=0, name='dry', candidate=None)
        set_name = os.path.basename(os.path.dirname(os.path.normpath(ns.staged))) + '/' + os.path.basename(os.path.normpath(ns.staged))
        plan = L.make_plan('dry-al1-b1j1-m%d' % machine, commit, code_files, code_archive, set_name, rows, items_archive,
                           pin_bytes, arms, passes, L.filesystem_record(), machine_record, ns.item_minutes * 60,
                           system=system)
    except (L.LightRefusal, L.guard.GuardRefusal) as exc:
        print('REFUSED: M%d: %s' % (machine, exc))
        return 2
    cs = plan['code']['files'].get('config/cell_selection.json')
    if cs != CELL_SELECTION:
        print('REFUSED: M%d: config/cell_selection.json in the code package is %s, not %s' % (machine, cs, CELL_SELECTION))
        return 2
    if arms != ['B1'] or system.get('mode') != 'component':
        print('REFUSED: M%d: arms %s mode %s, not B1 component' % (machine, arms, system.get('mode')))
        return 2
    b1 = sum(len(r['b1']['item_ids']) for r in rows if r.get('b1'))
    e = expected(machine)
    print('M%d dry plan PASS: commit %s arms %s mode %s; tables %d, B1 rows %d; cell_selection %s; code archive %s '
          '(%d files); items list %s; hold %g run %g item %g; guard forecast %.4f USD, cap %.4f USD'
          % (machine, commit[:8], ','.join(arms), system.get('mode'), len(rows), b1, cs[:8],
             plan['code']['archive_sha256'][:12], len(code_files), plan['items']['list_sha256'][:12], ns.hold_minutes,
             ns.run_minutes, ns.item_minutes, L.guard.forecast_usd(ns.hold_minutes, RATE), e['cap']))
    return 0


def command_launch(machine, logs, staged, runner=subprocess.run, dry=command_dry):
    if dry(machine, staged) != 0:
        print('M%d: the dry plan failed: not launched' % machine)
        return 2
    cmd = [sys.executable, '-X', 'utf8', '-u', os.path.join(ROOT, 'tools', 'loop', 'light_run.py'), 'run'] + argv(machine, staged)
    os.makedirs(logs, exist_ok=True)
    with open(os.path.join(logs, 'm%d.log' % machine), 'a', encoding='utf-8') as log:
        code = runner(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
    with open(os.path.join(logs, 'exit.txt'), 'a', encoding='utf-8') as stream:
        stream.write('m%d exit %d %s\n' % (machine, code, time.strftime('%Y-%m-%d %H:%M:%S %z')))
    return code


def command_deal():
    total_cap = 0
    for m in range(1, MACHINES + 1):
        e = expected(m)
        total_cap += e['cap']
        print('M%d B1 hold %g run %g item %g tables %d (expected %.1f min, %.2f USD; cap %.4f; controller bound %.2f; '
              'hard bound %.2f; guard deadline %.1f min, longest follow %d min): %s'
              % (m, e['hold'], e['run'], e['item'], len(e['items']), e['expected_minutes'], e['expected_usd'], e['cap'],
                 e['controller_bound_usd'], e['hard_bound_usd'], e['deadline_minutes'], e['longest_follow_minutes'],
                 ','.join(e['items'])))
    print('two machines: caps %.4f USD (hold x 0.0419: %.2f); expected %.2f USD'
          % (total_cap, sum(expected(m)['hold'] * 0.0419 for m in (1, 2)),
             sum(expected(m)['expected_usd'] for m in (1, 2))))
    return 0


def main(argv_in=None):
    ap = argparse.ArgumentParser(prog='al1_b1j1_launch_plan.py')
    sub = ap.add_subparsers(dest='command', required=True)
    sub.add_parser('deal')
    s = sub.add_parser('staged')
    s.add_argument('--expect-digests', required=True)
    s.add_argument('--staged', default=STAGED)
    s.add_argument('--old', default=OLD_STAGED)
    d = sub.add_parser('dry')
    d.add_argument('--machine', type=int, required=True)
    d.add_argument('--staged', default=STAGED)
    m = sub.add_parser('money')
    m.add_argument('--reserve', type=float, default=RESERVE)
    m.add_argument('--margin', type=float, default=MARGIN)
    la = sub.add_parser('launch')
    la.add_argument('--machine', type=int, required=True)
    la.add_argument('--logs', required=True)
    la.add_argument('--staged', default=STAGED)
    a = ap.parse_args(argv_in)
    if a.command == 'deal':
        return command_deal()
    if a.command == 'staged':
        problem, counts = staged_problem(a.staged, a.expect_digests, a.old)
        if problem:
            print('REFUSED: staged: ' + problem)
            return 2
        print('staged PASS: %(files)d files equal to staged_digests.json; %(bundles)d bundles; %(items)d items, '
              '%(prompts)d prompts; J1 config, groups, phi-4, form b1, judge_reason equal to the old phi b1 metadata' % counts)
        return 0
    if a.command == 'dry':
        return command_dry(a.machine, a.staged)
    if a.command == 'money':
        reading, intents, n_fixed = live_reading()
        status, line, _ = money(reading, intents, n_fixed, a.reserve, a.margin)
        print(line)
        return {'fits': 0, 'no-fit': 1, 'wait': 3}[status]
    return command_launch(a.machine, a.logs, a.staged)


if __name__ == '__main__':
    sys.exit(main())
