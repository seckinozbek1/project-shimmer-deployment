#!/usr/bin/env python3
"""Fixture checks of the negotiation advisor's position checks (D-1245, 'new Shimmer'; benchmark/baselines/
neg_position_checks.py). Python only, on one synthetic item built here; no real item, key or reply, no model, nothing
launched. Every file is written to a temporary folder outside the repository.

Group 838 (fixes 2 to 5 after the model): each rule fires on the reply built to trip it and stays silent on the
consistent reply: the JSON repair (a cut-off tail, fences, a trailing comma; a reply with no object is left unrepaired;
one retry through ask_again), the unsupported drop and its one retry, the conflict-with-accept flag, the ownership
rule (a misplaced position id removed, a quote refilled from the record, on_record without an own position set to
inferred, a draft-text quote and a quote of another proposal's position removed, a label with no own position set to
not_stated, the advised party out of its own alignment lists), the red line (an accept withdrawn, a trade giving it
removed); and answers_from_texts applies them only with the switch on.
Group 839 (fix 1 and the switch): with the switch absent or "off" the advice prompt is the shipped rendering byte for
byte; "on" opens the instructions with the position block (own positions latest first with the red line marked, the
other parties', none, the whole article marked, the declared rule); a prompts file built with it on loads; an unknown
value, the key on another group, the key with the stepwise method and missing block texts are refused at load.
Neutralised (each must fail, then restored and passing): the red-line set emptied, every position taken as the advised
party's own, the repair off, the unsupported drop off, the block left empty.
Group coherent (gate check 845; G-1341, G-1345, G-1347, plan of 3 December 2026 section 1): the coherent variant
(neg_advisor_prompt_att3base_coherent.json; on this branch its base is on_config(), the shipped config with the switch
on, as for 838 and 839) is that base plus exactly the differences its coherent_differences list names (the block texts
of neg_position_block_links.json, method reason_first, strategy_line on, the new reason_first text and its 6,144
allowance, the note and the list), each differing, and is the shipped config once they and the switch are taken back;
advice.instructions and the B1 prompt are unchanged; the system advice prompt is the links block, the shipped
instructions, the new text, then the proposal checklist, last; the schema puts rationale after id and a required
strategy string last (a game item keeps the game schema), schema_decoding accepts a full reply and refuses one without
it, and with the switch off or absent the schema is the lead tip b56ab244's byte for byte; the reader and the answers rows keep the
strategy and the rationale (a mocked run, its retries decoding under the same schema; the strategy is the kept reply's,
else the first reply's); unknown values, the key on another group and "on" without reason_first are refused.
Neutralised: the schema key removed, the parse line removed, the strategy kept with the switch off, the block file
swapped, the refusal off, the fallback off, a strategy on the game schema, an undeclared difference.

    py -3.12 -X utf8 tools/neg_position_checks_checks.py [838|839|coherent]
"""
from __future__ import annotations

import contextlib
import copy
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "scripts"), str(ROOT / "tools"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_advisor as na  # noqa: E402
import neg_position_checks as npc  # noqa: E402

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))


@contextlib.contextmanager
def patched(module, name, value):
    old = getattr(module, name)
    setattr(module, name, value)
    try:
        yield
    finally:
        setattr(module, name, old)


def fixture_item():
    """One invented item: the advised party ALPHA (red line POS-1), two other parties, two articles."""
    return {
        "schema": na.ITEM_SCHEMA, "item_id": "fix-1", "process": "an invented process", "round": 3,
        "persona": {"id": "ALPHA", "kind": "single", "red_lines": ["POS-1"]},
        "parties": [{"id": "ALPHA", "kind": "single"}, {"id": "BETA", "kind": "single"},
                    {"id": "GAMMA", "kind": "single"}],
        "articles": [
            {"id": "A1", "title": "Review windows", "paragraphs": [{"id": "PAR-1", "text": "Reviews follow the cycle."}],
             "proposals": [{"id": "P-A1-1", "text": "The review window is shortened to thirty days for every site."},
                           {"id": "P-A1-2", "text": "The reporting cycle is extended to four years for all members."}]},
            {"id": "A2", "title": "Entry into force", "paragraphs": [{"id": "PAR-2", "text": "Entry follows signature."}],
             "proposals": [{"id": "P-A2-1", "text": "The text enters into force after six signatures are deposited."}]}],
        "positions": [
            {"id": "POS-1", "party": "ALPHA", "round": 2, "article": "A1", "proposal": 1,
             "quote": "Alpha will never accept a shorter review window for these sites."},
            {"id": "POS-2", "party": "ALPHA", "round": 1, "article": "A1", "proposal": 1,
             "quote": "Alpha first asked for the review window to stay as it is now."},
            {"id": "POS-3", "party": "BETA", "round": 2, "article": "A1", "proposal": 2,
             "quote": "Beta objects strongly to the extended reporting cycle in this draft."},
            {"id": "POS-4", "party": "GAMMA", "round": 1, "article": "A2", "proposal": None,
             "quote": "Gamma wants entry into force to wait for wider support first."},
            {"id": "POS-5", "party": "ALPHA", "round": 3, "article": "A2", "proposal": None,
             "quote": "Alpha supports the whole of article two as drafted now."}],
        "round_index": [{"id": "A1", "title": "Review windows"}, {"id": "A2", "title": "Entry into force"}],
        "previous_index": [], "trades_on_record": []}


def clean_reply():
    """A reply every rule leaves as it is."""
    return {"proposals": [
        {"id": "P-A1-1", "conflict": "conflict", "stance": "reject", "basis": "on_record",
         "basis_quote": "Alpha will never accept a shorter review window for these sites.", "reasons": ["POS-1", "PAR-1"]},
        {"id": "P-A1-2", "conflict": "not_stated", "stance": "counter", "basis": "inferred",
         "basis_quote": "Beta objects strongly to the extended reporting cycle in this draft.",
         "wording": "A three-year cycle.", "reasons": ["POS-3"]},
        {"id": "P-A2-1", "conflict": "no_conflict", "stance": "accept", "basis": "on_record",
         "basis_quote": "Alpha supports the whole of article two as drafted now.", "reasons": ["POS-5", "POS-4"]}],
        "trades": [{"give": "P-A1-2", "get": "P-A2-1"}], "approach": ["BETA"],
        "alignment": [{"article": "A1", "aligned": [], "opposed": ["BETA"]},
                      {"article": "A2", "aligned": [], "opposed": ["GAMMA"]}],
        "state": [{"article": "A1", "state": "bracketed"}]}


