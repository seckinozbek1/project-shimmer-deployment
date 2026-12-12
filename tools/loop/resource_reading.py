"""30-minute resource reading of the laptop (D-659 item 3; supervisor batch 2026-11-18 12:30 item E).

    py -3.12 -X utf8 tools/loop/resource_reading.py        # one reading, one trace line

Run by the Windows task ShimmerResourceReading every 30 minutes (pyw.exe, no window), so it does not die
with a Claude session. Each run reads free RAM, free disk on C:, the commit charge (RAM plus page file),
the page file size, how many python and claude processes are open with their memory, the five largest
processes by memory (names only), and the graphics card's memory, load and temperature, then appends one
line to docs/loop/private/mechanism_trace.jsonl (mechanism resource_reading). Below a floor (RAM 2 GiB;
disk: the 12 GiB margin of config/laptop_disk_floor.json, read at each run, since any heavy laptop job needs its
own footprint plus that margin, Seckin 19 Nov 2026 12:03) it writes a dated line at the top of
docs/loop/private/ALERT.md, at most once per hour per floor. It also checks that the 15-minute watchdog has left a trace line in the last 45 minutes (the watchdog
of the watchdog). It also writes the Claude API spend warning (D-S121) at the top of
docs/loop/private/FOR_SECKIN.md once per crossing, through tools/loop/api_spend_warning.py, reading only the local
spend store (moved from the Lambda reaper, retired-mechanisms cut plan stage 0.4; the reaper no longer writes it);
the trace line names what it wrote (api_spend_warning). It deletes and stops nothing.

RAM rule (D-1470, Seckin 12 Dec 2026 09:17): every reading carries no_new_local_work (true when free RAM is under
no_new_local_work_gib of config/launch_ram_floors.json, read at each run through launch_floors) and one ALERT.md line
is written per crossing, below and back above.

Crash trace (D-1471, Seckin 12 Dec 2026 09:18): the last few readings are kept in
docs/loop/private/resource_reading_state.json. When the claude process count falls, the lead heartbeat
(LOOP_HEARTBEAT.txt) turns older than loop_heartbeat.STALE_MINUTES, or the boot time moved (a reboot), one line
"mechanism": "crash_trace" goes to the trace: the causes, the claude count before and after, the last 3 readings
before it, and the Windows event-log lines (Application Error 1000, Windows Error Reporting 1001 and Application Hang
1002, each naming claude.exe; Resource-Exhaustion-Detector 2004, Kernel-Power 41, EventLog 6006 and 6008, User32 1074;
each message cut to 300 characters) from 10 minutes before the previous reading to now, at most six hours back except
for a reboot, whose shutdown lines may be older after a long power-off. The event log is read by one hidden
PowerShell Get-WinEvent call filtered by time and id; a failed read is recorded, never fails the reading.
"""
from __future__ import annotations

import csv
import ctypes
import datetime as dt
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanism_common as mc  # noqa: E402
import launch_floors  # noqa: E402
import api_spend_warning  # noqa: E402
import loop_heartbeat  # noqa: E402

NAME = 'resource_reading'
CRASH = 'crash_trace'
GROUPS = {'python': ('python.exe', 'pythonw.exe', 'py.exe', 'pyw.exe'), 'claude': ('claude.exe',)}
WATCHDOG_STALE_S = 45 * 60
STATE = mc.PRIVATE / 'resource_reading_state.json'
KEEP_READINGS = 6
BEFORE_S = 10 * 60               # event-log lines from 10 minutes before the previous reading
EVENT_SPAN_CAP_S = 6 * 3600      # at most six hours of event log, except for a reboot (its shutdown lines may be older)
REBOOT_TOLERANCE_S = 300         # boot times this close are the same boot
MESSAGE_CHARS = 300
# (log, provider, id, must name claude.exe)
EVENT_RULES = (('Application', 'Application Error', 1000, True),
               ('Application', 'Windows Error Reporting', 1001, True),
               ('Application', 'Application Hang', 1002, True),
               ('System', 'Microsoft-Windows-Resource-Exhaustion-Detector', 2004, False),
               ('System', 'Microsoft-Windows-Kernel-Power', 41, False),
               ('System', 'EventLog', 6006, False),
               ('System', 'EventLog', 6008, False),
               ('System', 'User32', 1074, False),
               ('System', 'Microsoft-Windows-WER-SystemErrorReporting', 1001, False),   # the bugcheck line after a blue screen
               ('System', 'Display', 4101, False))                                     # the graphics driver stopped and recovered
