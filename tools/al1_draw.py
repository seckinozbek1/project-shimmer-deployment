"""Active-learning round 1 (D-1161): the test-set draw, run by role B by SHA-256 (pre-registration
docs/loop/stages/ACTIVE_LEARNING_ROUND1_PREREG_20261202.md section 3). Standard library only, no model, no network.

    py -3.12 -X utf8 tools/al1_draw.py --xml-dir DIR --sets sets.json --grpo grpo.jsonl --sft sft.jsonl
        --eval eval.jsonl --manifest manifest.json --contamination contamination.json
        --excluded-hashes excluded_hashes.txt --examples-batch BATCH_NP.jsonl --examples-tables DIR
        --example-units AL1_EXAMPLE_UNITS.json --pinned-file NAME=PATH [...] --size 47 --out AL1_SET.json

Every input is checked against PINS before anything is read for the draw (any mismatch: exit 2, nothing written).
The --pinned-file entries are the excluded sets that carry only hashed ids (np_sem, np_st, np_cd, the beta sets,
the gate freeze, adapter step 1's staged index): their digests are confirmed here and their texts are covered by the
content check through excluded_hashes.txt, which the adapter data builder (f6fb92ed) wrote from the same sets.

The rule, fixed in the pre-registration:
  1. Start set: every item of the NEWPOOLS sets micro_3 and micro_4 (sets.json, items "article:tK:statement"),
     minus any article found in sft.jsonl or eval.jsonl (dropped, counted). An article found in grpo.jsonl stays,
     counted.
  2. Candidates: the SEM-TAB articles (units "semtab:<article>") of grpo.jsonl, minus every article of sets.json
     (any pool, any set), of sft.jsonl, of eval.jsonl and of --example-units. Their items are the XML statements of
     the article whose builder item id (sha256(SEED|article:tK:statement)[:12]) is a grpo row, two classes only.
  3. Order: candidates sorted by article id as text, then random.Random(SEED_DRAW).shuffle. Walk the order: an
     article is added whole when the table count after adding it is at most MAX_TABLES, else skipped (recorded);
     stop as soon as the table count is at least --size.
  4. Disjointness: no item id, table or article of the set in the excluded lists of steps 1 and 2. Content check:
     the normalised text of every statement and table of the set (the builder's norm and table rendering) against
     excluded_hashes.txt, and every statement and table cell fingerprint against the 22 examples. Any match: exit 3,
     nothing written.
Output: item, table and article ids with their source, the walk record and counts (per source, per class). No
statement text and no label is written or printed; counts per class are totals only.
Exit 0 written, 2 an input refused, 3 a disjointness or content match (STOP).
"""
import argparse
import hashlib
import json
import os
import random
import re
import sys
import xml.etree.ElementTree as ET

SEED_BUILDER = "adapter-lora-20261201"     # tools/adapter_lora/build_dev_data.py SEED (item ids of the pool rows)
SEED_DRAW = 20261202
MAX_TABLES = 52
TWO_CLASS = {"entailed", "refuted"}

PINS = {
    "sets": "41ecec177b93991ac8c697ca8fda6f3fd1321341f5c2d880b1696481eca3813d",
    "grpo": "47a7c33c58b3f0f2176cee0caf849e035c0cd42bd0eec8fc6fa0989587626e9d",
    "sft": "c17480fcf13a60a9d1ff681b8a7592d263f18c17bb03f45e981df1e17b452d07",
    "eval": "ad3113cbc144aaa92c6899fc94e701624ff137875fc0eede4667e2f92a96e68d",
    "manifest": "8016d708570b3f210776e2751ec4f5c43a20c12073c724536f8b1e5c9117f3eb",
    "contamination": "eeb8737b7e7064e6421e2ad3f3717edd16f0fbd114809c498a4cc0d0a9bd0d76",
    "excluded_hashes": "06cb3e39715e3a180c38c65e214ccd533e7dd2c04233b9cc467819d66e06547b",
    "examples_batch": "fa04184217fa2baf92960ad0e7f2cfb0d57ca67992700db1b22914390584d8ba",
    "examples_tables": "793bedda8f0edc60e03f651baf66f7b5931a7088075ce3fe3d59357f2a35063d",   # folder digest
    "xml_dir": "329409974a7d5058280ac986b8b0a94a1ac9d81458c5ea4b11b78a876ac3bb08",           # folder digest, 424 .xml
}
PINNED_FILES = {
    "np_sem_set": "3406902a35be8f57e98972c0a3cbc6d003f1532c109d2223eed5e237248a1445",
    "np_st_set": "400b3d87049355ffef2ff229fea3a8830e803dc971405811e40d984b41f39281",
    "np_cd_set": "0660c3b7e2e1d2fefa1d194088ce0eece705995e7934958e8423d445eb520b35",
    "beta_semtab_b30_set": "6e9c780b9b2a8b4befc8e5504165c8a8d3184f413a7c88a37236efdf8c6bd550",
    "beta_scitab_val2c_set": "d6599eba3fb8803df5778e7fc448e375019b0b8cb6b881af17b8ede814da9c61",
    "beta_contradoc_val34_set": "27ddebf2d5473af5d48319a94a13ea0279f038586c46f602f142a55251865a05",
    "freeze_claim_set": "b0a942ad5dd3ba9a544beb4296056d030b73a8e8a18dd0e98e39ecee66d2357e",
    "freeze_quick_set": "0127b0809d762fcd4d33602e54cb4ef39a9e727442fcccbdf541104e3283a1f1",
    "adapter_step1_index": "f82a6ed64004fae00ccd0acdc14b4087a31f4eeb916202bb7789c205c90602c1",
}