def on_config():
    """The shipped prompts config with the switch on and the declared block texts (neg_position_block.json)."""
    return npc.with_switch(na.load_config())


class FakeBackend:
    """A mocked generate for the runner: by the item's process line it writes an unreadable reply (A) that its JSON
    retry mends, or a reply whose P-A1-2 entry its audit calls unsupported, retried as reject (B, then supported) or
    as counter (C, still unsupported). The auditor calls P-A1-2 unsupported unless its stance is reject."""

    def __init__(self, reader, context):
        self.reader, self.context = reader, context

    def prepare(self):
        return {"model_id": "fake/" + self.reader["agent"], "digest": "0" * 64}

    def max_context(self):
        return 32768

    def count_prompt(self, _system, user):
        return len(user.split())

    def generate(self, _system, user, _n):
        notes = npc.block_texts()
        retried_json = notes["retry_json"] in user
        retried = "NOT SUPPORTED BY WHAT IT CITES" in user
        r = clean_reply()
        if "PROCESS-A" in user or "PROCESS-D" in user:
            # D's JSON retry writes P-A1-2 as counter, which its own re-audit calls unsupported (Review B fix 1)
            if "PROCESS-A" in user:
                r["proposals"][1]["stance"] = "reject"
            return {"text": text_of(r) if retried_json else "no object here at all"}
        if retried:
            r["proposals"][1]["stance"] = "reject" if "PROCESS-B" in user else "counter"
        return {"text": text_of(r)}

    def generate_constrained(self, _system, user, n, schema, source):
        return dict(self.generate(_system, user, n), constraint={"name": "fixture", "source": source})

    def choose(self, _system, user, answers):
        wanted = "unsupported" if ("P-A1-2" in user and "stance reject" not in user) else "supported"
        rows = [{"label": a["label"], "surface": a["surface"], "token_id": k,
                 "probability": 0.9 if a["label"] == wanted else 0.1 / (len(answers) - 1)} for k, a in enumerate(answers)]
        return {"decision": {"schema": "choice-decision-v1", "answers": rows, "declared_mass": 1.0}}


def fake_reader(group, allowance):
    return {"backend": group["backend"], "agent": group["agent"], "model_id": "fake/" + group["agent"],
            "decoding": {"status": "fixture", "source": "fixture", "sha256": "0" * 64, "kwargs": {}},
            "max_new_tokens": allowance}


def run_with_retries():
    """(per-answer retries on the measurement rows, answers rows by item, record counts) of one mocked pass of
    three items with the switch on."""
    import reply_records
    cfg = on_config()
    group = [g for g in cfg["models"] if g["group"] == "system_advice"][0]
    prompts = []
    for n, tag in enumerate("ABCD", 1):
        item = dict(fixture_item(), item_id="fix-%s" % tag, process="PROCESS-%s" % tag)
        user = na.render_advice(cfg, item, None, "system_advice")
        prompts.append(dict({k: group[k] for k in ("group", "backend", "agent", "checkpoint", "constraint")},
                            prompt_id="a%04d" % n, form="advice", item_id=item["item_id"], item=item, user=user,
                            user_sha256=na._sha(user), system=None,
                            max_new_tokens=na.advice_allowance(cfg, "system_advice")))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "prompts.json"
        path.write_text(json.dumps(na._file(cfg, prompts, {"audit": True})), encoding="utf-8")
        result = na.run(path, Path(tmp) / "pass", backend_factory=FakeBackend, reader_for=fake_reader, run_id="fx")
        rows = {r["prompt_id"]: r.get("retries") for r in result["rows"] if r.get("form") == "advice"}
        rows["extra_calls"] = [r.get("extra_calls") for r in result["rows"] if r.get("form") == "advice"]
        ans = {r["item_id"]: r for r in na.answers(path, Path(tmp) / "pass")["rows"]}
        records = (len(reply_records.records(Path(tmp) / "pass" / "audit" / "model_replies")),
                   len(reply_records.records(Path(tmp) / "pass" / npc.RETRY_DIR / "audit" / "model_replies")),
                   sum(1 for r in result["rows"] if r.get("form") == npc.RETRY_FORM))
    return rows, ans, records


def text_of(reply):
    return json.dumps(reply, ensure_ascii=False)


def run(reply_or_text, audit=None, ask_again=None):
    item = fixture_item()
    text = reply_or_text if isinstance(reply_or_text, str) else text_of(reply_or_text)
    return npc.apply(text, item, audit=audit, ask_again=ask_again)


def entry(reply, pid):
    return reply["proposals"].get(pid)


def nonzero(report):
    return {k: v for k, v in report["counts"].items() if v}


