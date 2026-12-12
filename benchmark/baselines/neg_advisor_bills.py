#!/usr/bin/env python3
"""Bill rows (tools/neg_real_data/build_triplets.py) as items of the marked advice form (neg_advisor_marked.py).
Development only; nothing is written inside the repository.

    py -3.12 -X utf8 benchmark/baselines/neg_advisor_bills.py --triplets triplets.jsonl --out <set folder> \
        --targets <targets.jsonl>

A row is used when check_provenance.py has nothing against it, its training rule included, and its speeches are not
marked as possibly telling the outcome, and the scorer would score it (a row it leaves out, such as a debate where
nothing was proposed, gives its answer away). An item holds the clause as it stood (the proposal, its text never cut), the
amendments proposed to it and what was said: a list of what goes in, so a field added to the rows later stays out. No
party, position or red line is on record for a bill, so the item has no such field. Left out beside what the data card
keeps from training: the speakers' roles, dates and lead sponsors, and the pseudonyms, which are the same across rows
and so give the proposer away (the people are numbered afresh in each item, in the speeches' own words too); the amendment numbers; and every field
read from the later print (the matching ids, the lengths).

The later text and the label go to `--targets` alone, as rows tools/neg_alike_score.py reads under the same ids; the
speeches and amendments there are the item's own.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (str(HERE), str(ROOT / "tools" / "neg_real_data"), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.append(_p)

import neg_advisor as na  # noqa: E402
import neg_alike_score as scorer  # noqa: E402

PID = "P-A1-1"
INPUTS = ("before", "clause", "speeches", "amendments")
DEVELOPMENT = (None, "development")


def check_card(card):
    """Refuse a data card that keeps an input of the item from training, or puts the bill on another side than
    development."""
    kept_out = set(card.get("fields_not_for_training") or ())
    if not kept_out or kept_out & set(INPUTS):
        raise ValueError("refused: the data card keeps %s from training" % (sorted(kept_out & set(INPUTS)) or "nothing"))
    if card.get("split_chosen") not in DEVELOPMENT:
        raise ValueError("refused: this bill is not for development (%s)" % card["split_chosen"])
    return card


def refusals(row):
    """Why a row is left out; empty when it may be used."""
    import check_provenance
    why = check_provenance.reasons(row) + check_provenance.training_reasons(row)
    if row.get("outcome_heard_in_speeches") is not False:
        why.append("its speeches may tell the outcome")
    unscored = scorer.left_out_reason(row)
    if unscored:
        why.append(unscored)
    return why


def renamed(row):
    """(speeches, amendments) with every person numbered in the order this row names them."""
    names = {}

    def afresh(text):
        return re.sub(r"(Person|Seat|Office)_\d+", lambda m: "%s %d" % (
            m.group(1), names.setdefault(m.group(0), len(names) + 1)), text)
    speeches = [{"speaker": afresh(s["speaker"]), "text": afresh(s["text"])} for s in row["speeches"]]
    return speeches, [{k: afresh(a[k]) for k in ("where", "text", "explanatory_statement") if a.get(k)}
                      for a in row["amendments"]]


def paragraphs_of(row):
    out = []
    speeches, amendments = renamed(row)
    for a in amendments:
        head = [] if a.get("text", "").startswith(a.get("where", "")) else [a["where"]]
        tail = ["Explanatory statement: " + a["explanatory_statement"]] if a.get("explanatory_statement") else []
        out.append(("amendment", "\n".join(head + [a.get("text", "")] + tail)))
    out += [("speech", "%s: %s" % (s["speaker"], s["text"])) for s in speeches]
    return [{"id": "PAR-%d" % n, "kind": kind, "text": text} for n, (kind, text) in enumerate(out, 1)]


def item_of(row, card):
    return {"schema": na.ITEM_SCHEMA, "item_id": row["id"], "process": card["bill"], "development": True,
            "articles": [{"id": "A1", "title": row["clause"].get("heading") or "", "paragraphs": paragraphs_of(row),
                          "proposals": [{"id": PID, "text": row["before"]}]}]}


def target_of(row):
    speeches, amendments = renamed(row)
    return {"id": row["id"], "label": row["label"], "before": row["before"], "after": row["after"],
            "speeches": speeches, "amendments": amendments}


def convert(triplets, out, targets):
    """Write the items and the targets; returns the counts. An existing output is refused."""
    triplets, out, targets = Path(triplets), na.outside_repository(out), na.outside_repository(targets)
    card = check_card(json.loads((triplets.parent / "dataset_card.json").read_text(encoding="utf-8")))
    if out.exists() or targets.exists() or out in targets.parents:
        raise ValueError("refused: an output exists, or the targets would lie in the set folder")
    rows = [json.loads(x) for x in triplets.read_text(encoding="utf-8").splitlines() if x.strip()]
    used, left_out = [], {}
    for row in rows:
        why = refusals(row)
        for w in why[:1]:
            left_out[w] = left_out.get(w, 0) + 1
        if not why:
            used.append(row)
    if not used or len({r["id"] for r in used}) != len(used):
        raise ValueError("refused: no row may be used, or an id repeats")
    for row in used:
        na._write_json(out / "items" / row["id"] / "item.json", item_of(row, card))
    targets.parent.mkdir(parents=True, exist_ok=True)
    targets.write_text("".join(json.dumps(target_of(r), ensure_ascii=False) + "\n" for r in used), encoding="utf-8",
                       newline="\n")
    return {"rows": len(rows), "items": len(used), "left_out": left_out}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    for name in ("triplets", "out", "targets"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args(argv)
    print(json.dumps(convert(args.triplets, args.out, args.targets)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
