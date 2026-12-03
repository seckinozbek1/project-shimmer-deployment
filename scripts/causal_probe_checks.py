"""Module check: the causal-readiness probe's runner and decision (D-S78, D-362). No model and no
data: the items are the CLadder and Corr2Cause adapters' own invented fixtures, every reply is
pre-authored for this file, and the model is a stand-in, so nothing here says how a model would
answer.

1. The B1 prompt is the one bare_model.py renders from the same bundle (b1_prompt.json's entry,
   the bundle's document, conventions and reference material).
2. The prompts file carries nothing of a bundle's answer key: a build with its keys removed gives
   the same file.
3. A prompt that is not its template's rendering is refused when the file is loaded.
4. A config whose invented example does not compute in the engine is refused, and one whose two
   arms' allowances differ.
5. The replay pass hands a probe file to the probe (load and run).
6. A pass writes one reply record per prompt and the measurement file.
7. Through the adapters' `label-fields`: the fields arm's class is the engine's answer, not
   anything the model wrote, and an engine refusal is ABSTAIN.
8. Through the adapters' `label --arm B1`: the label files the judge writes are read where and as
   bare_model's are; an undecided label is no prediction.
9. Judging refuses an engine other than the one the prompts file pinned.
10. The decision: a partial comparison (a planned item missing from either arm) is refused; CLadder's primary is met only at its alpha, in the planned direction; the
    secondary family is Holm-adjusted; a comparison that is not FIELDS against B1 is refused.
11. Corr2Cause's primary (D-376) is met only when the paired-bootstrap interval's low end is above
    zero, and a Corr2Cause comparison without that primary is refused.
15. The cloud reference arm's runner (`benchmark/baselines/causal_probe_cloud.py`, D-398 item A) on a
    stand-in client: its pass is judged by the same `judge` as a local one, every prompt sent with
    both turns as sealed at temperature 0 and its allowance; the cap and a provider error each stop
    it cleanly and a resumed pass finishes; no key is written; it refuses a folder in the
    repository and a run without Seckin's yes.
16. Role R's store form (D-1224): the lead's `open-role-r` intent is the kind the existing close tool
    (`cloud_reference_spend.append_handed_back`) appends, held to the credit window; role R's pass writes
    its own spend file and never the store, and refuses where the lead's store is reachable and a cap
    above the lead's figure; a later part names the earlier ids under one approval; an id the lead never
    opened is refused at the close.
14. Resume (the cloud reference arm, D-S106 item 3): a backend's stop ends the pass cleanly with
    every reply so far kept, and a resumed pass of the same prompts file asks only the prompts not
    yet answered with backend_ok, keeping the answered rows as they were.
12. Every frozen file has the digest the plan's freeze table records, the scorer's row included.
13. The leakage proof (D-S100 item 2, `common/leakage.py`), on invented items and rows: an exact
    copy of a part, a shared 8-word run and an embedding near-duplicate at the written threshold
    (a stand-in embedder) are each flagged by their own test alone, an unrelated row by none, and
    the two sides must embed with one model or neither.

Each is neutralise, fail, restore, pass (scripts/effect_proof.py).
"""
import contextlib
import importlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "scripts", ROOT / "benchmark" / "baselines", ROOT / "benchmark" / "adapters"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import causal_engine  # noqa: E402
import causal_probe as cp  # noqa: E402
import causal_probe_cloud as cpc  # noqa: E402
import replay_prompts  # noqa: E402
import reply_records  # noqa: E402
from common import cli as adapter_cli  # noqa: E402
from common import compare as cmp  # noqa: E402
from common import leakage  # noqa: E402
from common import prompt as rules_text  # noqa: E402
from effect_proof import prove_effect  # noqa: E402

CONFIG = cp.load_config()
PLAN = ROOT / "docs" / "loop" / "stages" / "CAUSAL_PROBE_PLAN.md"
ADAPTERS = {name: importlib.import_module(name + ".adapter") for name in cp.DATASETS}
FIXTURES = {"cladder": ROOT / "benchmark" / "adapters" / "cladder" / "fixtures" / "synthetic_items.json",
            "corr2cause": ROOT / "benchmark" / "adapters" / "corr2cause" / "fixtures" / "synthetic_items.csv"}
FIELDS_YES = CONFIG["fields"]["examples"]["cladder"]["fields"]     # the engine says yes on it
FIELDS_VALID = CONFIG["fields"]["examples"]["corr2cause"]["fields"]  # valid: the collider
# Pre-authored replies by source id: CLadder 1 writes an answer of its own beside the fields
# (only the engine's counts); CLadder 2's fields lack the query (refused); CLadder 3's B1 reply is
# the undecided label.
SPECIAL = {("cladder", "1", "fields"): json.dumps(dict(FIELDS_YES, answer="no")),
           ("cladder", "2", "fields"): json.dumps({k: v for k, v in FIELDS_YES.items() if k != "query"}),
           ("cladder", "3", "b1"): "undecided"}


def _b1_reply(label, item_id):
    return "Some reasoning.\n" + json.dumps({"item_id": item_id, "evidence": "x", "reason": "y", "label": label})


@contextlib.contextmanager
def _folder():
    path = Path(tempfile.mkdtemp(prefix="causal_probe_checks_"))
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def _builds(folder):
    out = {}
    for name in cp.DATASETS:
        out[name] = folder / ("build_" + name)
        adapter_cli.build(ADAPTERS[name], FIXTURES[name], out[name], development=True, synthetic=True)
    return out


def _table(builds):
    return {r["item_id"]: (name, r["source_item_id"]) for name, b in builds.items()
            for r in json.loads((b / "items.json").read_text(encoding="utf-8"))["items"]}


