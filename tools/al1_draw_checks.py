"""Fixture checks for tools/al1_draw.py (AL1 draw, D-1161). Synthetic data only; no real item is read.

    py -3.12 -X utf8 tools/al1_draw_checks.py

Each check runs its case with every guard on and must pass, then with its guard turned off and must fail, then
with the guard restored and must pass again. Prints one line per check and "all checks ran clean" at the end.
"""
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al1_draw as D  # noqa: E402


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def xml_article(tables):
    """tables: [[(statement id, text, type)], ...]; each table gets its own cells."""
    parts = ["<document>"]
    for k, stmts in enumerate(tables):
        parts.append('<table id="Table %d"><caption text="Caption %d"></caption>' % (k + 1, k))
        parts.append('<row row="0"><cell row-start="0" row-end="0" col-start="0" col-end="0" text="h%d"></cell>'
                     '<cell row-start="0" row-end="0" col-start="1" col-end="1" text="v"></cell></row>' % k)
        parts.append('<row row="1"><cell row-start="1" row-end="1" col-start="0" col-end="0" text="r%d"></cell>'
                     '<cell row-start="1" row-end="1" col-start="1" col-end="1" text="%d.5"></cell></row>' % (k, k))
        parts.append("<statements>")
        for sid, text, typ in stmts:
            parts.append('<statement id="%s" text="%s" type="%s"></statement>' % (sid, text, typ))
        parts.append("</statements></table>")
    parts.append("</document>")
    return "".join(parts)


def build(root, example_statement="Example claim one."):
    """A fixture: micro_3 article 30001 (2 tables), micro_4 article 30002 (1 table); grpo candidates 40001 (1 table),
    40002 (1 table), 40003 (3 tables); sft article 50001; big set article 60001. Returns the argv list."""
    xml = os.path.join(root, "xml")
    os.makedirs(xml)
    arts = {
        "30001": [[("1", "Micro statement a.", "entailed"), ("2", "Micro statement b.", "refuted")],
                  [("1", "Micro statement c.", "entailed")]],
        "30002": [[("1", "Micro statement d.", "refuted"), ("2", "Unknown one.", "unknown")]],
        "40001": [[("1", "Pool statement a.", "entailed")]],
        "40002": [[("1", "Pool statement d.", "entailed")]],
        "40003": [[("1", "Pool statement e.", "refuted")], [("1", "Pool statement b.", "refuted")],
                  [("1", "Pool statement c.", "entailed")]],
        "50001": [[("1", "Trained statement.", "entailed")]],
        "60001": [[("1", "Big set statement.", "entailed")]],
    }
    for art, tables in arts.items():
        with open(os.path.join(xml, art + ".xml"), "w", encoding="utf-8") as f:
            f.write(xml_article(tables))

    def ids_of(art):
        return ["%s:t%d:%s" % (art, k, s[0]) for k, t in enumerate(arts[art]) for s in t if s[2] != "unknown"]

    sets = {"rule": "fixture", "seed": 1, "sets": {"semtab": {
        "big": {"units": ["60001"], "items": ids_of("60001")},
        "micro_1": {"units": [], "items": []}, "micro_2": {"units": [], "items": []},
        "micro_3": {"units": ["30001"], "items": ids_of("30001")},
        "micro_4": {"units": ["30002"], "items": ids_of("30002")}},
        "scitab": {"big": {"units": [], "items": []}}}}
    paths = {}
    paths["sets"] = os.path.join(root, "sets.json")
    json.dump(sets, open(paths["sets"], "w", encoding="utf-8"))

    def rows(arts_):
        return "".join(json.dumps({"unit": "semtab:" + a, "item_id": sha("%s|%s" % (D.SEED_BUILDER, i))[:12]}) + "\n"
                       for a in arts_ for i in ids_of(a))
    for name, arts_ in (("grpo", ["40001", "40002", "40003"]), ("sft", ["50001"]), ("eval", [])):
        paths[name] = os.path.join(root, name + ".jsonl")
        open(paths[name], "w", encoding="utf-8").write(rows(arts_))
    for name in ("manifest", "contamination"):
        paths[name] = os.path.join(root, name + ".json")
        open(paths[name], "w", encoding="utf-8").write("{}")
    paths["excluded_hashes"] = os.path.join(root, "excluded_hashes.txt")
    open(paths["excluded_hashes"], "w", encoding="utf-8").write(sha("nothing") + "\n")
    paths["examples_batch"] = os.path.join(root, "batch.jsonl")
    open(paths["examples_batch"], "w", encoding="utf-8").write(json.dumps({"statement": example_statement}) + "\n")
    tables = os.path.join(root, "tables")
    os.makedirs(tables)
    open(os.path.join(tables, "t.md"), "w", encoding="utf-8").write("Caption x\n\n| a | b |\n|---|---|\n| zz | 99 |\n")
    units = os.path.join(root, "units.json")
    json.dump({"semtab_articles": []}, open(units, "w", encoding="utf-8"))
    argv = ["--xml-dir", xml, "--sets", paths["sets"], "--grpo", paths["grpo"], "--sft", paths["sft"],
            "--eval", paths["eval"], "--manifest", paths["manifest"], "--contamination", paths["contamination"],
            "--excluded-hashes", paths["excluded_hashes"], "--examples-batch", paths["examples_batch"],
            "--examples-tables", tables, "--example-units", units]
    for key in D.PINNED_FILES:
        p = os.path.join(root, key + ".json")
        open(p, "w", encoding="utf-8").write("{}")
        argv += ["--pinned-file", "%s=%s" % (key, p)]
    return argv, root


