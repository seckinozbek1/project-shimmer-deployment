"""Measured weekly usage pace from the status line history (D-1561).

Reads ``.claude/loop_status_history.jsonl`` (written by tools/loop/statusline.py), prints the current weekly percent,
the measured pace in points per hour (least-squares slope over the readings of the last N hours that belong to the
current reset week) and the expected time to a threshold. One plain line, or --json. Read-only.
"""
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MIN_SPAN_HOURS = 1.0
HISTORY = ROOT / '.claude' / 'loop_status_history.jsonl'


def parse_time(value):
    """A datetime (UTC) from an ISO string or epoch seconds, else None."""
    try:
        if isinstance(value, (int, float)) or (isinstance(value, str) and value.strip().replace('.', '', 1).isdigit()):
            return datetime.fromtimestamp(float(value), timezone.utc)
        when = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
        return when if when.tzinfo else when.replace(tzinfo=timezone.utc)
    except (ValueError, TypeError, OverflowError, OSError):
        return None


def lead_session_id():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from statusline import lead_session_id as lead
    return lead()


def load(path, session=None):
    """Readings, only of `session` when given (G-20261213-1500: a second session's stale reading skewed the pace)."""
    out = []
    try:
        lines = Path(path).read_text(encoding='utf-8').splitlines()
    except OSError:
        return out
    for line in lines:
        try:
            row = json.loads(line)
            when, pct = parse_time(row['time_utc']), float(row['seven_day_used_percentage'])
        except (ValueError, KeyError, TypeError):
            continue
        if session and row.get('session_id') not in (None, session):
            continue
        if when is not None:
            out.append((when, pct, row.get('seven_day_resets_at')))
    out.sort(key=lambda r: r[0])
    return out


def pace(readings, now=None, hours=6.0, to=99.0, since=None):
    """Result dict. rate is None when there are not enough readings."""
    now = now or datetime.now(timezone.utc)
    result = {'percent': None, 'rate_points_per_hour': None, 'hours': hours, 'threshold': to, 'eta_utc': None,
              'readings_used': 0, 'status': 'not enough readings'}
    if not readings:
        return result
    latest = max(readings, key=lambda r: r[0])
    result['percent'] = latest[1]
    week = [r for r in readings if str(r[2]) == str(latest[2]) and r[0] >= max(now - timedelta(hours=hours), since or now - timedelta(hours=hours))]
    result['readings_used'] = len(week)
    if len({r[1] for r in week}) < 2 or (week[-1][0] - week[0][0]) < timedelta(hours=MIN_SPAN_HOURS):
        return result
    xs = [(r[0] - week[0][0]).total_seconds() / 3600 for r in week]
    ys = [r[1] for r in week]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    var = sum((x - mx) ** 2 for x in xs)
    rate = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / var
    result['rate_points_per_hour'] = round(rate, 3)
    result['status'] = 'ok'
    if latest[1] >= to:
        result['eta_utc'] = latest[0].isoformat()
    elif rate > 0:
        result['eta_utc'] = (latest[0] + timedelta(hours=(to - latest[1]) / rate)).isoformat()
    return result


def line(res):
    if res['percent'] is None:
        return 'usage_pace: no readings'
    head = 'usage_pace: weekly %s%%' % res['percent']
    if res['rate_points_per_hour'] is None:
        return head + ', not enough readings for a pace over the last %sh' % res['hours']
    tail = 'pace %.2f points/hour over the last %sh' % (res['rate_points_per_hour'], res['hours'])
    if res['eta_utc'] is None:
        return '%s, %s, %s%% not reached at this pace' % (head, tail, res['threshold'])
    return '%s, %s, %s%% expected at %s UTC' % (head, tail, res['threshold'], res['eta_utc'][:16].replace('T', ' '))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--hours', type=float, default=6.0)
    ap.add_argument('--to', type=float, default=99.0)
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--file', default=str(HISTORY))
    ap.add_argument('--session', default=None, help='only this session id (default: the one LEAD.lock names)')
    ap.add_argument('--any-session', action='store_true', help='every session, as before G-20261213-1500')
    ap.add_argument('--since', default=None, help='ISO time: only readings from then on (a session\'s own minutes)')
    args = ap.parse_args(argv)
    session = None if args.any_session else (args.session or lead_session_id())
    res = pace(load(args.file, session), hours=args.hours, to=args.to,
               since=parse_time(args.since) if args.since else None)
    res['session'] = session
    print(json.dumps(res) if args.json else line(res))
    return 0


if __name__ == '__main__':
    sys.exit(main())