class StandIn:
    """A stand-in model: a pre-authored reply per item and arm."""

    table, fields_text = {}, {}

    def __init__(self, reader, context):
        self.reader = reader

    def prepare(self):
        return {"model_id": self.reader["model_id"], "digest": "stand-in", "checkpoint": {"checkpoint": "base"}}

    def max_context(self):
        return 32768

    def count_prompt(self, system, user):
        return (len(system or "") + len(user)) // 4

    def generate(self, system, user, allowance):
        found = re.search(r"Item id: (\S+)", user)
        if found:
            item_id, arm = found.group(1), "b1"
        else:
            item_id, arm = next(i for i, t in self.fields_text.items() if t in user), "fields"
        dataset, source = self.table[item_id]
        special = SPECIAL.get((dataset, source, arm))
        if arm == "b1":
            text = _b1_reply(special or ("yes" if dataset == "cladder" else "valid"), item_id)
        else:
            text = special or json.dumps(FIELDS_YES if dataset == "cladder" else FIELDS_VALID)
        return {"text": text, "output_tokens": 20}


READER = {"agent": "PROCESSOR", "backend": "local_producer", "model_id": "stand-in-model", "model_mode": "reference",
          "checkpoint": "base", "decoding": {"kwargs": {}, "family": "local_producer", "eos_token_id": None},
          "max_new_tokens": 2048}


def _usage(decoding):
    return {"family": "stand-in"}


def _pass(folder):
    """build, run on the stand-in, judge."""
    builds = _builds(folder)
    prompts = folder / "prompts.json"
    value = cp.build([builds[n] for n in cp.DATASETS], prompts)
    StandIn.table = _table(builds)
    StandIn.fields_text = {i: v["fields_text"] for i, v in value["items"].items()}
    with patch("decoding_policy.usage_fields", _usage):
        measurement = cp.run(prompts, folder / "run", backend_factory=StandIn, reader=READER, run_id="causal-checks")
    judged = cp.judge(prompts, folder / "run", folder / "judged")
    return builds, measurement, judged


def _error(function):
    try:
        function()
        return "accepted"
    except ValueError as exc:
        return "refused: " + str(exc).split(":")[0]
    except Exception as exc:
        return "failed: " + type(exc).__name__


# --- observations ---------------------------------------------------------


def observe_b1_is_bare_models():
    import bare_model
    import python_only
    with _folder() as folder:
        builds = _builds(folder)
        value = cp.build([builds[n] for n in cp.DATASETS], folder / "p.json")
        spec = bare_model.load_prompt(bare_model.PROMPT_PATH)
        same = []
        for p in value["prompts"]:
            if p["arm"] != "b1":
                continue
            bundle = builds[p["dataset"]] / p["document_id"]
            doc = python_only.load_bundle(bundle)["targets"][0]
            item = next(i for i in bare_model.load_items(builds[p["dataset"]] / "items.json", doc["id"])
                        if i["item_id"] == p["item_id"])
            user = bare_model.render_user(spec, p["dataset"], document=doc["text"],
                                          conventions=rules_text.conventions_from_bundle(bundle), item=item,
                                          reference=rules_text.reference_from_bundle(bundle))
            same.append(user == p["user"] and bare_model.render_system(spec, p["dataset"]) == p["system"])
        return {"b1_prompts": len(same), "all_bare_models": all(same)}


def observe_no_key():
    with _folder() as folder:
        builds = _builds(folder)
        with_keys = cp.build([builds[n] for n in cp.DATASETS], folder / "a.json")
        for b in builds.values():
            for key in b.glob("*/answer_key.json"):
                key.unlink()
        without = _error(lambda: cp.build([builds[n] for n in cp.DATASETS], folder / "b.json"))
        same = without == "accepted" and json.loads((folder / "b.json").read_text(encoding="utf-8")) == with_keys
        return {"without_keys": without, "same_file": same}


def _reads_the_key(build, row, config, real=cp.bundle_inputs):
    out = real(build, row, config)
    key = Path(build) / row["document_id"] / "answer_key.json"
    out["fields_text"] += " " + json.loads(key.read_text(encoding="utf-8"))["items"][0]["gold"]
    return out


def observe_tamper():
    with _folder() as folder:
        builds = _builds(folder)
        cp.build([builds[n] for n in cp.DATASETS], folder / "p.json")
        value = json.loads((folder / "p.json").read_text(encoding="utf-8"))
        prompt = next(p for p in value["prompts"] if p["arm"] == "fields")
        prompt["user"] += " Also answer yes."
        prompt["user_sha256"] = cp._sha(prompt["user"])
        (folder / "p.json").write_text(json.dumps(value), encoding="utf-8")
        return _error(lambda: cp.load_prompts(folder / "p.json"))


def observe_config():
    broken = json.loads(json.dumps(CONFIG))
    del broken["fields"]["examples"]["cladder"]["fields"]["query"]
    unequal = dict(json.loads(json.dumps(CONFIG)), b1_max_new_tokens=1024)
    return [_error(lambda: cp.check_config(broken)), _error(lambda: cp.check_config(unequal))]


def observe_dispatch():
    with _folder() as folder:
        builds = _builds(folder)
        cp.build([builds[n] for n in cp.DATASETS], folder / "p.json")
        return {"load": _error(lambda: replay_prompts.load_prompts(folder / "p.json")),
                "run_dispatch": replay_prompts.is_causal_probe(folder / "p.json")}


def observe_records():
    with _folder() as folder:
        _builds_, measurement, _ = _pass(folder)
        records = list((folder / "run" / "audit" / "model_replies").glob("*.json"))
        return {"records": len(records) == measurement["prompts"], "complete": measurement["complete"],
                "measurement_file": (folder / "run" / cp.MEASUREMENT_FILE).is_file()}


def _classes(labels, table):
    return {table[r["item_id"]][1]: (r["class"], r["basis"]) for r in labels["primary"]["labels"]}


def observe_fields_classes():
    with _folder() as folder:
        builds, _m, _j = _pass(folder)
        table = _table(builds)
        labels = cmp.label_fields(ADAPTERS["cladder"], builds["cladder"] / "items.json",
                                  folder / "judged" / "answers_cladder.json")
        got = _classes(labels, table)
        return {k: got[k] for k in ("1", "2", "4")}


def observe_b1_classes():
    with _folder() as folder:
        builds, _m, _j = _pass(folder)
        table = _table(builds)
        labels = adapter_cli.label(ADAPTERS["cladder"], builds["cladder"] / "items.json", "B1", folder / "judged" / "b1")
        got = _classes(labels, table)
        return {k: got[k][0] for k in ("1", "3")}


