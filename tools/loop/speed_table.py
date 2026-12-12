"""Per-run time and cost table for light runs, from records only.

What it reads (nothing else):
  - every light-* folder found at any depth under each RUN_DIR given
    (for example output/light_runs/ND36C2 or output/light_runs/CAUSAL_FIX2):
      light_run_summary.json   machine name, type, hourly rate, timing (activation,
                               remote, terminate, total, stopped_at_deadline)
      launch_state.json        machine name and purpose when the summary is missing
      results/status.json      remote stage seconds (weights, env, run)
      results/run_results.json entry timer (seconds per plan entry), exit codes
      plan.json                entries, prompt_count per entry, item_ids per entry
  - docs/loop/private/budget_ledger.jsonl termination lines, matched by instance
    name (actual_minutes, actual_cost, launch_requested_utc, time_utc, type,
    price_usd_per_hour, purpose)
  - optionally (--sessions GLOB, repeatable) Claude session result files such as
    docs/loop/private/role_starts/session_result_*.json: total_cost_usd,
    duration_ms and the model names in modelUsage only. The free-text "result"
    field is never printed.

It never opens replies, answers, answer keys, item files or role folders.
It starts no machine and calls no provider.

Wall time is the first ledger launch_requested_utc to the last ledger termination
time_utc of the machines found. Billed minutes and USD are ledger sums; they print
None when a machine has no termination line.

Usage (from the repository root):
  py -3.12 tools/loop/speed_table.py RUN_DIR [RUN_DIR ...] [--items N]
        [--sessions GLOB ...] [--json]
--items N overrides the prompt count as the per-item divisor.
A RUN_DIR may be written RUN_DIR::PURPOSE_REGEX: ledger machines whose purpose
fully matches the regex and that have no named light folder (a launch that left
an empty folder or none) are added from their ledger termination line alone.
"""
import datetime
import glob
import json
import os
import re
import sys

LEDGER = os.path.join('docs', 'loop', 'private', 'budget_ledger.jsonl')


def _load(path):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _ts(s):
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))


def load_ledger(path=LEDGER):
    led = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            if '"termination"' not in line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get('event') == 'termination' and r.get('instance_name'):
                led[r['instance_name']] = r
    return led


def machine_row(d, led):
    s = _load(os.path.join(d, 'light_run_summary.json')) or {}
    ls = _load(os.path.join(d, 'launch_state.json')) or {}
    st = _load(os.path.join(d, 'results', 'status.json')) or {}
    rr = _load(os.path.join(d, 'results', 'run_results.json')) or []
    pl = _load(os.path.join(d, 'plan.json')) or {}
    name = (s.get('machine') or {}).get('name') or ls.get('name')
    entries = ((pl.get('items') or {}).get('list')) or []
    prompts = 0
    items = 0
    for e in entries:
        b = e.get('b1') or {}
        prompts += ((b.get('replay') or {}).get('prompt_count') or 0) if isinstance(b, dict) else 0
        items += len(b.get('item_ids') or []) if isinstance(b, dict) else 0
    stages = {x.get('stage'): x.get('seconds') for x in st.get('stages', [])}
    lr = led.get(name, {}) if name else {}
    return {
        'dir': d.replace('\\', '/'),
        'machine': name,
        'purpose': lr.get('purpose') or ls.get('purpose'),
        'type': lr.get('type') or (s.get('machine') or {}).get('instance_type') or ls.get('type'),
        'rate': lr.get('price_usd_per_hour') or (s.get('machine') or {}).get('hourly_rate') or ls.get('rate'),
        'arms': pl.get('arms'),
        'summary_found': bool(s),
        'remote_exit': s.get('remote_exit'),
        'timing': s.get('timing'),
        'stages': stages,
        'entries_planned': len(entries),
        'entries_ran': len(rr),
        'entry_exit_codes': [x.get('exit_code') for x in rr],
        'entry_seconds': [['%s/%s' % (x.get('item'), x.get('arm')), x.get('seconds')] for x in rr],
        'prompts_planned': prompts,
        'item_ids_planned': items,
        'billed_min': lr.get('actual_minutes'),
        'usd': lr.get('actual_cost'),
        'launch_requested_utc': lr.get('launch_requested_utc'),
        'terminated_utc': lr.get('time_utc'),
    }


def ledger_only_row(name, lr):
    return {
        'dir': None, 'machine': name, 'purpose': lr.get('purpose'), 'type': lr.get('type'),
        'rate': lr.get('price_usd_per_hour'), 'arms': None, 'summary_found': False,
        'remote_exit': None, 'timing': None, 'stages': {}, 'entries_planned': 0, 'entries_ran': 0,
        'entry_exit_codes': [], 'entry_seconds': [], 'prompts_planned': 0, 'item_ids_planned': 0,
        'billed_min': lr.get('actual_minutes'), 'usd': lr.get('actual_cost'),
        'launch_requested_utc': lr.get('launch_requested_utc'), 'terminated_utc': lr.get('time_utc'),
    }