def run(argv, out, size):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = D.main(argv + ["--size", str(size), "--out", out])
    result = json.load(open(out, encoding="utf-8")) if code == 0 and os.path.exists(out) else None
    return code, result, buf.getvalue()


def fresh(tmp, tag, **kw):
    root = os.path.join(tmp, tag)
    os.makedirs(root)
    argv, _ = build(root, **kw)
    return argv, os.path.join(root, "AL1_SET.json")


@contextlib.contextmanager
def guards(**changes):
    old = dict(D.GUARDS)
    old_max = D.MAX_TABLES
    D.GUARDS.update({"pins": False})
    D.GUARDS.update({k: v for k, v in changes.items() if k in D.GUARDS})
    if "max_tables" in changes and isinstance(changes.get("max_value"), int):
        D.MAX_TABLES = changes["max_value"]
    try:
        yield
    finally:
        D.GUARDS.clear()
        D.GUARDS.update(old)
        D.MAX_TABLES = old_max


# ---------------------------------------------------------------- the cases (True means the expectation holds)

def case_pins(tmp, tag, neutral):
    argv, out = fresh(tmp, tag)
    old = dict(D.GUARDS)
    D.GUARDS["pins"] = not neutral
    try:
        code, _, _ = run(argv, out, 3)
    finally:
        D.GUARDS.clear()
        D.GUARDS.update(old)
    return code == 2


def case_sft_drop(tmp, tag, neutral):
    argv, out = fresh(tmp, tag)
    sets = json.load(open(argv[3], encoding="utf-8"))           # put micro_3's article into sft
    sft = argv[argv.index("--sft") + 1]
    ids = sets["sets"]["semtab"]["micro_3"]["items"]
    with open(sft, "a", encoding="utf-8") as f:
        f.write(json.dumps({"unit": "semtab:30001", "item_id": sha("%s|%s" % (D.SEED_BUILDER, ids[0]))[:12]}) + "\n")
    with guards(sft_drop=not neutral):
        code, res, _ = run(argv, out, 3)
    return code == 0 and res is not None and "30001" not in {i["article"] for i in res["items"]} \
        and res["record"]["micro_dropped_sft"] == ["30001"]


def case_disjoint(tmp, tag, neutral):
    argv, out = fresh(tmp, tag)
    sets = json.load(open(argv[3], encoding="utf-8"))
    sft = argv[argv.index("--sft") + 1]
    ids = sets["sets"]["semtab"]["micro_3"]["items"]
    with open(sft, "a", encoding="utf-8") as f:
        f.write(json.dumps({"unit": "semtab:30001", "item_id": sha("%s|%s" % (D.SEED_BUILDER, ids[0]))[:12]}) + "\n")
    with guards(sft_drop=False, disjoint=not neutral):           # the draw lets the article through; the net must stop it
        code, _, _ = run(argv, out, 3)
    return code == 3


def case_content(tmp, tag, neutral):
    argv, out = fresh(tmp, tag, example_statement="Pool statement d.")   # a grpo statement equals an example
    with guards(content=not neutral):
        code, _, _ = run(argv, out, 52)
    return code == 3


def case_max_tables(tmp, tag, neutral):
    argv, out = fresh(tmp, tag)
    with guards(max_tables=not neutral, max_value=4):
        code, res, _ = run(argv, out, 4)
    if code != 0 or res is None:
        return False
    skipped = [w["article"] for w in res["record"]["walk"] if not w["taken"] and w.get("why") == "above max tables"]
    return len(res["tables"]) <= 4 and "40003" in skipped


def case_order(tmp, tag, neutral):
    """The walk follows sorted-then-shuffled order with seed 20261202; two runs give byte-equal output."""
    argv, out = fresh(tmp, tag)
    argv2, out2 = fresh(tmp, tag + "b")
    seed = D.SEED_DRAW
    if neutral:
        D.SEED_DRAW = seed + 1
    try:
        with guards():
            c1, r1, _ = run(argv, out, 52)
        D.SEED_DRAW = seed
        with guards():
            c2, r2, _ = run(argv2, out2, 52)
    finally:
        D.SEED_DRAW = seed
    import random
    expect = sorted(["40001", "40002", "40003"])
    random.Random(seed).shuffle(expect)
    return c1 == c2 == 0 and [w["article"] for w in r1["record"]["walk"]] == expect \
        and r1["items"] == r2["items"]


def case_no_text(tmp, tag, neutral):
    argv, out = fresh(tmp, tag)
    with guards():
        code, res, printed = run(argv, out, 52)
    text = open(out, encoding="utf-8").read() + printed if code == 0 else ""
    if neutral:
        text += "Micro statement a."
    return code == 0 and not any(s in text for s in ("statement a.", "statement b.", "Pool statement", "Micro statement"))


CASES = [("pins refuse inputs that differ from the pinned digests", case_pins),
         ("a micro article found in sft is dropped and recorded", case_sft_drop),
         ("the disjointness net stops a set article that is in sft", case_disjoint),
         ("a set statement equal to an example statement stops the draw", case_content),
         ("an article that would pass the maximum table count is skipped", case_max_tables),
         ("the walk is sorted then shuffled with seed 20261202 and repeats byte for byte", case_order),
         ("no statement text is written or printed", case_no_text)]


def main():
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for n, (name, case) in enumerate(CASES, 1):
            on = case(tmp, "c%da" % n, False)
            off = case(tmp, "c%db" % n, True)
            back = case(tmp, "c%dc" % n, False)
            ok = on and not off and back
            bad += not ok
            print("%s %d %s (guard on %s, neutralised %s, restored %s)"
                  % ("PASS" if ok else "FAIL", n, name, on, off, back))
    print("all checks ran clean" if not bad else "%d checks FAILED" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
