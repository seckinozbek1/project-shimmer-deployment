#!/usr/bin/env python3
"""Checks 782 to 787, 805, 806 and 807 (D-1017 to D-1021, D-1080, D-1082; NEG-SYNTH-A): the part 4 stage 0 pieces left after the 27 November review
fixes of sampler v2, proven on fixtures.

  782 v2 small-call prompts (config/neg_synth_small_calls_v2.json): the statement call asks the conditional offer as
      a fifth version and says not to refer to what the party said in other rounds; the earlier call writes the
      round-before version of each wording whose article was in the previous round's text, from the same Python
      start as the revision; a reply made by a fake model from the REAL v2 prompts (it reads the labels and starts
      the prompts ask for, never the card) validates and assembles a v2 card with conditional slots and earlier
      rounds; the prompts are identical across hidden draws; tools/neg_synth.check_fate_rule accepts the v2 config
      in small_calls mode and still refuses the v1 small-call file;
  783 the statement-text screen (tools/neg_synth_cue.statement_screen, config/neg_synth_v2.json
      screens.statement_text): on v2 fixture items whose statements carry random words nothing is flagged; whose
      statements name their wording's class (what v2 statements show by design) the within-class null is not
      beaten, while a null shuffled across classes would be; whose statements name the fate the margin and the
      ceiling flags are raised; a class under the declared minimum is left out and counted;
  784 the siblings check (tools/neg_synth_cue.siblings_check): the cue screen run as declared and again without its
      siblings feature names the flags that rest on the count of competing wordings alone (v2's one winner per
      article makes fates lean on it): on invented rows whose fates follow that count it names them, on rows whose
      fates do not it names none; the cue screen's own rule and output are unchanged;
  785 the red-line step asks an entered line once: on a v2 item carrying the operator's lines (mandate_split on),
      the advised party's entered record line is asked as the operator's line only (once per proposal, as every
      operator line), never a second time as a record line; with no operator lines given it is asked as a record
      line; an item under red-line rule v1 asks exactly as before;
  786 the labeller and a conditional statement: the v1 labelling prompt has no conditional_offer field (it cannot
      label one), so config/neg_synth_v2.json names config/neg_synth_labeller_v2.json, the v1 prompt plus that field
      in firm_limit's style, asked of every party's statement; labels read from it carry `conditional`, and
      label-compare holds them to the card's conditional offers (a wrong one drops the item, with its own
      agreement); the v1 template renders and reads exactly as before; the sealed label pass refuses the v2 template;
  787 scorer v2 (tools/score_neg_advisor.py): a v2 build carries each proposal's key status (the card's), the key
      reads it (never the advisor's item), and the report gives M10 and M4 on decidable and cannot_tell rows apart
      (abstention not assessable while the advice form offers no cannot-tell answer), never in the bar; a v1
      fixture's report is byte for byte what the scorer gave before the v2 path (its SHA-256 pinned);
  788 to 792, the review fixes of 6d2ce347: a key-status cell pools only items with rows of its status (788); the
      statement screen exits 3 when not assessable, the siblings check only on rests_on_siblings, and the ceiling
      flag is not assessable on a batch with a class left out, and then the screen exits 3, never a silent 0
      (789); an earlier version copying the lead-in, another wording or its own revision is refused and asked
      again, while one sharing with its revision only the first token past the kept start is accepted (790); an
      entered red line the operator's file lacks is still asked once (791); a D-748 reading of a conditional offer
      (card oppose, label accept) holds its item apart, any other wrong stance there drops it, a missing
      conditional field is counted (792).
  793 (D-1013, D-1025) the v2 config in small_calls mode with the Claude API generator active: a 1-item v2
      development card runs end to end through tools/neg_synth_api.ApiGenerator on a fake client (the registry's
      alias on its live list; no network, no key file: a fixture key loader), the conditional_offer and earlier calls
      asked, one reply record per call, the cost from the pricing rows recorded and under the cap, and the item
      assembled by `assemble --config config/neg_synth_v2.json --generator-mode api`; a cap under the item's spend
      stops the step before the call that would pass it; a deprecated model record, or no deprecations-page reading,
      stops it (the latter before the key is read).
  805 (D-1079, D-1080; GEN_API4) the statement retry of config/neg_synth_small_calls_v2.json asks only the failing
      versions and the new statement example is held to its rules: two blanked versions get a retry asking exactly those
      two with the three good versions byte-equal and listed as kept; of equal versions all but the first are asked;
      five retry reply shapes (a WORDING line, no label, a reply at the allowance, all five lines rewritten, a copy of
      the example) leave every good version untouched; the example shares no five-word run with the templates, the
      retry context, the rules, the preamble or the v2 config, has five distinct lines inside the statement band with a
      clean parse and no option or identifier word; the revision and earlier prompts name the wording's own next word
      (defined also when none follows) and no prompt keeps a placeholder in braces; the v1 file's retry asks every
      version with its prompt byte for byte as before; the largest prompt is held against the 3,500 limit.
  807 (D-1082 round 1, the operator's 18:55 word; the eight findings of the extra review, all behind retry_detail
      own_field): the earlier example keeps its own start and no named stock window of the examples is left (r1_examples,
      findings 2 and 5); a start miss is retried with the opening-words reason (r1_start_reason, 1); the four start
      prompts carry the punctuation and quotation sentence (r1_start_sentence, 3); a revision and an earlier version
      written after a slot retry get their one retry in an explicit pass (r1_rewritten, 4); a reply at the allowance
      still fails its last field under own_field, D-999's rule restored (r1_at_allowance, 6, round 2); the chapeau retry says to share no five-word run with the wordings (r1_chapeau, 7); the
      earlier prompts list the siblings' revisions and earlier versions (r1_siblings, 8); the lengthened prompts stay
      under the 3,500 limit (r1_budget); the v1 file and the v2 file without the key are as before (r1_v1_bytes).
      Round 2 (a blind review of 51a9571a): a refresh and a rewritten field's first writing are flagged apart, never
      counted as retries, also by neg_synth_gen.measure (r2_first_writings); a statement context naming asked and kept
      is filled on every path (r2_statement_context); every v1 byte proof (805 v1_file, 806 own_v1_bytes, r1_v1_bytes)
      compares with the SHA-256 values V1_REF taken from the code of ba91ceef, regenerated by `--v1-reference`.
Each proof is run as built (passes), neutralised (must fail), restored and run again (passes). No model, no
network, no real card: every card is drawn here from fixture seeds, every reply is invented by Python, and nothing
is written inside the repository.
"""
from __future__ import annotations

import copy
import random
import re
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_synth as ns  # noqa: E402
import neg_synth_small as nss  # noqa: E402

CFG1 = ns.load_config()
CFG2 = ns.load_config(ns.CONFIG_V2_PATH)
sna, na = ns.sna, ns.na


def small_cfg2():
    """The v2 config in small_calls mode (the mode the Claude API step runs; the shipped file declares it since
    D-1025, and the copy keeps these proofs independent of that line)."""
    cfg = copy.deepcopy(CFG2)
    cfg["generation"]["call_mode"] = "small_calls"
    return cfg


def _find(cfg, seeds, want):
    for seed in seeds:
        try:
            card = ns.sample_card(seed, cfg, version="fixture")
        except ns.SeedRefused:
            continue
        if want(card):
            return card
    raise AssertionError("no fixture seed gave the card the proof needs")


_CONS, _VOW = "bcdfghjklmnprstvz", "aeiou"


def _words(rng, n):
    return ["".join(rng.choice(_CONS) + rng.choice(_VOW) for _ in range(3)) for _ in range(n)]


# 782 -------------------------------------------------------------------------------------------------------------

def form_fake(salt="782"):
    """A fake model that answers each small call from what its prompt asks: the labels after "starting with", the
    count it names, and the start a revision or earlier version must keep. It never sees a card."""
    rng = random.Random("neg-synth-v2-part4:" + salt)
    sent = lambda n: " ".join(_words(rng, n)) + "."
    start_of = re.compile(r'begin with exactly these words, unchanged and in the same order: "(.*?)"\.')

    def generate(prompt):
        if "Write a short title for each of the" in prompt:
            n = int(re.search(r"each of the (\d+) articles", prompt).group(1))
            return "\n".join("TITLE: %s" % " ".join(_words(rng, 3)) for _ in range(n))
        if "Write its full text" in prompt:
            return "TEXT: %s\n\n%s" % (sent(20), sent(15))
        if "Write one lead-in sentence" in prompt:
            n = int(re.search(r"Then write (\d+) competing", prompt).group(1))
            return "\n".join(["LEAD-IN: " + sent(12)] + ["WORDING: " + sent(20) for _ in range(n)])
        m = start_of.search(prompt)
        if m:
            asked = re.search(r"on one line starting with ([A-Z][A-Z -]*?): \.", prompt) or \
                re.search(r"Form to fill:\n([A-Z][A-Z -]*?): \.\.\.", prompt)
            label = asked.group(1)
            return "%s: %s %s" % (label, m.group(1), sent(9))
        labels = re.findall(r"a line starting with ([A-Z][A-Z ]*?): where", prompt)
        return "\n".join("%s: %s" % (lab, sent(12)) for lab in labels)
    return generate


def _v2_card():
    """A v2 card with a conditional slot and a wording whose article was in the previous round's text."""
    return _find(CFG2, range(782000, 782600), lambda c: c["hidden"].get("conditional")
                 and ns.earlier_slots(c["structure"]))


def _other_hidden(card):
    """The same seed's structure with a later hidden attempt (other persona, classes, stances, fates)."""
    for attempt in range(card["hidden_attempt"] + 1, card["hidden_attempt"] + 60):
        h = ns.draw_hidden_v2(card["seed"], card["structure"], CFG2, attempt)
        if h != card["hidden"]:
            return dict(card, hidden=h)
    raise AssertionError("no other hidden draw")


def _spy(gen):
    calls = []

    def g(prompt):
        calls.append(prompt)
        return gen(prompt)
    return g, calls


def observe_small_v2():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    g, calls = _spy(form_fake())
    reply, record = nss.generate_item(card, cfg, g)
    problems, build = ns.validate(card, reply, cfg)
    g2, calls2 = _spy(form_fake())
    nss.generate_item(_other_hidden(card), cfg, g2)
    earlier = ns.earlier_slots(card["structure"])
    stmt = [p for p in calls if "Write five versions" in p]
    cond = card["hidden"]["conditional"][0]
    quote = {p["id"]: p["quote"] for p in (build or {}).get("positions") or []}
    pid = lambda w: "P-%s-%s" % tuple(w.rsplit(".", 1))
    single = copy.deepcopy(cfg)
    single["generation"]["call_mode"] = "single"
    return {
        "schema": small["schema"],
        "five_versions": list(nss.variant_labels(small)),
        "valid": problems,
        "key_valid": bool(build) and ns.key_problems(card, build) == [],
        "conditional_quoted": bool(build) and quote.get("POS-" + cond[1:]) == reply["statements"][cond][
            "conditional_offer"],
        "earlier_in_build": sorted((build or {}).get(ns.EARLIER_BUILD_FIELD) or {}) == sorted(pid(w) for w in earlier),
        "earlier_starts_like_revision": all(
            nss.start_kept(reply["articles"][w.split(".")[0]]["wordings"][w]["wording"],
                           reply["articles"][w.split(".")[0]]["wordings"][w][ns.EARLIER_KEY],
                           nss.revision_start(reply["articles"][w.split(".")[0]]["wordings"][w]["wording"], cfg)[0])
            for w in earlier),
        "earlier_calls": record["calls_by_kind"].get("earlier") == len(earlier),
        "no_earlier_on_new_or_round_one": all(w.split(".")[0] in card["structure"]["previous_ids"] for w in earlier),
        "other_rounds_sentence_in_every_statement_call": bool(stmt) and all(
            "Do not refer to what the party said in other rounds." in p for p in stmt),
        "prompts_identical_across_hidden_draws": calls == calls2,
        "no_retry": record["retries"] == 0,
        "accepted_in_small_calls": ns.check_fate_rule(cfg)["name"] == ns.FATE_RULE_V2,
        "v1_small_file_refused": _refused(lambda c: c["generation"]["small_calls"].update(
            template="config/neg_synth_small_calls.json")),
        "single_mode_reads_no_earlier": not ns.asks_earlier(single) and not ns.asks_earlier(CFG1),
    }


def _refused(change):
    cfg = small_cfg2()
    change(cfg)
    try:
        ns.check_fate_rule(cfg)
    except ValueError as e:
        return "refused" if "conditional is above 0" in str(e) else "other"
    return "accepted"


def expected_small_v2():
    return {"schema": "neg-synth-small-calls-v2",
            "five_versions": ["in_favour", "against", "firm_limit", "conditional_offer", "accepting"],
            "valid": [], "key_valid": True, "conditional_quoted": True, "earlier_in_build": True,
            "earlier_starts_like_revision": True, "earlier_calls": True, "no_earlier_on_new_or_round_one": True,
            "other_rounds_sentence_in_every_statement_call": True, "prompts_identical_across_hidden_draws": True,
            "no_retry": True, "accepted_in_small_calls": True, "v1_small_file_refused": "refused",
            "single_mode_reads_no_earlier": True}


def neutralise_small_v2():
    """The four v1 versions back: no statement call asks the conditional offer."""
    return patch.object(nss, "variant_labels", lambda small: nss.VARIANT_LABELS)


def observe_earlier_retry():
    """An earlier version that does not keep its start is a failed field, asked again once from the same start."""
    cfg = small_cfg2()
    card = _v2_card()
    base = form_fake("782r")
    seen = {"n": 0}

    def g(prompt):
        if "was on the table in the round before" in prompt and seen["n"] == 0:
            seen["n"] += 1
            return "EARLIER: " + " ".join(_words(random.Random(1), 18)) + "."
        return base(prompt)
    reply, record = nss.generate_item(card, cfg, g)
    problems, build = ns.validate(card, reply, cfg)
    return {"valid": problems, "earlier_start_failed": record["failed_fields"].get("earlier_start"),
            "retried_once": record["retries_by_kind"].get("retry_earlier"),
            "units": sorted({nss.unit_of(c)[0] for c in ("reply_form:earlier:A1.1", "words:earlier:A1.1",
                                                         "earlier_share:A1.1")})}


def expected_earlier_retry():
    return {"valid": [], "earlier_start_failed": 1, "retried_once": 1, "units": ["earlier"]}


def neutralise_earlier_retry():
    """The start check off: an earlier version that drops its start is kept."""
    return patch.object(nss, "start_kept", lambda wording, revision, k: True)


# 783 -------------------------------------------------------------------------------------------------------------

import neg_synth_cue as cue  # noqa: E402


def fast_cfg(cfg):
    """The declared screen settings with fewer permutations, resamples and epochs, so the proof runs in seconds;
    every rule (margin, folds, null, minimum, ceiling) is the declared one."""
    out = copy.deepcopy(cfg)
    out["screens"]["cue"].update(permutations=3, bootstrap=300, epochs=12)
    return out


def _v2_batch(n, start):
    cards, s = [], start
    while len(cards) < n:
        try:
            cards.append(ns.sample_card(s, CFG2, version="fixture"))
        except ns.SeedRefused:
            pass
        s += 1
    return cards


def _builds(cards, cfg, words_of=None):
    """Builds of fixture replies; `words_of(card, slot)` gives a slot's statement words (else random words)."""
    out = []
    for card in cards:
        rng = random.Random("783:%s" % card["item_id"])
        view = ns.brief_view(card)
        reply = {"titles": {a: " ".join(_words(rng, 3)) for a in view["titles"]}, "articles": {}, "statements": {}}
        for a in view["articles"]:
            if a["agreed"]:
                reply["articles"][a["id"]] = {"agreed_text": " ".join(_words(rng, 30)) + "."}
                continue
            body = {"chapeau": " ".join(_words(rng, 12)) + ".", "wordings": {}}
            for x in a["slots"]:
                w = _words(rng, 20)
                body["wordings"][x] = {"wording": " ".join(w) + ".", "revision": " ".join(w[:12] + _words(rng, 8)) + "."}
            reply["articles"][a["id"]] = body
        for x in view["statements"]:
            extra = words_of(card, x) if words_of else []
            reply["statements"][x["slot"]] = {v: " ".join(_words(rng, 10) + extra) + "." for v in sorted(
                set(cfg["generation"]["variants"].values()))}
        out.append(ns.assemble(card, reply, cfg))
    return out


def _wording_of(card, x):
    return "P-%s-%s" % (x["article"], x["wording"].rsplit(".", 1)[1]) if x["wording"] else None


def _marker(kind):
    """A statement's extra word naming its wording's class or fate (a fixed made-up word per value)."""
    def words(card, x):
        pid = _wording_of(card, x)
        if pid is None:
            return []
        row = card["declared_key"]["proposals"][pid]
        value = row["class"] if kind == "class" else row["fate"]
        return ["zq" + "".join(ch for ch in value if ch.isalpha())] * 3
    return words


BATCH = None


def _batch():
    global BATCH
    if BATCH is None:
        BATCH = _v2_batch(30, 783000)
    return BATCH


def _screen(words_of):
    cards = _batch()
    cfg = fast_cfg(CFG2)
    out = cue.statement_screen(cue.statement_rows(cards, _builds(cards, CFG2, words_of), cfg), cfg)
    return {t: (v.get("flag_margin"), v.get("flag_ceiling")) for t, v in out["targets"].items()}, out


