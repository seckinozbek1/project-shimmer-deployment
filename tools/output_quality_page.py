#!/usr/bin/env python3
"""The operator's page: one screen per change the writer model made, his verdict on it, and the errors it missed.

    py -3.12 -X utf8 tools/output_quality_page.py --replies replies.jsonl --out PAGE.html
    py -3.12 -X utf8 tools/output_quality_page.py --web --replies replies.jsonl --out PAGE.html
    py -3.12 -X utf8 tools/output_quality_page.py --answers ANSWERS.json --replies replies.jsonl --out RECORD.json
        [--approved-layer review-claude-batch1.json ...]
    py -3.12 -X utf8 tools/output_quality_page.py --convert OLD_ANSWERS.json --replies replies.jsonl --out ANSWERS.json

One HTML file: nothing is fetched or sent (its own policy forbids it), the answers stay in the browser and leave it only
by the copy or the save button. All 40 documents are on it, ten to a batch: the five he did once on the old page first
(FIRST), then the other test documents and the training documents in turn, the training ones worst first by the code
checks alone. Every document has one screen per change (the whole sentence, the words struck and added, the model's
reason) and then one screen for what the model missed; an unreadable reply has the second alone. The key, the model's
name and the checks' figures are not on the page; the outputs are the writer model's alone, and the page says so.

The answers (ANSWERS_SCHEMA) keep the two sides apart: `test_only` (the 20 test documents: ratings, never training) and
`training_only` (the 20 training documents: every fix he writes there is a training pair, read_answers builds it in the
reply form, Python from his own words, or lists it with its reason). His verdicts on the test side ("either", his
wordings and their "Bu da olur" alternatives) are what output_quality_set.with_operator adds to a copy of the key.
--convert turns an answers file of the old page (output-quality-answers-v1) into this form, as far as it can be.
--web is the same page for a private artifact that declares `db`: one document, tier0/answers (field `json`, what the copy
button gives), keeps the answers beside the browser, and what is kept there is merged in, item by item.

D-1496: for a reply the reader cannot read in full, salvage_map computes the parser's salvage (output_quality.salvage:
kind, why, reason, changes, flagged, raw; salvage_of checks its form), the one map the page and output_quality_train.py
build from; salvaged change screens are optional (steps_of, done). The page shows the raw reply as text (never run), one plain line
on why (the text table's, by `why`), the places it quoted with no new words, and an unreadable reply's salvaged changes
as ordinary change screens. Without it the page is as before, and the set id is always that of the page without salvage
(base_value), so every saved answer still loads. Every screen has an optional comment box ("Görüşün"), saved as
`his_comment` in that change's answer, or in the document's answer for the missed screen; read_answers lists them as
`his_comments`, never as a rating or a training target.
D-1499: every screen has "Atla" with a reason to choose (SKIPS; "other" with his words if he likes): stored as `skipped`
in that change's answer or `missed_skipped` in the document's, in place of an answer and never as one; it counts as done
for the batch, answering the screen later replaces it, and read_answers lists skips per batch (`skipped_by_batch`).
The answers schema stays output-quality-answers-v2 (it records no minor version): every new field is optional.
G-20261212-1548 item 7: --marks-set FILE reads a set of the input form "marks" (tools/tier0_markdown.py marks: per document
its text with the source page's Markdown marks and the block kind of every paragraph). Its items carry `blocks`, and the page
draws headings as headings and list items as lists (the mark characters left out, every offset the text's own); replies are
read Markdown-aware over the marked text. A set with no marks gives the page it always gave, byte for byte, under the same
set id. A document of a frozen set never carries marks.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import output_quality as oq  # noqa: E402
import output_quality_review as review  # noqa: E402
import output_quality_set as oqs  # noqa: E402
import tier0_markdown as tm  # noqa: E402

BATCH = 10
TEXT = oqs.HOME / "page_tr.json"
ENDS = ".,;:!?… "
ANSWERS_SCHEMA = "output-quality-answers-v2"
OLD_SCHEMA = "output-quality-answers-v1"
RECORD_SCHEMA = "output-quality-operator-v2"
PAGE_KIND = "one-screen-per-change"
FIRST = ("t01", "t02", "t06", "t13", "t14")
VERDICTS = ("good", "better", "either", "bad")
REASONS = ("right", "partly", "wrong")
KINDS = {"grammar": "A grammar error.", "meaning": "The meaning or the logic is wrong.",
         "consistency": "A number, date or item does not agree with the rest of the document.",
         "spelling": "A spelling error.", "style": "The wording is poor."}
SIDES = {"test": "test", "training": "training"}
SALVAGE_KINDS = ("gibberish", "parser_failure")     # output_quality.GIBBERISH, PARSER_FAILURE (D-1496)
COMMENT = "his_comment"     # his own words on one screen, optional: a change box's, or the document's for the missed screen
SKIPS = ("unsure", "rule", "unreadable", "other")     # D-1499: why he skipped a screen; "other" may carry his words
SKIP, MISSED_SKIP = "skipped", "missed_skipped"     # a change box's skip; the missed screen's, in the document's answer
SENTENCE_END = re.compile(r"""[.!?]["'’”]?(?=\s+["'‘“]?(\w))""")


def segments(output):
    """The document as [[kind, text]], keep, del or ins: what the reply really changed, whatever it said it did."""
    return marked(output["before"], output["proposed"])


def marked(before, after):
    out, at = [], 0
    for c in oq.diff_changes(before, after):
        out += [["keep", before[at:c["start"]]], ["del", c["old"]], ["ins", c["new"]]]
        at = c["end"]
    return [s for s in [*out, ["keep", before[at:]]] if s[1]]


def short(old, new):
    """[[kind, text]]: only the words that differ, two words either side, for a change written as whole sentences."""
    if not old or not new:
        return [[k, x] for k, x in (("del", old), ("ins", new)) if x]
    out, at = [], None
    for d in oq.diff_changes(old, new):
        between = old[at:d["start"]].split() if at is not None else old[:d["start"]].split()[-2:]
        if at is not None and len(between) > 5:
            between = ["…"]
        out += [["keep", " ".join(between)], ["del", d["old"].strip()], ["ins", d["new"].strip()]]
        at = d["end"]
    if at is None:
        return [["keep", old]]
    return [x for x in [*out, ["keep", " ".join(old[at:].split()[:2])]] if x[1]]


def reading(doc):
    """The quote reading of a document: Markdown-aware over a marks document's marked text, else the switch's (None)."""
    return True if doc.get("marks") is not None else None


def blocks_of(doc):
    """[{s, e, m, type, ...}] of a marks document: each paragraph's offsets in its text, the length of its mark and its
    block kind (heading with level; item with list, number, depth; paragraph). Refused where a mark does not fit."""
    text, marks = doc["text"], doc["marks"]
    try:
        lens = tm.mark_lengths(text, marks)
    except SystemExit as exc:       # the set reader's refusal (output_quality_ogl.Refused), as the page's own kind
        raise ValueError("document %s: %s" % (doc["id"], exc)) from exc
    out, at = [], 0
    for para, rec, n in zip(text.split("\n\n"), marks, lens):
        b = {"s": at, "e": at + len(para), "m": n, "type": rec["kind"]}
        if rec["kind"] == "heading":
            b["level"] = rec["level"]
        elif rec["kind"] == "item":
            b.update(list=rec["list"], number=rec["number"], depth=rec["depth"])
        out.append(b)
        at += len(para) + 2
    return out


def card(doc, raw):
    """What is shown of one output (the jury reads it too). A change made in the text and named by no CHANGE line is
    listed as `unsaid`."""
    output, _why = oq.from_reply(doc["id"], doc["text"], raw or "", markdown=reading(doc))
    if output is None:
        return {"id": doc["id"], "segments": [["keep", doc["text"]]], "changes": [], "notes": [], "loose": [], "raw": raw or "",
                "unchanged": False, "unreadable": True}
    changes = [{"old": c["old"], "new": c["new"], "placed": c["start"] >= 0, "unsaid": False, "start": c["start"], "end": c["end"],
                "reasons": [r["text"] for r in output["reasons"] if c["id"] in r["changes"] and r["text"]]} for c in output["changes"]]
    said = [c for c in output["changes"] if c["start"] >= 0]
    before = output["before"]
    diffs = oq.diff_changes(before, output["proposed"])
    # An edit of the text that touches a listed change, or has only white space between them, is part of that change:
    # one screen showing what the text did there, never an unexplained second change.
    def near(c, d):
        gap = before[min(c["end"], d["end"]):max(c["start"], d["start"])]
        return d["start"] <= c["end"] and c["start"] <= d["end"] or not gap.strip() and "\n" not in gap
    for c in changes:
        mine = [d for d in diffs if c["placed"] and near(c, d)]
        if not mine:
            continue
        a, b = min([c["start"], *(d["start"] for d in mine)]), max([c["end"], *(d["end"] for d in mine)])
        new = oq.apply(before[a:b], [dict(d, start=d["start"] - a, end=d["end"] - a) for d in diffs if a <= d["start"] and d["end"] <= b])
        if new is not None and new.split() != (before[a:c["start"]] + c["new"] + before[c["end"]:b]).split():
            c.update(start=a, end=b, old=before[a:b], new=new)
    said = [c for c in changes if c["placed"]]
    for d in diffs:
        if not any(near(c, d) for c in said):
            changes.append({"old": d["old"], "new": d["new"], "placed": True, "unsaid": True, "start": d["start"], "end": d["end"],
                            "reasons": []})
    for c in changes:
        c["short"] = short(c["old"], c["new"])
    return {"id": doc["id"], "segments": segments(output), "changes": changes,
            "loose": [r["text"] for r in output["reasons"] if not r["changes"] and r["text"]] + output.get("loose", []), "notes": [n["text"] for n in output["comments"]],
            "raw": raw, "unchanged": not changes, "unreadable": False}


def says_why(c):
    """Whether a reply gives any reason at all."""
    return bool(c["loose"]) or any(x["reasons"] for x in c["changes"])


def badness(doc, raw):
    """How many of the code checks a reply fails; one that cannot be read fails them all."""
    row = oqs.score_reply(doc, raw, markdown=reading(doc))[0]
    return sum(row[c] == 0 for c in ("answered", *oqs.CHECKS))


def sentence_spans(text):
    """[(start, end)] of the document's sentences: a line is cut after . ! or ? (and a closing quotation mark) where
    white space and a capital letter or a figure follow; "2.5" and "e.g. two" are not cut. White space is not kept."""
    cuts = []
    for line in re.finditer(r"[^\n]+", text):
        at, cut = line.start(), 0
        for m in SENTENCE_END.finditer(line.group()):
            if m.group(1).isupper() or m.group(1).isdigit():
                cuts.append((at + cut, at + m.end()))
                cut = m.end()
        cuts.append((at + cut, line.end()))
    out = []
    for a, b in cuts:
        piece = text[a:b]
        if piece.strip():
            out.append((a + len(piece) - len(piece.lstrip()), a + len(piece.rstrip())))
    return out


def covering(spans, start, end):
    """(start, end) of the sentences a change touches; a change between two sentences takes both neighbours."""
    if end > start:
        hit = [s for s in spans if s[0] < end and start < s[1]]
    else:
        hit = [s for s in spans if s[0] <= start <= s[1]][:1]
    if not hit:
        hit = [s for s in spans if s[1] <= start][-1:] + [s for s in spans if s[0] >= end][:1]
    return min([start, *(s[0] for s in hit)]), max([end, *(s[1] for s in hit)])


def salvage_of(row):
    """The parser's `salvage` on one replies row (output_quality.salvage, D-1496): {kind, why, reason, changes: [{old,
    new, start, end, reason}], flagged: [{words, start, end, reason}], raw}; None when the row has none (today's page)."""
    s = row.get("salvage")
    if s is None:
        return None
    bad = ValueError("reply %s: a salvage not in the parser's form" % row.get("id"))
    if not isinstance(s, dict) or s.get("kind") not in SALVAGE_KINDS or not all(isinstance(s.get(k, ""), str) for k in ("why", "reason", "raw")) \
            or not all(isinstance(s.get(k, []), list) for k in ("changes", "flagged")):
        raise bad
    changes, flagged = [], []
    for c in s.get("changes", []):
        if not isinstance(c, dict) or not isinstance(c.get("old"), str) or not isinstance(c.get("new"), str) \
                or not all(isinstance(c.get(k, -1), int) for k in ("start", "end")):
            raise bad
        changes.append({"old": c["old"], "new": c["new"], "start": c.get("start", -1), "end": c.get("end", -1),
                        "reason": " ".join(str(c.get("reason") or "").split())})
    for f in s.get("flagged", []):
        if not isinstance(f, dict) or not isinstance(f.get("words"), str):
            raise bad
        flagged.append({"words": f["words"], "reason": " ".join(str(f.get("reason") or "").split())})
    raw = s["raw"] if isinstance(s.get("raw"), str) else row.get("text") or ""
    return {"kind": s["kind"], "why": s.get("why") or "", "raw": raw, "changes": changes, "flagged": flagged}


def salvage_map(replies, docs=None):
    """{document id: salvage_of form} for every reply the page's own reader cannot read, computed here by the parser's
    oq.salvage from the reply and the reader's reason (no run writes a salvage field): the one place the page, its main
    and the training tool take it from, so all build the same items."""
    docs = oqs.documents() if docs is None else docs
    out = {}
    for d in docs:
        raw = replies.get(d["id"])
        if not raw:
            continue
        output, why = oq.from_reply(d["id"], d["text"], raw, markdown=reading(d))
        if output is None:
            out[d["id"]] = salvage_of({"id": d["id"], "salvage": oq.salvage(
                d["text"], raw, why, oq.markdown_quotes() if reading(d) is None else True)})
    return out


def rescued(text, salvage):
    """The changes salvaged from a reply the page cannot read, as card() writes changes: at the parser's place where
    it holds and touches no earlier one, else where their words stand once, else shown with no place."""
    out = []
    for s in salvage["changes"]:
        start, end = s["start"], s["end"]
        if not (0 <= start <= end <= len(text)) or " ".join(text[start:end].split()) != " ".join(s["old"].split()):
            start, end = oq.place_of(text, s["old"])
        if start >= 0 and any(x["placed"] and x["start"] < end and start < x["end"] for x in out):
            start, end = -1, -1
        placed = start >= 0
        out.append({"old": text[start:end] if placed else s["old"], "new": s["new"], "placed": placed, "unsaid": False,
                    "start": start, "end": end, "reasons": [s["reason"]] if s["reason"] else [], "salvaged": True})
    return out


def item(doc, raw, salvage=None):
    """One document as the page shows it: its sentences, and per change the whole sentence before and after that change
    alone, the words struck and added, and the model's reason (its own, else what it said loosely). `salvage`
    (salvage_of): a reply not read in full shows its raw text and why, and the changes salvaged from it are screens."""
    if doc.get("split") not in SIDES:
        raise ValueError("document %s: on no side" % doc["id"])
    c, text = card(doc, raw), doc["text"]
    if salvage and salvage["changes"]:
        if not c["unreadable"]:
            raise ValueError("document %s: salvaged changes for a reply the page reads in full" % doc["id"])
        c["changes"] = rescued(text, salvage)
        placed = [x for x in c["changes"] if x["placed"]]
        after = oq.apply(text, [{"id": str(n), "start": x["start"], "end": x["end"], "old": x["old"], "new": x["new"]}
                                for n, x in enumerate(placed)])
        if after is not None:
            c["segments"] = marked(text, after)
    spans = sentence_spans(text)
    changes = []
    for x in c["changes"]:
        reason = " ".join(x["reasons"]) or " ".join(c["loose"])
        if x["placed"]:
            a, b = covering(spans, x["start"], x["end"])
            before, after = text[a:b], text[a:x["start"]] + x["new"] + text[x["end"]:b]
            segs, span = marked(before, after), [a, b]
        else:
            before, after, segs, span = x["old"], x["new"], [s for s in (["del", x["old"]], ["ins", x["new"]]) if s[1]], None
        changes.append(dict({"segs": segs, "before": before, "after": after, "span": span, "at": [x["start"], x["end"]],
                             "new": x["new"], "reason": reason, "placed": x["placed"], "unsaid": x["unsaid"]},
                            **({"salvaged": True} if x.get("salvaged") else {})))
    changes.sort(key=lambda x: (not x["placed"], x["at"][0], x["at"][1]))     # in the document's order, not the reply's
    return dict({"id": doc["id"], "side": SIDES[doc["split"]], "unreadable": c["unreadable"], "unchanged": c["unchanged"],
                 "segments": c["segments"], "notes": c["notes"], "sentences": [text[a:b] for a, b in spans],
                 "spans": [list(s) for s in spans], "changes": changes},
                **({"partial": {k: salvage[k] for k in ("kind", "why", "raw", "flagged")}} if salvage else {}),
                **({"blocks": blocks_of(doc)} if doc.get("marks") is not None else {}))


def base_value(value):
    """The page as it is without any salvage: what set_id ties his answers to, so a page with salvaged screens keeps
    the same set, the same db document and every answer saved before (an unreadable item had no change screens)."""
    items = []
    for it in value["items"]:
        if "partial" in it:
            it = {k: v for k, v in it.items() if k != "partial"}
            if it["unreadable"]:
                it["changes"] = [x for x in it["changes"] if not x.get("salvaged")]
                it["segments"] = [["keep", oqs_text(it)]]
        items.append(it)
    return dict(value, items=items)


def page_value(replies, docs=None, salvage=None):
    """{"items": every document of the set, in the order he sees them}. A document with no reply is an unreadable one:
    nothing stands in for it. `salvage`: {id: salvage_of(row)}, the order is the one the page has without it."""
    salvage = salvage or {}
    docs = oqs.documents() if docs is None else docs
    if len({d["id"] for d in docs}) != len(docs):
        raise ValueError("a document twice")
    if any(d.get("marks") is not None for d in docs):
        frozen = {d["id"] for d in oqs.documents() + oqs.documents("second")}
        if any(d["id"] in frozen for d in docs if d.get("marks") is not None):
            raise ValueError("a frozen set's document never carries marks")
    test = [d for d in docs if d["split"] == "test"]
    training = sorted((d for d in docs if d["split"] == "training"),
                      key=lambda d: (-badness(d, replies.get(d["id"])), not item(d, replies.get(d["id"]))["unchanged"], d["id"]))
    first = sorted((d for d in test if d["id"] in FIRST), key=lambda d: FIRST.index(d["id"]))
    rest = [d for d in test if d["id"] not in FIRST]
    order = list(first)
    for n in range(max(len(rest), len(training))):
        order += rest[n:n + 1] + training[n:n + 1]
    order += [d for d in docs if d not in order]
    return {"items": [item(d, replies.get(d["id"]), salvage.get(d["id"])) for d in order]}


PAGE = r"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>%(title)s</title>
<style>
:root{--bg:#f6f5f1;--fg:#1d1d1b;--card:#fff;--line:#d5d2c8;--main:#1f5c4d;--on:#fff;--del:#a5281b;--delbg:#fbe3df;--ins:#17633f;--insbg:#dcf3e5;--soft:#5d5b55}
@media(prefers-color-scheme:dark){:root{--bg:#171716;--fg:#ecebe6;--card:#222220;--line:#44423c;--main:#7cc7b1;--on:#10211c;--del:#ffb3a8;--delbg:#4a201b;--ins:#9fe5bd;--insbg:#173a28;--soft:#b3b0a7}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.5 system-ui,sans-serif}
main{max-width:720px;margin:0 auto;padding:16px 16px calc(150px + env(safe-area-inset-bottom))}
h1{font-size:23px;margin:8px 0}h2{font-size:18px;margin:22px 0 8px}p{margin:6px 0}
button{font:inherit;min-height:48px;width:100%%;border:2px solid var(--line);border-radius:12px;background:var(--card);color:var(--fg);padding:10px 14px;margin:5px 0;text-align:left;cursor:pointer}
button b{display:block;font-weight:650}button small{display:block;font-size:14px;color:var(--soft)}
button.on{border-color:var(--main);background:var(--main);color:var(--on)}button.on small{color:var(--on);opacity:.85}
button.mid{text-align:center;font-weight:600}button.plus{border-style:dashed}
button.row{font-size:16px;min-height:44px;border-width:1px}
button.chip{display:inline-block;width:auto;min-height:38px;padding:6px 12px;margin:4px 6px 4px 0;border-width:1px;border-radius:19px;font-size:15px}
.two,.three{display:grid;gap:8px}.two{grid-template-columns:1fr 1fr}.three{grid-template-columns:1fr 1fr 1fr}.three button{text-align:center;font-size:15px;padding:8px 6px}
.box{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:10px 0;overflow-wrap:anywhere}
.label{font-size:13px;font-weight:650;text-transform:uppercase;letter-spacing:.04em;color:var(--soft);margin:2px 0 4px}
.sent{font-size:18px;line-height:1.6;white-space:pre-wrap}.why{font-style:italic}.why.none{font-style:normal;color:var(--soft)}
del{color:var(--del);background:var(--delbg);text-decoration:line-through;border-radius:3px;padding:0 2px}del+ins{margin-left:3px}
ins{color:var(--ins);background:var(--insbg);font-weight:650;text-decoration:none;border-radius:3px;padding:0 2px}
.small{font-size:15px;color:var(--soft)}.top{display:flex;justify-content:space-between;gap:8px;font-size:15px;color:var(--soft)}
.bar{height:4px;background:var(--line);border-radius:2px;margin:6px 0 4px;overflow:hidden}.bar div{height:100%%;background:var(--main)}
textarea{font:inherit;width:100%%;min-height:110px;border:2px solid var(--line);border-radius:12px;padding:10px;background:var(--card);color:var(--fg);margin:4px 0 8px}
pre.raw{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.45 ui-monospace,monospace;margin:6px 0}
label{display:block;margin-top:8px}details{margin:22px 0}summary{font-weight:600;padding:12px 0;cursor:pointer}.whole{white-space:pre-wrap}
nav{position:fixed;left:0;right:0;bottom:0;background:var(--bg);border-top:1px solid var(--line);padding:8px 16px calc(8px + env(safe-area-inset-bottom))}
nav>*{max-width:720px;margin-left:auto;margin-right:auto}nav .two button{margin:0}#s{text-align:center;font-size:14px;margin:0 auto 6px}#s:empty{display:none}
</style></head><body><main id="m"></main><nav id="n"><p id="s" role="status"></p><div class="two" id="k"><button type="button" id="back" class="mid"></button><button type="button" id="next" class="mid on"></button></div></nav>
<script type="application/json" id="data">%(data)s</script>
<script>
"use strict";
const D=JSON.parse(document.getElementById("data").textContent),T=D.text,M=document.getElementById("m"),KEY="shimmer-"+D.set;
const S=document.getElementById("s"),K=document.getElementById("k"),BACK=document.getElementById("back"),NEXT=document.getElementById("next");
const SIDE={};for(const c of D.items)SIDE[c.id]=c.side;
// A: his answers by document id, and when each was last answered. touched: the documents answered since this page was opened.
// pending: the answers this device gave and the store has not yet taken ("id|c0" a change, its comment in it, "id|f3" a
// sentence, "id|m" the missed question, "id|k" his comment on the missed screen, "id|s" its skip), kept in the browser beside the answers, so a page closed before its write still knows them.
// remote: the second store, only on the web page: "none", "loading", "ok", "bad".
let A={items:{},when:{}},kept=true,remote="none",dirty=false,changed=false,view=home,current="",onsave=()=>{};
const touched=new Set(),pending=new Map();
try{for(const k of JSON.parse(localStorage.getItem(KEY+"-pending")||"[]"))pending.set(k,0)}catch(e){}
function keepPending(){try{localStorage.setItem(KEY+"-pending",JSON.stringify([...pending.keys()]))}catch(e){}}
function taken(test,training,when,at){const a={items:{},when:{}};
 for(const [side,from] of [["test",test],["training",training]])for(const id of Object.keys(from||{}))if(SIDE[id]===side){a.items[id]=from[id];a.when[id]=(when||{})[id]||at||0}
 return a}
// What the store kept (a), then what is here (b), answer by answer and each answer whole: an answer this device gave and
// the store has not taken is this device's, null included; every other answer is the store's where it has one. So an
// old copy on another device never brings back a sentence taken away, nor joins a reason to a verdict it was not given.
function pick(id,a,b){const x=a.items[id]||{},y=b.items[id]||{},r={changes:{},found:{}};
 const take=(k,ax,bx)=>pending.has(id+"|"+k)||ax===undefined?bx:ax;
 const m=take("m",x.missed,y.missed);if(m!==undefined)r.missed=m;if(x.from_v1||y.from_v1)r.from_v1=true;
 const k=take("k",x.his_comment,y.his_comment);if(k!==undefined)r.his_comment=k;
 const s=take("s",x.missed_skipped,y.missed_skipped);if(s!==undefined)r.missed_skipped=s;
 for(const [f,p] of [["changes","c"],["found","f"]])for(const n of new Set([...Object.keys(x[f]||{}),...Object.keys(y[f]||{})])){
  const v=take(p+n,(x[f]||{})[n],(y[f]||{})[n]);if(v!==undefined)r[f][n]=v}
 return r}
function merge(a,b){const m={items:{},when:{...a.when}};
 for(const id of new Set([...Object.keys(a.items),...Object.keys(b.items)])){m.items[id]=pick(id,a,b);m.when[id]=Math.max(a.when[id]||0,b.when[id]||0)}
 return m}
try{for(const key of [KEY,...D.also.map(s=>"shimmer-"+s)]){const x=JSON.parse(localStorage.getItem(key)||"null");if(x){A=taken(x.test_only,x.training_only,x.when,x.at);break}}}catch(e){kept=false}
function local(){try{localStorage.setItem(KEY,out());kept=true}catch(e){kept=false}}
function tell(){S.textContent=remote==="refused"?T.refused:!kept&&(remote==="none"||remote==="bad")?T.no_storage:remote==="bad"?T.not_saved:changed&&!dirty&&remote!=="loading"?T.saved:""}
function touch(id,...ks){A.when[id]=Date.now();touched.add(id);for(const k of ks)pending.set(id+"|"+k,(pending.get(id+"|"+k)||0)+1);keepPending();changed=true;local();onsave();tell()}
function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
function add(p,...k){for(const x of k)p.appendChild(x);return p}
function btn(text,act,cls){const b=el("button",text,cls);b.type="button";b.onclick=act;return b}
function choice(title,sub,act,on,cls){const b=btn(undefined,act,(cls||"")+(on?" on":""));add(b,el("b",title));if(sub)add(b,el("small",sub));return b}
function got(id){return A.items[id]||{}}
function mine(id){const a=A.items[id]=A.items[id]||{};a.changes=a.changes||{};a.found=a.found||{};return a}
function batches(){const r=[];for(let i=0;i<D.items.length;i+=D.batch)r.push(D.items.slice(i,i+D.batch));return r}
function screens(part){const r=[];part.forEach((c,n)=>{c.changes.forEach((x,i)=>r.push({c:c,n:n,i:i}));r.push({c:c,n:n,i:-1})});return r}
function written(f,s){return !!f&&!!(f.text||"").trim()&&f.text.trim()!==(f.base||s).trim()}
// The page's own copy of steps_of(), layered() and wording() in tools/output_quality_page.py: a box opens with every
// earlier answer already in it.
function source(c){return c.segments.filter(s=>s[0]!=="ins").map(s=>s[1]).join("")}
function steps(c,a,upto){const r=[];for(let i=0;i<upto;i++){const v=((a||{}).changes||{})[i]||{},ch=c.changes[i];if(!ch.placed)continue;
  if(v.verdict==="good")r.push(["point",ch.at[0],ch.at[1],ch.new]);else if(v.verdict==="better"&&(v.text||"").trim())r.push(["whole",ch.span[0],ch.span[1],v.text])}return r}
function layer(c,st){const t=source(c);let out=[];
 for(const [k,s,e,nw] of st){
  if(k==="whole"){out=out.filter(x=>!(s<=x.s&&x.e<=e));if(out.some(x=>x.s<e&&s<x.e))return null;out.push({s:s,e:e,nw:nw,w:true});continue}
  const h=out.find(x=>x.w&&x.s<=s&&e<=x.e),o=t.slice(s,e);
  if(h){if(!o||h.nw.split(o).length!==2)return null;h.nw=h.nw.replace(o,()=>nw)}
  else if(out.some(x=>x.s<e&&s<x.e||x.s===s&&x.e===e))return null;else out.push({s:s,e:e,nw:nw,w:false})}
 return out}
function wording(c,out,a,b){const t=source(c);if(!out||out.some(x=>x.s<b&&a<x.e&&!(a<=x.s&&x.e<=b)))return null;
 let r="",at=a;for(const x of out.filter(x=>a<=x.s&&x.e<=b).sort((p,q)=>p.s-q.s)){r+=t.slice(at,x.s)+x.nw;at=x.e}return r+t.slice(at,b)}
function opening(c,i){const ch=c.changes[i];if(!ch.placed)return ch.after;const st=steps(c,got(c.id),i);st.push(["point",ch.at[0],ch.at[1],ch.new]);
 const w=wording(c,layer(c,st),ch.span[0],ch.span[1]);return w===null?ch.after:w}
function sentence(c,n){const out=layer(c,steps(c,got(c.id),c.changes.length));let [a,b]=c.spans[n],grew=true;
 while(out&&grew){grew=false;for(const x of out)if(x.s<b&&a<x.e&&(x.s<a||x.e>b)){a=Math.min(a,x.s);b=Math.max(b,x.e);grew=true}}
 for(const s of c.spans){if(s[0]<a&&a<s[1])a=s[0];if(s[0]<b&&b<s[1])b=s[1]}
 const w=wording(c,out,a,b);return w===null?{text:c.sentences[n],span:c.spans[n]}:{text:w,span:[a,b]}}
// A screen he skipped counts as done for the batch (D-1499); it is never an answer, and answering it replaces the skip.
function done(x){const a=got(x.c.id);
 if(x.i<0?a.missed_skipped:((a.changes||{})[x.i]||{}).skipped)return true;
 if(x.i<0){const f=Object.entries(a.found||{}).filter(([n,v])=>v);return a.missed==="no"||a.missed==="yes"&&f.length>0&&f.every(([n,v])=>written(v,x.c.sentences[n]))}
 const v=(a.changes||{})[x.i]||{},ch=x.c.changes[x.i];
 if(ch.salvaged&&v.verdict===undefined)return true;     // a salvaged change is optional, as steps_of() reads it
 return VERDICTS.includes(v.verdict)&&(!ch.reason||REASONS.includes(v.reason))&&(v.verdict!=="better"||!!(v.text||"").trim())}
const VERDICTS=["good","better","either","bad"],REASONS=["right","partly","wrong"];
function clear(){M.textContent="";window.scrollTo(0,0)}
function out(){const t={},l={};for(const id of Object.keys(A.items))(SIDE[id]==="test"?t:l)[id]=A.items[id];
 return JSON.stringify({schema:"%(schema)s",set:D.set,at:Date.now(),when:A.when,test_only:t,training_only:l})}
function home(){
 view=home;current="";clear();K.hidden=true;add(M,el("h1",T.title),el("p",T.intro));tell();
 batches().forEach((part,b)=>{const s=screens(part),n=part.filter((c,k)=>s.filter(x=>x.n===k).every(done)).length;
  add(M,choice(T.batch.replace("{n}",b+1),T.batch_done.replace("{d}",n).replace("{n}",part.length),()=>{const f=s.findIndex(x=>!done(x));show(b,f<0?0:f)},false))});
 add(M,el("h2",""),btn(T.copy,copy,"mid"),btn(T.save,keep,"mid"));
}
function manual(say){add(M,el("p",say||T.copy_by_hand));const t=el("textarea");t.value=out();add(M,t);t.focus();t.select()}
function copy(){
 const say=()=>add(M,el("p",T.copied,"box"));
 const old=()=>{const t=el("textarea");t.value=out();add(M,t);t.select();let ok=false;try{ok=document.execCommand("copy")}catch(e){}t.remove();ok?say():manual()};
 if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(out()).then(say,old);else old();
}
function keep(){const a=el("a");a.href=URL.createObjectURL(new Blob([out()],{type:"application/json"}));a.download="shimmer-"+D.set+".json";document.body.appendChild(a);a.click();a.remove()}
function marks(segs,cls){const p=el("p",undefined,cls);for(const [k,t] of segs)add(p,el(k==="keep"?"span":k,t));return p}
// A box he writes in: his wording, more wordings that are also right, and what kind of error it was. get() finds the
// answer in A every time, so a merge from the store never leaves the box writing into an old copy.
function writer(get,label,put,redraw){const d=el("div");
 const area=(lab,read,write)=>{const t=el("textarea");t.lang="en";t.value=read()||"";t.oninput=()=>{write(t.value);put()};return add(el("label"),el("p",lab,"label"),t)};
 add(d,area(label,()=>get().text,v=>{get().text=v}));
 (get().also||[]).forEach((_,n)=>add(d,area(T.also_label,()=>get().also[n],v=>{get().also[n]=v})));
 add(d,choice(T.also_add,T.also_sub,()=>{const y=get();y.also=[...(y.also||[]),""];put();redraw()},false,"plus"));
 add(d,el("p",T.kinds_q,"small"));const k=el("div");
 for(const id of Object.keys(T.kinds)){const on=(get().kinds||[]).includes(id);
  add(k,btn(T.kinds[id],()=>{const y=get(),ks=y.kinds||[];y.kinds=on?ks.filter(z=>z!==id):[...ks,id];put();redraw()},"chip"+(on?" on":"")))}
 return add(d,k)}
// His own words on one screen, optional, kept with that screen's answer (his_comment): a change's in its own answer, the
// missed screen's in the document's.
function remark(get,set,put){const t=el("textarea");t.lang="tr";t.value=get()||"";t.oninput=()=>{set(t.value);put()};
 return add(el("label"),el("p",T.comment,"label"),el("p",T.comment_sub,"small"),t)}
// A reply not read in full: one plain line on why, the places it quoted with no new words, and the reply itself as
// text, never run.
function partial(c,open){const p=c.partial;if(!p)return;
 const why=p.kind==="gibberish"?T.partial_gibberish:T.partial_reasons[p.why]||T.partial_default;
 const box=add(el("div",undefined,"box"),el("p",T.partial,"label"),el("p",why));
 if(p.flagged.length){add(box,el("p",T.flagged_label,"label"));for(const f of p.flagged)add(box,el("p","“"+f.words+"”"+(f.reason?": "+f.reason:""),"small"))}
 const d=add(el("details"),el("summary",T.raw_label),el("pre",p.raw,"raw"));d.open=!!open;add(M,add(box,d))}
// Skip a screen (D-1499): a reason to choose, "other" with his words if he likes. get() the skip or nothing; set(v)
// puts v in place of the screen's answer; put() saves and draws the screen again.
const SKIPS=["unsure","rule","unreadable","other"];
function skipper(get,set,put){const w=el("div"),s=get();
 const draw=open=>{w.textContent="";
  if(!s&&!open)return add(w,btn(T.skip,()=>draw(true),"mid"));
  add(w,el("p",s?T.skipped:T.skip_q,"label"));
  for(const k of SKIPS)add(w,choice(T.skips[k],undefined,()=>{set(k==="other"&&s&&s.text?{reason:k,text:s.text}:{reason:k});put()},!!s&&s.reason===k,"row"));
  if(s&&s.reason==="other"){const t=el("textarea");t.lang="tr";t.value=s.text||"";t.oninput=()=>{const x=get();if(x){x.text=t.value;set(x);put(true)}};
   add(w,add(el("label"),el("p",T.skip_other,"small"),t))}
  if(s)add(w,el("p",T.skip_reopen,"small"))};
 draw(false);return w}
function change(c,i){
 const ch=c.changes[i],put=()=>touch(c.id,"c"+i),own=()=>mine(c.id).changes[i]=mine(c.id).changes[i]||{};
 const live=()=>{const y=own();delete y.skipped;return y};     // an answer given replaces the skip
 const skip=v=>{const y=own();for(const k of Object.keys(y))if(k!=="his_comment")delete y[k];y.skipped=v};
 partial(c,false);
 const card=add(el("div",undefined,"box"),el("p",T.model_change,"label"),marks(ch.segs,"sent"));
 if(!ch.placed)add(card,el("p",T.no_place,"small"));if(ch.unsaid)add(card,el("p",T.unsaid,"small"));if(ch.salvaged)add(card,el("p",T.salvaged,"small"));
 add(card,el("p",T.model_reason,"label"),el("p",ch.reason||T.no_reason,ch.reason?"why":"why none"));
 const w=el("div");add(M,card,el("h2",T.what_say),w);
 const draw=()=>{w.textContent="";const v=(got(c.id).changes||{})[i]||{};
  for(const k of VERDICTS)add(w,choice(T.verdicts[k][0],T.verdicts[k][1],()=>{const y=live();y.verdict=k;if(k==="better"&&y.text===undefined)y.text=opening(c,i);put();draw()},v.verdict===k));
  if(v.verdict==="better")add(w,add(el("div",undefined,"box"),writer(live,T.right_label,put,draw)));
  if(ch.reason){const r=el("div",undefined,"three");add(w,el("h2",T.reason_q),r);
   for(const k of REASONS)add(r,btn(T.reasons[k],()=>{live().reason=k;put();draw()},v.reason===k?"on":""))}
  add(w,skipper(()=>((got(c.id).changes||{})[i]||{}).skipped,skip,quiet=>{put();if(!quiet)draw()}))};
 draw();add(M,remark(()=>((got(c.id).changes||{})[i]||{}).his_comment,v=>{own().his_comment=v},put))}
function missed(c){
 if(c.partial)partial(c,true);else if(c.unreadable)add(M,el("p",T.unreadable,"box"));
 for(const n of c.notes)add(M,el("p",T.note+" "+n,"small"));
 const w=el("div"),put=n=>touch(c.id,n===undefined?"m":"f"+n);add(M,el("h2",c.unreadable?T.missed_unreadable:c.unchanged?T.missed_unchanged:T.missed_q),w);
 const draw=()=>{w.textContent="";const a=got(c.id),two=el("div",undefined,"two");
  for(const [k,t] of [["no",T.none_err],["yes",T.some_err]])add(two,btn(t,()=>{const m=mine(c.id);m.missed=k;delete m.missed_skipped;touch(c.id,"m","s");draw()},"mid"+(a.missed===k?" on":"")));
  add(w,two);
  if(a.missed==="yes"){add(w,el("p",T.tap,"small"));
  c.sentences.forEach((s,n)=>{const f=(a.found||{})[n];
   add(w,btn(s,()=>{const m=mine(c.id);if(m.found[n])m.found[n]=null;else{const b=sentence(c,n);m.found[n]={text:b.text,base:b.text,span:b.span,also:[],kinds:[]}}put(n);draw()},"row"+(f?" on":"")));
   if(f){const live=()=>mine(c.id).found[n]=mine(c.id).found[n]||{text:f.base||s,base:f.base||s,span:f.span,also:[],kinds:[]};
    add(w,add(el("div",undefined,"box"),el("p",T.sentence,"label"),el("p",f.base||s,"sent"),writer(live,T.right_short,()=>put(n),draw)))}})}
  add(w,skipper(()=>got(c.id).missed_skipped,v=>{const m=mine(c.id);delete m.missed;m.missed_skipped=v},quiet=>{touch(c.id,"m","s");if(!quiet)draw()}))};
 draw();add(M,remark(()=>got(c.id).his_comment,v=>{mine(c.id).his_comment=v},()=>touch(c.id,"k")))}
function show(b,k){
 const part=batches()[b],s=screens(part),x=s[k],c=x.c;view=()=>show(b,k);current=c.id;clear();K.hidden=false;
 const top=add(el("div",undefined,"top"),el("span",T.doc_n.replace("{n}",x.n+1).replace("{N}",part.length)));
 if(x.i>=0)add(top,el("span",T.change_n.replace("{i}",x.i+1).replace("{k}",c.changes.length)));
 const fill=el("div");fill.style.width=Math.round(100*(k+1)/s.length)+"%%";add(M,top,add(el("div",undefined,"bar"),fill));
 if(x.i>=0)change(c,x.i);else missed(c);
 const d=add(el("details"),el("summary",T.whole_doc),marks(c.segments,"box whole"));add(M,d);
 BACK.textContent=T.back;BACK.onclick=()=>k?show(b,k-1):home();
 NEXT.textContent=k+1<s.length?T.next:T.done;NEXT.onclick=()=>k+1<s.length?show(b,k+1):home();tell();
}
home();
</script></body></html>
"""


RICH_CSS = (".sent ul,.sent ol,.whole ul,.whole ol{margin:4px 0;padding-left:26px}.sent li,.whole li{margin:2px 0}"
            ".sent h3,.whole h3{font-size:1.05em;margin:8px 0 4px}.sent p,.whole p{margin:6px 0}")
# A marks set only (items carry `blocks`): the page draws a document's headings as headings and its list items as lists,
# the mark characters left out. The same text, the same offsets and the same answers; a plain set never gets this code.
RICH_JS = """
// A marks set (G-20261212-1548 item 7): headings and list items drawn as such. The text keeps its marks, so every offset stays.
const plainMarks=marks;
function rich(segs,cls,base,blocks){
 const root=el("div",undefined,cls);let pos=base,cur=null,box=null,at=null;
 const start=b=>{at=b;
  if(b.type==="item"){const tag=b.list==="ol"?"ol":"ul";
   if(!box||box.tagName.toLowerCase()!==tag){box=el(tag);if(tag==="ol"&&b.number)box.start=b.number;root.appendChild(box)}
   cur=el("li");if(b.depth>1)cur.style.marginLeft=(b.depth-1)*20+"px";if(tag==="ol"&&b.number)cur.value=b.number;box.appendChild(cur)}
  else{box=null;cur=el(b.type==="heading"?"h3":"p");root.appendChild(cur)}};
 const put=(k,t)=>{if(!t)return;if(!cur)start({type:"paragraph"});cur.appendChild(el(k==="keep"?"span":k,t))};
 for(const [k,t] of segs){
  if(k==="ins"){put(k,t);continue}
  let i=0;
  while(i<t.length){const p=pos+i,b=blocks.find(x=>x.s<=p&&p<x.e+2);let n;
   if(!b){put(k,t.slice(i));break}
   if(at!==b)start(b);
   if(p<b.s+b.m)n=Math.min(t.length-i,b.s+b.m-p);
   else if(p<b.e){n=Math.min(t.length-i,b.e-p);put(k,t.slice(i,i+n))}
   else n=Math.min(t.length-i,b.e+2-p);
   i+=n}
  pos+=t.length}
 return root}
marks=function(segs,cls){const c=D.items.find(x=>x.id===current);if(!c||!c.blocks)return plainMarks(segs,cls);
 const ch=c.changes.find(x=>x.segs===segs),base=segs===c.segments?0:ch&&ch.span?ch.span[0]:-1;
 return base<0?plainMarks(segs,cls):rich(segs,cls,base,c.blocks)};
"""


def set_id(value):
    """What ties his answers to the page they were given on: its cards (without salvage, base_value) and the kind of page."""
    return hashlib.sha256(json.dumps([PAGE_KIND, base_value(value)], sort_keys=True).encode()).hexdigest()[:12]


def plain(text):
    """Small letters and straight quotation marks, letter for letter, as dictation and a phone's keyboard write them."""
    return text.translate({0x2018: "'", 0x2019: "'", 0x201c: '"', 0x201d: '"'}).lower()


def texts(box):
    """His wording and his other right wordings, each once, none empty."""
    out = []
    for t in [box.get("text"), *(box.get("also") or [])]:
        t = " ".join(str(t or "").split())
        if t and t not in out:
            out.append(t)
    return out


def phrases(text, after):
    """The CHANGE pieces that turn `text` into `after`: each word diff widened, a word at a time either side, until its
    words stand once in the document; pieces that meet are one. [(start, end, new)]."""
    diffs = oq.diff_changes(text, after)
    words = [m.span() for m in re.finditer(r"\S+", text)]
    pieces = []
    for d in diffs:
        s, e, side = d["start"], d["end"], 0
        while True:
            old = text[s:e]
            core = (s + len(old) - len(old.lstrip()), e - len(old) + len(old.rstrip()))
            if old.strip() and oq.place_of(text, old) == core:
                s, e = core
                break
            left, right = [w for w in words if w[1] <= s], [w for w in words if w[0] >= e]
            if not left and not right:
                return None
            if (side % 2 == 0 and left) or not right:
                s = left[-1][0]
            else:
                e = right[0][1]
            side += 1
        s, e = min(s, d["start"]), max(e, d["end"])         # the white space the diff took is the piece's too
        if pieces and s <= pieces[-1][1]:
            s = min(s, pieces[-1][0])
            e = max(e, pieces[-1][1])
            pieces.pop()
        pieces.append((s, e))
    out = []
    for s, e in pieces:
        inner = [d for d in diffs if s <= d["start"] and d["end"] <= e]
        new = oq.apply(text[s:e], [dict(d, start=d["start"] - s, end=d["end"] - s) for d in inner])
        out.append((s, e, new))
    return out


def layered(text, steps):
    """([{s, e, new, whole, reason}], why none): his answers on one document laid one over another in screen order, as
    the page prefills them. ("point", ...) is the model's change he called right; ("whole", ...) a sentence he wrote,
    which takes the place of every earlier answer inside it (its box was prefilled with them). A change he called right
    inside a sentence he already wrote is put into his words where its old words stand once."""
    out = []
    for kind, s, e, new, reason in steps:
        if kind == "whole":
            inside = [x for x in out if s <= x["s"] and x["e"] <= e]
            out = [x for x in out if x not in inside]
            if any(x["s"] < e and s < x["e"] for x in out):
                return None, "two answers on one sentence"
            out.append({"s": s, "e": e, "new": new, "whole": True,
                        "reason": reason or next((x["reason"] for x in inside if x["reason"]), "")})
            continue
        host = next((x for x in out if x["whole"] and x["s"] <= s and e <= x["e"]), None)
        if host:
            old = text[s:e]
            if not old or host["new"].count(old) != 1:
                return None, "two answers on one sentence"
            host["new"] = host["new"].replace(old, new, 1)
            host["reason"] = host["reason"] or reason
        elif any(x["s"] < e and s < x["e"] or (x["s"], x["e"]) == (s, e) for x in out):
            return None, "two answers on one sentence"
        else:
            out.append({"s": s, "e": e, "new": new, "whole": False, "reason": reason})
    return sorted(out, key=lambda x: x["s"]), None


def wording(text, out, a, b):
    """The words of text[a:b] with his answers inside it; None where one reaches out of it."""
    if out is None or any(x["s"] < b and a < x["e"] and not (a <= x["s"] and x["e"] <= b) for x in out):
        return None
    inner = [{"id": str(n), "start": x["s"] - a, "end": x["e"] - a, "old": text[x["s"]:x["e"]], "new": x["new"]}
             for n, x in enumerate(out) if a <= x["s"] and x["e"] <= b]
    return oq.apply(text[a:b], inner)


def steps_of(it, answer, finished=True):
    """(the steps of layered, why none). good: the model's change; better: his sentence; found: his sentence; either and
    bad: nothing. `finished`: every change and the missed question answered, as a training pair needs."""
    steps = []
    for n, ch in enumerate([] if answer.get("from_v1") else it["changes"]):
        v = (answer.get("changes") or {}).get(str(n)) or {}
        if ch.get("salvaged") and v.get("verdict") is None:
            continue        # a salvaged change is optional: a document answered before it was shown stays finished
        if finished and (v.get("verdict") not in VERDICTS or (ch["reason"] and v.get("reason") not in REASONS)):
            return None, "not finished"
        said = ch["reason"] if v.get("reason") == "right" else ""
        kinds = " ".join(KINDS[k] for k in v.get("kinds") or [])
        if v.get("verdict") == "good":
            if not ch["placed"]:
                if not finished:
                    continue
                return None, "a change rated right has no place in the document"
            steps.append(("point", ch["at"][0], ch["at"][1], ch["new"], said))
        elif v.get("verdict") == "better":
            his = texts(v)
            if not his or ch["span"] is None:
                if not finished:
                    continue
                return None, "a better wording with no words or no place"
            steps.append(("whole", ch["span"][0], ch["span"][1], his[0], said or kinds))
    if finished and answer.get("missed") not in ("no", "yes"):
        return None, "not finished"
    for n, f in sorted((answer.get("found") or {}).items(), key=lambda x: int(x[0])):
        his = texts(f) if f else []         # None: a sentence tapped and taken away again
        if answer.get("missed") == "yes" and his:
            a, b = found_span(it, int(n), f)
            steps.append(("whole", a, b, his[0], str(f.get("why") or "").strip() or " ".join(KINDS[k] for k in f.get("kinds") or [])))
    return steps, None


def found_span(it, n, f):
    """The span a sentence box stands for: its sentence, or the whole of a change it lies in (the page widens it to
    whole sentences that cover it); anything else is the sentence alone."""
    span = f.get("span") if isinstance(f, dict) else None
    starts, ends = {s[0] for s in it["spans"]}, {s[1] for s in it["spans"]}
    if isinstance(span, list) and len(span) == 2 and all(isinstance(x, int) for x in span) and span[0] in starts \
            and span[1] in ends and span[0] <= it["spans"][n][0] and it["spans"][n][1] <= span[1]:
        return tuple(span)
    return tuple(it["spans"][n])


def edits_of(it, answer):
    """(the edits his answer makes to one document, each with the reason it can be given, why none)."""
    steps, why = steps_of(it, answer)
    if steps is None:
        return None, why
    out, why = layered(oqs_text(it), steps)
    return (None, why) if out is None else ([(x["s"], x["e"], x["new"], x["reason"]) for x in out], None)


def built_pair(text, it, answer):
    """(the training reply, the reasons it lacks, why none) from his answer on one training document, in the reply form,
    read back by the reader. A change with no reason he gave or rated right is written without a REASON line and named."""
    edits, why = edits_of(it, answer)
    if edits is None:
        return None, [], why
    after = oq.apply(text, [{"id": str(n), "start": s, "end": e, "old": text[s:e], "new": new} for n, (s, e, new, _r) in enumerate(edits)])
    if after is None:
        return None, [], "two answers on one sentence"
    if alike_same(after, text):
        return "ANSWER: no change", [], None
    pieces = phrases(text, after)
    if pieces is None:
        return None, [], "the words do not stand once in the document"
    lines, lacking = [], []
    for s, e, new in pieces:
        old = " ".join(text[s:e].split())
        if '"' in old + new:
            return None, [], "a quotation mark inside the words"
        reason = next((" ".join(r.split()) for a, b, _n, r in edits if a < e and s < b and r.strip()), "")
        lines.append('CHANGE: "%s" -> "%s"' % (old, " ".join(new.split())))
        if reason:
            lines.append("REASON: " + reason)
        else:
            lacking.append(old)
    raw = "%s\nANSWER: edit" % "\n".join(lines)
    output, _ = oq.from_reply("x", text, raw)
    skip = {"quotes_in_input", *(("reason_to_change", "change_has_reason") if lacking else ())}
    if output is None or not alike_same(output["proposed"], after) or any(
            v.get("failed") for k, v in oq.measure(output).items() if k not in skip):
        return None, [], "the form does not read back"
    return raw, lacking, None


def alike_same(a, b):
    return a.split() == b.split()


def a_skip(s):
    """A skip as the page writes it: {reason: one of SKIPS, text: his words, "other" alone}."""
    return isinstance(s, dict) and s.get("reason") in SKIPS and not set(s) - {"reason", "text"} \
        and (not s.get("text") or s["reason"] == "other" and isinstance(s["text"], str))


def check_answer(it, answer):
    """His answer on one document holds only what the page can write."""
    if not isinstance(answer, dict) or set(answer) - {"changes", "found", "missed", "from_v1", COMMENT, MISSED_SKIP}:
        raise ValueError("document %s: not in the page's form" % it["id"])
    if not isinstance(answer.get(COMMENT, ""), str):
        raise ValueError("document %s: his comment is not text" % it["id"])
    if MISSED_SKIP in answer and (not a_skip(answer[MISSED_SKIP]) or answer.get("missed") is not None):
        raise ValueError("document %s: a skip the page does not write" % it["id"])
    for n, v in (answer.get("changes") or {}).items():
        if not (str(n).isdigit() and int(n) < len(it["changes"])) or not isinstance(v, dict):
            raise ValueError("document %s: an answer on no change" % it["id"])
        if not isinstance(v.get(COMMENT, ""), str):
            raise ValueError("document %s: his comment is not text" % it["id"])
        if SKIP in v and (not a_skip(v[SKIP]) or set(v) - {SKIP, COMMENT}):
            raise ValueError("document %s: a skip the page does not write" % it["id"])
        if v.get("verdict") not in (None, *VERDICTS) or v.get("reason") not in (None, *REASONS) or set(v.get("kinds") or []) - set(KINDS):
            raise ValueError("document %s: an answer the page does not give" % it["id"])
    for n, f in (answer.get("found") or {}).items():
        if not (str(n).isdigit() and int(n) < len(it["sentences"])) or not (f is None or isinstance(f, dict)) \
                or set((f or {}).get("kinds") or []) - set(KINDS):
            raise ValueError("document %s: an answer on no sentence" % it["id"])
    if answer.get("missed") not in (None, "no", "yes"):
        raise ValueError("document %s: an answer the page does not give" % it["id"])


def key_additions(it, answer):
    """What his answer on one test document says about right answers, for output_quality_set.with_operator: sentences
    that read right (his wordings, their alternatives, a change he called right), changes he called harmless, and errors
    he found. Never read by the page, never a training target."""
    accept, tolerated, found, text = [], [], [], oqs_text(it)
    for n, ch in enumerate(it["changes"]):
        v = (answer.get("changes") or {}).get(str(n)) or {}
        if ch["span"] is not None and v.get("verdict") in ("good", "either"):
            tolerated.append({"before": ch["before"], "after": ch["after"], "from": v["verdict"]})
    steps, _ = steps_of(it, answer, finished=False)
    out, why = layered(text, steps)
    if out is None:
        return {"accept": [], "tolerated": tolerated, "found": [], "not_read": why}
    # The whole sentence as it reads after all his answers, never one change alone: a sentence he called right in
    # part still holds what he left in it, and with_operator holds it to the planted words.
    for x in out:
        span = [x["s"], x["e"]] if x["whole"] else list(covering([tuple(s) for s in it["spans"]], x["s"], x["e"]))
        final = wording(text, out, *span)
        if final is not None and {"span": span, "text": final, "from": "his"} not in accept:
            accept.append({"span": span, "text": final, "from": "his"})
    for n, ch in enumerate(it["changes"]):
        v = (answer.get("changes") or {}).get(str(n)) or {}
        if v.get("verdict") == "better" and ch["span"] is not None:
            accept += [{"span": ch["span"], "text": t, "from": "also"} for t in texts(v)[1:]]
    if answer.get("missed") == "yes":
        for n, f in (answer.get("found") or {}).items():
            span = list(found_span(it, int(n), f))
            his = texts(f) if f else []
            found += [{"span": span, "text": t} for t in his if t != " ".join(it["sentences"][int(n)].split())]
            accept += [{"span": span, "text": t, "from": "also"} for t in his[1:]]
    return {"accept": accept, "tolerated": tolerated, "found": found}


def read_answers(answers, replies, value, layers=()):
    """His answers held to the page they came from: per test document his verdicts and what they add to the key; per
    training document the pair of the model's reply and the reply built from his words. `layers`: review layers
    (output_quality_review.read_layer), read into an `approved` block beside his first pass, never into it."""
    if not isinstance(answers, dict) or answers.get("schema") != ANSWERS_SCHEMA:
        raise ValueError("not the page's answers")
    if answers.get("set") != set_id(value):
        raise ValueError("these answers are not from this page")
    items = {c["id"]: c for c in value["items"]}
    test, training = answers.get("test_only") or {}, answers.get("training_only") or {}
    if any(items.get(i, {}).get("side") != "test" for i in test) or any(items.get(i, {}).get("side") != "training" for i in training):
        raise ValueError("an answer on a document that is not of that side")
    for i, a in [*test.items(), *training.items()]:
        check_answer(items[i], a)
    counts = {"verdict": {k: 0 for k in VERDICTS}, "reason": {k: 0 for k in REASONS}, "missed": {"no": 0, "yes": 0}}
    for a in test.values():
        for v in (a.get("changes") or {}).values():
            for q in ("verdict", "reason"):
                if v.get(q) in counts[q]:
                    counts[q][v[q]] += 1
        if a.get("missed") in counts["missed"]:
            counts["missed"][a["missed"]] += 1
    pairs, kept = [], []
    for i, a in sorted(training.items()):
        text = oqs_text(items[i])
        reply, lacking, why = built_pair(text, items[i], a)
        if reply:
            pairs.append(dict({"id": i, "bad": replies.get(i, ""), "fixed": reply, "his_words": a},
                              **({"no_reason_for": lacking} if lacking else {})))
        else:
            kept.append({"id": i, "why": why, "his_words": a})
    record = {"schema": RECORD_SCHEMA, "answers_schema": ANSWERS_SCHEMA, "set": answers["set"], "ratings_test_only": test, "counts": counts,
              "key_additions_test_only": {i: key_additions(items[i], a) for i, a in sorted(test.items())},
              "training": "on `fixed` alone: the prompt, the document in it and `bad` are masked, never a target",
              "pairs_training_only": pairs, "not_built": kept, "his_comments": his_comments(test, training),
              "skipped_by_batch": skipped_by_batch(value, test, training)}
    if layers:
        record["approved"] = approved_block(answers, replies, value, layers, record)
    return record


def his_comments(test, training):
    """Every comment he wrote in a screen's comment box, tagged as his and by screen, for the supervisor's batch review:
    never a rating, a key addition or a training target."""
    out = []
    for side, answers in (("test", test), ("training", training)):
        for i, a in sorted(answers.items()):
            for n, v in sorted((a.get("changes") or {}).items(), key=lambda x: int(x[0])):
                if (v.get(COMMENT) or "").strip():
                    out.append({"id": i, "side": side, "screen": "c" + str(n), "text": v[COMMENT].strip(), "tag": "his comment"})
            if (a.get(COMMENT) or "").strip():
                out.append({"id": i, "side": side, "screen": "missed", "text": a[COMMENT].strip(), "tag": "his comment"})
    return out


def skipped_by_batch(value, test, training):
    """{batch number: [screens he skipped, with his reason]} for the supervisor's review (D-1499). A skip is never an
    answer: no rating, key addition or training pair is read from it."""
    out = {}
    for n, it in enumerate(value["items"]):
        a = (test if it["side"] == "test" else training).get(it["id"]) or {}
        rows = [("c" + str(k), v[SKIP]) for k, v in sorted((a.get("changes") or {}).items(), key=lambda x: int(x[0])) if SKIP in v]
        rows += [("missed", a[MISSED_SKIP])] if MISSED_SKIP in a else []
        for screen, s in rows:
            out.setdefault(str(n // BATCH + 1), []).append(dict({"id": it["id"], "side": it["side"], "screen": screen, "reason": s["reason"]},
                                                                 **({"text": s["text"].strip()} if (s.get("text") or "").strip() else {})))
    return out


def approved_block(answers, replies, value, layers, first):
    """The review layers (output_quality_review.py) on top of his first pass, the test side alone: the merged ratings and
    a labelled copy of the key additions, apart from his first pass's, which stay as they were. Training rows from
    approved items are output_quality_train.py's (build --approved-layer)."""
    items = {c["id"]: c for c in value["items"]}
    merged, applied = review.merge(answers, layers, items)
    got = read_answers(merged, replies, value)
    adds, gone = review.labelled_additions(first["key_additions_test_only"], got["key_additions_test_only"], applied)
    test = {i: x for i, x in sorted(applied.items()) if items[i]["side"] == "test"}
    # An approved missed error carries no wording: on the test side it is listed by its sentence, labelled, beside the
    # key additions; it puts no wording into the key.
    errors = {i: [{k: x[k] for k in ("span", "sentence", "issue", "kinds", "label", "batch") if k in x} for x in xs if x["kind"] == "missed"]
              for i, xs in test.items()}
    return {"label": review.LABEL, "layers": [{"layer": l["layer"], "batch": l["batch"], "at": l["at"], "sha256": l["sha256"]} for l in layers],
            "items_test_only": test, "training_items": {i: x for i, x in sorted(applied.items()) if items[i]["side"] == "training"},
            "notes": [n for l in layers for n in l["notes"]] + [dict(x, id=i) for i, xs in sorted(applied.items()) for x in xs if x["kind"] in review.NOTE_LIKE],
            "errors_test_only": {i: e for i, e in errors.items() if e},
            "ratings_test_only": got["ratings_test_only"], "key_additions_test_only": adds, "withdrawn_from_the_key": gone}


def oqs_text(it):
    """The document as it was given, from the page's own cards."""
    return "".join(t for k, t in it["segments"] if k != "ins")


def convert_v1(old, value):
    """An answers file of the old page in this page's form, as far as it goes. Its yes or no ratings say nothing of one
    change and are kept apart, unread; a fix becomes the sentence it stands in with his words put in (his reason kept);
    a fix whose words do not stand once is listed. The old fix was the whole of what a document needed, so `from_v1`
    takes none of the model's changes, as the old pairs did."""
    if not isinstance(old, dict) or old.get("schema") != OLD_SCHEMA:
        raise ValueError("not the old page's answers")
    items = {c["id"]: c for c in value["items"]}
    training, lost = {}, []
    for i, f in sorted((old.get("fixes_training_only") or {}).items()):
        if items.get(i, {}).get("side") != "training" or not isinstance(f, dict):
            raise ValueError("an old fix on a document that is not of the training side")
        it, text = items[i], oqs_text(items[i])
        if f.get("none"):
            training[i] = {"changes": {}, "found": {}, "missed": "no", "from_v1": True}
            continue
        found = {}
        for c in f.get("changes") or []:
            wrong, right, why = (str(c.get(k) or "").strip() for k in ("wrong", "right", "why"))
            if not (wrong or right):
                continue
            start, end = oq.place_of(text, wrong)
            if start < 0 and len(plain(text)) == len(text):     # dictation writes letters, quotation marks and full stops its own way
                start, end = oq.place_of(plain(text), plain(wrong.rstrip(ENDS)))
                right = right.rstrip(ENDS) if wrong.rstrip(ENDS) != wrong else right
                same = next((k for k, (x, y) in enumerate(zip(plain(text[start:end]), plain(right))) if x != y), min(end - start, len(right)))
                right = text[start:start + same] + right[same:] if start >= 0 else right     # the document's own case where he kept its words
            n = next((k for k, (a, b) in enumerate(it["spans"]) if a <= start and end <= b), None) if start >= 0 else None
            if n is None:
                lost.append({"id": i, "his_words": c, "why": "the wrong words do not stand once in one sentence"})
                continue
            found.setdefault(n, []).append((start, end, right, why))
        for n, fixes in list(found.items()):
            a, b = it["spans"][n]
            new = oq.apply(text[a:b], [{"id": str(k), "start": s - a, "end": e - a, "old": text[s:e], "new": r}
                                       for k, (s, e, r, _w) in enumerate(fixes)])
            del found[n]
            if new is None:
                lost += [{"id": i, "why": "two fixes on the same words"}]
                continue
            found[str(n)] = {"text": new, "also": [], "kinds": [], "why": " ".join(dict.fromkeys(w for *_x, w in fixes if w))}
        if found:
            training[i] = {"changes": {}, "found": found, "missed": "yes", "from_v1": True}
    when = {k.split(".", 1)[1]: v for k, v in (old.get("when") or {}).items() if k.startswith("fix.")}
    return {"schema": ANSWERS_SCHEMA, "set": set_id(value), "converted_from": {"schema": OLD_SCHEMA, "set": old.get("set")},
            "at": old.get("at"), "when": {i: when[i] for i in training if i in when}, "test_only": {}, "training_only": training,
            "old_ratings_test_only_unread": old.get("ratings_test_only") or {}, "not_converted": lost}


# The private web page's second store, beside the browser's own: one document. It is read before the page opens (or while it
# is open, after ten seconds), never written before it was read, read again before each write, one write at a time; a write
# or a read that fails is tried again, and the page says so. Another page's answers are never written over; a document
# that holds no answers at all is taken.
WEB = """
remote="loading";
(()=>{
 let ref=null,busy=false,timer=0,opened=false;
 const open=()=>{if(opened)return;opened=true;view()};
 const read=s=>{try{return s.exists?JSON.parse(s.data().json):null}catch(e){return null}};
 const ours=g=>!!g&&(g.set===D.set||D.also.includes(g.set));
 const none=g=>!!g&&["ratings_test_only","fixes_training_only","test_only","training_only"].every(k=>!Object.keys(g[k]||{}).length);
 const had=g=>taken(g.test_only,g.training_only,g.when,g.at);
 const fresh=async at=>{const s=await at.get();if(s.metadata&&s.metadata.fromCache)throw Error("cached");return s};
 const later=n=>{clearTimeout(timer);timer=setTimeout(push,n)};
 // A write the store refuses as such (invalid_argument) is not tried again: the answers are shown to copy by hand.
 const refused=e=>/invalid.?argument/i.test(String((e&&e.code)||"")+" "+String((e&&e.message)||""));
 const push=async()=>{
  if(busy||!dirty||!ref||remote==="refused")return;busy=true;dirty=false;clearTimeout(timer);
  try{const g=read(await fresh(ref));if(ours(g))A=merge(had(g),A);dirty=false;const sent=new Map(pending);await ref.set({json:out()});remote="ok";
   for(const [k,v] of sent)if(pending.get(k)===v)pending.delete(k);keepPending()}
  catch(e){dirty=true;remote=refused(e)?"refused":"bad"}
  busy=false;local();tell();if(remote==="refused")return manual(T.refused);if(dirty)later(remote==="bad"?5000:1500)};
 onsave=()=>{dirty=true;if(ref&&remote!=="refused")later(1500)};
 document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="hidden")push()});
 const load=async()=>{
  try{
   const db=window.claude&&window.claude.use?await window.claude.use("db"):null;
   if(!db){remote="none";dirty=false;onsave=()=>{};tell();return open()}
   let at=db.doc("tier0/answers"),s=await fresh(at),g=read(s);
   if(s.exists&&!ours(g)&&!none(g)){at=db.doc("tier0/answers-"+D.set);g=read(await fresh(at))}
   const old=ours(g)?had(g):null;
   if(old)A=merge(old,A);
   ref=at;remote="ok";local();
   if(pending.size||Object.keys(A.when).length&&!old){dirty=true;later(1500)}
   tell();if(!opened)open();else if(!touched.has(current))view();
  }catch(e){remote="bad";open();tell();setTimeout(load,5000)}};
 clear();K.hidden=true;add(M,el("p",T.loading));setTimeout(open,10000);load();
})();
"""


def web_page(text):
    """The page as an artifact takes it: its title, style and body alone."""
    head, body = text[text.index("<title>"):text.index("</head>")], text[text.index("<body>") + 6:text.index("</body>")]
    tokens = head[head.index("@media(prefers-color-scheme:dark){:root{") + 40:]
    tokens = tokens[:tokens.index("}")]
    head = head.replace("dark){:root{", 'dark){:root:not([data-theme="light"]){').replace("*{box-sizing", ':root[data-theme="dark"]{%s}\n*{box-sizing' % tokens)
    return head + body.replace("home();\n</script>", WEB + "</script>")


def build(value, text=None, also=()):
    text = text or json.loads(TEXT.read_text(encoding="utf-8"))
    data = dict(items=value["items"], text=text, batch=BATCH, set=set_id(value), also=list(also))
    body = json.dumps(data, ensure_ascii=False).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    page = PAGE % {"title": html.escape(text["title"]), "data": body, "schema": ANSWERS_SCHEMA}
    if any("blocks" in c for c in value["items"]):
        page = page.replace("</style>", RICH_CSS + "</style>", 1).replace("home();\n</script>", RICH_JS + "home();\n</script>", 1)
    return page


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--replies", type=Path, required=True)
    p.add_argument("--answers", type=Path)
    p.add_argument("--convert", type=Path, help="an answers file of the old page (output-quality-answers-v1)")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--web", action="store_true")
    p.add_argument("--marks-set", type=Path, help="a set of the input form \"marks\" (tools/tier0_markdown.py marks): its documents are the page's, drawn with their headings and lists")
    p.add_argument("--also", action="append", default=[], help="the set of an older page with the same cards, whose answers are taken")
    p.add_argument("--approved-layer", type=Path, action="append", default=[],
                   help="a review layer (tier0/review-claude-batchN, output_quality_review.py), repeatable: read into the record's "
                        "`approved` block beside his first pass, labelled; his first pass stays the default")
    a = p.parse_args(argv)
    if a.out.exists():
        print("refused: the output file exists")
        return 2
    rows = [json.loads(x) for x in a.replies.read_text(encoding="utf-8").splitlines() if x.strip()]
    replies = {r["id"]: r["text"] for r in rows if r.get("text")}
    try:
        docs = None
        if a.marks_set:
            got = json.loads(a.marks_set.read_text(encoding="utf-8"))
            if got.get("schema") != tm.MARKS_SCHEMA:
                raise ValueError("not a %s file" % tm.MARKS_SCHEMA)
            docs = [{"id": d["id"], "split": d["split"], "text": d["text"], "marks": d["marks"]} for d in got["documents"]]
        value = page_value(replies, docs, salvage=salvage_map(replies, docs))
    except ValueError as exc:
        print("refused: %s" % exc)
        return 2
    if a.approved_layer and not a.answers:
        print("refused: --approved-layer goes on top of his answers (--answers)")
        return 2
    if a.answers:
        try:
            got = read_answers(review.load_answers(a.answers), replies, value, [review.load_layer(x) for x in a.approved_layer])
        except ValueError as exc:
            print(exc if isinstance(exc, review.Refused) else "refused: %s" % exc)
            return 2
        a.out.write_text(json.dumps(got, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    elif a.convert:
        got = convert_v1(json.loads(a.convert.read_text(encoding="utf-8")), value)
        a.out.write_text(json.dumps(got, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print("%d fixes converted, %d not" % (len(got["training_only"]), len(got["not_converted"])))
    else:
        a.out.write_text(web_page(build(value, also=a.also)) if a.web else build(value, also=a.also), encoding="utf-8", newline="\n")
    sides = [c["side"] for c in value["items"]]
    print("%d documents: %d test (rated), %d training (fixed); %d screens; %d replies shown raw, %d salvaged changes" % (
        len(sides), sides.count("test"), sides.count("training"), sum(len(c["changes"]) + 1 for c in value["items"]),
        sum("partial" in c for c in value["items"]), sum(x.get("salvaged", False) for c in value["items"] for x in c["changes"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
