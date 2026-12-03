#!/usr/bin/env python3
"""Checks 779 to 781 (D-1017, D-1018; NEG-SYNTH-A): the 27 November review fixes of sampler v2, proven on fixtures.

  779 v2 card digest: a card's sampler_sha256 hashes the files of its own config's schema (neg_synth.version_files):
      a v2 card hashes config/neg_synth_v2.json, so its digest moves when that file's fate table moves and not when
      config/neg_synth.json moves, and a v1 card's digest is as before; the command line reaches v2 through
      `--config` (default the v1 config), and `assemble` refuses a card drawn under the other config;
  780 red-line sources (findings C, D, E, F): a v2 build gives each red line as {position, source} with the
      source its card's red_line_status names (entered, earlier_rounds), the scorer reads them under the build's
      red_line_rule (never as the retired "from the document"), an entered line reaches the advisor's mandate once
      and under the name entered, and no red_line_status value (claimed_unconfirmed, cannot_tell) reaches the
      advisor's item or prompt; a v1 build reads exactly as before;
  781 conditional_offer (finding G): the v2 generator template (config/neg_synth_generator_v2.json) asks for the
      conditional_offer version and its reply form holds it, so a reply built from that real reply form (not from
      the card) passes the validator and assembles; a v2 config whose generator form lacks a declared variant (the
      v1 template, or small_calls mode with the v1 small-call file) is refused while the conditional share is above
      zero, and small_calls mode with the v2 small-call file (check 782) is accepted.
Each proof is run as built (passes), neutralised (must fail), restored and run again (passes). No model, no
network, no real card: every card is drawn here from fixture seeds, every reply is invented by Python and every
file goes to a temporary folder outside the repository.
"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_synth as ns  # noqa: E402

CFG1 = ns.load_config()
CFG2 = ns.load_config(ns.CONFIG_V2_PATH)
V2_SET = CFG2["split"]["sets"][0]["name"]
V1_SET = CFG1["split"]["sets"][0]["name"]
BASE = 2 ** 41 + 7790


# 779 -------------------------------------------------------------------------------------------------------------

def _copy_tree(tmp):
    for rel in sorted(set(ns.VERSION_FILES) | set(ns.VERSION_FILES_V2)):
        dst = Path(tmp) / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, dst)


def _edit_json(path, change):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    change(value)
    Path(path).write_text(json.dumps(value, indent=2), encoding="utf-8")


def _swap_two_shares(v):
    row = v["fate_rule"]["table"]["uncontested"]
    row["kept"], row["changed"] = row["changed"], row["kept"]


def _draw(argv, n=3):
    """`draw` through the command line on n seeds of the set; the cards it wrote."""
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "SEED_BASE.json"
        base.write_text(json.dumps({"schema": ns.SEED_BASE_SCHEMA, "base": BASE}), encoding="utf-8")
        real = ns.seeds_for
        with patch.object(ns, "seeds_for", lambda cfg, name, b: real(cfg, name, b)[:n]), \
                contextlib.redirect_stdout(io.StringIO()):
            code = ns.main(argv + ["--seed-base", str(base), "--keys", str(Path(tmp) / "keys"),
                                   "--briefs", str(Path(tmp) / "briefs")])
        cards = [json.loads(q.read_text(encoding="utf-8")) for q in sorted((Path(tmp) / "keys").glob("*.card.json"))]
    return code, cards


def _assemble_refusal(card, argv_config):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "c.card.json"
        path.write_text(json.dumps(card), encoding="utf-8")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                ns.main(["assemble", "--set", card["set"], "--card", str(path), "--prompt", str(path),
                         "--reply", str(path), "--set-dir", str(Path(tmp) / "set"), "--generator-family", "x",
                         "--model-id", "x"] + argv_config)
        except SystemExit as e:
            return str(e)
    return "not refused"


def observe_card_digest():
    with tempfile.TemporaryDirectory() as tmp:
        _copy_tree(tmp)
        v1 = lambda: ns.sampler_sha256(tmp, ns.version_files(CFG1))
        v2 = lambda: ns.sampler_sha256(tmp, ns.version_files(CFG2))
        first = (v1(), v2())
        _edit_json(Path(tmp) / "config" / "neg_synth_v2.json", _swap_two_shares)
        after_v2_table = (v1(), v2())
        _edit_json(Path(tmp) / "config" / "neg_synth.json", lambda v: v.update(note_for_the_proof=True))
        after_v1_config = (v1(), v2())
    code2, cards2 = _draw(["draw", "--set", V2_SET, "--config", str(ns.CONFIG_V2_PATH)])
    code1, cards1 = _draw(["draw", "--set", V1_SET])
    v2_digest = ns.sampler_sha256(files=ns.VERSION_FILES_V2)
    return {
        "v2_moves_with_its_fate_table": after_v2_table[1] != first[1],
        "v1_unmoved_by_the_v2_file": after_v2_table[0] == first[0],
        "v1_moves_with_its_config": after_v1_config[0] != after_v2_table[0],
        "v2_unmoved_by_the_v1_config": after_v1_config[1] == after_v2_table[1],
        "v1_files_as_before": ns.version_files(CFG1) == ns.VERSION_FILES and ns.sampler_sha256() == ns.sampler_sha256(
            files=ns.version_files(CFG1)),
        "cli_v2_cards": [code2, len(cards2), sorted({c["schema"] for c in cards2}),
                         all(c["sampler_sha256"] == v2_digest for c in cards2)],
        "cli_v1_default_cards": [code1, len(cards1), sorted({c["schema"] for c in cards1}),
                                 all(c["sampler_sha256"] == ns.sampler_sha256() for c in cards1)],
        "assemble_v2_card_under_v1": _assemble_refusal(cards2[0], []).startswith("refused: the card was drawn under"),
        "assemble_v1_card_under_v2": _assemble_refusal(cards1[0], ["--config", str(ns.CONFIG_V2_PATH)]).startswith(
            "refused: the card was drawn under"),
    }


def expected_card_digest():
    return {"v2_moves_with_its_fate_table": True, "v1_unmoved_by_the_v2_file": True, "v1_moves_with_its_config": True,
            "v2_unmoved_by_the_v1_config": True, "v1_files_as_before": True,
            "cli_v2_cards": [0, 3, [ns.CARD_SCHEMA_V2], True], "cli_v1_default_cards": [0, 3, [ns.CARD_SCHEMA], True],
            "assemble_v2_card_under_v1": True, "assemble_v1_card_under_v2": True}


def neutralise_card_digest():
    """The reviewed defect back: every card hashed with the v1 files."""
    return patch.object(ns, "version_files", lambda cfg: ns.VERSION_FILES)


# 780 -------------------------------------------------------------------------------------------------------------

sna, na = ns.sna, ns.na
V2_RULE = na.RED_LINE_RULE_V2
STATUS_NAMES = (na.CLAIMED_UNCONFIRMED, na.CANNOT_TELL)


def _reply(card, cfg):
    """A well-formed reply invented by Python from the brief's slots, with every variant the config declares."""
    import neg_synth_checks as nsc
    reply = nsc.fixture_reply(card)
    for x, body in reply["statements"].items():
        for v in sorted(set(cfg["generation"]["variants"].values())):
            body.setdefault(v, "the party says %s about %s in invented words here." % (v.replace("_", " "), x))
    return reply


