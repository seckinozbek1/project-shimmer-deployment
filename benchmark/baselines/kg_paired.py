#!/usr/bin/env python3
"""Paired on-minus-off reading of the knowledge-graph ablation (KG_ABLATION_PREREG_20261202.md section 4).

Reads two rows files written by rows_capture.py (54b7d954; one JSON object a line: item_id, arm, reason, reading;
arm keys a_shimmer, b_b1, c_fallback, d_quote_fallback, the primary being d_quote_fallback) for one reading, graph
off and graph on, and prints per arm: N, correct off and on, the paired difference on minus off in points with a 95
percent percentile bootstrap interval over the paired items (2000 draws, seed 20261202; on np_cd an item is one
document, so the items are the clusters), the discordant counts (on right off wrong, on wrong off right) and the
two-sided exact McNemar p. An unanswered row (any reason but "correct") counts wrong (rule 20). Documents listed in
--off-missing or --on-missing (no run in that arm by the read time) are set to 0 (F) in that arm whatever their row
says, and are counted in the output.

Refuses (exit 4, nothing written): a row of another reading, a row without item_id, arm or reason, an item twice in
an arm, an arm whose off and on item sets differ, an item count other than --expect-n, item ids that differ from the
--set-ids file when given, and a missing-list id that is not in the set. Counts and figures only; no item id or
text is printed.

    py -3.12 -X utf8 kg_paired.py --reading np_cd --off ROWS_OFF.jsonl --on ROWS_ON.jsonl --expect-n 60
        [--set-ids IDS.json] [--off-missing ID,ID] [--on-missing ID,ID]
        [--arms d_quote_fallback,a_shimmer,c_fallback] --out OUT.json
"""
import argparse
import hashlib
import json
import random
import sys
from math import comb
from pathlib import Path

SEED = 20261202
DRAWS = 2000
PRIMARY = 'd_quote_fallback'


class Refused(ValueError):
    pass


def read_rows(path, reading):
    """All rows of the file by arm: {arm: {item_id: 1 or 0}}; every row must be of `reading` and complete."""
    out = {}
    for n, line in enumerate(Path(path).read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not all(isinstance(row.get(k), str) and row.get(k) for k in ('item_id', 'arm', 'reason')):
            raise Refused('a row lacks item_id, arm or reason')
        if row.get('reading') != reading:
            raise Refused('a row is of another reading')
        arm = out.setdefault(row['arm'], {})
        if row['item_id'] in arm:
            raise Refused('an item appears twice in arm %s' % row['arm'])
        arm[row['item_id']] = 1 if row['reason'] == 'correct' else 0
    return out


def set_ids_of(path):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    if isinstance(value, dict):
        value = value.get('ids', value.get('items', value.get('document_ids')))
    if not isinstance(value, list) or not value or len(set(value)) != len(value):
        raise Refused('the set ids file is not a list of distinct ids')
    return set(str(v) for v in value)


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def paired(off, on):
    ids = sorted(off)
    diffs = [on[i] - off[i] for i in ids]
    n = len(ids)
    rng = random.Random(SEED)
    boots = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(DRAWS))
    lo, hi = boots[int(0.025 * DRAWS)], boots[int(0.975 * DRAWS) - 1]
    b = sum(1 for d in diffs if d == 1)
    c = sum(1 for d in diffs if d == -1)
    return dict(n=n, correct_off=sum(off.values()), correct_on=sum(on.values()),
                difference_points=round(100 * sum(diffs) / n, 2),
                interval_points=[round(100 * lo, 2), round(100 * hi, 2)],
                on_right_off_wrong=b, on_wrong_off_right=c, mcnemar_p=round(mcnemar_p(b, c), 6))


def ids_arg(text):
    return [i for i in (text or '').split(',') if i]


def run(a):
    off_all, on_all = read_rows(a.off, a.reading), read_rows(a.on, a.reading)
    wanted = set_ids_of(a.set_ids) if a.set_ids else None
    off_missing, on_missing = set(ids_arg(a.off_missing)), set(ids_arg(a.on_missing))
    arms = ids_arg(a.arms)
    if PRIMARY not in arms:
        raise Refused('the primary arm %s is not read' % PRIMARY)
    result = dict(reading=a.reading, seed=SEED, draws=DRAWS, primary=PRIMARY, expect_n=a.expect_n,
                  off_sha256=hashlib.sha256(Path(a.off).read_bytes()).hexdigest(),
                  on_sha256=hashlib.sha256(Path(a.on).read_bytes()).hexdigest(),
                  set_ids_sha256=hashlib.sha256(Path(a.set_ids).read_bytes()).hexdigest() if a.set_ids else None,
                  off_missing=len(off_missing), on_missing=len(on_missing), arms={})
    for arm in arms:
        off, on = dict(off_all.get(arm, {})), dict(on_all.get(arm, {}))
        if set(off) != set(on):
            raise Refused('the off and on files do not hold the same items in arm %s' % arm)
        if len(off) != a.expect_n:
            raise Refused('arm %s holds %d items, not %d' % (arm, len(off), a.expect_n))
        if wanted is not None and set(off) != wanted:
            raise Refused('arm %s items differ from the set ids' % arm)
        if not (off_missing | on_missing) <= set(off):
            raise Refused('a missing-list id is not in the set')
        for i in off_missing:
            off[i] = 0
        for i in on_missing:
            on[i] = 0
        result['arms'][arm] = paired(off, on)
    return result


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--reading', required=True)
    ap.add_argument('--off', required=True)
    ap.add_argument('--on', required=True)
    ap.add_argument('--expect-n', type=int, required=True)
    ap.add_argument('--set-ids')
    ap.add_argument('--off-missing', default='')
    ap.add_argument('--on-missing', default='')
    ap.add_argument('--arms', default='d_quote_fallback,a_shimmer,c_fallback')
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    if Path(a.out).exists():
        print('kg_paired: the output exists: written once', file=sys.stderr)
        return 4
    try:
        result = run(a)
    except Refused as exc:
        print('kg_paired refused: %s' % exc, file=sys.stderr)
        return 4
    Path(a.out).write_text(json.dumps(result, sort_keys=True, indent=1) + '\n', encoding='utf-8')
    print('kg_paired: reading %s, primary %s, documents set F for no run: off %d, on %d'
          % (a.reading, PRIMARY, result['off_missing'], result['on_missing']))
    for arm, r in result['arms'].items():
        print('%s N %d correct off %d on %d; on minus off %+.2f points [%.2f, %.2f]; discordant %d against %d; '
              'McNemar p %.6f' % (arm, r['n'], r['correct_off'], r['correct_on'], r['difference_points'],
                                  r['interval_points'][0], r['interval_points'][1], r['on_right_off_wrong'],
                                  r['on_wrong_off_right'], r['mcnemar_p']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
