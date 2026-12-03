#!/usr/bin/env python3
"""Paired reading of the three arms of the ContraDoc near-copy run (CONTRADOC_FRESH_PREREG_20261202.md section 4,
D-1208, D-1214).

Reads two rows files and prints three paired comparisons, (d) against B1, (d) against cloud, B1 against cloud, each
X minus Y in points with a 95 percent percentile bootstrap interval over the paired documents (2000 draws, seed
20261202, the same resampling as kg_paired.py cafd29d3; a document is one source group, so the documents are the
clusters), the discordant counts (X right Y wrong, X wrong Y right), the two-sided exact McNemar p, and the section 4
outcome word.

--local is a rows file of rows_capture.py (54b7d954): one JSON object a line with item_id, arm, reason and, when the
capture writes one, reading; the arms read are d_quote_fallback ((d)) and b_b1 (B1), other arms are checked and left
aside. A row counts right only when its reason is "correct" (abstain, empty, missing, outside_label_set and wrong
count wrong, rule 20). --cloud is a rows file of cloud_rows_capture.py: one JSON object a line with item_id, arm,
outcome (C, W, A or F) and, when written, benchmark (or reading); a row counts right only when its outcome is C.

The reading (D-1214 point 1): a file whose rows all carry a reading must carry --reading on every row; a file whose
rows carry none is taken as the file of --reading, said so in the output (reading_source); a file where some rows
carry one and some none is refused.

The documents (D-1214 point 1): --set-ids is the first-N set file of the launched N, read through
gate_score.set_items(path, "contradoc") (its {"contradoc": [{"item_id", "document_id"}]} shape), never as a bare list.

Documents with no answer (section 3, D-1214 point 2):
- --missing-d, --missing-b1, --missing-cloud: run but no reply by the read time, a cap kill: set to 0 (F) in that arm
  whatever their row says, counted; a row may be absent for them.
- --never-run-local (both local arms; light_remote starts no new document after the run window's STOP) and
  --never-run-cloud: documents the time cut never ran. They are reported as never run, not F: a comparison X against
  Y is over the documents run in both X and Y, its n printed, and the per-arm time-cut count is printed beside every
  comparison. A row may be absent for them; a row present is set aside.
Beside each comparison, a descriptive line (no word, no interval) over the documents all three arms answered (a
local reason "correct" or "wrong", a cloud outcome C or W, none missing or never run).

Outcome words, checked in this order (section 4): "not a reading" when --not-a-reading gives a reason or --faults
names a faults file with any fault (the faults mode below, from run metadata only; figures are still shown); "X
above Y on this set" when the interval's lower bound is above 0 and McNemar p is below 0.05; "X below Y on this set"
when the upper bound is below 0 and p is below 0.05; otherwise "no difference shown".

Refuses (exit 4, nothing written): a row of another reading, a file mixing rows with and without a reading, a row
lacking its keys, a cloud outcome outside C, W, A, F, an item twice in an arm, an arm with no rows, a row outside the
set, arms whose documents (rows plus listed absences) differ, documents that differ from the set file, a set size
other than --expect-n, a listed id outside the set or listed twice for one arm, a comparison with no document run in
both arms, and an existing output. Counts and figures only; no item id, label or text is printed.

    py -3.12 -X utf8 cd_fresh_paired.py --reading np_cd_first40 --local ROWS_LOCAL.jsonl --cloud ROWS_CLOUD.jsonl
        --expect-n 40 --set-ids FIRST_N_SET_IDS.json [--cloud-arm e_cloud] [--missing-d ID,ID] [--missing-b1 ID,ID]
        [--missing-cloud ID,ID] [--never-run-local ID,ID] [--never-run-cloud ID,ID] [--faults FAULTS.json]
        [--not-a-reading REASON] --out OUT.json

Faults mode (D-1214 points 2 and 7: "not a reading" faults listed mechanically from run metadata):

    py -3.12 -X utf8 cd_fresh_paired.py faults --expect-machines K --summary RUN/light_run_summary.json [...]
        --session SESSION_DIR --bundles cd_fresh_60_01,...  --out FAULTS.json

reads only light_run_summary.json (commit, machine type, remote exit, stopped at deadline), the plan.json beside
each summary (its commit) and the session's entry folders (which document has evidence in each arm); never a reply.
Faults: fewer summaries than --expect-machines ("a chunk not back by the read time"), a summary with no remote exit
(no DONE: a chunk not back), a machine type other than gpu_1x_a10, a summary or plan commit other than e9cccd28.
Beside them (no fault): the machines stopped at the run deadline, non-zero remote exits, and the bundles the time
cut never ran (no evidence in an arm), which role B maps to item ids for --never-run-local.
"""
import argparse
import hashlib
import json
import random
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

