#!/usr/bin/env python3
"""The meaning check of every change the Tier 0 writer proposes (D-1537). One narrow question per change, a fixed answer set,
the answer decided from the checker's probabilities over that set against a threshold in config (CHOICE-A style). A change
answered with anything but ok is rejected. No step here starts a pod or calls a model.

    py -3.12 -X utf8 tools/tier0_meaning.py prompts --replies R.jsonl --documents D.json --out PROMPTS.json
    py -3.12 -X utf8 tools/tier0_meaning.py filter  --replies R.jsonl --documents D.json --verdicts replies.jsonl
                                                    --out FILTERED.jsonl --rejections REJECTIONS.json

prompts  one prompt per placed change of every readable reply: the document, the sentence before and after the change, and the
         change's own reason. The prompts go to the checker job (tools/runpod_jobs/rp_meaning.py, pod_meaning.py on the pod).
         The checker never sees the rules (tools/tier0_guidelines.refuse_rules).
filter   the writer's replies minus every change the checker did not call ok, as a second replies file in the same form, and a
         record of every rejection (reply, change, old and new words, the probabilities, why). A change with no verdict is
         rejected. A reply the reader cannot read passes through unchanged and is listed apart.

Everything that names a word, a label or a threshold is config/tier0_meaning.json's.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE)]
CONFIG = ROOT / "config" / "tier0_meaning.json"
PROMPTS_SCHEMA = "tier0-meaning-prompts-v1"
REJECTIONS_SCHEMA = "tier0-meaning-rejections-v1"
NONE = "none"
SENTENCE_END = ".!?\n"


class Refused(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Refused(why)


def config(path=None):
    return json.loads(Path(path or CONFIG).read_text(encoding="utf-8"))["checker"]


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def config_sha(path=None):
    """The SHA-256 of the config file's bytes: what a rejection record names as the rule it was made under."""
    return hashlib.sha256(Path(path or CONFIG).read_bytes()).hexdigest()


# ---- held-out documents are never asked about --------------------------------------------------------------------

def held_out_ids(cfg=None):
    """The ids of the second held-out batch (the files the config names), read at call time; none when a file is absent."""
    cfg = cfg or config()
    ids = set()
    for name in cfg["held_out"]["files"]:
        path = ROOT / name
        if path.is_file():
            value = json.loads(path.read_text(encoding="utf-8"))
            ids |= {d["id"] for d in (value["documents"] if isinstance(value, dict) else value)}
    return ids


def look_allowed(decision):
    """Whether a pre-registered look may read the held-out items: the decision is in allowed_looks of
    config/locked_test_items.json and holds its own entry line in docs/loop/DECISIONS.md (the rule of rp_launch)."""
    if not isinstance(decision, str) or not re.fullmatch(r"D-[0-9]+", decision):
        return False
    try:
        allowed = json.loads((ROOT / "config" / "locked_test_items.json").read_text(encoding="utf-8"))["allowed_looks"]
        entry = r"(?m)^(?:## |- \d{4}-\d{2}-\d{2} \d{2}:\d{2} \+03:?00 )%s(?![0-9A-Za-z-])" % re.escape(decision)
        return decision in allowed and re.search(entry, (ROOT / "docs" / "loop" / "DECISIONS.md").read_text(encoding="utf-8")) is not None
    except (OSError, ValueError, KeyError, TypeError):
        return False


def refuse_held_out(ids=(), paths=(), cfg=None, reads_locked=None):
    """Refused when any id is a held-out one (t01 to t20, u01 to u55, h001 to h110, a document of documents_2.json or
    documents_3.json: an id is read before any @ or # suffix) or any path is one of the held-out files. Nothing is asked,
    filtered or scored of them, unless the caller names an allowed look (reads_locked, e.g. D-1575: look_allowed), else refused."""
    if reads_locked is not None:
        need(look_allowed(reads_locked), "refused: %s is not an allowed look with its own entry line" % reads_locked)
        return
    cfg = cfg or config()
    patterns = [re.compile(x, re.I) for x in cfg["held_out"]["id_patterns"]]
    named = {Path(f).name.casefold() for f in cfg["held_out"]["files"]}
    for pth in paths:
        need(Path(str(pth)).name.casefold() not in named, "refused: %s is a held-out file" % Path(str(pth)).name)
    held = {x.casefold() for x in held_out_ids(cfg)}
    for i in ids:
        base = str(i).split("@", 1)[0].split("#", 1)[0].strip()
        need(not (any(r.fullmatch(base) for r in patterns) or base.casefold() in held), "refused: %s is a held-out document" % base)


