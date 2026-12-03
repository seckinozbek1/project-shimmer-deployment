#!/usr/bin/env python3
"""Active-learning round 1 (D-1161, D-1169): the rule 21 rows file ROWS_AL1.jsonl from the per-arm reads, in the
form budgeted_score.py and al1_paired.py read (pre-registration docs/loop/stages/ACTIVE_LEARNING_ROUND1_PREREG_20261202.md
sections 4 and 5). Standard library; no model, no network.

Two commands, run on role B's side in this order:

    py -3.12 -X utf8 al1_rows.py capture --score-wt WT --side before|after --reads-out READS.jsonl -- SYSTEM_READ_ARGS
    py -3.12 -X utf8 al1_rows.py rows --items ITEMS.json [--reads-before R1] [--reads-after R2]
                                      [--unfinished UNFINISHED.json] --out ROWS_AL1.jsonl

capture: the one composition path, benchmark/baselines/system_read.py of the reader worktree WT, run once with its
own arguments (everything after "--", passed unchanged: `read --plan PLAN.json --k 1 --out REPORT.json`). The five
reader files of WT are checked first against READER_PINS (any difference: refused, exit 3, nothing run). While the
read runs, quote_read.build_quote_arm (called through shimmer_system.composing_rule) is wrapped: called unchanged,
its result returned unchanged, its inputs and result kept. After a clean exit (0) one line per item and arm is
written to READS.jsonl: {"item_id", "arm", "reason", "label", "gold"}, arms B1, B3_<side>, QS_<side>. The reason of
B3 and B1 is the reader's own (fallback_read.unreadable_reasons: abstain, empty, missing, outside_label_set), else
"correct" or "wrong" by label against gold; the QS reason is "abstain" for the composed ABSTAIN label,
"outside_label_set" for a label outside the set, else "correct" or "wrong". The label is the reader's label field
only (never a reply text). Exactly one composed set per read, else refused. Prints counts only.

rows: the outcome of every (item, arm), by this table (the pre-registration's section 4 table, D-1169 dated line):

  base outcome   budgeted_score.outcome_from_reason(reason), the pinned adapter (a668d50f), never mapped by hand.
  B1             F becomes A only when the reason is outside_label_set and budgeted_score._norm(label) is in
                 B1_UNDECIDED ("not enough info", the pinned B1 prompt's undecided label, ab607fd5).
  B3_before,     F becomes A only when the reason is outside_label_set and _norm(label) is in B3_UNDECIDED
  B3_after       ("not enough info", the adapters' undecided label a B3 "cannot be settled" (Unclear) verdict maps to
                 on SEM-TAB; "cannot be settled" and "unclear" in case a reader keeps the raw word).
  QS_before,     (1) the B3 part of the same side has no result at the read time (listed in UNFINISHED under
  QS_after           B3_<side>, or absent from the B3 read): F, whatever the composition gave (B1's label is not
                     taken for an unfinished B3 part).
                 (2) the composed label is ABSTAIN (the (d) rule left it undecided: both parts unreadable): A only
                     when both parts end A after the lines above; F when either part ends F.
                 (3) else the base outcome (C, W, or F).
  every arm      an item listed in UNFINISHED under that arm, or absent from its read, or the whole arm of a read
                 that was refused (no reads file): F, never A (lead decision 13).

ITEMS.json is the drawn item list: a JSON list of item ids, or an object whose "items" holds ids or objects with
"item_id". It must hold exactly N_ITEMS (216) distinct ids; fewer or more is refused. A read row whose item is not in
the list, an item twice in one arm, or B1 rows that differ between the two reads (label or reason) is refused.
`article` = the part of the item id before the first ":". Prints counts only (per arm N, C, W, A, F, the F-to-A
count, the QS overrides); never a label, a gold or an item id.

Exit: 0 written; 2 refused (an input); 3 refused (capture: a pin or the capture); the reader's own code when the
read itself exits non-zero.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import budgeted_score as BS  # noqa: E402

BUDGETED_SCORE_SHA256 = "a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34"
N_ITEMS = 216
ARMS = ("B1", "B3_before", "B3_after", "QS_before", "QS_after")
SIDES = ("before", "after")
B1_UNDECIDED = frozenset({"not enough info"})
B3_UNDECIDED = frozenset({"not enough info", "cannot be settled", "unclear"})
ABSTAIN_FORMS = frozenset({"abstain"})
READER_PINS = {
    "benchmark/baselines/quote_read.py": "dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc",
    "scripts/shimmer_system.py": "c236be413a4a6f8ca433fbd84455b6e88276a1dce7cc57c96bbb99604db31384",
    "benchmark/baselines/system_read.py": "942eb41cce25c5548e888e6c6a58e3fb0e417df564a87b0c3357a6566bf67cdd",
    "benchmark/baselines/fallback_read_v2.py": "195b5ceb76b7fcc561c5a69c49601c2081f41772d8f943d0df56d5bf0bd89cea",
    "benchmark/baselines/b1_floor_v2.py": "f705d7af3acb18288bf25f21ba3531f1249a6ed928e1d4987227051a16b5d53d",
}
# Guards, each neutralised by the checks to show its check fails without it.
GUARDS = {"scorer_pin": True, "item_count": True, "b3_unfinished": True, "qs_abstain": True, "f_to_a": True,
          "b1_equal": True}


class Refused(Exception):
    pass


def check_scorer():
    if GUARDS["scorer_pin"]:
        got = hashlib.sha256(Path(BS.__file__).read_bytes()).hexdigest()
        if got != BUDGETED_SCORE_SHA256:
            raise Refused("budgeted_score.py SHA-256 %s is not the pinned %s" % (got, BUDGETED_SCORE_SHA256))


# ---------------------------------------------------------------------------
# rows


def article_of(item_id):
    return str(item_id).split(":", 1)[0]


def load_items(path):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    entries = value.get("items") if isinstance(value, dict) else value
    if not isinstance(entries, list):
        raise Refused("the items file holds no list of items")
    ids = [e.get("item_id") if isinstance(e, dict) else e for e in entries]
    return check_items(ids)


def check_items(ids):
    if any(not isinstance(i, str) or not i for i in ids):
        raise Refused("an item id is not a text")
    if len(set(ids)) != len(ids):
        raise Refused("an item appears twice in the items list")
    if GUARDS["item_count"] and len(ids) != N_ITEMS:
        raise Refused("the items list holds %d items, not %d" % (len(ids), N_ITEMS))
    return sorted(ids)


def index_reads(rows, side, items):
    """{arm: {item id: row}} of one read; the arms must be B1, B3_<side>, QS_<side>."""
    allowed = {"B1", "B3_" + side, "QS_" + side}
    out = {a: {} for a in allowed}
    for r in rows:
        if not isinstance(r, dict) or not r.get("item_id") or r.get("arm") not in allowed:
            raise Refused("a %s read row without item_id or with an arm outside %s" % (side, sorted(allowed)))
        if r["item_id"] not in items:
            raise Refused("a %s read row names an item outside the items list" % side)
        if r["item_id"] in out[r["arm"]]:
            raise Refused("an item appears twice in arm %s of the %s read" % (r["arm"], side))
        out[r["arm"]][r["item_id"]] = r
    return out


def load_reads(path):
    rows = []
    for k, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except ValueError:
                raise Refused("line %d of %s is not JSON" % (k, path))
    return rows


def part_outcome(arm, row, unfinished):
    """(outcome, moved F to A, basis) for B1 or a B3 arm."""
    if row is None or row["item_id"] in unfinished:
        return "F", False, "no result at the read time"
    base = BS.outcome_from_reason(row.get("reason"))
    undecided = B1_UNDECIDED if arm == "B1" else B3_UNDECIDED
    label = row.get("label")
    if (GUARDS["f_to_a"] and base == "F" and BS._norm(row.get("reason") or "") == "outside_label_set"
            and label is not None and BS._norm(label) in undecided):
        return "A", True, "declared undecided answer (rule 21 line of 2 Dec 2026, D-1169)"
    return base, False, "reason %s" % BS._norm(row.get("reason") or "")


def qs_outcome(row, b3_outcome, b3_finished, b1_outcome):
    """(outcome, basis) for a QS arm."""
    if GUARDS["b3_unfinished"] and not b3_finished:
        return "F", "B3 part has no result at the read time"
    if row is None:
        return "F", "no result at the read time"
    label, reason = row.get("label"), row.get("reason")
    if (label is not None and BS._norm(label) in ABSTAIN_FORMS) or BS._norm(reason or "") == "abstain":
        if not GUARDS["qs_abstain"]:
            return BS.outcome_from_reason(reason), "composed ABSTAIN, adapter only"
        if b3_outcome == "A" and b1_outcome == "A":
            return "A", "composed ABSTAIN, both parts A"
        return "F", "composed ABSTAIN, a part F"
    return BS.outcome_from_reason(reason), "reason %s" % BS._norm(reason or "")


def build_rows(items, reads_before=None, reads_after=None, unfinished=None):
    """(rows, counts). reads_* are lists of read rows (None: that read was refused); unfinished is
    {arm: [item ids]} of items with no result at the read time."""
    check_scorer()
    items = check_items(list(items))
    item_set = set(items)
    unfinished = {a: set((unfinished or {}).get(a) or ()) for a in ARMS}
    for a, ids in unfinished.items():
        if ids - item_set:
            raise Refused("the unfinished list of %s names an item outside the items list" % a)
    reads = {}
    for side, rows in (("before", reads_before), ("after", reads_after)):
        reads[side] = index_reads(rows, side, item_set) if rows is not None else None
    b1_rows = None
    for side in SIDES:
        if reads[side] is None:
            continue
        got = reads[side]["B1"]
        if b1_rows is None:
            b1_rows = got
        elif GUARDS["b1_equal"]:
            norm = lambda m: {i: (r.get("label"), r.get("reason")) for i, r in m.items()}  # noqa: E731
            if norm(got) != norm(b1_rows):
                raise Refused("the B1 rows of the before and after reads differ")
    b1_rows = b1_rows or {}
    gold = {}
    for side in SIDES:
        for arm_rows in (reads[side] or {}).values():
            for i, r in arm_rows.items():
                if r.get("gold") is not None:
                    gold.setdefault(i, r["gold"])
    out = []
    counts = {a: {"N": 0, "C": 0, "W": 0, "A": 0, "F": 0, "F_to_A": 0, "no_result": 0, "qs_b3_unfinished": 0,
                  "qs_abstain_a": 0, "qs_abstain_f": 0} for a in ARMS}

    def emit(i, arm, outcome, basis):
        out.append({"item_id": i, "arm": arm, "outcome": outcome, "gold": gold.get(i), "article": article_of(i),
                    "basis": basis})
        c = counts[arm]
        c["N"] += 1
        c[outcome] += 1

    for i in items:
        b1_o, b1_moved, b1_basis = part_outcome("B1", b1_rows.get(i), unfinished["B1"])
        emit(i, "B1", b1_o, b1_basis)
        counts["B1"]["F_to_A"] += b1_moved
        counts["B1"]["no_result"] += b1_basis == "no result at the read time"
        for side in SIDES:
            r = reads[side]
            b3_arm, qs_arm = "B3_" + side, "QS_" + side
            b3_row = r[b3_arm].get(i) if r is not None else None
            b3_o, b3_moved, b3_basis = part_outcome(b3_arm, b3_row, unfinished[b3_arm])
            emit(i, b3_arm, b3_o, b3_basis)
            counts[b3_arm]["F_to_A"] += b3_moved
            counts[b3_arm]["no_result"] += b3_basis == "no result at the read time"
            b3_finished = b3_row is not None and i not in unfinished[b3_arm]
            qs_row = r[qs_arm].get(i) if r is not None else None
            if qs_row is not None and i in unfinished[qs_arm]:
                qs_row = None
            qs_o, qs_basis = qs_outcome(qs_row, b3_o, b3_finished, b1_o)
            emit(i, qs_arm, qs_o, qs_basis)
            counts[qs_arm]["qs_b3_unfinished"] += qs_basis == "B3 part has no result at the read time"
            counts[qs_arm]["qs_abstain_a"] += qs_basis == "composed ABSTAIN, both parts A"
            counts[qs_arm]["qs_abstain_f"] += qs_basis == "composed ABSTAIN, a part F"
            counts[qs_arm]["no_result"] += qs_basis == "no result at the read time"
    for a in ARMS:
        if counts[a]["N"] != len(items):
            raise Refused("arm %s does not hold all %d items once" % (a, len(items)))
    return out, counts


def count_lines(counts):
    lines = []
    for a in ARMS:
        c = counts[a]
        line = "%s N %d C %d W %d A %d F %d; F to A %d; no result at the read time %d" % (
            a, c["N"], c["C"], c["W"], c["A"], c["F"], c["F_to_A"], c["no_result"])
        if a.startswith("QS_"):
            line += "; F for an unfinished B3 part %d; composed ABSTAIN to A %d, to F %d" % (
                c["qs_b3_unfinished"], c["qs_abstain_a"], c["qs_abstain_f"])
        lines.append(line)
    return lines


def rows_main(a):
    items = load_items(a.items)
    unfinished = json.loads(Path(a.unfinished).read_text(encoding="utf-8")) if a.unfinished else None
    out = Path(a.out)
    if out.exists():
        raise Refused("the rows file exists: it is written once")
    rows, counts = build_rows(items, load_reads(a.reads_before) if a.reads_before else None,
                              load_reads(a.reads_after) if a.reads_after else None, unfinished)
    with open(out, "x", encoding="utf-8", newline="\n") as stream:
        for r in rows:
            stream.write(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n")
    for line in count_lines(counts):
        print(line)
    print("written %d rows, sha256 %s" % (len(rows), hashlib.sha256(out.read_bytes()).hexdigest()))
    return 0


# ---------------------------------------------------------------------------
# capture


def check_reader_pins(score_wt):
    for rel, want in READER_PINS.items():
        path = Path(score_wt) / rel
        if not path.is_file():
            raise Refused("%s is missing in the reader worktree" % rel)
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != want:
            raise Refused("%s is not the pinned file (SHA-256 %s...)" % (rel, want[:8]))


def reads_from_call(side, system, b1, labels, composed_rows, unreadable_reasons, abstain):
    """Read rows of one composed set: B1, B3_<side> and QS_<side>, with the reader's own reasons."""
    s_bad = unreadable_reasons(system, labels)
    b_bad = unreadable_reasons(b1, labels)
    out = []
    for arm, part, bad in (("B3_" + side, system, s_bad), ("B1", b1, b_bad)):
        for r in part["rows"]:
            i = r["item_id"]
            reason = bad.get(i) or ("correct" if r["label"] == r["gold"] else "wrong")
            out.append({"item_id": i, "arm": arm, "reason": reason, "label": r["label"], "gold": r["gold"]})
    for r in composed_rows:
        if r["label"] == abstain:
            reason = "abstain"
        elif r["label"] not in labels:
            reason = "outside_label_set"
        else:
            reason = "correct" if r["label"] == r["gold"] else "wrong"
        out.append({"item_id": r["item_id"], "arm": "QS_" + side, "reason": reason, "label": r["label"],
                    "gold": r["gold"]})
    return out


