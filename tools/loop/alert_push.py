"""Push ALERT.md to the panel and wake only for a real emergency, with no Claude in the routine path
(D-1518; Seckin 12 December 2026, G-20261212-1300 item 3).

    py -3.12 -X utf8 tools/loop/alert_push.py             # one run (the task ShimmerAlertPush, every 10 minutes)
    py -3.12 -X utf8 tools/loop/alert_push.py --no-wake   # copy only; an emergency is recorded but nobody is woken
    py -3.12 -X utf8 tools/loop/alert_push.py --print     # the same, and what it did on screen

On 12 December 2026 alerts reached no one from 03:29 to 09:19: ALERT.md is read only by a live lead or the 30 minute
supervisor check. Every run of this script:

1. Reads ALERT.md (read only) and copies every line not copied before into the panel's status data: the feed file
   docs/loop/private/panel/alerts_feed.json (newest first, `feed_lines` of them) and, when it exists, the key `alarmlar`
   of docs/loop/private/panel/panel_status.json (tools/loop/panel_status.py keeps the key when it rebuilds the file).
   The lead publishes the panel from that file, so an alert reaches the panel at the next write even while the lead
   is busy, and the supervisor reads it there.
2. Decides, by rules in config/alert_push.json, whether any of three things is an emergency: the loop down for over
   30 minutes (LOOP_HEARTBEAT.txt older than that, LOOP_STATE not DONE, no STOP_ALLOWED), money (a RunPod spend or
   limit line), data loss (a backup that did not run or a deletion line). A line over `wake_max_age_min` old never
   wakes. One wake per kind per `cooldown_min`.
3. For an emergency fires the one existing emergency wake: the RemoteTrigger run of the narrowed wake trigger
   (tools/loop/remote_trigger_allow.WAKE_TRIGGER, logged in EMERGENCY_WAKE_LOG.md). A plain script cannot call that tool,
   so it starts one short headless `claude -p` limited to that single call (sonnet, low effort); this is the only
   place the script uses Claude. When that does not deliver, the failure is written at the top of ALERT.md (its own
   marker, never copied again) and kept in the state.

The state file docs/loop/private/alert_push_state.json is the trace: last run, lines copied, every wake and whether it
was delivered. It changes nothing else, deletes nothing and never reads a key or a role file.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mechanism_common as mc  # noqa: E402

NAME = 'alert_push'
CONFIG = HERE.parents[1] / 'config' / 'alert_push.json'
MARKER = 'Emergency (alert_push)'          # a line this script wrote itself is never copied or woken on again
LINE_RE = re.compile(r'^(\d{4}-\d\d-\d\d \d\d:\d\d [+-]\d{4}): (.*)$')


def load_config(path=None):
    cfg = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
    if cfg.get('version') != 1:
        raise ValueError('config/alert_push.json is not a version 1 declaration')
    return cfg


def parse_stamp(text):
    try:
        return dt.datetime.strptime(text, '%Y-%m-%d %H:%M %z')
    except ValueError:
        return None


def read_alert_lines(path):
    """[(time, text, full line)] of the dated lines of ALERT.md, newest first as written."""
    try:
        raw = Path(path).read_bytes().decode('utf-8', 'replace')
    except OSError:
        return []
    out = []
    for line in raw.replace('\r\n', '\n').split('\n'):
        m = LINE_RE.match(line.strip())
        if m:
            t = parse_stamp(m.group(1))
            if t is not None:
                out.append((t, m.group(2), line.strip()))
    return out


def digest(line):
    return hashlib.sha1(line.encode('utf-8')).hexdigest()[:16]


def read_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return default


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.writing')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    os.replace(tmp, path)


def line_kind(text, cfg):
    """'money', 'data_loss' or None for one alert line, by the declared patterns."""
    em = cfg['emergency']
    if text.startswith(MARKER) or any(re.search(p, text, re.I) for p in em.get('exclude_patterns', [])):
        return None
    for kind in ('money', 'data_loss'):
        if any(re.search(p, text, re.I) for p in em[kind + '_patterns']):
            return kind
    return None


def heartbeat_time(path):
    """The loop's last beat: the ISO time that opens LOOP_HEARTBEAT.txt, else the file's own time."""
    try:
        first = Path(path).read_text(encoding='utf-8', errors='replace').split(None, 1)[0]
        return dt.datetime.fromisoformat(first)
    except (OSError, ValueError, IndexError):
        pass
    try:
        return dt.datetime.fromtimestamp(Path(path).stat().st_mtime).astimezone()
    except OSError:
        return None


def loop_down(private, cfg, now):
    """(True, text) when the loop has been silent over loop_down_min minutes and is not stopped on purpose."""
    em = cfg['emergency']
    beat = heartbeat_time(private / em['heartbeat_file'])
    if (private / 'STOP_ALLOWED').exists():
        return False, None
    try:
        state = (private / 'LOOP_STATE.md').read_text(encoding='utf-8', errors='replace')
        if re.search(r'^- Status:\s*DONE', state, re.M | re.I):
            return False, None
    except OSError:
        pass
    if beat is None:
        return True, 'the loop has no heartbeat file'
    age = (now - beat).total_seconds() / 60
    if age > em['loop_down_min']:
        return True, 'the loop has been silent for %d minutes (last beat %s)' % (age, beat.strftime('%H:%M'))
    return False, None


def lead_waiting(private, cfg, now):
    """(True, 'waiting for X since T') when the lead's LEAD_WAITING.json is older than lead_waiting_min minutes
    (G-20261213-1410 point 2, D-1617). The text is the lead's own marker, never an ALERT.md line."""
    minutes = cfg['emergency'].get('lead_waiting_min')
    if not minutes:
        return False, None
    try:
        import lead_waiting as lw
    except ImportError:
        return False, None
    return lw.waiting(private=private, now=now, minutes=minutes)


