#!/usr/bin/env python3
"""The laptop side of the synthetic generator's sealed pass (D-955, NEG-SYNTH-A; the 24-item OLMo generation trial).

The pass itself is benchmark/baselines/neg_synth_gen_pass.py, run on the instance from the sealed cache. This tool
renders what it asks and reads what it returns, on the laptop, on the label pass's pattern (tools/neg_synth_label.py):

    build-pass --prereg docs/loop/stages/BETA_PREREG.md --out <work>/gen_pass_prompts.json [--set gen_trial_1]
               [--keys <card folder>] [--count N] [--stage all|first|rest]
    read-pass  --prompts <work>/gen_pass_prompts.json --evidence <fetched collected_evidence.tar.gz or folder>
               --out <work>/gen_read --record <work>/GENERATION_gen_trial_1.json
    rate       --read <work>/gen_read [--set gen_trial_1] [--keys <card folder>] [--out <rate.json>]
    measure    --read <work>/gen_read [--read <more>] [--out <measure.json>]     (a small-call pass, D-999)

`build-pass` reads the trial set's cards where role S keeps them (the tool finds the folder from the set name,
D-716), takes the first `count` in seed order (default the set's target) and renders each brief from the card's
STRUCTURE alone (neg_synth.brief_of; no stance, fate, red-line mark, persona, key or seed), so the generator never
sees a label. The prompts file names the pre-registration by its SHA-256; the first generation launch names it or is
refused (BETA_PREREG.md section 7). `read-pass` holds every saved reply to the digest the pass recorded and writes,
per item, the two files `neg_synth.py assemble` reads (`<item id>.prompt.md`, `<item id>.reply.txt`) and one
GENERATION record with the family, the live model id and the decoding to give assemble. `rate` runs the validator
over the first generation of each item (regeneration 0), without writing a build, and prints the first-pass rate
beside the pre-registered threshold: counts by reason only, never an item id or a text.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import neg_synth as ns  # noqa: E402
import neg_synth_label as nsl  # noqa: E402  (the evidence reader)
import neg_synth_small as nss  # noqa: E402  (D-999: the call mode)
import neg_synth_gen_pass as gp  # noqa: E402  (benchmark/baselines, on the path through neg_synth)

RECORD_SCHEMA = "neg-synth-generation-record-v1"
RATE_SCHEMA = "neg-synth-first-pass-rate-v1"
PROMPT_SUFFIX, REPLY_SUFFIX = ".prompt.md", ".reply.txt"
FIRST_SUFFIX = ".first.json"
RECORD_NAME = "GENERATION.json"
SMALL_RECORD_SCHEMA = "neg-synth-generation-record-small-v1"
MEASURE_SCHEMA = "neg-synth-small-call-measures-v1"
# The pre-registered smoke (docs/loop/stages/GEN_SMOKE_PREREG_20261126.md, "Stop rule"): written before any run.
SMOKE_ITEMS = 6
FIELD_FLOOR = Fraction(4, 5)   # a field-level first pass under 0.80 ends OLMo-2 for this beta
ITEMS_MIN = 3                  # fewer than 3 of 6 items assembled after one retry per field ends it too
RETRY_MAX = 1                  # "at most one retry per field"


def _file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _lf_sha(path):
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def trial_set(cfg, name=None):
    """The one declared generation trial set (ns.check_trial); another set name is refused."""
    s = ns.check_trial(cfg, ns.check_split(cfg))
    if s is None:
        raise ValueError("refused: no generation trial is declared")
    if name is not None and name != s["name"]:
        raise ValueError("refused: %s is not the declared generation trial" % name)
    return s


def with_call_mode(cfg, call_mode=None):
    """The config the build reads: the declared one, or a copy whose generation.call_mode is `call_mode` (a build-pass
    option; the default stays what config/neg_synth.json declares). Another value refuses."""
    if call_mode is None:
        return cfg
    nss.call_mode({"generation": {"call_mode": call_mode}})
    cfg = copy.deepcopy(cfg)
    cfg["generation"]["call_mode"] = call_mode
    return cfg


def in_stage(stage, position):
    """Whether the item at this 1-based position of the draw belongs to the stage's prompts file."""
    return not (stage == "first" and position != 1 or stage == "rest" and position == 1)