def group_838():
    item = fixture_item()
    base = na.parse_advice(text_of(clean_reply()), item)
    out, rep = run(clean_reply(), audit={"P-A1-1": "supported", "P-A1-2": "cannot_tell", "P-A2-1": "supported"})
    check("838 a consistent reply is left as it is, every count 0", out == base and not nonzero(rep)
          and not rep["flags"] and rep["changed"] is False, nonzero(rep))

    # 5: JSON
    whole = text_of(clean_reply())
    cut = whole[:whole.index('{"id": "P-A2-1"')] + '{"id": "P-A2-1", "conflict": "no_con'
    out, rep = run("```json\n" + cut)
    check("838 json: a cut-off reply in fences is repaired at its last complete entry",
          out is not None and sorted(out["proposals"]) == ["P-A1-1", "P-A1-2"] and rep["counts"]["json_repaired"] == 1
          and rep["changed"], nonzero(rep))
    out, rep = run(whole.replace('"BETA"]}', '"BETA"],}', 1))
    check("838 json: a trailing comma is repaired", out is not None and rep["counts"]["json_repaired"] == 1, nonzero(rep))
    out, rep = run("no object here at all")
    check("838 json: a reply holding no object stays unanswered and is counted", out is None
          and rep["counts"]["json_unrepaired"] == 1 and rep["counts"]["json_repaired"] == 0, nonzero(rep))
    asked = []
    out, rep = run("no object here at all", ask_again=lambda kind, d: asked.append(kind) or whole)
    check("838 json: one retry through ask_again, then the retried reply's own audit asked",
          asked == ["json", npc.RETRY_JSON_AUDIT] and out is not None
          and rep["counts"]["json_retried"] == 1 and rep["counts"]["json_unrepaired"] == 0, nonzero(rep))
    out, rep = run(whole, ask_again=lambda kind, d: asked.append("never") or whole)
    check("838 json: a reply that parses is never repaired or retried", "never" not in asked
          and rep["counts"]["json_repaired"] == rep["counts"]["json_retried"] == 0, nonzero(rep))

    # 4: the internal check's unsupported, conflict with accept
    out, rep = run(clean_reply(), audit={"P-A1-2": "unsupported"})
    check("838 unsupported: the entry is dropped and counted", entry(out, "P-A1-2") is None
          and rep["counts"]["claims_dropped_unsupported"] == 1 and entry(out, "P-A1-1") is not None, nonzero(rep))
    retry = dict(clean_reply()["proposals"][1], stance="reject")
    out, rep = run(clean_reply(), audit={"P-A1-2": "unsupported"}, ask_again=lambda kind, d: retry if d == "P-A1-2" else None)
    check("838 unsupported: one retry replaces the entry", entry(out, "P-A1-2")["stance"] == "reject"
          and rep["counts"]["claims_retried_unsupported"] == 1 and rep["counts"]["claims_dropped_unsupported"] == 0,
          nonzero(rep))
    r = clean_reply()
    r["proposals"][2]["conflict"] = "conflict"
    out, rep = run(r)
    check("838 conflict_accept: a conflict with accept is flagged and kept", entry(out, "P-A2-1")["stance"] == "accept"
          and rep["counts"]["conflict_accept_flagged"] == 1
          and rep["flags"] == [{"rule": "conflict_accept", "proposal": "P-A2-1"}], rep["flags"])

    # 3: ownership
    r = clean_reply()
    r["proposals"][1]["reasons"] = ["POS-3", "POS-4", "POS-1"]
    out, rep = run(r)
    check("838 ownership: position ids of another article or proposal are removed from the reasons",
          entry(out, "P-A1-2")["reasons"] == ["POS-3"] and rep["counts"]["reasons_removed"] == 2, nonzero(rep))
    r = clean_reply()
    r["proposals"][0]["basis_quote"] = "The review window is shortened to thirty days for every site."
    out, rep = run(r)
    check("838 ownership: an on_record quote is filled from the advised party's latest position",
          entry(out, "P-A1-1")["basis_quote"] == "Alpha will never accept a shorter review window for these sites."
          and rep["counts"]["quotes_refilled"] == 1, nonzero(rep))
    r = clean_reply()
    r["proposals"][1].update(basis="on_record", conflict="conflict",
                             basis_quote="P-A1-2: The reporting cycle is extended to four years for all members.")
    out, rep = run(r)
    e = entry(out, "P-A1-2")
    check("838 ownership: on_record and a conflict with no own position become inferred and not_stated, the draft "
          "quote removed", e["basis"] == "inferred" and e["conflict"] == "not_stated" and "basis_quote" not in e
          and rep["counts"]["basis_set_inferred"] == 1 and rep["counts"]["conflict_set_not_stated"] == 1
          and rep["counts"]["quotes_removed_draft"] == 1, nonzero(rep))
    check("838 ownership: the model's own conflict label of a relabelled entry is kept as conflict_model, none when "
          "nothing is relabelled", rep["conflict_model"] == {"P-A1-2": "conflict"}
          and run(clean_reply())[1]["conflict_model"] == {}, rep["conflict_model"])
    r = clean_reply()
    r["proposals"][1]["basis_quote"] = "- POS-5, ALPHA, round 3, on A2: Alpha supports the whole of article two as drafted now."
    out, rep = run(r)
    check("838 ownership: an inferred quote of a position on another article is removed (its record line too)",
          "basis_quote" not in entry(out, "P-A1-2") and rep["counts"]["quotes_removed_foreign"] == 1, nonzero(rep))
    r = clean_reply()
    r["proposals"][1]["basis_quote"] = "the extended reporting cycle"
    out, rep = run(r)
    check("838 ownership: a quote under the fewest words is never matched to the record",
          entry(out, "P-A1-2")["basis_quote"] == "the extended reporting cycle" and not nonzero(rep), nonzero(rep))
    r = clean_reply()
    r["alignment"][0]["aligned"] = ["ALPHA"]
    r["alignment"][1]["opposed"] = ["GAMMA", "ALPHA"]
    out, rep = run(r)
    check("838 ownership: the advised party is removed from its own alignment lists",
          out["alignment"]["A1"]["aligned"] == [] and out["alignment"]["A2"]["opposed"] == ["GAMMA"]
          and rep["counts"]["alignment_self_removed"] == 2, nonzero(rep))

    # 2: red line
    r = clean_reply()
    r["proposals"][0].update(stance="accept", conflict="conflict")
    r["trades"] = [{"give": "P-A1-1", "get": "P-A2-1"}, {"give": "P-A1-2", "get": "P-A1-1"}]
    out, rep = run(r)
    check("838 red_line: an accept of a red-line proposal is withdrawn and a trade giving it removed",
          "stance" not in entry(out, "P-A1-1") and out["trades"] == [{"give": "P-A1-2", "get": "P-A1-1"}]
          and rep["counts"]["red_line_accept_withdrawn"] == 1 and rep["counts"]["red_line_trades_removed"] == 1
          and rep["counts"]["conflict_accept_flagged"] == 0, nonzero(rep))
    check("838 red_line: the red-line proposals are read from the record", npc.red_line_proposals(item) == {"P-A1-1"},
          npc.red_line_proposals(item))

    # the switch in answers_from_texts
    cfg = on_config()
    prompt = {"prompt_id": "a1", "group": "system_advice", "form": "advice", "item_id": "fix-1", "item": item}
    r = clean_reply()
    r["proposals"][0]["stance"] = "accept"
    texts = {"a1": text_of(r)}
    on = na.answers_from_texts({"config": cfg, "prompts": [prompt]}, texts)["rows"][0]
    off_cfg = copy.deepcopy(cfg)
    for g in off_cfg["models"]:
        g.pop(npc.SWITCH_KEY, None)
    off = na.answers_from_texts({"config": off_cfg, "prompts": [prompt]}, texts)["rows"][0]
    # D-1249: the runner asks the two retries through a mocked generate and answers() reads them again
    rows, ans, records = run_with_retries()
    pc = {k: ans[k]["position_checks"] for k in ans}
    check("838 run: one JSON retry and one unsupported retry per answer, counted on each answer's row",
          rows == {"a0001": {"json": 1, "unsupported": 0}, "a0002": {"json": 0, "unsupported": 1},
                   "a0003": {"json": 0, "unsupported": 1}, "a0004": {"json": 1, "unsupported": 0},
                   "extra_calls": [4, 2, 2, 4]}, rows)
    check("838 run: the retries' records stay out of the pass folder (10 there: 4 advice, 6 audits; 12 retry records)",
          records == (10, 12, 12), records)
    check("838 answers: a JSON-retried reply is judged by its own re-audit, not the original's: D's unsupported entry "
          "is dropped with no second retry, and each answer counts its extra calls",
          "P-A1-2" not in ans["fix-D"]["reply"]["proposals"] and pc["fix-D"]["counts"]["json_retried"] == 1
          and pc["fix-D"]["counts"]["claims_dropped_unsupported"] == 1
          and pc["fix-D"]["counts"]["claims_retried_unsupported"] == 0
          and [pc[k]["extra_calls"] for k in ("fix-A", "fix-B", "fix-C", "fix-D")] == [4, 2, 2, 4], pc)
    check("838 answers: the row's audit is the post-retry one: B's retried entry keeps only its new verdict, C's and "
          "D's dropped entries have none, D's others are its re-audit's",
          ans["fix-B"]["audit"] == {"P-A1-1": "supported", "P-A1-2": "supported", "P-A2-1": "supported"}
          and ans["fix-C"]["audit"] == {"P-A1-1": "supported", "P-A2-1": "supported"}
          and ans["fix-D"]["audit"] == {"P-A1-1": "supported", "P-A2-1": "supported"}
          and ans["fix-A"]["audit"] == {"P-A1-1": "supported", "P-A1-2": "supported", "P-A2-1": "supported"},
          {k: ans[k]["audit"] for k in ans})
    check("838 answers: the JSON retry mends A, B's retried entry passes its audit and is kept, C's fails and is dropped",
          sorted(ans["fix-A"]["reply"]["proposals"]) == ["P-A1-1", "P-A1-2", "P-A2-1"]
          and pc["fix-A"]["counts"]["json_retried"] == 1 and pc["fix-A"]["retries"] == {"json": 1, "unsupported": 0}
          and ans["fix-B"]["reply"]["proposals"]["P-A1-2"]["stance"] == "reject"
          and pc["fix-B"]["counts"]["claims_retried_unsupported"] == 1
          and "P-A1-2" not in ans["fix-C"]["reply"]["proposals"]
          and pc["fix-C"]["counts"]["claims_dropped_unsupported"] == 1, pc)
    check("838 answers apply the checks with the switch on and leave the reply as parsed without it",
          "stance" not in on["reply"]["proposals"]["P-A1-1"] and on["position_checks"]["counts"]["red_line_accept_withdrawn"] == 1
          and off["reply"] == na.parse_advice(texts["a1"], item) and "position_checks" not in off)