def _find(cfg, seeds, want):
    for seed in seeds:
        try:
            card = ns.sample_card(seed, cfg, version="fixture")
        except ns.SeedRefused:
            continue
        if want(card["hidden"]):
            return card
    raise AssertionError("no fixture seed gave the card the proof needs")


def _cards():
    """(entered card, history card, card with an unconfirmed status) of the v2 config and an entered card of the
    shipped v1 config (red-line rule v2)."""
    status = lambda h: set((h.get("red_line_status") or {}).values())
    return {"v2_entered": _find(CFG2, range(780000, 780400), lambda h: h.get("entered")),
            "v2_history": _find(CFG2, range(780000, 780400), lambda h: "earlier_rounds" in status(h)),
            "v2_unconfirmed": _find(CFG2, range(780000, 780400),
                                    lambda h: na.CLAIMED_UNCONFIRMED in status(h) and h["red_lines"]),
            "v1_entered": _find(CFG1, range(610000, 610200), lambda h: h.get("entered"))}


CARDS = None


def _cards_once():
    global CARDS
    if CARDS is None:
        CARDS = _cards()
    return CARDS


def _built(name):
    card = _cards_once()[name]
    cfg = CFG2 if name.startswith("v2") else CFG1
    return card, ns.assemble(card, _reply(card, cfg), cfg)


