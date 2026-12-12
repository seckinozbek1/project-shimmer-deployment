"""Split the negotiation rows into train and test by whole document, as split_plan.json declares.

    py -3.12 -X utf8 tools/neg_real_data/split_rows.py --triplets <a/triplets.jsonl> <b/triplets.jsonl> --out <folder>
    py -3.12 -X utf8 tools/neg_real_data/split_rows.py --triplets <...> --check-index <list.jsonl>

Writes train.jsonl, test.jsonl (only when a document is declared for testing) and retrieval_input.jsonl, the list of rows
a retrieval index may be built from: training documents only. No answer field is read. Nothing is written inside the repository. There is no
random draw: a side follows from the plan alone. A training side here says which side a row is on, not that it is fit
to train on: that is leak_check.py's answer.
"""
import argparse
import collections
import json
import pathlib

import leak_check as lc
import check_provenance as cp

PLAN = pathlib.Path(__file__).parent / "split_plan.json"
SIDES = ("train", "test")


class Refused(ValueError):
    pass


def read_plan(plan):
    """{document: side}; refused when a document stands on both sides, has no reason, or tests after training."""
    side = {}
    for d in plan["documents"]:
        group = d.get("group")
        if not isinstance(group, str) or not group or d.get("side") not in SIDES:
            raise Refused("refused: a document with no id or side: %r" % (group,))
        if not str(d.get("reason") or "").strip():
            raise Refused("refused: no reason for the side of %s" % group)
        if side.get(group, d["side"]) != d["side"]:
            raise Refused("refused: %s is declared on both sides" % group)
        if d["side"] == "test" and group in plan["used_in_training"]:
            raise Refused("refused: %s was used in training, so it cannot test" % group)
        side[group] = d["side"]
    return side


def side_of(row, plan_sides):
    group = row.get("split_group")
    if group not in plan_sides:
        raise Refused("refused: row %s is of the undeclared document %r" % (row.get("id"), group))
    if (row.get("provenance") or {}).get("document_id") != group:
        raise Refused("refused: row %s names two documents" % row["id"])
    return plan_sides[group]


def barred(row):
    """Why a row belongs on neither side."""
    return cp.reasons(row) + cp.training_reasons(row) + ([] if lc.proposal(row) else ["not an amendment to a text"])


def split(rows, plan):
    """({train: rows, test: rows}, {why left out: rows}). The document of a row left out is checked too."""
    sides, out, left_out = read_plan(plan), {s: [] for s in SIDES}, collections.Counter()
    if len({r["id"] for r in rows}) != len(rows):
        raise Refused("refused: an id repeats")
    for row in rows:
        side = side_of(row, sides)
        why = barred(row)
        if why:
            left_out[why[0]] += 1
        else:
            out[side].append(row)
    shared = lc.alike([lc.view(r) for r in out["train"]], [lc.view(r) for r in out["test"]])
    pairs = [(k, a, b) for k, found in shared.items() for a, b, _ in found]
    if pairs:
        raise Refused("refused: %d near-copies across train and test, first %s: %s and %s" % (len(pairs), *pairs[0]))
    return out, dict(left_out)


def index_list(train):
    return [{"id": r["id"], "split_group": r["split_group"]} for r in train]


def check_index(entries, rows, plan):
    """Refuse a retrieval list that names anything but a training document's row, by the rows' own record."""
    sides, known = read_plan(plan), {r["id"]: r for r in rows}
    if len({e.get("id") for e in entries}) != len(entries):
        raise Refused("refused: the index names a row twice")
    for e in entries:
        row = known.get(e.get("id"))
        if row is None:
            raise Refused("refused: the index names an unknown row %r" % (e.get("id"),))
        if e.get("split_group") != row["split_group"] or side_of(row, sides) != "train":
            raise Refused("refused: the index names %s, which is not of a training document" % e["id"])
        if barred(row):
            raise Refused("refused: the index names %s, which is left out: %s" % (e["id"], barred(row)[0]))
    return len(entries)


def empty_notes(sides):
    return ["%s SIDE IS EMPTY: %s" % (s.upper(), "nothing can be measured on held-out text" if s == "test"
                                      else "nothing can be trained") for s in SIDES if not sides[s]]


def _lines(values):
    return "".join(json.dumps(v, ensure_ascii=False) + "\n" for v in values)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--triplets", nargs="+", required=True)
    does = parser.add_mutually_exclusive_group(required=True)
    does.add_argument("--out")
    does.add_argument("--check-index")
    args = parser.parse_args(argv)
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    try:
        rows = lc.load(args.triplets)
        if args.check_index:
            print("%d index entries, all of training documents" % check_index(lc.load([args.check_index]), rows, plan))
            return 0
        out = lc.bills.na.outside_repository(args.out)
        if out.exists():
            raise Refused("refused: the output folder exists")
        sides, left_out = split(rows, plan)
        listed = index_list(sides["train"])
        check_index(listed, rows, plan)
    except ValueError as why:
        print(why)
        return 1
    out.mkdir(parents=True)
    for s in SIDES:
        if sides[s]:
            (out / (s + ".jsonl")).write_text(_lines(sides[s]), encoding="utf-8", newline="\n")
    (out / "retrieval_input.jsonl").write_text(_lines(listed), encoding="utf-8", newline="\n")
    print(json.dumps({"train": len(sides["train"]), "test": len(sides["test"]), "retrieval_input": len(listed),
                      "left_out": left_out}))
    for note in empty_notes(sides):
        print(note)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
