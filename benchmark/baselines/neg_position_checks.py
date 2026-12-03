#!/usr/bin/env python3
"""The 'new Shimmer' checks of the negotiation advisor's system advice (D-1245; the two Fable reviews of attempt 3's
dev36 Shimmer answers). Python only, no model. Off unless the system_advice group of a prompts config declares
`position_checks: "on"`; absent or "off" changes nothing, byte for byte. Any other value, the key on another group,
the key "on" with the stepwise method, or "on" without the declared `advice.position_block` texts is refused when the
config is loaded (neg_advisor.check_decoding), before any prompt is built or any model is asked.

Fix 1 (the prompt): `position_block` renders, per proposal of the item, the advised party's own positions on it
(latest round first, a red line marked), the other parties' positions on it, or that it has none, by the plan's
`applicable` rule (a position naming the proposal, else one on its whole article), ids, rounds and parties only;
then the declared rule that a conflict is only against the party's own recorded position. Every text the block shows
besides ids, rounds and parties is declared in the config's `advice.position_block`.

Fixes 2 to 5 (after the model), `apply(text, item, audit=None, ask_again=None)` over one raw advice reply and its card:
  5 (json)      a reply that does not parse is repaired in its form only (code fences, a cut-off tail closed at the last
                complete element, trailing commas); failing that, one retry when `ask_again` is given;
  4 (unsupported, conflict_accept)
                an entry the internal check (the system audit) called `unsupported` is dropped, or asked once again
                when `ask_again` is given; an entry labelled conflict with the stance accept is flagged (kept);
  3 (ownership) a reason id naming a position that does not apply to the entry's proposal (another article, another
                proposal) is removed; an `on_record` entry (or one with no basis) whose party has its own position on
                the proposal gets that position's quote filled by lookup (the latest round), and without one its basis
                becomes `inferred`; an inferred entry whose quote is the proposal's own draft text, or a position
                that does not apply to the proposal, loses the quote; a conflict or no_conflict label with no own
                position on the proposal becomes not_stated; the advised party is removed from its own alignment lists;
  2 (red_line)  an `accept` on a proposal the advised party's red line applies to is withdrawn (Python cannot choose
                between reject and counter, so the stance is left out), and a trade giving such a proposal is
                removed. The entry's stance is then empty: the scorer reads it as no_stance, which counts as WRONG
                under rule 20 and is counted in side measure (g). The withdrawal never earns a point.
After a JSON retry replaced the reply, the audit taken on the unreadable original is not used: the retried reply is
audited once (kind "json_audit" of ask_again, recorded by the runner) and its unsupported entries are dropped with no
further retry (one retry per answer). The runner records per answer its extra model calls (retries plus re-audits)
beside the one advice call B1 and the cloud make.
Returns (reply, report): the reply in parse_advice's shape with no key added, the report with counts by rule and
the flags. Nothing reads a word for its meaning (WORDS-A): every decision is by ids, rounds, parties and exact
(NFC, white-space collapsed) text matching.
"""
from __future__ import annotations

import copy
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

SWITCH_KEY = "position_checks"
ON, OFF = "on", "off"
SWITCH_VALUES = (OFF, ON)
GROUP = "system_advice"
BLOCK_KEY = "position_block"
BLOCK_TEXTS = ("head", "own", "others", "no_own", "no_others", "red_line", "whole_article", "rule",
               "retry_json", "retry_unsupported")
