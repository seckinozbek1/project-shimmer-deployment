"""Headline rows of the adapter step 1 measurement (ADAPTER_IN_SHIMMER_PREREG_20261202): keep the development
slice rows (eval.jsonl) of the SEM-TAB tables named in a step item list, so score_dev.py scores exactly those
statements. Standard library only. Prints counts and figures only; never a label, a reply or a text.

    py -3.12 -X utf8 headline_rows.py --eval eval.jsonl --index index.json --items step1_items.json --out OUT.jsonl
        [--replies REPLIES.jsonl --score-out SCORE.json [--reference REFERENCE_SCORE.json]]

With --replies the kept rows are scored by score_dev.score and score_dev.intervals (full coverage: a row with no
reply counts wrong; score_dev's own bootstrap, cluster = table document, 2000 draws, seed 20261109). With
--reference the whole slice (every eval row that has a reply, as b3_read.py scores it) is scored first and its
summary and intervals must equal the reference file's exactly, else exit 3 and nothing else is scored.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_dev  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--eval', required=True)
    ap.add_argument('--index', required=True, help='index.json of the staged folder (item -> document_id)')
    ap.add_argument('--items', required=True, help='step item list: {"items": [...]}')
    ap.add_argument('--out', required=True)
    ap.add_argument('--replies')
    ap.add_argument('--score-out')
    ap.add_argument('--reference')
    a = ap.parse_args()
    out = Path(a.out)
    for p in (a.out, a.score_out):
        if p and Path(p).exists():
            sys.exit('refused: %s exists' % p)
    if bool(a.replies) != bool(a.score_out) or (a.reference and not a.replies):
        sys.exit('refused: --replies and --score-out go together; --reference needs them')
    wanted = json.loads(Path(a.items).read_text(encoding='utf-8'))['items']
    index = {e['item']: e for e in json.loads(Path(a.index).read_text(encoding='utf-8'))}
    missing = [i for i in wanted if i not in index]
    if missing or len(set(wanted)) != len(wanted):
        sys.exit('refused: %d items not in the index, %d duplicates' % (len(missing), len(wanted) - len(set(wanted))))
    docs = {index[i]['document_id'] for i in wanted}
    rows = score_dev.load_rows(a.eval)
    kept = []
    for row in rows:
        m = re.search(r'# D-([0-9a-f]{12})', row['user'])
        if row['source'] == 'semtab' and m and m.group(1) in docs:
            kept.append(row)
    seen = {score_dev.cluster_of(r) for r in kept}
    if seen != docs:
        sys.exit('refused: %d of %d tables have no row' % (len(docs - seen), len(docs)))
    counts = dict(rows=len(kept), tables=len(seen), articles=len({r['unit'] for r in kept}))
    if a.replies:
        replies = score_dev.load_replies(a.replies)
        if a.reference:
            ran = [r for r in rows if r['item_id'] in replies]
            summary, judged = score_dev.score(ran, replies)
            ref = json.loads(Path(a.reference).read_text(encoding='utf-8'))
            same = summary == ref['summary'] and score_dev.intervals(ran, judged) == ref['intervals']
            print(json.dumps(dict(reference_reproduced=same, rows_scored=len(ran))))
            if not same:
                sys.exit(3)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        for row in kept:
            f.write(json.dumps(row) + '\n')
    print(json.dumps(counts))
    if a.replies:
        summary, judged = score_dev.score(kept, replies)
        result = dict(counts, summary=summary, intervals=score_dev.intervals(kept, judged),
                      rows_without_reply=sum(1 for r in kept if r['item_id'] not in replies),
                      bootstrap=dict(cluster='table document (score_dev.cluster_of)', draws=2000, seed=20261109))
        Path(a.score_out).write_text(json.dumps(dict(result, items=judged), indent=1), encoding='utf-8')
        print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
