"""Quote-checked Shimmer on the causal sets (G-20261202-1245, D-1150, QUOTE-CHECKED-A): the quote gate's
counterpart for the causal engine's fields, and the composition through scripts/shimmer_system.py, which runs
benchmark/baselines/quote_read.build_quote_arm unchanged and held to its declared bytes.

The system arm S on a causal question is the causal engine's answer from the fields the model filled
(scripts/causal_engine.py, the plan's Shimmer way; the pipeline has no causal step). B1 is the bare model.
Per question, build_quote_arm decides:
  * S unreadable (the engine refused, or the reply did not parse): B1's label (the engine-refusal fallback);
  * S and B1 disagree: S's label when its fields pass the quote check below, else B1's label;
  * otherwise S's label.

The quote check (spans the model copied out of the question, checked in Python, no model):
  * CLadder: every stated quantity's probability `p` appears in the question text as a number (a percentage,
    read as p x 100, or a decimal from 0 to 1), to 4 decimal places. Variable names are the model's own and are
    not checked. No quantity (deterministic equations only): no checkable span, the check does not pass.
  * Corr2Cause: every variable name, every statement's `a`, `b` and `given` names, appear as words in the
    premise, and the hypothesis's `x` and `y` appear as words in the hypothesis text. No variable: does not pass.
A check that does not pass sends a disagreement to B1, never the reverse. Gold is never read here.

Usage (as a module): passes_cladder(fields, text), passes_corr2cause(fields, premise, hypothesis),
compose(system, b1, labels, passes), all pure Python.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

NUMBER = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)\s*(%?)")
WORD = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
PLACES = 4


def text_numbers(text: str) -> set:
    """Every number in the text as a probability: a percentage divided by 100, a bare number from 0 to 1 as is."""
    out = set()
    for digits, percent in NUMBER.findall(text or ""):
        value = float(digits)
        if percent:
            out.add(round(value / 100.0, PLACES))
        elif 0.0 <= value <= 1.0:
            out.add(round(value, PLACES))
    return out


def passes_cladder(fields, text: str) -> bool:
    if not isinstance(fields, dict):
        return False
    quantities = fields.get("quantities") or []
    if not isinstance(quantities, list) or not quantities:
        return False
    stated = text_numbers(text)
    for q in quantities:
        if not isinstance(q, dict):
            return False
        p = q.get("p")
        if isinstance(p, bool) or not isinstance(p, (int, float)):
            return False
        if round(float(p), PLACES) not in stated:
            return False
    return True


def _names(value) -> list:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        out = []
        for v in value:
            if isinstance(v, str):
                out.append(v)
            elif isinstance(v, dict) and isinstance(v.get("name"), str):
                out.append(v["name"])
            else:
                return [None]
        return out
    return [None]


def premise_words(text: str):
    """The words of a text, as the Corr2Cause check reads names (one place, so the proof can neutralise it)."""
    return set(WORD.findall(text or ""))


def passes_corr2cause(fields, premise: str, hypothesis: str) -> bool:
    if not isinstance(fields, dict):
        return False
    words = premise_words(premise)
    variables = _names(fields.get("variables"))
    if not variables or None in variables or any(v not in words for v in variables):
        return False
    for s in fields.get("statements") or []:
        if not isinstance(s, dict):
            return False
        named = _names(s.get("a")) + _names(s.get("b")) + _names(s.get("given") or [])
        if None in named or any(n not in words for n in named):
            return False
    hyp = fields.get("hypothesis")
    hyp_words = premise_words(hypothesis)
    if not isinstance(hyp, dict):
        return False
    for key in ("x", "y"):
        if not isinstance(hyp.get(key), str) or hyp[key] not in hyp_words:
            return False
    return True


def compose(system, b1, labels, passes, path=None):
    """(rows, counts, coverage) of quote-checked Shimmer on a causal set: shimmer_system.compose_rows, unchanged.
    `system` rows carry the engine's label, or a label outside `labels` (for example "refused") when it refused."""
    import shimmer_system
    return shimmer_system.compose_rows(system, b1, set(labels), passes, path=path)