def cooldown_for(cfg, kind):
    return (cfg['emergency'].get('cooldown_min_by_kind') or {}).get(kind, cfg['emergency']['cooldown_min'])


CLASS_NAMES = {'loop_down': 'the loop is down', 'money': 'a money alert', 'data_loss': 'a data loss alert',
               'lead_waiting': 'the lead is waiting'}


def wake_text(kind, when, detail=None):
    """The one fixed message of a wake: the cause class and the time, never a word of an ALERT.md line. A
    lead_waiting wake carries its reason, 'waiting for <what> since <time>', from the lead's own marker."""
    if kind == 'lead_waiting' and detail:
        return 'EMERGENCY alert_push: %s, %s' % (detail[:200], when.strftime('%Y-%m-%d %H:%M %z'))
    return 'EMERGENCY alert_push: %s, %s' % (CLASS_NAMES.get(kind, 'an alert'), when.strftime('%Y-%m-%d %H:%M %z'))


def wake_command(exe, text, trigger_id):
    """The headless command. RemoteTrigger is a tool the session has (--tools) but is NOT in --allowedTools, so
    the PreToolUse hook tools/loop/remote_trigger_allow.py is the only thing that lets a call through, and it allows
    just the run action on the wake trigger; every other action is refused in dontAsk mode.

    Two repairs of 13 December 2026 (every wake from 12 Dec 14:34 logged 'reply: empty'):
    - `--setting-sources project` loads only .claude/settings.json, which holds the allow hook. The local settings'
      Stop hook (docs/loop/private/continue_hook.py) held this session as if it were the lead (LEAD.lock names no
      session id) until Claude Code's cap of 9 blocks, so the final text was empty; the SessionStart hooks also
      loaded the loop state into it.
    - The run carries no body: the wake trigger answers any added text with HTTP 400 caller_text_resume_only
      ("nothing ran"); a run without text sends the trigger's stored prompt. `text` stays in the wake log only."""
    prompt = ('Call the RemoteTrigger tool exactly once with action "run" and trigger_id "%s", with no body and no '
              'text. If the tool is deferred, load it with ToolSearch first. Do nothing else. Reply with only the '
              'HTTP status of the call, or the error text.' % trigger_id)
    return [exe, '-p', prompt, '--setting-sources', 'project', '--strict-mcp-config', '--tools',
            'RemoteTrigger,ToolSearch', '--allowedTools', 'ToolSearch', '--permission-mode', 'dontAsk', '--model',
            'sonnet', '--effort', 'low', '--no-session-persistence', '--output-format', 'stream-json', '--verbose']


