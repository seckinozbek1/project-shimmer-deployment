"""Addendum A2 composer of the adapter step 1 measurement (ADAPTER_IN_SHIMMER_PREREG_20261202, addendum A2, D-1150):
arm (d) = Shimmer's answer s and B1's answer b composed by quote_read.build_quote_arm (imported, not copied), on the
218 headline SEM-TAB statements. Python only, no model. Prints counts only; never a label, a reply, a gold or a text.

Script committed after the plain read (13:21), before any B1 reply of the slice was read.

    py -3.12 -X utf8 tools/adapter_lora/a2_compose.py --eval eval.jsonl --items step1_items.json
        --staged STAGED_V2 --b1-staged B1_STAGED --b1-results R1 [R2 ...]
        --s-score S_218_SCORE.json --s-results S1 [S2 ...] --work DIR
        --out-replies D_REPLIES.jsonl --b1-replies B1_REPLIES.jsonl --out D_COMPOSE.json

- s: the arm's score_dev judged rows (headline_rows.py --score-out): a readable label is s, anything else ABSTAIN.
  In the two-class reading (np_sem is st_a, two-class) a "not enough info" s is outside the label set, so s is
  unreadable and b is taken (rule 1), as quote_read reads it.
- b: B1 read as the NEWPOOLS np_sem reading of 2 December reads it: b1_floor_v2.b1_arm_v2 (beta_read's B1 rows,
  pair_judge.finished_pass and judge_read.b1_rows, groups judge_direct and judge_reason, choice_read.choose_group,
  the floor over the items a pass holds, D-1145), scitab two-class. Gold comes through development keys written
  from eval.jsonl exactly as b3_read.py writes them (never under benchmark/keys). A pass that is not complete or not
  of its staged prompts is left out and counted (its statements count wrong for B1).
- the quote gate: quote_read.quote_gate_detail over the s run of each table (evidence/<item>/B3/run in the given
  results folders), the item's rule from the staged b1/items.json, the document text the run read
  (STAGED_V2/<item>/workload/context/<document id>.md).
- rows: build_quote_arm(system, b1, {supports, refutes}, passes, relations); fallback_read.build_arms gives the
  rule 1 replacement counts beside them.

Writes the composed rows as a replies file in headline_rows.py's --replies form ({"item_id", "reply":
"{\"label\": ...}"}; ABSTAIN when final is unreadable, so score_dev counts it wrong) and B1's own rows the same way,
so headline_rows.py and paired_dev.py score them unchanged. Refuses (exit 2) on any mismatch and never overwrites.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / 'benchmark' / 'baselines', Path(__file__).resolve().parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import quote_read as qr  # noqa: E402  (pinned dab9b6f4; imports fallback_read, which holds beta_read to its pin)
import b1_floor_v2  # noqa: E402  (pinned f705d7af)

fr = qr.fr
beta_read = qr.beta_read
ABSTAIN = qr.ABSTAIN
BENCHMARK = 'scitab'
SETTING = '2-class'
QUOTE_READ_SHA256 = 'dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc'
B1_FLOOR_V2_SHA256 = 'f705d7af3acb18288bf25f21ba3531f1249a6ed928e1d4987227051a16b5d53d'
GOLD_KEY = {'not_contradictory': 'not contradictory'}   # as b3_read.py
SCHEMA = 'adapter-a2-compose-v1'


class Refused(Exception):
    pass


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pins():
    """The composed modules are the pinned bytes; refused when any drifted."""
    got = {'quote_read.py': sha256(qr.__file__), 'b1_floor_v2.py': sha256(b1_floor_v2.__file__)}
    if got['quote_read.py'] != QUOTE_READ_SHA256:
        raise Refused('quote_read.py is not the pinned file (%s...)' % QUOTE_READ_SHA256[:8])
    if got['b1_floor_v2.py'] != B1_FLOOR_V2_SHA256:
        raise Refused('b1_floor_v2.py is not the pinned file (%s...)' % B1_FLOOR_V2_SHA256[:8])
    qr.pinned_sources()
    b1_floor_v2.pinned_beta()
    b1_floor_v2.known_sample()
    return dict(got, **{'fallback_read.py': qr.FALLBACK_READ_SHA256, 'beta_read.py': fr.BETA_READ_SHA256})


def _json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def world(eval_path, items_path, staged, b1_staged):
    """The headline tables and statements: {item: document id}, {statement: (document id, rule id)}, gold by
    statement, the per-table statement order. The B3 staged folder and the B1 staged folder must name the same
    statements and rules and hold byte-equal context files."""
    wanted = _json(items_path)['items']
    if len(set(wanted)) != len(wanted):
        raise Refused('the item list names an item twice')
    index = {e['item']: e for e in _json(Path(staged) / 'index.json')}
    gold = {}
    for line in Path(eval_path).read_text(encoding='utf-8').splitlines():
        if line.strip():
            r = json.loads(line)
            gold[r['item_id']] = r['gold']
    docs, table, order, ctx_differ = {}, {}, {}, 0
    for item in wanted:
        if item not in index:
            raise Refused('a listed item is not in the staged index')
        doc = index[item]['document_id']
        mine = _json(Path(staged) / item / 'b1' / 'items.json')
        theirs = _json(Path(b1_staged) / item / 'b1' / 'items.json')
        pairs = [(i['item_id'], i['rule_id']) for i in mine['items']]
        if mine.get('benchmark') != BENCHMARK or pairs != [(i['item_id'], i['rule_id']) for i in theirs['items']]:
            raise Refused('the B1 staged statements or rules differ from the B3 staged ones')
        name = doc + '.md'
        a = Path(staged) / item / 'workload' / 'context' / name
        b = Path(b1_staged) / item / 'workload' / 'context' / name
        if not a.is_file() or not b.is_file() or a.read_bytes() != b.read_bytes():
            ctx_differ += 1
        docs[item] = doc
        order[item] = [p[0] for p in pairs]
        for sid, rule in pairs:
            if sid in table:
                raise Refused('a statement id is listed twice')
            if sid not in gold:
                raise Refused('a staged statement has no eval row')
            table[sid] = (doc, rule)
    if ctx_differ:
        raise Refused('%d context files differ between the B3 and B1 staged folders' % ctx_differ)
    return {'items': list(wanted), 'docs': docs, 'table': table, 'order': order,
            'gold': {s: gold[s] for s in table}}


def write_keys(w, work):
    """Development keys from eval.jsonl as b3_read.py writes them, and the set file in gate_score.set_items' form."""
    folder = Path(work) / 'keys'
    folder.mkdir(parents=True)
    keys, sets = [], []
    for item in w['items']:
        doc = w['docs'][item]
        key = dict(benchmark=BENCHMARK, document=doc + '.md',
                   items=[dict(item_id=s, rule_id=w['table'][s][1], gold=GOLD_KEY.get(w['gold'][s], w['gold'][s]))
                          for s in w['order'][item]])
        path = folder / ('key_%s.json' % item)
        path.write_text(json.dumps(key, indent=1), encoding='utf-8')
        keys.append(str(path))
        sets.append({'document_id': doc, 'item_ids': list(w['order'][item])})
    set_file = Path(work) / 'set_ids.json'
    set_file.write_text(json.dumps({BENCHMARK: sets}, indent=1), encoding='utf-8')
    return keys, str(set_file)


