"""Executed proofs of benchmark/baselines/causal_quote_gate.py (G-20261202-1245): the causal quote check and the
composition through shimmer_system, on invented fixtures only (no item of either set, no model). Each proof:
neutralise, fail, restore, pass. Run: py -3.12 -X utf8 scripts/causal_quote_gate_checks.py"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "benchmark" / "baselines"))
import causal_quote_gate as g  # noqa: E402

CLAD_TEXT = ("Invented: for those who are not alpha, the probability of beta is 64%. "
             "For those who are alpha, the probability of beta is 0.25. Does alpha affect beta?")
CLAD_OK = {"quantities": [{"of": "B", "value": 1, "given": {"A": 0}, "p": 0.64},
                          {"of": "B", "value": 1, "given": {"A": 1}, "p": 0.25}]}
CLAD_BAD = {"quantities": [{"of": "B", "value": 1, "given": {"A": 0}, "p": 0.65}]}
C2C_PREMISE = "Invented: suppose there is a closed system of 3 variables, A, B and C. A correlates with B. B and C are independent given A."
C2C_HYP = "A directly causes B."
C2C_OK = {"variables": ["A", "B", "C"],
          "statements": [{"a": "A", "b": "B", "given": [], "independent": False},
                         {"a": "B", "b": "C", "given": ["A"], "independent": True}],
          "hypothesis": {"relation": "parent", "x": "A", "y": "B"}}
C2C_BAD = dict(C2C_OK, variables=["A", "B", "Z"])
LABELS = ("yes", "no")


def cases():
    out = []
    out.append(("cladder stated numbers pass", g.passes_cladder(CLAD_OK, CLAD_TEXT) is True))
    out.append(("cladder unstated number fails", g.passes_cladder(CLAD_BAD, CLAD_TEXT) is False))
    out.append(("cladder no quantity fails", g.passes_cladder({"quantities": []}, CLAD_TEXT) is False))
    out.append(("corr2cause named variables pass", g.passes_corr2cause(C2C_OK, C2C_PREMISE, C2C_HYP) is True))
    out.append(("corr2cause unnamed variable fails", g.passes_corr2cause(C2C_BAD, C2C_PREMISE, C2C_HYP) is False))
    import shimmer_system as ss
    item = ss.compose_item
    out.append(("disagree, passed: engine kept", item("yes", "no", True, LABELS) == "yes"))
    out.append(("disagree, not passed: B1 taken", item("yes", "no", False, LABELS) == "no"))
    out.append(("engine refused: B1 taken", item("refused", "no", False, LABELS) == "no"))
    out.append(("agree: engine label", item("no", "no", False, LABELS) == "no"))
    return out


def run_checks():
    first = cases()
    bad = [n for n, ok in first if not ok]
    if bad:
        return ("FAIL", "failed: " + ", ".join(bad))
    # neutralise the quote check: every number counts as stated, so the unstated-number case must fail
    saved = g.text_numbers
    g.text_numbers = lambda text: {round(x / 100.0, g.PLACES) for x in range(0, 101)}
    try:
        caught = [n for n, ok in cases() if not ok]
    finally:
        g.text_numbers = saved
    if caught != ["cladder unstated number fails"]:
        return ("FAIL", "neutralised number check: expected only the unstated-number case to be caught, got %s" % caught)
    # neutralise the word check only (the rest of passes_corr2cause runs unchanged): every name reads as present
    # in the premise and the hypothesis, so the unnamed-variable case must get through and be caught
    class Everything(set):
        def __contains__(self, _item):
            return True
    saved_words = g.premise_words
    g.premise_words = lambda text: Everything()
    try:
        caught2 = [n for n, ok in cases() if not ok]
    finally:
        g.premise_words = saved_words
    if caught2 != ["corr2cause unnamed variable fails"]:
        return ("FAIL", "neutralised word check: expected only the unnamed-variable case to be caught, got %s" % caught2)
    again = [n for n, ok in cases() if not ok]
    if again:
        return ("FAIL", "restore failed: " + ", ".join(again))
    return ("PASS", "%d cases; quote check and word check each neutralised (caught) and restored; composition "
                    "through shimmer_system.compose_item (quote_read.build_quote_arm by hash): kept, taken, "
                    "refusal fallback, agreement" % len(first))


if __name__ == "__main__":
    status, text = run_checks()
    print(status, text)
    sys.exit(0 if status == "PASS" else 1)