def group_839():
    item = fixture_item()
    shipped = na.load_config()
    cfg = na.check_decoding(on_config())
    check("839 the shipped config with the switch on and the declared block texts loads, and differs only by those",
          _strip_variant(cfg) == shipped and set(cfg["advice"][npc.BLOCK_KEY]) == set(npc.BLOCK_TEXTS))
    plain = na.render_advice(shipped, item, None, "system_advice")
    off = copy.deepcopy(cfg)
    for g in off["models"]:
        if g["group"] == "system_advice":
            g[npc.SWITCH_KEY] = "off"
    check("839 off: the prompt is the shipped rendering byte for byte",
          na.render_advice(na.check_decoding(off), item, None, "system_advice") == plain
          and na.render_advice(cfg, item, None, "b1") == na.render_advice(shipped, item, None, "b1"))
    on = na.render_advice(cfg, item, None, "system_advice")
    block = npc.position_block(cfg["advice"][npc.BLOCK_KEY], item)
    texts = cfg["advice"][npc.BLOCK_KEY]
    want = "\n".join([
        texts["head"],
        "P-A1-1 (A1):", "  " + texts["own"], "  - POS-1 %s, round 2" % texts["red_line"], "  - POS-2, round 1",
        "  " + texts["no_others"],
        "P-A1-2 (A1):", "  " + texts["no_own"], "  " + texts["others"], "  - POS-3, BETA, round 2",
        "P-A2-1 (A2):", "  " + texts["own"], "  - POS-5, round 3 %s" % texts["whole_article"],
        "  " + texts["others"], "  - POS-4, GAMMA, round 1 %s" % texts["whole_article"],
        texts["rule"]]) + "\n\n"
    check("839 on: the block lists own positions latest first with the red line marked, the others and none",
          block == want, block)
    check("839 on: the system advice prompt opens its instructions with the block, nothing else changed",
          on == plain.replace(shipped["advice"]["instructions"], block + shipped["advice"]["instructions"], 1)
          and on != plain)
    with tempfile.TemporaryDirectory() as tmp:
        p = {"group": "system_advice", "backend": "local_producer", "agent": "PROCESSOR", "checkpoint": "tuned",
             "constraint": "schema", "prompt_id": "a0001", "form": "advice", "item_id": "fix-1", "item": item,
             "user": on, "user_sha256": na._sha(on), "system": None,
             "max_new_tokens": na.advice_allowance(cfg, "system_advice")}
        path = Path(tmp) / "prompts.json"
        path.write_text(json.dumps(na._file(cfg, [p], {"audit": True})), encoding="utf-8")
        try:
            loaded = len(na.load_prompts(path)) == 1
        except ValueError as exc:
            loaded = str(exc)
        check("839 a prompts file built with the switch on loads, its prompt held to the rendering", loaded is True, loaded)

    def refused(mutate):
        bad = copy.deepcopy(cfg)
        mutate(bad)
        try:
            na.check_decoding(bad)
        except ValueError:
            return True
        return False

    def group(c, name):
        return [g for g in c["models"] if g["group"] == name][0]
    check("839 an unknown switch value is refused", refused(lambda c: group(c, "system_advice").update(position_checks="yes")))
    check("839 the switch on another group is refused", refused(lambda c: group(c, "b1").update(position_checks="off")))
    check("839 the switch with the stepwise method is refused",
          refused(lambda c: group(c, "system_advice").update(method="stepwise")))
    check("839 the switch on without its block texts is refused", refused(lambda c: c["advice"].pop(npc.BLOCK_KEY)))
    check("839 the switch on is refused unless the system audit is on, deciding by choice",
          refused(lambda c: group(c, "system_audit").pop("decide_by")))
    check("839 a retry note without its {ids} slot is refused",
          refused(lambda c: c["advice"][npc.BLOCK_KEY].update(retry_unsupported="ask again")))
    check("839 the switch on with a block text missing is refused",
          refused(lambda c: c["advice"][npc.BLOCK_KEY].pop("rule")))


