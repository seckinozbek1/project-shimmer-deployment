#!/usr/bin/env python3
"""Known-answer checks of budgeted_score.py (rule 21) on hand-made rows only: no real set, run, reply or key is read.

    py -3.12 -X utf8 benchmark/baselines/budgeted_score_checks.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import budgeted_score as bs  # noqa: E402

FAILED = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)))
    if not ok:
        FAILED.append(name)


def close(x, y):
    return x is not None and y is not None and abs(x - y) < 1e-12


def rows(arm, c=0, w=0, a=0, f=0, bench="", gold=None):
    out, k = [], 0
    for o, m in (("C", c), ("W", w), ("A", a), ("F", f)):
        for _ in range(m):
            r = {"item_id": "i%03d" % k, "arm": arm, "outcome": o, "benchmark": bench}
            if gold is not None:
                r["gold"] = gold
            out.append(r)
            k += 1
    return out


def one(rs, seed=7, **kw):
    return bs.score(rs, seed, **kw)[0]["groups"][0]


def test_figures():
    # N 40, budget 2 items: C 30 W 4 A 5 F 1
    g = one(rows("m", 30, 4, 5, 1))
    check("BA = 30 / (40 - 2)", close(g["BA"], 30 / 38), g["BA"])
    check("coverage 34/40", close(g["coverage"], 34 / 40))
    check("selective accuracy 30/34", close(g["selective_accuracy"], 30 / 34))
    check("escalation rate 5/40", close(g["escalation_rate"], 5 / 40))
    check("strict accuracy 30/40", close(g["strict_accuracy"], 30 / 40))
    check("effective reliability 26/40", close(g["effective_reliability"], 26 / 40))
    check("format failure rate 1/40", close(g["format_failure_rate"], 1 / 40))
    check("sensitivity 0, 5, 10 percent: 30/40, 30/38, 30/36",
          close(g["sensitivity"]["0.00"], 30 / 40) and close(g["sensitivity"]["0.05"], 30 / 38)
          and close(g["sensitivity"]["0.10"], 30 / 36), g["sensitivity"])
    check("split: 2 free, 3 excess, together the 5 A items",
          len(g["abstain_free"]) == 2 and len(g["abstain_excess"]) == 3
          and sorted(g["abstain_free"] + g["abstain_excess"]) == ["i%03d" % k for k in range(34, 39)], g)
    # under the budget: A 1 of 40 is all free
    g = one(rows("m", 30, 9, 1, 0))
    check("A under the budget is free: BA = 30/39, no excess", close(g["BA"], 30 / 39) and g["abstain_excess"] == [])
    # gaming: abstain on everything
    g = one(rows("m", 0, 0, 20, 0))
    check("gaming: abstain on every item gives BA 0", g["BA"] == 0.0 and g["coverage"] == 0.0
          and g["selective_accuracy"] is None and g["escalation_rate"] == 1.0, g)
    # all correct
    check("all correct gives BA 1", one(rows("m", 20))["BA"] == 1.0)


def test_failures_never_use_budget():
    with_f = one(rows("m", 30, 0, 0, 10))
    check("F counts wrong and never uses the budget: BA = 30/40", close(with_f["BA"], 30 / 40), with_f["BA"])
    as_a = one(rows("m", 30, 0, 10, 0))
    check("the same 10 as A get the 2-item budget: BA = 30/38", close(as_a["BA"], 30 / 38), as_a["BA"])
    check("F items are never drawn for the human", with_f["human_sample"] == [] and with_f["abstain_free"] == [])


def test_wilson():
    lo, hi = bs.wilson(8, 10)
    check("Wilson 8 of 10: 0.4902 to 0.9433", abs(lo - 0.490162) < 1e-5 and abs(hi - 0.943317) < 1e-5, (lo, hi))
    lo, hi = bs.wilson(0, 10)
    check("Wilson 0 of 10: 0 to 0.2775", lo == 0.0 and abs(hi - 0.277533) < 1e-5, (lo, hi))
    lo, hi = bs.wilson(30, 30)
    check("Wilson 30 of 30: 0.8865 to 1", abs(lo - 0.886484) < 1e-5 and hi == 1.0, (lo, hi))
    check("Wilson of no sample is none", bs.wilson(0, 0) == (None, None))


def test_team_and_batch():
    rs = rows("m", 30, 4, 5, 1, bench="b", gold="FLAG") + rows("s", 36, 0, 4, 0, bench="b", gold="FLAG")
    res, text, key = bs.score(rs, 11)
    g = {x["arm"]: x for x in res["groups"]}
    check("no human answers yet: team waits, bounds [C/N, (C+A)/N]", g["m"]["team"]["value"] is None
          and g["m"]["team"]["basis"] == "waiting for the human" and g["m"]["team"]["bounds"] == [30 / 40, 35 / 40])
    check("team is labelled never the model's own score", "not the model's own score" in g["m"]["team"]["label"])
    batch = [json.loads(x) for x in text.splitlines()]
    check("blind batch: no arm, no gold, no outcome", all(set(b) == {"batch_row", "benchmark", "item_id", "question"}
                                                          for b in batch) and "FLAG" not in text
          and '"m"' not in text and '"s"' not in text, text)
    # arm m: 3 excess, arm s: 2 excess; both arms share item ids, so shared items are one batch row
    both = set(g["m"]["human_sample"]) | set(g["s"]["human_sample"])
    check("one batch row per (benchmark, item), key maps rows to arms", len(batch) == len(both) == len(key)
          and all(set(v["arms"]) <= {"m", "s"} for v in key.values()), (batch, key))
    ub = bs.score(rs, 11, gold_upper_bound=True)[0]["groups"][0]
    check("gold upper bound: h 1, Team (30+5)/40, marked exactly", close(ub["team"]["value"], 35 / 40)
          and ub["team"]["h"] == 1.0 and ub["team"]["basis"] == "human answer = gold label (upper bound)", ub["team"])
    # the human answers the first excess row right and the others wrong
    row_of = {(v["benchmark"], v["item_id"]): rid for rid, v in key.items()}
    sample = g["m"]["human_sample"]
    answers = {row_of[("b", i)]: ("flag" if k == 0 else "CLEAR") for k, i in enumerate(sample)}
    hm = bs.score(rs, 11, human=answers)[0]["groups"][0]
    h = 1 / 3
    lo, hi = bs.wilson(1, 3)
    check("human answers: h 1/3, Team (30 + 5/3)/40, Wilson on h", close(hm["team"]["h"], h)
          and close(hm["team"]["value"], (30 + 5 * h) / 40) and close(hm["team"]["h_interval"][0], lo)
          and close(hm["team"]["value_interval"][1], (30 + 5 * hi) / 40), hm["team"])
    big = one(rows("m", 0, 0, 100, 0))
    check("at most 30 excess items per arm per benchmark go to the human", len(big["human_sample"]) == 30
          and len(big["abstain_excess"]) == 95, len(big["human_sample"]))
    none = one(rows("m", 19, 0, 1, 0))
    check("A within the budget: no human sample, Team within its bounds", none["human_sample"] == []
          and none["team"]["value"] is None and none["team"]["bounds"] == [19 / 20, 1.0], none["team"])
    check("no A: Team equals strict accuracy", one(rows("m", 18, 2))["team"]["value"] == 0.9)


def test_seed():
    rs = rows("m", 10, 5, 25, 0)
    a, b, c = (bs.score(rs, s)[0]["groups"][0] for s in (3, 3, 4))
    check("same seed: same split and sample", a["abstain_free"] == b["abstain_free"]
          and a["human_sample"] == b["human_sample"])
    check("another seed: another split", a["abstain_free"] != c["abstain_free"], (a["abstain_free"], c["abstain_free"]))
    t1, t2 = bs.score(rs, 3)[1], bs.score(list(reversed(rs)), 3)[1]
    check("row order does not change the batch", t1 == t2)


def test_adapter():
    m = {r: bs.outcome_from_reason(r) for r in ("correct", "wrong", "abstain", "empty", "refused", "unparsed",
                                                  "missing", "outside_label_set", "no_reply", None)}
    check("reader reasons: correct C, wrong W, abstain A, the rest F",
          m == {"correct": "C", "wrong": "W", "abstain": "A", "empty": "F", "refused": "F", "unparsed": "F",
                "missing": "F", "outside_label_set": "F", "no_reply": "F", None: "F"}, m)
    labels = {"FLAG", "CLEAR"}
    got = [bs.outcome_from_label(x, "FLAG", labels) for x in ("FLAG", "CLEAR", "ABSTAIN", "I am not sure.", "",
                                                              None, "MAYBE", "Emin değilim")]
    check("raw labels: C W A A F F F A", got == ["C", "W", "A", "A", "F", "F", "F", "A"], got)
    check("the not-sure set is versioned and holds the readers' ABSTAIN", bs.NOT_SURE_FORMS_VERSION
          and bs.is_not_sure("ABSTAIN"))
    check("negotiation row id as nat2_score numbers it", bs.negotiation_row_id("n07", 2) == "n07#2")


def test_refusals_and_cli():
    for name, rs in (("an outcome outside C W A F", [{"item_id": "a", "arm": "m", "outcome": "X"}]),
                     ("an item twice in one arm", [{"item_id": "a", "arm": "m", "outcome": "C"}] * 2),
                     ("no rows", [])):
        try:
            bs.score(rs, 1)
            check("refused: " + name, False)
        except bs.Refused:
            check("refused: " + name, True)
    try:
        bs.score(rows("m", 1), 1, post_hoc=True)
        check("refused: post hoc without the old outcome", False)
    except bs.Refused:
        check("refused: post hoc without the old outcome", True)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows("m", 30, 4, 5, 1, gold="FLAG")),
                                      encoding="utf-8")
        code = bs.main(["score", "--rows", str(d / "rows.jsonl"), "--seed", "5", "--post-hoc", "--old-outcome",
                        "no-go, not read", "--out", str(d / "out.json")])
        out = json.loads((d / "out.json").read_text(encoding="utf-8"))
        check("CLI: exit 0, post hoc line and old outcome written", code == 0 and out["post_hoc"] == bs.POST_HOC_LINE
              and out["old_outcome"] == "no-go, not read" and close(out["groups"][0]["BA"], 30 / 38), out.get("post_hoc"))
        key = json.loads((d / "out.human_key.private.json").read_text(encoding="utf-8"))
        batch = (d / "out.human_batch.jsonl").read_text(encoding="utf-8")
        check("CLI: batch and private key files written, key names the arm", len(batch.splitlines()) == 3
              and all(v["arms"] == ["m"] for v in key["rows"].values()) and '"m"' not in batch)
        (d / "human.json").write_text(json.dumps({"batch_sha256": key["batch_sha256"],
                                                  "answers": {r: "FLAG" for r in key["rows"]}}), encoding="utf-8")
        code = bs.main(["score", "--rows", str(d / "rows.jsonl"), "--seed", "5", "--human", str(d / "human.json"),
                        "--out", str(d / "out2.json")])
        out2 = json.loads((d / "out2.json").read_text(encoding="utf-8"))
        check("CLI: human answers matched to the rebuilt batch, h 1", code == 0
              and out2["groups"][0]["team"]["h"] == 1.0, out2["groups"][0]["team"])
        (d / "bad.json").write_text(json.dumps({"batch_sha256": "0" * 64, "answers": {}}), encoding="utf-8")
        check("CLI: answers for another batch refused", bs.main(["score", "--rows", str(d / "rows.jsonl"), "--seed",
                                                                 "5", "--human", str(d / "bad.json"), "--out",
                                                                 str(d / "out3.json")]) == 2)
    check("CLI: a wrong first word exits 4", bs.main(["read"]) == 4)


def test_neutralise_restore():
    keep = bs.budgeted_accuracy
    bs.budgeted_accuracy = lambda c, a, n, budget=bs.BUDGET: c / n  # neutralised: the budget ignored
    try:
        try:
            bs.known_sample()
            check("neutralised: the known sample is refused", False)
        except ValueError as exc:
            check("neutralised: the known sample is refused", "not read as expected" in str(exc), exc)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "r.jsonl").write_text(json.dumps({"item_id": "a", "arm": "m", "outcome": "C"}) + "\n",
                                             encoding="utf-8")
            check("neutralised: the CLI exits 5 before any figure", bs.main(
                ["score", "--rows", str(Path(d) / "r.jsonl"), "--seed", "1", "--out", str(Path(d) / "o.json")]) == 5
                and not (Path(d) / "o.json").exists())
    finally:
        bs.budgeted_accuracy = keep
    check("restored: the known sample is read", close(bs.known_sample()["BA"], 14 / 19))


def main():
    test_figures()
    test_failures_never_use_budget()
    test_wilson()
    test_team_and_batch()
    test_seed()
    test_adapter()
    test_refusals_and_cli()
    test_neutralise_restore()
    print("%d checks failed" % len(FAILED) if FAILED else "all checks ran clean")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
