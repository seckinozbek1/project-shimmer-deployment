"""The lead's waiting marker and restart request (G-20261213-1410, Seckin's order of 13 December 2026 14:06; D-1617).

Last night the lead waited from 02:25 to 13:16 for STOP_ALLOWED, read no inbox and did no other work. This file
makes a wait visible to the scripts that act on it:

- `set --for WHAT [--meanwhile GOAL ...]` writes docs/loop/private/LEAD_WAITING.json {for, since, meanwhile}.
  A second set for the same WHAT keeps the first `since`, so a wait polled again does not restart its clock.
- `clear` removes it (an answer came). `status` prints it.
- `restart --why TEXT` records a restart request (RESTART_REQUEST.json) and sets the marker "STOP_ALLOWED for a
  restart". A restart request never blocks work: after RESTART_CARRY_ON_MIN minutes with no STOP_ALLOWED,
  `restart_overdue` says so, inbox_wait.py prints "carry on in this session and compact" and the request is
  moved to RESTART_REQUEST.expired.json.

Readers: tools/loop/alert_push.py (kind lead_waiting: over 30 minutes it fires the one emergency wake with
"waiting for <what> since <time>", again every 2 hours while the wait lasts) and docs/loop/private/inbox_wait.py
(every poll: the inbox first, then the restart rule, then the meanwhile goals). Writes only the two files above.
LEAD_WAITING_ROOT points a fixture at a temp folder.
"""
import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKER = 'LEAD_WAITING.json'
RESTART = 'RESTART_REQUEST.json'
RESTART_EXPIRED = 'RESTART_REQUEST.expired.json'
RESTART_CARRY_ON_MIN = 30


def private_dir(private=None):
    return Path(private or os.environ.get('LEAD_WAITING_ROOT') or ROOT / 'docs' / 'loop' / 'private')


def now_local():
    return dt.datetime.now().astimezone()


def _read(path):
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _write(path, data):
    tmp = Path(str(path) + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(tmp, path)


def read_marker(private=None):
    data = _read(private_dir(private) / MARKER)
    if not data or not data.get('for') or not data.get('since'):
        return None
    try:
        data['_since'] = dt.datetime.fromisoformat(data['since'])
    except ValueError:
        return None
    return data


def set_marker(what, meanwhile=(), private=None, now=None):
    now = now or now_local()
    old = read_marker(private)
    since = old['since'] if old and old['for'] == what else now.isoformat(timespec='seconds')
    data = {'for': what, 'since': since, 'meanwhile': list(meanwhile) or (old or {}).get('meanwhile', [])}
    _write(private_dir(private) / MARKER, data)
    return data


def clear_marker(private=None):
    path = private_dir(private) / MARKER
    if path.exists():
        os.replace(path, private_dir(private) / (MARKER + '.cleared'))
        return True
    return False


def waiting(private=None, now=None, minutes=30):
    """(True, 'waiting for X since HH:MM') when the marker is older than `minutes`; STOP_ALLOWED ends a wait for it."""
    now = now or now_local()
    data = read_marker(private)
    if not data:
        return False, None
    if (private_dir(private) / 'STOP_ALLOWED').exists() and 'STOP_ALLOWED' in data['for']:
        return False, None
    age = (now - data['_since']).total_seconds() / 60
    if age > minutes:
        return True, 'waiting for %s since %s (%d minutes)' % (data['for'], data['_since'].strftime('%Y-%m-%d %H:%M'), age)
    return False, None


def request_restart(why, private=None, now=None):
    now = now or now_local()
    _write(private_dir(private) / RESTART, {'time': now.isoformat(timespec='seconds'), 'why': why})
    return set_marker('STOP_ALLOWED for a restart (%s)' % why[:80], private=private, now=now)


def restart_overdue(private=None, now=None, minutes=RESTART_CARRY_ON_MIN, expire=True):
    """The carry-on text when a restart request is over `minutes` old with no STOP_ALLOWED, else None. With
    expire, the request is moved aside and the marker cleared, so the rule fires once per request."""
    now = now or now_local()
    pdir = private_dir(private)
    req = _read(pdir / RESTART)
    if not req or (pdir / 'STOP_ALLOWED').exists():
        return None
    try:
        asked = dt.datetime.fromisoformat(req['time'])
    except (KeyError, ValueError):
        return None
    age = (now - asked).total_seconds() / 60
    if age <= minutes:
        return None
    text = ('Restart request of %s (%s) has had no STOP_ALLOWED for %d minutes: carry on in this session now, '
            'run /compact, and keep every goal moving (G-20261213-1410 point 4).' % (asked.strftime('%H:%M'),
                                                                                       req.get('why', ''), age))
    if expire:
        req['expired'] = now.isoformat(timespec='seconds')
        _write(pdir / RESTART_EXPIRED, req)
        (pdir / RESTART).unlink()
        marker = read_marker(private)
        if marker and marker['for'].startswith('STOP_ALLOWED for a restart'):
            clear_marker(private)
    return text


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('set')
    s.add_argument('--for', dest='what', required=True)
    s.add_argument('--meanwhile', action='append', default=[])
    sub.add_parser('clear')
    sub.add_parser('status')
    r = sub.add_parser('restart')
    r.add_argument('--why', required=True)
    args = ap.parse_args(argv)
    if args.cmd == 'set':
        print(json.dumps(set_marker(args.what, args.meanwhile), ensure_ascii=False))
    elif args.cmd == 'clear':
        print('cleared' if clear_marker() else 'no marker')
    elif args.cmd == 'restart':
        print(json.dumps(request_restart(args.why), ensure_ascii=False))
    else:
        data = read_marker()
        late, text = waiting()
        print(json.dumps({k: v for k, v in (data or {}).items() if not k.startswith('_')}, ensure_ascii=False)
              if data else 'no marker', '| over 30 min:', text if late else 'no')
    return 0


if __name__ == '__main__':
    sys.exit(main())
