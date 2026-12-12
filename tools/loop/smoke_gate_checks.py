#!/usr/bin/env python3
"""Proofs for tools/loop/smoke_gate.py (draft rule 32): fixtures only, no model, no network.

A clean fixture passes (exit 0); an empty, unreadable (three kinds), cut, missing-field, refused and incomplete
fixture each fails (exit 1) in its own category; thresholds and --max work; an empty or missing replies file is a
fault (exit 2). Neutralised (the classifier finds nothing), every bad fixture wrongly passes, so the checks fail;
restored, they pass again.

    py -3.12 -X utf8 tools/loop/smoke_gate_checks.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_gate as sg  # noqa: E402

GOOD = {"text": '{"answer": "yes", "fields": {"statement": ["a"]}}', "ok": True, "output_tokens": 40, "max_new_tokens": 2048}


def reply(**kw):
    return dict(GOOD, **kw)


BAD = {
    "empty": reply(text="   "),
    "empty_backend": reply(ok=False),
    "unreadable_none": reply(text="I think the answer is yes."),
    "unreadable_invalid": reply(text='{"answer": "yes",, }'),
    "unreadable_nonobject": reply(text="[1, 2, 3]"),
    "cut": reply(output_tokens=2048),
    "cut_flag": reply(length_reached_allowance=True),
    "missing_field": reply(text='{"answer": "yes", "fields": {}}'),
    "refused": reply(refused=True),
}
WANT = {"empty": "empty", "empty_backend": "empty", "unreadable_none": "unreadable",
        "unreadable_invalid": "unreadable", "unreadable_nonobject": "unreadable", "cut": "cut",
        "cut_flag": "cut", "missing_field": "missing_field", "refused": "refused"}
REQUIRE = ["answer", "fields.statement"]

# D-1530: the Tier 0 reply shape (CHANGE:/REASON:/ANSWER: lines), a few invented lines in the shape of the real smoke's
# replies, never the real file.
T0 = {
    "two_changes": 'CHANGE: "teh cat" -> "the cat"\nREASON: A spelling slip.\nANSWER: edit\n\n'
                   'CHANGE: "dog sat" -> "dog sat."\nREASON: The full stop is missing.\nANSWER: edit',
    "no_change": "ANSWER: no change",
    "one_change": 'CHANGE: "trianees" -> "trainees"\nREASON: The correct spelling is "trainees."\nANSWER: edit',
}
T0_BAD = {
    "prose_only": "I think the text is fine as it is.",
    "change_without_new_words": 'CHANGE: "teh cat"\nANSWER: edit',
}


# D-1533: the reason job's replies, one line each, read against the batch's own documents (a small fixture batch).
BATCH = {"sha256": "f" * 64, "documents": [
    {"id": "d1", "text": "The fund pays 400 in May. The club pays the rest of it.",
     "shown": "The fund pays 600 in May. The club pays the rest of it.", "fault": {"old": "600", "new": "400"}},
    {"id": "d2", "text": "Receipts are kept for a year.", "shown": "Receipts are kept for a year.", "fault": None}]}
R_GOOD = 'The "600" should be "400" because the fund pays 400.'
R_BAD = {"empty_text": "", "unsure": "UNSURE", "two_lines": "One line.\nAnd another.", "no_quote": "Just words about it.",
         "quote_not_in_text": 'The figure "700" is odd.'}


def rr(text, id="d1", **kw):
    return dict(GOOD, id=id, text=text, **kw)


# D-1533: the guideline rule writer's replies (prompts of tools/tier0_guidelines.py prompt --kind rules), one rule each.
RULE_GOOD = ("CATEGORY: spelling\nRULE: Check that every word is spelled in one way throughout the page.\n"
             "SUPPORT: W1, W2, W3")
RULE_BAD = {"change_shape": 'CHANGE: "teh cat" -> "the cat"\nREASON: A spelling slip.\nANSWER: edit',
            "no_rule_line": "CATEGORY: spelling\nSUPPORT: W1, W2",
            "no_category_line": "RULE: Check every word.\nSUPPORT: W1, W2",
            "prose_only": "Here is a rule about spelling."}


def ru(text, id="rule-spelling", **kw):
    return dict(GOOD, id=id, text=text, **kw)


def t0(text, **kw):
    return dict(GOOD, text=text, **kw)


def cli(rows, *extra):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "r.jsonl"
        p.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        args = ["--replies", str(p)]
        for r in REQUIRE:
            args += ["--require", r]
        return sg.main(args + list(extra))


def checks():
    out = []

    def check(name, ok):
        out.append((name, bool(ok)))

    check("clean fixture passes", cli([GOOD, GOOD, GOOD]) == 0)
    for name, bad in BAD.items():
        res = sg.run_gate([GOOD, bad], REQUIRE)
        check("%s fails in category %s" % (name, WANT[name]), res["status"] == "FAIL" and WANT[name] in res["over"])
        check("%s fails through the CLI (exit 1)" % name, cli([GOOD, bad]) == 1)
    check("completeness red lines fail as incomplete",
          sg.run_gate([GOOD], REQUIRE, completeness=lambda: 2)["over"] == {"incomplete": 2})
    check("completeness clean passes", sg.run_gate([GOOD], REQUIRE, completeness=lambda: 0)["status"] == "PASS")
    check("threshold --max refused=1 admits one refusal", cli([GOOD, BAD["refused"]], "--max", "refused=1") == 0)
    check("threshold --max refused=1 refuses two", cli([BAD["refused"], BAD["refused"]], "--max", "refused=1") == 1)
    check("an unknown category is a fault (exit 2)", cli([GOOD], "--max", "nope=1") == 2)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "e.jsonl"
        p.write_text("", encoding="utf-8")
        check("an empty replies file is a fault (exit 2), never a pass", sg.main(["--replies", str(p)]) == 2)
        check("a missing replies file is a fault (exit 2)", sg.main(["--replies", str(Path(d) / "x")]) == 2)
    res = sg.run_gate([GOOD, BAD["empty"]], REQUIRE)
    text = json.dumps(res)
    check("the counts hold no reply text", "answer" not in text.replace('"answer"', "") or "yes" not in text)
    # the Tier 0 reply form (D-1530)
    good = [t0(v) for v in T0.values()]
    res = sg.run_gate(good, (), form="tier0")
    check("tier0: the shape of the smoke replies is clean", res["status"] == "PASS" and res["clean"] == 3
          and not any(res["counts"].values()))
    check("tier0: the record names its form", res["reply_form"] == "tier0" and sg.run_gate([GOOD], REQUIRE)["reply_form"] == "json")
    for name, text in T0_BAD.items():
        bad = sg.run_gate(good + [t0(text)], (), form="tier0")
        check("tier0: %s is counted unreadable" % name, bad["counts"]["unreadable"] == 1 and bad["status"] == "FAIL")
    oq = sg.tier0_reader()
    check("tier0: readable is exactly what the project's reader reads",
          all(sg.tier0_readable(t0(t), oq) == (oq.from_reply("x", "", t)[0] is not None) for t in [*T0.values(), *T0_BAD.values()]))
    check("tier0: an empty reply is empty, not unreadable",
          sg.run_gate(good + [t0("  ")], (), form="tier0")["counts"] == dict(sg.run_gate(good, (), form="tier0")["counts"], empty=1))
    check("tier0: a cut reply is still cut", sg.run_gate(good + [t0(T0["one_change"], output_tokens=2048)], (), form="tier0")["counts"]["cut"] == 1)
    check("tier0 through the CLI: clean exit 0, an unreadable reply exit 1",
          cli(good, "--reply-form", "tier0") == 0 and cli(good + [t0(T0_BAD["prose_only"])], "--reply-form", "tier0") == 1)
    # the JSON form is unchanged
    check("json form unchanged: a Tier 0 reply is still unreadable there",
          sg.run_gate([GOOD, t0(T0["one_change"])], REQUIRE)["counts"]["unreadable"] == 1)
    check("json form unchanged: the clean and the bad fixtures give the same counts",
          sg.run_gate([GOOD, GOOD], REQUIRE)["counts"] == dict.fromkeys(sg.CATEGORIES, 0)
          and sg.run_gate([GOOD, BAD["unreadable_none"]], REQUIRE, form="json")["counts"]["unreadable"] == 1)
    # the reason form (D-1533)
    rg = sg.run_gate([rr(R_GOOD)], (), form="reason", batch=BATCH)
    check("reason: a reply the job's reader keeps is clean, the form and the batch are recorded",
          rg["status"] == "PASS" and rg["clean"] == 1 and rg["reply_form"] == "reason" and rg["batch_sha256"] == "f" * 64)
    for name, text in R_BAD.items():
        res = sg.run_gate([rr(R_GOOD), rr(text)], (), form="reason", batch=BATCH)
        want = "empty" if name == "empty_text" else "unreadable"
        check("reason: %s is counted %s" % (name, want), res["counts"][want] == 1 and res["status"] == "FAIL")
    check("reason: a reply to no document of the batch is unreadable",
          sg.run_gate([rr(R_GOOD, id="nope")], (), form="reason", batch=BATCH)["counts"]["unreadable"] == 1)
    ogl = sg.reason_reader()
    check("reason: readable is exactly what the job's own reader keeps",
          all(sg.reason_readable(rr(t), ogl, BATCH) == (ogl.reason_problem(t, BATCH["documents"][0], ogl.config()) is None)
              for t in [R_GOOD, *R_BAD.values()]))
    try:
        sg.run_gate([rr(R_GOOD)], (), form="reason")
        check("reason: no batch is refused", False)
    except sg.Fault:
        check("reason: no batch is refused", True)
    # the rules form (D-1533)
    rg = sg.run_gate([ru(RULE_GOOD)], (), form="rules")
    check("rules: a well-formed rule reply is clean and the form is recorded",
          rg["status"] == "PASS" and rg["clean"] == 1 and rg["reply_form"] == "rules")
    check("rules: an empty reply is empty, never clean",
          sg.run_gate([ru(RULE_GOOD), ru("  ")], (), form="rules")["counts"]["empty"] == 1)
    check("rules: a reply with no text field is not clean", sg.run_gate([ru(None)], (), form="rules")["status"] == "FAIL")
    for name, text in RULE_BAD.items():
        res = sg.run_gate([ru(RULE_GOOD), ru(text)], (), form="rules")
        check("rules: %s is counted unreadable" % name, res["counts"]["unreadable"] == 1 and res["status"] == "FAIL")
    tg = sg.rules_reader()
    check("rules: readable is exactly what the guideline tool's reader takes",
          all(sg.rules_readable(ru(t), tg) == tg.readable(ru(t)) for t in [RULE_GOOD, *RULE_BAD.values(), ""]))
    check("rules: a rule that accept would refuse for its policy is still readable",
          sg.rules_readable(ru("CATEGORY: not-a-category\nRULE: " + "word " * 80 + "\nSUPPORT: none"), tg))
    check("rules: the other forms still do not read a rule reply",
          sg.run_gate([ru(RULE_GOOD)], REQUIRE)["counts"]["unreadable"] == 1 and sg.run_gate([ru(RULE_GOOD)], (), form="tier0")["counts"]["unreadable"] == 1)
    try:
        sg.run_gate([GOOD], REQUIRE, form="nope")
        check("an unknown reply form is refused", False)
    except sg.Fault:
        check("an unknown reply form is refused", True)
    return out


def main():
    results = checks()
    bad = [n for n, ok in results if not ok]
    for n, ok in results:
        print(("PASS " if ok else "FAIL ") + n)
    print("%d of %d checks passed" % (len(results) - len(bad), len(results)))
    # neutralise: a classifier that finds nothing must make the bad-fixture checks fail
    original = sg.classify
    sg.classify = lambda *a, **k: set()
    try:
        neutral = [n for n, ok in checks() if not ok]
    finally:
        sg.classify = original
    # neutralise the Tier 0 reader both ways: reading everything must fail the unreadable proofs, reading nothing the clean one
    reader, tier0_off = sg.tier0_readable, {}
    for label, fn in (("reads everything", lambda r, o: True), ("reads nothing", lambda r, o: False)):
        sg.tier0_readable = fn
        try:
            tier0_off[label] = [n for n, ok in checks() if not ok and n.startswith("tier0")]
        finally:
            sg.tier0_readable = reader
    reader2 = sg.reason_readable
    for label, fn in (("reads everything", lambda r, o, b: True), ("reads nothing", lambda r, o, b: False)):
        sg.reason_readable = fn
        try:
            tier0_off["reason " + label] = [n for n, ok in checks() if not ok and n.startswith("reason")]
        finally:
            sg.reason_readable = reader2
    reader3 = sg.rules_readable
    for label, fn in (("reads everything", lambda r, o: True), ("reads nothing", lambda r, o: False)):
        sg.rules_readable = fn
        try:
            tier0_off["rules " + label] = [n for n, ok in checks() if not ok and n.startswith("rules")]
        finally:
            sg.rules_readable = reader3
    for label, failed in tier0_off.items():
        print("tier0 reader %s: %d tier0 checks failed (must be more than 0)" % (label, len(failed)))
    print("neutralised: %d checks failed (must be more than 0)" % len(neutral))
    restored = [n for n, ok in checks() if not ok]
    print("restored: %d checks failed (must be 0)" % len(restored))
    good = not bad and len(neutral) > 0 and not restored and all(tier0_off.values())
    print("PASS" if good else "FAIL")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
