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
    return out


def main():
    results = checks()
    bad = [n for n, ok in results if not ok]
    for n, ok in results:
        print(("PASS " if ok else "FAIL ") + n)
    print("%d of %d checks passed" % (len(results) - len(bad), len(results)))
    # neutralise: a classifier that finds nothing must make the bad-fixture checks fail
    original = sg.classify
    sg.classify = lambda reply, reader, required: set()
    try:
        neutral = [n for n, ok in checks() if not ok]
    finally:
        sg.classify = original
    print("neutralised: %d checks failed (must be more than 0)" % len(neutral))
    restored = [n for n, ok in checks() if not ok]
    print("restored: %d checks failed (must be 0)" % len(restored))
    good = not bad and len(neutral) > 0 and not restored
    print("PASS" if good else "FAIL")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
