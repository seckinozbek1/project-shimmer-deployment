#!/usr/bin/env python3
"""Fixture checks of tools/cf312_order.py (the #312 pilot's nested seeded order). Invented ids only (fx-...), no real
item, key or reply; temporary files outside the repository; nothing launched.

    py -3.12 -X utf8 tools/cf312_order_checks.py

 1. four structures of 10 invented ids: sizes 1, 2, 3 give 4, 8, 12 ids, k per structure;
 2. nested: size 1 inside size 2 inside size 3, per structure, as prefixes of one order;
 3. the order is SHA-256 of "<seed>:<id>" ascending within each structure;
 4. deterministic and independent of the input row order;
 5. another seed gives another order (on this fixture);
 6. known answer: the fixture's size 2 ids digest at seed 20261202 is pinned;
 7. a structure with 1 item: sizes 2 and 3 give it its one item and print the shortfall, never filled;
 8. refusals: a duplicate id, an unknown structure, an extra key (ids only), a missing key, an id with whitespace,
    an empty list, a negative or non-integer seed;
 9. the command line: order writes the file, stdout carries no id, a wrong --expect-input-sha256 and a wrong
    --expect-count refuse with exit 3 and write nothing;
Neutralised (must fail, then restored and passing): the order key replaced by the plain id sort (check 3 and 6).
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import random
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("cf312_order", ROOT / "tools" / "cf312_order.py")
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

KNOWN = co.structures()
# Pinned from the first run on this fixture (seed 20261202, size 2); a change of rule or fixture must change it.
KNOWN_SIZE2_DIGEST = "d31afbc1b69e578f8a3215ed515b1e2513e3974a058e2099afe05a3e827b347f"


def fixture(per=10):
    return [{"item_id": "fx-%s-%02d" % (s.replace("_", "-"), n), "structure": s} for s in KNOWN for n in range(per)]


def refused(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def run_checks():
    results = []

    def check(name, ok):
        results.append((name, bool(ok)))

    rows = fixture()
    out = co.nested_order(rows, co.SEED, KNOWN)
    check("1 sizes 4, 8, 12", [out["sizes"][str(k)]["count"] for k in (1, 2, 3)] == [4, 8, 12]
          and all(len(v) == k for k in (1, 2, 3) for v in out["sizes"][str(k)]["per_structure"].values()))
    nested = all(out["sizes"]["1"]["per_structure"][s] == out["sizes"]["2"]["per_structure"][s][:1]
                 and out["sizes"]["2"]["per_structure"][s] == out["sizes"]["3"]["per_structure"][s][:2]
                 and out["sizes"]["3"]["per_structure"][s] == out["by_structure"][s][:3] for s in KNOWN)
    check("2 nested prefixes", nested)
    by_hash = all(out["by_structure"][s] == sorted(
        [r["item_id"] for r in rows if r["structure"] == s],
        key=lambda i: hashlib.sha256(("20261202:" + i).encode("utf-8")).hexdigest()) for s in KNOWN)
    check("3 SHA-256 of seed:id ascending", by_hash)
    shuffled = list(rows)
    random.Random(7).shuffle(shuffled)
    check("4 deterministic, input order free", co.nested_order(shuffled, co.SEED, KNOWN) == out
          and co.nested_order(rows, co.SEED, KNOWN) == out)
    other = co.nested_order(rows, co.SEED + 1, KNOWN)
    check("5 another seed, another order", other["by_structure"] != out["by_structure"])
    check("6 known answer", out["sizes"]["2"]["ids_sha256"] == KNOWN_SIZE2_DIGEST)
    short = [r for r in rows if r["structure"] != KNOWN[0]] + [{"item_id": "fx-lone", "structure": KNOWN[0]}]
    s_out = co.nested_order(short, co.SEED, KNOWN)
    check("7 shortfall printed, never filled", s_out["sizes"]["3"]["per_structure"][KNOWN[0]] == ["fx-lone"]
          and s_out["sizes"]["3"]["shortfall"] == {KNOWN[0]: 2} and s_out["sizes"]["2"]["shortfall"] == {KNOWN[0]: 1}
          and s_out["sizes"]["1"]["shortfall"] == {} and s_out["sizes"]["3"]["count"] == 10)
    bad = [
        rows + [dict(rows[0])],
        rows[:-1] + [{"item_id": "fx-x", "structure": "four_sides"}],
        rows[:-1] + [{"item_id": "fx-x", "structure": KNOWN[0], "text": "anything"}],
        rows[:-1] + [{"item_id": "fx-x"}],
        rows[:-1] + [{"item_id": "fx x", "structure": KNOWN[0]}],
        [],
    ]
    check("8 refusals", all(refused(lambda b=b: co.nested_order(b, co.SEED, KNOWN)) for b in bad)
          and refused(lambda: co.nested_order(rows, -1, KNOWN)) and refused(lambda: co.nested_order(rows, "1", KNOWN)))
    with tempfile.TemporaryDirectory() as tmp:
        ids = Path(tmp) / "ids.json"
        ids.write_text(json.dumps(rows), encoding="utf-8", newline="\n")
        dest = Path(tmp) / "order.json"
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = co.main(["order", "--ids", str(ids), "--out", str(dest), "--expect-count", "40",
                            "--expect-input-sha256", hashlib.sha256(ids.read_bytes()).hexdigest()])
        printed = buf.getvalue()
        wrote = dest.exists() and json.loads(dest.read_text(encoding="utf-8"))["sizes"]["2"]["ids_sha256"] == KNOWN_SIZE2_DIGEST
        no_id = not any(r["item_id"] in printed for r in rows)
        dest2 = Path(tmp) / "order2.json"
        with redirect_stdout(io.StringIO()):
            c2 = co.main(["order", "--ids", str(ids), "--out", str(dest2), "--expect-input-sha256", "0" * 64])
            c3 = co.main(["order", "--ids", str(ids), "--out", str(dest2), "--expect-count", "39"])
        check("9 command line", code == 0 and wrote and no_id and c2 == 3 and c3 == 3 and not dest2.exists())
    return results


def main():
    results = run_checks()
    for name, ok in results:
        print("%s %s" % ("PASS" if ok else "FAIL", name))
    passed = all(ok for _, ok in results)
    # Neutralisation: the order key replaced by the plain id; checks 3 and 6 must fail, then restored.
    real = co.order_key
    co.order_key = lambda seed, item_id: item_id
    try:
        neut = dict(run_checks())
    finally:
        co.order_key = real
    neutral_ok = not neut["3 SHA-256 of seed:id ascending"] and not neut["6 known answer"]
    restored = all(ok for _, ok in run_checks())
    print("%s neutralised order key fails checks 3 and 6; restored %s" % ("PASS" if neutral_ok else "FAIL",
                                                                          "PASS" if restored else "FAIL"))
    ok = passed and neutral_ok and restored
    print("%d of %d checks, neutralisation %s: %s" % (sum(o for _, o in results), len(results),
                                                    "ok" if neutral_ok and restored else "not ok", "PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
