"""The causal-readiness probe's runner (D-S78; docs/loop/stages/CAUSAL_PROBE_PLAN.md).

Measurement only, never an arm of the preregistration and never a review. Both arms run on the
items of the adapters' own builds (benchmark/adapters/cladder, benchmark/adapters/corr2cause;
D-362), in one model load:

- B1, rendered exactly as bare_model.py renders it from the same bundle: `b1_prompt.json` with
  the adapters' `cladder` and `corr2cause` entries, the bundle's document, conventions and
  reference material, through bare_model's own reader and renderer;
- the fields arm, where the model fills the fixed fields of `scripts/causal_engine.py` and Python
  computes the answer. Nothing generated in that arm is the answer.

Commands:

  build (no model; role B, on the sealed side)
      py -3.12 benchmark/baselines/causal_probe.py build --bundles <adapter build> --out causal_probe_prompts.json
    Reads the build's items.json and each item's bundle (never its answer_key.json) and writes
    one prompts file: per item one B1 prompt and one fields prompt, with every input the
    renderers read, the config and B1 prompt digests, the items table's digest and the engine's.

  run (the rented machine; the runner's replay pass hands such a file here)
      py -3.12 benchmark/baselines/replay_prompts.py run --prompts causal_probe_prompts.json --out <dir> --paths sdpa
    Loads the config's agent's local model once through bare_model.LocalBackend (checkpoint
    base, resolve_reader's chain from config/agent_registry.json), sends every prompt as one
    system and one user turn on the sdpa path (D-063) with each arm's own allowance (2,048 each),
    writes ONE reply record per prompt with its text, and the measurement after every prompt.

  judge (no model, no key; role C)
      py -3.12 benchmark/baselines/causal_probe.py judge --prompts causal_probe_prompts.json --run <dir> --out <dir>
    B1: bare_model.parse_reply on the entry, each item's label file written where the adapters'
    `label --arm B1 --runs <out>/b1` reads it, in bare_model's own label form. Fields: the last
    balanced JSON object of the reply (bare_model's reader), handed to causal_engine.answer;
    `answers.json` in the form the adapters' `label-fields` reads. Refused when the engine is not
    the one the prompts file pinned.

Scoring is the adapters' (`label`, `label-fields`, `compare`, `report`, `decide`); only role C
reads a key.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import re
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (ROOT / "scripts", HERE.parent / "adapters", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from common import bundle as bundle_format  # noqa: E402  the bundle reader the adapters write with
from common import prompt as rules_text  # noqa: E402  the B1 renderer bare_model uses
import causal_engine  # noqa: E402

CONFIG_PATH = HERE / "causal_probe_prompt.json"
CONFIG_SCHEMA = "causal-probe-prompt-v2"
SCHEMA = "causal-probe-prompts-v2"
MEASUREMENT_SCHEMA = "causal-probe-measurement-v1"
JUDGEMENT_SCHEMA = "causal-probe-judgements-v2"
ANSWERS_SCHEMA = "causal-probe-answers-v1"
MEASUREMENT_FILE = "replay_measurement.json"   # the name tools/ordinary_final_run.py checks
KIND = "causal_probe"
PATH = "sdpa"
PHASE = "CAUSAL_PROBE"
DATASETS = ("cladder", "corr2cause")
ARMS = ("b1", "fields")
AGENT_LABELS = {"b1": "CAUSAL_PROBE_B1", "fields": "CAUSAL_PROBE_FIELDS"}
ENGINE_PATH = ROOT / "scripts" / "causal_engine.py"
B1_LABEL_SCHEMA = "b1-label-v2"
_SLOT = re.compile(r"\{(schema|example_text|example_fields|text)\}")


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def file_digest(path):
    """A file's SHA-256 with CRLF folded to LF, so a Windows checkout and the instance agree."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _write_json(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# config and rendering


def load_config(path=CONFIG_PATH):
    return check_config(json.loads(Path(path).read_text(encoding="utf-8")))