# G-20261212-1300 item 9b: the 12:43 pull came back empty because the Application log's 300-line cap was filled by
# Windows Error Reporting 1001 lines and the ones kept had to name claude.exe, so the machine's own crash reports were
# dropped. A 1001 whose text names one of these buckets is a system crash record and is kept without naming claude.exe.
SYSTEM_CRASH_BUCKETS = ('Event Name: BlueScreen', 'Event Name: LiveKernelEvent')
PER_ID_MAX = 100
ALWAYS_KEPT = (41, 1074, 6006, 6008)   # reboot and power lines are few and decisive: kept whatever the cap
MAX_KEPT = 40                    # the newest this many event lines go to one trace line


def processes():
    """{group: {'count': n, 'mem_gib': x}} from tasklist (names only, no command lines)."""
    out = {g: {'count': 0, 'mem_gib': 0.0} for g in GROUPS}
    done = subprocess.run(['tasklist', '/fo', 'csv', '/nh'], capture_output=True, text=True, timeout=60,
                          stdin=subprocess.DEVNULL, creationflags=mc.no_window())
    for row in csv.reader(io.StringIO(done.stdout)):
        if len(row) < 5:
            continue
        name = row[0].lower()
        kb = int(''.join(ch for ch in row[4] if ch.isdigit()) or 0)
        for g, names in GROUPS.items():
            if name in names:
                out[g]['count'] += 1
                out[g]['mem_gib'] += kb / 1024 / 1024
    for g in out:
        out[g]['mem_gib'] = round(out[g]['mem_gib'], 2)
    return out


