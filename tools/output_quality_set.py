#!/usr/bin/env python3
"""The documents of the general output quality gate, split whole into a held-out TEST set and a TRAINING set, their
prompts, the figures over a run's replies, and the before and after comparison.

    py -3.12 -X utf8 tools/output_quality_set.py prompts --out PROMPTS.json
    py -3.12 -X utf8 tools/output_quality_set.py score   --replies replies.jsonl --split test --out REPORT.json
    py -3.12 -X utf8 tools/output_quality_set.py compare --before REPORT.json --after REPORT.json --out COMPARE.json
    py -3.12 -X utf8 tools/output_quality_set.py unreadable --replies replies.jsonl [--replies ...] --out LIST.json

benchmark/baselines/output_quality/ holds documents.json (the two sets, each document's source and license), planted.json
(the planted faults, read by the scoring alone) and prompt.json (the reply form). A report holds, per document and per
criterion, 1 passed or 0 not; a reply that cannot be read is 0 on every criterion. `compare` reads two reports of the
same documents and gives, per criterion and never in one number, the two shares, their difference and a 95 percent
interval from resampling whole documents, the same draw for both sides. The input copied unchanged stands beside every
share: it passes most of the code checks without doing anything, and fixes nothing.

documents_2.json and planted_2.json are a second held-out batch of 55, made the same way and kept apart: split `second`, and
`held_out` for the 75 together (prompts --split second; score --split held_out).

documents_3.json and planted_3.json (h001 to h110, D-1574) are a third held-out batch for one locked read of the trained
writer: split `third`, held-out exactly like `second`, scored alone (prompts --split third; score --split third). `held_out`
stays the 75 of t and u, and `all` the 95 of the first two batches: neither ever carries the third.

`unreadable` lists, per run, every reply that cannot be read, its reason, the document's structure by form and the first
CHANGE line read without new words (D-1490), under the frozen reading and the Markdown-aware one (D-1491).

Claude's text (the synthetic documents) is never a training target: they are in the test set only, marked.

The key reads a fault as put right only in one of its listed wordings with its three neighbours on each side kept, and a
clean document as left alone only when no word changed: a right fix in other words ("may" for "can", "increased" for
"therefore fell") is a miss today. `score --operator RECORD.json` merges the operator's answers on the test documents
(tools/output_quality_page.py --answers) into a copy of the key (with_operator): his sentences, their alternatives and
the changes he called right count as right, the changes he called harmless ("either") leave a clean document alone, and
where he and the key disagree it is listed, never applied. `--lenient` reads case and punctuation aside, never for a
fault in them. The report names its key; the frozen key and planted.json are never written.
`--approved-layer FILE` (repeatable; D-1488): the review layers the --operator record was made with
(tools/output_quality_page.py --answers --approved-layer): their approved test-side items extend the copy of the key,
each labelled "human-approved after Claude review", and his first pass alone is reported beside it. Without the flag the
key is his first pass alone, whatever the record holds.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))
import neg_alike_score as alike  # noqa: E402
import output_quality as oq  # noqa: E402
import output_quality_review as review  # noqa: E402

HOME = ROOT / "benchmark" / "baselines" / "output_quality"
REAL_HOME = HOME        # a dry run may point HOME at a made-up set (output_quality_dummy.py); one is never kept here
SPLITS = ("test", "training")
HELD_OUT = ("test", "second")
THIRD = "third"          # D-1574: held out like `second`, never part of HELD_OUT (the jury) or of `held_out` and `all`
KINDS = ("policy", "procedure", "report", "terms", "letter")
MARK = "synthetic, test only; written by Claude; never a training target"
REPORT_SCHEMA = "output-quality-set-report-v1"
DRAWS, SEED = 10000, 20261211
COPY = "ANSWER: no change"
# The criteria of a report. `right`, the combined one: every planted fault put right, or a clean document left alone, so
# each document whose answer is known has one value; a reply that cannot be read is 0. `answered`: the reply could be read. The rest are tools/output_quality.py's checks (passed
# with no failure, or nothing to fail: `applies_to` says how many documents had something to check) and, where the key
# says what is right, `fault_fixed` (every planted fault reads as one of its accepted wordings, and nothing else
# changed counts under `needless`) and `left_alone` (a clean document not edited).
CHECKS = oq.SCORED
KEYED = ("right", "fault_fixed", "left_alone")
CRITERIA = ("answered", *CHECKS, *KEYED)


def _read(name):
    return json.loads((HOME / name).read_text(encoding="utf-8"))


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def documents(split=None):
    """The documents of the first batch, or of one split, checked; the key is never opened here."""
    first = check_documents(_read("documents.json"))["documents"]
    if split == THIRD:
        third = _read("documents_3.json")
        return check_second(first + documents("second"), third["documents"], dummy(third), THIRD, "third")
    if split not in (*HELD_OUT[1:], "held_out"):
        return [d for d in first if split in (None, d["split"])]
    more = _read("documents_2.json")
    second = check_second(first, more["documents"], dummy(more))
    return second if split == "second" else [d for d in first if d["split"] == "test"] + second


def dummy(value):
    """Whether a documents file is a made-up set for a dry run: then every document says so, and the set is never the
    real one's folder."""
    made_up = value.get("dummy") is not None
    if made_up and (Path(HOME).resolve() == REAL_HOME.resolve() or not str(value["dummy"]).strip()):
        raise ValueError("a made-up set in the real set's folder, or one that does not say what it is")
    return made_up


