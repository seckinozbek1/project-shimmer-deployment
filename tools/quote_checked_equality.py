#!/usr/bin/env python3
"""The equality count of phase B (docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md, change.equality): the in-run bare outcomes
of the quote-checked system against the recorded B1 answers of the same development items, as a count.

Measured form (D-1192 build note): the in-run step asks the G1 question of DOCJUDGE-A (holds, not met, cannot be
settled), while B1's recorded answers come from doc_judge.py's b1 form (the benchmark's own labels). The two forms
cannot be byte for byte equal, so the count is made on classes: the in-run outcome's class (CLEAR, FLAG, UNDECIDED,
as doc_judge_prompt.json maps it; a refused or failed bare answer is ABSTAIN) against B1's recorded answer read as
the same classes by the caller's reader (the adapters' mapping). Both forms are named in the report.

Inputs, ids and labels only; no reply text and no answer key is ever opened here:
  --gate FILE [FILE ...]  each run's audit/quote_gate.json (written by scripts/quote_checked_step.py)
  --items FILE            {item id: [document id, rule id]} of the development items
  --b1 FILE               {item id: recorded B1 class (FLAG, CLEAR, UNDECIDED or ABSTAIN)}
  --out FILE              the report (refused if it exists)

An item counts when its (document, rule) was unresolved in-run (a bare call was made) and B1 has a recorded class
for it: N. n is the count of those whose classes are identical. Items resolved in-run (no bare call), items with no
in-run row and items with no B1 class are counted apart, never dropped silently. Prints counts only.

    py -3.12 -X utf8 tools/quote_checked_equality.py --gate G.json --items I.json --b1 B.json --out R.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCHEMA = "quote-checked-equality-v1"
CLASSES = ("FLAG", "CLEAR", "UNDECIDED", "ABSTAIN")
ABSTAIN = "ABSTAIN"
GATE_SCHEMA = "quote-gate-v1"
FORMS = {"in_run": "doc_judge.py G1 question (DOCJUDGE-A: holds, not met, cannot be settled), read as classes",
         "b1": "doc_judge.py b1 form (B1's own system and user turns, the benchmark's labels), read as classes"}


class Refused(ValueError):
    pass


def _read(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Refused("%s is not readable (%s)" % (path, type(exc).__name__))


def class_of(bare):
    """The in-run bare answer's class: the screened outcome's class, ABSTAIN when refused, failed or not made."""
    if not isinstance(bare, dict) or not bare.get("made") or not bare.get("kept"):
        return ABSTAIN
    return bare.get("class") or ABSTAIN


def rows_by_pair(gates):
    out = {}
    for gate in gates:
        if not isinstance(gate, dict) or gate.get("schema") != GATE_SCHEMA:
            raise Refused("a gate record is not %s" % GATE_SCHEMA)
        for row in gate.get("rows") or []:
            key = (str(row["document_id"]), str(row["rule_id"]))
            if key in out:
                raise Refused("a (document, rule) appears in two gate records")
            out[key] = row
    return out


def count(gates, items, b1):
    """The report: N, n, the apart counts and the confusion of classes."""
    by_pair = rows_by_pair(gates)
    report = {"schema": SCHEMA, "forms": FORMS, "items": len(items), "compared": 0, "identical": 0,
              "resolved_in_run": 0, "no_in_run_row": 0, "no_b1_class": 0, "confusion": {}}
    for item in sorted(items):
        pair = items[item]
        if not (isinstance(pair, (list, tuple)) and len(pair) == 2):
            raise Refused("item %s does not name [document id, rule id]" % item)
        row = by_pair.get((str(pair[0]), str(pair[1])))
        if row is None:
            report["no_in_run_row"] += 1
            continue
        if row.get("state") == "resolved":
            report["resolved_in_run"] += 1
            continue
        recorded = b1.get(item)
        if recorded is None:
            report["no_b1_class"] += 1
            continue
        if recorded not in CLASSES:
            raise Refused("item %s: the recorded B1 class %r is not one of %s" % (item, recorded, ", ".join(CLASSES)))
        mine = class_of(row.get("bare"))
        report["compared"] += 1
        report["identical"] += int(mine == recorded)
        cell = "%s|%s" % (mine, recorded)
        report["confusion"][cell] = report["confusion"].get(cell, 0) + 1
    report["line"] = "identical %d of %d (classes; in-run G1 form against recorded B1 b1 form)" % (
        report["identical"], report["compared"])
    return report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--gate", nargs="+", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--b1", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args(argv)
    out = Path(args.out)
    try:
        if out.exists():
            raise Refused("the report file exists: it is written once")
        report = count([_read(g) for g in args.gate], _read(args.items), _read(args.b1))
    except Refused as exc:
        print("quote_checked_equality refused: %s" % exc, file=sys.stderr)
        return 2
    out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(report["line"])
    print("resolved in-run %d, no in-run row %d, no B1 class %d" % (
        report["resolved_in_run"], report["no_in_run_row"], report["no_b1_class"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