# D-1249: the runner's two retries, each one call to the system advice model with the prompt and a declared note,
# its reply record under <pass>/RETRY_DIR (the pass folder keeps one record per prompt) and a measurement row of
# form RETRY_FORM; a retried entry is audited once more and kept only when that audit is not unsupported.
RETRY_DIR = "position_retries"
RETRY_FORM = "retry"
RETRY_JSON, RETRY_UNSUPPORTED, RETRY_AUDIT = "json", "unsupported", "unsupported_audit"
RETRY_JSON_AUDIT = "json_audit"      # Review B fix 1: the audit of a reply a JSON retry wrote
AUDIT_KINDS = (RETRY_AUDIT, RETRY_JSON_AUDIT)
RULES = ("json", "unsupported", "conflict_accept", "ownership", "red_line")
COUNTS = ("json_repaired", "json_retried", "json_unrepaired", "claims_dropped_unsupported", "claims_retried_unsupported",
          "conflict_accept_flagged", "reasons_removed", "quotes_refilled", "basis_set_inferred",
          "quotes_removed_draft", "quotes_removed_foreign", "conflict_set_not_stated", "alignment_self_removed",
          "red_line_accept_withdrawn", "red_line_trades_removed")
RULE_OF = {"json_repaired": "json", "json_retried": "json", "json_unrepaired": "json",
           "claims_dropped_unsupported": "unsupported", "claims_retried_unsupported": "unsupported",
           "conflict_accept_flagged": "conflict_accept",
           "reasons_removed": "ownership", "quotes_refilled": "ownership", "basis_set_inferred": "ownership",
           "quotes_removed_draft": "ownership", "quotes_removed_foreign": "ownership",
           "conflict_set_not_stated": "ownership", "alignment_self_removed": "ownership",
           "red_line_accept_withdrawn": "red_line", "red_line_trades_removed": "red_line"}
ON_RECORD, INFERRED = "on_record", "inferred"
POSITION_ID = re.compile(r"^POS-\d+$")
MIN_WORDS = 5   # neg_advisor.BASIS_QUOTE_MIN_WORDS, the plan's 5-gram


# ---------------------------------------------------------------------------
# the switch


def group_of(config, name=GROUP):
    for g in config.get("models") or []:
        if g.get("group") == name:
            return g
    return {}


def check_switch(config):
    """Refuse a declaration the checks cannot honour; return True when the checks are on."""
    for g in config.get("models") or []:
        if SWITCH_KEY not in g:
            continue
        if g.get("group") != GROUP:
            raise ValueError("group %s may not declare %s (on %s alone)" % (g.get("group"), SWITCH_KEY, GROUP))
        if g[SWITCH_KEY] not in SWITCH_VALUES:
            raise ValueError("%s is one of %s, not %r" % (SWITCH_KEY, ", ".join(SWITCH_VALUES), g[SWITCH_KEY]))
    on = group_of(config).get(SWITCH_KEY) == ON
    if on:
        if (group_of(config).get("method") or "plain") == "stepwise":
            raise ValueError("%s is on: the stepwise method asks its own questions and is refused with it" % SWITCH_KEY)
        block = (config.get("advice") or {}).get(BLOCK_KEY)
        if not isinstance(block, dict) or set(block) != set(BLOCK_TEXTS) or \
                not all(isinstance(block[k], str) and block[k].strip() for k in BLOCK_TEXTS):
            raise ValueError("%s is on: advice.%s declares exactly the texts %s"
                             % (SWITCH_KEY, BLOCK_KEY, ", ".join(BLOCK_TEXTS)))
        audit_group = group_of(config, "system_audit")
        if audit_group.get("decide_by") != "choice" or not (config.get("audit") or {}).get("choice_answers"):
            raise ValueError("%s is on: the system audit must be on, deciding by choice over its declared answers "
                             "(its verdicts drive the drop and the retries)" % SWITCH_KEY)
        if block["retry_unsupported"].count("{ids}") != 1 or "{" in block["retry_json"]:
            raise ValueError("%s is on: retry_unsupported fills {ids} once and retry_json fills no slot" % SWITCH_KEY)
    return on


def is_on(config, group=GROUP):
    """True only for the system_advice group of a config declaring the switch on."""
    return group == GROUP and group_of(config).get(SWITCH_KEY) == ON


# ---------------------------------------------------------------------------
# the record, by proposal


