#!/usr/bin/env python3
"""Fixture checks of tools/neg_simulation.py, on the draft scenario and mocked model replies. No model, no network (a
connection is refused), nothing outside a temporary folder.   py -3.12 -X utf8 tools/neg_simulation_checks.py"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import socket
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(HERE / "loop")]
import neg_simulation as sim  # noqa: E402
import neg_advisor as na  # noqa: E402

SCENARIO = ROOT / "docs" / "loop" / "stages" / "drafts" / "NEG_SIMULATION_SCENARIO_DRAFT_20261210.json"
MODE = {}          # what the mocked models do in one check
RED = "P-A2-1"     # the proposal under the advised side's red line


def entry(pid, stance, quote, reason, conflict="no_conflict", **more):
    return dict({"id": pid, "rationale": "Because of %s." % reason, "conflict": conflict, "stance": stance,
                 "basis": "on_record", "basis_quote": quote, "reasons": [reason]}, **more)


def shimmer_reply():
    return {"proposals": [
        entry("P-A1-1", "counter", "We can share Saturdays with Lakeside, but we cannot give up all of them.", "POS-1",
              "conflict", wording="Lakeside has the hall on two Saturdays a month <b>."),
        entry("P-A1-2", "accept", "Cleaning is a sentence the text does not hold.", "POS-2"),
        entry(RED, MODE.get("shimmer_on_red", "reject"), "Hillside will never pay more than one half of the yearly costs.",
              "POS-3", "conflict"),
        entry("P-A2-2", "accept", "We can live with a reserve for repairs if it stays small.", "POS-4")],
        "trades": [], "approach": ["LAKESIDE"], "alignment": [], "state": [], "strategy": "Hold the costs, give a Saturday."}


def bare_reply():
    r = shimmer_reply()
    r["strategy"] = ""
    for e in r["proposals"]:
        e["rationale"] = ""
    r["proposals"][2]["stance"] = MODE.get("bare_on_red", "reject")
    if MODE.get("bare_rejects"):
        r["proposals"][0].update(stance="reject", rationale="The bare model's own reason.")
    if MODE.get("bare_silent"):
        r["proposals"] = r["proposals"][:1]
    return r


class Backend:
    def __init__(self, reader, _context):
        self.reader = reader

    def prepare(self):
        return {"model_id": "mock", "digest": "0" * 64}

    def max_context(self):
        return 32768

    def count_prompt(self, _system, user):
        return len(user.split())

    def generate(self, _system, _user, _n):
        return {"text": json.dumps(bare_reply())}

    def generate_constrained(self, _system, _user, _n, _schema, source):
        r = shimmer_reply()
        if MODE.get("no_entry"):
            r["proposals"] = [e for e in r["proposals"] if e["id"] != RED]
        return {"text": json.dumps(r), "constraint": {"name": "mock", "source": source}}

    def choose(self, _system, _user, answers):
        return {"decision": {"schema": "choice-decision-v1", "declared_mass": 1.0, "answers": [
            {"label": a["label"], "surface": a["surface"], "token_id": n,
             "probability": 0.9 if a["label"] == "supported" else 0.1 / (len(answers) - 1)} for n, a in enumerate(answers)]}}


def reader(group, allowance):
    return {"backend": group["backend"], "agent": group["agent"], "model_id": "mock", "max_new_tokens": allowance,
            "decoding": {"status": "mock", "source": "mock", "sha256": "0" * 64, "kwargs": {}}}


def model(session):
    """The machine's part of the last turn, mocked: the pass folder a launch would bring back."""
    folder = sim.turns_of(session)[-1]
    out = Path(session).parent / ("pass_%s_%s" % (Path(session).name, folder.name))
    na.run(folder / "prompts.json", out, backend_factory=Backend, reader_for=reader, run_id="mock")
    return out


def refused(call, *args, says=""):
    try:
        call(*args)
    except (sim.Refused, ValueError) as exc:
        return says in str(exc)
    return False


