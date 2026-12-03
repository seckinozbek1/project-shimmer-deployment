"""Plain Shimmer (B3) on the adapter track's development slice: label each staged item's light-path run with
the benchmark adapter's own B3 labeller, in the mode declared for its benchmark (system_test.SCORING:
ContraDoc v2_primary, SciTab detection_dev), then score with score_dev beside the other arms.
Development only. Gold comes from the development slice's public labels (eval.jsonl), written to a
development key folder beside the results, never under benchmark/keys.

    py -3.12 -X utf8 tools/adapter_lora/b3_read.py --eval EVAL.jsonl --staged STAGED --results R1 [R2 ...]
        --work DIR --out SCORE.json
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'benchmark' / 'baselines'), str(ROOT / 'scripts'), str(Path(__file__).parent)]
import score_corpus  # noqa: E402
import score_dev  # noqa: E402

SCORING = {'contradoc': None, 'scitab': 'detection_dev'}   # as benchmark/baselines/system_test.SCORING
TO_SLICE = {'contradoc': {'contradictory': 'contradictory', 'not contradictory': 'not_contradictory'},
            'scitab': {'supports': 'supports', 'refutes': 'refutes', 'not enough info': 'not enough info'}}
GOLD_KEY = {'not_contradictory': 'not contradictory'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--eval', required=True)
    ap.add_argument('--staged', required=True)
    ap.add_argument('--results', nargs='+', required=True)
    ap.add_argument('--work', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    rows = score_dev.load_rows(a.eval)
    gold = {r['item_id']: r['gold'] for r in rows}
    index = json.loads(Path(a.staged, 'index.json').read_text())
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    replies, missing, labelled = {}, [], 0
    for entry in index:
        run = None
        for res in a.results:
            cand = Path(res) / 'evidence' / entry['item'] / 'B3' / 'run'
            if cand.is_dir():
                run = cand
        items = json.loads(Path(a.staged, entry['item'], 'b1', 'items.json').read_text())
        bench = items['benchmark']
        if run is None:
            missing.append(entry['item'])
            continue
        key = dict(benchmark=bench, document=entry['document_id'] + '.md',
                   items=[dict(item_id=i['item_id'], rule_id=i['rule_id'], gold=GOLD_KEY.get(gold[i['item_id']], gold[i['item_id']]))
                          for i in items['items']])
        kp = work / ('key_%s.json' % entry['item'])
        kp.write_text(json.dumps(key, indent=1))
        out = score_corpus.benchmark_labels(str(kp), str(run), arm='B3', scoring=SCORING[bench])
        adapter = score_corpus._adapter_for(bench)
        for row in out.get('items', []):
            lab = adapter.SPEC.label(row['b3_class'])
            mine = TO_SLICE[bench].get(lab)
            replies[row['item_id']] = json.dumps(dict(label=mine)) if mine else json.dumps(dict(label='ABSTAIN'))
            labelled += 1
    with open(work / 'b3_replies.jsonl', 'w', encoding='utf-8') as f:
        for k, v in replies.items():
            f.write(json.dumps(dict(item_id=k, reply=v)) + '\n')
    ran = [r for r in rows if r['item_id'] in replies]
    summary, judged = score_dev.score(ran, replies)
    result = dict(summary=summary, intervals=score_dev.intervals(ran, judged), labelled=labelled,
                  items_in_slice=len(rows), staged_items_missing=missing)
    Path(a.out).write_text(json.dumps(dict(result, items=judged), indent=1))
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
