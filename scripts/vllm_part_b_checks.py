"""Proofs of vLLM part B (D-630, v1.05 A2), on fixtures only: no vLLM, no model, no GPU, no launch. Each
proof runs the real code, is neutralised (the property it guards broken) and must fail, then is restored
and passes. Part B is off unless the sealed job names the operator's decision ids (PREFILL-E); the id
these fixtures use, FIXTURE_DECISION, is a placeholder of the right form, not a recorded decision.

  producer:  the tuned producer routed with its adapter, under the DECODING-B constraint the server
             rebuilds from the rendered prompt (digests equal the runner's), recorded with its decision;
             without the decision the producer is refused as in part A.
  server:    the real scripts/vllm_server.py on a fake vLLM batches the requests waiting together into
             one engine call under the adapter's LoRA, each reply naming its wave; batch 1 is serial.
  link:      vllm_link.WaveLink keeps several calls in flight, hands each reply to its own call in any
             order, and a hand-back waits for the calls in flight.
  scheduler: a lane with in_flight N runs up to N concurrent (vLLM-routed) tasks at once and every
             other task alone; semantic_waves records the calls in flight per wave; off by default.
  sealer:    tools/prepare_ordinary_final_run.py seals part B only with its decision ids, the part A job
             byte for byte unchanged without them; the bound runner admits the block unchanged.

    py -3.12 -X utf8 scripts/vllm_part_b_checks.py
"""
from __future__ import annotations

