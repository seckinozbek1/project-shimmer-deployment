"""Shared pieces of the RunPod tools: limits, key, clock, alerts, the ledger and the spend view.

The limits (config/runpod_limits.json) are read at every call, never cached. Private records live in
docs/loop/private/runpod/ of the main checkout:

  ledger.jsonl            opened (once, rp_ledger.py), intent, created, create_unknown, create_refused, closed, billed (append only)
  ledger_mark.json        how many lines the ledger has had and their hash: a missing or cut ledger shows
  reaper_heartbeat.json   the last reaper pass;  reaper_trace.jsonl  one line per pass
  packages/               what rp_work.py sent (what it fetches lies outside this folder, see Ctx.results)
  STOP_ALL                while this file exists (RULES rule 24) the reaper terminates every pod of ours and
                          every launch is refused

The limits file and its launches_enabled switch govern STARTING only. Listing, reading and ending never ask either.

Spend counted against the hard limit is the worst case until a bill is read: a launch counts at its full cost cap, or
at our clock figure when that is more; once RunPod's bill is read, at the bill. Declared network volumes count by the
month. A missing, cut or unreadable ledger raises LedgerError: nothing is launched on it.
A key value is never printed, logged, hashed or put in an error.
"""
from __future__ import annotations

import ast
import contextlib
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOOP = ROOT / 'tools' / 'loop'
TASK = 'ShimmerRunpodReaper'
PREFIX = 'shimmer-rp-'
NAME_RE = re.compile(r'shimmer-rp-([a-z0-9-]{3,40})-d(\d{8}t\d{6}z)')
ID_RE = re.compile(r'[a-z0-9][a-z0-9-]{1,38}[a-z0-9]')
HOURS_PER_MONTH = 730.0
REAPER_PERIOD_S = 300
OVERRUN_S = REAPER_PERIOD_S + 120        # a pod past its deadline may live one reaper period and a margin more
HEARTBEAT_MAX_S = 2 * REAPER_PERIOD_S + 60
KEY_NAMES = ('RUNPOD_API_KEY',)
EVENTS = ('opened', 'intent', 'created', 'create_unknown', 'create_refused', 'closed', 'billed')
OK, REFUSED, UNCONFIRMED = 0, 2, 3


class Refused(Exception):
    """A guard said no; nothing was done."""


class NoKey(Refused):
    """No key file holds the key (one that cannot be read is another matter)."""


class LedgerError(Exception):
    """The ledger cannot be read whole."""


def stamp(t):
    return t.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def parse(text):
    t = datetime.fromisoformat(str(text).replace('Z', '+00:00'))
    if t.tzinfo is None:
        raise ValueError('a time without a zone')
    return t.astimezone(timezone.utc)


