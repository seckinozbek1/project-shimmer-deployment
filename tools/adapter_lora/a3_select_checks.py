#!/usr/bin/env python3
"""Fixture checks for tools/adapter_lora/a3_select.py (no real set, no label). Last line "all checks ran clean".

1. nested: rl3 is a prefix of base, base of larger, whole articles only, base at most 6 tables.
2. deterministic: two runs give the same order; the order equals the documented rule recomputed here.
3. label guard: an item with an extra key (for example "gold") is refused.
4. pin guard: a set whose SHA-256 differs from --expect-sha is refused.
5. comparator guard: filter with --al1-rows refuses a changed B1 row and keeps an equal one.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a3_select as A  # noqa: E402

ARTS = {"30001": 2, "30002": 3, "30003": 1, "30004": 3, "30005": 1, "30006": 2}


def fixture(extra=False):
    tables, items = ["39999:t0"], [{"article": "39999", "item_id": "39999:t0:0", "source": "grpo", "table": "39999:t0"}]
    for i, (art, k) in enumerate(sorted(ARTS.items())):
        for t in range(k):
            tid = "%s:t%d" % (art, t)
            tables.append(tid)
            for s in range(2):
                it = {"article": art, "item_id": "%s:%d" % (tid, s), "source": "micro_3" if i < 2 else "micro_4",
                      "table": tid}
                if extra:
                    it["gold"] = "x"
                items.append(it)
    return {"tables": tables, "items": items}


def write(d, p):
    p.write_text(json.dumps(d), encoding="utf-8")
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run():
    fails = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        sp = td / "set.json"
        sha = write(fixture(), sp)
        o1, o2 = td / "o1.json", td / "o2.json"
        rc1 = A.main(["order", "--set", str(sp), "--out", str(o1), "--expect-sha", sha])
        rc2 = A.main(["order", "--set", str(sp), "--out", str(o2), "--expect-sha", sha])
        d1 = json.loads(o1.read_text(encoding="utf-8"))
        d2 = json.loads(o2.read_text(encoding="utf-8"))
        s = d1["sizes"]
        nested = (rc1 == 0 and s["base"]["articles"] == s["larger"]["articles"][:len(s["base"]["articles"])]
                  and s["rl3"]["articles"] == s["base"]["articles"][:len(s["rl3"]["articles"])]
                  and s["base"]["tables"] <= 6 and s["rl3"]["tables"] <= 3 and s["larger"]["tables"] == 12)
        if not nested:
            fails.append("1 nested")
        want = sorted(ARTS)
        random.Random(20261202).shuffle(want)
        if rc2 != 0 or d1["order"] != d2["order"] or [a["article"] for a in d1["order"]] != want:
            fails.append("2 deterministic")
        sp2 = td / "set2.json"
        sha2 = write(fixture(extra=True), sp2)
        if A.main(["order", "--set", str(sp2), "--out", str(td / "o3.json"), "--expect-sha", sha2]) != 2:
            fails.append("3 label guard")
        if A.main(["order", "--set", str(sp), "--out", str(td / "o4.json"), "--expect-sha", "0" * 64]) != 2:
            fails.append("4 pin guard")
        ids = s["base"]["item_ids"]
        rows = [{"item_id": i, "arm": arm, "outcome": "C", "article": i.split(":")[0]}
                for i in ids for arm in ("B1", "QS_before", "QS_after")]
        rp, ap_ = td / "rows.jsonl", td / "al1.jsonl"
        rp.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        ap_.write_text("".join(json.dumps(r) + "\n" for r in rows if r["arm"] != "QS_after"), encoding="utf-8")
        ok_equal = A.main(["filter", "--order", str(o1), "--size", "base", "--rows", str(rp),
                           "--out", str(td / "f1.jsonl"), "--al1-rows", str(ap_)]) == 0
        changed = [dict(r) for r in rows if r["arm"] != "QS_after"]
        changed[0]["outcome"] = "W"
        ap_.write_text("".join(json.dumps(r) + "\n" for r in changed), encoding="utf-8")
        ok_refuse = A.main(["filter", "--order", str(o1), "--size", "base", "--rows", str(rp),
                            "--out", str(td / "f2.jsonl"), "--al1-rows", str(ap_)]) == 2
        if not (ok_equal and ok_refuse):
            fails.append("5 comparator guard")
    for f in fails:
        print("FAIL", f)
    if fails:
        return 1
    print("5 of 5 checks PASS")
    print("all checks ran clean")
    return 0


if __name__ == "__main__":
    sys.exit(run())
