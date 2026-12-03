#!/usr/bin/env python3
"""Checks 771 to 773 (D-1017, D-991, AM-5, #278; NEG-SYNTH-A): the three red-line v2 fixes, proven on fixtures.

  771 earlier_rounds: a red line inferred from history needs at least two EARLIER rounds (before the item's round
      k; the current round is never counted) in which the advised party opposed the wording and never conceded
      it; one earlier round plus the current one is claimed_unconfirmed, not a red line; a statement counts only
      rounds no later than its own (slot_round, review finding A), never the rounds after it;
  772 entered: a v2 card's entered red lines come from its declared field hidden.entered (drawn from the rule's
      declared shares on their own seed streams, so fates, stances, firm wordings and trades do not move), are
      red lines with source entered, and the build gives them to the advisor as persona.operator_red_lines (and
      operator_red_lines_file writes the operator file #278's rebuild reads); a v1 card has no such field;
  773 one name: earlier_rounds is the one name of the inferred source (config/neg_synth.json's v2 sources, the
      code's RED_LINE_SOURCES_V2); old names (inferred_history, the operator's label) are read through the rule's
      declared source_aliases on old records, anything else refused, and no code file writes the old name; the
      advisor writes an operator line under rule v2 as entered (party_red_lines), a v1 item keeps its old label.
Each proof is run as built (passes), neutralised (must fail), restored and run again (passes). No model, no
network, no real card: every card is drawn here from fixture seeds and every reply is invented by Python.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_synth as ns  # noqa: E402
import neg_synth_checks as nsc  # noqa: E402

na = ns.na
CFG = ns.load_config()
CFG2 = ns.load_config(ns.CONFIG_V2_PATH)
V2 = "neg-red-line-sources-v2"
SEEDS = range(610000, 610200)


def _slot(n, rnd, stance_party="ALPHA", article="A5", proposal=1):
    return {"slot": "S%d" % n, "party": stance_party, "round": rnd, "article": article, "proposal": proposal}


def _history(k, rounds_and_stances):
    """A hand-made structure: the persona's statements on one wording in the given rounds, with stances."""
    slots = [_slot(i, r) for i, (r, _st) in enumerate(rounds_and_stances, 1)]
    stances = {"S%d" % i: st for i, (_r, st) in enumerate(rounds_and_stances, 1)}
    return {"round": k, "slots": slots}, stances


def _classify(k, rows, slot=None):
    """The red-line status of one statement (default: the latest one, so its earlier statements can count)."""
    structure, stances = _history(k, rows)
    slot = slot or "S%d" % len(rows)
    earlier, conceded = ns.earlier_rounds_of(structure, stances, "ALPHA", slot)
    return na.classify_red_line(V2, earlier_rounds=earlier, conceded=conceded, firm_in_round=True)


def observe_earlier_rounds():
    return {
        "two_earlier": _classify(3, [(1, "oppose"), (2, "oppose")]),
        "one_earlier_and_current": _classify(2, [(1, "oppose"), (2, "oppose")]),
        "one_earlier_and_current_k3": _classify(3, [(2, "oppose"), (3, "oppose")]),
        "two_earlier_conceded": _classify(4, [(1, "oppose"), (2, "oppose"), (3, "support")]),
        "count_excludes_current": ns.earlier_rounds_of(*_history(3, [(1, "oppose"), (3, "oppose")]), "ALPHA", "S2"),
        "bare_count_one": na.classify_red_line(V2, earlier_rounds=1),
        "bare_count_two": na.classify_red_line(V2, earlier_rounds=2),
        "count_must_be_int": _refused(lambda: na.classify_red_line(V2, earlier_rounds=True)),
        "config_minimum": CFG["red_line_rule"]["rules"][V2]["min_earlier_rounds"],
    }


def expected_earlier_rounds():
    return {"two_earlier": (True, "earlier_rounds"), "one_earlier_and_current": (False, "claimed_unconfirmed"),
            "one_earlier_and_current_k3": (False, "claimed_unconfirmed"),
            "two_earlier_conceded": (False, "claimed_unconfirmed"), "count_excludes_current": (1, False),
            "bare_count_one": (False, "cannot_tell"), "bare_count_two": (True, "earlier_rounds"),
            "count_must_be_int": "refused", "config_minimum": 2}


def neutralise_earlier_rounds():
    """The branch's defect back: the current round counted with the earlier ones."""
    def counting_current(structure, stances, persona, slot_id):
        slot = next(x for x in structure["slots"] if x["slot"] == slot_id)
        same = [x for x in structure["slots"] if x["party"] == persona and x["article"] == slot["article"]
                and x["proposal"] == slot["proposal"]]
        return len({x["round"] for x in same if stances[x["slot"]] == "oppose"}), False
    return patch.object(ns, "earlier_rounds_of", counting_current)


def _counted_independently(card, s):
    """Rounds the persona opposed the slot's wording in, before k and no later than the slot's own round, counted
    here from the card alone (the proof's oracle, not the sampler's function)."""
    st, h = card["structure"], card["hidden"]
    slot = next(x for x in st["slots"] if x["slot"] == s)
    return len({x["round"] for x in st["slots"] if x["party"] == h["persona"] and x["article"] == slot["article"]
                and x["proposal"] == slot["proposal"] and h["stances"][x["slot"]] == "oppose"
                and x["round"] < st["round"] and x["round"] <= slot["round"]})