def gpu():
    """The graphics card's memory in use, its total, load and temperature from nvidia-smi (G-20261121-1030:
    after the 10:14 graphics driver crash of 21 Nov no record held the card's memory); None when absent."""
    exe = shutil.which('nvidia-smi')
    if not exe:
        return None
    done = subprocess.run([exe, '--query-gpu=memory.used,memory.total,utilization.gpu,temperature.gpu',
                           '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=30,
                          stdin=subprocess.DEVNULL, creationflags=mc.no_window())
    first = (done.stdout.strip().splitlines() or [''])[0]
    parts = [p.strip() for p in first.split(',')]
    if done.returncode != 0 or len(parts) != 4:
        return {'error': 'nvidia-smi exit %d' % done.returncode}
    keys = ('mem_used_mib', 'mem_total_mib', 'util_percent', 'temp_c')
    return {k: (int(v) if v.isdigit() else None) for k, v in zip(keys, parts)}


def top_memory(n=5):
    """The n largest processes by working set, names and GiB only (no command lines)."""
    done = subprocess.run(['tasklist', '/fo', 'csv', '/nh'], capture_output=True, text=True, timeout=60,
                          stdin=subprocess.DEVNULL, creationflags=mc.no_window())
    rows = []
    for row in csv.reader(io.StringIO(done.stdout)):
        if len(row) >= 5:
            rows.append((int(''.join(ch for ch in row[4] if ch.isdigit()) or 0), row[0]))
    rows.sort(reverse=True)
    return [[name, round(kb / 1024 / 1024, 2)] for kb, name in rows[:n]]


def pagefile_gib():
    try:
        return round(os.stat('C:/pagefile.sys').st_size / mc.GIB, 2)
    except OSError:
        return None


def watchdog_age_s(lines, t):
    last = None
    for line in lines:
        if line.get('mechanism') == 'mechanism_watchdog':
            last = line.get('time')
    if not last:
        return None
    try:
        return (t - dt.datetime.fromisoformat(last)).total_seconds()
    except ValueError:
        return None


def boot_time(t):
    """The last boot (the same moment as Win32_OperatingSystem.LastBootUpTime), from GetTickCount64; None off Windows."""
    try:
        ticks = ctypes.windll.kernel32.GetTickCount64
    except AttributeError:
        return None
    ticks.restype = ctypes.c_ulonglong
    return (t - dt.timedelta(milliseconds=ticks())).replace(microsecond=0)


def heartbeat_age_min(t):
    """Minutes since the lead heartbeat (LOOP_HEARTBEAT.txt beside the trace), None when it is absent."""
    stamp = loop_heartbeat.stamp(mc.PRIVATE / loop_heartbeat.LOOP)
    return None if stamp is None else round((t - stamp).total_seconds() / 60.0, 1)


def no_new_local_work(reading):
    """Set reading['no_new_local_work'] (None when RAM could not be read) and its threshold; returns the flag."""
    threshold, source = launch_floors.no_new_local_work_gib()
    ram = reading.get('ram_free_gib')
    flag = None if ram is None else ram < threshold
    reading['no_new_local_work'] = flag
    reading['no_new_local_work_gib'] = threshold
    reading['no_new_local_work_source'] = source
    return flag


def compact(reading, t):
    """What the state file keeps of one reading."""
    procs = reading.get('processes') or {}
    return {'time': mc.iso(t), 'ram_free_gib': reading.get('ram_free_gib'),
            'commit_used_gib': reading.get('commit_used_gib'),
            'claude': procs.get('claude'), 'python': procs.get('python'),
            'top_memory': reading.get('top_memory'), 'boot_time': reading.get('boot_time'),
            'lead_heartbeat_age_min': reading.get('lead_heartbeat_age_min'),
            'no_new_local_work': reading.get('no_new_local_work')}


def load_state():
    try:
        state = json.loads(Path(STATE).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def save_state(state):
    path = Path(STATE)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.writing')
    tmp.write_text(json.dumps(state, indent=1, sort_keys=True), encoding='utf-8', newline='\n')
    os.replace(tmp, path)


def _when(text):
    try:
        t = dt.datetime.fromisoformat(str(text))
    except ValueError:
        return None
    return t if t.tzinfo else t.astimezone()


def event_script(start):
    """The PowerShell text: Get-WinEvent filtered by log, id and start time; JSON {events, errors} on stdout."""
    pairs = []
    for log, _provider, number, _claude in EVENT_RULES:
        if (log, number) not in pairs:
            pairs.append((log, number))
    # one query per log and id: a flood of one id (1001) can no longer use up the cap of the others
    filters = ','.join("@{LogName='%s';Id=%d;StartTime=$s}" % pair for pair in pairs)
    return ("[Console]::OutputEncoding=[Text.Encoding]::UTF8;$s=[datetime]::Parse('%s');$ev=@();$er=@();"
            "foreach($f in @(%s)){$e=$null;"
            "$ev+=@(Get-WinEvent -FilterHashtable $f -MaxEvents %d -ErrorAction SilentlyContinue -ErrorVariable e|"
            "ForEach-Object{$m=[string]$_.Message;if($m.Length -gt 4000){$m=$m.Substring(0,4000)};"
            "[pscustomobject]@{time=$_.TimeCreated.ToString('o');log=$_.LogName;id=$_.Id;provider=$_.ProviderName;"
            "message=$m}});"
            "foreach($x in @($e)){if($x -and $x.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*'){"
            "$er+=[string]$x.Exception.Message}}};"
            "ConvertTo-Json -Compress -Depth 3 -InputObject @{events=@($ev);errors=@($er)}" % (mc.iso(start), filters, PER_ID_MAX))


def run_event_query(start):
    """(raw event dicts, errors) from one hidden PowerShell call; never raises."""
    try:
        done = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass',
                               '-Command', event_script(start)], capture_output=True, text=True, encoding='utf-8',
                              errors='replace', timeout=90, stdin=subprocess.DEVNULL, creationflags=mc.no_window())
    except (OSError, subprocess.SubprocessError) as exc:
        return [], ['%s: %s' % (type(exc).__name__, str(exc)[:200])]
    try:
        got = json.loads(done.stdout.strip() or '{}')
    except ValueError:
        return [], ['exit %d, unreadable output: %s' % (done.returncode, (done.stderr or done.stdout).strip()[:200])]
    events = got.get('events') or []
    if isinstance(events, dict):
        events = [events]
    errors = [str(e)[:200] for e in (got.get('errors') or []) if e]
    if done.returncode != 0:
        errors.append('exit %d: %s' % (done.returncode, (done.stderr or '').strip()[:200]))
    return [e for e in events if isinstance(e, dict)], errors


