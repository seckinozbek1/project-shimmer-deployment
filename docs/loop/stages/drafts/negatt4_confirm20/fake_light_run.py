"""Stand-in for tools/loop/light_run.py in the c20 launcher's dry run (fixtures only; nd36_c2/fake_light_run.py with
the state root read from $C20_FAKE_STATE_ROOT): no network, no provider, no machine. `run` writes a state.json under
$C20_FAKE_STATE_ROOT/light-fx-<purpose>-<ms>/ as light_run.launch does (name, purpose, rate 1.29, cap_usd = hold x
0.0419 unless fake_controls.json in the state root names another cap or 'refuse' for the purpose, start_epoch,
deadline_epoch = start + cap / rate x 3600 - 600), then lives until TERMINATE_REQUEST appears or `seconds`
(fake_controls.json, default 20) pass, writing TERMINATION_VERIFIED.json at the end. `terminate --name N` touches
TERMINATE_REQUEST, as light_run's command_terminate does (refused when ended)."""
import json
import os
import sys
import time
from pathlib import Path

RATE = 1.29


def arg(argv, name):
    return argv[argv.index(name) + 1]


def main(argv):
    root = Path(os.environ['C20_FAKE_STATE_ROOT'])
    controls = json.loads((root / 'fake_controls.json').read_text(encoding='utf-8')) \
        if (root / 'fake_controls.json').is_file() else {}
    if argv[0] == 'terminate':
        d = root / arg(argv, '--name')
        if not (d / 'state.json').is_file() or (d / 'TERMINATION_VERIFIED.json').exists():
            print('Machine %s is ended or ending' % d.name)
            return 2
        (d / 'TERMINATE_REQUEST').touch()
        print('termination requested for', d.name)
        return 0
    assert argv[0] == 'run'
    purpose, hold = arg(argv, '--purpose'), int(arg(argv, '--hold-minutes'))
    print('fake light_run run: purpose %s items %s commit %s' % (purpose, arg(argv, '--items'), arg(argv, '--commit')[:12]),
          flush=True)
    if controls.get('refuse', {}).get(purpose):
        print('LightRefusal: no gpu_1x_a10 offered (fake); poll again later', flush=True)
        return 2
    cap = controls.get('cap', {}).get(purpose, round(hold * 0.0419, 3))
    start = time.time()
    name = 'light-fx-%s-%d' % (purpose, int(start * 1000))
    d = root / name
    d.mkdir(parents=True)
    state = dict(name=name, dir=str(d), type='gpu_1x_a10', rate=RATE, purpose=purpose, cap_usd=cap, start_epoch=start,
                 deadline_epoch=start + cap / RATE * 3600 - 600)
    (d / 'state.json').write_text(json.dumps(state, indent=1), encoding='utf-8')
    end = start + float(controls.get('seconds', 20))
    while time.time() < end and not (d / 'TERMINATE_REQUEST').exists():
        time.sleep(0.2)
    why = 'terminate request' if (d / 'TERMINATE_REQUEST').exists() else 'run end'
    (d / 'TERMINATION_VERIFIED.json').write_text(json.dumps({'epoch': time.time(), 'why': why}), encoding='utf-8')
    print('fake light_run ended (%s)' % why, flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