def proposals_of(item):
    """[(proposal id, article id, number)] in the excerpt's order; the number is the proposal's place in its
    article (1-based), the number a position names."""
    return [(p["id"], a["id"], n) for a in item.get("articles") or [] for n, p in enumerate(a["proposals"], 1)]


def applicable(positions, party, article, number):
    """The plan's rule (neg_advisor._applicable): the party's positions naming the proposal, else its positions
    on the whole article."""
    mine = [p for p in positions if p["party"] == party and p["article"] == article]
    specific = [p for p in mine if p.get("proposal") == number]
    return specific if specific else [p for p in mine if p.get("proposal") is None]


def _latest_first(rows):
    return sorted(rows, key=lambda p: (-(p.get("round") or 0), p["id"]))


def own_positions(item, article, number):
    return _latest_first(applicable(item.get("positions") or [], item["persona"]["id"], article, number))


def other_positions(item, article, number):
    persona = item["persona"]["id"]
    parties = [p["id"] for p in item.get("parties") or [] if p["id"] != persona]
    rows = [r for party in parties for r in applicable(item.get("positions") or [], party, article, number)]
    return _latest_first(rows)


def red_line_ids(item):
    persona = item["persona"]
    red = set()
    for r in persona.get("red_lines") or []:
        red.add(r if isinstance(r, str) else r.get("position"))
    return {p["id"] for p in item.get("positions") or [] if p["id"] in red and p["party"] == persona["id"]}


def red_line_proposals(item):
    red = red_line_ids(item)
    return {pid for pid, art, n in proposals_of(item) if any(p["id"] in red for p in own_positions(item, art, n))}


def position_applies(position, article, number):
    return position["article"] == article and position.get("proposal") in (None, number)


# ---------------------------------------------------------------------------
# fix 1: the position block of the prompt


def position_block(block, item):
    """The Python-built block: per proposal, YOUR positions (latest round first, red line marked) or none, then
    the OTHER parties' positions; ids, rounds and parties only, every other word from the declared texts."""
    red = red_line_ids(item)

    def line(p, number, own):
        mark = " " + block["red_line"] if p["id"] in red else ""
        whole = " " + block["whole_article"] if p.get("proposal") is None else ""
        who = "" if own else ", %s" % p["party"]
        return "  - %s%s%s, round %s%s" % (p["id"], mark, who, p["round"], whole)
    out = [block["head"]]
    for pid, art, n in proposals_of(item):
        own = own_positions(item, art, n)
        others = other_positions(item, art, n)
        out.append("%s (%s):" % (pid, art))
        if own:
            out.append("  " + block["own"])
            out.extend(line(p, n, True) for p in own)
        else:
            out.append("  " + block["no_own"])
        if others:
            out.append("  " + block["others"])
            out.extend(line(p, n, False) for p in others)
        else:
            out.append("  " + block["no_others"])
    out.append(block["rule"])
    return "\n".join(out) + "\n\n"


# ---------------------------------------------------------------------------
# fix 5: a reply that does not parse


def _strip_fences(text):
    t = text.strip()
    t = re.sub(r"^```[A-Za-z]*\s*", "", t)
    t = re.sub(r"\s*```\s*$", "", t)
    return t


def _closers(text):
    """(cut points, closing text at each): every point just after a closing bracket outside strings (the end of a
    complete element), with the brackets still open there. A partly written element is never kept."""
    stack, points, in_str, esc = [], [], False, False
    for i, ch in enumerate(text):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            stack.append("}")
        elif ch == "[":
            stack.append("]")
        elif ch in "}]":
            if not stack or stack[-1] != ch:
                return points
            stack.pop()
            points.append((i + 1, "".join(reversed(stack))))
    return points


def _outer(text):
    t = _strip_fences(text)
    return t[t.find("{"):] if "{" in t else ""