def select_events(raw):
    """The event lines the crash trace keeps, oldest first, each message cut to MESSAGE_CHARS."""
    out = []
    for event in raw:
        try:
            number = int(event.get('id'))
        except (TypeError, ValueError):
            continue
        provider = str(event.get('provider') or '')
        message = ' '.join(str(event.get('message') or '').split())
        for log, want_provider, want_id, claude_only in EVENT_RULES:
            if number == want_id and provider == want_provider and str(event.get('log') or '') == log:
                if claude_only and 'claude.exe' not in message.lower() and not (
                        number == 1001 and any(b in message for b in SYSTEM_CRASH_BUCKETS)):
                    break
                out.append({'time': event.get('time'), 'log': log, 'id': number, 'provider': provider,
                            'message': message[:MESSAGE_CHARS]})
                break
    out.sort(key=lambda e: str(e['time']))
    rest = [e for e in out if e['id'] not in ALWAYS_KEPT][-MAX_KEPT:]
    return sorted([e for e in out if e['id'] in ALWAYS_KEPT] + rest, key=lambda e: str(e['time']))


def events_since(start):
    """{'from', 'lines', 'errors'}; never raises."""
    try:
        raw, errors = run_event_query(start)
        return {'from': mc.iso(start), 'lines': select_events(raw), 'errors': errors}
    except Exception as exc:  # noqa: BLE001 - the event log never fails the reading
        return {'from': mc.iso(start), 'lines': [], 'errors': ['%s: %s' % (type(exc).__name__, str(exc)[:200])]}


def crash_causes(prev, reading, heartbeat_was_stale):
    """The causes this reading shows against the previous one: claude_count_fell, lead_heartbeat_stale (once per
    stale spell) and reboot. Returns (causes, heartbeat_stale_now)."""
    causes = []
    before = ((prev or {}).get('claude') or {}).get('count')
    after = ((reading.get('processes') or {}).get('claude') or {}).get('count')
    if isinstance(before, int) and isinstance(after, int) and after < before:
        causes.append('claude_count_fell')
    age = reading.get('lead_heartbeat_age_min')
    stale = age is not None and age > loop_heartbeat.STALE_MINUTES
    if stale and not heartbeat_was_stale:
        causes.append('lead_heartbeat_stale')
    old_boot, new_boot = _when((prev or {}).get('boot_time')), _when(reading.get('boot_time'))
    if old_boot and new_boot and abs((new_boot - old_boot).total_seconds()) > REBOOT_TOLERANCE_S:
        causes.append('reboot')
    return causes, stale


def watch(reading, t):
    """The state-keeping part of a reading: the RAM crossing alert and the crash trace. Returns what it did."""
    did = {}
    state = load_state()
    readings = [r for r in state.get('readings') or [] if isinstance(r, dict)]
    prev = readings[-1] if readings else None
    flag = reading.get('no_new_local_work')
    was = state.get('no_new_local_work')
    if flag is not None and flag != bool(was):
        procs = reading.get('processes') or {}
        if flag:
            text = ('RAM under %.1f GiB: %.2f GiB free, no new local work (resource reading, task ShimmerResourceReading). '
                    'Claude processes %s, python processes %s. Nothing was stopped.' % (
                        reading['no_new_local_work_gib'], reading['ram_free_gib'],
                        (procs.get('claude') or {}).get('count', '?'), (procs.get('python') or {}).get('count', '?')))
        else:
            text = ('RAM back above %.1f GiB: %.2f GiB free, local work may start again (resource reading).' % (
                reading['no_new_local_work_gib'], reading['ram_free_gib']))
        mc.alert('resource_no_local_work_' + ('below' if flag else 'above'), text, every=0)
        did['ram_crossing'] = 'below' if flag else 'above'
    if flag is not None:
        state['no_new_local_work'] = flag
    causes, stale = crash_causes(prev, reading, bool(state.get('lead_heartbeat_stale')))
    state['lead_heartbeat_stale'] = stale
    if causes:
        start = t - dt.timedelta(seconds=BEFORE_S)
        prev_t = _when((prev or {}).get('time'))
        if prev_t is not None:
            start = min(start, prev_t - dt.timedelta(seconds=BEFORE_S))
            if 'reboot' not in causes:
                # A reboot is never capped: after a long power-off its shutdown lines (6006, 1074) are older.
                start = max(start, t - dt.timedelta(seconds=EVENT_SPAN_CAP_S))
        events = events_since(start)
        before = ((prev or {}).get('claude') or {}).get('count')
        after = ((reading.get('processes') or {}).get('claude') or {}).get('count')
        details = {'causes': causes, 'claude_count_before': before, 'claude_count_after': after,
                   'last_readings': readings[-3:], 'events': events}
        if 'reboot' in causes:
            details['boot_time_before'] = prev.get('boot_time')
            details['boot_time_after'] = reading.get('boot_time')
            details['shutdown_lines'] = [e for e in events['lines'] if e['id'] == 1074]
        mc.trace(CRASH, 'event', **details)
        did['crash_trace'] = causes
    readings.append(compact(reading, t))
    state['readings'] = readings[-KEEP_READINGS:]
    save_state(state)
    return did