def is_delivery(reply):
    """A reply that opens with an HTTP 2xx status (or is just ok); 'not ok' and an error text are not."""
    return bool(re.match(r'^\s*(?:http\s*)?2\d\d\b|^\s*ok\s*$', reply, re.I))


def _block_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return '\n'.join(c.get('text', '') for c in content if isinstance(c, dict) and c.get('type') == 'text')
    return ''


def tool_reply(stdout):
    """(found, is_error, text) of the RemoteTrigger tool result itself, read from the stream-json events; the
    model's own final text is never taken as the answer (it can say 200 when the call said 400)."""
    ids, found = set(), None
    for line in (stdout or '').splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict) or event.get('type') not in ('assistant', 'user'):
            continue
        content = (event.get('message') or {}).get('content')
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict):
                continue
            if block.get('type') == 'tool_use' and block.get('name') == 'RemoteTrigger':
                ids.add(block.get('id'))
            elif block.get('type') == 'tool_result' and block.get('tool_use_id') in ids and found is None:
                found = (True, bool(block.get('is_error')), _block_text(block.get('content')).strip())
    return found or (False, False, '')


def in_cooldown(wakes, kind, now, minutes):
    last = max((dt.datetime.fromisoformat(w['time']) for w in wakes if w.get('kind') == kind), default=None)
    return bool(last and (now - last).total_seconds() < minutes * 60)


def start_wake(state, state_path, wakes, row):
    """The wake row (and so its cooldown) is on disk before anyone is called: a crash or a hang cannot cause a second wake."""
    wakes.append(row)
    state['wakes'] = wakes[-50:]
    write_json(state_path, state)


def report_wake_failure(alert, em, note):
    alert('alert_push:wake_failed:' + em['kind'],
          '%s: the %s emergency could not wake anyone (%s). The emergency itself: %s'
          % (MARKER, em['kind'].replace('_', ' '), note[:140], em['detail'][:200]), every=3600)


def fire_wake(text, trigger_id, runner=subprocess.run, timeout=240):
    """(delivered, note): one headless claude -p limited to the RemoteTrigger run of the wake trigger."""
    exe = shutil.which('claude') or str(Path.home() / '.local' / 'bin' / 'claude.exe')
    cmd = wake_command(exe, text, trigger_id)
    try:
        done = runner(cmd, cwd=str(mc.MAIN), capture_output=True, text=True, encoding='utf-8', errors='replace',
                      timeout=timeout, stdin=subprocess.DEVNULL, env=dict(os.environ, CLAUDECODE=''),
                      creationflags=mc.no_window())
    except subprocess.TimeoutExpired:
        return False, 'claude timed out after %d s' % timeout
    except OSError as exc:
        return False, 'claude could not start (%s)' % type(exc).__name__
    called, failed, reply = tool_reply(done.stdout)
    delivered = done.returncode == 0 and called and not failed and is_delivery(reply)
    return delivered, ('claude exit %s, %s' % (done.returncode, ('tool result: ' + reply[:120].replace('\n', ' '))
                                                if called else 'RemoteTrigger not called'))


def log_wake(path, when, kind, detail, delivered, note):
    line = '- %s: %s for EMERGENCY (alert_push, %s: %s); %s\n' % (
        when.strftime('%Y-%m-%d %H:%M %z'), 'woken' if delivered else 'NOT woken', kind, detail[:120], note)
    with open(path, 'ab') as stream:          # the log's own lines end with LF
        stream.write(line.encode('utf-8'))


