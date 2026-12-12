#!/usr/bin/env python3
"""Proofs for tools/loop/statusline.py history and tools/loop/usage_pace.py (D-1561), on invented readings in a
temporary directory. Each proof is run as built (passes), neutralised (must fail), restored and run again (passes).

  append_skip      an unchanged percent and reset within 10 minutes is not appended; a change, or 10 minutes, is
  pace_slope       a synthetic 2 points/hour series gives slope 2.0 and the expected time to 99
  week_boundary    readings of an earlier reset week are left out of the slope
  not_enough       one distinct value, or a span under one hour, gives 'not enough readings'
  write_failure    a history path that cannot be written leaves the status line printing and loop_status.json written
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import statusline as sl  # noqa: E402
import usage_pace as up  # noqa: E402

T0 = datetime(2026, 12, 12, 8, 0, tzinfo=timezone.utc)
NOW = T0 + timedelta(hours=5)


def rec(minutes, pct, reset='R1'):
    return {'time_utc': (T0 + timedelta(minutes=minutes)).isoformat(), 'seven_day_used_percentage': pct,
            'seven_day_resets_at': reset, 'session_id': 's'}


def series(points):
    return [(T0 + timedelta(minutes=m), p, r) for m, p, r in points]


def observe_append_skip():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        hist = Path(tmp) / 'h.jsonl'
        got = [sl.append_history(rec(m, p), hist) for m, p in ((0, 50), (5, 50), (11, 50), (12, 51))]
        got.append(sl.append_history(rec(13, 51, 'R2'), hist))
        got.append(sl.append_history(rec(14, None), hist))
        return got, len(hist.read_text(encoding='utf-8').splitlines())


def expected_append_skip():
    return [True, False, True, True, True, False], 4


def neutralise_append_skip():
    return patch.object(sl, 'MIN_GAP_SECONDS', 0)


def observe_pace_slope():
    res = up.pace(series([(m, 40 + m / 30, 'R1') for m in range(0, 301, 30)]), now=NOW, hours=6, to=99)
    return res['rate_points_per_hour'], res['percent'], res['eta_utc'][:16]


def expected_pace_slope():
    return 2.0, 50.0, _eta()


def _eta():
    return (T0 + timedelta(hours=5) + timedelta(hours=(99 - 50) / 2)).isoformat()[:16]


def neutralise_pace_slope():
    return patch.object(up, 'timedelta', lambda **k: timedelta(hours=k.get('hours', 0) * 2))


def observe_week_boundary():
    old = [(0, 90, 'R0'), (30, 91, 'R0'), (60, 92, 'R0')]
    new = [(120, 10, 'R1'), (180, 12, 'R1'), (240, 14, 'R1')]
    return up.pace(series(old + new), now=NOW, hours=6)['rate_points_per_hour']


def expected_week_boundary():
    return 2.0


def neutralise_week_boundary():
    return patch.object(up, 'str', lambda v: 'same', create=True)


def observe_not_enough():
    flat = up.pace(series([(0, 50, 'R1'), (120, 50, 'R1')]), now=NOW)
    short = up.pace(series([(0, 50, 'R1'), (30, 52, 'R1')]), now=NOW)
    none = up.pace([], now=NOW)
    return flat['status'], short['status'], none['percent'], up.line(short).count('not enough readings')


def expected_not_enough():
    return 'not enough readings', 'not enough readings', None, 1


def neutralise_not_enough():
    return patch.object(up, 'MIN_SPAN_HOURS', 0)


def observe_write_failure():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        out = Path(tmp) / 'loop_status.json'
        (Path(tmp) / sl.HISTORY_NAME).mkdir()  # a directory where the history file belongs: the append fails
        payload = json.dumps({'session_id': 's', 'rate_limits': {'seven_day': {'used_percentage': 40, 'resets_at': 1}}})
        buf = io.StringIO()
        with patch.object(sys, 'argv', ['statusline.py', str(out)]), \
                patch.object(sys, 'stdin', type('S', (), {'buffer': io.BytesIO(payload.encode())})()), \
                contextlib.redirect_stdout(buf):
            sl.main()
        return buf.getvalue().startswith('ctx'), json.loads(out.read_text(encoding='utf-8'))['seven_day_used_percentage']


def expected_write_failure():
    return True, 40


def neutralise_write_failure():
    def bare(record, history, now=None):
        with open(history, 'a', encoding='utf-8') as fh:  # the unguarded write
            fh.write('x')
    return patch.object(sl, 'append_history', bare)


PROOFS = ('append_skip', 'pace_slope', 'week_boundary', 'not_enough', 'write_failure')


def caught(fn):
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001
        return 'raised %s' % type(exc).__name__


def run_all():
    done, space = [], globals()
    for name in PROOFS:
        observe, expected, neutralise = space['observe_' + name], space['expected_' + name], space['neutralise_' + name]
        try:
            first = observe()
            with neutralise():
                broken = caught(observe)
            again = observe()
        except Exception as exc:  # noqa: BLE001
            return 'FAIL', '%s: %s %s' % (name, type(exc).__name__, str(exc)[:300])
        if first != expected():
            return 'FAIL', '%s as built: %s' % (name, str(first)[:600])
        if broken == expected():
            return 'FAIL', '%s still passes when neutralised' % name
        if again != expected():
            return 'FAIL', '%s after restore: %s' % (name, str(again)[:400])
        done.append('%s (neutralised: %s)' % (name, str(broken)[:100]))
    return 'PASS', '%d proofs, each neutralise, fail, restore, pass: %s' % (len(done), '; '.join(done))


if __name__ == '__main__':
    status, detail = run_all()
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
