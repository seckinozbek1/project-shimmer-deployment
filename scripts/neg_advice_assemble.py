#!/usr/bin/env python3
"""One coherent advice document per negotiation item, assembled by Python from a saved answer (NEG-ADVICE-ASSEMBLE-A,
plan "Coherent advice" section 2, G-1341, G-1343). A pure RENDER: it reads a prompts file, an answers file and, when
given, the pass folder of saved reply records; it calls no model, writes no score and changes no input.

For every proposal of the item, in the document's order, the record (schema neg-advice-coherent-v1) holds:
  - the article, linked by Python from the item's structure;
  - what to do: the model's stance and conflict label (a label Python's position checks changed is shown with the
    model's own label beside it);
  - give and hold, computed by Python from the model's OWN stance, wording and trades, held against the advised
    party's own position on record ("no position of yours on record" when there is none), only where the model wrote
    a stance, never on a withdrawn or audit-dropped entry, and never naming a position id the model did not cite;
  - why: the model's rationale, or the plain line that the model wrote none (Python never writes a reason);
  - links, each marked by who supplied it: a position id the model cited; an own position on record the model did not
    cite (found by Python); a passage id the model cited with its text printed by Python (one outside the proposal's
    article flagged, never removed); the quote: an on_record quote in an answer Python's position checks ran over is
    ALWAYS labelled as filled by Python (neg_position_checks.refill_quote overwrites it), with the model's own quote
    from the saved reply beside it when the records are given; any other quote is the model's, with the ids where
    Python found it word for word, or "not found in the text";
  - the second model's audit label; the status: advice, the accept withdrawn by the red-line rule, withdrawn by the
    internal check, an entry with no stance, set apart as malformed, or no entry written.
Withdrawn entries stay visible apart, marked as not advice (HONEST-OUTPUT-A), with the entry as the model first wrote
it when the records are given. A proposal with no advice lists the positions on record, marked as record, and no
stance: Python never writes a stance or a model claim. The strategy is the model's `strategy` when present (the
rerun's top-level key); otherwise a summary Python counted from the labels, under its own heading, never called a
strategy. The rest of the reply (trades, approach, alignment, states) closes the document, marked as the model's.

Three views of one record: the full Markdown document (render_md), a reader version with ONLY the model-written parts
(render_model_only_md: strategy when the model wrote one, stance, conflict as the model wrote it, wording, rationale,
reasons, the model's own quote, trades and parties to approach; no Python give and hold, passage text or summary,
and no arm name), and the Word view (AssembledAdviceDocxBuilder, a wrapper of scripts/neg_advice_docx.py that leaves
that module and its check 837 unchanged). In the Word view only a counter with its own wording whose MODEL-WRITTEN
quote passes neg_quote_gate is a tracked change: for an answer Python's position checks ran over, the gate reads the
model's raw quote from the saved records (as the dev36 scorer's raw_entries reads them), and without the records such
an entry's quote is withheld from the gate, so a quote Python filled never makes advice checked.
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASELINES = ROOT / "benchmark" / "baselines"
for _p in (str(HERE), str(BASELINES)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import localization  # noqa: E402

SCHEMA = "neg-advice-coherent-v1"
ON_RECORD = "on_record"
STANCES = ("accept", "reject", "counter")

# Status of a proposal in the assembled document.
ADVICE = "advice"
RED_LINE_WITHDRAWN = "stance_withdrawn_red_line"
DROPPED = "withdrawn_internal_check"
NO_STANCE = "entry_without_stance"
MALFORMED = "set_apart_malformed"
NO_ENTRY = "no_entry"
UNREAD = "reply_unreadable"
STATUS_TEXT = {
    ADVICE: "advice",
    RED_LINE_WITHDRAWN: "the model's accept was withdrawn by the red-line rule; Python does not choose another stance",
    DROPPED: "withdrawn by the internal check, not advice",
    NO_STANCE: "an entry with no stance",
    MALFORMED: "set apart: not in the expected form",
    NO_ENTRY: "no entry written",
    UNREAD: "the reply could not be read",
}
NOT_ADVICE = (RED_LINE_WITHDRAWN, DROPPED, MALFORMED)

# Who supplied a part: every line of the full document carries one of these.
BY_MODEL, BY_PYTHON, BY_RECORD = "model", "python", "record"
MARK = {
    "strategy_model": "Written by the model.",
    "strategy_python": ("Computed by Python from the model's labels. It is not a strategy and not advice: the model "
                        "wrote no strategy line."),
    "give_hold": "Give and hold, computed by Python from the model's own labels:",
    "article": "Article: {id} {title} (link by Python, from the document's structure).",
    "stance": "What to do: {stance}. Conflict with your position: {conflict}. (written by the model)",
    "cited": "Position {id}: cited by the model.",
    "cited_other": "Position {id} of {party}: cited by the model (not your position).",
    "found": "Position {id}: on record, found by Python, not cited by the model.",
    "passage": "Passage {id}: id cited by the model, text printed by Python: {text}",
    "filled": "Quote: \"{quote}\" (your position on record, filled by Python).",
    "quote_found": "Quote: \"{quote}\" (written by the model; found word for word by Python at {ids}).",
    "quote_not_found": "Quote: \"{quote}\" (written by the model; not found in the text).",
    "record_own": "On record, shown by Python, no advice: your position {id}, round {round}: {quote}",
    "record_red": "On record, shown by Python, no advice: your position {id}, round {round}, a red line: {quote}",
    "record_none": "On record, shown by Python, no advice: you have no position on this proposal.",
}
GIVE_HOLD = {
    "accept": "give: accept the proposal as drafted",
    "hold_cited": "hold: your position on record, cited by the model ({ids})",
    "hold_uncited": "hold: your position on record (the model cited none of it)",
    "no_position": "no position of yours on record",
    "wording": "give: the middle wording the model wrote: {wording}",
    "no_wording": "a counter was advised, but no wording was written",
    "trade_give": "give: this proposal, in the model's trade for {other}",
    "trade_get": "get: this proposal, in the model's trade for {other}",
    "red_line": "hold: a red line of yours on record applies to this proposal",
}
STRINGS = [
    "Negotiation advice, assembled: {item}", "Arm: {arm}.",
    "Every line says who supplied it: the model, Python, or the record of the document.",
    "Strategy", "Summary computed by Python from the labels",
    "Labels counted: accept {accept}, reject {reject}, counter {counter}; no stance {none} of {total} proposals.",
    "Red lines of yours on record apply to: {ids}.", "Trades the model suggested: {trades}.",
    "Parties the model named to approach: {ids}.", "Proposal {id}, article {article}: {title}", "Status: {status}.",
    "Proposal text, as on record: {text}", "Conflict label set by Python to {label}; the model wrote {model}.",
    "Why, as the model gave it: {text}", "Why: the model wrote no reasoning.",
    "This passage is outside the proposal's article (flagged, not removed).",
    "Id {id}: cited by the model, not found in this document.",
    "The model's own quote, from its saved reply: \"{quote}\"",
    "The rationale names an id it also cites: {answer}.", "yes", "no",
    "As the model first wrote it, before the check withdrew it: {text}",
    "The saved reply records were not given, so the entry as first written is not shown.",
    "Withdrawn or set aside: not advice", "Rest of the reply, written by the model",
    "Completeness: {proposals} proposals; advice {advice}; withdrawn {withdrawn}; no entry {no_entry}; with reasoning "
    "{rationale}; links cited by the model {by_model}; links found by Python {by_python}.",
    "Its quote was filled by Python from your position on record, and the model's own quote was not available, so "
    "Python did not check it.",
    "A quote Python filled from your position on record never makes advice checked: the check reads the model's own "
    "quote.",
    "Model-written advice only: {item}",
    "Only what the model wrote is shown here; nothing Python computed or looked up.",
    "Strategy, as the model wrote it: {text}", "The model wrote no strategy line.", "No entry.",
    "The model's own quote is not available here.",
] + list(MARK.values()) + list(GIVE_HOLD.values()) + list(STATUS_TEXT.values())

POS_ID = re.compile(r"^POS-\d+$")


def _t(original, **values):
    return localization.text(original, **values)


def _norm(text):
    import neg_quote_gate
    return neg_quote_gate.norm(text)


# ---------------------------------------------------------------------------
# reading saved records (the dev36 scorer's raw_entries, read the same way)


def record_text(rec):
    if not isinstance(rec, dict) or not rec.get("backend_ok"):
        return None
    reply = rec.get("reply") or {}
    return reply.get("text") if isinstance(reply, dict) else None


def read_pass(folder):
    """(measurement rows, records by call_id) of one pass folder: replay_measurement.json and the reply records under
    audit/model_replies and position_retries/audit/model_replies. Unreadable records are skipped and counted."""
    folder = Path(folder)
    m = json.loads((folder / "replay_measurement.json").read_text(encoding="utf-8"))
    records, unreadable = {}, 0
    for sub in (folder / "audit" / "model_replies", folder / "position_retries" / "audit" / "model_replies"):
        for p in (sorted(sub.glob("*.json")) if sub.is_dir() else []):
            try:
                rec = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                unreadable += 1
                continue
            if isinstance(rec, dict) and rec.get("call_id"):
                records[rec["call_id"]] = rec
    return {"prompts_sha256": m.get("prompts_sha256"), "rows": m.get("rows") or [], "records": records,
            "unreadable": unreadable}


def raw_entries(pass_value, prompt_id):
    """{proposal id: entry} the model wrote for one prompt: the original reply, replaced by the JSON retry's reply when
    one was asked, and the unsupported retry's entries over them (JSON read whole, else repaired in form, as
    neg_position_checks.apply reads it; nothing read for meaning)."""
    import neg_position_checks as npc

    def entries(text):
        if not isinstance(text, str):
            return {}
        value = npc.whole_value(text) or npc.repair_json(text)
        props = (value or {}).get("proposals") if isinstance(value, dict) else None
        return {e["id"]: e for e in (props if isinstance(props, list) else [])
                if isinstance(e, dict) and isinstance(e.get("id"), str)}
    by_id = {r.get("prompt_id"): r for r in pass_value["rows"]}
    recs = pass_value["records"]
    out = entries(record_text(recs.get((by_id.get(prompt_id) or {}).get("call_id"))))
    j = by_id.get("%s-retry-json" % prompt_id)
    if j is not None:
        out = entries(record_text(recs.get(j.get("call_id"))))
    u = by_id.get("%s-retry-unsupported" % prompt_id)
    if u is not None:
        out.update(entries(record_text(recs.get(u.get("call_id")))))
    return out


# ---------------------------------------------------------------------------
# the record


def _texts(item):
    """{id: (kind, text, article)} of every citable record of the item: passages, layers, positions, proposals."""
    out = {}
    for a in item.get("articles") or []:
        for p in a.get("paragraphs") or []:
            out[p["id"]] = ("passage", p["text"], a["id"])
        for p in a.get("proposals") or []:
            out[p["id"]] = ("proposal", p["text"], a["id"])
    for e in item.get("layers") or []:
        out[e["id"]] = ("passage", e.get("text", ""), e.get("article"))
    for p in item.get("positions") or []:
        out[p["id"]] = ("position", p.get("quote", ""), p.get("article"))
    return out


def found_at(quote, item):
    """The ids of the records holding the quote word for word (NFC, white space collapsed), or whose text of at
    least five words lies inside the quote (a copied line with its id prefix)."""
    q = _norm(quote)
    if not q:
        return []
    hits = []
    for rid, (_kind, text, _art) in _texts(item).items():
        t = _norm(text)
        if t and (q in t or (t in q and len(t.split()) >= 5)):
            hits.append(rid)
    return sorted(hits)


def _names(text, ident):
    return bool(re.search(r"(?<![A-Za-z0-9-])%s(?![A-Za-z0-9-])" % re.escape(ident), text or ""))


def strategy_of(row):
    """The model's strategy line when the answer holds one (the rerun's top-level key, on the reply or the row)."""
    reply = row.get("reply") if isinstance(row.get("reply"), dict) else {}
    for value in (reply.get("strategy"), row.get("strategy")):
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def give_hold(entry, pid, own, red, trades):
    """[(template key, values)]: Python's give and hold from the model's own stance, wording and trades, held against
    the advised party's own position on record. Only for an entry with a model stance; a position id is named only
    when the model cited it."""
    stance = entry.get("stance")
    if stance not in STANCES:
        return []
    reasons = [r for r in entry.get("reasons") or [] if isinstance(r, str)]
    cited = [p["id"] for p in own if p["id"] in reasons]
    out = []
    if stance == "accept":
        out.append(("accept", {}))
    else:
        if not own:
            out.append(("no_position", {}))
        elif cited:
            out.append(("hold_cited", {"ids": ", ".join(cited)}))
        else:
            out.append(("hold_uncited", {}))
        if stance == "counter":
            out.append(("wording", {"wording": entry["wording"]}) if entry.get("wording") else ("no_wording", {}))
    for t in trades:
        if t.get("give") == pid:
            out.append(("trade_give", {"other": t.get("get")}))
        if t.get("get") == pid:
            out.append(("trade_get", {"other": t.get("give")}))
    if pid in red:
        out.append(("red_line", {}))
    return out


def gate_view(row, clean, raw):
    """(the reply the quote gate reads, {proposal id: how its quote was taken}). An answer Python's position checks
    ran over (`position_checks` on the row) is gated on the model's RAW quote (from the saved records); without the
    records an on_record entry's quote, which Python filled, is withheld. Any other answer is gated as delivered."""
    if not isinstance(row.get("position_checks"), dict):
        return clean, {pid: "delivered" for pid in clean["proposals"]}
    view, how = copy.deepcopy(clean), {}
    for pid, e in view["proposals"].items():
        if raw is not None:
            q = (raw.get(pid) or {}).get("basis_quote")
            if isinstance(q, str) and q.strip():
                e["basis_quote"] = q.strip()
            else:
                e.pop("basis_quote", None)
            how[pid] = "raw"
        elif e.get("basis", ON_RECORD) == ON_RECORD:
            e.pop("basis_quote", None)
            how[pid] = "withheld"
        else:
            how[pid] = "delivered"
    return view, how