def whole_value(text):
    """The reply's outer object (from its first brace, fences removed) when it decodes as a dict, else None."""
    if not isinstance(text, str):
        return None
    t = _outer(text)
    if not t:
        return None
    try:
        value, _end = json.JSONDecoder().raw_decode(t)
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def repair_json(text, tries=400):
    """A JSON object read from a reply in its form only, or None: fences removed, trailing commas dropped, and a
    cut-off tail closed at the last complete element. Never adds a value the reply did not write."""
    if not isinstance(text, str) or "{" not in text:
        return None
    t = _strip_fences(text)
    t = t[t.find("{"):]
    t = re.sub(r",(\s*[}\]])", r"\1", t)
    try:
        value = json.loads(t)
        return value if isinstance(value, dict) else None
    except ValueError:
        pass
    for at, close in reversed(_closers(t)[-tries:]):
        head = t[:at].rstrip()
        head = re.sub(r",\s*$", "", head)
        # a dangling key ("key": "value" cut after the key string) cannot close: skip such points
        candidate = head + close
        try:
            value = json.loads(re.sub(r",(\s*[}\]])", r"\1", candidate))
        except ValueError:
            continue
        if isinstance(value, dict):
            return value
    return None


# ---------------------------------------------------------------------------
# fixes 2 to 5 after the model


def _norm(text):
    return " ".join(unicodedata.normalize("NFC", str(text or "")).split())


def remove_misplaced_reasons(e, positions, art, n, counts):
    """Position ids that do not apply to the entry's proposal leave its reasons."""
    kept = []
    for rid in e.get("reasons") or []:
        if POSITION_ID.match(rid) and (rid not in positions or not position_applies(positions[rid], art, n)):
            counts["reasons_removed"] += 1
            continue
        kept.append(rid)
    if kept != (e.get("reasons") or []):
        e["reasons"] = kept


def refill_quote(e, own, counts):
    """An on_record entry's quote is the advised party's latest applicable position, filled by lookup."""
    if e.get("basis_quote") != own[0]["quote"]:
        e["basis_quote"] = own[0]["quote"]
        counts["quotes_refilled"] += 1
    if "basis" not in e:
        e["basis"] = ON_RECORD


def remove_self_alignment(reply, persona, counts):
    """The advised party leaves its own alignment lists."""
    for entry in (reply.get("alignment") or {}).values():
        for side in ("aligned", "opposed"):
            if persona in entry.get(side, []):
                entry[side] = [p for p in entry[side] if p != persona]
                counts["alignment_self_removed"] += 1


def _overlaps(quote, text):
    """True when the quote holds the record's text, or lies inside it and has the basis line's fewest words
    (neg_advisor.BASIS_QUOTE_MIN_WORDS, so a few common words never match)."""
    if not (quote and text):
        return False
    return text in quote or (quote in text and len(quote.split()) >= MIN_WORDS)


def _new_counts():
    return {k: 0 for k in COUNTS}


