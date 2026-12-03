"""AL1 launch plan (ACTIVE_LEARNING_ROUND1_PREREG_20261202 section 7; D-1161, D-1169, D-1180): the table deal over
the six A10 machines and the dry plan of each machine's light_run arguments, with no machine, no network and no
spend. The start file (docs/loop/private/role_starts/start_al1_launch.cmd) passes each machine the same argument
string to this script and then to tools/loop/light_run.py run, so what is checked here is what is launched.

    py -3.12 -X utf8 tools/al1_launch_plan.py deal
    py -3.12 -X utf8 tools/al1_launch_plan.py staged --staged DIR
    py -3.12 -X utf8 tools/al1_launch_plan.py dry --machine N <the machine's light_run run arguments>

Layout (section 7): machines 1 to 4 run `system` (B3 and B1) at e9cccd28 with the 47 staged tables al1_001 to
al1_047 dealt in turn in id order (12, 12, 12, 11); machines 5 and 6 run B3-after at 41792ec7 with --component,
dealt in turn (24, 23). Holds 105, 105, 105, 100, 110, 105 minutes (guard sum about 17.61 USD at 1.29 USD an hour).
`dry` runs light_run's own steps in command_run's order for a staged run (system_decision, pin, code_package,
decoding_refusal, item_list, deterministic_tar, make_plan) and checks every argument against this layout. Exit 0
PASS, 2 refused. Nothing is written.
"""
import argparse
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SYSTEM_COMMIT = 'e9cccd287d64a628b7b1bc546bc901fdcb00941c'
AFTER_COMMIT = '41792ec7bead77e006730a0bf7596cf5cbfb720c'
REASON = 'B3-after-of-AL1-its-B1-part-is-the-QS-before-B1-run'
PIN = ('external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json', '56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3')
LOCK = ('external/s05/LIGHT_RUN/install.lock', '2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38')
PASSES = ('external/s05/NEW_SEMTAB_BIG/passes_b1.json', '3ba37325b172943663657c41928d4a07be2e762f1a7be7d68e548658669f922f')
STAGED_DIGESTS_SHA256 = 'ead4362d3e259aaa850f5557b2fff342e06beb9df6db0c53f0a9d7f78a821a57'
STAGED_FILES = 235
B1_ROWS = 216
TABLES = ['al1_%03d' % k for k in range(1, 48)]
CELL_SELECTION = {SYSTEM_COMMIT: '51d3dc5bc21c1504faef973386274c5b99492489b49c773cbcf17c9bb32d70ba',
                  AFTER_COMMIT: 'de6e7cd07a81df425241ef31de7fd6b95ef4f0bb131847d889f2fb91faab9940'}
TYPES = 'gpu_1x_a10'
ITEM_MINUTES = 15.0
OUT = 'external/s05/AL1_20261202/arms'
RATE = 1.29

# machine: (kind, hold minutes); run minutes = hold - 10 (launch and termination inside the hold).
MACHINES = {1: ('system', 105), 2: ('system', 105), 3: ('system', 105), 4: ('system', 100),
            5: ('after', 110), 6: ('after', 105)}


def deal(ids, n):
    """Dealt in turn in the given order: hand k gets ids k, k + n, k + 2n, ..."""
    return [list(ids[k::n]) for k in range(n)]


def layout():
    system, after = deal(TABLES, 4), deal(TABLES, 2)
    return {1: system[0], 2: system[1], 3: system[2], 4: system[3], 5: after[0], 6: after[1]}


def expected(machine):
    kind, hold = MACHINES[machine]
    return dict(kind=kind, hold=float(hold), run=float(hold - 10), item=ITEM_MINUTES, items=layout()[machine],
                commit=SYSTEM_COMMIT if kind == 'system' else AFTER_COMMIT,
                purpose='al1-%s-m%d' % ('sys' if kind == 'system' else 'after', machine),
                out=OUT + '/m%d' % machine)


