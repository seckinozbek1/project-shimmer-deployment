#!/usr/bin/env python3
"""Checks 713 and 714 (beta items 46 and 65, issues #313 and #190): the masking layer's matcher and the
sensitive mode's own switch, on invented fixtures only (no model, no network, no real personal data).

713 (forms the matcher missed, #190): a span written with HTML entities (`A&amp;B` for `A&B`, named or
    numeric) and digits of another script against ASCII digits are found and scrubbed, and counted by the
    post-apply grep, in either direction; an unrelated text is left alone; scrub is one linear pass.
714 (sensitive mode, #313): the layer ships inactive, no engine default floor exists (an empty rule list scrubs
    nothing), and a declared span is scrubbed from a nested record and counted as present before and absent after.
Each proof runs as built (passes), neutralised (must fail), restored and again (passes).
"""
from __future__ import annotations

import contextlib
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from sensitivity_layer import scrub as sc  # noqa: E402
import sensitivity_layer as sl  # noqa: E402

# Invented values only. The digit-script fixtures are built from code points, not typed digits.
_ALT_DIGITS = "".join(chr(0x0660 + int(d)) for d in "4821")      # a four-digit number in another script
_SPAN_A = "Orbit&Pine Ltd"
_SPAN_B = "case 4821 filed"


PH = sc._REDACTION_PLACEHOLDER


def _pass(text, span):
    out, _counts = sc._scrub_one_pass(text, [{"span": span}])
    return out, _counts


@contextlib.contextmanager
def _without_variant_form():
    keep = sc._variant_form_regex
    sc._variant_form_regex = lambda span: None
    try:
        yield
    finally:
        sc._variant_form_regex = keep


def observe_entities():
    t1 = "see Orbit&amp;Pine Ltd and Orbit&#38;Pine Ltd and Orbit&Pine Ltd today"
    r1, _ = _pass(t1, _SPAN_A)
    r2, _ = _pass("see Orbit&Pine Ltd here", "Orbit&amp;Pine Ltd")
    r3, _ = _pass("Orbit and Pine Ltd stays", _SPAN_A)
    return (r1.count(PH), "Pine" in r1, r2.count(PH), "Pine" in r2, PH in r3, sc._count_span(t1, _SPAN_A) > 0)


def expected_entities():
    return (3, False, 1, False, False, True)


neutralise_entities = _without_variant_form


def observe_digits():
    t2 = "case %s filed; case 4821 filed; case 4822 filed" % _ALT_DIGITS
    r2, _ = _pass(t2, _SPAN_B)
    r3, _ = _pass("case 4821 filed", "case %s filed" % _ALT_DIGITS)
    return (r2.count(PH), "4822" in r2, r3.count(PH), sc._count_span(t2, _SPAN_B))


def expected_digits():
    return (2, True, 1, 2)


neutralise_digits = _without_variant_form


def _best_seconds(repeats):
    """The best of five timings of three passes over `repeats` copies of the fixture (perf_counter)."""
    text = ("&amp; 4821 " * repeats) + "end"
    best = float("inf")
    for _ in range(5):
        start = time.perf_counter()
        for _ in range(3):
            _pass(text, "A&B 4821 x")
        best = min(best, time.perf_counter() - start)
    return best


def observe_speed():
    """Linear in time, read as growth, not as a fixed limit, so a fast machine cannot hide a quadratic matcher
    (the 26 Nov general check on an A10 ran the quadratic neutralisation of a 4000-copy text under the old 5 s
    limit): four times the text must take under eight times as long (linear grows about four times, quadratic
    about sixteen), and the larger text stays under 5 s."""
    small, large = _best_seconds(500), _best_seconds(2000)
    return large / max(small, 1e-9) < 8.0 and large < 5.0


def expected_speed():
    return True


@contextlib.contextmanager
def neutralise_speed():
    import re
    keep = sc._variant_form_regex
    sc._variant_form_regex = lambda span: re.compile(r"(?:&amp;|\s|4821)+x")
    try:
        yield
    finally:
        sc._variant_form_regex = keep


def observe_mode():
    inactive = sl.LAYER_ACTIVE is False
    kept, _ = sc._scrub_one_pass("Orbit&Pine Ltd stays when nothing is declared", [])
    nested = {"a": ["Orbit&amp;Pine Ltd", {"b": "x Orbit&Pine Ltd y"}]}
    before = sc._count_span("Orbit&amp;Pine Ltd", _SPAN_A)
    after = sc._redact_obj(nested, [{"span": _SPAN_A}])
    return (inactive, "Orbit&Pine" in kept, before, "Pine" in str(after[0]))


def expected_mode():
    return (True, True, 1, False)


@contextlib.contextmanager
def neutralise_mode():
    keep = sl.LAYER_ACTIVE
    sl.LAYER_ACTIVE = True
    try:
        yield
    finally:
        sl.LAYER_ACTIVE = keep


GROUPS = {
    "713": ("entities", "digits", "speed"),
    "714": ("mode",),
}


def run_group(number):
    done = []
    for name in GROUPS[number]:
        space = globals()
        observe, expected, neutralise = space["observe_" + name], space["expected_" + name], space["neutralise_" + name]
        try:
            first = observe()
            with neutralise():
                try:
                    broken = observe()
                except Exception as exc:  # noqa: BLE001 - a neutralised proof may raise; that is its failure
                    broken = "raised %s" % type(exc).__name__
            again = observe()
        except Exception as exc:  # noqa: BLE001
            return "FAIL", "%s: %s %s" % (name, type(exc).__name__, str(exc)[:300])
        if first != expected():
            return "FAIL", "%s as built: %s" % (name, str(first)[:400])
        if broken == expected():
            return "FAIL", "%s still passes when neutralised" % name
        if again != expected():
            return "FAIL", "%s after restore: %s" % (name, str(again)[:300])
        done.append(name)
    return "PASS", "%d proofs, each neutralise, fail, restore, pass, no model (%s)" % (len(done), ", ".join(done))


if __name__ == "__main__":
    print(run_group("713"), run_group("714"))