def apply(text, item, audit=None, ask_again=None, parse=None):
    """(reply, report) of one advice reply under fixes 2 to 5. `audit`: {proposal id: supported | unsupported |
    cannot_tell | None}, the internal check's answers on the reply as the model wrote it. `ask_again(kind, detail)`
    is the one retry: kind "json" returns a new reply text, kind "unsupported" (detail the proposal id) returns a new
    entry dict or None. `parse` reads a reply text (neg_advisor.parse_advice by default)."""
    if parse is None:
        import neg_advisor as na
        parse = na.parse_advice
    counts, flags = _new_counts(), []
    retried_json = False
    reply = parse(text, item)
    if isinstance(text, str) and text.strip() and whole_value(text) is None:
        # The reply's outer object does not decode (a cut-off tail, a stray comma): the reader may have taken an
        # inner object for the reply, or nothing. Repair in form only, else one retry, else keep what it read.
        fixed = repair_json(text)
        mended = parse(json.dumps(fixed), item) if fixed is not None else None
        if mended is None and ask_again is not None:
            again = ask_again("json", None)
            if isinstance(again, str):
                counts["json_retried"] += 1
                fixed = whole_value(again) or repair_json(again)
                mended = parse(json.dumps(fixed), item) if fixed is not None else None
                if mended is not None:
                    # Review B fix 1: the original's audit is not this reply's; the retried reply's own audit
                    # (taken once by the runner) replaces it, and no second retry follows.
                    retried_json = True
                    audit = ask_again(RETRY_JSON_AUDIT, None)
                    audit = audit if isinstance(audit, dict) else {}
        elif mended is not None:
            counts["json_repaired"] += 1
        if mended is None:
            counts["json_unrepaired"] += 1
        else:
            reply = mended
    if reply is None or item.get("game"):
        return reply, {"counts": counts, "flags": flags, "changed": bool(counts["json_repaired"] or counts["json_retried"]),
                       "audit": {} if reply is None else dict(audit or {}), "conflict_model": {}}
    before = copy.deepcopy(reply)
    reply = copy.deepcopy(reply)
    persona = item["persona"]["id"]
    where = {pid: (art, n) for pid, art, n in proposals_of(item)}
    positions = {p["id"]: p for p in item.get("positions") or []}
    drafts = {p["id"]: p["text"] for a in item.get("articles") or [] for p in a["proposals"]}
    entries = reply["proposals"]

    # Review A fix 1: the audit as it stands after the retries (a retried entry keeps only its new verdict, a
    # dropped entry none), so the scorer's withhold reading sees the post-retry state.
    audit_after = dict(audit or {})

    # 4: an entry the internal check called unsupported is dropped, or asked once again
    for pid in sorted(entries):
        if (audit or {}).get(pid) != "unsupported":
            continue
        new = ask_again("unsupported", pid) if ask_again is not None and not retried_json else None
        if isinstance(new, dict) and new.get("id") == pid:
            entries[pid] = new
            label = ask_again(RETRY_AUDIT, pid)
            audit_after[pid] = label if isinstance(label, str) else None
            counts["claims_retried_unsupported"] += 1
        else:
            del entries[pid]
            audit_after.pop(pid, None)
            counts["claims_dropped_unsupported"] += 1
            flags.append({"rule": "unsupported", "proposal": pid})
    model_labels = {pid: e.get("conflict") for pid, e in entries.items()}

    # 3: ownership of reasons, quotes, basis and labels
    for pid, e in entries.items():
        art, n = where[pid]
        own = own_positions(item, art, n)
        remove_misplaced_reasons(e, positions, art, n, counts)
        # D-711: an entry that names no basis is held to the positions on record, as on_record is
        if e.get("basis", ON_RECORD) == ON_RECORD:
            if own:
                refill_quote(e, own, counts)
            else:
                e["basis"] = INFERRED
                counts["basis_set_inferred"] += 1
        if e.get("basis") == INFERRED and e.get("basis_quote"):
            # A quote is matched either way round: copied lines often carry the record's id prefix (a proposal or a
            # position line as the prompt shows it), so the record's text inside the quote counts as that text.
            q = _norm(e["basis_quote"])
            draft = _norm(drafts.get(pid))
            foreign = [p for p in positions.values() if _overlaps(q, _norm(p["quote"]))]
            if q and draft and _overlaps(q, draft):
                del e["basis_quote"]
                counts["quotes_removed_draft"] += 1
            elif foreign and not any(position_applies(p, art, n) for p in foreign):
                del e["basis_quote"]
                counts["quotes_removed_foreign"] += 1
        if e.get("conflict") in ("conflict", "no_conflict") and not own:
            e["conflict"] = "not_stated"
            counts["conflict_set_not_stated"] += 1
    remove_self_alignment(reply, persona, counts)

    # 2: the red line is never accepted and never traded
    red = red_line_proposals(item)
    for pid, e in entries.items():
        if pid in red and e.get("stance") == "accept":
            del e["stance"]
            counts["red_line_accept_withdrawn"] += 1
            flags.append({"rule": "red_line", "proposal": pid})
    trades = [t for t in reply.get("trades") or [] if t.get("give") not in red]
    counts["red_line_trades_removed"] += len(reply.get("trades") or []) - len(trades)
    reply["trades"] = trades

    # 4: a conflict label with the stance accept is flagged
    for pid, e in sorted(entries.items()):
        if e.get("conflict") == "conflict" and e.get("stance") == "accept":
            counts["conflict_accept_flagged"] += 1
            flags.append({"rule": "conflict_accept", "proposal": pid})
    changed = reply != before or bool(counts["json_repaired"] or counts["json_retried"])
    # Review A fix 2: the model's own conflict label of every entry Python relabelled, by the scorer's field name,
    # so a one-rule re-score of Shimmer and B1 stays possible.
    conflict_model = {pid: lab for pid, lab in model_labels.items()
                      if pid in entries and entries[pid].get("conflict") != lab}
    return reply, {"counts": counts, "flags": flags, "changed": changed, "audit": audit_after,
                   "conflict_model": conflict_model}


