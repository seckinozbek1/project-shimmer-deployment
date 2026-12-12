#!/usr/bin/env python3
"""The marked output form of the negotiation advisor (G-20261211-1325): one proposal at a time, the reasons first in
free text, then the labels. The reply is saved whole. Python reads it and adds marks, each with its reason; it never
deletes, rewrites, fills in or withdraws anything the model wrote. Chosen in configuration
(neg_advisor_marked.json, `switch`), off as shipped: `build` refuses unless the config it is given says "on".

It stands beside neg_advisor.py and changes nothing in it: that module's rendering, model resolution and audit
question are called; its reading, its position checks (neg_position_checks.apply) and its scorer's changes are not.

    build    --set <set folder> --config <a copy with switch on> --out <prompts.json>
    run      --prompts <prompts.json> --out <pass folder>                        (a GPU)
    answers  --prompts <prompts.json> --run <pass folder> --out <answers.json>
    alike    --prompts <prompts.json> --answers <answers.json> --arm NAME --model-family F --out <arm.json>

The reply's last part is the form tools/neg_alike_score.py reads (ANSWER: edit, no change or not sure, and an edit's
whole text in <text> tags); that scorer's own function reads it here too, so the two cannot differ. `alike` writes the
saved replies, as the model wrote them, as one of that scorer's arms, with a record of what happened. The ANSWER is about the proposal's own text.

What the model sees for one proposal: the shipped advice template, with the proposal's article, its paragraphs and that
one proposal, the positions that apply to it (a position naming it, or its whole article), and the indexes, parties and
trades whole. The prompt row counts the positions left out.

A saved answers row holds, per proposal: `raw` (the whole reply) and `raw_sha256`, the `reply` the two Word and
Markdown readers take (every text in it a slice of `raw`), and `marks`. The readers and the export make every row again from the pass
folder and refuse one that differs (`held`). What the red-line rule used to
withdraw is here a loud mark; what the second model's check used to drop is a mark (asked only when
`second_model_check` is on). `thinking` is "off": a chat template with a thinking switch (the Qwen3 family) is rendered
with it off, and one that thinks with no switch is refused. Development, exposed; every file written is refused inside
the repository (neg_advisor.outside_repository). Nothing here reads a word for its meaning (WORDS-A).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (str(ROOT / "scripts"), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_advisor as na  # noqa: E402
import neg_position_checks as npc  # noqa: E402

TOOLS = ROOT / "tools"
CONFIG_PATH = HERE / "neg_advisor_marked.json"
CONFIG_SCHEMA = "neg-advisor-marked-v1"
PROMPTS_SCHEMA = "neg-advisor-marked-prompts-v1"
ANSWERS_SCHEMA = "neg-advisor-marked-answers-v1"
MEASUREMENT_SCHEMA = "neg-advisor-marked-measurement-v1"
ON, OFF = "on", "off"
GROUP = "system_advice"     # the group name the readers look a row up by, whichever model group wrote it
AUDIT_GROUP = "system_audit"
BILL_SLOTS = ("{process}", "{title}", "{proposal_id}", "{text}", "{amendments}", "{speeches}", "{instructions}")
NOT_ASKED = ("trades", "approach", "alignment", "state")


# ---------------------------------------------------------------------------
# the config


def check_config(value):
    if not isinstance(value, dict) or value.get("schema") != CONFIG_SCHEMA:
        raise ValueError("not a marked advisor config (%s)" % CONFIG_SCHEMA)
    for key in ("switch", "second_model_check"):
        if value.get(key) not in (ON, OFF):
            raise ValueError("%s is on or off" % key)
    if value.get("thinking") != OFF:
        raise ValueError("thinking is off in this form (declared, not defaulted)")
    if value.get("model_group") not in ("system_advice", "b1"):
        raise ValueError("model_group is system_advice or b1")
    n = value.get("max_new_tokens")
    if type(n) is not int or n <= 0 or n + na.TOKEN_LIMIT > na.MODEL_POSITIONS:
        raise ValueError("max_new_tokens fits beside the prompt budget in the model's positions")
    if not isinstance(value.get("instructions"), str) or value["instructions"].count("{proposal_id}") != 1:
        raise ValueError("the instructions fill {proposal_id} once")
    bill = value.get("bill") or {}
    if any(str(bill.get("template")).count(s) != 1 for s in BILL_SLOTS) or \
            str(bill.get("instructions")).count("{proposal_id}") != 1:
        raise ValueError("the bill form fills each of its slots once")
    base = value.get("base_config")
    if not isinstance(value.get("empty_words"), list) or not isinstance(base, str) or base != Path(base).name:
        raise ValueError("the config declares empty_words and a base_config beside it")
    return value


def load_config(path=CONFIG_PATH):
    return check_config(json.loads(Path(path).read_text(encoding="utf-8")))


def writer_of(config, base):
    """The model group that writes, as the base config declares it, without its JSON constraint."""
    g = {x["group"]: x for x in base["models"]}[config["model_group"]]
    return {k: v for k, v in g.items() if k in ("group", "backend", "agent", "checkpoint", "model")}


# ---------------------------------------------------------------------------
# one prompt per proposal


def one_proposal(item, pid):
    """(the item narrowed to one proposal, how many positions were left out). The proposal's text is never cut."""
    art, number = {p: (a, n) for p, a, n in npc.proposals_of(item)}[pid]
    out = copy.deepcopy(item)
    out["articles"] = [dict(a, proposals=[p for p in a["proposals"] if p["id"] == pid])
                       for a in out["articles"] if a["id"] == art]
    kept = [p for p in out.get("positions") or [] if npc.position_applies(p, art, number)]
    left_out = len(out.get("positions") or []) - len(kept)
    out["positions"] = kept
    out["layers"] = [e for e in out.get("layers") or [] if e.get("article") in (None, art)]
    return out, left_out


