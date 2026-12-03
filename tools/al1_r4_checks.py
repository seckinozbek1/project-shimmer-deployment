"""Fixture checks of tools/al1_r4.py (D-1222) on invented ids, with the pinned al1_rows.py (b94e0a8e) making the rows,
as role B will. No real id, label, key or reply. Every guard is neutralised once and its check must then fail.

    py -3.12 -X utf8 al1_r4_checks.py [--code DIR]

--code: the folder holding the pinned al1_rows.py and budgeted_score.py (default: benchmark/baselines of this tree).
"""
import argparse
import contextlib
import hashlib
import io
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import al1_r4 as R  # noqa: E402

TABLES, ARTICLES = 47, 23
AL1_ROWS_SHA256 = "b94e0a8e89de0787316e2a81c8294e0af3a97d2c2d369c9dd5cebce868a505d8"


def hexid(kind, k):
    return hashlib.sha256(("%s%d" % (kind, k)).encode()).hexdigest()[:12]


def counts_per_table():
    """216 items over 47 tables, the 10 failed tables holding 41 (one of 5, nine of 4)."""
    failed = [int(t[-3:]) - 1 for t in R.FAILED_TABLES]
    out, extra = [], 27
    for t in range(TABLES):
        if t in failed:
            out.append(5 if t == failed[0] else 4)
        else:
            out.append(5 if extra > 0 else 4)
            extra -= 1 if extra > 0 else 0
    assert sum(out) == 216 and sum(out[t] for t in failed) == 41, (sum(out), sum(out[t] for t in failed))
    return out


def fixture(tmp, short=False):
    staged, item_map, k = Path(tmp) / "staged", {}, 0
    for t, n in enumerate(counts_per_table()):
        if short and t == 1:
            n -= 1
        rows = []
        for _s in range(n):
            hx = hexid("i", k)
            rows.append({"benchmark": "scitab", "document_id": hexid("d", t), "item_id": hx, "rule_id": "R-" + hx})
            item_map[hx] = "9%04d:%s" % (t % ARTICLES, hx)
            k += 1
        folder = staged / ("al1_%03d" % (t + 1)) / "b1"
        folder.mkdir(parents=True)
        (folder / "items.json").write_text(json.dumps({"benchmark": "scitab", "items": rows}), encoding="utf-8")
    return staged, {"schema": "al1-idmap-v1", "item_to_mapped": item_map}


def reads(item_map, failed, side):
    """Invented mapped reader rows of one side: the failed tables' B3 rows reach the reader as ABSTAIN, reason
    abstain (prereg lines 255 to 260), and their QS takes B1 (rule 1); other items follow a fixed pattern."""
    out = []
    for j, mid in enumerate(sorted(item_map.values())):
        gold = "supports" if j % 2 else "refutes"
        b1_label = gold if j % 3 else "not enough info"
        b1_reason = "correct" if b1_label == gold else "outside_label_set"
        if mid in failed:
            b3_label, b3_reason = "ABSTAIN", "abstain"
        elif j % 7 == 0:
            b3_label, b3_reason = "not enough info", "outside_label_set"
        else:
            b3_label = gold if (j + len(side)) % 4 else ("refutes" if gold == "supports" else "supports")
            b3_reason = "correct" if b3_label == gold else "wrong"
        if b3_reason in R.READABLE:
            qs_label, qs_reason = b3_label, b3_reason
        else:
            qs_label, qs_reason = (b1_label, b1_reason) if b1_reason in R.READABLE else ("ABSTAIN", "abstain")
        out += [{"item_id": mid, "arm": "B1", "reason": b1_reason, "label": b1_label, "gold": gold},
                {"item_id": mid, "arm": "B3_" + side, "reason": b3_reason, "label": b3_label, "gold": gold},
                {"item_id": mid, "arm": "QS_" + side, "reason": qs_reason, "label": qs_label, "gold": gold}]
    return out


def rows(al1_rows, items, before, after, unfinished):
    with contextlib.redirect_stdout(io.StringIO()):
        return al1_rows.build_rows(items, before, after, unfinished)


