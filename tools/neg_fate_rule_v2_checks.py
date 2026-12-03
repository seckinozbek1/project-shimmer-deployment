#!/usr/bin/env python3
"""Checks 774 to 778 (D-1017, D-1018; NEG-SYNTH-A, NEG-STRUCTURE-A): sampler v2, the fate rule, proven on fixtures.

  774 v1 unchanged: a v1 config (config/neg_synth.json) still loads as v1 and draws, for fixture seeds in every
      party stratum, exactly the cards of the commit before sampler v2 (360bfd04), byte for byte with
      sampler_sha256 pinned to "fixture" (it hashes whole files, D-1018 section 5); the v1 config stays its own file;
  775 fates depend on class: on v2 fixture cards the mutual information of fate and class is clearly above zero,
      every decidable class's most frequent realised fate is its declared row's largest, and the class is the one
      classify_wording reads from the positions on record;
  776 the brief and the item texts do not move with the hidden draw: two hidden draws of one v2 structure give one
      brief, and one card with its fates redrawn (same classes, stances and variants) gives the same build in every
      field but next_articles (excluded by name, D-1018 section 3), which does differ; repeated slots are in the
      structure, the same for every hidden draw;
  777 selection on classes: meets_constraints and the batch minimums of a v2 config read classes and key statuses,
      never fates: any fates on the same card give the same verdicts, a card with no decidable wording or a batch
      under the cannot_tell minimum is refused;
  778 key_status: each wording's status is cannot_tell exactly when its class row's largest share is under the
      declared threshold (0.60); class contested (top 0.65) is decidable, cannot_tell and plain_opposition are
      not; the card stores class and status in hidden and in the declared key.
Each proof is run as built (passes), neutralised (must fail), restored and run again (passes). No model, no
network, no real card: every card is drawn here from fixture seeds and every reply is invented by Python.
Statement-text screens (the within-class permutation null) and the v2 small-call prompts are later tasks.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_synth as ns  # noqa: E402
import neg_synth_checks as nsc  # noqa: E402

CFG1 = ns.load_config()
CFG2 = ns.load_config(ns.CONFIG_V2_PATH)
GEN = ns.load_generator(CFG2)
# 774: the digest of the v1 cards of seeds 774000 to 774039, each plain and in every stratum, drawn at 360bfd04
# (the commit before sampler v2) with sampler_sha256 pinned to "fixture"; a refused draw is digested by its
# exception's name.
V1_SEEDS = range(774000, 774040)
V1_DIGEST = "cf783a7244e0a4b92a68a38a8d242f81d1d3b7eb4e3e08d27b6c47c432358caa"
V2_SEEDS = range(775000, 775160)
MIN_EARLIER = ns.na.red_line_rule(CFG2)[1]["min_earlier_rounds"]


def _dig(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _v1_digest():
    h = hashlib.sha256()
    for seed in V1_SEEDS:
        for st in (None,) + tuple(ns.sna.STRUCTURES):
            try:
                c = ns.sample_card(seed, CFG1, version="fixture", stratum=st)
            except (ns.SeedRefused, ValueError) as e:
                c = "refused:" + type(e).__name__
            h.update(_dig(c).encode())
    return h.hexdigest()


def observe_v1_identity():
    return {"digest": _v1_digest(), "v1_schema": CFG1["schema"], "v1_has_no_fate_rule": "fate_rule" not in CFG1,
            "v1_card_schema": ns.sample_card(V1_SEEDS[0], CFG1, version="fixture")["schema"],
            "own_files": [ns.CONFIG_PATH.name, ns.CONFIG_V2_PATH.name],
            "v2_card_schema": ns.sample_card(V2_SEEDS[0], CFG2, version="fixture")["schema"]}


def expected_v1_identity():
    return {"digest": V1_DIGEST, "v1_schema": ns.CONFIG_SCHEMA, "v1_has_no_fate_rule": True,
            "v1_card_schema": ns.CARD_SCHEMA, "own_files": ["neg_synth.json", "neg_synth_v2.json"],
            "v2_card_schema": ns.CARD_SCHEMA_V2}


def neutralise_v1_identity():
    """Every config sent down the v2 path: v1 cards change (or cannot be drawn)."""
    return patch.object(ns, "is_v2", lambda cfg: True)


def _v2_cards(seeds=V2_SEEDS):
    out = []
    for seed in seeds:
        try:
            out.append(ns.sample_card(seed, CFG2, version="fixture"))
        except ns.SeedRefused:
            continue
    return out


def _mi(pairs):
    n = len(pairs)
    j, a, b = Counter(pairs), Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    return sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in j.items())


def observe_fates_by_class():
    cards = _v2_cards()
    pairs = [(c["hidden"]["classes"][w], f) for c in cards for w, f in c["hidden"]["fates"].items()]
    table = CFG2["fate_rule"]["table"]
    modal = {}
    for cls in ns.FATE_CLASSES:
        got = Counter(f for x, f in pairs if x == cls)
        if got and ns.key_status_of(CFG2, cls) == "decidable":
            modal[cls] = got.most_common(1)[0][0] == max(table[cls], key=table[cls].get)
    read_back = all(
        ns.classify_wording(ns.wording_positions(c["structure"], c["hidden"], w),
                            any(x["slot"] in c["hidden"].get("entered", ()) for x in c["structure"]["slots"]
                                if "%s.%s" % (x["article"], x["proposal"]) == w),
                            c["structure"]["round"], MIN_EARLIER) == cls
        for c in cards for w, cls in c["hidden"]["classes"].items())
    return {"cards_enough": len(cards) >= 100, "mi_above_0_15_bits": _mi(pairs) > 0.15,
            "decidable_modal_is_row_top": modal and all(modal.values()), "class_read_back": read_back,
            "every_class_drawn": sorted({x for x, _ in pairs}) == sorted(ns.FATE_CLASSES)}


def expected_fates_by_class():
    return {"cards_enough": True, "mi_above_0_15_bits": True, "decidable_modal_is_row_top": True,
            "class_read_back": True, "every_class_drawn": True}


def neutralise_fates_by_class():
    """The finding of D-1017 back: every wording's fate drawn from one row whatever its class."""
    return patch.object(ns, "_fate_row", lambda fr, cls: dict(fr["table"]["cannot_tell"]))