def build_pass(cards, prereg_path, out, cfg, count=None, stage=None, call_mode=None):
    """The generation prompts file: the trial set's first `count` cards in seed order, each brief rendered from
    its structure alone. Fewer cards than asked refuse; so does a card of another set or a count above the draw.
    Under generation.call_mode small_calls the file also carries the small-call block (D-999): the template and its
    limits, the validator's config slice and one structure-only card view per item, and each prompt is the item's
    first small-call prompt; `stage` ("all", "first" or "rest") is that block's default stage, and a file built for
    "first" holds only item 1, one for "rest" only items 2 to `count` (prompt ids keep their position in the whole
    draw), so a bundle that seals one prompts file seals only its own items. `call_mode` ("small_calls" or "single")
    overrides generation.call_mode for this build alone; the block records the mode it was built in. In "single" mode
    the file is the one-prompt file, unchanged, and a stage is refused."""
    cfg = with_call_mode(cfg, call_mode)
    s = trial_set(cfg)
    small_mode = nss.call_mode(cfg) == "small_calls"
    if stage is not None and (not small_mode or stage not in gp.STAGES):
        raise ValueError("refused: a stage is one of %s and only for generation.call_mode small_calls"
                         % ", ".join(gp.STAGES))
    count = s["target"] if count is None else count
    if type(count) is not int or not 1 <= count <= s["drawn"]:
        raise ValueError("refused: the count is a whole number up to the set's draw")
    if any(c.get("set") != s["name"] for c in cards):
        raise ValueError("refused: a card of another set is in the card folder")
    ordered = sorted(cards, key=lambda c: c["seed"])
    if len(ordered) < count:
        raise ValueError("refused: the card folder holds fewer cards than the count asked")
    gen = ns.load_generator(cfg)
    small = nss.load_small(cfg) if small_mode else None
    prompts, views = [], []
    for n, card in enumerate(ordered[:count], 1):
        if not in_stage(stage, n):
            continue
        if small_mode:
            card_view = nss.structure_view(card)
            view = ns.brief_view(card_view)
            if view != ns.brief_view(card):
                raise ValueError("refused: the structure-only card view differs from the card's brief view")
            text = nss.prompt_of("titles", small, cfg, setting=view["subject"], count=len(view["titles"]))
            views.append({"prompt_id": "%s-%05d" % (s["name"], n), "card_view": card_view})
        else:
            text = ns.brief_of(card, cfg, gen)
        prompts.append({"prompt_id": "%s-%05d" % (s["name"], n), "set": s["name"], "item_id": card["item_id"],
                        "prompt": text, "prompt_sha256": gp._sha(text), "regeneration": 0})
    g = cfg["generation"]
    block = {"family": g["generator_family"], "candidates": list(g["generator_candidates"]),
             "terms_required": g["generator_terms_required"],
             "families_never_generator": list(g["families_never_generator"]),
             "decoding": {k: g["decoding"][k] for k in ("policy_from", "max_new_tokens")}}
    target = ns.na.outside_repository(out)
    if small_mode:
        sc = g["small_calls"]
        if not prompts:
            raise ValueError("refused: the stage %s holds no item of a draw of %d" % (stage, count))
        extra = {"schema": gp.SMALL_SCHEMA, "stage": stage or "all", "call_mode": "small_calls", "template": gp.template_for_file(small),
                 "retries_per_field": small["retries_per_field"],
                 "validator_cfg": gp.validator_cfg_for_file(cfg), "items": views}
        return gp.write_file(target, block, s["name"], _lf_sha(prereg_path), _lf_sha(ROOT / sc["template"]), prompts,
                             extra)
    return gp.write_file(target, block, s["name"], _lf_sha(prereg_path), _lf_sha(ROOT / g["template"]), prompts)


def cards_digest(paths):
    """SHA-256 over card files, each as name, NUL, file SHA-256, newline in name order (the launch folder's own
    digest of the card folder, so a subset and the folder compare); neither a name nor a byte is printed."""
    h = hashlib.sha256()
    for q in sorted(paths, key=lambda q: q.name):
        h.update(q.name.encode("utf-8") + bytes([0]) + _file_sha(q).encode("ascii") + bytes([10]))
    return h.hexdigest()


def _find_measurement(evidence, prompts_path):
    """(path, measurement) of the one generation pass in the evidence that asked this prompts file."""
    digest = _file_sha(prompts_path)
    found = []
    for name in evidence.names:
        if name.endswith("/" + gp.MEASUREMENT_FILE) or name == gp.MEASUREMENT_FILE:
            try:
                m = json.loads(evidence.read(name))
            except ValueError:
                continue
            if isinstance(m, dict) and m.get("schema") == gp.MEASUREMENT_SCHEMA:
                found.append((name, m))
    if len(found) != 1:
        raise ValueError("refused: the evidence holds %d generation measurements, not one" % len(found))
    name, m = found[0]
    if m["prompts_file_sha256"] != digest:
        raise ValueError("refused: the evidence's generation pass asked another prompts file")
    return name, m


