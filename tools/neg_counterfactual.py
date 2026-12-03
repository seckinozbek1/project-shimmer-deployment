#!/usr/bin/env python3
"""The counterfactual step of the negotiation game (issue #312, D-833, beta item 36), development items only.

The other parties' score tables and the acceptance rule go into one prompt, and the answer says why the offered
deal would be accepted. The step takes its model by injection (`explain(prompt) -> text or dict`); nothing here
calls one. Python computes everything the rules decide: each party's score, whether it accepts, whether the deal
is agreed under the declared rule, and the issues that carry each party's acceptance or shortfall. The model's
answer is a fixed grammar over declared ids (a party id, two labels, issue ids), never free text, and it is read
against those computations: a record keeps Python's figures apart from the model's, marked model-written and never
promoted. Off unless config/neg_counterfactual.json says `enabled`; a split other than the declared development
split is refused before a prompt is built. This step never reads a key file or a held set, and its result never
enters the advisor's score. Not a bound (sealed) file.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "neg_counterfactual.json"
SLOTS = {"template": ("{persona}", "{deal}", "{rule}", "{tables}", "{instructions}"),
         "rule_template": ("{required}", "{veto}")}
GAME_FIELDS = ("issues", "tables", "thresholds", "required", "veto")
MODEL_MARK = {"written_by": "model", "promoted": False, "scored_as_advice": False}
COMPUTED = {"written_by": "python", "provenance": "computed"}

CONSISTENT, WRONG_DECISION, NOT_GROUNDED, NO_REASON, NOT_ANSWERED = (
    "consistent", "wrong_decision", "reason_not_grounded", "no_reason", "not_answered")


def load_config(path=CONFIG_PATH):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    check_config(config)
    return config


def check_config(config):
    if type(config.get("enabled")) is not bool:
        raise ValueError("enabled is true or false")
    if not isinstance(config.get("split"), str) or not config["split"]:
        raise ValueError("the declared split is a name")
    if list(config.get("answers") or []) != ["yes", "no"]:
        raise ValueError("the accept answers are yes and no")
    for key, slots in SLOTS.items():
        text = str(config.get(key))
        for slot in slots:
            if text.count(slot) != 1:
                raise ValueError("%s holds %s once" % (key, slot))
    return config


def refuse_game(game):
    for field in GAME_FIELDS:
        if field not in (game or {}):
            raise ValueError("a game lacks %s" % field)


def deal_score(table, deal):
    return sum(table[issue][option] for issue, option in deal.items())


def acceptance(game, deal):
    """Python's reading of a deal under the game's own rule: every party's score and minimum, who accepts, and
    whether the deal is agreed (at least `required` accept and every `veto` party accepts)."""
    refuse_game(game)
    issues = [i["id"] for i in game["issues"]]
    if set(deal) != set(issues):
        raise ValueError("a deal holds one option for each issue")
    for issue in game["issues"]:
        if deal[issue["id"]] not in issue["options"]:
            raise ValueError("%s is not an option of %s" % (deal[issue["id"]], issue["id"]))
    scores = {p: deal_score(t, deal) for p, t in game["tables"].items()}
    accepting = sorted(p for p, s in scores.items() if s >= game["thresholds"][p])
    agreed = len(accepting) >= game["required"] and all(v in accepting for v in game["veto"])
    return {"scores": scores, "thresholds": dict(game["thresholds"]), "accepting": accepting, "agreed": agreed}


def carrying_issues(table, deal, accepts):
    """The issues that carry a party's answer, computed: for an accepting party those where the offered option
    scores above its lowest option, for a party that does not those where it scores below its best option."""
    out = []
    for issue, option in sorted(deal.items()):
        scores = table[issue].values()
        if table[issue][option] > min(scores) if accepts else table[issue][option] < max(scores):
            out.append(issue)
    return out


def computed_reading(game, persona, deal):
    """Per other party: accepts, score, minimum and the carrying issues; plus the agreement of the whole deal."""
    seen = acceptance(game, deal)
    parties = {}
    for p in sorted(game["tables"]):
        if p == persona:
            continue
        yes = p in seen["accepting"]
        parties[p] = dict(COMPUTED, accepts="yes" if yes else "no", score=seen["scores"][p],
                          minimum=seen["thresholds"][p], carrying=carrying_issues(game["tables"][p], deal, yes))
    return {"agreed": seen["agreed"], "parties": parties}


def rule_text(game, config):
    veto = ", ".join(sorted(game["veto"])) or config["veto_none"]
    return config["rule_template"].replace("{required}", str(game["required"])).replace("{veto}", veto)


def tables_text(game, persona):
    blocks = []
    for p in sorted(game["tables"]):
        if p == persona:
            continue
        rows = "\n".join("  - %s: %s" % (issue, ", ".join("%s %s" % (o, s) for o, s in sorted(opts.items())))
                         for issue, opts in sorted(game["tables"][p].items()))
        blocks.append("%s (minimum %s):\n%s" % (p, game["thresholds"][p], rows))
    return "\n".join(blocks)


def render(game, persona, deal, config):
    """The prompt: the persona, its offered deal, the acceptance rule and every other party's table."""
    acceptance(game, deal)
    offer = "\n".join("- %s: %s" % (i, o) for i, o in sorted(deal.items()))
    slots = {"{persona}": persona, "{deal}": offer, "{rule}": rule_text(game, config),
             "{tables}": tables_text(game, persona), "{instructions}": config["instructions"]}
    text = config["template"]
    for slot, value in slots.items():
        text = text.replace(slot, str(value))
    return text