def _reply_v2(card):
    reply = nsc.fixture_reply(card)
    for x, body in reply["statements"].items():
        body[CFG2["generation"]["variants"]["conditional"]] = "a conditional offer %s in invented words." % x
    return reply


def observe_brief_and_texts():
    cards = _v2_cards(V2_SEEDS[:40])
    brief_same, struct_same, moved, build_same, nxt_moved, key_ok = True, True, 0, True, 0, True
    repeats = 0
    for c in cards:
        s = c["structure"]
        seen = Counter((x["party"], x["article"], x["proposal"]) for x in s["slots"] if x["proposal"] is not None)
        repeats += sum(1 for v in seen.values() if v > 1)
        brief = ns.brief_of(c, CFG2, GEN)
        for attempt in (c["hidden_attempt"] + 1, c["hidden_attempt"] + 2):
            other = dict(c, hidden=ns.draw_hidden(c["seed"], s, CFG2, attempt))
            moved += other["hidden"]["fates"] != c["hidden"]["fates"]
            brief_same &= ns.brief_of(other, CFG2, GEN) == brief
            struct_same &= ns.draw_structure_v2(c["seed"], CFG2) == s
        refated = copy.deepcopy(c)
        refated["hidden"]["fates"] = ns.draw_fates_v2(c["seed"], 9999, s, c["hidden"]["classes"], CFG2)
        reply = _reply_v2(c)
        a, b = ns.assemble(c, reply, CFG2), ns.assemble(refated, reply, CFG2)
        build_same &= {k: v for k, v in a.items() if k != "next_articles"} == \
            {k: v for k, v in b.items() if k != "next_articles"}
        nxt_moved += a["next_articles"] != b["next_articles"]
        key_ok &= ns.key_problems(c, a) == []
    return {"brief_same": brief_same, "structure_same": struct_same, "hidden_draws_differ": moved > 0,
            "build_same_but_next_articles": build_same, "next_articles_moved": nxt_moved > 0,
            "repeated_slots_present": repeats > 0, "key_valid": key_ok}


def expected_brief_and_texts():
    return {"brief_same": True, "structure_same": True, "hidden_draws_differ": True,
            "build_same_but_next_articles": True, "next_articles_moved": True, "repeated_slots_present": True,
            "key_valid": True}


def neutralise_brief_and_texts():
    """A brief that carries each wording's class (a hidden fact) to the generator."""
    real = ns.brief_view

    def leaky(card):
        v = real(card)
        for a in v["articles"]:
            a["slots"] = ["%s (%s)" % (x, card["hidden"]["classes"].get(x, "")) for x in a["slots"]]
        return v
    return patch.object(ns, "brief_view", leaky)


def _with_fates(card, fate):
    c = copy.deepcopy(card)
    for row in c["declared_key"]["proposals"].values():
        row["fate"] = fate
    return c