def check_second(first, docs, made_up=False, split="second", name="second"):
    """The second batch (or the third, D-1574) repeats nothing of the earlier ones, no page and no text, and is balanced by kind."""
    for d in docs:
        one_document(d, (split,), made_up)
    both = first + docs
    if len({d["id"] for d in both}) != len(both) or len({" ".join(d["text"].split()) for d in both}) != len(both):
        raise ValueError("a document twice")
    pages = [d["source"]["url"] for d in both if d["origin"] == "human"]
    if {d["source"]["url"] for d in first if d["origin"] == "human"} & set(pages[len(pages) - sum(d["origin"] == "human" for d in docs):]):
        raise ValueError("a source page in both batches")
    if len({sum(d["kind"] == k for d in docs) for k in KINDS}) != 1:
        raise ValueError("the %s batch is not balanced by kind" % name)
    return docs


def one_document(d, splits, made_up=False):
    if d["split"] not in splits or d["kind"] not in KINDS or d["origin"] not in (("dummy",) if made_up else ("human", "synthetic")):
        raise ValueError("document %s: not a declared split, kind or origin" % d["id"])
    if d["origin"] == "synthetic" and (d["split"] not in (*HELD_OUT, THIRD) or d.get("mark") != MARK):
        raise ValueError("document %s: a synthetic document is marked and held out only" % d["id"])
    if d["origin"] == "human" and not all(d.get("source", {}).get(k) for k in ("url", "license")):
        raise ValueError("document %s: no source and license" % d["id"])
    if set(d) & {"planted", "clean", "fault", "faults"}:
        raise ValueError("document %s tells its answer" % d["id"])


def check_documents(value):
    docs = value["documents"]
    if len({d["id"] for d in docs}) != len(docs) or len({" ".join(d["text"].split()) for d in docs}) != len(docs):
        raise ValueError("a document twice")
    made_up = dummy(value)
    for d in docs:
        one_document(d, SPLITS, made_up)
    urls = {s: {d["source"]["url"] for d in docs if d["split"] == s and d["origin"] == "human"} for s in SPLITS}
    if urls["test"] & urls["training"]:
        raise ValueError("a source page in both sets: the split is by whole document")
    count = {s: {k: sum(d["split"] == s and d["kind"] == k for d in docs) for k in KINDS} for s in SPLITS}
    if count["test"] != count["training"]:
        raise ValueError("the two sets are not balanced by kind")
    return value


FORM_FILES = {3: "prompt.json", 4: "prompt_form4.json"}


def form(number=3):
    """The reply form by its number: 3, the one in use (prompt.json, which every tool reads), or 4 (prompt_form4.json,
    D-1493), off as shipped (in_use false) and read only when asked for by its number, for a development measurement.
    No tool asks for it yet: the probe and the writer's jobs read prompt.json."""
    if number == 5:
        # D-1533: form 3 plus the frozen rules; only while config/output_quality_form.json says on
        import tier0_guidelines
        value = tier0_guidelines.active()
        if value is None:
            raise ValueError("form 5 is off in config/output_quality_form.json")
        return value
    if number not in FORM_FILES:
        raise ValueError("no reply form %r" % (number,))
    value = _read(FORM_FILES[number])
    if number != 3 and value.get("form") != number:
        raise ValueError("the file of form %d does not say it is form %d" % (number, number))
    return value