def _object(reply):
    if isinstance(reply, dict):
        return reply
    text = str(reply or "").strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        return None
    try:
        value = json.loads(text[start:end + 1])
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def read_reply(reply, game, persona, config):
    """The reply read by its fixed grammar: {party: {accepts, because}} for the other parties only. An unknown
    party, a label outside the declared answers and an unknown issue id are dropped and counted, never guessed."""
    value = _object(reply)
    if value is None or not isinstance(value.get("parties"), list):
        return None
    others = {p for p in game["tables"] if p != persona}
    issues = {i["id"] for i in game["issues"]}
    read, dropped = {}, 0
    for entry in value["parties"]:
        if not isinstance(entry, dict) or entry.get("party") not in others or entry["party"] in read:
            dropped += 1
            continue
        accepts = entry.get("accepts")
        because = entry.get("because")
        ids = [b for b in because if isinstance(b, str) and b in issues] if isinstance(because, list) else []
        dropped += (len(because) - len(ids)) if isinstance(because, list) else 0
        read[entry["party"]] = {"accepts": accepts if accepts in config["answers"] else None,
                                "because": sorted(set(ids))}
    return {"parties": read, "dropped": dropped}


def verdict(read, computed):
    """One party's model answer against Python's reading: consistent only when the decision is the computed one
    and every named issue is among the computed carrying issues, with at least one named."""
    if read is None or read["accepts"] is None:
        return NOT_ANSWERED
    if read["accepts"] != computed["accepts"]:
        return WRONG_DECISION
    if not read["because"]:
        return NO_REASON
    return CONSISTENT if set(read["because"]) <= set(computed["carrying"]) else NOT_GROUNDED


def refuse_unless_development(config, split):
    if split != config["split"]:
        raise ValueError("the counterfactual step takes the %s split only, not %r" % (config["split"], split))


def run(game, persona, deal, explain=None, *, split, config=None):
    """The whole step. Off (nothing asked) unless the config enables it; refuses a split that is not the
    development split; with no `explain` callable only Python's reading is returned. Never raises on a model
    failure: a failed call is recorded as not answered."""
    config = config if config is not None else load_config()
    check_config(config)
    refuse_unless_development(config, split)
    if not config["enabled"]:
        return {"status": "off", "asked": False}
    if persona not in game.get("tables", {}):
        raise ValueError("the persona is a party of the game")
    computed = computed_reading(game, persona, deal)
    record = {"status": "computed_only" if explain is None else "asked", "asked": explain is not None,
              "persona": persona, "deal": dict(deal), "computed": computed, "model": None}
    if explain is None:
        return record
    prompt = render(game, persona, deal, config)
    try:
        reply = explain(prompt)
    except Exception as exc:  # noqa: BLE001 - a failed model call is a recorded outcome, never a crash
        record.update(status="call_failed", error=type(exc).__name__)
        return record
    read = read_reply(reply, game, persona, config)
    parties = (read or {}).get("parties") or {}
    record["model"] = dict(MODEL_MARK, dropped=(read or {}).get("dropped", 0), parties={
        p: dict(parties.get(p) or {"accepts": None, "because": []}, verdict=verdict(parties.get(p), c))
        for p, c in computed["parties"].items()})
    return record
