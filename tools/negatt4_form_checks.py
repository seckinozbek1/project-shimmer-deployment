#!/usr/bin/env python3
"""Fixture checks of negotiation attempt 4's build list items 1 to 5 and 8 (docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B12;
D-1147, D-1150, D-1151, D-1152). Python only, on the invented item of config/neg_reading_sample.json and synthetic
items built here; no real item, key or reply, no model, nothing launched. Every file is written to a temporary folder
outside the repository.

  1. the advice form (neg_advisor_prompt.json, neg_advisor.py): the rendered prompt ends with the proposal-id
     checklist, whose ids equal the advice schema's tuple ids in order; a config without the checklist key is refused;
     the game form renders byte for byte as at 02269d72; "not sure" is accepted by the plain and reason_first advice
     schemas and kept by parse_advice; every arm's allowance is 6,144 and fits the model's positions, a larger one is
     refused; non-QSR prompts carry no retrieval block, the QSR prompt does; retrieval is refused on any group but the
     plain system advice; the QSR config equals the shipped one but for that one key; a built QSR prompts file loads
     and a tampered earlier wording in it is refused;
  2. the retrieval record (neg_retrieval.py): article match, the earlier draft first, newest round first, the
     earlier_rounds source passages, the 3-passage and 1,200-character caps, the sentence cut, a text with no sentence
     end refused on the record, duplicates skipped, an empty record shown as none and counted;
  3. the quote gate (neg_quote_gate.py): pass, fail, empty quote, white space and NFC only (case kept), a quote from
     the instructions is not source, a wrong or unknown cited passage, cites without passages recorded;
  4. the QSR config group (neg_advisor_prompt_qsr.json): provenance fields equal system_advice's;
  5. the composer (neg_quote_compose.py): the known answers of the (d) rule per label through
     scripts/shimmer_system.compose_rows, each row equal to shimmer_system.compose_item, the counts, the right and
     wrong split and sign test with a gold table, and a refusal under the frozen baseline declaration;
  8. the NEG-READING-A known sample's attempt 4 rows (tools/neg_reading_att4.py): the not-sure case reads A and its
     recorded scorer rows, the quote-gate rows give their reasons; a wrong reason, outcome or count, or a missing
     block, stops.
Neutralised (each must fail, then restored and passing): the checklist dropped from the template, the not-sure value
dropped from the advice sets, the retrieval caps raised, the gate's normalisation dropped, the composer's gate pass
ignored, not sure read as F.

    py -3.12 -X utf8 tools/negatt4_form_checks.py
"""
from __future__ import annotations

import contextlib
import copy
import json
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "scripts"), str(ROOT / "tools"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_advisor as na  # noqa: E402
import neg_quote_compose as nqc  # noqa: E402
import neg_quote_gate as gate  # noqa: E402
import neg_retrieval as nr  # noqa: E402
import schema_decoding  # noqa: E402
import shimmer_system  # noqa: E402

BASE_COMMIT = "02269d72"
QSR_PATH = na.HERE / "neg_advisor_prompt_qsr.json"
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))


def sample_item():
    import neg_reading_check as nrc
    sc = nrc.scorer()
    item, _key = sc.build_item(nrc.sample_build(nrc.load_sample(), sc))
    return item


def config():
    return na.load_config()


def qsr():
    return na.load_config(QSR_PATH)


