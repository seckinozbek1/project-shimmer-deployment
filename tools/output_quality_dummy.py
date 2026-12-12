#!/usr/bin/env python3
"""A made-up set for a dry run of the small training run (tools/output_quality_train.py dry-run): four invented
documents, two test and two training, their key, a BEFORE and an AFTER run's replies and answers to the page. Every
word of it was written by Claude for this dry run: it is no data, it trains nothing, and no file of it is ever kept
under benchmark/baselines (output_quality_set.dummy refuses a made-up set in the real set's folder).

    py -3.12 -X utf8 tools/output_quality_dummy.py --out FOLDER

FOLDER is written new: documents.json, documents_2.json (empty), planted.json, planted_2.json, prompt.json (the real
reply form, copied), before.jsonl, after.jsonl and answers.json (the page's answers, schema output-quality-answers-v2,
on the page these BEFORE replies give).
"""
from __future__ import annotations

import argparse
import contextlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import output_quality_page as page  # noqa: E402
import output_quality_set as oqs  # noqa: E402

NOTE = "made up by Claude for a dry run of the training pipeline: no data, never a training target, never kept as data"
DOCS = [
    ("dt1", "test", "policy", "Staff must lock the office every evening. The alarm code are changed each month."),
    ("dt2", "test", "letter", "Dear Ms Rivera, thank you for your call today. We will send the forms next week."),
    ("dl1", "training", "policy", "The committee will recieve the report on Monday. Members must submits their votes by Friday."),
    ("dl2", "training", "letter", "Thank you for your letter of 3 May. We has reviewed the request. A reply will follow soon."),
]
PLANTED = {"clean": ["dt2"], "faults": [{"id": "dt1", "find": "code are changed", "accept": ["code is changed"]},
                                        {"id": "dl1", "find": "recieve", "accept": ["receive"]},
                                        {"id": "dl1", "find": "must submits", "accept": ["must submit"]},
                                        {"id": "dl2", "find": "We has reviewed", "accept": ["We have reviewed"]}]}
BEFORE = {
    "dt1": 'CHANGE: "The alarm code are changed" -> "The alarm codes are changed"\nREASON: The noun and the verb did not agree.\nANSWER: edit',
    "dt2": 'CHANGE: "send the forms" -> "post the forms"\nREASON: It is plainer.\nANSWER: edit',
    "dl1": 'CHANGE: "recieve" -> "receive"\nREASON: A spelling error.\nANSWER: edit',
    "dl2": 'CHANGE: "We has reviewed" -> "We reviewed"\nREASON: The verb did not agree.\n'
           'CHANGE: "follow soon" -> "follow shortly"\nREASON: A smoother word.\nANSWER: edit',
}
AFTER = {
    "dt1": 'CHANGE: "code are changed" -> "code is changed"\nREASON: The verb agrees with "code".\nANSWER: edit',
    "dt2": "ANSWER: no change",
    "dl1": 'CHANGE: "recieve" -> "receive"\nREASON: A spelling error.\nCHANGE: "submits" -> "submit"\nREASON: A grammar error.\nANSWER: edit',
    "dl2": 'CHANGE: "We has reviewed" -> "We have reviewed"\nREASON: The verb did not agree.\nANSWER: edit',
}
# His answers, as the page writes them: a better wording with a "Bu da olur" alternative and an "either" on a test
# document; on the training side a change rated right with a missed error and its alternative, a better wording with
# its alternative, and an "either".
ANSWERS = {
    "test_only": {
        "dt1": {"changes": {"0": {"verdict": "better", "reason": "right", "text": "The alarm code is changed each month.",
                                  "also": ["The alarm codes are changed each month."], "kinds": ["grammar"]}}, "missed": "no"},
        "dt2": {"changes": {"0": {"verdict": "either", "reason": "partly"}}, "missed": "no"},
    },
    "training_only": {
        "dl1": {"changes": {"0": {"verdict": "good", "reason": "right"}}, "missed": "yes",
                "found": {"1": {"text": "Members must submit their votes by Friday.", "also": ["Members must send their votes by Friday."],
                                "kinds": ["grammar"]}}},
        "dl2": {"changes": {"0": {"verdict": "better", "reason": "partly", "text": "We have reviewed the request.",
                                  "also": ["We have now reviewed the request."], "kinds": ["grammar"]},
                            "1": {"verdict": "either", "reason": "right"}}, "missed": "no"},
    },
}


@contextlib.contextmanager
def home(folder):
    """output_quality_set reads its documents, key and form from `folder` while this lasts."""
    kept = oqs.HOME
    oqs.HOME = Path(folder)
    try:
        yield Path(folder)
    finally:
        oqs.HOME = kept


def rows(replies, prompts):
    asked = {p["id"]: p for p in prompts["prompts"]}
    return [{"id": i, "text": t, "user_sha256": asked[i]["user_sha256"], "rendered_sha256": "dummy",
             "max_new_tokens": asked[i]["max_new_tokens"]} for i, t in replies.items()]


def write(out):
    """Write the made-up set into a new folder; returns the folder."""
    out = Path(out)
    out.mkdir(parents=True)
    docs = [{"id": i, "split": s, "kind": k, "origin": "dummy", "dummy": True, "text": t} for i, s, k, t in DOCS]
    files = {"documents.json": {"dummy": NOTE, "documents": docs}, "documents_2.json": {"dummy": NOTE, "documents": []},
             "planted.json": dict(PLANTED, dummy=NOTE), "planted_2.json": {"dummy": NOTE, "clean": [], "faults": []}}
    for name, value in files.items():
        (out / name).write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8", newline="\n")
    shutil.copyfile(oqs.REAL_HOME / "prompt.json", out / "prompt.json")
    with home(out):
        prompts = oqs.prompts_value("all")
        for name, replies in (("before.jsonl", BEFORE), ("after.jsonl", AFTER)):
            (out / name).write_text("".join(json.dumps(r) + "\n" for r in rows(replies, prompts)), encoding="utf-8", newline="\n")
        value = page.page_value(BEFORE)
    answers = dict(ANSWERS, schema=page.ANSWERS_SCHEMA, set=page.set_id(value), dummy=NOTE)
    (out / "answers.json").write_text(json.dumps(answers, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    if a.out.exists():
        print("refused: the output folder exists")
        return 2
    print("a made-up set of %d documents written to %s (dummy, no data)" % (len(DOCS), write(a.out).as_posix()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