def check_config(value):
    if not isinstance(value, dict) or value.get("schema") != CONFIG_SCHEMA:
        raise ValueError("not a causal probe config (" + CONFIG_SCHEMA + ")")
    for key in ("agent", "checkpoint", "b1_prompt", "b1_max_new_tokens", "fields"):
        if key not in value:
            raise ValueError("the causal probe config lacks " + key)
    fields = value["fields"]
    for key in ("max_new_tokens", "kinds", "system", "user_template", "hypothesis_join", "examples"):
        if key not in fields:
            raise ValueError("the fields block lacks " + key)
    if int(fields["max_new_tokens"]) != int(value["b1_max_new_tokens"]):
        raise ValueError("the two arms' output allowances differ")
    for d in DATASETS:
        if fields["kinds"].get(d) not in ("graph_query", "independence_query"):
            raise ValueError("the fields kind of %s is not a declared kind" % d)
        example = fields["examples"].get(d) or {}
        computed = causal_engine.answer(example.get("fields"))
        if computed["refused"] or (example.get("fields") or {}).get("kind") != fields["kinds"][d]:
            raise ValueError("the invented example of %s does not compute: %s" % (d, computed["refused"]))
    return value


def b1_spec(config):
    """The B1 prompt bare_model loads by default, with the adapters' entries (D-362)."""
    spec = rules_text.load_prompt(HERE / config["b1_prompt"])
    missing = [d for d in DATASETS if d not in spec["benchmarks"]]
    if missing:
        raise ValueError("the B1 prompt has no entry for " + ", ".join(missing))
    return spec


def render_b1(spec, item):
    user = rules_text.render_user(spec, item["benchmark"], document=item["document"],
                                  conventions=[tuple(c) for c in item["conventions"]],
                                  item={"item_id": item["item_id"], "rule_id": item["rule_id"]},
                                  reference=item["reference"])
    return rules_text.render_system(spec, item["benchmark"]), user


def render_fields(config, item):
    block = config["fields"]
    dataset = item["benchmark"]
    example = block["examples"][dataset]
    values = {"schema": json.dumps(causal_engine.FIELD_SCHEMA[block["kinds"][dataset]], indent=1, ensure_ascii=False),
              "example_text": example["text"],
              "example_fields": json.dumps(example["fields"], ensure_ascii=False)}
    system = _SLOT.sub(lambda m: values.get(m.group(1), m.group(0)), block["system"])
    user = _SLOT.sub(lambda m: item["fields_text"] if m.group(1) == "text" else m.group(0), block["user_template"])
    return system, user


def render(config, spec, arm, item):
    return render_b1(spec, item) if arm == "b1" else render_fields(config, item)


# ---------------------------------------------------------------------------
# build (role B)


def _hypothesis(rule_text):
    """Corr2Cause: the hypothesis inside its rule, read by the adapter's own template."""
    template = importlib.import_module("corr2cause.adapter").RULE_TEMPLATE
    head, tail = template.split("{hypothesis}")
    if not (rule_text.startswith(head) and rule_text.endswith(tail)) or len(rule_text) <= len(head) + len(tail):
        raise ValueError("a Corr2Cause rule is not the adapter's template")
    return rule_text[len(head):len(rule_text) - len(tail)].strip()


def bundle_inputs(build, row, config):
    """What both renderers read for one item, from its bundle: bare_model's document, its
    conventions and reference material, and the fields arm's text (the parts, without the
    bundle's markup, and for Corr2Cause the hypothesis)."""
    import python_only
    folder = Path(build) / row["document_id"]
    data = python_only.load_bundle(folder)
    if len(data["targets"]) != 1:
        raise ValueError("a probe bundle names exactly one document")
    document = data["targets"][0]["text"]
    conventions = rules_text.conventions_from_bundle(folder)
    parts = "\n\n".join(text for _u, _h, _l, text in bundle_format.read_units(document) if text.strip())
    if row["benchmark"] == "corr2cause":
        rules = [text for heading, text in conventions if rules_text.rule_id_of(heading) == row["rule_id"]]
        if len(rules) != 1:
            raise ValueError("item %s has no single rule of its id" % row["item_id"])
        fields_text = parts + config["fields"]["hypothesis_join"] + _hypothesis(rules[0])
    else:
        fields_text = parts
    return {"item_id": row["item_id"], "document_id": row["document_id"], "rule_id": row["rule_id"],
            "benchmark": row["benchmark"], "document": document, "conventions": [list(c) for c in conventions],
            "reference": rules_text.reference_from_bundle(folder), "fields_text": fields_text}


