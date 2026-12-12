"""Fixture proof for key_names_guard and hooks/key_config_hook: neutralise, fail, restore, pass. Everything runs on a COPY in
a temporary folder; the real key file, record, trace and ALERT.md are never read or written, and the stand-in value
must reach no record, trace, alert, log or screen."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import types
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'hooks'))
import key_config_hook as hook  # noqa: E402
import key_names_guard as kg  # noqa: E402
import mechanism_common as mc  # noqa: E402
import mechanism_watchdog as wd  # noqa: E402

VALUE = 'fx' * 9                   # stands in for a secret; built, not typed, and never seen outside the fixture file
NAMES = ('ONE_API_KEY', 'TWO_API_KEY', 'LAMBDA_API_KEY', 'MODEL')
Q = chr(34)


def write_cfg(path, names):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(n + ' = ' + Q + VALUE + Q for n in names) + '\n', encoding='utf-8')


def observe_guard():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        cfg, record = tmp / 'api_keys' / 'config.py', tmp / 'rec' / 'key_names_record.json'
        write_cfg(cfg, NAMES)
        copy_whole = cfg.read_bytes()
        sink, out = [], io.StringIO()
        with patch.object(mc, 'alert', lambda *a, **k: sink.append(('alert', a)) or True), \
                patch.object(mc, 'trace', lambda *a, **k: sink.append(('trace', a, k)) or {}), \
                patch.object(kg, 'RECORD', record), patch.object(kg, 'candidates', lambda *a, **k: [('given', cfg)]), \
                contextlib.redirect_stdout(out):
            first = (kg.main([]), kg.load_record(record) == sorted(NAMES))        # first run records the names
            second = kg.main([])                                                  # unchanged: ok
            write_cfg(cfg, [n for n in NAMES if n != 'LAMBDA_API_KEY'])          # neutralise: the name is gone
            third = (kg.main([]), len([s for s in sink if s[0] == 'alert']), kg.load_record(record) == sorted(NAMES))
            cfg.write_bytes(copy_whole)                                           # restore
            fourth = kg.main([])
            write_cfg(cfg, NAMES + ('NEW_TOKEN',))                               # a new name is added, no alert
            fifth = (kg.main([]), 'NEW_TOKEN' in kg.load_record(record))
            write_cfg(cfg, NAMES)
            cfg.unlink()                                                          # no readable file: refuses too
            sixth = kg.main([])
        leak = VALUE in repr(sink) or VALUE in out.getvalue() or VALUE in record.read_text(encoding='utf-8')
        return first, second, third, fourth, fifth, sixth, leak


EXPECT_GUARD = ((0, True), 0, (1, 1, True), 0, (0, True), 1, False)


def observe_forget():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        cfg, record = tmp / 'api_keys' / 'config.py', tmp / 'rec' / 'key_names_record.json'
        write_cfg(cfg, NAMES)
        with patch.object(mc, 'alert', lambda *a, **k: True), patch.object(mc, 'trace', lambda *a, **k: {}), \
                patch.object(kg, 'RECORD', record), patch.object(kg, 'candidates', lambda *a, **k: [('given', cfg)]), \
                contextlib.redirect_stdout(io.StringIO()):
            kg.main([])
            write_cfg(cfg, [n for n in NAMES if n != 'MODEL'])
            before = kg.main([])
            kg.main(['--forget', 'MODEL'])                       # the operator drops it on purpose
            return before, kg.main([])


EXPECT_FORGET = (1, 0)


def observe_wiring():
    """mechanism_watchdog.main runs the guard and records its result in its own trace line."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        cfg, record = tmp / 'api_keys' / 'config.py', tmp / 'rec' / 'key_names_record.json'
        write_cfg(cfg, NAMES)
        record.parent.mkdir()
        record.write_text(json.dumps({'names': list(NAMES) + ['GONE_TOKEN']}), encoding='utf-8')
        sink = []
        stub = lambda: {'result': 'stub'}  # noqa: E731
        mods = {n: types.SimpleNamespace(check=stub) for n in ('sync_watch', 'handback_watch', 'promise_watch', 'login_name_watch')}
        mods['rp_watch'] = types.SimpleNamespace(check=lambda ctx: {'result': 'stub'}, core=types.SimpleNamespace(Ctx=lambda **k: None))
        with patch.object(mc, 'alert', lambda *a, **k: True), \
                patch.object(mc, 'trace', lambda name, result, **d: sink.append((name, result, d)) or {}), \
                patch.object(wd, 'check', lambda: {}), patch.object(kg, 'RECORD', record), \
                patch.object(kg, 'candidates', lambda *a, **k: [('given', cfg)]), \
                patch.dict(sys.modules, mods), contextlib.redirect_stdout(io.StringIO()):
            wd.main([])
        line = [x for x in sink if x[0] == 'mechanism_watchdog']
        return len(line), line[0][2].get('key_names_guard') if line else None, VALUE in repr(sink)


