#!/usr/bin/env python3
"""The small live negotiation simulation (issue #373): the laptop's steps around the model's one pass a turn.

    py -3.12 -X utf8 tools/neg_simulation.py start   --scenario F --session S     the session folder and turn 1's prompts
    py -3.12 -X utf8 tools/neg_simulation.py stage   --session S --out D          the light path's staged folder of the turn
    py -3.12 -X utf8 tools/neg_simulation.py take    --session S --run PASS       the fetched pass folder becomes advice
    py -3.12 -X utf8 tools/neg_simulation.py move    --session S --moves H2,L4    the two sides' moves; then the next turn
    py -3.12 -X utf8 tools/neg_simulation.py page    --session S [--recorded R]   page.html, to open in a browser
    py -3.12 -X utf8 tools/neg_simulation.py packet  --session S                  the blind readers' packet (and its key)
    py -3.12 -X utf8 tools/neg_simulation.py readers --session S --a F --b F      the two readings set side by side

No step here calls a model, a provider or the network. A turn is one prompts file of one item (neg_advisor.build: the
bare model's group and Shimmer's, with its audit), run on the machine by the replay pass as every negotiation run was.
`take` reads the saved replies with neg_advisor.answers, then the quote gate and the composing rule (neg_quote_compose);
its one rule of its own runs last: an `accept` the composing put back on the advised party's red line is taken away
again, and counted. The next turn's item is made from declared moves only, never from a model's text. Every file of a
turn is written once and never over; a session lives outside the repository (neg_advisor.outside_repository).
The scenario holds all subject matter. Development only; the outcome is shown, never scored.
"""
from __future__ import annotations