def pass_replies(evidence, prompts_path):
    """(measurement, {prompt_id: reply text}) of the one generation pass in the evidence that asked this prompts
    file: every row's reply held to the SHA-256 the pass recorded, one ok record per prompt, no other record."""
    name, m = _find_measurement(evidence, prompts_path)
    folder = name[: -len(gp.MEASUREMENT_FILE)] + "audit/model_replies/"
    records = {}
    for rec_name in sorted(n for n in evidence.names if n.startswith(folder) and n.endswith(".json")):
        r = json.loads(evidence.read(rec_name))
        if r.get("doc_id") in records or not r.get("backend_ok") or (r.get("reply") or {}).get("text") is None:
            raise ValueError("refused: a prompt has two records, or a record is not a saved reply")
        records[r["doc_id"]] = r
    rows = {row["prompt_id"]: row for row in m["rows"]}
    if set(records) != set(rows) or len(rows) != m["prompts"]:
        raise ValueError("refused: the reply records are not one per prompt")
    replies = {}
    for pid, row in rows.items():
        text = records[pid]["reply"]["text"]
        if gp._sha(text) != row["reply_sha256"] or records[pid]["call_id"] != row["call_id"]:
            raise ValueError("refused: a saved reply differs from the digest its pass recorded")
        replies[pid] = text
    return m, replies