# ---- the decision -------------------------------------------------------------------------------------------------

def decide(probability, cfg=None):
    """(answer, {answer: share}) from the checker's probability on each answer's letter. `probability` maps an answer to the
    probability of its letter. With under min_mass on the five together the answer is `none`; ok when its share of the five is at
    least ok_threshold; otherwise the likeliest of the other four (a tie goes to the first in the declared order)."""
    cfg = cfg or config()
    need(set(probability) == set(cfg["answers"]), "the probabilities are not over the declared answers")
    total = sum(float(probability[a]) for a in cfg["answers"])
    if not total >= cfg["min_mass"]:
        return NONE, {a: 0.0 for a in cfg["answers"]}
    share = {a: float(probability[a]) / total for a in cfg["answers"]}
    if share["ok"] >= cfg["ok_threshold"]:
        return "ok", share
    rest = [a for a in cfg["answers"] if a != "ok"]
    return max(rest, key=lambda a: (share[a], -rest.index(a))), share


def rejected(answer):
    """Anything but ok."""
    return answer != "ok"


def probability_problem(p, cfg):
    """Why a row's letter probabilities are not usable, or None: exactly the declared letters, each a number from 0 to 1, the
    sum at most 1."""
    if not isinstance(p, dict) or set(p) != set(cfg["letters"]):
        return "the probabilities are not over the declared letters"
    try:
        values = [float(p[x]) for x in cfg["letters"]]
    except (TypeError, ValueError):
        return "a probability is not a number"
    if any(v != v or v < 0 or v > 1 for v in values) or sum(values) > 1.0001:
        return "the probabilities are not probabilities"
    return None


def row_problem(row, cfg=None):
    """Why a verdict row of the checker job is not readable, or None: the reply form of the job's smoke gate. A row is read
    when its text is a declared answer or `none`, its probabilities are over exactly the declared letters and add to at most 1,
    and the text is the decision its probabilities make."""
    cfg = cfg or config()
    p = row.get("probability") if isinstance(row, dict) else None
    why = probability_problem(p, cfg)
    if why:
        return why
    values = [float(p[x]) for x in cfg["letters"]]
    if row.get("text") not in (*cfg["answers"], NONE):
        return "the text is not a declared answer"
    answer, _ = decide(dict(zip(cfg["answers"], values)), cfg)
    return None if row["text"] == answer else "the text is not the answer its probabilities give"


def smoke_readable(row, cfg=None):
    return isinstance(row, dict) and row_problem(row, cfg) is None


# ---- the prompts --------------------------------------------------------------------------------------------------

def base_id(reply_id):
    """The document a reply id names: the id before the form suffix (`@form3`)."""
    return str(reply_id).split("@", 1)[0]


def documents_of(path):
    """{document id: text} of a development batch (its `shown` text, what the writer was given) or of a plain {id: text} map
    or [{id, text}] list."""
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(value, dict) and isinstance(value.get("documents"), list):
        value = value["documents"]
    if isinstance(value, list):
        return {d["id"]: d.get("shown", d.get("text")) for d in value}
    need(isinstance(value, dict) and all(isinstance(v, str) for v in value.values()), "the documents are not readable")
    return value


def replies_of(path):
    text = Path(path).read_text(encoding="utf-8")
    try:
        value = json.loads(text)
        rows = value if isinstance(value, list) else value["rows"] if "rows" in value else [value]
    except json.JSONDecodeError:
        rows = [json.loads(x) for x in text.splitlines() if x.strip()]
    ids = [r["id"] for r in rows]
    need(len(ids) == len(set(ids)), "a reply id stands twice")
    return rows


def sentence_around(text, start, end, new):
    """(the sentence holding the place, the same sentence with the new words in it)."""
    a = max(text.rfind(c, 0, start) for c in SENTENCE_END) + 1
    ends = [i for i in (text.find(c, end) for c in SENTENCE_END) if i >= 0]
    b = (min(ends) + 1) if ends else len(text)
    return text[a:b].strip(), (text[a:start] + new + text[end:b]).strip()