def is_bill(item):
    """An item of neg_advisor_bills.py: a clause and what was said of it, with no party to advise."""
    return "persona" not in item


def labels_asked(item):
    return {} if is_bill(item) else ALLOWED


def render_bill(config, item, pid):
    art = item["articles"][0]

    def listed(kind):
        return "\n\n".join("%s: %s" % (x["id"], x["text"]) for x in art["paragraphs"] if x["kind"] == kind) or "(none)"
    return na._fill(config["bill"]["template"], {
        "{process}": item["process"], "{title}": art["title"], "{proposal_id}": pid,
        "{text}": na.proposal_text(item, pid) or "(none yet)", "{amendments}": listed("amendment"),
        "{speeches}": listed("speech"), "{instructions}": config["bill"]["instructions"].replace("{proposal_id}", pid)})


def render(config, base, item, pid):
    if is_bill(item):
        return render_bill(config, item, pid), 0
    narrowed, left_out = one_proposal(item, pid)
    slots = na.advice_slots(base, narrowed)
    slots["{instructions}"] = config["instructions"].replace("{proposal_id}", pid)
    slots["{proposal_checklist}"] = ""
    return na._fill(base["advice"]["template"], slots).rstrip(), left_out


def prompts_value(config, base, items):
    if config["switch"] != ON:
        raise ValueError("refused: the marked form is off in this config (switch)")
    writer = writer_of(config, base)
    if na.retrieval_of(base, config["model_group"]):
        raise ValueError("refused: the base config retrieves passages, and this form shows none")
    prompts, games = [], 0
    for item_id, item in items.items():
        if item.get("game"):
            games += 1
            continue
        for pid in na.proposal_ids_in_order(item):
            user, left_out = render(config, base, item, pid)
            prompts.append(dict(prompt_id="m%04d" % (len(prompts) + 1), form="advice", group=GROUP, item_id=item_id,
                                proposal_id=pid, user=user, user_sha256=na._sha(user), positions_left_out=left_out,
                                max_new_tokens=config["max_new_tokens"]))
    if not prompts:
        raise ValueError("no proposal to advise on")
    return {"schema": PROMPTS_SCHEMA, "marked_config": config, "config": base, "writer": writer, "retrieval": "off",
            "games_skipped": games,
            "config_sha256": na._sha(na._canonical([config, base])), "prompt_count": len(prompts),
            "items": {i: items[i] for i in items if not items[i].get("game")}, "prompts": prompts}


def build(set_dir, out, *, config_path=CONFIG_PATH):
    out = na.outside_repository(out)
    config = load_config(config_path)
    base = na.load_config(HERE / config["base_config"])
    value = prompts_value(config, base, na.read_items(set_dir))
    na._write_json(out, value)
    return value


def check_prompts(value):
    """Every prompt rendered again from its own item and configs and held to it."""
    if not isinstance(value, dict) or value.get("schema") != PROMPTS_SCHEMA:
        raise ValueError("not a marked advisor prompts file (%s)" % PROMPTS_SCHEMA)
    config = check_config(value["marked_config"])
    base = na.check_decoding(na.check_config(value["config"]))
    if prompts_value(config, base, value["items"]) != dict(value, games_skipped=0):
        raise ValueError("a prompt, its items or its config is not what the config renders")
    return value


def read_file(path):
    return check_prompts(json.loads(Path(path).read_text(encoding="utf-8")))


# ---------------------------------------------------------------------------
# reading a reply: spans of the raw text, nothing changed

LABEL = re.compile(r"^[ \t>*#_\-]*(?:\d+[.)][ \t*_]*)?(CONFLICT|STANCE|QUOTE|ANSWER)[ \t*_]*:[ \t*_]*", re.M | re.I)
ALLOWED = {"conflict": na.ADVICE_CONFLICT, "stance": na.ADVICE_STANCES}
QUOTE_PAIRS = (('"', '"'), ("“", "”"), ("«", "»"), ("'", "'"))
NAMED_ID = re.compile(r"\b(?:PAR|POS|LAY)-\d+\b")


def _trim(text, start, end):
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    return start, end


