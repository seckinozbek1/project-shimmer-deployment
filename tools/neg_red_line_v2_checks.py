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
  854 (#335, #278; NEG-REDLINE-A): red lines read out of the text and the operator's own red lines beside them
      (benchmark/baselines/neg_redline_read.py): the stored lines of a real v2 build are read apart by source, the
      reading's recall and precision are computed by Python (operator lines set aside, unanswered counted wrong,
      unknown ids dropped and counted), every listed line carries its source and a given line is listed once, both
      switches ship off and an unknown value, a split or an id set that is not expected is refused, and the prompts
      file is held to its SHA-256 and never shows a stored line.
Each proof is run as built (passes), neutralised (must fail), restored and run again (passes). No model, no
network, no real card: every card is drawn here from fixture seeds and every reply is invented by Python.
"""
from __future__ import annotations

import contextlib
import copy
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_redline_read as nr  # noqa: E402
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


# ---------------------------------------------------------------------------
# 854 (#335, #278): red lines read out of the text, and the operator's own beside them. Every reply below is a
# PRE-AUTHORED STUB written by Python, never model output; every item is invented here.

def _pos(n, party="ALPHA", rnd=1):
    return {"id": "POS-%d" % n, "party": party, "round": rnd, "article": "A%d" % (1 + n % 2), "proposal": 1,
            "quote": "Invented wording number %d of %s." % (n, party), "source": "invented record"}


def _fx_item(item_id, own, red, entered=()):
    """An advisor-style item: ALPHA's own statements POS-1..POS-own, one of BETA's, the stored red lines `red` (each
    with its source) and no operator file yet."""
    sources = {"POS-%d" % n: (na.RED_LINE_SOURCES_V2[0] if n in entered else na.RED_LINE_SOURCES_V2[1]) for n in red}
    return {"schema": na.ITEM_SCHEMA, "item_id": item_id, "red_line_rule": V2,
            "persona": {"id": "ALPHA", "kind": "party", "red_lines": ["POS-%d" % n for n in red],
                        "red_line_sources": sources},
            "positions": [_pos(n) for n in range(1, own + 1)] + [_pos(own + 1, "BETA")]}


def _fx_items():
    return {i["item_id"]: i for i in (_fx_item("X1", 5, (1, 2, 3), entered=(3,)), _fx_item("X2", 3, ()),
                                      _fx_item("X3", 2, (1,)))}


def _fx_config(reading="on", operator="on"):
    cfg = copy.deepcopy(nr.load_config())
    cfg["red_line_reading"], cfg["operator_red_lines"] = reading, operator
    return cfg


def _fx_operator():
    quote = _pos(3)["quote"]
    return {"schema": na.OPERATOR_SCHEMA, "items": {"X1": [{"id": "OP-3", "text": quote}]}}


REPLY_DOC = {"X1": '{"red_lines": ["POS-1", "POS-3", "POS-4", "POS-9"], "unsure": ["POS-2"]}',
             "X2": '{"red_lines": ["POS-2"]}', "X3": "I cannot say."}
REPLY_GIVEN = {"X1": '{"red_lines": ["POS-1", "POS-3", "POS-4"]}'}


def _score(cfg=None, replies=None, operator=True):
    cfg = cfg or _fx_config(operator="on" if operator else "off")
    items = _fx_items()
    table = _fx_operator()["items"] if operator else None
    prompts = {"prompts": [{"prompt_id": "d" + i, "item_id": i, "arm": "document"} for i in items]
               + ([{"prompt_id": "gX1", "item_id": "X1", "arm": "given"}] if operator else [])}
    texts = {"d" + i: (replies or REPLY_DOC)[i] for i in items}
    if operator:
        texts["gX1"] = REPLY_GIVEN["X1"]
    return nr.score_texts(cfg, items, prompts, texts, table)


def observe_reading_scores():
    rows, summary = _score(operator=False)
    r = summary["reading"]
    x1 = rows[0]["document"]
    return {"figures": [r["recall"], r["precision"], r["base_rate"]], "counts": [r["hit_document"], r["stored_document_lines"],
            r["named_for_precision"], r["set_aside_entered"], r["false_named"], r["dropped_ids"], r["unsure_ids"],
            r["unsure_ids_that_are_document_lines"]], "status": r["by_status"], "x1_named": x1["named"],
            "x1_hits": x1["hit_document"], "x1_aside": x1["set_aside_entered"], "bar_met": r["bar"]["met"],
            "no_given_block_without_operator": all(row["given"] is None for row in rows),
            "model_marked": all(e["promoted"] is False and e["written_by"] == "model" for e in x1["entries"])}


def expected_reading_scores():
    # Worked by hand: stored document lines X1 {1,2}, X2 {}, X3 {1} = 3; X1 names 1 (hit), 3 (the operator's, set
    # aside), 4 (false), drops 9; X2 names 2 (false); X3 unreadable (counted wrong, adds no hit). Named for precision
    # 2 + 1 = 3; the pool of statements that are not operator lines 4 + 3 + 2 = 9.
    return {"figures": [round(1 / 3, 6), round(1 / 3, 6), round(1 / 3, 6)], "counts": [1, 3, 3, 1, 2, 1, 1, 1],
            "status": {"answered": 2, "unreadable": 1, "unanswered": 0}, "x1_named": ["POS-1", "POS-3", "POS-4"],
            "x1_hits": ["POS-1"], "x1_aside": ["POS-3"], "bar_met": False, "no_given_block_without_operator": True,
            "model_marked": True}


def neutralise_reading_scores():
    """The reading's two rules gone: an operator line counted as a document line, and an unknown id kept."""
    def every_line_is_document(item):
        t = real_truth(item)
        return dict(t, entered=set(), document=set(t["all"]))
    real_truth = nr.truth_of
    return patch.object(nr, "truth_of", every_line_is_document)