def _refusal(fn):
    try:
        fn()
        return "accepted"
    except ValueError as e:
        return str(e)[:40]


def observe_sources():
    out = {}
    for name in ("v2_entered", "v2_history", "v1_entered"):
        card, build = _built(name)
        h = card["hidden"]
        item, key = sna.build_item(build)
        rows = [r for r in key["proposals"].values() if r["red_line"]]
        counts = sna.red_line_part(item, key, {})
        out[name] = {
            "build_gives_sources": build["red_lines"] == [{"position": "POS-" + s[1:], "source": h["red_line_status"][s]}
                                                          for s in h["red_lines"]],
            "item_sources_are_the_status": item["persona"]["red_line_sources"] == {
                "POS-" + s[1:]: h["red_line_status"][s] for s in h["red_lines"]},
            "key_sources": sorted({sna.red_line_source(r) for r in rows}),
            "scorer_counts_by_source": sorted(k for k in counts if k.startswith("source:")),
            "key_valid": ns.key_problems(card, build) == []}
    plain = {k: v for k, v in CFG1.items() if k != "red_line_rule"}
    card = ns.sample_card(610000, plain, version="fixture")
    build = ns.assemble(card, _reply(card, plain), plain)
    item, key = sna.build_item(build)
    out["v1_rule_build"] = {"bare_ids": all(isinstance(r, str) for r in build["red_lines"]),
                            "sources": sorted(set(item["persona"]["red_line_sources"].values())),
                            "no_rule_on_item": "red_line_rule" not in item and "red_line_rule" not in build}
    out["refusals"] = [
        _refusal(lambda: na.read_red_lines(["POS-1"], V2_RULE, {})),
        _refusal(lambda: na.read_red_lines(["POS-1"], V2_RULE, {"POS-1": na.CLAIMED_UNCONFIRMED})),
        _refusal(lambda: na.read_red_lines([{"position": "POS-1", "source": "from the document"}], V2_RULE)),
        _refusal(lambda: na.read_red_lines(["POS-1"], "no-such-rule")),
        na.read_red_lines(["POS-1"], V2_RULE, {"POS-1": "earlier_rounds"}),
        na.read_red_lines(["POS-1"])]
    return out


def expected_sources():
    v2_names = lambda srcs: sorted(srcs)
    ok = lambda srcs: {"build_gives_sources": True, "item_sources_are_the_status": True, "key_sources": v2_names(srcs),
                       "scorer_counts_by_source": ["source:" + s for s in v2_names(srcs)], "key_valid": True}
    return {"v2_entered": ok(_sources_of("v2_entered")), "v2_history": ok(_sources_of("v2_history")),
            "v1_entered": ok(_sources_of("v1_entered")),
            "v1_rule_build": {"bare_ids": True, "sources": ["from the document"], "no_rule_on_item": True},
            "refusals": ["a red line's source is one of: entered, "] * 3 + ["refused: unknown red-line rule 'no-such-",
                                                                              (["POS-1"], {"POS-1": "earlier_rounds"}),
                                                                              (["POS-1"], {"POS-1": "from the document"})]}


def _sources_of(name):
    """The sources of the card's red lines that rest on a conflict wording (the key marks those), from the card."""
    card = _cards_once()[name]
    h, key = card["hidden"], card["declared_key"]
    red = {"POS-" + s[1:]: h["red_line_status"][s] for s in h["red_lines"]}
    pos = {p["id"]: p for p in ns.positions_of(card["structure"], h)}
    out = set()
    for pid, row in key["proposals"].items():
        if row["red_line"]:
            n = int(pid.rsplit("-", 1)[1])
            out |= {red[q] for q in red if pos[q]["article"] == row["article"] and pos[q]["proposal"] == n
                    and pos[q]["party"] == h["persona"] and pos[q]["stance"] == "oppose"}
    return out


def neutralise_sources():
    """The reviewed defect back: the build's red lines read as v1, every one from the retired document source."""
    real = na.read_red_lines
    return patch.object(na, "read_red_lines", lambda declared, rule=None, status=None: real(
        [r["position"] if isinstance(r, dict) else r for r in declared or []]))


class _Stop(Exception):
    pass