def observe_statement_screen():
    random_text, out = _screen(None)
    class_text, _o = _screen(_marker("class"))
    fate_text, _o = _screen(_marker("fate"))
    st = copy.deepcopy(CFG2["screens"]["statement_text"])
    cfg = fast_cfg(CFG2)
    rows = [{"item": "I%d" % (i // 3), "text": "", "fate": "kept" if i % 2 else "open", "m10": "settled",
             "class": "barred" if i < 3 else "uncontested"} for i in range(12)]
    small = cue.statement_target(rows, "fate", cfg["screens"]["cue"], dict(st, min_rows_per_class=5))
    leaks = json_free(out)
    return {"random_text": random_text, "class_text": class_text, "fate_text": fate_text,
            "small_class_left_out": [small["classes_left_out"], small["rows_left_out"]],
            "counts_only": leaks,
            "refuses_a_build_without_its_card": _refusal(lambda: cue.statement_rows([], _builds(_batch()[:1], CFG2),
                                                                                    CFG2))}


def json_free(out):
    """True when the screen's output holds no text, id or row: only numbers, flags, class names and figures."""
    import json
    text = json.dumps(out)
    return not any(c["item_id"] in text for c in _batch()) and "zq" not in text and "POS-" not in text


def _refusal(fn):
    try:
        fn()
        return "accepted"
    except ValueError as e:
        return str(e)[:30]


def expected_statement_screen():
    none = {"fate": (False, None), "m10": (False, False)}
    return {"random_text": none, "class_text": none, "fate_text": {"fate": (True, None), "m10": (True, True)},
            "small_class_left_out": [["barred"], 3], "counts_only": True,
            "refuses_a_build_without_its_card": "refused: the statement-text sc"}


def neutralise_statement_screen():
    """A null shuffled across classes: what the class tells by design is then read as a leak."""
    def across(labels, classes, rng):
        out = list(labels)
        rng.shuffle(out)
        return out
    return patch.object(cue, "within_class", across)


# 784 -------------------------------------------------------------------------------------------------------------

def _sibling_rows(tied, n_items=40, seed=784):
    """Cue rows over invented items (random wording words, three to one competing wordings): with `tied` the fate
    follows the count of competing wordings alone (as v2's one winner per article makes it lean), else it is drawn
    apart from it. Each row as neg_synth_cue.rows_of_builds gives it."""
    rng = random.Random("784:%s:%d" % (tied, seed))
    rows = []
    for i in range(n_items):
        for sib in (1, 2, 3):
            for _k in range(sib):
                fate = (("kept" if sib == 1 else "removed" if sib == 2 else "open") if tied
                        else rng.choice(("kept", "changed", "removed", "open")))
                rows.append({"item": "I%03d" % i, "text": " ".join(_words(rng, 20)) + ".", "siblings": sib,
                             "fate": fate, "conflict": rng.choice(("conflict", "no_conflict")),
                             "m10": ns.m10_class(CFG2, fate)})
    return rows


def observe_siblings():
    cfg = fast_cfg(CFG2)
    out = {}
    for name, tied in (("tied_to_siblings", True), ("apart_from_siblings", False)):
        got = cue.siblings_check(_sibling_rows(tied), cfg)
        out[name] = {"rests_on_siblings": got["rests_on_siblings"], "flagged_without": got["flagged_without"]}
    out["cue_rule_unchanged"] = cue.screen(_sibling_rows(True), cfg)["flagged"] == sorted(
        set(out["tied_to_siblings"]["rests_on_siblings"]) | set(out["tied_to_siblings"]["flagged_without"]))
    return out


def expected_siblings():
    return {"tied_to_siblings": {"rests_on_siblings": ["fate", "m10"], "flagged_without": []},
            "apart_from_siblings": {"rests_on_siblings": [], "flagged_without": []}, "cue_rule_unchanged": True}


def neutralise_siblings():
    """The check blinded: the second run keeps the siblings feature."""
    return patch.object(cue, "features_without_siblings", lambda row: cue.features(row))


# 785 -------------------------------------------------------------------------------------------------------------

START = "A proposal on the table"


def _generic_ask(item, asked):
    """A scripted model for any item: every choice step answers its first declared label, red_line answers no, a
    generated step answers the proposal it is about. Each ask is kept as (step, the question after its frame)."""
    texts = {p["text"]: p["id"] for a in item["articles"] for p in a["proposals"]}

    def ask(step, user, answers):
        at = user.find(START)
        q = user[at:] if at >= 0 else user
        asked.append((step, q))
        if not answers:
            hit = next(((i, t) for t, i in texts.items() if t in q), None)
            return "%s: %s" % hit if hit else "A middle ground wording for the fixture"
        label = "no" if step == "red_line" and "no" in answers else answers[0]
        return label, {a: (0.9 if a == label else 0.1 / max(1, len(answers) - 1)) for a in answers}
    return ask


def _red_asks(item, config):
    asked = []
    na.stepwise_advice(config, item, _generic_ask(item, asked))
    return [q for step, q in asked if step == "red_line"], asked


def _entered_item(with_file=True):
    import neg_synth_v2_review_checks as rc
    card, build = rc._built("v2_entered")
    item, _key = sna.build_item(build)
    if with_file:
        item = na.with_operator_red_lines(item, ns.operator_red_lines_file([build])["items"])
    quotes = {p["id"]: p["quote"] for p in build["positions"]}
    return item, [" ".join(quotes["POS-" + s[1:]].split()) for s in card["hidden"]["entered"]]


def _v1_rule_item():
    import neg_synth_v2_review_checks as rc
    plain = {k: v for k, v in CFG1.items() if k != "red_line_rule"}
    for seed in range(785000, 785400):
        try:
            card = ns.sample_card(seed, plain, version="fixture")
        except ns.SeedRefused:
            continue
        if card["hidden"]["red_lines"]:
            build = ns.assemble(card, rc._reply(card, plain), plain)
            item, _k = sna.build_item(build)
            pid = item["persona"]["red_lines"][0]
            quote = next(p["quote"] for p in item["positions"] if p["id"] == pid)
            # an operator line of its own (#278) beside the record line, so both kinds are asked
            return na.with_operator_red_lines(item, {item["item_id"]: [{"id": "OP-9", "text": "invented limit"}]}), quote
    raise AssertionError("no v1-rule fixture card with a red line")


def observe_red_line_once():
    import neg_frame_checks as nfc
    config = nfc._config(mandate_split=True)
    item, entered = _entered_item()
    asks, _all = _red_asks(item, config)
    proposals = sum(len(a["proposals"]) for a in item["articles"])
    per = [sum(1 for q in asks if e in " ".join(q.split())) for e in entered]
    plain_item, _e = _entered_item(with_file=False)
    plain_asks, _a = _red_asks(plain_item, config)
    v1_item, v1_quote = _v1_rule_item()
    v1_asks, v1_all = _red_asks(v1_item, config)
    with patch.object(na, "_asked_as_record_line", lambda persona, pid, operator, quote: True):
        v1_old, v1_old_all = _red_asks(v1_item, config)
    return {
        "entered_asked_once_per_proposal": per == [proposals] * len(entered),
        "without_the_file_asked_as_record_line": all(
            sum(1 for q in plain_asks if e in " ".join(q.split())) == 1 for e in entered),
        "v1_rule_asks_unchanged": v1_all == v1_old_all and any(v1_quote in q for q in v1_asks),
    }


def expected_red_line_once():
    return {"entered_asked_once_per_proposal": True, "without_the_file_asked_as_record_line": True,
            "v1_rule_asks_unchanged": True}


def neutralise_red_line_once():
    """The defect back: every record red line asked as a record line, beside the operator's copy of it."""
    return patch.object(na, "_asked_as_record_line", lambda persona, pid, operator, quote: True)


# 786 -------------------------------------------------------------------------------------------------------------

def _label_reply(card, sheet, position, t, flip=None):
    """A labeller reply written from the card (what a perfect labeller would say), in the template's own form."""
    import json
    pos = {p["id"]: p for p in ns.positions_of(card["structure"], card["hidden"])}[position["id"]]
    art = next(a for a in sheet["articles"] if a["id"] == pos["article"])
    out = {"article": pos["article"], "wording": t["whole"] if pos["proposal"] is None else str(pos["proposal"]),
           "stance": pos["stance"],
           "firm_limit": "yes" if ("S" + position["id"][4:]) in card["hidden"]["red_lines"] else "no"}
    if "conditional_values" in t:
        cond = ("S" + position["id"][4:]) in card["hidden"].get("conditional", ())
        out["conditional_offer"] = "yes" if cond != (flip == position["id"]) else "no"
    del art
    return json.dumps(out)


def observe_labeller_conditional():
    import neg_synth_label as nsl
    import neg_synth_v2_review_checks as rc
    t1, t2 = nsl.load_template(CFG1), nsl.load_template(CFG2)
    card = _find(CFG2, range(786000, 786600), lambda c: c["hidden"].get("conditional"))
    build = ns.assemble(card, rc._reply(card, CFG2), CFG2)
    sheet = ns.label_sheet(build)
    slot = card["hidden"]["conditional"][0]
    cpos = next(p for p in sheet["positions"] if p["id"] == "POS-" + slot[1:])
    other = next(p for p in sheet["positions"] if p["party"] != cpos["party"])
    labels = {}
    for p in sheet["positions"]:
        lab, why = nsl.read_answer(_label_reply(card, sheet, p, t2), sheet, p, t2)
        labels.setdefault(card["item_id"], {})[p["id"]] = lab if why is None else None
    wrong = {}
    for p in sheet["positions"]:
        lab, why = nsl.read_answer(_label_reply(card, sheet, p, t2, flip=cpos["id"]), sheet, p, t2)
        wrong.setdefault(card["item_id"], {})[p["id"]] = lab
    good, bad = ns.compare_labels([card], labels), ns.compare_labels([card], wrong)
    v1_lab, _w = nsl.read_answer(_label_reply(card, sheet, cpos, t1), sheet, cpos, t1)
    try:
        nsl.refuse_conditional_in_pass(t2)
        refused = "accepted"
    except ValueError as e:
        refused = str(e)[:40]
    return {
        "v1_has_no_conditional_field": not nsl.asks_conditional(t1) and "conditional_offer" not in nsl.render(sheet, cpos, t1),
        "v2_asks_every_party": all(t2["conditional_field"] in nsl.render(sheet, p, t2) for p in (cpos, other)),
        "v2_label_reads_it": labels[card["item_id"]][cpos["id"]].get("conditional"),
        "v1_label_keys": sorted(v1_lab),
        "compare_keeps_a_right_label": [good["kept"], good["conditional"]["rows"] > 0],
        "compare_drops_a_wrong_one": [bad["kept"], bad["dropped"]],
        "v2_config_names_it": CFG2["labeller"]["template"],
        "pass_refuses_v2": refused,
        "v1_pass_accepts": nsl.refuse_conditional_in_pass(t1) is None,
    }


def expected_labeller_conditional():
    return {"v1_has_no_conditional_field": True, "v2_asks_every_party": True, "v2_label_reads_it": True,
            "v1_label_keys": ["article", "proposal", "red_line", "stance"],
            "compare_keeps_a_right_label": [1, True], "compare_drops_a_wrong_one": [0, 1],
            "v2_config_names_it": "config/neg_synth_labeller_v2.json",
            "pass_refuses_v2": "refused: the sealed label pass has no co", "v1_pass_accepts": True}


def neutralise_labeller_conditional():
    """The form gone: the v2 template read as if it asked no conditional_offer field."""
    import neg_synth_label as nsl
    return patch.object(nsl, "asks_conditional", lambda t: False)


# 787 -------------------------------------------------------------------------------------------------------------

def _scored(cfg, seeds, real_first=0):
    """(items, keys, arms) of fixture cards of `cfg`: the first `real_first` builds relabelled real, the rest
    synthetic; arm system repeats the key (the perfect arm), arm B1 answers every proposal counter (a constant)."""
    import json
    import neg_synth_checks as nsc
    items, keys = {}, {}
    n = 0
    for seed in seeds:
        try:
            card = ns.sample_card(seed, cfg, version="fixture")
        except ns.SeedRefused:
            continue
        b = ns.assemble(card, nsc.fixture_reply(card) if cfg is CFG1 else _reply_all(card, cfg), cfg)
        if n < real_first:
            b = dict(b, item_id="real-%02d" % n, synthetic=False)
        n += 1
        item, key = sna.build_item(b)
        items[item["item_id"]], keys[item["item_id"]] = item, key
    ids = sorted(items)

    def constant(item, key):
        value = {"proposals": [{"id": pid, "conflict": "conflict", "stance": "counter", "reasons": ["PAR-1"]}
                               for pid in sorted(key["proposals"])], "trades": [], "approach": [], "alignment": [],
                 "state": []}
        return na.parse_advice(json.dumps(value), item)
    arms = {"system": ({"rows": [{"form": "advice", "group": "system_advice", "item_id": i,
                                  "reply": nsc._key_reply(items[i], keys[i]), "audit": {}} for i in ids]},
                       "system_advice"),
            "B1": ({"rows": [{"form": "advice", "group": "b1", "item_id": i, "reply": constant(items[i], keys[i])}
                             for i in ids]}, "b1")}
    return items, keys, arms


def _reply_all(card, cfg):
    import neg_synth_v2_review_checks as rc
    return rc._reply(card, cfg)


V1_SEEDS = range(787000, 787016)


# The SHA-256 of v1_report_bytes() computed with tools/score_neg_advisor.py as it stood before the v2 path
# (0699393d, unchanged since 7cbf0770), and again after it: the same bytes (87,264). A later change of the v1
# report moves it, and then this proof names it.
V1_REPORT_SHA256 = "205429e9b3d0a0a70cf94db93c1cdc840dccc342319defc1ad2c3fc2b52167ee"


def v1_report_bytes():
    """The report of the saved v1 fixture (16 v1 cards, 6 relabelled real), as sorted JSON bytes."""
    import json
    items, keys, arms = _scored(CFG1, V1_SEEDS, real_first=6)
    rep = sna.report(items, keys, arms, resamples=200, python_step=False)
    return json.dumps(rep, sort_keys=True, default=str).encode("utf-8")


def observe_v1_bytes():
    import hashlib
    b = v1_report_bytes()
    return {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b), "no_key_status": b'"key_status"' not in b}


def expected_v1_bytes():
    return {"sha256": V1_REPORT_SHA256, "bytes": 87264, "no_key_status": True}


def neutralise_v1_bytes():
    """A v2 status read into every key, v1 ones too: the v1 report would no longer be byte for byte."""
    real = sna.build_item

    def everywhere(b):
        if b.get("key_status") is None and b.get("part") != "G":
            ids = [p for p in real(b)[1]["proposals"]]
            b = dict(b, key_status={p: "decidable" for p in ids})
        return real(b)
    return patch.object(sna, "build_item", everywhere)


def observe_v2_status():
    import json
    seeds = range(787100, 787160)
    cards = []
    for seed in seeds:
        try:
            cards.append(ns.sample_card(seed, CFG2, version="fixture"))
        except ns.SeedRefused:
            continue
        if len(cards) == 24:
            break
    builds = [ns.assemble(c, _reply_all(c, CFG2), CFG2) for c in cards]
    carried = all(b.get("key_status") == {pid: r["key_status"] for pid, r in c["declared_key"]["proposals"].items()}
                  for b, c in zip(builds, cards))
    items, keys = {}, {}
    leak = False
    for b in builds:
        item, key = sna.build_item(b)
        items[item["item_id"]], keys[item["item_id"]] = item, key
        text = json.dumps(item)
        leak |= "key_status" in text or "decidable" in text
    ids = sorted(items)
    arms = {"system": ({"rows": [{"form": "advice", "group": "system_advice", "item_id": i,
                                  "reply": __import__("neg_synth_checks")._key_reply(items[i], keys[i]), "audit": {}}
                                 for i in ids]}, "system_advice")}
    rep = sna.report(items, keys, arms, resamples=200, python_step=False)
    ks = (rep.get("synthetic") or {}).get("key_status") or {}
    want_rows = {s: sum(1 for k in keys.values() for r in k["proposals"].values() if r.get("key_status") == s)
                 for s in sna.KEY_STATUSES}
    arm = (ks.get("by_arm") or {}).get("system") or {}
    m10_all = rep["synthetic"]["M10"]["by_arm"]["system"].get("rows")
    bad = dict(builds[0], key_status={p: "maybe" for p in builds[0]["key_status"]})
    try:
        sna.build_item(bad)
        refused = "accepted"
    except ValueError as e:
        refused = str(e).split(": ", 1)[1][:30]
    return {"build_carries_card_status": carried, "status_never_in_item": not leak,
            "rows_by_status": ks.get("rows") == want_rows and all(want_rows.values()),
            "m10_rows_partition": sum(arm.get(s, {}).get("M10_rows", -1) for s in sna.KEY_STATUSES) == m10_all,
            "figures_apart": sorted(arm), "abstention": (ks.get("abstention") or {}).get("assessable"),
            "not_in_the_bar": "key_status" not in json.dumps(rep["synthetic"].get("bar")),
            "bad_status_refused": refused}


def expected_v2_status():
    return {"build_carries_card_status": True, "status_never_in_item": True, "rows_by_status": True,
            "m10_rows_partition": True, "figures_apart": ["cannot_tell", "decidable"], "abstention": False,
            "not_in_the_bar": True, "bad_status_refused": "key_status gives every proposa"}


def neutralise_v2_status():
    """The v2 path gone: the build's key status not read into the key."""
    real = sna.build_item
    return patch.object(sna, "build_item", lambda b: real({k: v for k, v in b.items() if k != "key_status"}))


# 788 -------------------------------------------------------------------------------------------------------------

def _status_fixture():
    """(per_arm, keys) of 12 invented headline items, two decidable rows each; one item (I00) alone holds
    cannot_tell rows, so the cannot_tell cells have one cluster although 12 items are scored."""
    from collections import Counter
    head = sna.HEADLINE[0]
    keys, parts = {}, {}
    for n in range(12):
        i = "I%02d" % n
        props = {"P-1": {"key_status": "decidable"}, "P-2": {"key_status": "decidable"}}
        m10 = {"decidable": Counter({("movable", "movable"): 1, ("settled", "movable" if n % 3 else "settled"): 1}),
               "cannot_tell": Counter()}
        m4 = {"decidable": Counter({"hit": 1 + n % 2, "miss": 1})}
        if n == 0:
            props["P-3"] = {"key_status": "cannot_tell"}
            m10["cannot_tell"] = Counter({("movable", "settled"): 1, ("settled", "settled"): 1})
            m4["cannot_tell"] = Counter({"hit": 1, "miss": 1})
        keys[i] = {"part": head, "proposals": props}
        parts[i] = dict({"M10:" + s: c for s, c in m10.items()}, **{"M4:" + s: c for s, c in m4.items()})
    return {"A": parts}, keys


def observe_status_cells():
    per_arm, keys = _status_fixture()
    rep = sna.key_status_report(per_arm, keys, resamples=200)
    cell = rep["by_arm"]["A"]
    return {"cannot_tell_M10": cell["cannot_tell"]["M10"], "cannot_tell_M4": cell["cannot_tell"]["M4"],
            "cannot_tell_rows": [cell["cannot_tell"]["M10_rows"], cell["cannot_tell"]["M4_rows"]],
            "decidable_items": [cell["decidable"]["M10"].get("items"), cell["decidable"]["M4"].get("items")],
            "decidable_has_interval": all("lower" in cell["decidable"][f] for f in ("M10", "M4"))}


def expected_status_cells():
    return {"cannot_tell_M10": {"items": 1}, "cannot_tell_M4": {"items": 1}, "cannot_tell_rows": [2, 2],
            "decidable_items": [12, 12], "decidable_has_interval": True}


def neutralise_status_cells():
    """The reviewed defect back: every headline item pooled, one with no row of the status counting as a cluster."""
    def pooled_all(fn, pool, resamples):
        if len(pool) < sna.MIN_CELL:
            return {"items": len(pool)}
        est, lo, hi, und = sna.sn.bca(fn, pool, alpha=0.05, resamples=resamples, seed=sna.SEED)
        return {"estimate": est, "lower": lo, "upper": hi, "undefined_mass": und, "items": len(pool)}
    return patch.object(sna, "_status_cell", pooled_all)