def proposal_rows(item):
    """[(proposal id, article id, number, article title, text)] in the document's order: every proposal of the item."""
    titles = {a["id"]: a.get("title", "") for a in item.get("articles") or []}
    texts = {p["id"]: p["text"] for a in item.get("articles") or [] for p in a.get("proposals") or []}
    import neg_position_checks as npc
    return [(pid, art, n, titles.get(art, ""), texts.get(pid, "")) for pid, art, n in npc.proposals_of(item)]


def assemble(config, prompt, row, *, raw=None, arm=None):
    """The neg-advice-coherent-v1 record of one item. `raw`: {proposal id: entry as the model first wrote it}
    (raw_entries) when the saved records are given, else None. Refused (ValueError) for a game item."""
    import neg_advice_docx as nd
    import neg_position_checks as npc
    import neg_quote_gate
    item = prompt["item"]
    if item.get("game"):
        raise ValueError("item %s is a game; it has no document to assemble" % item.get("item_id"))
    persona = (item.get("persona") or {}).get("id")
    reply = row.get("reply")
    readable = isinstance(reply, dict)
    given = set(reply["proposals"]) if readable and isinstance(reply.get("proposals"), dict) else set()
    known = [pid for pid, *_ in proposal_rows(item)]
    clean, malformed = nd.sanitise(reply, set(known)) if readable else (
        {"proposals": {}, "trades": [], "approach": [], "alignment": {}, "state": {}}, [])
    pc = row.get("position_checks") if isinstance(row.get("position_checks"), dict) else None
    flags = (pc or {}).get("flags") or []
    dropped = {f.get("proposal") for f in flags if isinstance(f, dict) and f.get("rule") == "unsupported"}
    red_withdrawn = {f.get("proposal") for f in flags if isinstance(f, dict) and f.get("rule") == "red_line"}
    conflict_model = (pc or {}).get("conflict_model") or {}
    audits = row.get("audit") if isinstance(row.get("audit"), dict) else {}
    red = npc.red_line_proposals(item)
    red_ids = npc.red_line_ids(item)
    texts = _texts(item)
    trades = clean["trades"]
    view, how = gate_view(row, clean, raw) if readable else (clean, {})
    gates = nd.held_back(row, neg_quote_gate.gate_reply(config, prompt, view)) if readable else {}
    strategy = strategy_of(row) if readable else None
    # A marked answer (neg_advisor_marked.py): Python's marks and the whole reply beside each entry, and no give and
    # hold, since Python adds marks to that form and nothing else.
    marked = isinstance(row.get("marks"), dict)
    proposals = []
    for pid, art, n, title, text in proposal_rows(item):
        own = npc.own_positions(item, art, n)
        entry = clean["proposals"].get(pid)
        if not readable:
            status = UNREAD
        elif entry is not None:
            if entry.get("stance") in STANCES:
                status = ADVICE
            elif pid in red_withdrawn:
                status = RED_LINE_WITHDRAWN
            else:
                status = NO_STANCE
        elif pid in given:
            status = MALFORMED
        elif pid in dropped:
            status = DROPPED
        else:
            status = NO_ENTRY
        rec = {"id": pid, "article": art, "article_title": title, "text": text, "status": status,
               "red_line": pid in red,
               "record": [{"id": p["id"], "round": p.get("round"), "quote": p.get("quote", ""),
                           "red_line": p["id"] in red_ids} for p in own]}
        if marked:
            rec["marks"], rec["raw_reply"] = row["marks"].get(pid) or [], (row.get("raw") or {}).get(pid)
        if entry is not None:
            reasons = [r for r in entry.get("reasons") or [] if isinstance(r, str)]
            rec["entry"] = {k: entry[k] for k in ("stance", "conflict", "wording", "rationale", "basis",
                                                  "basis_quote", "changes") if k in entry}
            rec["entry"]["reasons"] = reasons
            if pid in conflict_model:
                rec["model_conflict"] = conflict_model[pid]
            if isinstance(entry.get("from"), dict):
                rec["from"] = dict(entry["from"])
            rec["give_hold"] = (give_hold(entry, pid, own, red, trades)
                                if status == ADVICE and not marked else [])
            own_ids = {p["id"] for p in own}
            links = []
            for rid in reasons:
                kind = texts.get(rid, (None,))[0]
                if rid in own_ids:
                    links.append({"id": rid, "kind": "position", "by": BY_MODEL})
                elif kind == "position":
                    party = next((p["party"] for p in item.get("positions") or [] if p["id"] == rid), "?")
                    links.append({"id": rid, "kind": "position_other", "party": party, "by": BY_MODEL})
                elif kind == "passage":
                    links.append({"id": rid, "kind": "passage", "text": texts[rid][1], "by": BY_MODEL,
                                  "outside_article": texts[rid][2] != art})
                elif kind == "proposal":
                    links.append({"id": rid, "kind": "proposal", "by": BY_MODEL})
                else:
                    links.append({"id": rid, "kind": "unknown", "by": BY_MODEL})
            for p in own:
                if p["id"] not in reasons:
                    links.append({"id": p["id"], "kind": "position", "by": BY_PYTHON})
            rec["links"] = links
            q = entry.get("basis_quote")
            raw_q = (raw or {}).get(pid, {}).get("basis_quote") if raw is not None else None
            raw_q = raw_q.strip() if isinstance(raw_q, str) and raw_q.strip() else None
            if pc is not None and entry.get("basis", ON_RECORD) == ON_RECORD and q:
                rec["quote"] = {"text": q, "by": BY_PYTHON, "model_quote": raw_q,
                                "model_quote_found_at": found_at(raw_q, item) if raw_q else []}
            elif q:
                rec["quote"] = {"text": q, "by": BY_MODEL, "found_at": found_at(q, item)}
            # The model's own quote: as delivered when Python's checks did not run or could not have filled it
            # (basis other than on_record), else the raw quote from the saved records, else unknown.
            filled_basis = pc is not None and entry.get("basis", ON_RECORD) == ON_RECORD
            if pc is not None and raw is not None:
                rec["model_quote"], rec["model_quote_known"] = raw_q, True
            elif not filled_basis:
                rec["model_quote"], rec["model_quote_known"] = q, True
            else:
                rec["model_quote"], rec["model_quote_known"] = None, False
            rat = entry.get("rationale")
            rec["rationale_names_cited"] = (any(_names(rat, r) for r in reasons) if rat else None)
            g = gates.get(pid) or {}
            rec["gate"] = {"passed": bool(g.get("passed")) and status == ADVICE, "reason": g.get("reason"),
                           "quote_from": how.get(pid)}
        audit = audits.get(pid)
        if isinstance(audit, str) and audit:
            rec["audit"] = audit
        if status in (DROPPED, RED_LINE_WITHDRAWN):
            rec["raw"] = (raw or {}).get(pid) if raw is not None else None
        proposals.append(rec)
    withdrawn = [p["id"] for p in proposals if p["status"] in (DROPPED, RED_LINE_WITHDRAWN)]
    stances = [p.get("entry", {}).get("stance") for p in proposals if p["status"] == ADVICE]
    summary = None if strategy else {
        "accept": stances.count("accept"), "reject": stances.count("reject"), "counter": stances.count("counter"),
        "none": len(proposals) - len(stances), "total": len(proposals),
        "red_lines": [p["id"] for p in proposals if p["red_line"]],
        "trades": ["%s for %s" % (t["give"], t["get"]) for t in trades], "approach": list(clean["approach"])}
    by_model = sum(1 for p in proposals for l in p.get("links") or [] if l["by"] == BY_MODEL)
    by_python = sum(1 for p in proposals for l in p.get("links") or [] if l["by"] == BY_PYTHON) + \
        sum(1 for p in proposals if (p.get("quote") or {}).get("by") == BY_PYTHON)
    completeness = {
        "proposals": len(proposals), "advice": len(stances), "withdrawn": len(withdrawn),
        "no_entry": sum(1 for p in proposals if p["status"] == NO_ENTRY),
        "no_stance": sum(1 for p in proposals if p["status"] == NO_STANCE),
        "malformed": sum(1 for p in proposals if p["status"] == MALFORMED),
        "rationale": sum(1 for p in proposals if (p.get("entry") or {}).get("rationale")),
        "by_model": by_model, "by_python": by_python,
        "article_links": len(proposals)}
    return {
        "schema": SCHEMA, "item_id": item["item_id"], "arm": arm, "group": prompt.get("group"), "persona": persona,
        "round": item.get("round"), "readable": readable, "records_given": raw is not None,
        "position_checks": pc is not None,
        "strategy": ({"by": BY_MODEL, "text": strategy} if strategy else {"by": BY_PYTHON, "summary": summary}),
        "strategy_names_withdrawn": sum(1 for w in withdrawn if strategy and _names(strategy, w)),
        "proposals": proposals, "malformed": [(h, w, r) for h, w, r in malformed],
        "closing": {"trades": trades, "approach": clean["approach"], "alignment": clean["alignment"],
                    "state": clean["state"]},
        "completeness": completeness}