SEED = 20261202
DRAWS = 2000
ALPHA = 0.05
D_ARM, B1_ARM = 'd_quote_fallback', 'b_b1'
CLOUD_OUTCOMES = ('C', 'W', 'A', 'F')
NAMES = {'d': '(d)', 'b1': 'B1', 'cloud': 'cloud'}
COMPARISONS = (('d', 'b1'), ('d', 'cloud'), ('b1', 'cloud'))
BOUND_COMMIT = 'e9cccd287d64a628b7b1bc546bc901fdcb00941c'
MACHINE_TYPE = 'gpu_1x_a10'
LOCAL_ARMS = ('B3', 'B1')


class Refused(ValueError):
    pass


def _lines(path):
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if line.strip():
            yield json.loads(line)


def _put(out, arm, item, value):
    got = out.setdefault(arm, {})
    if item in got:
        raise Refused('an item appears twice in arm %s' % arm)
    got[item] = value


def _reading_source(carried, total, reading, what):
    """D-1214 point 1: all rows carry the reading, or none does (the file is then the file of `reading`)."""
    if carried == total:
        return 'rows'
    if carried == 0:
        return 'command line: the %s rows carry no reading, the file is taken as reading %s' % (what, reading)
    raise Refused('some %s rows carry a reading and some none' % what)


def read_local(path, reading):
    """({arm: {item_id: (right, answered)}}, reading source) from rows_capture rows."""
    out, carried, total = {}, 0, 0
    for row in _lines(path):
        if not all(isinstance(row.get(k), str) and row.get(k) for k in ('item_id', 'arm', 'reason')):
            raise Refused('a local row lacks item_id, arm or reason')
        total += 1
        if 'reading' in row:
            carried += 1
            if row['reading'] != reading:
                raise Refused('a local row is of another reading')
        reason = row['reason']
        _put(out, row['arm'], row['item_id'], (1 if reason == 'correct' else 0, reason in ('correct', 'wrong')))
    return out, _reading_source(carried, total, reading, 'local')


def read_cloud(path, reading, arm):
    """({item_id: (right, answered)}, reading source) from cloud_rows_capture rows of `arm`."""
    out, carried, total = {}, 0, 0
    for row in _lines(path):
        if not all(isinstance(row.get(k), str) and row.get(k) for k in ('item_id', 'arm', 'outcome')):
            raise Refused('a cloud row lacks item_id, arm or outcome')
        total += 1
        key = 'benchmark' if 'benchmark' in row else ('reading' if 'reading' in row else None)
        if key is not None:
            carried += 1
            if row[key] != reading:
                raise Refused('a cloud row is of another reading')
        if row['outcome'] not in CLOUD_OUTCOMES:
            raise Refused('a cloud row has an outcome outside C, W, A, F')
        _put(out, row['arm'], row['item_id'], (1 if row['outcome'] == 'C' else 0, row['outcome'] in ('C', 'W')))
    if arm not in out:
        raise Refused('the cloud file holds no rows of arm %s' % arm)
    if len(out) != 1:
        raise Refused('the cloud file holds more than one arm')
    return out[arm], _reading_source(carried, total, reading, 'cloud')


def set_ids_of(path):
    """The item ids of a first-N ContraDoc set file, through gate_score.set_items (the cloud set's own shape)."""
    import gate_score
    try:
        _sha, items = gate_score.set_items(path, 'contradoc')
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise Refused('the set file is not a contradoc set file: %s' % type(exc).__name__)
    if not items:
        raise Refused('the set file holds no contradoc item')
    return set(items)