def _first_line(text, start, end):
    start, end = _trim(text, start, end)
    at = text.find("\n", start, end)
    return _trim(text, start, end if at < 0 else at)


def _unquoted(text, start, end):
    for a, b in QUOTE_PAIRS:
        if end - start >= 2 and text[start] == a and text[end - 1] == b:
            return start + 1, end - 1
    return start, end


def _label(text, allowed):
    said = " ".join(re.sub(r"^[\W_]+|[\W_]+$", "", text).lower().replace("_", " ").split())
    return next((a for a in allowed if a.replace("_", " ") == said), None)


def scorer():
    """tools/neg_alike_score.py, the one reader of the ANSWER line and the <text> tags."""
    if str(TOOLS) not in sys.path:
        sys.path.append(str(TOOLS))
    import neg_alike_score
    return neg_alike_score


def read(raw, pid, empty_words=("",), before="", labels=ALLOWED):
    """(entry, spans, notes) of one raw reply. `entry` is the advice entry the readers take, every free text in it
    exactly raw[start:end] of its span; the labels are one of their declared values or absent. The answer and an edit's wording
    are the scorer's own reading (`before`: the proposal's text); an answer it cannot read is absent here too. `notes`: what the
    reading saw (unreadable labels, a label written twice, text outside the reasons and the labels)."""
    entry, spans = {"id": pid, "reasons": []}, {}
    notes = {"unreadable": [], "several": False, "extra": False}
    if not isinstance(raw, str) or not raw.strip():
        return None, spans, notes
    sc = scorer()
    answered = sc.read_reply(raw, before)
    # The clause an edit writes is no label part, whatever its lines say: same length, blank.
    shown = sc._TEXT.sub(lambda m: " " * len(m.group(0)), raw)
    hits = [(m.group(1).lower(), m.start(), m.end()) for m in LABEL.finditer(shown)]
    last = {name: at for name, at, _end in hits if name != "quote" or not labels}
    # The label part opens at the first of the last CONFLICT, STANCE and ANSWER (QUOTE and ANSWER where no party is
    # advised); all before it is the reasons.
    start = min(last.values()) if last else len(raw)
    notes["several"] = any(at < start for name, at, _e in hits if name in last)
    block = [h for h in hits if h[1] >= start]
    spans["rationale"] = _trim(raw, 0, start)
    empties = {" ".join(w.lower().split()) for w in empty_words}
    for k, (name, _at, end) in enumerate(block):
        stop = block[k + 1][1] if k + 1 < len(block) else len(raw)
        line = _first_line(shown, end, stop)
        notes["extra"] = notes["extra"] or bool(shown[line[1]:stop].strip())
        if name in ALLOWED:
            spans[name] = line
        elif name == "quote":
            spans["basis_quote"] = _unquoted(raw, *line)
    if answered["why"] is None:
        entry["answer"] = answered["answer"]
        if answered["text"] is not None:
            spans["wording"] = _trim(raw, *sc._TEXT.search(raw).span(1))
            entry["wording"] = raw[slice(*spans["wording"])]
    else:
        notes["unreadable"].append("answer")
    for name in ("rationale", "basis_quote"):
        if name in spans:
            said = raw[slice(*spans[name])]
            if " ".join(said.lower().strip(" ().[]-*_").split()) in empties:
                del spans[name]
            else:
                entry[name] = said
    for name in labels:
        label = _label(raw[slice(*spans[name])], ALLOWED[name]) if name in spans else None
        if label is not None:
            entry[name] = label
        else:
            notes["unreadable"].append(name)
    entry["reasons"] = list(dict.fromkeys(NAMED_ID.findall(entry.get("rationale", ""))))
    return entry, spans, notes


# ---------------------------------------------------------------------------
# the marks: what Python says beside the reply. Each rule answers None (no mark) or the values its text fills.