def capture_main(a, reader_argv):
    if a.side not in SIDES:
        raise Refused("the side is before or after")
    reads_out = Path(a.reads_out)
    if reads_out.exists():
        raise Refused("the reads file exists: it is written once")
    wt = Path(a.score_wt).resolve()
    check_reader_pins(wt)
    for p in (str(wt / "benchmark" / "baselines"), str(wt / "scripts"), str(wt)):
        if p not in sys.path:
            sys.path.insert(0, p)
    import shimmer_system
    qr = shimmer_system.rule_module()
    import system_read
    captured = []
    original = qr.build_quote_arm

    def wrapped(system, b1, labels, passes, relations=None):
        result = original(system, b1, labels, passes, relations)
        captured.append((system, b1, set(labels), result[0]))
        return result

    qr.build_quote_arm = wrapped
    try:
        code = system_read.main(list(reader_argv))
    finally:
        qr.build_quote_arm = original
    if code != 0:
        return code
    if len(captured) != 1:
        raise Refused("%d composed sets captured, one expected" % len(captured))
    system, b1, labels, composed = captured[0]
    rows = reads_from_call(a.side, system, b1, labels, composed, qr.fr.unreadable_reasons, qr.ABSTAIN)
    with open(reads_out, "x", encoding="utf-8", newline="\n") as stream:
        for r in rows:
            stream.write(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n")
    by = {}
    for r in rows:
        by.setdefault(r["arm"], {}).setdefault(r["reason"], 0)
        by[r["arm"]][r["reason"]] += 1
    for arm in sorted(by):
        print("capture %s %s: %s" % (a.side, arm, ", ".join("%s %d" % kv for kv in sorted(by[arm].items()))))
    print("written %d read rows, sha256 %s" % (len(rows), hashlib.sha256(reads_out.read_bytes()).hexdigest()))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    reader_argv = []
    if "--" in argv:
        k = argv.index("--")
        argv, reader_argv = argv[:k], argv[k + 1:]
    ap = argparse.ArgumentParser(prog="al1_rows.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("capture")
    c.add_argument("--score-wt", required=True)
    c.add_argument("--side", required=True)
    c.add_argument("--reads-out", required=True)
    r = sub.add_parser("rows")
    r.add_argument("--items", required=True)
    r.add_argument("--reads-before")
    r.add_argument("--reads-after")
    r.add_argument("--unfinished")
    r.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "capture":
            if not reader_argv:
                raise Refused("give system_read's own arguments after --")
            return capture_main(a, reader_argv)
        return rows_main(a)
    except (Refused, BS.Refused, OSError, ValueError) as exc:
        print("al1_rows refused: %s" % exc)
        return 3 if a.cmd == "capture" else 2


if __name__ == "__main__":
    sys.exit(main())