def number(value, low=0.0):
    """value as a finite float of at least `low`, else ValueError (bool and text are not numbers)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or abs(value) > 1e12 \
            or not math.isfinite(value) or value < low:
        raise ValueError('not a number of at least %s' % low)
    return float(value)


class Ctx:
    """Where the records live and which clock, alert and task reader are used; a proof injects all of them."""

    def __init__(self, private=None, limits=None, now=None, alert=None, task_xml=None, sleep=time.sleep,
                 results=None):
        self._results = results
        self.dir = Path(private if private is not None else self._private()) / 'runpod'
        self.limits_path = Path(limits or ROOT / 'config' / 'runpod_limits.json')
        self.now = now or (lambda: datetime.now(timezone.utc))
        self._alert = alert or self._real_alert
        self.task_xml = task_xml or self._real_task_xml
        self.sleep = sleep
        self.alert_failed = False
        self.ledger = self.dir / 'ledger.jsonl'
        self.heartbeat = self.dir / 'reaper_heartbeat.json'
        self.trace = self.dir / 'reaper_trace.jsonl'
        self.stop_file = self.dir / 'STOP_ALL'
        self.mark = self.dir / 'ledger_mark.json'
        self.fallback = False        # rp_reaper.make_ctx: the shared records folder could not be found
        self.force_stop = False      # rp_stop.py: the order stands even if its file could not be written

    @staticmethod
    def _loop_module(name):
        if str(LOOP) not in sys.path:
            sys.path.append(str(LOOP))
        return __import__(name)

    @classmethod
    def _private(cls):
        return cls._loop_module('shared_paths').private_dir(start=HERE)

    def results(self):
        """The fetched results: external/s05/RUNPOD_RESULTS of the main checkout. It is outside git and its backups,
        and a part of the verified archive backup."""
        if self._results is None:
            try:
                self._results = self._loop_module('shared_paths').external_dir(start=HERE) / 's05' / 'RUNPOD_RESULTS'
            except Exception as exc:  # noqa: BLE001
                raise Refused('the results folder cannot be found (%s)' % type(exc).__name__) from None
        return Path(self._results)

    def _real_alert(self, key, text):
        self._loop_module('mechanism_common').alert('runpod:' + key, text)

    def alert(self, key, text):
        """One ALERT.md line (at most once an hour per key). A failed write never stops a termination."""
        try:
            self._alert(key, 'RunPod: ' + text)
        except Exception:  # noqa: BLE001 - recorded in the heartbeat and the exit code
            self.alert_failed = True

    def _real_task_xml(self):
        try:
            done = subprocess.run(['schtasks', '/query', '/tn', TASK, '/xml'], capture_output=True, timeout=60,
                                  stdin=subprocess.DEVNULL,
                                  creationflags=self._loop_module('mechanism_common').no_window())
        except (OSError, subprocess.SubprocessError):
            return None
        return done.stdout.decode('utf-8', 'replace').replace('\x00', '') if done.returncode == 0 else None


# ---- limits -----------------------------------------------------------------------------------------------

def limits(ctx):
    """The limits file, read now and checked; Refused when it cannot be read."""
    try:
        cfg = json.loads(ctx.limits_path.read_text(encoding='utf-8'))
        for key, low in (('hard_limit_usd', 0), ('container_disk_usd_per_gb_month', 0), ('smoke_max_minutes', 1),
                         ('max_open_launches', 1), ('smoke_max_usd', 0), ('smoke_max_gpus', 1),
                         ('smoke_min_replies', 1)):
            number(cfg[key], low)
        for v in cfg['declared_network_volumes']:
            number(v['size_gb'], 1)
            number(v['usd_per_gb_month'])
            parse(v['created_utc'])
            if not isinstance(v['id'], str):
                raise ValueError
        if not isinstance(cfg['launches_enabled'], bool):
            raise ValueError
        for n in cfg['smoke_limits'].values():
            number(n)
        number(cfg['smoke_max_items'], 1)
        check_by_form(cfg.get('smoke_limits_by_form') or {})
        for key in ('smoke_allowed_scripts', 'smoke_item_cap_exempt'):
            if not isinstance(cfg[key], list) or not all(isinstance(x, str) for x in cfg[key]):
                raise ValueError
        if not cfg['smoke_allowed_scripts']:
            raise ValueError
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise Refused('config/runpod_limits.json cannot be read (%s)' % type(exc).__name__) from None
    return cfg


BY_FORM_FORMS = ('tier0',)
BY_FORM_KEYS = ('unreadable_per_10',)
BY_FORM_MAX = 1
WRITER_HEAD = ['python3', '-u', 'tools/runpod_jobs/pod_tier0.py']


def check_by_form(by_form):
    """smoke_limits_by_form (G-20261212-2033 item 3, D-1553): {'tier0': {unreadable_per_10: 0 or 1}}.
    Refused: any form other than tier0, any other key (only the category unreadable may be named), a value that is
    not a whole number from 0 to 1."""
    if not isinstance(by_form, dict):
        raise Refused('smoke_limits_by_form is not a mapping')
    for form, entry in by_form.items():
        if form not in BY_FORM_FORMS or not isinstance(entry, dict):
            raise Refused('smoke_limits_by_form names %r: only tier0 may be named' % (form,))
        for key, n in entry.items():
            if key not in BY_FORM_KEYS:
                raise Refused('smoke_limits_by_form[%s] names %r: only unreadable_per_10 may be named' % (form, key))
            if isinstance(n, bool) or not isinstance(n, int) or not 0 <= n <= BY_FORM_MAX:
                raise Refused('smoke_limits_by_form[%s][%s] is not a whole number from 0 to %d' % (form, key, BY_FORM_MAX))


def smoke_allowance(cfg, form, replies, command_head=None):
    """The limits one smoke record is judged at: smoke_limits, raised for the form's own allowance
    (floor(replies * n / 10) for a *_per_10 key). A form not named uses smoke_limits alone. The allowance is given only
    to a smoke launch whose command_head is exactly WRITER_HEAD (pod_tier0.py): the form is what the caller said, the
    command is what the launch ran. (pod_tier0.py also carries the guideline rule writer; no field of the launch tells
    the two apart, and a rule reply is unreadable in the tier0 form, so it cannot pass as one.)"""
    allowed = dict(cfg['smoke_limits'])
    by_form = cfg.get('smoke_limits_by_form') or {}
    check_by_form(by_form)
    if command_head != WRITER_HEAD:
        return allowed
    for key, n in (by_form.get(form) or {}).items():
        category = key[:-len('_per_10')]
        allowed[category] = max(allowed.get(category, 0), int(replies) * n // 10)
    return allowed


def starts_allowed(cfg):
    """Only a literal true lets a pod be started. Ending never asks."""
    return cfg['launches_enabled'] is True


# ---- the key (value never shown) --------------------------------------------------------------------------

def key_files(root=ROOT, environ=None):
    """The key files in scripts/agent_wrapper.candidate_config_paths' order (followed, not imported)."""
    def as_file(p):
        p = Path(p).expanduser()
        return p / 'config.py' if p.is_dir() else p
    env = (os.environ if environ is None else environ).get('SHIMMER_CONFIG_PATH')
    out = [as_file(env)] if env else []
    out.append(root.parent / 'api_keys' / 'config.py')
    pointer = root / '.env_path'
    if pointer.is_file() and pointer.read_text(encoding='utf-8').strip():
        out.append((root / pointer.read_text(encoding='utf-8').strip()).resolve())
    return out