RED_LINE_ACCEPT = "red_line_accept"
RED_LINE_UNCLEAR = "red_line_unclear"
LOUD = (RED_LINE_ACCEPT, RED_LINE_UNCLEAR)
# A quote that supports nothing: its entry opens no tracked change (scripts/neg_advice_docx.py held_back).
WEAK_QUOTE = ("quote_too_short", "quote_common")
MARKS = {
    RED_LINE_ACCEPT: "RED LINE: the model advises accepting {id}, but your red line {ids} applies to it. The advice is "
                     "shown as the model wrote it.",
    RED_LINE_UNCLEAR: "RED LINE: your red line {ids} applies to {id}, and Python cannot rule out that the model advises "
                      "accepting it. Read the whole reply.",
    "no_reply": "The model gave no reply on this proposal.",
    "token_limit": "The reply stopped at its length limit, so its end may be missing.",
    "thinking_text": "The reply holds thinking text, although thinking is switched off.",
    "label_unreadable": "Python could not read these labels: {labels}. See the whole reply.",
    "several_labels": "The model wrote a label more than once. The last one is read.",
    "reason_missing": "The model wrote no reasons before its labels.",
    "extra_text": "The reply holds text outside its reasons and labels. See the whole reply.",
    "odd_characters": "Characters a document cannot hold are shown as �. The saved reply keeps them.",
    "conflict_and_accept": "The model says this conflicts with your position, yet advises accepting it.",
    "conflict_without_position": "The model wrote a conflict label, but you have no position on record on this proposal.",
    "position_not_seen": "The model says you stated no position on this proposal, but the record holds {ids}.",
    "position_elsewhere": "The reasons name positions that are not about this proposal: {ids}.",
    "id_unknown": "The reasons name ids that are not in this document: {ids}.",
    "quote_missing": "The model gave no quote.",
    "quote_not_found": "Python did not find the model's quote word for word in the document.",
    "quote_too_short": "The model's quote is too short to support anything.",
    "quote_common": "The model's quote is not from one position or passage alone, so it supports nothing in particular.",
    "quote_is_proposal": "The model's quote is the proposal's own text.",
    "quote_elsewhere": "The model's quote comes from a position that is not about this proposal: {ids}.",
    "counter_without_wording": "The model advises a counter-proposal but wrote no wording for it.",
    "wording_without_counter": "The model wrote a wording but does not advise a counter-proposal.",
    "second_model_unsupported": "A second model found this advice unsupported by what it cites.",
}
HEADINGS = {"marks": "Python's mark: {text}", "loud": "Read this first", "whole": "The model's replies, whole",
            "one": "The model's whole reply on {id}:"}
STRINGS = list(MARKS.values()) + list(HEADINGS.values())
THINKING = re.compile(r"</?think(?:ing)?>", re.I)
ODD = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f￾￿\ud800-\udfff]")


def _ids(values):
    values = list(dict.fromkeys(values))
    return {"ids": ", ".join(values)} if values else None


def _yes(flag):
    return {} if flag else None


def _quote(c):
    return npc._norm(c["entry"].get("basis_quote"))


def _elsewhere(c):
    q = _quote(c)
    hits = [p for p in c["positions"].values() if npc._overlaps(q, npc._norm(p["quote"]))]
    return None if any(npc.position_applies(p, *c["where"]) for p in hits) else _ids(p["id"] for p in hits)


STANCE_SAID = re.compile(r"\bstance\b(?:[ \t]+is\b|[^\w\n]*[:=])", re.I)
ACCEPT_WORD = re.compile(r"\baccept", re.I)
DENIED = re.compile(r"(?:\b(?:not|never|cannot)|n['\u2019]t)\s+$", re.I)
ACCEPT_LINE = re.compile(r"(?:^|[:=])[^\w\n]*(?:\d+[.)][^\w\n]*)?accept", re.I | re.M)


def accepts(raw):
    """True when the reply uses the word accept somewhere with no "not", "never" or "cannot" directly before it. A
    synonym (agree, approve) is not seen: a stated limit of reading words."""
    return any(not DENIED.search(raw[:m.start()]) for m in ACCEPT_WORD.finditer(raw))


def _not_an_accept(c):
    """True only when nothing in the reply's form can be an accept: every stance it writes, anywhere, is a declared one
    other than accept, no line or label opens with accept, no text stands outside the labels, and no accepting word
    stands without a denying one directly before it (a false alarm is better than a miss here)."""
    raw = c["raw"]
    said = [_label(raw[slice(*_first_line(raw, m.end(), len(raw)))], ALLOWED["stance"]) for m in STANCE_SAID.finditer(raw)]
    return bool(said) and not {None, "accept"} & set(said) and not ACCEPT_LINE.search(raw) and not accepts(raw) \
        and not c["notes"]["extra"]


def _red_line(c):
    ids = _ids(p["id"] for p in c["own"] if p["id"] in c["red"])
    return dict(ids, id=c["pid"]) if ids and c["read"] else None


def _red(c):
    return _red_line(c) if c["entry"].get("stance") == "accept" else None


def _red_unclear(c):
    return None if c["entry"].get("stance") == "accept" or _not_an_accept(c) else _red_line(c)


def _common(c):
    """A checked quote of some length that lies in no one position, paragraph or note, or in several."""
    q, item = _quote(c), c["item"]
    texts = [p["quote"] for p in item.get("positions") or []] + [e["text"] for e in item.get("layers") or []] + \
        [p["text"] for a in item["articles"] for p in a["paragraphs"]]
    return c["gate"] and len(q.split()) >= npc.MIN_WORDS and sum(npc._overlaps(q, npc._norm(t)) for t in texts) != 1