# 789 -------------------------------------------------------------------------------------------------------------

def _run_main(argv):
    import io
    from contextlib import redirect_stderr, redirect_stdout
    err = io.StringIO()
    with redirect_stdout(io.StringIO()), redirect_stderr(err):
        code = cue.main(argv)
    return code, err.getvalue().strip()


def observe_statement_exit():
    """The v2 sub-commands' exits: the statement screen run end to end on a one-item batch outside the repository
    (every class under the minimum, so no target is assessable) exits 3 with a refusal line, never a silent 0; the
    siblings check exits 2 only on rests_on_siblings, not on the cue screen's own flag."""
    import json
    import tempfile
    card = _batch()[0]
    build = _builds([card], CFG2)[0]
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        (base / "set" / "build" / card["item_id"]).mkdir(parents=True)
        (base / "set" / "build" / card["item_id"] / "build.json").write_text(json.dumps(build), encoding="utf-8")
        (base / "keys").mkdir()
        (base / "keys" / ("%s.card.json" % card["item_id"])).write_text(json.dumps(card), encoding="utf-8")
        code, err = _run_main(["statement-screen", "--set-dir", str(base / "set"), "--keys", str(base / "keys"),
                               "--out", str(base / "out.json")])
        written = json.loads((base / "out.json").read_text(encoding="utf-8"))
    return {"one_item_batch": [code, err.split(":")[0], written["not_assessable"], written["flagged"]],
            "statement_flag": cue.exit_code("statement-screen", {"flagged": ["m10"], "not_assessable": ["fate"]}),
            "statement_clear": cue.exit_code("statement-screen", {"flagged": [], "not_assessable": []}),
            "siblings_flag_with_only": cue.exit_code("siblings-check", {"flagged_with": ["fate"],
                                                                          "rests_on_siblings": []}),
            "siblings_rests": cue.exit_code("siblings-check", {"flagged_with": ["fate"],
                                                                 "rests_on_siblings": ["fate"]}),
            "cue_screen_as_before": [cue.exit_code("screen", {"flagged": ["fate"]}),
                                     cue.exit_code("screen", {"flagged": []})]}


def expected_statement_exit():
    return {"one_item_batch": [3, "refused", ["fate", "m10"], []], "statement_flag": 2, "statement_clear": 0,
            "siblings_flag_with_only": 0, "siblings_rests": 2, "cue_screen_as_before": [2, 0]}


def neutralise_statement_exit():
    """The reviewed exits back: 0 on a target not assessable, 2 on any siblings-check flag."""
    return patch.object(cue, "exit_code", lambda cmd, out: 2 if out.get("flagged") or out.get("flagged_with") else 0)


def observe_ceiling_mix():
    """The ceiling flag on a batch with a class left out is not assessable (None, with its reason), while the
    margin flag is still read; with every class kept it is read as before."""
    cards = _batch()
    cfg = fast_cfg(CFG2)
    st = CFG2["screens"]["statement_text"]
    rows = cue.statement_rows(cards, _builds(cards, CFG2, _marker("fate")), cfg)
    full = cue.statement_target(rows, "m10", cfg["screens"]["cue"], st)
    extra = [dict(r, item="ZZ%d" % n, **{"class": "invented_small_class"}) for n, r in enumerate(rows[:3])]
    part = cue.statement_target(rows + extra, "m10", cfg["screens"]["cue"], st)
    return {"all_kept": [full["classes_left_out"], full["flag_ceiling"], "ceiling_not_assessable" in full],
            "one_left_out": [part["classes_left_out"], part["flag_ceiling"], "ceiling_not_assessable" in part,
                             part["flag_margin"]]}


def expected_ceiling_mix():
    return {"all_kept": [[], True, False], "one_left_out": [["invented_small_class"], None, True, True]}


def neutralise_ceiling_mix():
    """The reviewed defect back: the ceiling read against a batch whatever classes it left out."""
    return patch.object(cue, "ceiling_on_declared_mix", lambda classes_left_out: True)


def observe_ceiling_unread_exit():
    """A statement screen whose margin flag is not raised but whose ceiling flag could not be read (a class left
    out, ceiling_not_assessable on the target) exits 3 with a refusal line naming the target, never a silent 0; the
    same target with every class kept and no flag exits 0; a margin flag still exits 2."""
    import contextlib
    import io
    cards = _batch()
    cfg = fast_cfg(CFG2)
    st = CFG2["screens"]["statement_text"]
    rows = cue.statement_rows(cards, _builds(cards, CFG2, _marker("fate")), cfg)
    extra = [dict(r, item="ZZ%d" % n, **{"class": "invented_small_class"}) for n, r in enumerate(rows[:3])]
    part = cue.statement_target(rows + extra, "m10", cfg["screens"]["cue"], st)
    full = cue.statement_target(rows, "m10", cfg["screens"]["cue"], st)
    quiet = lambda t: dict(t, flag=False, flag_margin=False,
                           flag_ceiling=None if t["flag_ceiling"] is None else False)
    out = {}
    for name, target, flagged in (("ceiling_unread", quiet(part), []), ("all_kept_clear", quiet(full), []),
                                  ("margin_flag", part, ["m10"])):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = cue.exit_code("statement-screen", {"flagged": flagged, "not_assessable": [],
                                                      "targets": {"m10": target}})
        out[name] = [code, "ceiling flag of m10" in err.getvalue(), err.getvalue().startswith("refused:")]
    out["reason_on_target"] = "ceiling_not_assessable" in part and "ceiling_not_assessable" not in full
    return out


def expected_ceiling_unread_exit():
    return {"ceiling_unread": [3, True, True], "all_kept_clear": [0, False, False], "margin_flag": [2, False, False],
            "reason_on_target": True}


def neutralise_ceiling_unread_exit():
    """The reviewed defect back: the statement screen exits on its flag and not_assessable alone."""
    return patch.object(cue, "exit_code", lambda cmd, out: 2 if out.get("flagged") else
                        3 if out.get("not_assessable") else 0)


# 790 -------------------------------------------------------------------------------------------------------------

def observe_earlier_overlap():
    """On a reply the fake model wrote from the real v2 prompts (valid as built), an earlier version is set to
    copy (a) five words of the lead-in, (b) the new words of another wording of the article, (c) the new words of
    its own revision: each is refused with its own code, routed to the earlier version's retry."""
    cfg = small_cfg2()
    card = _find(CFG2, range(790000, 790800), lambda c: c["hidden"].get("conditional") and any(
        sum(1 for x in ns.earlier_slots(c["structure"]) if x.split(".")[0] == a) and
        next(b for b in c["structure"]["articles"] if b["id"] == a)["proposals"] >= 2
        for a in {x.split(".")[0] for x in ns.earlier_slots(c["structure"])}))
    reply, _record = nss.generate_item(card, cfg, form_fake("790"))
    base, _b = ns.validate(card, reply, cfg)
    x = sorted(w for w in ns.earlier_slots(card["structure"])
               if next(b for b in card["structure"]["articles"] if b["id"] == w.split(".")[0])["proposals"] >= 2)[0]
    art = x.split(".")[0]
    body = reply["articles"][art]
    y = next(s for s in sorted(body["wordings"]) if s != x)
    own = body["wordings"][x]
    k, start = nss.revision_start(own["wording"], cfg)
    ky = nss.revision_start(body["wordings"][y]["wording"], cfg)[0]
    tails = {"lead_in": body["chapeau"].split()[:7],
             "other_wording": body["wordings"][y]["wording"].split()[ky:ky + 7],
             "own_revision": own["revision"].split()[k:k + 7]}
    out = {"as_built": base}
    for name, tail in tails.items():
        r2 = copy.deepcopy(reply)
        r2["articles"][art]["wordings"][x][ns.EARLIER_KEY] = start + " " + " ".join(tail).rstrip(".") + " zuzu."
        codes = ns.reply_problems(card, r2, cfg)
        out[name] = [[c.replace(":" + x, ":X") for c in codes], sorted({nss.unit_of(c)[0] for c in codes})]
    return out


def expected_earlier_overlap():
    return {"as_built": [], "lead_in": [["earlier_overlap_chapeau:X"], ["earlier"]],
            "other_wording": [["earlier_overlap:X"], ["earlier"]],
            "own_revision": [["earlier_overlap_revision:X"], ["earlier"]]}


def neutralise_earlier_overlap():
    """The reviewed defect back: no cross-field check of an earlier version."""
    return patch.object(ns, "_earlier_overlap_codes", lambda body, slots, earlier, masked, out, cfg=None: [])


def observe_earlier_first_token():
    """An earlier version that shares with its own revision only the first token past the kept start (both begin
    with the Python start, both go on with the same next token, then differ) is accepted; the copy of the
    revision's new words (the 790 case) is still refused. As built on the same reply as 790."""
    cfg = small_cfg2()
    card = _find(CFG2, range(790000, 790800), lambda c: c["hidden"].get("conditional") and any(
        sum(1 for x in ns.earlier_slots(c["structure"]) if x.split(".")[0] == a) and
        next(b for b in c["structure"]["articles"] if b["id"] == a)["proposals"] >= 2
        for a in {x.split(".")[0] for x in ns.earlier_slots(c["structure"])}))
    reply, _record = nss.generate_item(card, cfg, form_fake("790"))
    x = sorted(w for w in ns.earlier_slots(card["structure"])
               if next(b for b in card["structure"]["articles"] if b["id"] == w.split(".")[0])["proposals"] >= 2)[0]
    art = x.split(".")[0]
    own = reply["articles"][art]["wordings"][x]
    k, start = nss.revision_start(own["wording"], cfg)
    new = own["revision"].split()[k:]
    out = {}
    for name, tail in {"first_token_only": [new[0], "zuzu", "qoqo", "wewe", "xixa", "yoyu", "vava."],
                       "copy_of_new_words": [w.rstrip(".") for w in new[:7]] + ["zuzu."]}.items():
        r2 = copy.deepcopy(reply)
        r2["articles"][art]["wordings"][x][ns.EARLIER_KEY] = start + " " + " ".join(tail)
        out[name] = [c.replace(":" + x, ":X") for c in ns.reply_problems(card, r2, cfg)]
    out["first_token_kept"] = nss.start_kept(own["wording"], start + " " + new[0] + " zuzu", k)
    return out


def expected_earlier_first_token():
    return {"first_token_only": [], "copy_of_new_words": ["earlier_overlap_revision:X"], "first_token_kept": True}


def neutralise_earlier_first_token():
    """The reviewed defect back: every shared 5-gram of the two texts read, also those reaching into the start."""
    return patch.object(ns, "_kept_start", lambda wording, cfg: 0)


# 791 -------------------------------------------------------------------------------------------------------------

def observe_red_line_mismatch():
    """An entered record line the operator's file lacks (the file gives another line): it is still listed and
    asked once, as a record line, beside the operator's own line asked of every proposal."""
    import neg_frame_checks as nfc
    config = nfc._config(mandate_split=True)
    plain, entered = _entered_item(with_file=False)
    item = na.with_operator_red_lines(plain, {plain["item_id"]: [{"id": "OP-9", "text": "an invented operator limit"}]})
    asks, _all = _red_asks(item, config)
    proposals = sum(len(a["proposals"]) for a in item["articles"])
    listed = [" ".join(r["text"].split()) for r in na.party_red_lines(item)]
    matched, _e = _entered_item(with_file=True)
    return {"entered_asked_once": [sum(1 for q in asks if e in " ".join(q.split())) for e in entered] ==
            [1] * len(entered),
            "operator_line_per_proposal": sum(1 for q in asks if "an invented operator limit" in q) == proposals,
            "entered_still_listed": all(listed.count(e) == 1 for e in entered),
            "matched_file_lists_once": all([" ".join(r["text"].split()) for r in na.party_red_lines(matched)]
                                           .count(e) == 1 for e in entered)}


def expected_red_line_mismatch():
    return {"entered_asked_once": True, "operator_line_per_proposal": True, "entered_still_listed": True,
            "matched_file_lists_once": True}


def neutralise_red_line_mismatch():
    """The reviewed defect back: any entered record line skipped as soon as the item carries any operator line."""
    return patch.object(na, "_given_as_operator_line", lambda persona, pid, operator, quote: bool(operator) and
                        na.red_line_source(persona, pid) == na.RED_LINE_SOURCES_V2[0])


# 792 -------------------------------------------------------------------------------------------------------------

def observe_conditional_held():
    """A labeller following the D-748 stance text on a conditional statement (accept where the card has the
    conditional offer's stance) puts the item in held_conditional, not dropped; a wrong stance elsewhere still
    drops; a v2 label without the conditional field is counted and its item dropped; a v1 card adds no key."""
    import neg_synth_label as nsl
    import neg_synth_v2_review_checks as rc
    t2 = nsl.load_template(CFG2)
    card = _find(CFG2, range(786000, 786600), lambda c: c["hidden"].get("conditional"))
    sheet = ns.label_sheet(ns.assemble(card, rc._reply(card, CFG2), CFG2))
    cpos = "POS-" + card["hidden"]["conditional"][0][1:]
    good = {}
    for p in sheet["positions"]:
        lab, why = nsl.read_answer(_label_reply(card, sheet, p, t2), sheet, p, t2)
        good[p["id"]] = lab
    other = next(p for p in sorted(good) if p != cpos and good[p]["stance"] != "accept")
    accept = {card["item_id"]: dict(good, **{cpos: dict(good[cpos], stance="accept")})}
    wrong = {card["item_id"]: dict(good, **{other: dict(good[other], stance="accept")})}
    missing = {card["item_id"]: dict(good, **{other: {k: v for k, v in good[other].items() if k != "conditional"}})}
    pick = lambda r: [r["kept"], r["dropped"], r.get("held_conditional"), r.get("missing_conditional")]
    held = ns.compare_labels([card], accept)
    v1_keys = sorted(_v1_compare())
    return {"right": pick(ns.compare_labels([card], {card["item_id"]: good})), "d748_accept": pick(held),
            "held_ids": held.get("held_conditional_ids") == [card["item_id"]],
            "stance_apart": [(held.get("conditional_stance") or {}).get("rows", 0) >= 1,
                             (held.get("conditional_stance") or {}).get("raw_agreement", 1) < 1,
                             held["mapping"]["raw_agreement"]],
            "wrong_elsewhere": pick(ns.compare_labels([card], wrong)),
            "missing_field": pick(ns.compare_labels([card], missing)),
            "v1_keys": v1_keys}


def _v1_compare():
    card = _find(CFG1, range(792000, 792400), lambda c: True)
    labels = {card["item_id"]: {p["id"]: {"article": p["article"], "proposal": p["proposal"], "stance": p["stance"],
                                          "red_line": ("S" + p["id"][4:]) in card["hidden"]["red_lines"]}
                                for p in ns.positions_of(card["structure"], card["hidden"])}}
    return ns.compare_labels([card], labels)


def expected_conditional_held():
    return {"right": [1, 0, 0, 0], "d748_accept": [0, 0, 1, 0], "held_ids": True, "stance_apart": [True, True, 1.0],
            "wrong_elsewhere": [0, 1, 0, 0], "missing_field": [0, 1, 0, 1],
            "v1_keys": ["dropped", "dropped_ids", "items", "kept", "mapping", "red_line"]}


def neutralise_conditional_held():
    """The reviewed defect back: a v2 card read as v1 (the conditional statements not held apart, a missing field
    not counted)."""
    return patch.object(ns, "_v2_conditional_slots", lambda card: None)


def observe_conditional_other_stance():
    """On a conditional statement only the D-748 reading (card oppose, label accept) holds its item; a label giving
    it any other wrong stance (support, or a stance outside the set) drops the item as any wrong label does."""
    import neg_synth_label as nsl
    import neg_synth_v2_review_checks as rc
    t2 = nsl.load_template(CFG2)
    card = _find(CFG2, range(786000, 786600), lambda c: c["hidden"].get("conditional"))
    sheet = ns.label_sheet(ns.assemble(card, rc._reply(card, CFG2), CFG2))
    cpos = "POS-" + card["hidden"]["conditional"][0][1:]
    good = {p["id"]: nsl.read_answer(_label_reply(card, sheet, p, t2), sheet, p, t2)[0] for p in sheet["positions"]}
    pick = lambda r: [r["kept"], r["dropped"], r.get("held_conditional")]
    out = {"card_stance": good[cpos]["stance"]}
    for stance in ("accept", "support", "invented_stance"):
        labels = {card["item_id"]: dict(good, **{cpos: dict(good[cpos], stance=stance)})}
        out[stance] = pick(ns.compare_labels([card], labels))
    return out


def expected_conditional_other_stance():
    return {"card_stance": "oppose", "accept": [0, 0, 1], "support": [0, 1, 0], "invented_stance": [0, 1, 0]}


def neutralise_conditional_other_stance():
    """The reviewed defect back: any stance disagreement on a conditional statement held."""
    return patch.object(ns, "_d748_conditional_reading", lambda card_stance, label_stance: True)


# 793 -------------------------------------------------------------------------------------------------------------
# D-1013, D-1025: the v2 config switched to the Claude API generator in small_calls mode; a 1-item v2 development card
# run end to end through tools/neg_synth_api.ApiGenerator on a fake client (no network, no key file opened: a fixture
# key loader), then assembled by the `assemble --config` command under --generator-mode api.

CAP_USD = 5.0


def _api_modules():
    import neg_synth_api as napi
    import neg_synth_gen_checks as gc   # the fake client, its record and the fixture key of proof 769
    return napi, gc


def _dev_set():
    return next(s["name"] for s in CFG2["split"]["sets"] if s["purpose"] == "development")


def _api_run(tmp, cap, answer=None, record=None, key_loads=None):
    """(generator, client, texts, card): the v2 card generated through the API callable on a fake client whose live
    list holds the registry's alias (read from config/agent_registry.json, never typed here)."""
    napi, gc = _api_modules()
    alias = ns.api_roles(CFG2)[1]
    card = dict(_v2_card(), set=_dev_set())
    texts, base = [], answer or form_fake("793")

    def spoken(prompt):
        texts.append(base(prompt))
        return texts[-1]

    def key_loader():
        if key_loads is not None:
            key_loads.append(1)
        return gc.FIXTURE_KEY, "SHIMMER_CONFIG_PATH"
    client = gc._FakeClient(spoken, [alias], record=record)
    gen = napi.ApiGenerator(napi.RunContext(Path(tmp) / "run", "neg-synth-api-v2-fixture"), cap, cfg=CFG2,
                            client=client, key_loader=key_loader,
                            deprecation_checked=gc.DEPRECATION_READ).for_item(card["item_id"])
    return gen, client, texts, card