def load_key(files=None, names=KEY_NAMES):
    """The key (the first of `names` found), read with ast (the config is never imported or run). Errors name a class only: a SyntaxError
    carries the source line it stopped at, so it is never printed or chained."""
    for path in key_files() if files is None else files:
        try:
            if not Path(path).is_file():
                continue
            tree = ast.parse(Path(path).read_text(encoding='utf-8'))
        except (OSError, SyntaxError, ValueError) as exc:
            raise Refused('a key file cannot be read (%s)' % type(exc).__name__) from None
        for node in tree.body:
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) \
                    and isinstance(node.value.value, str) and node.value.value.strip() \
                    and any(isinstance(t, ast.Name) and t.id in names for t in node.targets):
                return node.value.value.strip()
    raise NoKey('%s loaded: False' % names[0])


# ---- the ledger -------------------------------------------------------------------------------------------

def _os_lock(f, take):
    if os.name == 'nt':
        import msvcrt
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK if take else msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB if take else fcntl.LOCK_UN)


@contextlib.contextmanager
def ledger_lock(ctx, tries=100):
    """One writer at a time. An OS lock: it goes with its process, so no stale lock can remain."""
    ctx.dir.mkdir(parents=True, exist_ok=True)
    with open(ctx.dir / 'ledger.lock', 'a+b') as f:
        for left in range(tries, 0, -1):
            try:
                _os_lock(f, True)
                break
            except OSError:
                if left == 1:
                    raise Refused('the RunPod ledger is locked by another tool') from None
                time.sleep(0.1)
        try:
            yield
        finally:
            _os_lock(f, False)


def append(ctx, event, launch_id, **fields):
    """One ledger line, on disk before this returns. The caller holds ledger_lock."""
    if event != 'opened' and not ctx.ledger.exists():
        raise LedgerError('the RunPod ledger is missing')
    line = dict(event=event, launch_id=launch_id, time_utc=stamp(ctx.now()), **fields)
    with open(ctx.ledger, 'ab') as f:
        f.write((json.dumps(line, sort_keys=True) + '\n').encode('utf-8'))
        f.flush()
        os.fsync(f.fileno())
    try:
        data = ctx.ledger.read_bytes()
        replace_file(ctx.mark, json.dumps({'lines': data.count(b'\n'), 'sha256': hashlib.sha256(data).hexdigest()}))
    except OSError:             # the line is safe; an older mark still matches the ledger's start
        ctx.alert('ledger_mark', 'the ledger mark could not be written.')
    return line