def run_parser():
    """light_run.py's `run` options, the same names and defaults (tools/loop/light_run.py main)."""
    r = argparse.ArgumentParser(prog='al1_launch_plan dry', add_help=False)
    r.add_argument('--commit', required=True)
    r.add_argument('--pin', required=True)
    r.add_argument('--install-lock', required=True)
    r.add_argument('--staged')
    r.add_argument('--sealed-set')
    r.add_argument('--session')
    r.add_argument('--items', required=True)
    r.add_argument('--b1-passes')
    r.add_argument('--arms', default=None)
    r.add_argument('--component', default=None)
    r.add_argument('--frozen-baseline', default=None)
    r.add_argument('--purpose', default='light-dev')
    r.add_argument('--types', default='gpu_1x_a10')
    r.add_argument('--hold-minutes', type=float, default=120)
    r.add_argument('--run-minutes', type=float, default=100)
    r.add_argument('--item-minutes', type=float, default=40)
    r.add_argument('--keep-warm', action='store_true')
    r.add_argument('--reuse')
    r.add_argument('--out')
    return r


def args_problem(machine, ns):
    """None when the machine's arguments are the declared layout, else the first difference."""
    if machine not in MACHINES:
        return 'Machine %r is not one of 1 to 6' % machine
    e = expected(machine)
    items = [i for i in ns.items.split(',') if i]
    checks = [
        (items == e['items'], 'items differ from the deal for machine %d' % machine),
        (ns.commit == e['commit'], 'commit is not %s' % e['commit']),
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
    if e['kind'] == 'system':
        checks += [(ns.arms is not None and sorted(ns.arms.split(',')) == ['B1', 'B3'], 'system arms are B3,B1'),
                   (ns.component is None, 'a system machine names no --component'),
                   ((ns.b1_passes or '').replace('\\', '/') == PASSES[0], 'b1 passes are not %s' % PASSES[0])]
    else:
        checks += [(ns.arms == 'B3', 'an after machine runs B3 only'),
                   (ns.component == REASON, 'component reason is not %s' % REASON),
                   (ns.b1_passes is None, 'an after machine names no --b1-passes')]
    for ok, message in checks:
        if not ok:
            return message
    return None


def sha_file(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def staged_problem(folder, digest=STAGED_DIGESTS_SHA256, tables=TABLES, files=STAGED_FILES):
    """None when the staged folder is exactly the handed-over one: staged_digests.json by its SHA-256, every file it
    lists present with its digest, no other file, the declared bundles and file count."""
    listing = os.path.join(folder, 'staged_digests.json')
    if not os.path.isfile(listing):
        return 'staged_digests.json missing'
    if sha_file(listing) != digest:
        return 'staged_digests.json SHA-256 is not %s' % digest
    with open(listing, 'rb') as handle:
        listed = json.loads(handle.read().decode('utf-8'))
    on_disk = set()
    for base, _dirs, names in os.walk(folder):
        for name in names:
            rel = os.path.relpath(os.path.join(base, name), folder).replace('\\', '/')
            if '/' in rel:
                on_disk.add(rel)
    if set(listed) != on_disk:
        return 'files on disk differ from staged_digests.json (%d listed, %d on disk)' % (len(listed), len(on_disk))
    if len(listed) != files:
        return '%d staged files, not %d' % (len(listed), files)
    bundles = sorted({rel.split('/')[0] for rel in listed})
    if bundles != sorted(tables):
        return 'bundles are not %s to %s' % (tables[0], tables[-1])
    for rel, value in sorted(listed.items()):
        if sha_file(os.path.join(folder, *rel.split('/'))) != value:
            return 'staged file %s differs from its digest' % rel
    return None


def light_run_module():
    for p in (os.path.join(ROOT, 'tools', 'loop'), os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'scripts')):
        if p not in sys.path:
            sys.path.insert(0, p)
    import light_run
    return light_run


def command_deal(_a):
    for machine, ids in sorted(layout().items()):
        kind, hold = MACHINES[machine]
        print('M%d %s hold %d run %d tables %d: %s' % (machine, kind, hold, hold - 10, len(ids), ','.join(ids)))
    return 0


def command_staged(a):
    problem = staged_problem(a.staged)
    if problem:
        print('REFUSED: staged: ' + problem)
        return 2
    L = light_run_module()
    passes = L.read(PASSES[0])
    rows, _payload = L.item_list(a.staged, TABLES, passes, ['B3', 'B1'])
    b1 = sum(len(r['b1']['item_ids']) for r in rows)
    if b1 != B1_ROWS:
        print('REFUSED: staged: %d B1 rows, not %d' % (b1, B1_ROWS))
        return 2
    print('staged PASS: %d files equal to staged_digests.json %s; %d bundles; %d B1 rows'
          % (STAGED_FILES, STAGED_DIGESTS_SHA256[:8], len(TABLES), b1))
    return 0


def command_dry(machine, argv):
    ns = run_parser().parse_args(argv)
    problem = args_problem(machine, ns)
    if problem:
        print('REFUSED: M%d: %s' % (machine, problem))
        return 2
    for path, digest in (PIN, LOCK) + ((PASSES,) if ns.b1_passes else ()):
        if sha_file(os.path.join(ROOT, path)) != digest:
            print('REFUSED: M%d: %s SHA-256 is not %s' % (machine, path, digest))
            return 2
    L = light_run_module()
    try:
        L.shimmer_system.boot()
        arms, _ = L.system_decision(ns.arms, None, ns.frozen_baseline, ns.component)   # main()'s first decision
        L.guard.require_purpose(ns.purpose)
        if 'B1' in arms and not ns.b1_passes:
            raise L.LightRefusal('A B1 arm needs --b1-passes')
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
        passes = L.read(ns.b1_passes) if 'B1' in arms else None
        ids = [i for i in ns.items.split(',') if i]
        rows, payload = L.item_list(ns.staged, ids, passes, arms)
        items_archive = L.deterministic_tar(payload)
        machine_record = dict(instance_type='dry', region='dry', hourly_rate=0, name='dry', candidate=None)
        set_name = os.path.basename(os.path.dirname(os.path.normpath(ns.staged))) + '/' + os.path.basename(os.path.normpath(ns.staged))
        plan = L.make_plan('dry-al1-m%d' % machine, commit, code_files, code_archive, set_name, rows, items_archive,
                           pin_bytes, arms, passes, L.filesystem_record(), machine_record, ns.item_minutes * 60,
                           system=system)
    except (L.LightRefusal, L.guard.GuardRefusal) as exc:
        print('REFUSED: M%d: %s' % (machine, exc))
        return 2
    cs = plan['code']['files'].get('config/cell_selection.json')
    if cs != CELL_SELECTION[commit]:
        print('REFUSED: M%d: config/cell_selection.json in the code package is %s, not %s' % (machine, cs, CELL_SELECTION[commit]))
        return 2
    b1 = sum(len(r['b1']['item_ids']) for r in rows if r.get('b1'))
    forecast = L.guard.forecast_usd(ns.hold_minutes, RATE)
    print('M%d dry plan PASS: commit %s arms %s mode %s; tables %d, B1 rows %d; cell_selection %s; code archive %s '
          '(%d files); items list %s; hold %g run %g item %g; guard forecast at %.2f USD/h %.4f USD, cap at most %.4f USD'
          % (machine, commit[:8], ','.join(arms), system.get('mode'), len(rows), b1, cs[:8], plan['code']['archive_sha256'][:12],
             len(code_files), plan['items']['list_sha256'][:12], ns.hold_minutes, ns.run_minutes, ns.item_minutes, RATE,
             forecast, L.guard.CAP_FACTOR * forecast))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ['dry']:
        if len(argv) < 3 or argv[1] != '--machine' or not argv[2].isdigit():
            print('usage: al1_launch_plan.py dry --machine N <light_run run arguments>')
            return 2
        return command_dry(int(argv[2]), argv[3:])
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='command', required=True)
    sub.add_parser('deal')
    s = sub.add_parser('staged')
    s.add_argument('--staged', required=True)
    a = ap.parse_args(argv)
    return command_deal(a) if a.command == 'deal' else command_staged(a)


if __name__ == '__main__':
    sys.exit(main())