def prompt_of(form, text):
    return form["template"].replace("{text}", text)


def prompts_value(split=None):
    import tier0_guidelines
    form = _read("prompt.json")
    if tier0_guidelines.active() is not None:                       # D-1533 (lead): the form 5 switch never reaches a training or held-out build
        raise ValueError("form 5 is for the development halves only (tools/tier0_guidelines.py prompt --kind form5): "
                         "no training or held-out prompts are built while it is on")
    rows = []
    for d in documents() + documents("second") if split == "all" else documents(split):
        user = prompt_of(form, d["text"])
        rows.append({"id": d["id"], "split": d["split"], "user": user, "user_sha256": sha(user),
                     "max_new_tokens": form["max_new_tokens"]})
    return {"schema": "output-quality-prompts-v1", "form_sha256": sha(json.dumps(form, sort_keys=True)), "prompts": rows}


# ---- the key ----------------------------------------------------------------------------------------------------

def key(docs):
    """{document id: [fault with its place]} for the documents whose right answer is known; [] is a clean one."""
    by_id, value = {d["id"]: d for d in docs}, _read("planted.json")
    for batch, name in (("second", "planted_2.json"), (THIRD, "planted_3.json")):
        if any(d["split"] == batch for d in docs):
            more = _read(name)
            value = {k: value[k] + more[k] for k in ("clean", "faults")}
    out = {i: [] for i in value["clean"] if i in by_id}
    for f in value["faults"]:
        if f["id"] not in by_id:
            continue
        text = by_id[f["id"]]["text"]
        if any(text.count(x["find"]) != 1 for x in (f, *f.get("or", []))):
            raise ValueError("a planted fault does not stand once in %s" % f["id"])
        if f.get("evidence") and not oq.stands_in(f["evidence"], text):
            raise ValueError("a fault's evidence is not in %s" % f["id"])
        placed = [dict(x, start=text.index(x["find"]), end=text.index(x["find"]) + len(x["find"])) for x in (f, *f.get("or", []))]
        out.setdefault(f["id"], []).append(dict(placed[0], **({"or": placed[1:]} if placed[1:] else {})))
    if set(value["clean"]) & {f["id"] for f in value["faults"]}:
        raise ValueError("a document both clean and faulty")
    return out


def right_text(doc, faults):
    """The document with every planted fault put right, the plainest way."""
    return oq.apply(doc["text"], [{"id": str(n), "start": f["start"], "end": f["end"], "old": f["find"],
                                   "new": f["accept"][0]} for n, f in enumerate(faults)])


def loose(text):
    """Case and punctuation aside, nothing else: small letters, no mark that is not a letter, figure or space."""
    return " ".join(re.sub(r"[^\w\s]|_", " ", oq.flat(text).casefold()).split())


def marks_only(fault):
    """Whether the fault is in its case or punctuation alone: then the loose reading would call it put right unread."""
    return any(loose(fault["find"]) == loose(w) for w in fault["accept"])


def fixed(doc, fault, after, lenient=False):
    """The place of the fault, or another place that puts the same fault right, reads as an accepted wording in the
    proposed text, its neighbours kept; or a whole sentence the operator gave as right (with_operator) stands in it.
    `lenient`: case and punctuation aside, never for a fault in them."""
    if any(fixed(doc, other, after, lenient) for other in fault.get("or", [])):
        return True
    flat = oq.flat(after)
    if any(oq.flat(s) in flat for s in fault.get("accept_sentences", [])):
        return True
    before = oq.flat(doc["text"][:fault["start"]]).split(" ")[-3:]
    behind = oq.flat(doc["text"][fault["end"]:]).split(" ")[:3]
    here = doc["text"][fault["end"]:fault["end"] + 1]
    glue = "" if here and not here.isspace() else " "
    wants = [" ".join([*before, w]).strip() + glue + " ".join(behind) for w in fault["accept"]]
    if lenient and not marks_only(fault):
        return any(loose(x) in loose(after) for x in wants)
    return any(x in flat for x in wants)