def same_items(arms):
    """All arms hold exactly the same documents."""
    sets = [set(v) for v in arms.values()]
    return all(s == sets[0] for s in sets)


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def interval(diffs):
    """95 percent percentile bootstrap of the mean paired difference (kg_paired.paired's resampling)."""
    n = len(diffs)
    rng = random.Random(SEED)
    boots = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(DRAWS))
    return boots[int(0.025 * DRAWS)], boots[int(0.975 * DRAWS) - 1]


def word(x, y, lo, hi, p, not_a_reading):
    if not_a_reading:
        return 'not a reading'
    if lo > 0 and p < ALPHA:
        return '%s above %s on this set' % (NAMES[x], NAMES[y])
    if hi < 0 and p < ALPHA:
        return '%s below %s on this set' % (NAMES[x], NAMES[y])
    return 'no difference shown'


def compare(x, y, arms, never, not_a_reading):
    ids = sorted(i for i in arms[x] if i not in never[x] and i not in never[y])
    if not ids:
        raise Refused('no document was run in both %s and %s' % (NAMES[x], NAMES[y]))
    diffs = [arms[x][i][0] - arms[y][i][0] for i in ids]
    n = len(ids)
    lo, hi = interval(diffs)
    b = sum(1 for d in diffs if d == 1)
    c = sum(1 for d in diffs if d == -1)
    p = mcnemar_p(b, c)
    return dict(x=NAMES[x], y=NAMES[y], n=n, correct_x=sum(arms[x][i][0] for i in ids),
                correct_y=sum(arms[y][i][0] for i in ids),
                difference_points=round(100 * sum(diffs) / n, 2),
                interval_points=[round(100 * lo, 2), round(100 * hi, 2)],
                x_right_y_wrong=b, x_wrong_y_right=c, mcnemar_p=round(p, 6),
                time_cut={NAMES[x]: len(never[x]), NAMES[y]: len(never[y])},
                word=word(x, y, lo, hi, p, not_a_reading))


def all_answered(arms, never, missing):
    """The documents every arm answered (none missing or never run): descriptive, no word."""
    ids = sorted(i for i in arms['d'] if all(arms[k][i][1] and i not in never[k] and i not in missing[k]
                                             for k in arms))
    lines = []
    for x, y in COMPARISONS:
        cx, cy = sum(arms[x][i][0] for i in ids), sum(arms[y][i][0] for i in ids)
        lines.append(dict(x=NAMES[x], y=NAMES[y], n=len(ids), correct_x=cx, correct_y=cy,
                          difference_points=round(100 * (cx - cy) / len(ids), 2) if ids else None,
                          note='descriptive: documents all three arms answered; no word, no interval'))
    return lines


def ids_arg(text):
    return [i for i in (text or '').split(',') if i]


def _listed(text, items, what):
    got = ids_arg(text)
    if len(set(got)) != len(got):
        raise Refused('an id is listed twice in %s' % what)
    if not set(got) <= items:
        raise Refused('a %s id is not in the set' % what)
    return set(got)


def faults_of(path):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    faults = value.get('faults')
    if not isinstance(faults, list):
        raise Refused('the faults file holds no faults list')
    return [str(f) for f in faults]