def b1_passes(w, b1_staged, b1_results):
    """[(PROMPTS, RUN)] of the tables whose pass is complete and of their staged prompts; counts of the rest. Reads
    only replay_measurement.json's schema, prompts_sha256 and complete fields, never a reply."""
    import doc_judge
    passes, no_run, left_out = [], [], []
    for item in w['items']:
        prompts = Path(b1_staged) / item / 'b1' / 'replay_prompts.json'
        runs = [Path(r) / 'evidence' / item / 'B1' / 'b1' / 'groups' for r in b1_results]
        runs = [r for r in runs if r.is_dir()]
        if len(runs) > 1:
            raise Refused('two B1 results folders hold one table')
        if not runs:
            no_run.append(item)
            continue
        m = _json(runs[0] / doc_judge.MEASUREMENT_FILE)
        if (m.get('schema') != doc_judge.MEASUREMENT_SCHEMA or m.get('prompts_sha256') != sha256(prompts)
                or m.get('complete') is not True):
            left_out.append(item)
            continue
        passes.append((str(prompts), str(runs[0])))
    return passes, no_run, left_out


def read_b1(w, passes, keys, set_file, work, arm=None):
    """B1's arm as np_sem reads it: b1_floor_v2.b1_arm_v2, scitab two-class."""
    by_key = beta_read.keys_by_document(keys)
    b1 = (arm or b1_floor_v2.b1_arm_v2)(BENCHMARK, passes, by_key, set_file, SETTING, Path(work) / 'b1_label')
    if b1['rows'] is None:
        raise Refused('B1 has no comparator group: %s' % b1['no_score'])
    return b1


