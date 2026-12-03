"""Fixture checks for tools/cd_fresh_draw.py (synthetic documents only). Last line "all checks ran clean"."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cd_fresh_draw as m  # noqa: E402


def words(seed, n=40):
    return " ".join("w%d_%d" % (seed, i) for i in range(n))


def pool():
    labels, texts = {}, {}
    k = 0
    for g in range(1, 13):
        for v in (1, 2):
            d = "%d_%d" % (1000 + g, v)
            labels[d] = "pos" if (g + v) % 2 else "neg"
            texts[d] = words(k)
            k += 1
    texts["1012_2"] = "  " + texts["1001_1"].upper() + " "     # same normalised text as a used document
    texts["1011_1"] = texts["1002_1"] + " extra tail words"    # near copy of a used document
    return labels, texts


FAILS = []


def check(name, cond):
    print("%s %s" % ("ok    " if cond else "FAILED", name))
    if not cond:
        FAILS.append(name)


def refused(fn):
    try:
        fn()
    except m.Refusal:
        return True
    return False


def main():
    labels, texts = pool()
    used = ["1001_1", "1002_1", "9999_1"]
    tiers = {"group_siblings": ["1001_2", "1002_2"], "leakage_flagged": ["1011_1"]}
    out, c = m.draw(labels, texts, used, tiers, 6, 7, False)
    ids = out["doc_ids"]
    check("used ids never drawn", not set(ids) & set(used))
    check("text-hash duplicate of a used document dropped", "1012_2" not in ids and c["dropped_by_text_hash"] == 1)
    check("candidates counted", c["candidates"] == 24 - 2 - 1)
    check("clean tier first: all drawn are tier 0 when tier 0 suffices", c["per_tier"]["0"]["drawn"] == 6)
    check("balanced 3 and 3", c["drawn_labels"] == {"neg": 3, "pos": 3})
    check("tier 1 shares a group with a used document", c["per_tier"]["1"]["share_group_with_used"] == 2)
    check("near copy counted, not excluded", c["per_tier"]["2"]["near_copy_of_used"] == 1)
    out2, _ = m.draw(labels, texts, used, tiers, 6, 7, False)
    check("deterministic for one seed", out2 == out)
    big, cb = m.draw(labels, texts, used, tiers, 100, 7, False)
    check("short pool gives a smaller set, tiers 1 and 2 used last",
          cb["drawn"] == 21 and big["order"][-3:] and all(d in ("1001_2", "1002_2", "1011_1") for d in big["order"][-3:]))
    one, co = m.draw(labels, texts, used, tiers, 100, 7, True)
    check("one per group", len({m.group_of(d) for d in one["doc_ids"]}) == len(one["doc_ids"]) == co["drawn_groups"])
    check("refuse tier id in used", refused(lambda: m.draw(labels, texts, used, {"group_siblings": ["1001_1"]}, 6, 7, False)))
    check("refuse id in both tiers",
          refused(lambda: m.draw(labels, texts, used, {"group_siblings": ["1003_1"], "leakage_flagged": ["1003_1"]}, 6, 7, False)))
    check("refuse tier id outside the pool", refused(lambda: m.draw(labels, texts, used, {"group_siblings": ["8_8"]}, 6, 7, False)))
    check("refuse pinned set outside the used list",
          refused(lambda: m.draw(labels, texts, used, tiers, 6, 7, False, {"s": {"1001_1", "1005_1"}})))
    check("pinned set shapes read",
          m.pinned_ids({"contradoc": [{"item_id": "a", "document_id": "x_1"}]}) == {"x_1"}
          and m.pinned_ids(["x_1", {"document_id": "y_2"}]) == {"x_1", "y_2"} and m.pinned_ids({"doc_ids": ["z_3"]}) == {"z_3"})

    with tempfile.TemporaryDirectory() as tmp:
        raw = {"pos": {d: {"text": texts[d]} for d in labels if labels[d] == "pos"},
               "neg": {d: {"text": texts[d]} for d in labels if labels[d] == "neg"}}
        p = os.path.join(tmp, "pool.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(raw, f)
        u = os.path.join(tmp, "used.json")
        with open(u, "w", encoding="utf-8") as f:
            json.dump({"doc_ids": used}, f)
        t = os.path.join(tmp, "tiers.json")
        with open(t, "w", encoding="utf-8") as f:
            json.dump(tiers, f)
        o, k = os.path.join(tmp, "set.json"), os.path.join(tmp, "counts.json")
        args = ["--contradoc", p, "--used", u, "--tiers", t, "--size", "6", "--seed", "7", "--out", o, "--counts", k]
        check("refuse a wrong pool SHA-256", m.main(args + ["--pool-sha256", "0" * 64]) == 4 and not os.path.exists(o))
        good = args + ["--pool-sha256", m.file_sha(p)]
        check("main exit 0", m.main(good) == 0 and os.path.exists(o) and os.path.exists(k))
        with open(o, encoding="utf-8") as f:
            check("main writes the same ids as draw", json.load(f)["doc_ids"] == ids)
        check("refuse an existing output", m.main(good) == 4)
    print("all checks ran clean" if not FAILS else "%d check(s) FAILED" % len(FAILS))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