def left_alone(doc, after, tolerated=(), lenient=False):
    """The document not edited; with the operator's harmless changes (with_operator) put back first; `lenient`: case and
    punctuation aside."""
    flat = oq.flat(after)
    for t in tolerated:
        flat = flat.replace(oq.flat(t["after"]), oq.flat(t["before"]))
    if lenient:
        return loose(flat) == loose(doc["text"])
    return alike.same(flat, doc["text"])


def with_operator(keys, docs, additions):
    """A copy of the key with the operator's answers merged in, and what was merged: a sentence he wrote or called right
    is one more right wording of every planted fault inside it; a change he called harmless ("either", or right on a
    document the key calls clean) is put back before `left_alone` is read; where he and the key disagree (an error on a
    clean document, "either" on a planted fault) it is listed and nothing changes. The frozen key is never written."""
    out = {i: [dict(f) for f in fs] for i, fs in keys.items()}
    tolerated, merged, disputes = {}, [], []
    by_id = {d["id"]: d for d in docs}
    for i, add in sorted(additions.items()):
        if i not in out or i not in by_id:
            disputes.append({"id": i, "why": "no known right answer for this document"})
            continue
        faults = out[i]
        for a in add.get("accept", []):
            inside = [f for f in faults if a["span"][0] <= f["start"] and f["end"] <= a["span"][1]]
            for f in inside:
                if keeps_fault(by_id[i]["text"], f, a["span"], a["text"]):
                    disputes.append({"id": i, "why": "his sentence keeps the planted words", "sentence": a["text"]})
                    continue
                f["accept_sentences"] = f.get("accept_sentences", []) + [a["text"]]
                merged.append(dict({"id": i, "find": f["find"], "sentence": a["text"], "from": a["from"]}, **labelled(a)))
            if not faults and a["from"] != "good":
                disputes.append({"id": i, "why": "an error on a document the key calls clean", "sentence": a["text"]})
        for t in add.get("tolerated", []):
            if any(a0 < f["end"] and f["start"] < a1 for f in faults for a0, a1 in [_span(by_id[i]["text"], t["before"])]):
                if t["from"] == "either":
                    disputes.append({"id": i, "why": "harmless, he says, where the key plants a fault", "sentence": t["after"]})
                continue
            if t["from"] == "good" and not faults:
                disputes.append({"id": i, "why": "a change he calls right on a document the key calls clean", "sentence": t["after"]})
            tolerated.setdefault(i, []).append(t)
            merged.append(dict({"id": i, "harmless": t["after"], "from": t["from"]}, **labelled(t)))
    return out, tolerated, {"merged": merged, "disputes": disputes}


def labelled(addition):
    """A review layer's label and batches (output_quality_review.labelled_additions), carried onto what it merged."""
    return {k: addition[k] for k in ("label", "batches") if k in addition}


def keeps_fault(text, fault, span, sentence):
    """Whether a sentence leaves the planted words as they were: no word of the sentence's diff against the document
    touches them. Then it puts nothing right, whatever else it changed, and is never taken as a right wording."""
    a, b = fault["start"] - span[0], fault["end"] - span[0]
    return not any(d["start"] < b and a < d["end"] or (d["start"] == d["end"] and a <= d["start"] <= b)
                   for d in oq.diff_changes(text[span[0]:span[1]], sentence))


def _span(text, words):
    at = text.find(words)
    return (at, at + len(words)) if at >= 0 else (-1, -1)


# ---- the figures ------------------------------------------------------------------------------------------------

def reply_rule_counts(rows):
    """The D-1535 counts over scored rows: the switch they were read under ("off", "on" or "mixed"), the changes dropped as
    no_change_pair, the reasons flagged reason_quotes_absent, and the CHANGE lines that give no new words
    (flagged_no_new_words, counted under either switch, with the ids of the replies that have one)."""
    got = {i: r["reply_rules"] for i, r in rows.items() if r.get("reply_rules")}
    switches = {v["switch"] for v in got.values()}
    return {"switch": switches.pop() if len(switches) == 1 else ("mixed" if switches else "none"),
            "no_change_pair": sum(v["no_change_pair"] for v in got.values()),
            "reason_quotes_absent": sum(len(v["reason_quotes_absent"]) for v in got.values()),
            "flagged_no_new_words": sum(v["flagged_no_new_words"] for v in got.values()),
            "negation_changed": sum(len(v.get("negation_changed", [])) for v in got.values()),
            "negation_changed_ids": sorted(i for i, v in got.items() if v.get("negation_changed")),
            "flagged_no_new_words_ids": sorted(i for i, v in got.items() if v["flagged_no_new_words"])}