# ---------------------------------------------------------------------------
# the text views


def strategy_lines(record):
    """[(heading, [lines])] of the strategy part: the model's line with its mark, or Python's summary."""
    s = record["strategy"]
    if s["by"] == BY_MODEL:
        return _t("Strategy"), [s["text"], _t(MARK["strategy_model"])]
    m = s["summary"]
    lines = [_t(MARK["strategy_python"]),
             _t("Labels counted: accept {accept}, reject {reject}, counter {counter}; no stance {none} of {total} "
                "proposals.", **{k: m[k] for k in ("accept", "reject", "counter", "none", "total")})]
    if m["red_lines"]:
        lines.append(_t("Red lines of yours on record apply to: {ids}.", ids=", ".join(m["red_lines"])))
    if m["trades"]:
        lines.append(_t("Trades the model suggested: {trades}.", trades="; ".join(m["trades"])))
    if m["approach"]:
        lines.append(_t("Parties the model named to approach: {ids}.", ids=", ".join(m["approach"])))
    return _t("Summary computed by Python from the labels"), lines


def record_lines(p):
    """The positions on record of a proposal, marked as record and as no advice; never a stance."""
    if not p["record"]:
        return [_t(MARK["record_none"])]
    return [_t(MARK["record_red" if r["red_line"] else "record_own"], id=r["id"], round=r["round"], quote=r["quote"])
            for r in p["record"]]


