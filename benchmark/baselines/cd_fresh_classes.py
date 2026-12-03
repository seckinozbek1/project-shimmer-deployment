#!/usr/bin/env python3
"""Per-class reading of the ContraDoc near-copy run (CONTRADOC_FRESH_PREREG_20261202.md 9.5, D-1214 points 5 to 7).

Joins the rows of every arm to role B's gold map and prints, per arm, beside (never in place of) the accuracy of
section 4: the label counts of the chosen N, the outcome counts of each class (C, W, A, F through
budgeted_score.outcome_from_reason a668d50f for the local rows; the cloud rows carry their outcome, written by the same
function in cloud_rows_capture), recall per class, balanced accuracy (the mean of the class recalls), the majority
floor (always answering the majority label) and the minority floor, a plain line when an arm is at or below the
majority floor, and the tier split. Unanswered documents count wrong (A and F are not C); documents in a never-run
list are left out of that arm (time cut, D-1214 point 2) and counted beside. A fallback row (c_fallback,
d_quote_fallback) whose reason is "abstain" while its source's reason (b1_reason, else shimmer_reason) is an F reason
such as "missing" is F, not A: rows_capture 54b7d954 writes a document with no run or reply that way (role B,
CDFRESH_PREFINAL_COUNTS, 2 Dec 18:17). Beside each arm: its budgeted accuracy (rule 21, budgeted_score.
budgeted_accuracy, before the panel's batch) and, when --not-sure-forms says the arms' forms differ, that line.

--local: rows_capture.py (54b7d954) rows, {item_id, arm, reason[, reading]}; every arm in the file is reported unless
--arms names some. --cloud: cloud_rows_capture rows, {item_id, arm, outcome, gold[, benchmark]}; the arm --cloud-arm.
The reading rule and the set file are cd_fresh_paired's (a file with no reading on any row is the file of --reading;
the set file through gate_score.set_items(path, "contradoc")).
--gold: role B's gold map, {item_id: {"gold": label, "tier": 0, 1 or 2}} (or the same under "items"), exactly the set's
items. --expect-counts: the known class counts, largest first ("16,4" at N 20, "34,6" at N 40); refused otherwise.
--not-sure-forms: role B's statement of each arm's not-sure form from its pinned prompt (D-1214 point 6),
{source: {"present": true or false, "option_sha256": hex or null}} for the sources B3, B1 and cloud; when the forms
differ the output says so beside the figures (budgeted accuracy is then not like for like).

Refuses (exit 4, nothing written): budgeted_score.py not a668d50f, a gold map not covering exactly the set, a gold
entry without a label or a tier, class counts other than --expect-counts, the refusals of cd_fresh_paired's readers,
an existing output. Counts and figures only; class names are printed, never an item id or a text.

    py -3.12 -X utf8 cd_fresh_classes.py --reading np_cd_first20 --local ROWS_LOCAL.jsonl --cloud ROWS_CLOUD.jsonl
        --set-ids FIRST_N_SET_IDS.json --expect-n 20 --gold GOLD_MAP.json --expect-counts 16,4
        [--not-sure-forms FORMS.json] [--missing-d ...] [--missing-b1 ...] [--missing-cloud ...]
        [--never-run-local ...] [--never-run-cloud ...] [--arms d_quote_fallback,b_b1] --out OUT.json
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cd_fresh_paired as P  # noqa: E402

BUDGETED_SHA256 = 'a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34'
SMALL_CLASS = 10
FIXED_SENTENCE = ('At this N a shown difference means one arm is no better than always answering the majority '
                  'label; "no difference shown" does not mean equal.')
FAMILY_LINE = ('The three comparisons are one family, each read at 0.05, uncorrected for the three.')


class Refused(P.Refused):
    pass


def budgeted():
    import budgeted_score as bs
    got = hashlib.sha256(Path(bs.__file__).read_bytes()).hexdigest()
    if got != BUDGETED_SHA256:
        raise Refused('budgeted_score.py is not the pinned file (a668d50f)')
    return bs


def outcome_of(reason):
    return budgeted().outcome_from_reason(reason)


def local_outcome(reason, sub):
    """A local row's outcome. rows_capture 54b7d954 writes a document with no run or no reply in the fallback arms
    (c_fallback, d_quote_fallback) as reason "abstain" with its source's reason beside (b1_reason, else
    shimmer_reason) "missing" (role B, CDFRESH_PREFINAL_COUNTS, 18:17): such a row is F, not A (no answer, not a
    chosen "not sure"). Any other row: outcome_from_reason of its reason."""
    out = outcome_of(reason)
    if out == 'A' and sub is not None and outcome_of(sub) == 'F':
        return 'F'
    return out


def read_gold(path, items):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    if isinstance(value, dict) and isinstance(value.get('items'), dict):
        value = value['items']
    if not isinstance(value, dict) or set(value) != items:
        raise Refused('the gold map does not cover exactly the set')
    out = {}
    for item, entry in value.items():
        if not isinstance(entry, dict) or not isinstance(entry.get('gold'), str) or not entry['gold']:
            raise Refused('a gold entry has no label')
        tier = entry.get('tier')
        if isinstance(tier, bool) or not isinstance(tier, int):
            raise Refused('a gold entry has no tier')
        out[item] = (entry['gold'], tier)
    return out


def class_counts(gold, ids):
    counts = {}
    for i in ids:
        counts[gold[i][0]] = counts.get(gold[i][0], 0) + 1
    return counts


def floors(counts):
    n = sum(counts.values())
    if not n:
        return None, None
    return max(counts.values()) / n, min(counts.values()) / n


def balanced(recalls):
    vals = [r for r in recalls.values() if r is not None]
    return sum(vals) / len(vals) if vals else None


def figures(outcomes, gold, ids):
    """Per-class outcome counts, recalls, balanced accuracy, accuracy and floors over `ids`."""
    counts = class_counts(gold, ids)
    confusion = {c: {'C': 0, 'W': 0, 'A': 0, 'F': 0} for c in sorted(counts)}
    for i in ids:
        confusion[gold[i][0]][outcomes[i]] += 1
    recalls = {c: (v['C'] / counts[c] if counts[c] else None) for c, v in confusion.items()}
    n = len(ids)
    correct = sum(v['C'] for v in confusion.values())
    major, minor = floors(counts)
    acc = correct / n if n else None
    return dict(n=n, label_counts=counts, confusion=confusion,
                recall={c: _r(r) for c, r in recalls.items()},
                recall_counts={c: '%d of %d' % (confusion[c]['C'], counts[c]) for c in confusion},
                balanced_accuracy=_r(balanced(recalls)), accuracy=_r(acc), correct=correct,
                majority_floor=_r(major), minority_floor=_r(minor),
                at_or_below_majority_floor=(acc is not None and major is not None and acc <= major + 1e-12))


def tier_split(outcomes, gold, ids):
    tiers = sorted({gold[i][1] for i in ids})
    return {str(t): figures(outcomes, gold, [i for i in ids if gold[i][1] == t]) for t in tiers}


def _r(x):
    return None if x is None else round(x, 4)


def arm_lines(name, f, small):
    lines = ['%s: accuracy %s (%d of %d), balanced accuracy %s, majority floor %s, minority floor %s'
             % (name, f['accuracy'], f['correct'], f['n'], f['balanced_accuracy'], f['majority_floor'],
                f['minority_floor'])]
    lines.append('  recall ' + ', '.join('%s %s' % (c, f['recall_counts'][c]) for c in sorted(f['recall_counts'])))
    lines.append('  outcomes ' + '; '.join('%s C %d W %d A %d F %d' % (c, v['C'], v['W'], v['A'], v['F'])
                                          for c, v in sorted(f['confusion'].items())))
    if f['at_or_below_majority_floor']:
        lines.append('  %s is at or below the majority floor: no better than always answering the majority label'
                     % name)
    if small:
        lines.append('  the smaller class holds %d documents: its recall and the balanced accuracy are too small to '
                     'read alone' % small)
    return lines


def not_sure(path):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    forms = {}
    for source in ('B3', 'B1', 'cloud'):
        entry = value.get(source)
        if not isinstance(entry, dict) or not isinstance(entry.get('present'), bool):
            raise Refused('the not-sure forms file lacks %s' % source)
        forms[source] = (entry['present'], entry.get('option_sha256') if entry['present'] else None)
    differ = len(set(forms.values())) > 1
    return dict(forms={k: dict(present=v[0], option_sha256=v[1]) for k, v in forms.items()}, differ=differ,
                line=('the arms\' not-sure forms differ (%s): the budgeted accuracy beside is not like for like'
                      % ', '.join('%s %s' % (k, ('present ' + (v[1] or '')[:8]) if v[0] else 'absent')
                                  for k, v in forms.items())) if differ else
                'every arm states the same not-sure form')


def run(a):
    items = P.set_ids_of(a.set_ids)
    if len(items) != a.expect_n:
        raise Refused('the set file holds %d documents, not %d' % (len(items), a.expect_n))
    gold = read_gold(a.gold, items)
    counts = class_counts(gold, items)
    want = [int(x) for x in a.expect_counts.split(',')]
    if sorted(counts.values(), reverse=True) != want:
        raise Refused('the class counts are not %s' % a.expect_counts)
    rows, local_source = _local_reasons(a.local, a.reading)
    arms = [x for x in (a.arms.split(',') if a.arms else sorted(rows)) if x]
    for arm in arms:
        if arm not in rows:
            raise Refused('the local file holds no rows of arm %s' % arm)
    cloud, cloud_source = _cloud_outcomes(a.cloud, a.reading, a.cloud_arm)
    never_local = P._listed(a.never_run_local, items, 'never-run-local')
    never_cloud = P._listed(a.never_run_cloud, items, 'never-run-cloud')
    missing_cloud = P._listed(a.missing_cloud, items, 'missing-cloud')
    missing_local = {P.D_ARM: P._listed(a.missing_d, items, 'missing-d'),
                     P.B1_ARM: P._listed(a.missing_b1, items, 'missing-b1')}
    per_arm, gate = {}, {}
    for arm in arms + [a.cloud_arm]:
        is_cloud = arm == a.cloud_arm
        got = cloud if is_cloud else {i: local_outcome(r, s) for i, (r, s) in rows[arm].items()}
        never = never_cloud if is_cloud else never_local
        missing = missing_cloud if is_cloud else missing_local.get(arm, set())
        if missing & never:
            raise Refused('a document is listed both missing and never run in arm %s' % arm)
        if not set(got) <= items or (items - set(got)) - never - missing:
            raise Refused('arm %s does not hold the set (rows plus listed absences)' % arm)
        outcomes = dict(got)
        for i in missing:
            outcomes[i] = 'F'
        ids = sorted(items - never)
        f = figures(outcomes, gold, ids)
        f['tiers'] = tier_split(outcomes, gold, ids)
        abstained = sum(v['A'] for v in f['confusion'].values())
        f['abstained'] = abstained
        f['budgeted_accuracy'] = _r(budgeted().budgeted_accuracy(f['correct'], abstained, f['n'])) if f['n'] else None
        f['never_run'] = len(never & items)
        f['missing_set_F'] = len(missing)
        per_arm[arm] = f
    cloud_gold = _cloud_gold(a.cloud, a.cloud_arm)
    gate['cloud_gold_agrees'] = '%d of %d' % (sum(1 for i, g in cloud_gold.items() if gold.get(i, ('',))[0] == g),
                                              len(cloud_gold))
    small = min(counts.values()) if min(counts.values()) < SMALL_CLASS else 0
    forms = not_sure(a.not_sure_forms) if a.not_sure_forms else None
    import gate_score
    return dict(reading=a.reading, expect_n=a.expect_n, class_counts=counts, majority_floor=_r(floors(counts)[0]),
                minority_floor=_r(floors(counts)[1]),
                tier_counts={str(t): sum(1 for i in items if gold[i][1] == t) for t in sorted({g[1] for g in gold.values()})},
                reading_source={'local': local_source, 'cloud': cloud_source}, arms=per_arm, gate=gate,
                small_class=small or None, not_sure_forms=forms, fixed_sentence=FIXED_SENTENCE,
                family_line=FAMILY_LINE,
                sha256=dict(script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                            cd_fresh_paired=hashlib.sha256(Path(P.__file__).read_bytes()).hexdigest(),
                            gate_score=hashlib.sha256(Path(gate_score.__file__).read_bytes()).hexdigest(),
                            budgeted_score=BUDGETED_SHA256,
                            local=hashlib.sha256(Path(a.local).read_bytes()).hexdigest(),
                            cloud=hashlib.sha256(Path(a.cloud).read_bytes()).hexdigest(),
                            gold=hashlib.sha256(Path(a.gold).read_bytes()).hexdigest(),
                            set_ids=hashlib.sha256(Path(a.set_ids).read_bytes()).hexdigest()))


def _local_reasons(path, reading):
    out, carried, total = {}, 0, 0
    for row in P._lines(path):
        if not all(isinstance(row.get(k), str) and row.get(k) for k in ('item_id', 'arm', 'reason')):
            raise Refused('a local row lacks item_id, arm or reason')
        total += 1
        if 'reading' in row:
            carried += 1
            if row['reading'] != reading:
                raise Refused('a local row is of another reading')
        sub = row.get('b1_reason') if row.get('b1_reason') is not None else row.get('shimmer_reason')
        P._put(out, row['arm'], row['item_id'], (row['reason'], sub))
    return out, P._reading_source(carried, total, reading, 'local')


def _cloud_outcomes(path, reading, arm):
    out, carried, total = {}, 0, 0
    for row in P._lines(path):
        if not all(isinstance(row.get(k), str) and row.get(k) for k in ('item_id', 'arm', 'outcome')):
            raise Refused('a cloud row lacks item_id, arm or outcome')
        total += 1
        key = 'benchmark' if 'benchmark' in row else ('reading' if 'reading' in row else None)
        if key is not None:
            carried += 1
            if row[key] != reading:
                raise Refused('a cloud row is of another reading')
        if row['outcome'] not in P.CLOUD_OUTCOMES:
            raise Refused('a cloud row has an outcome outside C, W, A, F')
        P._put(out, row['arm'], row['item_id'], row['outcome'])
    if set(out) != {arm}:
        raise Refused('the cloud file holds other arms than %s, or none' % arm)
    return out[arm], P._reading_source(carried, total, reading, 'cloud')


def _cloud_gold(path, arm):
    return {r['item_id']: r.get('gold') for r in P._lines(path) if r.get('arm') == arm}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--reading', required=True)
    ap.add_argument('--local', required=True)
    ap.add_argument('--cloud', required=True)
    ap.add_argument('--cloud-arm', default='e_cloud')
    ap.add_argument('--set-ids', required=True)
    ap.add_argument('--expect-n', type=int, required=True)
    ap.add_argument('--gold', required=True)
    ap.add_argument('--expect-counts', required=True)
    ap.add_argument('--not-sure-forms')
    ap.add_argument('--arms', default='')
    ap.add_argument('--missing-d', default='')
    ap.add_argument('--missing-b1', default='')
    ap.add_argument('--missing-cloud', default='')
    ap.add_argument('--never-run-local', default='')
    ap.add_argument('--never-run-cloud', default='')
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    if Path(a.out).exists():
        print('cd_fresh_classes: the output exists: written once', file=sys.stderr)
        return 4
    try:
        result = run(a)
    except (P.Refused, ValueError) as exc:
        print('cd_fresh_classes refused: %s' % exc, file=sys.stderr)
        return 4
    Path(a.out).write_text(json.dumps(result, sort_keys=True, indent=1) + '\n', encoding='utf-8')
    print('cd_fresh_classes: reading %s, N %d, classes %s, majority floor %s, tiers %s'
          % (a.reading, a.expect_n, ', '.join('%s %d' % kv for kv in sorted(result['class_counts'].items())),
             result['majority_floor'], ', '.join('tier %s %d' % kv for kv in result['tier_counts'].items())))
    for arm, f in result['arms'].items():
        for line in arm_lines(arm, f, result['small_class']):
            print(line)
        print('  budgeted accuracy (rule 21, before the panel batch) %s, abstained %d%s'
              % (f['budgeted_accuracy'], f['abstained'],
                 ('; ' + result['not_sure_forms']['line']) if result['not_sure_forms'] else ''))
        for t, tf in f['tiers'].items():
            print('  tier %s: %d of %d right, balanced accuracy %s' % (t, tf['correct'], tf['n'], tf['balanced_accuracy']))
        if f['never_run'] or f['missing_set_F']:
            print('  never run (time cut) %d, set F (no reply) %d' % (f['never_run'], f['missing_set_F']))
    print('cloud rows gold agrees with the gold map on %s' % result['gate']['cloud_gold_agrees'])
    if result['not_sure_forms']:
        print(result['not_sure_forms']['line'])
    print(result['fixed_sentence'])
    print(result['family_line'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