def run_table(run, led, purpose_re=None):
    dirs = sorted(set(glob.glob(os.path.join(run, '**', 'light-*'), recursive=True)))
    dirs = [d for d in dirs if os.path.isdir(d)]
    rows = [machine_row(d, led) for d in dirs]
    if purpose_re:
        seen = {r['machine'] for r in rows}
        for name, lr in sorted(led.items(), key=lambda kv: kv[1].get('launch_requested_utc') or ''):
            if name not in seen and re.fullmatch(purpose_re, lr.get('purpose') or ''):
                rows.append(ledger_only_row(name, lr))
    first = last = None
    for r in rows:
        if r['launch_requested_utc'] and r['terminated_utc']:
            a, b = _ts(r['launch_requested_utc']), _ts(r['terminated_utc'])
            first = a if first is None or a < first else first
            last = b if last is None or b > last else last
    tot = {
        'run': os.path.basename(os.path.normpath(run)),
        'folders': len(rows),
        'machines_billed': sum(1 for r in rows if r['billed_min'] is not None),
        'wall_min': round((last - first).total_seconds() / 60, 1) if first else None,
        'billed_min': sum(r['billed_min'] or 0 for r in rows),
        'usd': round(sum(r['usd'] or 0 for r in rows), 4),
        'remote_s': round(sum(((r['timing'] or {}).get('remote') or 0) for r in rows), 1),
        'run_stage_s': round(sum((r['stages'].get('run') or 0) for r in rows), 1),
        'prompts_planned': sum(r['prompts_planned'] for r in rows),
        'item_ids_planned': sum(r['item_ids_planned'] for r in rows),
        'entries_planned': sum(r['entries_planned'] for r in rows),
        'entries_ran': sum(r['entries_ran'] for r in rows),
    }
    return rows, tot


def session_rows(patterns):
    out = []
    for pat in patterns:
        for p in sorted(glob.glob(pat)):
            j = _load(p)
            if not isinstance(j, dict):
                continue
            out.append({
                'file': p.replace('\\', '/'),
                'total_cost_usd': j.get('total_cost_usd'),
                'duration_ms': j.get('duration_ms'),
                'models': sorted((j.get('modelUsage') or {}).keys()),
                'is_error': j.get('is_error'),
            })
    return out


def main(argv):
    args = list(argv)
    items = None
    sessions = []
    as_json = False
    if '--json' in args:
        args.remove('--json')
        as_json = True
    while '--items' in args:
        i = args.index('--items')
        items = int(args[i + 1])
        del args[i:i + 2]
    while '--sessions' in args:
        i = args.index('--sessions')
        sessions.append(args[i + 1])
        del args[i:i + 2]
    led = load_ledger()
    result = {'runs': [], 'sessions': session_rows(sessions)}
    for run in args:
        purpose_re = None
        if '::' in run:
            run, purpose_re = run.split('::', 1)
        rows, tot = run_table(run, led, purpose_re)
        result['runs'].append({'total': tot, 'machines': rows})
    if as_json:
        print(json.dumps(result, indent=1))
        return 0
    for r in result['runs']:
        tot = r['total']
        print('== %s: %d light folder(s), %d billed machine(s)' % (tot['run'], tot['folders'], tot['machines_billed']))
        for m in r['machines']:
            t = m['timing'] or {}
            print(' %s  %s  %s %s/h  billed %s min  %s USD  exit %s  purpose %s' % (
                m['dir'], m['machine'], m['type'], m['rate'], m['billed_min'], m['usd'], m['remote_exit'], m['purpose']))
            print('   activation %s | weights %s | env %s | run %s | remote %s | terminate %s | total %s | deadline stop %s' % (
                t.get('activation'), m['stages'].get('weights'), m['stages'].get('env'), m['stages'].get('run'),
                t.get('remote'), t.get('terminate'), t.get('total'), t.get('stopped_at_deadline')))
            print('   entries planned %d ran %d, prompts %d, item ids %d; entry s: %s' % (
                m['entries_planned'], m['entries_ran'], m['prompts_planned'], m['item_ids_planned'],
                ', '.join('%s %s' % tuple(kv) for kv in m['entry_seconds'])))
        n = items or tot['prompts_planned']
        print(' TOTAL wall %s min, billed %s min, %s USD, remote %s s, run-stage %s s, prompts %s, item ids %s' % (
            tot['wall_min'], tot['billed_min'], tot['usd'], tot['remote_s'], tot['run_stage_s'],
            tot['prompts_planned'], tot['item_ids_planned']))
        if n:
            print(' per %s (%d): %.3f billed min, %.4f USD' % ('item' if items else 'prompt', n, tot['billed_min'] / n, tot['usd'] / n))
    for s in result['sessions']:
        print(' session %s  %s USD  %s ms  %s' % (s['file'], s['total_cost_usd'], s['duration_ms'], ','.join(s['models'])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