def s_arm(score_path, w):
    """Shimmer's {rows, empty} from score_dev judged rows: a readable label is kept, anything else ABSTAIN."""
    obj = _json(score_path)
    judged = {}
    for j in obj['items'] if isinstance(obj, dict) else obj:
        if j['item_id'] in judged:
            raise Refused('the s score file holds a statement twice')
        judged[j['item_id']] = j
    if set(judged) != set(w['table']):
        raise Refused('the s score file and the staged statements differ: %d only in s, %d only staged'
                      % (len(set(judged) - set(w['table'])), len(set(w['table']) - set(judged))))
    rows = []
    for sid in sorted(judged):
        j = judged[sid]
        if j['gold'] != w['gold'][sid]:
            raise Refused('the s score file gives a statement another gold than eval.jsonl')
        label = j['label'] if j.get('readable') and isinstance(j.get('label'), str) else ABSTAIN
        rows.append({'item_id': sid, 'cluster': w['table'][sid][0], 'label': label, 'gold': j['gold']})
    return {'rows': rows, 'empty': {}}


def gate(w, s_results, staged):
    """({statement: relation label}, any quote field, tables with an s run) through quote_read.quote_gate_detail,
    each table with the context file its run read."""
    relations, any_quote, found = {}, False, 0
    for item in w['items']:
        doc = w['docs'][item]
        runs = [Path(r) / 'evidence' / item / 'B3' / 'run' for r in s_results]
        runs = [r for r in runs if r.is_dir()]
        if len(runs) > 1:
            raise Refused('two s results folders hold one table')
        found += bool(runs)
        sub = {s: w['table'][s] for s in w['order'][item]}
        labels, seen = qr.quote_gate_detail(sub, {doc: runs[0]} if runs else {},
                                            Path(staged) / item / 'workload' / 'context')
        relations.update(labels)
        any_quote = any_quote or seen
    return relations, any_quote, found


def compose(system, b1, relations, any_quote):
    """(rows of (d), counts) by build_quote_arm, the rule 1 counts of fallback_read.build_arms beside."""
    if not any_quote:
        raise Refused('(d) %s' % qr.NOT_SCORED)
    labels = fr.label_set(BENCHMARK, SETTING)
    passes = {i: qr.is_pass(v) for i, v in relations.items()}
    rows, counts, coverage = qr.build_quote_arm(system, b1, labels, passes, relations)
    _arms, fc, _cov = fr.build_arms(system, b1, labels)
    counts = dict(counts, rule1_replacements=fc['fallback_replacements'],
                  rule1_replacements_by_reason=fc['fallback_replacements_by_reason'],
                  shimmer_unreadable=fc['shimmer_unreadable'], b1_unreadable=fc['b1_unreadable'],
                  both_unreadable=fc['both_unreadable'], coverage=round(coverage, 6))
    return rows, counts


def reply_lines(rows, keep=None):
    """headline_rows.py --replies lines: the row's label, ABSTAIN where it is not in `keep` (when given)."""
    out = []
    for r in sorted(rows, key=lambda r: r['item_id']):
        label = r['label'] if keep is None or r['label'] in keep else ABSTAIN
        out.append(json.dumps({'item_id': r['item_id'], 'reply': json.dumps({'label': label})}))
    return '\n'.join(out) + '\n'