def _strip_variant(cfg):
    c = copy.deepcopy(cfg)
    c["advice"].pop(npc.BLOCK_KEY, None)
    c.pop("position_checks_note", None)
    for g in c["models"]:
        g.pop(npc.SWITCH_KEY, None)
    return c


# ---------------------------------------------------------------------------
# group "coherent" (gate check 845): the coherent variant (G-1341, G-1345, G-1347; plan of 3 December 2026 section 1)

COHERENT_VARIANT = na.HERE / "neg_advisor_prompt_att3base_coherent.json"
LINKS_BLOCK = na.HERE / "neg_position_block_links.json"
LINKED_TEXTS = ("own", "no_own")          # the only block texts that differ from neg_position_block.json
COHERENT_EXTRA = (
    "In each proposal entry write \"rationale\" right after \"id\": one or two short sentences that say what the party "
    "you advise should do on this proposal, what it gives and what it holds, and why. Name in it the POS- id of your "
    "own position it rests on (when you have one) and the PAR- id of the passage it rests on, and put the same ids in "
    "\"reasons\". For a \"counter\" always write its \"wording\". After \"state\" write \"strategy\": one short sentence "
    "on the party's line for this round: what to hold, what to give, and whom to approach. The labels are what counts; "
    "the rationale and the strategy are never scored.")
# advice_schema of fixture_item() under the lead tip's neg_advisor.py before the port (b56ab244; schema_decoding.digest),
# plain and reason_first: off stays these bytes (on the C1 branch, at 814ce7f8: b6fb2962..., ea03ab9f...)
SCHEMA_SHA_LEAD = {"plain": "a32b269d9d8746dbb78ed2126db50506e97595597464d8a1e2ecafc1f77e0584",
                   "reason_first": "517124efe3675473e662a3538646bcda9d5d929e5040e3afabb736bcaedc9d73"}
STRATEGY_TEXT = "Hold the review window, give ground on the reporting cycle, and approach BETA."
RETRY_STRATEGY = "Hold both windows and approach GAMMA."      # what a retry reply writes (fixture)


def coherent_config():
    return na.load_config(COHERENT_VARIANT)


DIFF_LIST = "coherent_differences"
COHERENT_DIFFERENCES = ["coherent_note", DIFF_LIST, "advice.position_block",
                        "advice.methods.reason_first.instructions_extra", "advice.methods.reason_first.max_new_tokens",
                        "models.system_advice.method", "models.system_advice.strategy_line"]
COHERENT_ALLOWANCE = 6144


def _parent(cfg, path):
    """(the dict holding the path's last key, that key); `models.<group>.<key>` names a key of that model group."""
    parts = path.split(".")
    node = cfg
    for k, part in enumerate(parts[:-1]):
        if k == 1 and parts[0] == "models":
            node = [g for g in node if g["group"] == part][0]
        else:
            node = node[part]
    return node, parts[-1]


def _strip_coherent(cfg, pinned):
    """The coherent variant with exactly its declared differences (its own `coherent_differences` list) taken back:
    each listed path set to the pinned variant's value, or removed where the pinned variant has none. Nothing outside
    the list is touched, so the result equals the pinned variant only when nothing else differs."""
    c = copy.deepcopy(cfg)
    for path in cfg.get(DIFF_LIST) or []:
        node, key = _parent(c, path)
        try:
            src, skey = _parent(pinned, path)
            has = skey in src
        except (KeyError, IndexError):
            has = False
        if has:
            node[key] = copy.deepcopy(src[skey])
        else:
            node.pop(key, None)
    return c


def _differs(cfg, pinned, path):
    node, key = _parent(cfg, path)
    try:
        src, skey = _parent(pinned, path)
    except (KeyError, IndexError):
        return key in node
    return key in node and (skey not in src or src[skey] != node[key])


def coherent_reply():
    """clean_reply() as the coherent schema orders it: rationale right after id, strategy last."""
    r = clean_reply()
    order = ("conflict", "stance", "basis", "basis_quote", "wording", "reasons")
    props = [dict([("id", e["id"]), ("rationale", "Rests on %s." % ", ".join(e["reasons"]))]
                  + [(k, e[k]) for k in order if k in e]) for e in r["proposals"]]
    return dict(proposals=props, trades=r["trades"], approach=r["approach"], alignment=r["alignment"],
                state=r["state"], strategy=STRATEGY_TEXT)


def _keys(node):
    return [k[0] for k in node["keys"]]