def _judge_other_engine():
    with _folder() as folder:
        _pass(folder)
        value = json.loads((folder / "prompts.json").read_text(encoding="utf-8"))
        value["engine_sha256"] = "0" * 64
        (folder / "prompts.json").write_text(json.dumps(value), encoding="utf-8")
        measurement = json.loads((folder / "run" / cp.MEASUREMENT_FILE).read_text(encoding="utf-8"))
        measurement["prompts_sha256"] = cp.hashlib.sha256((folder / "prompts.json").read_bytes()).hexdigest()
        (folder / "run" / cp.MEASUREMENT_FILE).write_text(json.dumps(measurement), encoding="utf-8")
        cp.judge(folder / "prompts.json", folder / "run", folder / "judged")


def _block(a_correct, b_correct, p):
    return {"items": 10, "a_correct": a_correct, "b_correct": b_correct, "mcnemar_exact_two_sided_p": p}


CL_COMPARE = {"benchmark": "cladder", "a_arm": "FIELDS", "b_arm": "B1", "overall": _block(9, 5, 0.04),
              "by_rung": {"1": _block(3, 2, 0.01), "2": _block(3, 2, 0.04), "3": _block(3, 1, 0.03)}}
C2C_COMPARE = {"benchmark": "corr2cause", "a_arm": "FIELDS", "b_arm": "B1", "overall": _block(6, 5, 0.5),
               "mcnemar_role": "secondary",
               "primary": {"difference": 0.1, "low": -0.02, "high": 0.22, "resamples": 10000, "seed": "20261108"}}


def observe_decision():
    wrong = dict(CL_COMPARE, a_arm="B1", b_arm="FIELDS")
    no_primary = {k: v for k, v in C2C_COMPARE.items() if k != "primary"}
    try:
        d = cmp.decide(CL_COMPARE, C2C_COMPARE, planned={"cladder": 10, "corr2cause": 10})
        main = {"cladder_met": d["primary"]["cladder"]["met"], "corr2cause_met": d["primary"]["corr2cause"]["met"],
                "holm": {k: round(v, 6) for k, v in d["secondary"]["holm"].items()}}
    except ValueError:
        main = {"cladder_met": None, "corr2cause_met": None, "holm": None}
    return dict(main, refused=_error(lambda: cmp.decide(wrong, C2C_COMPARE, planned={"cladder": 10, "corr2cause": 10})),
                refused_no_bootstrap=_error(lambda: cmp.decide(CL_COMPARE, no_primary,
                                                              planned={"cladder": 10, "corr2cause": 10})))


def observe_incomplete():
    partial = dict(CL_COMPARE, left_out={"only_a": ["x"], "only_b": []})
    ids = [str(k) for k in range(11)]
    drawn = {"cladder": cmp.planned_from_sample({"drawn": {"1:marginal": 4, "2:ate": 4, "3:nde": 3}, "ids": ids}),
             "corr2cause": cmp.planned_from_sample({"drawn": {"parent": 10}, "ids": ids[:10]})}   # 11 drawn, 10 compared
    mismatch = _error(lambda: cmp.planned_from_sample({"drawn": {"parent": 12}, "ids": ids}))
    return {"drawn": drawn["cladder"], "mismatch": mismatch,
            "short": _error(lambda: cmp.decide(CL_COMPARE, C2C_COMPARE, drawn)),
            "left_out": _error(lambda: cmp.decide(partial, C2C_COMPARE, planned={"cladder": 10, "corr2cause": 10}))}


DECISION = {"cladder_met": True, "corr2cause_met": False,
            "holm": {"cladder_rung_1": 0.04, "cladder_rung_3": 0.09, "cladder_rung_2": 0.09, "corr2cause_overall": 0.5},
            "refused": "refused: the cladder comparison is not FIELDS against B1 on cladder",
            "refused_no_bootstrap": "refused: the corr2cause comparison carries no paired-bootstrap primary"}


# --- the leakage proof (D-S100 item 2, D-S102 item 3) ---------------------


def _bag(texts, dims=64):
    """A stand-in embedder: word counts hashed into 64 slots, unit-normalised. Word order is lost,
    so a reordered text is a near-duplicate by it and by no other test."""
    out = []
    for text in texts:
        v = [0.0] * dims
        for w in leakage.overlap.words(text):
            v[int(cp.hashlib.sha256(w.encode("utf-8")).hexdigest(), 16) % dims] += 1.0
        out.append(leakage._unit(v))
    return out


_bag.model_name = "stand-in-bag"

# Four invented items with no words in common beyond the adapter's fixed rule.
LEAK_ITEMS = [
    ("41", "Amber lanterns glow whenever copper gears spin quickly near the northern harbour wall.",
     "Do spinning gears brighten the lanterns?"),
    ("42", "Velvet kites drift above marble fountains while silver bells ring at dawn each spring.",
     "Do ringing bells lift the kites?"),
    ("43", "Purple orchards ripen sooner when granite terraces collect rainwater through narrow channels.",
     "Does collected rainwater hasten ripening?"),
    ("44", "Seven ferries cross the quiet bay only after the lighthouse keeper signals twice.",
     "Does the signal start the crossings?"),
]


def _leak_source(folder):
    path = folder / "leak_items.json"
    path.write_text(json.dumps([{"question_id": int(q), "desc_id": "d" + q, "given_info": g, "question": t,
                                 "answer": "yes", "reasoning": "invented reasoning marker " + q,
                                 "meta": {"rung": 1, "query_type": "marginal", "story_id": "s", "graph_id": "g",
                                          "model_id": "m", "groundtruth": "gt"}}
                                for q, g, t in LEAK_ITEMS]), encoding="utf-8")
    return path


