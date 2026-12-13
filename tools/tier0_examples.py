#!/usr/bin/env python3
"""Supervised examples from the operator's rating-page entries (G-20261213-0300, D-1591): one or more examples per
entry, cut to the passage, for the writer, the checker, the judge and the jury, each in its own reply form. No model is
called and nothing is launched. His words stay verbatim (Turkish untranslated); unreviewed Claude text is never a target.

    py -3.12 -X utf8 tools/tier0_examples.py build --page PAGE.html --answers ANSWERS.json --layer L1.json [--layer ...]
        --inventory DETAIL.md --tables TABLES.json --drafts REASON_DRAFTS.json --out FOLDER   (FOLDER under output/tier0_operator/)
    py -3.12 -X utf8 tools/tier0_examples.py selfcheck

The inputs are private and are read only: the rating page's data (the model's changes with their reasons), the page's
answers, the four approved review layers, and the entry-by-entry inventory (its A001.. and B01.. ids). The output folder is
private and never committed: writer.jsonl, checker.jsonl, judge.jsonl, jury.jsonl, ENTRY_MAP.md, COVERAGE.md,
REASON_PENDING_DRAFTS.md and SCAN.json (every SCAN.json key is written by this file; it records the SHA-256 of the page, the
answers, the documents and the two held-out files, and how many held texts were read per file).
Launch note (D-1586 and config/locked_test_items.json): the t01 to t20 rows and every row built from documents.json carry
text the locked file guards; a launch that carries these files needs a reads_locked decision in its spec.

Forms: the writer's is benchmark/baselines/output_quality/prompt.json (form 3: CHANGE, REASON, ANSWER); the checker's is
tools/tier0_meaning.py (one letter) and, for a reason that does not fit its change, a form proposed here (marked
`form: proposed`); the jury's is benchmark/baselines/output_quality/jury.json (Yes or No, or A or B); the judge's is his page's
own scale (good, better, either, bad; right, partly, wrong), marked `form: proposed` because no tier 0 judge tool asks it.
A writer row whose reason is not his and not approved has status `pending_reason` and no target: its draft reason is in
REASON_PENDING_DRAFTS.md for his approval. A row of the withdrawn, the model's own wrong text and his bullet marks carries
`contrast: true`: his withdrawn wording or his bullet marks stand as the rejected side, the target is the passage as it is.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]

HELD_IDS = [re.compile(x, re.I) for x in (r"u(0[1-9]|[1-4][0-9]|5[0-5])", r"h(00[1-9]|0[1-9][0-9]|10[0-9]|110)")]
HELD_TOKEN = re.compile(r"(?<![A-Za-z0-9])(?:u(?:0[1-9]|[1-4][0-9]|5[0-5])|h(?:00[1-9]|0[1-9][0-9]|10[0-9]|110))(?![A-Za-z0-9])", re.I)
HELD_FILES = {"documents_2.json": 55, "documents_3.json": 110}     # the held-out batches and how many texts each holds
RUN = 12                      # words in a row that count as one text's (output_quality_train.RUN)
PROVENANCE_APPROVED = "claude-suggested, seckin-approved"


class Refused(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Refused(why)


# ---- reading the inputs ---------------------------------------------------------------------------------------------

def read_page(html):
    m = re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S)
    need(m, "the page holds no data block")
    return {x["id"]: x for x in json.loads(m.group(1))["items"]}


def read_inventory(text):
    """[(entry id, doc, type, entry text)]: A001.. his entries (section 1a), B01.. the approved points (section 1b)."""
    a, b, sec = [], [], None
    for ln in text.split("\n"):
        if ln.startswith("## 1a"):
            sec = "a"
        elif ln.startswith("## 1b"):
            sec = "b"
        elif sec and ln.startswith("|") and not ln.startswith("|---") and not ln.startswith("| doc") and not ln.startswith("| batch"):
            c = [x.strip() for x in ln.strip().strip("|").split(" | ")]
            if sec == "a" and len(c) >= 4:
                a.append((c[0], c[1], c[2]))
            elif sec == "b" and len(c) >= 4:
                b.append((c[1], c[2], c[3]))
    entries = [("A%03d" % (i + 1), d, t, e) for i, (d, t, e) in enumerate(a)]
    entries += [("B%02d" % (i + 1), d, t, e) for i, (d, t, e) in enumerate(b)]
    return entries


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---- words and CHANGE lines -----------------------------------------------------------------------------------------

def tokens(s):
    return [(m.group(), m.start(), m.end()) for m in re.finditer(r"\S+", s)]


def pairs_of(before, after, whole):
    """[(old, new)]: the differing places of two texts as CHANGE-line pairs. `old` is copied exactly from `before` and
    stands once in `whole` (the document), with one or more words around it where needed."""
    tb, ta = tokens(before), tokens(after)
    sm = difflib.SequenceMatcher(None, [t[0] for t in tb], [t[0] for t in ta], autojunk=False)
    ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
    groups = []
    for _t, i1, i2, j1, j2 in ops:
        if groups and i1 - groups[-1][1] <= 1:
            g = groups[-1]
            groups[-1] = (g[0], i2, g[2], j2)
        else:
            groups.append((i1, i2, j1, j2))
    out = []
    for (i1, i2, j1, j2) in groups:
        k = 1
        while True:
            a, b = max(0, i1 - k), min(len(tb), i2 + k)
            c, d = max(0, j1 - k), min(len(ta), j2 + k)
            old = before[tb[a][1]:tb[b - 1][2]] if a < b else ""
            new = after[ta[c][1]:ta[d - 1][2]] if c < d else ""
            if old and whole.count(old) == 1 and old != new:
                break
            if a == 0 and b == len(tb) and c == 0 and d == len(ta):
                break
            k += 1
        out.append((old, new))
    return out


def trimmed(sentence, text):
    """The sentence without a leading or trailing part his text does not cover (a list number such as "2.")."""
    tb, ta = tokens(sentence), tokens(text)
    sm = difflib.SequenceMatcher(None, [t[0] for t in tb], [t[0] for t in ta], autojunk=False)
    blocks = [b for b in sm.get_matching_blocks() if b.size >= 2]
    if not blocks:
        return sentence
    i0 = blocks[0].a if blocks[0].b == 0 else 0
    i1 = blocks[-1].a + blocks[-1].size if blocks[-1].b + blocks[-1].size == len(ta) else len(tb)
    return sentence[tb[i0][1]:tb[i1 - 1][2]]


def change_lines(pairs):
    return "\n".join('CHANGE: "%s" -> "%s"' % (o, n) for o, n in pairs)


def apply_pairs(text, pairs):
    for o, n in pairs:
        need(text.count(o) >= 1, "a change's old words are not in the text: %r" % o)
        text = text.replace(o, n, 1)
    return text


# ---- the document and its sentences ---------------------------------------------------------------------------------

def sentence_of(item, pos):
    for i, (a, b) in enumerate(item["spans"]):
        if a <= pos <= b:
            return i
    return min(range(len(item["spans"])), key=lambda i: abs(item["spans"][i][0] - pos))


def passage_of(text, item, si):
    """The sentence si with its neighbours: the cut a row is made of."""
    a = item["spans"][max(0, si - 1)][0]
    b = item["spans"][min(len(item["spans"]) - 1, si + 1)][1]
    return text[a:b]


def marked(item, si, change=None):
    """The passage as the jury reads it, [-taken out-] and {+put in+}; the change shown is the one given."""
    a = item["spans"][max(0, si - 1)][0]
    b = item["spans"][min(len(item["spans"]) - 1, si + 1)][1]
    s0, s1 = item["spans"][si]
    text = "".join(t for k, t in item["segments"] if k != "ins")
    lead, trail = text[a:s0], text[s1:b]
    if change is None:
        return text[a:b]
    mid = "".join({"keep": "%s", "del": "[-%s-]", "ins": "{+%s+}"}[k] % t for k, t in change["segs"])
    return lead + mid + trail


# ---- forms ----------------------------------------------------------------------------------------------------------

def writer_user(passage):
    form = json.loads((ROOT / "benchmark" / "baselines" / "output_quality" / "prompt.json").read_text(encoding="utf-8"))
    return form["template"].replace("{text}", passage)


def jury_form():
    return json.loads((ROOT / "benchmark" / "baselines" / "output_quality" / "jury.json").read_text(encoding="utf-8"))


def reviewer_block(f, shown, old, new, reason, placed=True):
    lines = [f["document"] + ":", shown, "", f["said"] + ":", '%s 1: "%s" -> "%s"' % (f["change"], old, new)]
    if not placed:
        lines.append(f["no_place"])
    lines.append(f["reason"] + " " + reason if reason else f["no_reason"])
    return "\n".join(lines)


JUDGE_SCALE = ("Rate the change: good (it fixes a real error), better (it touches faulty words but leaves them wrong), "
               "either (the original was correct and the change is harmless), bad (it damages the meaning, adds an error or "
               "alters a correct term). Rate the reason apart: right, partly or wrong. Answer with two lines: "
               "CHANGE: <good|better|either|bad> and REASON: <right|partly|wrong>.")
CHECKER_REASON_Q = ("Does the reason given belong to this change and describe what the change does? Answer with one word: "
                    "right, partly or wrong.")
HELD_NOTE = "no h001-h110, no u01-u55, no held-out text"
# G-20261213-0350 item 1: his comments are targets, in the form of the role that learns from them (all three forms proposed here).
JUDGE_NOTE_SCALE = (JUDGE_SCALE.split(" Answer with")[0] + " If what you are shown is not enough to tell, write unsure for that line. "
                    "Then add one line NOTE: what a careful reader would say about this change or its reason, in a few words. "
                    "Answer with three lines: CHANGE: <good|better|either|bad|unsure>, REASON: <right|partly|wrong|unsure> and NOTE: <your remark>.")
CHECKER_FIT_Q = ("Does the reason given explain this change? Answer with two lines: FIT: <yes|partly|no> and NOTE: what the reason "
                 "gets wrong or leaves out, in a few words.")
MISSED_DOC_Q = ("Did the review leave an error in the document unfixed? Answer with MISSED: <yes|no|unsure>. After yes or unsure add "
                "one NOTE: line for each thing a careful reader would still point to, in a few words.")
MISSED_PASSAGE_Q = ("Did the review leave an error in this passage unfixed? Answer with MISSED: <yes|no|unsure>. After yes add one "
                    "WORDS: line for each repair: WORDS: \"old words\" -> \"new words\".")
MISSED_DOC_ONLY_Q = ("Is there an error in this document that a careful reader would still fix? Answer with MISSED: <yes|no|unsure>. "
                     "After yes or unsure add one NOTE: line for each thing a careful reader would point to, in a few words.")
MISSED_PASSAGE_ONLY_Q = ("Is there an error in this passage that a careful reader would still fix? Answer with MISSED: <yes|no|unsure>. "
                         "After yes add one WORDS: line for each repair: WORDS: \"old words\" -> \"new words\".")
COMMENT_FORMS = ("judge", "reason_fit", "missed_error")


# ---- the labels -----------------------------------------------------------------------------------------------------

def entry_key(doc, typ):
    """(field, index) of an inventory entry: where it sits in the answers or the layers."""
    m = re.match(r"(change|found|approved|amendment)\s+(.*?)(?:\s+\((c|sentence |f)?\s*(\d+)\))?$", typ)
    return m


def final_labels(answers_doc, approved_items):
    """Per change index: his labels with the approved layer on top (the last item decides; his words stay beside)."""
    out = {}
    for j, c in sorted((answers_doc.get("changes") or {}).items(), key=lambda kv: int(kv[0])):
        out[int(j)] = {"his": dict(c), "approved": [], "verdict": c.get("verdict"), "reason": c.get("reason"),
                       "text": c.get("text"), "verdict_by": "his" if c.get("verdict") else None}
    for it in approved_items:
        if it.get("kind") not in ("verdict", "reason_fix"):
            continue
        need(it.get("approved") or it.get("reason_approved"), "an approved-layer %s item of %s c%s carries no approval" % (it.get("kind"), it.get("id"), it.get("change")))
        j = it["change"]
        o = out.setdefault(j, {"his": {}, "approved": [], "verdict": None, "reason": None, "text": None, "verdict_by": None})
        o["approved"].append(it)
        if it.get("approved"):
            o["verdict"], o["verdict_by"] = it["approved"], "approved"
        if it.get("reason_approved"):
            o["reason"] = it["reason_approved"]
        if it.get("text"):
            o["text"] = it["text"]
    return out


def negation_flag(old, new):
    import output_quality as oq
    return oq.negation_changed(old, new)


def stable_letter(key):
    return "A" if int(hashlib.sha256(key.encode()).hexdigest(), 16) % 2 == 0 else "B"


# ---- the tables: what the approved review added, as wording (private, read from a file) --------------------------------
# tables.json: missed_pairs (the approved sentence -> [[old, new]] as exact substrings of the document: the words its issue
# states, never a guess), missed_reason_pending, missed_bare (an issue that is only the corrected words), better_pairs ("doc|n"),
# soft ("doc|c|n": he was unsure or the target is one of several forms), found_contrast (withdrawn by approval), found_soft_only
# (both forms right), found_marks (his bullet marks), unchanged_right, safety_first, complete_docs.
T = {}


def load_tables(path_or_dict):
    value = path_or_dict if isinstance(path_or_dict, dict) else json.loads(Path(path_or_dict).read_text(encoding="utf-8"))
    T.clear()
    T.update(value)
    T["_soft"] = {tuple([k.split("|")[0], k.split("|")[1], int(k.split("|")[2])]): v for k, v in value.get("soft", {}).items()}
    T["_better"] = {(k.split("|")[0], int(k.split("|")[1])): [tuple(x) for x in v] for k, v in value.get("better_pairs", {}).items()}
    for name in ("found_contrast", "found_soft_only", "found_marks"):
        T["_" + name] = {(k.split("|")[0], int(k.split("|")[1])) for k in value.get(name, [])}
    T["_missed"] = {k: [tuple(x) for x in v] for k, v in value.get("missed_pairs", {}).items()}


C = {}                                                  # comment_forms.json: {"entries": {entry id: {category, forms, soft}}}
R = {}                                                  # reasons_r4.json: D-1604, {"use": {fix id: {text | model_reason}}, "left_out": {fix id: why}}


def load_comments(path_or_dict):
    value = path_or_dict if isinstance(path_or_dict, dict) else json.loads(Path(path_or_dict).read_text(encoding="utf-8"))
    for eid, v in value["entries"].items():
        need(set(v["forms"]) <= set(COMMENT_FORMS) and v["forms"], "comment %s: forms must be among %s" % (eid, COMMENT_FORMS))
    C.clear()
    C.update(value)


def load_reasons(path_or_dict):
    value = path_or_dict if isinstance(path_or_dict, dict) else json.loads(Path(path_or_dict).read_text(encoding="utf-8"))
    R.clear()
    R.update(value)


def closest_sentence(item, candidates):
    """The sentence a change that has no place in the document most resembles (a change the page could not place)."""
    cands = [c for c in candidates if c]
    return max(range(len(item["sentences"])),
               key=lambda i: max(difflib.SequenceMatcher(None, item["sentences"][i], c).ratio() for c in cands))


def sentence_index_of(item, text, old):
    need(text.count(old) == 1, "the old words are not once in the document: %r" % old)
    return sentence_of(item, text.index(old))


def build_all(page, docs, answers, layers, inventory):
    """Everything: the fixes, the rows of the four roles, the entry map. A pure function of the inputs."""
    approved = {}
    for lay in layers:
        for it in lay["approved"] + lay.get("amendments_to_earlier_batches", []):
            approved.setdefault(it["id"], []).append(dict(it, _batch=lay["batch"]))
    split = {}
    for side in ("test_only", "training_only"):
        for k, v in answers[side].items():
            split[k] = (side, v)
    ent = {"his": {}, "app": {}}
    for eid, doc, typ, text in inventory:
        ent.setdefault(eid, (doc, typ, text))
    by_doc = {}
    for eid, doc, typ, text in inventory:
        by_doc.setdefault(doc, []).append((eid, typ, text))
    rows = {"writer": [], "checker": [], "judge": [], "jury": []}
    used = {}                                              # entry id -> {role: [example ids]}
    notes = []

    def use(eids, role, xid, how):
        for e in eids:
            used.setdefault(e, {}).setdefault(role, []).append((xid, how))

    def eids_where(doc, pred):
        return [e for e, typ, text in by_doc.get(doc, []) if pred(typ, text)]

    drafts, excluded = [], []
    for doc in sorted(docs):
        item, text = page[doc], docs[doc]["text"]
        side, ans = split[doc]
        t_side = doc.startswith("t")
        appr = approved.get(doc, [])
        labels = final_labels(ans, appr)
        readable = not item["unreadable"]
        changes = item["changes"]
        dtag = {"side": "test (relaxed, D-1586)" if t_side else "training"}
        doc_unsure = (ans.get("missed_skipped") or {}).get("reason")
        doc_ids = eids_where(doc, lambda t, x: t in ("missed yes/no", "missed_skipped reason", "missed_skipped text",
                                                       "document his_comment", "approved skipped_resolved", "approved note",
                                                       "amendment note_fix", "approved verdict_salvaged"))
        # ---- the fixes of this document ------------------------------------------------------------------------
        fixes, contrasts = [], []

        def fix(kind, key, pairs, reason, reason_by, eids, soft=None, provenance="his", accepted=(), issue=None):
            ps = [(o, n, sentence_index_of(item, text, o)) for o, n in pairs]
            fixes.append({"id": "%s-%s%s" % (doc, kind, key), "kind": kind, "key": key, "pairs": ps, "reason": reason,
                          "reason_by": reason_by, "entries": eids, "soft": soft, "provenance": provenance,
                          "accepted": list(accepted), "issue": issue})
            return fixes[-1]

        mp = {}                                            # model change j -> its pairs and sentence
        for j, c in enumerate(changes):
            if c["placed"] and c["before"] != c["after"]:
                pr = pairs_of(c["before"], c["after"], text)
            else:
                old, new = "".join(t for k, t in c["segs"] if k == "del"), "".join(t for k, t in c["segs"] if k == "ins")
                pr = pairs_of(c["before"], c["after"], c["before"]) if c["before"] and c["before"] != c["after"] else (
                    [(old, new)] if old != new else [])
            lab0 = labels.get(j, {})
            si = sentence_of(item, c["span"][0]) if c.get("span") else closest_sentence(
                item, [c["before"], "".join(t for k, t in c["segs"] if k == "del"), lab0.get("text") or ""])
            mp[j] = {"pairs": pr, "si": si, "change": c}
        cent = {}
        for j in range(len(changes)):
            tag = "(c%d)" % j
            cent[j] = eids_where(doc, lambda t, x, tag=tag: t.endswith(tag) and t.split(" ")[0] in ("change", "approved", "amendment")
                                 and not t.startswith("approved found") and not t.startswith("amendment found"))
        for j, c in enumerate(changes):
            lab = labels.get(j, {})
            v = lab.get("verdict")
            soft = T['_soft'].get((doc, "c", j))
            pend = lab.get("reason") != "right"
            if v == "good":
                fix("c", j, [(o, n) for o, n in mp[j]["pairs"] if o != n], c["reason"] if not pend else None,
                    "the model's own reason, rated right by him" if not pend else None, cent[j], soft,
                    "his" if lab.get("verdict_by") == "his" else PROVENANCE_APPROVED)
            elif v == "better":
                tx = lab.get("text")
                if (doc, j) in T['_better']:
                    pr = T['_better'][(doc, j)]
                else:
                    need(tx, "%s c%d: a better with no wording" % (doc, j))
                    sent = trimmed(item["sentences"][mp[j]["si"]], tx)
                    pr = pairs_of(sent, tx, text)
                    for o, n in pr:
                        need(not (o == "" and n == ""), "empty pair")
                also = (lab["his"].get("also") or []) if lab.get("his") else []
                fix("c", j, pr, None, None, cent[j], soft, "his" if lab["verdict_by"] == "his" and not lab.get("approved") else PROVENANCE_APPROVED,
                    accepted=[a for a in also if a])
        # his found errors
        found = ans.get("found") or {}
        for n, f in sorted(found.items(), key=lambda kv: int(kv[0])):
            n = int(n)
            fe = eids_where(doc, lambda t, x, n=n: t in ("found text (f%d)" % n, "found kinds (f%d)" % n, "found also (f%d)" % n)
                            or t.endswith("(sentence %d)" % n) and ("found" in t or "note" in t))
            base = f.get("base")
            his_found = {k: f[k] for k in ("text", "kinds", "also", "skipped") if f.get(k)}
            sent = base if base and text.count(base) == 1 else item["sentences"][n]
            pr = pairs_of(sent, f["text"], text) if f["text"] != sent else []
            if (doc, n) in T['_found_contrast'] or (doc, n) in T['_found_marks']:
                contrasts.append({"his": his_found, "key": n, "pairs": pr, "entries": fe, "why": "marks" if (doc, n) in T["_found_marks"] else "withdrawn",
                                  "si": sentence_of(item, text.index(sent)) if sent in text else n})
            elif (doc, n) in T['_found_soft_only']:
                contrasts.append({"his": his_found, "key": n, "pairs": pr, "entries": fe, "why": "both forms right", "soft": True,
                                  "si": sentence_of(item, text.index(sent)), "accepted": True})
            else:
                fix("f", n, pr, None, None, fe, T['_soft'].get((doc, "f", n)), "his")["his"] = his_found

        # approved missed items
        for k, it in enumerate([x for x in appr if x["kind"] == "missed"]):
            sent = it["sentence"]
            pr = T['_missed'].get(sent)
            me = [e for e, typ, tx in by_doc.get(doc, []) if typ in ("approved missed", "amendment missed") and
                  (json.loads(tx).get("sentence") == sent)]
            if pr is None:
                notes.append((doc, "missed", sent))
                contrasts.append({"key": "m%d" % k, "pairs": [], "entries": me, "why": "no approved wording", "si": 0, "issue": it["issue"]})
                continue
            issue = it["issue"]
            if doc == "l11" and "title says 11" in issue:
                nf = [x for x in appr if x["kind"] == "note_fix"]
                need(nf, "l11: the approved note_fix item is absent")
                issue = nf[0]["why"]
            iss_ids = list(me)
            if doc == "l11":
                iss_ids += eids_where(doc, lambda t, x: t == "amendment note_fix") if "12 metres" in sent else []
            fix("m", k, pr, issue if doc not in T.get('missed_reason_pending', []) and sent not in T.get('missed_bare', []) else None,
                "the approved issue, verbatim" if doc not in T.get('missed_reason_pending', []) and sent not in T.get('missed_bare', []) else None, iss_ids,
                T['_soft'].get((doc, "m", 0)), PROVENANCE_APPROVED,
                accepted=(["Phased Agreements give Offshore Wind projects with a total capacity less than 1,500MW the ability to commission in up to three distinct phases"] if doc == "l03" else []),
                issue=it["issue"])
            if doc == "l20":                                  # B24: the note's minimal fix, as the document's own words
                fixes[-1]["pairs"] = [("can use the tool by itself", "cannot use the tool by itself", sentence_index_of(item, text, "can use the tool by itself"))]
        if doc == "l20":
            sr = [x for x in appr if x["kind"] == "skipped_resolved"]
            need(sr, "l20: the approved skipped_resolved item is absent")
            it = sr[0]
            e = eids_where(doc, lambda t, x: t == "approved skipped_resolved")
            fix("m", 9, [("can use the tool by itself", "cannot use the tool by itself")], None, None, e, None, PROVENANCE_APPROVED, issue=it["issue"])
        # ---- D-1604: the traced reason drafts, applied; the left-out ones stay pending ----------------------------
        for f in fixes:
            u = (R.get("use") or {}).get(f["id"])
            if u is None or f["reason"] is not None:
                continue
            if u.get("model_reason"):
                need(f["kind"] == "c" and mp[f["key"]]["change"]["reason"], "%s: no model reason to keep" % f["id"])
                f["reason"], f["reason_by"] = mp[f["key"]]["change"]["reason"], "the model's own reason, kept (%s)" % R["decision"]
            else:
                f["reason"], f["reason_by"] = u["text"], "traced draft (%s: %s)" % (R["decision"], u.get("trace", "TRACEABLE"))
            R.setdefault("_applied", []).append(f["id"])
        # ---- writer rows ----------------------------------------------------------------------------------------
        def target_for(si, fx=None):
            """(status, target text, edit-only text, fixes in the passage). The passage shown is sentence si with its
            neighbours, so the target takes every known fix in si-1..si+1 (B1)."""
            cover = range(max(0, si - 1), min(len(item["spans"]) - 1, si + 1) + 1)
            here = [f for f in fixes if any(p[2] in cover for p in f["pairs"])]
            if not here:
                return "target", "ANSWER: no change", None, here
            parts, edit_only, pending = [], [], False
            for f in here:
                pr = [(o, n) for o, n, s in f["pairs"] if s in cover]
                cl = change_lines(pr)
                edit_only.append(cl)
                if f["reason"] is None:
                    pending = True
                    parts.append(cl + "\nREASON: <pending his approval>")
                else:
                    parts.append(cl + "\nREASON: " + f["reason"])
            full = "\n".join(parts) + "\nANSWER: edit"
            if pending:
                return "pending_reason", None, "\n".join(edit_only) + "\nANSWER: edit", here
            return "target", full, "\n".join(edit_only) + "\nANSWER: edit", here

        def writer_row(kind, key, si, rejected, entries, his_words, soft=None, extra=None, status_override=None):
            st, target, edit_only, here = target_for(si)
            if status_override:
                st = status_override
                target = target if st != "contrast_only" else target
            passage = passage_of(text, item, si)
            ids = list(entries)
            for f in here:
                ids += f["entries"]
            if not (target or edit_only) and st == "pending_reason":
                pass
            r = {"id": "writer-%s-%s%s" % (doc, kind, key), "role": "writer", "doc": doc, "kind": kind, "status": st,
                 "form": "form 3 (benchmark/baselines/output_quality/prompt.json)", "user": writer_user(passage),
                 "target": target if st == "target" else None, "target_edit_only": edit_only if st == "pending_reason" else None,
                 "rejected": rejected, "accepted": [a for f in here for a in f["accepted"]],
                 "soft": soft or next((f["soft"] for f in here if f["soft"]), None), "his_words": his_words,
                 "provenance": sorted({f["provenance"] for f in here} or {"his"}), "fix_ids": [f["id"] for f in here],
                 "reason_sources": sorted({f["reason_by"] for f in here if f.get("reason_by")}),
                 "side": dtag["side"], "unverified": bool(doc_unsure) and not any(e for e in doc_ids if "resolved" in ent.get(e, ("", ""))[1]),
                 "priority": 0}
            if extra:
                r.update(extra)
            r["entries"] = sorted(set(ids))
            rows["writer"].append(r)
            return r

        def his_of(j):
            c = (ans.get("changes") or {}).get(str(j)) or {}
            return {k: c[k] for k in ("verdict", "reason", "text", "also", "kinds", "his_comment", "skipped") if k in c}

        def model_reply(j):
            m = mp[j]
            return change_lines(m["pairs"]) + "\nREASON: " + m["change"]["reason"] + "\nANSWER: edit" if m["pairs"] else None

        done_si = set()
        for j in range(len(changes)):
            lab = labels.get(j, {})
            r = writer_row("c", j, mp[j]["si"], model_reply(j), cent[j], his_of(j), T['_soft'].get((doc, "c", j)),
                           {"approved_labels": [a.get("why") for a in lab.get("approved", [])],
                            "verdict_final": lab.get("verdict"), "reason_final": lab.get("reason")})
            if lab.get("verdict") == "good" and r["status"] == "target":
                r["rejected"] = None
            use(r["entries"], "writer", r["id"], "target" if r["status"] == "target" else "pending_reason")
            done_si.add(mp[j]["si"])
        for f in fixes:
            for si in sorted({p[2] for p in f["pairs"]}):
                if si in done_si and f["kind"] == "c":
                    continue
                if si in done_si and any(x["id"].startswith("writer-%s-" % doc) and f["id"] in x["fix_ids"] for x in rows["writer"]):
                    continue
                if f["kind"] == "c":
                    continue
                r = writer_row("fix-" + f["kind"], "%s-s%d" % (f["key"], si), si, None, f["entries"], f.get("his") or {}, f["soft"],
                               {"issue": f["issue"]})
                use(r["entries"], "writer", r["id"], "target" if r["status"] == "target" else "pending_reason")
                done_si.add(si)
        for c in contrasts:
            if c["why"] == "no approved wording":          # a flag with no approved correction: no CHANGE line can be written
                excluded.append((c["entries"], "EX-NOWORDS"))
                continue
            si = c["si"]
            rej = (change_lines(c["pairs"]) + "\nREASON: (his wording, not a fix by the approved reading)\nANSWER: edit") if c["pairs"] else None
            r = writer_row("contrast", c["key"], si, rej, c["entries"], dict(c.get("his") or {}, why=c["why"]),
                           "both forms right" if c.get("soft") else None, {"contrast_why": c["why"], "contrast": True})
            use(r["entries"], "writer", r["id"], "contrast")
        # whole-document row: the doc-level entries and every positive fix of the document
        allfix = [f for f in fixes if f["pairs"]]
        if allfix:
            parts, pend = [], False
            for f in allfix:
                cl = change_lines([(o, n) for o, n, s in f["pairs"]])
                parts.append(cl + "\nREASON: " + (f["reason"] if f["reason"] else "<pending his approval>"))
                pend = pend or f["reason"] is None
            tgt = "\n".join(parts) + "\nANSWER: edit"
            edit_only = "\n".join(change_lines([(o, n) for o, n, s in f["pairs"]]) for f in allfix) + "\nANSWER: edit"
        else:
            tgt, edit_only, pend = "ANSWER: no change", None, False
        r = {"id": "writer-%s-whole" % doc, "role": "writer", "doc": doc, "kind": "whole_document",
             "status": "pending_reason" if pend else "target", "form": "form 3 (benchmark/baselines/output_quality/prompt.json)",
             "user": writer_user(text), "target": None if pend else tgt, "target_edit_only": edit_only if pend else None,
             "rejected": None, "accepted": [], "soft": None, "his_words": {"missed": ans.get("missed"), "missed_skipped": ans.get("missed_skipped"),
                                                                      "his_comment": ans.get("his_comment")},
             "provenance": sorted({f["provenance"] for f in allfix} or {"his"}), "fix_ids": [f["id"] for f in allfix], "side": dtag["side"],
             "complete": not bool(doc_unsure) or doc in T.get("complete_docs", []), "priority": 0}
        r["entries"] = sorted(set(doc_ids + [e for f in allfix for e in f["entries"]]))
        rows["writer"].append(r)
        use(r["entries"], "writer", r["id"], "doc-level")
        # ---- the other roles: one row per readable model change ---------------------------------------------------
        jf = jury_form()
        import tier0_meaning as tm
        cfg = tm.config()
        for j, c in enumerate(changes):
            lab = labels.get(j, {})
            v, rs = lab.get("verdict"), lab.get("reason")
            if not readable or v is None or rs is None:
                continue
            si = mp[j]["si"]
            m = mp[j]
            old = " ".join(o for o, n in m["pairs"]) if m["pairs"] else ""
            new = " ".join(n for o, n in m["pairs"]) if m["pairs"] else ""
            ids = list(cent[j])
            his_c = his_of(j)
            passage = passage_of(text, item, si)
            sent_b, sent_a = c["before"], c["after"]
            neg = bool(m["pairs"]) and negation_flag(old, new)
            soft = T['_soft'].get((doc, "c", j))
            # checker: the meaning check, in tools/tier0_meaning.py's own form
            if m["pairs"] and c["placed"]:
                lab_letter = None
                if v in ("good", "better", "either", "no_change") and not neg:
                    lab_letter = "A"
                elif v == "bad" and neg:
                    lab_letter = "B"
                if lab_letter:
                    user = tm.user_of(cfg, passage, {"before_sentence": sent_b, "after_sentence": sent_a, "reason": c["reason"]})
                    rows["checker"].append({"id": "checker-%s-c%d-meaning" % (doc, j), "role": "checker", "doc": doc, "kind": "meaning_check",
                        "form": "tools/tier0_meaning.py (config/tier0_meaning.json checker)", "user": user, "target": lab_letter,
                        "target_answer": cfg["answers"][cfg["letters"].index(lab_letter)], "soft": soft, "side": dtag["side"],
                        "entries": sorted(set(ids)), "his_words": his_c, "priority": 0})
                    use(ids, "checker", rows["checker"][-1]["id"], "meaning label")
            # checker: does the reason belong to its change (a form proposed here, his reason judgment as the label)
            f = jury_form()
            user = "\n\n".join(["You check one proposed change to a document and the reason given for it.",
                                "DOCUMENT\n" + passage, "SENTENCE BEFORE THE CHANGE\n" + sent_b, "SENTENCE AFTER THE CHANGE\n" + sent_a,
                                "THE REASON GIVEN FOR THE CHANGE\n" + c["reason"], CHECKER_REASON_Q])
            rows["checker"].append({"id": "checker-%s-c%d-reason" % (doc, j), "role": "checker", "doc": doc, "kind": "reason_flag",
                "form": "proposed (no checker tool asks it): tier0_meaning's layout, his reason scale", "user": user, "target": rs,
                "soft": soft, "side": dtag["side"], "entries": sorted(set(ids)), "his_words": his_c,
                "his_comment": his_c.get("his_comment"), "approved_why": [a.get("why") for a in lab.get("approved", [])],
                "priority": 0})
            use(ids, "checker", rows["checker"][-1]["id"], "reason flag")
            # judge: his page's scale
            shown = reviewer_block(f, marked(item, si, c), old, new, c["reason"], c["placed"])
            ju = "\n\n".join([f["intro"], shown, JUDGE_SCALE])
            jt = "CHANGE: %s\nREASON: %s" % ("either" if v == "no_change" else v, rs)
            rows["judge"].append({"id": "judge-%s-c%d" % (doc, j), "role": "judge", "doc": doc, "kind": "change_rating",
                "form": "proposed (no tier 0 judge tool): the jury form's layout, his page's scale", "user": ju, "target": jt,
                "label_by": lab.get("verdict_by"), "soft": soft, "side": dtag["side"], "null_edit": v == "no_change",
                "entries": sorted(set(ids)), "his_words": his_c, "his_comment": his_c.get("his_comment"),
                "approved_why": [a.get("why") for a in lab.get("approved", [])], "priority": 0})
            use(ids, "judge", rows["judge"][-1]["id"], "rating")
            # jury: the existing yes/no questions
            qs = {"reasonable": v != "bad", "makes_sense": v in ("good", "either", "no_change"),
                  "reason_belongs": rs != "wrong", "reason_logical": rs != "wrong"}
            for q, yes in qs.items():
                user = "\n\n".join([jf["intro"], shown, jf["questions"][q] + " " + jf["answer"]])
                rows["jury"].append({"id": "jury-%s-c%d-%s" % (doc, j, q), "role": "jury", "doc": doc, "kind": q,
                    "form": "benchmark/baselines/output_quality/jury.json", "user": user, "target": "Yes" if yes else "No",
                    "soft": soft, "side": dtag["side"], "entries": sorted(set(ids)), "his_words": his_c, "priority": 0})
                use(ids, "jury", rows["jury"][-1]["id"], q)
            # jury: which review is better, where the change was not a fix
            if v in ("bad", "either", "better", "no_change"):
                ideal_pairs = [(o, n) for f2 in fixes for o, n, s in f2["pairs"] if s == si]
                if True:
                    a_first = stable_letter("%s-%d" % (doc, j)) == "A"
                    ideal_view = apply_pairs_marked(passage, ideal_pairs) if ideal_pairs else passage + "\n" + jf["unchanged_said"]
                    r1, r2 = (marked(item, si, c), ideal_view) if a_first else (ideal_view, marked(item, si, c))
                    user = "\n\n".join([jf["pair_intro"], "Review A:\n" + r1, "Review B:\n" + r2, jf["pair_question"]])
                    rows["jury"].append({"id": "jury-%s-c%d-pair" % (doc, j), "role": "jury", "doc": doc, "kind": "pair",
                        "form": "benchmark/baselines/output_quality/jury.json (pair_question)", "user": user,
                        "target": "B" if a_first else "A", "soft": soft, "side": dtag["side"], "entries": sorted(set(ids)),
                        "his_words": his_c, "priority": 0, "note": "the other review is the document's own fixes (or nothing changed) at this passage"})
                    use(ids, "jury", rows["jury"][-1]["id"], "pair")
        # jury: was it right to change nothing (a document the model left alone)
        if readable and not changes:
            right = T.get("unchanged_right", {}).get(doc)
            if right is not None:
                user = "\n\n".join([jf["intro"], jf["document"] + ":\n" + text + "\n\n" + jf["said"] + ":\n" + jf["unchanged_said"],
                                    jf["unchanged_question"] + " " + jf["answer"]])
                rows["jury"].append({"id": "jury-%s-unchanged" % doc, "role": "jury", "doc": doc, "kind": "unchanged",
                    "form": "benchmark/baselines/output_quality/jury.json (unchanged_question)", "user": user,
                    "target": "Yes" if right else "No", "soft": None, "side": dtag["side"], "entries": sorted(set(doc_ids)),
                    "unverified": bool(doc_unsure), "priority": 0})
                use(doc_ids, "jury", rows["jury"][-1]["id"], "unchanged")
        # ---- his comments as targets, and the missed-error form (G-20261213-0350 item 1) ---------------------------
        if C:
            ccomm = {j: [e for e in cent[j] if ent[e][1].startswith("change his_comment")] for j in range(len(changes))}
            doc_comm = [e for e in doc_ids if ent[e][1] == "document his_comment"]
            changes_said = []
            for j, c in enumerate(changes):
                pr = mp[j]["pairs"]
                changes_said.append('%s %d: "%s" -> "%s" %s' % (jf["change"], j + 1, " ".join(o for o, n in pr), " ".join(n for o, n in pr),
                                                                 (jf["reason"] + " " + c["reason"]).strip()))
            doc_notes, doc_note_entries = [], []
            for e in doc_comm:
                need(e in C["entries"], "comment %s has no declared form" % e)
                # each entry's own text first; the answer's single his_comment only when the document has one such entry
                own = (ent[e][2] or "").strip()
                doc_notes.append(own or ((ans.get("his_comment") or "").strip() if len(doc_comm) == 1 else ""))
                doc_note_entries.append(e)
            for j, c in enumerate(changes):
                for e in ccomm[j]:
                    need(e in C["entries"], "comment %s has no declared form" % e)
                    cm = C["entries"][e]
                    words = (((ans.get("changes") or {}).get(str(j)) or {}).get("his_comment") or ent[e][2]).strip()
                    lab = labels.get(j, {})
                    v, rs = lab.get("verdict"), lab.get("reason")
                    m = mp[j]
                    old = " ".join(o for o, n in m["pairs"]) if m["pairs"] else ""
                    new = " ".join(n for o, n in m["pairs"]) if m["pairs"] else ""
                    ids = sorted(set(cent[j]))
                    soft = cm.get("soft") or T['_soft'].get((doc, "c", j))
                    base = {"doc": doc, "status": "target", "soft": soft, "side": dtag["side"], "entries": ids, "his_words": his_of(j),
                            "his_comment": words, "comment_entries": [e], "comment_category": cm["category"], "priority": 0}
                    if "judge" in cm["forms"]:
                        shown = reviewer_block(jf, marked(item, m["si"], c), old, new, c["reason"], c["placed"])
                        jv = "unsure" if v is None else ("either" if v == "no_change" else v)
                        r = dict(base, id="judge-%s-c%d-note" % (doc, j), role="judge", kind="comment_note",
                                 form="proposed (G-20261213-0350 item 1): the change_rating form with unsure and a NOTE line, his words verbatim",
                                 user="\n\n".join([jf["intro"], shown, JUDGE_NOTE_SCALE]),
                                 target="CHANGE: %s\nREASON: %s\nNOTE: %s" % (jv, rs or "unsure", words))
                        rows["judge"].append(r)
                        use(ids, "judge", r["id"], "comment_note")
                    if "reason_fit" in cm["forms"]:
                        need(rs in ("wrong", "partly"), "%s: reason_fit needs a reason he judged wrong or partly, got %s" % (e, rs))
                        user = "\n\n".join(["You check one proposed change to a document and the reason given for it.",
                                            "DOCUMENT\n" + passage_of(text, item, m["si"]), "SENTENCE BEFORE THE CHANGE\n" + c["before"],
                                            "SENTENCE AFTER THE CHANGE\n" + c["after"], "THE REASON GIVEN FOR THE CHANGE\n" + c["reason"], CHECKER_FIT_Q])
                        r = dict(base, id="checker-%s-c%d-reason_fit" % (doc, j), role="checker", kind="reason_fit",
                                 form="proposed (G-20261213-0350 item 1): reason-fit verdict and a NOTE line, his words verbatim", user=user,
                                 target="FIT: %s\nNOTE: %s" % ("no" if rs == "wrong" else "partly", words))
                        rows["checker"].append(r)
                        use(ids, "checker", r["id"], "reason_fit")
                    if "missed_error" in cm["forms"]:
                        doc_notes.append(words)
                        doc_note_entries.append(e)
            located = [f for f in fixes if f["kind"] in ("m", "f") and f["pairs"]]
            label = "yes" if located or ans.get("missed") == "yes" else ("no" if ans.get("missed") == "no" else "unsure")
            need(not (doc_notes and label == "no"), "%s: his missed answer is no but a comment names a miss" % doc)
            if doc_notes or label != "unsure":
                seen = [x for x in doc_note_entries]
                if readable:
                    user = "\n\n".join(["You check the review of a document.", "DOCUMENT:\n" + text,
                                        "THE CHANGES THE REVIEW MADE:\n" + ("\n".join(changes_said) if changes_said else jf["unchanged_said"]), MISSED_DOC_Q])
                else:                                          # the review's changes could not be read: the document alone is asked
                    user = "\n\n".join(["You check a document.", "DOCUMENT:\n" + text, MISSED_DOC_ONLY_Q])
                r = {"id": "checker-%s-missed_error" % doc, "role": "checker", "doc": doc, "kind": "missed_error", "status": "target",
                     "form": "proposed (G-20261213-0350 item 1): MISSED yes|no|unsure with his NOTE lines verbatim", "user": user,
                     "target": "MISSED: %s" % label + "".join("\nNOTE: " + w for w in doc_notes), "soft": "he was unsure" if label == "unsure" or doc_unsure else None,
                     "side": dtag["side"], "entries": sorted(set(doc_ids + seen)), "his_words": {"missed": ans.get("missed"), "missed_skipped": ans.get("missed_skipped")},
                     "comment_entries": seen, "comment_category": "missed", "priority": 0}
                rows["checker"].append(r)
                use(r["entries"], "checker", r["id"], "missed_error")
            done_m = set()
            for f in located:
                for si in sorted({p[2] for p in f["pairs"]}):
                    if si in done_m:
                        continue
                    done_m.add(si)
                    cover = range(max(0, si - 1), min(len(item["spans"]) - 1, si + 1) + 1)
                    here = [x for x in located if any(p[2] in cover for p in x["pairs"])]
                    said = [changes_said[j] for j in range(len(changes)) if mp[j]["si"] in cover]
                    if readable:
                        user = "\n\n".join(["You check the review of a document.", "PASSAGE:\n" + passage_of(text, item, si),
                                            "THE CHANGES THE REVIEW MADE HERE:\n" + ("\n".join(said) if said else jf["unchanged_said"]), MISSED_PASSAGE_Q])
                    else:
                        user = "\n\n".join(["You check a document.", "PASSAGE:\n" + passage_of(text, item, si), MISSED_PASSAGE_ONLY_Q])
                    words = "\n".join('WORDS: "%s" -> "%s"' % (o, n) for x in here for o, n, s2 in x["pairs"] if s2 in cover)
                    r = {"id": "checker-%s-fix-%s%s-s%d-missed" % (doc, f["kind"], f["key"], si), "role": "checker", "doc": doc,
                         "kind": "missed_error_passage", "status": "target",
                         "form": "proposed (G-20261213-0350 item 1): MISSED yes with WORDS lines", "user": user, "target": "MISSED: yes\n" + words,
                         "soft": next((x["soft"] for x in here if x["soft"]), None), "side": dtag["side"],
                         "entries": sorted({e for x in here for e in x["entries"]}), "his_words": f.get("his") or {},
                         "provenance": sorted({x["provenance"] for x in here}), "fix_ids": [x["id"] for x in here], "priority": 0}
                    rows["checker"].append(r)
                    use(r["entries"], "checker", r["id"], "missed_error")
        for f in fixes:
            drafts.append(f) if f["reason"] is None else None
    if C:
        got = {}
        for rs_ in rows.values():
            for r in rs_:
                for e in r.get("comment_entries", []):
                    got.setdefault(e, set()).add(r["kind"])
        want = {"judge": "comment_note", "reason_fit": "reason_fit", "missed_error": "missed_error"}
        for eid, doc_, typ, tx in inventory:
            if "his_comment" in typ:
                need(eid in C["entries"], "comment %s has no declared form" % eid)
                for f_ in C["entries"][eid]["forms"]:
                    need(want[f_] in got.get(eid, set()), "comment %s (%s): no %s row was built" % (eid, doc_, f_))
    return rows, used, drafts, excluded


def apply_pairs_marked(passage, pairs):
    for o, n in pairs:
        passage = passage.replace(o, "[-%s-]{+%s+}" % (o, n), 1)
    return passage


# ---- the held-out scan ----------------------------------------------------------------------------------------------

def words_runs(text):
    ws = re.findall(r"\w+", text.casefold())
    return {tuple(ws[i:i + RUN]) for i in range(len(ws) - RUN + 1)}


def scan(rows, held_texts):
    """Counts only. A row of u or h by id, or sharing twelve words in a row with a document of the second or third held-out
    batch, is a hit. t01 to t20 are not scanned out: D-1586 lets them into training (their rows are tagged)."""
    runs = set().union(*(words_runs(t) for t in held_texts)) if held_texts else set()
    bad_ids, bad_text, t_rows = [], [], 0
    for role, rs in rows.items():
        for r in rs:
            if any(p.fullmatch(r["doc"]) for p in HELD_IDS) or HELD_TOKEN.search(json.dumps(r, ensure_ascii=False)):
                bad_ids.append(r["id"])
            blob = " ".join(str(r.get(k) or "") for k in ("user", "target", "rejected", "target_edit_only"))
            if words_runs(blob) & runs:
                bad_text.append(r["id"])
            t_rows += r["doc"].startswith("t")
    return {"rows": sum(len(v) for v in rows.values()), "held_out_ids_u_h": bad_ids, "twelve_word_runs_with_u_h_texts": bad_text,
            "t_rows_relaxed_D1586": t_rows}


# ---- the files ------------------------------------------------------------------------------------------------------

def kind_of(typ):
    return re.sub(r"\s*\((?:c|f|sentence )?\s*\d+\)", "", typ)


def write_all(out, rows, used, drafts, excluded, inventory, draft_text, scan_value):
    out.mkdir(parents=True, exist_ok=True)
    safety = T.get("safety_first", [])
    for role, rs in rows.items():
        for r in rs:
            r["priority"] = 0
            for i, key in enumerate(safety):
                if r["id"].startswith(role + "-" + key):
                    r["priority"] = 100 - i
        rs.sort(key=lambda r: (-r["priority"], r["id"]))
        (out / (role + ".jsonl")).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs), encoding="utf-8")
        scan_value.setdefault("rows_files_sha256", {})[role + ".jsonl"] = sha((out / (role + ".jsonl")).read_text(encoding="utf-8"))
    ex = {}
    for eids, rule in excluded:
        for e in eids:
            ex[e] = rule
    rules = {"EX-NOWORDS": "no approved wording: an approved flag with no corrected text cannot be a CHANGE line (D-1488: unreviewed Claude text is never a target)"}
    # ENTRY_MAP
    lines = ["# Entry map (private)", "", "Entry id -> role -> example ids. A and B ids are the inventory's (SECKIN_LABELS_INVENTORY_DETAIL_20261213.md): "
             "A is an entry he wrote, B a Claude review point he approved. `how`: target, pending_reason (target waits for his approved reason), "
             "contrast (the rejected side), doc-level (a document's own flags carried on its whole-document row), reason flag, rating, meaning label, "
             "pair, unchanged, or a jury question.", "", "| entry | doc | type | roles and examples |", "|---|---|---|---|"]
    for eid, doc, typ, text in inventory:
        got = used.get(eid, {})
        cell = "; ".join("%s: %s" % (role, ", ".join("%s [%s]" % (x, h) for x, h in sorted(set(v)))) for role, v in sorted(got.items()))
        lines.append("| %s | %s | %s | %s |" % (eid, doc, typ, cell or "EXCLUDED: %s" % ex.get(eid, "UNUSED")))
    if C:
        status = {r["id"]: r.get("status", "target") for rs in rows.values() for r in rs}
        names = {"comment_note": "judge comment_note", "reason_fit": "checker reason_fit", "missed_error": "checker missed_error"}
        cl = ["", "## His comments as targets (G-20261213-0350 item 1)", "",
              "Each of his 34 comments with his words verbatim, its category and every row that carries it as the target. "
              "Writer: the change's own writer row (target when its reason is known, else pending_reason). "
              "Categories: RF reason does not fit, ED his view of the edit, M he saw an error the review missed, DOC a document-level remark.", "",
              "| entry | doc | his words (verbatim) | category | form and target rows | writer row of the change |", "|---|---|---|---|---|---|"]
        counts = {}
        for eid, doc, typ, text in inventory:
            if "his_comment" not in typ:
                continue
            tg = [(r["id"], r["kind"]) for rs in rows.values() for r in rs if eid in r.get("comment_entries", [])]
            for _i, k in tg:
                counts[k] = counts.get(k, 0) + 1
            w = used.get(eid, {}).get("writer", [])
            wr = ["%s [%s]" % (x, status.get(x, "?")) for x, h in sorted(set(w)) if re.match(r"writer-%s-c\d+$" % doc, x)]
            cl.append("| %s | %s | %s | %s | %s | %s |" % (eid, doc, text.strip(), C["entries"][eid]["category"],
                                                           "; ".join("%s: %s" % (names.get(k, k), i) for i, k in tg) or "NONE", ", ".join(wr) or "-"))
        cl += ["", "Rows by form: " + ", ".join("%s %d" % kv for kv in sorted(counts.items())) + ". (missed_error rows are shared: one per document, carrying every comment of that document that names a miss.)"]
        lines += cl
    (out / "ENTRY_MAP.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # COVERAGE
    per = {}
    for eid, doc, typ, text in inventory:
        k = ("his" if eid.startswith("A") else "approved", kind_of(typ))
        d = per.setdefault(k, {"n": 0, "used": 0, "roles": set(), "unused": []})
        d["n"] += 1
        got = used.get(eid, {})
        if got:
            d["used"] += 1
            d["roles"] |= set(got)
        else:
            d["unused"].append((eid, ex.get(eid, "UNUSED")))
    tot = {"his": [0, 0], "approved": [0, 0]}
    by_role = {r: 0 for r in rows}
    for eid, doc, typ, text in inventory:
        g = used.get(eid, {})
        side = "his" if eid.startswith("A") else "approved"
        tot[side][0] += 1
        tot[side][1] += bool(g)
        for r in g:
            by_role[r] += 1
    cov = ["# Coverage (private)", "", "Entries used at least once: his %d of %d, approved Claude points %d of %d. Entries per role (an entry can be in several): %s."
           % (tot["his"][1], tot["his"][0], tot["approved"][1], tot["approved"][0], ", ".join("%s %d" % kv for kv in sorted(by_role.items()))),
           "", "Used means: the entry's id is on at least one example row (`entries` field); his found-level kinds, also and skipped fields are on the found rows' `his_words`, and a jury row carries the same `his_words` as its change's other rows. Verdicts, his wordings and his found errors define targets, "
           "labels or contrast sides; reason judgments become the reason label of the checker, judge and jury rows and the reason-pending status of a writer "
           "row; his comments are targets (judge comment_note, checker reason_fit and missed_error rows, ENTRY_MAP.md's comment section) and also travel verbatim on the rows they concern (`his_words`, `his_comment`); skip reasons and skip texts set `soft`/`unverified`; 'missed' yes/no and the skip flags set the "
           "`complete`/`unverified` marks and the jury's unchanged question.", "",
           "| source | field | written | used | roles | unused (rule) |", "|---|---|---|---|---|---|"]
    for (side, typ), d in sorted(per.items()):
        cov.append("| %s | %s | %d | %d | %s | %s |" % (side, typ, d["n"], d["used"], ", ".join(sorted(d["roles"])),
                                                         "; ".join("%s (%s)" % u for u in d["unused"]) or "-"))
    cov += ["", "## Exclusions and the rule for each", ""]
    for e, rule in sorted(ex.items()):
        cov.append("- %s: %s" % (e, rules.get(rule, rule)))
    cov += ["", "## Used only as the rejected side or a negative (never a target)", "",
            "- His withdrawn found fixes (t01 f7, t03 f7, t06 f5, t18 f1, f2, f5, f7): withdrawn by an approved item; the passage is `no change` or the surviving fix, his wording is `rejected`. t18 f7 ('obligates') is an agreement error and is never a target.",
            "- l01 f2 to f5 (his bullet marks): the approved reading (B10) calls them style, not errors; marks lost in extraction are not a writer fault, so the target is the passage as it stands and his marked lines are `rejected`.",
            "- t12 change 1 `text` (A080): it is the model's own merged GetLicensed, copied across; never a target (the target keeps `Get Licensed`).",
            "- t14 f2 and t15 f9: both forms are right (approved notes); `no change` with his fix kept as `rejected`, soft.",
            "- The contractions point under P13 (l14, l19): his belief that official documents write contractions out is not a rule; the targets keep the document's own forms.",
            "", "## Writer rows waiting for his approved reason", "",
            "%d writer rows have status `pending_reason` and no target: see REASON_PENDING_DRAFTS.md (%d drafts, one per fix)."
            % (sum(r["status"] == "pending_reason" for r in rows["writer"]), len(drafts))]
    (out / "COVERAGE.md").write_text("\n".join(cov) + "\n", encoding="utf-8")
    # REASON_PENDING_DRAFTS
    dr = ["# Reason drafts for his approval (private)", "", "Claude drafts: NOT targets until he approves each one. One per fix whose reason is not his and not approved. "
          "The writer row stays `pending_reason` (target_edit_only holds the CHANGE lines) until then.", ""]
    for f in sorted(drafts, key=lambda f: f["id"]):
        ws = [r for r in rows["writer"] if f["id"] in r["fix_ids"] and r["kind"] != "whole_document"]
        w = ws[0] if ws else None
        dr.append("## %s" % f["id"])
        dr.append("- edit: " + "; ".join('"%s" -> "%s"' % (o, n) for o, n, s in f["pairs"]))
        if w and w.get("rejected"):
            rej = [x for x in w["rejected"].split("\n") if x.startswith("REASON:")]
            dr.append("- the model's reason: " + (rej[0][8:] if rej else "(none)"))
        if w:
            hw = {k: v for k, v in (w["his_words"] or {}).items() if v}
            dr.append("- his words (verbatim): " + json.dumps(hw, ensure_ascii=False))
        if f.get("issue"):
            dr.append("- the approved issue (verbatim): " + f["issue"])
        dr.append("- DRAFT reason: " + draft_text.get(f["id"], "**MISSING**"))
        if f["id"] in (R.get("left_out") or {}):
            dr.append("- LEFT OUT (%s): %s" % (R["decision"], R["left_out"][f["id"]]))
        dr.append("")
    (out / "REASON_PENDING_DRAFTS.md").write_text("\n".join(dr), encoding="utf-8")
    (out / "SCAN.json").write_text(json.dumps(scan_value, indent=1), encoding="utf-8")


def is_under_repo_output(path):
    """True when the resolved path is inside this repository's output/tier0_operator, or the main checkout's (a worktree
    builds into the main checkout's private output folder: SHIMMER_MAIN_CHECKOUT, else the parent of git's common directory)."""
    import os
    roots = [ROOT]
    env = os.environ.get("SHIMMER_MAIN_CHECKOUT")
    if env:
        roots.append(Path(env))
    g = ROOT / ".git"
    if g.is_file():                                       # a worktree: .git holds "gitdir: <main>/.git/worktrees/<name>"
        m = re.match(r"gitdir:\s*(.*)", g.read_text(encoding="utf-8").strip())
        if m:
            roots.append(Path(m.group(1)).resolve().parents[1].parent)
    p = path.resolve()
    for r in roots:
        base = (r.resolve() / "output" / "tier0_operator")
        if p == base or base in p.parents:
            return True
    return False


def read_held(folder):
    """([held-out texts], {file: count}). A missing or short file refuses: the scan must not weaken by its own absence."""
    held, read = [], {}
    for name, want in HELD_FILES.items():
        f = folder / name
        need(f.is_file(), "the held-out file %s is missing in %s: the twelve-word scan cannot run" % (name, folder))
        texts = [d["text"] for d in json.loads(f.read_text(encoding="utf-8"))["documents"]]
        need(len(texts) == want, "%s holds %d texts, expected %d" % (name, len(texts), want))
        held += texts
        read[name] = len(texts)
    return held, read


def project_scan(rows):
    """The project's own held-out refusal (tools/output_quality_train.no_held_out) run per role on the l rows (must pass) and
    the t rows (refused as designed: D-1586 lets them in, tagged). Counts and refusal messages only."""
    import output_quality_train as oqt
    out = {}
    for role, rs in rows.items():
        for side in ("l", "t"):
            sel = [{"id": r["doc"], "user": r["user"], "target": r["target"] or r["target_edit_only"] or ""} for r in rs if r["doc"].startswith(side)]
            try:
                oqt.no_held_out(sel)
                out["%s_%s" % (role, side)] = "passed (%d rows)" % len(sel)
            except (Exception, SystemExit) as e:            # noqa: BLE001  (train_ask.need stops with SystemExit)
                out["%s_%s" % (role, side)] = ("refused as designed (t ids are held-out there; D-1586 relaxes): %s" % str(e)[:80]) if side == "t" else "REFUSED: %s" % str(e)[:80]
    need(not any(v.startswith("REFUSED") for v in out.values()), "the project's held-out refusal stopped an l row: %s" % json.dumps(out)[:300])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--page", type=Path, required=True)
    b.add_argument("--documents", type=Path, default=ROOT / "benchmark" / "baselines" / "output_quality" / "documents.json")
    b.add_argument("--answers", type=Path, required=True)
    b.add_argument("--layer", type=Path, action="append", required=True)
    b.add_argument("--inventory", type=Path, required=True)
    b.add_argument("--tables", type=Path, required=True)
    b.add_argument("--drafts", type=Path, required=True)
    b.add_argument("--comments", type=Path, default=None, help="comment_forms.json: the form of each of his comments (G-20261213-0350 item 1)")
    b.add_argument("--reasons", type=Path, default=None, help="reasons_r4.json: the traced reason drafts to apply (D-1604)")
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--expect-entries", type=int, default=319, help="inventory size (241 his, 78 approved)")
    sub.add_parser("selfcheck")
    a = ap.parse_args(argv)
    if a.cmd == "selfcheck":
        return selfcheck()
    need(is_under_repo_output(a.out), "--out must lie under the repository's own output/tier0_operator/ (got %s)" % a.out)
    negation_flag("a", "b")                              # an absent output_quality module stops here, before any work
    load_tables(a.tables)
    C.clear()
    R.clear()
    if a.comments:
        load_comments(a.comments)
    if a.reasons:
        load_reasons(a.reasons)
    page = read_page(a.page.read_text(encoding="utf-8"))
    docs = {d["id"]: d for d in json.loads(a.documents.read_text(encoding="utf-8"))["documents"]}
    answers = json.loads(a.answers.read_text(encoding="utf-8"))
    layers = [json.loads(x.read_text(encoding="utf-8")) for x in a.layer]
    inv = read_inventory(a.inventory.read_text(encoding="utf-8"))
    need(len(inv) == a.expect_entries, "the inventory holds %d entries, not %d (the markdown table may have changed: check its rows)" % (len(inv), a.expect_entries))
    rows, used, drafts, excluded = build_all(page, docs, answers, layers, inv)
    held, held_read = read_held(a.documents.parent)
    sc = scan(rows, held)
    sc["held_texts_read"] = held_read
    sc["private_inputs_sha256"] = {n: sha(f.read_text(encoding="utf-8")) for n, f in (("comments", a.comments), ("reasons", a.reasons)) if f}
    if R:
        sc["reasons_applied"] = sorted(R.get("_applied", []))
    sc["input_sha256"] = {"page": sha(a.page.read_text(encoding="utf-8")), "documents": sha(a.documents.read_text(encoding="utf-8")),
                          "answers": sha(a.answers.read_text(encoding="utf-8")),
                          **{n: sha((a.documents.parent / n).read_text(encoding="utf-8")) for n in HELD_FILES}}
    import tier0_meaning as tm
    train_ids = sorted({r["doc"] for rs in rows.values() for r in rs if r["doc"].startswith("l")})
    tm.refuse_held_out(train_ids)                       # the project's own refusal on the training-side ids: must pass
    sc["tier0_meaning.refuse_held_out_on_l_ids"] = "passed (%d ids)" % len(train_ids)
    try:
        tm.refuse_held_out(["t01"])
        sc["refusal_on_t01"] = "NOT refused"
    except Exception as e:                              # noqa: BLE001
        sc["refusal_on_t01"] = "refused as designed (%s); t01-t20 are let in by D-1586 and tagged" % str(e)[:60]
    sc["output_quality_train.no_held_out"] = project_scan(rows)
    sc["unused_entries"] = sorted(e for e, *_ in inv if e not in used and e not in {x for ids, _r in excluded for x in ids})
    need(not sc["held_out_ids_u_h"] and not sc["twelve_word_runs_with_u_h_texts"], "held-out text or id in the rows: %s" % json.dumps(sc)[:300])
    need(not sc["unused_entries"], "entries neither used nor excluded: %s" % sc["unused_entries"])
    dtext = json.loads(a.drafts.read_text(encoding="utf-8"))
    missing = [f["id"] for f in drafts if f["id"] not in dtext]
    need(not missing, "no draft reason for %s" % missing)
    write_all(a.out, rows, used, drafts, excluded, inv, dtext, sc)
    print(json.dumps({"rows": {k: len(v) for k, v in rows.items()}, "pending_reason_writer": sum(r["status"] == "pending_reason" for r in rows["writer"]),
                      "drafts": len(drafts), "scan": sc}, indent=1))
    return 0


# ---- the fixture check ----------------------------------------------------------------------------------------------

def selfcheck():
    """Executed on a made-up document, answers and layer: no private file is read."""
    text = "The shop opens on monday at nine. We sell tea and cake.\n\nThe tea cost 4 pounds and 5 pounds, so in all 10 pounds."
    sents = ["The shop opens on monday at nine.", "We sell tea and cake.", "The tea cost 4 pounds and 5 pounds, so in all 10 pounds."]
    spans, pos = [], 0
    for s_ in sents:
        i = text.index(s_, pos)
        spans.append([i, i + len(s_)])
        pos = i + len(s_)

    def chg(old, new, reason, si):
        b, a = sents[si], sents[si].replace(old, new)
        return {"segs": [["keep", b.split(old)[0]], ["del", old], ["ins", new], ["keep", b.split(old)[1]]], "before": b, "after": a,
                "span": spans[si], "at": spans[si], "new": a, "reason": reason, "placed": True, "unsaid": False}

    item = {"id": "l99", "side": "training", "unreadable": False, "unchanged": False, "notes": [], "sentences": sents, "spans": spans,
            "segments": [["keep", text]], "changes": [chg("monday", "Monday", "The name of a day takes a capital.", 0),
                                                      chg("tea and cake", "tea or cake", "The word and should be or.", 1)]}
    page = {"l99": item}
    docs = {"l99": {"id": "l99", "text": text}}
    answers = {"test_only": {}, "training_only": {"l99": {"changes": {"0": {"verdict": "good", "reason": "right"},
                                                                       "1": {"verdict": "bad", "reason": "wrong", "his_comment": "Gerekce tutmuyor."}},
                                                         "found": {}, "missed": "yes", "his_comment": "Baska hata var."}}}
    layers = [{"batch": 1, "approved": [{"id": "l99", "kind": "missed", "kinds": ["consistency"], "issue": "4 + 5 = 9, not 10, in the last sentence",
                                         "sentence": sents[2]}]}]
    inv = [("A001", "l99", "change verdict (c0)", "good"), ("A002", "l99", "change reason judgment (c0)", "right"),
           ("A003", "l99", "change verdict (c1)", "bad"), ("A004", "l99", "change reason judgment (c1)", "wrong"),
           ("A005", "l99", "change his_comment (c1)", "Gerekce tutmuyor."), ("A006", "l99", "missed yes/no", "yes"),
           ("A007", "l99", "document his_comment", "Baska hata var."),
           ("B01", "l99", "approved missed", json.dumps({"sentence": sents[2], "issue": layers[0]["approved"][0]["issue"], "kind": "missed"}))]
    load_tables({"missed_pairs": {sents[2]: [["so in all 10 pounds", "so in all 9 pounds"]]}, "unchanged_right": {}, "complete_docs": [],
                 "safety_first": []})
    load_comments({"decision": "fixture", "entries": {"A005": {"category": "RF", "forms": ["judge", "reason_fit"], "soft": None},
                                                       "A007": {"category": "DOC", "forms": ["missed_error"], "soft": None}}})
    R.clear()
    rows, used, drafts, excluded = build_all(page, docs, answers, layers, inv)
    w = {r["id"]: r for r in rows["writer"]}
    need(w["writer-l99-c0"]["target"].startswith('CHANGE: "on monday at"') or "Monday" in w["writer-l99-c0"]["target"], "the good change is the target")
    need("REASON: The name of a day takes a capital." in w["writer-l99-c0"]["target"], "the reason he rated right is the target's reason")
    need("tea or cake" not in w["writer-l99-c1"]["target"] and "tea and cake" not in w["writer-l99-c1"]["target"] and "tea or cake" in w["writer-l99-c1"]["rejected"], "a bad change is the rejected side")
    need(any(r["kind"] == "fix-m" and "9 pounds" in r["target"] and "4 + 5 = 9" in r["target"] for r in rows["writer"]), "the approved miss is a target with its issue")
    need({r["target"] for r in rows["jury"] if r["id"].endswith("c1-reasonable")} == {"No"}, "jury: a bad change is not sensible")
    need({r["target"] for r in rows["jury"] if r["id"].endswith("c1-reason_belongs")} == {"No"}, "jury: a wrong reason does not belong")
    need(all(e in used for e, *_ in inv), "every entry used")
    clean = scan(rows, ["Completely different words that share nothing with the made-up shop text at all, so no run of twelve is common."])
    need(not clean["twelve_word_runs_with_u_h_texts"] and not clean["held_out_ids_u_h"], "a clean fixture passes the scan")
    leak = scan(rows, [text])
    need(leak["twelve_word_runs_with_u_h_texts"], "the scan refuses twelve words in a row of a held-out text")
    bad = {"writer": [{"id": "x", "doc": "u07", "user": "", "target": ""}]}
    need(scan(bad, [])["held_out_ids_u_h"] == ["x"], "the scan refuses a u id")
    tok = scan({"writer": [{"id": "y", "doc": "l99", "user": "see u07.", "target": "", "entries": []}]}, [])["held_out_ids_u_h"]
    need(tok == ["y"], "the scan refuses a held-out id inside a row's text (F3)")
    need(scan({"writer": [{"id": "z", "doc": "l99", "user": "the hue07x and uu07", "target": ""}]}, [])["held_out_ids_u_h"] == [], "a token-bounded scan has no false hit")
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        stops = False
        try:
            read_held(Path(tmp))
        except Refused as e:
            stops = "missing" in str(e)
        need(stops, "a missing documents_2.json or documents_3.json refuses (F5)")
        (Path(tmp) / "documents_2.json").write_text(json.dumps({"documents": [{"text": "a"}] * 55}), encoding="utf-8")
        (Path(tmp) / "documents_3.json").write_text(json.dumps({"documents": [{"text": "b"}] * 109}), encoding="utf-8")
        try:
            read_held(Path(tmp))
            need(False, "a short held-out file refuses")
        except Refused as e:
            need("109" in str(e), "a short held-out file refuses with its count")
        (Path(tmp) / "documents_3.json").write_text(json.dumps({"documents": [{"text": "b"}] * 110}), encoding="utf-8")
        need(read_held(Path(tmp))[1] == {"documents_2.json": 55, "documents_3.json": 110}, "the held-out counts are read per file")
    jn = {r["id"]: r for r in rows["judge"]}["judge-l99-c1-note"]
    need(jn["target"] == "CHANGE: bad\nREASON: wrong\nNOTE: Gerekce tutmuyor." and "NOTE:" in jn["user"], "the judge comment form carries his words verbatim")
    rf = {r["id"]: r for r in rows["checker"]}["checker-l99-c1-reason_fit"]
    need(rf["target"] == "FIT: no\nNOTE: Gerekce tutmuyor.", "the checker reason-fit form: wrong reason is FIT: no, his words verbatim")
    me = {r["id"]: r for r in rows["checker"]}
    need(me["checker-l99-missed_error"]["target"] == "MISSED: yes\nNOTE: Baska hata var.", "the missed-error form: located miss is yes, with his note")
    need('WORDS: "so in all 10 pounds" -> "so in all 9 pounds"' in me["checker-l99-fix-m0-s2-missed"]["target"], "the passage missed-error row carries the repair words")
    need(all(r["status"] == "target" for r in rows["judge"] + rows["checker"] if r["kind"] in ("comment_note", "reason_fit", "missed_error")), "comment rows are targets")
    refused = False
    load_comments({"decision": "fixture", "entries": {"A005": {"category": "RF", "forms": ["judge"], "soft": None}}})
    try:
        build_all(page, docs, answers, layers, inv)
    except Refused as e:
        refused = "A007" in str(e)
    need(refused, "a comment with no declared form refuses (nothing dropped)")
    load_comments({"decision": "fixture", "entries": {"A005": {"category": "RF", "forms": ["judge", "reason_fit"], "soft": None},
                                                       "A007": {"category": "DOC", "forms": ["missed_error"], "soft": None}}})
    load_tables({"missed_pairs": {sents[2]: [["so in all 10 pounds", "so in all 9 pounds"]]}, "missed_reason_pending": ["l99"], "unchanged_right": {},
                 "complete_docs": [], "safety_first": []})
    pend = {r["id"]: r for r in build_all(page, docs, answers, layers, inv)[0]["writer"]}["writer-l99-fix-m0-s2"]
    need(pend["status"] == "pending_reason" and pend["target"] is None, "a fix with no approved reason waits")
    load_reasons({"decision": "D-1604", "use": {"l99-m0": {"text": "The sum is 9, not 10."}}, "left_out": {}})
    ok = {r["id"]: r for r in build_all(page, docs, answers, layers, inv)[0]["writer"]}["writer-l99-fix-m0-s2"]
    need(ok["status"] == "target" and "REASON: The sum is 9, not 10." in ok["target"] and ok["reason_sources"], "a traced draft becomes the target (D-1604)")
    C.clear()
    R.clear()
    wn = {r["id"]: r for r in rows["writer"]}
    need(wn["writer-l99-fix-m0-s2"]["target"] and "9 pounds" in wn["writer-l99-fix-m0-s2"]["target"], "the missed fix row has its fix")
    nb = [r for r in rows["writer"] if r["kind"] == "c" and r["doc"] == "l99" and r["id"].endswith("-c1")][0]
    need("9 pounds" in (nb["target"] or "") and "ANSWER: edit" in nb["target"], "a fix in the neighbouring sentence is in the target (B1)")
    need(is_under_repo_output(ROOT / "output" / "tier0_operator" / "x") and not is_under_repo_output(Path(tempfile.gettempdir()) / "output" / "tier0_operator" / "x"), "the --out guard is the repository's own folder (N1)")
    fr = [r for r in rows["jury"] if r["id"].endswith("c1-reasonable")][0]
    need(fr["his_words"].get("his_comment") == "Gerekce tutmuyor.", "a jury row carries his comment (F6)")
    unapproved = False
    try:
        final_labels({}, [{"kind": "verdict", "change": 0, "id": "x"}])
    except Refused:
        unapproved = True
    need(unapproved, "an approved-layer verdict item with no approval refuses (F7)")
    print("selfcheck: ok (%d writer, %d checker, %d judge, %d jury rows on the fixture)"
          % tuple(len(rows[k]) for k in ("writer", "checker", "judge", "jury")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