def replace_file(path, text, tries=5):
    """Write a small file whole; Windows refuses a replace while someone reads the old one, so try again."""
    tmp = path.with_suffix('.%d.tmp' % os.getpid())
    tmp.write_text(text + '\n', encoding='utf-8', newline='\n')
    for left in range(tries, 0, -1):
        try:
            return os.replace(tmp, path)
        except OSError:
            if left == 1:
                raise
            time.sleep(0.1)


class View(dict):
    """{launch_id: {event: its line}}, and the spend carried over from before this ledger was opened."""
    carried = 0.0


def check_mark(mark, data):
    """The ledger still starts with every line the mark counted."""
    start = b''.join(data.splitlines(True)[:mark['lines']])
    if start.count(b'\n') != mark['lines'] or hashlib.sha256(start).hexdigest() != mark['sha256']:
        raise ValueError('a cut ledger')


def opened(rows):
    """The ledger was opened on purpose: its first line says so."""
    if not rows or rows[0].get('event') != 'opened':
        raise ValueError('a ledger nobody opened')


def view(ctx):
    """The ledger as a View (the first line of a kind holds; for billed, the last). The mark is read first: a line
    may be added between the two readings, and a longer ledger is fine."""
    try:
        mark = json.loads(ctx.mark.read_text(encoding='utf-8')) if ctx.mark.exists() else None
        data = ctx.ledger.read_bytes() if ctx.ledger.exists() else b''
        if data and not data.endswith(b'\n'):
            raise ValueError('a torn last line')
        if mark is not None:
            check_mark(mark, data)
        out = View()
        rows = [json.loads(raw) for raw in data.decode('utf-8').splitlines()]
        opened(rows)
        for row in rows:
            event, lid = row['event'], row['launch_id']
            parse(row['time_utc'])
            if event not in EVENTS or not ID_RE.fullmatch(lid):
                raise ValueError('an undeclared line')
            if event == 'opened':
                out.carried += number(row['usd'])
                continue
            if event == 'intent':
                parse(row['deadline_utc'])
                for k in ('cost_cap_usd', 'max_usd_per_hour', 'disk_usd_per_hour'):
                    number(row[k])
            elif lid not in out:
                raise ValueError('a line before its intent')
            if event in ('closed', 'billed'):
                number(row['usd'])
            if event == 'created':
                number(row['usd_per_hour'])
                if not isinstance(row['pod_id'], str):
                    raise ValueError('a pod without an id')
            entry = out.setdefault(lid, {})
            if event == 'billed' or event not in entry:
                entry[event] = row
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise LedgerError('the RunPod ledger cannot be read whole (%s)' % type(exc).__name__) from None
    return out


def is_open(entry):
    return 'closed' not in entry and 'create_refused' not in entry


def rate(entry):
    """USD per hour, container disk included: RunPod's own rate when recorded, else the declared highest."""
    made = entry.get('created')
    return (made['usd_per_hour'] if made else entry['intent']['max_usd_per_hour']) + entry['intent']['disk_usd_per_hour']


def accrued(entry, until):
    """What a launch has cost by our clock. One whose pod was never identified counts its cap at most: its pod is
    listed under its name if it runs at all, and is ended at the deadline the cap covers."""
    usd = max(0.0, (until - parse(entry['intent']['time_utc'])).total_seconds()) / 3600 * rate(entry)
    return usd if 'created' in entry else min(usd, entry['intent']['cost_cap_usd'])


def effective_deadline(entry):
    """The declared deadline, or the moment the cost cap is used up at the real rate, whichever is first."""
    start, end, r = parse(entry['intent']['time_utc']), parse(entry['intent']['deadline_utc']), rate(entry)
    cap = entry['intent']['cost_cap_usd']
    return min(end, start + timedelta(hours=cap / r)) if r > 0 and cap / r < 1e5 else end


def settled(entry):
    """A finished launch: the bill once it is read, the worst case until then."""
    if 'closed' not in entry:
        return 0.0
    if 'billed' in entry:
        return entry['billed']['usd']
    return max(entry['closed']['usd'], entry['intent']['cost_cap_usd'])


def storage_usd(cfg, until):
    return sum(v['size_gb'] * v['usd_per_gb_month'] / HOURS_PER_MONTH *
               max(0.0, (until - parse(v['created_utc'])).total_seconds()) / 3600
               for v in cfg['declared_network_volumes'])