# Guards, each one a switch the fixture checks turn off to prove the check fails without it.
GUARDS = {"pins": True, "disjoint": True, "content": True, "sft_drop": True, "max_tables": True}


class Refused(Exception):
    def __init__(self, message, code=2):
        super().__init__(message)
        self.code = code


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_text(s):
    return sha_bytes(s.encode("utf-8"))


def file_sha(path):
    with open(path, "rb") as f:
        return sha_bytes(f.read())


def folder_digest(path, suffix=""):
    """SHA-256 over 'name<TAB>sha256<LF>' of the folder's files (sorted by name, only names ending in suffix)."""
    names = sorted(n for n in os.listdir(path) if n.endswith(suffix) and os.path.isfile(os.path.join(path, n)))
    return sha_text("".join("%s\t%s\n" % (n, file_sha(os.path.join(path, n))) for n in names)), len(names)


def norm(t):                                   # the builder's norm
    return " ".join(t.lower().split())


def md_table(header_rows, body_rows):          # the builder's table rendering, byte for byte
    rows = header_rows + body_rows
    width = max((len(r) for r in rows), default=0)
    out = []
    for i, r in enumerate(rows):
        cells = [" ".join(str(c).split()).replace("|", "/") for c in r] + [""] * (width - len(r))
        out.append("| " + " | ".join(cells) + " |")
        if i == len(header_rows) - 1 or (not header_rows and i == 0):
            out.append("|" + "---|" * width)
    return "\n".join(out)


def cell_fingerprint(cells):
    """Renderer-free table fingerprint: the sorted normalised non-empty cell texts."""
    return sha_text("\n".join(sorted(norm(c) for c in cells if norm(c))))


def xml_tables(path):
    """[(index, caption, rows, [(statement id, text, type)])] as the builder reads an article."""
    root = ET.parse(path).getroot()
    out = []
    for ti, tb in enumerate(root.iter("table")):
        cap = tb.find("caption")
        caption = " ".join((cap.get("text") if cap is not None else "").split())
        grid = {}
        for row in tb.iter("row"):
            for c in row.iter("cell"):
                rs, re_, cs, ce = (int(c.get(k)) for k in ("row-start", "row-end", "col-start", "col-end"))
                for r in range(rs, re_ + 1):
                    for col in range(cs, ce + 1):
                        grid.setdefault((r, col), c.get("text") or "")
        if not grid:
            continue
        nr = max(r for r, _ in grid) + 1
        nc = max(c for _, c in grid) + 1
        rows = [[grid.get((r, c), "") for c in range(nc)] for r in range(nr)]
        stmts = [(st.get("id"), st.get("text") or "", (st.get("type") or "").strip().lower()) for st in tb.iter("statement")]
        out.append((ti, caption, rows, stmts))
    return out


def read_jsonl_units(path):
    units, ids = set(), set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                units.add(r["unit"])
                ids.add(r["item_id"])
    return units, ids


def semtab_articles(units):
    return {u.split(":", 1)[1] for u in units if u.startswith("semtab:")}


