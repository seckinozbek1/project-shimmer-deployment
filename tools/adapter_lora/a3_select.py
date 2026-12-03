#!/usr/bin/env python3
"""Adapter addendum A3 and the RL adapter read (pre-registrations
docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md addendum A3 and
docs/loop/stages/RL_ADAPTER_READ_PREREG_20261202.md): the sealed, nested table order over AL1's micro tables, and
the row filter that keeps the chosen items. Standard library; no model, no network, no label.

    py -3.12 -I -X utf8 tools/adapter_lora/a3_select.py order --set AL1_SET_R2.json --out A3_ORDER.json
    py -3.12 -I -X utf8 tools/adapter_lora/a3_select.py filter --order A3_ORDER.json --size base|larger|rl3 \
        --rows ROWS.jsonl --out ROWS_SUBSET.jsonl [--al1-rows ROWS_AL1.jsonl]

order: reads AL1_SET_R2.json (refused unless its SHA-256 equals EXPECTED_SET_SHA256, or --expect-sha for fixtures).
Only the keys "tables" and items[].article, item_id, source, table are read; an item carrying any other key is
refused (the set holds no label; this keeps it so). The rule, exactly:
  1. micro articles = the articles of every item whose source is micro_3 or micro_4;
  2. sorted as text, then random.Random(SEED).shuffle with SEED = 20261202 (whole articles; this is the sealed order);
  3. inside an article its tables in table order (the number after "t"), each with its staged bundle id
     al1_NNN = its 1-based position in the set's "tables" list (the AL1 staging order);
  4. base = the longest prefix of whole articles in that order with at most BASE_TABLES (6) tables;
     larger = every micro article (all 12 tables); rl3 = the longest prefix with at most 3 tables (give-way step 5).
     Each size is a prefix of the next (nested).
Writes A3_ORDER.json: the order with tables, bundles and statement counts, each size's articles, bundles and item ids.
Prints counts only.

filter: keeps the rows of ROWS.jsonl (al1_rows.py rows form) whose item_id is in the chosen size. With --al1-rows,
every kept row of arms B1, B3_before and QS_before must equal (as a JSON object) the row of the same item and arm
in AL1's read-time rows file, else refused: the comparator rows are AL1's read-time rows, never later ones.
Exit 0 written, 2 refused.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

EXPECTED_SET_SHA256 = "587f5ba4addd6c63a921df73326de289a98458791f67dc94c8eadfaccbc9b63b"
SEED = 20261202
BASE_TABLES = 6
RL3_TABLES = 3
MICRO = ("micro_3", "micro_4")
ITEM_KEYS = {"article", "item_id", "source", "table"}
COMPARATOR_ARMS = ("B1", "B3_before", "QS_before")


class Refused(Exception):
    pass


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _table_no(table):
    part = str(table).split(":")[1]
    if not part.startswith("t") or not part[1:].isdigit():
        raise Refused("table id not in the article:tK form")
    return int(part[1:])


def build_order(s):
    tables = s.get("tables")
    items = s.get("items")
    if not isinstance(tables, list) or not isinstance(items, list):
        raise Refused("set lacks tables or items")
    pos = {t: i + 1 for i, t in enumerate(tables)}
    if len(pos) != len(tables):
        raise Refused("a table appears twice in the tables list")
    per_table = {}
    art_tables = {}
    for it in items:
        if not isinstance(it, dict) or set(it.keys()) != ITEM_KEYS:
            raise Refused("an item carries keys other than %s" % sorted(ITEM_KEYS))
        if it["source"] not in MICRO:
            continue
        if it["table"] not in pos:
            raise Refused("a micro item's table is not in the tables list")
        if str(it["table"]).split(":")[0] != it["article"]:
            raise Refused("a micro item's table is not in its article")
        per_table.setdefault(it["table"], []).append(it["item_id"])
        art_tables.setdefault(it["article"], set()).add(it["table"])
    articles = sorted(art_tables)
    random.Random(SEED).shuffle(articles)
    order = []
    for a in articles:
        ts = sorted(art_tables[a], key=_table_no)
        order.append({"article": a, "tables": [
            {"table": t, "bundle": "al1_%03d" % pos[t], "statements": len(per_table[t]),
             "item_ids": sorted(per_table[t])} for t in ts]})
    return order


def prefix(order, max_tables):
    out, n = [], 0
    for a in order:
        k = len(a["tables"])
        if n + k > max_tables:
            break
        out.append(a)
        n += k
    return out


def size_record(arts):
    return {"articles": [a["article"] for a in arts],
            "bundles": [t["bundle"] for a in arts for t in a["tables"]],
            "tables": sum(len(a["tables"]) for a in arts),
            "statements": sum(t["statements"] for a in arts for t in a["tables"]),
            "item_ids": [i for a in arts for t in a["tables"] for i in t["item_ids"]]}


def order_main(a):
    got = sha256_file(a.set)
    if got != a.expect_sha:
        raise Refused("set SHA-256 %s differs from the pinned %s" % (got, a.expect_sha))
    s = json.loads(Path(a.set).read_text(encoding="utf-8"))
    order = build_order(s)
    out = {"schema": "a3-order-v1", "set_sha256": got, "seed": SEED,
           "script_sha256": sha256_file(__file__),
           "rule": "micro_3 and micro_4 articles sorted as text, random.Random(20261202).shuffle, whole articles; "
                   "base = longest prefix with at most 6 tables; larger = all; rl3 = longest prefix with at most 3",
           "order": order,
           "sizes": {"base": size_record(prefix(order, BASE_TABLES)),
                     "larger": size_record(order),
                     "rl3": size_record(prefix(order, RL3_TABLES))}}
    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    for k in ("rl3", "base", "larger"):
        r = out["sizes"][k]
        print("%s: %d articles, %d tables, %d statements, bundles %s" % (
            k, len(r["articles"]), r["tables"], r["statements"], ",".join(r["bundles"])))
    return 0


def _rows(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def filter_main(a):
    o = json.loads(Path(a.order).read_text(encoding="utf-8"))
    keep = set(o["sizes"][a.size]["item_ids"])
    rows = [r for r in _rows(a.rows) if r.get("item_id") in keep]
    if a.al1_rows:
        ref = {(r.get("item_id"), r.get("arm")): r for r in _rows(a.al1_rows)}
        for r in rows:
            if r.get("arm") in COMPARATOR_ARMS and ref.get((r["item_id"], r["arm"])) != r:
                raise Refused("a comparator row differs from AL1's read-time row (arm %s)" % r["arm"])
    seen = {}
    for r in rows:
        seen.setdefault(r.get("arm"), set()).add(r["item_id"])
    for arm, ids in seen.items():
        if ids != keep:
            raise Refused("arm %s does not hold every chosen item" % arm)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n")
    print("kept %d rows over %d arms, %d items" % (len(rows), len(seen), len(keep)))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="a3_select.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("order")
    o.add_argument("--set", required=True)
    o.add_argument("--out", required=True)
    o.add_argument("--expect-sha", default=EXPECTED_SET_SHA256)
    f = sub.add_parser("filter")
    f.add_argument("--order", required=True)
    f.add_argument("--size", required=True, choices=("base", "larger", "rl3"))
    f.add_argument("--rows", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("--al1-rows")
    a = ap.parse_args(argv)
    try:
        return order_main(a) if a.cmd == "order" else filter_main(a)
    except (Refused, OSError, ValueError, KeyError) as exc:
        print("a3_select refused: %s" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