RULES = {
    RED_LINE_ACCEPT: _red,
    RED_LINE_UNCLEAR: _red_unclear,
    "no_reply": lambda c: _yes(c["read"] is None),
    "token_limit": lambda c: _yes(c["cap"]),
    "thinking_text": lambda c: _yes(THINKING.search(c["raw"])),
    "label_unreadable": lambda c: ({"labels": ", ".join(c["notes"]["unreadable"])}
                                   if c["read"] and c["notes"]["unreadable"] else None),
    "several_labels": lambda c: _yes(c["notes"]["several"]),
    "reason_missing": lambda c: _yes(c["read"] and not c["entry"].get("rationale")),
    "extra_text": lambda c: _yes(c["notes"]["extra"]),
    "odd_characters": lambda c: _yes(ODD.search(c["raw"])),
    "conflict_and_accept": lambda c: _yes(c["entry"].get("conflict") == "conflict" and c["entry"].get("stance") == "accept"),
    "conflict_without_position": lambda c: _yes(c["entry"].get("conflict") in ("conflict", "no_conflict") and not c["own"]),
    "position_not_seen": lambda c: (_ids(p["id"] for p in c["own"]) if c["entry"].get("conflict") == "not_stated" else None),
    "position_elsewhere": lambda c: _ids(r for r in c["entry"].get("reasons") or [] if r in c["positions"]
                                         and not npc.position_applies(c["positions"][r], *c["where"])),
    "id_unknown": lambda c: _ids(r for r in c["entry"].get("reasons") or [] if r not in c["known"]),
    "quote_missing": lambda c: _yes(c["read"] and not _quote(c)),
    "quote_not_found": lambda c: _yes(_quote(c) and not c["gate"]),
    "quote_too_short": lambda c: _yes(0 < len(_quote(c).split()) < npc.MIN_WORDS),
    "quote_common": lambda c: _yes(_common(c)),
    "quote_is_proposal": lambda c: _yes(npc._overlaps(_quote(c), npc._norm(na.proposal_text(c["item"], c["pid"])))),
    "quote_elsewhere": _elsewhere,
    "counter_without_wording": lambda c: _yes(c["entry"].get("stance") == "counter" and not c["entry"].get("wording")),
    "wording_without_counter": lambda c: _yes("stance" in c["asked"] and c["entry"].get("wording") and c["entry"].get("stance") != "counter"),
    "second_model_unsupported": lambda c: _yes(c["audit"] == "unsupported"),
}


def marks_of(item, pid, raw, read_out, *, gate=False, cap=False, audit=None):
    """[{code, values, loud}] for one reply, the loud ones first. Reads; changes nothing."""
    entry, _spans, notes = read_out
    where = {p: (a, n) for p, a, n in npc.proposals_of(item)}[pid]
    pars, poss, _props, _arts = na.item_ids(item)
    c = {"item": item, "pid": pid, "raw": raw or "", "read": entry, "entry": entry or {}, "notes": notes, "where": where,
         "own": [] if is_bill(item) else npc.own_positions(item, *where), "asked": labels_asked(item),
         "red": set() if is_bill(item) else npc.red_line_ids(item), "positions": {p["id"]: p for p in item.get("positions") or []},
         "known": pars | poss, "gate": gate, "cap": cap, "audit": audit}
    out = []
    for code in MARKS:
        said = RULES[code](c) if code in RULES else None
        if said is not None:
            out.append({"code": code, "values": said, "loud": code in LOUD})
    return sorted(out, key=lambda m: not m["loud"])


# ---------------------------------------------------------------------------
# the answers: the raw replies, the reading the readers take, the marks


def reading(config, item, pid, raw):
    return read(raw, pid, config["empty_words"], na.proposal_text(item, pid), labels_asked(item))


def item_row(value, item_id, raws, caps=None, audits=None):
    """One item's answers row from its raw replies ({proposal id: raw text or None}); the raw text is stored whole."""
    import neg_quote_gate
    config, item = value["marked_config"], value["items"][item_id]
    pids = na.proposal_ids_in_order(item)
    reads = {pid: reading(config, item, pid, raws.get(pid)) for pid in pids}
    reply = {"proposals": {pid: r[0] for pid, r in reads.items() if r[0] is not None}, "trades": [], "approach": [],
             "alignment": {}, "state": {}, "unknown_ids": 0}
    if is_bill(item):
        gates = {pid: neg_quote_gate.check_entry(reply["proposals"].get(pid), render_bill(config, item, pid)) for pid in pids}
    else:
        gates = neg_quote_gate.gate_reply(value["config"], {"item": item, "group": GROUP}, reply)
    marks = {pid: marks_of(item, pid, raws.get(pid), reads[pid], gate=gates[pid]["passed"],
                           cap=bool((caps or {}).get(pid)), audit=(audits or {}).get(pid)) for pid in pids}
    return {"form": "advice", "group": GROUP, "item_id": item_id, "prompt_id": "marked:%s" % item_id, "reply": reply,
            "audit": {k: v for k, v in (audits or {}).items() if v}, "marks": marks,
            "raw": {pid: raws.get(pid) for pid in pids}, "cap_reached": [p for p in pids if (caps or {}).get(p)],
            "raw_sha256": {pid: na._sha(raws[pid]) if isinstance(raws.get(pid), str) else None for pid in pids},
            "not_asked": list(NOT_ASKED)}


