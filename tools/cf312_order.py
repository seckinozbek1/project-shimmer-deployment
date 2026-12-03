#!/usr/bin/env python3
"""The #312 pilot's nested, seeded item order (docs/loop/stages/CF312_PILOT_PREREG_20261202.md section 3).

Ids only. The input is a JSON list of {"item_id": ..., "structure": ...} written by role S from its own set record
of attempt 4's 40 v2val_1 items (the structure computed from each item's declared parties by
tools/score_neg_advisor.structure_of); any other key is refused, so no item text can reach this script. Within each
party structure the items are ordered by SHA-256 of "<seed>:<item_id>" (UTF-8), ascending; size k takes the first k
of every structure, so size 1 is inside size 2 and size 2 inside size 3 (nested). A structure holding fewer than k
items gives all it holds and the shortfall is printed, never filled.

    py -3.12 -X utf8 tools/cf312_order.py order --ids IDS.json --out ORDER.json [--seed 20261202]
        [--expect-count 40] [--expect-input-sha256 HEX]

stdout carries counts and digests only, never an id; the ids go to --out (role S's folder, outside the repository).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "cf312-order-v1"
SEED = 20261202
SIZES = (1, 2, 3)          # 1: give-way size (PLAN_750 section 4 step 5); 2: base; 3: larger, if admitted
KEYS = {"item_id", "structure"}


def structures():
    """The party structures, read from the scorer (one declaration, tools/score_neg_advisor.STRUCTURES)."""
    for p in (str(ROOT / "tools"), str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import score_neg_advisor as sna
    return tuple(sna.STRUCTURES)


def order_key(seed, item_id):
    return hashlib.sha256(("%d:%s" % (seed, item_id)).encode("utf-8")).hexdigest()


def ids_digest(ids):
    """SHA-256 of the ids sorted, one per line, each line ended by a newline (UTF-8)."""
    return hashlib.sha256("".join(i + "\n" for i in sorted(ids)).encode("utf-8")).hexdigest()


def check_rows(rows, known):
    """The input rows whole, or refused: a list of objects with exactly item_id and structure, each id a non-empty
    string with no whitespace, each id once, each structure a declared one."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("the input is a non-empty list of {item_id, structure}")
    seen = set()
    for r in rows:
        if not isinstance(r, dict) or set(r) != KEYS:
            raise ValueError("each row holds exactly item_id and structure (ids only)")
        i, s = r["item_id"], r["structure"]
        if not isinstance(i, str) or not i or any(c.isspace() for c in i):
            raise ValueError("an item_id is a non-empty string with no whitespace")
        if i in seen:
            raise ValueError("an item_id appears twice")
        seen.add(i)
        if s not in known:
            raise ValueError("a structure outside %s" % (known,))
    return rows


def nested_order(rows, seed=SEED, known=None):
    """{"by_structure": {structure: [ids in seeded order]}, "sizes": {k: {...}}} for the declared sizes."""
    if type(seed) is not int or seed < 0:
        raise ValueError("the seed is a non-negative integer")
    known = tuple(known) if known is not None else structures()
    check_rows(rows, known)
    by = {s: sorted((r["item_id"] for r in rows if r["structure"] == s), key=lambda i: order_key(seed, i))
          for s in known}
    sizes = {}
    for k in SIZES:
        chosen = {s: ids[:k] for s, ids in by.items()}
        flat = [i for s in known for i in chosen[s]]
        sizes[str(k)] = {"per_structure": chosen, "count": len(flat),
                         "shortfall": {s: k - len(chosen[s]) for s in known if len(chosen[s]) < k},
                         "ids_sha256": ids_digest(flat)}
    return {"by_structure": by, "sizes": sizes}


def run_order(args):
    raw = Path(args.ids).read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if args.expect_input_sha256 and got != args.expect_input_sha256.lower():
        print("refused: input SHA-256 %s is not the expected one" % got)
        return 3
    rows = json.loads(raw.decode("utf-8"))
    if args.expect_count is not None and (not isinstance(rows, list) or len(rows) != args.expect_count):
        print("refused: not %d items" % args.expect_count)
        return 3
    out = nested_order(rows, args.seed)
    record = dict(schema=SCHEMA, seed=args.seed, script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  input_sha256=got, input_ids_sha256=ids_digest([r["item_id"] for r in rows]),
                  rule="per structure, SHA-256 of '<seed>:<item_id>' ascending; size k = first k of each structure", **out)
    text = json.dumps(record, indent=1, ensure_ascii=False) + "\n"
    Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    print("input %d items, sha256 %s, ids sha256 %s, seed %d" % (len(rows), got, record["input_ids_sha256"], args.seed))
    for s, ids in out["by_structure"].items():
        print("  structure %s: %d items" % (s, len(ids)))
    for k, v in out["sizes"].items():
        print("  size %s: %d items, ids sha256 %s, shortfall %s" % (k, v["count"], v["ids_sha256"], v["shortfall"] or "none"))
    print("order file sha256 %s" % hashlib.sha256(text.encode("utf-8")).hexdigest())
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    o = sub.add_parser("order")
    o.add_argument("--ids", required=True)
    o.add_argument("--out", required=True)
    o.add_argument("--seed", type=int, default=SEED)
    o.add_argument("--expect-count", type=int, default=None)
    o.add_argument("--expect-input-sha256", default=None)
    args = parser.parse_args(argv)
    try:
        return run_order(args)
    except ValueError as exc:
        print("refused: %s" % exc)
        return 3


if __name__ == "__main__":
    sys.exit(main())