def build(builds, out, *, config_path=CONFIG_PATH):
    config = load_config(config_path)
    spec = b1_spec(config)
    prompts, items, tables = [], {}, {}
    for build_dir in builds:
        table_path = Path(build_dir) / bundle_format.ITEM_TABLE_NAME
        table = json.loads(table_path.read_text(encoding="utf-8"))
        if table.get("benchmark") not in DATASETS:
            raise ValueError("not a probe build: " + str(table.get("benchmark")))
        if table["benchmark"] in tables:
            raise ValueError("two builds of " + table["benchmark"])
        tables[table["benchmark"]] = file_digest(table_path)
        for row in sorted(table["items"], key=lambda r: r["item_id"]):
            if row["item_id"] in items:
                raise ValueError("an item id repeats: " + row["item_id"])
            item = bundle_inputs(build_dir, row, config)
            items[row["item_id"]] = item
            for arm in ARMS:
                system, user = render(config, spec, arm, item)
                allowance = config["b1_max_new_tokens"] if arm == "b1" else config["fields"]["max_new_tokens"]
                prompts.append({"prompt_id": row["item_id"] + ":" + arm, "item_id": row["item_id"],
                                "document_id": row["document_id"], "dataset": row["benchmark"], "arm": arm,
                                "system": system, "user": user, "user_sha256": _sha(user),
                                "system_sha256": _sha(system), "max_new_tokens": int(allowance)})
    if not prompts:
        raise ValueError("no build given")
    value = {"schema": SCHEMA, "kind": KIND, "config": config, "config_sha256": _sha(_canonical(config)),
             "b1_prompt": spec, "b1_prompt_sha256": _sha(_canonical(spec)), "items_tables_sha256": tables,
             "engine_schema": causal_engine.SCHEMA_VERSION, "engine_sha256": file_digest(ENGINE_PATH),
             "items": items, "prompt_count": len(prompts), "prompts": prompts}
    _write_json(out, value)
    return value


def is_prompts_file(value):
    return isinstance(value, dict) and value.get("schema") == SCHEMA


def matches_rendering(prompt, system, user):
    """A prompt is its template's rendering, both turns and both digests."""
    return ((prompt.get("system"), prompt.get("user"), prompt.get("user_sha256"), prompt.get("system_sha256"))
            == (system, user, _sha(user), _sha(system)))


def load_prompts(path):
    """The prompts, each re-rendered from the file's own config, B1 prompt and item inputs and
    held to its digests, so a prompt is what the plan's template says."""
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not is_prompts_file(value) or not isinstance(value.get("prompts"), list) or not value["prompts"]:
        raise ValueError("not a causal probe prompts file (" + SCHEMA + ")")
    config = check_config(value.get("config"))
    if value.get("config_sha256") != _sha(_canonical(config)) or value.get("b1_prompt_sha256") != _sha(_canonical(value.get("b1_prompt"))):
        raise ValueError("the causal probe prompts file's config or B1 prompt does not match its SHA-256")
    if value.get("prompt_count") != len(value["prompts"]):
        raise ValueError("the causal probe prompts file's count is wrong")
    ids = set()
    for p in value["prompts"]:
        item = (value.get("items") or {}).get(p.get("item_id"))
        if not item or item.get("benchmark") != p.get("dataset") or p.get("arm") not in ARMS:
            raise ValueError("a prompt names an item the file does not hold: " + str(p.get("prompt_id")))
        system, user = render(config, value["b1_prompt"], p["arm"], item)
        if not matches_rendering(p, system, user):
            raise ValueError("a prompt is not its template's rendering: " + str(p.get("prompt_id")))
        if p["prompt_id"] != p["item_id"] + ":" + p["arm"] or p["prompt_id"] in ids:
            raise ValueError("a prompt id repeats or is not its item's and arm's")
        ids.add(p["prompt_id"])
    return value["prompts"]