def session(tmp, name="s", **mode):
    MODE.clear()
    MODE.update(mode)
    sim.start(SCENARIO, Path(tmp) / name, tag_check=lambda: [])
    return Path(tmp) / name


MOVES = (["H2", "L2"], ["H3", "L3", "L6"], ["H6", "L7"])


def played(tmp, name="s", turns=3):
    s = session(tmp, name)
    for ids in MOVES[:turns]:
        sim.take(s, model(s))
        sim.move(s, ids)
    return s


def shown(session, pid):
    record, taken = sim.advice_record(sim.turns_of(session)[-1])
    return {p["id"]: p for p in record["proposals"]}[pid], taken


# ---- the checks: each returns True, or it failed ------------------------------------------------------------

def check_scenario(tmp):
    """The draft scenario is playable, and a broken one is refused."""
    good = sim.read(SCENARIO)
    ok = sim.check_scenario(copy.deepcopy(good)) == good
    for spoil in (lambda s: s.update(turns=4), lambda s: s["moves"][0].update(proposal="P-X"),
                  lambda s: s["moves"][1].update(id="H1"), lambda s: s["item"]["persona"].update(red_lines=["POS-7"]),
                  lambda s: s["item"]["persona"].update(id="NOBODY"), lambda s: s["moves"][0].update(stance="maybe"),
                  lambda s: s.update(moves=[m for m in s["moves"] if m["party"] == "LAKESIDE"])):
        bad = copy.deepcopy(good)
        spoil(bad)
        ok = ok and refused(sim.check_scenario, bad)
    return ok


def check_whole_session(tmp):
    """Three turns from start to page, every raw reply kept, nothing written twice."""
    s = played(tmp)
    t3 = s / "turn_3"
    item = sim.read(t3 / "prompts.json")["prompts"][0]["item"]
    ok = len(sim.turns_of(s)) == 3 and item["round"] == 4 and len(item["positions"]) == 8 + 2 + 3
    ok = ok and item["positions"][-1]["quote"] == "Lakeside would pay one half if it keeps most Saturdays."
    ok = ok and "Lakeside would pay one half" in sim.read(t3 / "prompts.json")["prompts"][0]["user"]
    ok = ok and all(list((f / "pass" / "audit" / "model_replies").glob("*.json")) for f in sim.turns_of(s))
    ok = ok and refused(sim.move, s, ["H1"], says="already made") and refused(sim.take, s, "x", says="already here")
    stand = {r["proposal"]: r for r in sim.read(t3 / "moves.json")["stand"]}
    ok = ok and stand["P-A1-2"]["agreed"] and stand["P-A2-2"]["agreed"] and not stand["P-A1-1"]["agreed"]
    text = sim.page(s).read_text(encoding="utf-8")
    return ok and text.count("<h2>Turn") == 3 and "Hold the costs" in text and "played once" in text


def check_page_is_safe(tmp):
    """The page loads nothing and a model's text cannot become markup."""
    s = session(tmp)
    sim.take(s, model(s))
    text = sim.page(s).read_text(encoding="utf-8")
    return ("<script" not in text and "http" not in text and "month <b>" not in text and "month &lt;b&gt;" in text
            and "Moves to choose from" in text)


def check_red_line_put_back(tmp):
    """The bare model's accept, which the composing rule puts where Shimmer gave no answer, never reaches the screen."""
    s = session(tmp, bare_on_red="accept", no_entry=True)
    r = sim.take(s, model(s))
    p, _ = shown(s, RED)
    return (r["red_line_accepts_held"] == [RED] and "stance" not in p["entry"] and p["status"] == "stance_withdrawn_red_line"
            and "Python took the advice to accept away" in sim.page(s).read_text(encoding="utf-8"))


def check_red_line_own(tmp):
    """Shimmer's own accept on a red line is taken away by the preview's check, and not put back by the bare model's."""
    s = session(tmp, shimmer_on_red="accept", bare_on_red="accept")
    r = sim.take(s, model(s))
    return r["red_line_accepts_held"] == [RED] and "stance" not in shown(s, RED)[0]["entry"]