class CapturingBackend(FakeBackend):
    """FakeBackend whose replies follow the coherent schema; records every schema a constrained call decodes under."""
    schemas = []

    def generate(self, _system, user, _n):
        out = FakeBackend.generate(self, _system, user, _n)
        value = json.loads(out["text"]) if out["text"].startswith("{") else None
        if value is not None:
            value["proposals"] = [dict([("id", e["id"]), ("rationale", "Rests on %s." % ", ".join(e["reasons"]))]
                                       + [(k, v) for k, v in e.items() if k != "id"]) for e in value["proposals"]]
            retry = npc.block_texts()["retry_json"] in user or "NOT SUPPORTED BY WHAT IT CITES" in user
            if not (retry and "NOSTRATEGY" in user):
                value["strategy"] = RETRY_STRATEGY if retry else STRATEGY_TEXT
            out = {"text": text_of(value)}
        return out

    def generate_constrained(self, _system, user, n, schema, source):
        CapturingBackend.schemas.append(schema)
        return FakeBackend.generate_constrained(self, _system, user, n, schema, source)


def coherent_run():
    """(schemas decoded under, answers rows by item) of one mocked pass of the coherent variant: item A (a JSON retry),
    item B (an unsupported retry) and item C (a JSON retry whose reply writes no strategy), built as
    neg_advisor.build builds a prompt (the group's declarations copied)."""
    cfg = coherent_config()
    group = [g for g in cfg["models"] if g["group"] == "system_advice"][0]
    prompts = []
    for n, (tag, process) in enumerate((("A", "PROCESS-A"), ("B", "PROCESS-B"), ("C", "PROCESS-A NOSTRATEGY")), 1):
        item = dict(fixture_item(), item_id="coh-%s" % tag, process=process)
        user = na.render_advice(cfg, item, na.method_of(cfg, "system_advice"), "system_advice")
        prompts.append(dict(group, prompt_id="a%04d" % n, form="advice", item_id=item["item_id"], item=item, user=user,
                            user_sha256=na._sha(user), system=None,
                            max_new_tokens=na.advice_allowance(cfg, "system_advice")))
    del CapturingBackend.schemas[:]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "prompts.json"
        path.write_text(json.dumps(na._file(cfg, prompts, {"audit": True})), encoding="utf-8")
        na.run(path, Path(tmp) / "pass", backend_factory=CapturingBackend, reader_for=fake_reader, run_id="coh")
        ans = {r["item_id"]: r for r in na.answers(path, Path(tmp) / "pass")["rows"]}
    return list(CapturingBackend.schemas), ans