def reader_inputs(value, answers_value, item_id, group=GROUP):
    """(config, prompt, row) for the two readers (scripts/neg_advice_docx.py, scripts/neg_advice_assemble.py), from an
    answers file held to its pass folder."""
    check_prompts(value)
    if group != GROUP or item_id not in value["items"]:
        raise ValueError("refused: no item %s in group %s" % (item_id, group))
    if is_bill(value["items"][item_id]):
        raise ValueError("refused: item %s is a bill's clause with no party to advise; it is scored, not drafted" % item_id)
    row = copy.deepcopy(next(r for r in held(value, answers_value)["rows"] if r["item_id"] == item_id))
    # What no document can hold is shown as U+FFFD (the mark odd_characters says so); the saved row keeps it.
    for entry in row["reply"]["proposals"].values():
        for k in ("rationale", "wording", "basis_quote"):
            if k in entry:
                entry[k] = ODD.sub("�", entry[k])
    row["raw"] = {k: v if v is None else ODD.sub("�", v) for k, v in row["raw"].items()}
    return value["config"], {"prompt_id": row["prompt_id"], "form": "advice", "group": GROUP, "item_id": item_id,
                             "item": value["items"][item_id]}, row


def mark_lines(marks, loud_only=False):
    """One proposal's marks as lines, in the render's language."""
    import localization
    return [localization.text(HEADINGS["marks"], text=localization.text(MARKS[m["code"]], **m["values"]))
            for m in marks or [] if m["loud"] or not loud_only]


# ---------------------------------------------------------------------------
# run (a GPU)


def render_chat(tokenizer, system, user):
    """(rendered prompt, how thinking was held off). A template with a thinking switch is rendered with it off, which
    must differ from it on; one that names thinking tags and has no switch cannot be held off and is refused."""
    template = str(getattr(tokenizer, "chat_template", None) or "")
    messages = ([] if system is None else [{"role": "system", "content": system}]) + [{"role": "user", "content": user}]
    kw = {"tokenize": False, "add_generation_prompt": True}
    if "enable_thinking" not in template:
        if "<think>" in template:
            raise ValueError("refused: this model thinks and its chat template has no switch to turn it off")
        return tokenizer.apply_chat_template(messages, **kw), "no thinking mode in the chat template"
    off = tokenizer.apply_chat_template(messages, enable_thinking=False, **kw)
    if off == tokenizer.apply_chat_template(messages, enable_thinking=True, **kw):
        raise ValueError("refused: the chat template's thinking switch changes nothing")
    return off, "switched off in the chat template"


def make_backend(reader, context):
    import bare_model
    import vllm_bare

    class MarkedBackend(vllm_bare.backend(bare_model.LocalBackend)):      # itself, unless the vLLM switch is on (#264)
        """bare_model's local backend with thinking explicitly off; the same model, attention and decoding."""
        thinking = None

        def _render(self, system, user):
            rendered, self.thinking = render_chat(self._loaded()[0], system, user)
            return rendered

    return MarkedBackend(reader, context)