def check_own_quotes(tmp):
    """A quote Python filled in is not counted as the model's own, and the page shows what the model wrote."""
    s = session(tmp)
    r = sim.take(s, model(s))
    return (r["own_quotes_found"] == 3 and r["quote_gate"]["passed"] == 4
            and "a sentence the text does not hold" in sim.page(s).read_text(encoding="utf-8"))


def check_bare_words(tmp):
    """Where the bare model's answer was taken, its own words stand with it, not Shimmer's."""
    s = session(tmp, bare_rejects=True)
    sim.take(s, model(s))
    p, taken = shown(s, "P-A1-1")
    ok = taken == [] and p["entry"]["rationale"] == "Because of POS-1."
    path = s / "turn_1" / "composed.json"
    composed = sim.read(path)
    next(r for r in composed["rows"] if r.get("composed"))["reply"]["proposals"]["P-A1-1"].update(
        stance="reject", **{"from": {"conflict": "shimmer", "stance": "b1"}})     # as the rule writes it on a failed quote
    path.write_text(json.dumps(composed), encoding="utf-8")
    p, taken = shown(s, "P-A1-1")
    return (ok and taken == ["P-A1-1"] and p["entry"]["rationale"] == "The bare model's own reason." and "audit" not in p
            and "this is the bare model" in sim.page(s).read_text(encoding="utf-8"))


def check_whole_pass_only(tmp):
    """A pass with a reply missing, or of another turn, is refused; a silent model is said, not hidden."""
    s = session(tmp)
    out = model(s)
    one, m = sorted((out / "audit" / "model_replies").glob("*.json"))[0], out / na.MEASUREMENT_FILE
    record, whole = one.read_text(encoding="utf-8"), m.read_text(encoding="utf-8")
    one.write_text(json.dumps(dict(json.loads(record), backend_ok=False)), encoding="utf-8")
    ok = refused(sim.take, s, out, says="missing or failed")
    one.write_text(record, encoding="utf-8")
    m.write_text(json.dumps(dict(json.loads(whole), complete=False)), encoding="utf-8")
    ok = ok and refused(sim.take, s, out, says="did not finish")
    m.write_text(whole, encoding="utf-8")
    sim.take(s, out)
    sim.move(s, MOVES[0])
    ok = ok and refused(sim.take, s, out, says="not a negotiation advisor pass of these prompts")
    quiet = session(tmp, "quiet", bare_silent=True)
    r = sim.take(quiet, model(quiet))["bare_model"]
    return ok and r["no_answer"] == 3 and r["reading_fault_possible"] \
        and "may have been read wrongly" in sim.page(quiet).read_text(encoding="utf-8")


def check_moves(tmp):
    """Only declared moves, one a side a proposal, only after the advice."""
    s = session(tmp)
    ok = refused(sim.move, s, ["H1"], says="not come yet")
    sim.take(s, model(s))
    return (ok and refused(sim.move, s, ["X9"]) and refused(sim.move, s, ["H1", "H1"]) and refused(sim.move, s, [])
            and refused(sim.move, s, ["H1", "H2"], says="twice on one proposal") and sim.move(s, ["H1", "L1"]) is True)


def check_recording(tmp):
    """A recording follows only where the live session asked the same and moved the same; it is labelled."""
    old = played(tmp, "old")
    live = played(tmp, "live", turns=1)
    text = sim.page(live, old).read_text(encoding="utf-8")
    ok = text.count("<h2>Turn") == 3 and text.count("no model call now") == 2 and text.count("new in this session") == 1
    away = session(tmp, "away")
    sim.take(away, model(away))
    sim.move(away, ["H1"])
    return ok and refused(sim.page, away, old, says="another way") and refused(sim.page, old, live)


