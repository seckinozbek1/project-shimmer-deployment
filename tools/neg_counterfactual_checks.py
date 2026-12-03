#!/usr/bin/env python3
"""Checks 720 to 722 (issue #312, beta item 36): the counterfactual step of the negotiation game, on an invented
fixture, no model and no item. Every model answer below is a PRE-AUTHORED STUB, not model output.

720, prompt and computation: Python computes each other party's score, who accepts, whether the deal is agreed
    under the declared rule, and the carrying issues; the prompt holds the offered deal, the rule filled from the
    game's own `required` and `veto`, and every OTHER party's table and minimum, never the persona's own table.
721, answer reading: the model's fixed-grammar answer is read against Python's figures: a wrong decision, an issue
    that does not carry the answer, no reason and an unreadable reply each get their own verdict; the record is
    marked model-written and not promoted, Python's figures stay apart from it, and a failed call is recorded.
722, switches: the step is off unless the config enables it (nothing asked, nothing built), a split other than the
    declared development split is refused before any prompt, and a config that breaks its own slots is refused.
Each proof neutralised, failed, restored and passed (the observation under the mutation must differ).
"""
from __future__ import annotations

import contextlib
import copy
import json
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_counterfactual as nc  # noqa: E402

GAME = {"issues": [{"id": "I1", "options": ["a", "b"]}, {"id": "I2", "options": ["x", "y"]}],
        "tables": {"P1": {"I1": {"a": 10, "b": 0}, "I2": {"x": 2, "y": 0}},
                   "P2": {"I1": {"a": 0, "b": 5}, "I2": {"x": 5, "y": 0}},
                   "P3": {"I1": {"a": 3, "b": 3}, "I2": {"x": 3, "y": 1}}},
        "thresholds": {"P1": 5, "P2": 4, "P3": 5}, "required": 2, "veto": ["P1"],
        "last_deal": {"I1": "b", "I2": "y"}}
DEAL = {"I1": "a", "I2": "x"}      # P1 12 yes, P2 5 yes (carried by I2 only), P3 6 yes (carried by I2 only)
CONFIG = nc.load_config()
ON = dict(CONFIG, enabled=True)


def _stub(parties):
    return lambda prompt: json.dumps({"parties": parties})


def observe_computed():
    r = nc.computed_reading(GAME, "P1", DEAL)
    prompt = nc.render(GAME, "P1", DEAL, ON)
    return {"agreed": r["agreed"], "p2": [r["parties"]["P2"][k] for k in ("accepts", "score", "carrying")],
            "p3": [r["parties"]["P3"][k] for k in ("accepts", "score", "carrying")],
            "no_persona_row": "P1" not in r["parties"],
            "tables": ["P2 (minimum 4)" in prompt, "P3 (minimum 5)" in prompt, "P1 (minimum" in prompt],
            "rule": "at least 2 parties accept and every party named here accepts: P1" in prompt}


def expected_computed():
    return {"agreed": True, "p2": ["yes", 5, ["I2"]], "p3": ["yes", 6, ["I2"]], "no_persona_row": True,
            "tables": [True, True, False], "rule": True}


@contextlib.contextmanager
def neutralise_computed():
    real = nc.deal_score
    with patch.object(nc, "deal_score", lambda table, deal: real(table, deal) + 100):
        yield


def observe_reading():
    good = {"party": "P2", "accepts": "yes", "because": ["I2"]}

    def one(entry, other_third=True):
        rows = [entry] + ([{"party": "P3", "accepts": "yes", "because": ["I2"]}] if other_third else [])
        rec = nc.run(GAME, "P1", DEAL, _stub(rows), split="development", config=ON)
        return rec["model"]["parties"]["P2"]["verdict"]

    def boom(prompt):
        raise RuntimeError("stub failure")
    failed = nc.run(GAME, "P1", DEAL, boom, split="development", config=ON)
    unreadable = nc.run(GAME, "P1", DEAL, lambda p: "no json here", split="development", config=ON)
    rec = nc.run(GAME, "P1", DEAL, _stub([good, {"party": "P3", "accepts": "yes", "because": ["I2", "I9"]},
                                          {"party": "P1", "accepts": "yes", "because": []}]),
                 split="development", config=ON)
    return {"good": one(good), "wrong": one(dict(good, accepts="no")),
            "ungrounded": one(dict(good, because=["I1"])), "no_reason": one(dict(good, because=[])),
            "missing": nc.run(GAME, "P1", DEAL, _stub([]), split="development",
                              config=ON)["model"]["parties"]["P2"]["verdict"],
            "failed": failed["status"], "unreadable": unreadable["model"]["parties"]["P2"]["verdict"],
            "mark": [rec["model"]["written_by"], rec["model"]["promoted"], rec["computed"]["parties"]["P2"]["written_by"]],
            "dropped": rec["model"]["dropped"]}


def expected_reading():
    return {"good": "consistent", "wrong": "wrong_decision", "ungrounded": "reason_not_grounded",
            "no_reason": "no_reason", "missing": "not_answered", "failed": "call_failed",
            "unreadable": "not_answered", "mark": ["model", False, "python"], "dropped": 2}


@contextlib.contextmanager
def neutralise_reading():
    with patch.object(nc, "verdict", lambda read, computed: nc.CONSISTENT):
        yield


def observe_switches():
    def refused(fn):
        try:
            fn()
            return "ok"
        except ValueError:
            return "refused"
    asked = []

    def explain(prompt):
        asked.append(prompt)
        return "{}"
    off = nc.run(GAME, "P1", DEAL, explain, split="development", config=CONFIG)
    held = refused(lambda: nc.run(GAME, "P1", DEAL, explain, split="held", config=ON))
    broken = copy.deepcopy(ON)
    broken["template"] = broken["template"].replace("{rule}", "")
    return {"shipped_off": [CONFIG["enabled"], off["status"], off["asked"]], "calls_while_off": len(asked),
            "split_other": held, "calls_after_refusal": len(asked), "slots": refused(lambda: nc.check_config(broken)),
            "computed_only": nc.run(GAME, "P1", DEAL, None, split="development", config=ON)["status"],
            "split_declared": CONFIG["split"]}


def expected_switches():
    return {"shipped_off": [False, "off", False], "calls_while_off": 0, "split_other": "refused",
            "calls_after_refusal": 0, "slots": "refused", "computed_only": "computed_only",
            "split_declared": "development"}


@contextlib.contextmanager
def neutralise_switches():
    with patch.object(nc, "refuse_unless_development", lambda config, split: None), \
            patch.object(nc, "check_config", lambda config: config):
        real_load = nc.load_config
        with patch.object(nc, "load_config", lambda path=nc.CONFIG_PATH: dict(real_load(path), enabled=True)):
            yield


GROUPS = {"720": ("computed",), "721": ("reading",), "722": ("switches",)}


def run_group(number):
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
            return "FAIL", "%s as built: %s" % (name, str(first)[:600])
        if broken == expected():
            return "FAIL", "%s still passes when neutralised" % name
        if again != expected():
            return "FAIL", "%s after restore: %s" % (name, str(again)[:400])
    return "PASS", "%s: neutralise, fail, restore, pass, no model, invented fixture (issue #312)" % number


if __name__ == "__main__":
    for n in GROUPS:
        print(n, run_group(n))