def example_material(batch_path, tables_dir):
    stmts, tables = set(), set()
    with open(batch_path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                stmts.add(sha_text(norm(r["statement"])))
    for name in sorted(os.listdir(tables_dir)):
        text = open(os.path.join(tables_dir, name), encoding="utf-8").read()
        cells = []
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("|") and not re.fullmatch(r"\|[\s:|-]*\|?", line):
                cells += [c.strip() for c in line.strip("|").split("|")]
        tables.add(cell_fingerprint(cells))
    return stmts, tables


def check_pins(args):
    if not GUARDS["pins"]:
        return {}
    got = {}
    for key, path in (("sets", args.sets), ("grpo", args.grpo), ("sft", args.sft), ("eval", args.eval),
                      ("manifest", args.manifest), ("contamination", args.contamination),
                      ("excluded_hashes", args.excluded_hashes), ("examples_batch", args.examples_batch)):
        got[key] = file_sha(path)
    got["examples_tables"] = folder_digest(args.examples_tables)[0]
    got["xml_dir"] = folder_digest(args.xml_dir, ".xml")[0]
    pinned = dict(PINS)
    given = dict(p.split("=", 1) for p in (args.pinned_file or []))
    if sorted(given) != sorted(PINNED_FILES):
        raise Refused("pinned files given %s, declared %s" % (sorted(given), sorted(PINNED_FILES)))
    for key, path in given.items():
        got[key] = file_sha(path)
        pinned[key] = PINNED_FILES[key]
    bad = sorted(k for k in pinned if got.get(k) != pinned[k])
    if bad:
        raise Refused("SHA-256 differs from the pin: " + ", ".join(bad))
    return got


def draw(args):
    sets = json.load(open(args.sets, encoding="utf-8"))["sets"]
    sem = sets["semtab"]
    every_set_article = set()
    for by_set in sets.values():
        for s in by_set.values():
            every_set_article |= {str(u) for u in s.get("units", [])}
    grpo_units, grpo_ids = read_jsonl_units(args.grpo)
    sft_art = semtab_articles(read_jsonl_units(args.sft)[0])
    eval_art = semtab_articles(read_jsonl_units(args.eval)[0])
    example_art = set(json.load(open(args.example_units, encoding="utf-8")).get("semtab_articles", []))
    record = {"micro_dropped_sft": [], "micro_dropped_eval": [], "micro_in_grpo": [], "walk": []}

    # 1. micro_3 and micro_4
    items = []
    for name in ("micro_3", "micro_4"):
        for art in sorted(str(u) for u in sem[name]["units"]):
            if GUARDS["sft_drop"] and art in sft_art:
                record["micro_dropped_sft"].append(art)
                continue
            if art in eval_art:
                record["micro_dropped_eval"].append(art)
                continue
            if art in semtab_articles(grpo_units):
                record["micro_in_grpo"].append(art)
        keep = {a for a in (str(u) for u in sem[name]["units"])
                if not (GUARDS["sft_drop"] and a in sft_art) and a not in eval_art}
        for iid in sem[name]["items"]:
            art = iid.split(":", 1)[0]
            if art in keep:
                items.append({"item_id": iid, "table": iid.rsplit(":", 1)[0], "article": art, "source": name})

    # 2. candidates from grpo
    excluded = every_set_article | sft_art | eval_art | example_art
    candidates = sorted(semtab_articles(grpo_units) - excluded)
    rng = random.Random(SEED_DRAW)
    rng.shuffle(candidates)
    tables = {it["table"] for it in items}
    for art in candidates:
        if len(tables) >= args.size:
            break
        path = os.path.join(args.xml_dir, art + ".xml")
        new = []
        for ti, _cap, _rows, stmts in xml_tables(path):
            for sid, _text, typ in stmts:
                full = "%s:t%d:%s" % (art, ti, sid)
                if typ in TWO_CLASS and sha_text("%s|%s" % (SEED_BUILDER, full))[:12] in grpo_ids:
                    new.append({"item_id": full, "table": "%s:t%d" % (art, ti), "article": art, "source": "grpo"})
        n_new = len({it["table"] for it in new})
        if not new:
            record["walk"].append({"article": art, "tables": 0, "taken": False, "why": "no grpo statement"})
            continue
        if GUARDS["max_tables"] and len(tables) + n_new > MAX_TABLES:
            record["walk"].append({"article": art, "tables": n_new, "taken": False, "why": "above max tables"})
            continue
        items += new
        tables |= {it["table"] for it in new}
        record["walk"].append({"article": art, "tables": n_new, "taken": True})
    return items, sorted(tables), excluded, record


def disjoint_problems(args, items, excluded):
    """Counts of overlaps (empty list when disjoint): grpo articles against every excluded article; every set
    article against sft, eval and the examples' articles; every set item's builder id against sft and eval rows."""
    sft_units, sft_ids = read_jsonl_units(args.sft)
    eval_units, eval_ids = read_jsonl_units(args.eval)
    example_art = set(json.load(open(args.example_units, encoding="utf-8")).get("semtab_articles", []))
    arts = {it["article"] for it in items}
    grpo_arts = {it["article"] for it in items if it["source"] == "grpo"}
    builder_ids = {sha_text("%s|%s" % (SEED_BUILDER, it["item_id"]))[:12] for it in items}
    out = []
    for name, n in (("grpo articles in an excluded list", len(grpo_arts & excluded)),
                    ("set articles in sft, eval or the examples",
                     len(arts & (semtab_articles(sft_units) | semtab_articles(eval_units) | example_art))),
                    ("set items in sft or eval rows", len(builder_ids & (sft_ids | eval_ids))),
                    ("items listed twice", len(items) - len({it["item_id"] for it in items}))):
        if n:
            out.append("%s %d" % (name, n))
    return out


def content_check(args, items):
    if not GUARDS["content"]:
        return {"statements": 0, "tables": 0}
    excluded = set(open(args.excluded_hashes, encoding="utf-8").read().split())
    ex_stmt, ex_table = example_material(args.examples_batch, args.examples_tables)
    by_article = {}
    for it in items:
        by_article.setdefault(it["article"], set()).add(it["item_id"])
    hits = {"statements": 0, "tables": 0}
    for art, ids in sorted(by_article.items()):
        for ti, cap, rows, stmts in xml_tables(os.path.join(args.xml_dir, art + ".xml")):
            wanted = [s for s in stmts if "%s:t%d:%s" % (art, ti, s[0]) in ids]
            if not wanted:
                continue
            table_md = md_table(rows[:1], rows[1:])
            if (sha_text(norm(cap + "\n" + table_md)) in excluded or sha_text(norm(table_md)) in excluded
                    or cell_fingerprint([c for r in rows for c in r]) in ex_table):
                hits["tables"] += 1
            for _sid, text, _typ in wanted:
                h = sha_text(norm(text))
                if h in excluded or h in ex_stmt:
                    hits["statements"] += 1
    return hits


def main(argv=None):
    ap = argparse.ArgumentParser()
    for a in ("--xml-dir", "--sets", "--grpo", "--sft", "--eval", "--manifest", "--contamination", "--excluded-hashes",
              "--examples-batch", "--examples-tables", "--example-units", "--out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--pinned-file", action="append")
    ap.add_argument("--size", type=int, required=True)
    args = ap.parse_args(argv)
    try:
        if os.path.exists(args.out):
            raise Refused("the output exists already; a draw is never overwritten")
        if not 1 <= args.size <= MAX_TABLES:
            raise Refused("size must be 1 to %d" % MAX_TABLES)
        digests = check_pins(args)
        items, tables, excluded, record = draw(args)
        overlap = disjoint_problems(args, items, excluded)
        if GUARDS["disjoint"] and overlap:
            raise Refused("disjointness: " + "; ".join(overlap), 3)
        hits = content_check(args, items)
        if hits["statements"] or hits["tables"]:
            raise Refused("content match: %d statements, %d tables" % (hits["statements"], hits["tables"]), 3)
    except Refused as exc:
        print("REFUSED (exit %d): %s" % (exc.code, exc))
        return exc.code
    classes = {}
    by_source = {}
    for art in sorted({it["article"] for it in items}):
        ids = {it["item_id"] for it in items if it["article"] == art}
        for ti, _cap, _rows, stmts in xml_tables(os.path.join(args.xml_dir, art + ".xml")):
            for sid, _t, typ in stmts:
                if "%s:t%d:%s" % (art, ti, sid) in ids:
                    classes[typ] = classes.get(typ, 0) + 1
    for it in items:
        s = by_source.setdefault(it["source"], {"statements": 0, "tables": set(), "articles": set()})
        s["statements"] += 1
        s["tables"].add(it["table"])
        s["articles"].add(it["article"])
    counts = {"tables": len(tables), "statements": len(items), "articles": len({it["article"] for it in items}),
              "by_class": dict(sorted(classes.items())),
              "by_source": {k: {"statements": v["statements"], "tables": len(v["tables"]), "articles": len(v["articles"])}
                            for k, v in sorted(by_source.items())}}
    out = {"schema": "al1-set-v1", "seed_draw": SEED_DRAW, "size": args.size, "max_tables": MAX_TABLES,
           "script_sha256": file_sha(os.path.abspath(__file__)), "inputs": digests, "record": record,
           "items": sorted(items, key=lambda r: r["item_id"]), "tables": tables, "counts": counts,
           "content_check": {"statements_matched": 0, "tables_matched": 0}}
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(counts, sort_keys=True))
    print("dropped micro articles: sft %d, eval %d; micro articles in grpo %d; walk %d articles, taken %d"
          % (len(record["micro_dropped_sft"]), len(record["micro_dropped_eval"]), len(record["micro_in_grpo"]),
             len(record["walk"]), sum(1 for w in record["walk"] if w["taken"])))
    print("written %s sha256 %s" % (args.out, file_sha(args.out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