def entry_lines(p):
    """The assembled lines of one proposal (everything below its heading), each saying who supplied it."""
    lines = _marks(p) + [
             _t("Status: {status}.", status=_t(STATUS_TEXT[p["status"]])),
             _t(MARK["article"], id=p["article"], title=p["article_title"]),
             _t("Proposal text, as on record: {text}", text=p["text"])]
    e = p.get("entry")
    if e is None or p["status"] in NOT_ADVICE:
        if p["status"] in (DROPPED, RED_LINE_WITHDRAWN):
            if p.get("raw") is not None:
                import neg_advice_docx as nd
                lines.append(_t("As the model first wrote it, before the check withdrew it: {text}",
                                text=nd._raw(p["raw"])))
            elif p["status"] == DROPPED:
                lines.append(_t("The saved reply records were not given, so the entry as first written is not shown."))
        return lines + record_lines(p) + _audit_lines(p)
    lines.append(_t(MARK["stance"], stance=localization.label(e.get("stance") or "-"),
                    conflict=localization.label(e.get("conflict") or "-")))
    if p.get("model_conflict"):
        lines.append(_t("Conflict label set by Python to {label}; the model wrote {model}.",
                        label=localization.label(e.get("conflict") or "-"),
                        model=localization.label(p["model_conflict"])))
    if p.get("give_hold"):
        lines.append(_t(MARK["give_hold"]))
        lines.extend("  - " + _t(GIVE_HOLD[k], **v) for k, v in p["give_hold"])
    lines.append(_t("Why, as the model gave it: {text}", text=e["rationale"]) if e.get("rationale")
                 else _t("Why: the model wrote no reasoning."))
    for link in p.get("links") or []:
        if link["kind"] == "position":
            lines.append(_t(MARK["cited" if link["by"] == BY_MODEL else "found"], id=link["id"]))
        elif link["kind"] == "position_other":
            lines.append(_t(MARK["cited_other"], id=link["id"], party=link["party"]))
        elif link["kind"] == "passage":
            lines.append(_t(MARK["passage"], id=link["id"], text=link["text"]))
            if link["outside_article"]:
                lines.append(_t("This passage is outside the proposal's article (flagged, not removed)."))
        elif link["kind"] == "proposal":
            lines.append(_t(MARK["cited"], id=link["id"]))
        else:
            lines.append(_t("Id {id}: cited by the model, not found in this document.", id=link["id"]))
    q = p.get("quote")
    if q and q["by"] == BY_PYTHON:
        lines.append(_t(MARK["filled"], quote=q["text"]))
        if q.get("model_quote"):
            lines.append(_t("The model's own quote, from its saved reply: \"{quote}\"", quote=q["model_quote"]))
    elif q:
        lines.append(_t(MARK["quote_found"], quote=q["text"], ids=", ".join(q["found_at"])) if q["found_at"]
                     else _t(MARK["quote_not_found"], quote=q["text"]))
    if p.get("rationale_names_cited") is not None:
        lines.append(_t("The rationale names an id it also cites: {answer}.",
                        answer=_t("yes" if p["rationale_names_cited"] else "no")))
    if p.get("from"):
        lines.append(_t("Labels taken from: {sources}.",
                        sources=", ".join("%s %s" % (k, v) for k, v in sorted(p["from"].items()))))
    return lines + _audit_lines(p)