def check_failed():
    with tempfile.TemporaryDirectory() as tmp:
        staged, m = fixture(tmp)
        ids = R.failed_ids(m, staged)
        value = R.f_variant({a: [] for a in R.ARMS}, ids)
        assert len(ids) == 41 and value["B3_before"] == value["B3_after"] == ids and not value["B1"], len(ids)
        assert not value["QS_before"] and not value["QS_after"]
    with tempfile.TemporaryDirectory() as tmp:
        staged, m = fixture(tmp, short=True)
        try:
            R.failed_ids(m, staged)
            raise AssertionError("40 failed items were not refused")
        except R.Refused as exc:
            assert "not 41" in str(exc), exc


def check_variants(al1_rows):
    with tempfile.TemporaryDirectory() as tmp:
        staged, m = fixture(tmp)
        ids = R.failed_ids(m, staged)
    items = sorted(m["item_to_mapped"].values())
    failed = set(ids)
    before, after = reads(m["item_to_mapped"], failed, "before"), reads(m["item_to_mapped"], failed, "after")
    empty = {a: [] for a in R.ARMS}
    a_rows, a_counts = rows(al1_rows, items, before, after, empty)
    f_rows, f_counts = rows(al1_rows, items, before, after, R.f_variant(empty, ids))
    a_by = {(r["item_id"], r["arm"]): r["outcome"] for r in a_rows}
    f_by = {(r["item_id"], r["arm"]): r["outcome"] for r in f_rows}
    for side in R.SIDES:
        b3, qs = "B3_" + side, "QS_" + side
        assert all(a_by[(i, b3)] == "A" for i in failed), "A variant: a failed B3 item is not A"
        assert all(f_by[(i, b3)] == "F" and f_by[(i, qs)] == "F" for i in failed), "F variant: a failed item is not F"
        assert a_counts[b3]["A"] - f_counts[b3]["A"] == 41 and f_counts[b3]["F"] - a_counts[b3]["F"] == 41
        assert all(a_by[k] == f_by[k] for k in a_by if k[0] not in failed), "an item outside the failed tables moved"
    # in the A variant the failed items' QS takes B1 (rule 1): C where B1 is correct
    assert any(a_by[(i, "QS_before")] == "C" for i in failed)


def check_readtime(al1_rows):
    with tempfile.TemporaryDirectory() as tmp:
        staged, m = fixture(tmp)
        ids = R.failed_ids(m, staged)
    items = sorted(m["item_to_mapped"].values())
    failed = set(ids)
    out = {}
    for side in R.SIDES:
        got, counts = R.readtime(reads(m["item_to_mapped"], failed, side), side)
        assert not [r for r in got if r["arm"] == "B1"], "a B1 row in the read-time reads"
        b3 = {r["item_id"]: r for r in got if r["arm"] == "B3_" + side}
        for r in got:
            if r["arm"] == "QS_" + side:
                s = b3[r["item_id"]]
                want = (s["label"], s["reason"]) if s["reason"] in R.READABLE else ("ABSTAIN", "abstain")
                assert (r["label"], r["reason"]) == want, (r, s)
        assert counts["items"] == 216 and counts["qs_changed_from_read"] > 0, counts
        out[side] = got
    r_rows, r_counts = rows(al1_rows, items, out["before"], out["after"], {a: [] for a in R.ARMS})
    assert r_counts["B1"]["F"] == 216 and r_counts["B1"]["no_result"] == 216, r_counts["B1"]
    by = {(r["item_id"], r["arm"]): r["outcome"] for r in r_rows}
    for side in R.SIDES:
        for i in items:
            b3 = by[(i, "B3_" + side)]
            assert by[(i, "QS_" + side)] == (b3 if b3 in ("C", "W") else "F"), (i, side)
    try:
        R.readtime([r for r in reads(m["item_to_mapped"], failed, "before") if r["arm"] != "QS_before"], "before")
        raise AssertionError("a read with no QS rows was not refused")
    except R.Refused:
        pass