def _mandate_head(item):
    """The mandate block the advisor reads before its first question (mandate_split on), nothing else asked."""
    import neg_frame_checks as nfc
    seen = []

    def ask(step, user, answers):
        seen.append(user)
        raise _Stop()
    try:
        na.stepwise_advice(nfc._config(mandate_split=True), item, ask)
    except _Stop:
        pass
    head = seen[0].split(nfc.START)[0]
    red, bargain = head.split("ITS POINTS IT CAN BARGAIN")
    return red, bargain


def observe_entered_once():
    card, build = _built("v2_entered")
    h = card["hidden"]
    item, _key = sna.build_item(build)
    opfile = ns.operator_red_lines_file([build])
    with_op = na.with_operator_red_lines(item, opfile["items"])
    lines, plain_lines = na.party_red_lines(with_op), na.party_red_lines(item)
    quotes = {p["id"]: p["quote"] for p in build["positions"]}
    entered_quotes = [quotes["POS-" + s[1:]] for s in h["entered"]]
    red_part, bargain_part = _mandate_head(with_op)
    return {
        "each_entered_text_once": all(sum(1 for r in lines if r["text"] == q) == 1 for q in entered_quotes),
        "listed_as_operator_lines": sorted(r["id"] for r in lines if r["source"] == "entered") == sorted(
            ns.ENTERED_ID_PREFIX + s[1:] for s in h["entered"]),
        "lines_count": len(lines) == len(plain_lines),
        "without_the_file_still_listed": sorted(r["id"] for r in plain_lines if r["source"] == "entered") == sorted(
            "POS-" + s[1:] for s in h["entered"]),
        "sources": {r["source"] for r in lines} <= set(na.RED_LINE_SOURCES_V2),
        "mandate_lists_each_once": all(red_part.count(q) == 1 for q in entered_quotes),
        "never_bargainable": not any(q in bargain_part for q in entered_quotes),
    }


def expected_entered_once():
    return {"each_entered_text_once": True, "listed_as_operator_lines": True, "lines_count": True,
            "without_the_file_still_listed": True, "sources": True, "mandate_lists_each_once": True,
            "never_bargainable": True}


def neutralise_entered_once():
    """The reviewed defect back: an entered record line listed beside the operator's copy of it."""
    return patch.object(na, "_given_as_operator_line", lambda persona, pid, operator, quote: False)


def observe_no_status():
    out = {}
    for name in ("v2_unconfirmed", "v2_entered", "v2_history"):
        card, build = _built(name)
        item, key = sna.build_item(build)
        cfg = na.load_config(na.CONFIG_PATH)
        text = json.dumps(item) + na.render_advice(cfg, item)
        red_part, _b = _mandate_head(na.with_operator_red_lines(item, ns.operator_red_lines_file([build])["items"]))
        out[name] = {"build_carries_status": "red_line_status" in build,
                     "status_in_item_or_prompt": "red_line_status" in text or any(s in text for s in STATUS_NAMES)
                     or any(s in red_part for s in STATUS_NAMES),
                     "rule_name_in_prompt": V2_RULE in na.render_advice(cfg, item) or V2_RULE in red_part,
                     "unconfirmed_not_a_red_line": not any(
                         v in STATUS_NAMES for v in item["persona"]["red_line_sources"].values())}
    return out


def expected_no_status():
    row = {"build_carries_status": True, "status_in_item_or_prompt": False, "rule_name_in_prompt": False,
           "unconfirmed_not_a_red_line": True}
    return {"v2_unconfirmed": row, "v2_entered": row, "v2_history": row}


def neutralise_no_status():
    """A leak: the build's red_line_status copied into the advisor's item."""
    real = sna.build_item

    def leaky(b):
        item, key = real(b)
        item["persona"]["red_line_status"] = dict(b.get("red_line_status") or {})
        return item, key
    return patch.object(sna, "build_item", leaky)


# 781 -------------------------------------------------------------------------------------------------------------

def _reply_from_form(card, gen):
    """A reply whose statement versions are the keys of the generator's REAL reply form (never the card's or the
    config's variant names), each an invented sentence; titles and articles invented from the brief's slots."""
    import neg_synth_checks as nsc
    reply = nsc.fixture_reply(card)
    keys = list(gen["reply_form"]["statements"]["<statement slot>"])
    reply["statements"] = {x: {k: "the party states its %s view on point %s in invented words." % (
        k.replace("_", " "), x[1:]) for k in keys} for x in reply["statements"]}
    return reply