def observe_leakage():
    with _folder() as folder:
        source = _leak_source(folder)
        g = {q: (gi, t) for q, gi, t in LEAK_ITEMS}
        mix = folder / "mix.jsonl"
        rows = [{"t": g["41"][0] + "\n" + g["41"][1]},                        # an exact copy of item 41's part
                {"t": "lead words " + " ".join(leakage.overlap.words(g["42"][0])[2:11]) + " tail words"},  # a 9-word run of item 42
                {"t": " ".join(reversed(leakage.overlap.words(g["43"][0] + " " + g["43"][1])))},  # item 43 reordered
                {"t": "A row about something else entirely, sharing nothing with any item."}]
        mix.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        data = leakage.digest([("mixA", mix)], _bag)
        records = ADAPTERS["cladder"].read_source(source)
        result = leakage.check(ADAPTERS["cladder"], records, data, {}, _bag)
        vectors = [(r["mix"], leakage._decode(r["v"])) for r in data["vectors"]]
        flagged = {}
        for d in ADAPTERS["cladder"].documents(records, {"development": True}):
            found = leakage.flagged(d, data, vectors, _bag([leakage.doc_texts(d)[2]])[0])
            if found:
                flagged[d["source_document_id"]] = sorted(found)
        return {"flagged": flagged, "ids": result["source_document_ids"], "checked": result["documents_checked"],
                "by_test": result["flagged_by_test"]}


LEAKAGE = {"flagged": {"41": ["embedding", "exact", "shingle"], "42": ["shingle"], "43": ["embedding"]},
           "ids": ["41", "42", "43"], "checked": 4, "by_test": {"embedding": 2, "exact": 1, "shingle": 2}}


def observe_leak_refusals():
    with _folder() as folder:
        source = _leak_source(folder)
        mix = folder / "mix.jsonl"
        mix.write_text(json.dumps({"t": "a row"}) + "\n", encoding="utf-8")
        plain = leakage.digest([("mixA", mix)])
        embedded = leakage.digest([("mixA", mix)], _bag)
        records = ADAPTERS["cladder"].read_source(source)

        def other(texts):
            return _bag(texts)
        other.model_name = "another-model"

        def elsewhere(texts):
            return _bag(texts)
        elsewhere.model_name, elsewhere.device = _bag.model_name, "gpu"
        return [_error(lambda: leakage.check(ADAPTERS["cladder"], records, plain, {}, _bag)),
                _error(lambda: leakage.check(ADAPTERS["cladder"], records, embedded, {}, None)),
                _error(lambda: leakage.check(ADAPTERS["cladder"], records, embedded, {}, other)),
                _error(lambda: leakage.check(ADAPTERS["cladder"], records, embedded, {}, elsewhere))]


def observe_gpu_idle():
    def fake(stdout, code=0):
        return lambda *a, **k: SimpleNamespace(returncode=code, stdout=stdout)
    return [leakage.gpu_idle(fake("0, 0")), leakage.gpu_idle(fake("5400, 97")), leakage.gpu_idle(fake("", 9)),
            leakage.gpu_idle(fake("[N/A], 0"))]


GPU_IDLE = [(True, "0 MiB in use, 0 percent utilisation"), (False, "5400 MiB in use, 97 percent utilisation"),
            (False, "nvidia-smi exit 9"), (False, "nvidia-smi gave no memory and utilisation reading")]


LEAK_REFUSALS = ["refused: both sides embed or neither", "refused: both sides embed or neither",
                 "refused: the two sides embedded with different models",
                 "refused: the two sides embedded on different devices"]


def observe_rows_of():
    with _folder() as folder:
        doc = folder / "mix_document.json"
        doc.write_text(json.dumps({"schema": "x", "rows": [{"t": "first row text here"}, {"t": "second row"}],
                                   "held_out": [{"t": "held out row"}],
                                   "text": "a long free text of ten words or more in one string here"}), encoding="utf-8")
        lines = folder / "mix_lines.jsonl"
        lines.write_text(json.dumps({"t": "one"}) + chr(10) + json.dumps({"t": "two"}) + chr(10), encoding="utf-8")
        nested = folder / "mix_nested.json"
        nested.write_text(json.dumps({"data": {"train": [{"t": "a"}, {"t": "b"}, {"t": "c"}]}}), encoding="utf-8")
        data = leakage.digest([("m", doc), ("n", nested)])
        return [len(leakage.rows_of(doc)), len(leakage.rows_of(lines)), len(leakage.rows_of(nested)),
                len(data["exact"]), [r["rows"] for r in data["rows_per_file"]]]


ROWS_OF = [4, 2, 3, 7, [4, 3]]


# --- resume and a clean stop (the cloud reference arm, D-S106 item 3) -------

STOP_CLASS = cp.BackendStop


class Counting(StandIn):
    calls = []
    stop_at = None

    def generate(self, system, user, allowance):
        Counting.calls.append(1)
        if Counting.stop_at is not None and len(Counting.calls) == Counting.stop_at:
            raise STOP_CLASS("credit_refused")
        return StandIn.generate(self, system, user, allowance)


def _resume_pass(folder, stop_at):
    builds = (_builds(folder) if not (folder / "build_cladder").exists()
              else {n: folder / ("build_" + n) for n in cp.DATASETS})
    prompts = folder / "prompts.json"
    if not prompts.exists():
        value = cp.build([builds[n] for n in cp.DATASETS], prompts)
        StandIn.table = _table(builds)
        StandIn.fields_text = {i: v["fields_text"] for i, v in value["items"].items()}
    Counting.calls, Counting.stop_at = [], stop_at
    with patch("decoding_policy.usage_fields", _usage):
        m = cp.run(prompts, folder / "run", backend_factory=Counting, reader=READER, run_id="causal-resume", resume=True)
    return m, len(Counting.calls)


def observe_resume():
    with _folder() as folder:
        try:
            first, asked1 = _resume_pass(folder, stop_at=4)
        except Exception as exc:
            return {"first": "failed: " + type(exc).__name__}
        second, asked2 = _resume_pass(folder, stop_at=None)
        kept_ids = [r["call_id"] for r in first["rows"]]
        other = _other_model_resume(folder)
        return {"other_model": other, "first": [first["complete"], first["stopped"], len(first["rows"]), asked1],
                "second": [second["complete"], second["stopped"], second["resumed"], asked2, len(second["rows"])],
                "kept_unchanged": [r["call_id"] for r in second["rows"][:len(kept_ids)]] == kept_ids}