def changes_of(reply, text):
    """[{id, old, new, start, end, reason, before_sentence, after_sentence}] of the placed changes a reply proposes, or None
    when the project's reader cannot read the reply. A change that has no place in the document is asked on its own words."""
    import output_quality as oq
    out, _why = oq.from_reply(base_id(reply["id"]), text, reply.get("text") or "", rules=False)
    if out is None:
        return None
    why = {}
    for r in out["reasons"]:
        for c in r["changes"]:
            why.setdefault(c, r["text"])
    rows = []
    for c in out["changes"]:
        if c["start"] >= 0:
            b, a = sentence_around(text, c["start"], c["end"], c["new"])
        else:
            b, a = c["old"], c["new"]
        rows.append({"id": c["id"], "old": c["old"], "new": c["new"], "start": c["start"], "end": c["end"],
                     "reason": why.get(c["id"], ""), "before_sentence": b, "after_sentence": a})
    return rows


def user_of(cfg, text, change):
    """The checker's whole prompt for one change. Refused when it carries the writer's rules."""
    import tier0_guidelines
    lab, opts = cfg["labels"], cfg["option_text"]
    body = text[:cfg["max_document_characters"]]
    options = "\n".join("%s. %s" % (letter, opts[a]) for letter, a in zip(cfg["letters"], cfg["answers"]))
    user = "\n\n".join([cfg["intro"], "%s\n%s" % (lab["document"], body), "%s\n%s" % (lab["before"], change["before_sentence"]),
                        "%s\n%s" % (lab["after"], change["after_sentence"]),
                        "%s\n%s" % (lab["reason"], change["reason"] or lab["none_given"]),
                        "%s\n%s" % (cfg["options_head"], options), cfg["answer_line"]])
    return tier0_guidelines.refuse_rules(user, "checker")


def prompts_value(replies, documents, cfg=None):
    """The checker job's prompts file: one prompt per placed change of every readable reply."""
    cfg = cfg or config()
    refuse_held_out([r["id"] for r in replies], cfg=cfg)
    rows, unread = [], []
    for r in replies:
        text = documents.get(base_id(r["id"]))
        need(text is not None, "a reply to no document given: %s" % r["id"])
        got = changes_of(r, text) if r.get("ok", True) and isinstance(r.get("text"), str) else None
        if got is None:
            unread.append(r["id"])
            continue
        for c in got:
            user = user_of(cfg, text, c)
            rows.append({"id": "%s#%s" % (r["id"], c["id"]), "item": r["id"], "split": r.get("split", "development"),
                         "user": user, "user_sha256": sha(user), "max_new_tokens": cfg["reply_allowance"],
                         "answers": list(cfg["answers"]), "letters": list(cfg["letters"])})
    need(rows, "no change to ask about")
    return {"schema": PROMPTS_SCHEMA, "config_sha256": sha(json.dumps(cfg, sort_keys=True)), "system": "", "prompts": rows,
            "asked_by": 1, "unread_replies": unread}


# ---- the filter ---------------------------------------------------------------------------------------------------

def rebuilt(kept):
    """A reply's text from the changes kept: CHANGE and REASON lines, and the ANSWER line."""
    lines = []
    for c in kept:
        lines.append('CHANGE: "%s" -> "%s"' % (c["old"], c["new"]))
        lines.append("REASON: %s" % (c["reason"] or "no reason given"))
    lines.append("ANSWER: edit" if kept else "ANSWER: no change")
    return "\n".join(lines)


def verdicts_of(path):
    """{prompt id: row} of the checker job's replies file."""
    return {r["id"]: r for r in replies_of(path)}


def verdict_for(verdicts, reply_id, change, text, cfg):
    """(answer, shares, why) for one change, decided afresh from its verdict row: no row, a row made for another prompt (its
    user_sha256 is not the rebuilt prompt's), a row that is not ok or whose probabilities are not usable (negative, not the
    declared letters, a sum above 1) is `none`, never ok."""
    key = "%s#%s" % (reply_id, change["id"])
    r = verdicts.get(key)
    if r is None:
        return NONE, {}, "no verdict"
    if r.get("user_sha256") != sha(user_of(cfg, text, change)):
        return NONE, {}, "verdict for another prompt"
    p = r.get("probability")
    if not r.get("ok", True) or probability_problem(p, cfg):
        return NONE, {}, "verdict not usable"
    answer, share = decide({a: p[x] for a, x in zip(cfg["answers"], cfg["letters"])}, cfg)
    return answer, share, "answered %s" % answer