def run(prompts_path, out, *, backend_factory=None, reader_for=None, run_id=None):
    """Every prompt through the writer, one reply record each (the reply whole); then, with second_model_check on, one
    audit question per reply whose labels read. The measurement is written after every call: ids, counts, seconds."""
    import bare_model
    import decoding_policy
    import final_models
    import reply_records
    value = read_file(prompts_path)
    config, base = value["marked_config"], value["config"]
    out = na.outside_repository(out)
    context = bare_model.RunContext(out, run_id or ("neg-marked-" + uuid.uuid4().hex[:12]))
    rows, models, said = [], {}, {}
    digest = hashlib.sha256(Path(prompts_path).read_bytes()).hexdigest()

    def save(complete):
        result = {"schema": MEASUREMENT_SCHEMA, "run_id": context.run_id, "complete": complete, "prompts_sha256": digest,
                  "thinking": config["thinking"], "retrieval": value["retrieval"],
                  "max_new_tokens": config["max_new_tokens"], "models": models, "rows": rows,
                  "seconds": round(sum(r["seconds"] or 0 for r in rows), 3)}
        na._write_json(out / na.MEASUREMENT_FILE, result)
        return result

    def ask_all(group, asks, ask):
        allowance = max(p["max_new_tokens"] for p in asks)
        reader = (reader_for or na.reader_of)(group, allowance)
        if final_models.mode() == "final":
            final_models.verify_runtime()
        backend = (backend_factory or make_backend)(reader, context)
        try:
            loaded = backend.prepare()
            models[group["group"]] = {"model_id": loaded.get("model_id"), "digest": loaded.get("digest"),
                                      "backend": reader["backend"], "agent": reader["agent"]}
            for p in asks:
                tokens, result, error, seconds = int(backend.count_prompt(None, p["user"])), {}, "", None
                # How thinking was held off, recorded from the first rendered prompt.
                models[group["group"]].setdefault("thinking", getattr(backend, "thinking", None))
                if tokens + p["max_new_tokens"] > int(backend.max_context()):
                    error = "prompt_over_context"
                else:
                    started = time.perf_counter()
                    try:
                        result = ask(backend, p) or {}
                    except Exception as exc:
                        if not na.server_failed(exc):
                            raise
                        error = exc.kind
                    seconds = round(time.perf_counter() - started, 3)
                text = result.get("text") if isinstance(result.get("text"), str) else None
                call_id = reply_records.write(
                    context, agent=na.AGENT_LABEL, backend=reader["backend"], model_id=reader["model_id"],
                    model_mode=reader.get("model_mode"), payload=result.get("payload"), payload_form=result.get("form"),
                    reply=text, ok=not error, error=error, sensitive=False, phase=na.PHASE, doc_id=p["item_id"],
                    decoding=dict(decoding_policy.usage_fields(reader["decoding"]), max_new_tokens=p["max_new_tokens"]),
                    attention=result.get("attention"), prefill=result.get("prefill"), decision=result.get("decision"))
                if not call_id:
                    raise RuntimeError("the reply record for prompt %s could not be written" % p["prompt_id"])
                tokens_out = result.get("output_tokens")
                rows.append({"prompt_id": p["prompt_id"], "form": p["form"], "item_id": p["item_id"],
                             "proposal_id": p["proposal_id"], "user_sha256": p["user_sha256"], "call_id": call_id,
                             "prompt_tokens": tokens, "output_tokens": tokens_out, "seconds": seconds,
                             "failure": error or None, "reply_sha256": None if text is None else na._sha(text),
                             "cap_reached": bool(type(tokens_out) is int and tokens_out >= p["max_new_tokens"])})
                if p["form"] == "advice":
                    said[(p["item_id"], p["proposal_id"])] = text
                save(False)
        finally:
            release = getattr(backend, "release", None)
            if callable(release):
                release()

    ask_all(value["writer"], value["prompts"], lambda b, p: b.generate(None, p["user"], p["max_new_tokens"]))
    asks = audit_asks(value, said) if config["second_model_check"] == ON else []
    if asks:
        group = {g["group"]: g for g in base["models"]}[AUDIT_GROUP]
        surfaces = na.choice_answers(base, {"group": AUDIT_GROUP})
        ask_all(group, asks, lambda b, p: b.choose(None, p["user"], surfaces))
    return save(True)


def audit_asks(value, said):
    """The second model's questions: neg_advisor's own audit question, per reply whose two labels read."""
    out = []
    for (item_id, pid), raw in said.items():
        item = value["items"][item_id]
        entry = reading(value["marked_config"], item, pid, raw)[0]
        if entry and "stance" in entry and "conflict" in entry:
            user = na.render_audit(value["config"], item, entry)
            out.append({"prompt_id": "audit:%s:%s" % (item_id, pid), "form": "audit", "item_id": item_id,
                        "proposal_id": pid, "user": user, "user_sha256": na._sha(user),
                        "max_new_tokens": value["config"]["audit"]["max_new_tokens"]})
    return out


def file_digest(value):
    """The SHA-256 of a prompts value as neg_advisor._write_json writes it."""
    return na._sha(json.dumps(value, indent=1, ensure_ascii=False) + "\n")


def derive(value, run_dir):
    """The answers of one pass, made again from the records and the measurement in its folder, nothing else."""
    import reply_records
    run_dir, digest = Path(run_dir).resolve(), file_digest(value)
    try:
        m = json.loads((run_dir / na.MEASUREMENT_FILE).read_text(encoding="utf-8"))
    except OSError:
        raise ValueError("refused: the pass folder of these answers is not there")
    if m.get("schema") != MEASUREMENT_SCHEMA or m.get("prompts_sha256") != digest or m.get("complete") is not True:
        raise ValueError("the pass folder is not a complete marked advisor pass of these prompts")
    records = {r.get("call_id"): r for r in reply_records.records(run_dir / "audit" / "model_replies")}
    wanted = {(p["item_id"], p["proposal_id"]): p["user_sha256"] for p in value["prompts"]}
    raws, caps, audits, audit_rows = {}, {}, {}, []
    for row in m["rows"]:
        key = (row["item_id"], row["proposal_id"])
        record = records.get(row["call_id"])
        if record is None:
            raise ValueError("the reply record of %s is missing" % row["prompt_id"])
        if row["form"] == "audit":
            audit_rows.append((key, row, record))
            continue
        if wanted.get(key) != row["user_sha256"]:
            raise ValueError("a prompt the pass ran is not this file's: %s" % row["prompt_id"])
        raws[key] = (record.get("reply") or {}).get("text")
        if row["reply_sha256"] != (None if raws[key] is None else na._sha(raws[key])):
            raise ValueError("refused: the saved reply of %s is not the one the pass measured" % row["prompt_id"])
        caps[key] = row["cap_reached"]
    asked = {(p["item_id"], p["proposal_id"]): p["user_sha256"] for p in audit_asks(value, raws)} if audit_rows else {}
    for key, row, record in audit_rows:
        if asked.get(key) != row["user_sha256"]:
            raise ValueError("an audit the pass ran is not the question of its saved reply: %s" % row["prompt_id"])
        audits[key] = na.parse_audit(na.recorded_text(record, value["config"], "audit"), value["config"])

    def pick(table, item_id):
        return {pid: v for (i, pid), v in table.items() if i == item_id}
    return {"schema": ANSWERS_SCHEMA, "prompts_sha256": digest, "pass": str(run_dir), "thinking": m["thinking"],
            "retrieval": m["retrieval"], "max_new_tokens": m["max_new_tokens"], "models": m["models"],
            "rows": [item_row(value, i, pick(raws, i), pick(caps, i), pick(audits, i)) for i in value["items"]]}