def spend_warning():
    """The Claude API spend warning pass (api_spend_warning.run): {'written': [...]} or {'error': class name}."""
    return api_spend_warning.run()


def main():
    reading = {}
    alerts = []
    try:
        reading.update(mc.memory())
    except OSError as exc:
        reading['memory_error'] = str(exc)
    reading['disk_free_gib'] = round(shutil.disk_usage('C:/').free / mc.GIB, 2)
    reading['pagefile_gib'] = pagefile_gib()
    try:
        reading['processes'] = processes()
    except (OSError, subprocess.SubprocessError) as exc:
        reading['processes_error'] = type(exc).__name__
    try:
        reading['gpu'] = gpu()
        reading['top_memory'] = top_memory()
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        reading['gpu_error'] = type(exc).__name__
    ram = reading.get('ram_free_gib')
    if ram is not None and ram < mc.RAM_FLOOR_GIB:
        alerts.append('ram')
        mc.alert('resource_ram', 'RAM below the 2 GiB floor: %.2f GiB free (resource reading, task '
                 'ShimmerResourceReading). Python processes %s, claude processes %s. Nothing was stopped.' % (
                     ram, reading.get('processes', {}).get('python', {}).get('count', '?'),
                     reading.get('processes', {}).get('claude', {}).get('count', '?')))
    margin, source = launch_floors.margin_gib()
    reading['disk_margin_gib'] = margin
    if reading['disk_free_gib'] < margin:
        alerts.append('disk')
        mc.alert('resource_disk', 'Disk below the %.0f GiB margin (%s rule: heavy laptop work needs its own footprint '
                 'plus this): %.2f GiB free on C: (resource reading, task ShimmerResourceReading). No heavy laptop '
                 'job can start. Nothing was deleted.' % (margin, source, reading['disk_free_gib']))
    age = watchdog_age_s(mc.read_trace(), mc.now())
    reading['watchdog_age_min'] = None if age is None else round(age / 60, 1)
    if age is not None and age > WATCHDOG_STALE_S:
        alerts.append('watchdog')
        mc.alert('watchdog_stale', 'The mechanism watchdog (task ShimmerMechanismWatchdog, every 15 minutes) '
                 'left no trace line for %.0f minutes.' % (age / 60))
    # The Claude API spend warning (cut plan stage 0.4): its one writer; it never stops the reading.
    reading['api_spend_warning'] = spend_warning()
    # D-1470 and D-1471: the RAM flag, its crossing alert and the crash trace; none of it fails the reading.
    t = mc.now()
    try:
        booted = boot_time(t)
        reading['boot_time'] = None if booted is None else mc.iso(booted)
    except (OSError, ValueError) as exc:
        reading['boot_time_error'] = type(exc).__name__
    try:
        reading['lead_heartbeat_age_min'] = heartbeat_age_min(t)
    except (OSError, ValueError) as exc:
        reading['lead_heartbeat_error'] = type(exc).__name__
    if no_new_local_work(reading):
        alerts.append('no_new_local_work')
    try:
        reading['watch'] = watch(reading, t)
    except Exception as exc:  # noqa: BLE001 - the state file or the crash trace never fails the reading
        reading['watch_error'] = '%s: %s' % (type(exc).__name__, str(exc)[:200])
    mc.trace(NAME, 'alert' if alerts else 'ok', below_floor=alerts, **reading)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