def _history_red_lines(cfg, seeds):
    """(history red lines, of them confirmed by their own past) over fixture cards of one config."""
    n = ok = 0
    for seed in seeds:
        try:
            card = ns.sample_card(seed, cfg, version="fixture")
        except ns.SeedRefused:
            continue
        for s, status in (card["hidden"].get("red_line_status") or {}).items():
            if status == "earlier_rounds":
                n += 1
                ok += _counted_independently(card, s) >= CFG["red_line_rule"]["rules"][V2]["min_earlier_rounds"]
    return n, ok


def observe_slot_round():
    """Finding A (27 November review): a statement is confirmed only by its own past, never by later rounds."""
    rows = [(1, "oppose"), (2, "oppose"), (4, "oppose")]
    structure, stances = _history(4, rows)
    n1, ok1 = _history_red_lines(CFG, SEEDS)
    n2, ok2 = _history_red_lines(CFG2, range(612000, 612120))
    return {
        "counts_1_2_4_k4": [ns.earlier_rounds_of(structure, stances, "ALPHA", s)[0] for s in ("S1", "S2", "S3")],
        "round_1_statement": _classify(4, rows, "S1"),
        "round_2_statement": _classify(4, rows, "S2"),
        "round_k_statement": _classify(4, rows, "S3"),
        "gap_k5": [ns.earlier_rounds_of(*_history(5, [(1, "oppose"), (3, "oppose"), (4, "oppose")]), "ALPHA", s)[0]
                   for s in ("S1", "S2", "S3")],
        # v1 structures rarely repeat a party on one wording, so the v1 cards may hold none; every one held counts.
        "v1_config_cards_confirmed_by_own_past": ok1 == n1,
        "v2_config_cards_confirmed_by_own_past": n2 > 0 and ok2 == n2,
    }


def expected_slot_round():
    return {"counts_1_2_4_k4": [1, 2, 2], "round_1_statement": (False, "claimed_unconfirmed"),
            "round_2_statement": (True, "earlier_rounds"), "round_k_statement": (True, "earlier_rounds"),
            "gap_k5": [1, 2, 3], "v1_config_cards_confirmed_by_own_past": True,
            "v2_config_cards_confirmed_by_own_past": True}


def neutralise_slot_round():
    """The reviewed defect back: rounds before k counted whatever the statement's own round."""
    def before_k_only(structure, stances, persona, slot_id):
        slot = next(x for x in structure["slots"] if x["slot"] == slot_id)
        same = [x for x in structure["slots"] if x["party"] == persona and x["article"] == slot["article"]
                and x["proposal"] == slot["proposal"]]
        return (len({x["round"] for x in same if stances[x["slot"]] == "oppose" and x["round"] < structure["round"]}),
                any(stances[x["slot"]] != "oppose" for x in same))
    return patch.object(ns, "earlier_rounds_of", before_k_only)


def _refused(fn):
    try:
        fn()
        return "accepted"
    except ValueError as e:
        return "refused" if str(e).startswith("refused") else "other: %s" % e


def _entered_card():
    for seed in SEEDS:
        try:
            card = ns.sample_card(seed, CFG, version="fixture")
        except ns.SeedRefused:
            continue
        if card["hidden"].get("entered"):
            return card
    raise AssertionError("no fixture seed gave entered red lines")


def _no_entered_cfg():
    cfg = copy.deepcopy(CFG)
    cfg["red_line_rule"]["rules"][V2].pop("entered")
    return cfg


def observe_entered():
    card = _entered_card()
    h = card["hidden"]
    plain = ns.draw_hidden(card["seed"], card["structure"], _no_entered_cfg(), card["hidden_attempt"])
    build = ns.assemble(card, nsc.fixture_reply(card), CFG)
    lines = build["persona"].get("operator_red_lines") or []
    quote = {p["id"]: p["quote"] for p in build["positions"]}
    opfile = ns.operator_red_lines_file([build])
    item = na.with_operator_red_lines({"item_id": build["item_id"], "persona": {"id": h["persona"]}},
                                      opfile["items"])
    v1 = ns.sample_card(card["seed"], {k: v for k, v in CFG.items() if k != "red_line_rule"}, version="fixture")
    shares = [ns._rng(s, "entered").random() < CFG["red_line_rule"]["rules"][V2]["entered"]["item_share"]
              for s in SEEDS]
    return {
        "entered_are_red_lines": set(h["entered"]) <= set(h["red_lines"]),
        "entered_status": sorted({h["red_line_status"][s] for s in h["entered"]}),
        "entered_from_persona_opposed": all(
            next(x for x in card["structure"]["slots"] if x["slot"] == s)["party"] == h["persona"]
            and h["stances"][s] == "oppose" for s in h["entered"]),
        "hidden_stream_unmoved": all(plain[f] == h[f] for f in ("persona", "fates", "stances", "firm", "trades")),
        "no_entered_field_without_block": plain["entered"],
        "build_lines": [r["id"] for r in lines] == [ns.ENTERED_ID_PREFIX + s[1:] for s in h["entered"]],
        "build_texts_are_quotes": [r["text"] for r in lines] == [quote["POS-" + s[1:]] for s in h["entered"]],
        "operator_file": [opfile["schema"], sorted(opfile["items"])],
        "advisor_reads_them": [r["id"] for r in na.operator_red_lines(item)] == [r["id"] for r in lines],
        "key_valid": ns.key_problems(card, build) == [],
        "v1_card_has_none": "entered" in v1["hidden"],
        "items_with_and_without": [any(shares), not all(shares)],
    }