def run(a):
    items = set_ids_of(a.set_ids)
    if len(items) != a.expect_n:
        raise Refused('the set file holds %d documents, not %d' % (len(items), a.expect_n))
    local, local_source = read_local(a.local, a.reading)
    for arm in (D_ARM, B1_ARM):
        if arm not in local:
            raise Refused('the local file holds no rows of arm %s' % arm)
    cloud, cloud_source = read_cloud(a.cloud, a.reading, a.cloud_arm)
    arms = {'d': dict(local[D_ARM]), 'b1': dict(local[B1_ARM]), 'cloud': dict(cloud)}
    missing = {'d': _listed(a.missing_d, items, 'missing-d'), 'b1': _listed(a.missing_b1, items, 'missing-b1'),
               'cloud': _listed(a.missing_cloud, items, 'missing-cloud')}
    never_local = _listed(a.never_run_local, items, 'never-run-local')
    never = {'d': never_local, 'b1': never_local, 'cloud': _listed(a.never_run_cloud, items, 'never-run-cloud')}
    for key in arms:
        if missing[key] & never[key]:
            raise Refused('a document is listed both missing and never run in one arm')
        if not set(arms[key]) <= items:
            raise Refused('a row is outside the set')
    # a document with no row must be listed missing or never run in that arm
    full = {k: set(v) | missing[k] | never[k] for k, v in arms.items()}
    if not same_items(full):
        raise Refused('the arms do not hold the same documents')
    if full['d'] != items:
        raise Refused('the documents differ from the set ids')
    for key, ids in missing.items():
        for i in ids:
            arms[key][i] = (0, False)
    for key, ids in never.items():
        for i in ids:
            arms[key][i] = (0, False)
    faults = ([a.not_a_reading] if a.not_a_reading else []) + (faults_of(a.faults) if a.faults else [])
    not_a_reading = '; '.join(faults)
    import gate_score
    result = dict(reading=a.reading, seed=SEED, draws=DRAWS, interval='percentile, 95 percent',
                  alpha=ALPHA, expect_n=a.expect_n, cloud_arm=a.cloud_arm,
                  reading_source={'local': local_source, 'cloud': cloud_source},
                  local_sha256=hashlib.sha256(Path(a.local).read_bytes()).hexdigest(),
                  cloud_sha256=hashlib.sha256(Path(a.cloud).read_bytes()).hexdigest(),
                  set_ids_sha256=hashlib.sha256(Path(a.set_ids).read_bytes()).hexdigest(),
                  faults_sha256=hashlib.sha256(Path(a.faults).read_bytes()).hexdigest() if a.faults else None,
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  gate_score_sha256=hashlib.sha256(Path(gate_score.__file__).read_bytes()).hexdigest(),
                  missing={k: len(v) for k, v in missing.items()},
                  never_run={k: len(v) for k, v in never.items()},
                  not_a_reading=not_a_reading or None,
                  correct={k: sum(v[0] for v in arms[k].values()) for k in arms},
                  comparisons=[compare(x, y, arms, never, not_a_reading) for x, y in COMPARISONS],
                  all_answered=all_answered(arms, never, missing))
    return result


# ---------------------------------------------------------------------------
# faults mode: run metadata only


def _session_evidence(session, bundle):
    """{arm: True when an entry of `bundle` in that arm holds collected evidence} from the session's batch folders."""
    have = {arm: False for arm in LOCAL_ARMS}
    batch = Path(session) / 'batch'
    for arm in LOCAL_ARMS:
        for entry in batch.glob('*_%s_%s' % (bundle, arm)) if batch.is_dir() else []:
            if entry.name.split('_', 1)[1] == '%s_%s' % (bundle, arm) and (entry / 'collected_evidence.tar.gz').is_file():
                have[arm] = True
    return have


def faults(summaries, expect_machines, session, bundles):
    out, gate = [], []
    back = 0
    stopped, nonzero = 0, 0
    for path in summaries:
        path = Path(path)
        if not path.is_file():
            continue
        s = json.loads(path.read_text(encoding='utf-8'))
        machine = s.get('machine') or {}
        if machine.get('instance_type') != MACHINE_TYPE:
            out.append('a chunk ran on a machine type other than %s' % MACHINE_TYPE)
        if s.get('commit') != BOUND_COMMIT:
            out.append('a run commit is not e9cccd28')
        plan = path.parent / 'plan.json'
        if plan.is_file() and json.loads(plan.read_text(encoding='utf-8')).get('commit') != BOUND_COMMIT:
            out.append("a run's plan.json commit is not e9cccd28")
        if s.get('remote_exit') is None:
            out.append('a chunk not back by the read time (no DONE)')
        else:
            back += 1
            if s.get('remote_exit') != 0:
                nonzero += 1
        if (s.get('timing') or {}).get('stopped_at_deadline'):
            stopped += 1
    present = sum(1 for p in summaries if Path(p).is_file())
    if present < expect_machines:
        out.append('a chunk not back by the read time (%d of %d run summaries)' % (present, expect_machines))
    never = [b for b in bundles if not all(_session_evidence(session, b).values())]
    gate = dict(machines_expected=expect_machines, summaries=present, chunks_back=back, stopped_at_deadline=stopped,
                nonzero_remote_exit=nonzero, never_run_documents=len(never))
    return dict(faults=sorted(set(out)), gate=gate, never_run_bundles=never)