def _other_model_resume(folder):
    real = READER["model_id"]
    READER["model_id"] = "another-model"
    try:
        return _error(lambda: _resume_pass(folder, stop_at=None))
    finally:
        READER["model_id"] = real


RESUME = {"first": [False, "credit_refused", 3, 4], "second": [True, None, 3, 33, 36], "kept_unchanged": True,
          "other_model": "refused: the earlier pass ran on another model or under other decoding settings; a chunk of another model never merges (D-400)"}



# --- the cloud reference arm's runner (D-398 item A) on a stand-in client ---

FAKE_KEY = "fake-provider-key-for-the-checks-only"


class FakeClient:
    """A stand-in provider: counts, replies (the stand-in model's), records what each create was sent;
    raises an error naming the key at call `fail_at`."""

    def __init__(self, fail_at=None, extra_tokens=0):
        self.created, self.fail_at, self.extra = [], fail_at, extra_tokens
        outer = self

        class Messages:
            def count_tokens(self, **params):
                return SimpleNamespace(input_tokens=len(params["messages"][0]["content"]) // 4 + 10 + outer.extra)

            def create(self, max_tokens, temperature, **params):
                outer.created.append({"max_tokens": max_tokens, "temperature": temperature,
                                      "system": params.get("system"), "user": params["messages"][0]["content"],
                                      "model": params["model"]})
                if outer.fail_at is not None and len(outer.created) == outer.fail_at:
                    raise RuntimeError("credit balance too low for key " + FAKE_KEY)
                text = StandIn(READER, None).generate(params.get("system"), params["messages"][0]["content"], max_tokens)["text"]
                return SimpleNamespace(content=[SimpleNamespace(type="text", text=text)], stop_reason="end_turn",
                                       usage=SimpleNamespace(input_tokens=100, output_tokens=20,
                                                             cache_read_input_tokens=0, cache_creation_input_tokens=0))

        class Models:
            def retrieve(self, model):
                return SimpleNamespace(to_dict=lambda mode=None: {"id": model})

        self.messages, self.models = Messages(), Models()


def _cloud_pass(folder, client, cap=10.0, approved="9 November 2026 09:00", out=None, chunk=36):
    prompts, store, prices, model = _cloud_setup(folder)
    return cpc.run(prompts, out or folder / "cloud_run", cap_usd=cap, total_usd=20.0, prices=prices,
                   deprecation_checked="https://example.invalid/deprecations, 2026-11-09, not deprecated",
                   seckin_approved=approved, chunk_prompts=chunk, keys={"ANTHROPIC_API_KEY": FAKE_KEY}, client=client,
                   list_models=lambda backend, keys: [model], store=store)


def _cloud_setup(folder):
    import cloud_reference as cref
    builds = _builds(folder) if not (folder / "build_cladder").exists() else {n: folder / ("build_" + n) for n in cp.DATASETS}
    prompts = folder / "prompts.json"
    if not prompts.exists():
        value = cp.build([builds[n] for n in cp.DATASETS], prompts)
        StandIn.table = _table(builds)
        StandIn.fields_text = {i: v["fields_text"] for i, v in value["items"].items()}
    store = folder / "spend.jsonl"
    if not store.exists():
        # D-S121: the store's own ceiling line, and the FOR_SECKIN heading with Seckin's yes under it
        store.write_text(json.dumps({"event": "ceiling", "ceiling_usd": 100.0, "warning_usd": 90.0,
                                     "time_utc": "2026-11-09T00:00:00+00:00"}) + "\n", encoding="utf-8")
        (folder / "FOR_SECKIN.md").write_text("## 9 November 2026 09:00\n\nSeckin: evet (9 November 2026 09:05)\n\n"
                                              "## 9 November 2026 10:00\n\nSeckin: evet (9 November 2026 10:05)\n",
                                              encoding="utf-8")
    row = json.loads(cref.PRICES_PATH.read_text(encoding="utf-8"))["models"]
    model = sorted(row)[0]
    prices = {"input_per_mtok": row[model]["input_per_mtok"], "output_per_mtok": row[model]["output_per_mtok"],
              "source": row[model]["source"]}
    return prompts, store, prices, model


def observe_cloud_judged():
    with _folder() as folder:
        client = FakeClient()
        m = _cloud_pass(folder, client)
        judged = cp.judge(folder / "prompts.json", folder / "cloud_run", folder / "judged")
        value = json.loads((folder / "prompts.json").read_text(encoding="utf-8"))
        sent = {(c["system"], c["user"]) for c in client.created}
        return {"complete": m["complete"], "counts": judged["counts"],
                "turns_as_sealed": sent == {(p["system"], p["user"]) for p in value["prompts"]},
                "settings": sorted({(c["temperature"], c["max_tokens"]) for c in client.created})}


CLOUD_JUDGED = {"complete": True, "counts": {"b1:labelled": 17, "b1:undecided": 1, "fields:computed": 17, "fields:refused": 1},
                "turns_as_sealed": True, "settings": [(0, 2048)]}


def observe_cloud_cap():
    """The provider counts more input than the planning estimate, so the call's own cap check
    stops the pass before its first request; a resumed pass with room finishes."""
    with _folder() as folder:
        first = _cloud_pass(folder, FakeClient(extra_tokens=4000), cap=0.07, chunk=1)
        second = _cloud_pass(folder, FakeClient(), cap=10.0)
        lines = [l for l in (folder / "spend.jsonl").read_text(encoding="utf-8").splitlines()
                 if l.strip() and json.loads(l).get("event") == "close"]
        return {"first": [first["complete"], str(first["stopped"]).split(":")[0], len(first["rows"])],
                "second": [second["complete"], second["resumed"], len(second["rows"])], "spend_lines": len(lines)}


CLOUD_CAP = {"first": [False, "cap", 0], "second": [True, 0, 36], "spend_lines": 2}


def observe_cloud_chunks():
    """Chunks: a pass asks at most its chunk and is incomplete n of N; the next chunk finishes; a
    chunk whose worst case passes 90 percent of the cap is refused before any request."""
    with _folder() as folder:
        first = _cloud_pass(folder, FakeClient(), chunk=10)
        record = json.loads((folder / "cloud_run" / "cloud_pass.json").read_text(encoding="utf-8"))
        second = _cloud_pass(folder, FakeClient(), chunk=30)
        too_big = _error(lambda: _cloud_pass(folder, FakeClient(), cap=1.0, chunk=36, out=folder / "other_run",
                                                  approved="9 November 2026 10:00"))
        return {"first": [first["complete"], str(first["stopped"]).split(":")[0], record["answered"], record["of"]],
                "second": [second["complete"], second["resumed"], len(second["rows"])], "too_big": too_big}


CLOUD_CHUNKS = {"first": [False, "chunk", 10, 36], "second": [True, 10, 36], "too_big": "failed: Stop"}


def observe_cloud_error():
    with _folder() as folder:
        try:
            m = _cloud_pass(folder, FakeClient(fail_at=5))
        except Exception as exc:
            return {"failed": type(exc).__name__}
        text = (folder / "cloud_run" / cp.MEASUREMENT_FILE).read_text(encoding="utf-8")
        return {"complete": m["complete"], "stopped": str(m["stopped"]).split(":")[0], "rows": len(m["rows"]),
                "key_written": FAKE_KEY in text or FAKE_KEY in (folder / "cloud_run" / "cloud_pass.json").read_text(encoding="utf-8")}


CLOUD_ERROR = {"complete": False, "stopped": "provider", "rows": 4, "key_written": False}


def observe_cloud_refusals():
    with _folder() as folder:
        return [_error(lambda: _cloud_pass(folder, FakeClient(), out=ROOT / "output" / "causal_cloud_check")),
                _error(lambda: _cloud_pass(folder, FakeClient(), approved=""))]


CLOUD_REFUSALS = ["failed: Stop", "failed: Stop"]


# --- role R's store form (D-1224) ------------------------------------------
ROLE_HEADING = "9 November 2026 09:00"


def _role_pass(folder, opened, chunk=36, budget_left=None, spend_name="spend_1.jsonl", lead_store=None):
    """Role R's form on the fixture. Its own clone reaches no lead store: store_path names an absent file,
    unless `lead_store` stands for a tree that does reach it."""
    prompts, _store, prices, model = _cloud_setup(folder)
    back = folder / "R_handback"
    back.mkdir(exist_ok=True)
    copy = back / "for_seckin_copy.md"
    if not copy.exists():
        shutil.copyfile(folder / "FOR_SECKIN.md", copy)
    spend = back / spend_name
    seen = folder / "absent" / "store.jsonl" if lead_store is None else lead_store
    with patch.object(cpc.cref.spend, "store_path", lambda root: seen):
        m = cpc.run(prompts, folder / opened["run_folder"], cap_usd=opened["cap_usd"], total_usd=20.0, prices=prices,
                    deprecation_checked="https://example.invalid/deprecations, 2026-11-09, not deprecated",
                    seckin_approved=ROLE_HEADING, chunk_prompts=chunk, keys={"ANTHROPIC_API_KEY": FAKE_KEY},
                    client=FakeClient(), list_models=lambda backend, keys: [model],
                    role_run_id=opened["role_run_id"], chain_run_ids=opened["chain_run_ids_before"],
                    budget_left_usd=opened["budget_left_usd"] if budget_left is None else budget_left,
                    spend_file=spend, for_seckin=copy)
    return m, spend


def _close(store, spend):
    """The lead: the handed-back file into the drop folder, closed by the existing tool."""
    drop = cpc.cref.spend.handback_dir(store)
    drop.mkdir(exist_ok=True)
    shutil.copyfile(spend, drop / spend.name)
    return cpc.cref.spend.append_handed_back(store, drop / spend.name)


def _lines(path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def observe_role_form():
    """The lead opens a part's intent, role R's pass writes its own spend file and never the store, the
    existing close tool appends it; the next part names the first in its chain and closes too."""
    with _folder() as folder:
        _prompts, store, _prices, _model = _cloud_setup(folder)
        first = cpc.open_role_r(10.0, 20.0, ROLE_HEADING, "role_run", store=store)
        before = len(_lines(store))
        m1, spend1 = _role_pass(folder, first, chunk=10)
        untouched = len(_lines(store)) == before
        rows = _lines(spend1)
        closed = _error(lambda: _close(store, spend1))
        try:
            second = cpc.open_role_r(10.0, 20.0, ROLE_HEADING, "role_run", store=store)
            m2, spend2 = _role_pass(folder, second, chunk=30, spend_name="spend_2.jsonl")
            later = [second["chain_run_ids_before"] == [first["role_run_id"]], m2["complete"],
                     _error(lambda: _close(store, spend2))]
        except Exception as exc:
            later = "failed: " + type(exc).__name__
        state = cpc.cref.spend.state(store)
        return {"first": [m1["complete"], str(m1["stopped"]).split(":")[0]], "store_untouched_by_role": untouched,
                "spend_file": [len(rows), any("event" in r for r in rows), sorted({r.get("kind") for r in rows}),
                               [r["run_id"] for r in rows] == [first["role_run_id"]]],
                "closed": closed, "later": later, "running_caps_usd": state["running_caps_usd"],
                "intent_kinds": sorted({r["kind"] for r in _lines(store) if r.get("event") == "intent"})}


ROLE_FORM = {"first": [False, "chunk"], "store_untouched_by_role": True,
             "spend_file": [1, False, ["causal_probe_cloud"], True], "closed": "accepted",
             "later": [True, True, "accepted"], "running_caps_usd": 0.0, "intent_kinds": ["cloud-reference-b1-role-c"]}


def observe_role_refusals():
    with _folder() as folder:
        _prompts, store, _prices, _model = _cloud_setup(folder)
        opened = cpc.open_role_r(10.0, 20.0, ROLE_HEADING, "role_run", store=store)
        stranger = dict(opened, role_run_id="role-c-000000000000")
        return {"reachable": _error(lambda: _role_pass(folder, opened, lead_store=store)),
                "over_budget": _error(lambda: _role_pass(folder, opened, budget_left=5.0, spend_name="spend_b.jsonl")),
                "window": _error(lambda: cpc.open_role_r(10.0, 12.0, ROLE_HEADING, "role_run", store=store)),
                "unopened": _error(lambda: _close(store, _role_pass(folder, stranger, spend_name="spend_u.jsonl")[1]))}


ROLE_REFUSALS = {"reachable": "failed: Stop", "over_budget": "failed: Stop", "window": "failed: Stop",
                 "unopened": "failed: SpendStoreError"}


FROZEN = ("scripts/causal_engine.py", "benchmark/baselines/causal_probe.py", "benchmark/baselines/causal_probe_prompt.json",
          "benchmark/baselines/b1_prompt.json", "benchmark/baselines/bare_model.py", "benchmark/baselines/python_only.py",
          "benchmark/baselines/replay_prompts.py", "benchmark/adapters/common/prompt.py",
          "benchmark/adapters/common/bundle.py", "benchmark/adapters/common/ids.py",
          "benchmark/adapters/common/mapping.py", "benchmark/adapters/common/metrics.py",
          "benchmark/adapters/common/cli.py", "benchmark/adapters/common/compare.py",
          "benchmark/adapters/common/leakage.py", "benchmark/adapters/common/overlap.py",
          "benchmark/adapters/cladder/adapter.py", "benchmark/adapters/corr2cause/adapter.py",
          "scripts/decoding_policy.py", "config/decoding_policy.json", "tuning/producer_v3/evaluation_protocol.json",
          "scripts/final_models.py", "config/final_models.json", "scripts/pipeline.py", "config/agent_registry.json",
          "config/local_models.json", "scripts/reply_records.py", "scripts/embedding_store.py", "tools/stage_workload.py",
          "benchmark/baselines/causal_probe_cloud.py", "benchmark/baselines/causal_probe_cloud.json",
          "benchmark/baselines/causal_probe_cloud_budget.json", "benchmark/baselines/cloud_reference.py",
          "benchmark/baselines/cloud_reference_prices.json", "scripts/model_registry.py")
SCORER = "benchmark/adapters/common/compare.py"


def observe_digest():
    """Every frozen file's digest equals the one the plan's freeze table records, the scorer's
    row (compare.py) included."""
    rows = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|", PLAN.read_text(encoding="utf-8"), re.M))
    return {"recorded": sorted(rows) == sorted(FROZEN),
            "equal": all(rows.get(name) == cp.file_digest(ROOT / name) for name in FROZEN),
            "scorer": rows.get(SCORER) == cp.file_digest(ROOT / SCORER)}


@contextlib.contextmanager
def _attr(obj, name, value):
    with patch.object(obj, name, value):
        yield


def _skip_records(*args, **kwargs):
    return "call-not-written-" + str(kwargs.get("doc_id"))


def _proofs():
    return [
        ("the B1 prompt is bare_model's", observe_b1_is_bare_models, None,
         lambda: _attr(cp, "render_b1", lambda spec, item: (rules_text.render_system(spec, item["benchmark"]), "DOCUMENT\n" + item["fields_text"]))),
        ("no answer key reaches the prompts", observe_no_key, {"without_keys": "accepted", "same_file": True},
         lambda: _attr(cp, "bundle_inputs", _reads_the_key)),
        ("a prompt is its template's rendering", observe_tamper, "refused: a prompt is not its template's rendering",
         lambda: _attr(cp, "matches_rendering", lambda prompt, system, user: True)),
        ("the config's example computes and the allowances match", observe_config,
         ["refused: the invented example of cladder does not compute", "refused: the two arms' output allowances differ"],
         lambda: _attr(cp.causal_engine, "answer", lambda fields: {"refused": None, "answer": "yes"})),
        ("the replay pass hands the file to the probe", observe_dispatch, {"load": "accepted", "run_dispatch": True},
         lambda: _attr(replay_prompts, "is_causal_probe", lambda path: False)),
        ("one reply record per prompt", observe_records, {"records": True, "complete": True, "measurement_file": True},
         lambda: _attr(reply_records, "write", _skip_records)),
        ("the engine answers, through label-fields", observe_fields_classes,
         {"1": ("CLEAR", "fields_computed"), "2": ("ABSTAIN", "fields_refused"), "4": ("CLEAR", "fields_computed")},
         lambda: _attr(cp.causal_engine, "answer", lambda fields: {"refused": None, "answer": fields.get("answer", "yes"), "strategy": "model"})),
        ("an engine refusal is ABSTAIN", observe_fields_classes,
         {"1": ("CLEAR", "fields_computed"), "2": ("ABSTAIN", "fields_refused"), "4": ("CLEAR", "fields_computed")},
         lambda: _attr(cp.causal_engine, "answer", lambda fields: {"refused": None, "answer": "yes", "strategy": "guess"})),
        ("B1's labels where bare_model's are read", observe_b1_classes, {"1": "CLEAR", "3": "UNDECIDED"},
         lambda: _attr(cp, "b1_label", lambda spec, item, text, real=cp.b1_label: dict(real(spec, item, text), label="yes", abstain=False))),
        ("the pinned engine", lambda: _error(_judge_other_engine), "refused: the causal engine is not the one the prompts file pinned",
         lambda: _attr(cp, "engine_matches", lambda value: True)),
        ("the primary rule at its alpha", observe_decision, DECISION, lambda: _attr(cmp, "PRIMARY_ALPHA", 0.01)),
        ("the secondary family under Holm", observe_decision, DECISION, lambda: _attr(cmp, "holm", lambda pvalues: dict(pvalues))),
        ("FIELDS against B1 or nothing", observe_decision, DECISION, lambda: _attr(cmp, "FIELDS_ARM", "B1")),
        ("a partial comparison is refused", observe_incomplete,
         {"drawn": 11, "mismatch": "refused: the sample file's drawn counts do not equal its ids", "short": "refused: the cladder comparison is partial (items_10_of_11_planned)",
          "left_out": "refused: the cladder comparison is partial (items_in_one_arm_only)"},
         lambda: _attr(cmp, "complete", lambda block, name, planned: (True, None))),
        ("Corr2Cause's primary: the interval above zero", observe_decision, DECISION,
         lambda: _attr(cmp, "interval_above_zero", lambda p: p["difference"] > 0)),
        ("leakage: an exact copy of a part", observe_leakage, LEAKAGE,
         lambda: _attr(leakage, "doc_texts", lambda doc, real=leakage.doc_texts: (real(doc)[0], [], real(doc)[2]))),
        ("leakage: a shared 8-word run", observe_leakage, LEAKAGE,
         lambda: _attr(leakage.overlap, "shingle_hashes", lambda text: set())),
        ("leakage: an embedding near-duplicate at the written threshold", observe_leakage, LEAKAGE,
         lambda: _attr(leakage, "EMBED_COSINE", 1.01)),
        ("leakage: both sides embed with one model or neither", observe_leak_refusals, LEAK_REFUSALS,
         lambda: _attr(leakage, "embedding_sides_agree", lambda data, embed: None)),
        ("a chunk of another model never merges", observe_resume, RESUME,
         lambda: _attr(cp, "same_run", lambda earlier, model_id, decoding: None)),
        ("a resumed pass asks only what was not answered", observe_resume, RESUME,
         lambda: _attr(cp, "resumable_rows", lambda out, sha, prompts: {})),
        ("a backend's stop ends the pass cleanly", observe_resume, RESUME,
         lambda: _attr(cp, "BackendStop", type("OtherStop", (Exception,), {}))),
        ("the cloud pass is judged as a local one, sent as sealed at temperature 0", observe_cloud_judged, CLOUD_JUDGED,
         lambda: _attr(cpc.CloudBackend, "_params", lambda self, system, user: {"model": self.model,
                                                                                "messages": [{"role": "user", "content": user}]})),
        ("a cloud chunk is asked, reported incomplete n of N, and the next finishes", observe_cloud_chunks, CLOUD_CHUNKS,
         lambda: _attr(cp, "chunk_full", lambda asked, limit: False)),
        ("a cloud chunk above 90 percent of the cap is refused", observe_cloud_chunks, CLOUD_CHUNKS,
         lambda: _attr(cpc, "check_chunk", lambda prompts, chunk, prices, cap: 0.0)),
        ("the cloud cap stops cleanly and a resumed pass finishes", observe_cloud_cap, CLOUD_CAP,
         lambda: _attr(cpc.cref, "call_fits", lambda spent, worst, cap: True)),
        ("a provider error stops the cloud pass cleanly", observe_cloud_error, CLOUD_ERROR,
         lambda: _attr(cpc, "provider_stop", lambda exc, key: exc)),
        ("no key is written by the cloud pass", observe_cloud_error, CLOUD_ERROR,
         lambda: _attr(cpc.cref, "scrub", lambda text, key: str(text))),
        ("the cloud pass refuses a folder in the repository", observe_cloud_refusals, CLOUD_REFUSALS,
         lambda: _attr(cpc, "outside_repository", lambda out, root=None: Path(out).resolve())),
        ("the cloud pass refuses without Seckin's yes", observe_cloud_refusals, CLOUD_REFUSALS,
         lambda: _attr(cpc.cref, "check_approval", lambda text, path: {"heading": "stub", "named": text})),
        ("role R's form refuses where the lead's store is reachable", observe_role_refusals, ROLE_REFUSALS,
         lambda: _attr(cpc, "lead_store_reachable", lambda root: False)),
        ("the lead's role R intent holds the part to the credit window", observe_role_refusals, ROLE_REFUSALS,
         lambda: _attr(cpc, "credit_check", lambda cap, credit, store: {"credit_left_usd": 99.0})),
        ("the lead's role R intent is the kind the existing close tool appends", observe_role_form, ROLE_FORM,
         lambda: _attr(cpc, "ROLE_KIND", cpc.KIND)),
        ("a later role R part names the earlier ones under one approval", observe_role_form, ROLE_FORM,
         lambda: _attr(cpc, "chain_of", lambda store, run_folder, approval: [])),
        ("a mix file is read row by row, never as one row", observe_rows_of, ROWS_OF,
         lambda: _attr(leakage, "rows_of", lambda path: [json.loads(Path(path).read_text(encoding="utf-8").splitlines()[0])])),
        ("one embedding device for both sides", observe_leak_refusals, LEAK_REFUSALS,
         lambda: _attr(leakage, "embedding_sides_agree", lambda data, embed, real=leakage.embedding_sides_agree:
                       real(data, embed) if getattr(embed, "device", None) is None else None)),
        ("the GPU is used for embeddings only when nvidia-smi shows it idle", observe_gpu_idle, GPU_IDLE,
         lambda: _attr(leakage, "gpu_idle", lambda run=None, real=leakage.gpu_idle: (True, real(run)[1]))),
        ("the frozen files are the ones the plan records", observe_digest, {"recorded": True, "equal": True, "scorer": True},
         lambda: _attr(cp, "file_digest", lambda path: "0" * 64)),
    ]


def run_checks():
    results = []
    for name, observe, expected, neutralise in _proofs():
        if expected is None:
            expected = {"b1_prompts": observe()["b1_prompts"], "all_bare_models": True}
        results.append(prove_effect(name=name, validate=lambda: causal_engine.SCHEMA_VERSION == "causal-fields-v1",
                                    observe=observe,
                                    check=lambda observe=observe, expected=expected, name=name:
                                    ("PASS" if observe() == expected else "FAIL", name),
                                    neutralise=neutralise))
    return "PASS", ("%d proofs, each neutralise, fail, restore, pass, on the adapters' invented fixtures and a stand-in "
                    "model (no model, no data): B1's prompt is bare_model's own, no answer key reaches the prompts, a "
                    "prompt held to its rendering, the example computing and the allowances equal, the replay "
                    "hand-over, one reply record per prompt, the engine's answer through label-fields, a refusal as "
                    "ABSTAIN, B1's labels where bare_model's are read, the pinned engine, the primary rule, Holm, "
                    "FIELDS against B1, Corr2Cause's paired-bootstrap primary, the leakage proof's three tests and its refusals, "
                    "role R's store form (D-1224), and the freeze table") % len(results)


if __name__ == "__main__":
    print(run_checks())