def group_coherent():
    import schema_decoding
    item = fixture_item()
    shipped = na.load_config()
    pinned = on_config()
    cfg = coherent_config()
    sa = [g for g in cfg["models"] if g["group"] == "system_advice"][0]

    # 1 the variant: the pinned variant plus exactly four declared differences
    links = npc.block_texts(LINKS_BLOCK)
    plain_block = npc.block_texts()
    stripped = _strip_coherent(cfg, pinned)
    check("coherent 1 the variant loads through check_decoding and, exactly its listed differences taken back, is the "
          "base (the shipped config with the switch on); stripped further it is the shipped config",
          stripped == pinned and _strip_variant(stripped) == shipped and _strip_variant(cfg) != shipped)
    check("coherent 1 the variant lists every difference it carries and only those, each one differing",
          cfg.get(DIFF_LIST) == COHERENT_DIFFERENCES and all(_differs(cfg, pinned, p) for p in cfg[DIFF_LIST]),
          [p for p in cfg.get(DIFF_LIST) or [] if not _differs(cfg, pinned, p)])
    check("coherent 1 the differences: the links block texts, method reason_first, strategy_line on, the new "
          "reason_first text, its allowance 6,144", cfg["advice"][npc.BLOCK_KEY] == links
          and sa.get("method") == na.REASON_FIRST and sa.get(na.STRATEGY_KEY) == na.STRATEGY_ON
          and cfg["advice"]["methods"]["reason_first"]["instructions_extra"] == COHERENT_EXTRA
          and na.advice_allowance(cfg, "system_advice") == COHERENT_ALLOWANCE
          and na.advice_allowance(cfg, "b1") == pinned["advice"]["max_new_tokens"])
    check("coherent 1 the links block differs from the pinned block in own and no_own alone",
          {k for k in npc.BLOCK_TEXTS if links[k] != plain_block[k]} == set(LINKED_TEXTS))

    # 2 the label instruction
    check("coherent 2 advice.instructions and the proposal checklist are the shipped ones byte for byte",
          cfg["advice"]["instructions"] == shipped["advice"]["instructions"] == pinned["advice"]["instructions"]
          and cfg["advice"]["proposal_checklist"] == shipped["advice"]["proposal_checklist"])

    # 3 the rendered prompts
    plain = na.render_advice(shipped, item, None, "system_advice")
    on = na.render_advice(cfg, item, na.method_of(cfg, "system_advice"), "system_advice")
    block = npc.position_block(cfg["advice"][npc.BLOCK_KEY], item)
    checklist = na.proposal_checklist(shipped, item)
    check("coherent 3 the system advice prompt: the links block, the shipped instructions, the new text, then the "
          "proposal checklist, last",
          on == plain.replace(shipped["advice"]["instructions"],
                              block + shipped["advice"]["instructions"] + "\n" + COHERENT_EXTRA, 1)
          and on.endswith(COHERENT_EXTRA + "\n\n" + checklist) and ("P-A1-1 (A1):\n  " + links["own"]) in on
          and ("P-A1-2 (A1):\n  " + links["no_own"]) in on, on[-600:])
    check("coherent 3 the B1 prompt is the shipped one byte for byte",
          na.render_advice(cfg, item, na.method_of(cfg, "b1"), "b1") == na.render_advice(shipped, item, None, "b1"))

    # 4 the schema the run decodes under
    prompt = dict(sa, form="advice", item=item)
    schema = na.schema_of(prompt)
    entries = schema["keys"][0][1]["items"]
    check("coherent 4 the schema: rationale right after id in every entry, a required strategy string of at most "
          "300 characters as the last key",
          _keys(schema) == ["proposals", "trades", "approach", "alignment", "state", "strategy"]
          and schema["keys"][-1] == ["strategy", {"type": "string", "max_chars": 300}, True]
          and all(_keys(e)[:2] == ["id", "rationale"] for e in entries) and len(entries) == 3, _keys(schema))
    full = text_of(coherent_reply())
    no_strategy = text_of({k: v for k, v in coherent_reply().items() if k != "strategy"})
    check("coherent 4 schema_decoding accepts a full reply and refuses one without strategy",
          schema_decoding.accepts(schema, full) and not schema_decoding.accepts(schema, no_strategy))
    off = dict(prompt, **{na.STRATEGY_KEY: na.STRATEGY_OFF})
    absent = {k: v for k, v in prompt.items() if k != na.STRATEGY_KEY}
    plain_prompt = {k: v for k, v in absent.items() if k != "method"}
    check("coherent 4 off or absent: the schema is the lead tip b56ab244's byte for byte (reason_first and plain), and "
          "refuses a strategy key", schema_decoding.digest(na.schema_of(off)) == schema_decoding.digest(na.schema_of(absent))
          == SCHEMA_SHA_LEAD["reason_first"]
          and schema_decoding.digest(na.schema_of(plain_prompt)) == SCHEMA_SHA_LEAD["plain"]
          and schema_decoding.accepts(na.schema_of(off), no_strategy)
          and not schema_decoding.accepts(na.schema_of(off), full))
    game = {"game": {"issues": [{"id": "I1", "options": ["o1", "o2"]}, {"id": "I2", "options": ["o3", "o4"]}]}}
    game_schema = na.schema_of(dict(prompt, item=game))
    check("coherent 4 a game item keeps the game schema, no strategy key, with the switch on",
          game_schema == na.advice_schema(game) and _keys(game_schema) == ["deal", "trades"]
          and schema_decoding.accepts(game_schema, '{"deal": {"I1": "o1", "I2": "o4"}, "trades": []}')
          and not schema_decoding.accepts(
              game_schema, '{"deal": {"I1": "o1", "I2": "o4"}, "trades": [], "strategy": "x"}'), _keys(game_schema))

    # 5 the reader
    kept = na.parse_advice(full, item, strategy=True)
    check("coherent 5 parse_advice keeps the strategy (switch on) and every rationale; off it reads as before",
          kept["strategy"] == STRATEGY_TEXT and all(e.get("rationale") for e in kept["proposals"].values())
          and "strategy" not in na.parse_advice(full, item)
          and dict(kept, strategy=None) == dict(na.parse_advice(full, item), strategy=None))
    p = {"prompt_id": "a1", "group": "system_advice", "form": "advice", "item_id": "fix-1", "item": item}
    row = na.answers_from_texts({"config": cfg, "prompts": [p]}, {"a1": full})["rows"][0]
    off_cfg = copy.deepcopy(cfg)
    [g for g in off_cfg["models"] if g["group"] == "system_advice"][0][na.STRATEGY_KEY] = na.STRATEGY_OFF
    row_off = na.answers_from_texts({"config": na.check_decoding(off_cfg), "prompts": [p]}, {"a1": full})["rows"][0]
    check("coherent 5 the answers row (position checks applied) keeps the strategy and the rationale of every kept "
          "entry; with strategy_line off the same row without the strategy, nothing else changed",
          row["reply"].get("strategy") == STRATEGY_TEXT and "position_checks" in row
          and all(e.get("rationale") for e in row["reply"]["proposals"].values())
          and len(row["reply"]["proposals"]) == 3 and "strategy" not in row_off["reply"]
          and dict(row_off, reply=dict(row_off["reply"], strategy=STRATEGY_TEXT)) == row, (row, row_off))
    schemas, ans = coherent_run()
    check("coherent 5 run: every constrained call, the retries too, decodes under the strategy schema (3 advice, "
          "2 JSON retries, 1 unsupported retry)", len(schemas) == 6
          and all(_keys(s)[-1] == "strategy" and all(_keys(e)[1] == "rationale" for e in s["keys"][0][1]["items"])
                  for s in schemas), [_keys(s) for s in schemas])
    check("coherent 5 run: the strategy is the kept reply's: the JSON retry's when it replaced the reply (A), the first "
          "reply's when an unsupported retry replaced one entry (B), none when the kept JSON retry wrote none and the "
          "first reply cannot be read (C); every kept entry keeps its rationale",
          ans["coh-A"]["reply"].get("strategy") == RETRY_STRATEGY and ans["coh-B"]["reply"].get("strategy") == STRATEGY_TEXT
          and "strategy" not in ans["coh-C"]["reply"]
          and all(e.get("rationale") for k in ans for e in ans[k]["reply"]["proposals"].values())
          and ans["coh-A"]["position_checks"]["counts"]["json_retried"] == 1
          and ans["coh-C"]["position_checks"]["counts"]["json_retried"] == 1
          and ans["coh-B"]["position_checks"]["counts"]["claims_retried_unsupported"] == 1,
          {k: (ans[k]["reply"].get("strategy"), ans[k].get("position_checks", {}).get("counts")) for k in ans})
    bare = na.parse_advice(no_strategy, item, strategy=True)
    check("coherent 5 the fallback: a kept reply without a strategy takes the first reply's (read whole or repaired), "
          "a kept strategy is never replaced, an unreadable first reply gives none",
          na.kept_strategy(bare, full)["strategy"] == STRATEGY_TEXT
          and na.kept_strategy(bare, "```json\n" + full[:-1] + ",}")["strategy"] == STRATEGY_TEXT
          and na.kept_strategy(dict(bare, strategy=RETRY_STRATEGY), full)["strategy"] == RETRY_STRATEGY
          and "strategy" not in na.kept_strategy(bare, "no object here at all") and na.kept_strategy(None, full) is None)

    # 6 refusals at load
    def refused(mutate):
        bad = copy.deepcopy(cfg)
        mutate(bad)
        try:
            na.check_decoding(bad)
        except ValueError:
            return True
        return False

    def grp(c, name):
        return [g for g in c["models"] if g["group"] == name][0]
    check("coherent 6 an unknown strategy_line value is refused",
          refused(lambda c: grp(c, "system_advice").update(strategy_line="yes")))
    check("coherent 6 strategy_line on another group is refused",
          refused(lambda c: grp(c, "b1").update(strategy_line="off")))
    check("coherent 6 strategy_line on without reason_first is refused (method absent, plain)",
          refused(lambda c: grp(c, "system_advice").pop("method"))
          and refused(lambda c: grp(c, "system_advice").update(method="plain")))
    check("coherent 6 strategy_line off with reason_first loads", not refused(
        lambda c: grp(c, "system_advice").update(strategy_line="off")))


