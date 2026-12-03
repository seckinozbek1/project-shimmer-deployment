"""Rule 32 smoke gate of the dev36 C2 rerun: reads the fetched results of the smoke light item (s01, 2 prompts, one
machine) and runs tools/loop/smoke_gate.py's own classifier over its saved model replies (counts only: never an item id,
a reply text or a key is printed or written). On PASS it writes records/SMOKE_GATE.json (exclusive create), which
nd36c2_launch.py requires before any wave machine.

    py -3.12 -X utf8 nd36c2_smoke.py gate --results DIR --commit C2_FULL_HASH --records DIR
        [--expect-prompts 2] [--advice-key proposals] [--require state --require proposals] [--max-all 0] [--tools TOOLS_LOOP_DIR]
    py -3.12 -X utf8 nd36c2_smoke.py replies --results DIR --out FILE    only writes the replies file

DIR is the light run's fetched folder (output/light_runs/ND36C2/light-.../results): run_results.json (every item exit 0
and integrity passed) and evidence/s01/B1/b1/*/audit/model_replies/*.json and position_retries/audit/model_replies/*.json
(REPLIES-A records: reply.text, backend_ok, decoding.max_new_tokens; payload.form is rendered_prompt for every call).

Two passes of smoke_gate.run_gate (draft rule 32 thresholds, 0 by default): (1) every reply (empty, unreadable, cut,
refused); (2) the advice replies (those whose JSON object has the `proposals` key) with each --require path present in the object read (default
`state` and `proposals`; the entries' rationale is judged by the scorer, not here). The cut category reads output_tokens, which the saved record does not carry: it is counted from the
record's own flag when present and otherwise not available; an overlong reply still falls in unreadable when its last
JSON object is not balanced. The gate also needs run_results.json clean and at least --expect-prompts advice replies.
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
SCHEMA = 'nd36c2-smoke-gate-v1'
DEFAULT_REQUIRE = ['state', 'proposals']


class Refused(Exception):
    pass


def need(cond, why):
    if not cond:
        raise Refused(why)


def reply_files(results):
    root = Path(results) / 'evidence'
    need(root.is_dir(), 'no evidence folder under --results')
    files = sorted(root.glob('*/B1/b1/*/audit/model_replies/*.json')) \
        + sorted(root.glob('*/B1/b1/*/position_retries/audit/model_replies/*.json'))
    need(files, 'no saved model replies under --results (an empty smoke run is not a pass)')
    return files


def rows(results, skipped=None):
    out = []
    for f in reply_files(results):
        try:
            rec = json.loads(f.read_text(encoding='utf-8'))
            reply = rec['reply']
            if reply is None and rec.get('backend_ok') is not False:
                if skipped is not None:
                    skipped.append(1)        # a call whose reply text the record does not hold (the audit calls)
                continue
            reply = reply or {}
        except (OSError, ValueError, KeyError, TypeError):
            out.append({'text': None, 'ok': False})
            continue
        dec = rec.get('decoding') or {}
        row = {'text': reply.get('text'), 'ok': rec.get('backend_ok') is not False,
               'max_new_tokens': dec.get('max_new_tokens')}
        for k in ('output_tokens', 'length_reached_allowance', 'refused'):
            if k in rec:
                row[k] = rec[k]
        out.append(row)
    return out


def run_results_clean(results, expect_items):
    path = Path(results) / 'run_results.json'
    need(path.is_file(), 'no run_results.json under --results')
    value = json.loads(path.read_text(encoding='utf-8'))
    got = [r for r in value if isinstance(r, dict)]
    need(sorted(r.get('item') for r in got) == sorted(expect_items) and
         all(r.get('exit_code') == 0 and r.get('integrity_passed') is True and not r.get('reasons') for r in got),
         'run_results.json: the smoke item is not exit 0 with integrity passed and no reasons')
    return len(got)


def load_gate(tools):
    sys.path[:0] = [str(Path(tools))]
    import smoke_gate
    return smoke_gate


def carries(reader, row, key):
    """True when the reply's last JSON object has the key (presence only; the record form is rendered_prompt for every
    call, so the advice replies are told from the audit replies by their own `proposals` key)."""
    text = row.get('text')
    if not isinstance(text, str) or not text.strip():
        return False
    cand = reader._last_balanced_object(reader._without_fences(text))
    if cand is None:
        return False
    try:
        obj, _ = reader._loads(cand)
    except ValueError:
        return False
    return isinstance(obj, dict) and key in obj


def gate(a):
    sg = load_gate(a.tools)
    need(len(a.commit) == 40, '--commit takes the full 40-character hash')
    n_items = run_results_clean(a.results, a.item.split(','))
    skipped = []
    all_rows = rows(a.results, skipped)
    need(all_rows, 'no reply text saved at all under --results')
    reader = sg.bound_reader()
    advice = [r for r in all_rows if carries(reader, r, a.advice_key)]
    limits = sg.parse_limits([], a.max_all)
    first = sg.run_gate(all_rows, [], limits)
    if not first['over']:
        need(len(advice) >= a.expect_prompts, 'fewer advice replies (%d) than the smoke prompts (%d)' % (len(advice), a.expect_prompts))
    second = sg.run_gate(advice, a.require or DEFAULT_REQUIRE, limits)
    over = {**{k: v for k, v in first['over'].items()}, **{'advice_' + k: v for k, v in second['over'].items()}}
    result = {'schema': SCHEMA, 'commit': a.commit, 'status': 'PASS' if not over else 'FAIL', 'items': n_items,
              'replies_all': first['replies'], 'replies_advice': second['replies'],
              'counts_all': first['counts'], 'counts_advice': second['counts'], 'limits': first['limits'],
              'required': a.require or DEFAULT_REQUIRE, 'calls_without_saved_text': len(skipped), 'over': over,
              'cut_check': 'from the record flag only; output_tokens is not in the saved reply record',
              'note': 'counts only: no item id, no text'}
    print('calls without a saved reply text (audit calls): %d' % len(skipped))
    print('smoke gate: %d replies (%d advice), %s; over: %s' % (first['replies'], second['replies'], result['status'],
                                                              ', '.join('%s %d' % kv for kv in over.items()) or 'none'))
    for k in sg.CATEGORIES:
        print('COUNT %s: all %d advice %d' % (k, first['counts'][k], second['counts'][k]))
    out = Path(a.records) / 'SMOKE_GATE.json'
    need(not out.exists(), 'SMOKE_GATE.json exists already (nothing is overwritten)')
    if result['status'] == 'PASS':
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, 'x', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(result, indent=1, sort_keys=True) + '\n')
    else:
        fail = Path(a.records) / 'SMOKE_GATE_FAIL.json'
        fail.parent.mkdir(parents=True, exist_ok=True)
        if not fail.exists():
            fail.write_text(json.dumps(result, indent=1, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    return 0 if result['status'] == 'PASS' else 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=('gate', 'replies'))
    ap.add_argument('--results', required=True)
    ap.add_argument('--commit', default=None)
    ap.add_argument('--records', default=None)
    ap.add_argument('--out', default=None)
    ap.add_argument('--advice-key', default='proposals', help='the top-level key that marks an advice reply (the others are audit calls)')
    ap.add_argument('--expect-prompts', type=int, default=2)
    ap.add_argument('--require', action='append', default=[])
    ap.add_argument('--max-all', type=int, default=0)
    ap.add_argument('--item', default='s01', help='the smoke light item id (a stand-in run may name another)')
    ap.add_argument('--tools', default=str(REPO / 'tools' / 'loop'))
    a = ap.parse_args(argv)
    try:
        if a.command == 'replies':
            need(a.out and not Path(a.out).exists(), '--out names a new file')
            r = rows(a.results)
            Path(a.out).write_text('\n'.join(json.dumps(x) for x in r) + '\n', encoding='utf-8', newline='\n')
            print('wrote %d replies' % len(r))
            return 0
        need(a.commit and a.records, 'gate needs --commit and --records')
        return gate(a)
    except Refused as r:
        print('refused: %s' % r)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
