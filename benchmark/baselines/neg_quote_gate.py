#!/usr/bin/env python3
"""The per-entry quote gate of quote-checked Shimmer in the negotiation advice form, attempt 4 (D-1150, D-1152;
docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B4). Python only, no model.

An entry of a Shimmer advice reply passes when its `basis_quote` is non-empty and, after one Unicode NFC and one
collapse of white space on both sides (no other change, no case folding), is a substring of the item's source text as
rendered into that arm's prompt (neg_advisor.advice_source_text: the persona, the mandate, the positions on record,
the parties, the articles, the indexes, the trades and, for a retrieval group, its retrieved passages). When the arm
showed retrieved passages and the entry names one in `cites`, the cited id must be one of that proposal's passages and
the quote must lie in that passage. Anything else is "not checked". The gate checks that a quote is copied, not that it
supports the label (said beside every figure, B11).

Reasons: passed, empty_quote, not_in_source, cited_passage_unknown, not_in_cited_passage; and, for a proposal the reply
holds no entry for, no_entry. A `cites` on a prompt that showed no passages is recorded (`cites_without_passages`)
and changes nothing.
"""
from __future__ import annotations

import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

PASSED = "passed"
EMPTY_QUOTE = "empty_quote"
NOT_IN_SOURCE = "not_in_source"
CITED_UNKNOWN = "cited_passage_unknown"
NOT_IN_CITED = "not_in_cited_passage"
NO_ENTRY = "no_entry"
REASONS = (PASSED, EMPTY_QUOTE, NOT_IN_SOURCE, CITED_UNKNOWN, NOT_IN_CITED, NO_ENTRY)


def norm(text):
    """NFC, then runs of white space as one space; nothing else."""
    return " ".join(unicodedata.normalize("NFC", str(text or "")).split())


def check_entry(entry, source_text, passages=None):
    """{passed, reason, cites_without_passages} of one advice entry. `passages`: {passage id: text} of the entry's
    proposal when the arm showed retrieved passages, else None."""
    out = {"passed": False, "reason": None, "cites_without_passages": False}
    if entry is None:
        out["reason"] = NO_ENTRY
        return out
    quote = norm(entry.get("basis_quote"))
    cites = norm(entry.get("cites"))
    if not quote:
        out["reason"] = EMPTY_QUOTE
        return out
    if quote not in norm(source_text):
        out["reason"] = NOT_IN_SOURCE
        return out
    if cites:
        if passages is None:
            out["cites_without_passages"] = True
        elif cites not in passages:
            out["reason"] = CITED_UNKNOWN
            return out
        elif quote not in norm(passages[cites]):
            out["reason"] = NOT_IN_CITED
            return out
    out.update(passed=True, reason=PASSED)
    return out


def gate_reply(config, prompt, reply):
    """{proposal id: check_entry result} over every proposal of the prompt's item, read from the prompt's own config,
    item and group (the source text its arm was shown)."""
    import neg_advisor as na
    import neg_retrieval as nr
    item, group = prompt["item"], prompt["group"]
    source = na.advice_source_text(config, item, group)
    rec = nr.record(item, config["advice"]["retrieval"]) if na.retrieval_of(config, group) else None
    entries = (reply or {}).get("proposals") or {}
    return {pid: check_entry(entries.get(pid), source, None if rec is None else nr.passages_by_id(rec, pid))
            for pid in na.proposal_ids_in_order(item)}


def counts(results):
    """{entries, passed, not_checked, by reason, cites_without_passages} over gate results."""
    c = {"entries": 0, "passed": 0, "not_checked": 0, "cites_without_passages": 0}
    by = {r: 0 for r in REASONS}
    for r in results:
        c["entries"] += 1
        c["passed" if r["passed"] else "not_checked"] += 1
        by[r["reason"]] += 1
        c["cites_without_passages"] += r["cites_without_passages"]
    c["by_reason"] = by
    return c
