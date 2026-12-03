#!/usr/bin/env python3
"""Fixture proofs of al1_idmap.py on invented ids (47 invented tables under 23 invented articles, 216 items; no real
set, staged file, read or key). Each proof passes, then fails with its guard neutralised, then passes restored.
The rows are made by the pinned al1_rows.py itself (from --code, the folder holding al1_rows.py and budgeted_score.py;
default benchmark/baselines of this checkout).

    py -3.12 -X utf8 al1_idmap_checks.py [--code DIR]
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import al1_idmap as M  # noqa: E402

TABLES, ARTICLES = 47, 23
FAILED, LINES = [], []


def hexid(kind, k):
    return hashlib.sha256(("%s%d" % (kind, k)).encode()).hexdigest()[:12]


def fixture(tmp, dup=False, short_table=False):
    """An invented staged folder and set file in AL1's layout: table t -> article "9%04d" % (t % 23)."""
    staged, items, tables, k = Path(tmp) / "staged", [], [], 0
    for t in range(TABLES):
        article = "9%04d" % (t % ARTICLES)
        table = "%s:t%d" % (article, t)
        tables.append(table)
        n = 5 if t < 28 else 4
        rows = []
        for s in range(n):
            items.append({"article": article, "item_id": "%s:%d" % (table, s), "source": "grpo", "table": table})
            rows.append({"benchmark": "scitab", "document_id": hexid("d", t), "item_id": hexid("i", k), "rule_id": "R-" + hexid("r", k)})
            k += 1
        if dup and t == 5:
            rows[1]["item_id"] = rows[0]["item_id"]
        if short_table and t == 7:
            rows = rows[:-1]
        folder = staged / ("al1_%03d" % (t + 1)) / "b1"
        folder.mkdir(parents=True)
        (folder / "items.json").write_text(json.dumps({"benchmark": "scitab", "items": rows}), encoding="utf-8")
    set_file = Path(tmp) / "set.json"
    set_file.write_text(json.dumps({"tables": tables, "items": items, "counts": {"statements": len(items), "tables": TABLES,
                                                                                    "articles": ARTICLES}}), encoding="utf-8")
    return staged, set_file


def reads(value, side):
    """Invented reader rows of one side over the map's hex ids, in al1_rows capture's form."""
    out = []
    for j, hx in enumerate(sorted(value["item_to_mapped"])):
        gold = "supports" if j % 2 else "refutes"
        for arm in ("B1", "B3_" + side, "QS_" + side):
            label = gold if (j + len(arm)) % 3 else ("not enough info" if arm == "B1" else "refutes")
            reason = "correct" if label == gold else ("outside_label_set" if label == "not enough info" else "wrong")
            out.append({"item_id": hx, "arm": arm, "reason": reason, "label": label, "gold": gold})
    return out


def rows_via_al1(al1_rows, items, before, after):
    with contextlib.redirect_stdout(io.StringIO()):
        rows, _counts = al1_rows.build_rows(items, before, after, None)
    return rows


def check(name, ok):
    LINES.append(("ok   " if ok else "FAIL ") + name)
    if not ok:
        FAILED.append(name)


def caught(call):
    try:
        call()
    except M.Refused as exc:
        return str(exc)
    return None


def proof_clusters_23(al1_rows):
    """The mapped ids give al1_rows' rows 23 article clusters in every arm; the clusters check passes them and
    refuses the unmapped (hex) rows, which al1_rows would cluster by item."""
    with tempfile.TemporaryDirectory() as tmp:
        staged, set_file = fixture(tmp)
        value = M.build(staged, set_file)
        items = sorted(value["item_to_mapped"].values())
        rows = rows_via_al1(al1_rows, items, M.apply(value, reads(value, "before")), M.apply(value, reads(value, "after")))
        bare = rows_via_al1(al1_rows, sorted(value["item_to_mapped"]), reads(value, "before"), reads(value, "after"))
    counts = M.cluster_counts(rows)
    try:
        M.check_clusters(rows, ARTICLES)
        mapped_ok = True
    except M.Refused:
        mapped_ok = False
    bare_refused = caught(lambda: M.check_clusters(bare, ARTICLES))
    return (len(rows) == 5 * 216 and set(counts.values()) == {ARTICLES} and len(counts) == 5 and mapped_ok
            and bare_refused is not None and "216" in bare_refused)