def read_file(path):
    load_prompts(path)
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# run (the rented machine)


def make_backend(reader, context):
    import bare_model
    return bare_model.LocalBackend(reader, context)


class BackendStop(Exception):
    """Raised by a backend that must stop the pass cleanly, a provider's credit refusal among them
    (D-S106 item 3): the pass records the reason and returns, every reply so far kept."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = str(reason)


def prompt_key(p):
    """What a saved answer is reused on: the prompt's id, both turns' digests and its allowance."""
    return (p["prompt_id"], p["system_sha256"], p["user_sha256"], int(p["max_new_tokens"]))


def resumable_rows(out, prompts_sha256, prompts, model_id=None, decoding=None):
    """Rows of an earlier pass of the SAME prompts file in `out` whose prompt is unchanged and whose
    reply record holds a reply written with backend_ok, keyed by prompt_key; nothing otherwise. An
    earlier pass on another resolved model, or under other decoding settings, is refused: replies
    of two models are never merged into one pass (D-400)."""
    import reply_records
    path = Path(out) / MEASUREMENT_FILE
    if not path.is_file():
        return {}
    earlier = json.loads(path.read_text(encoding="utf-8"))
    if earlier.get("schema") != MEASUREMENT_SCHEMA or earlier.get("prompts_sha256") != prompts_sha256:
        raise ValueError("the folder holds a pass of another prompts file; resume only the same one")
    same_run(earlier, model_id, decoding)
    records = {r.get("call_id"): r for r in reply_records.records(Path(out) / "audit" / "model_replies")}
    by_id = {p["prompt_id"]: p for p in prompts}
    kept = {}
    for row in earlier.get("rows") or []:
        record = records.get(row.get("call_id"))
        prompt = by_id.get(row.get("prompt_id"))
        reply = (record or {}).get("reply") or {}
        if (prompt is not None and record is not None and record.get("backend_ok") and not row.get("failure")
                and isinstance(reply, dict) and isinstance(reply.get("text"), str)
                and row.get("key") == list(prompt_key(prompt))):
            kept[prompt_key(prompt)] = row
    return kept


def chunk_full(asked, ask_at_most):
    """This pass has asked its chunk (D-400)."""
    return ask_at_most is not None and asked >= ask_at_most


def same_run(earlier, model_id, decoding):
    """A chunk merges only into a pass of the same resolved model and decoding settings."""
    if (earlier.get("models") or {}).get("model_id") != model_id or earlier.get("decoding") != decoding:
        raise ValueError("the earlier pass ran on another model or under other decoding settings; "
                         "a chunk of another model never merges (D-400)")


def run(prompts_path, out, *, paths=(PATH,), decision=None, max_new_tokens=None, backend_factory=None,
        reader=None, run_id=None, resume=False, ask_at_most=None):
    """Every prompt through the one model (see the module text); returns the measurement.
    `backend_factory` and `reader` are for the checks' canned model. With `resume` (the cloud
    reference arm, D-S106 item 3; never the sealed local path, whose folder is always new), a pass
    of the same prompts file already in `out` is continued: a prompt answered with backend_ok is
    kept as it is (`resumable_rows`) and only the rest run. A backend's BackendStop ends the pass
    cleanly, `complete` false and `stopped` naming the reason. `ask_at_most` (the cloud arm's
    chunk, D-400) asks at most that many prompts in this pass and then stops the same way."""
    import bare_model
    import decoding_policy
    import final_models
    import reply_records
    if list(paths) != [PATH]:
        raise ValueError("a causal probe pass runs the %s path alone (sdpa pinned, one shot, D-063)" % PATH)
    if max_new_tokens is not None or decision is not None:
        raise ValueError("a causal probe pass takes each prompt's own allowance and names no decision")
    value = read_file(prompts_path)
    prompts, config = value["prompts"], value["config"]
    out = Path(out)
    context = bare_model.RunContext(out, run_id or ("causal-" + uuid.uuid4().hex[:12]))
    widest = max(p["max_new_tokens"] for p in prompts)
    reader = reader or bare_model.resolve_reader(agent=config["agent"], checkpoint=config["checkpoint"], max_new_tokens=widest)
    declared = bare_model.attention_record()
    prompts_sha256 = hashlib.sha256(Path(prompts_path).read_bytes()).hexdigest()
    rows, model, memory, prefill_seconds = [], {}, {}, []
    kept, stopped, asked = {}, [], [0]

    def snapshot(complete):
        return {"schema": MEASUREMENT_SCHEMA, "kind": KIND, "run_id": context.run_id, "prompts": len(prompts),
                "complete": complete, "prompts_sha256": prompts_sha256, "config_sha256": value["config_sha256"],
                "engine_sha256": value["engine_sha256"], "paths": {PATH: declared}, "decision": None, "models": model,
                "decoding": decoding_policy.usage_fields(reader["decoding"]),
                "gpu_memory": {PATH: memory or bare_model.read_gpu_memory(None, None)},
                "prefill_seconds": {PATH: {"measured": len(prefill_seconds),
                                           "total": round(sum(prefill_seconds), 6) if prefill_seconds else None,
                                           "max": max(prefill_seconds) if prefill_seconds else None}},
                "failures": {PATH: sum(1 for r in rows if r["failure"])}, "comparisons": {},
                "seconds": {arm: round(sum(r["seconds"] or 0 for r in rows if r["arm"] == arm), 3) for arm in ARMS},
                "rows": rows, "reads": "the causal probe prompts file; ids, counts and seconds only here, the replies in the reply records",
                **({"resumed": len(kept), "stopped": stopped[0] if stopped else None} if resume else {})}

    if final_models.mode() == "final":
        final_models.verify_runtime()
    backend = (backend_factory or make_backend)(reader, context)
    try:
        loaded = backend.prepare() or {}
        model.update(model_id=loaded.get("model_id") or reader.get("model_id"), digest=loaded.get("digest"),
                     checkpoint=(loaded.get("checkpoint") or {}).get("checkpoint"), backend=reader["backend"],
                     agent=reader["agent"])
        if resume:
            kept.update(resumable_rows(out, prompts_sha256, prompts, model["model_id"],
                                       decoding_policy.usage_fields(reader["decoding"])))
        limit = backend.max_context()
        cuda, at_start = bare_model.start_gpu_memory()
        for p in prompts:
            if prompt_key(p) in kept:
                rows.append(kept[prompt_key(p)])
                continue
            if stopped:
                continue
            if chunk_full(asked[0], ask_at_most):
                stopped.append("chunk: %d prompts asked in this pass" % ask_at_most)
                continue
            asked[0] += 1
            allowance = int(p["max_new_tokens"])
            try:
                tokens = int(backend.count_prompt(p["system"], p["user"]))
            except BackendStop as exc:
                stopped.append(exc.reason)
                continue
            window = {"prompt_tokens": tokens, "max_new_tokens": allowance, "model_context": int(limit),
                      "over_context": tokens + allowance > int(limit)}
            row = {"prompt_id": p["prompt_id"], "item_id": p["item_id"], "dataset": p["dataset"], "arm": p["arm"],
                   "prompt_tokens": tokens, "max_new_tokens": allowance, "failure": None, "reply": None,
                   "output_tokens": None, "seconds": None, "length_reached_allowance": None}
            result, error = {}, ""
            if window["over_context"]:
                row["failure"] = error = "prompt_over_context"
            else:
                started = time.perf_counter()
                try:
                    result = backend.generate(p["system"], p["user"], allowance) or {}
                except BackendStop as exc:
                    stopped.append(exc.reason)
                    continue
                except Exception as exc:
                    kind = final_models.generation_failure_kind(exc)
                    if kind is None:
                        raise
                    row["failure"] = error = kind
                    result = {}
                    if cuda is not None:
                        cuda.empty_cache()
                row["seconds"] = round(time.perf_counter() - started, 3)
            text = result.get("text") if isinstance(result.get("text"), str) else None
            if text is not None:
                row["reply"] = {"sha256": _sha(text), "length_bytes": len(text.encode("utf-8"))}
                row["output_tokens"] = result.get("output_tokens") if type(result.get("output_tokens")) is int else None
                row["length_reached_allowance"] = bare_model.length_reached(result, allowance)
            if isinstance(result.get("prefill"), dict) and isinstance(result["prefill"].get("prefill_seconds"), (int, float)):
                prefill_seconds.append(result["prefill"]["prefill_seconds"])
            call = reply_records.write(
                context, agent=AGENT_LABELS[p["arm"]], backend=reader["backend"], model_id=reader["model_id"],
                model_mode=reader["model_mode"], payload=result.get("payload"), payload_form=result.get("form"),
                reply=text, ok=not error, error=error,
                decoding=dict(decoding_policy.usage_fields(reader["decoding"]), max_new_tokens=allowance),
                sensitive=False, phase=PHASE, doc_id=p["document_id"], attention=result.get("attention") or declared,
                prefill=result.get("prefill"), context=window)
            if not call:
                raise RuntimeError("the reply record for prompt %s could not be written" % p["prompt_id"])
            row["call_id"] = call
            if resume:
                row["key"] = list(prompt_key(p))
            rows.append(row)
            _write_json(out / MEASUREMENT_FILE, snapshot(False))
        memory.update(bare_model.read_gpu_memory(cuda, at_start))
    finally:
        release = getattr(backend, "release", None)
        if callable(release):
            release()
    result = snapshot(not stopped and len(rows) == len(prompts))
    _write_json(out / MEASUREMENT_FILE, result)
    return result


# ---------------------------------------------------------------------------
# judge (no model, no key; role C)


def read_fields(reply):
    """(fields, failure): the reply's last balanced JSON object, bare_model's reader."""
    import bare_model
    if not isinstance(reply, str) or not reply.strip():
        return None, "empty_reply"
    candidate = bare_model._last_balanced_object(bare_model._without_fences(reply))
    if candidate is None:
        return None, "no_json_object"
    try:
        obj, _ = bare_model._loads(candidate)
    except ValueError:
        return None, "json_invalid"
    return (obj, None) if isinstance(obj, dict) else (None, "not_an_object")


def b1_label(spec, item, text):
    """B1's label record for one item, in bare_model's own form (b1-label-v2's fields the
    adapters read): the label name, abstain when the reply does not parse."""
    import bare_model
    bench = spec["benchmarks"][item["benchmark"]]
    parsed = bare_model.parse_reply(text, bench, item["item_id"]) if text is not None else dict(
        bare_model.parse_reply(None, bench), failure="no_reply")
    undecided = bool(parsed["parsed"]) and bare_model._norm_label(parsed["label"]) == bare_model._norm_label(bench["undecided"])
    return {"baseline": bare_model.BASELINE_TEXT, "arm": "B1", "schema": B1_LABEL_SCHEMA,
            "item_id": item["item_id"], "document_id": item["document_id"], "rule_id": item["rule_id"],
            "benchmark": item["benchmark"], "label": parsed["label"], "abstain": not parsed["parsed"],
            "undecided": undecided, "parse_failure": parsed["failure"], "evidence": parsed["evidence"],
            "reason": parsed["reason"], "written_by": "causal_probe.judge"}


def fields_answer(item_id, text):
    """One row of answers.json, the form the adapters' `label-fields` reads."""
    if text is None:
        return {"item_id": item_id, "answer": None, "refused": None, "parsed": False, "reason": "no_reply"}
    fields, failure = read_fields(text)
    if fields is None:
        return {"item_id": item_id, "answer": None, "refused": None, "parsed": False, "reason": failure}
    computed = causal_engine.answer(fields)
    return {"item_id": item_id, "answer": computed["answer"], "refused": computed["refused"], "parsed": True,
            "strategy": computed["strategy"], "assumption": computed.get("assumption")}