def filtered(replies, documents, verdicts, cfg=None, config_path=None):
    """(the filtered replies, the record of every rejection). Every output row is marked meaning_filtered, the jury never
    judges it. A reply left with no change reads `ANSWER: no change`. The record names ok_threshold, min_mass and the config's
    SHA-256."""
    import output_quality as oq
    cfg = cfg or config()
    refuse_held_out([r["id"] for r in replies], cfg=cfg)
    out, rejections, unread, asked = [], [], [], 0
    for r in replies:
        text = documents.get(base_id(r["id"]))
        need(text is not None, "a reply to no document given: %s" % r["id"])
        got = changes_of(r, text) if r.get("ok", True) and isinstance(r.get("text"), str) else None
        if got is None:
            unread.append(r["id"])
            out.append(dict(r, meaning_filtered=True, meaning_changed=False))
            continue
        asked += len(got)
        kept = []
        for c in got:
            answer, share, why = verdict_for(verdicts, r["id"], c, text, cfg)
            if rejected(answer):
                rejections.append({"reply": r["id"], "change": c["id"], "old": c["old"], "new": c["new"], "reason": c["reason"],
                                   "answer": answer, "shares": share, "why": why})
            else:
                kept.append(c)
        if len(kept) == len(got):
            out.append(dict(r, meaning_filtered=True, meaning_changed=False))
            continue
        new_text = rebuilt(kept)
        back, _w = oq.from_reply(base_id(r["id"]), text, new_text, rules=False)
        need(back is not None and [(c["old"], c["new"]) for c in back["changes"]] == [(c["old"], c["new"]) for c in kept],
             "the reply %s cannot be written back with the changes kept" % r["id"])
        out.append(dict(r, text=new_text, meaning_filtered=True, meaning_changed=True, text_sha256=sha(new_text)))
    return out, {"schema": REJECTIONS_SCHEMA, "ok_threshold": cfg["ok_threshold"], "min_mass": cfg["min_mass"],
                 "config_sha256": config_sha(config_path), "ok_threshold_tuning": cfg["ok_threshold_tuning"],
                 "replies": len(replies), "changes": asked, "rejected": len(rejections), "rejections": rejections,
                 "unread_replies": unread}


# ---- the command line ---------------------------------------------------------------------------------------------

def write_new(path, text):
    p = Path(path)
    need(not p.exists(), "%s exists already" % p)
    p.write_text(text, encoding="utf-8", newline="\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="The meaning check of the Tier 0 writer's changes")
    sub = ap.add_subparsers(dest="what", required=True)
    p, f = sub.add_parser("prompts"), sub.add_parser("filter")
    for x in (p, f):
        x.add_argument("--replies", required=True)
        x.add_argument("--documents", required=True)
        x.add_argument("--out", required=True)
    f.add_argument("--verdicts", required=True)
    f.add_argument("--rejections", required=True)
    a = ap.parse_args(argv)
    try:
        cfg = config()
        refuse_held_out(paths=[a.replies, a.documents] + ([a.verdicts] if a.what == "filter" else []), cfg=cfg)
        replies, docs = replies_of(a.replies), documents_of(a.documents)
        refuse_held_out(list(docs), cfg=cfg)
        if a.what == "prompts":
            value = prompts_value(replies, docs, cfg)
            write_new(a.out, json.dumps(value, indent=1, ensure_ascii=False) + "\n")
            print("%d prompts for %d replies (%d not read)" % (len(value["prompts"]), len(replies), len(value["unread_replies"])))
            return 0
        out, record = filtered(replies, docs, verdicts_of(a.verdicts), cfg)
        write_new(a.out, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out))
        write_new(a.rejections, json.dumps(record, indent=1, ensure_ascii=False) + "\n")
        print("%d replies, %d changes rejected, %d replies not read (passed unchanged)" % (
            len(out), record["rejected"], len(record["unread_replies"])))
        return 0
    except (Refused, OSError, ValueError, KeyError) as exc:
        print("refused: %s" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