def reply_rule_line(c):
    return "reply rules %s: no_change_pair %d, reason_quotes_absent %d, flagged_no_new_words %d, negation_changed %d" % (
        c["switch"], c["no_change_pair"], c["reason_quotes_absent"], c["flagged_no_new_words"], c.get("negation_changed", 0))


def score_reply(doc, raw, faults=None, tolerated=(), lenient=False, markdown=None, rules=None):
    """{criterion: 1 | 0 | None (nothing to check in this document), ...} of one reply, and its output. `tolerated` and
    `lenient`: see left_alone; the default is the frozen key's reading. `markdown` and `rules`: output_quality.from_reply's; the row's `reply_rules` holds the switch and the D-1535 counts."""
    output, why = oq.from_reply(doc["id"], doc["text"], raw, markdown=markdown, rules=rules)
    if output is None:
        row = {c: 0 for c in ("answered", *CHECKS)}
        row.update(right=None if faults is None else 0, fault_fixed=0 if faults else None, left_alone=0 if faults == [] else None)
        # D-1496: what can still be read, the plain reason and the raw reply, for the page to show; never scored.
        rescued = oq.salvage(doc["text"], raw, why, oq.markdown_quotes() if markdown is None else markdown)
        used = oq.reply_rules() if rules is None else rules
        row["reply_rules"] = {"switch": "on" if used else "off", "no_change_pair": 0, "reason_quotes_absent": [],
                              "flagged_no_new_words": len(rescued["flagged"]), "negation_changed": []}
        return dict(row, why=why, nothing_to_check=[], text_built=False, unchanged=False, salvage=rescued), None
    m = oq.measure(output)
    row = {"answered": 1, "why": None, "nothing_to_check": [], "text_built": output.get("text_built", False),
           "unchanged": alike.same(output["proposed"], doc["text"]) and not output["changes"]}
    row["reply_rules"] = output["reply_rules"]
    for c in CHECKS:
        if "stated" in m[c]:
            # The form lets a reply tie its reasons to its changes; one that changes something and does not, fails.
            row[c] = int(not output["changes"]) if c in ("reason_to_change", "change_has_reason") else None
        else:
            row[c] = int(m[c]["passed"] == m[c]["of"])
        if row[c] is not None and not m[c].get("of"):
            row["nothing_to_check"].append(c)
    row["fault_fixed"] = int(all(fixed(doc, f, output["proposed"], lenient) for f in faults)) if faults else None
    alone = row["unchanged"] if not (tolerated or lenient) else left_alone(doc, output["proposed"], tolerated, lenient)
    row["left_alone"] = int(alone) if faults == [] else None
    row["right"] = row["fault_fixed"] if faults else row["left_alone"]
    return row, output