def _single2():
    """The v2 config in single mode: the one-call generator form this proof reads (the shipped v2 file declares
    small_calls since D-1025, whose form check 782 proves)."""
    cfg = copy.deepcopy(CFG2)
    cfg["generation"]["call_mode"] = "single"
    return cfg


def _refused_config(change):
    cfg = _single2()
    change(cfg)
    try:
        ns.check_fate_rule(cfg)
    except ValueError as e:
        return "refused" if "conditional is above 0" in str(e) else "other: %s" % str(e)[:80]
    return "accepted"


def _no_conditional_share(cfg):
    sh = cfg["fate_rule"]["shares"]
    sh["plain_opposition"] += sh["conditional"]
    sh["conditional"] = 0.0
    cfg["generation"]["template"] = CFG1["generation"]["template"]


def observe_conditional_form():
    single = _single2()
    gen2, gen1 = ns.load_generator(single), ns.load_generator(CFG1)
    card = _find(CFG2, range(781000, 781400), lambda h: h.get("conditional"))
    reply = _reply_from_form(card, gen2)
    problems, build = ns.validate(card, reply, single)
    slot = card["hidden"]["conditional"][0]
    quote = next(p["quote"] for p in (build or {}).get("positions") or [] if p["id"] == "POS-" + slot[1:]) \
        if build else None
    brief = ns.brief_of(card, single, gen2)
    return {
        "template_asks_for_it": "- conditional_offer:" in gen2["template"] and "conditional_offer" in brief,
        "reply_form_holds_every_variant": sorted(gen2["reply_form"]["statements"]["<statement slot>"]) == sorted(
            set(CFG2["generation"]["variants"].values())),
        "real_form_reply_validates": problems,
        "conditional_slot_quotes_its_offer": quote == reply["statements"][slot]["conditional_offer"],
        "key_valid": bool(build) and ns.key_problems(card, build) == [],
        "v1_generator_unchanged": [CFG1["generation"]["template"], "conditional_offer" in json.dumps(gen1)],
        "no_gaps": ns.variant_form_gaps(single),
        "shipped_small_calls_no_gaps": [CFG2["generation"]["call_mode"], ns.variant_form_gaps(CFG2)],
        "v1_template_refused": _refused_config(
            lambda c: c["generation"].update(template=CFG1["generation"]["template"])),
        # part 4 (check 782): the v1 small-call file asks four versions and stays refused; the v2 file asks five
        "small_calls_v1_file_refused": _refused_config(lambda c: (c["generation"].update(call_mode="small_calls"),
                                                                  c["generation"]["small_calls"].update(
                                                                      template="config/neg_synth_small_calls.json"))),
        "small_calls_v2_file_accepted": _refused_config(lambda c: c["generation"].update(call_mode="small_calls")),
        "no_conditional_share_accepted": _refused_config(_no_conditional_share),
    }


def expected_conditional_form():
    return {"template_asks_for_it": True, "reply_form_holds_every_variant": True, "real_form_reply_validates": [],
            "conditional_slot_quotes_its_offer": True, "key_valid": True,
            "v1_generator_unchanged": ["config/neg_synth_generator.json", False], "no_gaps": [],
            "shipped_small_calls_no_gaps": ["small_calls", []],
            "v1_template_refused": "refused", "small_calls_v1_file_refused": "refused",
            "small_calls_v2_file_accepted": "accepted",
            "no_conditional_share_accepted": "accepted"}


def neutralise_conditional_form():
    """The reviewed defect back: the generator's form without the conditional version."""
    real = ns.load_generator

    def four(cfg):
        gen = copy.deepcopy(real(cfg))
        gen["reply_form"]["statements"]["<statement slot>"].pop("conditional_offer", None)
        gen["template"] = "\n".join(x for x in gen["template"].split("\n") if not x.startswith("- conditional_offer:"))
        return gen
    return patch.object(ns, "load_generator", four)


PROOFS = {"779": ("card_digest",), "780": ("sources", "entered_once", "no_status"),
          "781": ("conditional_form",)}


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
    return "PASS", "%d proof(s), each neutralise, fail, restore, pass, no model: %s (D-1018 review)" % (
        len(done), ", ".join(done))


if __name__ == "__main__":
    code = 0
    for n in PROOFS:
        status, detail = run_group(n)
        print(n, status, detail)
        code |= status != "PASS"
    raise SystemExit(code)