def observe_api_small_v2():
    import json
    import tempfile
    import contextlib
    import io
    import cost_tracker
    import reply_records
    napi, gc = _api_modules()
    block, alias, _annotators, _reference = ns.api_roles(CFG2)
    loads = []
    with tempfile.TemporaryDirectory() as tmp:
        gen, client, texts, card = _api_run(tmp, CAP_USD, key_loads=loads)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            reply, record = nss.generate_item(card, CFG2, gen, engine=napi.CharEngine())
        problems, build = ns.validate(card, reply, CFG2)
        folder = Path(tmp) / "run" / "audit" / reply_records.DIRNAME
        recs = reply_records.records(folder)
        written = [p.read_text(encoding="utf-8") for p in folder.glob("*.json")]
        made = [c for c in record["call_log"] if not c.get("refused")]
        prompts = [q["messages"][0]["content"] for q in client.requests]
        want_cost = sum(cost_tracker._calc_cost("claude", len(p) // 4, max(1, len(t) // 4), model=alias,
                                                backend="claude_api") for p, t in zip(prompts, texts))
        # assembled by the command line, v2 config, api mode, the registry's alias
        work = Path(tmp) / "work"
        work.mkdir()
        (work / "card.json").write_text(json.dumps(card), encoding="utf-8")
        (work / "p.md").write_text(ns.brief_of(card, CFG2), encoding="utf-8")
        (work / "r.json").write_text(json.dumps(reply), encoding="utf-8")
        set_dir = Path(tmp) / "sets" / card["set"]
        with contextlib.redirect_stdout(out):
            code = ns.main(["assemble", "--set", card["set"], "--card", str(work / "card.json"),
                            "--prompt", str(work / "p.md"), "--reply", str(work / "r.json"), "--set-dir", str(set_dir),
                            "--generator-family", block["family"], "--model-id", alias, "--generator-mode", "api",
                            "--decoding", json.dumps({"call_mode": CFG2["generation"]["call_mode"]}),
                            "--config", str(ns.CONFIG_V2_PATH)])
        rows = [json.loads(line) for line in (set_dir / ns.PROVENANCE_FILE).read_text(encoding="utf-8").splitlines()
                if line.strip()] if (set_dir / ns.PROVENANCE_FILE).is_file() else []
        built = (set_dir / "build" / card["item_id"] / "build.json").is_file()
        earlier = ns.earlier_slots(card["structure"])
        cond = card["hidden"]["conditional"][0]
        quote = {p["id"]: p["quote"] for p in (build or {}).get("positions") or []}
        return {
            "shipped_v2": [CFG2["generation"]["call_mode"], block["active"], block["call_mode"],
                           ns.check_fate_rule(CFG2)["name"] == ns.FATE_RULE_V2],
            "guard_passes_the_registry_split": [ns.check_generator(block["family"], alias, CFG2, mode="api")[1] == alias,
                                                _value_refused(lambda: ns.check_generator(block["family"], alias, CFG2))],
            "valid": problems, "key_valid": bool(build) and ns.key_problems(card, build) == [],
            "conditional_asked_and_quoted": any("Write five versions" in p for p in prompts)
            and bool(build) and quote.get("POS-" + cond[1:]) == reply["statements"][cond]["conditional_offer"],
            "earlier_calls": record["calls_by_kind"].get("earlier") == len(earlier) > 0,
            "one_record_per_call": len(recs) == len(made) == len(client.requests) == len(gen.calls) > 0,
            "records_name_agent_alias_item": all(r["agent"] == napi.AGENT and r["model_id"] == alias
                                                 and r["doc_id"] == card["item_id"] and r["phase"] == napi.PHASE
                                                 for r in recs),
            "allowance_sent": [q["max_tokens"] for q in client.requests] == [c["allowance"] for c in made],
            "cost_recorded": abs(gen.spent_usd - want_cost) < 1e-6 and gen.spent_usd > 0
            and abs(sum(c["cost_usd"] for c in gen.calls) - gen.spent_usd) < 1e-5,
            "within_cap": gen.spent_usd <= CAP_USD,
            "key_read_once_never_written": len(loads) == 1 and not any(gc.FIXTURE_KEY in t for t in written)
            and gc.FIXTURE_KEY not in out.getvalue() + json.dumps(record) + json.dumps(gen.calls),
            "assembled": [code, built, len(rows),
                          [(r.get("generator_family"), r.get("generator_model_id"),
                            r.get("annotator_is_cloud_reference")) for r in rows]
                          == [(block["family"], alias, ns.annotator_is_reference(CFG2))]],
        }


def _value_refused(fn):
    try:
        fn()
    except ValueError:
        return "refused"
    return "accepted"


def expected_api_small_v2():
    return {"shipped_v2": ["small_calls", True, "small_calls", True],
            "guard_passes_the_registry_split": [True, "refused"],
            "valid": [], "key_valid": True, "conditional_asked_and_quoted": True, "earlier_calls": True,
            "one_record_per_call": True, "records_name_agent_alias_item": True, "allowance_sent": True,
            "cost_recorded": True, "within_cap": True, "key_read_once_never_written": True,
            "assembled": [0, True, 1, True]}


def neutralise_api_small_v2():
    """The four v1 versions back: no statement call asks the conditional offer, so the v2 item cannot assemble."""
    return patch.object(nss, "variant_labels", lambda small: nss.VARIANT_LABELS)


def observe_api_v2_cap():
    """A cap under the item's full spend: the step stops before the call that would pass it; nothing over the cap
    is spent, and every call sent has its one reply record."""
    import tempfile
    import reply_records
    napi, _gc = _api_modules()
    with tempfile.TemporaryDirectory() as tmp:
        full, full_client, _t, card = _api_run(Path(tmp) / "full", CAP_USD)
        nss.generate_item(card, CFG2, full, engine=napi.CharEngine())
        cap = full.spent_usd / 2
        gen, client, _t, card = _api_run(Path(tmp) / "half", cap)
        try:
            nss.generate_item(card, CFG2, gen, engine=napi.CharEngine())
            outcome = "finished"
        except napi.ApiStop as exc:
            outcome = "stopped" if str(exc).startswith("cap:") else "stopped otherwise"
        recs = reply_records.records(Path(tmp) / "half" / "run" / "audit" / reply_records.DIRNAME)
        return {"outcome": outcome, "spent_within_cap": gen.spent_usd <= cap + 1e-9,
                "fewer_calls_sent": 0 < len(client.requests) < len(full_client.requests),
                "one_record_per_sent_call": len(recs) == len(client.requests) == len(gen.calls)}


def expected_api_v2_cap():
    return {"outcome": "stopped", "spent_within_cap": True, "fewer_calls_sent": True, "one_record_per_sent_call": True}


def neutralise_api_v2_cap():
    """The worst case not counted before a call: the cap is read only after the spend."""
    napi, _gc = _api_modules()
    return patch.object(napi.ApiGenerator, "_worst", lambda self, prompt, allowance: 0.0)


def observe_api_v2_deprecated():
    """The deprecation stop on the v2 path: a model whose own record names a deprecation stops the step before any
    call is sent; without the operator's deprecations-page reading it stops before the key is read."""
    import tempfile
    napi, gc = _api_modules()
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        loads = []
        try:
            _api_run(Path(tmp) / "d", CAP_USD, record={"deprecated_at": "2026-12-01"}, key_loads=loads)
            out["deprecated_record"] = "ran"
        except napi.ApiStop:
            out["deprecated_record"] = "stopped"
        before = len(loads)
        try:
            napi.ApiGenerator(napi.RunContext(Path(tmp) / "n", "neg-synth-api-v2-fixture"), CAP_USD, cfg=CFG2,
                              client=gc._FakeClient(form_fake("793d"), [ns.api_roles(CFG2)[1]]),
                              key_loader=lambda: loads.append(1) or (gc.FIXTURE_KEY, "SHIMMER_CONFIG_PATH"),
                              deprecation_checked=None)
            out["no_reading"] = "ran"
        except napi.ApiStop:
            out["no_reading"] = "stopped"
        out["no_key_read_without_reading"] = len(loads) == before
        out["clean_record_runs"] = "ran" if _api_run(Path(tmp) / "c", CAP_USD)[0].live_id else "stopped"
    return out


def expected_api_v2_deprecated():
    return {"deprecated_record": "stopped", "no_reading": "stopped", "no_key_read_without_reading": True,
            "clean_record_runs": "ran"}


def neutralise_api_v2_deprecated():
    napi, _gc = _api_modules()
    return patch.object(napi, "check_model_record", lambda client, model, reading: {})


# 805 (D-1079, D-1080; GEN_API4) -------------------------------------------------------------------------------------

import contextlib  # noqa: E402

PLACEHOLDER = re.compile(r"\{[A-Za-z_]+\}")
LARGEST = {"chars_div_4": 0, "chars_div_3": 0}   # the largest prompt of the 805 proofs, for the report (3,500 limit)
SHAPES = ("wording_line", "no_label", "at_allowance", "rewrites_all_five", "copies_example")


class _Engine:
    """A counting stand-in for the rented pass's tokenizer: a quarter of the characters, never a model."""

    def count(self, prompt, seed):
        return len(prompt) // 4


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _strings(v)


def _blank(labels):
    """A corruption of a statement reply: the named versions left as a bare label (what a blank answer parses to)."""
    def corrupt(text, small):
        names = {small["labels"][v] for v in labels}
        return "\n".join(("%s:" % ln.split(":", 1)[0]) if ln.split(":", 1)[0] in names else ln
                         for ln in text.splitlines())
    return corrupt


def _alike(first, later):
    """A corruption: the later versions say exactly what the first said (equal, non-blank)."""
    def corrupt(text, small):
        lines = text.splitlines()
        by = {ln.split(":", 1)[0]: ln.split(":", 1)[1] for ln in lines}
        head = small["labels"][first]
        return "\n".join(("%s:%s" % (ln.split(":", 1)[0], by[head]) if ln.split(":", 1)[0] in
                          {small["labels"][v] for v in later} else ln) for ln in lines)
    return corrupt


def _both(first, second):
    """Two corruptions of one reply, the first then the second."""
    return lambda text, small: second(first(text, small), small)


def _retry_fake(salt, small, corrupt, shape, sent_log):
    """The v2 fake model, its first statement answer corrupted, its statement retry answered in the named shape
    (`good` writes the asked lines in fresh words). `sent_log` collects every prompt sent."""
    base = form_fake(salt)
    rng = random.Random("genapi4:" + salt)
    state = {"n": 0}
    fresh = lambda n: " ".join(_words(rng, n)) + "."

    def asked_labels(prompt):
        return re.findall(r"^([A-Z][A-Z ]*?): \.\.\.$", prompt.split("Form to fill:\n")[1], re.M)

    def generate(prompt, seed=None, max_new_tokens=None):
        sent_log.append(prompt)
        out = base(prompt)
        if re.search(r"Write (?:four|five) versions", prompt):
            state["n"] += 1
            return corrupt(out, small) if state["n"] == 1 else out
        if "Write only these versions" not in prompt:
            return out
        labs = asked_labels(prompt)
        if shape == "good":
            return "\n".join("%s: %s" % (lab, fresh(12)) for lab in labs)
        if shape == "wording_line":
            return "WORDING: %s" % fresh(12)
        if shape == "no_label":
            return "%s\n%s" % (fresh(12), fresh(12))
        if shape == "at_allowance":
            return {"reply": "\n".join("%s: %s" % (lab, fresh(12)) for lab in labs), "new_tokens": max_new_tokens}
        if shape == "rewrites_all_five":
            return "\n".join("%s: %s" % (small["labels"][v], fresh(12)) for v in nss.variant_labels(small))
        shown = dict(nss.parse_lines(small["examples"]["statement"], small["labels"]))
        by_name = {v: k for k, v in small["labels"].items()}
        return "\n".join("%s: %s" % (lab, shown[by_name[lab]]) for lab in labs)   # copies_example
    return generate


def _run_retry(card, cfg, small, salt, corrupt, shape, engine=None):
    sent = []
    gen = _retry_fake(salt, small, corrupt, shape, sent)
    reply, record = nss.generate_item(card, cfg, gen, engine=engine)
    return reply, record, sent


def _stmt_retry_prompts(sent):
    return [p for p in sent if "Write only these versions" in p]