def report(raws, split, operator=None, lenient=False):
    """Over one split: every criterion apart, with the copied input beside it, the pooled checks, and the edit figures of
    neg_alike_score.py as a lower criterion where the key says what is right. `operator`: his key additions
    (output_quality_page.read_answers) merged into a copy of the key by with_operator; `lenient`: case and punctuation
    aside. Either is named in the report as its key; the edit figures stay on the frozen key."""
    docs = documents(split)
    unknown = set(raws) - {d["id"] for d in documents() + documents("second") + (docs if split == THIRD else [])}
    if unknown:
        raise ValueError("a reply to no document of the set: %s" % ", ".join(sorted(unknown)))
    keys = frozen = key(docs)
    tolerated, merged = {}, None
    if operator is not None:
        keys, tolerated, merged = with_operator(frozen, docs, operator)
    rows, copies, outputs = {}, {}, []
    for d in docs:
        rows[d["id"]], output = score_reply(d, raws.get(d["id"]), keys.get(d["id"]), tolerated.get(d["id"], ()), lenient)
        copies[d["id"]] = score_reply(d, COPY, keys.get(d["id"]))[0]
        if output:
            outputs.append(output)
    return {"schema": REPORT_SCHEMA, "split": split, "documents": sorted(rows), "rows": rows, "copy_rows": copies,
            "criteria": {c: share(rows, c) for c in CRITERIA}, "copy": {c: share(copies, c) for c in CRITERIA},
            "unreadable": sorted(i for i, r in rows.items() if not r["answered"]),
            # D-1496: of those, real gibberish against a reply with content the parser could not read in full.
            "not_read_in_full": {k: sorted(i for i, r in rows.items() if not r["answered"] and r["salvage"]["kind"] == k)
                                 for k in (oq.GIBBERISH, oq.PARSER_FAILURE)},
            "unchanged": sorted(i for i, r in rows.items() if r["unchanged"]),
            "text_built_from_the_changes": sorted(i for i, r in rows.items() if r["text_built"]),
            "reply_rules": reply_rule_counts(rows),
            "pooled_checks": oq.pooled([oq.measure(o) for o in outputs]), "edits": edit_figures(docs, raws, frozen),
            "key": "+".join(["frozen", *(["operator"] if operator is not None else []), *(["case and punctuation aside"] if lenient else [])]),
            **({"operator_merged": merged} if merged is not None else {})}


def operator_key(record, layers):
    """(the key additions a score reads, the record's approved block or None). His first pass by default; the approved
    layers only when asked, and only the very layers the record was made with (tools/output_quality_page.py
    --approved-layer), by their SHA-256."""
    if record is None:
        if layers:
            raise review.Refused("refused: --approved-layer goes on top of his answers (--operator)")
        return None, None
    if not layers:
        return record["key_additions_test_only"], None
    block = record.get("approved")
    if not isinstance(block, dict) or block.get("label") != review.LABEL:
        raise review.Refused("refused: the --operator record holds no approved layer (made without --approved-layer)")
    if sorted(l["sha256"] for l in block["layers"]) != sorted(l["sha256"] for l in layers):
        raise review.Refused("refused: the record was made with other layers than these")
    return block["key_additions_test_only"], block


def share(rows, c):
    got = [r[c] for r in rows.values() if r[c] is not None]
    return {"passed": sum(got), "of": len(got), "share": sum(got) / len(got) if got else None,
            "nothing_to_check": sum(c in r["nothing_to_check"] for r in rows.values())}


def structure(text):
    """How a document shows structure, by form alone (D-1490): "marks" where a paragraph opens with a line mark,
    "bare_lines" where a paragraph has no sentence end (a heading or a list item whose mark the extraction dropped),
    else "prose"."""
    paras = [x.strip() for x in text.split("\n") if x.strip()]
    if any(re.match(oq.af.LINE_MARK, x) for x in paras):
        return "marks"
    return "bare_lines" if any(not re.search(r"[.!?:;\"')\u201d\u2019]$", x) for x in paras) else "prose"


def unreadable_rows(raws, markdown=False):
    """[{id, why, structure, line}] of every reply that cannot be read, over every document of the set it names: `line`
    is the first CHANGE line read without new words, where there is one (the point where reading fails)."""
    docs = {d["id"]: d for d in documents() + documents("second") + (documents(THIRD) if (HOME / "documents_3.json").is_file() else [])}
    out = []
    for i, raw in sorted(raws.items()):
        output, why = oq.from_reply(i, docs[i]["text"], raw, markdown=markdown)
        if output is None:
            empty = oq.change_lines(alike.read_reply(raw, docs[i]["text"])["prose"], markdown)[1]
            rescued = oq.salvage(docs[i]["text"], raw, why, markdown)
            out.append({"id": i, "why": why, "structure": structure(docs[i]["text"]), "line": empty[0] if empty else None,
                        "kind": rescued["kind"], "reason": rescued["reason"], "salvaged_changes": len(rescued["changes"]),
                        "flagged": len(rescued["flagged"])})
    return out


def whole_reply(doc, raw):
    """The reply with the text Python read from it, the form neg_alike_score.py scores; one that cannot be read, as it is."""
    output, _why = oq.from_reply(doc["id"], doc["text"], raw)
    if output is None:
        return raw
    return COPY if alike.same(output["proposed"], doc["text"]) else "ANSWER: edit\n<text>%s</text>" % output["proposed"]