def rules_changed(counts):
    """{rule: True} for every rule whose counts show a change to the answer (a flag alone is no change)."""
    out = {r: False for r in RULES}
    for k, v in counts.items():
        if v and k not in ("conflict_accept_flagged", "json_unrepaired"):
            out[RULE_OF[k]] = True
    return out


# ---------------------------------------------------------------------------
# D-1249: the runner's retries (asked by neg_advisor.run, read again by neg_advisor.answers)


def json_retry_needed(text, item, parse=None):
    """True when a reply's outer object does not decode and the form repair gives no readable reply."""
    if parse is None:
        import neg_advisor as na
        parse = na.parse_advice
    if not isinstance(text, str) or not text.strip() or whole_value(text) is not None:
        return False
    fixed = repair_json(text)
    return fixed is None or parse(json.dumps(fixed), item) is None


def unsupported_ids(config, prompt, text, said):
    """The proposal ids whose audit, derived from the reply as written, answered unsupported (`said`: audit prompt
    id to the recorded answer text)."""
    import neg_advisor as na
    return [d["proposal_id"] for d in na.audit_prompts(config, prompt, text)
            if na.parse_audit(said.get(d["prompt_id"]), config) == "unsupported"]


def _retry_prompt(prompt, kind, user, **extra):
    import neg_advisor as na
    return dict(prompt, prompt_id="%s-retry-%s" % (prompt["prompt_id"], kind), user=user, user_sha256=na._sha(user),
                retry=kind, derived_from=prompt["prompt_id"], **extra)


def retry_prompts(config, prompts, said):
    """The retry asks of a pass: per system advice prompt with the switch on, one JSON retry when its reply cannot be
    read even after repair, else one retry naming every entry its audit called unsupported. `said`: prompt id to
    the recorded text (advice replies and audit answers)."""
    import neg_advisor as na
    block = config["advice"][BLOCK_KEY]
    out = []
    for p in prompts:
        if not is_on(config, p["group"]) or p["form"] != "advice":
            continue
        text = said.get(p["prompt_id"])
        if json_retry_needed(text, p["item"]):
            out.append(_retry_prompt(p, RETRY_JSON, p["user"] + "\n\n" + block["retry_json"]))
            continue
        ids = unsupported_ids(config, p, text, said)
        if ids:
            note = na._fill(block["retry_unsupported"], {"{ids}": ", ".join(ids)})
            out.append(_retry_prompt(p, RETRY_UNSUPPORTED, p["user"] + "\n\n" + note, proposal_ids=ids))
    return out


