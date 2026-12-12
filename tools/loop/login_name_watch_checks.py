"""Fixture proof for login_name_watch: neutralise, fail, restore, pass. Fixtures only; no real key file is read and no
real trace or ALERT.md is written."""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import types
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import login_name_watch as kw  # noqa: E402
import mechanism_common as mc  # noqa: E402
import mechanism_watchdog as wd  # noqa: E402

VALUE = 'FIXTUREVALUE0123456789'      # stands in for a secret; it must reach no trace, alert or screen


def fixtures(tmp):
    has, lacks, absent = Path(tmp, 'a.py'), Path(tmp, 'b.py'), Path(tmp, 'none.py')
    has.write_text('# LAMBDA_API_KEY = "in a comment"\nOTHER = "x"\nLAMBDA_API_KEY = "%s"\n' % VALUE, encoding='utf-8')
    lacks.write_text('# LAMBDA_API_KEY = "%s"\nRUNPOD_API_KEY = "%s"\n' % (VALUE, VALUE), encoding='utf-8')
    return has, lacks, absent


def observe():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        has, lacks, absent = fixtures(tmp)
        sink = []
        out = io.StringIO()
        with patch.object(mc, 'alert', lambda *a, **k: sink.append(('alert', a, k)) or True), \
                patch.object(mc, 'trace', lambda *a, **k: sink.append(('trace', a, k)) or {}), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            found = (kw.name_present('LAMBDA_API_KEY', [has]), kw.name_present('LAMBDA_API_KEY', [lacks]),
                     kw.name_present('LAMBDA_API_KEY', [absent, lacks, has]),
                     kw.check([lacks])['result'], kw.check([has])['result'])
            with patch.object(kw, 'key_files', lambda: [lacks]):
                code = kw.main()
        leak = VALUE in repr(sink) or VALUE in out.getvalue() or 'present: False' not in out.getvalue()
        return found, code, len(sink), leak


EXPECTED = (((True, 'a.py'), (False, None), (True, 'a.py'), 'missing LAMBDA_API_KEY', 'ok'), 1, 5, False)


def observe_wiring():
    """mechanism_watchdog.main runs the name check and records its result in its own trace line."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        has, lacks, absent = fixtures(tmp)
        sink = []
        stub = lambda: {'result': 'stub'}  # noqa: E731
        mods = {n: types.SimpleNamespace(check=stub) for n in ('sync_watch', 'handback_watch', 'promise_watch')}
        mods['key_names_guard'] = types.SimpleNamespace(check=stub)      # never the real record from a fixture check
        mods['rp_watch'] = types.SimpleNamespace(check=lambda ctx: {'result': 'stub'}, core=types.SimpleNamespace(Ctx=lambda **k: None))
        with patch.object(mc, 'alert', lambda *a, **k: sink.append(('alert', a)) or True), \
                patch.object(mc, 'trace', lambda name, result, **d: sink.append((name, result, d)) or {}), \
                patch.object(wd, 'check', lambda: {}), patch.object(kw, 'key_files', lambda: [lacks]), \
                patch.dict(sys.modules, mods), contextlib.redirect_stdout(io.StringIO()):
            wd.main([])
        line = [x for x in sink if x[0] == 'mechanism_watchdog']
        leak = VALUE in repr(sink)
        return (len(line), line[0][2].get('login_name_watch') if line else None,
                any(x[0] == 'key_name_watch' for x in sink) or any(x[0] == 'login_name_watch' for x in sink), leak)


EXPECTED_WIRING = (1, 'missing LAMBDA_API_KEY', True, False)


def main():
    first = observe(), observe_wiring()
    with patch.object(kw, 'name_present', lambda name, files=None: (True, 'x')):
        broken = observe(), observe_wiring()
    with patch.object(kw.mc, 'trace', lambda name, result, **d: {}), \
            patch.object(kw, 'check', lambda files=None, names=kw.KEY_NAMES: {'result': 'unwired', 'present': {}}):
        unwired = observe_wiring()
    again = observe(), observe_wiring()
    want = (EXPECTED, EXPECTED_WIRING)
    if first != want or broken == want or again != want or unwired == EXPECTED_WIRING:
        print('FAIL', first, broken, unwired, again)
        return 1
    print('PASS login_name_watch: neutralise, fail, restore, pass, value in no trace, alert or screen, '
          'watchdog wiring proved, fixtures only')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