def edit_figures(docs, raws, keys):
    """The change-or-not answer and the edit F1 of neg_alike_score.py, with its own floors (the input copied, an edit to
    every item). Excision Score is not one of its figures: that scorer leaves it out, with its reason."""
    items = {}
    for d in docs:
        if d["id"] in keys:
            after = right_text(d, keys[d["id"]]) if keys[d["id"]] else d["text"]
            items[d["id"]] = {"id": d["id"], "label": alike.CHANGED if keys[d["id"]] else alike.UNCHANGED,
                              "before": d["text"], "after": after}
    if not items:
        return {"missing": "no document of this set has a known right answer"}
    alike.check_items(list(items.values()))
    block = alike.score_arm(items, {d["id"]: whole_reply(d, raws[d["id"]]) for d in docs if d["id"] in raws})
    floors = {"copy": alike.copy_floor(items), "always_edit": alike.edit_floor(items)}
    return {"lower_criterion": True, "decision": block["decision"], "edits": block["edits"],
            "over": {n: alike.over(block, f) for n, f in floors.items()},
            "floors": {n: alike.figures(f) for n, f in floors.items()},
            "excision_score": "not computed: tools/neg_alike_score.py leaves it out (its docstring, item 3)"}


# ---- before and after -------------------------------------------------------------------------------------------

def percentile(values, q):
    at = q * (len(values) - 1)
    low = int(at)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (at - low)


def sign_test(better, worse):
    """The exact two-sided paired sign test: how often a fair coin, tossed once per document that differs, comes out
    this one-sided or more."""
    n = better + worse
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(max(better, worse), n + 1)) / 2 ** n) if n else 1.0


def paired(before, after, draws=DRAWS, seed=SEED):
    """{n, before, after, difference, low, high} over the documents both hold, whole documents resampled, the same draw
    for both sides. No interval under two documents, and none is claimed where no document differs."""
    ids = sorted(i for i in before if i in after and before[i] is not None and after[i] is not None)
    n = len(ids)
    if not n:
        return {"n": 0}
    gap = [after[i] - before[i] for i in ids]
    out = {"n": n, "before": sum(before[i] for i in ids) / n, "after": sum(after[i] for i in ids) / n,
           "difference": sum(gap) / n, "better": sum(g > 0 for g in gap), "worse": sum(g < 0 for g in gap)}
    out["sign_test_p"] = sign_test(out["better"], out["worse"])
    if n > 1:
        rng = random.Random(seed)
        means = sorted(sum(gap[rng.randrange(n)] for _ in range(n)) / n for _ in range(draws))
        out.update(low=percentile(means, 0.025), high=percentile(means, 0.975))
    if not any(gap):
        out["note"] = "no document differs: the interval says nothing about a small effect"
    return out


def compare(before, after, draws=DRAWS):
    for r in (before, after):
        if r.get("schema") != REPORT_SCHEMA or r["split"] not in (*HELD_OUT, THIRD, "held_out"):
            raise ValueError("the comparison is of two reports over held-out documents")
    if before["documents"] != after["documents"]:
        raise ValueError("the two reports are not over the same documents")

    def column(rep, rows, c):
        return {i: rep[rows][i][c] for i in rep["documents"]}
    return {"schema": "output-quality-compare-v1", "documents": before["documents"], "draws": draws, "seed": SEED,
            "criteria": {c: dict(paired(column(before, "rows", c), column(after, "rows", c), draws),
                                 copy=share(before["copy_rows"], c)["share"]) for c in CRITERIA}}


