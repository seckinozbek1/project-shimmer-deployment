#!/usr/bin/env python3
"""NEG-READING-A for negotiation attempt 4 (docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B6 item 1 (c), B12 item 8): the
known sample's `attempt4` rows, read beside tools/neg_reading_check.py's cases (that file is not edited).

- the not-sure case: every conflict and stance label of its reply, as parse_advice keeps it, is a declared not-sure form
  read as A by benchmark/baselines/budgeted_score.outcome_from_label (never F), and the unchanged scorer reads the
  case as its recorded no_answer rows (the case is in the sample's `cases`, so neg_reading_check.reading_check holds
  those counts);
- the quote-gate rows: each entry through benchmark/baselines/neg_quote_gate on the sample's invented item, as the
  named group's prompt shows it, gives its recorded reason.

`check` runs neg_reading_check.reading_check and these rows; any difference prints FAIL with the row names (no real
item, id, label or text) and exits 5 (neg_reading_check.EXIT_READING); else the last line is PASS.

    py -3.12 -X utf8 tools/neg_reading_att4.py check [--sample F]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "scripts"), str(ROOT / "tools"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_reading_check as nrc  # noqa: E402

BLOCK = "attempt4"


def attempt4_check(sample=None, sc=None):
    """[(row name, what differs)] over the sample's attempt 4 rows; empty when every row reads as recorded."""
    import budgeted_score
    import neg_quote_gate as gate
    sc = sc or nrc.scorer()
    na = sc.na
    sample = sample if isinstance(sample, dict) else nrc.load_sample(sample)
    block = sample.get(BLOCK)
    if not isinstance(block, dict) or not isinstance(block.get("not_sure"), dict) or not block.get("quote_gate"):
        return [("attempt4 block", "missing or malformed")]
    item, _key = sc.build_item(nrc.sample_build(sample, sc))
    bad = []
    ns = block["not_sure"]
    case = next((c for c in sample["cases"] if c.get("name") == ns.get("case")), None)
    if case is None:
        bad.append(("not-sure case", "not among the sample's cases"))
    else:
        reply = na.parse_advice(case["text"], item) or {}
        labels = [e.get(f) for e in (reply.get("proposals") or {}).values() for f in ("conflict", "stance")]
        outcomes = [budgeted_score.outcome_from_label(lab, None, set(na.ADVICE_CONFLICT) | set(na.ADVICE_STANCES))
                    for lab in labels]
        if len(labels) != ns.get("labels") or set(outcomes) != {ns.get("outcome")}:
            bad.append(("not-sure case", "labels %d read %s, wanted %s of %s"
                        % (len(labels), sorted(set(outcomes)), ns.get("labels"), ns.get("outcome"))))
    config = na.load_config(na.CONFIG_PATH)
    for row in block["quote_gate"]:
        got = gate.gate_reply(config, {"item": item, "group": row["group"]},
                              {"proposals": {row["proposal"]: row["entry"]}})[row["proposal"]]["reason"]
        if got != row["expect"]:
            bad.append((row["name"], "gate %s, wanted %s" % (got, row["expect"])))
    return bad


def check(sample=None):
    """(ok, lines): the shipped reading check and the attempt 4 rows."""
    sc = nrc.scorer()
    sample = sample if isinstance(sample, dict) else nrc.load_sample(sample)
    lines, ok = [], True
    for name, diff in nrc.reading_check(sample, sc):
        ok = False
        lines.append("FAIL reading case %s: %s" % (name, diff))
    for name, diff in attempt4_check(sample, sc):
        ok = False
        lines.append("FAIL attempt 4 row %s: %s" % (name, diff))
    lines.append("PASS" if ok else nrc.READING_FAILED)
    return ok, lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check", allow_abbrev=False)
    c.add_argument("--sample", type=Path, default=None)
    args = parser.parse_args(argv)
    ok, lines = check(args.sample)
    print("\n".join(lines))
    return 0 if ok else nrc.EXIT_READING


if __name__ == "__main__":
    raise SystemExit(main())
