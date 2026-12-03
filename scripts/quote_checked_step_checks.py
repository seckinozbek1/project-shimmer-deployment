"""Executed proofs of the quote-checked system's in-run step (phase B, docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md),
gate checks 825 to 836, on fixtures only, with a mocked JUDGE backend.

Each proof runs on the shipped code, then neutralised (it must fail), then restored (it must pass again). Nothing
real is written: the system declarations, the constitution (a copy of the real one, with the draft's amendment
appended only in the copy), the run folder, its bus and its reply records all live in a temporary folder. No model
is loaded and no reply text or answer key is read.

    py -3.12 -X utf8 scripts/quote_checked_step_checks.py 825|826|827|828|829|830
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "scripts", ROOT / "tools", ROOT / "benchmark" / "baselines"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import shimmer_system as ss  # noqa: E402
import quote_checked_step as qcs  # noqa: E402

DRAFT = ROOT / "docs" / "QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md"
DOC = "D1"
TEXT = ("The committee approved the budget of 1,000 dollars on Monday.\n"
        "The Board met again in May at the central office, notwithstanding objections.")
Q_OK = "The Board met again in May"
Q_BAD = "The Board met in June again"
REPLY = json.dumps({"outcome": "not met", "quote": Q_OK, "reason": "fixture"})
FIXTURE_MODEL = "fixture-bare-model"
CONVENTIONS = {"conventions": [
    {"id": "CONV-001", "category": "conv-r01", "rule": "Rule one."},
    {"id": "CONV-002", "category": "conv-r02", "rule": "Rule two."},
    {"id": "CONV-003", "category": "conv-r03", "rule": "Rule three."}]}
RESOLVED_RULE, UNRESOLVED_RULES = "CONV-R01", ("CONV-R02", "CONV-R03")


class Proof(AssertionError):
    pass


def need(ok, what):
    if not ok:
        raise Proof(what)


def three_steps(proof, neutralise):
    """(ok, detail): proof passes, fails under `neutralise` (a context manager), passes again restored."""
    try:
        first = proof()
    except Proof as exc:
        return False, "the shipped proof failed: %s" % exc
    try:
        with neutralise():
            proof()
        return False, "NO_OBSERVED_EFFECT: the neutralised proof still passed"
    except Proof as exc:
        caught = str(exc)
    try:
        proof()
    except Proof as exc:
        return False, "the restored proof failed: %s" % exc
    return True, "%s; neutralised it failed (%s), restored it passed" % (first, caught)


@contextlib.contextmanager
def patched(obj, name, value):
    old = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, old)


# ---------------------------------------------------------------------------
# fixtures


def system_config(folder, name, *, system=None, in_run=None):
    data = json.loads(ss.CONFIG_PATH.read_text(encoding="utf-8"))
    if system is not None:
        data["system"] = system
    if in_run is not None:
        data["systems"][ss.QUOTE_CHECKED][ss.IN_RUN_KEY] = in_run
    path = Path(folder) / ("system_%s.json" % name)
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def draft_amendment():
    """The amendment exactly as the draft would append it (its one JSON block), placeholders left as written."""
    text = DRAFT.read_text(encoding="utf-8")
    block = re.search(r"```json\n(.*?)\n```", text, re.S)
    need(block is not None, "the draft holds no JSON block")
    return json.loads(block.group(1))


def fixture_root(folder, name, *, amended, extra=(), contracts=None):
    """Copies of config/constitution.json, agent_registry.json and agent_contracts.json in <folder>/<name>/config,
    with the draft's amendment appended in the copy when `amended`, then `extra` amendments, and `contracts` in
    place of the real contracts when given. The real files are read, never written."""
    root = Path(folder) / name
    (root / "config").mkdir(parents=True)
    data = json.loads((ROOT / "config" / "constitution.json").read_text(encoding="utf-8"))
    # INFRA-059 is appended to the real constitution since 2 Dec 2026 18:00 (D-1218): the copy drops it first, so
    # the bare fixture stands for a constitution without it and the amended one carries exactly one draft copy.
    kept = [a for a in (data.get("amendments") or []) if not (isinstance(a, dict) and a.get("id") == "INFRA-059")]
    data["amendments"] = kept + ([draft_amendment()] if amended else []) + list(extra)
    (root / "config" / "constitution.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    shutil.copy2(ROOT / "config" / "agent_registry.json", root / "config" / "agent_registry.json")
    if contracts is None:
        shutil.copy2(ROOT / "config" / "agent_contracts.json", root / "config" / "agent_contracts.json")
    else:
        (root / "config" / "agent_contracts.json").write_text(json.dumps(contracts), encoding="utf-8")
    return root


def finding(rule, quote, n):
    return {"item_id": "F%d" % n, "revision": 1, "record_verdict": "VIOLATION", "source_rule_id": rule,
            "quote": quote, "unit_id": "u01"}


def fixture_run(folder, name):
    """A run folder whose bus holds a passing finding for CONV-R01, an unpassed one for CONV-R02, none for R03."""
    run = Path(folder) / name
    (run / "logs").mkdir(parents=True)
    post = {"body": {"backend": "local_auditor", "model": "fixture", "call_id": "b1",
                     "payload": {"doc_id": DOC, "agent": "PRACTICE_AUDITOR",
                                 "items": [finding(RESOLVED_RULE, Q_OK, 1), finding("CONV-R02", Q_BAD, 2)]}}}
    (run / "logs" / "agent_bus.jsonl").write_text(json.dumps(post) + "\n", encoding="utf-8")
    return run


def op_docs():
    return [{"id": DOC, "text": TEXT}]


def fake_ask_for(calls):
    def ask_for(doc, rule_id, rule_text):
        call_of, seen = {}, {"backend": "local_auditor", "model": FIXTURE_MODEL}

        def ask(user):
            calls.append((doc["id"], rule_id))
            call_of[user] = "call%d" % len(calls)
            return REPLY
        return ask, call_of, seen
    return ask_for


MASKED_WORD, MASK = "committee", "[MASKED]"


def masker(stable, dynamic, **kw):
    """A fixture outbound masker (LAW-IV chokepoint): one word of the document replaced in what is sent."""
    return stable.replace(MASKED_WORD, MASK), dynamic.replace(MASKED_WORD, MASK)


class FakeWrapper:
    """A JUDGE wrapper whose backend writes exactly one reply record per call, inside the call, as call_local does."""
    dispatched = []

    def __init__(self, name, ctx):
        self.name, self.backend, self.model = name, "local_auditor", FIXTURE_MODEL
        self.outbound_masker, self.run_context = masker, ctx
        self._cost_phase = self._cost_doc_id = self._cost_call_id = ""

    def dispatch(self, stable, dynamic="", **kwargs):
        import reply_records
        FakeWrapper.dispatched.append(self._cost_call_id)
        # What the backend reports after a load, as AgentWrapper._load_local sets it for a non-producer model.
        self._model_identity = {"adapter_sha256": None, "adapter_checkpoint": None, "runtime_engine": "transformers"}
        reply_records.write(self.run_context, agent=self.name, call_id=self._cost_call_id, backend=self.backend,
                            model_id=self.model, payload=stable + ("\n\n" + dynamic if dynamic else ""), reply=REPLY)
        return SimpleNamespace(ok=True, raw_text=REPLY, backend=self.backend, model=self.model, usage={})


def pipeline_orch(run):
    import pipeline
    from run_context import for_run_dir
    ctx = for_run_dir(ROOT, Path(run))
    registry = json.loads((ROOT / "config" / "agent_registry.json").read_text(encoding="utf-8"))["agents"]
    contracts = json.loads((ROOT / "config" / "agent_contracts.json").read_text(encoding="utf-8"))["contracts"]
    return pipeline, SimpleNamespace(registry=registry, contracts=contracts, run_context=ctx, run_flags={})


@contextlib.contextmanager
def mocked_backend(pipeline):
    FakeWrapper.dispatched = []
    with patched(pipeline, "_build_wrapper", lambda name, orch, keys: FakeWrapper(name, orch.run_context)):
        yield


def reply_files(run):
    folder = Path(run) / "audit" / "model_replies"
    return sorted(folder.glob("*.json")) if folder.is_dir() else []


def outcome_rows(run):
    path = Path(run) / "audit" / "model_replies" / "outcomes.jsonl"
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.is_file() else []


# ---------------------------------------------------------------------------
# 825 boot: the step runs only under quote_checked, in_run_step on, with the amendment; else refused or off


def check_825():
    import pipeline
    with tempfile.TemporaryDirectory(prefix="qc_825_") as tmp:
        bare, amended = fixture_root(tmp, "bare", amended=False), fixture_root(tmp, "amended", amended=True)
        on = system_config(tmp, "on", in_run="on")
        frozen_on = system_config(tmp, "frozen_on", system=ss.FROZEN_BASELINE, in_run="on")
        bad = system_config(tmp, "bad", in_run="yes")

        def proof():
            shipped = pipeline._quote_checked_startup_guard(amended)
            need(shipped["refusal"] is None and shipped["in_run"] is False and shipped["system"] == ss.QUOTE_CHECKED,
                 "the shipped declaration does not boot quote_checked with the step off")
            no_amendment = pipeline._quote_checked_startup_guard(bare, on)
            need(bool(no_amendment["refusal"]) and no_amendment["refusal"].startswith("shimmer_system refused")
                 and no_amendment["in_run"] is False, "in_run_step on without the amendment was not refused at boot")
            ratified = pipeline._quote_checked_startup_guard(amended, on)
            need(ratified["refusal"] is None and ratified["in_run"] is True and ratified["ratified_by"] == "INFRA-059",
                 "in_run_step on under the draft's amendment did not run (%r)" % ratified)
            frozen = pipeline._quote_checked_startup_guard(amended, frozen_on)
            need(frozen["refusal"] is None and frozen["in_run"] is False, "frozen_baseline turned the step on")
            need(bool(pipeline._quote_checked_startup_guard(amended, bad)["refusal"]), "in_run_step yes was not refused")
            return ("shipped boots quote_checked with the step off; on without the amendment refused (main exits 9 on "
                    "the refusal); on under the draft's amendment runs, ratified by INFRA-059; frozen_baseline runs none; "
                    "an undeclared value refused")

        return three_steps(proof, lambda: patched(ss, "in_run_ratified", lambda path: "X"))


# ---------------------------------------------------------------------------
# 826 resolved rules make no call; each unresolved rule makes exactly one


def check_826():
    qr = ss.rule_module()
    with tempfile.TemporaryDirectory(prefix="qc_826_") as tmp:
        state = {"n": 0}

        def proof():
            state["n"] += 1
            run = fixture_run(tmp, "run%d" % state["n"])
            calls = []
            record = qcs.run(run, op_docs(), CONVENTIONS, fake_ask_for(calls))
            by = {r["rule_id"]: r for r in record["rows"]}
            need(by[RESOLVED_RULE]["state"] == qcs.RESOLVED and by[RESOLVED_RULE]["passing_findings"] == 1,
                 "the rule with a passing finding was not resolved")
            need((DOC, RESOLVED_RULE) not in calls, "a resolved rule made a call")
            need(sorted(calls) == sorted((DOC, r) for r in UNRESOLVED_RULES),
                 "the unresolved rules did not make exactly one call each (%r)" % calls)
            need(by["CONV-R02"]["findings"] == 1 and by["CONV-R02"]["passing_findings"] == 0
                 and by["CONV-R03"]["findings"] == 0, "the finding counts are not the gate's")
            need(record["counts"] == {"rules": 3, "resolved": 1, "unresolved": 2, "refused": 0, "bare_calls": 2,
                                      "bare_failed": 0, "bare_not_local": 0}, "the counts are %r" % record["counts"])
            import decoding_policy
            need(qcs.LOCAL_BACKENDS is decoding_policy.LOCAL_BACKENDS, "the step holds a second list of local backends")
            need(not list(Path(run).glob("quote_gate_text_*")), "the gate's text folder was left behind")
            return "1 resolved rule made no call, 2 unresolved rules made one call each, gate counts from quote_read"

        return three_steps(proof, lambda: patched(qr, "is_pass", lambda label: False))


# ---------------------------------------------------------------------------
# 827 each unresolved rule makes one call with one reply record, through the pipeline's step and narrow call


def _ratified_decision(tmp):
    import pipeline
    return pipeline._quote_checked_startup_guard(fixture_root(tmp, "root%d" % len(list(Path(tmp).iterdir())),
                                                              amended=True),
                                                 system_config(tmp, "on%d" % len(list(Path(tmp).iterdir())), in_run="on"))


def check_827():
    with tempfile.TemporaryDirectory(prefix="qc_827_") as tmp:
        decision = _ratified_decision(tmp)
        state = {"n": 0}

        def proof():
            state["n"] += 1
            run = fixture_run(tmp, "run%d" % state["n"])
            pipeline, orch = pipeline_orch(run)
            with mocked_backend(pipeline):
                record = pipeline._quote_checked_step(orch, {}, op_docs(), CONVENTIONS, decision)
            need(record is not None, "the step did not run under the ratified decision")
            ids = [r["bare"]["reply_record"] for r in record["rows"] if r.get("bare")]
            files = reply_files(run)
            need(len(ids) == 2 and len(set(ids)) == 2, "not one call per unresolved rule (%r)" % ids)
            need(len(files) == len(ids) == len(FakeWrapper.dispatched),
                 "%d reply records for %d calls" % (len(files), len(ids)))
            held = {json.loads(f.read_text(encoding="utf-8"))["call_id"]: json.loads(f.read_text(encoding="utf-8"))
                    for f in files}
            need(set(held) == set(ids), "a call's reply record id is not the one quote_gate.json names")
            for row in record["rows"]:
                bare = row.get("bare")
                if not bare:
                    continue
                rec = held[bare["reply_record"]]
                need(rec["agent"] == "JUDGE" and bare["model"] == FIXTURE_MODEL and bare["adapter"] == "off",
                     "the call is not JUDGE's on its own model with the adapter observed off")
                sent = rec["payload"]["text"]
                need(MASK in sent and MASKED_WORD not in sent, "the question was not masked before it was sent")
                need(hashlib.sha256(sent.encode("utf-8")).hexdigest() == bare["question_sha256_sent"],
                     "question_sha256_sent is not the SHA-256 of the question as sent (masked)")
            return ("2 unresolved rules made 2 JUDGE calls through _narrow_ask, one reply record each, ids joined, "
                    "the masked question's SHA-256 and the observed adapter state recorded")

        def twice():
            import pipeline
            real = pipeline._narrow_ask

            def doubled(*a, **k):
                ask = real(*a, **k)

                def again(user):
                    ask(user)
                    return ask(user)
                return again
            return patched(pipeline, "_narrow_ask", doubled)

        ok, detail = three_steps(proof, twice)
        if not ok:
            return ok, detail
        import passage_pairs
        ok, masked = three_steps(proof, lambda: patched(passage_pairs, "outbound", lambda w, text, context="": (text, "")))
        return ok, detail + "; masking: " + masked


# ---------------------------------------------------------------------------
# 828 the bare outcome is marked and never promoted


def check_828():
    with tempfile.TemporaryDirectory(prefix="qc_828_") as tmp:
        decision = _ratified_decision(tmp)
        state = {"n": 0}

        def proof():
            state["n"] += 1
            run = fixture_run(tmp, "run%d" % state["n"])
            bus = (Path(run) / "logs" / "agent_bus.jsonl").read_bytes()
            pipeline, orch = pipeline_orch(run)
            with mocked_backend(pipeline):
                record = pipeline._quote_checked_step(orch, {}, op_docs(), CONVENTIONS, decision)
            need((Path(run) / "logs" / "agent_bus.jsonl").read_bytes() == bus, "the step wrote to the bus")
            saved = json.loads((Path(run) / "audit" / qcs.RECORD_FILE).read_text(encoding="utf-8"))
            need(saved == record and saved["schema"] == qcs.SCHEMA, "audit/quote_gate.json is not the step's record")
            for row in saved["rows"]:
                if row["state"] == qcs.RESOLVED:
                    need(row["shown"] == qcs.CHECKED_MARK and "bare" not in row, "a resolved rule is not marked quote checked")
                else:
                    need(row["shown"] == qcs.BARE_MARK and row["bare"]["promoted"] is False
                         and row["bare"]["class"] == "FLAG", "an unresolved rule's bare answer is not marked")
            marked = {r["call_id"] for r in outcome_rows(run) if r["outcome"] == "not_promoted" and r["source"] == qcs.TASK}
            need(marked == {r["bare"]["reply_record"] for r in saved["rows"] if r.get("bare")},
                 "a bare reply is not recorded not_promoted")
            line = orch.run_flags.get("quote_checked") or ""
            need("1 rules resolved, 2 unresolved, 2 bare calls" in line and saved["system"]["name"] in line,
                 "the run summary line is missing or wrong")
            text = json.dumps(saved)
            need(Q_OK not in text and Q_BAD not in text, "quote_gate.json carries a quote")
            return "bare answers marked as the bare model's, recorded not_promoted, bus untouched, summary line carried"

        import pipeline
        real = pipeline.reply_records.write_outcome

        def dropping(run_context, call_id, outcome, **kw):
            if outcome == "not_promoted":
                return False
            return real(run_context, call_id, outcome, **kw)

        return three_steps(proof, lambda: patched(pipeline.reply_records, "write_outcome", dropping))


# ---------------------------------------------------------------------------
# 829 frozen_baseline (and the shipped step off) runs no step


def check_829():
    import pipeline
    with tempfile.TemporaryDirectory(prefix="qc_829_") as tmp:
        amended = fixture_root(tmp, "amended", amended=True)
        frozen_on = system_config(tmp, "frozen_on", system=ss.FROZEN_BASELINE, in_run="on")
        state = {"n": 0}

        def proof():
            out = []
            for name, decision in (("frozen_baseline", pipeline._quote_checked_startup_guard(amended, frozen_on)),
                                   ("the shipped step off", pipeline._quote_checked_startup_guard(amended))):
                state["n"] += 1
                run = fixture_run(tmp, "run%d" % state["n"])
                pl, orch = pipeline_orch(run)
                with mocked_backend(pl):
                    got = pl._quote_checked_step(orch, {}, op_docs(), CONVENTIONS, decision)
                need(decision["refusal"] is None, "%s was refused" % name)
                need(got is None and not FakeWrapper.dispatched and not reply_files(run)
                     and not (Path(run) / "audit" / qcs.RECORD_FILE).exists() and not orch.run_flags,
                     "%s ran the in-run step" % name)
                out.append(name)
            return "%s ran no step: no call, no reply record, no quote_gate.json, no summary line" % " and ".join(out)

        return three_steps(proof, lambda: patched(ss, "in_run_step", lambda path=None: True))


# ---------------------------------------------------------------------------
# 830 the equality count, on fixtures only


def check_830():
    import quote_checked_equality as eq
    with tempfile.TemporaryDirectory(prefix="qc_830_") as tmp:
        run = fixture_run(tmp, "run")
        gate = qcs.run(run, op_docs(), CONVENTIONS, fake_ask_for([]))
        items = {"i1": [DOC, RESOLVED_RULE], "i2": [DOC, "CONV-R02"], "i3": [DOC, "CONV-R03"], "i4": [DOC, "CONV-R09"],
                 "i5": [DOC, "CONV-R02"]}
        b1 = {"i2": "FLAG", "i3": "CLEAR"}

        def proof():
            report = eq.count([gate], items, b1)
            need((report["compared"], report["identical"]) == (2, 1), "identical %d of %d, not 1 of 2"
                 % (report["identical"], report["compared"]))
            need((report["resolved_in_run"], report["no_in_run_row"], report["no_b1_class"]) == (1, 1, 1),
                 "the items counted apart are wrong")
            need(report["confusion"] == {"FLAG|FLAG": 1, "FLAG|CLEAR": 1}, "the class confusion is wrong")
            need(set(report["forms"]) == {"in_run", "b1"}, "the two forms are not named")
            return "identical 1 of 2 on classes, resolved, missing row and missing B1 class counted apart"

        ok, detail = three_steps(proof, lambda: patched(eq, "class_of", lambda bare: (bare or {}).get("outcome")))
        if not ok:
            return ok, detail
        paths = {}
        for name, value in (("gate", gate), ("items", items), ("b1", b1)):
            paths[name] = Path(tmp) / (name + ".json")
            paths[name].write_text(json.dumps(value), encoding="utf-8")
        out = Path(tmp) / "report.json"
        argv = ["--gate", str(paths["gate"]), "--items", str(paths["items"]), "--b1", str(paths["b1"]), "--out", str(out)]
        with contextlib.redirect_stdout(io.StringIO()):
            first = eq.main(argv)
        with contextlib.redirect_stderr(io.StringIO()):
            second = eq.main(argv)
        if first != 0 or json.loads(out.read_text(encoding="utf-8"))["identical"] != 1 or second != 2:
            return False, "the command line did not write the report once and refuse a second write"
        return True, detail + "; the command writes its report once and refuses to overwrite it"


# ---------------------------------------------------------------------------
# 831 pipeline.main itself returns 9 on the step on without the amendment, before any wrapper or call


class ReachedPastGuard(Exception):
    """Raised by the first call main makes after the quote-checked guard (agent_activation.initialize)."""


def _main_without_return_9():
    """pipeline.main compiled with the guard's `return 9` taken out (the neutralisation), decorators kept."""
    import ast
    import pipeline
    tree = ast.parse(Path(pipeline.__file__).read_text(encoding="utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    removed = []
    for stmt in ast.walk(node):
        if (isinstance(stmt, ast.If) and "quote_checked_decision" in ast.unparse(stmt.test)
                and any(isinstance(s, ast.Return) for s in stmt.body)):
            stmt.body = [s for s in stmt.body if not isinstance(s, ast.Return)] or [ast.Pass()]
            removed.append(stmt)
    need(len(removed) == 1, "main's quote-checked guard was not found")
    node.name = "_qc_main_without_return_9"
    module = ast.Module(body=[node], type_ignores=[])
    ast.fix_missing_locations(module)
    exec(compile(module, pipeline.__file__, "exec"), pipeline.__dict__)
    return pipeline.__dict__.pop("_qc_main_without_return_9")


def check_831():
    import pipeline
    with tempfile.TemporaryDirectory(prefix="qc_831_") as tmp:
        root = fixture_root(tmp, "bare", amended=False)
        on = system_config(tmp, "on", in_run="on")
        state = {"n": 0}

        def proof():
            state["n"] += 1
            out = Path(tmp) / ("run%d" % state["n"])
            built, err = [], io.StringIO()

            def reached(*a, **k):
                raise ReachedPastGuard()
            with patched(pipeline, "ROOT", root), patched(ss, "CONFIG_PATH", on), \
                    patched(pipeline, "_build_wrapper", lambda *a, **k: built.append(a[0]) or None), \
                    patched(pipeline.agent_activation, "initialize", reached), contextlib.redirect_stderr(err):
                try:
                    code = pipeline.main(["--non-interactive", "--output-dir", str(out), "--backend-profile", "local",
                                          "--sensitivity-layer-inactive-override", "--no-redaction-override"])
                except ReachedPastGuard:
                    code = "past the guard"
            need(code == 9, "main returned %r, not 9, with in_run_step on and no amendment" % (code,))
            need("shimmer_system refused" in err.getvalue(), "main did not print the refusal")
            need(not built and not reply_files(out) and not (out / "audit" / qcs.RECORD_FILE).exists(),
                 "a wrapper was built, a reply recorded or the step ran")
            return "pipeline.main returned 9 with the refusal line, no wrapper built, no reply record, no step"

        return three_steps(proof, lambda: patched(pipeline, "main", _main_without_return_9()))


# ---------------------------------------------------------------------------
# 832 in_run_ratified: only an operator-approved system_composition change naming all four, the last one decides


def _amendment(**change):
    base = draft_amendment()
    base.update(change)
    return base


def _without(name):
    a = draft_amendment()
    a["change"] = json.loads(json.dumps(a["change"]).replace(name, "elsewhere"))
    return a


def check_832():
    with tempfile.TemporaryDirectory(prefix="qc_832_") as tmp:
        draft = draft_amendment()
        no_approval = dict(draft)
        no_approval.pop("operator_approved")
        names_in_title_only = dict(draft, change={"key": "a change of another file"},
                                   title=" ".join(ss.IN_RUN_AMENDMENT_NAMES), reason=" ".join(ss.IN_RUN_AMENDMENT_NAMES))
        revoking = {"id": "INFRA-060", "kind": "revocation", "operator_approved": True, "title": "revoke",
                    "change": {"key": "config/shimmer_system.json: the in-run step of quote_checked is revoked; in_run_step off"}}
        unapproved_revoking = dict(revoking, operator_approved=False)
        reratified = dict(draft, id="INFRA-061")
        cases = {
            "the draft's amendment": ([draft], "INFRA-059"),
            "operator_approved false": ([dict(draft, operator_approved=False)], None),
            "operator_approved missing": ([no_approval], None),
            "operator_approved a truthy string": ([dict(draft, operator_approved="yes")], None),
            "another kind": ([dict(draft, kind="infrastructure")], None),
            "the names only in title and reason": ([names_in_title_only], None),
            "a later revoking amendment": ([draft, revoking], None),
            "a later revocation not approved": ([draft, unapproved_revoking], "INFRA-059"),
            "ratified again after a revocation": ([draft, revoking, reratified], "INFRA-061"),
        }
        for name in ss.IN_RUN_AMENDMENT_NAMES:
            cases["change missing %s" % name] = ([_without(name)], None)
        paths = {}
        for n, (what, (amendments, _want)) in enumerate(cases.items()):
            path = Path(tmp) / ("constitution_%d.json" % n)
            path.write_text(json.dumps({"amendments": amendments}), encoding="utf-8")
            paths[what] = path

        def proof():
            wrong = [what for what, (_a, want) in cases.items() if ss.in_run_ratified(paths[what]) != want]
            need(not wrong, "in_run_ratified gave the wrong answer for: %s" % "; ".join(wrong))
            return "%d constitutions: only an operator-approved system_composition change naming all four ratifies, the last one decides" % len(cases)

        def first_match(path):
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            for a in data.get("amendments") or []:
                text = json.dumps(a)
                if a.get("operator_approved") is True and a.get("kind") == ss.IN_RUN_AMENDMENT_KIND \
                        and all(n in text for n in ss.IN_RUN_AMENDMENT_NAMES):
                    return a.get("id")
            return None

        def truthy(path):
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            for a in reversed(data.get("amendments") or []):
                if a.get("operator_approved") and a.get("kind") == ss.IN_RUN_AMENDMENT_KIND \
                        and all(n in json.dumps(a.get("change")) for n in ss.IN_RUN_AMENDMENT_NAMES):
                    return a.get("id")
            return None

        out = []
        for label, fake in (("the first match deciding and whole-amendment text read", first_match),
                            ("operator_approved read as truthy", truthy)):
            ok, detail = three_steps(proof, lambda fake=fake: patched(ss, "in_run_ratified", fake))
            if not ok:
                return ok, "%s: %s" % (label, detail)
            out.append("%s neutralised: %s" % (label, detail))
        return True, " | ".join(out)


# ---------------------------------------------------------------------------
# 833 with the step on, a bad contract or question config refuses at boot


def check_833():
    import pipeline
    with tempfile.TemporaryDirectory(prefix="qc_833_") as tmp:
        on = system_config(tmp, "on", in_run="on")
        real = json.loads((ROOT / "config" / "agent_contracts.json").read_text(encoding="utf-8"))
        no_task = json.loads(json.dumps(real))
        judge = next(c for c in no_task["contracts"].values() if qcs.TASK in qcs._tasks(c))
        judge["judge"]["tasks"].pop(qcs.TASK)
        wrong_form = json.loads(json.dumps(real))
        next(c for c in wrong_form["contracts"].values() if qcs.TASK in qcs._tasks(c))["judge"]["tasks"][qcs.TASK]["form"] = "choice"
        good = fixture_root(tmp, "good", amended=True)
        roots = {"no declared task": fixture_root(tmp, "no_task", amended=True, contracts=no_task),
                 "the task in another form": fixture_root(tmp, "wrong_form", amended=True, contracts=wrong_form)}

        class BadConfig:
            @staticmethod
            def load_config(*a, **k):
                raise ValueError("fixture: not a doc_judge prompt config")

        def proof():
            fine = pipeline._quote_checked_startup_guard(good, on)
            need(fine["in_run"] is True and fine["refusal"] is None, "the good contract did not boot the step")
            for what, root in roots.items():
                got = pipeline._quote_checked_startup_guard(root, on)
                need(got["in_run"] is False and str(got["refusal"]).startswith("quote_checked_step refused"),
                     "%s was not refused at boot" % what)
            with patched(qcs, "_doc_judge", lambda: BadConfig):
                got = pipeline._quote_checked_startup_guard(good, on)
            need(got["in_run"] is False and "doc_judge question's config" in str(got["refusal"]),
                 "an unreadable question config was not refused at boot")
            return "no declared task, the task in another form and an unreadable question config refuse at boot (main exits 9)"

        return three_steps(proof, lambda: patched(qcs, "boot_refusal", lambda root: None))


# ---------------------------------------------------------------------------
# 834 JUDGE resolves under the local profile to B1's model, base checkpoint, adapter observed off


def check_834():
    import agent_wrapper
    import final_models
    import pipeline
    j1 = json.loads((ROOT / "benchmark" / "baselines" / "doc_judge_prompt_j1.json").read_text(encoding="utf-8"))
    groups = {(g["backend"], g.get("model_id"), g.get("checkpoint"), bool(g.get("adapter"))) for g in j1["models"]}
    need(len(groups) == 1, "B1's groups do not name one model")
    b1_backend, b1_model, b1_checkpoint, b1_adapter = next(iter(groups))
    registry = json.loads((ROOT / "config" / "agent_registry.json").read_text(encoding="utf-8"))["agents"]
    contracts = json.loads((ROOT / "config" / "agent_contracts.json").read_text(encoding="utf-8"))["contracts"]
    agent = qcs.bare_agent(registry, contracts)

    def proof():
        local = json.loads(json.dumps(registry))
        for name, (backend, model) in pipeline._LOCAL_PROFILE.items():     # as pipeline.main remaps it
            if name in local:
                local[name]["backend"], local[name]["model"] = backend, model
        wrapper = agent_wrapper.AgentWrapper(name=agent, constitution=None, bus=None, registry=local,
                                             contracts=contracts, keys={})
        need((wrapper.backend, wrapper.model) == (b1_backend, b1_model),
             "%s resolves to %s/%s, B1 runs %s/%s" % (agent, wrapper.backend, wrapper.model, b1_backend, b1_model))
        observed = {}
        for mode in ("base", "final"):
            loaded = []
            with patched(final_models, "mode", lambda mode=mode: mode), \
                    patched(agent_wrapper, "_load_qwen", lambda model_id: loaded.append(model_id) or ("tok", "mdl")):
                wrapper._load_local(wrapper.model)
            observed[mode] = qcs.adapter_state(wrapper._model_identity)
            need(loaded == [b1_model], "%s mode loaded %r, not B1's model through the shared loader" % (mode, loaded))
        need(set(observed.values()) == {"off"} and b1_checkpoint == "base" and not b1_adapter,
             "the observed adapter state is %r against B1's %s checkpoint" % (observed, b1_checkpoint))
        return ("%s resolves under the local profile to %s/%s, B1's group model, base checkpoint, loaded through the "
                "shared loader in base and final mode, adapter observed %s" % (agent, b1_backend, b1_model, observed["base"]))

    other = dict(pipeline._LOCAL_PROFILE, **{agent: pipeline._LOCAL_PROFILE["PRACTICE_AUDITOR"]})
    return three_steps(proof, lambda: patched(pipeline, "_LOCAL_PROFILE", other))


# ---------------------------------------------------------------------------
# 835 a document id that is not a plain file name, and a rule id two rules carry, are refused, never asked


def check_835():
    conventions = {"conventions": CONVENTIONS["conventions"] + [
        {"id": "CONV-004", "category": "conv-r03", "rule": "Rule three again."}]}
    bad_id = "../escaped"
    with tempfile.TemporaryDirectory(prefix="qc_835_") as tmp:
        state = {"n": 0}

        def proof():
            state["n"] += 1
            run = fixture_run(tmp, "run%d" % state["n"])
            calls = []
            record = qcs.run(run, [{"id": bad_id, "text": TEXT}] + op_docs(), conventions, fake_ask_for(calls))
            refused = {(r["document_id"], r["rule_id"]): r["reason"] for r in record["rows"] if r["state"] == qcs.REFUSED}
            need(all(refused.get((bad_id, rid)) == qcs.NOT_A_FILE_NAME for rid in ("CONV-R01", "CONV-R02")),
                 "the document id %r was not refused" % bad_id)
            need(refused.get((DOC, "CONV-R03")) == qcs.DUPLICATE_RULE_ID, "the duplicated rule id was not refused")
            need(sorted(calls) == [(DOC, "CONV-R02")], "a refused row was asked or gated (%r)" % calls)
            need(not (Path(run) / "escaped.md").exists() and not (Path(tmp) / "escaped.md").exists(),
                 "a document text was written outside the gate's folder")
            return "a document id that is not a plain file name and a rule id two rules carry recorded refused, never asked"

        out = []
        for label, name, fake in (("the file-name test", "plain_file_name", lambda doc_id: True),
                                  ("the duplicate test", "duplicate_rule_ids", lambda rules: set())):
            ok, detail = three_steps(proof, lambda name=name, fake=fake: patched(qcs, name, fake))
            if not ok:
                return ok, "%s: %s" % (label, detail)
            out.append("%s neutralised: %s" % (label, detail))
        return True, " | ".join(out)


# ---------------------------------------------------------------------------
# 836 the reviewed document shows the bare answer at its unit, marked; Shimmer's unpassed finding stays visible


def check_836():
    import finding_record
    import reviewed_document as rd
    unpassed = {"agent": "PRACTICE_AUDITOR", "unit_id": "u01-document", "source_rule_id": "CONV-R02",
                "rule_id": "CONV-002", "relation": "rule_not_met", "quote": Q_BAD, "explanation": "fixture finding",
                "written_by": "model", "record_verdict": "VIOLATION"}
    with tempfile.TemporaryDirectory(prefix="qc_836_") as tmp:
        decision = _ratified_decision(tmp)
        state = {"n": 0}

        def proof():
            state["n"] += 1
            run = fixture_run(tmp, "run%d" % state["n"])
            pipeline, orch = pipeline_orch(run)
            docs = [dict(op_docs()[0], _pairing={})]
            with mocked_backend(pipeline):
                pipeline._quote_checked_step(orch, {}, docs, CONVENTIONS, decision)
            pairing = docs[0]["_pairing"]
            saved = json.loads((Path(run) / "audit" / "pairing_map.json").read_text(encoding="utf-8"))
            need(saved.get(DOC, {}).get(qcs.PAIRING_KEY) == pairing.get(qcs.PAIRING_KEY),
                 "the pairing map on disk does not carry the rows the render reads")
            text = rd.render(document_id=DOC, document_name="fixture", document_text=TEXT,
                             master={"amendments": [], "model_findings_not_promoted": [unpassed]},
                             python_findings=[], pairing=pairing)
            body = text.split(rd.DOCUMENT_HEADING, 1)[1].split(rd.UNPLACED_HEADING, 1)[0]
            head = "**%s %s**" % (rd.BARE_LABEL, finding_record.MODEL_FINDING_MARK)
            lines = [l for l in body.splitlines() if head in l]
            need(len(lines) == 2 and all("Rule CONV-R0" in l for l in lines),
                 "the bare answers are not shown at their unit with the mark on the answer's line")
            need(Q_OK in body and rd.COUNT_BARE.split("{")[0] in text, "the bare answer's quote or the count is missing")
            need(any(finding_record.MODEL_FINDING_MARK in l and "PRACTICE_AUDITOR" in l for l in body.splitlines()),
                 "Shimmer's unpassed finding is no longer shown, marked")
            return "2 bare answers shown at their unit, marked model-written, not checked, not promoted; the unpassed finding still shown and marked"

        return three_steps(proof, lambda: patched(rd, "bare_entries", lambda pairing: []))


CHECKS = {825: check_825, 826: check_826, 827: check_827, 828: check_828, 829: check_829, 830: check_830,
          831: check_831, 832: check_832, 833: check_833, 834: check_834, 835: check_835, 836: check_836}


def check(number):
    try:
        ok, detail = CHECKS[number]()
    except Proof as exc:
        ok, detail = False, str(exc)
    return ("PASS" if ok else "FAIL"), detail


if __name__ == "__main__":
    status, text = check(int(sys.argv[1]))
    print("%s %s %s" % (status, sys.argv[1], text))
    sys.exit(0 if status == "PASS" else 1)