def retry_audit_prompts(config, asks, said):
    """One audit prompt per entry an unsupported retry wrote again, and (Review B fix 1) per entry of a reply a JSON
    retry wrote, each with its stance and conflict: every retried entry audited once."""
    import neg_advisor as na
    group = {g["group"]: g for g in config["models"]}["system_audit"]
    out = []
    for a in asks:
        reply = read_retry(said.get(a["prompt_id"]), a["item"]) or {"proposals": {}}
        if a["retry"] == RETRY_UNSUPPORTED:
            pids, kind = a["proposal_ids"], RETRY_AUDIT
        else:
            pids, kind = sorted(reply["proposals"]), RETRY_JSON_AUDIT
        for pid in pids:
            piece = reply["proposals"].get(pid)
            if not piece or "stance" not in piece or "conflict" not in piece:
                continue
            user = na.render_audit(config, a["item"], piece)
            out.append(dict(group, prompt_id="%s-audit-%s" % (a["prompt_id"], pid), form="audit", retry=kind,
                            item_id=a["item_id"], derived_from=a["prompt_id"], proposal_id=pid, user=user,
                            user_sha256=na._sha(user), max_new_tokens=config["audit"]["max_new_tokens"]))
    return out


def read_retry(text, item):
    """A retry's reply read as apply reads it: whole, else repaired in form; None when neither reads."""
    import neg_advisor as na
    fixed = whole_value(text) or repair_json(text)
    return na.parse_advice(json.dumps(fixed), item) if fixed is not None else None


def extra_calls(prompt_id, said):
    """Review B fix 3: the model calls one answer made beyond its one advice call (its retries and the re-audits of
    the retried entries), counted from the recorded retry prompt ids."""
    head = "%s-retry-" % prompt_id
    return sum(1 for k in said if k.startswith(head))


def saved_ask_again(config, prompt, said):
    """ask_again for answers(): the saved retry replies of one prompt, no model. A retried entry is returned only
    when its own audit was recorded and is not unsupported; otherwise None, and apply drops the entry."""
    import neg_advisor as na
    base = prompt["prompt_id"]

    def ask(kind, detail):
        if kind == RETRY_JSON:
            return said.get("%s-retry-%s" % (base, RETRY_JSON))
        if kind == RETRY_AUDIT:
            rid = "%s-retry-%s" % (base, RETRY_UNSUPPORTED)
            return na.parse_audit(said.get("%s-audit-%s" % (rid, detail)), config)
        if kind == RETRY_JSON_AUDIT:
            rid = "%s-retry-%s" % (base, RETRY_JSON)
            reply = read_retry(said.get(rid), prompt["item"]) or {"proposals": {}}
            return {pid: na.parse_audit(said.get("%s-audit-%s" % (rid, pid)), config) for pid in reply["proposals"]}
        rid = "%s-retry-%s" % (base, RETRY_UNSUPPORTED)
        reply = na.parse_advice(said.get(rid), prompt["item"])
        piece = (reply or {}).get("proposals", {}).get(detail)
        label = na.parse_audit(said.get("%s-audit-%s" % (rid, detail)), config)
        return piece if piece and label not in (None, "unsupported") else None
    return ask


BLOCK_FILE = HERE / "neg_position_block.json"


def block_texts(path=BLOCK_FILE):
    """The declared texts of the block and the retry notes (neg_position_block.json)."""
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if value.get("schema") != "neg-position-block-v1" or set(value.get("texts") or {}) != set(BLOCK_TEXTS):
        raise ValueError("not the position block texts (neg-position-block-v1, exactly %s)" % ", ".join(BLOCK_TEXTS))
    return value["texts"]


def with_switch(config, texts=None):
    """A copy of a prompts config with the system advice group's switch on and the declared block texts: the two
    changes D-1249 item 3 allows on a base config, nothing else."""
    out = copy.deepcopy(config)
    out["advice"][BLOCK_KEY] = dict(texts or block_texts())
    for g in out["models"]:
        if g["group"] == GROUP:
            g[SWITCH_KEY] = ON
    return out
