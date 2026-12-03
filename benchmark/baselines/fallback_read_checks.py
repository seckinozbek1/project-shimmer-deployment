#!/usr/bin/env python3
"""Fixture test of fallback_read.py on synthetic tiny inputs (no real set, run or key is read).

    py -3.12 -X utf8 benchmark/baselines/fallback_read_checks.py
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fallback_read as fr  # noqa: E402
import score_negotiation as sn  # noqa: E402

ABSTAIN = fr.ABSTAIN
LABELS = {"FLAG", "CLEAR"}
FAILED = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)))
    if not ok:
        FAILED.append(name)


def close(a, b):
    return a is not None and abs(a - b) < 1e-6


GOLD = {"i1": "FLAG", "i2": "FLAG", "i3": "CLEAR", "i4": "CLEAR", "i5": "FLAG", "i6": "CLEAR"}
SHIMMER = {"i1": "FLAG", "i2": ABSTAIN, "i3": "UNDECIDED", "i4": "FLAG", "i5": ABSTAIN, "i6": "CLEAR"}
B1 = {"i1": "CLEAR", "i2": "FLAG", "i3": "CLEAR", "i4": "CLEAR", "i5": ABSTAIN, "i6": ABSTAIN}


def rows(labels, gold=GOLD):
    return [{"item_id": i, "cluster": "d" + i[1:], "label": labels[i], "gold": gold[i]} for i in sorted(labels)]


def fixture_arms():
    system = {"rows": rows(SHIMMER), "empty": {"i5": "unparsed"}}
    b1 = {"rows": rows(B1), "empty": {}}
    return fr.build_arms(system, b1, LABELS)


def test_fallback_only_replaces_unreadable():
    arms, counts, cov = fixture_arms()
    fall = {r["item_id"]: r["label"] for r in arms["fallback"]}
    check("fallback keeps Shimmer where readable", all(fall[i] == SHIMMER[i] for i in ("i1", "i4", "i6")), fall)
    check("fallback takes B1 for ABSTAIN", fall["i2"] == "FLAG", fall)
    check("fallback takes B1 for a label outside the set", fall["i3"] == "CLEAR", fall)
    check("both unreadable gives ABSTAIN", fall["i5"] == ABSTAIN, fall)
    check("replacement counts by reason",
          counts["fallback_replacements"] == 3 and counts["fallback_replacements_by_reason"] ==
          {"abstain": 1, "empty": 1, "outside_label_set": 1}, counts)
    # a B1 answer that disagrees never replaces a readable Shimmer label
    check("a readable disagreement is not replaced", fall["i1"] == "FLAG" and B1["i1"] == "CLEAR")
    # all readable: fallback equals Shimmer
    full = {i: ("FLAG" if i in ("i1", "i2", "i5") else "CLEAR") for i in GOLD}
    other = {i: ("CLEAR" if full[i] == "FLAG" else "FLAG") for i in GOLD}
    a2, c2, _cov = fr.build_arms({"rows": rows(full), "empty": {}}, {"rows": rows(other), "empty": {}}, LABELS)
    check("all readable: fallback equals Shimmer", a2["fallback"] == a2["shimmer"] and c2["fallback_replacements"] == 0)
    check("all readable: every item differs", c2["differs"] == 6 and c2["differs_shimmer_right"] == 6, c2)
    return arms, counts, cov


def test_full_coverage(arms, counts, cov):
    m = lambda name: fr.gate_score.measure("contradoc", fr._pairs(arms[name]), None)  # noqa: E731
    check("Shimmer full coverage counts ABSTAIN wrong", close(m("shimmer"), 2 / 6), m("shimmer"))
    check("B1 full coverage", close(m("b1"), 3 / 6), m("b1"))
    check("fallback full coverage", close(m("fallback"), 4 / 6), m("fallback"))
    check("coverage beside each", close(cov["shimmer"], 3 / 6) and close(cov["b1"], 4 / 6) and close(cov["fallback"], 5 / 6), cov)
    # the plain Shimmer arm marks the empty-recorded item ABSTAIN, as beta_read does
    check("plain Shimmer rows: empty and abstain are ABSTAIN",
          {r["item_id"]: r["label"] for r in arms["shimmer"]}["i5"] == ABSTAIN)
    check("differs counts", counts["differs"] == 2 and counts["differs_shimmer_right"] == 1 and counts["differs_shimmer_wrong"] == 1, counts)
    check("both unreadable counted", counts["both_unreadable"] == 1 and counts["fallback_final_unreadable"] == 1, counts)
    a, b, p = fr.mcnemar_exact(arms["fallback"], arms["b1"])
    # fallback right and B1 wrong: i1, i6; B1 right and fallback wrong: i4; n = 3, tail (1 + 3) / 8, p = min(1, 2 * 0.5) = 1
    check("McNemar exact", (a, b) == (2, 1) and close(p, 1.0), (a, b, p))
    check("McNemar exact on a tie", fr.mcnemar_exact(arms["b1"], arms["b1"]) == (0, 0, 1.0))


def prepared_set(reading, fallback_right, b1_right, n):
    """A synthetic set of n one-item documents: gold FLAG; the arms right for the first k items."""
    f = [{"item_id": "x%02d" % i, "cluster": "c%02d" % i, "gold": "FLAG", "label": "FLAG" if i < fallback_right else "CLEAR"} for i in range(n)]
    b = [{"item_id": "x%02d" % i, "cluster": "c%02d" % i, "gold": "FLAG", "label": "FLAG" if i < b1_right else "CLEAR"} for i in range(n)]
    return {"reading": reading, "set_name": reading, "benchmark": "contradoc", "setting": None, "cluster": "document",
            "listed": {r["item_id"]: r["cluster"] for r in f},
            "arms": {"fallback": f, "b1": b, "shimmer": f},
            "counts": {"items": n, "differs": 0, "differs_shimmer_right": 0, "differs_shimmer_wrong": 0,
                      "fallback_replacements": 0, "fallback_replacements_by_reason": {}}, "coverage": {"shimmer": 1.0, "b1": 1.0, "fallback": 1.0}}


def test_pooled():
    a, b = prepared_set("a", 3, 2, 4), prepared_set("b", 4, 3, 6)
    # the sets share item ids on purpose: the part keys carry the set index
    sets = [a, b]
    parts = fr._parts(sets)
    check("one part a cluster over all sets", len(parts) == 10, len(parts))
    total = sn._combine(parts, [1] * len(parts))
    item = fr._diff_statistic(sets, "item")(total)
    equal = fr._diff_statistic(sets, "equal")(total)
    # set A: 3/4 - 2/4 = 0.25; set B: 4/6 - 3/6 = 1/6; item-weighted (4 * 0.25 + 6 * 1/6) / 10 = 0.2
    check("item-weighted pooled difference, hand computed", close(item, 0.2), item)
    check("set-equal pooled difference, hand computed", close(equal, (0.25 + 1 / 6) / 2), equal)
    one = fr._diff_statistic([a], "item")(sn._combine(fr._parts([a]), [1] * 4))
    check("single set difference", close(one, 0.25), one)
    r1 = fr.paired_difference(sets, "item", resamples=300)
    r2 = fr.paired_difference(sets, "item", resamples=300)
    check("determinism: same inputs, same interval", r1 == r2, (r1, r2))
    check("estimate in the report", close(r1["value"], 0.2), r1)
    lo, hi = r1["interval"]
    check("interval holds the estimate", lo is not None and lo <= r1["value"] <= hi, r1)
    check("seed and resamples recorded", r1["seed"] == 20261109 and r1["resamples"] == 300, r1)
    check("margin words yes", fr.margin_words(-0.02) == "lower bound above -3 points: yes")
    check("margin words no", fr.margin_words(-0.04) == "lower bound above -3 points: no")
    check("margin words at the edge", fr.margin_words(-0.03) == "lower bound above -3 points: no")
    check("margin words undefined", fr.margin_words(None) == "lower bound above -3 points: no")
    rep, pooled = fr.score_sets(sets, resamples=300)
    check("pooled carries both figures", close(pooled["item_weighted"]["value"], 0.2) and close(pooled["set_equal"]["value"], (0.25 + 1 / 6) / 2), pooled)
    check("one set gives no pooled figure", fr.score_sets([a], resamples=300)[1] is None)
    return rep, pooled


def test_report_text(rep, pooled):
    report = {"sets": rep, "pooled": pooled}
    lines = fr.summary_lines(report)
    text = "\n".join(lines)
    check("summary has the margin line", "lower bound above -3 points:" in text)
    check("summary has pooled lines", "pooled item-weighted" in text and "pooled set-equal" in text)
    check("no banned word in printed output", not re.search(r"\b(passed|met|beat|beaten)\b", text, re.I), text)
    check("no em dash", chr(0x2014) not in text)
    check("no item id in summary", not re.search(r"\bx\d\d\b", text), text)


def test_refusals_and_cli():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "report.json"
        try:
            fr.read([{"reading": "cd"}], out, k=2)
            check("k other than 1 is refused", False)
        except ValueError as exc:
            check("k other than 1 is refused", "k is 1" in str(exc), exc)
        out.write_text("{}", encoding="utf-8")
        try:
            fr.read([{"reading": "cd"}], out, k=1)
            check("an existing report is refused", False)
        except ValueError as exc:
            check("an existing report is refused", "exists" in str(exc), exc)
        try:
            fr.read([], Path(tmp) / "new.json", k=1)
            check("no set is refused", False)
        except ValueError:
            check("no set is refused", True)
        check("nothing logged before refusal", not list(Path(tmp).glob("*.log")))
        specs = fr._specs_from_argv(["--reading", "cd", "--set-file", "S1", "--keys", "k1", "k2", "--b3-runs", "r.json",
                                     "--b1-pass", "p1", "r1", "--b1-pass", "p2", "r2",
                                     "--reading", "st_a", "--set-file", "S2", "--keys", "k3", "--b3-session", "s1",
                                     "--b1-pass", "p3", "r3"])
        check("CLI: two repeated set blocks", [s["reading"] for s in specs] == ["cd", "st_a"] and specs[0]["b1_pass"] == [["p1", "r1"], ["p2", "r2"]]
              and specs[1]["b3_session"] == ["s1"] and specs[0]["keys"] == ["k1", "k2"], specs)
        plan = Path(tmp) / "plan.json"
        plan.write_text(json.dumps({"k": 1, "out": "o.json", "sets": [
            {"reading": "cd", "set_file": "S", "keys": ["k"], "b3_runs": "r.json", "b1_pass": [["p", "r"]]}]}), encoding="utf-8")
        p, specs = fr._specs_from_plan(plan)
        check("plan file lists the sets", p["k"] == 1 and specs[0]["b1_pass"] == [["p", "r"]])
        try:
            fr._specs_from_argv(["--reading", "cd", "--set-file", "S", "--keys", "k", "--b1-pass", "p", "r"])
            check("a set without a B3 source is refused", False)
        except ValueError:
            check("a set without a B3 source is refused", True)
    try:
        fr.build_arms({"rows": rows(SHIMMER), "empty": {}}, {"rows": None}, LABELS)
        check("missing B1 rows are refused", False)
    except ValueError:
        check("missing B1 rows are refused", True)
    check("beta_read is the pinned file", (fr.pinned_source() is None))


def main():
    arms, counts, cov = test_fallback_only_replaces_unreadable()
    test_full_coverage(arms, counts, cov)
    rep, pooled = test_pooled()
    test_report_text(rep, pooled)
    test_refusals_and_cli()
    print("%d checks failed" % len(FAILED) if FAILED else "all checks ran clean")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