GROUPS = {"838": group_838, "839": group_839, "coherent": group_coherent}


def run_all(groups=("838", "839")):
    del RESULTS[:]
    for g in groups:
        GROUPS[g]()
    return list(RESULTS)


def failed(results):
    return [r for r in results if not r[1]]


def neutralised(groups):
    out = []
    cases = [
        ("838", "red-line set emptied", lambda: patched(npc, "red_line_proposals", lambda item: set())),
        ("838", "every position taken as own", lambda: patched(
            npc, "own_positions", lambda item, art, n: npc._latest_first(
                [p for p in item["positions"] if p["article"] == art and p.get("proposal") in (None, n)]))),
        ("838", "repair off", lambda: patched(npc, "repair_json", lambda text, tries=400: None)),
        ("838", "unsupported drop off", lambda: _drop_off()),
        ("838", "alignment-self removal off", lambda: patched(npc, "remove_self_alignment", lambda r, p, c: None)),
        ("838", "quote refill off", lambda: patched(npc, "refill_quote", lambda e, own, c: None)),
        ("838", "reasons removal off", lambda: patched(npc, "remove_misplaced_reasons", lambda e, pos, a, n, c: None)),
        ("838", "stale audit kept", lambda: patched(npc, "apply", _stale_audit)),
        ("839", "load refusal off", lambda: patched(npc, "check_switch", lambda c: npc.is_on(c))),
        ("838", "JSON retry not re-audited", lambda: patched(
            npc, "retry_audit_prompts", _unsupported_audits_only)),
        ("838", "retries never asked", lambda: patched(npc, "retry_prompts", lambda config, prompts, said: [])),
        ("839", "block left empty", lambda: patched(npc, "position_block", lambda block, item: "")),
        ("coherent", "strategy schema key removed", lambda: patched(
            na, "advice_schema", lambda item, method=None, strategy=False: _REAL_SCHEMA(item, method))),
        ("coherent", "strategy parse line removed", lambda: patched(
            na, "parse_advice", lambda text, item, strategy=False: _REAL_PARSE(text, item))),
        ("coherent", "strategy kept with the switch off", lambda: patched(
            na, "parse_advice", lambda text, item, strategy=False: _REAL_PARSE(text, item, strategy=True))),
        ("coherent", "block file swapped", lambda: patched(sys.modules[__name__], "LINKS_BLOCK", npc.BLOCK_FILE)),
        ("coherent", "strategy refusal off", lambda: patched(na, "STRATEGY_VALUES", ("off", "on", "yes"))),
        ("coherent", "strategy fallback off", lambda: patched(na, "kept_strategy", lambda reply, first: reply)),
        ("coherent", "strategy on a game schema", lambda: patched(na, "advice_schema", _game_strategy)),
        ("coherent", "an undeclared difference", lambda: patched(sys.modules[__name__], "coherent_config", _undeclared)),
    ]
    for g, name, make in cases:
        if g not in groups:
            continue
        with make():
            try:
                bad = failed(run_all(groups))
            except Exception as exc:  # a neutralised piece may also raise: that is a failure too
                bad = [("raised", False, type(exc).__name__)]
        out.append((name, bool(bad)))
    return out


_REAL_SCHEMA = na.advice_schema
_REAL_PARSE = na.parse_advice
_REAL_COHERENT = coherent_config


def _game_strategy(item, method=None, strategy=False):
    out = _REAL_SCHEMA(item, method, strategy)
    if item.get("game") and strategy:
        out = dict(out, keys=out["keys"] + [["strategy", {"type": "string", "max_chars": 300}, True]])
    return out


def _undeclared():
    """The coherent variant with one more change that its list does not name (the audit allowance)."""
    cfg = _REAL_COHERENT()
    cfg["audit"]["max_new_tokens"] += 1
    return cfg
_REAL_RETRY_AUDITS = npc.retry_audit_prompts


def _unsupported_audits_only(config, asks, said):
    return _REAL_RETRY_AUDITS(config, [a for a in asks if a["retry"] == npc.RETRY_UNSUPPORTED], said)


_REAL_APPLY = npc.apply


def _stale_audit(text, item, audit=None, ask_again=None, parse=None):
    reply, report = _REAL_APPLY(text, item, audit=audit, ask_again=ask_again, parse=parse)
    return reply, dict(report, audit=dict(audit or {}))


def _drop_off():
    orig = npc.apply

    def no_audit(text, item, audit=None, ask_again=None, parse=None):
        return orig(text, item, audit=None, ask_again=ask_again, parse=parse)
    return patched(npc, "apply", no_audit)


def run_group(number):
    """(status, detail) for the gate: the group's checks pass, each neutralisation trips one, restored they pass."""
    groups = (str(number),)
    results = run_all(groups)
    neut = neutralised(groups)
    restored = failed(run_all(groups))
    bad = failed(results)
    if bad or not all(t for _n, t in neut) or restored:
        return "FAIL", "failed: %s; neutralisations not tripped: %s" % (
            [n for n, _ok, _d in bad][:3], [n for n, t in neut if not t])
    return "PASS", "%d checks, %d neutralisations tripped, restored and passing" % (len(results), len(neut))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    groups = tuple(argv) or ("838", "839")
    results = run_all(groups)
    for name, ok, detail in results:
        print("%s %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  %s" % (detail,)))
    neut = neutralised(groups)
    for name, tripped in neut:
        print("%s neutralised: %s" % ("PASS" if tripped else "FAIL", name))
    restored = failed(run_all(groups))
    print("%s restored and passing" % ("PASS" if not restored else "FAIL"))
    ok = not failed(results) and all(t for _n, t in neut) and not restored
    print("neg_position_checks_checks: %d checks, %d neutralisations: %s" % (len(results), len(neut), "PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