def observe_selection():
    cards = _v2_cards(V2_SEEDS[:60])
    verdicts = {f: [ns.meets_constraints(_with_fates(c, f)["declared_key"], CFG2) for c in cards]
                for f in ns.sna.FATES}
    batches = {f: ns.coverage_problems(ns.coverage([_with_fates(c, f) for c in cards[:24]], CFG2), CFG2)
               for f in ns.sna.FATES}
    none_decidable = copy.deepcopy(cards[0])
    for row in none_decidable["declared_key"]["proposals"].values():
        row["key_status"] = "cannot_tell"
    few = copy.deepcopy(cards[:24])
    for c in few:
        for row in c["declared_key"]["proposals"].values():
            if row["key_status"] == "cannot_tell":
                row["key_status"], row["class"] = "decidable", "barred"
    return {"same_verdict_any_fates": len({tuple(v) for v in verdicts.values()}) == 1,
            "drawn_cards_pass": all(ns.meets_constraints(_with_fates(c, "open")["declared_key"], CFG2,
                                                         red_line_possible=False) for c in cards),
            "same_batch_problems_any_fates": len({tuple(v) for v in batches.values()}) == 1,
            "no_decidable_refused": ns.meets_constraints(none_decidable["declared_key"], CFG2) is False,
            "few_cannot_tell_refused": "key_status:cannot_tell" in ns.coverage_problems(ns.coverage(few, CFG2), CFG2),
            "no_fate_minimum": not any(k in CFG2["constraints"]["batch_min_per_class"]
                                       for k in ("fate", "m10", "red_line_outcome"))
            and not any(k in CFG2["constraints"] for k in ("min_movable", "min_settled"))}


def expected_selection():
    return {"same_verdict_any_fates": True, "drawn_cards_pass": True, "same_batch_problems_any_fates": True,
            "no_decidable_refused": True, "few_cannot_tell_refused": True, "no_fate_minimum": True}


def neutralise_selection():
    """v1's fate minimums back in the v2 selection (a movable and a settled wording required)."""
    real = ns.meets_constraints_v2

    def fate_based(key, cfg, red_line_possible=True):
        m10 = Counter(ns.m10_class(cfg, p["fate"]) for p in key["proposals"].values())
        return real(key, cfg, red_line_possible) and m10["movable"] >= 1 and m10["settled"] >= 1
    return patch.object(ns, "meets_constraints_v2", fate_based)


def observe_key_status():
    cards = _v2_cards(V2_SEEDS[:60])
    fr = CFG2["fate_rule"]
    rows_ok = all(row["key_status"] == ("cannot_tell" if max(fr["table"][row["class"]].values())
                                        < fr["cannot_tell_below"] else "decidable")
                  and c["hidden"]["classes"]["%s.%s" % (row["article"], pid.rsplit("-", 1)[1])] == row["class"]
                  and c["hidden"]["key_status"]["%s.%s" % (row["article"], pid.rsplit("-", 1)[1])] == row["key_status"]
                  for c in cards for pid, row in c["declared_key"]["proposals"].items())
    statuses = Counter(row["key_status"] for c in cards for row in c["declared_key"]["proposals"].values())
    return {"by_class": {c: ns.key_status_of(CFG2, c) for c in ns.FATE_CLASSES},
            "threshold": fr["cannot_tell_below"], "contested_top": max(fr["table"]["contested"].values()),
            "rows_follow_rule": rows_ok, "both_statuses_drawn": sorted(statuses) == sorted(ns.KEY_STATUSES)}


def expected_key_status():
    return {"by_class": {"barred": "decidable", "conceded": "decidable", "uncontested": "decidable",
                         "contested": "decidable", "conditional": "decidable", "cannot_tell": "cannot_tell",
                         "plain_opposition": "cannot_tell"},
            "threshold": 0.6, "contested_top": 0.65, "rows_follow_rule": True, "both_statuses_drawn": True}


def neutralise_key_status():
    """The threshold ignored: every wording decidable."""
    return patch.object(ns, "key_status_of", lambda cfg, cls: "decidable")


PROOFS = {"774": ("v1_identity",), "775": ("fates_by_class",), "776": ("brief_and_texts",),
          "777": ("selection",), "778": ("key_status",)}


def run_group(number):
    done = []
    for name in PROOFS.get(str(number), ()):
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
            want = expected()
        except Exception as exc:  # noqa: BLE001
            return "FAIL", "%s: %s %s" % (name, type(exc).__name__, str(exc)[:300])
        if first != want:
            return "FAIL", "%s as built: %s" % (name, str(first)[:600])
        if broken == want:
            return "FAIL", "%s still passes when neutralised" % name
        if again != want:
            return "FAIL", "%s after restore: %s" % (name, str(again)[:400])
        done.append(name)
    if not done:
        return "FAIL", "no proof is named for check %s" % number
    return "PASS", "%d proof(s), each neutralise, fail, restore, pass, no model: %s (D-1018)" % (len(done), ", ".join(done))


if __name__ == "__main__":
    code = 0
    for n in PROOFS:
        status, detail = run_group(n)
        print(n, status, detail)
        code |= status != "PASS"
    raise SystemExit(code)