def line_of(c, v):
    """One criterion's line, its 95 percent interval and its sign test always on it."""
    return "%s: %.2f to %.2f (copied input %s), difference %+.2f, 95%% interval %s, better %d, worse %d of %d, sign test p %.4f" % (
        c, v["before"], v["after"], "none" if v.get("copy") is None else "%.2f" % v["copy"], v["difference"],
        "%+.2f to %+.2f" % (v["low"], v["high"]) if "low" in v else "none (one document)", v["better"], v["worse"], v["n"],
        v["sign_test_p"])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("prompts", "score", "compare", "unreadable"):
        s = sub.add_parser(name)
        s.add_argument("--out", type=Path, required=True)
        if name == "unreadable":
            s.add_argument("--replies", type=Path, action="append", required=True, help="one run's replies.jsonl; repeatable")
        if name == "score":
            s.add_argument("--replies", type=Path, required=True)
            s.add_argument("--split", choices=(*SPLITS, "second", THIRD, "held_out"), default="test")
            s.add_argument("--operator", type=Path, help="output_quality_page.py's record of his answers: merged into a copy of the key")
            s.add_argument("--lenient", action="store_true", help="case and punctuation aside, never for a fault in them")
            s.add_argument("--approved-layer", type=Path, action="append", default=[],
                           help="a review layer the --operator record was made with (repeatable, every one of them): its approved "
                                "items on the test side merged into the copy of the key, labelled; without it, his first pass alone")
        if name == "prompts":
            s.add_argument("--split", choices=("second", THIRD, "all"))
        if name == "compare":
            s.add_argument("--before", type=Path, required=True)
            s.add_argument("--after", type=Path, required=True)
    a = p.parse_args(argv)
    if a.out.exists():
        print("refused: the output file exists")
        return 2
    if a.command == "prompts":
        value = prompts_value(a.split)
    elif a.command == "score":
        rows = [json.loads(x) for x in a.replies.read_text(encoding="utf-8").splitlines() if x.strip()]
        inside = {d["id"] for d in documents(a.split)}
        record = json.loads(a.operator.read_text(encoding="utf-8")) if a.operator else None
        try:
            operator, approved = operator_key(record, [review.load_layer(x) for x in a.approved_layer])
        except ValueError as exc:
            print(exc if isinstance(exc, review.Refused) else "refused: %s" % exc)
            return 2
        raws = {r["id"]: r["text"] for r in rows if r["id"] in inside}
        value = report(raws, a.split, operator, a.lenient)
        if approved is not None:
            # Both readings where it matters: his first pass alone beside the key with the approved layers on it.
            first = report(raws, a.split, record["key_additions_test_only"], a.lenient)
            value.update(key=value["key"] + "+approved layer (%s)" % review.LABEL, approved_layers=approved["layers"],
                         first_pass_only={"key": first["key"], "criteria": first["criteria"], "operator_merged": first["operator_merged"]})
        print("key: " + value["key"])
        for c in CRITERIA:
            s, k = value["criteria"][c], value["copy"][c]
            print("%s: %d of %d (copied input %d of %d; nothing to check in %d)%s"
                  % (c, s["passed"], s["of"], k["passed"], k["of"], s["nothing_to_check"],
                     "; his first pass alone %d of %d" % (value["first_pass_only"]["criteria"][c]["passed"],
                                                          value["first_pass_only"]["criteria"][c]["of"]) if approved is not None else ""))
        print("unreadable %d, unchanged %d, text built from the changes %d"
              % tuple(len(value[k]) for k in ("unreadable", "unchanged", "text_built_from_the_changes")))
        print(reply_rule_line(value["reply_rules"]))
    elif a.command == "unreadable":
        value = {"schema": "output-quality-unreadable-v1", "runs": {}}
        for path in a.replies:
            raws = {r["id"]: r["text"] for r in (json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip())}
            run = {"frozen": unreadable_rows(raws), "markdown_aware": unreadable_rows(raws, markdown=True)}
            value["runs"][str(path)] = run
            kinds = [r["kind"] for r in run["frozen"]]
            print("%s: %d replies, unreadable %d (Markdown-aware reading: %d): gibberish %d, parser failure %d" % (
                path.parent.name, len(raws), len(run["frozen"]), len(run["markdown_aware"]), kinds.count(oq.GIBBERISH),
                kinds.count(oq.PARSER_FAILURE)))
            for r in run["frozen"]:
                print("  %s %s %s flagged %d: %s" % (r["id"], r["kind"], r["structure"], r["flagged"], r["reason"]))
    else:
        value = compare(*(json.loads(x.read_text(encoding="utf-8")) for x in (a.before, a.after)))
        for c, v in value["criteria"].items():
            if v["n"]:
                print(line_of(c, v))
    a.out.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