def engine_matches(value):
    """The engine that computes the fields arm's answers is the one the prompts file pinned."""
    return value.get("engine_sha256") == file_digest(ENGINE_PATH)


def judge(prompts_path, run_dir, out):
    import reply_records
    value = read_file(prompts_path)
    if not engine_matches(value):
        raise ValueError("the causal engine is not the one the prompts file pinned")
    run_dir, out = Path(run_dir), Path(out)
    measurement = json.loads((run_dir / MEASUREMENT_FILE).read_text(encoding="utf-8"))
    if measurement.get("schema") != MEASUREMENT_SCHEMA or \
            measurement.get("prompts_sha256") != hashlib.sha256(Path(prompts_path).read_bytes()).hexdigest():
        raise ValueError("the pass folder is not a causal probe pass of these prompts")
    records = {r.get("call_id"): r for r in reply_records.records(run_dir / "audit" / "model_replies")}
    by_prompt = {r["prompt_id"]: r for r in measurement.get("rows") or []}
    answers, counts = {d: [] for d in DATASETS}, {}
    for p in value["prompts"]:
        seen = by_prompt.get(p["prompt_id"]) or {}
        record = records.get(seen.get("call_id"))
        if record is not None and record.get("sensitive"):
            raise ValueError("a reply record keeps its hash only; the probe keeps the reply text")
        reply = (record or {}).get("reply") or {}
        text = reply.get("text") if isinstance(reply, dict) and record is not None and record.get("backend_ok") else None
        item = value["items"][p["item_id"]]
        if p["arm"] == "b1":
            label = b1_label(value["b1_prompt"], item, text)
            _write_json(out / "b1" / item["document_id"] / "labels" / (item["item_id"] + ".json"), label)
            key = "b1:" + ("abstain" if label["abstain"] else "undecided" if label["undecided"] else "labelled")
        else:
            row = fields_answer(item["item_id"], text)
            answers[p["dataset"]].append(row)
            key = "fields:" + ("unparsed" if not row["parsed"] else "refused" if row["refused"] else "computed")
        counts[key] = counts.get(key, 0) + 1
    for dataset, rows in answers.items():
        if rows:
            _write_json(out / ("answers_%s.json" % dataset), {"schema": ANSWERS_SCHEMA, "items": rows})
    result = {"schema": JUDGEMENT_SCHEMA, "prompts_sha256": measurement.get("prompts_sha256"),
              "config_sha256": value["config_sha256"], "engine_sha256": value["engine_sha256"],
              "run_id": measurement.get("run_id"), "complete": measurement.get("complete") is True,
              "models": measurement.get("models"), "counts": dict(sorted(counts.items())),
              "seconds": measurement.get("seconds")}
    _write_json(out / "judgements.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build")
    b.add_argument("--bundles", action="append", required=True, help="an adapter build folder; once per dataset")
    b.add_argument("--out", required=True)
    j = sub.add_parser("judge")
    j.add_argument("--prompts", required=True)
    j.add_argument("--run", required=True)
    j.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if args.command == "build":
        value = build(args.bundles, args.out)
        print(json.dumps({"prompts": value["prompt_count"], "items_tables_sha256": value["items_tables_sha256"]}, indent=2))
    else:
        value = judge(args.prompts, args.run, args.out)
        print(json.dumps({"counts": value["counts"], "complete": value["complete"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