def _marks(p, loud_only=False):
    """Python's marks on one proposal (a marked answer's record only)."""
    if not p.get("marks"):
        return []
    import neg_advisor_marked
    return neg_advisor_marked.mark_lines(p["marks"], loud_only)


def _fenced(raw):
    """A whole reply in a Markdown fence longer than any run of backticks in it."""
    fence = "`" * max([3] + [len(r) + 1 for r in re.findall(r"`+", raw)])
    return [fence, raw, fence]


def _audit_lines(p):
    return ([_t("Second model's audit of this advice: {label}.", label=localization.label(p["audit"]))]
            if p.get("audit") else [])


def closing_lines(record):
    c = record["closing"]
    out = []
    if c["trades"]:
        out.append(_t("Trades suggested") + ": " + " ".join(_t("Give {give} for {get}.", give=t["give"], get=t["get"])
                                                            for t in c["trades"]))
    if c["approach"]:
        out.append(_t("Parties to approach first: {ids}.", ids=", ".join(c["approach"])))
    for aid, a in sorted(c["alignment"].items()):
        out.append(_t("Alignment on article {id}", id=aid) + ": " + _t(
            "Aligned: {aligned}. Opposed: {opposed}.", aligned=", ".join(a.get("aligned") or []) or _t("(none)"),
            opposed=", ".join(a.get("opposed") or []) or _t("(none)")))
    for aid, state in sorted(c["state"].items()):
        out.append(_t("State of article {id}: {state}.", id=aid, state=localization.label(state)))
    return out