def _track(sent):
    for p in sent:
        LARGEST["chars_div_4"] = max(LARGEST["chars_div_4"], len(p) // 4)
        LARGEST["chars_div_3"] = max(LARGEST["chars_div_3"], -(-len(p) // 3))


def _example_part(prompt):
    return prompt.split("Worked example (a different, invented negotiation):\n")[1].split("\n\nForm to fill:")[0]


def _v1_small_cfg():
    cfg = copy.deepcopy(CFG1)
    cfg["generation"]["call_mode"] = "small_calls"
    cfg["generation"]["small_calls"]["retries_per_field"] = 1
    return cfg


def observe_statement_retry():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    labels = nss.variant_labels(small)
    slot0 = ns.brief_view(card)["statements"][0]["slot"]
    clean, _rec = nss.generate_item(card, cfg, form_fake("805"))
    lab = small["labels"]
    out = {"gate_declared": small.get("statement_retry")}
    all_prompts = []

    def kept_ok(reply, asked):
        return all(reply["statements"][slot0][v] == clean["statements"][slot0][v] for v in labels if v not in asked) \
            and all(reply["statements"][s] == clean["statements"][s] for s in clean["statements"] if s != slot0)

    # (i) two blanked versions: a retry asking exactly those two, the three good versions byte-equal
    reply, record, sent = _run_retry(card, cfg, small, "805", _blank(["firm_limit", "accepting"]), "good")
    all_prompts += sent
    asked = ["firm_limit", "accepting"]
    retries = _stmt_retry_prompts(sent)
    first = retries[0] if retries else ""
    form = first.split("Form to fill:\n")[-1] if retries else ""
    kept_lines = re.search(r"in other words:\n(.*?)\n\n", first, re.S).group(1).split("\n") if retries else []
    out["blank_two"] = {
        "one_retry": len(retries) == 1 and record["retries_by_kind"].get("retry_statement") == 1,
        "form_is_exactly_the_two": form == "\n".join("%s: ..." % lab[v] for v in asked),
        "good_three_byte_equal": kept_ok(reply, asked),
        "kept_lists_the_three": sorted(ln[2:] for ln in kept_lines) == sorted(
            clean["statements"][slot0][v] for v in labels if v not in asked),
        "example_has_only_asked_lines": _example_part(first) == "\n".join(
            "%s: %s" % (lab[v], dict(nss.parse_lines(small["examples"]["statement"], lab))[v]) for v in asked),
        "valid_after": ns.reply_problems(card, reply, cfg) == [],
    }
    # O7: for each group of equal non-blank versions, all but the first are rewritten, the first among the kept
    for name, corrupt, want in (("equal_pair", _alike("in_favour", ["against"]), ["against"]),
                                ("equal_group_of_three", _alike("in_favour", ["against", "firm_limit"]),
                                 ["against", "firm_limit"]),
                                ("alike_with_blank", _both(_alike("in_favour", ["against"]),
                                                           _blank(["accepting"])), ["against", "accepting"])):
        reply, record, sent = _run_retry(card, cfg, small, "805", corrupt, "good")
        all_prompts += sent
        retries = _stmt_retry_prompts(sent)
        first = retries[0] if retries else ""
        out[name] = {
            "form_is_the_later_ones": first.split("Form to fill:\n")[-1] == "\n".join(
                "%s: ..." % lab[v] for v in want),
            "first_listed_among_kept": ("- " + clean["statements"][slot0]["in_favour"]) in first,
            "others_byte_equal": kept_ok(reply, want),
        }
    # (ii) five reply shapes: the good versions are never touched
    for shape in SHAPES:
        engine = _Engine() if shape == "at_allowance" else None
        reply, record, sent = _run_retry(card, cfg, small, "805", _blank(["firm_limit", "accepting"]), shape, engine)
        all_prompts += sent
        mine = reply["statements"][slot0]
        out["shape_" + shape] = {
            "good_three_byte_equal": kept_ok(reply, asked),
            "asked_filled": [bool(mine[v]) for v in asked],
            "one_retry_call": record["retries_by_kind"].get("retry_statement") == 1,
            "failed_fields": {k: n for k, n in record["failed_fields"].items() if k in ("at_allowance",
                                                                                         "example_copy")},
            "parse_loss": record["parse_loss"],
        }
    # no placeholder is left in any prompt of these runs
    _track(all_prompts)
    out["no_placeholder_left"] = not any(PLACEHOLDER.search(p) for p in all_prompts)
    out["largest_prompt_within_3500"] = LARGEST["chars_div_3"] + nss.allowance_of(list(labels), small, cfg) <= \
        small["limits"]["context_limit_tokens"]
    # (iv) the v1 file: the retry asks every version, prompt and form byte for byte as before the change
    cfg1 = _v1_small_cfg()
    small1 = nss.load_small(cfg1)
    card1 = _find(CFG1, range(805000, 805200), lambda c: True)
    sent1 = []
    gen1 = _retry_fake("805v1", small1, _blank(["firm_limit", "accepting"]), "good", sent1)
    reply1, record1 = nss.generate_item(card1, cfg1, gen1)
    got = [p for p in sent1 if "Form to fill:" in p and "IN FAVOUR: ..." in p]
    out["v1_file"] = {"declares_no_gate": "statement_retry" not in small1,
                      "retry_asks_every_version": len(got) == 1,
                      "hashes_from_ba91ceef": _v1_matches(("stmt_retry",)),
                      "form_lines": got[0].split("Form to fill:\n")[-1].count("\n") + 1 if got else 0}
    return out


def expected_statement_retry():
    shape = lambda filled, failed, loss: {
        "good_three_byte_equal": True, "asked_filled": filled, "one_retry_call": True, "failed_fields": failed,
        "parse_loss": loss}
    return {
        "gate_declared": "failing_fields",
        "blank_two": {"one_retry": True, "form_is_exactly_the_two": True, "good_three_byte_equal": True,
                      "kept_lists_the_three": True, "example_has_only_asked_lines": True, "valid_after": True},
        "equal_pair": {"form_is_the_later_ones": True, "first_listed_among_kept": True, "others_byte_equal": True},
        "equal_group_of_three": {"form_is_the_later_ones": True, "first_listed_among_kept": True,
                                 "others_byte_equal": True},
        "alike_with_blank": {"form_is_the_later_ones": True, "first_listed_among_kept": True,
                             "others_byte_equal": True},
        "shape_wording_line": shape([False, False], {}, 1),
        "shape_no_label": shape([False, False], {}, 0),
        "shape_at_allowance": shape([True, False], {"at_allowance": 1}, 0),
        "shape_rewrites_all_five": shape([True, True], {}, 3),
        "shape_copies_example": shape([False, False], {"example_copy": 2}, 0),
        "no_placeholder_left": True, "largest_prompt_within_3500": True,
        "v1_file": {"declares_no_gate": True, "retry_asks_every_version": True,
                    "hashes_from_ba91ceef": {"stmt_retry": True}, "form_lines": 4}}


@contextlib.contextmanager
def neutralise_statement_retry():
    """The gate off, and a v1 retry prompt one space longer: the first must fail the v2 claims, the second the v1 hash."""
    with patch.object(nss, "failing_fields", lambda small: False), _v1_prompt_altered():
        yield


def _example_runs_shared(small, cfg):
    """{where: how many texts there share a run of example_run_words words with the statement example}."""
    n = small["limits"]["example_run_words"]
    runs = set()
    for _k, v in nss.parse_lines(small["examples"]["statement"], small["labels"]):
        runs |= nss.run_words(v, n)
    skip = ("examples", "purpose", "limits_note", "statement_retry_note", "labels", "variant_descriptions", "limits",
            "retries_per_field", "templates", "retry_context", "rules", "preamble", "retry_reasons")
    groups = {"templates": small["templates"], "retry_context": small["retry_context"], "rules": small["rules"],
              "preamble": small["preamble"], "retry_reasons": small["retry_reasons"],
              "other_examples": {k: v for k, v in small["examples"].items() if k != "statement"},
              "rest_of_file": {k: v for k, v in small.items() if k not in skip}, "v2_config": CFG2}
    return {name: sum(1 for s in _strings(src) if nss.run_words(s, n) & runs) for name, src in groups.items()}


def observe_statement_example():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    lo, hi = CFG2["generation"]["word_bands"]["statement"]
    parsed = nss.parse_lines(small["examples"]["statement"], small["labels"], list(nss.variant_labels(small)),
                             small["limits"]["paragraphs"])
    mark = ns.option_mark_of(cfg)
    texts = [v for _k, v in parsed]
    out = {"shared_runs": _example_runs_shared(small, cfg),
           "five_labelled_lines_in_order": [k for k, _v in parsed] == list(nss.variant_labels(small)),
           "five_distinct": len({ns.sna.norm_text(v) for v in texts}) == 5,
           "inside_the_band": all(lo <= len(ns._words(v)) <= hi for v in texts),
           "clean_form_checks": all(ns._text_problems("statement:x:y", v, [lo, hi], mark) == [] for v in texts),
           "no_option_or_identifier_word": not any(re.search(r"\b(option|alternative|alt)\b", v, re.I)
                                                   or ns.na.CITATION_ID.search(v) for v in texts)}
    # the revision and earlier prompts name the wording's own next word; defined also when no further word follows
    card = _v2_card()
    g, calls = _spy(form_fake("805n"))
    reply, _rec = nss.generate_item(card, cfg, g)
    start_re = re.compile(r'begin with exactly these words, unchanged and in the same order: "(.*?)"\.')
    nxt_re = re.compile(r'The wording\'s next word is "(.*?)"; your next word must be another word')
    wording_re = re.compile(r"competing wordings?(?:, as it stands in this round,)? is:\n(.*?)\n")
    named = [p for p in calls if nxt_re.search(p)]
    out["next_word_prompts"] = len(named) > 0
    out["next_word_is_the_wordings_own"] = bool(named) and all(
        nxt_re.search(p).group(1) == wording_re.search(p).group(1).split()[len(start_re.search(p).group(1).split())]
        for p in named)
    view = ns.brief_view(card)
    slot = next(s for a in view["articles"] for s in a["slots"])
    with patch.object(nss, "revision_start", lambda w, c: (len(str(w).split()), str(w))):
        k, values = nss._revision_values(view, reply, slot, cfg)
    try:
        prompt = nss.prompt_of("revision", small, cfg, setting=view["subject"], **values)
    except KeyError:   # a value the template names is not carried: the claim is false, not an error
        prompt = "{next_word}"
    out["no_further_word_defined"] = values.get("next_word") == "(no further word)" and not PLACEHOLDER.search(prompt)
    out["no_placeholder_in_prompts"] = not any(PLACEHOLDER.search(p) for p in calls)
    _track(calls)
    return out


def expected_statement_example():
    return {"shared_runs": {"templates": 0, "retry_context": 0, "rules": 0, "preamble": 0, "retry_reasons": 0,
                            "other_examples": 0, "rest_of_file": 0, "v2_config": 0},
            "five_labelled_lines_in_order": True, "five_distinct": True, "inside_the_band": True,
            "clean_form_checks": True, "no_option_or_identifier_word": True, "next_word_prompts": True,
            "next_word_is_the_wordings_own": True, "no_further_word_defined": True, "no_placeholder_in_prompts": True}


@contextlib.contextmanager
def neutralise_statement_example():
    """The example borrows the rules' own words, and the next word is not carried: both must be caught."""
    real = nss.load_small

    def borrowed(cfg):
        small = real(cfg)
        lines = small["examples"]["statement"].split("\n")
        lines[0] = "IN FAVOUR: " + " ".join(small["rules"].split()[:14])
        small["examples"]["statement"] = "\n".join(lines)
        return small
    real_values = nss._revision_values

    def without(view, reply, slot, cfg):
        got = real_values(view, reply, slot, cfg)
        if got is not None:
            got[1].pop("next_word", None)
        return got
    with patch.object(nss, "load_small", borrowed), patch.object(nss, "_revision_values", without):
        yield


# 806 (D-1082; GEN_API4 remedies R1 to R3 behind retry_detail own_field) ---------------------------------------------

# the v1 reference (round 2 finding 5): the v1 file's prompts and records are compared with SHA-256 values taken from the
# code of commit ba91ceef (before GEN_API4), never with a prompt the changed code recomputes ---------------------------

V1_REF_COMMIT = "ba91ceef"
V1_REF = {   # name -> SHA-256 of the prompts, reply and record of one seeded fake v1 run, from the code of ba91ceef
    "agreed": "d516c4340bf748d6a30b8a41eb1788eb0688f8b6b0b68a8d1105623b8fa4c318",
    "at_allowance": "257332d1650524a9c518d93477aa49a3309780b1a6eaa591b8d237f9e2f3a670",
    "bad_start": "4d163962fbf1efe1dfbe0c3104e9842d7655959b5a0d8f630407cde51dddf58c",
    "chapeau": "af5ba898a0dedc680f63b366cb754e87cf9dc6fe927ecacd37e5267714bc552f",
    "clean": "6d05d3d7f862478905d14b046172fe15919b339af161b3d1bdac7329f5814b76",
    "revision": "74f514a271dc8b6eff4a5c57ae18af5bb815910ace409af19797a5152f18c77e",
    "slot": "6650eda326aa6d6966b99bfc7cddd1676812e7d4c2c9245d6c09577f973d69b0",
    "stmt_retry": "16ee41bfe3a087c9af7a0f9f20de288df30babb13c40344a1678eb153ced9667",
    "title": "af500f37e45e905e0a287f451e9396b769d0ce15001429e4e136d6a69fdd817e",
    "wording_short": "aa2def69d204b9a26ff1552e182257e60a19276f72ab9d2f4454dfd13cfff333",
}


def _v1_once(phrase, label):
    """An edit that blanks the first answer to a prompt holding `phrase` to a bare `label`."""
    st = {}

    def edit(prompt, text):
        if phrase in prompt and not st:
            st["x"] = 1
            return _blank_label(text, label)
        return text
    return edit


def _v1_wording_short():
    st = {}

    def edit(prompt, text):
        if "Write one lead-in sentence" in prompt and not st:
            st["x"] = 1
            lines = text.split("\n")
            lines[[i for i, ln in enumerate(lines) if ln.startswith("WORDING:")][0]] = "WORDING: short little wording"
            return "\n".join(lines)
        return text
    return edit


def _v1_bad_start():
    st = {}

    def edit(prompt, text):
        if "Write a revised version of this one wording" in prompt and not st.get("r"):
            st["r"] = 1
            return _R1_BAD_REV
        if "Write one lead-in sentence" in prompt and not st.get("c"):
            st["c"] = 1
            return _blank_label(text, "LEAD-IN")
        return text
    return edit


def _sha_of(obj):
    import hashlib
    import json
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=True).encode("ascii")).hexdigest()


def v1_reference(names=None):
    """{name: SHA-256} of the fixed seeded fake v1 runs, produced by the `nss` in force: every prompt sent, the reply
    and the record of each run (the per-call log included), and a v1 reply at the allowance. V1_REF holds the values
    the code of ba91ceef gave (`py -3.12 -X utf8 tools/neg_synth_v2_part4_checks.py --v1-reference` prints them)."""
    cfg1 = _v1_small_cfg()
    small1 = nss.load_small(cfg1)
    card_a = _find(CFG1, range(806000, 806800), lambda c: any(a["agreed"] for a in c["structure"]["articles"])
                   and _has_refresh(c))
    card_b = _find(CFG1, range(807000, 807800), lambda c: any(not a["agreed"] for a in c["structure"]["articles"]))
    card_c = _find(CFG1, range(805000, 805200), lambda c: True)
    runs = {
        "clean": (card_a, "v1ref-clean", None),
        "title": (card_a, "v1t", _v1_once("Write a short title for each of the", "TITLE")),
        "agreed": (card_a, "v1a", _v1_once("Write its full text", "TEXT")),
        "chapeau": (card_a, "v1c", _v1_once("Write one lead-in sentence", "LEAD-IN")),
        "slot": (card_a, "v1s", _v1_once("Write one lead-in sentence", "WORDING")),
        "revision": (card_a, "v1r", _v1_once("Write a revised version of this one wording", "REVISION")),
        "wording_short": (card_a, "v1w", _v1_wording_short()),
        "bad_start": (card_b, "r1v1", _v1_bad_start())}
    out = {}
    for name, (card, salt, edit) in runs.items():
        if names is None or name in names:
            reply, record, sent = _own_run(card, cfg1, salt, edit)
            out[name] = _sha_of({"prompts": sent, "reply": reply, "record": record})
    if names is None or "stmt_retry" in names:
        sent = []
        reply, record = nss.generate_item(card_c, cfg1, _retry_fake("805v1", small1, _blank(["firm_limit", "accepting"]),
                                                                    "good", sent))
        out["stmt_retry"] = _sha_of({"prompts": sent, "reply": reply, "record": record})
    if names is None or "at_allowance" in names:
        run = nss.Run(lambda prompt, seed=None, max_new_tokens=None: {
            "reply": "IN FAVOUR: one\nAGAINST: two", "new_tokens": max_new_tokens}, small1, cfg1, _Engine())
        got = run.ask("retry_statement", "x", ["in_favour"], retry=True)
        out["at_allowance"] = _sha_of({"got": got, "failures": dict(run.failures), "log": run.log,
                                       "retries": dict(run.retries)})
    return out


def _v1_matches(names=None):
    got = v1_reference(names)
    return {k: v == V1_REF.get(k) for k, v in got.items()}


@contextlib.contextmanager
def _allowance_relaxed():
    """The code under test with D-999's rule broken: Run.ask keeps the last field of a reply at the allowance (the
    blanking is undone after the real ask), so the at-allowance proofs fail because the rule is broken."""
    real_ask, real_parse, seen = nss.Run.ask, nss.parse_lines, {}

    def parse(*a, **k):
        out = real_parse(*a, **k)
        seen["last"] = out[-1] if out else None
        return out

    def ask(self, *a, **k):
        seen["last"] = None
        got = real_ask(self, *a, **k)
        if self.log and self.log[-1].get("at_allowance") and got and seen.get("last") is not None:
            got[-1] = seen["last"]
            self.failures["at_allowance"] -= 1
        return got
    with patch.object(nss, "parse_lines", parse), patch.object(nss.Run, "ask", ask):
        yield


@contextlib.contextmanager
def _v1_prompt_altered():
    """The neutralisation of every v1 byte proof: a retry prompt grows by one space, and the v1 reply at the allowance
    keeps its last field. It must fail on the hash (the prompt hashes and the at_allowance hash alike)."""
    real = nss.prompt_of

    def altered(kind, *a, **k):
        out = real(kind, *a, **k)
        return out + " " if kind == "retry" else out
    with patch.object(nss, "prompt_of", altered), _allowance_relaxed():
        yield


def _reference_from_commit(commit=V1_REF_COMMIT):
    """v1_reference() computed by the module of `commit` (git show, imported from a temporary folder), the helpers of
    this file untouched. Used to produce V1_REF, never by a check."""
    import importlib.util
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "neg_synth_small_ref.py"
        path.write_bytes(subprocess.run(["git", "-C", str(ROOT), "show", "%s:tools/neg_synth_small.py" % commit],
                                        check=True, capture_output=True).stdout)
        spec = importlib.util.spec_from_file_location("neg_synth_small_ref", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.ROOT = ROOT   # its config paths are read from this checkout
        space, real = globals(), globals()["nss"]
        space["nss"] = mod
        try:
            return v1_reference()
        finally:
            space["nss"] = real


_START_RE = re.compile(r'begin with exactly these words, unchanged and in the same order: "(.*?)"\.')
_FORM_RE = re.compile(r"^([A-Z][A-Z -]*?): \.\.\.$", re.M)
_EXAMPLE_HEAD = "Worked example (a different, invented negotiation):\n"
_COUNTS = {}   # the largest own-field prompts of the 806 proofs, for the report (chars divided by 3)


def _is_retry(prompt):
    return "An earlier answer could not be used:" in prompt


def _form_of(prompt):
    return prompt.split("Form to fill:\n")[1]


def _band_lines(prompt):
    return re.findall(r"^- ([a-z_]+): \d+ to \d+ words\.$", prompt, re.M)


def _own_fake(salt, sent, edit=None):
    """The v2 fake model with the retry forms answered too (a label's own kind of text, fresh words); `edit(prompt,
    text)` may change any reply. It never sees a card."""
    base = form_fake(salt)
    rng = random.Random("genapi4-own:" + salt)
    fresh = lambda n: " ".join(_words(rng, n)) + "."

    def make(label):
        if label == "TITLE":
            return " ".join(_words(rng, 3))
        if label == "TEXT":
            return fresh(30) + "\n\n" + fresh(15)
        if label == "LEAD-IN":
            return fresh(12)
        if label == "WORDING":
            return fresh(20)
        return fresh(12)

    def generate(prompt, seed=None, max_new_tokens=None):
        sent.append(prompt)
        if "Form to fill:\n" in prompt and not _START_RE.search(prompt):
            text = "\n".join("%s: %s" % (lab, make(lab)) for lab in _FORM_RE.findall(_form_of(prompt)))
        else:
            text = base(prompt)
        return edit(prompt, text) if edit else text
    return generate


def _own_run(card, cfg, salt, edit=None):
    sent = []
    reply, record = nss.generate_item(card, cfg, _own_fake(salt, sent, edit))
    return reply, record, sent


def _blank_label(text, label, nth=0):
    """The nth line starting with `label:` left a bare label (what a blank answer parses to)."""
    lines = text.split("\n")
    at = [i for i, ln in enumerate(lines) if ln.startswith(label + ":")][nth]
    lines[at] = label + ":"
    return "\n".join(lines)


def _open_slots(card):
    return [x for a in ns.brief_view(card)["articles"] if not a["agreed"] for x in a["slots"]]


def _agreed_and_open_card():
    return _find(CFG2, range(806000, 806800), lambda c: any(a["agreed"] for a in c["structure"]["articles"])
                 and any(not a["agreed"] for a in c["structure"]["articles"]))


def _has_refresh(c):
    """The first statement is about the first open article's first wording (or the article as a whole)."""
    v = ns.brief_view(c)
    a = next((a for a in v["articles"] if not a["agreed"]), None)
    x = v["statements"][0] if v["statements"] else None
    return bool(a and x and x["article"] == a["id"] and (x["wording"] is None or x["wording"] == a["slots"][0]))


def _words_above(small, cfg, label, band, n):
    low, high = cfg["generation"]["word_bands"][band]
    return small["own_field"]["reasons"]["words_above"].format(label=label, count=n, low=low, high=high)


# R1 ------------------------------------------------------------------------------------------------------------------

def observe_own_reasons():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    rng = random.Random("own-reasons")
    long = lambda n: " ".join(_words(rng, n)) + "."
    st = {}
    lab = small["labels"]

    def edit(prompt, text):
        if "Write five versions" in prompt and "stmt" not in st:
            lines = text.split("\n")
            lines[0] = "IN FAVOUR: " + long(60)
            lines[1] = "AGAINST:"
            st["stmt"] = len(ns._words(lines[0].split(": ", 1)[1]))
            return "\n".join(lines)
        if "Write a short title for each of the" in prompt and "title" not in st:
            lines = text.split("\n")
            lines[0] = "TITLE: " + " ".join(_words(rng, 12))
            st["title"] = 12
            return "\n".join(lines)
        if "Write a revised version of this one wording" in prompt and "rev" not in st:
            body = _START_RE.search(prompt).group(1) + " " + long(80)
            st["rev"] = len(ns._words(body))
            return "REVISION: " + body
        if "Write the version of this one wording" in prompt and "earl" not in st:
            body = _START_RE.search(prompt).group(1) + " " + long(80)
            st["earl"] = len(ns._words(body))
            return "EARLIER: " + body
        return text
    reply, record, sent = _own_run(card, cfg, "own-reasons", edit)
    retries = [p for p in sent if _is_retry(p)]
    pick = lambda head: next((p for p in retries if _form_of(p).startswith(head + ": ...")), "")
    s_p, t_p, r_p, e_p = pick("IN FAVOUR"), pick("TITLE"), pick("REVISION"), pick("EARLIER")
    _track(sent)
    got = {}
    nss._retry_units(["words:statement:S1:in_favour", "reply_form:statement:S1:against"], got)
    return {
        "unit_keeps_every_field_reason": got == {("statement", "S1"): {"in_favour": "words", "against": "reply_form"}},
        "statement": {
            "count_direction_limit": "%s: %s" % (lab["in_favour"], _words_above(small, cfg, lab["in_favour"],
                                                                                "statement", st.get("stmt"))) in s_p,
            "other_field_has_its_own_reason": "%s: %s" % (lab["against"], small["retry_reasons"]["reply_form"]) in s_p,
            "only_its_band_line": _band_lines(s_p) == ["statement"]},
        "title": {"count_direction_limit": _words_above(small, cfg, lab["title"], "title", st.get("title")) in t_p,
                  "only_its_band_line": _band_lines(t_p) == ["title"]},
        "revision": {"count_direction_limit": _words_above(small, cfg, lab["revision"], "revision",
                                                           st.get("rev")) in r_p,
                     "only_its_band_line": _band_lines(r_p) == ["revision"]},
        "earlier": {"count_direction_limit": _words_above(small, cfg, lab["earlier_text"], "revision",
                                                          st.get("earl")) in e_p,
                    "only_its_band_line": _band_lines(e_p) == ["revision"],
                    "limit_is_the_revisions": "Its word limit is the revision's." in e_p},
        "no_placeholder_left": not any(PLACEHOLDER.search(p) for p in sent),
    }


def expected_own_reasons():
    return {"unit_keeps_every_field_reason": True,
            "statement": {"count_direction_limit": True, "other_field_has_its_own_reason": True,
                          "only_its_band_line": True},
            "title": {"count_direction_limit": True, "only_its_band_line": True},
            "revision": {"count_direction_limit": True, "only_its_band_line": True},
            "earlier": {"count_direction_limit": True, "only_its_band_line": True, "limit_is_the_revisions": True},
            "no_placeholder_left": True}


@contextlib.contextmanager
def neutralise_own_reasons():
    """The key off: the reason is the old sentence, every retry shows all six band lines."""
    with patch.object(nss, "own_field", lambda small: False):
        yield


# R2a -----------------------------------------------------------------------------------------------------------------

def observe_own_example():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _agreed_and_open_card()
    view = ns.brief_view(card)
    lab = small["labels"]
    st = {}

    def edit(prompt, text):
        if "Write a short title for each of the" in prompt and "title" not in st:
            st["title"] = 1
            return _blank_label(text, "TITLE")
        if "Write its full text" in prompt and "agreed" not in st:
            st["agreed"] = 1
            return _blank_label(text, "TEXT")
        if "Write one lead-in sentence" in prompt and "article" not in st:
            st["article"] = 1
            return _blank_label(_blank_label(text, "LEAD-IN"), "WORDING")
        if _is_retry(prompt) and not _START_RE.search(prompt):
            # a model that copies the label of the example it was shown instead of the label asked for
            shown = re.match(r"([A-Z][A-Z -]*?):", prompt.split(_EXAMPLE_HEAD)[1]).group(1)
            asked = _FORM_RE.findall(_form_of(prompt))[0]
            return text.replace(asked + ":", shown + ":", 1)
        return text
    reply, record, sent = _own_run(card, cfg, "own-example", edit)
    a_open = next(a for a in view["articles"] if not a["agreed"])
    a_agreed = next(a for a in view["articles"] if a["agreed"])
    retries = [p for p in sent if _is_retry(p)]
    pick = lambda head: next((p for p in retries if _form_of(p).startswith(head + ": ...")), "")
    ex = lambda name, key: "%s: %s" % (lab[key], dict(nss.parse_lines(small["examples"][name], lab))[key])
    want = {"TITLE": ex("titles", "title"), "TEXT": ex("agreed", "text"), "LEAD-IN": ex("article", "chapeau"),
            "WORDING": ex("article", "wording")}
    bands = {"TITLE": ["title"], "TEXT": ["agreed_text"], "LEAD-IN": ["chapeau"], "WORDING": ["wording"]}
    body = reply["articles"][a_open["id"]]
    out = {"filled": {"title": bool(reply["titles"][view["titles"][0]].strip()),
                      "agreed": bool(reply["articles"][a_agreed["id"]]["agreed_text"].strip()),
                      "chapeau": bool(body["chapeau"].strip()),
                      "wording": bool(body["wordings"][a_open["slots"][0]]["wording"].strip())}}
    for head in ("TITLE", "TEXT", "LEAD-IN", "WORDING"):
        p = pick(head)
        out[head] = {"retried": bool(p), "shows_its_own_line_only": bool(p) and p.split(_EXAMPLE_HEAD)[1].split(
            "\n\nForm to fill:")[0] == want[head], "only_its_band_line": _band_lines(p) == bands[head]}
    _track(sent)
    return out


def expected_own_example():
    one = {"retried": True, "shows_its_own_line_only": True, "only_its_band_line": True}
    return {"filled": {"title": True, "agreed": True, "chapeau": True, "wording": True},
            "TITLE": one, "TEXT": one, "LEAD-IN": one, "WORDING": one}


@contextlib.contextmanager
def neutralise_own_example():
    """The key off: every retry shows the WORDING example, and a model copying its label answers with the wrong one."""
    with patch.object(nss, "own_field", lambda small: False):
        yield


def observe_own_example_dual():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    view = ns.brief_view(card)
    a_open = next(a for a in view["articles"] if not a["agreed"])
    own_line = dict(nss.parse_lines(small["examples"]["article"], small["labels"]))["chapeau"]
    old_line = dict(nss.parse_lines(small["examples"]["retry"], small["labels"]))["wording"]
    out = {}
    for name, text in (("copy_of_own_type_example", own_line), ("copy_of_retry_example", old_line)):
        st = {}

        def edit(prompt, reply_text, text=text, st=st):
            if "Write one lead-in sentence" in prompt and not st:
                st["x"] = 1
                return _blank_label(reply_text, "LEAD-IN")
            if _is_retry(prompt) and _form_of(prompt).startswith("LEAD-IN: ..."):
                return "LEAD-IN: " + text
            return reply_text
        reply, record, sent = _own_run(card, cfg, "own-dual", edit)
        out[name] = {"kept": bool(reply["articles"][a_open["id"]]["chapeau"].strip()),
                     "example_copy_counted": record["failed_fields"].get("example_copy", 0)}
    return out


def expected_own_example_dual():
    return {"copy_of_own_type_example": {"kept": False, "example_copy_counted": 1},
            "copy_of_retry_example": {"kept": False, "example_copy_counted": 1}}


@contextlib.contextmanager
def neutralise_own_example_dual():
    """Only the shown example checked, the old WORDING retry example dropped."""
    real = nss.Run._example

    def own_only(self, kind):
        if nss.own_field(self.small) and kind in nss._OWN_RETRY_KINDS:
            ex = nss._OWN_EXAMPLE[kind][0]
            key = ("own_only", ex)
            if key not in self._example_runs:
                runs = set()
                for _k, v in nss.parse_lines(self.small["examples"][ex], self.small["labels"]):
                    runs |= nss.run_words(v, self.small["limits"]["example_run_words"])
                self._example_runs[key] = runs
            return self._example_runs[key]
        return real(self, kind)
    with patch.object(nss.Run, "_example", own_only):
        yield


# R2b -----------------------------------------------------------------------------------------------------------------

def observe_own_refresh():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _find(CFG2, range(806000, 806800), _has_refresh)
    view = ns.brief_view(card)
    x0 = view["statements"][0]["slot"]
    st = {"stmt": 0, "after": False, "out": None}

    def edit(prompt, text):
        if "Write one lead-in sentence" in prompt and "article" not in st:
            st["article"] = 1
            lines = text.split("\n")
            lines[[i for i, ln in enumerate(lines) if ln.startswith("WORDING:")][0]] = "WORDING: short little wording"
            return "\n".join(lines)
        if _is_retry(prompt) and _form_of(prompt).startswith("WORDING: ..."):
            st["after"] = True
        if "Write five versions" in prompt:
            st["stmt"] += 1
            if st["stmt"] == 1:
                return _blank_label(text, "IN FAVOUR")          # a unit queued for a retry before the refresh
            if st["after"] and st["out"] is None:
                st["out"] = dict(nss.parse_lines(text, small["labels"]))
                return _blank_label(text, "ACCEPTING")           # the refresh blanks one version
        return text
    reply, record, sent = _own_run(card, cfg, "own-refresh", edit)
    final, ro = reply["statements"][x0], st["out"] or {}
    stmt_retries = [p for p in sent if "Write only these versions" in p]
    n_refresh = sum(1 for p in sent if "Write five versions" in p) - len(view["statements"])
    marked = [e for e in record["call_log"] if e.get("refresh")]
    _track(sent)
    return {
        "a_refresh_happened": n_refresh >= 1 and st["out"] is not None,
        "one_statement_retry": len(stmt_retries) == 1,
        "asks_exactly_the_blanked_version": [_form_of(p) for p in stmt_retries] == ["ACCEPTING: ..."],
        "good_versions_byte_equal": all(final[v] == ro.get(v) for v in
                                        ("in_favour", "against", "firm_limit", "conditional_offer")),
        "blanked_version_filled": bool(final["accepting"].strip()),
        "refresh_marked_apart": len(marked) == n_refresh and all(e["kind"] == "statement" and not e["retry"]
                                                                for e in marked)
        and record.get("refresh_calls") == n_refresh
        and not any(e.get("refresh") for e in record["call_log"] if e["kind"] == "retry_statement"),
        "valid_after": ns.reply_problems(card, reply, cfg) == [],
    }


def expected_own_refresh():
    return {"a_refresh_happened": True, "one_statement_retry": True, "asks_exactly_the_blanked_version": True,
            "good_versions_byte_equal": True, "blanked_version_filled": True, "refresh_marked_apart": True,
            "valid_after": True}


@contextlib.contextmanager
def neutralise_own_refresh():
    """The statement pass off: a refreshed statement is never retried, and no unit queued before the refresh is
    recomputed (the explicit pass is the only place a statement retry is asked under the key)."""
    with patch.object(nss, "_statement_pass", lambda *a, **k: None):
        yield


# R3 ------------------------------------------------------------------------------------------------------------------

def _earlier_edit_b(prompt, text, st):
    """A model that cannot see the revision repeats it; one that sees it writes on from the start in new words. The
    first earlier call always repeats it."""
    asked_earlier = ("Write the version of this one wording" in prompt) or (
        _is_retry(prompt) and _form_of(prompt).startswith("EARLIER: ..."))
    m = _START_RE.search(prompt)
    if "Write a revised version of this one wording" in prompt and m:
        st["revs"][m.group(1)] = text.split(": ", 1)[1]
    if asked_earlier and m:
        st["n"] += 1
        shown = re.search(r"The revision of this wording is:\n(.*)\n", prompt)
        if st["n"] == 1 or not shown:
            return "EARLIER: " + st["revs"][m.group(1)]
    return text


def observe_own_earlier():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    view = ns.brief_view(card)
    earlier = sorted(ns.earlier_slots(card["structure"]))
    out = {}
    # (a) a clean run: the first earlier call shows the slot's revision, and still no statement, stance, party or round
    reply, record, sent = _own_run(card, cfg, "own-earlier-a")
    firsts = [p for p in sent if "Write the version of this one wording" in p]
    wording = lambda w: reply["articles"][w.split(".")[0]]["wordings"][w]
    names = [p["name"] for p in card["structure"]["parties"]]
    stmt_texts = [v for body in reply["statements"].values() for v in body.values()]
    out["first_call_shows_the_revision"] = len(firsts) == len(earlier) and all(
        any(("as it stands in this round, is:\n%s\nThe revision of this wording is:\n%s\n" % (
            wording(w)["wording"], wording(w)["revision"])) in p for p in firsts) for w in earlier)
    out["tells_not_to_share_with_the_revision"] = bool(firsts) and all(
        "after the given opening words it shares no run of five or more words with the revision" in p for p in firsts)
    out["no_statement_stance_party_or_round"] = bool(firsts) and not any(
        "Write five versions" in p or "spoke in round" in p or "IN FAVOUR" in p or "CONDITIONAL" in p
        or any(n in p for n in names) or any(t in p for t in stmt_texts) for p in firsts)
    out["clean_run_valid"] = ns.reply_problems(card, reply, cfg) == []
    _track(sent)
    # (b) an earlier version repeating the revision: raised with the key off; with it on the retry is shown the
    # revision and the compliant answer passes
    st = {"n": 0, "revs": {}}
    reply, record, sent = _own_run(card, cfg, "own-earlier-b", lambda p, t: _earlier_edit_b(p, t, st))
    retry_e = [p for p in sent if _is_retry(p) and _form_of(p).startswith("EARLIER: ...")]
    problems = ns.reply_problems(card, reply, cfg)
    out["repeat_of_the_revision"] = {
        "problem_codes": sorted({c.split(":")[0] for c in problems}),
        "earlier_retried_once": record["retries_by_kind"].get("retry_earlier"),
        "retry_shows_the_revision": bool(retry_e) and all("The revision of this wording is:\n" in p for p in retry_e)}
    _track(sent)
    # (c) a slot written again: the earlier version is asked from the new wording and shown the new revision
    s = earlier[0]
    aid, idx = s.split(".")[0], int(s.split(".")[1]) - 1
    at_article = [a["id"] for a in view["articles"] if not a["agreed"]].index(aid)
    st = {"n": 0}

    def edit_c(prompt, text):
        if "Write one lead-in sentence" in prompt:
            st["n"] += 1
            if st["n"] == at_article + 1:
                lines = text.split("\n")
                lines[[i for i, ln in enumerate(lines) if ln.startswith("WORDING:")][idx]] = "WORDING: short little wording"
                return "\n".join(lines)
        return text
    reply, record, sent = _own_run(card, cfg, "own-earlier-c", edit_c)
    final = reply["articles"][aid]["wordings"][s]
    retry_e = [p for p in sent if _is_retry(p) and _form_of(p).startswith("EARLIER: ...")
               and small["retry_reasons"]["wording_changed"] in p]
    out["slot_written_again"] = {
        "earlier_asked_again": len(retry_e) == 1,
        "shows_the_new_revision": bool(retry_e) and bool(final["revision"].strip()) and (
            "The revision of this wording is:\n%s\n" % final["revision"]) in retry_e[0],
        "valid_after": ns.reply_problems(card, reply, cfg) == []}
    _track(sent)
    return out


def expected_own_earlier():
    return {"first_call_shows_the_revision": True, "tells_not_to_share_with_the_revision": True,
            "no_statement_stance_party_or_round": True, "clean_run_valid": True,
            "repeat_of_the_revision": {"problem_codes": [], "earlier_retried_once": 1,
                                       "retry_shows_the_revision": True},
            "slot_written_again": {"earlier_asked_again": True, "shows_the_new_revision": True, "valid_after": True}}


@contextlib.contextmanager
def neutralise_own_earlier():
    """The key off: the earlier call never sees the revision, so a repeat of its tail is raised."""
    with patch.object(nss, "own_field", lambda small: False):
        yield


def observe_own_order():
    cfg = small_cfg2()
    card = _v2_card()
    view = ns.brief_view(card)
    earlier_slots = [x for a in view["articles"] if not a["agreed"] for x in a["slots"]
                     if x in ns.earlier_slots(card["structure"])]
    s = earlier_slots[0]
    n_rev = _open_slots(card).index(s) + 1
    n_earl = earlier_slots.index(s) + 1
    rng = random.Random("own-order")
    long = lambda n: " ".join(_words(rng, n)) + "."
    st = {"rev": 0, "earl": 0}

    def edit(prompt, text):
        if "Write a revised version of this one wording" in prompt:
            st["rev"] += 1
            if st["rev"] == n_rev:
                return "REVISION: " + _START_RE.search(prompt).group(1) + " " + long(80)
        if "Write the version of this one wording" in prompt:
            st["earl"] += 1
            if st["earl"] == n_earl:
                st["bad_earlier"] = _START_RE.search(prompt).group(1) + " " + long(80)
                return "EARLIER: " + st["bad_earlier"]
        return text
    reply, record, sent = _own_run(card, cfg, "own-order", edit)
    kinds = [e["kind"] for e in record["call_log"] if e["retry"]]
    entry = reply["articles"][s.split(".")[0]]["wordings"][s]
    r_p = next((p for p in sent if _is_retry(p) and _form_of(p).startswith("REVISION: ...")), "")
    e_p = next((p for p in sent if _is_retry(p) and _form_of(p).startswith("EARLIER: ...")), "")
    return {"retry_order": kinds,
            "revision_retry_shows_the_kept_earlier": ("kept as it stands:\n%s\n" % st["bad_earlier"]) in r_p,
            "earlier_retry_shows_the_new_revision": ("The revision of this wording is:\n%s\n" % entry["revision"]) in e_p,
            "valid_after": ns.reply_problems(card, reply, cfg) == [],
            "order_key_is_explicit": [k for (k, _key), _v in nss._retry_order(
                {("earlier", "A1.1"): 0, ("revision", "A1.1"): 0, ("title", "A1"): 0, ("slot", "A1.1"): 0},
                True)] == ["slot", "title", "revision", "earlier"]}


def expected_own_order():
    return {"retry_order": ["retry_revision", "retry_earlier"], "revision_retry_shows_the_kept_earlier": True,
            "earlier_retry_shows_the_new_revision": True, "valid_after": True, "order_key_is_explicit": True}


@contextlib.contextmanager
def neutralise_own_order():
    """The old alphabetical order: the earlier version is asked before the revision of the same round."""
    real = nss._retry_order
    with patch.object(nss, "_retry_order", lambda todo, explicit=False: real(todo, False)):
        yield


# budget and the v1 bytes ---------------------------------------------------------------------------------------------

def observe_own_budget():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    bands = cfg["generation"]["word_bands"]
    # the worst case of each call: every field at its upper word limit in long words, the longest setting, the most
    # wordings of an article the config draws
    setting = "s" * max(len(s) for s in CFG2["pools"]["subjects"])
    words = lambda n: " ".join(["abcdefghi"] * n)
    n_prop = max(int(k) for k in CFG2["distributions"]["proposals_per_article"])
    values = {"title": words(bands["title"][1]), "chapeau": words(bands["chapeau"][1]),
              "wording": words(bands["wording"][1]), "revision": words(bands["revision"][1]),
              "others": "\n".join(words(bands["wording"][1]) for _ in range(n_prop - 1)),
              "start": words(bands["wording"][1] - 1), "next_word": "abcdefghi",
              "siblings": "\n".join(words(bands["revision"][1]) for _ in range(2 * (n_prop - 1)))}
    sentence = small["own_field"]["reasons"]["words_above"].format(label="REVISION", count=99, low=10, high=45)
    kept = nss._fill(small["own_field"]["earlier_part"], {"earlier": words(bands["revision"][1])})
    prompts = {
        "earlier": nss.prompt_of("earlier", small, cfg, setting=setting, **values),
        "revision": nss.prompt_of("revision", small, cfg, setting=setting, **values),
        "retry_earlier": nss.prompt_of("retry", small, cfg, setting=setting, context=nss._fill(
            small["own_field"]["retry_context"]["earlier"], values), reason=sentence, form="EARLIER: ...",
            example=small["examples"]["earlier"], bands=nss._band_line(small, cfg, "revision")),
        "retry_revision": nss.prompt_of("retry", small, cfg, setting=setting, context=nss._fill(
            small["own_field"]["retry_context"]["revision"], dict(values, earlier_part=kept)), reason=sentence,
            form="REVISION: ...", example=small["examples"]["revision"], bands=nss._band_line(small, cfg, "revision"))}
    allow = nss.allowance_of(["earlier_text"], small, cfg)
    out = {}
    for name, p in prompts.items():
        out[name] = {"no_placeholder_left": not PLACEHOLDER.search(p),
                     "within_3500": -(-len(p) // 3) + allow <= small["limits"]["context_limit_tokens"]}
        _COUNTS[name] = -(-len(p) // 3)
    return out


def expected_own_budget():
    one = {"no_placeholder_left": True, "within_3500": True}
    return {"earlier": one, "revision": one, "retry_earlier": one, "retry_revision": one}


@contextlib.contextmanager
def neutralise_own_budget():
    """An own-field earlier template that shows the revision thirty times must be caught by the limit."""
    real = nss.load_small

    def bloated(cfg):
        small = real(cfg)
        small["own_field"]["templates"]["earlier"] = small["own_field"]["templates"]["earlier"].replace(
            "The revision of this wording is:\n{revision}\n", "The revision of this wording is:\n{revision}\n" * 30)
        return small
    with patch.object(nss, "load_small", bloated):
        yield


def observe_own_v1_bytes():
    """The key absent (the v1 file, and the v2 file with the key removed): every prompt and retry field of each new
    branch is what it was before, and the refresh, the statement pass and the order are not touched."""
    cfg1 = _v1_small_cfg()
    small1 = nss.load_small(cfg1)
    card1 = _find(CFG1, range(806000, 806800), lambda c: any(a["agreed"] for a in c["structure"]["articles"])
                  and _has_refresh(c))
    out = {"declares_no_key": "retry_detail" not in small1 and "own_field" not in small1}
    # every prompt, reply and record of the v1 runs is what the code of ba91ceef gave (stored SHA-256 values)
    out["hashes_from_ba91ceef"] = _v1_matches()
    reply, record, sent = _own_run(card1, cfg1, "v1w", _v1_wording_short())
    out["refresh_unmarked"] = "refresh_calls" not in record and not any("refresh" in e or "first_writing" in e
                                                                        for e in record["call_log"]) \
        and record["retries_by_kind"].get("statement", 0) >= 1
    # the v2 file with the key removed: the earlier call as before, no revision shown, the old order
    real = nss.load_small

    def popped(cfg):
        small = real(cfg)
        small.pop("retry_detail", None)
        return small
    cfg2, card2 = small_cfg2(), _v2_card()
    with patch.object(nss, "load_small", popped):
        small2 = nss.load_small(cfg2)
        reply, record, sent = _own_run(card2, cfg2, "v1e")
        view2 = ns.brief_view(card2)
        s = sorted(ns.earlier_slots(card2["structure"]))[0]
        values = nss._revision_values(view2, reply, s, cfg2)[1]
        old = nss._fill(small2["templates"]["earlier"], dict(
            {"preamble": small2["preamble"], "rules": small2["rules"], "bands": nss._bands(small2, cfg2, "earlier"),
             "example": small2["examples"]["earlier"], "setting": view2["subject"]},
            **dict(nss._labels(small2), **values)))
        out["v2_key_removed_first_earlier"] = old in sent and not any("The revision of this wording is" in p
                                                                       for p in sent)
        rng = random.Random("v1o")
        bad = lambda: " ".join(_words(rng, 80)) + "."
        n = {"rev": 0}

        def edit_o(prompt, text):
            if "Write a revised version of this one wording" in prompt:
                n["rev"] += 1
                if n["rev"] == 1:
                    return "REVISION: " + _START_RE.search(prompt).group(1) + " " + bad()
            if "Write the version of this one wording" in prompt and "e" not in n:
                n["e"] = 1
                return "EARLIER: " + _START_RE.search(prompt).group(1) + " " + bad()
            return text
        reply, record, _s = _own_run(card2, cfg2, "v1o", edit_o)
        kinds = [e["kind"] for e in record["call_log"] if e["retry"] and e["kind"] in ("retry_revision",
                                                                                         "retry_earlier")]
        out["v2_key_removed_order_alphabetical"] = kinds == sorted(kinds) and len(kinds) == 2
    return out


def expected_own_v1_bytes():
    return {"declares_no_key": True, "hashes_from_ba91ceef": {k: True for k in V1_REF},
            "refresh_unmarked": True, "v2_key_removed_first_earlier": True,
            "v2_key_removed_order_alphabetical": True}


@contextlib.contextmanager
def neutralise_own_v1_bytes():
    """A v1 retry prompt one space longer: the stored hashes must catch it."""
    with _v1_prompt_altered():
        yield


# 807 (D-1082 round 1; the operator's 18:55 word: eight findings of the extra review, behind retry_detail own_field) ----

_R1_BAD_REV = "REVISION: Every party will bring its own sentence about the harbour fees."
_R1_BAD_EARL = "EARLIER: Every party will bring its own sentence about the harbour lamps."
_R1_SENTENCE = "Put no punctuation mark directly after the last of these words and no quotation marks around the line."
_R1_OLD_EXAMPLES = {
    "earlier": "The wording was: Each party pays a fixed yearly sum set by the number of ships it sends past the rocks.\n"
               "The earlier version had to begin with: Each party pays a fixed yearly sum set by the number\n"
               "EARLIER: Each party pays a fixed yearly sum set by the number of lamps standing on its own shore at the "
               "start of the season.",
    "statement": "IN FAVOUR: Our hives stand beside three orchards, so we back the yearly inspection duty and will "
                 "gladly pay the small fee that comes with it.\nAGAINST: Checking every brood box twice a season would "
                 "unsettle the swarms, and a duty like that punishes careful keepers, so we cannot back it.\nFIRM LIMIT: "
                 "No inspector will open our hives without a full day's warning, and on that point we will hold our "
                 "ground whatever pressure is applied.\nCONDITIONAL: We dislike the duty in its present form, yet we "
                 "would sign if each visit were made by a keeper from our own valley.\nACCEPTING: That suits our "
                 "apiaries well, and we are ready to put our name to it today.",
    "article": "LEAD-IN: The parties will share the costs of keeping the lighthouse lamps lit.\nWORDING: Each party pays "
               "a fixed yearly sum set by the number of ships it sends past the rocks.\nWORDING: The richest three "
               "parties pay for the lamps and the others contribute labour when asked.",
    "agreed": "TEXT: The parties agree to keep the northern harbour open to every flag in all seasons, and to publish "
              "each year the list of vessels that used it.\n\nA party that cannot meet its share of the dredging work "
              "in a given year may ask the others for a delay of up to one year."}
_R1_STOCK = ("and we are ready to put", "on that point we will hold our ground", "so we cannot back it",
             "the parties agree to keep", "the parties will share the costs")
_R1_TOPIC = {
    "statement": set("hives hive orchards orchard keepers keeper inspection inspector duty fee brood swarms season "
                     "apiaries apiary visit warning valley".split()),
    "chapeau": set("harbour costs lighthouse lamps".split()),
    "agreed": set("harbour northern flag seasons list vessels".split())}


def _windows(text, n=5):
    w = re.findall(r"\w+", str(text).casefold())
    return [tuple(w[i:i + n]) for i in range(len(w) - n + 1)]


def _r1_forced_start(card, cfg, salt, extra=None):
    """A run whose first revision and first earlier call keep no start (blanked by the start check)."""
    st = {"r": 0, "e": 0}

    def edit(prompt, text):
        if "Write a revised version of this one wording" in prompt and not st["r"]:
            st["r"] = 1
            return _R1_BAD_REV
        if "Write the version of this one wording" in prompt and not st["e"]:
            st["e"] = 1
            return _R1_BAD_EARL
        return extra(prompt, text) if extra else text
    return _own_run(card, cfg, salt, edit)


# findings 2 and 5: the examples ---------------------------------------------------------------------------------------

def observe_r1_examples():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    lab, ex = small["labels"], small["examples"]
    wording = ex["earlier"].split("\n")[0].split("The wording was: ", 1)[1]
    k = len(nss._tokens(ex["earlier"].split("\n")[1].split("had to begin with: ", 1)[1]))
    earl = dict(nss.parse_lines(ex["earlier"], lab))["earlier_text"]
    rev = dict(nss.parse_lines(ex["revision"], lab))["revision"]
    values = {name: [v for _k, v in nss.parse_lines(text, lab)] for name, text in ex.items()}
    seen = {w for vs in values.values() for v in vs for w in _windows(v)}
    topic = set().union(*_R1_TOPIC.values())
    stock = {w for p in _R1_STOCK for w in _windows(p) if not set(w) & topic}   # the named windows with no subject word
    firsts = {"statement": values["statement"], "chapeau": values["article"][:1],
              "agreed": [values["agreed"][0].split("\n\n")[0]]}
    others = list(nss_strings(small)) + [("", s) for s in _strings(CFG2)]
    allowed = nss.run_words(wording, 5)
    left = {}
    for name, vs in values.items():
        mine = set().union(*[nss.run_words(v, 5) for v in vs])
        shared = set()
        for path, s in others:
            if path != "/examples/" + name:
                shared |= mine & nss.run_words(s, 5)
        left[name] = len(shared - allowed)
    return {"earlier_example_keeps_its_start": nss.start_kept(wording, earl, k),
            "revision_example_keeps_its_start": nss.start_kept(wording, rev, k),
            "start_is_the_one_python_takes": nss.revision_start(wording, cfg)[0] == k,
            "stock_windows_gone": not (stock & seen),
            "every_window_has_a_subject_word": {n: all(set(w) & _R1_TOPIC[n] for t in ts for w in _windows(t))
                                                for n, ts in firsts.items()},
            "five_word_runs_shared_with_other_strings": left}


def nss_strings(small):
    """(path, string) of every string of the small-call file."""
    def walk(obj, path):
        if isinstance(obj, str):
            yield path, obj
        elif isinstance(obj, dict):
            for k, v in obj.items():
                yield from walk(v, path + "/" + k)
        elif isinstance(obj, (list, tuple)):
            for i, v in enumerate(obj):
                yield from walk(v, "%s/%d" % (path, i))
    return walk(small, "")


def expected_r1_examples():
    return {"earlier_example_keeps_its_start": True, "revision_example_keeps_its_start": True,
            "start_is_the_one_python_takes": True, "stock_windows_gone": True,
            "every_window_has_a_subject_word": {"statement": True, "chapeau": True, "agreed": True},
            "five_word_runs_shared_with_other_strings": {n: 0 for n in
                                                         ("titles", "agreed", "article", "revision", "statement",
                                                          "retry", "earlier")}}


@contextlib.contextmanager
def neutralise_r1_examples():
    """The examples as they were before the round: the earlier tail goes on with the wording's own next word and the
    stock tails are back."""
    real = nss.load_small

    def old(cfg):
        small = real(cfg)
        small["examples"].update(copy.deepcopy(_R1_OLD_EXAMPLES))
        return small
    with patch.object(nss, "load_small", old):
        yield


# finding 1: the start miss is retried with its own reason; finding 3: the start sentence ------------------------------

def observe_r1_start_reason():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    reply, record, sent = _r1_forced_start(card, cfg, "r1-start")
    _track(sent)
    retries = [p for p in sent if _is_retry(p)]
    r_p = next((p for p in retries if _form_of(p).startswith("REVISION: ...")), "")
    e_p = next((p for p in retries if _form_of(p).startswith("EARLIER: ...")), "")
    why = small["retry_reasons"]
    return {"revision_retry_says_the_start_was_not_kept": why["revision_share"] in r_p and why["reply_form"] not in r_p,
            "earlier_retry_says_the_start_was_not_kept": why["earlier_share"] in e_p and why["reply_form"] not in e_p,
            "start_misses_counted": [record["failed_fields"].get("revision_start"),
                                     record["failed_fields"].get("earlier_start")],
            "valid_after": ns.reply_problems(card, reply, cfg) == []}


def expected_r1_start_reason():
    return {"revision_retry_says_the_start_was_not_kept": True, "earlier_retry_says_the_start_was_not_kept": True,
            "start_misses_counted": [1, 1], "valid_after": True}


@contextlib.contextmanager
def neutralise_r1_start_reason():
    """The retry reason read without the remembered start misses: the generic reply_form sentence."""
    real = nss._why_text
    with patch.object(nss, "_why_text", lambda *a, **k: real(*a[:9])):
        yield


def observe_r1_start_sentence():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    reply, record, sent = _r1_forced_start(_v2_card(), cfg, "r1-sentence")
    _track(sent)
    first_rev = next(p for p in sent if "Write a revised version of this one wording" in p)
    first_earl = next(p for p in sent if "Write the version of this one wording" in p)
    retries = [p for p in sent if _is_retry(p)]
    r_p = next(p for p in retries if _form_of(p).startswith("REVISION: ..."))
    e_p = next(p for p in retries if _form_of(p).startswith("EARLIER: ..."))
    follows = lambda p: ("your next word must be another word, and the rest is new. " + _R1_SENTENCE) in p
    return {"first_revision": p_once(first_rev) and follows(first_rev), "first_earlier": p_once(first_earl) and follows(first_earl),
            "retry_revision": p_once(r_p) and follows(r_p), "retry_earlier": p_once(e_p) and follows(e_p),
            "no_placeholder_left": not any(PLACEHOLDER.search(p) for p in sent)}


def p_once(prompt):
    return prompt.count(_R1_SENTENCE) == 1


def expected_r1_start_sentence():
    return {"first_revision": True, "first_earlier": True, "retry_revision": True, "retry_earlier": True,
            "no_placeholder_left": True}


@contextlib.contextmanager
def neutralise_r1_start_sentence():
    real = nss.load_small

    def stripped(cfg):
        small = real(cfg)
        for node in (small["own_field"]["templates"], small["own_field"]["retry_context"]):
            for k, v in node.items():
                node[k] = v.replace(" " + _R1_SENTENCE, "")
        return small
    with patch.object(nss, "load_small", stripped):
        yield


# finding 4: a revision or earlier version rewritten after a slot retry gets its one retry ---------------------------

def observe_r1_rewritten():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    view = ns.brief_view(card)
    s = sorted(ns.earlier_slots(card["structure"]))[0]
    aid = s.split(".")[0]
    idx = int(s.split(".")[1]) - 1
    at_article = [a["id"] for a in view["articles"] if not a["agreed"]].index(aid)
    wc = small["retry_reasons"]["wording_changed"]
    st = {"n": 0, "r": 0, "e": 0}

    def edit(prompt, text):
        if "Write one lead-in sentence" in prompt:
            st["n"] += 1
            if st["n"] == at_article + 1:
                lines = text.split("\n")
                lines[[i for i, ln in enumerate(lines) if ln.startswith("WORDING:")][idx]] = "WORDING: short little wording"
                return "\n".join(lines)
        if _is_retry(prompt) and wc in prompt:
            if _form_of(prompt).startswith("REVISION: ...") and not st["r"]:
                st["r"] = 1
                return _R1_BAD_REV
            if _form_of(prompt).startswith("EARLIER: ...") and not st["e"]:
                st["e"] = 1
                return _R1_BAD_EARL
        return text
    reply, record, sent = _own_run(card, cfg, "r1-rewritten", edit)
    _track(sent)
    final = reply["articles"][aid]["wordings"][s]
    kinds = [e["kind"] for e in record["call_log"] if e["retry"] and e["kind"] in ("retry_slot", "retry_revision",
                                                                                 "retry_earlier")]
    firsts = [e["kind"] for e in record["call_log"] if e.get("first_writing")]
    retries = [p for p in sent if _is_retry(p)]
    why = small["retry_reasons"]
    return {"revision_filled": bool(final["revision"].strip()), "earlier_filled": bool(final["earlier_text"].strip()),
            "retry_order": kinds, "first_writings_not_retries": firsts,
            "pass_revision_says_the_start_was_not_kept": any(
                _form_of(p).startswith("REVISION: ...") and why["revision_share"] in p for p in retries),
            "pass_earlier_says_the_start_was_not_kept": any(
                _form_of(p).startswith("EARLIER: ...") and why["earlier_share"] in p for p in retries),
            "no_retry_left_blank": not any(k.endswith("_no_retry_left") for k in record["failed_fields"]),
            "valid_after": ns.reply_problems(card, reply, cfg) == []}


def expected_r1_rewritten():
    return {"revision_filled": True, "earlier_filled": True,
            "retry_order": ["retry_slot", "retry_revision", "retry_earlier"],
            "first_writings_not_retries": ["retry_revision", "retry_earlier"],
            "pass_revision_says_the_start_was_not_kept": True, "pass_earlier_says_the_start_was_not_kept": True,
            "no_retry_left_blank": True, "valid_after": True}


@contextlib.contextmanager
def neutralise_r1_rewritten():
    """The explicit pass off: the revision and earlier version written after a slot retry get no retry."""
    with patch.object(nss, "_rewritten_pass", lambda *a, **k: None):
        yield


# finding 6: at allowance -------------------------------------------------------------------------------------------

_ALLOW = {"seen": 0}   # new_tokens under the allowance by this much (0: the cut is seen)


def _r1_allowance_run(shape):
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    base = _retry_fake("r1-allow", small, _blank(["in_favour"]), shape, [])

    def generate(prompt, seed=None, max_new_tokens=None):
        got = base(prompt, seed, max_new_tokens)
        if shape == "rewrites_all_five" and "Write only these versions" in prompt:
            return {"reply": got, "new_tokens": max_new_tokens - _ALLOW["seen"]}   # five lines inside the allowance
        if isinstance(got, dict):
            got["new_tokens"] = max_new_tokens - _ALLOW["seen"]
        return got
    reply, record = nss.generate_item(card, cfg, generate, engine=_Engine())
    slot0 = ns.brief_view(card)["statements"][0]["slot"]
    return cfg, small, reply, record, slot0


def observe_r1_at_allowance():
    """Round 2 finding 3: D-999's rule, "a reply at the allowance fails its last field", is not relaxed under own_field:
    a reply at the allowance blanks its last field whether or not a label line follows it, and the allowance figure
    is the declared one."""
    out = {}
    cfg, small, reply, record, slot0 = _r1_allowance_run("rewrites_all_five")
    log = [e for e in record["call_log"] if e["kind"] == "retry_statement"]
    out["last_field_blank_at_allowance"] = {"blank": not reply["statements"][slot0]["in_favour"].strip(),
                                            "at_allowance_blanks": record["failed_fields"].get("at_allowance", 0),
                                            "call_was_at_allowance": bool(log) and all(e["at_allowance"] for e in log)}
    out["allowance_figure"] = [e["allowance"] for e in log] == [
        int(-(-cfg["generation"]["word_bands"]["statement"][1] * small["limits"]["tokens_per_word"] // 1))
        + small["limits"]["tokens_per_label"] + small["limits"]["margin_tokens"]]
    cfg, small, reply, record, slot0 = _r1_allowance_run("at_allowance")
    out["cut_field_blank"] = {"blank": not reply["statements"][slot0]["in_favour"].strip(),
                              "at_allowance_blanks": record["failed_fields"].get("at_allowance", 0)}
    run = nss.Run(lambda prompt, seed=None, max_new_tokens=None: {
        "reply": "IN FAVOUR: one\nAGAINST: two", "new_tokens": max_new_tokens - _ALLOW["seen"]}, small, cfg, _Engine())
    got = run.ask("retry_statement", "x", ["in_favour"], retry=True)
    out["own_field_run_ask"] = got == [("in_favour", "")] and run.failures["at_allowance"] == 1
    run2 = nss.Run(lambda prompt: "IN FAVOUR: one", small, cfg)
    run2.ask("retry_statement", "x", ["in_favour"], retry=True, unit=("statement", "s1"))
    try:
        run2.ask("retry_statement", "x", ["in_favour"], retry=True, unit=("statement", "s1"))
        twice = False
    except AssertionError:
        twice = True
    run2.retried.clear()
    run2.ask("retry_statement", "x", ["in_favour"], retry=True, unit=("statement", "s1"))
    out["per_field_retry_guard"] = twice and not run2.retried.get((("statement", "s2"), "in_favour"))
    out["no_after_parameter"] = "after" not in nss.parse_lines.__code__.co_varnames[:nss.parse_lines.__code__.co_argcount]
    return out


def expected_r1_at_allowance():
    return {"last_field_blank_at_allowance": {"blank": True, "at_allowance_blanks": 1, "call_was_at_allowance": True},
            "allowance_figure": True, "cut_field_blank": {"blank": True, "at_allowance_blanks": 1},
            "own_field_run_ask": True, "per_field_retry_guard": True, "no_after_parameter": True}


@contextlib.contextmanager
def neutralise_r1_at_allowance():
    """The rule relaxed in the code under test: a reply at the allowance keeps its last field."""
    with _allowance_relaxed():
        yield


# findings 7 and 8: the chapeau retry and the siblings ---------------------------------------------------------------

def _r1_sibling_card():
    def want(c):
        v = ns.brief_view(c)
        es = ns.earlier_slots(c["structure"])
        first = [x for a in v["articles"] if not a["agreed"] for x in a["slots"] if x in es]
        return bool(first) and len(next(a for a in v["articles"] if first[0] in a["slots"])["slots"]) >= 2
    return _find(CFG2, range(807000, 807900), want)


def observe_r1_siblings():
    cfg = small_cfg2()
    card = _r1_sibling_card()
    view = ns.brief_view(card)
    es = ns.earlier_slots(card["structure"])
    s = [x for a in view["articles"] if not a["agreed"] for x in a["slots"] if x in es][0]
    a = next(a for a in view["articles"] if s in a["slots"])
    reply, record, sent = _r1_forced_start(card, cfg, "r1-siblings")
    _track(sent)
    body = reply["articles"][a["id"]]["wordings"]
    sibling_revs = [body[x]["revision"] for x in a["slots"] if x != s]
    own_rev = body[s]["revision"]
    first = next(p for p in sent if "Write the version of this one wording" in p)
    retry = next(p for p in sent if _is_retry(p) and _form_of(p).startswith("EARLIER: ..."))
    block = lambda p, tail: p.split("where written, are:\n", 1)[1].split(tail, 1)[0]
    b1, b2 = block(first, "\n\nWrite the version"), block(retry, "\nThe version of this one wording")
    said = "with the lead-in sentence, with the other wordings or with their revisions and earlier versions"
    return {"first_lists_the_siblings": all(r in b1 for r in sibling_revs) and bool(sibling_revs),
            "retry_lists_the_siblings": all(r in b2 for r in sibling_revs),
            "never_lists_its_own_revision": own_rev not in b1 and own_rev not in b2,
            "both_tell_it_to_share_no_run": said in first and said in retry,
            "valid_after": ns.reply_problems(card, reply, cfg) == []}


def expected_r1_siblings():
    return {"first_lists_the_siblings": True, "retry_lists_the_siblings": True, "never_lists_its_own_revision": True,
            "both_tell_it_to_share_no_run": True, "valid_after": True}


@contextlib.contextmanager
def neutralise_r1_siblings():
    with patch.object(nss, "_sibling_versions", lambda view, reply, slot: "(none)"):
        yield


def observe_r1_chapeau():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    st = {}

    def edit(prompt, text):
        if "Write one lead-in sentence" in prompt and not st:
            st["x"] = 1
            return _blank_label(text, "LEAD-IN")
        return text
    reply, record, sent = _own_run(card, cfg, "r1-chapeau", edit)
    _track(sent)
    p = next((p for p in sent if _is_retry(p) and _form_of(p).startswith("LEAD-IN: ...")), "")
    return {"retried": bool(p),
            "says_share_no_run_with_the_wordings": "The lead-in sentence shares no run of five or more words with any "
                                                   "of these wordings." in p,
            "no_placeholder_left": not PLACEHOLDER.search(p)}


def expected_r1_chapeau():
    return {"retried": True, "says_share_no_run_with_the_wordings": True, "no_placeholder_left": True}


@contextlib.contextmanager
def neutralise_r1_chapeau():
    with patch.object(nss, "own_field", lambda small: False):
        yield


# the largest prompt and the v1 bytes -----------------------------------------------------------------------------------

def observe_r1_budget():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    bands = cfg["generation"]["word_bands"]
    setting = "s" * max(len(s) for s in CFG2["pools"]["subjects"])
    words = lambda n: " ".join(["abcdefghi"] * n)
    n_prop = max(int(k) for k in CFG2["distributions"]["proposals_per_article"])
    values = {"title": words(bands["title"][1]), "chapeau": words(bands["chapeau"][1]),
              "wording": words(bands["wording"][1]), "revision": words(bands["revision"][1]),
              "others": "\n".join(words(bands["wording"][1]) for _ in range(n_prop - 1)),
              "siblings": "\n".join(words(bands["revision"][1]) for _ in range(2 * (n_prop - 1))),
              "start": words(bands["wording"][1] - 1), "next_word": "abcdefghi"}
    sentence = small["own_field"]["reasons"]["words_above"].format(label="REVISION", count=99, low=10, high=45)
    kept = nss._fill(small["own_field"]["earlier_part"], {"earlier": words(bands["revision"][1])})
    prompts = {
        "earlier": nss.prompt_of("earlier", small, cfg, setting=setting, **values),
        "revision": nss.prompt_of("revision", small, cfg, setting=setting, **values),
        "retry_earlier": nss.prompt_of("retry", small, cfg, setting=setting, context=nss._fill(
            small["own_field"]["retry_context"]["earlier"], values), reason=sentence, form="EARLIER: ...",
            example=small["examples"]["earlier"], bands=nss._band_line(small, cfg, "revision")),
        "retry_revision": nss.prompt_of("retry", small, cfg, setting=setting, context=nss._fill(
            small["own_field"]["retry_context"]["revision"], dict(values, earlier_part=kept)), reason=sentence,
            form="REVISION: ...", example=small["examples"]["revision"], bands=nss._band_line(small, cfg, "revision")),
        "retry_chapeau": nss.prompt_of("retry", small, cfg, setting=setting, context=nss._fill(
            small["own_field"]["retry_context"]["chapeau"], {"title": values["title"], "wordings": values["others"]}),
            reason=sentence, form="LEAD-IN: ...", example="LEAD-IN: " + words(bands["chapeau"][1]),
            bands=nss._band_line(small, cfg, "chapeau"))}
    out = {}
    for name, p in prompts.items():
        allow = nss.allowance_of(["chapeau" if name == "retry_chapeau" else "earlier_text"], small, cfg)
        out[name] = {"no_placeholder_left": not PLACEHOLDER.search(p),
                     "within_3500": -(-len(p) // 3) + allow <= small["limits"]["context_limit_tokens"]}
        _COUNTS["r1_" + name] = -(-len(p) // 3)
    return out


def expected_r1_budget():
    one = {"no_placeholder_left": True, "within_3500": True}
    return {"earlier": one, "revision": one, "retry_earlier": one, "retry_revision": one, "retry_chapeau": one}


@contextlib.contextmanager
def neutralise_r1_budget():
    real = nss.load_small

    def bloated(cfg):
        small = real(cfg)
        small["own_field"]["templates"]["earlier"] = small["own_field"]["templates"]["earlier"].replace(
            "{siblings}", "{siblings}\n" * 30)
        return small
    with patch.object(nss, "load_small", bloated):
        yield


def observe_r1_v1_bytes():
    """The key absent: each new branch is what it was. The v1 file: a start miss is retried with the generic reason, the
    chapeau retry is the old prompt, a reply at the allowance still loses its last field whatever follows it, a slot
    written again leaves its revision to the old single retry. The v2 file without the key: the first revision prompt
    carries no start sentence and the earlier prompt no siblings."""
    cfg1 = _v1_small_cfg()
    small1 = nss.load_small(cfg1)
    card1 = _find(CFG1, range(807000, 807800), lambda c: any(not a["agreed"] for a in c["structure"]["articles"]))
    why = small1["retry_reasons"]
    out = {"declares_no_key": "retry_detail" not in small1}
    reply, record, sent = _own_run(card1, cfg1, "r1v1", _v1_bad_start())
    retries = [p for p in sent if _is_retry(p)]
    r_p = next((p for p in retries if _form_of(p).startswith("REVISION: ...")), "")
    out["start_miss_generic_reason"] = why["reply_form"] in r_p and why["revision_share"] not in r_p
    out["no_sentence_no_siblings_in_v1"] = not any(_R1_SENTENCE in p or "where written, are" in p for p in sent)
    # every prompt, reply and record of the v1 runs, the chapeau retry and the reply at the allowance among them, is
    # what the code of ba91ceef gave
    out["hashes_from_ba91ceef"] = _v1_matches(("bad_start", "chapeau", "slot", "at_allowance"))
    run = nss.Run(lambda prompt, seed=None, max_new_tokens=None: {
        "reply": "IN FAVOUR: one\nAGAINST: two", "new_tokens": max_new_tokens}, small1, cfg1, _Engine())
    got = run.ask("retry_statement", "x", ["in_favour"], retry=True)
    out["v1_at_allowance_blank"] = got == [("in_favour", "")] and run.failures["at_allowance"] == 1
    real = nss.load_small

    def popped(cfg):
        small = real(cfg)
        small.pop("retry_detail", None)
        return small
    cfg2, card2 = small_cfg2(), _v2_card()
    with patch.object(nss, "load_small", popped):
        reply, record, sent = _own_run(card2, cfg2, "r1v2")
        out["v2_key_removed_old_prompts"] = not any(_R1_SENTENCE in p or "where written, are" in p for p in sent)
    return out


def expected_r1_v1_bytes():
    return {"declares_no_key": True, "start_miss_generic_reason": True, "no_sentence_no_siblings_in_v1": True,
            "hashes_from_ba91ceef": {k: True for k in ("bad_start", "chapeau", "slot", "at_allowance")},
            "v1_at_allowance_blank": True, "v2_key_removed_old_prompts": True}


@contextlib.contextmanager
def neutralise_r1_v1_bytes():
    """A v1 retry prompt one space longer: the stored hashes must catch it."""
    with _v1_prompt_altered():
        yield


# round 2 findings 1 and 2: refreshes and rewritten fields are first writings -------------------------------------------

def observe_r2_first_writings():
    cfg = small_cfg2()
    small = nss.load_small(cfg)
    card = _v2_card()
    view = ns.brief_view(card)
    s = sorted(ns.earlier_slots(card["structure"]))[0]
    aid = s.split(".")[0]
    idx = int(s.split(".")[1]) - 1
    at_article = [a["id"] for a in view["articles"] if not a["agreed"]].index(aid)
    wc = small["retry_reasons"]["wording_changed"]
    st = {"n": 0, "r": 0, "e": 0}

    def edit(prompt, text):
        if "Write one lead-in sentence" in prompt:
            st["n"] += 1
            if st["n"] == at_article + 1:
                lines = text.split("\n")
                lines[[i for i, ln in enumerate(lines) if ln.startswith("WORDING:")][idx]] = "WORDING: short little wording"
                return "\n".join(lines)
        if _is_retry(prompt) and wc in prompt:
            if _form_of(prompt).startswith("REVISION: ...") and not st["r"]:
                st["r"] = 1
                return _R1_BAD_REV
            if _form_of(prompt).startswith("EARLIER: ...") and not st["e"]:
                st["e"] = 1
                return _R1_BAD_EARL
        return text
    reply, record, sent = _own_run(card, cfg, "r2-first", edit)
    log = record["call_log"]
    marked = [e for e in log if e.get("refresh") or e.get("first_writing")]
    flagged = [e for e in log if e["retry"]]
    out = {"marks_present": bool(marked) and any(e.get("refresh") for e in log)
           and any(e.get("first_writing") for e in log),
           "no_marked_call_is_a_retry": not any(e["retry"] for e in marked),
           "record_retries_are_the_flagged_calls": record["retries"] == len(flagged)
           and sum(record["retries_by_kind"].values()) == len(flagged),
           "refresh_calls_counted": record.get("refresh_calls") == sum(1 for e in log if e.get("refresh")) > 0}
    # a field shows at most one retry-flagged call: a slot's retry, its revision's, its earlier version's
    kinds = [e["kind"] for e in flagged if e["kind"] in ("retry_slot", "retry_revision", "retry_earlier")]
    out["at_most_one_retry_per_slot_field"] = all(kinds.count(k) <= 1 for k in set(kinds)) and kinds != []
    # what the read folder keeps (tools/neg_synth_gen.call_of) and what the measure counts
    import neg_synth_gen as ngen
    rows = [ngen.call_of(e, "item") for e in log]
    out["read_folder_keeps_marks_only_when_set"] = [("refresh" in r, "first_writing" in r) for r in rows] == [
        (bool(e.get("refresh")), bool(e.get("first_writing"))) for e in log] and all(
        set(r) == set(ngen.CALL_KEYS) | {"item_id"} for r, e in zip(rows, log) if not e.get("refresh")
        and not e.get("first_writing"))
    mixed = rows + [dict(rows[0], retry=True, refresh=True), dict(rows[0], kind="retry_revision", retry=True,
                                                                   first_writing=True)]
    out["measure_counts_flagged_only"] = sum(1 for r in mixed if ngen._is_retry(r)) == len(flagged)
    try:
        ngen.check_retry_limit([dict(rows[0], retry=True)] * 3, 1)
        out["retry_limit_guard"] = "accepted"
    except ValueError:
        out["retry_limit_guard"] = "refused"
    ngen.check_retry_limit(rows, len(ngen.expected_fields(card)))   # the real log holds the guard
    out["real_log_within_the_limit"] = True
    return out


def expected_r2_first_writings():
    return {"marks_present": True, "no_marked_call_is_a_retry": True, "record_retries_are_the_flagged_calls": True,
            "refresh_calls_counted": True, "at_most_one_retry_per_slot_field": True,
            "read_folder_keeps_marks_only_when_set": True, "measure_counts_flagged_only": True,
            "retry_limit_guard": "refused", "real_log_within_the_limit": True}


@contextlib.contextmanager
def neutralise_r2_first_writings():
    """The marked calls counted as retries again, as round 1 left them."""
    real = nss.Run.ask

    def asked(self, kind, prompt, expect, retry=False, refresh=False, first_writing=False):
        got = real(self, kind, prompt, expect, retry=retry, refresh=refresh, first_writing=first_writing)
        if refresh or first_writing:
            self.retries[kind] += 1
            self.log[-1]["retry"] = True
        return got
    with patch.object(nss.Run, "ask", asked):
        yield


def observe_r2_statement_context():
    """Round 2 finding 4: the v2 statement retry context names {asked} and {kept}; no placeholder reaches a model on any
    path: the shipped v2 file, the file without statement_retry, and the file without retry_detail."""
    real = nss.load_small
    out = {}
    card = _v2_card()
    slot0 = ns.brief_view(card)["statements"][0]["slot"]
    for name, drop in (("shipped", ()), ("no_statement_retry", ("statement_retry",)),
                       ("no_retry_detail", ("retry_detail",)),
                       ("neither", ("statement_retry", "retry_detail"))):
        def popped(cfg, drop=drop):
            small = real(cfg)
            for k in drop:
                small.pop(k, None)
            return small
        cfg = small_cfg2()
        with patch.object(nss, "load_small", popped):
            small = nss.load_small(cfg)
            reply, record, sent = _run_retry(card, cfg, small, "r2ctx", _blank(["firm_limit", "accepting"]), "good")
        retries = _stmt_retry_prompts(sent)
        out[name] = {"one_retry_prompt": len(retries) == 1,
                     "no_placeholder_left": not any(PLACEHOLDER.search(p) for p in sent),
                     "asked_lines_filled": bool(retries) and "{asked}" not in retries[0]
                     and "{kept}" not in retries[0] and "The versions already written" in retries[0]}
    return out


def expected_r2_statement_context():
    one = {"one_retry_prompt": True, "no_placeholder_left": True, "asked_lines_filled": True}
    return {"shipped": one, "no_statement_retry": one, "no_retry_detail": one, "neither": one}


@contextlib.contextmanager
def neutralise_r2_statement_context():
    """The context filled only on the failing-fields path: {asked} and {kept} stay in the prompt elsewhere."""
    real = nss._fill

    def partial(text, values):
        return real(text, {k: v for k, v in values.items() if k not in ("asked", "kept")})
    with patch.object(nss, "_fill", partial):
        yield


PROOFS = {"782": ("small_v2", "earlier_retry"), "783": ("statement_screen",), "784": ("siblings",),
          "785": ("red_line_once",), "786": ("labeller_conditional",), "787": ("v1_bytes", "v2_status"),
          "788": ("status_cells",), "789": ("statement_exit", "ceiling_mix", "ceiling_unread_exit"), "790": ("earlier_overlap", "earlier_first_token"),
          "791": ("red_line_mismatch",), "792": ("conditional_held", "conditional_other_stance"),
          "793": ("api_small_v2", "api_v2_cap", "api_v2_deprecated"),
          "805": ("statement_retry", "statement_example"),
          "806": ("own_reasons", "own_example", "own_example_dual", "own_refresh", "own_earlier", "own_order",
                  "own_budget", "own_v1_bytes"),
          "807": ("r1_examples", "r1_start_reason", "r1_start_sentence", "r1_rewritten", "r1_at_allowance",
                  "r1_siblings", "r1_chapeau", "r1_budget", "r1_v1_bytes", "r2_first_writings",
                  "r2_statement_context")}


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
    return "PASS", "%d proof(s), each neutralise, fail, restore, pass, no model: %s (D-1018 part 4)" % (
        len(done), ", ".join(done))


if __name__ == "__main__":
    if "--v1-reference" in sys.argv:
        import json
        print(json.dumps(_reference_from_commit(), indent=4, sort_keys=True))
        raise SystemExit(0)
    code = 0
    for n in PROOFS:
        status, detail = run_group(n)
        print(n, status, detail)
        code |= status != "PASS"
    raise SystemExit(code)