def committed_usd(ctx, cfg, launches, until):
    """Everything spent or promised up to `until`."""
    return launches.carried + storage_usd(cfg, until) + sum(counted(ctx, e) for e in launches.values())


def counted(ctx, entry):
    """What one launch holds of a limit: its cap while it is open (more, if it has cost more)."""
    return max(entry['intent']['cost_cap_usd'], accrued(entry, ctx.now())) if is_open(entry) else settled(entry)


def trial_problem(ctx, cfg, launches, cap):
    """The owner's ceiling (smoke_max_usd) is for the whole first trial: every launch counts, paid ones too, at what
    it cost or may still cost. It holds until he ends the trial."""
    have = sum(counted(ctx, e) for e in launches.values())
    if have + cap > cfg['smoke_max_usd']:
        return 'all launches hold %.2f + cap %.2f, over the %.2f USD for the whole first trial' % (
            have, cap, cfg['smoke_max_usd'])
    return None


def spent_usd(ctx, cfg, launches):
    """What has been spent so far, by our clock."""
    now = ctx.now()
    return launches.carried + storage_usd(cfg, now) + sum(
        accrued(e, now) if is_open(e) else settled(e) for e in launches.values())


def undeclared_volumes(cfg, volumes):
    """Listed network volumes not declared, or larger than declared: their cost is not in the spend view."""
    known = {v['id']: v['size_gb'] for v in cfg['declared_network_volumes']}
    return [v['id'] for v in volumes if v['id'] not in known or v['size'] > known[v['id']]]


# ---- pods -------------------------------------------------------------------------------------------------

def pod_name(launch_id, deadline):
    return PREFIX + launch_id + '-d' + deadline.strftime('%Y%m%dt%H%M%Sz')


def name_parts(name):
    """(launch_id, deadline) written in one of our pod names, or (None, None)."""
    m = NAME_RE.fullmatch(name)
    try:
        return (m.group(1), datetime.strptime(m.group(2), '%Y%m%dt%H%M%Sz').replace(tzinfo=timezone.utc)) if m \
            else (None, None)
    except ValueError:
        return None, None


def still_listed(client, ids):
    """Which of `ids` RunPod still lists (a TERMINATED one no longer bills)."""
    return {p['id'] for p in client.pods() if p['id'] in ids and p['status'] != 'TERMINATED'}


def terminate_and_confirm(ctx, client, ids, tries=4, pause=10):
    """DELETE every id, then list again until each is absent from two listings in a row. Returns the ids NOT
    confirmed gone. One failed delete never stops the next; a delete's answer is never believed, only the
    listing is, and an unreadable listing confirms nothing."""
    ids, clean, left = set(ids), 0, set(ids)
    for attempt in range(tries):
        for pid in sorted(left):
            try:
                client.terminate(pid)
            except Exception:  # noqa: BLE001 - the listing below decides
                pass
        try:
            left = still_listed(client, ids)
            clean = 0 if left else clean + 1
        except Exception:  # noqa: BLE001
            left, clean = set(ids), 0
        if clean >= 2:
            return set()
        if attempt < tries - 1:
            ctx.sleep(pause if left else 2)
    return left or ids


def close_line(ctx, launch_id, reason, usd):
    """Write the one closed line (none when the launch is closed already); spend over the cap alerts."""
    with ledger_lock(ctx):
        entry = view(ctx)[launch_id]
        if is_open(entry):
            over_cap(ctx, launch_id, entry, usd)
            if 'created' not in entry and reason != 'create_refused':
                ctx.alert('unidentified:' + launch_id, 'the pod of launch %s was never identified; its bill cannot be '
                                                       'told apart, so it stays counted at its cap.' % launch_id)
            append(ctx, 'closed', launch_id, reason=reason, usd=round(usd, 4), basis='our clock, an upper figure')


def over_cap(ctx, launch_id, entry, usd):
    if usd > entry['intent']['cost_cap_usd'] + 0.005:
        ctx.alert('over_cap:' + launch_id, 'launch %s cost about %.2f USD against a cap of %.2f.' % (
            launch_id, usd, entry['intent']['cost_cap_usd']))


def stop_ordered(ctx):
    return ctx.force_stop or ctx.stop_file.exists()