def completeness_line(record):
    return _t("Completeness: {proposals} proposals; advice {advice}; withdrawn {withdrawn}; no entry {no_entry}; "
              "with reasoning {rationale}; links cited by the model {by_model}; links found by Python {by_python}.",
              **{k: record["completeness"][k] for k in ("proposals", "advice", "withdrawn", "no_entry", "rationale",
                                                        "by_model", "by_python")})


def _proposal_head(p):
    return _t("Proposal {id}, article {article}: {title}", id=p["id"], article=p["article"], title=p["article_title"])


def _bullets(lines):
    """Markdown list lines: a give-and-hold line ("  - ...") is already a nested item."""
    return [l if l.startswith("  - ") else "- " + l for l in lines]


@localization.presentation
def render_md(record):
    """The full assembled document as Markdown."""
    import finding_record
    out = ["# " + _t("Negotiation advice, assembled: {item}", item=record["item_id"]), ""]
    if record.get("arm"):
        out.append(_t("Arm: {arm}.", arm=record["arm"]))
    out += [_t("Advice for {persona}, round {round}.", persona=record["persona"] or "?", round=record["round"]),
            "", _t("Every line says who supplied it: the model, Python, or the record of the document."), ""]
    loud = [line for p in record["proposals"] for line in _marks(p, loud_only=True)]
    if loud:
        import neg_advice_docx as nd
        out += ["## " + nd.marked_heading("loud"), ""] + ["**%s**" % line for line in loud] + [""]
    if not record["readable"]:
        out += [_t("The advice reply could not be read, so no advice is shown."), ""]
    head, lines = strategy_lines(record)
    out += ["## " + head, ""] + lines + [""]
    out += ["## " + _t("Proposals"), ""]
    apart = []
    for p in record["proposals"]:
        if p["status"] in NOT_ADVICE:
            apart.append(p)
            continue
        if "marks" in p:   # a marked answer: several lines of free text stay inside their list item
            out += ["### " + _proposal_head(p), ""] + _bullets(l.replace("\n", "\n  ") for l in entry_lines(p)) + [""]
            if p["raw_reply"] is not None:
                import neg_advice_docx as nd
                out += [nd.marked_heading("one", id=p["id"]), ""] + _fenced(p["raw_reply"]) + [""]
            continue
        out += ["### " + _proposal_head(p), ""] + _bullets(entry_lines(p)) + [""]
    if apart or record["malformed"]:
        out += ["## " + _t("Withdrawn or set aside: not advice"), "", finding_record.MODEL_FINDING_MARK, ""]
        for p in apart:
            out += ["### " + _proposal_head(p), ""] + _bullets(entry_lines(p)) + [""]
        import neg_advice_docx as nd
        for (h, hv), (w, wv), raw in record["malformed"]:
            out += ["### " + _t(h, **hv), "", "- " + _t("Why it is set apart: {why}", why=_t(w, **wv)),
                    "- " + _t("As the model gave it: {text}", text=nd._raw(raw)), ""]
    closing = closing_lines(record)
    if closing:
        out += ["## " + _t("Rest of the reply, written by the model"), "", finding_record.MODEL_FINDING_MARK, ""]
        out += ["- " + l for l in closing] + [""]
    out += [completeness_line(record), ""]
    return "\n".join(out)


