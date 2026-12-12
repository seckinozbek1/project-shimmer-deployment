"""Daily GitHub issue health: a plain script, no model call (the lead's request, 12 December 2026).

    py -3.12 -X utf8 tools/loop/issue_health.py [--panel DURUM_JSON] [--config FILE]

Each run reads every open issue with `gh issue list` (refused when the count reaches the limit), the panel copy the
lead saves (docs/loop/private/panel/copies, the same globs as panel_freshness), and two facts from the push record
(docs/loop/private/PUSH_RECORD.md), then:

  1. counts the issues with no real review for over stale_days and no "waiting on" line. Real review is only a
     comment whose first line starts with "Triage:" (review_comment_prefix) naming state and next step, or the issue's
     creation inside the window; updatedAt and every other comment are ignored. A waiting-on line counts only from the
     body or a Triage: comment, and must name what is waited on.
  2. lists open issues in finished milestones, issues whose title has Alternatif or Koşullu but whose labels do not
     include alternative or conditional, and issues with no milestone.
  3. compares the panel with the issues: every live panel item (a row whose state is not done, moved or off, in
     OPEN, ISTEK, PLAN, V105 and the REL items) names an issue (#N); every open issue of the milestones beta and 1.0
     appears on the panel; an alternative or conditional counts only when a row names it and no other issue.
     The open count is compared with the panel's GitHub figure (the REL cards' gh open), when it has one.
  4. reads the push time from the newest dated heading of PUSH_RECORD.md and counts the lead commits since the
     source commit of the newest "snapshot commit of lead <sha>" line (only snapshot exports carry lead work; a
     partial push does not reset the count). An unreadable time or count is an alert.
  5. writes docs/loop/private/issue_health.json and prints one line; when a threshold is crossed it puts at most one
     dated line at the top of docs/loop/private/ALERT.md, never repeating an identical line already at the top. Any
     refusal or uncaught exception puts one dated "issue health refused: <reason>" line there, so a pyw run never
     fails silently (an unreadable config falls back to the fixed name ALERT.md under the private folder; if that
     line cannot be written the reason goes to stderr and the exit code is 3). ALERT.md keeps its line endings; a
     missing file starts a fresh one, any other read error refuses; writers are serialised by ALERT.md.lock and the
     file is read again just before the replace.

Only `gh issue` and `gh label` are ever called on GitHub (never gh api, never another subcommand), and git only
for `log` and `rev-list`, never a fetch or push. The private folder is the main checkout's (shared_paths).
Thresholds and names are in config/issue_health.json, read at call time.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
CONFIG = HERE.parents[1] / 'config' / 'issue_health.json'
FIELDS = 'number,title,milestone,labels,updatedAt,createdAt,comments,body'
GH_ALLOWED = ('issue', 'label')
GIT_ALLOWED = ('log', 'rev-list')
REF = re.compile(r'#(\d+)')


class HealthError(Exception):
    """The run is refused with one plain line."""


def load_config(path=None):
    return json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))


# ------------------------------------------------------------------ commands

def command_allowed(argv):
    argv = list(argv)
    if len(argv) >= 2 and argv[0] == 'gh':
        return argv[1] in GH_ALLOWED
    if argv and argv[0] == 'git':
        rest = [a for a in argv[1:]]
        while len(rest) >= 2 and rest[0] == '-C':
            rest = rest[2:]
        return bool(rest) and rest[0] in GIT_ALLOWED
    return False


def run(argv, cwd=None):
    """Default runner: (return code, stdout). Refuses any command outside gh issue, gh label, git log, git rev-list."""
    if not command_allowed(argv):
        raise HealthError('command not allowed: %s' % ' '.join(argv[:2]))
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0) if os.name == 'nt' else 0
    try:
        done = subprocess.run(list(argv), capture_output=True, text=True, encoding='utf-8', errors='replace',
                              timeout=300, stdin=subprocess.DEVNULL, cwd=cwd, creationflags=flags)
    except (OSError, subprocess.SubprocessError) as exc:
        return 127, type(exc).__name__
    return done.returncode, done.stdout or ''


def _call(runner, argv, cwd=None):
    if not command_allowed(argv):
        raise HealthError('command not allowed: %s' % ' '.join(argv[:2]))
    return runner(argv, cwd) if cwd is not None else runner(argv)


# ------------------------------------------------------------------ time

def parse_time(text):
    try:
        t = dt.datetime.fromisoformat(str(text).replace('Z', '+00:00'))
    except (TypeError, ValueError):
        return None
    return t if t.tzinfo else t.astimezone()


def now_local():
    return dt.datetime.now().astimezone()


# ------------------------------------------------------------------ issues

def read_issues(runner, cfg, cwd=None):
    limit = int(cfg['gh_limit'])
    rc, text = _call(runner, ['gh', 'issue', 'list', '--state', 'open', '--limit', str(limit), '--json', FIELDS], cwd)
    if rc != 0:
        raise HealthError('gh issue list failed (exit %s)' % rc)
    try:
        issues = json.loads(text or '')
    except ValueError:
        raise HealthError('gh issue list printed no JSON')
    if not isinstance(issues, list):
        raise HealthError('gh issue list printed no list')
    if len(issues) >= limit:
        raise HealthError('gh issue list returned %d issues, the limit %d: raise gh_limit, the list may be cut'
                          % (len(issues), limit))
    return issues


def is_review_comment(body, cfg):
    """A review comment: its first line starts with the fixed prefix (config review_comment_prefix)."""
    text = str(body or '').lstrip('\ufeff').lstrip()
    first = text.splitlines()[0] if text else ''
    return first.startswith(cfg['review_comment_prefix'])


def last_activity(issue, cfg):
    """The time of the last real review: the issue's creation or a Triage: comment. updatedAt and every other comment
    are ignored."""
    times = [parse_time(issue.get('createdAt'))]
    for c in issue.get('comments') or []:
        if is_review_comment(c.get('body'), cfg):
            times.append(parse_time(c.get('createdAt')))
    times = [t for t in times if t is not None]
    return max(times) if times else None


def names_something(tail, cfg):
    """True when the words after "waiting on" name a person, decision, issue number or event, not only a cycle,
    milestone or version."""
    tail = tail[:int(cfg.get('waiting_named_chars', 80))]
    if re.search(cfg['waiting_named_ref_pattern'], tail):
        return True
    generic = {w.casefold() for w in cfg['waiting_generic_words']}
    version = re.compile(cfg['waiting_generic_version_pattern'])
    for tok in re.findall(r"[^\W_][\w.'-]*", tail.split('.\n')[0].split('\n')[0]):
        tok = tok.strip(".'-").casefold()
        if tok and tok not in generic and not version.match(tok):
            return True
    return False


def waiting_in(text, cfg):
    pat = re.compile(cfg['waiting_pattern'], re.I)
    return any(names_something(text[m.end():], cfg) for m in pat.finditer(str(text or '')))


def has_waiting(issue, cfg):
    """A waiting-on line that names what is waited on, in the body or in a Triage: comment only."""
    if waiting_in(issue.get('body'), cfg):
        return True
    return any(waiting_in(c.get('body'), cfg) for c in issue.get('comments') or []
               if is_review_comment(c.get('body'), cfg))


def milestone_title(issue):
    m = issue.get('milestone')
    return (m or {}).get('title') if isinstance(m, dict) else None


def label_names(issue):
    return {str(l.get('name', '')).casefold() for l in issue.get('labels') or [] if isinstance(l, dict)}


def lacks_milestone(issue):
    return milestone_title(issue) is None


def in_finished_milestone(issue, cfg):
    ms = milestone_title(issue)
    return ms is not None and any(ms.casefold().startswith(f.casefold()) for f in cfg['finished_milestones'])


def issue_findings(issues, cfg, now):
    stale, finished, title_label, no_milestone = [], [], [], []
    limit = dt.timedelta(days=float(cfg['stale_days']))
    words = [w.casefold() for w in cfg['title_words']]
    need = {l.casefold() for l in cfg['title_word_labels']}
    for i in issues:
        n = i.get('number')
        last = last_activity(i, cfg)
        if last is not None and now - last > limit and not has_waiting(i, cfg):
            stale.append(n)
        if lacks_milestone(i):
            no_milestone.append(n)
        elif in_finished_milestone(i, cfg):
            finished.append(n)
        title = str(i.get('title') or '').casefold()
        if any(w in title for w in words) and not (label_names(i) & need):
            title_label.append(n)
    return {'stale': sorted(stale), 'finished_milestone': sorted(finished),
            'title_without_label': sorted(title_label), 'no_milestone': sorted(no_milestone)}


# ------------------------------------------------------------------ panel

def is_live(state, cfg):
    """A panel row is live unless its state is terminal (done, moved, off)."""
    return str(state) not in set(cfg['panel']['terminal_states'])


def panel_rows(panel, cfg):
    """[(section, row, live)] over the sections the panel sync reads; REL items are read inside their cards."""
    pc = cfg['panel']
    out = []
    for section, idx in pc['live_sections'].items():
        for row in (panel or {}).get(section) or []:
            state = row[idx] if isinstance(row, list) and len(row) > idx else None
            out.append((section, row, is_live(state, cfg)))
    rel = pc['rel_section']
    for card in (panel or {}).get(rel) or []:
        for row in (card.get('items') or []) if isinstance(card, dict) else []:
            idx = pc['rel_state_index']
            state = row[idx] if isinstance(row, list) and len(row) > idx else None
            out.append((rel, row, is_live(state, cfg)))
    for section in pc['appear_sections']:
        if section in pc['live_sections'] or section == rel:
            continue
        for row in (panel or {}).get(section) or []:
            out.append((section, row, False))
    return out


def row_refs(row):
    return {int(m) for m in REF.findall(json.dumps(row, ensure_ascii=False))}


def panel_gh_open(panel, cfg):
    """The panel's GitHub open figure: the sum over the REL cards of their gh open (a card's gh is {open, ...} or a
    dict of such dicts); None when no card carries one."""
    total, seen = 0, False
    for card in (panel or {}).get(cfg['panel']['rel_section']) or []:
        gh = card.get('gh') if isinstance(card, dict) else None
        if not isinstance(gh, dict):
            continue
        if isinstance(gh.get('open'), int) and not isinstance(gh.get('open'), bool):
            total, seen = total + gh['open'], True
            continue
        for v in gh.values():
            if isinstance(v, dict) and isinstance(v.get('open'), int):
                total, seen = total + v['open'], True
    return total if seen else None


def row_name(section, row):
    if isinstance(row, list):
        i = 1 if section == 'PLAN' else 0
        return str(row[i] if len(row) > i else row)[:60]
    return str(row)[:60]


def panel_findings(issues, panel, cfg, open_count):
    pc = cfg['panel']
    rows = panel_rows(panel, cfg)
    no_ref = []
    for section, row, live in rows:
        if live and not row_refs(row):
            no_ref.append('%s: %s' % (section, row_name(section, row)))
    own = {l.casefold() for l in pc['own_line_labels']}
    named, own_line = set(), set()
    for _, row, _live in rows:
        refs = row_refs(row)
        named |= refs
        if len(refs) == 1:
            own_line |= refs
    required = {m.casefold() for m in pc['required_milestones']}
    missing = []
    for i in issues:
        ms = milestone_title(i)
        if ms is None or ms.casefold() not in required:
            continue
        n = i.get('number')
        ok = (n in own_line) if (label_names(i) & own) else (n in named)
        if not ok:
            missing.append(n)
    figure = panel_gh_open(panel, cfg)
    return {'items_without_issue': no_ref, 'issues_missing': sorted(missing), 'panel_open': figure,
            'count_differs': figure is not None and figure != open_count}


def load_panel(main, cfg, override=None, now=None):
    """(panel dict or None, path or None, problem text or None): the newest saved copy by its STAMP_ISO."""
    paths = [override] if override else []
    if not override:
        for pattern in cfg['panel']['saved_copies']:
            paths += glob.glob(str(Path(main) / pattern))
    best = None
    for p in paths:
        try:
            body = json.loads(Path(p).read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if not isinstance(body, dict):
            continue
        t = parse_time(body.get('STAMP_ISO'))
        if t is None:
            try:
                t = dt.datetime.fromtimestamp(Path(p).stat().st_mtime).astimezone()
            except OSError:
                continue
        if best is None or t > best[0]:
            best = (t, body, p)
    if best is None:
        return None, None, 'no saved panel copy found'
    age = ((now or now_local()) - best[0]).total_seconds() / 3600.0
    if age > float(cfg['panel']['max_age_hours']):
        return best[1], best[2], 'newest saved panel copy is %.0f hours old' % age
    return best[1], best[2], None


# ------------------------------------------------------------------ push age

def record_text(private, cfg):
    """PUSH_RECORD.md text, or None when it cannot be read."""
    try:
        return (Path(private) / cfg['push']['record_file']).read_text(encoding='utf-8', errors='replace')
    except OSError:
        return None


def last_export_source(private, cfg):
    """The lead commit of the newest export: the last PUSH_RECORD.md line (newest entry wins) naming one."""
    text = record_text(private, cfg) if private is not None else None
    found = re.findall(cfg['push']['record_pattern'], text or '')
    return found[-1] if found else None


def last_push_time(private, cfg):
    """The newest dated heading of PUSH_RECORD.md ("## YYYY-MM-DD HH:MM +03:00 ..."); None when there is none."""
    text = record_text(private, cfg) if private is not None else None
    best = None
    for m in re.finditer(cfg['push']['heading_pattern'], text or '', re.M):
        zone = m.group(3).replace(':', '')
        t = parse_time('%sT%s%s:%s' % (m.group(1), m.group(2), zone[:3], zone[3:5]))
        if t is not None and (best is None or t > best):
            best = t
    return best


def push_facts(runner, cfg, main, now, private=None):
    pc = cfg['push']
    out = {'last_push': None, 'hours': None, 'unpushed': None, 'export_source': None}
    t = last_push_time(private, cfg)
    if t is not None:
        out['last_push'] = t.isoformat(timespec='seconds')
        out['hours'] = round((now - t).total_seconds() / 3600.0, 1)
    sha = last_export_source(private, cfg)
    out['export_source'] = sha
    if sha:
        rc, text = _call(runner, ['git', '-C', str(main), 'rev-list', '--count',
                                  '%s..%s' % (sha, pc['lead_branch'])])
        if rc == 0 and (text or '').strip().isdigit():
            out['unpushed'] = int(text.strip())
    return out


# ------------------------------------------------------------------ one run

def alert_line(rec):
    parts = ['Issue health: %d open' % rec['open'], '%d stale over %s days' % (len(rec['stale']), rec['stale_days'])]
    if rec['finished_milestone']:
        parts.append('%d in finished milestones' % len(rec['finished_milestone']))
    if rec['title_without_label']:
        parts.append('%d Alternatif or Koşullu titles without label' % len(rec['title_without_label']))
    p = rec['panel']
    if p['problem']:
        parts.append('panel: %s' % p['problem'])
    if p['items_without_issue']:
        parts.append('%d panel items without an issue number' % len(p['items_without_issue']))
    if p['issues_missing']:
        parts.append('%d beta or 1.0 issues not on the panel' % len(p['issues_missing']))
    if p['count_differs']:
        parts.append('open count %d, panel says %s' % (rec['open'], p['panel_open']))
    pu = rec['push']
    if pu['hours'] is None:
        parts.append('last push time unknown (no dated heading in PUSH_RECORD.md)')
    if pu['unpushed'] is None:
        parts.append('unpushed lead commits unknown (no readable export line in PUSH_RECORD.md)')
    if rec['push_late']:
        parts.append('last push %.0f hours ago with %d commits waiting' % (pu['hours'], pu['unpushed']))
    return '; '.join(parts) + '. Details: issue_health.json'


def thresholds(rec):
    p = rec['panel']
    return bool(rec['stale'] or rec['finished_milestone'] or p['items_without_issue'] or p['issues_missing']
                or p['count_differs'] or p['problem'] or rec['push_late'] or rec['push']['unpushed'] is None
                or rec['push']['hours'] is None)


def same_as_top(rest, line):
    """True when the first entry under the heading is this same text (the date prefix ignored)."""
    strip = re.compile(r'^\d{4}-\d\d-\d\d \d\d:\d\d [+-]\d{4}: ')
    first = next((l for l in rest.splitlines() if l.strip()), '')
    return strip.sub('', first.strip()) == line


def insert_top(head, rest, dated):
    """The ALERT text with the dated line directly under the heading."""
    return head + '\n\n' + dated + '\n' + (('\n' + rest.lstrip('\n')) if rest.strip() else '')


def write_bytes_atomic(path, data):
    path = Path(path)
    tmp = path.with_name('%s.%d.%s.tmp' % (path.name, os.getpid(), uuid.uuid4().hex[:8]))
    tmp.write_bytes(data)
    os.replace(tmp, path)


def read_alert(path):
    """ALERT.md as text; a missing file starts a fresh one, any other read error refuses."""
    try:
        return Path(path).read_bytes().decode('utf-8')
    except FileNotFoundError:
        return '# ALERT\n'
    except (OSError, UnicodeDecodeError) as exc:
        raise HealthError('ALERT.md cannot be read (%s)' % type(exc).__name__)


def line_ending(raw):
    return '\r\n' if '\r\n' in raw else '\n'


def strip_bom(text):
    return text.lstrip('\ufeff')


LOCK_TRIES = 50
LOCK_WAIT_S = 0.1
LOCK_STALE_S = 300


def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)


@contextlib.contextmanager
def alert_lock(path):
    """The lock file <ALERT.md>.lock, made with O_EXCL and a short retry; a lock older than LOCK_STALE_S is taken
    over. Refuses when it stays held."""
    lock = Path(str(path) + '.lock')
    for _ in range(int(LOCK_TRIES)):
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > LOCK_STALE_S:
                    os.unlink(str(lock))
                    continue
            except OSError:
                pass
            time.sleep(float(LOCK_WAIT_S))
    else:
        raise HealthError('ALERT.md is locked by another writer (%s)' % lock.name)
    try:
        yield
    finally:
        try:
            os.unlink(str(lock))
        except OSError:
            pass


def unchanged_since(path, raw):
    """True when ALERT.md still holds what was read, just before it is replaced."""
    return read_alert(path) == raw


def put_alert(path, line, now):
    """One dated line at the top of ALERT.md; False when the same text is already the top line. The file keeps its
    line endings and loses a leading BOM; the private folder is made when missing; the lock file serialises writers
    and the file is read again just before the replace, so an append made in between is kept."""
    path = Path(path)
    ensure_dir(path.parent)
    with alert_lock(path):
        for _ in range(5):
            raw = read_alert(path)
            eol = line_ending(raw)
            old = strip_bom(raw).replace('\r\n', '\n')
            head, _, rest = old.partition('\n')
            if not head.startswith('# '):
                head, rest = '# ALERT', old
            if same_as_top(rest, line):
                return False
            dated = '%s: %s' % (now.strftime('%Y-%m-%d %H:%M %z'), line)
            data = insert_top(head, rest, dated).replace('\n', eol).encode('utf-8')
            if unchanged_since(path, raw):
                write_bytes_atomic(path, data)
                return True
        raise HealthError('ALERT.md kept changing while it was written')


def one_line(rec):
    p = rec['panel']
    panel = ('panel unchecked (%s)' % p['problem']) if p['panel_missing'] else (
        'panel: %d items without an issue number, %d beta/1.0 issues missing, count %s' % (
            len(p['items_without_issue']), len(p['issues_missing']),
            'differs (panel %s)' % p['panel_open'] if p['count_differs'] else 'ok'))
    pu = rec['push']
    return ('Issue health: %d open; %d stale over %s days with no waiting-on line; %d in finished milestones; '
            '%d Alternatif/Koşullu titles without label; %d without milestone; %s; last push %s hours ago, '
            '%s lead commits since the last export' % (rec['open'], len(rec['stale']), rec['stale_days'], len(rec['finished_milestone']),
                                      len(rec['title_without_label']), len(rec['no_milestone']), panel,
                                      pu['hours'], pu['unpushed']))


def health(main=None, private=None, runner=None, now=None, cfg=None, panel_override=None):
    """One run; returns (record, alert_written)."""
    import shared_paths
    main = Path(main) if main else shared_paths.main_checkout(start=HERE)
    private = Path(private) if private else main.joinpath(*shared_paths.PRIVATE)
    runner = runner or run
    cfg = cfg or load_config()
    now = now or now_local()
    cwd = str(main)
    issues = read_issues(runner, cfg, cwd)
    found = issue_findings(issues, cfg, now)
    panel, panel_path, problem = load_panel(main, cfg, panel_override, now)
    pf = panel_findings(issues, panel, cfg, len(issues)) if panel is not None else {
        'items_without_issue': [], 'issues_missing': [], 'panel_open': None, 'count_differs': False}
    pf['problem'] = problem
    pf['panel_missing'] = panel is None
    pf['copy'] = Path(panel_path).name if panel_path else None
    push = push_facts(runner, cfg, main, now, private)
    late = (push['hours'] is not None and push['hours'] > float(cfg['push']['max_age_hours'])
            and bool(push['unpushed']))
    rec = {'time': now.isoformat(timespec='seconds'), 'open': len(issues), 'stale_days': cfg['stale_days'],
           'stale': found['stale'], 'finished_milestone': found['finished_milestone'],
           'title_without_label': found['title_without_label'], 'no_milestone': found['no_milestone'],
           'panel': pf, 'push': push, 'push_late': late}
    rec['alert'] = thresholds(rec)
    private.mkdir(parents=True, exist_ok=True)
    write_bytes_atomic(private / cfg['record_file'],
                       (json.dumps(rec, indent=1, ensure_ascii=False) + '\n').encode('utf-8'))
    wrote = put_alert(private / cfg['alert_file'], alert_line(rec), now) if rec['alert'] else False
    return rec, wrote


FALLBACK_ALERT_NAME = 'ALERT.md'


def alert_file_name(cfg):
    """The ALERT file name from the config; the fixed name ALERT.md when the config cannot be read."""
    try:
        return (cfg or load_config())['alert_file']
    except Exception:  # noqa: BLE001 - an unreadable config must still reach ALERT.md
        return FALLBACK_ALERT_NAME


def guarded(main=None, private=None, runner=None, now=None, cfg=None, panel_override=None, config_path=None):
    """One run that never fails silently: (exit code, printed line). A refusal or any uncaught exception puts one
    dated "issue health refused: <reason>" line at the top of ALERT.md (the fixed name ALERT.md under the private
    folder when the config cannot be read). Exit code 2 is a refusal that was recorded; 3 is a refusal whose own
    alert line could not be written."""
    now = now or now_local()
    try:
        if cfg is None and config_path:
            cfg = load_config(config_path)
        rec, wrote = health(main=main, private=private, runner=runner, now=now, cfg=cfg, panel_override=panel_override)
        return 0, one_line(rec) + ('; ALERT line written' if wrote else '')
    except Exception as exc:  # noqa: BLE001 - the one place that must catch everything
        if isinstance(exc, HealthError):
            reason = str(exc)
        elif isinstance(exc, (OSError, ValueError)) and config_path and cfg is None:
            reason = 'config unreadable (%s)' % type(exc).__name__
        else:
            reason = '%s: %s' % (type(exc).__name__, str(exc)[:150])
        text = 'issue health refused: %s' % ' '.join(reason.split())
        try:
            import shared_paths
            where = Path(private) if private else shared_paths.main_checkout(start=HERE).joinpath(*shared_paths.PRIVATE)
            put_alert(where / alert_file_name(cfg), text, now)
        except Exception as exc2:  # noqa: BLE001 - the refusal line itself failed
            return 3, '%s; the ALERT line could not be written (%s)' % (text, ' '.join(str(exc2).split())[:120])
        return 2, text


def emit(code, text):
    """The printed line; a refusal whose own ALERT line failed (exit 3) goes to stderr."""
    print(text, file=sys.stderr if code == 3 else sys.stdout)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--panel', help='a panel JSON file instead of the newest saved copy')
    ap.add_argument('--config', help='a config file instead of config/issue_health.json')
    args = ap.parse_args(argv)
    code, text = guarded(panel_override=args.panel, config_path=args.config)
    emit(code, text)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
