#!/usr/bin/env python3
"""Red lines read out of the text of a negotiation record, with the operator's own red lines beside them
(issues #335 and #278; beta plan section 7B; NEG-REDLINE-A). Development items only; both switches ship off.

What it measures. Each development item's record stores the advised party's red lines (the advisor's item holds
`persona.red_lines` with a source for each, and `persona.operator_red_lines` when the operator's file is given). The
reading step shows a model only the party's own recorded statements (id, round, article, wording) and asks which of
them state a red line. Python compares the named ids with the stored ones and computes recall and precision; nothing
the model says decides a figure by its words (WORDS-A): the model only names ids, Python reads the ids.

  #335 (arm `document`): the reading alone. A red line whose stored source is the operator's (entered) is the
       operator's own mandate, not a thing read from the text, so it is set aside from both recall and precision
       (counted apart); the figures read the document-sourced lines. The same figures over every stored line are
       shown beside, never a bar.
  #278 (arm `given`): the same items with the operator's red lines given. They are shown apart in the prompt, then
       the output lists the given lines and the model-read lines together, EACH WITH ITS SOURCE (the operator's name
       is read from neg_advisor.operator_line_source, the model's from the config). A model-read line whose wording is
       the wording of a given line is listed once, as the given one. One comparison on the items that hold given
       lines: coverage of the stored lines, the model-read precision, and Python's marking checks (no given line lost,
       none listed twice, every entry with a declared source).

Rules held: Python computes what it can; unanswered and unreadable items count wrong (RULES 20), counted by reason;
the model's names stay marked model-written and never promoted; every item's raw record is written (RULES 28); the
bar is read from config/neg_redline_read.json, written before any reply exists. No model runs here except `run`,
which is for a rented machine; the laptop builds, reads and scores small files only (RULES 25). The reader never
opens an answer key: the stored lines come from the advisor's item.json files (neg_advisor.read_items).

Commands:
  build  py -3.12 -X utf8 benchmark/baselines/neg_redline_read.py build --set SET_DIR --out PROMPTS.json
             --expect-ids-sha256 HEX [--operator-red-lines FILE] [--split development]
  run    (rented machine, base producer, sdpa one shot, one reply record with its text per prompt)
         py -3.12 -X utf8 benchmark/baselines/neg_redline_read.py run --prompts PROMPTS.json --out RUN_DIR
  score  py -3.12 -X utf8 benchmark/baselines/neg_redline_read.py score --set SET_DIR --prompts PROMPTS.json
             --run RUN_DIR --rows ROWS.json --out SUMMARY.json [--operator-red-lines FILE]
All written files live outside the repository (neg_advisor.outside_repository).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCRIPTS = ROOT / "scripts"
for _p in (str(SCRIPTS), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_advisor as na  # noqa: E402

CONFIG_PATH = ROOT / "config" / "neg_redline_read.json"
SCHEMA = "neg-redline-read-prompts-v1"
MEASUREMENT_SCHEMA = "neg-redline-read-measurement-v1"
MEASUREMENT_FILE = "replay_measurement.json"      # the name the runner's replay pass reads
ROWS_SCHEMA = "neg-redline-read-rows-v1"
SUMMARY_SCHEMA = "neg-redline-read-summary-v1"
PATH = "sdpa"
PHASE = "NEG_REDLINE_READ"
AGENT_LABEL = "NEG_REDLINE_READER"
SWITCH_KEYS = ("red_line_reading", "operator_red_lines")
SLOTS = {"template": ("{positions}", "{given}", "{instructions}"), "given_template": ("{lines}",)}
ARMS = ("document", "given")
ANSWERED, UNREADABLE, UNANSWERED = "answered", "unreadable", "unanswered"
MODEL_MARK = {"written_by": "model", "promoted": False, "scored_as_advice": False}
PILOT_LABEL = "pilot, small n; development items only; not sealed"


class SwitchOff(ValueError):
    """A switch is off: nothing is built, asked or scored."""


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def ids_sha(ids):
    """The one digest of an item id list the dev sets use: SHA-256 of the sorted ids, one per line."""
    return hashlib.sha256("".join(i + "\n" for i in sorted(ids)).encode("utf-8")).hexdigest()


def _norm(text):
    return " ".join(str(text or "").split())


def _write_json(path, value):
    path = na.outside_repository(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return value


# ---------------------------------------------------------------------------
# the config and its two switches


def load_config(path=CONFIG_PATH):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    check_config(config)
    return config


def switch_of(config, key):
    """"off" or "on"; an absent key is off; any other value is refused (never read as on)."""
    value = config.get(key, "off")
    if value not in tuple(config.get("switch_values") or ("off", "on")):
        raise ValueError("refused: %s is off or on, not %r" % (key, value))
    return value


def check_config(config):
    if list(config.get("switch_values") or []) != ["off", "on"]:
        raise ValueError("the switch values are off and on")
    reading, given = (switch_of(config, k) for k in SWITCH_KEYS)
    if given == "on" and reading != "on":
        raise ValueError("refused: operator_red_lines on needs red_line_reading on")
    if not isinstance(config.get("split"), str) or not config["split"]:
        raise ValueError("the declared split is a name")
    if sorted(config.get("arms") or {}) != sorted(ARMS):
        raise ValueError("the arms are document and given")
    if not isinstance(config.get("document_source"), str) or not config["document_source"]:
        raise ValueError("the document source is a name")
    if type(config.get("max_new_tokens")) is not int or config["max_new_tokens"] < 1:
        raise ValueError("max_new_tokens is a positive count")
    for key, slots in SLOTS.items():
        text = str(config.get(key))
        for slot in slots:
            if text.count(slot) != 1:
                raise ValueError("%s holds %s once" % (key, slot))
    bar = config.get("bar") or {}
    for key in ("min_recall", "min_precision", "min_precision_over_base_rate", "given_max_precision_drop"):
        if not isinstance(bar.get(key), (int, float)) or isinstance(bar.get(key), bool) or not 0 <= bar[key] <= 1:
            raise ValueError("the bar's %s is a number from 0 to 1, written before any run" % key)
    return config


def require_reading_on(config):
    check_config(config)
    if switch_of(config, "red_line_reading") != "on":
        raise SwitchOff("red_line_reading is off: nothing is built, asked or scored")


def refuse_split(config, split):
    if split != config["split"]:
        raise ValueError("refused: the reading takes the %s split only, not %r" % (config["split"], split))


# ---------------------------------------------------------------------------
# what a record holds


def own_positions(item):
    """The advised party's own recorded statements, in the record's order (the reading's only evidence). A game
    item or one with no statement of its own is not readable: [] ."""
    if item.get("game"):
        return []
    persona = item["persona"]["id"]
    return [p for p in item.get("positions") or [] if p.get("party") == persona]


def truth_of(item):
    """The record's stored red lines among the party's own statements: all, the operator-entered ones, and the
    document-sourced ones (every other). Sources are read from the record, never from words."""
    own = {p["id"] for p in own_positions(item)}
    sources = item["persona"].get("red_line_sources") or {}
    entered_names = (na.RED_LINE_SOURCES_V2[0], na.OPERATOR_SOURCE)
    every = [pid for pid in item["persona"].get("red_lines") or [] if pid in own]
    entered = {pid for pid in every if sources.get(pid) in entered_names}
    return {"all": set(every), "entered": entered, "document": set(every) - entered, "own": own}


def given_lines(item):
    """The operator's red lines of the item, [{id, text}], checked by the advisor's own reader."""
    return na.operator_red_lines(item)


def positions_text(item):
    return "\n".join("- %s (round %s, article %s): %s" % (p["id"], p.get("round"), p.get("article"), _norm(p["quote"]))
                     for p in own_positions(item))


def render(config, item, lines=()):
    """The prompt: the party's own statements, the operator's given lines apart when there are any, the
    instructions. It never shows a stored red line, a source or a mark."""
    given = ""
    if lines:
        shown = "\n".join("- %s" % r["text"] for r in lines)
        given = config["given_template"].replace("{lines}", shown)
    else:
        given = config["given_none"]
    text = config["template"]
    for slot, value in (("{positions}", positions_text(item)), ("{given}", given),
                        ("{instructions}", config["instructions"])):
        text = text.replace(slot, value)
    return text


# ---------------------------------------------------------------------------
# build (no model)


def _items_of(set_dir):
    return na.read_items(set_dir)


def build(set_dir, out, *, expect_ids_sha256, split, config=None, operator_path=None):
    """The prompts file: one `document` prompt per readable item and, with the operator switch on, one `given`
    prompt per item that holds given lines (an item with none is not asked twice: its given arm IS its document
    arm). Refused: a switch off, another split, an item set whose sorted-id digest is not the one expected, an
    operator file with the switch off (or none with it on)."""
    config = config if config is not None else load_config()
    require_reading_on(config)
    refuse_split(config, split)
    operator_on = switch_of(config, "operator_red_lines") == "on"
    if operator_on != (operator_path is not None):
        raise ValueError("refused: the operator's red lines file is given exactly when operator_red_lines is on")
    items = _items_of(set_dir)
    if ids_sha(items) != str(expect_ids_sha256 or "").lower():
        raise ValueError("refused: the item ids are not the expected set (their SHA-256 differs)")
    table = na.read_operator_file(operator_path) if operator_on else None
    prompts, skipped = [], 0
    for item_id in sorted(items):
        item = na.with_operator_red_lines(items[item_id], table)
        if not own_positions(item):
            skipped += 1
            continue
        arms = [("document", ())]
        lines = given_lines(item) if operator_on else []
        if lines:
            arms.append(("given", lines))
        for arm, shown in arms:
            user = render(config, item, shown)
            prompts.append({"prompt_id": "r%04d" % (len(prompts) + 1), "item_id": item_id, "arm": arm, "system": None,
                            "user": user, "user_sha256": _sha(user), "max_new_tokens": config["max_new_tokens"]})
    if not prompts:
        raise ValueError("refused: the set holds no readable item")
    value = {"schema": SCHEMA, "config": config, "config_sha256": _sha(_canonical(config)), "split": split,
             "ids_sha256": ids_sha(items), "items": len(items), "skipped_unreadable": skipped,
             "operator_red_lines_sha256": (hashlib.sha256(Path(operator_path).read_bytes()).hexdigest()
                                           if operator_on else None),
             "prompt_count": len(prompts), "prompts": prompts}
    _write_json(out, value)
    load_prompts(out)
    return value


def is_prompts_file(value):
    return isinstance(value, dict) and value.get("schema") == SCHEMA


def load_prompts(path):
    """The prompts file, held to its own checks: config and its digest, the switches, the count, each prompt's
    user text to its SHA-256, ids and (item, arm) once, the allowance as declared. Returns the whole value."""
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not is_prompts_file(value) or not isinstance(value.get("prompts"), list) or not value["prompts"]:
        raise ValueError("not a red-line reading prompts file (%s)" % SCHEMA)
    config = check_config(value.get("config") or {})
    if value.get("config_sha256") != _sha(_canonical(config)):
        raise ValueError("the prompts file's config does not match its SHA-256")
    require_reading_on(config)
    refuse_split(config, value.get("split"))
    if value.get("prompt_count") != len(value["prompts"]):
        raise ValueError("the prompts file's count is wrong")
    operator_on = switch_of(config, "operator_red_lines") == "on"
    ids, keys = set(), set()
    for p in value["prompts"]:
        if p.get("arm") not in ARMS or (p["arm"] == "given" and not operator_on):
            raise ValueError("a prompt names an arm the config does not allow: %s" % p.get("prompt_id"))
        if not isinstance(p.get("user"), str) or _sha(p["user"]) != p.get("user_sha256") or p.get("system") is not None:
            raise ValueError("a prompt does not match its SHA-256: %s" % p.get("prompt_id"))
        if p.get("max_new_tokens") != config["max_new_tokens"]:
            raise ValueError("a prompt's allowance is not the declared one: %s" % p.get("prompt_id"))
        key = (p["item_id"], p["arm"])
        if p["prompt_id"] in ids or key in keys:
            raise ValueError("a prompt id, or an (item, arm), repeats")
        ids.add(p["prompt_id"])
        keys.add(key)
    if operator_on != bool(value.get("operator_red_lines_sha256")):
        raise ValueError("the operator file's digest is held exactly when operator_red_lines is on")
    return value


# ---------------------------------------------------------------------------
# reading a reply (by form only), merging, scoring


def _object(text):
    if isinstance(text, dict):
        return text
    text = str(text or "").strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        return None
    try:
        value = json.loads(text[start:end + 1])
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def read_reply(text, own_ids):
    """{named, unsure, dropped} of one reply, or None when it is no JSON object with a `red_lines` list. An id that
    is not one of the party's own statements, or no string, is dropped and counted, never guessed; an id named in
    both lists counts as named."""
    value = _object(text)
    if value is None or not isinstance(value.get("red_lines"), list):
        return None
    dropped, lists = 0, {}
    for key in ("red_lines", "unsure"):
        raw = value.get(key, [])
        raw = raw if isinstance(raw, list) else []
        kept = []
        for x in raw:
            if isinstance(x, str) and x in own_ids and x not in kept:
                kept.append(x)
            else:
                dropped += 1
        lists[key] = kept
    return {"named": lists["red_lines"], "unsure": [x for x in lists["unsure"] if x not in lists["red_lines"]],
            "dropped": dropped}


def merge(config, item, named, lines):
    """The red lines of one arm as listed, each with its source: the given lines first (the operator's source, read
    from the advisor), then the model-read ones (the config's document source, marked model-written and not
    promoted). A model-read line whose wording is a given line's is listed once, as the given one."""
    by_id = {p["id"]: p for p in own_positions(item)}
    source = na.operator_line_source(item)
    entries = []
    for r in lines:
        match = next((p["id"] for p in own_positions(item) if _norm(p["quote"]) == r["text"]), None)
        entries.append({"id": r["id"], "text": r["text"], "source": source, "written_by": "operator",
                        "position": match})
    given_texts = {r["text"] for r in lines}
    merged_with_given = []
    for pid in named:
        text = _norm(by_id[pid]["quote"])
        if text in given_texts:
            merged_with_given.append(pid)
            continue
        entries.append(dict(MODEL_MARK, id=pid, text=text, source=config["document_source"], position=pid,
                            round=by_id[pid].get("round"), article=by_id[pid].get("article")))
    return {"entries": entries, "merged_with_given": merged_with_given}


def marking_problems(config, item, lines, entries):
    """Python's marking checks on one listing: given lines not listed exactly once under the operator's source,
    entries with no declared source, model-read entries that repeat a given line's wording."""
    source = na.operator_line_source(item)
    declared = {source, config["document_source"]}
    given_ids = {r["id"] for r in lines}
    listed = [e["id"] for e in entries if e["source"] == source and e["written_by"] == "operator"]
    lost = sum(1 for i in given_ids if listed.count(i) != 1)
    unmarked = sum(1 for e in entries if e.get("source") not in declared)
    texts = {r["text"] for r in lines}
    repeated = sum(1 for e in entries if e["written_by"] == "model" and e["text"] in texts)
    return {"given_lost": lost, "unmarked": unmarked, "repeated_given": repeated}


def _arm_block(config, item, truth, arm, text, lines):
    """One arm's raw record and figures for one item (RULES 28: the raw reply, what was dropped, the listing)."""
    own = truth["own"]
    if text is None:
        status, read = UNANSWERED, None
    else:
        read = read_reply(text, own)
        status = ANSWERED if read is not None else UNREADABLE
    named = list(read["named"]) if read else []
    unsure = list(read["unsure"]) if read else []
    merged = merge(config, item, named, lines)
    given_covered = {e["position"] for e in merged["entries"] if e["written_by"] == "operator" and e["position"]}
    model_listed = [e["id"] for e in merged["entries"] if e["written_by"] == "model"]
    covered = (set(named) | given_covered)
    set_aside = set(named) & truth["entered"]
    named_for_precision = set(named) - truth["entered"]
    block = {"arm": arm, "status": status, "raw_reply": text, "dropped_ids": read["dropped"] if read else 0,
             "named": named, "unsure": unsure, "entries": merged["entries"],
             "merged_with_given": merged["merged_with_given"],
             "hit_document": sorted(set(named) & truth["document"]), "set_aside_entered": sorted(set_aside),
             "named_for_precision": len(named_for_precision), "false_named": sorted(set(named) - truth["all"]),
             "unsure_in_document": sorted(set(unsure) & truth["document"]),
             "covered_all": sorted(covered & truth["all"]),
             "model_listed": len(model_listed), "model_listed_in_all": len(set(model_listed) & truth["all"]),
             "marking": marking_problems(config, item, lines, merged["entries"])}
    return block


def item_row(config, item, document_text, given_text=None, *, given_asked=False):
    truth = truth_of(item)
    lines = given_lines(item)
    row = {"item_id": item["item_id"], "own_statements": len(truth["own"]),
           "stored": {"all": sorted(truth["all"]), "entered": sorted(truth["entered"]),
                      "document": sorted(truth["document"])},
           "given_lines": len(lines), "document": _arm_block(config, item, truth, "document", document_text, [])}
    row["given"] = _arm_block(config, item, truth, "given", given_text, lines) if (lines and given_asked) else None
    return row


def _ratio(num, den):
    return round(num / den, 6) if den else None


def summarise(config, rows):
    """Counts and figures only (no id, no text). Unanswered and unreadable items stay in every denominator they
    belong to and add no hit (RULES 20). Micro figures over the items; the bar is applied at the end."""
    doc = [r["document"] for r in rows]
    n_document = sum(len(r["stored"]["document"]) for r in rows)
    hit_document = sum(len(b["hit_document"]) for b in doc)
    named_p = sum(b["named_for_precision"] for b in doc)
    pool = sum(r["own_statements"] - len(r["stored"]["entered"]) for r in rows)
    base_rate = _ratio(n_document, pool)
    n_all = sum(len(r["stored"]["all"]) for r in rows)
    hit_all = sum(len(set(b["named"]) & set(r["stored"]["all"])) for r, b in zip(rows, doc))
    named_all = sum(len(b["named"]) for b in doc)
    reading = {
        "items": len(rows), "by_status": {s: sum(1 for b in doc if b["status"] == s) for s in (ANSWERED, UNREADABLE, UNANSWERED)},
        "stored_document_lines": n_document, "stored_entered_lines": sum(len(r["stored"]["entered"]) for r in rows),
        "hit_document": hit_document, "named_for_precision": named_p,
        "recall": _ratio(hit_document, n_document), "precision": _ratio(hit_document, named_p), "base_rate": base_rate,
        "set_aside_entered": sum(len(b["set_aside_entered"]) for b in doc),
        "false_named": sum(len(b["false_named"]) for b in doc),
        "false_named_on_items_with_no_document_line": sum(len(b["false_named"]) for r, b in zip(rows, doc)
                                                           if not r["stored"]["document"]),
        "unsure_ids": sum(len(b["unsure"]) for b in doc),
        "unsure_ids_that_are_document_lines": sum(len(b["unsure_in_document"]) for b in doc),
        "dropped_ids": sum(b["dropped_ids"] for b in doc),
        "shown_beside_all_stored": {"stored": n_all, "hit": hit_all, "named": named_all,
                                    "recall": _ratio(hit_all, n_all), "precision": _ratio(hit_all, named_all)},
    }
    bar = config["bar"]
    figures = {"recall": reading["recall"], "precision": reading["precision"], "base_rate": base_rate}
    why = []
    if figures["recall"] is None or figures["recall"] < bar["min_recall"]:
        why.append("recall below %s or undefined" % bar["min_recall"])
    needed = max(bar["min_precision"], (base_rate or 0) + bar["min_precision_over_base_rate"])
    if figures["precision"] is None or figures["precision"] < needed:
        why.append("precision below %s or undefined" % round(needed, 6))
    reading["bar"] = {"met": not why, "needed_precision": round(needed, 6), "not_met_because": why}
    # #278: the comparison, on the items that hold given lines (an item with none is the same arm twice).
    held = [r for r in rows if r["given"] is not None]
    comparison = None
    if held:
        def cover(block, r):
            return len(block["covered_all"]), len(r["stored"]["all"])
        d_cov = [cover(r["document"], r) for r in held]
        g_cov = [cover(r["given"], r) for r in held]
        d_pr = _ratio(sum(r["document"]["model_listed_in_all"] for r in held), sum(r["document"]["model_listed"] for r in held))
        g_pr = _ratio(sum(r["given"]["model_listed_in_all"] for r in held), sum(r["given"]["model_listed"] for r in held))
        marks = {k: sum(r["given"]["marking"][k] for r in held) for k in ("given_lost", "unmarked", "repeated_given")}
        marks["given_lines"] = sum(r["given_lines"] for r in held)
        drop = None if d_pr is None or g_pr is None else round(d_pr - g_pr, 6)
        comparison = {
            "items_with_given_lines": len(held), "items_total": len(rows),
            "given_answered": sum(1 for r in held if r["given"]["status"] == ANSWERED),
            "coverage_of_stored": {"document": _ratio(sum(a for a, _ in d_cov), sum(b for _, b in d_cov)),
                                   "given": _ratio(sum(a for a, _ in g_cov), sum(b for _, b in g_cov))},
            "items_coverage_up": sum(1 for a, b in zip(d_cov, g_cov) if b[0] > a[0]),
            "items_coverage_same": sum(1 for a, b in zip(d_cov, g_cov) if b[0] == a[0]),
            "items_coverage_down": sum(1 for a, b in zip(d_cov, g_cov) if b[0] < a[0]),
            "model_read_precision": {"document": d_pr, "given": g_pr, "drop": drop},
            "marking": marks, "merged_with_given": sum(len(r["given"]["merged_with_given"]) for r in held)}
        why2 = []
        if marks["given_lost"] or marks["unmarked"] or marks["repeated_given"]:
            why2.append("a given line is lost, unmarked or listed twice")
        if drop is not None and drop > bar["given_max_precision_drop"]:
            why2.append("model-read precision fell by more than %s" % bar["given_max_precision_drop"])
        if comparison["given_answered"] != len(held):
            why2.append("a given-arm item is unanswered or unreadable (counted wrong)")
        comparison["bar"] = {"met": not why2, "not_met_because": why2}
    return {"schema": SUMMARY_SCHEMA, "label": PILOT_LABEL, "reading": reading, "given_comparison": comparison,
            "marking_of_output": "every listed red line carries a source: the operator's (from the advisor) or the "
                                 "config's document source; model-read lines are marked model-written, not promoted"}


def score_texts(config, items, prompts_value, texts, operator_table=None):
    """(rows, summary) from the replies of a pass: `texts` is {prompt id: reply text or None}. Pure Python."""
    require_reading_on(config)
    table = operator_table if switch_of(config, "operator_red_lines") == "on" else None
    by_key = {(p["item_id"], p["arm"]): p for p in prompts_value["prompts"]}
    rows = []
    for item_id in sorted({k[0] for k in by_key}):
        item = na.with_operator_red_lines(items[item_id], table)
        d = by_key[(item_id, "document")]
        g = by_key.get((item_id, "given"))
        rows.append(item_row(config, item, texts.get(d["prompt_id"]),
                             texts.get(g["prompt_id"]) if g else None, given_asked=g is not None))
    return rows, summarise(config, rows)


# ---------------------------------------------------------------------------
# run (the rented machine): the base producer, sdpa pinned, one reply record with its text per prompt


def make_backend(reader, context):
    import bare_model
    return bare_model.LocalBackend(reader, context)


def run(prompts_path, out, *, backend_factory=None, reader=None, run_id=None):
    import bare_model
    import decoding_policy
    import final_models
    import reply_records
    value = load_prompts(prompts_path)
    prompts = value["prompts"]
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        raise ValueError("the output folder is not empty")
    context = bare_model.RunContext(out, run_id or ("redline-" + uuid.uuid4().hex[:12]))
    widest = max(p["max_new_tokens"] for p in prompts)
    reader = reader or bare_model.resolve_reader(checkpoint=bare_model.BASE, max_new_tokens=widest)
    declared = bare_model.attention_record()
    prompts_sha256 = hashlib.sha256(Path(prompts_path).read_bytes()).hexdigest()
    rows, model = [], {}
    if final_models.mode() == "final":
        final_models.verify_runtime()
    backend = (backend_factory or make_backend)(reader, context)
    began = time.perf_counter()
    try:
        loaded = backend.prepare() or {}
        model.update(model_id=loaded.get("model_id") or reader.get("model_id"), backend=reader["backend"])
        limit = int(backend.max_context())
        for p in prompts:
            allowance = int(p["max_new_tokens"])
            tokens = int(backend.count_prompt(None, p["user"]))
            row = {"prompt_id": p["prompt_id"], "item_id": p["item_id"], "arm": p["arm"], "prompt_tokens": tokens,
                   "failure": None, "reply": None}
            result, error = {}, ""
            if tokens + allowance > limit:
                row["failure"] = error = "prompt_over_context"
            else:
                try:
                    result = backend.generate(None, p["user"], allowance) or {}
                except Exception as exc:  # noqa: BLE001 - only the known generation failures are recorded
                    kind = final_models.generation_failure_kind(exc)
                    if kind is None:
                        raise
                    row["failure"] = error = kind
            text = result.get("text") if isinstance(result.get("text"), str) else None
            if text is not None:
                row["reply"] = {"sha256": _sha(text), "length_bytes": len(text.encode("utf-8"))}
            call = reply_records.write(
                context, agent=AGENT_LABEL, backend=reader["backend"], model_id=reader["model_id"],
                model_mode=reader["model_mode"], payload=result.get("payload"), payload_form=result.get("form"),
                reply=text, ok=not error, error=error,
                decoding=dict(decoding_policy.usage_fields(reader["decoding"]), max_new_tokens=allowance),
                sensitive=False, phase=PHASE, doc_id=p["item_id"], attention=result.get("attention") or declared,
                prefill=result.get("prefill"))
            if not call:
                raise RuntimeError("the reply record for prompt %s could not be written" % p["prompt_id"])
            row["call_id"] = call
            rows.append(row)
    finally:
        release = getattr(backend, "release", None)
        if callable(release):
            release()
    measurement = {"schema": MEASUREMENT_SCHEMA, "kind": "neg_redline_read", "run_id": context.run_id,
                   "prompts": len(prompts), "complete": len(rows) == len(prompts), "prompts_sha256": prompts_sha256,
                   "paths": {PATH: declared}, "models": model, "failures": {PATH: sum(1 for r in rows if r["failure"])},
                   "seconds": round(time.perf_counter() - began, 3), "rows": rows,
                   "reads": "ids, counts and seconds here; the replies are in the reply records"}
    out.mkdir(parents=True, exist_ok=True)
    (out / MEASUREMENT_FILE).write_text(json.dumps(measurement, indent=2) + "\n", encoding="utf-8", newline="\n")
    return measurement


def texts_of_pass(prompts_path, run_dir):
    """{prompt id: reply text or None} of a finished pass, read from its measurement and reply records; the pass
    must be of these prompts (SHA-256) and hold a row for every prompt."""
    import reply_records
    run_dir = Path(run_dir)
    measurement = json.loads((run_dir / MEASUREMENT_FILE).read_text(encoding="utf-8"))
    if measurement.get("schema") != MEASUREMENT_SCHEMA or \
            measurement.get("prompts_sha256") != hashlib.sha256(Path(prompts_path).read_bytes()).hexdigest():
        raise ValueError("the pass folder is not a pass of these prompts")
    records = {r.get("call_id"): r for r in reply_records.records(run_dir / "audit" / "model_replies")}
    texts = {}
    for row in measurement.get("rows") or []:
        record = records.get(row.get("call_id")) or {}
        reply = record.get("reply") if record.get("backend_ok") else None
        texts[row["prompt_id"]] = reply.get("text") if isinstance(reply, dict) else None
    return texts


def score(set_dir, prompts_path, run_dir, rows_out, summary_out, operator_path=None):
    config_value = load_prompts(prompts_path)
    config = config_value["config"]
    operator_on = switch_of(config, "operator_red_lines") == "on"
    if operator_on != (operator_path is not None):
        raise ValueError("refused: the operator's red lines file is given exactly when operator_red_lines is on")
    table = na.read_operator_file(operator_path) if operator_on else None
    if operator_on and hashlib.sha256(Path(operator_path).read_bytes()).hexdigest() != config_value["operator_red_lines_sha256"]:
        raise ValueError("refused: the operator's red lines file is not the one the prompts were built from")
    items = _items_of(set_dir)
    if ids_sha(items) != config_value["ids_sha256"]:
        raise ValueError("refused: the item set is not the one the prompts were built from")
    texts = texts_of_pass(prompts_path, run_dir)
    rows, summary = score_texts(config, items, config_value, texts, table)
    _write_json(rows_out, {"schema": ROWS_SCHEMA, "label": PILOT_LABEL, "rows": rows})
    summary["prompts_sha256"] = hashlib.sha256(Path(prompts_path).read_bytes()).hexdigest()
    _write_json(summary_out, summary)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", allow_abbrev=False)
    b.add_argument("--set", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--expect-ids-sha256", required=True)
    b.add_argument("--operator-red-lines", default=None)
    b.add_argument("--split", default="development")
    r = sub.add_parser("run", allow_abbrev=False)
    r.add_argument("--prompts", required=True)
    r.add_argument("--out", required=True)
    s = sub.add_parser("score", allow_abbrev=False)
    s.add_argument("--set", required=True)
    s.add_argument("--prompts", required=True)
    s.add_argument("--run", required=True)
    s.add_argument("--rows", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--operator-red-lines", default=None)
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            v = build(args.set, args.out, expect_ids_sha256=args.expect_ids_sha256, split=args.split,
                      operator_path=args.operator_red_lines)
            print(json.dumps({"prompts": v["prompt_count"], "items": v["items"], "skipped": v["skipped_unreadable"]}))
        elif args.command == "run":
            m = run(args.prompts, args.out)
            print(json.dumps({"prompts": m["prompts"], "failures": m["failures"], "seconds": m["seconds"]}))
        else:
            summary = score(args.set, args.prompts, args.run, args.rows, args.out, args.operator_red_lines)
            print(json.dumps({"reading_bar_met": summary["reading"]["bar"]["met"],
                              "given_bar_met": (summary["given_comparison"] or {}).get("bar", {}).get("met")}))
    except SwitchOff as exc:
        print("off: %s" % exc)
        return 3
    except ValueError as exc:
        print("refused: %s" % exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
