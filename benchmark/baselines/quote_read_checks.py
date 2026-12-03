#!/usr/bin/env python3
"""Fixture test of quote_read.py on small hand-made run folders in a temporary directory (no real set, run,
output, durable, config or key is read or written).

    py -3.12 -X utf8 benchmark/baselines/quote_read_checks.py
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fallback_read as fr  # noqa: E402
import quote_read as qr  # noqa: E402

ABSTAIN = qr.ABSTAIN
LABELS = {"FLAG", "CLEAR"}
FAILED = []
COUNT = [0]
RULE = "R1"

TEXT = "The committee approved the budget of 1,000 dollars on Monday.\nThe Board met again in May at the central office."
TEXT_NFD = "The café opened in May at the central office."


def check(name, ok, detail=""):
    COUNT[0] += 1
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)))
    if not ok:
        FAILED.append(name)


def close(a, b):
    return a is not None and abs(a - b) < 1e-6


def finding(n, rule=RULE, **fields):
    return dict({"record_verdict": "irregular", "source_rule_id": rule, "unit_id": "u01", "item_id": "A:%d" % n}, **fields)


def write_run(root, doc, findings):
    folder = Path(root) / ("run_" + doc)
    (folder / "logs").mkdir(parents=True)
    body = {"backend": "api", "model": "m", "payload": {"doc_id": doc, "agent": "A", "items": findings}}
    (folder / "logs" / "agent_bus.jsonl").write_text(json.dumps({"body": body}) + "\n", encoding="utf-8")
    return folder


# item: (shimmer label, b1 label, gold, findings of the run, document text)
Q_OK = "The Board met again in May"
CASES = {
    "a": ("FLAG", "CLEAR", "FLAG", [finding(1, quote=Q_OK)], TEXT),
    "b": ("FLAG", "CLEAR", "CLEAR", [finding(1, quote="The treasurer resigned in April")], TEXT),
    "c": ("FLAG", "CLEAR", "FLAG", [finding(1, quote=Q_OK, quote_b="The treasurer resigned in April")], TEXT),
    "d": ("FLAG", "CLEAR", "FLAG", [finding(1, quote="The café  opened in\nMay")], TEXT_NFD),
    "e": ("FLAG", "CLEAR", "CLEAR", [finding(1, quote="the board met again in may")], TEXT),
    "f": ("FLAG", "CLEAR", "CLEAR", [], TEXT),
    "g": (ABSTAIN, "FLAG", "FLAG", [finding(1, quote=Q_OK)], TEXT),
    "h": ("CLEAR", "CLEAR", "CLEAR", [], TEXT),
    "i": ("FLAG", "CLEAR", "FLAG", [finding(1, quote="5")], TEXT),
    "j": ("FLAG", "CLEAR", "CLEAR", [finding(1, quote="budget of 1000 dollars")], TEXT),
    "k": ("FLAG", "CLEAR", "FLAG", [finding(1, quote="The treasurer resigned in April"), finding(2, quote=Q_OK, quote_b="the central office")], TEXT),
    "l": ("FLAG", "CLEAR", "CLEAR", [finding(1, claim="no quote here")], TEXT),
    "m": ("FLAG", "CLEAR", "FLAG", [finding(1, rule="R2", quote=Q_OK)], TEXT),
    "n": ("FLAG", "CLEAR", "FLAG", [finding(1, quote_b="the budget of 1,000 dollars")], TEXT),
    "o": ("FLAG", "CLEAR", "FLAG", [finding(1, relation="claim_not_met", text_screened=True, quote=Q_OK, quote_b="The rule's own claim text")], TEXT),
    "q": ("FLAG", "CLEAR", "CLEAR", [finding(1, relation="claim_not_met", text_screened=True, quote="The treasurer resigned in April", quote_b="The Board met again in May")], TEXT),
    "r": ("FLAG", "CLEAR", "CLEAR", [finding(1, relation="claim_not_met", text_screened=True, quote_b="The Board met again in May")], TEXT),
}


def fixture(tmp):
    runs, table, texts = {}, {}, Path(tmp) / "texts"
    texts.mkdir()
    system_rows, b1_rows = [], []
    for k, (s, b, gold, found, text) in CASES.items():
        doc, item = "d_" + k, "i_" + k
        runs[doc] = write_run(tmp, doc, found)
        (texts / (doc + ".md")).write_text(text, encoding="utf-8")
        table[item] = (doc, RULE)
        system_rows.append({"item_id": item, "cluster": doc, "label": s, "gold": gold})
        b1_rows.append({"item_id": item, "cluster": doc, "label": b, "gold": gold})
    return runs, table, texts, {"rows": system_rows, "empty": {}}, {"rows": b1_rows, "empty": {}}


def labels_of(rows):
    return {r["item_id"]: r["label"] for r in rows}


def test_gate_and_rule(tmp):
    runs, table, texts, system, b1 = fixture(tmp)
    passes, any_q = qr.quote_gate(table, runs, texts)
    p = {k: passes["i_" + k] for k in CASES}
    check("quote fields are present in the runs", any_q)
    check("quote in the text passes", p["a"])
    check("quote missing from the text fails", not p["b"])
    check("quote_b missing from the text fails the finding", not p["c"])
    check("whitespace and NFC differences still match", p["d"])
    check("a case difference does not match", not p["e"])
    check("a label with no finding has no quote", not p["f"])
    check("a quote under 12 characters or 2 tokens is no quote", not p["i"])
    check("no number-format normalisation", not p["j"])
    check("one passing finding of several keeps the item", p["k"])
    check("a finding with neither quote field is no quote", not p["l"])
    check("a finding of another rule is not this item's", not p["m"])
    check("quote_b alone, found, passes", p["n"])
    check("claim_not_met: matching quote with a non-document quote_b is kept", p["o"])
    check("claim_not_met: a quote that does not match fails", not p["q"])
    check("claim_not_met: quote_b alone is no quote", not p["r"])
    check("other relations still read quote_b", not p["c"])
    rows, counts, cov = qr.build_quote_arm(system, b1, LABELS, passes)
    final = labels_of(rows)
    check("differing item with quote in text keeps Shimmer", final["i_a"] == "FLAG" and final["i_d"] == "FLAG" and final["i_k"] == "FLAG" and final["i_n"] == "FLAG" and final["i_o"] == "FLAG", final)
    check("differing item without a passing quote takes B1",
          all(final["i_" + k] == "CLEAR" for k in "bcefijlmqr"), final)
    check("ABSTAIN goes to B1", final["i_g"] == "FLAG", final)
    check("agreeing item stays Shimmer", final["i_h"] == "CLEAR")
    check("rows are in item id order", [r["item_id"] for r in rows] == sorted(final))
    check("rule 2 counts", counts["rule2_applied"] == 15 and counts["rule2_kept_shimmer"] == 5 and counts["rule2_took_b1"] == 10, counts)
    check("rule 2 right and wrong counts", counts["rule2_kept_shimmer_right"] == 5 and counts["rule2_kept_shimmer_wrong"] == 0
          and counts["rule2_took_b1_right"] == 7 and counts["rule2_took_b1_wrong"] == 3, counts)
    check("sign test wins and losses", counts["sign_wins"] == 7 and counts["sign_losses"] == 3 and close(counts["sign_test_p"], 0.34375), counts)
    check("coverage is full here", close(cov, 1.0), cov)
    # a no-quote item and a plain quote item differ from fallback (c) exactly on rule 2 B1 takes
    arms, _c, _cv = fr.build_arms(system, b1, LABELS)
    fall = labels_of(arms["fallback"])
    check("arm (c) keeps Shimmer where (d) takes B1", all(fall["i_" + k] == "FLAG" for k in "bcefijlmqr"))
    # B1 unreadable: rule 2 does not apply, Shimmer stays
    b1x = {"rows": [dict(r, label=ABSTAIN) if r["item_id"] == "i_b" else dict(r) for r in b1["rows"]], "empty": {}}
    rows2, counts2, _cov = qr.build_quote_arm(system, b1x, LABELS, passes)
    check("B1 unreadable leaves Shimmer", labels_of(rows2)["i_b"] == "FLAG" and counts2["rule2_applied"] == 14, counts2)
    # a Shimmer label outside the label set goes to B1
    sx = {"rows": [dict(r, label="UNDECIDED") if r["item_id"] == "i_h" else dict(r) for r in system["rows"]], "empty": {}}
    rows3, _c3, _cov = qr.build_quote_arm(sx, b1, LABELS, passes)
    check("a label outside the set goes to B1", labels_of(rows3)["i_h"] == "CLEAR")
    return runs, table, texts, system, b1


def test_text_sources(tmp):
    # no text dir: the run's own saved model calls (payload text) are the text; JSON escapes read plain
    doc = "dz"
    run = write_run(tmp, doc, [finding(1, quote="He said \"stop here\" at noon")])
    folder = run / "audit" / "model_replies"
    folder.mkdir(parents=True)
    payload = json.dumps({"unit": "He said \"stop here\" at noon today"})
    (folder / "000001_x.json").write_text(json.dumps({"doc_id": doc, "payload": {"text": payload}}), encoding="utf-8")
    passes, any_q = qr.quote_gate({"iz": (doc, RULE)}, {doc: run}, None)
    check("text from saved model-call payloads, escapes undone", passes["iz"] and any_q, passes)
    (folder / "000001_x.json").write_text(json.dumps({"doc_id": doc, "sensitive": True, "payload": {"text": payload}}), encoding="utf-8")
    passes, _a = qr.quote_gate({"iz": (doc, RULE)}, {doc: run}, None)
    check("a run keeping no text fails every quote", not passes["iz"])
    # the quote must be in the document text, not merely in another finding of the run
    check("norm: NFC and whitespace only", qr.norm("aé  b\n") == "aé b" and qr.norm("Ab") == "Ab")
    check("min length rule", not qr.long_enough("5") and not qr.long_enough("abcdefghijklm") and qr.long_enough("abcdefg hijk"))


def prepared(tmp, runs, table, texts, system, b1, any_quote_override=None):
    listed = {r["item_id"]: r["cluster"] for r in system["rows"]}
    base = fr.prepared("cd", listed, system, b1)
    passes, any_q = qr.quote_gate(table, runs, texts)
    return qr.add_quote(base, system, b1, passes, any_q if any_quote_override is None else any_quote_override)


def test_report(tmp, world):
    runs, table, texts, system, b1 = world
    s = prepared(tmp, runs, table, texts, system, b1)
    check("set carries arm (d)", s["quote_scored"] and "quote" in s["arms"])
    q = qr.quote_entry(s, resamples=200)
    check("(d) full coverage figure", close(q["figure"], 14 / 17), q["figure"])
    check("(d) coverage beside it", close(q["coverage"], 1.0), q["coverage"])
    m = q["mcnemar_exact_quote_vs_b1"]
    check("McNemar exact (d) against B1", (m["quote_right_b1_wrong"], m["b1_right_quote_wrong"]) == (5, 0) and close(m["p"], 0.0625), m)
    m2 = q["mcnemar_exact_shimmer_vs_b1"]
    check("McNemar exact (a) against B1", (m2["shimmer_right_b1_wrong"], m2["b1_right_shimmer_wrong"]) == (8, 8) and close(m2["p"], 1.0), m2)
    t = q["sign_test_exact"]
    check("sign test exact on B1 takes", t["wins_b1_right_shimmer_wrong"] == 7 and t["losses_shimmer_right_b1_wrong"] == 3 and close(t["p"], 0.34375), t)
    check("sign test edge cases", qr.sign_test_exact(0, 0) == 1.0 and close(qr.sign_test_exact(5, 0), 2 / 32) and qr.sign_test_exact(2, 2) == 1.0)
    d = q["quote_minus_b1"]
    check("(d) minus B1 estimate and seed", close(d["value"], 5 / 17) and d["seed"] == 20261109, d)
    # two sets, pooled
    s2 = dict(s, reading="st_a")
    rep, pooled_c, pooled_d = qr.score_quote_sets([s, s2], resamples=200)
    check("pooled (d) item-weighted and set-equal", pooled_d is not None and close(pooled_d["item_weighted"]["value"], 5 / 17)
          and close(pooled_d["set_equal"]["value"], 5 / 17), pooled_d)
    check("(c) pooled is still given", pooled_c is not None)
    report = {"sets": rep, "pooled": pooled_c, "pooled_quote_gate": pooled_d}
    text = "\n".join(qr.summary_lines(report))
    check("summary names rule 2 counts", "rule 2 applied on 15 items: kept Shimmer 5" in text and "took B1 10" in text, text)
    check("summary names McNemar and sign test", "McNemar exact (d) against B1" in text and "sign test exact" in text)
    check("no banned word in printed output", not re.search(r"\b(passed|met|beat|beaten)\b", text.replace("The Board met", ""), re.I), text)
    check("no em dash", chr(0x2014) not in text)
    check("no item id in summary", not re.search(r"\bi_[a-n]\b", text), text)
    # a set whose runs hold no quote fields
    bare = {d: write_run(tmp, "bare_" + d, [finding(1, claim="x")]) for d in runs}
    s3 = prepared(tmp, bare, table, texts, system, b1)
    check("no quote fields: not scored", not s3["quote_scored"] and s3["quote_note"] == "not scored: no quote fields")
    rep3, _pc, pd3 = qr.score_quote_sets([s3], resamples=100)
    check("the report says it", rep3[0]["quote_gate"] == {"scored": False, "note": "not scored: no quote fields"} and pd3 is None, rep3[0]["quote_gate"])
    line = [x for x in qr.summary_lines({"sets": rep3, "pooled": None, "pooled_quote_gate": None}) if "quote gate" in x]
    check("summary line for a set not scored", bool(line) and "not scored: no quote fields" in line[0], line)


def test_by_relation(tmp, world):
    runs, table, texts, system, b1 = world
    rel, _a = qr.quote_gate_detail(table, runs, texts)
    passes = {i: qr.is_pass(v) for i, v in rel.items()}
    _rows, counts, _cov = qr.build_quote_arm(system, b1, LABELS, passes, rel)
    cell = lambda a, b, c, d, e: {"applied": a, "kept_shimmer_right": b, "kept_shimmer_wrong": c, "took_b1_right": d, "took_b1_wrong": e}  # noqa: E731
    want = {"(no relation)": cell(4, 4, 0, 0, 0), "claim_not_met": cell(1, 1, 0, 0, 0),
            "no finding": cell(2, 0, 0, 1, 1), "no passing finding": cell(8, 0, 0, 6, 2)}
    check("rule 2 counts split by the deciding finding's relation", counts["by_relation"] == want, counts["by_relation"])
    check("the split adds up to the totals", sum(v["applied"] for v in counts["by_relation"].values()) == counts["rule2_applied"])


def test_partial_run(tmp, world):
    runs, table, texts, system, b1 = world
    # an item with no Shimmer label is ABSTAIN (empty, missing) and so goes to B1
    sx = {"rows": [dict(r, label=ABSTAIN) if r["item_id"] == "i_a" else dict(r) for r in system["rows"]], "empty": {"i_a": "missing"}}
    s = prepared(tmp, runs, table, texts, sx, b1)
    final = labels_of(s["arms"]["quote"])
    check("an item with no Shimmer label goes to B1", final["i_a"] == "CLEAR" and s["quote_counts"]["rule2_applied"] == 14, s["quote_counts"])


def test_refusals_and_cli(tmp):
    qr.pinned_fallback()
    check("fallback_read is the pinned file", True)
    changed = Path(tmp) / "fallback_read_changed.py"
    shutil.copyfile(fr.__file__, changed)
    changed.write_bytes(changed.read_bytes() + b"\n# changed\n")
    try:
        qr.pinned_fallback(changed)
        check("a changed fallback_read.py is refused", False)
    except ValueError as exc:
        check("a changed fallback_read.py is refused", "pinned" in str(exc), exc)
    # a changed beta_read.py is refused through fallback_read's own pin
    real = fr.beta_read.__file__
    other = Path(tmp) / "beta_read_changed.py"
    other.write_bytes(Path(real).read_bytes() + b"\n# changed\n")
    fr.beta_read.__file__ = str(other)
    try:
        qr.pinned_sources()
        check("a changed beta_read.py is refused", False)
    except ValueError as exc:
        check("a changed beta_read.py is refused", "beta_read.py" in str(exc), exc)
    finally:
        fr.beta_read.__file__ = real
    qr.pinned_sources()
    out = Path(tmp) / "report.json"
    for label, call, fragment in (("k other than 1", lambda: qr.read([{"reading": "cd"}], out, k=2), "k is 1"),
                                  ("no set", lambda: qr.read([], out, k=1), "no set")):
        try:
            call()
            check(label + " is refused", False)
        except ValueError as exc:
            check(label + " is refused", fragment in str(exc), exc)
    out.write_text("{}", encoding="utf-8")
    try:
        qr.read([{"reading": "cd"}], out, k=1)
        check("an existing report is refused", False)
    except ValueError as exc:
        check("an existing report is refused", "exists" in str(exc), exc)
    specs = qr._specs_from_argv(["--reading", "cd", "--set-file", "S1", "--keys", "k1", "k2", "--b3-runs", "r.json",
                                 "--doc-text-dir", "T", "--b1-pass", "p1", "r1"])
    check("CLI: doc text dir and set block", specs[0]["doc_text_dir"] == "T" and specs[0]["b1_pass"] == [["p1", "r1"]], specs)
    try:
        qr._specs_from_argv(["--reading", "cd", "--set-file", "S", "--keys", "k", "--b1-pass", "p", "r"])
        check("a set without a B3 source is refused", False)
    except ValueError:
        check("a set without a B3 source is refused", True)
    plan = Path(tmp) / "plan.json"
    plan.write_text(json.dumps({"k": 1, "out": "o.json", "sets": [
        {"reading": "cd", "set_file": "S", "keys": ["k"], "b3_runs": "r.json", "b1_pass": [["p", "r"]], "doc_text_dir": "T"}]}), encoding="utf-8")
    p, specs = qr._specs_from_plan(plan)
    check("plan file lists the sets with the text dir", p["k"] == 1 and specs[0]["doc_text_dir"] == "T")


def main():
    with tempfile.TemporaryDirectory(prefix="shimmer_quote_checks_") as tmp:
        w1, w2 = Path(tmp) / "w1", Path(tmp) / "w2"
        w1.mkdir()
        w2.mkdir()
        world = test_gate_and_rule(w1)
        test_text_sources(Path(tmp))
        test_report(w2, world)
        test_by_relation(w1, world)
        test_partial_run(Path(tmp), world)
        test_refusals_and_cli(tmp)
    print("%d of %d checks failed" % (len(FAILED), COUNT[0]) if FAILED else "all %d checks ran clean" % COUNT[0])
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