def read_pass(prompts_path, evidence_path, out_dir, cards_sha256=None):
    """The folder `neg_synth.py assemble` reads from, and the generation record: per item the exact brief and the
    saved reply, bytes as the pass recorded them. An output folder that exists refuses (nothing is overwritten).
    `cards_sha256` (the build summary's folder_cards_sha256) is written into a small-call record, so `measure` can
    hold the folders it pools to one card folder."""
    if cards_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", str(cards_sha256)):
        raise ValueError("refused: the card folder digest is a SHA-256")
    value = gp.read_file(prompts_path)
    prompts = gp.check_file(value)
    out = ns.na.outside_repository(out_dir)
    if out.exists():
        raise ValueError("refused: %s exists already (nothing is overwritten)" % out.name)
    if gp.SMALL_KEY in value:
        return _read_small(value, prompts, prompts_path, evidence_path, out, cards_sha256)
    m, replies = pass_replies(nsl.Evidence(evidence_path), prompts_path)
    if m["prereg_sha256"] != value["prereg_sha256"] or m["set"] != value["set"]:
        raise ValueError("refused: the pass records another pre-registration or set than its prompts file")
    out.mkdir(parents=True)
    items = []
    for p in prompts:
        (out / (p["item_id"] + PROMPT_SUFFIX)).write_bytes(p["prompt"].encode("utf-8"))
        (out / (p["item_id"] + REPLY_SUFFIX)).write_bytes(replies[p["prompt_id"]].encode("utf-8"))
        row = next(r for r in m["rows"] if r["prompt_id"] == p["prompt_id"])
        items.append({"item_id": p["item_id"], "regeneration": p["regeneration"], "at_allowance": row["at_allowance"]})
    decoding = dict(m["decoding"]["kwargs"], max_new_tokens=m["decoding"]["max_new_tokens"],
                    policy_status=m["decoding"]["status"], policy_source=m["decoding"]["source"],
                    policy_sha256=m["decoding"]["sha256"])
    record = {"schema": RECORD_SCHEMA, "set": value["set"], "trial": True, "family": value["generator"]["family"],
              "model_id": m["model_id"], "revision": m["revision"], "decoding": decoding,
              "assemble": {"generator_family": value["generator"]["family"], "model_id": m["model_id"],
                           "decoding": json.dumps(decoding, sort_keys=True)},
              "template_sha256": value["template_sha256"], "prereg_sha256": value["prereg_sha256"],
              "prompts_file_sha256": m["prompts_file_sha256"], "items": items,
              "at_allowance": sum(1 for i in items if i["at_allowance"]),
              "read_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    ns._write_json(out / RECORD_NAME, record)
    return record


# ---------------------------------------------------------------------------
# a small-call pass (D-999): every call's reply record held to its digest, the assembled reply rebuilt per item


def check_digest(text, want, what):
    """A saved reply must hash to the SHA-256 the pass recorded for it."""
    if gp._sha(text) != want:
        raise ValueError("refused: a saved %s differs from the digest its pass recorded" % what)


def small_pass(evidence, prompts_path):
    """(measurement, {prompt_id: [call rows in order]}, {call_id: reply record}) of the one small-call pass in the
    evidence: one ok record per call that was made (the audit rows included), none other, each reply held to the
    digest the pass wrote for that call and to the record's own digest."""
    name, m = _find_measurement(evidence, prompts_path)
    if m.get("mode") != "small_calls" or not isinstance(m.get("calls"), list):
        raise ValueError("refused: the evidence's generation pass is not a small-call pass")
    folder = name[: -len(gp.MEASUREMENT_FILE)] + "audit/model_replies/"
    records = {}
    for rec_name in sorted(n for n in evidence.names if n.startswith(folder) and n.endswith(".json")):
        r = json.loads(evidence.read(rec_name))
        if r.get("call_id") in records or not r.get("backend_ok") or (r.get("reply") or {}).get("text") is None:
            raise ValueError("refused: a call has two records, or a record is not a saved reply")
        records[r["call_id"]] = r
    made = [c for c in m["calls"] if not c["refused"]]
    if set(records) != {c["call_id"] for c in made} or len(records) != len(made):
        raise ValueError("refused: the reply records are not one per call made")
    audit = [r for r in m["rows"] if r.get("form") == "audit"]
    firsts = {r["call_id"] for r in m["rows"] if not r.get("form")}
    if m["derived"] != len(audit) or {r["call_id"] for r in audit} != {c["call_id"] for c in made} - firsts \
            or any(next(c for c in made if c["call_id"] == r["call_id"])["kind"] != r["kind"] for r in audit):
        raise ValueError("refused: the audit rows are not the calls after each item's first")
    for c in made:
        rec = records[c["call_id"]]
        check_digest(rec["reply"]["text"], c["reply_sha256"], "call reply")
        check_digest(rec["reply"]["text"], rec["reply"]["sha256"], "call reply")
    by_prompt = {}
    for c in m["calls"]:
        by_prompt.setdefault(c["prompt_id"], []).append(c)
    return m, by_prompt, records


class _Replay:
    """The model of a replay: it answers each call with the reply the pass saved for it, in order, and refuses a
    call whose prompt, allowance or token count is not the one recorded. Used as generate and as engine."""

    def __init__(self, calls, records):
        self.calls, self.records, self.pos, self.cur = calls, records, 0, None

    def count(self, prompt, seed=""):
        if self.pos >= len(self.calls):
            raise ValueError("refused: the replay asks for more calls than the pass made")
        self.cur, self.pos = self.calls[self.pos], self.pos + 1
        return self.cur["prompt_tokens"]

    def __call__(self, prompt, seed="", max_new_tokens=None):
        c = self.cur
        if c is None or c["refused"] or c["allowance"] != max_new_tokens:
            raise ValueError("refused: the replay's call is not the one the pass made")
        rec = self.records[c["call_id"]]
        if rec["payload"]["sha256"] != gp._sha(prompt):
            raise ValueError("refused: a replayed prompt differs from the one the pass recorded")
        return {"reply": rec["reply"]["text"], "new_tokens": c["new_tokens"]}


CALL_KEYS = ("kind", "prompt_tokens", "new_tokens", "at_allowance", "retry", "refused", "example_copy")
FIRST_MARKS = ("refresh", "first_writing")   # D-1082 round 2: carried only when present, so a v1 log is unchanged


def _call_row(entry):
    """One call as the pass logs it, absent flags read as false and an absent copy count as zero."""
    return tuple(entry.get(k) if k in ("kind", "prompt_tokens", "new_tokens") else
                 int(entry.get(k) or 0) if k == "example_copy" else bool(entry.get(k)) for k in CALL_KEYS)


def call_of(entry, item_id):
    """One logged call as the read folder keeps it: the CALL_KEYS row, the item, and the first-writing marks only
    when set (a v1 log carries none)."""
    return dict(zip(CALL_KEYS, _call_row(entry)), item_id=item_id, **{k: True for k in FIRST_MARKS if entry.get(k)})


def replay_item(card_view, small, cfg, calls, records):
    """(first reply, final reply, call log) of one item: the assembled reply as it stood before any retry, and
    after the retries, both rebuilt from the saved replies by the pass's own code; the rebuilt call log must be
    the recorded one."""
    first_run = _Replay(calls, records)
    first = nss.initial_reply(ns.brief_view(card_view), small, cfg, nss.Run(first_run, small, cfg, first_run))
    rp = _Replay(calls, records)
    final, record = nss.generate_item(card_view, cfg, rp, small, rp)
    log = record["call_log"]
    if rp.pos != len(calls) or len(log) != len(calls) or any(
            _call_row(e) != _call_row(c) for e, c in zip(log, calls)):
        raise ValueError("refused: the rebuilt calls are not the calls the pass recorded")
    return first, final, log


def _decoding_of(m):
    return dict(m["decoding"]["kwargs"], max_new_tokens=m["decoding"]["max_new_tokens"],
                policy_status=m["decoding"]["status"], policy_source=m["decoding"]["source"],
                policy_sha256=m["decoding"]["sha256"])


def _read_small(value, prompts, prompts_path, evidence_path, out, cards_sha256=None):
    """The read folder of a small-call pass: per item the first brief, the assembled reply and the reply as it stood
    before any retry; one record with the per-call log. Everything is checked before anything is written."""
    block = value[gp.SMALL_KEY]
    small, cfg = gp.small_from_file(block), gp.validator_cfg_from_file(block)
    views = {i["prompt_id"]: i["card_view"] for i in block["items"]}
    m, by_prompt, records = small_pass(nsl.Evidence(evidence_path), prompts_path)
    if m["prereg_sha256"] != value["prereg_sha256"] or m["set"] != value["set"]:
        raise ValueError("refused: the pass records another pre-registration or set than its prompts file")
    rows = {r["prompt_id"]: r for r in m["rows"] if not r.get("form")}
    if len(rows) != m["prompts_run"] or not set(rows) <= {p["prompt_id"] for p in prompts}:
        raise ValueError("refused: the pass rows are not one per prompt run")
    made, calls, items = [], [], []
    for p in prompts:
        pid = p["prompt_id"]
        if pid not in rows:
            continue
        mine = by_prompt.get(pid) or []
        first, final, log = replay_item(views[pid], small, cfg, mine, records)
        check_digest(json.dumps(final, sort_keys=True, ensure_ascii=False), rows[pid]["reply_sha256"],
                     "assembled reply")
        generated = [e for e in mine if not e["refused"]]
        if rows[pid]["call_id"] != (generated[0]["call_id"] if generated else None):
            raise ValueError("refused: an item's first call is not the one its row names")
        made.append((p, first, final))
        calls.extend(call_of(e, p["item_id"]) for e in log)
        items.append({"item_id": p["item_id"], "regeneration": p["regeneration"],
                      "position": int(pid.rsplit("-", 1)[1]), "at_allowance": any(e["at_allowance"] for e in log)})
    decoding = _decoding_of(m)
    out.mkdir(parents=True)
    for p, first, final in made:
        (out / (p["item_id"] + PROMPT_SUFFIX)).write_bytes(p["prompt"].encode("utf-8"))
        (out / (p["item_id"] + REPLY_SUFFIX)).write_bytes(
            json.dumps(final, sort_keys=True, ensure_ascii=False).encode("utf-8"))
        (out / (p["item_id"] + FIRST_SUFFIX)).write_bytes(
            json.dumps(first, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    record = {"schema": SMALL_RECORD_SCHEMA, "mode": "small_calls", "stage": m["stage"], "set": value["set"],
              "trial": True, "family": value["generator"]["family"], "model_id": m["model_id"],
              "revision": m["revision"], "decoding": decoding,
              "assemble": {"generator_family": value["generator"]["family"], "model_id": m["model_id"],
                           "decoding": json.dumps(decoding, sort_keys=True)},
              "template_sha256": value["template_sha256"], "prereg_sha256": value["prereg_sha256"],
              "folder_cards_sha256": cards_sha256,
              "prompts_file_sha256": m["prompts_file_sha256"], "items": items, "calls": calls,
              "small": {"retries_per_field": block["retries_per_field"], "validator_cfg": cfg,
                        "card_views": {p["item_id"]: views[p["prompt_id"]] for p, _f, _r in made}},
              "at_allowance": sum(1 for c in calls if c["at_allowance"]),
              "read_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    ns._write_json(out / RECORD_NAME, record)
    return record


# ---------------------------------------------------------------------------
# the pre-registered measures of the small-call smoke (GEN_SMOKE_PREREG_20261126.md), from the read folder alone


def expected_fields(card_view):
    """Every field one item's reply holds, from the card's structure view: a title per article, the text of an agreed
    article, the lead-in of an open one with a wording and a revision per proposal, four variants per statement."""
    view = ns.brief_view(card_view)
    out = [("title", a) for a in view["titles"]]
    for a in view["articles"]:
        if a["agreed"]:
            out.append(("agreed", a["id"]))
            continue
        out.append(("chapeau", a["id"]))
        for x in a["slots"]:
            out += [("wording", x), ("revision", x)]
    for x in view["statements"]:
        out += [("statement", x["slot"], v) for v in nss.VARIANT_LABELS]
    return out


def _owners(field, view):
    key = field[1]
    out = {key, "titles" if field[0] == "title" else "articles"}
    if field[0] in ("wording", "revision"):
        out.add(next(a["id"] for a in view["articles"] if key in a["slots"]))
    return out


def failed_fields(card_view, reply, cfg):
    """(set of fields that fail their own checks, problems that name no field). A field fails when reply_problems
    (the form checks, then the cross-field checks that name it: share, overlap, duplicate, alike) names it."""
    fields, view = expected_fields(card_view), ns.brief_view(card_view)
    failed, unattributed = set(), 0
    for problem in ns.reply_problems(card_view, reply, cfg):
        u = nss.unit_of(problem)
        hit = set()
        if u:
            kind, key, variant, _reason = u
            if kind == "slot":
                hit = {("wording", key), ("revision", key)}
            elif kind == "statement":
                hit = {("statement", key, v) for v in nss.VARIANT_LABELS if variant in ("*", v)}
            else:
                hit = {(kind, key)}
        parts = str(problem).split(":")
        if not (hit & set(fields)) and parts[0] == "reply_form" and len(parts) == 2:
            hit = {f for f in fields if parts[1] in _owners(f, view)}
        hit &= set(fields)
        if hit:
            failed |= hit
        else:
            unattributed += 1
    return failed, unattributed


def stop_verdict(fields_passed, fields_expected, assembled, items, refused_first):
    """The stop rule exactly as the pre-registration states it: "continue", or "stop: ..." naming each cause. A
    refusal on item 1 stops at any coverage; the two pre-registered lines are judged on the full set of 6 items."""
    stops = []
    if refused_first:
        stops.append("a call of item 1 was refused by the token limit")
    if items >= SMOKE_ITEMS:
        if fields_expected and Fraction(fields_passed, fields_expected) < FIELD_FLOOR:
            stops.append("field-level first pass %.4f under %.2f" % (fields_passed / fields_expected,
                                                                      float(FIELD_FLOOR)))
        if assembled < ITEMS_MIN:
            stops.append("%d of %d items assembled, fewer than %d" % (assembled, items, ITEMS_MIN))
    return "stop: " + "; ".join(stops) if stops else "continue"


POOL_SAME = ("prereg_sha256", "set", "template_sha256", "folder_cards_sha256")


def check_poolable(records):
    """Folders are pooled only when they are one smoke: the same pre-registration, set, template and card folder
    (each read from the folder's own GENERATION.json; the card folder digest must be present), and the positions
    1..SMOKE_ITEMS each appear exactly once across them."""
    for key in POOL_SAME:
        values = {r.get(key) for r in records}
        if len(values) != 1 or None in values:
            raise ValueError("refused: the read folders do not share one %s" % key)
    positions = sorted(i["position"] for r in records for i in r["items"])
    if positions != list(range(1, SMOKE_ITEMS + 1)):
        raise ValueError("refused: the positions across the read folders are not 1 to %d, each once" % SMOKE_ITEMS)


def _is_retry(call):
    """A logged call that is a retry: a refresh or a rewritten field's first writing is never one."""
    return bool(call["retry"]) and not any(call.get(k) for k in FIRST_MARKS)


def check_retry_limit(item_calls, n_fields):
    """The RETRY_MAX guard on the log: an item's retry-flagged calls (refreshes and rewritten fields' first writings
    are not retries) cannot pass RETRY_MAX per expected field. This is an aggregate guard only: the call log carries
    the kind of a call, not its slot or field, so one field retried twice is not seen here; the per-field guard is in
    neg_synth_small.Run.ask (one retry-flagged call per field and round, own_field templates)."""
    if sum(1 for c in item_calls if _is_retry(c)) > RETRY_MAX * n_fields:
        raise ValueError("refused: an item's log shows more than %d retry per field" % RETRY_MAX)


def measure(read_dirs):
    """The measures of a small-call read folder (or several, pooled): counts only, no id, no text."""
    seen, rows, calls, stage = set(), [], [], []
    records = [json.loads((Path(d) / RECORD_NAME).read_text(encoding="utf-8")) for d in read_dirs]
    if len(records) > 1:
        check_poolable(records)
    for d, record in zip(read_dirs, records):
        d = Path(d)
        if record.get("mode") != "small_calls":
            raise ValueError("refused: %s is not a small-call read folder" % d.name)
        small = record["small"]
        if small["retries_per_field"] > RETRY_MAX:
            raise ValueError("refused: the pass allowed more than %d retry per field" % RETRY_MAX)
        stage.append(record["stage"])
        for item in record["items"]:
            if item["item_id"] in seen:
                raise ValueError("refused: an item is in two read folders")
            seen.add(item["item_id"])
            view, cfg = small["card_views"][item["item_id"]], small["validator_cfg"]
            first = json.loads((d / (item["item_id"] + FIRST_SUFFIX)).read_text(encoding="utf-8"))
            final = json.loads((d / (item["item_id"] + REPLY_SUFFIX)).read_text(encoding="utf-8"))
            expected = expected_fields(view)
            failed, unattributed = failed_fields(view, first, cfg)
            mine = [c for c in record["calls"] if c["item_id"] == item["item_id"]]
            check_retry_limit(mine, len(expected))
            rows.append({"position": item["position"], "expected": len(expected),
                         "failed": min(len(expected), len(failed) + unattributed), "unattributed": unattributed,
                         "assembled": ns.reply_problems(view, final, cfg) == [],
                         "refused": sum(1 for c in mine if c["refused"])})
        calls.extend(record["calls"])
    n = len(rows)
    expected = sum(r["expected"] for r in rows)
    passed = expected - sum(r["failed"] for r in rows)
    assembled = sum(1 for r in rows if r["assembled"])
    refused_first = any(r["position"] == 1 and r["refused"] for r in rows)
    retries = Counter(c["kind"] for c in calls if _is_retry(c))
    return {"schema": MEASURE_SCHEMA, "stages": sorted(set(stage)), "items": n, "of": SMOKE_ITEMS,
            "complete": n >= SMOKE_ITEMS,
            "fields_expected": expected, "fields_first_pass": passed,
            "field_first_pass": round(passed / expected, 4) if expected else 0.0, "field_floor": float(FIELD_FLOOR),
            "items_assembled": assembled, "items_assembled_min": ITEMS_MIN,
            "verdict": stop_verdict(passed, expected, assembled, n, refused_first),
            "calls": len(calls), "retries": sum(retries.values()), "retries_by_kind": dict(sorted(retries.items())),
            "refused_calls": sum(1 for c in calls if c["refused"]),
            "calls_at_allowance": sum(1 for c in calls if c["at_allowance"]),
            "example_copies": sum(c.get("example_copy") or 0 for c in calls),
            "unattributed_problems": sum(r["unattributed"] for r in rows),
            "field_definition": "a field passes when no reply_problems code names it in the reply as it stood after "
                                "the first call of its kind (before any retry); cross-field codes (revision_share, "
                                "overlap, duplicate, variants_alike) name the fields of their unit"}


def reason_of(problem):
    """A problem code without its slot or article id: `key:<field>` keeps its field, any other keeps its code."""
    parts = str(problem).split(":")
    return ":".join(parts[:2]) if parts[0] == "key" else parts[0]


def first_pass_rate(cards_by_id, read_dir, cfg):
    """{items, passed, failed, rate, threshold, meets_threshold, by_reason, ...} over the first generation
    (regeneration 0) of every item the read-pass wrote: the assembler's own validator (neg_synth.validate), no
    build written. An item with no card or no reply counts as failed under `no_card` or `no_reply`. Counts only."""
    read = Path(read_dir)
    record = json.loads((read / RECORD_NAME).read_text(encoding="utf-8"))
    trial = cfg["generation"]["trial"]
    if record.get("mode") == "small_calls":
        raise ValueError("refused: a small-call read folder is measured by `measure`, not rated item by item")
    first = [i for i in record["items"] if i["regeneration"] == 0]
    reasons, failing, passed = Counter(), 0, 0
    for item in first:
        card, reply_file = cards_by_id.get(item["item_id"]), read / (item["item_id"] + REPLY_SUFFIX)
        found = []
        if card is None:
            found = ["no_card"]
        elif not reply_file.is_file():
            found = ["no_reply"]
        else:
            reply, why = ns.read_reply(reply_file.read_bytes())
            if why:
                found = ["reply_form:" + why]
            else:
                found = sorted({reason_of(p) for p in ns.validate(card, reply, cfg)[0]})
        if found:
            failing += 1
            reasons.update(found)
        else:
            passed += 1
    n = len(first)
    rate = round(passed / n, 4) if n else 0.0
    threshold = trial["first_pass_threshold"]
    return {"schema": RATE_SCHEMA, "set": record["set"], "items": n, "passed": passed, "failed": failing,
            "rate": rate, "threshold": threshold, "meets_threshold": bool(n) and passed / n >= threshold,
            "by_reason": dict(sorted(reasons.items())),
            "at_allowance": sum(1 for i in first if i["at_allowance"]),
            "regenerations_excluded": len(record["items"]) - n,
            "screens_not_counted": "dedup and the surface-cue check are set-level screens run after assemble; "
                                   "this is the per-item validator alone"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build-pass")
    b.add_argument("--set", default=None)
    b.add_argument("--keys")
    b.add_argument("--prereg", required=True)
    b.add_argument("--count", type=int, default=None)
    b.add_argument("--stage", choices=gp.STAGES, default=None)
    b.add_argument("--call-mode", choices=nss.MODES, default=None,
                   help="overrides generation.call_mode for this build; the default is the config's")
    b.add_argument("--summary", default=None, help="also write the printed counts here (outside the repository)")
    b.add_argument("--out", required=True)
    r = sub.add_parser("read-pass")
    r.add_argument("--prompts", required=True)
    r.add_argument("--evidence", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--record", required=True)
    r.add_argument("--cards-sha256", default=None, help="the build summary's folder_cards_sha256")
    t = sub.add_parser("rate")
    t.add_argument("--read", required=True)
    t.add_argument("--set", default=None)
    t.add_argument("--keys")
    t.add_argument("--out", default=None)
    q = sub.add_parser("measure")
    q.add_argument("--read", action="append", required=True)
    q.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    cfg = ns.load_config()
    if args.cmd == "build-pass":
        s = trial_set(cfg, args.set)
        keys = ns._keys_dir(argparse.Namespace(keys=args.keys, set=s["name"]), cfg)
        files = sorted(keys.glob("*.card.json"))
        cards = [ns._read_json(q) for q in files]
        value = build_pass(cards, args.prereg, args.out, cfg, args.count, args.stage, args.call_mode)
        used = {p["item_id"] for p in value["prompts"]}
        mine = [q for q, c in zip(files, cards) if c["item_id"] in used]
        summary = {"prompts": value["prompt_count"], "prompts_file_sha256": _file_sha(args.out),
                   "prereg_sha256": value["prereg_sha256"], "set": value["set"],
                   "call_mode": args.call_mode or nss.call_mode(cfg), "stage": args.stage or "all",
                   "cards": len(mine), "cards_sha256": cards_digest(mine),
                   "folder_cards": len(files), "folder_cards_sha256": cards_digest(files)}
        if args.summary:
            ns._write_json(ns.na.outside_repository(args.summary), summary)
        print(json.dumps(summary, sort_keys=True))
        return 0
    if args.cmd == "read-pass":
        record = read_pass(args.prompts, args.evidence, args.out, args.cards_sha256)
        ns._write_json(ns.na.outside_repository(args.record), record)
        print(json.dumps({k: record[k] for k in ("family", "model_id", "set")}
                         | {"items": len(record["items"]), "at_allowance": record["at_allowance"]}, sort_keys=True))
        return 0
    if args.cmd == "measure":
        out = measure(args.read)
        if args.out:
            ns._write_json(ns.na.outside_repository(args.out), out)
        print("small calls, %d of %d items read (stage %s)" % (out["items"], out["of"], "+".join(out["stages"])))
        print("field-level first pass %d of %d = %.4f (stop line under %.2f)"
              % (out["fields_first_pass"], out["fields_expected"], out["field_first_pass"], out["field_floor"]))
        print("items assembled %d of %d (stop line fewer than %d of %d)"
              % (out["items_assembled"], out["items"], out["items_assembled_min"], out["of"]))
        print("verdict: " + out["verdict"])
        print(json.dumps({k: out[k] for k in ("calls", "retries", "retries_by_kind", "refused_calls",
                                              "calls_at_allowance", "example_copies")}, sort_keys=True))
        return 2 if out["verdict"].startswith("stop") else 0
    s = trial_set(cfg, args.set)
    keys = ns._keys_dir(argparse.Namespace(keys=args.keys, set=s["name"]), cfg)
    cards = {c["item_id"]: c for c in (ns._read_json(q) for q in sorted(keys.glob("*.card.json")))}
    out = first_pass_rate(cards, args.read, cfg)
    if args.out:
        ns._write_json(ns.na.outside_repository(args.out), out)
    print("first-pass validator rate %s of %s = %.2f, pre-registered threshold %.2f: %s"
          % (out["passed"], out["items"], out["rate"], out["threshold"],
             "met" if out["meets_threshold"] else "not met"))
    print(json.dumps({k: out[k] for k in ("items", "passed", "failed", "by_reason", "at_allowance")}, sort_keys=True))
    return 0 if out["meets_threshold"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