def faults_main(argv):
    ap = argparse.ArgumentParser(prog='cd_fresh_paired.py faults')
    ap.add_argument('--summary', action='append', default=[])
    ap.add_argument('--expect-machines', type=int, required=True)
    ap.add_argument('--session', required=True)
    ap.add_argument('--bundles', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    if Path(a.out).exists():
        print('cd_fresh_paired faults: the output exists: written once', file=sys.stderr)
        return 4
    value = faults(a.summary, a.expect_machines, a.session, ids_arg(a.bundles))
    value['script_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    Path(a.out).write_text(json.dumps(value, sort_keys=True, indent=1) + '\n', encoding='utf-8')
    g = value['gate']
    print('cd_fresh_paired faults: %d faults; summaries %d of %d, back %d, stopped at deadline %d, non-zero exit %d, '
          'never run %d' % (len(value['faults']), g['summaries'], g['machines_expected'], g['chunks_back'],
                            g['stopped_at_deadline'], g['nonzero_remote_exit'], g['never_run_documents']))
    for f in value['faults']:
        print('fault: ' + f)
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ['faults']:
        return faults_main(argv[1:])
    ap = argparse.ArgumentParser()
    ap.add_argument('--reading', required=True)
    ap.add_argument('--local', required=True)
    ap.add_argument('--cloud', required=True)
    ap.add_argument('--cloud-arm', default='e_cloud')
    ap.add_argument('--expect-n', type=int, required=True)
    ap.add_argument('--set-ids', required=True)
    ap.add_argument('--missing-d', default='')
    ap.add_argument('--missing-b1', default='')
    ap.add_argument('--missing-cloud', default='')
    ap.add_argument('--never-run-local', default='')
    ap.add_argument('--never-run-cloud', default='')
    ap.add_argument('--faults')
    ap.add_argument('--not-a-reading', default='')
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    if Path(a.out).exists():
        print('cd_fresh_paired: the output exists: written once', file=sys.stderr)
        return 4
    try:
        result = run(a)
    except Refused as exc:
        print('cd_fresh_paired refused: %s' % exc, file=sys.stderr)
        return 4
    Path(a.out).write_text(json.dumps(result, sort_keys=True, indent=1) + '\n', encoding='utf-8')
    print('cd_fresh_paired: reading %s, N %d, correct (d) %d, B1 %d, cloud %d; set F (no reply): (d) %d, B1 %d, '
          'cloud %d; never run (time cut): (d) %d, B1 %d, cloud %d'
          % (a.reading, a.expect_n, result['correct']['d'], result['correct']['b1'], result['correct']['cloud'],
             result['missing']['d'], result['missing']['b1'], result['missing']['cloud'],
             result['never_run']['d'], result['never_run']['b1'], result['never_run']['cloud']))
    for r, q in zip(result['comparisons'], result['all_answered']):
        print('%s against %s (n %d): %+.2f points [%.2f, %.2f]; discordant %d against %d; McNemar p %.6f; %s'
              % (r['x'], r['y'], r['n'], r['difference_points'], r['interval_points'][0], r['interval_points'][1],
                 r['x_right_y_wrong'], r['x_wrong_y_right'], r['mcnemar_p'], r['word']))
        print('  beside it: time cut %s; documents all three arms answered: n %d, %s %d, %s %d, %s points '
              '(descriptive, no word)' % (', '.join('%s %d' % kv for kv in r['time_cut'].items()), q['n'], q['x'],
                                         q['correct_x'], q['y'], q['correct_y'],
                                         'none' if q['difference_points'] is None else '%+.2f' % q['difference_points']))
    if result['not_a_reading']:
        print('not a reading: %s (figures shown, no outcome word)' % result['not_a_reading'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