import contextlib
import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _p in (str(HERE), str(ROOT / "benchmark" / "baselines"), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import vllm_link  # noqa: E402

FIXTURE_DECISION = "D-000"      # a placeholder of the decision form; no recorded decision has this id
EOS = [7]
# What a neutralisation changes inside a proof (patched with patch.dict, so it works under any module name).
_NEUTRAL = {}


def neutralised(prove, *patches):
    """Run `prove` with each patch applied: it must fail (AssertionError or the route's refusal)."""
    with contextlib.ExitStack() as stack:
        for p in patches:
            stack.enter_context(p)
        try:
            prove()
        except (AssertionError, vllm_link.LinkError, RuntimeError):
            return
    raise AssertionError("the proof passed with its property neutralised")


def cycle(name, prove, *patches):
    """Neutralised (must fail), restored (must pass): one check's verdict."""
    neutralised(prove, *patches)
    prove()
    return "PASS", "%s: neutralised it failed, restored it passed" % name


# ---------------------------------------------------------------- producer route

def _producer_fixture():
    import compact_contracts as cc
    import contract_decoding_checks as cdc
    owned, citable = cdc.owned_spans()
    source = [(s.id, s.text.replace("recorded.", "recorded (REF-0001).") if s.id == "s0" else s.text + " (REF-0002)")
              for s in owned]
    payload = cc.validated_payload(source, [("s80", "Context.")], ["REF-0001", "REF-0002"])
    import dataclasses
    owned = [dataclasses.replace(s, text=text) for s, (_, text) in zip(owned, source)]
    return owned, citable, cc.validated_system(), cc.canonical(payload), cdc


class ProducerLink:
    """What a server answers: the reply's ids and the constraint record the real server-side Slot builds
    (vllm_constraint.Slot, contract_decoding.for_prompt from the rendered prompt)."""

    def __init__(self, tok, reply_text):
        self.tok, self.reply_text, self.requests = tok, reply_text, []
        self.hello = {"versions": {"vllm": "stand-in"}, "start_seconds": 1.0,
                      "loaded": {"quantization": "bitsandbytes", "dtype": "torch.bfloat16", "batch_invariant_mode": True}}

    def generate(self, ids, max_new_tokens, eos, constraint=None, seconds=None):
        import vllm_constraint
        self.requests.append(dict(ids=list(ids), eos=list(eos), constraint=constraint))
        record = None
        if constraint is not None:
            slot = vllm_constraint.Slot(dict(constraint, key="part-b", prompt_tokens=len(ids), eos=eos), self.tok)
            vllm_constraint.COUNTS.pop("part-b", None)
            record = dict(slot.constraint.summary(), steps=1, interventions=0)
        out = self.tok.encode(self.reply_text)[:max_new_tokens] + [eos[0]]
        return {"op": "reply", "id": "r1", "token_ids": out, "finish_reason": "stop", "seconds": 0.5,
                "constraint": record, "wave": {"size": 2, "index": 1}, "in_flight_at_send": 2}


def producer_call(sealed, mode="final"):
    """One call_local of the compact producer (PROCESSOR on local_producer, bound) through the route.
    Returns (result, link, starts, records)."""
    import agent_wrapper
    import final_models
    import vllm_route
    import vllm_replay
    owned, citable, system, user, cdc = _producer_fixture()
    tok = cdc.FixtureTokenizer()
    nf4 = {"quant_method": "bitsandbytes", "bnb_4bit_quant_type": "nf4", "compute_dtype": "bfloat16"}
    replay = SimpleNamespace(quantisation=lambda path: (nf4, None), dtype_refusal=vllm_replay.dtype_refusal,
                             vllm_dtypes=vllm_replay.vllm_dtypes)
    config = SimpleNamespace(max_position_embeddings=10 ** 6, num_hidden_layers=2, num_attention_heads=2,
                             num_key_value_heads=2, hidden_size=8)
    link, starts = ProducerLink(tok, cdc.VALID), []
    with tempfile.TemporaryDirectory() as tmp:
        adapter = Path(tmp) / "checkpoint-168"
        adapter.mkdir()
        (adapter / "adapter_model.safetensors").write_bytes(b"\0" * 4096)
        (adapter / "adapter_config.json").write_text(json.dumps({"r": 16}), encoding="utf-8")
        spec = {"model_id": "fixture-producer", "revision": "rev", "checkpoint": 168,
                "files": {"adapter": {"sha256": "a" * 64}, "adapter_config": {"sha256": "c" * 64}}}
        paths = {"adapter": adapter / "adapter_model.safetensors", "adapter_config": adapter / "adapter_config.json"}
        w = object.__new__(agent_wrapper.AgentWrapper)
        w.name, w.backend, w.model, w.cost_tracker = "PROCESSOR", "local_producer", "fixture-producer", None
        w.contract = {}
        w._optimized_semantics = True
        w._compact_messages = (system, user, None)
        w._owned_source_spans = owned
        w._compact_grounding = citable
        w.run_context = SimpleNamespace(run_dir=tmp, run_id="fixture", logs_dir=lambda: Path(tmp) / "logs")
        env = {vllm_link.AGENTS_ENV: "PROCESSOR", vllm_link.PYTHON_ENV: sys.executable, "SHIMMER_MODEL_MODE": mode,
               vllm_link.JOB_ENV: json.dumps(sealed)}

        def start(m, p, t, log_dir=None, target=None):
            starts.append(dict(model=m, checkpoint=str(p), target=target,
                               job=vllm_route.job_for(m, p, t, target) if target else None))
            return link
        tamper = _NEUTRAL.get("target")
        real_target_of = vllm_route.target_of
        target_of = real_target_of if tamper is None else (lambda *a: dict(real_target_of(*a), **tamper))
        with patch.dict(os.environ, env), \
                patch.object(agent_wrapper, "_load_qwen", side_effect=AssertionError("transformers load on a routed call")), \
                patch.object(final_models, "resident", side_effect=AssertionError("transformers load on a routed call")), \
                patch.object(agent_wrapper, "_local_checkpoint_path", lambda m: "/models/fixture-base"), \
                patch.object(final_models, "verify", lambda role: (spec, paths)), \
                patch.object(final_models, "base_path", lambda role, s: Path("/models/fixture-producer-base")), \
                patch.object(vllm_route, "tokenizer", lambda m, p: (tok, config)), \
                patch.object(vllm_route, "_replay", lambda: SimpleNamespace(**vars(replay), _observer=lambda: "obs")), \
                patch.object(vllm_route, "checkpoint_penalty", lambda p: 1.0), \
                patch.object(vllm_route, "table_digest", lambda t: "t" * 64), \
                patch.object(vllm_route, "card_bytes", lambda: 24 * 2 ** 30), \
                patch.object(vllm_route, "target_of", target_of), \
                patch.object(vllm_route, "start", start):
            result = w.call_local(user, system=system, max_new_tokens=cdc.CAP)
        records = [json.loads(p.read_text(encoding="utf-8")) for p in (Path(tmp) / "audit" / "model_replies").glob("*.json")]
    return result, link, starts, records


def _sealed(**over):
    found = {"dtype": "float16", "max_model_len": 32768, "gpu_memory_utilization": 0.7, "request_seconds": 600,
             "batch": 1, "batch_invariant": True, "producer_decision": FIXTURE_DECISION, "producer_dtype": "bfloat16"}
    found.update(over)
    return {k: v for k, v in found.items() if v is not None}


def prove_producer():
    import vllm_constraint
    result, link, starts, records = producer_call(_sealed())
    assert result.ok, result.error
    (sent,) = link.requests
    assert sent["constraint"]["agent"] is None and "<user>" in sent["constraint"]["prompt"], sent["constraint"]
    (start,) = starts
    job = start["job"]
    assert job is not None, "the server was started without the producer's adapter"
    assert job["adapter"] and job["adapter"].endswith("checkpoint-168") and job["lora_rank"] == 16, job
    assert job["dtype"] == "bfloat16" and start["checkpoint"].replace("\\", "/") == "/models/fixture-producer-base", start
    (record,) = records
    attention = record["attention"]
    assert attention["engine"] == "vllm" and attention["engine_decision"] == FIXTURE_DECISION, attention
    assert attention["adapter"] == {"checkpoint": 168, "sha256": "a" * 64, "lora_rank": 16}, attention
    assert attention["dtypes"]["vllm_dtype"] == "bfloat16", attention
    assert attention["engine_wave"] == {"size": 2, "index": 1} and attention["in_flight_at_send"] == 2, attention
    constraint = result.usage["decoding_constraint"]
    assert constraint["runner_source"] == "binding" and constraint["contract_sha256"], constraint   # the runner's own
    assert result.usage["engine"] == "vllm" and result.usage["finish_reason"] == "eos", result.usage
    # Off: without the producer decision the producer is refused exactly as part A refuses it.
    off, link_off, starts_off, _ = producer_call(_sealed(producer_decision=None, producer_dtype=None))
    assert not off.ok and "part A routes local_auditor only" in off.error and not link_off.requests, off.error
    # A decision that is not a recorded id is refused, never read as absent.
    bad, link_bad, _, _ = producer_call(_sealed(producer_decision="soon"))
    assert not bad.ok and "not a recorded decision id" in bad.error and not link_bad.requests, bad.error
    assert vllm_constraint.COUNTS.get("part-b") is None


def run_producer_check():
    """The neutralisation drops the adapter from the target: the server would serve the bare base model."""
    return cycle("the producer route", prove_producer,
                 patch.dict(_NEUTRAL, target={"adapter": None, "lora_rank": None}))


# ---------------------------------------------------------------- the server, batching waves

def _fake_files():
    import vllm_server_checks as vsc
    files = dict(vsc.FAKE_FILES)
    files["vllm/__init__.py"] = vsc.FAKE_VLLM.replace(
        '    def generate(self, prompts, params, lora_request=None, use_tqdm=False):\n        import vllm_constraint\n',
        '    def generate(self, prompts, params, lora_request=None, use_tqdm=False):\n        import vllm_constraint, time\n'
        '        time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))\n').replace(
        '_log({"ids": ids,', '_log({"batch": len(prompts), "ids": ids,')
    assert files["vllm/__init__.py"] != vsc.FAKE_VLLM and '"batch": len(prompts)' in files["vllm/__init__.py"]
    files["vllm/lora/__init__.py"] = ""
    files["vllm/lora/request.py"] = ("class LoRARequest(list):\n    def __init__(self, name, number, path):\n"
                                     "        super().__init__([name, number, path])\n")
    return files


@contextlib.contextmanager
def wave_session(server=None, **over):
    import vllm_server_checks as vsc
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = Path(d)
        for name, text in _fake_files().items():
            (d / "fake" / name).parent.mkdir(parents=True, exist_ok=True)
            (d / "fake" / name).write_text(text, encoding="utf-8")
        environ = dict(os.environ, PYTHONPATH=str(d / "fake"), FAKE_VLLM_LOG=str(d / "fake.log"),
                       SHIMMER_VLLM_LOG_DIR=str(d), HF_HUB_OFFLINE="1", VLLM_BATCH_INVARIANT="1", FAKE_SLEEP="0.6")
        job = vsc.job(**over)
        sealed = {"batch": job["batch"], "batch_decision": FIXTURE_DECISION, "batch_invariant": True}
        link = vllm_link.link_class(sealed)(sys.executable, job, script=server or vsc.SERVER, env=environ,
                                            hello_seconds=120)

        def rows():
            log = d / "fake.log"
            return [json.loads(x) for x in log.read_text().splitlines()] if log.is_file() else []
        try:
            yield link, rows
        finally:
            link.close()


def _together(link, prompts):
    replies, errors = {}, []

    def one(ids):
        try:
            replies[tuple(ids)] = link.generate(ids, 8, EOS, seconds=30)
        except Exception as exc:  # noqa: BLE001 - recorded for the assertion
            errors.append(exc)
    threads = [threading.Thread(target=one, args=(p,)) for p in prompts]
    for t in threads:
        t.start()
        time.sleep(0.05)
    for t in threads:
        t.join(60)
    assert not errors, errors
    return replies


def prove_server_waves(server=None):
    prompts = [[1, 2], [3], [4, 5, 6]]
    with wave_session(server, batch=3, adapter="/adapters/checkpoint-168", lora_rank=16) as (link, rows):
        assert isinstance(link, vllm_link.WaveLink)
        replies = _together(link, prompts)
        for ids in prompts:      # every call has its own reply, whatever wave it ran in
            reply = replies[tuple(ids)]
            assert reply["token_ids"] == [i + 100 for i in ids], reply
            assert 1 <= reply["wave"]["size"] <= 3 and reply["in_flight_at_send"] >= 1, reply
        logged = rows()
        assert len(logged) == 3 and all(r["lora"] == ["adapter", 1, "/adapters/checkpoint-168"] for r in logged), logged
        assert max(r["batch"] for r in logged) >= 2, logged          # calls that waited together ran together
        assert link.peak_in_flight >= 2, link.peak_in_flight
    with wave_session(server) as (link, rows):     # batch 1: the serial link and protocol, no wave field
        assert type(link) is vllm_link.Link
        reply = link.generate([1, 2], 8, EOS)
        assert "wave" not in reply and reply["token_ids"] == [101, 102] and rows()[0]["batch"] == 1, reply
        assert rows()[0]["lora"] is None


def run_server_wave_check():
    import vllm_server_checks as vsc
    holder = {}

    def broken():
        with tempfile.TemporaryDirectory() as d:
            holder["server"] = vsc.edited(d, "while len(lines) < bound:", "while False:")
            prove_server_waves(holder["server"])
    try:
        broken()
    except AssertionError:
        prove_server_waves()
        return "PASS", "the server's waves: neutralised (no drain) it failed, restored it passed"
    raise AssertionError("the server proof passed with its wave drain neutralised")


# ---------------------------------------------------------------- the link

FAKE_SERVER = r'''
import json, sys, time
MARK = "VLLM_LINK "
def say(m):
    sys.stdout.write(MARK + json.dumps(m, sort_keys=True, separators=(",", ":")) + "\n"); sys.stdout.flush()
job = json.loads(sys.stdin.readline())
say({"op": "hello", "protocol": job["protocol"], "token_table_sha256": job["token_table_sha256"]})
held = []
for line in sys.stdin:
    req = json.loads(line)
    if req.get("op") == "shutdown":
        break
    held.append(req)
    if len(held) == 2:                 # answer the two calls in flight in the reverse order
        time.sleep(0.3)
        for r in reversed(held):
            say({"op": "reply", "id": r["id"], "token_ids": [i + 100 for i in r["token_ids"]], "finish_reason": "stop",
                 "seconds": 0.3, "constraint": None, "wave": {"size": 2, "index": held.index(r)}})
        held = []
'''


def _fake_job():
    import vllm_server_checks as vsc
    return vsc.job(batch=2)


def prove_wave_link(link_type=None):
    with tempfile.TemporaryDirectory() as d:
        script = Path(d) / "fake_server.py"
        script.write_text(FAKE_SERVER, encoding="utf-8")
        kind = link_type or _NEUTRAL.get("link_type") or vllm_link.WaveLink
        link = kind(sys.executable, _fake_job(), script=script, hello_seconds=60)
        try:
            replies = _together(link, [[1], [2, 3]])
            assert replies[(1,)]["token_ids"] == [101] and replies[(2, 3)]["token_ids"] == [102, 103], replies
            assert link.peak_in_flight == 2, link.peak_in_flight
            # A hand-back (yield_card enters link.lock) waits for the calls in flight.
            done = []
            calls = [threading.Thread(target=lambda ids=ids: done.append(link.generate(ids, 4, EOS)["id"]))
                     for ids in ([4], [5])]
            for t in calls:
                t.start()
            time.sleep(0.1)
            with link.lock:
                assert len(done) == 2 and link.in_flight == 0, (done, link.in_flight)
                link.yielded = "transformers_load"
            for t in calls:
                t.join(10)
            try:
                link.generate([6], 4, EOS)
            except vllm_link.Yielded:
                pass
            else:
                raise AssertionError("a request after the hand-back was sent")
        finally:
            link.close()


class _FirstWaiter(vllm_link.WaveLink):
    """Neutralised: every reply goes to the oldest waiting call, not the call whose id it carries."""

    def _read(self):
        for line in self.process.stdout:
            if not self._hello_seen:
                self._hello_seen = True
                self.lines.put(line)
                continue
            reply = vllm_link.decode_line(line.rstrip("\n"))
            self._given = getattr(self, "_given", set())
            first = sorted((k for k in self._waiting if k not in self._given), key=lambda k: int(k[1:]))[0]
            self._given.add(first)
            reply["id"] = first
            self._waiting[first].put(reply)


def run_wave_link_check():
    return cycle("the wave link", prove_wave_link,
                 patch.dict(_NEUTRAL, link_type=_FirstWaiter))


# ---------------------------------------------------------------- the scheduler and the wave record

def _wave_env(batch=3, decision=FIXTURE_DECISION):
    job = {"dtype": "float16", "max_model_len": 4096, "gpu_memory_utilization": 0.7, "request_seconds": 600,
           "batch": batch, "batch_invariant": True}
    if decision:
        job["batch_decision"] = decision
    return {vllm_link.AGENTS_ENV: "VERIFIER", vllm_link.PYTHON_ENV: sys.executable, vllm_link.JOB_ENV: json.dumps(job)}


def _run_wave(env, names):
    """run_wave on the real Runtime (wave_lanes) and scheduler with stand-in calls that hold 0.2 s; the
    most calls inside their bodies at once, and the wave events."""
    import execution_topology as topology
    import semantic_waves
    from execution_scheduler import Lane
    inside = {"now": 0, "peak": 0, "overlap_with_alone": False}
    lock = threading.Lock()
    bus = SimpleNamespace(read_all=lambda: [])

    def body(name):
        def run(**kw):
            with lock:
                inside["now"] += 1
                inside["peak"] = max(inside["peak"], inside["now"])
                if name != "VERIFIER" and inside["now"] > 1:
                    inside["overlap_with_alone"] = True
            time.sleep(0.2)
            with lock:
                if name != "VERIFIER" and inside["now"] > 1:
                    inside["overlap_with_alone"] = True
                inside["now"] -= 1
            return {"ok": True, "agent": name}
        return run
    calls = [(SimpleNamespace(name=n, model="m", backend="local_auditor", spec={}, bus=bus,
                              _reference_run_task=body(n)), {"doc_id": "d"}) for n in names]
    with patch.dict(os.environ, env):
        for key in (vllm_link.AGENTS_ENV, vllm_link.JOB_ENV):
            if key not in env:
                os.environ.pop(key, None)
        runtime = topology.Runtime([Lane("primary", device="cuda:0")])
        try:
            results = semantic_waves.run_wave(runtime, calls, "fixture wave")
        finally:
            runtime.scheduler.close()
    assert [r["agent"] for r in results] == list(names)       # results in source order
    waves = [e for e in runtime.scheduler.events if e["event"] == semantic_waves.WAVE_EVENT]
    return inside, waves, runtime.scheduler.workers[0].lane


def prove_scheduler():
    import execution_topology as topology
    names = ["VERIFIER", "VERIFIER", "VERIFIER", "VERIFIER", "ARCHIVIST"]
    inside, waves, lane = _run_wave(_wave_env(), names)
    assert lane.in_flight == 3, lane
    assert inside["peak"] == 3 and not inside["overlap_with_alone"], inside   # three routed at once, the other alone
    (wave,) = waves
    assert wave["calls"] == 5 and wave["concurrent_calls"] == 4 and wave["peak_in_flight"] == 3, wave
    # Off: no route sealed, the lanes and the wave run exactly as before (one at a time, no wave event).
    inside, waves, lane = _run_wave({}, names)
    assert lane.in_flight == 1 and inside["peak"] == 1 and waves == [], (inside, waves)
    # A batch of one is part A: serial, no wave event.
    inside, waves, lane = _run_wave(_wave_env(batch=1, decision=None), names)
    assert lane.in_flight == 1 and inside["peak"] == 1 and waves == [], (inside, waves)
    # A batch above one with no decision is refused (PREFILL-E), never read as one.
    with patch.dict(os.environ, _wave_env(decision=None)):
        try:
            topology.wave_lanes([])
        except vllm_link.LinkError as exc:
            assert "needs its decision id" in str(exc)
        else:
            raise AssertionError("a batch above one with no decision was admitted")


def run_scheduler_check():
    import execution_scheduler
    return cycle("the in-flight lanes and wave record", prove_scheduler,
                 patch.object(execution_scheduler.Worker, "admits", lambda self, task: self.running == 0))


# ---------------------------------------------------------------- the sealer and the bound runner

def prove_sealer():
    import prepare_ordinary_final_run as prep
    import ordinary_final_run as runner
    registry = json.loads((ROOT / "config" / "agent_registry.json").read_text(encoding="utf-8"))
    part_a = dict(agents=["VERIFIER"], memory_share=0.7, max_model_len=28672)
    block, env = prep.vllm_route_block(part_a, registry)
    # Off by default: the part A job, byte for byte as sealed before part B.
    assert env[prep.VLLM_JOB_ENV] == ('{"batch":1,"batch_invariant":true,"dtype":"float16","gpu_memory_utilization":0.7,'
                                      '"max_model_len":28672,"request_seconds":600}'), env
    refused = []
    for over in (dict(agents=["PROCESSOR"]),                                     # producer without its decision
                 dict(batch=3),                                                  # batch without its decision
                 dict(batch=1, batch_decision=FIXTURE_DECISION),                 # a decision with no batch
                 dict(producer_decision="tonight", agents=["PROCESSOR"]),        # not a decision id
                 dict(batch=3, batch_decision="D-1"),                            # not a decision id
                 dict(batch=prep.VLLM_MAX_BATCH + 1, batch_decision=FIXTURE_DECISION)):
        try:
            prep.vllm_route_block(dict(part_a, **over), registry)
        except SystemExit:
            refused.append(over)
        except RuntimeError:
            refused.append(over)
    assert len(refused) == 6, refused
    on = dict(part_a, agents=["PROCESSOR", "VERIFIER"], producer_decision=FIXTURE_DECISION, batch=3,
              batch_decision=FIXTURE_DECISION)
    block, env = prep.vllm_route_block(on, registry)
    job = json.loads(env[prep.VLLM_JOB_ENV])
    assert (job["producer_decision"], job["producer_dtype"], job["batch"], job["batch_decision"]) == \
        (FIXTURE_DECISION, "bfloat16", 3, FIXTURE_DECISION), job
    assert vllm_link.wave_job(job) == 3
    # The bound runner admits the part B block as it is (no runner change).
    manifest = {"vllm_route": block, "environment": env, "aux_env": {"lock": "x"}}
    assert runner.vllm_route_error(manifest, "B3", "exposed") is None
    # The command line: part B flags without --vllm-agents are refused.
    args = SimpleNamespace(vllm_agents=None, vllm_memory_share=None, vllm_max_model_len=None,
                           vllm_producer_decision=FIXTURE_DECISION, vllm_batch=None, vllm_batch_decision=None)
    try:
        prep.vllm_route_args(args)
    except (SystemExit, RuntimeError):
        pass
    else:
        raise AssertionError("a part B flag without --vllm-agents was admitted")


def run_sealer_check():
    import re
    import prepare_ordinary_final_run as prep
    return cycle("the sealer", prove_sealer, patch.object(prep, "VLLM_DECISION_ID", re.compile(r".+")))


CHECKS = (("producer", run_producer_check), ("server", run_server_wave_check), ("link", run_wave_link_check),
          ("scheduler", run_scheduler_check), ("sealer", run_sealer_check))


if __name__ == "__main__":
    failed = 0
    for name, fn in CHECKS:
        try:
            print(name, *fn())
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(name, "FAIL", type(exc).__name__, str(exc)[:500])
    sys.exit(1 if failed else 0)