def proof_missing_refused():
    with tempfile.TemporaryDirectory() as tmp:
        staged, set_file = fixture(tmp)
        value = M.build(staged, set_file)
        rows = reads(value, "before")
        cut = dict(value, item_to_mapped=dict(list(value["item_to_mapped"].items())[1:]))
        why = caught(lambda: M.apply(cut, rows))
    return why is not None and "no mapping" in why


def proof_duplicate_refused():
    with tempfile.TemporaryDirectory() as tmp:
        staged, set_file = fixture(tmp, dup=True)
        why_build = caught(lambda: M.build(staged, set_file))
        mp = Path(tmp) / "map.json"
        mp.write_text(json.dumps({"schema": M.SCHEMA, "item_to_mapped": {"aaa": "1:x", "bbb": "1:x"}}), encoding="utf-8")
        why_load = caught(lambda: M.load_map(mp))
    return (why_build is not None and "appears twice" in why_build and why_load is not None and "two items map" in why_load)


def proof_table_count_refused():
    with tempfile.TemporaryDirectory() as tmp:
        staged, set_file = fixture(tmp, short_table=True)
        why = caught(lambda: M.build(staged, set_file))
    return why is not None and "its table has 5 statements" in why


def proof_rows_unchanged_but_id():
    with tempfile.TemporaryDirectory() as tmp:
        staged, set_file = fixture(tmp)
        value = M.build(staged, set_file)
    before = reads(value, "before")
    after = M.apply(value, before)
    m = value["item_to_mapped"]
    return (len(after) == len(before)
            and all({k: v for k, v in a.items() if k != "item_id"} == {k: v for k, v in b.items() if k != "item_id"}
                    and a["item_id"] == m[b["item_id"]] and set(a) == set(b) for a, b in zip(after, before)))


def broken_apply(map_value, rows):
    """A neutralised apply that touches a field other than the id."""
    return [dict(r, label="supports") for r in M._real_apply(map_value, rows)]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", default=str(HERE.parent / "benchmark" / "baselines"))
    a = ap.parse_args(argv)
    sys.path.insert(0, str(Path(a.code).resolve()))
    import al1_rows
    M._real_apply = M.apply
    cases = [
        ("the cluster count is 23 in every arm on an invented 23-article layout",
         lambda: proof_clusters_23(al1_rows),
         ("the mapping put no article in front (id unchanged)", lambda: patch.dict(M.__dict__, {"apply": lambda v, r: [dict(x) for x in r]}))),
        ("the clusters check refuses rows clustered by item",
         lambda: proof_clusters_23(al1_rows),
         ("clusters guard off", lambda: patch.dict(M.GUARDS, {"clusters": False}))),
        ("a missing mapping is refused", proof_missing_refused,
         ("complete guard off", lambda: patch.dict(M.GUARDS, {"complete": False}))),
        ("a duplicate mapping is refused (staged item twice, two items to one id)", proof_duplicate_refused,
         ("one_to_one guard off", lambda: patch.dict(M.GUARDS, {"one_to_one": False}))),
        ("a table whose item count is not its statement count is refused", proof_table_count_refused,
         ("table_counts guard off", lambda: patch.dict(M.GUARDS, {"table_counts": False}))),
        ("the reader's rows are unchanged apart from the id column", proof_rows_unchanged_but_id,
         ("apply also rewrites the label", lambda: patch.dict(M.__dict__, {"apply": broken_apply}))),
    ]
    for name, proof, (how, neutralise) in cases:
        check(name, proof())
        with neutralise():
            try:
                bad = proof()
            except Exception:
                bad = False
        check("neutralised (%s): the proof fails" % how, not bad)
        check("restored: the proof passes", proof())
    for line in LINES:
        print(line)
    print("%d of %d checks failed" % (len(FAILED), len(LINES)) if FAILED else "all %d checks ran clean" % len(LINES))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