def expected_entered():
    card = _entered_card()
    return {"entered_are_red_lines": True, "entered_status": ["entered"], "entered_from_persona_opposed": True,
            "hidden_stream_unmoved": True, "no_entered_field_without_block": [], "build_lines": True,
            "build_texts_are_quotes": True, "operator_file": [na.OPERATOR_SCHEMA, [card["item_id"]]],
            "advisor_reads_them": True, "key_valid": True, "v1_card_has_none": False,
            "items_with_and_without": [True, True]}


def neutralise_entered():
    """The branch's defect back: entered hard-coded False (nothing is ever entered)."""
    return patch.object(ns, "draw_entered", lambda *a, **k: [])


def observe_one_name():
    _name, rule = na.red_line_rule(CFG)
    old_record = {"red_line_rule": V2, "red_line_status": {"POS-1": "inferred_history", "POS-2": "given by the operator",
                                                           "POS-3": "cannot_tell", "POS-4": "earlier_rounds"}}
    code = [(ROOT / p).read_text(encoding="utf-8") for p in ("tools/neg_synth.py", "benchmark/baselines/neg_advisor.py")]
    return {
        "config_sources": list(rule["sources"]), "code_sources": list(na.RED_LINE_SOURCES_V2),
        "old_record": na.record_red_line_status(old_record, CFG),
        "v1_record": na.record_red_line_status({"red_lines": ["POS-1"]}, CFG),
        "unknown_refused": _refused(lambda: na.red_line_source_name("from the document", rule)),
        "classify_names": [na.classify_red_line(V2, entered=True)[1], na.classify_red_line(V2, earlier_rounds=2)[1]],
        "old_name_in_code": any("inferred_history" in t for t in code),
    }


def expected_one_name():
    return {"config_sources": ["entered", "earlier_rounds"], "code_sources": ["entered", "earlier_rounds"],
            "old_record": {"POS-1": "earlier_rounds", "POS-2": "entered", "POS-3": "cannot_tell",
                           "POS-4": "earlier_rounds"},
            "v1_record": {}, "unknown_refused": "refused", "classify_names": ["entered", "earlier_rounds"],
            "old_name_in_code": False}


def neutralise_one_name():
    """Old names passed through as written: three names for one value again."""
    return patch.object(na, "red_line_source_name", lambda name, rule: name)


def observe_written_label():
    """Finding E (27 November review): under rule v2 the advisor's party_red_lines writes an operator line as
    entered, never the old label; a v1 item keeps the D-848 label (old runs reproduce)."""
    line = [{"id": "OP-1", "text": "An invented line the operator gives."}]
    v1_item = {"persona": {"id": "ALPHA", "operator_red_lines": line}, "positions": []}
    v2_item = dict(v1_item, red_line_rule=V2)
    card = _entered_card()
    build = ns.assemble(card, nsc.fixture_reply(card), CFG)
    item, _key = ns.sna.build_item(build)
    built = na.with_operator_red_lines(item, ns.operator_red_lines_file([build])["items"])
    return {"v2_written": [r["source"] for r in na.party_red_lines(v2_item)],
            "v1_written": [r["source"] for r in na.party_red_lines(v1_item)],
            "built_item_rule": built.get("red_line_rule"),
            "built_sources": sorted({r["source"] for r in na.party_red_lines(built)} - set(na.RED_LINE_SOURCES_V2)),
            "old_label_read_as": na.red_line_source_name(na.OPERATOR_SOURCE, na.red_line_rule(CFG)[1])}


def expected_written_label():
    return {"v2_written": ["entered"], "v1_written": [na.OPERATOR_SOURCE], "built_item_rule": V2,
            "built_sources": [], "old_label_read_as": "entered"}


def neutralise_written_label():
    """The reviewed defect back: the old label written for every operator line."""
    return patch.object(na, "operator_line_source", lambda item: na.OPERATOR_SOURCE)


PROOFS = {"771": ("earlier_rounds", "slot_round"), "772": ("entered",), "773": ("one_name", "written_label")}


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
    return "PASS", "%d proof(s), each neutralise, fail, restore, pass, no model: %s (D-1017)" % (len(done), ", ".join(done))


if __name__ == "__main__":
    code = 0
    for n in PROOFS:
        status, detail = run_group(n)
        print(n, status, detail)
        code |= status != "PASS"
    raise SystemExit(code)