def check_reasons():
    with tempfile.TemporaryDirectory() as tmp:
        staged, m = fixture(tmp)
        ids = R.failed_ids(m, staged)
        failed = set(ids)
        good = reads(m["item_to_mapped"], failed, "before")
        bad = [dict(r, reason="missing") if r["item_id"] == ids[0] and r["arm"] == "B3_before" else r for r in good]
        listed = Path(tmp) / "f.json"
        listed.write_text(json.dumps(R.f_variant({}, ids)), encoding="utf-8")
        codes = []
        for data in (good, bad):
            path = Path(tmp) / ("r%d.jsonl" % len(codes))
            path.write_text(R.jsonl(data), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                codes.append(R.main(["reasons", "--reads", str(path), "--ids", str(listed), "--arm", "B3_before",
                                     "--require", "abstain"]))
    assert codes == [0, 2], codes


def check_invent_keys():
    with tempfile.TemporaryDirectory() as tmp:
        keys = []
        for d, golds in (("doc_a", ["supports", "refutes", "supports"]), ("doc_b", ["refutes"])):
            path = Path(tmp) / "keys" / d / "answer_key.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"benchmark": "scitab", "items": [
                {"item_id": "x%d" % k, "gold": g, "rule_id": "R%d" % k} for k, g in enumerate(golds)]}), encoding="utf-8")
            keys.append(str(path))
        got = R.invent_keys(keys, Path(tmp) / "dry", 20261203)
        again = R.invent_keys(keys, Path(tmp) / "dry2", 20261203)
        assert got == dict(keys=2, items=4, gold_values=2) == again, got
        for d in ("doc_a", "doc_b"):
            real = json.loads((Path(tmp) / "keys" / d / "answer_key.json").read_text(encoding="utf-8"))
            fake = json.loads((Path(tmp) / "dry" / d / "answer_key.json").read_text(encoding="utf-8"))
            fake2 = json.loads((Path(tmp) / "dry2" / d / "answer_key.json").read_text(encoding="utf-8"))
            assert fake == fake2, "the draw is not seeded"
            assert [dict(i, gold=None) for i in fake["items"]] == [dict(i, gold=None) for i in real["items"]]
            assert all(i["gold"] in ("supports", "refutes") for i in fake["items"])
        three = Path(tmp) / "keys" / "doc_c" / "answer_key.json"
        three.parent.mkdir(parents=True)
        three.write_text(json.dumps({"items": [{"item_id": "y", "gold": "not enough info"}]}), encoding="utf-8")
        try:
            R.invent_keys(keys + [str(three)], Path(tmp) / "dry3", 1)
            raise AssertionError("three gold values were not refused")
        except R.Refused as exc:
            assert "not 2" in str(exc), exc
        try:
            R.invent_keys(keys, Path(tmp) / "dry", 1)
            raise AssertionError("an existing output folder was not refused")
        except R.Refused:
            pass


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", default=str(HERE.parent / "benchmark" / "baselines"))
    a = ap.parse_args(argv)
    code = Path(a.code).resolve()
    got = hashlib.sha256((code / "al1_rows.py").read_bytes()).hexdigest()
    assert got == AL1_ROWS_SHA256, "al1_rows.py in --code is not the pinned b94e0a8e"
    sys.path.insert(0, str(code))
    import al1_rows
    print("pinned al1_rows.py %s from %s" % (got[:8], code.name))
    checks = [("check_failed", check_failed), ("check_variants", lambda: check_variants(al1_rows)),
              ("check_readtime", lambda: check_readtime(al1_rows)), ("check_reasons", check_reasons),
              ("check_invent_keys", check_invent_keys)]
    for name, check in checks:
        check()
        print("PASS %s" % name)
    by_name = dict(checks)
    for guard, name in (("failed_count", "check_failed"), ("readtime_b1", "check_readtime"),
                        ("readtime_rule", "check_readtime"), ("require", "check_reasons"),
                        ("keys_labels", "check_invent_keys")):
        R.GUARDS[guard] = False
        try:
            by_name[name]()
            failed = False
        except AssertionError:
            failed = True
        finally:
            R.GUARDS[guard] = True
        assert failed, "neutralised %s did not fail %s" % (guard, name)
        by_name[name]()
        print("neutralised %s fails %s; restored passes" % (guard, name))
    print("all %d checks ran clean" % len(checks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