def run(now=None, cfg=None, private=None, wake=True, waker=fire_wake, alert=None, wake_log=True):
    """One run. Returns a dict of what it did; every external effect is injectable for the proofs."""
    cfg = cfg or load_config()
    now = now or mc.now()
    private = Path(private or mc.PRIVATE)
    alert = alert or mc.alert
    state_path = private / cfg['state_file']
    state = read_json(state_path, {})
    seen = set(state.get('seen', []))
    first = not state.get('last_run')
    if first:
        oldest = now - dt.timedelta(hours=cfg['first_run_hours'])
    else:     # a line is stamped to the minute: look a little before the last run, the copied ones are in `seen`
        oldest = dt.datetime.fromisoformat(state['last_run']) - dt.timedelta(minutes=cfg['recheck_min'])
    lines = read_alert_lines(private / 'ALERT.md')
    fresh = [(t, text, full) for t, text, full in lines
             if digest(full) not in seen and not text.startswith(MARKER) and t >= oldest]
    emergencies = []
    for t, text, full in fresh:
        kind = line_kind(text, cfg)
        if kind and t >= now - dt.timedelta(minutes=cfg['emergency']['wake_max_age_min']):
            emergencies.append({'kind': kind, 'detail': text, 'line_time': t.isoformat(timespec='minutes')})
    down, detail = loop_down(private, cfg, now)
    if down:
        emergencies.append({'kind': 'loop_down', 'detail': detail, 'line_time': None})
    late, detail = lead_waiting(private, cfg, now)
    if late:
        emergencies.append({'kind': 'lead_waiting', 'detail': detail, 'line_time': None})
    # copy to the panel's status data
    feed_path = private / cfg['panel_feed']
    feed = read_json(feed_path, {})
    kept = list(feed.get('lines', [])) if isinstance(feed, dict) else []
    kinds = {full: line_kind(text, cfg) for _, text, full in fresh}
    for t, text, full in sorted(fresh, key=lambda x: x[0]):
        kept.insert(0, {'zaman': t.isoformat(timespec='minutes'), 'metin': text[:600], 'acil': bool(kinds.get(full))})
    kept = kept[:cfg['feed_lines']]
    if fresh or not feed_path.exists():
        write_json(feed_path, {'updated': now.isoformat(timespec='seconds'), 'source': 'alert_push', 'lines': kept})
        status_path = private / cfg['panel_status']
        status = read_json(status_path, None)
        if isinstance(status, dict):
            status['alarmlar'] = kept
            write_json(status_path, status)
    # wake
    wakes = list(state.get('wakes', []))
    done = []
    for em in emergencies:
        if in_cooldown(wakes, em['kind'], now, cooldown_for(cfg, em['kind'])):
            continue
        text = wake_text(em['kind'], now, em['detail'])
        row = {'time': now.isoformat(timespec='seconds'), 'kind': em['kind'], 'text': text, 'delivered': None,
               'note': 'started'}
        if wake:
            start_wake(state, state_path, wakes, row)
            try:
                delivered, note = waker(text, cfg['emergency']['trigger_id'])
            except Exception as exc:  # noqa: BLE001 - a failed wake is recorded, never retried in a loop
                delivered, note = False, 'the wake call raised %s' % type(exc).__name__
        else:
            delivered, note = False, 'not fired (--no-wake)'
        row.update(delivered=delivered, note=note)
        done.append(row)
        if wake and wake_log:
            try:
                log_wake(private / cfg['wake_log'], now, em['kind'], em['detail'], delivered, note)
            except OSError:
                pass
        if wake and not delivered:
            report_wake_failure(alert, em, note)
    state.update({'last_run': now.isoformat(timespec='seconds'),
                  'seen': ([digest(f) for _, _, f in fresh] + list(state.get('seen', [])))[:cfg['seen_keep']],
                  'copied_total': state.get('copied_total', 0) + len(fresh), 'runs': state.get('runs', 0) + 1,
                  'wakes': wakes[-50:], 'last_copied': len(fresh),
                  'last_emergencies': [e['kind'] for e in emergencies]})
    write_json(state_path, state)
    return {'copied': len(fresh), 'emergencies': emergencies, 'wakes': done, 'first_run': first}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--no-wake', action='store_true')
    ap.add_argument('--print', action='store_true')
    args = ap.parse_args(argv)
    res = run(wake=not args.no_wake)
    if args.print:
        print('copied %d line(s); emergencies %s; wakes %s' % (
            res['copied'], [e['kind'] for e in res['emergencies']],
            [(w['kind'], w['delivered']) for w in res['wakes']]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