@localization.presentation
def render_model_only_md(record):
    """The reader version: only what the model wrote (strategy when written, stance, conflict as the model wrote it,
    wording, rationale, reasons, the model's own quote, trades and parties to approach). No arm name, no Python give
    and hold, passage text, summary or status."""
    out = ["# " + _t("Model-written advice only: {item}", item=record["item_id"]), "",
           _t("Advice for {persona}, round {round}.", persona=record["persona"] or "?", round=record["round"]), "",
           _t("Only what the model wrote is shown here; nothing Python computed or looked up."), ""]
    if not record["readable"]:
        out += [_t("The advice reply could not be read, so no advice is shown."), ""]
    s = record["strategy"]
    out += [(_t("Strategy, as the model wrote it: {text}", text=s["text"]) if s["by"] == BY_MODEL
             else _t("The model wrote no strategy line.")), ""]
    for p in record["proposals"]:
        out += ["## " + _t("Proposal {id}", id=p["id"]), ""]
        e = p.get("entry")
        if e is None or p["status"] in (DROPPED, MALFORMED):
            out += [_t("No entry."), ""]
            continue
        conflict = p.get("model_conflict") or e.get("conflict") or "-"
        lines = [_t("Stance: {stance}. Conflict with your position: {conflict}.",
                    stance=localization.label(e.get("stance") or "-"), conflict=localization.label(conflict))]
        if e.get("wording"):
            lines.append(_t("Suggested wording: {wording}", wording=e["wording"]))
        if e.get("rationale"):
            lines.append(_t("Reasoning, as the model gave it: {text}", text=e["rationale"]))
        if e.get("reasons"):
            lines.append(_t("Passages and positions cited: {ids}.", ids=", ".join(e["reasons"])))
        if p.get("model_quote_known"):
            if p.get("model_quote"):
                lines.append(_t("Quote: \"{quote}\"", quote=p["model_quote"]))
        else:
            lines.append(_t("The model's own quote is not available here."))
        out += ["- " + l for l in lines] + [""]
    c = record["closing"]
    if c["trades"]:
        out += ["## " + _t("Trades suggested"), ""] + [
            "- " + _t("Give {give} for {get}.", give=t["give"], get=t["get"]) for t in c["trades"]] + [""]
    if c["approach"]:
        out += [_t("Parties to approach first: {ids}.", ids=", ".join(c["approach"])), ""]
    return "\n".join(out)


# ---------------------------------------------------------------------------
# the Word view: a wrapper of scripts/neg_advice_docx.py (that module and check 837 unchanged)