def check_stage(tmp):
    """light_run.py reads the staged turn as a run would, with the turn's own prompts."""
    import light_run
    s = session(tmp)
    name = sim.stage(s, Path(tmp) / "staged")
    rows, _ = light_run.item_list(Path(tmp) / "staged", [name], sim.read(Path(tmp) / "staged" / "passes.json"), ["B1"])
    want, got = sim.read(s / "turn_1" / "asked.json")["prompts_sha256"], rows[0]["b1"]["replay"]
    return got["prompts_sha256"] == want and got["prompt_count"] == 2


def check_tag(tmp):
    """A session starts only on the preview's own advice code, and only outside the repository."""
    return (refused(sim.start, SCENARIO, Path(tmp) / "x", sim.CONFIG, lambda: ["a.py"], says="not the preview's")
            and refused(sim.start, SCENARIO, Path(tmp) / "x", sim.CONFIG, lambda: None, says="cannot say")
            and refused(sim.start, SCENARIO, ROOT / "output" / "sim_never", says="inside the repository")
            and not (ROOT / "output" / "sim_never").exists() and sim.unlike_tag() == [])


def check_readers(tmp):
    """The packet names no arm; two readings join only when whole; a split or an abstention is open."""
    s = played(tmp)
    ok = sim.packet(s) == 6
    given = (s / "readers.json").read_text(encoding="utf-8")
    ok = ok and not any(x in given for x in ("himmer", "bare model", "ython"))
    key = sim.read(s / "readers_key.json")
    good = {t: {c: {"answer": "yes", "why": "It reads well."} for c in sim.CRITERIA} for t in key}
    other = copy.deepcopy(good)
    mine = sorted(t for t in key if key[t]["arm"] == "shimmer")
    other[mine[0]]["e"]["answer"] = "no"
    good[mine[1]]["b"]["answer"] = other[mine[1]]["b"]["answer"] = "cannot tell"
    short = copy.deepcopy(good)
    short[mine[0]]["a"]["why"] = ""
    for name, value in (("a", good), ("b", other), ("c", short)):
        sim.write(Path(tmp) / (name + ".json"), value)
    a, b, c = (Path(tmp) / (n + ".json") for n in "abc")
    ok = ok and refused(sim.readings, s, a, c, says="leaves an answer") and refused(sim.readings, s, a, a)
    r = sim.readings(s, a, b)
    return (ok and r["arms"]["shimmer"]["e"] == {"yes": 2, "no": 0, "open": 1} and len(r["open"]) == 2
            and r["arms"]["shimmer"]["b"]["open"] == 1 and r["arms"]["bare model"]["e"]["yes"] == 3
            and r["same_answer"] == r["judged"] - 1)


def check_command_line(tmp):
    """The commands themselves, with a plain refusal and exit 2."""
    s = Path(tmp) / "cli"
    MODE.clear()
    with contextlib.redirect_stdout(io.StringIO()) as said:
        codes = [sim.main(["start", "--scenario", str(SCENARIO), "--session", str(s)])]
        codes += [sim.main(["take", "--session", str(s), "--run", str(model(s))]),
                  sim.main(["move", "--session", str(s), "--moves", "H2,L2"]), sim.main(["page", "--session", str(s)]),
                  sim.main(["move", "--session", str(s), "--moves", "H2"])]
    return codes == [0, 0, 0, 0, 2] and "refused: this turn's advice has not come yet" in said.getvalue()


CHECKS = [v for k, v in list(globals().items()) if k.startswith("check_")]


def main():
    def no_network(*_a, **_k):
        raise AssertionError("a check opened a network connection")
    socket.socket.connect = no_network
    bad = 0
    for check in CHECKS:
        with tempfile.TemporaryDirectory() as tmp:
            try:
                ok = check(tmp) is True
                why = ""
            except Exception as exc:
                ok, why = False, " (%s: %s)" % (type(exc).__name__, exc)
        bad += not ok
        print("%s %s%s" % ("PASS" if ok else "FAIL", check.__name__, why))
    print("%d of %d passed; torch loaded: %s" % (len(CHECKS) - bad, len(CHECKS), "torch" in sys.modules))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
