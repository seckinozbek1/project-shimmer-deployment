"""Claude Code status line for the loop: record context and usage figures, print one line.

Claude Code runs this with a JSON object on standard input. It writes
``.claude/loop_status.json`` (UTC time, session id, the context fields and the rate-limit
fields; any of them may be null early in a session), appends each changed weekly reading to
``.claude/loop_status_history.jsonl`` (read by tools/loop/usage_pace.py) and prints a short line. Loop
machinery, not product code.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / '.claude' / 'loop_status.json'
HISTORY_NAME = 'loop_status_history.jsonl'  # beside loop_status.json, one JSON line per kept reading
MIN_GAP_SECONDS = 600  # an unchanged percentage and reset is appended at most every 10 minutes
LOCK = ROOT / 'docs' / 'loop' / 'private' / 'LEAD.lock'
OTHER_NAME = 'loop_status_other.json'  # G-20261213-1500: a session other than the lead's writes here, never OUT


def lead_session_id(lock=LOCK):
    """The session_id named in LEAD.lock while it is held, else None (no lock: every session counts)."""
    try:
        text = Path(lock).read_text(encoding='utf-8', errors='replace')
    except OSError:
        return None
    if 'status: held' not in text:
        return None
    for row in text.splitlines():
        if row.startswith('session_id:'):
            return row.split(':', 1)[1].strip() or None
    return None


def pick(data, *path):
    for key in path:
        if not isinstance(data, dict):
            return None
        data = data.get(key)
    return data


def _last_line(path):
    """The last non-empty line of a small text file, or None."""
    try:
        with open(path, 'rb') as fh:
            fh.seek(0, 2)
            size = fh.tell()
            fh.seek(max(0, size - 4096))
            lines = [x for x in fh.read().decode('utf-8', 'replace').splitlines() if x.strip()]
    except OSError:
        return None
    return lines[-1] if lines else None


def append_history(record, history, now=None):
    """Append one reading to the history file unless it repeats the last one within 10 minutes.

    Returns True when a line was written. Never raises: a failed history write must not break the status line.
    """
    try:
        pct = record.get('seven_day_used_percentage')
        if pct is None:
            return False
        line = {k: record.get(k) for k in ('time_utc', 'seven_day_used_percentage', 'seven_day_resets_at', 'session_id')}
        last = _last_line(history)
        if last:
            try:
                prev = json.loads(last)
                gap = (datetime.fromisoformat(line['time_utc']) - datetime.fromisoformat(prev['time_utc'])).total_seconds()
                if (prev.get('seven_day_used_percentage') == pct
                        and prev.get('seven_day_resets_at') == line['seven_day_resets_at'] and gap < MIN_GAP_SECONDS):
                    return False
            except (ValueError, KeyError, TypeError):
                pass  # an unreadable last line: append
        history = Path(history)
        history.parent.mkdir(parents=True, exist_ok=True)
        with open(history, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(line) + '\n')
        return True
    except Exception:  # noqa: BLE001 - never fail the status line
        return False


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode('utf-8-sig') or '{}')
    except ValueError:
        data = {}
    record = {
        'time_utc': datetime.now(timezone.utc).isoformat(),
        'session_id': data.get('session_id'),
        'context_used_percentage': pick(data, 'context_window', 'used_percentage'),
        'context_remaining_percentage': pick(data, 'context_window', 'remaining_percentage'),
        'context_window_size': pick(data, 'context_window', 'context_window_size'),
        'five_hour_used_percentage': pick(data, 'rate_limits', 'five_hour', 'used_percentage'),
        'five_hour_resets_at': pick(data, 'rate_limits', 'five_hour', 'resets_at'),
        'seven_day_used_percentage': pick(data, 'rate_limits', 'seven_day', 'used_percentage'),
        'seven_day_resets_at': pick(data, 'rate_limits', 'seven_day', 'resets_at'),
    }
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT  # an explicit path is for proofs only
    lead = lead_session_id(Path(sys.argv[2])) if len(sys.argv) > 2 else (lead_session_id() if len(sys.argv) < 2 else None)
    if lead and record['session_id'] and record['session_id'] != lead:
        out = out.parent / OTHER_NAME   # a second session never overwrites the lead's reading (G-20261213-1500)
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(record, indent=1), encoding='utf-8')
    except OSError:
        pass
    append_history(record, out.parent / HISTORY_NAME)
    ctx = record['context_used_percentage']
    five = record['five_hour_used_percentage']
    print('ctx {} | 5h {}'.format('?' if ctx is None else f'{ctx}%', '?' if five is None else f'{five}%'))


if __name__ == '__main__':
    main()