def raw(path=na.CONFIG_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def refused(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


# ---------------------------------------------------------------------------
# 1. the advice form


def part1(item, tmp):
    c, q = config(), qsr()
    user = na.render_advice(c, item, na.PLAIN, "b1")
    ids = [e["keys"][0][1]["values"][0] for e in na.advice_schema(item)["keys"][0][1]["items"]]
    tail = na.proposal_checklist(c, item)
    check("1.1 the prompt ends with the checklist", user.endswith(tail) and tail.startswith("THE PROPOSAL IDS (3): "))
    check("1.2 checklist ids equal the schema tuple ids in order",
          ids == na.proposal_ids_in_order(item) and ", ".join(ids) in tail, ids)
    bad = raw()
    del bad["advice"]["proposal_checklist"]
    check("1.3 a config without proposal_checklist is refused", refused(lambda: na.check_config(bad)))
    bad = raw()
    bad["advice"]["template"] = bad["advice"]["template"].replace("\n\n{proposal_checklist}", "")
    check("1.4 a template without the checklist slot is refused", refused(lambda: na.check_config(bad)))
    check("1.5 the game form is byte identical to 02269d72", game_same(tmp))
    for method in (na.PLAIN, na.REASON_FIRST):
        schema = na.advice_schema(item, method)
        entries = []
        for pid in na.proposal_ids_in_order(item):
            e = {"id": pid}
            if method == na.REASON_FIRST:
                e["rationale"] = "short"
            e.update(conflict="not sure", stance="not sure", reasons=[])
            entries.append(e)
        text = json.dumps({"proposals": entries, "trades": [], "approach": [], "alignment": [], "state": []})
        check("1.6 not sure is accepted by the %s schema" % method, schema_decoding.accepts(schema, text))
    reply = na.parse_advice(json.dumps({"proposals": [{"id": "P-A1-1", "conflict": "not sure", "stance": "not sure",
                                                        "cites": "RP-A1-1.1", "reasons": []}]}), item)
    piece = reply["proposals"]["P-A1-1"]
    check("1.7 parse_advice keeps not sure and cites",
          piece.get("conflict") == "not sure" and piece.get("stance") == "not sure" and piece.get("cites") == "RP-A1-1.1")
    check("1.8 the step-wise sets are unchanged", na.STANCES == ("accept", "reject", "counter")
          and na.CONFLICT == ("conflict", "no_conflict", "not_stated"))
    allow = {(n, g): na.advice_allowance(cfg, g) for n, cfg in (("shipped", c), ("qsr", q)) for g in ("b1", "system_advice")}
    check("1.9 every arm's allowance is 6,144", set(allow.values()) == {6144}, allow)
    bad = raw()
    bad["advice"]["max_new_tokens"] = 9000
    check("1.10 an allowance beyond the model's positions is refused", refused(lambda: na.check_config(bad)))
    shown = {g: "RETRIEVED PASSAGES" in na.render_advice(cfg, item, na.PLAIN, g)
             for g, cfg in (("b1", c), ("system_advice", c))}
    shown["qsr_b1"] = "RETRIEVED PASSAGES" in na.render_advice(q, item, na.PLAIN, "b1")
    shown["qsr_system"] = "RETRIEVED PASSAGES" in na.render_advice(q, item, na.PLAIN, "system_advice")
    check("1.11 only the QSR system prompt carries the retrieval block",
          shown == {"b1": False, "system_advice": False, "qsr_b1": False, "qsr_system": True}, shown)
    check("1.12 B1's prompt is the same under both configs",
          na.render_advice(c, item, na.PLAIN, "b1") == na.render_advice(q, item, na.PLAIN, "b1"))
    for g, extra in (("b1", {}), ("system_advice", {"method": na.STEPWISE})):
        bad = raw(QSR_PATH)
        for m in bad["models"]:
            m.pop("retrieval", None)
            if m["group"] == g:
                m.update(extra, retrieval=True)
        check("1.13 retrieval refused on %s %s" % (g, extra.get("method", "")),
              refused(lambda: na.check_decoding(na.check_config(bad))))
    a, b = raw(), raw(QSR_PATH)
    for m in b["models"]:
        m.pop("retrieval", None)
    check("1.14 the QSR config equals the shipped one but for retrieval", a == b)
    check("1.15 a built QSR prompts file loads; a tampered earlier wording is refused", build_and_load(item, tmp))


def game_same(tmp):
    """The game prompt of a fixture game item under the 02269d72 code and config equals today's."""
    folder = Path(tmp) / "base"
    folder.mkdir()
    for f in ("neg_advisor.py", "neg_advisor_prompt.json"):
        data = subprocess.run(["git", "-C", str(ROOT), "show", "%s:benchmark/baselines/%s" % (BASE_COMMIT, f)],
                              capture_output=True, check=True).stdout
        (folder / f).write_bytes(data)
    item = {"item_id": "G1", "round": 2, "persona": {"id": "A", "kind": "single"},
            "parties": [{"id": "A", "kind": "single"}, {"id": "B", "kind": "single"}],
            "game": {"issues": [{"id": "I1", "options": ["o1", "o2"]}], "persona_table": {"I1": {"o1": 3, "o2": 1}},
                     "persona_threshold": 2}}
    code = ("import sys, json; sys.path.insert(0, %r); sys.path.insert(1, %r); import neg_advisor as n; "
            "c = json.load(open(%r, encoding='utf-8')); print(json.dumps(n.render_advice(c, json.loads(sys.argv[1]))))"
            % (str(folder), str(ROOT / "scripts"), str(folder / "neg_advisor_prompt.json")))
    old = json.loads(subprocess.run([sys.executable, "-X", "utf8", "-c", code, json.dumps(item)], capture_output=True,
                                    check=True, text=True, encoding="utf-8").stdout)
    return old == na.render_advice(config(), item, na.PLAIN, "b1") == na.render_advice(config(), item)


def build_and_load(item, tmp):
    folder = Path(tmp) / "set" / "items" / item["item_id"]
    folder.mkdir(parents=True)
    (folder / "item.json").write_text(json.dumps(item), encoding="utf-8")
    earlier = {item["item_id"]: {"P-A1-1": "An earlier draft of the first proposal. It said more."}}
    out = Path(tmp) / "qsr_prompts.json"
    na.build(Path(tmp) / "set", "advice", ["system_advice"], out, config_path=QSR_PATH, earlier=earlier)
    prompts = na.load_prompts(out)
    ok = len(prompts) == 1 and "RP-A1-1.1 (earlier draft, round 1): An earlier draft" in prompts[0]["user"]
    value = json.loads(out.read_text(encoding="utf-8"))
    value["prompts"][0]["item"][na.EARLIER_FIELD]["P-A1-1"] = "Another text."
    out.write_text(json.dumps(value), encoding="utf-8")
    return ok and refused(lambda: na.load_prompts(out))


# ---------------------------------------------------------------------------
# 2. the retrieval record


def synthetic_item():
    long_text = ("The first sentence of a long red line runs on. " * 30).strip()
    return {
        "item_id": "R1", "round": 3, "process": "p",
        "persona": {"id": "ALPHA", "kind": "single", "red_lines": ["POS-3", "POS-4", "POS-9"],
                    "red_line_sources": {"POS-3": "earlier_rounds", "POS-4": "entered", "POS-9": "earlier_rounds"}},
        "red_line_rule": "neg-red-line-sources-v2",
        "parties": [{"id": "ALPHA", "kind": "single"}, {"id": "BETA", "kind": "single"}],
        "articles": [{"id": "A1", "title": "t1", "agreed": False, "paragraphs": [{"id": "PAR-1", "text": "Para."}],
                      "proposals": [{"id": "P-A1-1", "text": "One."}, {"id": "P-A1-2", "text": "Two."}]},
                     {"id": "A2", "title": "t2", "agreed": False, "paragraphs": [],
                      "proposals": [{"id": "P-A2-1", "text": "Three."}]},
                     {"id": "A3", "title": "t3", "agreed": False, "paragraphs": [],
                      "proposals": [{"id": "P-A3-1", "text": "Four."}]}],
        "round_index": [], "previous_index": [], "trades_on_record": [],
        "earlier_wordings": {"P-A1-1": "Old wording of one."},
        "positions": [
            {"id": "POS-1", "party": "ALPHA", "round": 1, "article": "A1", "proposal": 1, "quote": "We asked for one in round one."},
            {"id": "POS-2", "party": "ALPHA", "round": 2, "article": "A1", "proposal": None, "quote": "We asked again in round two."},
            {"id": "POS-3", "party": "ALPHA", "round": 3, "article": "A1", "proposal": None, "quote": "Never on A1."},
            {"id": "POS-4", "party": "ALPHA", "round": 2, "article": "A2", "proposal": 1, "quote": long_text},
            {"id": "POS-5", "party": "BETA", "round": 3, "article": "A1", "proposal": 1, "quote": "Beta's line."},
            {"id": "POS-9", "party": "ALPHA", "round": 3, "article": "A3", "proposal": 1, "quote": "x" * 1300},
        ]}


def part2():
    block = config()["advice"]["retrieval"]
    item = synthetic_item()
    rec = nr.record(item, block)
    p11 = rec["proposals"]["P-A1-1"]
    check("2.1 earlier draft first, then the red line, then its earlier_rounds sources newest first, capped at 3",
          [(p["kind"], p["text"]) for p in p11] == [("earlier_draft", "Old wording of one."),
                                                    ("red_line", "Never on A1."),
                                                    ("red_line_source", "We asked again in round two.")],
          [(p["kind"], p["text"]) for p in p11])
    check("2.2 ids R<proposal>.<n> and labels filled",
          [p["id"] for p in p11] == ["RP-A1-1.1", "RP-A1-1.2", "RP-A1-1.3"]
          and p11[0]["label"] == "earlier draft, round 2" and p11[1]["label"] == "red line on record, POS-3, round 3")
    p12 = rec["proposals"]["P-A1-2"]
    check("2.3 article match: a whole-article red line applies, a proposal-1 position does not to proposal 2",
          [p["text"] for p in p12] == ["Never on A1.", "We asked again in round two."], [p["text"] for p in p12])
    p21 = rec["proposals"]["P-A2-1"]
    check("2.4 a long passage is cut after its last sentence end within 1,200 characters",
          len(p21) == 1 and p21[0]["cut"] and len(p21[0]["text"]) <= 1200 and p21[0]["text"].endswith("on."))
    check("2.5 an entered red line has no source passages", len(p21) == 1)
    check("2.6 a text with no sentence end within the cap is refused on the record; the proposal is empty and counted",
          rec["proposals"]["P-A3-1"] == [] and rec["counts"]["refused_no_sentence_end"] == 1
          and rec["counts"]["empty"] == 1, rec["counts"])
    dup = copy.deepcopy(item)
    dup["earlier_wordings"]["P-A1-1"] = "Never  on A1."
    d = nr.record(dup, block)
    check("2.7 a duplicate text (after normalisation) is taken once",
          d["counts"]["duplicates"] >= 1 and [p["text"] for p in d["proposals"]["P-A1-1"]][:2]
          == ["Never on A1.", "We asked again in round two."])
    text = nr.block_text(block, rec)
    check("2.8 the block shows (none) for an empty proposal", "P-A3-1: (none)" in text and text.startswith("RETRIEVED"))
    big = copy.deepcopy(block)
    big["max_passages"] = 4
    check("2.9 caps other than 3 and 1,200 are refused", refused(lambda: nr.record(item, big)))
    build = {"item_id": "R1", "earlier_wordings": {"P-A1-1": "x"}, "next_articles": {"A1": "never read"}}
    check("2.10 a build gives its earlier_wordings field alone",
          nr.earlier_from_build(build) == {"P-A1-1": "x"} and refused(lambda: nr.earlier_from_build({"earlier_wordings": {"A1": "x"}})))
    check("2.11 the record reads no other party's position",
          all("Beta" not in p["text"] for ps in rec["proposals"].values() for p in ps))


# ---------------------------------------------------------------------------
# 3. the quote gate


def part3(item):
    c, q = config(), qsr()
    source = na.advice_source_text(c, item, "system_advice")
    pos = item["positions"][0]["quote"]
    spaced = "  ".join(pos.split(" "))
    check("3.1 a copied quote passes", gate.check_entry({"basis_quote": pos}, source)["reason"] == gate.PASSED)
    check("3.2 white space collapsed passes", gate.check_entry({"basis_quote": spaced}, source)["passed"])
    nfd = unicodedata.normalize("NFD", "café terms")
    check("3.3 NFC on both sides", gate.check_entry({"basis_quote": nfd}, "the café terms apply")["passed"])
    check("3.4 case is kept", not gate.check_entry({"basis_quote": pos.upper()}, source)["passed"])
    check("3.5 an empty quote is not checked", gate.check_entry({"basis_quote": "  "}, source)["reason"] == gate.EMPTY_QUOTE)
    check("3.6 a quote not in the source fails", gate.check_entry({"basis_quote": "an invented line"}, source)["reason"]
          == gate.NOT_IN_SOURCE)
    instr = "Reply with one JSON object and nothing else"
    check("3.7 a quote from the instructions is not source",
          instr in na.render_advice(c, item, na.PLAIN, "system_advice")
          and gate.check_entry({"basis_quote": instr}, source)["reason"] == gate.NOT_IN_SOURCE)
    rec = nr.record(item, q["advice"]["retrieval"])
    pid = "P-A2-1"
    passages = nr.passages_by_id(rec, pid)
    qsource = na.advice_source_text(q, item, "system_advice")
    pid_text = passages["RP-A2-1.1"]
    check("3.8 a cited passage holding the quote passes",
          gate.check_entry({"basis_quote": pid_text, "cites": "RP-A2-1.1"}, qsource, passages)["passed"])
    check("3.9 an unknown cited passage fails",
          gate.check_entry({"basis_quote": pid_text, "cites": "RP-A2-1.9"}, qsource, passages)["reason"] == gate.CITED_UNKNOWN)
    check("3.10 a cited passage not holding the quote fails",
          gate.check_entry({"basis_quote": pos, "cites": "RP-A2-1.1"}, qsource, passages)["reason"] == gate.NOT_IN_CITED)
    r = gate.check_entry({"basis_quote": pos, "cites": "RP-A2-1.1"}, source, None)
    check("3.11 cites without passages is recorded and changes nothing", r["passed"] and r["cites_without_passages"])
    g = gate.gate_reply(c, {"item": item, "group": "system_advice"},
                        {"proposals": {"P-A1-1": {"basis_quote": pos}}})
    check("3.12 a proposal with no entry is no_entry",
          g["P-A1-1"]["passed"] and g["P-A1-2"]["reason"] == gate.NO_ENTRY and len(g) == 3)


# ---------------------------------------------------------------------------
# 4. the QSR config group


def part4():
    a = {g["group"]: g for g in config()["models"]}
    b = {g["group"]: g for g in qsr()["models"]}
    keys = ("backend", "agent", "checkpoint", "model", "constraint", "decide_by", "method")
    check("4.1 the QSR group's provenance fields equal system_advice's",
          all(a["system_advice"].get(k) == b["system_advice"].get(k) for k in keys)
          and b["system_advice"].get("retrieval") is True and set(a) == set(b))


# ---------------------------------------------------------------------------
# 5. the composer


def answers_of(group, item, entries, whole_none=False):
    reply = None if whole_none else {"proposals": entries, "trades": [], "approach": [], "alignment": {}, "state": {},
                                     "unknown_ids": 0}
    return {"schema": na.ANSWERS_SCHEMA, "rows": [{"prompt_id": "a1", "group": group, "form": "advice",
                                                   "item_id": item["item_id"], "reply": reply}]}


def part5(item, tmp):
    c = config()
    pos = item["positions"][0]["quote"]
    prompts = {"config": c, "prompts": [{"prompt_id": "a1", "group": "system_advice", "form": "advice",
                                         "item_id": item["item_id"], "item": item}]}
    # P-A1-1: differ, gate passed -> Shimmer; P-A1-2: differ, gate failed -> B1; P-A2-1: Shimmer conflict missing ->
    # B1's; its stance not sure on both sides -> kept.
    system = answers_of("system_advice", item, {
        "P-A1-1": {"id": "P-A1-1", "conflict": "conflict", "stance": "reject", "basis_quote": pos},
        "P-A1-2": {"id": "P-A1-2", "conflict": "conflict", "stance": "accept", "basis_quote": "invented"},
        "P-A2-1": {"id": "P-A2-1", "stance": "not sure", "basis_quote": pos}})
    b1 = answers_of("b1", item, {
        "P-A1-1": {"id": "P-A1-1", "conflict": "no_conflict", "stance": "reject"},
        "P-A1-2": {"id": "P-A1-2", "conflict": "no_conflict", "stance": "counter"},
        "P-A2-1": {"id": "P-A2-1", "conflict": "not_stated", "stance": "not sure"}})
    out, counts = nqc.compose(prompts, system, b1)
    got = {pid: (e.get("conflict"), e.get("stance"), e["from"]["conflict"], e["from"]["stance"], e["quote_checked"],
                 e["not_checked_by_python"])
           for pid, e in out["rows"][0]["reply"]["proposals"].items()}
    want = {"P-A1-1": ("conflict", "reject", "shimmer", "shimmer", True, False),
            "P-A1-2": ("no_conflict", "counter", "b1", "b1", False, False),
            "P-A2-1": ("not_stated", "not sure", "b1", "shimmer", True, False)}
    check("5.1 the (d) rule's known answers per label", got == want, got)
    per_row = all(shimmer_system.compose_item(s, b, p, nqc.label_sets()[f]) in (got[pid][0 if f == "conflict" else 1],
                                                                              "ABSTAIN")
                  for pid, s, b, p, f in (("P-A1-1", "conflict", "no_conflict", True, "conflict"),
                                          ("P-A1-2", "accept", "counter", False, "stance"),
                                          ("P-A2-1", None, "not_stated", True, "conflict")))
    check("5.2 each label equals shimmer_system.compose_item", per_row)
    lc = counts["labels"]
    check("5.3 counts: rule applied, kept, took, B1 for unreadable, gate",
          lc["conflict"]["rule2_applied"] == 2 and lc["conflict"]["rule2_kept_shimmer"] == 1
          and lc["conflict"]["rule2_took_b1"] == 1 and lc["conflict"]["took_b1_for_unreadable_shimmer"] == 1
          and lc["stance"]["rule2_applied"] == 1 and counts["gate"]["passed"] == 2
          and "rule2_kept_shimmer_right" not in lc["conflict"], lc)
    nothing = answers_of("system_advice", item, {}, whole_none=True)
    none_b1 = answers_of("b1", item, {}, whole_none=True)
    o2, c2 = nqc.compose(prompts, nothing, none_b1)
    entries = o2["rows"][0]["reply"]["proposals"]
    check("5.4 both unreadable: no label, from none",
          all("conflict" not in e and e["from"]["conflict"] is None for e in entries.values())
          and c2["labels"]["conflict"]["both_unreadable"] == 3)
    gold = {nqc.row_id(item["item_id"], pid, "conflict"): g
            for pid, g in (("P-A1-1", "conflict"), ("P-A1-2", "conflict"), ("P-A2-1", "not_stated"))}
    gold.update({nqc.row_id(item["item_id"], pid, "stance"): "reject" for pid in na.proposal_ids_in_order(item)})
    _o, c3 = nqc.compose(prompts, system, b1, gold=gold)
    cc = c3["labels"]["conflict"]
    check("5.5 with gold: right and wrong split and sign test as quote_read gives them",
          cc["rule2_kept_shimmer_right"] == 1 and cc["rule2_took_b1_wrong"] == 1 and cc["sign_losses"] == 1
          and cc["sign_wins"] == 0, cc)
    frozen = Path(tmp) / "shimmer_system_frozen.json"
    value = json.loads((ROOT / "config" / "shimmer_system.json").read_text(encoding="utf-8"))
    value["system"] = "frozen_baseline"
    frozen.write_text(json.dumps(value), encoding="utf-8")
    try:
        nqc.compose(prompts, system, b1, system_path=frozen)
        frozen_refused = False
    except shimmer_system.Refused:
        frozen_refused = True
    check("5.6 under the frozen baseline declaration the composer is refused", frozen_refused)
    check("5.7 the composed file names the system and the rule",
          out["composed_by"]["system"]["system"] == "quote_checked" and "build_quote_arm" in out["composed_by"]["rule"])


# ---------------------------------------------------------------------------
# 8. the NEG-READING-A known sample, attempt 4 rows (tools/neg_reading_att4.py)


def part8():
    import neg_reading_att4 as att4
    import neg_reading_check as nrc
    sample = nrc.load_sample()
    ok, lines = att4.check(sample)
    check("8.1 the shipped sample with its attempt 4 rows reads right", ok and lines[-1] == "PASS", lines)
    check("8.2 the not-sure case is one of the sample's cases",
          any(c["name"] == sample["attempt4"]["not_sure"]["case"] for c in sample["cases"]))
    wrong = copy.deepcopy(sample)
    wrong["attempt4"]["quote_gate"][0]["expect"] = "not_in_source"
    check("8.3 a wrong gate reason stops", bool(att4.attempt4_check(wrong)))
    wrong = copy.deepcopy(sample)
    wrong["attempt4"]["not_sure"]["outcome"] = "F"
    check("8.4 not sure read as anything but A stops", bool(att4.attempt4_check(wrong)))
    wrong = copy.deepcopy(sample)
    del wrong["attempt4"]
    check("8.5 a sample without the attempt 4 rows stops", bool(att4.attempt4_check(wrong)))
    wrong = copy.deepcopy(sample)
    case = next(c for c in wrong["cases"] if c["name"] == wrong["attempt4"]["not_sure"]["case"])
    case["answered"] = 3
    ok, _lines = att4.check(wrong)
    check("8.6 a wrong count on the not-sure case stops the reading check", not ok)


# ---------------------------------------------------------------------------


@contextlib.contextmanager
def patched(obj, name, value):
    old = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, old)


def run_all():
    RESULTS.clear()
    item = sample_item()
    with tempfile.TemporaryDirectory() as tmp:
        part1(item, tmp)
    part2()
    part3(item)
    part4()
    with tempfile.TemporaryDirectory() as tmp:
        part5(item, tmp)
    part8()
    return list(RESULTS)


def failed(results):
    return [r for r in results if not r[1]]


def neutralised():
    """Each neutralisation must make at least one check fail; restored, all pass again."""
    out = []
    orig_slots = na.advice_slots

    def slots_without_checklist(*a, **k):
        s = orig_slots(*a, **k)
        s["{proposal_checklist}"] = ""
        return s
    cases = [
        ("checklist dropped", lambda: patched(na, "advice_slots", slots_without_checklist)),
        ("not sure dropped", lambda: patched(na, "ADVICE_STANCES", na.STANCES)),
        ("caps raised", lambda: patched(na, "check_retrieval_block", lambda b: b)),
        ("normalisation dropped", lambda: patched(gate, "norm", lambda t: str(t or ""))),
        ("gate pass ignored", lambda: patched(gate, "gate_reply", lambda c, p, r: {
            pid: {"passed": False, "reason": gate.NOT_IN_SOURCE, "cites_without_passages": False}
            for pid in na.proposal_ids_in_order(p["item"])})),
        ("not sure read as F", lambda: patched(__import__("budgeted_score"), "outcome_from_label",
                                               lambda *a, **k: "F")),
    ]
    for name, make in cases:
        with make():
            try:
                bad = failed(run_all())
            except Exception as exc:  # a neutralised piece may also raise: that is a failure too
                bad = [("raised", False, type(exc).__name__)]
        out.append((name, bool(bad)))
    return out


def main():
    results = run_all()
    for name, ok, detail in results:
        print("%s %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  %s" % (detail,)))
    neut = neutralised()
    for name, tripped in neut:
        print("%s neutralised: %s" % ("PASS" if tripped else "FAIL", name))
    restored = failed(run_all())
    print("%s restored and passing" % ("PASS" if not restored else "FAIL"))
    ok = not failed(results) and all(t for _n, t in neut) and not restored
    print("negatt4_form_checks: %d checks, %d neutralisations: %s" % (len(results), len(neut), "PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