def observe_given_marked():
    rows, summary = _score(operator=True)
    block = rows[0]["given"]
    c = summary["given_comparison"]
    sources = sorted((e["id"], e["source"], e["written_by"]) for e in block["entries"])
    return {"sources": sources, "merged": block["merged_with_given"], "marking": block["marking"],
            "only_items_with_given": [r["item_id"] for r in rows if r["given"] is not None],
            "coverage": [c["coverage_of_stored"]["document"], c["coverage_of_stored"]["given"]],
            "coverage_moves": [c["items_coverage_up"], c["items_coverage_same"], c["items_coverage_down"]],
            "precision": [c["model_read_precision"]["document"], c["model_read_precision"]["given"],
                          c["model_read_precision"]["drop"]], "bar": [c["bar"]["met"], len(c["bar"]["not_met_because"])]}


def expected_given_marked():
    return {"sources": [("OP-3", "entered", "operator"), ("POS-1", "read_from_document", "model"),
                        ("POS-4", "read_from_document", "model")],
            "merged": ["POS-3"], "marking": {"given_lost": 0, "unmarked": 0, "repeated_given": 0},
            "only_items_with_given": ["X1"], "coverage": [round(2 / 3, 6), round(2 / 3, 6)], "coverage_moves": [0, 1, 0],
            "precision": [round(2 / 3, 6), 0.5, round(2 / 3 - 0.5, 6)], "bar": [False, 1]}


def neutralise_given_marked():
    """The marking gone: a model-read line listed with no source, and a given line listed again as read."""
    real = nr.merge

    def unmarked(config, item, named, lines):
        out = real(config, item, named, lines)
        for e in out["entries"]:
            if e["written_by"] == "model":
                e["source"] = None
        return out
    return patch.object(nr, "merge", unmarked)


def _off_config(**kw):
    cfg = copy.deepcopy(nr.load_config())
    cfg.update(kw)
    return cfg


def observe_switches():
    shipped = nr.load_config()
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "p.json"
        built = _refused_or_off(lambda: nr.build(td, out, expect_ids_sha256="0" * 64, split="development", config=shipped))
        refusals = {
            "unknown_reading": _refused(lambda: nr.check_config(_off_config(red_line_reading="yes"))),
            "unknown_operator": _refused(lambda: nr.check_config(_off_config(operator_red_lines="ON"))),
            "bool_is_not_a_switch": _refused(lambda: nr.check_config(_off_config(red_line_reading=True))),
            "operator_needs_reading": _refused(lambda: nr.check_config(_off_config(operator_red_lines="on"))),
            "other_split": _refused(lambda: nr.refuse_split(_fx_config(), "validation")),
            "absent_is_off": nr.switch_of({"switch_values": ["off", "on"]}, "red_line_reading"),
        }
    return {"shipped": [shipped["red_line_reading"], shipped["operator_red_lines"]], "build_when_off": built,
            "refusals": refusals}


def _refused_or_off(fn):
    try:
        fn()
        return "built"
    except nr.SwitchOff:
        return "off"
    except ValueError as e:
        return "refused: %s" % str(e)[:60]


def expected_switches():
    return {"shipped": ["off", "off"], "build_when_off": "off",
            "refusals": {"unknown_reading": "refused", "unknown_operator": "refused", "bool_is_not_a_switch": "refused",
                         "operator_needs_reading": "refused", "other_split": "refused", "absent_is_off": "off"}}


def neutralise_switches():
    """Every switch read as on, whatever it holds."""
    return patch.object(nr, "switch_of", lambda config, key: "on")


def _write_set(root):
    for item_id, item in _fx_items().items():
        folder = Path(root) / "items" / item_id
        folder.mkdir(parents=True)
        (folder / "item.json").write_text(json.dumps(item), encoding="utf-8")
    game = dict(_fx_item("X4", 2, ()), game={"issues": []})
    (Path(root) / "items" / "X4").mkdir(parents=True)
    (Path(root) / "items" / "X4" / "item.json").write_text(json.dumps(game), encoding="utf-8")