def held(value, answers_value):
    """Refuse answers that are not what their own pass folder gives, made again: no reply, reading, mark or record of
    what happened may have been deleted, rewritten, filled in, withdrawn or taken off since, however consistently."""
    if not isinstance(answers_value, dict) or answers_value.get("schema") != ANSWERS_SCHEMA or \
            not isinstance(answers_value.get("pass"), str):
        raise ValueError("refused: not a marked advisor answers file")
    again = derive(value, answers_value["pass"])
    if again != answers_value:
        raise ValueError("refused: the answers are not what their pass folder gives")
    return again


def answers(prompts_path, run_dir, out=None):
    result = derive(read_file(prompts_path), run_dir)
    if out:
        na._write_json(na.outside_repository(out), result)
    return result


def alike_arm(value, answers_value, name, model_family):
    """(arm, record) for tools/neg_alike_score.py. The arm holds the saved replies as the model wrote them. Its `steps`
    name the one thing that stood between the model and them, the length limit, so an arm of another limit is not
    compared as if alike. The record beside it says what that schema has no place for: each reply the limit cut, each
    missing one, thinking, the model's digest, the second model's answers, and the arm it belongs to. A row's id is its
    item's, or `item:proposal` where an item holds several proposals."""
    was = held(value, answers_value)
    rows, cut = [], []
    for row in was["rows"]:
        one = len(row["raw"]) == 1
        for pid, raw in row["raw"].items():
            rows.append({"id": row["item_id"] if one else "%s:%s" % (row["item_id"], pid), "raw": raw})
            if pid in row["cap_reached"]:
                cut.append(rows[-1]["id"])
    model = was["models"][value["writer"]["group"]]
    if was["thinking"] != OFF or not model.get("thinking"):
        raise ValueError("refused: the pass does not record how thinking was held off")
    arm = {"schema": scorer().ARM_SCHEMA, "arm": name, "model": model["model_id"], "model_family": model_family,
           "retrieval": was["retrieval"], "steps": ["length limit %d tokens" % was["max_new_tokens"]], "rows": rows}
    record = {"schema": "neg-advisor-marked-arm-record-v1", "arm": name, "arm_sha256": file_digest(arm), "model": model,
              "thinking": was["thinking"], "max_new_tokens": was["max_new_tokens"], "cut_at_the_limit": cut,
              "no_reply": [r["id"] for r in rows if not r["raw"]],
              "second_model": {r["item_id"]: r["audit"] for r in was["rows"] if r["audit"]},
              "prompts_sha256": was["prompts_sha256"]}
    return arm, record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", allow_abbrev=False)
    b.add_argument("--set", required=True, type=Path)
    b.add_argument("--config", type=Path, default=CONFIG_PATH, help="a copy of neg_advisor_marked.json with switch on")
    b.add_argument("--out", required=True, type=Path)
    r = sub.add_parser("run", allow_abbrev=False)
    a = sub.add_parser("answers", allow_abbrev=False)
    a.add_argument("--run", required=True, type=Path)
    k = sub.add_parser("alike", allow_abbrev=False)
    k.add_argument("--answers", required=True, type=Path)
    k.add_argument("--arm", required=True)
    k.add_argument("--model-family", required=True)
    for p in (r, a, k):
        p.add_argument("--prompts", required=True, type=Path)
        p.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.command == "build":
        print(json.dumps({"prompts": build(args.set, args.out, config_path=args.config)["prompt_count"]}))
    elif args.command == "run":
        result = run(args.prompts, args.out)
        print(json.dumps({"calls": len(result["rows"]), "seconds": result["seconds"]}))
    elif args.command == "alike":
        arm, record = alike_arm(read_file(args.prompts), json.loads(args.answers.read_text(encoding="utf-8")), args.arm,
                                args.model_family)
        out = na.outside_repository(args.out)
        na._write_json(out, arm)
        na._write_json(out.with_name(out.name + ".record.json"), record)
        print(json.dumps({"rows": len(arm["rows"]), "cut_at_the_limit": len(record["cut_at_the_limit"])}))
    else:
        print(json.dumps({"rows": len(answers(args.prompts, args.run, args.out)["rows"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
