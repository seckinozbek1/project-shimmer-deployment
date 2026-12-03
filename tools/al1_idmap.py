#!/usr/bin/env python3
"""AL1 scoring, the id step before the rows (lead decision D-1209; REQ-AL1-SCORE-20261202 revision 3).

The reader (system_read.py, through al1_rows.py capture) carries the staged opaque ids (12 hex characters), so the
"article" al1_rows.py takes from an item id (the part before the first ":") would be the whole id: 216 clusters, not
the 23 articles the pre-registration (section 5) clusters by. al1_rows.py (b94e0a8e) and every reader file stay
unchanged; this script gives each item id its article in front instead:

    item id  ->  "<article>:<item id>"      (form "article:...", as the pre-registration's SEM-TAB ids)

The article of an item comes from its staged bundle: bundle al1_NNN is the NNN-th table of AL1_SET_R2.json's `tables`
list (the draw request's staging step), and the table id's part before ":" is its article. The staged b1/items.json
files hold only opaque ids, so no statement-level source id is read or made; only the article is put in front.

    py -3.12 -X utf8 al1_idmap.py build --staged STAGED_DIR --set AL1_SET_R2.json --out IDMAP.json
                                        [--article-map-out ARTICLE_MAP.json]
    py -3.12 -X utf8 al1_idmap.py items --map IDMAP.json --out ITEMS_AL1.json
    py -3.12 -X utf8 al1_idmap.py apply --map IDMAP.json --reads-in READS.jsonl --reads-out READS_MAPPED.jsonl
    py -3.12 -X utf8 al1_idmap.py clusters --rows ROWS_AL1.jsonl --expect 23

build: refused unless the staged bundles are exactly al1_001..al1_NNN for the N tables of the set file, each bundle's
items lie in one document, no item or document id appears twice, each table's item count equals its statement count
in the set file, the totals are the set file's (statements, tables) and the articles number counts.articles.
apply: every read row's item_id must be in the map (a missing mapping is refused); only item_id changes, every other
field is copied as it is. clusters: the articles of the rows file (its "article" field, al1_rows.py's own), per arm,
must number --expect in every arm, else exit 2 (no score). Prints counts and digests only, never an id.
Exit 0 written or checked; 2 refused.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

SCHEMA = "al1-idmap-v1"
GUARDS = {"complete": True, "one_to_one": True, "table_counts": True, "clusters": True}


class Refused(Exception):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def article_of(item_id):
    """As al1_rows.py article_of: the part before the first ":"."""
    return str(item_id).split(":", 1)[0]


def write_once(path, text):
    path = Path(path)
    if path.exists():
        raise Refused("%s exists: it is written once" % path.name)
    with open(path, "x", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def build(staged, set_file):
    staged, value = Path(staged), json.loads(Path(set_file).read_text(encoding="utf-8"))
    tables = value.get("tables")
    if not isinstance(tables, list) or not tables:
        raise Refused("the set file lists no tables")
    per_table = {}
    for it in value.get("items") or []:
        per_table[it["table"]] = per_table.get(it["table"], 0) + 1
    bundles = sorted(p.name for p in staged.iterdir() if p.is_dir() and p.name.startswith("al1_"))
    want = ["al1_%03d" % (k + 1) for k in range(len(tables))]
    if bundles != want:
        raise Refused("the staged bundles are %d, not al1_001..al1_%03d for the %d tables" % (len(bundles), len(tables), len(tables)))
    item_map, doc_map = {}, {}
    for k, table in enumerate(tables):
        article = article_of(table)
        rows = json.loads((staged / want[k] / "b1" / "items.json").read_text(encoding="utf-8"))["items"]
        docs = {r["document_id"] for r in rows}
        if len(docs) != 1:
            raise Refused("bundle %s holds %d documents, not one" % (want[k], len(docs)))
        doc = docs.pop()
        if GUARDS["one_to_one"] and doc in doc_map:
            raise Refused("a document id appears in two bundles")
        doc_map[doc] = article
        if GUARDS["table_counts"] and len(rows) != per_table.get(table, 0):
            raise Refused("bundle %s holds %d items, its table has %d statements in the set file" % (
                want[k], len(rows), per_table.get(table, 0)))
        for r in rows:
            if GUARDS["one_to_one"] and r["item_id"] in item_map:
                raise Refused("an item id appears twice in the staged bundles")
            item_map[r["item_id"]] = "%s:%s" % (article, r["item_id"])
    counts = value.get("counts") or {}
    articles = len(set(doc_map.values()))
    if (len(item_map), len(doc_map), articles) != (counts.get("statements"), counts.get("tables"), counts.get("articles")):
        raise Refused("the map holds %d items, %d tables, %d articles; the set file counts %s, %s, %s" % (
            len(item_map), len(doc_map), articles, counts.get("statements"), counts.get("tables"), counts.get("articles")))
    return {"schema": SCHEMA, "set_sha256": sha(set_file), "item_to_mapped": item_map,
            "document_to_article": doc_map, "counts": {"items": len(item_map), "documents": len(doc_map), "articles": articles}}


def load_map(path):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if value.get("schema") != SCHEMA or not isinstance(value.get("item_to_mapped"), dict):
        raise Refused("the map file is not %s" % SCHEMA)
    m = value["item_to_mapped"]
    if GUARDS["one_to_one"] and len(set(m.values())) != len(m):
        raise Refused("two items map to one id")
    return value


def apply(map_value, rows):
    m, out = map_value["item_to_mapped"], []
    for r in rows:
        if r.get("item_id") not in m:
            if GUARDS["complete"]:
                raise Refused("a read row's item has no mapping")
            out.append(dict(r))
            continue
        out.append(dict(r, item_id=m[r["item_id"]]))
    return out


def read_jsonl(path):
    rows = []
    for k, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except ValueError:
                raise Refused("line %d of %s is not JSON" % (k, Path(path).name))
    return rows


def jsonl(rows):
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)


def cluster_counts(rows):
    by = {}
    for r in rows:
        by.setdefault(r.get("arm"), set()).add(r.get("article") or article_of(r["item_id"]))
    return {a: len(s) for a, s in by.items()}


def check_clusters(rows, expect):
    got = cluster_counts(rows)
    if not got:
        raise Refused("the rows file holds no rows")
    if GUARDS["clusters"] and any(n != expect for n in got.values()):
        raise Refused("clusters per arm %s, not %d in every arm: no score" % (
            ", ".join("%s %d" % kv for kv in sorted(got.items())), expect))
    return got


def main(argv=None):
    ap = argparse.ArgumentParser(prog="al1_idmap.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--staged", required=True)
    b.add_argument("--set", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--article-map-out")
    i = sub.add_parser("items")
    i.add_argument("--map", required=True)
    i.add_argument("--out", required=True)
    p = sub.add_parser("apply")
    p.add_argument("--map", required=True)
    p.add_argument("--reads-in", required=True)
    p.add_argument("--reads-out", required=True)
    c = sub.add_parser("clusters")
    c.add_argument("--rows", required=True)
    c.add_argument("--expect", type=int, required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "build":
            value = build(a.staged, a.set)
            write_once(a.out, json.dumps(value, indent=1, sort_keys=True) + "\n")
            n = value["counts"]
            print("map: %d items, %d documents, %d articles; written sha256 %s" % (n["items"], n["documents"], n["articles"], sha(a.out)))
            if a.article_map_out:
                write_once(a.article_map_out, json.dumps({"document_to_article": value["document_to_article"]}, indent=1, sort_keys=True) + "\n")
                print("article map: %d tables under %d articles; written sha256 %s" % (n["documents"], n["articles"], sha(a.article_map_out)))
        elif a.cmd == "items":
            value = load_map(a.map)
            ids = sorted(value["item_to_mapped"].values())
            write_once(a.out, json.dumps(ids, indent=1) + "\n")
            print("items: %d ids in %d articles; written sha256 %s" % (len(ids), len({article_of(x) for x in ids}), sha(a.out)))
        elif a.cmd == "apply":
            rows = apply(load_map(a.map), read_jsonl(a.reads_in))
            write_once(a.reads_out, jsonl(rows))
            print("reads: %d rows mapped, %d articles; written sha256 %s" % (
                len(rows), len({article_of(r["item_id"]) for r in rows}), sha(a.reads_out)))
        else:
            got = check_clusters(read_jsonl(a.rows), a.expect)
            print("clusters per arm: %s (expected %d in every arm)" % (", ".join("%s %d" % kv for kv in sorted(got.items())), a.expect))
    except (Refused, OSError, ValueError, KeyError) as exc:
        print("al1_idmap refused: %s" % exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