EXPECT_WIRING = (1, 'missing GONE_TOKEN', False)


def run_hook(payload, files):
    out = io.StringIO()
    with patch.object(hook, 'LOG', Path(tempfile.gettempdir()) / 'key_config_hook_check_log.jsonl'):
        code = hook.main(stdin=io.StringIO(json.dumps(payload)), stdout=out, files=files)
    text = out.getvalue()
    return code, ('deny' in text), (VALUE in text)


def observe_hook():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        cfg = tmp / 'keyhome' / 'config.py'
        write_cfg(cfg, NAMES)
        files = [cfg]
        other = tmp / 'work' / 'notes.txt'
        rows = (
            ('Write', {'file_path': str(cfg)}),
            ('Edit', {'file_path': str(cfg).replace('\\', '/'), 'old_string': 'a', 'new_string': 'b'}),
            ('Write', {'file_path': str(tmp / 'api_keys' / 'other.py')}),      # any path part api_keys
            ('Read', {'file_path': str(cfg)}),
            ('Bash', {'command': 'echo x >> ' + str(cfg).replace('\\', '/')}),
            ('Bash', {'command': 'cat ../api_keys/config.py'}),
            ('PowerShell', {'command': 'Set-Content -Path ' + str(cfg) + ' -Value x'}),
            ('Bash', {'command': 'echo $SHIMMER_CONFIG_PATH'}),
            ('Write', {'file_path': str(other)}),                              # allowed
            ('Edit', {'file_path': str(HERE / 'key_names_guard.py')}),         # allowed
            ('Bash', {'command': 'py -3.12 tools/loop/key_names_guard.py'}),   # allowed
            ('Grep', {'pattern': 'x', 'path': str(cfg)}),                      # not a listed tool: left to other rules
        )
        got = tuple(run_hook({'tool_name': t, 'tool_input': a}, files) for t, a in rows)
        junk = run_hook({'tool_name': 'Bash'}, files), hook.main(stdin=io.StringIO('not json'), stdout=io.StringIO(), files=files)
        return tuple(g[1] for g in got), tuple(g[2] for g in got), junk[0][1], junk[1]


EXPECT_HOOK = ((True,) * 8 + (False,) * 4, (False,) * 12, False, 0)


def main():
    def every():
        return observe_guard(), observe_forget(), observe_wiring(), observe_hook()
    want = (EXPECT_GUARD, EXPECT_FORGET, EXPECT_WIRING, EXPECT_HOOK)
    first = every()
    with patch.object(kg, 'names_in', lambda path: sorted(NAMES)):            # neutralise the guard: a missing name goes unseen
        guard_off = observe_guard()
    with patch.object(hook, 'decide', lambda payload, files=None: None):       # neutralise the hook: nothing is refused
        hook_off = observe_hook()
    with patch.object(kg, 'check', lambda files=None, record=None: {'result': 'unwired', 'names': [], 'missing': [], 'recorded': []}):
        unwired = observe_wiring()
    again = every()
    if first != want or guard_off == EXPECT_GUARD or hook_off == EXPECT_HOOK or unwired == EXPECT_WIRING or again != want:
        print('FAIL', first, guard_off, hook_off, unwired, again)
        return 1
    print('PASS key_names_guard: names recorded, a missing name refused with one alert and the record kept, restore passes, '
          'new name added, no file refused, forget by the operator, watchdog wiring proved')
    print('PASS key_config_hook: Write, Edit, Read and shell commands naming the key file refused (path, api_keys part, '
          'SHIMMER_CONFIG_PATH), others allowed, a bad payload lets through; neutralise, fail, restore, pass on a copy in '
          'a temp folder, value in no output')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