def docx_builder_class():
    """AssembledAdviceDocxBuilder, made on first use so the Markdown views never need python-docx."""
    import docx_builder
    import finding_record
    import neg_advice_docx as nd

    class AssembledAdviceDocxBuilder(nd.NegAdviceDocxBuilder):
        """The draft of neg_advice_docx laid out from the assembled record: the strategy part after the head line;
        a checked entry (its MODEL-WRITTEN quote passed the gate) is a margin comment with the assembled lines, a
        tracked change only for a counter with its own wording (neg_advice_docx._is_change, unchanged); every other
        advice entry stands apart with the mark; withdrawn entries apart as not advice."""

        def __init__(self, *, config, prompt, row, record):
            super().__init__(config=config, prompt=prompt, row=row)
            self.record = record
            self.counts.update(withdrawn=0)

        def _assembled_proposal(self, proposal, p):
            para = self.doc.add_paragraph()
            pe = para._p
            docx_builder._apply_para_direction(pe, proposal["text"])
            pe.append(self._make_run("%s: " % proposal["id"]))
            checked = bool(p.get("gate", {}).get("passed"))
            entry = p.get("entry")
            if not (checked and entry):
                pe.append(self._make_run(proposal["text"]))
                self._bold(_marks(p, loud_only=True))
                return
            change = nd._is_change(entry, checked)
            mark = nd.QUOTE_CHECKED_MARK if change else nd.QUOTE_CHECKED_COMMENT_MARK
            body = "\n".join([_t(mark), _proposal_head(p)] + entry_lines(p))
            cid = self._new_comment(body, nd.PROVENANCE)
            self.counts["comments"] += 1
            pe.append(self._make_comment_range_start(cid))
            if change:
                pe.append(self._make_del_run(proposal["text"], nd.PROVENANCE))
                pe.append(self._make_ins_run(entry["wording"], nd.PROVENANCE))
                self.counts["tracked_changes"] += 1
            else:
                pe.append(self._make_run(proposal["text"]))
            pe.append(self._make_comment_range_end(cid))
            pe.append(self._make_comment_reference(cid))
            self._bold(_marks(p, loud_only=True))

        @localization.presentation
        def build(self, output_path):
            rec, item = self.record, self.item
            self.title = _t("Negotiation advice draft: {item}", item=item["item_id"])
            self._add_title()
            self._plain(_t("Advice for {persona}, round {round}.", persona=rec["persona"] or "?", round=rec["round"]))
            self._plain(_t("Every line says who supplied it: the model, Python, or the record of the document."),
                        italic=True)
            self._loud_section()
            self._ensure_comments_part()
            head, lines = strategy_lines(rec)
            self._add_header(head)
            for line in lines:
                self._plain(line)
            self._add_header(_t("Draft text with the advice's tracked changes"))
            self._plain(_t("Only a counter-proposal with its own wording, whose quote Python found in the document, is "
                           "a tracked change. Every other piece of advice is a comment, or is listed apart below."),
                        italic=True)
            self._plain(_t("A quote Python filled from your position on record never makes advice checked: the check "
                           "reads the model's own quote."), italic=True)
            if not rec["readable"]:
                self.counts["unread"] = True
                self._plain(_t("The advice reply could not be read, so no advice is shown."))
            by_id = {p["id"]: p for p in rec["proposals"]}
            for art in item.get("articles") or []:
                self._add_header(_t("Article {id}: {title}", id=art["id"], title=art.get("title", "")))
                for para in art.get("paragraphs") or []:
                    self._plain("%s: %s" % (para["id"], para["text"]))
                if art.get("proposals"):
                    self._plain(_t("Proposals"), italic=True)
                for proposal in art.get("proposals") or []:
                    self._assembled_proposal(proposal, by_id.get(proposal["id"]) or {})
            self._add_header(_t("Advice a model wrote that Python did not check"))
            self._plain(_t("Nothing here is applied to the text above."), italic=True)
            missing = []
            for p in rec["proposals"]:
                if p["status"] == ADVICE and not p["gate"]["passed"]:
                    why = (_t("Its quote was filled by Python from your position on record, and the model's own "
                              "quote was not available, so Python did not check it.")
                           if p["gate"].get("quote_from") == "withheld" and p.get("quote", {}).get("by") == BY_PYTHON
                           else _t(nd.GATE_WORDS.get(p["gate"].get("reason"), "-")))
                    self._apart(_proposal_head(p), entry_lines(p) + [_t("Why Python did not check it: {why}", why=why)])
                elif p["status"] == NO_STANCE:
                    self._apart(_proposal_head(p), entry_lines(p))
                elif p["status"] == NO_ENTRY:
                    missing.append(p)
            self.counts["no_entry"] = len(missing)
            if missing:
                self._plain(_t("No advice was given on: {ids}.", ids=", ".join(p["id"] for p in missing)))
                for p in missing:
                    for line in _marks(p) + record_lines(p):
                        self._plain("%s: %s" % (p["id"], line))
            apart = [p for p in rec["proposals"] if p["status"] in (DROPPED, RED_LINE_WITHDRAWN)]
            if apart or rec["malformed"]:
                self._add_header(_t("Withdrawn or set aside: not advice"))
                for p in apart:
                    self.counts["withdrawn"] += 1
                    self._apart(_proposal_head(p), entry_lines(p))
                for (h, hv), (w, wv), raw in rec["malformed"]:
                    self.counts["malformed"] += 1
                    self._apart(_t(h, **hv), [_t("Why it is set apart: {why}", why=_t(w, **wv)),
                                              _t("As the model gave it: {text}", text=nd._raw(raw))])
            closing = closing_lines(rec)
            if closing:
                self._apart(_t("Rest of the reply, written by the model"), closing)
            self._plain(completeness_line(rec), italic=True)
            self._whole_replies()
            self._flush_comments()
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            self.doc.save(str(output_path))
            return output_path

    return AssembledAdviceDocxBuilder


def render_docx(config, prompt, row, record, out, *, output_language="en"):
    """Write the Word view of one assembled record; returns its counts."""
    cls = docx_builder_class()
    builder = cls(config=config, prompt=prompt, row=row, record=record)
    builder.build(Path(out), output_language=output_language)
    return dict(builder.counts)


def main(argv=None):
    import argparse
    import neg_advice_docx as nd
    ap = argparse.ArgumentParser(description="Assemble one saved negotiation advice answer into one coherent document "
                                             "(Markdown, the model-only reader version, Word). No model, no score.")
    ap.add_argument("--prompts", required=True, type=Path)
    ap.add_argument("--answers", required=True, type=Path)
    ap.add_argument("--item", required=True)
    ap.add_argument("--group", default=nd.DEFAULT_GROUP)
    ap.add_argument("--pass-dir", type=Path, default=None, help="the pass folder of saved reply records (optional)")
    ap.add_argument("--out-dir", required=True, type=Path, help="a folder that does not exist yet")
    ap.add_argument("--output-language", default="en", choices=("en", "tr"))
    a = ap.parse_args(argv)
    try:
        config, prompt, row = nd.advice_inputs(json.loads(a.prompts.read_text(encoding="utf-8")),
                                               json.loads(a.answers.read_text(encoding="utf-8")), a.item, a.group)
    except nd.Refused as e:
        print(str(e), file=sys.stderr)
        return 2
    raw = raw_entries(read_pass(a.pass_dir), prompt["prompt_id"]) if a.pass_dir else None
    record = assemble(config, prompt, row, raw=raw)
    a.out_dir.mkdir(parents=True, exist_ok=False)
    for name, text in (("advice.md", render_md(record, output_language=a.output_language)),
                       ("advice_MODEL_ONLY.md", render_model_only_md(record, output_language=a.output_language))):
        with open(a.out_dir / name, "x", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print(json.dumps(render_docx(config, prompt, row, record, a.out_dir / "advice.docx",
                                 output_language=a.output_language), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