def main(argv=None, b1_arm=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--eval', required=True)
    ap.add_argument('--items', required=True)
    ap.add_argument('--staged', required=True)
    ap.add_argument('--b1-staged', required=True)
    ap.add_argument('--b1-results', nargs='+', required=True)
    ap.add_argument('--s-score', required=True)
    ap.add_argument('--s-results', nargs='+', required=True)
    ap.add_argument('--work', required=True)
    ap.add_argument('--out-replies', required=True)
    ap.add_argument('--b1-replies', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    try:
        for p in (a.out_replies, a.b1_replies, a.out):
            if Path(p).exists():
                raise Refused('%s exists: written once' % Path(p).name)
        work = Path(a.work)
        if work.exists() and any(work.iterdir()):
            raise Refused('the work folder is not empty')
        work.mkdir(parents=True, exist_ok=True)
        modules = pins()
        w = world(a.eval, a.items, a.staged, a.b1_staged)
        keys, set_file = write_keys(w, work)
        passes, no_run, left_out = b1_passes(w, a.b1_staged, a.b1_results)
        b1 = read_b1(w, passes, keys, set_file, work, b1_arm)
        system = s_arm(a.s_score, w)
        relations, any_quote, s_runs = gate(w, a.s_results, a.staged)
        rows, counts = compose(system, b1, relations, any_quote)
    except Refused as exc:
        print('a2_compose refused: %s' % exc)
        return 2
    d_text = reply_lines(rows)
    b_text = reply_lines(b1['rows'])
    with open(a.out_replies, 'x', encoding='utf-8', newline='\n') as f:
        f.write(d_text)
    with open(a.b1_replies, 'x', encoding='utf-8', newline='\n') as f:
        f.write(b_text)
    record = {k: v for k, v in b1['record'].items()}
    report = {'schema': SCHEMA, 'rule': 'ADAPTER_IN_SHIMMER_PREREG_20261202 addendum A2: quote_read.build_quote_arm',
              'modules': modules, 'this_file': sha256(__file__),
              'tables': len(w['items']), 'statements': len(w['table']),
              'b1': {'passes_used': len(passes), 'tables_without_b1_run': len(no_run),
                     'passes_left_out': len(left_out), 'record': record,
                     'rows_not_answered': len(b1['empty'])},
              's': {'tables_with_run': s_runs, 'rows_abstain': sum(1 for r in system['rows'] if r['label'] == ABSTAIN)},
              'quote_fields_seen': any_quote, 'counts': counts,
              'replies_sha256': hashlib.sha256(d_text.encode('utf-8')).hexdigest(),
              'b1_replies_sha256': hashlib.sha256(b_text.encode('utf-8')).hexdigest()}
    with open(a.out, 'x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(report, indent=1, sort_keys=True) + '\n')
    c = counts
    print('a2_compose: tables %d, statements %d; quote_read %s, b1_floor_v2 %s, this file %s'
          % (len(w['items']), len(w['table']), modules['quote_read.py'][:8], modules['b1_floor_v2.py'][:8],
             report['this_file'][:8]))
    print('B1: passes used %d, tables without a B1 run %d, passes left out %d, group %s, rows not answered %d'
          % (len(passes), len(no_run), len(left_out), record.get('group'), len(b1['empty'])))
    print('s: tables with a run %d, rows ABSTAIN %d; quote fields seen %s' % (s_runs, report['s']['rows_abstain'], any_quote))
    print('rule 1 (s unreadable, b taken): %d %s; s unreadable %d, b1 unreadable %d, both %d'
          % (c['rule1_replacements'], json.dumps(c['rule1_replacements_by_reason'], sort_keys=True),
             c['shimmer_unreadable'], c['b1_unreadable'], c['both_unreadable']))
    print('rule 2 applied %d: kept Shimmer %d (right %d, wrong %d), took B1 %d (right %d, wrong %d); sign test wins %d, '
          'losses %d, p %s' % (c['rule2_applied'], c['rule2_kept_shimmer'], c['rule2_kept_shimmer_right'],
                               c['rule2_kept_shimmer_wrong'], c['rule2_took_b1'], c['rule2_took_b1_right'],
                               c['rule2_took_b1_wrong'], c['sign_wins'], c['sign_losses'], c['sign_test_p']))
    for rel, v in c['by_relation'].items():
        print('  by relation %s: applied %d, kept Shimmer right %d wrong %d, took B1 right %d wrong %d'
              % (rel, v['applied'], v['kept_shimmer_right'], v['kept_shimmer_wrong'], v['took_b1_right'], v['took_b1_wrong']))
    print('final unreadable %d, coverage %s; replies %s, b1 replies %s'
          % (c['final_unreadable'], c['coverage'], report['replies_sha256'], report['b1_replies_sha256']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