import argparse
import calendar
import copy
import hashlib
import html
import json
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASELINES = ROOT / "benchmark" / "baselines"
for _p in (str(BASELINES), str(ROOT / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

SCENARIO_SCHEMA = "neg-sim-scenario-v1"
CONFIG = BASELINES / "neg_advisor_prompt_att3base_coherent.json"   # written reasons and a strategy line; in the tag
TAG = "v0.9-preview"
TAG_PATHS = ("benchmark/baselines/neg_advisor.py", "benchmark/baselines/neg_advisor_prompt_att3base_coherent.json",
             "benchmark/baselines/neg_position_block_links.json", "benchmark/baselines/neg_position_checks.py",
             "benchmark/baselines/neg_quote_gate.py", "benchmark/baselines/neg_quote_compose.py",
             "benchmark/baselines/quote_read.py", "scripts/shimmer_system.py", "scripts/neg_advice_assemble.py",
             "scripts/neg_advice_docx.py", "config/shimmer_system.json", "config/agent_registry.json")
STANCES = ("support", "oppose", "accept")
AGREEING = ("support", "accept")
PASS_NAME = "simulation"
CRITERIA = {
    "a": "A person can understand this advice.",
    "b": "It is logical and does not contradict itself.",
    "c": "It is real negotiating advice (what to do, why, what to give and hold), not a summary.",
    "d": "Each reason belongs to the proposal it is given for, and to the right side and passage.",
    "e": "The reasons are sound, given what this side wants and what is on record.",
}
ANSWERS = ("yes", "no", "cannot tell")


class Refused(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Refused(why)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def write(path, value):
    """A new file only: what a turn left is never written over."""
    text = value if isinstance(value, str) else json.dumps(value, indent=1, ensure_ascii=False) + "\n"
    with open(path, "x", encoding="utf-8", newline="\n") as f:
        f.write(text)


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def stamp(text):
    return calendar.timegm(time.strptime(text, "%Y-%m-%dT%H:%M:%SZ"))


def unlike_tag(run=subprocess.run):
    """The advice code that differs from the preview's tag; None when git cannot say."""
    got = run(["git", "-C", str(ROOT), "diff", "--name-only", TAG, "--", *TAG_PATHS], capture_output=True, text=True,
              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return got.stdout.split() if got.returncode == 0 else None


# ---- the scenario and the moves ------------------------------------------------------------------------------

def check_scenario(s):
    """Refuses a scenario the session could not play."""
    need(isinstance(s, dict) and s.get("schema") == SCENARIO_SCHEMA, "not a simulation scenario")
    item, turns = s.get("item") or {}, s.get("turns")
    need(type(turns) is int and 1 <= turns <= 3, "a session has one to three turns")
    need(isinstance(item, dict) and item.get("schema") == "neg-advisor-item-v1" and not item.get("game"), "not an advice item")
    need(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,40}", str(item.get("item_id"))) is not None, "the item id is not plain")
    need(type(item.get("round")) is int, "the item's round is not a number")
    parties = {p["id"] for p in item["parties"]}
    proposals = [p["id"] for a in item["articles"] for p in a["proposals"]]
    positions = {p["id"]: p for p in item["positions"]}
    need(item["persona"]["id"] in parties, "the advised side is not a party")
    need(proposals and len(set(proposals)) == len(proposals), "the proposals are missing or repeat")
    need(len(positions) == len(item["positions"]) and all(re.fullmatch(r"POS-\d+", k) for k in positions),
         "the positions' ids are not POS- numbers, each once")
    need(all(p["party"] in parties for p in positions.values()), "a position of an unknown party")
    need(all(isinstance(r, str) and positions.get(r, {}).get("party") == item["persona"]["id"]
             for r in item["persona"].get("red_lines") or []), "a red line is not a position of the advised side")
    moves, seen = s.get("moves") or [], set()
    for m in moves:
        need(m["id"] not in seen and re.fullmatch(r"[A-Za-z0-9]+", m["id"]), "a move id repeats or is not plain")
        seen.add(m["id"])
        need(m["party"] in parties and m["proposal"] in proposals and m["stance"] in STANCES
             and str(m["quote"]).strip(), "move %s names something the scenario does not hold" % m["id"])
    need({m["party"] for m in moves} == parties, "a side has no move")
    return s


def place_of(item, pid):
    """(article id, number) of a proposal, as the position records name it."""
    import neg_position_checks as npc
    return next((art, n) for p, art, n in npc.proposals_of(item) if p == pid)


def chosen(scenario, ids):
    by = {m["id"]: m for m in scenario["moves"]}
    need(ids and len(set(ids)) == len(ids) and all(i in by for i in ids), "a move that is not in the scenario, or twice")
    got = [by[i] for i in ids]
    need(len({(m["party"], m["proposal"]) for m in got}) == len(got), "one side moves twice on one proposal")
    return got


def next_item(scenario, item, ids):
    """The next turn's item: this one, one round on, with each chosen move as a position on record."""
    out = copy.deepcopy(item)
    top = max(int(p["id"].split("-")[1]) for p in item["positions"])
    for n, m in enumerate(chosen(scenario, ids), top + 1):
        art, number = place_of(item, m["proposal"])
        out["positions"].append({"id": "POS-%d" % n, "party": m["party"], "round": item["round"], "article": art,
                                 "proposal": number, "stance": m["stance"], "quote": m["quote"]})
    out.update(round=item["round"] + 1, previous_index=copy.deepcopy(item["round_index"]))
    return out


def where_they_stand(item):
    """[{proposal, parties: {party: latest stance}, agreed}]: counted from the moves, never read from words."""
    rows = []
    for pid in (p["id"] for a in item["articles"] for p in a["proposals"]):
        art, n = place_of(item, pid)
        latest = {p["id"]: None for p in item["parties"]}
        for pos in sorted(item["positions"], key=lambda p: p["round"]):     # stable: the later of one round wins
            if pos["article"] == art and pos.get("proposal") in (None, n):
                latest[pos["party"]] = pos.get("stance")
        rows.append({"proposal": pid, "parties": latest, "agreed": all(v in AGREEING for v in latest.values())})
    return rows


# ---- the session's turns -------------------------------------------------------------------------------------

def turn_dir(session, n):
    return Path(session) / ("turn_%d" % n)


def turns_of(session):
    out = []
    while turn_dir(session, len(out) + 1).is_dir():
        out.append(turn_dir(session, len(out) + 1))
    need(out, "no session there: start it first")
    return out


def open_turn(session, n, item, config):
    import neg_advisor as na
    folder = turn_dir(session, n)
    place = folder / "set" / "items" / item["item_id"]
    place.mkdir(parents=True)
    write(place / "item.json", item)
    na.build(folder / "set", "advice", ["b1", "system_advice"], folder / "prompts.json", config_path=config)
    write(folder / "asked.json", {"turn": n, "round": item["round"], "asked_utc": now(), "item_sha256": sha(item),
                                  "prompts_sha256": hashlib.sha256((folder / "prompts.json").read_bytes()).hexdigest()})
    return folder


def start(scenario_path, session, config=CONFIG, tag_check=unlike_tag):
    import neg_advisor as na
    scenario, session = check_scenario(read(scenario_path)), na.outside_repository(session)
    need(not session.exists(), "that session folder exists already")
    other = tag_check()
    need(other is not None, "git cannot say whether the advice code is the preview's (tag %s)" % TAG)
    need(not other, "the advice code is not the preview's (tag %s): %s" % (TAG, ", ".join(other)))
    session.mkdir(parents=True)
    write(session / "scenario.json", scenario)
    shutil.copyfile(config, session / "config.json")
    return open_turn(session, 1, scenario["item"], config)


def stage(session, out):
    """The staged folder light_run.item_list reads: one item, whose replay prompts are the turn's, byte for byte. The
    workload is a placeholder: the bare-model arm that carries the replay pass needs a document's name, never its text."""
    import neg_advisor as na
    folder, out = turns_of(session)[-1], na.outside_repository(out)
    need(not out.exists(), "the staged folder exists already")
    name = "sim_turn%d" % read(folder / "asked.json")["turn"]
    (out / name / "workload" / "context").mkdir(parents=True)
    (out / name / "b1").mkdir()
    write(out / name / "workload" / "context" / "placeholder.md", "# Placeholder\n\nNothing is reviewed here.\n")
    write(out / name / "workload" / "_review_targets.json",
          {"source": "operator", "targets": ["placeholder.md"], "grounding": [], "prior": []})
    write(out / name / "b1" / "items.json", {"items": [{"item_id": "placeholder", "document_id": "placeholder"}]})
    shutil.copyfile(folder / "prompts.json", out / name / "b1" / "replay_prompts.json")
    write(out / "passes.json", [{"name": PASS_NAME, "replay": True, "args": ["--paths", "sdpa"]}])
    return name


def missing(prompts, run):
    """What the pass should have left and did not, in plain words; empty when every reply was saved."""
    import neg_advisor as na
    import neg_position_checks as npc
    import reply_records
    m = read(run / na.MEASUREMENT_FILE)
    out = [] if m.get("complete") else ["the pass did not finish"]
    kept = {r.get("call_id"): r for where in (run, run / npc.RETRY_DIR)
            for r in reply_records.records(where / "audit" / "model_replies")}
    rows = {r["prompt_id"]: r for r in m.get("rows") or []}
    for pid in sorted({p["prompt_id"] for p in prompts["prompts"]} | set(rows)):
        row = rows.get(pid) or {"failure": "absent"}
        if row.get("failure"):
            out.append("prompt %s was not answered" % pid)
        elif not (kept.get(row.get("call_id")) or {}).get("backend_ok"):
            out.append("the saved reply of prompt %s is missing or failed" % pid)
    return out


def hold_red_lines(item, composed):
    """Takes an accept on the advised side's red line out of the composed advice; which. The preview's own check runs
    before the composing rule, which can put the bare model's accept back."""
    import neg_position_checks as npc
    red, held = npc.red_line_proposals(item), []
    for row in composed["rows"]:
        if row.get("composed"):
            for pid, entry in row["reply"]["proposals"].items():
                if pid in red and entry.get("stance") == "accept":
                    del entry["stance"]
                    held.append(pid)
            if isinstance(row.get("position_checks"), dict):
                row["position_checks"].setdefault("flags", []).extend({"rule": "red_line", "proposal": p} for p in held)
    return held


def counted(item, reply):
    """The entries of one side's advice: advised, not sure, no answer; a fault is possible when over half have none."""
    entries = (reply or {}).get("proposals") or {}
    said = [entries.get(p["id"], {}).get("stance") for a in item["articles"] for p in a["proposals"]]
    return {"proposals": len(said), "advised": sum(1 for s in said if s in ("accept", "reject", "counter")),
            "not_sure": said.count("not sure"), "no_answer": said.count(None),
            "reading_fault_possible": 2 * said.count(None) > len(said)}


def composed_row(folder):
    return next(r for r in read(folder / "composed.json")["rows"] if r.get("composed"))


def bare_reply(folder):
    return next(r for r in read(folder / "answers.json")["rows"] if r["group"] == "b1").get("reply") or {}


def take(session, run):
    import neg_advisor as na
    import neg_quote_compose
    folder, run = turns_of(session)[-1], Path(run)
    need(not (folder / "advice.json").exists(), "this turn's advice is already here")
    prompts = read(folder / "prompts.json")
    item = prompts["prompts"][0]["item"]
    need((run / na.MEASUREMENT_FILE).is_file(), "not a pass folder: no %s" % na.MEASUREMENT_FILE)
    gaps = missing(prompts, run)
    need(not gaps, "the pass is not whole: %s" % "; ".join(gaps))
    answers = na.answers(folder / "prompts.json", run)
    composed, counts = neg_quote_compose.compose(prompts, answers, answers)
    held = hold_red_lines(item, composed)
    measured, seconds = read(run / na.MEASUREMENT_FILE), {}
    for r in measured["rows"]:
        key = "bare model" if r["group"] == "b1" else "shimmer"
        seconds[key] = round(seconds.get(key, 0) + (r.get("seconds") or 0), 1)
    shutil.copytree(run, folder / "pass")          # every raw reply stays with the turn
    write(folder / "answers.json", answers)
    write(folder / "composed.json", composed)
    record = {"turn": read(folder / "asked.json")["turn"], "advised_utc": now(), "model_seconds": seconds,
              "models": measured.get("models"), "red_line_accepts_held": held, "quote_gate": counts["gate"],
              "labels": counts["labels"], "shimmer": counted(item, composed_row(folder)["reply"]),
              "bare_model": counted(item, bare_reply(folder))}
    # The preview's check fills quotes in before the gate reads them, so the gate's own count flatters: this one is of
    # the quotes the model itself wrote.
    rows, taken = advice_record(folder)
    record["own_quotes_found"] = sum(1 for p in rows["proposals"] if p["id"] not in taken and (p.get("gate") or {}).get("passed"))
    write(folder / "advice.json", record)
    return record


def move(session, ids):
    """Records the turn's moves and opens the next turn; whether there is one."""
    scenario, folders = read(Path(session) / "scenario.json"), turns_of(session)
    folder = folders[-1]
    need((folder / "advice.json").exists(), "this turn's advice has not come yet")
    need(not (folder / "moves.json").exists(), "this turn's moves are already made")
    item = read(folder / "prompts.json")["prompts"][0]["item"]
    after = next_item(scenario, item, ids)
    write(folder / "moves.json", {"moves": ids, "moved_utc": now(), "stand": where_they_stand(after)})
    if len(folders) < scenario["turns"]:
        open_turn(session, len(folders) + 1, after, Path(session) / "config.json")
    return len(folders) < scenario["turns"]


# ---- what is shown -------------------------------------------------------------------------------------------

def advice_record(folder):
    """The assembled advice of a turn (neg_advice_assemble: every line says who supplied it), and the proposals whose
    advice is the bare model's: there the bare model's own words stand with it, never Shimmer's beside its answer."""
    import neg_advice_assemble as asm
    prompts = read(folder / "prompts.json")
    prompt = next(p for p in prompts["prompts"] if p["group"] == "system_advice")
    row, bare, taken = composed_row(folder), bare_reply(folder), []
    for pid, e in row["reply"]["proposals"].items():
        if (e.get("from") or {}).get("stance") == "b1":
            keep = {k: e[k] for k in ("id", "conflict", "stance", "from", "quote_checked", "quote_gate",
                                      "not_checked_by_python") if k in e}
            own = (bare.get("proposals") or {}).get(pid) or {}
            row["reply"]["proposals"][pid] = dict(
                {k: own[k] for k in ("wording", "rationale", "basis", "basis_quote") if k in own},
                reasons=own.get("reasons") or [], **keep)
            (row.get("audit") or {}).pop(pid, None)
            taken.append(pid)
    raw = asm.raw_entries(asm.read_pass(folder / "pass"), prompt["prompt_id"])    # as the model wrote them
    record = asm.assemble(prompts["config"], prompt, row, raw=raw)
    for p in record["proposals"]:
        q = (p.get("entry") or {}).get("basis_quote")
        if p["id"] in taken and q:
            p["quote"] = {"text": q, "by": asm.BY_MODEL, "found_at": asm.found_at(q, prompt["item"])}
    return record, taken


CSS = """body{font:16px/1.5 system-ui,sans-serif;margin:0 auto;max-width:60rem;padding:1rem;color:#1b1f24;background:#fff}
.tag{display:inline-block;border:1px solid #57606a;border-radius:4px;padding:0 .4rem;font-size:.85rem}
section{border-top:2px solid #57606a;margin-top:2rem}.p{border-left:4px solid #8c959f;padding-left:.8rem;margin:1rem 0}
table{border-collapse:collapse}td,th{border:1px solid #8c959f;padding:.2rem .5rem;text-align:left}.s{color:#57606a;font-size:.9rem}"""


def _e(text):
    return html.escape(str(text))


def turn_html(folder, scenario, recorded):
    import neg_advice_assemble as asm
    asked, item = read(folder / "asked.json"), read(folder / "prompts.json")["prompts"][0]["item"]
    out = ["<section><h2>Turn %d</h2>" % asked["turn"]]
    if not (folder / "advice.json").exists():
        return "".join(out + ["<p>Waiting for the advice, asked at %s.</p></section>" % _e(asked["asked_utc"])])
    a = read(folder / "advice.json")
    out.append('<p class="tag">%s</p>' % ("recorded on %s, no model call now" % _e(a["advised_utc"][:10]) if recorded
                                          else "new in this session"))
    minutes = (stamp(a["advised_utc"]) - stamp(asked["asked_utc"])) / 60
    out.append('<p class="s">From asking to advice on the screen: %.0f minutes, starting the machine included. The models '
               "themselves: Shimmer %.0f seconds and the bare model %.0f; Shimmer's answer needs both.</p>" % (
                   minutes, a["model_seconds"].get("shimmer", 0), a["model_seconds"].get("bare model", 0)))
    for arm, n in (("Shimmer", a["shimmer"]), ("Bare model", a["bare_model"])):
        out.append('<p class="s">%s: advice on %d of %d proposals, not sure on %d, no answer on %d.%s</p>' % (
            arm, n["advised"], n["proposals"], n["not_sure"], n["no_answer"],
            " The answers may have been read wrongly." if n["reading_fault_possible"] else ""))
    out.append('<p class="s">Quotes Shimmer itself wrote that are in the text: %d of %d proposals.</p>' % (
        a["own_quotes_found"], a["shimmer"]["proposals"]))
    record, taken = advice_record(folder)
    head, lines = asm.strategy_lines(record)
    out.append("<h3>Shimmer's advice to %s: %s</h3><p>%s</p>" % (_e(item["persona"]["id"]), _e(head),
                                                                "<br>".join(map(_e, lines))))
    if record["strategy_names_withdrawn"]:
        out.append("<p><b>The strategy above names a proposal whose advice was taken back.</b></p>")
    for p in record["proposals"]:
        out.append('<div class="p"><h4>%s</h4>' % _e(p["id"]))
        if p["id"] in a["red_line_accepts_held"]:
            out.append("<p><b>Python took the advice to accept away: a red line of this side.</b></p>")
        elif p["id"] in taken:
            out.append("<p><b>Shimmer's quote was not found in the text, or it gave no answer: this is the bare model's "
                       "advice.</b></p>")
        out.append("<ul>%s</ul></div>" % "".join("<li>%s</li>" % _e(x.strip()) for x in asm.entry_lines(p)))
    out.append("".join("<p>%s</p>" % _e(x) for x in asm.closing_lines(record)))
    if (folder / "moves.json").exists():
        done = read(folder / "moves.json")
        by = {m["id"]: m for m in scenario["moves"]}
        out.append("<h3>What the two sides then said</h3><p class=\"s\">Chosen by a person from the scenario's list.</p><ul>")
        out += ["<li>%s, on %s: %s</li>" % (_e(by[i]["party"]), _e(by[i]["proposal"]), _e(by[i]["quote"])) for i in done["moves"]]
        names = [p["id"] for p in item["parties"]]
        out.append("</ul><h3>Where they stand</h3><table><tr><th>Proposal</th>%s<th>Agreed</th></tr>" % "".join(
            "<th>%s</th>" % _e(n) for n in names))
        out += ["<tr><td>%s</td>%s<td>%s</td></tr>" % (_e(r["proposal"]), "".join("<td>%s</td>" % _e(
            r["parties"][n] or "nothing said") for n in names), "yes" if r["agreed"] else "no") for r in done["stand"]]
        out.append("</table>")
    else:
        out.append("<h3>Moves to choose from</h3><ul>%s</ul>" % "".join("<li><b>%s</b> %s, on %s: %s</li>" % tuple(
            _e(m[k]) for k in ("id", "party", "proposal", "quote")) for m in scenario["moves"]))
    return "".join(out + ["</section>"])


def joined(session, recorded=None):
    """[(turn folder, whether recorded)]: the session's own turns, then a recorded session's, only while every turn
    asked the same and was answered with the same moves; a recording never follows another path."""
    live = turns_of(session)
    if recorded is None:
        return [(f, False) for f in live]
    need(all(sha(read(Path(session) / n)) == sha(read(Path(recorded) / n)) for n in ("scenario.json", "config.json")),
         "the recording is of another scenario or another setting")
    old = turns_of(recorded)
    done = [f for f in live if (f / "advice.json").exists()]
    need(done and len(old) > len(done), "nothing recorded after this session's turns")
    for mine, theirs in zip(done, old):
        need((mine / "moves.json").exists() and (theirs / "moves.json").exists(), "a turn has no moves yet")
        need(read(mine / "asked.json")["item_sha256"] == read(theirs / "asked.json")["item_sha256"]
             and sorted(read(mine / "moves.json")["moves"]) == sorted(read(theirs / "moves.json")["moves"]),
             "turn %s went another way in the recording: it cannot follow" % mine.name[-1])
    rest = old[len(done):]
    need(all((f / "advice.json").exists() for f in rest), "the recording is not whole")
    return [(f, False) for f in done] + [(f, True) for f in rest]


def page(session, recorded=None):
    """The whole session as one page that loads nothing. Written again at every call: a view, not a record."""
    scenario = read(Path(session) / "scenario.json")
    body = "".join(turn_html(f, scenario, rec) for f, rec in joined(session, recorded))
    text = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            "<title>Negotiation simulation</title><style>%s</style><h1>Negotiation simulation</h1>"
            "<p>Shimmer research preview 0.9.0 (quote-checked). The two sides are played by hand.</p>%s"
            '<footer class="s"><p>An invented scenario, played once. The outcome is shown, not measured. Shimmer '
            "(quote-checked) was chosen on test sets after their results were seen.</p></footer></html>") % (CSS, body)
    (Path(session) / "page.html").write_text(text, encoding="utf-8", newline="\n")
    return Path(session) / "page.html"


# ---- the two blind readers -----------------------------------------------------------------------------------

def neutral(reply, item):
    """One side's advice as plain lines, with no word on who wrote it or what Python checked."""
    out = ["Strategy: %s" % reply["strategy"]] if reply.get("strategy") else []
    for pid in (p["id"] for a in item["articles"] for p in a["proposals"]):
        e = (reply.get("proposals") or {}).get(pid) or {}
        out.append("%s: %s." % (pid, e.get("stance") or "no advice"))
        for key, name in (("wording", "Suggested wording"), ("rationale", "Reason"), ("basis_quote", "Quote")):
            if e.get(key):
                out.append("  %s: %s" % (name, e[key]))
        if e.get("reasons"):
            out.append("  Rests on: %s" % ", ".join(e["reasons"]))
    return out + ["Trade: give %s for %s." % (t["give"], t["get"]) for t in reply.get("trades") or []]


def packet(session, seed=20261210):
    """readers.json (what both readers get) and readers_key.json (which text is which; no reader gets it)."""
    folders = turns_of(session)
    need(all((f / "advice.json").exists() for f in folders), "a turn has no advice yet")
    texts = []
    for f in folders:
        # The bare model's prompt is the situation for both: Shimmer's own would say which text is which.
        ask = next(p for p in read(f / "prompts.json")["prompts"] if p["group"] == "b1")
        shown, _ = advice_record(f)
        mine = dict(composed_row(f)["reply"], proposals={p["id"]: p["entry"] for p in shown["proposals"] if p.get("entry")})
        texts += [(f.name, arm, ask["user"], neutral(reply, ask["item"]))
                  for arm, reply in (("shimmer", mine), ("bare model", bare_reply(f)))]
    random.Random(seed).shuffle(texts)
    given, key = [], {}
    for n, (turn, arm, situation, lines) in enumerate(texts, 1):
        key["T%02d" % n] = {"turn": turn, "arm": arm}
        given.append({"id": "T%02d" % n, "situation": situation, "advice": lines})
    write(Path(session) / "readers.json", {"criteria": CRITERIA, "answers": list(ANSWERS), "texts": given, "how": (
        "Read each text alone. For every criterion give an answer and one sentence why, as "
        '{"T01": {"a": {"answer": "yes", "why": "..."}, ...}, ...}. Answer "cannot tell" rather than guess.')})
    write(Path(session) / "readers_key.json", key)
    return len(given)


def readings(session, a, b):
    """The two readings side by side. Both yes is yes, both no is no; anything else is open, and goes to a person."""
    need(Path(a).resolve() != Path(b).resolve(), "two readers, two files")
    key, one, two = read(Path(session) / "readers_key.json"), read(a), read(b)
    for name, r in (("first", one), ("second", two)):
        need(sorted(r) == sorted(key), "the %s reading is not of these texts" % name)
        need(all(sorted(v) == sorted(CRITERIA) and all(x.get("answer") in ANSWERS and str(x.get("why") or "").strip()
                 for x in v.values()) for v in r.values()), "the %s reading leaves an answer or its reason out" % name)
    out, opened, same = {}, [], 0
    for t in sorted(key):
        row = out.setdefault(key[t]["arm"], {c: {"yes": 0, "no": 0, "open": 0} for c in CRITERIA})
        for c in CRITERIA:
            x, y = one[t][c]["answer"], two[t][c]["answer"]
            same += x == y
            end = x if x == y and x != "cannot tell" else "open"
            row[c][end] += 1
            if end == "open":
                opened.append({"text": t, "criterion": c, "first": one[t][c], "second": two[t][c]})
    result = {"arms": out, "judged": len(key) * len(CRITERIA), "same_answer": same, "open": opened}
    write(Path(session) / "readings.json", result)
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    sub = ap.add_subparsers(dest="what", required=True)
    for what, names in (("start", ("scenario", "session")), ("stage", ("session", "out")), ("take", ("session", "run")),
                        ("move", ("session", "moves")), ("page", ("session",)), ("packet", ("session",)),
                        ("readers", ("session", "a", "b"))):
        p = sub.add_parser(what, allow_abbrev=False)
        for n in names:
            p.add_argument("--" + n, required=True)
        if what == "page":
            p.add_argument("--recorded")
    a = ap.parse_args(argv)
    try:
        if a.what == "start":
            print("turn 1 is ready: %s" % (start(a.scenario, a.session) / "prompts.json"))
        elif a.what == "stage":
            print("staged: %s" % stage(a.session, a.out))
        elif a.what == "take":
            r = take(a.session, a.run)
            print(json.dumps({k: r[k] for k in ("turn", "shimmer", "bare_model", "red_line_accepts_held", "model_seconds")}))
        elif a.what == "move":
            more = move(a.session, [x for x in a.moves.split(",") if x])
            print("the next turn is ready" if more else "that was the last turn")
        elif a.what == "page":
            print(page(a.session, a.recorded))
        elif a.what == "packet":
            print("texts for the readers: %d" % packet(a.session))
        else:
            r = readings(a.session, a.a, a.b)
            print(json.dumps({"arms": r["arms"], "same_answer": r["same_answer"], "judged": r["judged"],
                              "open": len(r["open"])}))
    except (Refused, ValueError, OSError) as exc:
        print("refused: %s" % exc)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