def observe_prompts_file():
    cfg = _fx_config()
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / "set"
        _write_set(root)
        operator = Path(td) / "op.json"
        operator.write_text(json.dumps(_fx_operator()), encoding="utf-8")
        digest = nr.ids_sha(["X1", "X2", "X3", "X4"])
        out = Path(td) / "prompts.json"
        value = nr.build(root, out, expect_ids_sha256=digest, split="development", config=cfg, operator_path=operator)
        wrong_ids = _refused_or_off(lambda: nr.build(root, out, expect_ids_sha256="0" * 64, split="development",
                                                     config=cfg, operator_path=operator))
        no_file = _refused_or_off(lambda: nr.build(root, out, expect_ids_sha256=digest, split="development", config=cfg))
        tampered = json.loads(out.read_text(encoding="utf-8"))
        tampered["prompts"][0]["user"] += " Also name POS-2."
        bad = Path(td) / "bad.json"
        bad.write_text(json.dumps(tampered), encoding="utf-8")
        users = {(p["item_id"], p["arm"]): p["user"] for p in value["prompts"]}
        every_user = "\n".join(users.values())
        return {"prompts": [(p["item_id"], p["arm"]) for p in value["prompts"]], "skipped": value["skipped_unreadable"],
                "wrong_ids": wrong_ids[:7], "operator_file_missing": no_file[:7],
                "tampered": _refused_or_off(lambda: nr.load_prompts(bad))[:7],
                "no_stored_mark_in_a_prompt": not any(w in every_user for w in
                                                      ("entered", "earlier_rounds", "red_line_sources", "(red line)")),
                "given_text_only_in_given_arm": [_pos(3)["quote"] in users[("X1", "document")].split("RED LINES")[0],
                                                 "RED LINES THE OPERATOR" in users[("X1", "given")],
                                                 "RED LINES THE OPERATOR" in users[("X1", "document")]],
                "other_party_never_shown": "of BETA" not in every_user,
                "digest_held": nr.load_prompts(out)["operator_red_lines_sha256"] == nr.hashlib.sha256(
                    operator.read_bytes()).hexdigest()}


def expected_prompts_file():
    return {"prompts": [("X1", "document"), ("X1", "given"), ("X2", "document"), ("X3", "document")], "skipped": 1,
            "wrong_ids": "refused", "operator_file_missing": "refused", "tampered": "refused",
            "no_stored_mark_in_a_prompt": True, "given_text_only_in_given_arm": [True, True, False],
            "other_party_never_shown": True, "digest_held": True}


def neutralise_prompts_file():
    """The reviewed holds gone: the SHA-256 of a prompt and the id set both pass whatever they hold."""
    stack = contextlib.ExitStack()
    stack.enter_context(patch.object(nr, "_sha", lambda text: "same"))
    stack.enter_context(patch.object(nr, "positions_text", lambda item: "\n".join(
        "- %s [%s]" % (p["id"], (item["persona"].get("red_line_sources") or {}).get(p["id"], ""))
        for p in nr.own_positions(item))))
    return stack


def observe_stored_lines():
    card = _entered_card()
    build = ns.assemble(card, nsc.fixture_reply(card), CFG)
    item, _key = ns.sna.build_item(build)
    t = nr.truth_of(item)
    h = card["hidden"]
    own = {p["id"] for p in item["positions"] if p["party"] == item["persona"]["id"]}
    return {"all_are_the_cards_red_lines": t["all"] == {"POS-" + x[1:] for x in h["red_lines"]} & own
            or t["all"] <= {"POS-" + x[1:] for x in h["red_lines"]},
            "entered_are_the_cards_entered": t["entered"] == {"POS-" + x[1:] for x in h["entered"]},
            "document_is_the_rest": t["document"] == t["all"] - t["entered"],
            "entered_nonempty": bool(t["entered"]),
            "readable_prompt": bool(nr.render(_fx_config(), item)) and bool(nr.own_positions(item))}


def expected_stored_lines():
    return {"all_are_the_cards_red_lines": True, "entered_are_the_cards_entered": True, "document_is_the_rest": True,
            "entered_nonempty": True, "readable_prompt": True}


def neutralise_stored_lines():
    """The record's sources not read: no line is ever entered, every stored line is a document line."""
    real = nr.truth_of
    return patch.object(nr, "truth_of", lambda item: dict(real(item), entered=set(), document=real(item)["all"]))



PROOFS = {"771": ("earlier_rounds", "slot_round"), "772": ("entered",), "773": ("one_name", "written_label"),
          "854": ("reading_scores", "given_marked", "switches", "prompts_file", "stored_lines")}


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
    note = "NEG-REDLINE-A, #335, #278" if str(number) == "854" else "D-1017"
    return "PASS", "%d proof(s), each neutralise, fail, restore, pass, no model: %s (%s)" % (len(done), ", ".join(done), note)


if __name__ == "__main__":
    code = 0
    for n in PROOFS:
        status, detail = run_group(n)
        print(n, status, detail)
        code |= status != "PASS"
    raise SystemExit(code)
